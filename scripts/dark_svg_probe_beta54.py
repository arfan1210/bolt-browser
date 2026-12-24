#!/usr/bin/env python3
"""dark_svg_probe_beta54.py — the beta54 RED->GREEN instrument (node
mock-DOM harness, the beta50/51/52/53 pattern). ONE COHERENT BUG (the
brain's beta54 brief, MAINTAINER 8e7df56; the owner's 12-19 17:22
beta53 log): the YouTube inline favicon STILL rode on beta53 — vr=1 +
vividride=svg|inline|sg|#D93025 — while the IMG-data-svg half now
preserved (IMG|dsvg|pr|#EA4335 in the preserved list), and IMDb yellow
went off too. ROOT (confirmed live this round): monoOf's ROOT-PAINT
legs decide to ride on gray(root fill/stroke) WITHOUT any child consult
(only the root-none leg calls childPaintDark) — a gray/dark ROOT fill
+ a vivid red child rides via the root-fill leg; the beta53 handback's
own probe case 6a pinned exactly this other-door rider. THE HANDS'
ADDITION (the brief's wiring list named only monoOf): darkSvgEl — the
RESCUE pass's svg read — carries the SAME hole on its root-paint half
(f/s lum<0.2, no child consult): without the rescue veto the walk
preserve would be undone at the rescue sweep. THE FIX LAW (the vivid-
child veto made UNIVERSAL): when a root-paint leg would ride (gray
true), consult childVividHex; a vivid child paint ANYWHERE preserves
the svg through the cp door with the REAL vivid hex (leg 1/2/3), and
the rescue's dark verdict gets the same veto. Perf: childVividHex
bounded 32 getComputedStyle reads, only at ride decisions.
  THE CASES (RED on the beta53 tree / GREEN here):
  1. THE BUG (the YouTube class): dark root fill + vivid #D93025 child
     -> PRESERVES + the cp entry names #D93025 + vr=0 (beta53 rode it,
     vr=1);
  1b. the IMDb class: dark root fill + vivid #F5C518 child -> PRESERVES
     + cp|#F5C518 + vr=0;
  1c. the ROOT-STROKE leg: gray root stroke + vivid child -> preserves;
  1d. the BOTH leg: gray fill + gray stroke + vivid child -> preserves;
  1e. THE RESCUE DOOR (the hands' addition): a saturated-dark root
     (spread>64: the walk gv-preserves on BOTH trees; lum<0.2: the
     rescue's dark) + a vivid child -> the rescue pass never re-rides
     it (beta53: walk preserved, RESCUE inverted it; census rescue=1);
  2-5. the root-none beta52/53 laws ride unchanged (first-8 vivid child
     preserves; dark child fill rides; dark child strokes ride; light
     knockout preserves);
  6. THE HONEST BOUND: dark root + 32 painted children + the vivid
     33rd -> RIDES with vr=0 (both scans cap at 32 — the bound is
     documented, not silent; real favicons do not carry 32 painted
     shapes before the vivid part);
  7. census mg>=1 (a root-paint rider with NO vivid child still rides)
     + md>=1 (the svg-data paint-read mono);
  8. the frozen guards: navy root-stroke rides, white root-fill rides,
     dark root-fill ink rides (NO vivid children — the veto never
     over-reaches), red svg-data preserves, mono svg-data rides, FB/IG
     raster-data preserves + dur, NO __boltCR;
  9. the pixel cache never holds an svg-data src (beta51);
  10. the reader unit: the vividride segment appended when the
      watchdog fired / omitted when it did not (vr is now the pure
      tripwire: a nonzero vr in a field log names a door the universal
      veto missed).
Prints RED/LEGACY verdict lines; exit 0 only when every case matches
the beta54 law."""
import base64
import os
import re
import subprocess
import sys

ROOT = os.environ.get("BOLT_PROBE_ROOT") or os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))
MH = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/media/MediaHook.java"),
          encoding="utf8", errors="replace").read()
BA = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"),
          encoding="utf8", errors="replace").read()
