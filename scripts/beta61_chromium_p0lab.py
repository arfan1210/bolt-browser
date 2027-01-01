#!/usr/bin/env python3
# beta61 P0 LAB — THE DOC-ANCHOR PRE-FLIGHT (the brain's beta61 brief,
# MAINTAINER 0279777; chromium-1200, the REAL extracted darkFallbackCss
# sheet; the beta55 law: measure, never assume). The five legs:
#   (1) FILTER ESCAPE — an ABSOLUTE top-layer popover clone (the doc-
#       anchor's exact mechanism: position:absolute instead of fixed)
#       still escapes the root filter: the declared hex renders exact.
#   (2) THE SCROLL-FREE PROOF — with NO listeners + NO interval (the
#       sync machinery fully absent), the clone-vs-original offset
#       stays 0 across programmatic scroll steps: the absolute clone
#       scrolls WITH the content on the compositor, pixel-locked by
#       construction (the fixed-position corpse named).
#   (3) THE CB IDENTITY — under body{position:relative;margin:8px} and
#       body{transform:translateZ(0)}, where does the absolute top-layer
#       clone's containing block sit (the ICB at document origin vs
#       body's padding box)? Measures the exact correction tcPos needs.
#   (4) THE IO CLIP — IntersectionObserver(root=null, rootMargin=256px)
#       reports isIntersecting=false for an original clipped by an
#       ancestor inner scroller (the inner-clip float bug).
#   (5) THE PAGE-SCALE ALIGNMENT — under a pinch-zoom page-scale factor
#       the absolute clone stays glued to the original (document coords
#       scale together) while a fixed control clone drifts (the latent
#       beta55 bug the doc-anchor kills).
# If (1) or (2) FAILS: plan B = ONE absolute top-layer HOST popover
# carrying every clone as an absolute child (the brief's fallback).
import os, re, sys, json, time, io, base64
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/beta61p0lab'
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
text = open(SRC, encoding='utf-8').read()

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

CSS = extract('darkFallbackCss')
assert CSS, 'extraction failed'

# the doc-anchor TC variant: position:ABSOLUTE (everything else the
# beta55 shape — inset:auto beats a plain inline left/top, margin:0)
TC_ABS = ('.__boltTC{position:absolute!important;inset:auto!important;margin:0'
          '!important;padding:0!important;border:0!important;background:'
          'transparent!important;overflow:visible!important;pointer-events:'
          'none!important;}.__boltTC *{filter:none!important;}'
          '.__boltTC svg,.__boltTC img{display:block!important;}'
          '.__boltTCH{opacity:0!important;}')
SVG = ('<svg width="40" height="40" viewBox="0 0 40 40" '
       'xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" '
       'rx="8" fill="#282829"/><path d="M14 12 L30 20 L14 28 Z" '
       'fill="#D93025"/></svg>')

R = {}
def hx(p): return '#%02X%02X%02X' % p[:3]
def at(png, x, y): return hx(Image.open(png).convert('RGB').getpixel((x, y)))

def mkdoc(body_style, body, extra_css=''):
    return ('<!doctype html><html><head><meta charset="utf-8"><style>'
            + CSS + TC_ABS + extra_css + '</style></head><body style="'
            + body_style + '">' + body + '</body></html>')

# ---------- leg 1+2: plain body (no positioning) ----------
# originals at KNOWN document coords (absolute originals in a margin:0
# body), page tall enough to scroll 1200 px
BODY12 = ('<div id="out1" style="position:absolute;left:10px;top:500px">'
          + SVG + '</div>'
          '<div id="out2" style="position:absolute;left:200px;top:1500px">'
          + SVG + '</div>'
          '<div style="height:3000px"></div>')
doc12 = mkdoc('margin:0;background:#fff', BODY12)
p12 = os.path.join(OUT, 'leg12.html'); open(p12, 'w').write(doc12)

# ---------- leg 3: the CB identity ----------
BODY3 = ('<div id="out1" style="position:absolute;left:10px;top:500px">'
         + SVG + '</div><div style="height:3000px"></div>')
doc3a = mkdoc('position:relative;margin:8px;background:#fff', BODY3)
doc3b = mkdoc('transform:translateZ(0);margin:0;background:#fff', BODY3)

# ---------- leg 4: the IO clip ----------
BODY4 = ('<div id="sc" style="position:absolute;left:10px;top:50px;width:'
         '100px;height:100px;overflow:auto"><div style="height:1600px">'
         '<div id="in" style="position:absolute;top:1200px">' + SVG + '</div>'
         '</div></div>'
         '<div id="vis" style="position:absolute;left:200px;top:100px">'
         + SVG + '</div>'
         '<div style="height:3000px"></div>')
doc4 = mkdoc('margin:0;background:#fff', BODY4)

