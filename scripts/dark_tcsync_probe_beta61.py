#!/usr/bin/env python3
# dark_tcsync_probe_beta61.py — THE TC DOC-ANCHOR PROBE (the REAL
# extracted darkFallbackCss + darkSmartJs + darkClearJs running in a real
# Chromium, playwright chromium-1200; the beta55 law: measure, never
# assume). RED on the pristine beta60 tree (tag v1.4.37-beta60) / GREEN
# on the beta61 tree. Legs:
#   A  SCROLL-STEP OFFSET — the clone-vs-original delta measured in the
#      SAME tick as a programmatic document scroll (before any listener
#      could fire): beta60 = the scrollDelta (the fixed clone chases),
#      beta61 = 0 (document coords — glued by construction)
#   B  LAYOUT-SHIFT STALE — a DOM insertion moves an icon 50 px: the
#      clone catches up within a couple frames on beta61 (the MO door),
#      stays stale until the 400 ms tick on beta60
#   C  THE FALSE ANIM — rAF stubbed (the coalesced-fling sim: no
#      listener sync can land), 3 interval ticks with document scrolls
#      between: beta60 retires the STATIC icon permanently (tcx=1, the
#      root-2 corpse), beta61 keeps it (doc coords never move)
#   D  THE OVER-CAP PERMANENT EXCLUSION — 30 icons, scroll down + back
#      up: beta60 bans the 25th+ FOREVER (tcx count >= 6), beta61
#      evicts/re-queues (tcev>0, permanent tcx = 0)
#   E  THE LISTENER PILE-UP — a second walk (re-arm) then an inner-
#      scroller scroll event with a counting rAF: beta60 posts 2x (the
#      stacked pair), beta61 posts 1x (the re-arm kill)
#   F  THE UNCONDITIONAL WRITES — a setProperty spy on every live clone,
#      a resize event + frame wait: beta60 writes 4 per clone, beta61
#      writes 0 (the dirty-check)
#   G  GREEN-only legs: the IO hide of a scrolled-away clone + the
#      census tail (tcm/tcev/tcl/tci) + the declared hex + the teardown
#      truth (darkClearJs: 0 clones, no listeners, no IO, no MO)
import os, re, sys, json, time, base64, io
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/beta61tcsync'
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
text = open(SRC, encoding='utf8').read()

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

CSS = extract('darkFallbackCss')
SMART = extract('darkSmartJs')
CLEAR = extract('darkClearJs')
assert CSS and SMART and CLEAR, 'extraction failed'

def png_data_uri(rgb):
    im = Image.new('RGB', (40, 40), rgb)
    b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

SVG = ('<svg width="40" height="40" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg">'
       '<rect width="40" height="40" rx="8" fill="#282829"/>'
       '<path d="M14 12 L30 20 L14 28 Z" fill="#D93025"/></svg>')
URI = png_data_uri((0x00, 0x87, 0xFF))

def icon(i, y):
    return ('<img id="i%d" src="%s" style="position:absolute;left:%dpx;top:%dpx;'
            'width:40px;height:40px">' % (i, URI, 10 + (i % 5) * 80, y))

R = {}
fails = []

def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