CJ = open(os.path.join(ROOT, "scripts/check_dark_js.py"),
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
AUTOP = js_of("darkAutopsyJs")

B64_RED = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><path fill="#FF0000" d="M0 0h24v24H0z"/></svg>'.encode()).decode()
B64_MONO = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><path fill="#333333" d="M0 0h24v24H0z"/></svg>'.encode()).decode()
SVGD_RED = 'data:image/svg+xml;base64,' + B64_RED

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
// the beta52 mock extension (rides this round): child SHAPES — the svg
// root's querySelectorAll returns its child shapes (the walk reads them
// through computed styles)
function mkShapes(svgEl, defs) {
  svgEl._kids = [];
  for (const d of defs) {
    const c = el(d.tag || 'path', 0, 0);
    c._cs = d.cs || {};
    svgEl._kids.push(c);
    link(svgEl, c);
  }
  svgEl.querySelectorAll = () => svgEl._kids;
  return svgEl;
}
function gcs(e) {
  const base = { color: 'rgb(101, 103, 115)', backgroundColor: 'rgba(0, 0, 0, 0)',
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

const SMART = fs.readFileSync(process.argv[2], 'utf8');
const AUTOP = process.argv[3] !== '-' ? fs.readFileSync(process.argv[3], 'utf8') : '';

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
const YT_RED = 'rgb(217, 48, 37)';      // #D93025 — the YouTube play-button red (the owner's log hex)
const IMDB_Y = 'rgb(245, 197, 24)';    // #F5C518 — the IMDb yellow
const NAVY = 'rgb(4, 13, 51)';         // #040D33 — the beta32 hamburger ink
const DK_INK = 'rgb(32, 33, 36)';       // #202124 — the dark root-fill ink
const SAT_DK = 'rgb(120, 0, 20)';       // spread 120 (the walk gv-preserves) + lum<0.2 (the rescue rides)

// ---------------- CASE 1: THE BUG — the dark-root YouTube favicon ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const fav = link(body, el('svg', 20, 20));   // the YouTube inline favicon class
  fav._cs = { fill: DK_INK };                   // the gray/dark ROOT fill (passes gray)
  mkShapes(fav, [
    { cs: { fill: NAVY } },
    { cs: { fill: NAVY } },
    { cs: { fill: YT_RED } },                   // the red play-button — the vivid child
    { cs: { fill: 'rgb(255, 255, 255)' } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1: the dark-root + vivid-#D93025-child svg PRESERVES (the universal veto at the root-fill leg — the beta53 tree rode it, vr=1)',
    !fav.classList.contains('__boltIC'));
  t('case 1b: the cp preserve entry names the REAL vivid hex (the favicon preserved with its #D93025)',
    (w.__boltAP || []).some((x) => String(x).indexOf('cp|#D93025') >= 0));
  t('case 1c: no vivid ride in this doc (vr=0 — the acceptance census; the beta53 tree read vr=1 here)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
}

// ---------------- CASE 1b: the IMDb class — the yellow child ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const imdb = link(body, el('svg', 20, 20));
  imdb._cs = { fill: DK_INK };                  // the black root
  mkShapes(imdb, [
    { cs: { fill: IMDB_Y } },                   // the yellow wordmark glyph
    { cs: { fill: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1b-block: the dark-root + vivid-#F5C518-child svg PRESERVES (the IMDb class — the same root-paint door)',
    !imdb.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#F5C518') >= 0)
    && ((w.__boltDarkCount || {}).vr || 0) === 0);
}

// ---------------- CASE 1c: the ROOT-STROKE leg ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const st = link(body, el('svg', 20, 20));
  st._cs = { stroke: NAVY };                    // the gray root STROKE (leg 2's ride half)
  mkShapes(st, [
    { cs: { fill: NAVY } },
    { cs: { fill: YT_RED } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1c-block: the gray-root-STROKE + vivid-child svg PRESERVES (the universal veto at leg 2)',
    !st.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#D93025') >= 0));
}

// ---------------- CASE 1d: the BOTH leg (fill + stroke) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const bo = link(body, el('svg', 20, 20));
  bo._cs = { fill: DK_INK, stroke: NAVY };      // both root paints gray -> leg 3's ride half
  mkShapes(bo, [
    { cs: { fill: NAVY } },
    { cs: { fill: YT_RED } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1d-block: the gray-fill + gray-stroke root with a vivid child PRESERVES (the universal veto at leg 3)',
    !bo.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#D93025') >= 0));
}

// ---------------- CASE 1e: THE RESCUE DOOR (the hands' addition) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  const fav = link(body, el('svg', 20, 20));
  fav._cs = { fill: SAT_DK };                   // spread 120: the walk gv-preserves on BOTH trees
  mkShapes(fav, [
    { cs: { fill: NAVY } },
    { cs: { fill: YT_RED } }]);                 // the vivid child — the rescue must not invert over it
  // selector-aware: the walk query ('*') stays empty (the parity pass drives
  // the verdict), but the RESCUE candidate query ('img,svg') surfaces the
  // favicon — rescuePass runs at the walk end, synchronously, inside mk()
  body.querySelectorAll = (sel) => sel === 'img,svg' ? [ fav ] : [];
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1e: THE RESCUE DOOR: the walk-preserved saturated-dark-root svg with a vivid child STAYS PRESERVED (the rescue pass never re-rides it — the beta53 tree had the walk preserve + the RESCUE invert it)',
    !fav.classList.contains('__boltIC'));
  t('case 1e2: the rescue census stays 0 for it (cnt.rescue never counted the favicon)',
    ((w.__boltDarkCount || {}).rescue || 0) === 0);
}

// ---------------- CASE 2: the root-none laws ride unchanged (beta52/53) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const fav = link(body, el('svg', 20, 20));
  mkShapes(fav, [
    { cs: { fill: YT_RED } },
    { cs: { fill: 'rgb(255, 255, 255)' } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 2: a root-none svg with the vivid child FIRST still preserves (the beta52 child-paint law rides unchanged)',
    !fav.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#D93025') >= 0));
}

// ---------------- CASE 3: a DARK child FILL rides ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const g = link(body, el('svg', 20, 14));
  mkShapes(g, [{ cs: { fill: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)',
    g.classList.contains('__boltIC'));
}

// ---------------- CASE 4: dark child STROKES ride (the beta32 guard) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const ham = link(body, el('svg', 20, 14));
  mkShapes(ham, [{ cs: { stroke: NAVY } }, { cs: { stroke: NAVY } }, { cs: { stroke: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 4: dark child STROKES ride (the frozen beta32 hamburger guard)',
    ham.classList.contains('__boltIC'));
}

// ---------------- CASE 5: a light child fill preserves (the knockout class) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const k = link(body, el('svg', 20, 20));
  mkShapes(k, [{ cs: { fill: 'rgb(255, 255, 255)' } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 5: a light child fill preserves at face value (the knockout class)',
    !k.classList.contains('__boltIC'));
}

// ---------------- CASE 6: THE HONEST BOUND — the vivid 33rd under a dark root ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const bound = link(body, el('svg', 20, 20));
  bound._cs = { fill: DK_INK };
  const defs = [];
  for (let i = 0; i < 32; i++) defs.push({ cs: { fill: NAVY } });
  defs.push({ cs: { fill: YT_RED } });          // the vivid 33rd — beyond both 32-caps
  mkShapes(bound, defs);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 6: THE HONEST BOUND: the dark-root 32-painted-child + vivid-33rd svg RIDES (both scans cap at 32 — documented, not silent)',
    bound.classList.contains('__boltIC')
    && ((w.__boltDarkCount || {}).vr || 0) === 0);
}

// ---------------- CASE 7: the census decomposition ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const navyRoot = link(body, el('svg', 20, 14));  // a root-paint rider with NO vivid child (mg)
  navyRoot._cs = { stroke: NAVY };
  const monoD = link(body, el('img', 20, 20));    // an svg-data paint-read mono (md)
  monoD.src = 'data:image/svg+xml;base64,' + B64_MONO;
  monoD.complete = false; monoD.naturalWidth = 0;
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  const c = w.__boltDarkCount || {};
  t('case 7a: census mg>=1 (a root-paint rider with NO vivid child still rides — the veto never over-reaches)',
    (c.mg || 0) >= 1);
  t('case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)',
    (c.md || 0) >= 1);
}

// ---------------- CASE 8: the frozen guards ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const navyRoot = link(body, el('svg', 20, 14));  // the ROOT-stroke navy (beta32 f/s legs)
  navyRoot._cs = { stroke: 'rgb(4, 13, 51)' };
  const whiteRoot = link(body, el('svg', 20, 20)); // the ROOT-fill white knockout
  whiteRoot._cs = { fill: 'rgb(255, 255, 255)' };
  const inkRoot = link(body, el('svg', 20, 20));   // the ROOT-fill dark ink (NO vivid children)
  inkRoot._cs = { fill: 'rgb(32, 33, 36)' };
  const redD = link(body, el('img', 24, 24));       // the red svg-data IMG (beta50/51 law)
  redD.src = SVGD_RED;
  redD.complete = true; redD.naturalWidth = 24; redD.naturalHeight = 24;
  const monoG = link(body, el('img', 20, 20));      // the mono svg-data glyph (beta50 law)
  monoG.src = 'data:image/svg+xml;base64,' + B64_MONO;
  monoG.complete = true; monoG.naturalWidth = 20; monoG.naturalHeight = 20;
  const raster = link(body, el('img', 20, 20));     // the FB/IG raster data (beta49 law)
  raster.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg';
  raster.complete = false; raster.naturalWidth = 0;
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 8a: navy ROOT-stroke svg rides (the beta32 guard — no vivid children under it)',
    navyRoot.classList.contains('__boltIC'));
  t('case 8b: white ROOT-fill knockout rides',
    whiteRoot.classList.contains('__boltIC'));
  t('case 8c: dark ROOT-fill ink rides (the veto never over-reaches a no-vivid-child svg)',
    inkRoot.classList.contains('__boltIC'));
  t('case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)',
    !redD.classList.contains('__boltIC'));
  t('case 8e: mono svg-data glyph RIDES (the frozen beta50 law)',
    monoG.classList.contains('__boltIC'));
  t('case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)',
    !raster.classList.contains('__boltIC'));
  t('case 8g: the dur census counts it (the beta49 bucket)',
    w.__boltDarkCount && (w.__boltDarkCount.dur || 0) >= 1);
  t('case 8h: NO __boltCR class anywhere (the crisp arm stays retired — the beta52 rollback law)',
    !redD.classList.contains('__boltCR')
    && !((w.__boltDarkCount || {}).cr));
}

// ---------------- CASE 9: the pixel cache never holds svg-data (beta51 law) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const fav = link(body, el('img', 20, 20));
  fav.src = SVGD_RED;
  fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  const pc = w.__boltPixCache || {};
  t('case 9: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)',
    !(SVGD_RED in pc));
}

// ---------------- CASE 10: the autopsy reader unit (the vividride segment) ----------------
if (!AUTOP || !AUTOP.trim()) {
  t('case 10: the darkAutopsyJs reader rides MediaHook', false);
} else {
  const runReader = (au, ap, vr) => {
    const w2 = { __boltAU: au, __boltAP: ap, __boltVR: vr };
    let out = '';
    try {
      const f = new Function('window', 'return (' + AUTOP + ')');
      out = f(w2);
    } catch (e) { out = 'THREW ' + e.message; }
    return out;
  };
  const withVr = runReader(['svg|inline|sg|#656773'], ['svg|inline|cp|#D93025'],
    ['svg|inline|sg|#D93025']);
  t('case 10a: the reader appends the vividride segment with the vivid hex (the tripwire channel lives)',
    withVr.indexOf('vividride=svg|inline|sg|#D93025') >= 0
    && withVr.indexOf('preserved=svg|inline|cp|#D93025') >= 0);
  const noVr = runReader(['svg|inline|sg|#656773'], ['svg|inline|gv|#0B57D0'], []);
  t('case 10b: the reader omits the vividride segment when the watchdog never fired',
    noVr.indexOf('vividride') < 0);
}
'''

HARNESS = (HARNESS.replace("__SVGD_RED__", SVGD_RED)
                  .replace("__B64_MONO__", B64_MONO))

# the live-JS static checks (RED on the beta53 tree: the universal veto
# is absent there — the three root-paint legs still ride-first and
# darkSvgEl's root-paint half still answers without the child consult)
STATIC = [
    ("case 0a: the leg-1 veto rides (root-fill gray -> childVividHex -> cp preserve)",
     "if(g1){var vc1=childVividHex(el);" in MH
     and "if(vc1){markP(el,'cp',hexOf(vc1));return false;}" in MH),
    ("case 0b: the leg-2 veto rides (root-stroke gray -> the same veto)",
     "if(g2){var vc2=childVividHex(el);" in MH
     and "if(vc2){markP(el,'cp',hexOf(vc2));return false;}" in MH),
    ("case 0c: the leg-3 veto rides (both-gray -> the same veto)",
     "if(g3a&&g3b){var vc3=childVividHex(el);" in MH
     and "if(vc3){markP(el,'cp',hexOf(vc3));return false;}" in MH),
    ("case 0d: the RESCUE veto rides (darkSvgEl's root-paint half -> the same veto — the hands' addition to the brief's wiring list)",
     "var rdt=(f!==null&&f<0.2)||(s!==null&&s<0.2);" in MH
     and "if(rdt){var vcr=childVividHex(el);if(vcr)return false;}" in MH),
    ("case 0e: the old ride-first leg shapes are GONE (the three legs never ride before the child consult)",
     'if(g1){mark(el,\'sg\',hexOf(f));}' not in MH
     and 'if(g2){mark(el,\'sg\',hexOf(s));}' not in MH
     and 'if(g3a&&g3b){mark(el,\'sg\',hexOf(f));}' not in MH
     and 'return (f!==null&&f<0.2)||(s!==null&&s<0.2);}catch(e){return false}}' not in MH),
    ("case 0f: the childVividHex call census (the definition + the mark watchdog + 3 legs + the rescue = 6)",
     MH.count("childVividHex(el)") == 6),
    ("case 0g: the beta52/53 laws survive (the 32-caps + the child-paint law + the vivid-ride diag)",
     "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];" in MH
     and "seen<8" not in MH and "seen<16" not in MH
     and "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in MH
     and "markP(el,'cp',hexOf(vch));" in MH
     and "mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH # v1.4.37-beta61 re-point (2026-12-21): the census grew the doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)
     and "window.__boltVR.push(" in MH
     and "' vividride='+v" in MH),
    ("case 0h: the crisp rollback stays retired (the beta52 law)",
     ".__boltCR{" not in MH
     and "function svgMedia(el){try{" not in MH
     and "String darkSvgCrispJs" not in MH
     and "MediaHook.darkSvgCrispJs()" not in BA
     and '"darkSvgCrispJs"' not in CJ),
    ("case 0i: the rescue parity survives beside the veto (darkSvgEl's child-paint read)",
     "var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400]),
]

tmp = "/tmp/b54"
os.makedirs(tmp, exist_ok=True)
p_smart = os.path.join(tmp, "smart.js")
p_autop = os.path.join(tmp, "autop.js")
open(p_smart, "w", encoding="utf8").write(SMART or "")
open(p_autop, "w", encoding="utf8").write(AUTOP or "-")
open(os.path.join(tmp, "harness.js"), "w", encoding="utf8").write(HARNESS)
r = subprocess.run(["node", os.path.join(tmp, "harness.js"), p_smart, p_autop],
                   capture_output=True, text=True)
print("THE SVG PROBE (darkSmartJs walk + the universal vivid-child veto + the rescue-door veto):")
print((r.stdout or "").strip() or (r.stderr or "").strip()[:1200])
bad = r.returncode != 0
for name, ok in STATIC:
    print(("  ok: " if ok else "  probe FAIL: ") + name)
    if not ok:
        bad = True
print("PROBE:", "GREEN (the beta54 law holds)" if not bad
      else "RED (the beta53 tree rides the root-paint + rescue doors — the vivid child never consulted)")
sys.exit(0 if not bad else 1)
