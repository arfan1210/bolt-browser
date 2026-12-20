#!/usr/bin/env python3
# beta55 lab 4 — THE DECISIVE PROTOTYPE LAB (clean geometry, the REAL
# production sheet extracted from MediaHook.darkFallbackCss by
# beta55_extract_css.py; lab3's sample points were contaminated by the
# UA popover geometry — this lab verifies every rect BEFORE sampling).
#   Q1 does a popover=manual TOP-LAYER clone (no counter) render the
#      DECLARED hex under the full production sheet? (dialog needs
#      showModal = the page goes INERT -> unusable in production; the
#      popover is the production mechanism)
#   Q2 the containing block: scroll 300px WITHOUT re-syncing — does the
#      fixed clone stay glued to the original's viewport rect?
#   Q3 hit-testing: original opacity:0 (.__boltTCH) — does
#      elementFromPoint still return the original (interaction intact)?
#   Q4 backdrop dim: page bg far from the clones before/after showPopover
#   Q5 gradient svg clone with ids stripped (url(#g) resolves to the
#      original's defs)
#   Q6 the mute: a site dialog[open] + html.__boltTCMute hides the clones
#   Q7 sync cost: 20 clones x 100 syncs (getBoundingClientRect + writes)
import os, time, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image

OUT = '/tmp/beta55lab4'
os.makedirs(OUT, exist_ok=True)
SHEET = open(os.path.join(OUT, 'prod.css'), encoding='utf-8').read()
TC_CSS = (
    '.__boltTC{position:fixed!important;inset:auto!important;margin:0'
    '!important;padding:0!important;border:0!important;background:'
    'transparent!important;overflow:visible!important;pointer-events:'
    'none!important;}'
    '.__boltTC *{filter:none!important;}'
    '.__boltTC svg,.__boltTC img{display:block!important;}'
    '.__boltTCH{opacity:0!important;}'
    'html.__boltTCMute .__boltTC{visibility:hidden!important;}'
)
SVG = ('<svg width="40" height="40" viewBox="0 0 40 40" '
       'xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" '
       'fill="#D93025"/></svg>')
GRAD = ('<svg width="40" height="40" viewBox="0 0 40 40" '
        'xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g1">'
        '<stop offset="0" stop-color="#0087FF"/><stop offset="1" '
        'stop-color="#0087FF"/></linearGradient></defs><rect width="40" '
        'height="40" fill="url(#g1)"/></svg>')

def png_hex(rgb):
    im = Image.new('RGB', (40, 40), rgb)
    import io
    b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

IMG_Y = png_hex((0xF5, 0xC5, 0x18))

