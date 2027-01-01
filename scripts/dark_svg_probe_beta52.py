#!/usr/bin/env python3
"""dark_svg_probe_beta52.py — the beta52 RED->GREEN instrument (node
mock-DOM harness, the beta50/51 pattern). ONE COHERENT BUG (the brain's
beta52 brief): the YouTube favicon STILL intermittently purple on beta51
— the pixMono SVG-skip landed (mp=0) but was NOT the whole root. THE
REMAINING DOOR (the owner's 12-19 log: zero IMG|dsvg, all rides
svg|inline|sg, md=0 mp=0 mi=0): monoOf's SVG branch, root fill=none +
stroke=none -> childStrokeDark reads child STROKES ONLY, never FILLS —
the red play-button is a child FILL (no stroke) -> null -> falls to
gray(cs.color) = the INHERITED gray -> TRUE -> rides F -> PURPLE.
  THE FIX LAW:
  1. COLOR: childStrokeDark -> childPaintDark — the child paint read is
     FILLS+STROKES with the beta50 saturation bound: a VIVID child fill
     (spread > 64) makes the SVG CONTENT -> PRESERVED (the cp door, the
     veto); a DARK child fill/stroke still RIDES (the beta32 hamburger
     guard); a light set preserves at face value (the knockout class);
     the root-none fallback consults child FILLS BEFORE gray(cs.color).
  2. DIAG (diag-as-truth): the sg ride mark records the ACTUAL vivid
     child paint hex; the VIVID-RIDE watchdog (cnt.vr + __boltVR +
     vividride= in the autopsy) surfaces a vivid-child ride even under
     825 gray glyphs (the first-8 cap was blind).
  3. CRISP ROLLBACK (the owner DROPPED blur): the whole __boltCR arm
     retires — the CSS rule, the CR var, svgMedia, the walk pin, the cr
     census, the __boltCRE sample, the darkSvgCrispJs reader, the
     BrowserActivity 'dark svgcrisp' line.
  THE CASES (RED on the beta51 tree / GREEN here):
  1. THE BUG: root-none inline SVG + red child FILL + inherited gray ->
     PRESERVES (the beta51 tree rode it via gray(cs.color) — PURPLE);
  2. the cp preserve entry names the REAL vivid hex (#EA4335);
  3. a DARK child FILL rides (the child-fill ride half);
  4. a DARK child STROKE rides (the frozen beta32 hamburger guard);
  5. a light child fill preserves at face value (the knockout class —
     the beta32 stroke-law semantics, now the fill law too);
  6. THE WATCHDOG: 8 dark children + a vivid 9th (beyond the verdict's
     8 cap) -> the svg RIDES but cnt.vr>=1 + __boltVR names it with the
     vivid hex + the ride mark itself records the vivid hex;
  7. the census: mg>=1 + md>=1 (the beta50 decomposition) + vr>=1;
  8. the frozen guards: navy root-stroke rides, white root-fill rides,
     mono svg-data rides, red svg-data preserves (the beta50/51 laws),
     FB/IG raster-data preserves + dur>=1 (the beta49 law);
  9. THE ACCEPTANCE: the favicon doc reads vr=0 (no vivid ride) with
     the favicon preserved;
  10. the reader unit: darkAutopsyJs appends 'vividride=...' when the
      watchdog fired and omits the segment when it did not;
  11. the pixel cache never holds an svg-data src (the beta51
      vector-first law rides this round untouched).
  v1.4.37-beta53 re-point (2026-12-19): THE VERDICT-CAP WIDENING
  (childPaintDark seen<8 -> seen<32, childVividHex aligned 16 -> 32)
  closed the case-6 gap this instrument pinned — the 8-dark + vivid-9th
  svg now PRESERVES; the case-6 block asserts the new law and carries
  the OTHER-door rider (a root-dark-fill svg with a vivid child rides
  through the root-paint door and the watchdog names it — the diag
  channel lives). v1.4.37-beta54 re-point (2026-12-19): the universal
  vivid-child veto closed the root-paint door the case-6 rider pinned —
  the rider PRESERVES now (vr=0; the __boltVR tripwire stays armed).
  Prints RED/LEGACY verdict lines; exit 0 only when
  every case matches the beta52 law as re-pointed by beta53 + beta54."""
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
// the beta52 mock extension: child SHAPES — the svg root's querySelectorAll
// returns its child shapes (the walk reads them through computed styles)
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

