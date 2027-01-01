#!/usr/bin/env python3
"""dark_svg_probe_beta53.py — the beta53 RED->GREEN instrument (node
mock-DOM harness, the beta50/51/52 pattern). ONE COHERENT BUG (the brain's
beta53 brief): the YouTube favicon STILL rode on beta52 — the beta52
vivid-ride watchdog NAMED it: the owner's 12-19 14:18 log reads vr=1 +
vividride=svg|inline|sg|#D93025 (Google red, vivid) while the ride list
carried the favicon as svg|inline|sg. ROOT: childPaintDark's verdict loop
caps at seen<8 painted children; the red play-button is the 9th+ painted
child (the mono circle/rect shapes first), so the loop never reaches it
-> dark=true -> rides via sg. The watchdog childVividHex scans seen<16
and finds it — the beta52 handback §6/§8 + probe case 6a predicted
exactly this 8-cap gap.
  THE FIX LAW: widen childPaintDark's verdict scan from seen<8 to
  seen<32 (>= the watchdog's 16; margin for deeper icons). The vivid veto
  already wins after the loop (if(viv)return false; if(dark)return
  true;), so widening the cap is sufficient — the vivid 9th child is
  now SEEN -> preserved through the cp door with the REAL vivid hex.
  childVividHex aligns to the same bound (32): the watchdog's coverage
  may never fall below the verdict's (the rides that remain are doors
  the verdict never consults — the root-paint legs — and there the
  watchdog is the only diag voice). Perf: bounded 32 getComputedStyle
  reads, only on root-none SVGs (verdict) / SVG ride marks (watchdog) —
  negligible.
  THE CASES (RED on the beta52 tree / GREEN here):
  1. THE BUG: 8 dark children + a vivid 9th (the favicon class) ->
     PRESERVES + the cp entry names the REAL vivid hex + vr=0 (the
     acceptance census; beta52 rode it, vr=1);
  1b. the deeper margin: 24 dark children + a vivid 25th -> PRESERVES
     (the 32 window);
  1c. THE HONEST BOUND: 32 dark children + a vivid 33rd -> RIDES with
     vr=0 (the bounded scan stops at 32 — real favicons do not carry 32
     painted shapes before the vivid part; the bound is documented, not
     silent);
  2. a FIRST-8 vivid child fill preserves (the beta52 law rides
     unchanged);
  3. a DARK child FILL rides; 4. dark child STROKES ride (the beta32
     hamburger guard); 5. a light child fill preserves (the knockout
     class);
  6a. the watchdog still names OTHER-door corpses: a root-dark-fill
     svg (rides through the root-paint leg, the verdict never
     consulted) with a vivid child -> rides + vr>=1 + __boltVR + the
     ride mark records the vivid hex;
  6b. THE ALIGNMENT'S OWN CASE: the same root-dark-fill ride with the
     vivid child at painted-position 17 (beyond the old 16 cap, inside
     the new 32) -> the watchdog names it (beta52's 16-cap was blind
     there: vr=0);
  7. census mg>=1 + md>=1 (the beta50 decomposition survives);
  8. the frozen guards: navy root-stroke rides, white root-fill rides,
     dark root-fill rides, mono svg-data rides, red svg-data preserves
     (the beta50/51 laws), FB/IG raster-data preserves + dur>=1 (the
     beta49 law), NO __boltCR (the crisp arm stays retired);
  9. the pixel cache never holds an svg-data src (the beta51
     vector-first law rides this round untouched);
  10. the reader unit: darkAutopsyJs appends 'vividride=...' when the
      watchdog fired and omits the segment when it did not.
v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto
closed the root-paint door the case-6 rider pinned — the rider PRESERVES
now (vr=0; the __boltVR tripwire stays armed). Prints RED/LEGACY verdict
lines; exit 0 only when every case matches
the beta53 law as re-pointed by beta54."""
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
const RED_FILL = 'rgb(234, 67, 53)';     // #EA4335 — the favicon red
const NAVY = 'rgb(4, 13, 51)';           // #040D33 — the beta32 hamburger ink
const DK_INK = 'rgb(32, 33, 36)';         // #202124 — the dark root-fill ink