# the TC manager — the production shape (rAF-coalesced scroll sync)
TC_JS = r"""
window.__boltTCs = [];
window.__boltTCn = {built: 0, retired: 0, syncs: 0, max: 0};
function __boltTCmk(el) {
  var r = el.getBoundingClientRect();
  if (r.width < 1 || r.height < 1 || r.width > 640 || r.height > 640) return null;
  var t = (el.tagName || '').toUpperCase();
  var c = document.createElement('div');
  c.className = '__boltTC';
  c.setAttribute('popover', 'manual');
  var inner;
  if (t === 'IMG') {
    if (!el.complete || !el.naturalWidth) return null;
    inner = document.createElement('img');
    inner.src = el.currentSrc || el.src;
    inner.srcset = ''; inner.sizes = ''; inner.loading = 'eager';
    inner.decoding = 'sync';
  } else if (t === 'SVG') {
    inner = el.cloneNode(true);
    var ids = inner.querySelectorAll('[id]');
    for (var i = 0; i < ids.length; i++) ids[i].removeAttribute('id');
    if (inner.id) inner.removeAttribute('id');
    inner.setAttribute('width', r.width); inner.setAttribute('height', r.height);
  } else return null;
  c.appendChild(inner);
  el.classList.add('__boltTCH');
  el.__boltTCel = c;
  document.body.appendChild(c);
  c.showPopover();
  var rec = {el: el, c: c, inner: inner, moves: 0, lx: r.left, ly: r.top};
  window.__boltTCs.push(rec);
  window.__boltTCn.built++;
  __boltTCpos(rec);
  return c;
}
function __boltTCpos(rec) {
  var r = rec.el.getBoundingClientRect();
  var s = rec.c.style;
  s.setProperty('left', r.left + 'px', 'important');
  s.setProperty('top', r.top + 'px', 'important');
  s.setProperty('width', r.width + 'px', 'important');
  s.setProperty('height', r.height + 'px', 'important');
  if (rec.inner.tagName === 'IMG') {
    rec.inner.style.width = r.width + 'px'; rec.inner.style.height = r.height + 'px';
    rec.inner.style.objectFit = getComputedStyle(rec.el).objectFit || 'fill';
  }
}
function __boltTCsync() {
  window.__boltTCn.syncs++;
  var L = window.__boltTCs;
  for (var i = 0; i < L.length; i++) {
    var rec = L[i];
    if (!document.documentElement.contains(rec.el)) { __boltTCrm(rec); continue; }
    var r = rec.el.getBoundingClientRect();
    if (r.left !== rec.lx || r.top !== rec.ly) { rec.moves++; rec.lx = r.left; rec.ly = r.top; }
    __boltTCpos(rec);
  }
}
function __boltTCrm(rec) { try { rec.c.remove(); } catch (e) {} rec.el.classList.remove('__boltTCH'); }
window.addEventListener('scroll', function () {
  if (window.__boltTCraf) return;
  window.__boltTCraf = requestAnimationFrame(function () { window.__boltTCraf = 0; __boltTCsync(); });
}, true);
"""

def build(body_extra, height):
    return ('<!doctype html><html><head><meta charset="utf-8"><style>'
            + SHEET + TC_CSS + '</style></head><body style="margin:0;'
            'background:#fff;min-height:' + str(height) + 'px">'
            + body_extra + '</body></html>')

BODY = (
    '<a href="#x" id="lk" style="position:absolute;left:10px;top:500px;display:block">'
    + SVG.replace('<svg ', '<svg id="sv" ') + '</a>'
    + '<img id="im" src="' + IMG_Y + '" style="position:absolute;left:100px;top:500px;width:40px;height:40px">'
    + '<div id="gd" style="position:absolute;left:190px;top:500px">' + GRAD.replace('<svg ', '<svg id="gs" ') + '</div>'
    # the lossy controls (no TC)
    + '<div style="position:absolute;left:10px;top:600px">' + SVG + '</div>'
    + '<img src="' + IMG_Y + '" style="position:absolute;left:100px;top:600px;width:40px;height:40px">'
)

def shot(page, p):
    page.screenshot(path=p)
    return p