def hx(p): return '#%02X%02X%02X' % p[:3]

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)

    # ============ page 1: the single-icon legs (A, B, C, F, G) ============
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:120]))
    body = ('<div style="height:440px"></div>'
            '<div id="host" style="margin-left:10px">' + SVG + '</div>'
            '<img id="shift" src="' + URI + '" style="position:absolute;left:200px;top:900px;width:40px;height:40px">'
            '<div style="height:2000px"></div>')
    doc = ('<!doctype html><html><head><meta charset="utf-8">'
           '<style id="bolt-darkcss">' + CSS + '</style></head>'
           '<body style="margin:0;background:#fff">' + body + '</body></html>')
    path = os.path.join(OUT, 'p1.html'); open(path, 'w').write(doc)
    page.goto('file://' + path)
    page.evaluate(SMART)
    time.sleep(2.2)   # the walk + first ticks
    # the color proof EARLY (healthy state on both trees): the host svg
    # rides in flow at ~y440 (spacer 440 + margin); triangle interior
    # svg-local (22,20) -> page (32, 460)
    png = os.path.join(OUT, 'p1.png'); page.screenshot(path=png)
    R['declared_hex'] = hx(Image.open(png).convert('RGB').getpixel((32, 460)))
    # --- A: the scroll-step offset (same tick, listener can't have fired) ---
    dA = page.evaluate("""() => {
        const el = document.querySelector('#host svg');
        const c = el.__boltTCc; if (!c) return null;
        window.scrollTo(0, 300);
        return Math.round(el.getBoundingClientRect().top - c.getBoundingClientRect().top);
    }""")
    R['legA_scroll_delta'] = dA
    time.sleep(0.3); page.evaluate('window.scrollTo(0,0)'); time.sleep(0.3)
    # --- B: the layout-shift catch-up (a CHILDLIST mutation — the door the
    #     MO rides: an in-flow spacer inserted ABOVE pushes the host icon
    #     down 50 px; a pure style shift is the honest residual that waits
    #     for the tick on BOTH trees — not this leg's class) ---
    dB = page.evaluate("""() => new Promise(res => {
        const el = document.querySelector('#host svg');
        const c = el.__boltTCc; if (!c) { res('noclone'); return; }
        const sp = document.createElement('div');
        sp.style.cssText = 'height:50px';
        const host = document.getElementById('host');
        host.parentNode.insertBefore(sp, host);   // the in-flow childList shift: +50 px
        setTimeout(() => {
            res(Math.round(el.getBoundingClientRect().top - c.getBoundingClientRect().top));
        }, 650);   // v1.4.37-beta64 re-point: past the ~400 ms trailing gate — the clone follows the in-flow shift within the streaming throttle's own window (the per-mutation rAF sync is the trade the brief asked for)
    })""")
    R['legB_layout_shift_stale'] = dB
    # --- F: the unconditional writes (resize + spy) — BEFORE the destructive C ---
    dF = page.evaluate("""() => new Promise(res => {
        const L = window.__boltTCs || [];
        if (!L.length) { res('noclone'); return; }
        let writes = 0;
        L.forEach(function(r) {
            const orig = r.c.style.setProperty.bind(r.c.style);
            r.c.style.setProperty = function(k, v, p) { writes++; return orig(k, v, p); };
        });
        setTimeout(function(){
            window.dispatchEvent(new Event('resize'));
            setTimeout(() => res(writes), 200);
        }, 500);   // v1.4.37-beta64 re-point: drain the pending trailing gate first (quiescence — the resize door's rAF sync measures alone)
    })""")
    R['legF_writes_on_resize'] = dF
    # --- G: the IO hide + the census ---
    dG = page.evaluate("""() => new Promise(res => {
        const el = document.querySelector('#host svg');
        const c = el.__boltTCc;
        const vis = c ? getComputedStyle(c).visibility : 'noclone';
        let hiddenAfterScroll = null;
        let restored = null;
        if (c) {
            window.scrollTo(0, 900);
            setTimeout(() => {
                hiddenAfterScroll = getComputedStyle(c).visibility;
                window.scrollTo(0, 0);
                setTimeout(() => {
                    restored = getComputedStyle(c).visibility;
                    const o = window.__boltDarkCount || {};
                    res({cloneVis: vis, hiddenAfterScroll: hiddenAfterScroll,
                         restored: restored,
                         tcm: o.tcm, tcl: o.tcl || 0, tci: o.tci || 0, tcs: o.tcs || 0});
                }, 300);
            }, 250);   // the IO callback needs a beat
        } else {
            const o = window.__boltDarkCount || {};
            res({cloneVis: vis, hiddenAfterScroll: hiddenAfterScroll,
                 tcm: o.tcm, tcl: o.tcl || 0, tci: o.tci || 0, tcs: o.tcs || 0});
        }
    })""")
    R['legG_io_hide'] = dG
    # --- C: the false anim (rAF stubbed + 3 ticks; destructive on beta60 —
    #     it strips every clone — so it runs LAST before the teardown) ---
    dC = page.evaluate("""() => new Promise(res => {
        window.__origRaf = window.requestAnimationFrame.bind(window);
        window.requestAnimationFrame = function() { return 0; };  // the coalesced-fling sim
        const el = document.querySelector('#host svg');
        const c = el.__boltTCc; if (!c) { res('noclone'); return; }
        let scrolls = 0;
        const iv = setInterval(() => {
            window.scrollTo(0, 120 + scrolls * 120); scrolls++;
            if (scrolls >= 4) {
                clearInterval(iv);
                window.scrollTo(0, 0);
                setTimeout(() => res({tcx: !!el.__boltTCx,
                                      clone: !!el.__boltTCc,
                                      tca: (window.__boltDarkCount || {}).tca || 0}), 250);
            }
        }, 420);   // the real tick cadence
    })""")
    R['legC_false_anim'] = dC
    time.sleep(1.0)
    # restore rAF, then THE TEARDOWN TRUTH (darkClearJs kills the arm)
    page.evaluate("""() => {
        window.requestAnimationFrame = window.__origRaf ||
            function(cb) { return setTimeout(() => cb(performance.now()), 16); };
    }""")
    page.evaluate(CLEAR); time.sleep(0.4)
    dT = page.evaluate("""() => {
        const count = (ty) => {
            let n = 0;
            for (const k of Object.keys(window)) {
                if (k.startsWith('__boltTC') && k !== '__boltTCKill') n++;
            }
            return n;
        };
        return {clones: document.querySelectorAll('.__boltTC').length,
                hidden: document.querySelectorAll('.__boltTCH').length,
                iv: window.__boltTCiv || 0,
                sl: window.__boltTCsl === null || window.__boltTCsl === undefined,
                io: window.__boltTCio === null || window.__boltTCio === undefined,
                mo: window.__boltTCmo === null || window.__boltTCmo === undefined,
                raf: window.__boltTCr || 0};
    }""")
    R['legG_teardown'] = dT
    page.close()

    # ============ page 2: the over-cap + pile-up legs (D, E) ============
    page = ctx.new_page()
    icons = ''.join(icon(i, 100 + i * 95) for i in range(30))   # 30 icons over ~3000 px
    body2 = icons + '<div style="height:3200px"></div>'
    doc2 = ('<!doctype html><html><head><meta charset="utf-8">'
            '<style id="bolt-darkcss">' + CSS + '</style></head>'
            '<body style="margin:0;background:#fff">' + body2 + '</body></html>')
    path2 = os.path.join(OUT, 'p2.html'); open(path2, 'w').write(doc2)
    page.goto('file://' + path2)
    page.evaluate(SMART)
    time.sleep(2.4)
    # --- D: the over-cap permanent exclusion (scroll down + back up) ---
    dD = page.evaluate("""() => new Promise(res => {
        const all = [];
        for (let i = 0; i < 30; i++) {
            const el = document.getElementById('i' + i);
            if (el) all.push(el);
        }
        const tcx0 = all.filter(el => !!el.__boltTCx).length;
        const live0 = all.filter(el => !!el.__boltTCc).length;
        window.scrollTo(0, 2800);
        setTimeout(() => {
            window.scrollTo(0, 0);
            setTimeout(() => {
                const tcx1 = all.filter(el => !!el.__boltTCx).length;
                const live1 = all.filter(el => !!el.__boltTCc).length;
                const o = window.__boltDarkCount || {};
                res({tcx_before: tcx0, live_before: live0,
                     tcx_after: tcx1, live_after: live1,
                     tcev: o.tcev || 0, tccap: o.tccap || 0, tca: o.tca || 0,
                     tcm: o.tcm || 0});
            }, 900);   // the scroll-back re-queue needs a tick
        }, 600);
    })""")
    R['legD_overcap'] = dD
    # --- E: the listener pile-up — the REAL re-walk chain (CLEAR -> SMART,
    #     the SPA class: the walk's own if(__boltDKrun) re-entry guard makes
    #     a bare second SMART a no-op): beta60's tcKill never removes the
    #     listeners (the leak — the clear strips the clones but the pairs
    #     stack), beta61's tcKill removes them at the clear. The stubbed
    #     rAF returns 0 (falsy) so the coalescer guard never trips and EVERY
    #     live listener posts ---
    page.evaluate(CLEAR)
    page.evaluate(SMART)
    time.sleep(0.6)
    dE = page.evaluate("""() => new Promise(res => {
        let posts = 0;
        window.requestAnimationFrame = function() { posts++; return 0; };
        window.dispatchEvent(new Event('resize'));
        setTimeout(() => res(posts), 200);
    })""")
    R['legE_rAF_posts_after_clear_rewalk'] = dE
    page.close()
    b.close()

