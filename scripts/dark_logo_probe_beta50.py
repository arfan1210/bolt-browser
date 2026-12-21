#!/usr/bin/env python3
"""dark_logo_probe_beta50.py — the beta50 RED->GREEN instrument (node
mock-DOM harness, the beta49 pattern, extended with the paint-read
fixtures and the gray-law unit):
  THE BUG (the YouTube red-SVG residue): FB/IG hold their colors after
  the beta49 raster split, but the YouTube circle still rides — the
  SVG mono path never answered to the paints it declares. TWO doors:
  (a) gray()'s extreme-lum shortcut (spread<=32 OR lum<=0.25 OR
  lum>=0.75) reads #FF0000 (spread 255, lum 0.213) as MONO INK — the
  inline-svg paint law mono'd the vivid brand glyph -> rides F -> PINK;
  (b) monoOf's data:image/svg blanket `return true` never looks at the
  payload — a colorful svg-data brand logo rides unconditionally.
  THE CASES (RED on the beta49 tree / GREEN here):
  1. red svg INLINE -> PRESERVES (the gray saturation bound; on beta49
     it RODE);
  2. red svg DATA: (base64 payload fill=#FF0000) -> PRESERVES (the
     paint-read; on beta49 the blanket RODE it);
  3. red svg DATA: utf8 form -> PRESERVES (decodeURIComponent path);
  4. vivid keyword svg-data: (fill=red) -> PRESERVES (the KC map);
  5. navy stroke svg (the TDS #040D33, beta32) -> RIDES (the bound
     keeps near-black ink riding — the regression guard);
  6. white knockout svg -> RIDES; mono gray svg -> RIDES;
  7. mono svg-data: payload (fill=#333333) -> RIDES (mono svg-data
     glyphs still ride — the guard);
  8. unreadable svg-data payload -> preserved at the walk + RIDES via
     the deferred re-decide (the __boltDV leg + the re-pass reset;
     on beta49 it rode AT the walk);
  9. THE CENSUS DECOMPOSITION: mg>=1, md>=1, mp>=1, mi>=1;
  10. THE AUTOPSY ARRAYS: rides carry sg/sd tags, preserves carry
     gv (the gray veto) + pr (the paint-read) with the #FF0000 hex;
  11. THE GRAY LAW UNIT (the live gray()): #FF0000/#FFFF00/#1877F2/
     #833AB4 false; #040D33/#FFFFFF/#202124 true (RED on beta49:
     #FF0000 true);
  12. the beta49 regression guards: colorful raster data: undecoded
     -> PRESERVES + dur>=1 (FB/IG stay fixed).
Prints RED/LEGACY verdict lines; exit 0 only when every case matches
the beta50 law."""
import base64
import re
import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MH = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/media/MediaHook.java"),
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

B64_RED = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><path fill="#FF0000" d="M0 0h24v24H0z"/></svg>'.encode()).decode()
B64_MONO = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><path fill="#333333" d="M0 0h24v24H0z"/></svg>'.encode()).decode()
B64_KW = base64.b64encode('<svg xmlns="http://www.w3.org/2000/svg"><circle fill="red" r="10"/></svg>'.encode()).decode()
UTF8_RED = 'data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20fill%3D%22%23FF0000%22%3E%3C%2Fsvg%3E'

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

const mode = process.argv[2] || 'logo';
const SMART = fs.readFileSync(process.argv[3], 'utf8');
const colorful = (() => { const a = []; for (let i = 0; i < 16; i++) a.push(255, 0, 0, 255); return a; })();
const mono = (() => { const a = []; for (let i = 0; i < 16; i++) a.push(128, 128, 128, 255); return a; })();

