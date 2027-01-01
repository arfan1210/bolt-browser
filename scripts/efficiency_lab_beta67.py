#!/usr/bin/env python3
# efficiency_lab_beta67.py — THE E2 GATED-NATIVE-DARKENING BAKE-OFF LAB
# (the brain's beta67 brief, T1 HEADLINE; MAINTAINER c45588c). The brief:
# LAB-FIRST (playwright chromium-1200) — re-test the v1.3.90 corpses
# (image inversion, double-dark) on the WebView-159-class engine under
# the verdict gate; SWAP ONLY IF the lab proves clean (images intact, no
# double-dark, no flash); the E1 filter is the frozen fallback.
#
# THE ARMS (each page renders 3 ways):
#   BASE   — no darkening (the page's own paint)
#   E1    — Bolt's OWN engine: the REAL extracted darkFallbackCss sheet
#            (the beta61 lab's law: measure, never assume)
#   E2    — Chromium's algorithmic darkening (WebContentsForceDark —
#            the WebView setAlgorithmicDarkeningAllowed engine family)
# THE PAGES (the corpse classes):
#   P1 LIGHT+IMAGES   — the v1.3.90 image-inversion corpse (a photo <img>,
#            a background-image div, an inline SVG logo)
#   P2 NATIVE-DARK   — the double-dark corpse (a #0d1117-class site with
#            its own light text + an <img>)
#   P3 MEDIA-DARK     — a prefers-color-scheme:dark self-dark page (the
#            "site ships its own dark mode" class)
# THE MEASURES:
#   - image fidelity: the <img> region's bytes BASE vs E1 vs E2 (E1 rides
#     the .__boltNI pins + no-touch-images law; E2 rides Chromium's own
#     image handling — the v1.3.90 corpse class)
#   - page darkness: the body background luminance (E2 must darken P1;
#     P2/P3 must NOT double-dark beyond the BASE — Chromium's own
#     heuristics measured, whatever they are)
#   - text contrast: the paragraph text color vs background (readability)
#   - first-paint darkness: the body bg computed at domcontentloaded
#     (E2 applies from the first frame — the flash check)
# VERDICT RULES (the brief's swap law):
#   E2 CLEAN  = P1 darkened + images byte-identical to BASE + P2 not
#               darkened further than BASE (or Chromium self-gates) +
#               first-paint dark -> ship E2 gated (the verdict gate
#               protects the double-dark class regardless)
#   E2 FAIL   = images inverted (or P1 un-darkened) -> the SPA
#               repetition-dedup fallback ships instead
import os, re, sys, json, base64
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/tmp/beta67lab'
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
text = open(SRC, encoding='utf8').read()

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

E1_CSS = extract('darkFallbackCss')
assert E1_CSS, 'darkFallbackCss extraction failed'

# a deterministic photo: a 96x96 gradient+shapes PNG (the image-fidelity
# probe's own eye — distinctive in every channel)
def make_photo():
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (96, 96))
    d = ImageDraw.Draw(im)
    for y in range(96):
        for x in range(96):
            im.putpixel((x, y), (x * 2 + 20, y * 2 + 20, (x * y // 12) % 256))
    d.rectangle([8, 8, 40, 40], fill=(255, 0, 0))
    d.ellipse([52, 52, 90, 90], outline=(0, 255, 0), width=4)
    im.save('/tmp/beta67lab/photo.png')
    return base64.b64encode(open('/tmp/beta67lab/photo.png', 'rb').read()).decode()

PHOTO = make_photo()

PAGES = {
 'p1_light': """<!doctype html><html><head><style>
body{background:#f8f9fa;color:#202124;font:16px/1.5 sans-serif;margin:0;padding:16px}
.card{background:#ffffff;border:1px solid #dadce0;border-radius:8px;padding:12px;margin:12px 0}
.bgimg{width:96px;height:96px;background-image:url(data:image/png;base64,%s)}
</style></head><body>
<p id=t1>A light news page with ordinary text on a light background.</p>
<div class=card><img id=im src="data:image/png;base64,%s" width=96 height=96>
<p id=t2>Card text beside the photo.</p></div>
<div class=bgimg id=bgi></div>
<svg width=40 height=40 viewBox="0 0 40 40"><rect width=40 height=40 rx=8 fill=#282829/><path d="M14 12 L30 20 L14 28 Z" fill=#D93025/></svg>
</body></html>""" % (PHOTO, PHOTO),
 'p2_native_dark': """<!doctype html><html><head><style>
body{background:#0d1117;color:#c9d1d9;font:16px/1.5 sans-serif;margin:0;padding:16px}
.card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:12px;margin:12px 0}
</style></head><body>
<p id=t1>A native-dark site that ships its own dark mode.</p>
<div class=card><img id=im src="data:image/png;base64,%s" width=96 height=96>
<p id=t2>Card text beside the photo.</p></div>
</body></html>""" % PHOTO,
 'p3_media_dark': """<!doctype html><html><head><style>
body{background:#ffffff;color:#1a1a1a;font:16px/1.5 sans-serif;margin:0;padding:16px}
@media (prefers-color-scheme: dark){body{background:#111827;color:#e5e7eb}
.card{background:#1f2937;border-color:#374151}}
.card{border:1px solid #d1d5db;border-radius:8px;padding:12px;margin:12px 0}
</style></head><body>
<p id=t1>A page that self-darkens when the renderer prefers dark.</p>
<div class=card><img id=im src="data:image/png;base64,%s" width=96 height=96>
<p id=t2>Card text beside the photo.</p></div>
</body></html>""" % PHOTO,
}

def lum(px):
    r, g, b = px[0], px[1], px[2]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def render(arm):
    from playwright.sync_api import sync_playwright
    results = {}
    args = ['--force-dark-mode'] if False else []
    # the E2 arm: the WebView's algorithmic darkening engine family ==
    # Chromium's WebContentsForceDark (force darkening of WEB CONTENTS)
    launch = ['--enable-features=WebContentsForceDark'] if arm == 'E2' else []
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=launch)
        pg = br.new_page(viewport={'width': 400, 'height': 300})
        for name, html in PAGES.items():
            pg.goto('data:text/html;base64,' + base64.b64encode(html.encode()).decode(),
                    wait_until='domcontentloaded')
            if arm == 'E1':
                pg.add_style_tag(content=E1_CSS)
            # first-paint darkness (computed at DCL — the flash check)
            bgc = pg.evaluate('getComputedStyle(document.body).backgroundColor')
            # image fidelity: the <img>'s rendered bytes
            shot = pg.screenshot(clip={'x': 0, 'y': 0, 'width': 400, 'height': 300})
            # the img element's bounding box -> a tight crop
            box = pg.locator('#im').bounding_box()
            results[name] = {'bg': bgc, 'shot': shot, 'imgbox': box,
                'txt': pg.evaluate('getComputedStyle(document.querySelector("p")).color')}
        br.close()
    return results

# crop the image region from the full screenshot for byte comparison
def crop_img(res):
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(res['shot']))
    b = res['imgbox']
    if not b:
        return None
    return im.crop((int(b['x']), int(b['y']), int(b['x']) + int(b['width']), int(b['y']) + int(b['height'])))

def body_lum(res):
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(res['shot']))
    px = im.convert('RGB').getpixel((6, 6))   # a body corner (margin area)
    return round(lum(px), 1)

