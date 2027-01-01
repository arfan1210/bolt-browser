#!/usr/bin/env python3
# LEG 5 — the page-scale alignment, visual truth (the earlier rect-based
# measurement was layout-space and scale-invariant — a wrong instrument;
# this one screenshots the scaled page): at page scale 1.5 the ABSOLUTE
# clone's triangle must land exactly where the layout math puts the
# original's content ((docX+22)*1.5, (docY+20)*1.5 for svg-local (22,20))
# — aligned by construction; a FIXED control clone written at the same
# original's viewport rect is compared for contrast.
import os, re, sys, time, json
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/beta61dec'
text = open(os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/media/MediaHook.java'), encoding='utf-8').read()
def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
CSS = extract('darkFallbackCss')
SVG = ('<svg width="40" height="40" viewBox="0 0 40 40" '
       'xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" '
       'rx="8" fill="#282829"/><path d="M14 12 L30 20 L14 28 Z" '
       'fill="#D93025"/></svg>')
BODY = ('<div id="o1" style="position:absolute;left:10px;top:200px">' + SVG + '</div>'
        '<div id="o2" style="position:absolute;left:100px;top:300px">' + SVG + '</div>'
        '<div style="height:3000px"></div>')
doc = ('<!doctype html><html><head><meta charset="utf-8"><style id="bolt-darkcss">'
       + CSS + '</style></head><body style="margin:0;background:#fff">' + BODY + '</body></html>')
path = os.path.join(OUT, 'scale.html'); open(path, 'w').write(doc)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
    page = ctx.new_page(); page.goto('file://' + path)
    # manual clones (sheet rules already ride the extracted CSS)
    page.evaluate("""() => {
        const mk = (id, mode) => {
            const el = document.getElementById(id);
            const r = el.getBoundingClientRect();
            const c = document.createElement('div'); c.className='__boltTC';
            c.setAttribute('popover','manual');
            c.appendChild(el.querySelector('svg').cloneNode(true));
            document.body.appendChild(c); c.showPopover();
            const x = mode === 'doc' ? r.left + window.scrollX : r.left;
            const y = mode === 'doc' ? r.top + window.scrollY : r.top;
            c.style.setProperty('left', x+'px','important');
            c.style.setProperty('top', y+'px','important');
            c.style.setProperty('width', r.width+'px','important');
            c.style.setProperty('height', r.height+'px','important');
            el.__c = c;
        };
        mk('o1','doc');   // the doc-anchor clone
        mk('o2','fixed');  // the fixed control (class rules ride the sheet:
                          // position:fixed!important — the inline left/top
                          // beats inset:auto per the beta55 law)
    }""")
    time.sleep(0.2)
    cdp = ctx.new_cdp_session(page)
    cdp.send('Emulation.setPageScaleFactor', {'pageScaleFactor': 1.5})
    time.sleep(0.3)
    png = os.path.join(OUT, 'scale.png'); page.screenshot(path=png)
    im = Image.open(png).convert('RGB')
    # expected visual spots under scale 1.5 (anchor = origin):
    # o1 triangle interior svg-local(22,20): (10+22, 200+20)*1.5 = (48, 330)
    # o2 triangle interior svg-local(22,20): (100+22, 300+20)*1.5 = (183, 480)
    abs_px = im.getpixel((48, 330))
    fix_px = im.getpixel((183, 480))
    # where do the red triangles actually appear?
    reds = [(x, y) for y in range(0, 800, 2) for x in range(0, 420, 2)
            if im.getpixel((x, y))[0] > 150 and im.getpixel((x, y))[1] < 90]
    print('abs@expected(48,330):', '#%02X%02X%02X' % abs_px[:3])
    print('fix@expected(183,480):', '#%02X%02X%02X' % fix_px[:3])
    print('red blobs found:', reds[:12])
    # the doc-anchor clone must sit at the exact computed visual spot
    ok = abs_px[0] > 150 and abs_px[1] < 90
    print('LEG5 PAGE-SCALE: ' + ('PASS — the absolute clone sits at the exact scaled document spot '
          '(aligned by construction)' if ok else 'FAIL'))
    b.close()
    sys.exit(0 if ok else 1)