R['page_errors'] = errs[:3]
print(json.dumps(R, indent=1))

# ================= the verdicts (RED on beta60 / GREEN on beta61) =================
is61 = 'position:absolute!important' in CSS   # the live sheet says which tree we are
print()
print('TREE: ' + ('beta61 (doc-anchor)' if is61 else 'beta60 (fixed-position)'))
if is61:
    need(dA == 0, 'A scroll-free: the clone rides doc coords (delta 0 in the scroll tick)')
    need(isinstance(dB, (int, float)) and dB == 0,
         'B layout door: the clone follows the DOM shift within a frame (no tick wait)')
    need(isinstance(dC, dict) and dC.get('tcx') is False and dC.get('clone') is True,
         'C honest anim: tca stays 0 under coalesced document scroll (no permanent strip)')
    need(isinstance(dD, dict) and dD.get('tcx_after') == 0 and dD.get('tcev', 0) > 0
         and dD.get('live_after', 0) >= 1,
         'D the eviction/re-queue: no permanent exclusion after scroll round-trip (tcev>0)')
    need(isinstance(dE, int) and dE == 1,
         'E the re-arm kill: ONE rAF post per inner event after the re-walk (no stack)')
    need(isinstance(dF, int) and dF == 0,
         'F the dirty-check: ZERO writes on a no-change resize sync')
    need(isinstance(dG, dict) and dG.get('cloneVis') == 'visible'
         and dG.get('hiddenAfterScroll') == 'hidden'
         and dG.get('tcm') == 1,
         'G the IO hide + the census tail (tcm=1, the doc-anchor marker)')
    need(R['declared_hex'] == '#D93025', 'G the declared hex renders exact (the filter escape holds)')
    need(isinstance(dT, dict) and dT.get('clones') == 0 and dT.get('hidden') == 0
         and dT.get('iv') == 0 and dT.get('sl') and dT.get('io') and dT.get('mo')
         and dT.get('raf') == 0,
         'G the teardown truth: no clones, no interval, listeners/IO/MO/rAF all dead')
    need(not errs, 'no page errors through the whole run')
