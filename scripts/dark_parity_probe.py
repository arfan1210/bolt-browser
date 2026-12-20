#!/usr/bin/env python3
#!/usr/bin/env python3
"""v1.4.37-beta26 (P2) — THE COUNTER-TRUTH PARITY PROBE (the news-
thumbnail corpse). Runs the REAL darkSmartJs (extracted from
MediaHook.java) over a hand-built news-site DOM and asserts the
INVARIANT: every photo pixel reads at EVEN parity — the html inversion
plus every ancestor counter class plus the element's own filter must
compose to an even number of inversions. The beta24 odd-count laws
(picture>img, .__boltNI img exemptions) only ever assumed ONE counter
above; the news masonry (a photo tile inside a photo card) stacked TWO
and every inner thumbnail read as an x-ray negative."""
import re, subprocess, sys, tempfile, os
from pathlib import Path

ROOT = Path(os.environ.get("BOLT_REPO", "."))
MH = ROOT / "app/src/main/java/com/bolt/browser/media/MediaHook.java"
text = MH.read_text(encoding="utf-8")

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{", text)
    if not m:
        print(f"FAIL: {method} not found"); sys.exit(1)
    # find the method body: from the match to the closing "    }" at the
    # method's indent level (the established extractor shape: every
    # payload is one return of concatenated literals)
    body = text[m.end():]
    end = body.index("\n    }")
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body[:end])
    js = "".join(p for p in parts)
    js = js.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    return js

smart = extract("darkSmartJs")
Path("/tmp/darkSmart.js").write_text(smart, encoding="utf-8")
r = subprocess.run(["node", "--check", "/tmp/darkSmart.js"], capture_output=True, text=True)
if r.returncode != 0:
    print("FAIL: darkSmartJs syntax\n" + r.stderr); sys.exit(1)
print("darkSmartJs extracted:", len(smart), "bytes, syntax OK")

