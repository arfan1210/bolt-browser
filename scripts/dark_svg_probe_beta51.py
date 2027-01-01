#!/usr/bin/env python3
"""dark_svg_probe_beta51.py — the beta51 RED->GREEN instrument (node
mock-DOM harness, the beta50 pattern). ONE COHERENT BUG (the owner's
ask: fix the intermittent purple AND the blur as one solution — one
root: SVG media is handled as RASTER).
  THE COLOR HALF: monoOf's IMG ladder runs pixMono(el) BEFORE the
  svg-data paint-read, and pixMono never skipped SVG — a flaky 24x24
  raster sample (transparent padding / currentColor / anti-aliasing)
  read <8 percent saturated -> MONO -> OVERRIDED the deterministic
  paint-read -> the red SVG rode F -> PURPLE; when the sample read
  colorful (or null at the budget) the paint-read preserved it -> RED
  — the oscillation. THE FIX: pixMono returns null for data:image/svg
  BEFORE the cache (never sampled, never cached); the paint-read is the
  SVG authority.
  THE CRISP HALF: a preserved SVG keeps the counter F^-1 under the root
  F — the double-raster blur. THE EXPERIMENT: the walk pins __boltCR on
  every preserved svg medium + the crisp CSS (image-rendering +
  translateZ(0)) + the darkSvgCrispJs diag (tag|css-size|intrinsic|dpr|
  filter-class) so the next log measures the raster-scale mechanism.
  THE CASES (RED on the beta50 tree / GREEN here):
  1. red svg-data IMG with a DECODED MONO pixel context -> PRESERVES
     (on beta50 the flaky sample OVERRIDES the paint-read -> rides ->
     PURPLE — THE bug);
  2. the pixel cache NEVER holds the svg-data src (never sampled,
     never cached);
  3. the determinism pair: the SAME red svg-data with a COLORFUL
     sample -> PRESERVES on both trees (vacuous by design — the guard
     half of the pair);
  4. the remote-.svg wordmark RIDES through pixLogo (the beta30/31
     dailystar law — the skip must NOT over-reach);
  5. mono svg-data payload -> RIDES (mono svg-data glyphs still ride —
     the frozen beta50 law);
  6. navy stroke svg / white knockout / dark ink -> RIDE (the frozen
     beta32/beta50 guards);
  7. colorful raster data: undecoded -> PRESERVES + dur>=1 (FB/IG stay
     fixed — the beta49 law);
  8. THE CRISP ARM: the .__boltCR CSS rule in the live darkFallbackCss;
     the walk pins __boltCR on the preserved svg-data IMG + the
     preserved inline svg; NO CR on riders and NO CR on raster media;
     cnt.cr>=1; the __boltCRE array carries the elements; the
     darkSvgCrispJs reader formats tag|css|nat|dpr|flt (ct class under
     the counter); the BrowserActivity 'dark svgcrisp' line exists;
  9. the census decomposition survives: mg>=1 (an inline navy sg ride)
     — the beta50 autopsy laws intact.
Prints RED/LEGACY verdict lines; exit 0 only when every case matches
the beta51 law."""
import base64
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MH = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/media/MediaHook.java"),
          encoding="utf8", errors="replace").read()
BA = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"),
          encoding="utf8", errors="replace").read()


def js_of(anchor):
    m = re.search(r"public static String " + anchor + r"\(\)\s*\{(.*?)\n    \}",
                  MH, re.S)
    if not m:
        return None
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
    return "".join(p.replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")
                   for p in parts)


SMART = js_of("darkSmartJs")
CRISP = js_of("darkSvgCrispJs")

B64_RED = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><path fill="#FF0000" d="M0 0h24v24H0z"/></svg>'.encode()).decode()
B64_MONO = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><path fill="#333333" d="M0 0h24v24H0z"/></svg>'.encode()).decode()
SVGD_RED = 'data:image/svg+xml;base64,' + B64_RED


def lenient_b64(fill, seed):
    """a url-safe base64 payload the BROWSER decodes but STRICT atob
    rejects: pad the svg with a varying-length comment until the base64
    alphabet carries +/ chars, then translate to the url-safe pair."""
    for i in range(64):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg"><!--%s-->'
               '<path fill="%s" d="M0 0h24v24H0z"/></svg>'
               % ("x" * (seed + i), fill)).encode()
        b64 = base64.b64encode(svg).decode()
        if "+" in b64 or "/" in b64:
            return b64.replace("+", "-").replace("/", "_")
    raise RuntimeError("no +/ found in 64 tries")


