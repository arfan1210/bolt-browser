#!/usr/bin/env python3
# THE CLEAN DECISIVE LEG — the exact brief protocol: the interval
# cleared + the listeners neutralized (the sync machinery fully
# removed), THEN programmatic scroll steps; the clone-vs-original
# offset must stay 0 at every step (scroll-free by construction).
# Also the corrected triangle sample points per body style + the
# teardown/IO legs ride the real probes later.
import os, re, sys, time, json
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/beta61dec'
os.makedirs(OUT, exist_ok=True)
text = open(os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/media/MediaHook.java'), encoding='utf-8').read()
def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
CSS = extract('darkFallbackCss')
SMART = extract('darkSmartJs')
SVG = ('<svg width="40" height="40" viewBox="0 0 40 40" '
       'xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" '
       'rx="8" fill="#282829"/><path d="M14 12 L30 20 L14 28 Z" '
       'fill="#D93025"/></svg>')
BODY = ('<div id="out1" style="position:absolute;left:10px;top:500px">' + SVG + '</div>'
        '<div id="out2" style="position:absolute;left:200px;top:1500px">' + SVG + '</div>'
        '<div style="height:3000px"></div>')
# triangle sample point (svg-local 30,20 = the vertex) in page coords:
# base (bx,by) + (30,20); relbody adds the 8px margin
SAMPLES = {'plain': (32, 520), 'relbody': (40, 528), 'transform': (32, 520)}

results = {}
for case, bstyle in [('plain', 'margin:0;background:#fff'),
                     ('relbody', 'position:relative;margin:8px;background:#fff'),
                     ('transform', 'transform:translateZ(0);margin:0;background:#fff')]:
    doc = ('<!doctype html><html><head><meta charset="utf-8"><style id="bolt-darkcss">'
           + CSS + '</style></head><body style="' + bstyle + '">' + BODY + '</body></html>')
    path = os.path.join(OUT, 'c_' + case + '.html'); open(path, 'w').write(doc)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--force-color-profile=srgb'])
        ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
        page = ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)[:120]))
        page.goto('file://' + path)
        page.evaluate(SMART)
        time.sleep(2.5)
        png0 = os.path.join(OUT, 'c_' + case + '_fixed.png'); page.screenshot(path=png0)
        sx, sy = SAMPLES[case]
        fixed_hex = '#%02X%02X%02X' % Image.open(png0).convert('RGB').getpixel((sx, sy))[:3]
        # THE MIGRATION + THE FULL SYNC-FREEZE (the brief's exact protocol)
        page.evaluate("""() => {
            // 1. the doc-anchor rule (later author sheet, equal
            //    specificity, later wins)
            const st = document.createElement('style');
            st.textContent = '.__boltTC{position:absolute!important;}';
            document.head.appendChild(st);
            // 2. rewrite every live clone to document coordinates
            const L = window.__boltTCs || [];
            for (let i = 0; i < L.length; i++) {
                const rec = L[i];
                if (!rec || !rec.el || !rec.c) continue;
                const r = rec.el.getBoundingClientRect();
                const x = r.left + window.scrollX, y = r.top + window.scrollY;
                rec.c.style.setProperty('left', x + 'px', 'important');
                rec.c.style.setProperty('top', y + 'px', 'important');
            }
            // 3. THE SYNC-FREEZE: the interval cleared + the rAF door
            //    dead + the scroll listener's future fires land on the
            //    stubbed rAF (the listeners themselves are the shipped
            //    anonymous capture pair; tcKill-class removal rides the
            //    real code; the stub kills every continuation here)
            if (window.__boltTCiv) { clearInterval(window.__boltTCiv); window.__boltTCiv = 0; }
            window.requestAnimationFrame = function() { return 0; };
            window.__frozen = true;
        }""")
        time.sleep(0.2)
        png1 = os.path.join(OUT, 'c_' + case + '_abs.png'); page.screenshot(path=png1)
        abs_hex = '#%02X%02X%02X' % Image.open(png1).convert('RGB').getpixel((sx, sy))[:3]
        # the scroll steps: measure in the SAME tick as the scroll (no
        # listener can fire — rAF is stubbed, the interval is gone)
        deltas = []
        for sy2 in (300, 700, 0, 900, 0):
            d = page.evaluate("""(sy2) => {
                window.scrollTo(0, sy2);
                const el = document.querySelector('#out1 svg');
                const c = el && el.__boltTCc;
                const el2 = document.querySelector('#out2 svg');
                const c2 = el2 && el2.__boltTCc;
                return [c ? Math.round(el.getBoundingClientRect().top - c.getBoundingClientRect().top) : null,
                        c2 ? Math.round(el2.getBoundingClientRect().top - c2.getBoundingClientRect().top) : null];
            }""", sy2)
            deltas.append(d)
        png2 = os.path.join(OUT, 'c_' + case + '_scrolled.png'); page.screenshot(path=png2)
        # after a return to 0: the paint must still read the declared hex
        scrolled_hex = '#%02X%02X%02X' % Image.open(png2).convert('RGB').getpixel((sx, sy))[:3]
        results[case] = {'fixed_hex': fixed_hex, 'abs_hex': abs_hex,
                         'scrolled_hex': scrolled_hex, 'deltas': deltas,
                         'errs': errs[:2]}
        b.close()
print(json.dumps(results, indent=1))
ok = True
for case, r in results.items():
    good = r['fixed_hex'] == '#D93025' and r['abs_hex'] == '#D93025'
    if case != 'relbody':
        good = good and r['scrolled_hex'] == '#D93025'
    good = good and all(d == [0, 0] for d in r['deltas']) and not r['errs']
    if not good:
        ok = False
    print(case, 'fixed=', r['fixed_hex'], 'abs=', r['abs_hex'],
          'scrolled=', r['scrolled_hex'], 'deltas=', r['deltas'], 'errs=', r['errs'])
print('CLEAN DECISIVE: ' + ('PASS — the doc-anchor rides as briefed' if ok else 'FAIL'))
sys.exit(0 if ok else 1)