// ---------------- CASE 1: THE BUG — 8 dark children + the vivid 9th ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const fav = link(body, el('svg', 20, 20));   // the YouTube favicon class
  const defs = [];
  for (let i = 0; i < 8; i++) defs.push({ cs: { fill: NAVY } });  // the mono circle/rect shapes
  defs.push({ cs: { fill: RED_FILL } });        // the red play-button — the vivid 9th+ painted child
  defs.push({ cs: { fill: 'rgb(255, 255, 255)' } });
  mkShapes(fav, defs);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1: the 8-dark + vivid-9th svg PRESERVES (the verdict now reaches the 9th painted child — the beta52 tree rode it, vr=1)',
    !fav.classList.contains('__boltIC'));
  t('case 1b: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)',
    (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
  t('case 1c: no vivid ride in this doc (vr=0 — the round\'s acceptance census; the beta52 tree read vr=1 here)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
}

// ---------------- CASE 1d: the deeper margin — 24 dark + the vivid 25th ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const deep = link(body, el('svg', 20, 20));
  const defs = [];
  for (let i = 0; i < 24; i++) defs.push({ cs: { fill: NAVY } });
  defs.push({ cs: { fill: RED_FILL } });        // the vivid 25th — beyond beta52's 8, inside the 32
  mkShapes(deep, defs);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1d: the 24-dark + vivid-25th svg PRESERVES (the 32-painted-child window)',
    !deep.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
}

// ---------------- CASE 1e: THE HONEST BOUND — 32 dark + the vivid 33rd ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const bound = link(body, el('svg', 20, 20));
  const defs = [];
  for (let i = 0; i < 32; i++) defs.push({ cs: { fill: NAVY } });
  defs.push({ cs: { fill: RED_FILL } });        // the vivid 33rd — beyond the 32-cap (both trees ride)
  mkShapes(bound, defs);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1e: THE HONEST BOUND: the 32-dark + vivid-33rd svg RIDES (the bounded scan stops at 32 painted children — documented, not silent)',
    bound.classList.contains('__boltIC')
    && ((w.__boltDarkCount || {}).vr || 0) === 0);
}

