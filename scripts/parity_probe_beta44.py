#!/usr/bin/env python3
"""v1.4.37-beta44 (FIX B) — THE INLINE-COUNTER PARITY PROBE (the
dhakatribune homepage-thumbnail corpse). Runs the REAL darkSmartJs
(extracted from MediaHook.java) over a hand-built news-site DOM and
asserts THE INVARIANT: every raster media pixel reads at EVEN parity
(the html inversion + every ancestor counter — the NI/DK classes AND the
inline-style background-image counters the SHEET pins via its attribute
selector — plus the element's own filter compose to an even number of
inversions).

THE CORPSE this probe names: the sheet pins a counter on
[style*="background-image:url("] elements (the CSS-level attribute
selector, unconditional), but the walk's counter vision only ever saw
the NI/DK CLASSES — the inline flavor is INVISIBLE to inCounter(),
ancInv() and the parityEl recursion. Three odd-count shapes fall out:
(1) a bg-url tile inside an inline-style wrapper STACKS an NI counter
on the invisible one (html x inline x NI = 3 — the tile's own photo and
every img under it read as x-ray negatives);
(2) media under an NI card + an inline tile (html x NI x inline = 3,
no MC ever fires — the walk computed the chain at even);
(3) a picture>img under that same chain (the MC pin lands on nothing —
the picture's exemption assumed ONE counter above);
(4) the lazy img (data-src) that decodes after the walk keeps whatever
wrong parity the walk froze — the load path re-runs ridesFlip only.

The frozen legs: every beta26/27 shape (the hero picture, the masonry
NI cards, the two-counter MC case, the pseudo-bg tile, the plain
thumbs, the glyph rides, the avatar/logo pixel laws) must stay green —
this round breaks none of them."""
import re, subprocess, sys, tempfile, os, json
from pathlib import Path

ROOT = Path(os.environ.get("BOLT_REPO", "."))
MH = ROOT / "app/src/main/java/com/bolt/browser/media/MediaHook.java"
text = MH.read_text(encoding="utf-8")

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{", text)
    if not m:
        print(f"FAIL: {method} not found"); sys.exit(1)
    body = text[m.end():]
    end = body.index("\n    }")
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body[:end])
    js = "".join(p for p in parts)
    js = js.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    return js

smart = extract("darkSmartJs")
Path("/tmp/darkSmart44.js").write_text(smart, encoding="utf-8")
r = subprocess.run(["node", "--check", "/tmp/darkSmart44.js"], capture_output=True, text=True)
if r.returncode != 0:
    print("FAIL: darkSmartJs syntax\n" + r.stderr); sys.exit(1)
print("darkSmartJs extracted:", len(smart), "bytes, syntax OK")

