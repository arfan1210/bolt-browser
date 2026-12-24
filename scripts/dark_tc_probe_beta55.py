#!/usr/bin/env python3
# dark_tc_probe_beta55.py — THE TRUE-COLOR ARM PROBE (the REAL extracted
# darkSmartJs + the REAL darkFallbackCss + the REAL darkClearJs running
# in a real Chromium, playwright chromium-1200; the lab measured the
# mechanism, this probe measures the SHIPPED code). RED on the pristine
# beta54 tree (no TC arm: the counter loss #C04338 / #E5B671, no clones,
# no census) / GREEN on the beta55 tree. Cases:
#   1  inline svg with a vivid child (the YouTube favicon class, cp)  -> declared hex
#   2  img data:image/svg+xml colorful (pr)                           -> declared hex
#   3  img data:image/png (dur — the raster-data brand logo)          -> declared hex
#   4  a CSS-animated logo (self-moving, no scroll)                   -> retired (tca>=1), original visible again
#   5  an 800 px photo                                               -> NOT cloned (over the 640 cap)
#   6  page scroll 300 px                                            -> the clone stays glued
#   7  the site dialog mute: dialog[open] -> html.__boltTCMute        -> clone hidden, then restored
#   8  darkClearJs teardown                                          -> 0 clones, no .__boltTCH, no __boltTCiv
#   9  the census tcb/tcr/tca/tcf/tccap/tcs read back; tcf must be 0 (popover supported)
#  10  no page errors during the whole run
import os, re, sys, json, time, base64, io, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/beta55probe'
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
text = open(SRC, encoding='utf-8').read()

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
if not (CSS and SMART and CLEAR):
    print('FAIL: extraction'); sys.exit(2)

def png_data_uri(rgb):
    im = Image.new('RGB', (40, 40), rgb); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

SVG_CP = ('<svg width="40" height="40" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg">'
          '<rect width="40" height="40" rx="8" fill="#282829"/><path d="M14 12 L30 20 L14 28 Z" fill="#D93025"/></svg>')
SVG_PR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">'
          '<rect width="40" height="40" fill="#F5C518"/></svg>')
PR_URI = 'data:image/svg+xml;base64,' + base64.b64encode(SVG_PR.encode()).decode()
PNG_URI = png_data_uri((0x00, 0x87, 0xFF))

BODY = (
    '<a href="#x" id="lk" style="position:absolute;left:10px;top:120px;display:block">' + SVG_CP.replace('<svg ', '<svg id="cp" ') + '</a>'
    + '<img id="pr" src="' + PR_URI + '" style="position:absolute;left:100px;top:120px;width:40px;height:40px">'
    + '<img id="dur" src="' + PNG_URI + '" style="position:absolute;left:190px;top:120px;width:40px;height:40px">'
    + '<div id="anw" style="position:absolute;left:280px;top:120px;animation:bb 1s linear infinite alternate">'
    + SVG_CP.replace('<svg ', '<svg id="an" ') + '</div>'
    + '<img id="big" src="' + PNG_URI + '" style="position:absolute;left:10px;top:400px;width:800px;height:500px">'
    + '<img id="pr2" src="' + PR_URI + '" style="position:absolute;left:100px;top:700px;width:40px;height:40px">'
    + '<div style="height:2400px"></div>'
)
doc = ('<!doctype html><html><head><meta charset="utf-8"><style id="bolt-darkcss">' + CSS + '</style>'
       '<style>@keyframes bb{from{transform:translateY(0)}to{transform:translateY(30px)}}</style></head>'
       '<body style="margin:0;background:#fff">' + BODY + '</body></html>')
path = os.path.join(OUT, 'page.html'); open(path, 'w').write(doc)

R = {}; fails = []
def need(c, what):
    (R.setdefault('ok', []) if c else fails).append(what)
def hx(p): return '#%02X%02X%02X' % p
def shot(page, name):
    p = os.path.join(OUT, name + '.png'); page.screenshot(path=p); return p