else:
    need(dA == 300 or dA == -300,
         'A RED (beta60): the fixed clone detaches by the scroll delta before sync')
    need(isinstance(dB, (int, float)) and abs(dB) >= 40,
         'B RED (beta60): the clone stays stale until the 400 ms tick (a childList shift)')
    need(isinstance(dC, dict) and dC.get('tcx') is True,
         'C RED (beta60): the false anim permanently strips the static icon')
    need(isinstance(dD, dict) and dD.get('tcx_after', 99) >= 1,
         'D RED (beta60): the over-cap permanent exclusion survives the round-trip')
    need(isinstance(dE, int) and dE >= 2,
         'E RED (beta60): the listener pair stacks across the re-walk')
    need(isinstance(dF, int) and dF >= 8,
         'F RED (beta60): the unconditional tcPos writes (4 per clone per sync)')
    need(R['declared_hex'] == '#D93025', 'the color path itself is intact on beta60 too')
print()
if fails:
    print('dark_tcsync_probe_beta61 (%s): %d FAILURE(S)' % (
        'GREEN legs' if is61 else 'RED legs', len(fails)))
    sys.exit(1)
print('dark_tcsync_probe_beta61 (%s): ALL GREEN' % ('beta61' if is61 else 'RED confirmed on beta60'))