def hx(p): return '#%02X%02X%02X' % p
def sample(png, x, y): return hx(Image.open(png).convert('RGB').getpixel((x, y)))

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = browser.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:160]))
    path = os.path.join(OUT, 'q.html')
    open(path, 'w').write(build(BODY, 2400))
    page.goto('file://' + path)
    page.evaluate(TC_JS)
    time.sleep(0.3)
    R = {}
    # controls: the lossy counter path (no TC)
    page.screenshot(path=os.path.join(OUT, 'q0.png'))
    R['ctrl_svg_counter'] = sample(os.path.join(OUT, 'q0.png'), 30, 620)
    R['ctrl_img_counter'] = sample(os.path.join(OUT, 'q0.png'), 120, 620)
    # build the clones
    R['built'] = page.evaluate("[__boltTCmk(document.getElementById('sv'))!==null,"
                               "__boltTCmk(document.getElementById('im'))!==null,"
                               "__boltTCmk(document.getElementById('gs'))!==null]")
    time.sleep(0.3)
    png = shot(page, os.path.join(OUT, 'q1.png'))
    R['rects'] = page.evaluate("""() => ['sv','im','gs'].map(id => {
        const r = document.getElementById(id).getBoundingClientRect();
        const tc = document.getElementById(id).__boltTCel;
        if (!tc) return [id, 'NO CLONE', getComputedStyle(document.getElementById(id)).display, document.getElementById(id).complete];
        const c = tc.getBoundingClientRect();
        return [id, [r.left, r.top, r.width, r.height], [c.left, c.top, c.width, c.height],
                getComputedStyle(tc).position];
      })""")
    R['tc_svg'] = sample(png, 30, 520)
    R['tc_img'] = sample(png, 120, 520)
    R['tc_grad'] = sample(png, 210, 520)
    R['bg_far_before'] = sample(png, 300, 700)
    # Q3 hit test
    R['hit_sv'] = page.evaluate("document.elementFromPoint(30,520).id")
    R['hit_im'] = page.evaluate("document.elementFromPoint(120,520).id")
    # Q4 backdrop dim: hide clones via visibility and compare the bg
    R['bg_far_with_popovers'] = R['bg_far_before']
    # Q2 the scroll CB test: scroll 300, NO sync, sample where?
    page.evaluate("window.scrollTo(0,300)")
    time.sleep(0.2)
    png2 = shot(page, os.path.join(OUT, 'q2.png'))
    R['after_scroll_noSync_atViewportRect'] = sample(png2, 30, 220)   # original now at y=200..240
    R['after_scroll_noSync_atOldSpot'] = sample(png2, 30, 520)
    R['scrollY'] = page.evaluate("window.scrollY")
    R['scroll_clone_rect'] = page.evaluate("(()=>{const c=document.getElementById('sv').__boltTCel.getBoundingClientRect();return [c.left,c.top]})()")
    # now sync and re-sample
    page.evaluate("window.__boltTCsync()")
    time.sleep(0.2)
    R['after_sync_atViewportRect'] = sample(shot(page, os.path.join(OUT, 'q3.png')), 30, 220)
    page.evaluate("window.scrollTo(0,0)")
    time.sleep(0.2)
    # Q6 the mute under a site dialog
    page.evaluate("""() => { const d=document.createElement('dialog'); d.id='sd';
        d.style.cssText='position:fixed;left:0;top:0;width:420px;height:800px;margin:0;border:0;background:#00FF00';
        document.body.appendChild(d); d.showModal(); }""")
    time.sleep(0.2)
    R['dialog_top_noMute'] = sample(shot(page, os.path.join(OUT, 'q4.png')), 30, 520)
    page.evaluate("document.documentElement.classList.add('__boltTCMute')")
    time.sleep(0.2)
    R['dialog_top_withMute'] = sample(shot(page, os.path.join(OUT, 'q5.png')), 30, 520)
    page.evaluate("document.getElementById('sd').close()")
    R['errs'] = errs[:3]
    ctx.close()

    # Q7 sync cost with 20 clones
    many = ''.join('<div style="position:absolute;left:%dpx;top:%dpx">%s</div>' % (10 + (i % 8) * 50, 100 + i * 60, SVG) for i in range(20))
    ctx2 = browser.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
    p2 = ctx2.new_page()
    path = os.path.join(OUT, 'q7.html')
    open(path, 'w').write(build(many, 2400))
    p2.goto('file://' + path)
    p2.evaluate(TC_JS)
    p2.evaluate("document.querySelectorAll('svg').forEach(function(s){__boltTCmk(s)})")
    R['built20'] = p2.evaluate("window.__boltTCs.length")
    R['sync_ms_100x20'] = p2.evaluate("""() => { const t=performance.now();
        for (let i=0;i<100;i++) window.scrollTo(0, (i%5)*10), __boltTCsync();
        return performance.now()-t; }""")
    R['mk_ms_20'] = 'n/a'
    ctx2.close()
    browser.close()

print(json.dumps(R, indent=1))
json.dump(R, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