if (mode === 'logo') {
  const t = (name, cond) => {
    if (!cond) { console.log('  probe FAIL: ' + name); process.exitCode = 1; }
    else console.log('  ok: ' + name);
  };
  if (!SMART || !SMART.trim()) {
    console.log('  probe FAIL: darkSmartJs missing'); process.exitCode = 1;
  }
  let run = null;
  try {
    run = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
  } catch (e) { run = null; }
  if (!run) { console.log('  probe FAIL: darkSmartJs cannot even construct'); process.exit(1); }

  const B64_RED = '__B64_RED__';
  const B64_MONO = '__B64_MONO__';
  const B64_KW = '__B64_KW__';
  const UTF8_RED = '__UTF8_RED__';

  // ---------------- CASE 1: red svg INLINE -> PRESERVES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const yt = link(body, el('svg', 20, 20));
    yt._cs = { fill: 'rgb(255, 0, 0)' };   // THE YOUTUBE RED
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 1: red svg INLINE PRESERVES (the gray saturation bound; the beta49 tree RODE it)',
      !yt.classList.contains('__boltIC'));
  }

  // ---------------- CASE 2: red svg DATA: (base64) -> PRESERVES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/svg+xml;base64,' + B64_RED;
    fav.complete = false; fav.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 2: red svg DATA: (base64) PRESERVES (the paint-read; the beta49 blanket RODE it)',
      !fav.classList.contains('__boltIC'));
  }

  // ---------------- CASE 3: red svg DATA: (utf8) -> PRESERVES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = UTF8_RED;
    fav.complete = false; fav.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 3: red svg DATA: (utf8 form) PRESERVES (the decodeURIComponent path)',
      !fav.classList.contains('__boltIC'));
  }

  // ---------------- CASE 4: vivid keyword svg-data: -> PRESERVES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/svg+xml;base64,' + B64_KW;
    fav.complete = false; fav.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 4: vivid keyword svg-data: (fill=red) PRESERVES (the KC map)',
      !fav.classList.contains('__boltIC'));
  }

  // ---------------- CASES 5+6: the regression guards — navy/white/mono ride ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const navy = link(body, el('svg', 20, 14));
    navy._cs = { stroke: 'rgb(4, 13, 51)' };          // THE TDS NAVY #040D33 (beta32)
    const white = link(body, el('svg', 20, 20));
    white._cs = { fill: 'rgb(255, 255, 255)' };      // THE WHITE KNOCKOUT
    const glyph = link(body, el('svg', 20, 20));
    glyph._cs = { fill: 'rgb(51, 51, 51)' };         // THE MONO GLYPH
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 5: navy stroke svg RIDES (the bound keeps near-black ink — the beta32 guard)',
      navy.classList.contains('__boltIC'));
    t('case 6a: white knockout svg RIDES', white.classList.contains('__boltIC'));
    t('case 6b: mono gray svg glyph RIDES', glyph.classList.contains('__boltIC'));
  }

  // ---------------- CASE 7: mono svg-data: payload -> RIDES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const g = link(body, el('img', 20, 20));
    g.src = 'data:image/svg+xml;base64,' + B64_MONO;
    g.complete = false; g.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 7: mono svg-data: payload RIDES (mono svg-data glyphs still ride)',
      g.classList.contains('__boltIC'));
  }

  // ---------------- CASE 8: unreadable svg-data: defer + re-decide ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/svg+xml;base64,@@@@';    // atob THROWS -> UNKNOWN + __boltDV
    fav.complete = false; fav.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    const atWalk = fav.classList.contains('__boltIC');
    fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
    fav._sample = mono;
    for (const fn of TIMERS.splice(0)) { try { fn(); } catch (e) {} }
    t('case 8: unreadable svg-data: NOT IC at the walk (preserved — the beta49 tree RODE it at the walk)',
      !atWalk);
    // v1.4.37-beta51 re-point (2026-12-18): THE PIXEL AUTHORITY FOR SVG
    // IS RETIRED (the vector-first law — pixMono skips data:image/svg,
    // never samples, never caches) — the deferred re-decide of an
    // UNREADABLE payload (the __boltDV class) can no longer ride through
    // the raster sample; with the lenient decode what still fails atob is
    // undecodable for the browser too (no pixels, no paints) and honestly
    // PRESERVES at face value across every re-pass. The ride-through-
    // pixels assertion this case pinned was the beta51 corpse itself.
    t('case 8: unreadable svg-data: STAYS PRESERVED through the deferred re-decide (the beta51 vector-first law — the pixels never speak for SVG)',
      !fav.classList.contains('__boltIC')
      && fav.__boltDV === 1
      && !((fav.src) in (w.__boltPixCache || {})));
  }

  // ---------------- CASE 9+10: the census decomposition + the autopsy arrays ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = (sel) => {
      const any = sel.includes('*');
      const want = sel.split(',').map((s) => s.trim().toUpperCase()).filter((s) => s && s !== '*');
      const out = [];
      (function walk(n) { for (const c of n.children) { if (any || want.includes(c.tagName)) out.push(c); walk(c); } })(body);
      return out;
    };
    const yt = link(body, el('svg', 20, 20));         // ride via sg... no: gray false -> gv preserve
    yt._cs = { fill: 'rgb(255, 0, 0)' };
    const navy = link(body, el('svg', 20, 14));      // ride via sg
    navy._cs = { stroke: 'rgb(4, 13, 51)' };
    const sdMono = link(body, el('img', 20, 20));    // ride via sd (paint-read mono)
    sdMono.src = 'data:image/svg+xml;base64,' + B64_MONO;
    sdMono.complete = false; sdMono.naturalWidth = 0;
    const wrap = link(body, el('div', 40, 40));       // ride via mi (named wrapper)
    wrap.className = 'nav_icon';
    const raster = link(wrap, el('img', 20, 20));
    raster.src = 'data:image/png;base64,iVBORw0KGgo';
    raster.complete = false; raster.naturalWidth = 0;
    const px = link(body, el('img', 20, 20));        // ride via px (pixel truth)
    px.src = 'https://example.com/mono.png';
    px.complete = true; px.naturalWidth = 20; px.naturalHeight = 20;
    px._sample = mono;
    const red = link(body, el('img', 20, 20));       // preserve via pr (paint-read vivid)
    red.src = 'data:image/svg+xml;base64,' + B64_RED;
    red.complete = false; red.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    const c = w.__boltDarkCount || {};
    t('case 9a: census mg>=1 (the inline-svg paint-law mono verdicts)',
      (c.mg || 0) >= 1);
    t('case 9b: census md>=1 (the svg-data paint-read mono)',
      (c.md || 0) >= 1);
    t('case 9c: census mp>=1 (the pixel-truth mono)',
      (c.mp || 0) >= 1);
    t('case 9d: census mi>=1 (the named-wrapper rides)',
      (c.mi || 0) >= 1);
    const AU = w.__boltAU || [], AP = w.__boltAP || [];
    const has = (arr, s) => arr.some((x) => String(x).indexOf(s) >= 0);
    t('case 10a: the autopsy names the sg ride (tag|scheme|branch)',
      has(AU, '|sg|'));
    t('case 10b: the autopsy names the sd ride + the px ride',
      has(AU, '|sd|') && has(AU, '|px|'));
    t('case 10c: the autopsy names the gv preserve with the #FF0000 hex (the gray veto door)',
      has(AP, '|gv|#FF0000'));
    t('case 10d: the autopsy names the pr preserve with the #FF0000 hex (the paint-read door)',
      has(AP, '|pr|#FF0000'));
  }

  // ---------------- CASE 11: the beta49 guards (FB/IG stay fixed) ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg';
    fav.complete = false; fav.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 11a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)',
      !fav.classList.contains('__boltIC'));
    t('case 11b: the dur census counts it (the beta49 bucket)',
      w.__boltDarkCount && (w.__boltDarkCount.dur || 0) >= 1);
  }

  // ---------------- CASE 12: THE GRAY LAW UNIT (the live gray()) ----------------
  {
    // splice the LIVE gray/spreadOf/lumOf out of darkSmartJs and run them
    function fnOf(name) {
      const i = SMART.indexOf('function ' + name + '(');
      if (i < 0) return null;
      let d = 0; const j = SMART.indexOf('{', i);
      for (let k = j; k < SMART.length; k++) {
        if (SMART[k] === '{') d++;
        else if (SMART[k] === '}') { d--; if (d === 0) return SMART.slice(i, k + 1); }
      }
      return null;
    }
    const g = fnOf('gray'), sp = fnOf('spreadOf'), lu = fnOf('lumOf');
    if (!g || !sp || !lu) {
      t('case 12: the live gray()/spreadOf()/lumOf() splice', false);
    } else {
      const mk = new Function(g + '\n' + sp + '\n' + lu + '\n'
        + 'return {gray:gray,spreadOf:spreadOf,lumOf:lumOf};')();
      const hex2rgb = (h) => 'rgb(' + parseInt(h.slice(1, 3), 16) + ', ' + parseInt(h.slice(3, 5), 16) + ', ' + parseInt(h.slice(5, 7), 16) + ')';
      t('case 12a: gray(#FF0000) FALSE (the vivid red preserves — THE beta50 law)',
        mk.gray(hex2rgb('#FF0000')) === false);
      t('case 12b: gray(#FFFF00) FALSE (the latent twin)',
        mk.gray(hex2rgb('#FFFF00')) === false);
      t('case 12c: gray(#1877F2) FALSE and gray(#833AB4) FALSE (FB/IG stay preserved)',
        mk.gray(hex2rgb('#1877F2')) === false && mk.gray(hex2rgb('#833AB4')) === false);
      t('case 12d: gray(#040D33) TRUE (the TDS navy still rides)',
        mk.gray(hex2rgb('#040D33')) === true);
      t('case 12e: gray(#FFFFFF) TRUE and gray(#202124) TRUE (white knockout + dark ink ride)',
        mk.gray(hex2rgb('#FFFFFF')) === true && mk.gray(hex2rgb('#202124')) === true);
    }
  }
}
'''

HARNESS = (HARNESS.replace('__B64_RED__', B64_RED)
                  .replace('__B64_MONO__', B64_MONO)
                  .replace('__B64_KW__', B64_KW)
                  .replace('__UTF8_RED__', UTF8_RED))

tmp = "/tmp/b50"
os.makedirs(tmp, exist_ok=True)
p_smart = os.path.join(tmp, "smart.js")
open(p_smart, "w", encoding="utf8").write(SMART or "")
open(os.path.join(tmp, "harness.js"), "w", encoding="utf8").write(HARNESS)
r = subprocess.run(["node", os.path.join(tmp, "harness.js"), "logo", p_smart],
                   capture_output=True, text=True)
print("THE LOGO PROBE (darkSmartJs walk + the paint-read + the gray law):")
print((r.stdout or "").strip() or (r.stderr or "").strip()[:800])
print("PROBE:", "GREEN (the beta50 law holds)" if r.returncode == 0
      else "RED (the legacy law — the beta49 tree rides the vivid SVG)")
sys.exit(0 if r.returncode == 0 else 1)