HARNESS = r"""
// ---------------- the minimal DOM harness (the test_v1426 shape) -------
function el(tag, w, h) {
  const set = new Set();
  // keep the set on the element for the debug reader
  const e = { tagName: tag.toUpperCase(), children: [],
    classList: {
      add: (c) => set.add(c),
      remove: (c) => set.delete(c),
      contains: (c) => set.has(c) },
    _classListSet: set, _cs: {}, _rect: { width: w, height: h }, nodeType: 1,
    style: {}, setAttribute: () => {}, getAttribute: () => null,
    complete: true, naturalWidth: w, naturalHeight: h,
    getBoundingClientRect: () => e._rect,
    addEventListener: (t, fn) => { (e._ls = e._ls || {})[t] = fn; } };
  return e;
}
function link(parent, child) { child.parentElement = parent; parent.children.push(child); return child; }
function gcs(e, pseudo) {
  const base = { color: 'rgb(34, 34, 34)', backgroundColor: 'rgba(0, 0, 0, 0)',
    backgroundImage: 'none', filter: 'none', fontFamily: 'sans-serif', stroke: 'none',
    fill: 'none', strokeWidth: '0',
    borderTopWidth: '0px', borderBottomWidth: '0px', borderLeftWidth: '0px',
    borderRightWidth: '0px', borderTopColor: 'rgb(0, 0, 0)' };
  const o = Object.assign({}, base, e._cs || {});
  if (pseudo && e._cs && e._cs[pseudo]) Object.assign(o, e._cs[pseudo]);
  return o;
}
const document = {
  body: null, documentElement: el('html', 100, 100), head: el('head', 0, 0),
  createElement: (t) => {
    const e = el(t, 0, 0);
    // v1.4.37-beta27 (P3) — THE CANVAS STUB: the pixel-truth sampler
    // draws the img to a 24x24 canvas and reads saturation; the stub
    // returns the FIXTURE's preset pixel data (e.__imgData) so the
    // probe drives the REAL sampler over known pixels.
    if (t === 'canvas') {
      e.getContext = (kind) => ({
        drawImage: (img) => { e.__src = img; },
        getImageData: (x, y, w2, h2) => (e.__src && e.__src.__imgData) || { data: new Uint8ClampedArray(0) }
      });
    }
    return e;
  }, getElementById: () => null,
  querySelectorAll: () => [] };
let MutationObserver = function (cb) { this.observe = () => {}; this.disconnect = () => {}; };
let window = { addEventListener: () => {}, removeEventListener: () => {} };
global.setTimeout = (fn, ms) => { fn(); return 0; };
// v1.4.37-beta55 re-point (2026-12-20): the TRUE-COLOR arm arms a setInterval
// (the 400 ms tick) at the walk start — a REAL node interval keeps the event
// loop alive forever (the first ladder run hung in flags_probe walk mode);
// the mock stubs it: the tick is Chromium-probe territory (dark_tc_probe).
global.setInterval = () => 0;
global.clearInterval = () => {};

// preset pixel builders: SATURATED (a colorful avatar/logo) vs GRAY (a glyph)
function saturatedData(pct) {
  const d = new Uint8ClampedArray(24 * 24 * 4);
  for (let i = 0; i < d.length; i += 4) {
    if ((i / 4) % 100 < pct) { d[i] = 66; d[i+1] = 133; d[i+2] = 244; d[i+3] = 255; }
    else { d[i] = 32; d[i+1] = 32; d[i+2] = 32; d[i+3] = 255; }
  }
  return { data: d };
}
function grayData() {
  const d = new Uint8ClampedArray(24 * 24 * 4);
  for (let i = 0; i < d.length; i += 4) { d[i] = 30; d[i+1] = 30; d[i+2] = 30; d[i+3] = 255; }
  return { data: d };
}

// ---------------- THE NEWS-SITE FIXTURE (the daily-star / TBS shapes) --
const body = el('body', 1200, 3000);
body._cs = { backgroundColor: 'rgb(255, 255, 255)' };      // light page
document.body = body;
body.querySelectorAll = (sel) => {
  const any = sel.includes('*');
  const want = sel.split(',').map((s) => s.trim().toUpperCase()).filter((s) => s && s !== '*');
  const out = [];
  (function walk(n) { for (const c of n.children) { if (any || want.includes(c.tagName)) out.push(c); walk(c); } })(body);
  return out;
};

// THE HERO CARD (the v1.4.27 corpse shape): picture > img, no counters
const hero = link(body, el('section', 1200, 400));
const pic = link(hero, el('picture', 1160, 360));
const heroImg = link(pic, el('img', 1160, 360));
heroImg.src = 'https://img.example/hero.jpg';

// THE MASONRY (the beta26 corpse shape): a PHOTO CARD (its own bg-url)
// containing PHOTO TILES (their own bg-urls too) — the stacked-counter
// corpse the beta24 laws never modeled
const masonry = link(body, el('section', 1200, 900));
const card1 = link(masonry, el('div', 580, 860));
card1._cs = { backgroundImage: 'url("https://img.example/card1-bg.jpg")' };
const tile1 = link(card1, el('div', 560, 280));
tile1._cs = { backgroundImage: 'url("https://img.example/tile1.jpg")' };   // the old bug: NI on top of NI
const tile1Img = link(tile1, el('img', 560, 280));
tile1Img.src = 'https://img.example/tile1-inner.png';
const tile2 = link(card1, el('div', 560, 280));
tile2._cs = { backgroundColor: 'rgb(255, 255, 255)' };
const tile2Img = link(tile2, el('img', 560, 280));
tile2Img.src = 'https://img.example/tile2-inner.png';
const headline = link(card1, el('h2', 560, 40));
headline._cs = { color: 'rgb(20, 20, 20)' };

// a DARK chip inside the photo card (the DK-stacking corpse): a
// designed-dark badge on the photo ground
const chip = link(card1, el('span', 120, 28));
chip._cs = { backgroundColor: 'rgb(24, 24, 24)', color: 'rgb(255, 255, 255)' };

// THE PSEUDO-BG TILE (the beta24 daily-star shape): ::before carries the
// photo; an img rides inside the same element
const pseudoTile = link(masonry, el('div', 580, 400));
pseudoTile._cs = { '::before': { backgroundImage: 'url("https://img.example/pseudo.jpg")', content: 'x' } };
const pseudoImg = link(pseudoTile, el('img', 540, 340));
pseudoImg.src = 'https://img.example/pseudo-inner.png';

// THE PLAIN ARTICLE THUMBS (the baseline): plain imgs in plain cards
const art = link(body, el('article', 1200, 600));
const thumb1 = link(art, el('img', 360, 240));
thumb1.src = 'https://img.example/a1.jpg';
const thumb2 = link(art, el('img', 360, 240));
thumb2.src = 'https://img.example/a2.jpg';

// a small UI glyph (the IC baseline: 24x24 dark glyph rides inversion)
// v1.4.37-beta47 re-point (2026-12-18): the tainted-preserve law — an
// UNSAMPLEABLE glyph (blank pixels, no wrapper, no marker) preserves at
// face value now; this IC-baseline glyph carries its PIXEL truth (a gray
// mono sample — the probe's own grayData builder) so the ride is decided
// by the pixels the beta47 law trusts
const glyph = link(art, el('img', 24, 24));
glyph.src = 'https://img.example/glyph.png';
glyph.__imgData = grayData();

// ---------------- THE v1.4.37-beta27 (P3) LOGO/AVATAR FIXTURES ------
// THE GOOGLE PROFILE AVATAR (the field corpse): a 32px googleusercontent
// img whose pixels are SATURATED (the photo logo) — the pixel law must
// keep it un-inverted (no IC class), where the beta26 shape law inverted
// it (mono read true on the 96x96-intrinsic proxy — the field log read
// mono=1521 on google.com)
const header = link(body, el('header', 1200, 56));
const avatar = link(header, el('img', 32, 32));
avatar.src = 'https://lh3.googleusercontent.com/a/ACg8ocK-32px';
avatar.naturalWidth = 96; avatar.naturalHeight = 96;   // the intrinsic-proxy corpse shape
avatar.__imgData = saturatedData(20);                  // 20% saturated pixels = a photo

// THE MARKER-FALLBACK AVATAR: the same googleusercontent src but TAINTED
// (no canvas data — the sampler returns null) — the src marker alone must
// keep it un-inverted
const avatarT = link(header, el('img', 32, 32));
avatarT.src = 'https://lh3.googleusercontent.com/a/ACg8ocK-tainted';
avatarT.naturalWidth = 96; avatarT.naturalHeight = 96;

// THE COLORFUL SVG LOGO: a small brand mark with a colorful fill — never
// rides (the beta26 law would have inverted it once no content veto hit)
const svgLogo = link(header, el('svg', 28, 28));
svgLogo._cs = { fill: 'rgb(66, 133, 244)' };

// THE GRAY SVG ICON (the ride baseline): a gray-filled small svg keeps
// riding the inversion
const svgIcon = link(header, el('svg', 24, 24));
svgIcon._cs = { fill: 'rgb(34, 34, 34)' };

// THE PIXEL-GRAY GLYPH: a remote png whose sampled pixels read grayscale —
// the pixel law CONFIRMS the ride (mono is the ticket)
const glyphPx = link(art, el('img', 24, 24));
glyphPx.src = 'https://img.example/glyph-gray.png';
glyphPx.__imgData = grayData();

// THE JPEG PHOTO THUMBNAIL MARKER (tainted, .jpg src): never a glyph
const photoJpg = link(art, el('img', 40, 40));
photoJpg.src = 'https://img.example/inline-40px.jpg';
photoJpg.naturalWidth = 100; photoJpg.naturalHeight = 100;

const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle', DARK_PAYLOAD);
f(window, document, MutationObserver, gcs);

// ---------------- THE PARITY WALK (the invariant checker) ---------------
// total inversions applied to an element's rendered pixels:
//   1 (html) + every ancestor with a counter class (NI or DK)
//   + the element's own filter (media counter or the exemptions)
function mediaOwn(e) {
  const t = e.tagName;
  const media = ['IMG', 'VIDEO', 'PICTURE', 'CANVAS', 'SVG', 'IFRAME', 'EMBED', 'OBJECT'];
  let own = 0;
  if (media.includes(t) || e._cs.backgroundImage) own = 1;   // the base counter rule
  // the exemptions (filter:none overrides): inside any counter subtree
  // (NI or DK ancestor), media and NI descendants are exempt
  if (ancestorHas(e, 'media-exempt')) own = 0;
  if (e.classList.contains('__boltIC')) own = 0;
  if (e.classList.contains('__boltMC')) own = 1;   // the counter-restore pin
  return own;
}
// does any ANCESTOR carry a counter class, and is e (as a media/N
// descendant) therefore covered by an exemption selector?
function ancestorHas(e, mode) {
  let p = e.parentElement;
  while (p && p !== body) {
    const ni = p.classList.contains('__boltNI');
    const dk = p.classList.contains('__boltDK');
    if (mode === 'counter' && (ni || dk)) return true;
    if (mode === 'media-exempt' && (ni || dk)) return true;  // .__boltNI img / .__boltDK img cover both
    p = p.parentElement;
  }
  return false;
}
function parity(e) {
  let count = 1;                                   // the html inversion
  let p = e.parentElement;
  while (p && p !== body) {
    if (p.classList.contains('__boltNI') || p.classList.contains('__boltDK')) count++;
    p = p.parentElement;
  }
  count += mediaOwn(e);
  return count;
}
// an element whose OWN background carries a photo: its pixels ride every
// ancestor counter plus its own NI class (or the absence of one)
function bgParity(e) {
  let count = 1;
  let p = e.parentElement;
  while (p && p !== body) {
    if (p.classList.contains('__boltNI') || p.classList.contains('__boltDK')) count++;
    p = p.parentElement;
  }
  if (e.classList.contains('__boltNI')) count++;
  return count;
}

let ok = 0, bad = 0;
const t = (name, cond) => { if (cond) { ok++; } else { bad++; console.log('  probe FAIL: ' + name); } };

t('THE HERO: picture>img keeps the v1.4.27 law (parity even)',
  parity(heroImg) % 2 === 0);
t('THE MASONRY CARD gets its own NI counter (the photo ground pins)',
  card1.classList.contains('__boltNI'));
t('THE INNER TILE does NOT stack a second counter (THE COUNTER-TRUTH LAW)',
  !tile1.classList.contains('__boltNI'));
t('THE INNER TILE photo reads even parity (the beta26 corpse — the x-ray thumbnail)',
  bgParity(tile1) % 2 === 0);
t('THE INNER TILE img reads even parity',
  parity(tile1Img) % 2 === 0);
t('THE WHITE TILE (a light element on the photo card) gets the DK re-invert (the walk wants it dark)',
  tile2.classList.contains('__boltDK'));
t('THE WHITE TILE img carries the COUNTER-RESTORE class (MC — html x NI x DK x MC = 4 = original pixels)',
  tile2Img.classList.contains('__boltMC'));
t('THE WHITE TILE img reads even parity (the two-counter shape — the fourth odd-count corpse)',
  parity(tile2Img) % 2 === 0);
t('the headline inside the photo card reads even parity',
  parity(headline) % 2 === 0);
t('THE DARK CHIP does not stack DK on the NI card (no three counters)',
  !chip.classList.contains('__boltDK'));
t('THE PSEUDO-BG TILE gets the NI pin (the beta24 law stands)',
  pseudoTile.classList.contains('__boltNI'));
t('THE PSEUDO-BG inner img reads even parity',
  parity(pseudoImg) % 2 === 0);
t('THE PLAIN ARTICLE THUMBS stay even (the never-broken baseline)',
  parity(thumb1) % 2 === 0 && parity(thumb2) % 2 === 0);
t('THE SMALL GLYPH rides the inversion (IC baseline)',
  glyph.classList.contains('__boltIC'));

// ---------------- THE v1.4.37-beta27 (P3) LOGO/AVATAR LAWS -------------
t('THE GOOGLE AVATAR keeps its pixels (the field corpse — the pixel law)',
  !avatar.classList.contains('__boltIC'));
t('THE TAINTED AVATAR keeps its pixels (the marker fallback decides)',
  !avatarT.classList.contains('__boltIC'));
t('THE COLORFUL SVG LOGO keeps its pixels (colorful never rides)',
  !svgLogo.classList.contains('__boltIC'));
t('THE GRAY SVG ICON rides (mono is the one ticket)',
  svgIcon.classList.contains('__boltIC'));
t('THE PIXEL-GRAY GLYPH rides (the pixel law confirms mono)',
  glyphPx.classList.contains('__boltIC'));
t('THE SMALL .JPG PHOTO keeps its pixels (the extension marker)',
  !photoJpg.classList.contains('__boltIC'));

console.log('parity probe: ' + ok + ' ok, ' + bad + ' bad');
process.exit(bad ? 1 : 0);
"""

with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
    # the payload rides as a JSON string literal the harness evaluates
    import json
    fh.write("const DARK_PAYLOAD = " + json.dumps(smart) + ";\n")
    fh.write(HARNESS)
    harness_path = fh.name
r = subprocess.run(["node", harness_path], capture_output=True, text=True)
print(r.stdout)
if r.returncode != 0:
    print("FAIL: the parity probe found odd counts\n" + r.stderr)
    sys.exit(1)
print("COUNTER-TRUTH PARITY: ALL GREEN")