def at(png, x, y): return hx(Image.open(png).convert('RGB').getpixel((x, y)))

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 420, 'height': 800}, device_scale_factor=1)
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:160]))
    page.goto('file://' + path); time.sleep(0.3)
    R['counter_before_walk_cp'] = at(shot(page, 'p0'), 30, 140)
    R['counter_before_walk_pr'] = at(os.path.join(OUT, 'p0.png'), 120, 140)
    page.evaluate(SMART)
    time.sleep(4.0)   # the chunked walk + the first ticks
    R['census'] = page.evaluate("JSON.stringify(window.__boltDarkCount||{})")
    R['clones'] = page.evaluate("document.querySelectorAll('.__boltTC').length")
    R['hidden'] = page.evaluate("document.querySelectorAll('.__boltTCH').length")
    png = shot(page, 'p1')
    R['cp_red'] = at(png, 30, 140)   # the red path vertex (svg-local 20,20)
    R['pr'] = at(png, 120, 140)
    R['dur'] = at(png, 210, 140)
    R['an_reverted'] = page.evaluate("!!document.getElementById('an').__boltTCx")
    R['an_visible_again'] = page.evaluate("getComputedStyle(document.getElementById('an')).opacity")
    R['big_cloned'] = page.evaluate("!!document.getElementById('big').__boltTCc")
    R['hit_cp_link'] = page.evaluate("(function(){var e=document.elementFromPoint(30,140);return e?(e.id||e.tagName):'none'})()")
    R['hit_pr'] = page.evaluate("(function(){var e=document.elementFromPoint(120,140);return e?(e.id||e.tagName):'none'})()")
    # 6 scroll glue
    page.evaluate("window.scrollTo(0,300)"); time.sleep(0.3)
    R['scroll_glue'] = page.evaluate("JSON.stringify([document.getElementById('pr2').getBoundingClientRect().top, document.getElementById('pr2').__boltTCc?document.getElementById('pr2').__boltTCc.getBoundingClientRect().top:-9999])")
    shot(page, 'p2'); R['pr_after_scroll'] = at(os.path.join(OUT, 'p2.png'), 120, 420)  # pr2 doc top 700 -> viewport 400 -> center 420
    page.evaluate("window.scrollTo(0,0)"); time.sleep(0.3)
    # 7 dialog mute
    page.evaluate("var d=document.createElement('dialog');d.style.cssText='position:fixed;left:0;top:0;width:420px;height:800px;margin:0;border:0;background:#00FF00';document.body.appendChild(d);d.showModal()")
    time.sleep(0.6)
    R['mute_on'] = page.evaluate("document.documentElement.classList.contains('__boltTCMute')")
    R['mute_vis'] = page.evaluate("document.getElementById('pr').__boltTCc?getComputedStyle(document.getElementById('pr').__boltTCc).visibility:'none'")
    R['dialog_above'] = at(shot(page, 'p3'), 120, 140)
    page.evaluate("document.querySelector('dialog').close()"); time.sleep(0.6)
    R['mute_off'] = page.evaluate("!document.documentElement.classList.contains('__boltTCMute')")
    R['after_dialog_pr'] = at(shot(page, 'p4'), 120, 140)
    # 8 teardown
    page.evaluate(CLEAR); time.sleep(0.5)
    R['teardown_clones'] = page.evaluate("document.querySelectorAll('.__boltTC').length")
    R['teardown_hidden'] = page.evaluate("document.querySelectorAll('.__boltTCH').length")
    R['teardown_iv'] = page.evaluate("window.__boltTCiv||0")
    R['teardown_c'] = page.evaluate("JSON.stringify([document.getElementById('pr').getBoundingClientRect().top, document.getElementById('pr').style.opacity])")
    R['errs'] = errs[:4]
    b.close()

import json as _j
c = _j.loads(R['census']) if R['census'].startswith('{') else {}
# v1.4.37-beta60 re-point (2026-12-21): the control re-pointed under the grey-floor k (0.8/1.25 — the counter-path loss value; the clones stay lossless)
need(R['counter_before_walk_cp'] == '#AD5045', 'control: counter path before the walk is the loss class (read %s)' % R['counter_before_walk_cp'])
need(R['clones'] == 4, 'exactly 4 clones (cp/pr/dur/pr2; the animated one retires; no clones of clones) (got %s)' % R['clones'])
need(R['cp_red'] == '#D93025', 'cp clone renders the declared #D93025 (got %s)' % R['cp_red'])
need(R['pr'] == '#F5C518', 'pr clone renders the declared #F5C518 (got %s)' % R['pr'])
need(R['dur'] == '#0087FF', 'dur clone renders the declared #0087FF (got %s)' % R['dur'])
need(R['an_reverted'] is True, 'the animated logo is retired (tca class) (got %s)' % R['an_reverted'])
need(R['an_visible_again'] == '1', 'the animated original is visible again after the retire (opacity %s)' % R['an_visible_again'])
need(R['big_cloned'] is False, 'the 800px photo is NOT cloned (got %s)' % R['big_cloned'])
need(R['hit_cp_link'] in ('lk', 'cp', 'path', 'rect', 'svg'), 'hit-test on the cp clone lands on the original/link (got %s)' % R['hit_cp_link'])
need(R['hit_pr'] == 'pr', 'hit-test on the pr clone lands on the original img (got %s)' % R['hit_pr'])
sg = _j.loads(R['scroll_glue']); need(abs(sg[0] - sg[1]) < 0.6, 'scroll glue: original vs clone top %s' % sg)
need(R['pr_after_scroll'] == '#F5C518', 'after scroll the clone still reads #F5C518 (got %s)' % R['pr_after_scroll'])
need(R['mute_on'] is True and R['mute_vis'] == 'hidden', 'dialog[open] mutes the clones (mute %s vis %s)' % (R['mute_on'], R['mute_vis']))
need(R['dialog_above'] == '#00FF00', 'the site dialog paints above (got %s)' % R['dialog_above'])
need(R['mute_off'] is True and R['after_dialog_pr'] == '#F5C518', 'after dialog close the clone restores (%s %s)' % (R['mute_off'], R['after_dialog_pr']))
need(R['teardown_clones'] == 0 and R['teardown_hidden'] == 0 and R['teardown_iv'] == 0, 'darkClearJs tears the arm down (%s %s %s)' % (R['teardown_clones'], R['teardown_hidden'], R['teardown_iv']))
need(c.get('tcf', 0) == 0, 'tcf=0 (popover supported) (census %s)' % R['census'])
need(c.get('tca', 0) >= 1 and c.get('tcb', 0) == 5 and c.get('tccap', 0) == 0, 'census tcb=5 (4 live + the retired animated) tca>=1 tccap=0 (%s)' % R['census'])
need(not errs, 'no page errors (%s)' % errs[:2])
print(json.dumps(R, indent=1, default=str))
print()
if fails:
    print('FAILURES (%d):' % len(fails))
    for f in fails: print('  - ' + f)
    sys.exit(1)
print('dark_tc_probe_beta55: ALL GREEN (%s)' % TREE)