// ---------------- CASE 1+2: THE BUG — root-none + red child FILL ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const fav = link(body, el('svg', 20, 20));   // the YouTube favicon class
  mkShapes(fav, [                               // root paints NOTHING (mock default)
    { cs: { fill: RED_FILL } },                 // the red play-button child FILL
    { cs: { fill: 'rgb(255, 255, 255)' } } ]);  // the white triangle child fill
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 1: root-none inline SVG + red child FILL PRESERVES (the child-paint veto; the beta51 tree rode it via gray(cs.color) — PURPLE)',
    !fav.classList.contains('__boltIC'));
  t('case 2: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)',
    (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
  t('case 2b: no vivid ride in this doc (vr=0 — the acceptance line)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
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
  t('case 5: a light child fill preserves at face value (the knockout class — the beta32 stroke-law semantics, now the fill law too)',
    !k.classList.contains('__boltIC'));
}

// ---------------- CASE 6: THE VIVID-RIDE WATCHDOG (v1.4.37-beta53 re-point
// (2026-12-19): THE VERDICT-CAP WIDENING (seen<8 -> seen<32) closed the
// gap this case pinned — the 8-dark + vivid-9th svg now PRESERVES (the
// beta52 tree rode it, vr=1 — this very case predicted the gap). The
// watchdog's remaining purpose rides the added OTHER-door corpse: a
// root-dark-fill svg (rides through the root-paint leg, the verdict
// never consulted) carrying a vivid child — the watchdog names it.
// v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto
// closed that OTHER-door too — the rider PRESERVES now (vr=0, the cp
// entry names the vivid hex); the watchdog stays armed as the pure
// tripwire: a nonzero vr in a field log names a door the veto missed) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const gap = link(body, el('svg', 20, 20));
  const defs = [];
  for (let i = 0; i < 8; i++) defs.push({ cs: { fill: NAVY } });  // 8 dark children
  defs.push({ cs: { fill: RED_FILL } });                            // the vivid 9th — inside the widened (32) verdict window now
  mkShapes(gap, defs);
  const rd = link(body, el('svg', 20, 20));                         // the OTHER-door corpse: root-dark fill
  rd._cs = { fill: 'rgb(32, 33, 36)' };
  mkShapes(rd, [{ cs: { fill: RED_FILL } }, { cs: { fill: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 6a: the 8-dark + vivid-9th svg PRESERVES (v1.4.37-beta53 re-point (2026-12-19): the verdict-cap widening closed the gap — the beta52 tree rode it)',
    !gap.classList.contains('__boltIC'));
  t('case 6b: the OTHER-door rider now PRESERVES too (v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto closed the root-paint door — the beta53 tree rode it, vr=1)',
    !rd.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
  t('case 6c: no vivid ride in this doc (v1.4.37-beta54 re-point (2026-12-19): vr=0 — the tripwire armed, nothing to count; the beta53 tree read vr=1 here)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
  t('case 6d: no vividride sample (v1.4.37-beta54 re-point (2026-12-19): the __boltVR array stays empty — no ride to sample)',
    !(w.__boltVR || []).length);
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
  t('case 8h: NO __boltCR class anywhere (the crisp arm rolled back)',
    !redD.classList.contains('__boltCR')
    && !((w.__boltDarkCount || {}).cr));
}

// ---------------- CASE 11: the pixel cache never holds svg-data (beta51 law) ----------------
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
  t('case 11: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)',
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

# the live-JS static checks (RED on the beta51 tree: the child-paint law
# + the watchdog + the vr tail are absent there; the crisp arm is present)
STATIC = [
    ("case 0a: childPaintDark rides the walk (the fills+strokes child read)",
     "function childPaintDark(el){try{" in MH
     and "if(c2.fill&&c2.fill!=='none')fp=c2.fill;" in MH),
    ("case 0b: the vivid veto + the __boltVC side-channel ride it",
     "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in MH),
    ("case 0c: childVividHex rides the watchdog (v1.4.37-beta53 re-point (2026-12-19): the 32-cap alignment — the verdict and the watchdog now ride the same bound)",
     "function childVividHex(el){try{" in MH),
    ("case 0d: the root-none leg consults child FILLS BEFORE gray(cs.color) + the cp door",
     "var cdk=childPaintDark(el);" in MH
     and "markP(el,'cp',hexOf(vch));" in MH),
    ("case 0e: the mark watchdog counts vr + samples __boltVR + records the vivid hex",
     "var vh=childVividHex(el);" in MH
     and "hx=hexOf(vh);cnt.vr++;" in MH
     and "window.__boltVR.push(" in MH),
    ("case 0f: the census carries vr:0 (the vivid-ride count)",
     "mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH), # v1.4.37-beta61 re-point (2026-12-21): the census grew the doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)
    ("case 0g: the readback tail carries the vr census beside mg/md/mp/mi",
     "' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH),
    ("case 0h: the autopsy reader carries the vividride segment",
     "' vividride='+v" in MH and "V=window.__boltVR||[];" in MH),
    ("case 0i: the crisp CSS rule is GONE (the beta51 experiment retired)",
     ".__boltCR{image-rendering" not in MH),
    ("case 0j: the svgMedia scope test + the CR var + the walk pin are GONE",
     "function svgMedia(el){try{" not in MH
     and "CR='__boltCR'" not in MH
     and "el.__boltCRm=1" not in MH
     and "window.__boltCRE" not in MH),
    ("case 0k: the darkSvgCrispJs reader + the BA svgcrisp line are GONE",
     "String darkSvgCrispJs()" not in MH
     and "MediaHook.darkSvgCrispJs()" not in BA
     and '"dark svgcrisp " + host' not in BA),
    ("case 0l: check_dark_js drops darkSvgCrispJs from the standing syntax gate",
     '"darkSvgCrispJs"' not in CJ),
    ("case 0m: darkSvgEl rides the child-paint read too (v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now; the parity + the veto both ride)",
     "var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400]),
]

tmp = "/tmp/b52"
os.makedirs(tmp, exist_ok=True)
p_smart = os.path.join(tmp, "smart.js")
p_autop = os.path.join(tmp, "autop.js")
open(p_smart, "w", encoding="utf8").write(SMART or "")
open(p_autop, "w", encoding="utf8").write(AUTOP or "-")
open(os.path.join(tmp, "harness.js"), "w", encoding="utf8").write(HARNESS)
r = subprocess.run(["node", os.path.join(tmp, "harness.js"), p_smart, p_autop],
                   capture_output=True, text=True)
print("THE SVG PROBE (darkSmartJs walk + the child-paint law + the vivid-ride watchdog):")
print((r.stdout or "").strip() or (r.stderr or "").strip()[:1200])
bad = r.returncode != 0
for name, ok in STATIC:
    print(("  ok: " if ok else "  probe FAIL: ") + name)
    if not ok:
        bad = True
print("PROBE:", "GREEN (the beta52 law holds)" if not bad
      else "RED (the beta51 tree rides the root-none child-FILL favicon through the inherited gray)")
sys.exit(0 if not bad else 1)