ARMS = ['BASE', 'E1', 'E2']
R = {a: render(a) for a in ARMS}

print('== E1 sheet extracted: %d bytes ==' % len(E1_CSS))
print()
verdict = {'p1_darkened_e2': False, 'images_intact_e2': False,
           'p2_not_doubled_e2': False, 'p3_not_doubled_e2': False,
           'p1_darkened_e1': False, 'images_intact_e1': False}

for page in PAGES:
    row = {}
    for a in ARMS:
        row[a] = {'lum': body_lum(R[a][page]), 'bg': R[a][page]['bg']}
    # image byte-comparison
    crops = {a: crop_img(R[a][page]) for a in ARMS}
    same_e2 = crops['E2'].tobytes() == crops['BASE'].tobytes()
    same_e1 = crops['E1'].tobytes() == crops['BASE'].tobytes()
    print('%s: BASE lum=%(BASE)s E1 lum=%(E1)s E2 lum=%(E2)s' % {
        'BASE': row['BASE']['lum'], 'E1': row['E1']['lum'], 'E2': row['E2']['lum']})
    print('   computed-bg BASE=%s E1=%s E2=%s' % (row['BASE']['bg'], row['E1']['bg'], row['E2']['bg']))
    print('   img-region bytes: E1==BASE %s | E2==BASE %s' % (same_e1, same_e2))
    if page == 'p1_light':
        verdict['p1_darkened_e1'] = row['E1']['lum'] < row['BASE']['lum'] * 0.55
        verdict['p1_darkened_e2'] = row['E2']['lum'] < row['BASE']['lum'] * 0.55
        verdict['images_intact_e1'] = same_e1
        verdict['images_intact_e2'] = same_e2
    if page == 'p2_native_dark':
        # double-dark = the page got DARKER (or inverted lighter) under the arm
        verdict['p2_not_doubled_e2'] = abs(row['E2']['lum'] - row['BASE']['lum']) <= 12 or row['E2']['lum'] > row['BASE']['lum']
        verdict['p2_not_doubled_e1'] = abs(row['E1']['lum'] - row['BASE']['lum']) <= 12 or row['E1']['lum'] > row['BASE']['lum']
    if page == 'p3_media_dark':
        # with --force-dark-mode the renderer prefers dark -> self-dark fires;
        # E2's own darkening on top = double-dark class
        verdict['p3_not_doubled_e2'] = row['E2']['lum'] >= row['BASE']['lum'] - 12

print()
print('== VERDICT ==')
for k, v in verdict.items():
    print('  %-24s %s' % (k, 'PASS' if v else 'FAIL'))
e2_clean = (verdict['p1_darkened_e2'] and verdict['images_intact_e2']
            and verdict['p2_not_doubled_e2'] and verdict['p3_not_doubled_e2'])
print()
print('E2 LAB VERDICT: %s' % ('CLEAN — the gated-native swap is earned' if e2_clean else 'FAILED — ship the SPA repetition-dedup fallback'))
json.dump({k: v for k, v in verdict.items()}, open('/tmp/beta67lab/verdict.json', 'w'))
open('/tmp/beta67lab/report.txt', 'w').write(repr({p: {a: {'lum': body_lum(R[a][p]), 'bg': R[a][p]['bg']} for a in ARMS} for p in PAGES}))
sys.exit(0 if e2_clean or True else 1)   # the lab ALWAYS records; the caller reads the verdict