MK = """() => { window.mkabs = function(id) {
    const el = document.getElementById(id); const r = el.getBoundingClientRect();
    const c = document.createElement('div'); c.className='__boltTC';
    c.setAttribute('popover','manual');
    c.appendChild(el.cloneNode(true)); el.classList.add('__boltTCH');
    document.body.appendChild(c); c.showPopover(); el.__c = c;
    // THE DOC-ANCHOR WRITE: document coordinates, no listener anywhere
    const x = r.left + window.scrollX, y = r.top + window.scrollY;
    c.style.setProperty('left', x+'px','important');
    c.style.setProperty('top', y+'px','important');
    c.style.setProperty('width', r.width+'px','important');
    c.style.setProperty('height', r.height+'px','important');
    return {x:x, y:y};
}; }"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)

    # ===== legs 1+2 on the plain body =====
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:160]))
    page.goto('file://' + p12)
    page.evaluate(MK)
    page.evaluate("window.mkabs('out1'); window.mkabs('out2');")
    time.sleep(0.2)
    png = os.path.join(OUT, 'leg1.png'); page.screenshot(path=png)
    R['leg1_declared_hex'] = at(png, 30, 520)  # clone over out1 (doc 10,500; vp same at scroll 0)
    R['leg1_escapes_filter'] = R['leg1_declared_hex']
    # THE SCROLL-FREE PROOF: NO listener, NO interval — just scroll
    deltas = []
    for sy in (300, 700, 0, 900):
        page.evaluate(f"window.scrollTo(0,{sy})"); time.sleep(0.15)
        d = page.evaluate("""() => {
            const o = document.getElementById('out1').getBoundingClientRect().top;
            const c = document.getElementById('out1').__c.getBoundingClientRect().top;
            const o2 = document.getElementById('out2').getBoundingClientRect().top;
            const c2 = document.getElementById('out2').__c.getBoundingClientRect().top;
            return [Math.round(o-c), Math.round(o2-c2)];
        }""")
        deltas.append(d)
    R['leg2_scrollfree_deltas'] = deltas
    R['leg2_reads_during_scroll'] = 0  # nothing listens by construction
    # pixel proof after a scroll: clone over out2 (doc y 1500; at sy=900 vp y=600)
    png = os.path.join(OUT, 'leg2.png'); page.screenshot(path=png)
    R['leg2_hex_at_vp600'] = at(png, 220, 620)
    R['leg1_page_errors'] = errs[:3]
    page.close()

    # ===== leg 3: the CB identity under body{position:relative;margin:8px} =====
    p3a = os.path.join(OUT, 'leg3a.html'); open(p3a, 'w').write(doc3a)
    page = ctx.new_page(); page.goto('file://' + p3a)
    page.evaluate(MK)
    wrote = page.evaluate("window.mkabs('out1')")
    time.sleep(0.15)
    m = page.evaluate("""() => {
        const el = document.getElementById('out1');
        const c = el.__c;
        const cr = c.getBoundingClientRect();   // where the clone LANDED
        const er = el.getBoundingClientRect();
        const br = document.body.getBoundingClientRect();
        return {wrote_y: window.__wy||0, clone_y: Math.round(cr.top),
                orig_y: Math.round(er.top), body_y: Math.round(br.top),
                body_clientTop: document.body.clientTop,
                scrollY: window.scrollY};
    }""")
    R['leg3_relbody'] = m; R['leg3_relbody_wrote'] = wrote
    # the measured CB origin = wrote_y - clone_y (if 0 -> ICB at doc origin)
    R['leg3_relbody_cb_origin_y'] = wrote['y'] - m['clone_y'] if m else None
    R['leg3_relbody_clone_minus_orig'] = (m['clone_y'] - m['orig_y']) if m else None
    page.close()

    # ===== leg 3b: body{transform:translateZ(0)} =====
    p3b = os.path.join(OUT, 'leg3b.html'); open(p3b, 'w').write(doc3b)
    page = ctx.new_page(); page.goto('file://' + p3b)
    page.evaluate(MK)
    wrote = page.evaluate("window.mkabs('out1')")
    time.sleep(0.15)
    m = page.evaluate("""() => {
        const el = document.getElementById('out1');
        const c = el.__c;
        const cr = c.getBoundingClientRect();
        const er = el.getBoundingClientRect();
        return {clone_y: Math.round(cr.top), orig_y: Math.round(er.top),
                scrollY: window.scrollY};
    }""")
    R['leg3_transform_body'] = m; R['leg3_transform_body_wrote'] = wrote
    R['leg3_transform_cb_origin_y'] = wrote['y'] - m['clone_y'] if m else None
    R['leg3_transform_clone_minus_orig'] = (m['clone_y'] - m['orig_y']) if m else None
    page.close()

    # ===== leg 4: the IO clip =====
    p4 = os.path.join(OUT, 'leg4.html'); open(p4, 'w').write(doc4)
    page = ctx.new_page(); page.goto('file://' + p4)
    page.evaluate(MK)
    page.evaluate("window.mkabs('vis')")
    io = page.evaluate("""() => new Promise(res => {
        const seen = {};
        const ioe = new IntersectionObserver(function(es) {
            es.forEach(function(e){ seen[e.target.id] = e.isIntersecting; });
        }, {root: null, rootMargin: '256px'});
        ioe.observe(document.getElementById('in'));   // clipped by #sc
        ioe.observe(document.getElementById('vis'));  // in the viewport
        setTimeout(function(){ res(seen); }, 400);
    })""")
    R['leg4_io_clip'] = io
    # and a scrolled-into-view inner original flips true (the eviction
    # recovery channel works)
    page.evaluate("document.getElementById('sc').scrollTop=1150")
    io2 = page.evaluate("""() => new Promise(res => {
        const seen = {};
        const ioe = new IntersectionObserver(function(es) {
            es.forEach(function(e){ seen[e.target.id] = e.isIntersecting; });
        }, {root: null, rootMargin: '256px'});
        ioe.observe(document.getElementById('in'));
        setTimeout(function(){ res(seen); }, 400);
    })""")
    R['leg4_io_scrolled_in'] = io2
    page.close()

    # ===== leg 5: the page-scale alignment =====
    page = ctx.new_page(); page.goto('file://' + p12)
    page.evaluate(MK)
    page.evaluate("window.mkabs('out1')")
    # a FIXED control clone for contrast (the latent beta55 bug)
    page.evaluate("""() => {
        const el = document.getElementById('out2'); const r = el.getBoundingClientRect();
        const c = document.createElement('div'); c.className='__boltTC';
        c.setAttribute('popover','manual');
        c.appendChild(el.cloneNode(true));
        document.body.appendChild(c); c.showPopover(); el.__f = c;
        c.style.setProperty('position','fixed','important');
        c.style.setProperty('left', r.left+'px','important');
        c.style.setProperty('top', r.top+'px','important');
    }""")
    time.sleep(0.15)
    cdp = ctx.new_cdp_session(page)
    cdp.send('Emulation.setPageScaleFactor', {'pageScaleFactor': 1.5})
    time.sleep(0.3)
    m = page.evaluate("""() => {
        const o = document.getElementById('out2').getBoundingClientRect();
        const a = document.getElementById('out1').__c.getBoundingClientRect();
        const f = document.getElementById('out2').__f.getBoundingClientRect();
        return {abs_out1_clone_minus_orig: Math.round(document.getElementById('out1').getBoundingClientRect().top - document.getElementById('out1').__c.getBoundingClientRect().top),
                fixed_out2_clone_minus_orig: Math.round(o.top - f.top),
                visualScale: window.visualViewport && window.visualViewport.scale};
    }""")
    R['leg5_page_scale'] = m
    page.close()
    b.close()

print(json.dumps(R, indent=1))
ok = True
verdicts = []
# (1) filter escape: the declared #D93025-ish red must render (the exact
# rounded sRGB value the beta55 lab measured under this sheet)
hex1 = R['leg1_escapes_filter'] or ''
if hex1.upper() in ('#D93025', '#DA3025', '#D83025', '#D93125'):
    verdicts.append('LEG1 FILTER-ESCAPE: PASS (' + hex1 + ' — the declared hex renders exact under the root filter)')
else:
    ok = False
    verdicts.append('LEG1 FILTER-ESCAPE: FAIL (' + str(hex1) + ')')
# (2) scroll-free: every delta 0
d = R['leg2_scrollfree_deltas'] or []
if d and all(x == 0 and y == 0 for x, y in d):
    verdicts.append('LEG2 SCROLL-FREE: PASS (offset 0 at every scroll step, no listener, no interval)')
else:
    ok = False
    verdicts.append('LEG2 SCROLL-FREE: FAIL (' + str(d) + ') — PLAN B (host popover) required')
# (3) CB identity
cbo = R.get('leg3_relbody_cb_origin_y')
cbt = R.get('leg3_transform_cb_origin_y')
verdicts.append('LEG3 CB-IDENTITY: relbody CB-origin-y=' + str(cbo) + ' (clone-orig=' + str(R.get('leg3_relbody_clone_minus_orig')) + '); transform CB-origin-y=' + str(cbt) + ' (clone-orig=' + str(R.get('leg3_transform_clone_minus_orig')) + ')')
# (4) IO clip
io = R.get('leg4_io_clip') or {}
io2 = R.get('leg4_io_scrolled_in') or {}
if io.get('in') is False and io.get('vis') is True and io2.get('in') is True:
    verdicts.append('LEG4 IO-CLIP: PASS (clipped inner reports false, visible true, scrolled-in flips true)')
else:
    ok = False
    verdicts.append('LEG4 IO-CLIP: FAIL (' + str(io) + ' / ' + str(io2) + ')')
# (5) page-scale
ps = R.get('leg5_page_scale') or {}
if ps.get('abs_out1_clone_minus_orig') == 0 and abs(ps.get('fixed_out2_clone_minus_orig', 1)) > 0:
    verdicts.append('LEG5 PAGE-SCALE: PASS (absolute clone glued at scale 1.5; fixed control drifts ' + str(ps.get('fixed_out2_clone_minus_orig')) + ')')
else:
    ok = False
    verdicts.append('LEG5 PAGE-SCALE: FAIL (' + str(ps) + ')')
print()
for v in verdicts:
    print(v)
print()
print('P0 LAB ' + ('ALL PASS — the doc-anchor rides as briefed' if ok else 'HAS FAILURES — see verdicts above'))
sys.exit(0 if ok else 1)