// ---------------- CASE 2: a FIRST-8 vivid child fill preserves (the beta52 law) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const fav = link(body, el('svg', 20, 20));
  mkShapes(fav, [
    { cs: { fill: RED_FILL } },
    { cs: { fill: 'rgb(255, 255, 255)' } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 2: a root-none svg with the vivid child FIRST still preserves (the beta52 child-paint law rides unchanged)',
    !fav.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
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

// ---------------- CASE 4: a DARK child STROKE rides (the beta32 guard) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const ham = link(body, el('svg', 20, 14));   // the dailystar hamburger class
  mkShapes(ham, [{ cs: { stroke: NAVY } }, { cs: { stroke: NAVY } }, { cs: { stroke: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 4: dark child STROKES ride (the frozen beta32 hamburger guard — the navy ink within the first 8)',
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

// ---------------- CASE 6a: the OTHER-door rider (v1.4.37-beta54 re-point
// (2026-12-19): the universal vivid-child veto closed the root-paint
// door this instrument pinned — the rider PRESERVES now (vr=0; the cp
// entry names the vivid hex); the watchdog stays armed as the pure
// tripwire: a nonzero vr in a field log names a door the veto missed) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  // a root-DARK-fill svg with a vivid child: the rider the beta54
  // universal veto must catch (the beta53 tree rode it through the
  // root-paint leg, the verdict never consulted)
  const rd = link(body, el('svg', 20, 20));
  rd._cs = { fill: DK_INK };
  mkShapes(rd, [{ cs: { fill: NAVY } }, { cs: { fill: RED_FILL } }, { cs: { fill: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 6a: the root-dark-fill svg with a vivid child PRESERVES (v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto closed the root-paint door — the beta53 tree rode it, vr=1)',
    !rd.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
  t('case 6b: no vivid ride in this doc (v1.4.37-beta54 re-point (2026-12-19): vr=0 — the tripwire armed, nothing to count; the beta53 tree read vr=1 here)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
  t('case 6c: no vividride sample (the __boltVR array stays empty — no ride to sample) (v1.4.37-beta54 re-point (2026-12-19))',
    !(w.__boltVR || []).length);
  t('case 6d: no ride mark at all (the corpse class the watchdog hunted is dead at every root-paint door) (v1.4.37-beta54 re-point (2026-12-19))',
    !(w.__boltAU || []).length);
}

// ---------------- CASE 6e: THE ALIGNMENT — the vivid child at painted-position 17 ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const rd = link(body, el('svg', 20, 20));
  rd._cs = { fill: DK_INK };
  const defs = [];
  for (let i = 0; i < 16; i++) defs.push({ cs: { fill: NAVY } }); // 16 painted dark children
  defs.push({ cs: { fill: RED_FILL } });                          // the vivid 17th — beyond beta52's 16-cap watchdog
  mkShapes(rd, defs);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 6e: the vivid 17th painted child under a dark root PRESERVES too (v1.4.37-beta54 re-point (2026-12-19): the universal veto sees it within the 32 window — the beta53 tree rode it, vr=1)',
    !rd.classList.contains('__boltIC')
    && ((w.__boltDarkCount || {}).vr || 0) === 0);
}

// ---------------- CASE 7: the census decomposition ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const ham = link(body, el('svg', 20, 14));   // an inline sg ride (mg)
  mkShapes(ham, [{ cs: { stroke: NAVY } }]);
  const monoD = link(body, el('img', 20, 20)); // an svg-data paint-read mono (md)
  monoD.src = 'data:image/svg+xml;base64,' + B64_MONO;
  monoD.complete = false; monoD.naturalWidth = 0;
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  const c = w.__boltDarkCount || {};
  t('case 7a: census mg>=1 (the inline paint-law ride survives the round)',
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
  const inkRoot = link(body, el('svg', 20, 20));  // the ROOT-fill dark ink
  inkRoot._cs = { fill: 'rgb(32, 33, 36)' };
  const redD = link(body, el('img', 24, 24));      // the red svg-data IMG (beta50/51 law)
  redD.src = SVGD_RED;
  redD.complete = true; redD.naturalWidth = 24; redD.naturalHeight = 24;
  const monoG = link(body, el('img', 20, 20));     // the mono svg-data glyph (beta50 law)
  monoG.src = 'data:image/svg+xml;base64,' + B64_MONO;
  monoG.complete = true; monoG.naturalWidth = 20; monoG.naturalHeight = 20;
  const raster = link(body, el('img', 20, 20));    // the FB/IG raster data (beta49 law)
  raster.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg';
  raster.complete = false; raster.naturalWidth = 0;
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 8a: navy ROOT-stroke svg rides (the beta32 guard)',
    navyRoot.classList.contains('__boltIC'));
  t('case 8b: white ROOT-fill knockout rides',
    whiteRoot.classList.contains('__boltIC'));
  t('case 8c: dark ROOT-fill ink rides',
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
  const withVr = runReader(['svg|inline|sg|#656773'], ['svg|inline|cp|#EA4335'],
    ['svg|inline|sg|#EA4335']);
  t('case 10a: the reader appends the vividride segment with the vivid hex',
    withVr.indexOf('vividride=svg|inline|sg|#EA4335') >= 0
    && withVr.indexOf('preserved=svg|inline|cp|#EA4335') >= 0);
  const noVr = runReader(['svg|inline|sg|#656773'], ['svg|inline|gv|#0B57D0'], []);
  t('case 10b: the reader omits the vividride segment when the watchdog never fired',
    noVr.indexOf('vividride') < 0);
}
'''

HARNESS = (HARNESS.replace("__SVGD_RED__", SVGD_RED)
                  .replace("__B64_MONO__", B64_MONO))

# the live-JS static checks (RED on the beta52 tree: the widened caps are
# absent there — seen<8 and seen<16 still rode the file)
cpd = None
m = re.search(r"function childPaintDark\(el\)\{try\{.{0,1400}", MH, re.S)
if m:
    cpd = m.group(0)
cvh = None
m2 = re.search(r"function childVividHex\(el\)\{try\{.{0,1400}", MH, re.S)
if m2:
    cvh = m2.group(0)
STATIC = [
    ("case 0a: the verdict loop reads seen<32 (childPaintDark — the widened scan)",
     cpd is not None and "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];" in cpd),
    ("case 0b: the watchdog scan reads seen<32 (childVividHex — the alignment)",
     cvh is not None and "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];" in cvh),
    ("case 0c: the old caps are GONE (seen<8 and seen<16 retire from the file)",
     "seen<8" not in MH and "seen<16" not in MH),
    ("case 0d: the beta52 child-paint law survives verbatim (the fills+strokes read + the vivid veto + the __boltVC side-channel)",
     "function childPaintDark(el){try{" in MH
     and "if(c2.fill&&c2.fill!=='none')fp=c2.fill;" in MH
     and "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;" in MH
     and "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in MH
     and "markP(el,'cp',hexOf(vch));" in MH),
    ("case 0e: the vivid-ride diag survives (cnt.vr + __boltVR + the readback tail + the vividride reader)",
     "mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH # v1.4.37-beta61 re-point (2026-12-21): the census grew the doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)
     and "window.__boltVR.push(" in MH
     and "' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH
     and "' vividride='+v" in MH),
    ("case 0f: the crisp rollback stays retired (the beta52 law)",
     ".__boltCR{" not in MH
     and "function svgMedia(el){try{" not in MH
     and "String darkSvgCrispJs" not in MH
     and "MediaHook.darkSvgCrispJs()" not in BA
     and '"darkSvgCrispJs"' not in CJ),
    ("case 0g: the rescue parity still rides the child-paint read (v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now; the parity + the veto both ride)",
     "var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400]),
]

tmp = "/tmp/b53"
os.makedirs(tmp, exist_ok=True)
p_smart = os.path.join(tmp, "smart.js")
p_autop = os.path.join(tmp, "autop.js")
open(p_smart, "w", encoding="utf8").write(SMART or "")
open(p_autop, "w", encoding="utf8").write(AUTOP or "-")
open(os.path.join(tmp, "harness.js"), "w", encoding="utf8").write(HARNESS)
r = subprocess.run(["node", os.path.join(tmp, "harness.js"), p_smart, p_autop],
                   capture_output=True, text=True)
print("THE SVG PROBE (darkSmartJs walk + the verdict-cap widening + the aligned watchdog):")
print((r.stdout or "").strip() or (r.stderr or "").strip()[:1200])
bad = r.returncode != 0
for name, ok in STATIC:
    print(("  ok: " if ok else "  probe FAIL: ") + name)
    if not ok:
        bad = True
print("PROBE:", "GREEN (the beta53 law holds)" if not bad
      else "RED (the beta52 tree caps the verdict at 8 painted children — the vivid 9th rides)")
sys.exit(0 if not bad else 1)