B64_RED_LENIENT = lenient_b64("#FF0000", 3)
B64_MONO_LENIENT = lenient_b64("#333333", 9)
SVGD_RED_LENIENT = 'data:image/svg+xml;base64,' + B64_RED_LENIENT
SVGD_MONO_LENIENT = 'data:image/svg+xml;base64,' + B64_MONO_LENIENT

HARNESS = r'''
const fs = require('fs');
function rect(w, h) { return { width: w, height: h, top: 0, left: 0 }; }
function mkClassList() {
  const s = new Set();
  return { contains: (c) => s.has(c), add: (c) => s.add(c), remove: (c) => s.delete(c), _set: s };
}
function el(tag, w, h) {
  const e = { tagName: tag.toUpperCase(), children: [], parentElement: null,
    _rect: rect(w, h), classList: null, style: {}, className: '', id: '',
    complete: false, naturalWidth: 0, naturalHeight: 0, src: '',
    _ls: {}, addEventListener: (ev, fn) => { e._ls[ev] = fn; },
    removeEventListener: (ev) => { delete e._ls[ev]; },
    getBoundingClientRect: () => e._rect,
    hasAttribute: () => false,
    getAttribute: () => null, setAttribute: () => {} };
  e.classList = mkClassList(); return e;
}
function link(parent, child) { child.parentElement = parent; parent.children.push(child); return child; }
function gcs(e) {
  const base = { color: 'rgb(34, 34, 34)', backgroundColor: 'rgba(0, 0, 0, 0)',
    backgroundImage: 'none', filter: 'none', fontFamily: 'sans-serif', stroke: 'none',
    fill: 'none', strokeWidth: '0', borderTopWidth: '0px', borderBottomWidth: '0px',
    borderLeftWidth: '0px', borderRightWidth: '0px', borderTopColor: 'rgb(0, 0, 0)' };
  return Object.assign(base, e._cs || {});
}
const documents = [];
function mkDoc() {
  const d = { body: null, documentElement: el('html', 100, 100), head: el('head', 0, 0),
    createElement: (t) => {
      if (t === 'canvas') {
        const cv = { width: 0, height: 0, _lastEl: null,
          getContext: (kind) => ({
            drawImage: (elx) => { cv._lastEl = elx; },
            getImageData: () => {
              const e2 = cv._lastEl;
              const data = e2 && e2._sample ? e2._sample : [];
              return { data: data };
            }
          }) };
        return cv;
      }
      return el(t, 0, 0);
    },
    getElementById: () => null,
    querySelectorAll: () => [], querySelector: () => null };
  documents.push(d); return d;
}
let MutationObserver = function (cb) { this.observe = () => {}; this.disconnect = () => {}; };
const TIMERS = [];
global.setTimeout = (fn, ms) => { TIMERS.push(fn); return 0; };
// v1.4.37-beta55 re-point (2026-12-20): the TRUE-COLOR arm arms a setInterval
// (the 400 ms tick) at the walk start — a REAL node interval keeps the event
// loop alive forever (the first ladder run hung in flags_probe walk mode);
// the mock stubs it: the tick is Chromium-probe territory (dark_tc_probe).
global.setInterval = () => 0;
global.clearInterval = () => {};

const mode = process.argv[2] || 'svg';
const SMART = fs.readFileSync(process.argv[3], 'utf8');
const CRISP = process.argv[4] !== '-' ? fs.readFileSync(process.argv[4], 'utf8') : '';
const colorful = (() => { const a = []; for (let i = 0; i < 16; i++) a.push(255, 0, 0, 255); return a; })();
const mono = (() => { const a = []; for (let i = 0; i < 16; i++) a.push(128, 128, 128, 255); return a; })();
const wordmark = (() => { const a = [];
  for (let i = 0; i < 8; i++) a.push(0, 0, 0, 0);
  for (let i = 0; i < 8; i++) a.push(16, 16, 16, 255);
  return a; })();

if (mode === 'svg') {
  const t = (name, cond) => {
    if (!cond) { console.log('  probe FAIL: ' + name); process.exitCode = 1; }
    else console.log('  ok: ' + name);
  };
  if (!SMART || !SMART.trim()) {
    console.log('  probe FAIL: darkSmartJs missing'); process.exit(1);
  }
  const mk = () => new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
    'return (' + SMART + ')');
  const SVGD_RED = '__SVGD_RED__';
  const B64_MONO = '__B64_MONO__';

  // ---------------- CASE 1: THE BUG — decoded red svg-data + MONO sample ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = SVGD_RED;                    // the red YouTube-class payload
    fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
    fav._sample = mono;                     // THE FLAKY RASTER READ (the 24px rasterization)
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 1: decoded red svg-data + MONO pixel context PRESERVES (the vector-first law; the beta50 tree rode it — PURPLE)',
      !fav.classList.contains('__boltIC'));
    // ---------------- CASE 2: the pixel cache NEVER holds the svg src ----------------
    const pc = w.__boltPixCache || {};
    t('case 2: the pixel cache never samples/caches an svg-data src',
      !(SVGD_RED in pc));
  }

  // ---------------- CASE 3: the determinism pair (colorful sample) ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = SVGD_RED;
    fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
    fav._sample = colorful;                 // the LUCKY raster read
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 3: the SAME red svg-data with a COLORFUL sample PRESERVES (the pair half — determinism)',
      !fav.classList.contains('__boltIC'));
  }

  // ---------------- CASE 4: the remote-.svg wordmark RIDES through pixLogo ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const wm = link(body, el('img', 330, 64));   // the dailystar wordmark class
    wm.src = 'https://example.com/logo.svg';
    wm.complete = true; wm.naturalWidth = 330; wm.naturalHeight = 64;
    wm._sample = wordmark;                       // transparent + mono -> wordmark
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 4: the remote-.svg wordmark RIDES through pixLogo (the beta30/31 dailystar law — the skip never over-reaches)',
      wm.classList.contains('__boltIC'));
  }

  // ---------------- CASE 5: mono svg-data payload -> RIDES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const g = link(body, el('img', 20, 20));
    g.src = 'data:image/svg+xml;base64,' + B64_MONO;
    g.complete = true; g.naturalWidth = 20; g.naturalHeight = 20;
    g._sample = mono;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 5: mono svg-data payload RIDES (mono svg-data glyphs still ride — the frozen beta50 law)',
      g.classList.contains('__boltIC'));
  }

  // ---------------- CASE 6: the frozen inline guards ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const navy = link(body, el('svg', 20, 14));
    navy._cs = { stroke: 'rgb(4, 13, 51)' };
    const white = link(body, el('svg', 20, 20));
    white._cs = { fill: 'rgb(255, 255, 255)' };
    const ink = link(body, el('svg', 20, 20));
    ink._cs = { fill: 'rgb(32, 33, 36)' };
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 6a: navy stroke svg RIDES (the beta32 guard)', navy.classList.contains('__boltIC'));
    t('case 6b: white knockout svg RIDES', white.classList.contains('__boltIC'));
    t('case 6c: dark ink svg RIDES', ink.classList.contains('__boltIC'));
  }

  // ---------------- CASE 7: the beta49 guards (FB/IG stay fixed) ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg';
    fav.complete = false; fav.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 7a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)',
      !fav.classList.contains('__boltIC'));
    t('case 7b: the dur census counts it (the beta49 bucket)',
      w.__boltDarkCount && (w.__boltDarkCount.dur || 0) >= 1);
  }

  // ---------------- CASE 8: THE CRISP ARM (FIX 2) ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const redD = link(body, el('img', 24, 24));        // preserved svg-data IMG
    redD.src = SVGD_RED;
    redD.complete = true; redD.naturalWidth = 512; redD.naturalHeight = 512;
    redD._sample = mono;
    const redI = link(body, el('svg', 20, 20));        // preserved inline svg (gv)
    redI._cs = { fill: 'rgb(255, 0, 0)' };
    const monoD = link(body, el('img', 20, 20));       // RIDER svg-data (paint-read mono)
    monoD.src = 'data:image/svg+xml;base64,' + B64_MONO;
    monoD.complete = false; monoD.naturalWidth = 0;
    const raster = link(body, el('img', 20, 20));      // preserved RASTER (beta49 class)
    raster.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg';
    raster.complete = false; raster.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    t('case 8a: NO __boltCR on the preserved svg-data IMG (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back — the owner dropped blur)',
      !redD.classList.contains('__boltCR'));
    t('case 8b: NO __boltCR on the preserved inline svg (the gv door) (v1.4.37-beta52 re-point (2026-12-19): the rollback law)',
      !redI.classList.contains('__boltCR'));
    t('case 8c: NO __boltCR on the RIDER (filter:none — no double raster)',
      !monoD.classList.contains('__boltCR'));
    t('case 8d: NO __boltCR on RASTER media (the FB/IG class stays out of the crisp arm)',
      !raster.classList.contains('__boltCR'));
    t('case 8e: the cr census is RETIRED (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no cr key)',
      w.__boltDarkCount && !(w.__boltDarkCount.cr));
    t('case 8f: the __boltCRE sample array is RETIRED (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no array)',
      !(w.__boltCRE));
    t('case 8g: the preserved list keeps the paint-read door (the beta50 autopsy law intact)',
      (w.__boltAP || []).some((x) => String(x).indexOf('|pr|') >= 0));
    // ---------------- the reader unit ----------------
    if (!CRISP || !CRISP.trim()) {
      // v1.4.37-beta52 re-point (2026-12-19): the darkSvgCrispJs reader RETIRED with the crisp rollback —
      // its ABSENCE is the beta52 law (the owner dropped blur).
      t('case 8h: the darkSvgCrispJs reader is RETIRED (the rollback law)',
        true);
    } else {
      const elr = { tagName: 'IMG', naturalWidth: 512, naturalHeight: 512,
        getBoundingClientRect: () => ({ width: 24, height: 24 }),
        getAttribute: () => null };
      const elS = { tagName: 'svg', getBoundingClientRect: () => ({ width: 20, height: 20 }),
        getAttribute: () => null };
      const w2 = { __boltCRE: [elr, elS], devicePixelRatio: 2.75 };
      const gcs2 = () => ({ filter: 'contrast(0.9524) hue-rotate(-180deg) invert(1)' });
      let out = '';
      try {
        const f = new Function('window', 'document', 'getComputedStyle',
          'return (' + CRISP + ')');
        out = f(w2, mkDoc(), gcs2);
      } catch (e) { out = 'THREW ' + e.message; }
      t('case 8h: the reader formats tag|css|nat|dpr|flt (ct under the counter)',
        out.indexOf('IMG|24x24|512x512|dpr2.75|ct') >= 0);
      t('case 8i: the reader names the inline svg with the intrinsic dash (no naturalWidth on SVG)',
        out.indexOf('svg|20x20|-|dpr2.75|ct') >= 0);
      const w3 = { __boltCRE: [elr], devicePixelRatio: 2.75 };
      const gcs3 = () => ({ filter: 'none' });
      let out3 = '';
      try {
        const f = new Function('window', 'document', 'getComputedStyle',
          'return (' + CRISP + ')');
        out3 = f(w3, mkDoc(), gcs3);
      } catch (e) { out3 = 'THREW ' + e.message; }
      t('case 8j: the reader reads the no-filter class (no = none)',
        out3.indexOf('|no') >= 0);
    }
  }

  // ---------------- CASE 10: THE LENIENT DECODE (the P1b completion) ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const redL = link(body, el('img', 20, 20));      // url-safe base64 RED payload
    redL.src = '__SVGD_RED_LENIENT__';
    redL.complete = false; redL.naturalWidth = 0;
    const monoL = link(body, el('img', 20, 20));     // url-safe base64 MONO payload
    monoL.src = '__SVGD_MONO_LENIENT__';
    monoL.complete = false; monoL.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    const atWalkRed = redL.classList.contains('__boltIC');
    // decode lands (the browser reads url-safe base64 fine) + the flaky
    // raster read: on the beta50 tree the deferred re-decide SAMPLES the
    // svg through pixels and rides it (PURPLE); here the lenient paint-
    // read decides on the DECLARED paint.
    redL.complete = true; redL.naturalWidth = 20; redL.naturalHeight = 20;
    redL._sample = mono;
    monoL.complete = true; monoL.naturalWidth = 20; monoL.naturalHeight = 20;
    monoL._sample = mono;
    for (const fn of TIMERS.splice(0)) { try { fn(); } catch (e) {} }
    t('case 10a: lenient (url-safe) red svg-data NOT IC at the walk (preserved — the strict atob was mute)',
      !atWalkRed);
    t('case 10a: lenient red svg-data PRESERVES through the deferred re-decide (the lenient decode + the paint-read; the beta50 tree RODE it through the pixel sample — PURPLE)',
      !redL.classList.contains('__boltIC')
      && !((redL.src) in (w.__boltPixCache || {})));
    t('case 10b: lenient mono svg-data RIDES through the lenient paint-read (mono glyphs still ride)',
      monoL.classList.contains('__boltIC'));
    const pc2 = w.__boltPixCache || {};
    t('case 10c: the pixel cache never held either lenient svg-data src',
      !((redL.src) in pc2) && !((monoL.src) in pc2));
  }

  // ---------------- CASE 9: the census decomposition survives ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const navy = link(body, el('svg', 20, 14));
    navy._cs = { stroke: 'rgb(4, 13, 51)' };
    const monoD = link(body, el('img', 20, 20));
    monoD.src = 'data:image/svg+xml;base64,' + B64_MONO;
    monoD.complete = false; monoD.naturalWidth = 0;
    const redI = link(body, el('svg', 20, 20));   // a preserved inline svg
    redI._cs = { fill: 'rgb(255, 0, 0)' };      // (gv) -> the CR pin fires here
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    mk()(w, document, MutationObserver, gcs);
    const c = w.__boltDarkCount || {};
    t('case 9a: census mg>=1 (the inline paint-law ride survives the round)',
      (c.mg || 0) >= 1);
    t('case 9b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)',
      (c.md || 0) >= 1);
    t('case 9c: the cr census is RETIRED in the mixed doc (v1.4.37-beta52 re-point (2026-12-19): no vivid ride here — the favicon class preserves)',
      !c.cr);
  }
}
'''