HARNESS = r"""
// ---------------- the minimal DOM harness (the test_v1426 shape) -------
function el(tag, w, h) {
  const set = new Set();
  const e = { tagName: tag.toUpperCase(), children: [],
    classList: {
      add: (c) => set.add(c),
      remove: (c) => set.delete(c),
      contains: (c) => set.has(c) },
    _classListSet: set, _cs: {}, _rect: { width: w, height: h }, nodeType: 1,
    style: {},
    setAttribute: () => {}, getAttribute: (a) =>
      (a === 'style' && e._styleAttr) ? e._styleAttr : null,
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
// containing PHOTO TILES — the stacked-counter corpse the beta24 laws
// never modeled
const masonry = link(body, el('section', 1200, 900));
const card1 = link(masonry, el('div', 580, 860));
card1._cs = { backgroundImage: 'url("https://img.example/card1-bg.jpg")' };
const tile1 = link(card1, el('div', 560, 280));
tile1._cs = { backgroundImage: 'url("https://img.example/tile1.jpg")' };
const tile1Img = link(tile1, el('img', 560, 280));
tile1Img.src = 'https://img.example/tile1-inner.png';
const tile2 = link(card1, el('div', 560, 280));
tile2._cs = { backgroundColor: 'rgb(255, 255, 255)' };
const tile2Img = link(tile2, el('img', 560, 280));
tile2Img.src = 'https://img.example/tile2-inner.png';
const headline = link(card1, el('h2', 560, 40));
headline._cs = { color: 'rgb(20, 20, 20)' };
const chip = link(card1, el('span', 120, 28));
chip._cs = { backgroundColor: 'rgb(24, 24, 24)', color: 'rgb(255, 255, 255)' };

// THE PSEUDO-BG TILE (the beta24 daily-star shape)
const pseudoTile = link(masonry, el('div', 580, 400));
pseudoTile._cs = { '::before': { backgroundImage: 'url("https://img.example/pseudo.jpg")', content: 'x' } };
const pseudoImg = link(pseudoTile, el('img', 540, 340));
pseudoImg.src = 'https://img.example/pseudo-inner.png';

// THE PLAIN ARTICLE THUMBS (the baseline)
const art = link(body, el('article', 1200, 600));
const thumb1 = link(art, el('img', 360, 240));
thumb1.src = 'https://img.example/a1.jpg';
const thumb2 = link(art, el('img', 360, 240));
thumb2.src = 'https://img.example/a2.jpg';
const glyph = link(art, el('img', 24, 24));
glyph.src = 'https://img.example/glyph.png';
// v1.4.37-beta47 re-point (2026-12-18): the tainted-preserve law — an
// UNSAMPLEABLE glyph (blank pixels, no wrapper, no marker) preserves at
// face value now; this IC-baseline glyph carries its PIXEL truth (a mono
// gray sample) so the ride is decided by the pixels the beta47 law trusts
glyph.__imgData = { data: new Uint8ClampedArray([30,30,30,255, 60,60,60,255, 120,120,120,255, 30,30,30,255]) };

// ============ THE beta44 CORPUS (the dhakatribune homepage shapes) =====
// THE INLINE WRAPPER: style="background-image:url(...)" — the SHEET pins
// its counter through the ATTRIBUTE selector; the walk must SEE it.
const inlineWrap = link(masonry, el('div', 580, 300));
inlineWrap._styleAttr = "background-image:url('https://img.example/wrap.jpg')";
inlineWrap._cs = { backgroundImage: 'url("https://img.example/wrap.jpg")' };

// S1 THE STACKING SHAPE: a bg-url tile inside the inline wrapper (the
// walk's NI pin must NOT stack on the invisible counter)
const s1Tile = link(inlineWrap, el('div', 560, 280));
s1Tile._cs = { backgroundImage: 'url("https://img.example/s1-tile.jpg")' };
const s1Img = link(s1Tile, el('img', 560, 280));
s1Img.src = 'https://img.example/s1-inner.png';

// S2 THE INLINE-UNDER-NI SHAPE: an NI card containing an inline-style
// tile (the walk CANNOT pin NI on the tile — the counter-truth law — but
// the SHEET's attribute counter still applies; the img needs its MC)
const s2Card = link(masonry, el('div', 580, 300));
s2Card._cs = { backgroundImage: 'url("https://img.example/s2-card.jpg")' };
const s2Tile = link(s2Card, el('div', 560, 280));
s2Tile._styleAttr = "background-image: url('https://img.example/s2-tile.jpg')";
s2Tile._cs = { backgroundImage: 'url("https://img.example/s2-tile.jpg")' };
const s2Img = link(s2Tile, el('img', 560, 280));
s2Img.src = 'https://img.example/s2-inner.png';

// S3 THE PICTURE SHAPE: picture>img under the NI card + inline tile
const s3Tile = link(s2Card, el('div', 560, 0));
s3Tile._styleAttr = "background-image:url('https://img.example/s3-tile.jpg')";
s3Tile._cs = { backgroundImage: 'url("https://img.example/s3-tile.jpg")' };
const s3Pic = link(s3Tile, el('picture', 560, 260));
const s3Img = link(s3Pic, el('img', 560, 260));
s3Img.src = 'https://img.example/s3-inner.jpg';

// S4 THE LAZY SHAPE: an img with data-src that decodes after the walk
const s4Tile = link(s2Card, el('div', 560, 280));
s4Tile._styleAttr = "background-image:url('https://img.example/s4-tile.jpg')";
s4Tile._cs = { backgroundImage: 'url("https://img.example/s4-tile.jpg")' };
const s4Img = link(s4Tile, el('img', 0, 0));
s4Img.src = 'https://img.example/s4-lazy.png';
s4Img.complete = false; s4Img.naturalWidth = 0; s4Img.naturalHeight = 0;

// S5 THE WHITE TILE inside the inline wrapper (the DK/MC interplay stays
// even under the honest counters)
const s5Card = link(masonry, el('div', 580, 300));
s5Card._styleAttr = "background-image:url('https://img.example/s5-card.jpg')";
s5Card._cs = { backgroundImage: 'url("https://img.example/s5-card.jpg")' };
const s5White = link(s5Card, el('div', 560, 100));
s5White._cs = { backgroundColor: 'rgb(255, 255, 255)', color: 'rgb(20, 20, 20)' };
const s5Img = link(s5White, el('img', 200, 100));
s5Img.src = 'https://img.example/s5-inner.png';

// ---------------- THE WALK ----------------
const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle', DARK_PAYLOAD);
f(window, document, MutationObserver, gcs);

// S4's lazy decode AFTER the walk (the load event — the re-eval path)
s4Img.complete = true; s4Img.naturalWidth = 560; s4Img.naturalHeight = 280;
s4Img._rect = { width: 560, height: 280 };
if (s4Img._ls && s4Img._ls.load) s4Img._ls.load();

// ---------------- THE PARITY WALK (the invariant checker) ---------------
// the counter sources the SHEET + WALK can pin:
//   html (1) + ancestors with NI/DK class + ancestors whose INLINE STYLE
//   carries background-image:url( — the attribute-selector flavor) — each
//   element counts ONCE — + the element's own filter (base counter /
//   the counter-subtree exemption / the MC restore / the IC ride)
function inlineStyleCounter(e) {
  if (!e._styleAttr) return false;
  const s = String(e._styleAttr);
  return s.indexOf('background-image:url(') >= 0
      || s.indexOf('background-image: url(') >= 0;
}
function counterAncestor(e) {
  let p = e.parentElement;
  while (p && p !== body) {
    const ni = p.classList.contains('__boltNI');
    const dk = p.classList.contains('__boltDK');
    if (ni || dk || inlineStyleCounter(p)
        || p.classList.contains('__boltMC')) return true;   // an MC'd ancestor carries filter F (a real flip)
    p = p.parentElement;
  }
  return false;
}
function mediaOwn(e) {
  const t = e.tagName;
  const media = ['IMG', 'VIDEO', 'PICTURE', 'CANVAS', 'SVG', 'IFRAME', 'EMBED', 'OBJECT'];
  let own = 0;
  if (media.includes(t) || (e._cs && e._cs.backgroundImage && String(e._cs.backgroundImage).indexOf('url(') >= 0)) own = 1;
  if (e.classList.contains('__boltIC')) own = 0;
  if (e.classList.contains('__boltMC')) own = 1;   // the counter-restore pin
  // the counter-subtree exemption: media inside ANY counter ancestor (or
  // inside a media container whose tag counter applies) rides filter:none
  if (own === 1 && counterAncestor(e)) own = 0;
  if (e.classList.contains('__boltMC')) own = 1;   // MC beats the exemption (specificity)
  return own;
}
function parity(e) {
  let count = 1;                                   // the html inversion
  let p = e.parentElement;
  while (p && p !== body) {
    if (p.classList.contains('__boltNI') || p.classList.contains('__boltDK')
        || p.classList.contains('__boltMC')
        || inlineStyleCounter(p)) count++;
    p = p.parentElement;
  }
  count += mediaOwn(e);
  return count;
}
function bgParity(e) {
  let count = 1;
  let p = e.parentElement;
  while (p && p !== body) {
    if (p.classList.contains('__boltNI') || p.classList.contains('__boltDK')
        || p.classList.contains('__boltMC')
        || inlineStyleCounter(p)) count++;
    p = p.parentElement;
  }
  if (e.classList.contains('__boltNI') || inlineStyleCounter(e)) count++;
  return count;
}

let ok = 0, bad = 0;
const t = (name, cond) => { if (cond) { ok++; } else { bad++; console.log('  probe FAIL: ' + name); } };

// ---------------- THE FROZEN LEGS (beta26/27 — no regression) ---------
t('THE HERO: picture>img keeps the v1.4.27 law (parity even)',
  parity(heroImg) % 2 === 0);
t('THE MASONRY CARD gets its own NI counter (the photo ground pins)',
  card1.classList.contains('__boltNI'));
t('THE INNER TILE does NOT stack a second counter (THE COUNTER-TRUTH LAW)',
  !tile1.classList.contains('__boltNI'));
t('THE INNER TILE photo reads even parity (the beta26 corpse)',
  bgParity(tile1) % 2 === 0);
t('THE INNER TILE img reads even parity',
  parity(tile1Img) % 2 === 0);
t('THE WHITE TILE (a light element on the photo card) gets the DK re-invert',
  tile2.classList.contains('__boltDK'));
t('THE WHITE TILE img carries the COUNTER-RESTORE class (MC)',
  tile2Img.classList.contains('__boltMC'));
t('THE WHITE TILE img reads even parity (the two-counter shape)',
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

// ---------------- THE beta44 LEGS (the dhakatribune corpus) ----------
t('S1 THE INLINE WRAPPER: no NI pin stacks on the inline counter (the tile keeps ONE counter)',
  !s1Tile.classList.contains('__boltNI'));
t('S1 THE INLINE WRAPPER tile bg reads even parity (the stacked-counter corpse)',
  bgParity(s1Tile) % 2 === 0);
t('S1 THE INLINE WRAPPER tile img reads even parity',
  parity(s1Img) % 2 === 0);
t('S2 THE INLINE-UNDER-NI tile img reads even parity (the starved-MC corpse)',
  parity(s2Img) % 2 === 0);
t('S2 THE INLINE-UNDER-NI card bg reads even parity',
  bgParity(s2Card) % 2 === 0);
t('S3 THE PICTURE under NI+inline reads even parity (the picture/source shape)',
  parity(s3Img) % 2 === 0);
t('S4 THE LAZY img reads even parity AFTER its decode (the load-path recompute)',
  parity(s4Img) % 2 === 0);
t('S5 THE WHITE TILE under the inline wrapper reads even parity',
  parity(s5Img) % 2 === 0);

console.log('beta44 parity probe: ' + ok + ' ok, ' + bad + ' bad');
process.exit(bad ? 1 : 0);
"""

with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
    fh.write("const DARK_PAYLOAD = " + json.dumps(smart) + ";\n")
    fh.write(HARNESS)
    harness_path = fh.name
r = subprocess.run(["node", harness_path], capture_output=True, text=True)
print(r.stdout)
if r.returncode != 0:
    print("FAIL: the parity probe found odd counts\n" + r.stderr)
    sys.exit(1)
print("BETA44 PARITY: ALL GREEN")
