#!/usr/bin/env python3
# beta55 lab 5 — THE CONTAINING-BLOCK QUESTION, uncontaminated (lab4's
# scroll test ran its own scroll->sync listener, so it could not tell
# viewport-CB from html-CB). Here NO listener: set the clone from the
# original's VIEWPORT rect at scrollY=0, scroll, read the clone rect.
#   glued to the original   -> CB is html (document coords; the formula
#                               must add scrollX/Y)
#   stayed at (10,500) vp   -> CB is the viewport (the spec's root-filter
#                               exemption; the viewport formula is right)
# Then the inner-scroller case with the capture listener (the SPA shape).
import os, time, json
from playwright.sync_api import sync_playwright
OUT = '/tmp/beta55lab5'
os.makedirs(OUT, exist_ok=True)
SHEET = open('/tmp/beta55lab4/prod.css', encoding='utf-8').read()
TC_CSS = ('.__boltTC{position:fixed!important;inset:auto!important;margin:0'
          '!important;padding:0!important;border:0!important;background:'
          'transparent!important;overflow:visible!important;pointer-events:'
          'none!important;}.__boltTC *{filter:none!important;}'
          '.__boltTCH{opacity:0!important;}')
SVG = ('<svg width="40" height="40" viewBox="0 0 40 40" '
       'xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" '
       'fill="#D93025"/></svg>')
BODY = ('<div id="sc" style="position:absolute;left:10px;top:50px;width:100px;'
        'height:100px;overflow:auto"><div style="height:600px">'
        '<div id="in" style="position:absolute;top:300px">' + SVG + '</div></div></div>'
        '<div id="out" style="position:absolute;left:200px;top:1500px">' + SVG + '</div>')
doc = ('<!doctype html><html><head><meta charset="utf-8"><style>' + SHEET
       + TC_CSS + '</style></head><body style="margin:0;background:#fff;min-height:3000px">'
       + BODY + '</body></html>')
path = os.path.join(OUT, 'cb.html'); open(path, 'w').write(doc)
R = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
    p = ctx.new_page(); p.goto('file://' + path)
    p.evaluate("""() => { window.mk = function(id) {
        const el = document.getElementById(id); const r = el.getBoundingClientRect();
        const c = document.createElement('div'); c.className='__boltTC'; c.setAttribute('popover','manual');
        c.appendChild(el.cloneNode(true)); el.classList.add('__boltTCH');
        document.body.appendChild(c); c.showPopover(); el.__c = c;
        c.style.setProperty('left', r.left+'px','important'); c.style.setProperty('top', r.top+'px','important');
        c.style.setProperty('width', r.width+'px','important'); c.style.setProperty('height', r.height+'px','important');
    }; mk('out'); mk('in'); }""")
    time.sleep(0.2)
    R['vp0_out'] = p.evaluate("[document.getElementById('out').getBoundingClientRect().top, document.getElementById('out').__c.getBoundingClientRect().top]")
    p.evaluate("window.scrollTo(0,300)"); time.sleep(0.2)
    R['page_scrolled300_noListener'] = p.evaluate("[document.getElementById('out').getBoundingClientRect().top, document.getElementById('out').__c.getBoundingClientRect().top, scrollY]")
    p.evaluate("window.scrollTo(0,0)"); time.sleep(0.2)
    p.evaluate("document.getElementById('sc').scrollTop=200"); time.sleep(0.2)
    R['inner_scrolled200_noListener'] = p.evaluate("[document.getElementById('in').getBoundingClientRect().top, document.getElementById('in').__c.getBoundingClientRect().top, document.getElementById('sc').scrollTop]")
    # the capture listener shape
    p.evaluate("""() => { window.__boltTCsync = function(){ document.querySelectorAll('.__boltTCH').forEach(function(el){
        const r = el.getBoundingClientRect(); const c = el.__c;
        c.style.setProperty('left', r.left+'px','important'); c.style.setProperty('top', r.top+'px','important'); }); };
        window.addEventListener('scroll', function(){ if(window.__r) return; window.__r = requestAnimationFrame(function(){ window.__r=0; window.__boltTCsync(); }); }, true); }""")
    p.evaluate("document.getElementById('sc').scrollTop=100"); time.sleep(0.2)
    R['inner_scrolled100_withListener'] = p.evaluate("[document.getElementById('in').getBoundingClientRect().top, document.getElementById('in').__c.getBoundingClientRect().top]")
    p.evaluate("window.scrollTo(0,120)"); time.sleep(0.2)
    R['page_scrolled120_withListener'] = p.evaluate("[document.getElementById('out').getBoundingClientRect().top, document.getElementById('out').__c.getBoundingClientRect().top]")
    b.close()
print(json.dumps(R))
