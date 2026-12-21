#!/usr/bin/env python3
"""dark_logo_probe_beta49.py — the beta49 RED->GREEN instrument (node
mock-DOM harness, the v1426/beta48 pattern):
  THE BUG (the brand-logo corpse): a colorful raster data:URI favicon
  that pixMono could not sample (undecoded at walk time, or the PIX_MAX
  budget) got a STRONG mono verdict through monoOf's data: shortcut and
  rode the root inversion F — pink YouTube circles, black FB white-f's,
  off gradients. On the beta48 tree the colorful raster data: RIDES.
  THE CASES:
  1. colorful raster data: undecoded -> PRESERVES (no IC) + dur census;
  2. mono svg data: -> RIDES (the vector half keeps the mono claim);
  3. mono raster data: icon-named wrapper -> RIDES (named leg);
  4. decoded colorful raster data: -> PRESERVES (the pixel truth);
  5. decoded mono raster data: -> RIDES via the deferred re-decide
     (queued at walk, sampled at the 1s re-pass — late>=1);
  6. budget-exhausted decoded raster data: -> re-queued + re-decided
     (48 fillers exhaust PIX_MAX at the walk; the re-pass budget reset
     re-samples it — WITHOUT the reset this case fails).
Prints RED/LEGACY verdict lines; exit 0 only when every case matches the
beta49 law (exit 1 names the failing case — the beta48 tree fails case 1
and the dur census, rides everything)."""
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
// THE CANVAS MOCK: pixMono's createElement('canvas') returns a ctx whose
// getImageData reads the element's OWN _sample (captured at drawImage) —
// the per-element pixel truth the beta49 cases need.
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
let window = { addEventListener: () => {}, removeEventListener: () => {} };
// THE TIMER QUEUE (not immediate): the walk completes, THEN the harness
// flips decode state, THEN the drain runs the 1s/3s re-passes — the
// deferred re-decide is what the probe proves.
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
  let SMARTJS = SMART;
  let run = null;
  try {
    run = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMARTJS + ')');
  } catch (e) { run = null; }
  if (!run) { console.log('  probe FAIL: darkSmartJs cannot even construct'); process.exit(1); }

  // ---------------- CASE 1: colorful raster data: undecoded -> PRESERVES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    body._cs = { backgroundColor: 'rgb(249, 249, 249)' };
    document.body = body;
    body.querySelectorAll = (sel) => {
      const any = sel.includes('*');
      const want = sel.split(',').map((s) => s.trim().toUpperCase()).filter((s) => s && s !== '*');
      const out = [];
      (function walk(n) { for (const c of n.children) { if (any || want.includes(c.tagName)) out.push(c); walk(c); } })(body);
      return out;
    };
    // THE GOOGLE FAVICON: raster data: PNG, undecoded (complete=false) —
    // pixMono null -> the beta48 data: shortcut classed it MONO -> RODE.
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUg';
    fav.complete = false; fav.naturalWidth = 0; fav.naturalHeight = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    const w2 = w;
    const c1 = fav.classList.contains('__boltIC');
    // drain nothing yet — case 1 asserts the WALK verdict
    t('case 1: colorful raster data: undecoded PRESERVES (no IC — the beta49 fix; the beta48 tree RODE it)',
      !c1);
    t('case 1: the dur census counts the raster-data unknown preserved',
      w2.__boltDarkCount && w2.__boltDarkCount.dur >= 1);
  }

  // ---------------- CASE 2: mono svg data: -> RIDES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const svgGlyph = link(body, el('img', 20, 20));
    svgGlyph.src = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz4=';
    svgGlyph.complete = false; svgGlyph.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 2: mono svg data: RIDES (the vector half keeps the mono claim)',
      svgGlyph.classList.contains('__boltIC'));
  }

  // ---------------- CASE 3: raster data: icon-named wrapper -> RIDES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const wrap = link(body, el('div', 40, 40));
    wrap.className = 'nav_icon';
    const glyph = link(wrap, el('img', 20, 20));
    glyph.src = 'data:image/png;base64,iVBORw0KGgo';
    glyph.complete = false; glyph.naturalWidth = 0;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 3: mono raster data: icon-named wrapper RIDES (the named leg before the census)',
      glyph.classList.contains('__boltIC'));
  }

  // ---------------- CASE 4: decoded colorful raster data: -> PRESERVES ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/png;base64,iVBORw0KGgo';
    fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
    fav._sample = colorful;   // decoded + sampled COLORFUL
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    t('case 4: decoded colorful raster data: PRESERVES (the pixel truth answered false)',
      !fav.classList.contains('__boltIC'));
    t('case 4: no dur census (the pixels answered — not the unknown class)',
      !w.__boltDarkCount || !w.__boltDarkCount.dur);
  }

  // ---------------- CASE 5: decoded mono raster data: -> RIDES via the deferred re-decide ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    body.querySelectorAll = () => [];
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/png;base64,iVBORw0KGgo';
    fav.complete = false; fav.naturalWidth = 0;   // undecoded at walk
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    const atWalk = fav.classList.contains('__boltIC');
    // decode + a MONO sample, THEN the re-passes
    fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
    fav._sample = mono;
    for (const fn of TIMERS.splice(0)) { try { fn(); } catch (e) {} }
    t('case 5: decoded mono raster data: NOT IC at the walk (preserved — the fix)',
      !atWalk);
    t('case 5: decoded mono raster data: RIDES via the deferred re-decide (late>=1)',
      fav.classList.contains('__boltIC')
      && w.__boltDarkCount && (w.__boltDarkCount.late || 0) >= 1);
  }

  // ---------------- CASE 6: budget-exhausted decoded raster data: re-queued + re-decided ----------------
  {
    const document = mkDoc();
    const body = el('body', 800, 1800);
    document.body = body;
    const kids = [];
    body.querySelectorAll = (sel) => {
      const any = sel.includes('*');
      const want = sel.split(',').map((s) => s.trim().toUpperCase()).filter((s) => s && s !== '*');
      const out = [];
      (function walk(n) { for (const c of n.children) { if (any || want.includes(c.tagName)) out.push(c); walk(c); } })(body);
      return out;
    };
    // 48 fillers with DISTINCT srcs + colorful samples: the walk's
    // sampler budget (PIX_MAX=48) is exhausted BEFORE the favicon.
    for (let i = 0; i < 48; i++) {
      const fill = link(body, el('img', 16, 16));
      fill.src = 'https://example.com/img/f' + i + '.png';
      fill.complete = true; fill.naturalWidth = 16; fill.naturalHeight = 16;
      fill._sample = colorful;
      kids.push(fill);
    }
    // THE FAVICON: decoded + a MONO sample, but the budget is dead at its turn
    const fav = link(body, el('img', 20, 20));
    fav.src = 'data:image/png;base64,iVBORw0KGgo';
    fav.complete = true; fav.naturalWidth = 20; fav.naturalHeight = 20;
    fav._sample = mono;
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle',
      'return (' + SMART + ')');
    f(w, document, MutationObserver, gcs);
    const atWalk = fav.classList.contains('__boltIC');
    // THE FIELD TIMING: the census readback lands ~2.5s after the walk —
    // BETWEEN the 1s and 3s sweeps. Drain ONLY the 1s re-pass first (the
    // readback moment), assert there, then drain the rest (idempotence).
    const timers = TIMERS.splice(0);
    try { timers[0](); } catch (e) {}
    t('case 6: budget-exhausted decoded raster data: preserved at the walk (pixMono null at the dead budget)',
      !atWalk);
    t('case 6: the re-pass budget reset re-samples it -> RIDES (the stranding corpse dead)',
      fav.classList.contains('__boltIC'));
    t('case 6: the sampler actually sampled at the 1s sweep (pix= the sweep\'s own count — the readback moment)',
      w.__boltDarkCount && w.__boltDarkCount.pix >= 1);
    for (let i = 1; i < timers.length; i++) { try { timers[i](); } catch (e) {} }
    t('case 6: the ride SURVIVES the 3s sweep (the IC latch — no churn)',
      fav.classList.contains('__boltIC'));
  }
}
'''

tmp = "/tmp/b49"
os.makedirs(tmp, exist_ok=True)
p_smart = os.path.join(tmp, "smart.js")
open(p_smart, "w", encoding="utf8").write(SMART or "")
open(os.path.join(tmp, "harness.js"), "w", encoding="utf8").write(HARNESS)
r = subprocess.run(["node", os.path.join(tmp, "harness.js"), "logo", p_smart],
                   capture_output=True, text=True)
print("THE LOGO PROBE (darkSmartJs walk + the deferred re-decide):")
print((r.stdout or "").strip() or (r.stderr or "").strip()[:800])
print("PROBE:", "GREEN (the beta49 law holds)" if r.returncode == 0
      else "RED (the legacy law — the beta48 tree rides the colorful raster data:)")
sys.exit(0 if r.returncode == 0 else 1)