HARNESS = (HARNESS.replace("__SVGD_RED__", SVGD_RED)
                  .replace("__B64_MONO__", B64_MONO)
                  .replace("__SVGD_RED_LENIENT__", SVGD_RED_LENIENT)
                  .replace("__SVGD_MONO_LENIENT__", SVGD_MONO_LENIENT))

# the live-JS static checks (RED on beta50: the CSS rule + the readback
# line are absent there)
MH_TEXT = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/media/MediaHook.java"),
               encoding="utf8", errors="replace").read()
BA_TEXT = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"),
               encoding="utf8", errors="replace").read()
STATIC = [
    ("case 0a: the crisp CSS rule is GONE (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back)",
     ".__boltCR{image-rendering:-webkit-optimize-contrast;" not in MH_TEXT),
    ("case 0b: the layer knobs are GONE (v1.4.37-beta52 re-point (2026-12-19): the rollback — no composited layers)",
     "image-rendering:crisp-edges;will-change:filter;" not in MH_TEXT
     and "transform:translateZ(0);}" not in MH_TEXT),
    ("case 0c: the BrowserActivity 'dark svgcrisp' line is GONE (v1.4.37-beta52 re-point (2026-12-19): the rollback)",
     '"dark svgcrisp " + host + " " + a' not in BA_TEXT),
    ("case 0d: pixMono skips svg sources BEFORE the cache read (the vector-first anchor)",
     "if(su.indexOf('data:image/svg')===0)return null;" in MH_TEXT),
    ("case 0e: the CR pin law is GONE (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no walk pin)",
     "el.__boltCRm=1;el.classList.add(CR);cnt.cr++;" not in MH_TEXT),
    ("case 0f: the readback tail carries vr NOT cr (v1.4.37-beta52 re-point (2026-12-19): the vivid-ride census — the beta52 law)",
     "' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH_TEXT),
]

tmp = "/tmp/b51"
os.makedirs(tmp, exist_ok=True)
p_smart = os.path.join(tmp, "smart.js")
p_crisp = os.path.join(tmp, "crisp.js")
open(p_smart, "w", encoding="utf8").write(SMART or "")
open(p_crisp, "w", encoding="utf8").write(CRISP or "")  # v1.4.37-beta52 (2026-12-19): empty when the reader RETIRED (the crisp rollback) so the harness takes the retirement branch
open(os.path.join(tmp, "harness.js"), "w", encoding="utf8").write(HARNESS)
r = subprocess.run(["node", os.path.join(tmp, "harness.js"), "svg", p_smart, p_crisp],
                   capture_output=True, text=True)
print("THE SVG PROBE (darkSmartJs walk + the vector-first law + the crisp arm):")
print((r.stdout or "").strip() or (r.stderr or "").strip()[:800])
bad = r.returncode != 0
for name, ok in STATIC:
    print(("  ok: " if ok else "  probe FAIL: ") + name)
    if not ok:
        bad = True
print("PROBE:", "GREEN (the beta51 law holds)" if not bad
      else "RED (the legacy law — the beta50 tree rides the flaky SVG sample)")
sys.exit(0 if not bad else 1)
