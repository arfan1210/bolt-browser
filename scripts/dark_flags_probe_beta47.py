#!/usr/bin/env python3
"""dark_flags_probe_beta47.py — the beta47 RED->GREEN instrument (node harness,
the v1426 mock-DOM pattern):
  A. THE FLAGS PRESERVE — a tainted cross-origin country flag (no canvas to
     sample, tiny intrinsic 24x16, no icon-named wrapper, no photoish marker)
     PRESERVES at face value (no __boltIC) on the beta47 tree; on the beta46
     tree the v1.4.24 intrinsic proxy classed it mono and it RODE (IC).
     The marker ladder: a flag/country/emoji/sprite URL preserves. The
     clear-glyph survivors: a data:URI rides; an icon-named wrapper rides.
     A same-origin sampled COLORFUL img preserves (pixMono false); a
     sampled MONO img rides.
  B. THE SEED GUARD — darkPreseedJs: a light-painting page (html bg white)
     SEEDS (sheet injected, __boltDkPre=1); a dark-painting page skips
     (__boltDkPre=0, no sheet); a transparent page with html[data-color-
     scheme=dark] skips (the github first-visit class); a transparent page
     with a dark meta theme-color skips; a light page WITH dark attrs still
     seeds (THE VETO — presence never overrides paint); a plain transparent
     page seeds (the first-visit white-flash kill).
Prints RED/LEGACY verdict lines; exit 0 only when every case matches the
beta47 law (exit 1 names the failing case — the beta46 tree fails A-flag and
B-github/B-veto/B-dark)."""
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
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
    return "".join(p.replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")
                   for p in parts)


SMART = js_of("darkSmartJs")
PRE = re.search(r"public static String darkPreseedJs\(String fixCss\)\s*\{(.*?)\n    \}",
               MH, re.S).group(1)
PRE = re.sub(r'cssInjectOnce\("([^"]+)", [^)]+\)',
             lambda m: '"inject(\\"' + m.group(1) + '\\");"', PRE)
# the preseed carries cssInjectOnce(...) + darkFallbackCss() calls — replace
# them with mock injectors the harness understands
parts = re.findall(r'"((?:[^"\\]|\\.)*)"', PRE)
PREJS = "".join(p.replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")
                for p in parts)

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
    createElement: (t) => el(t, 0, 0), getElementById: () => null,
    querySelectorAll: () => [], querySelector: () => null };
  documents.push(d); return d;
}
let MutationObserver = function (cb) { this.observe = () => {}; this.disconnect = () => {}; };
let window = { addEventListener: () => {}, removeEventListener: () => {} };
global.setTimeout = (fn, ms) => { fn(); return 0; };
// v1.4.37-beta55 re-point (2026-12-20): the TRUE-COLOR arm arms a setInterval
// (the 400 ms tick) at the walk start — a REAL node interval keeps the event
// loop alive forever (the first ladder run hung in flags_probe walk mode);
// the mock stubs it: the tick is Chromium-probe territory (dark_tc_probe).
global.setInterval = () => 0;
global.clearInterval = () => {};

const mode = process.argv[2] || 'walk';
const SMART = fs.readFileSync(process.argv[3], 'utf8');
const PREJS = fs.readFileSync(process.argv[4], 'utf8');

if (mode === 'walk') {
  // ---------------- A. THE FLAGS PRESERVE (the cricinfo corpse) ----------------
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
  // THE COUNTRY FLAG: tainted cross-origin (the harness canvas-less = the
  // tainted class), 20x14 rendered (aspect 1.43 — NOT bannerish at the IMG
  // 1.5 bar), tiny intrinsic 24x16, NO wrapper, NO marker — the beta46 tree
  // read it mono (intrinsic proxy) and it RODE (the inverted flags corpse)
  const flag = link(body, el('img', 20, 14));
  flag.src = 'https://img.espncricinfo.com/db/PICTURES/CMS/fpic/i8256.png';
  flag.complete = true; flag.naturalWidth = 24; flag.naturalHeight = 16;
  // the MARKER flag: same shape but the URL carries the country marker
  const markerFlag = link(body, el('img', 20, 14));
  markerFlag.src = 'https://static.cricinfo.com/flags/country/bd.png';
  markerFlag.complete = true; markerFlag.naturalWidth = 24; markerFlag.naturalHeight = 16;
  // the CLEAR GLYPH survivor: a data:URI rides
  // v1.4.37-beta49 re-point (2026-12-18): THE RASTER-DATA SPLIT — the
  // svg data: half is the clear-glyph survivor now (a raster data: that
  // pixMono cannot answer PRESERVES — the google brand-logo corpse the
  // beta48 shortcut inverted pink/black)
  const dataGlyph = link(body, el('img', 20, 20));
  dataGlyph.src = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0=';
  dataGlyph.complete = true; dataGlyph.naturalWidth = 20; dataGlyph.naturalHeight = 20;
  // the NAMED-WRAPPER survivor: a tainted img inside div.flag_icon_menu rides
  const wrap = link(body, el('div', 40, 40));
  wrap.className = 'nav_icon';
  const wrapped = link(wrap, el('img', 20, 20));
  wrapped.src = 'https://cdn.example.com/img/toggle.png';
  wrapped.complete = true; wrapped.naturalWidth = 200; wrapped.naturalHeight = 200;

  const f = new Function('window', 'document', 'MutationObserver', 'getComputedStyle', fs.readFileSync(process.argv[3], 'utf8'));
  f(window, document, MutationObserver, gcs);

  const t = (name, cond) => {
    if (!cond) { console.log('  probe FAIL: ' + name); process.exitCode = 1; }
  };
  t('THE COUNTRY FLAG PRESERVES (no IC — face value, the cricinfo corpse)',
    !flag.classList.contains('__boltIC'));
  t('the tainted flag counts in the unk census (unk >= 1)',
    window.__boltDarkCount && window.__boltDarkCount.unk >= 1);
  t('the MARKER flag preserves (country marker in the URL — the flg census)',
    !markerFlag.classList.contains('__boltIC')
      && window.__boltDarkCount && window.__boltDarkCount.flg >= 1);
  t('the data:URI GLYPH still rides (the clear-glyph survivor)',
    dataGlyph.classList.contains('__boltIC'));
  t('the icon-named wrapper still rides (the clear-glyph survivor)',
    wrapped.classList.contains('__boltIC'));
  console.log('  census: ' + JSON.stringify(window.__boltDarkCount));
}

if (mode === 'seed') {
  // ---------------- B. THE SEED GUARD ----------------
  const cases = [
    // [name, htmlBg, bodyColor|null, bodyBg, htmlAttrs{}, meta, expectSeed]
    ['light page (html bg white) SEEDS', 'rgb(255, 255, 255)', null, null, {}, null, true],
    ['dark page (html bg dark) SKIPS', 'rgb(10, 11, 12)', null, null, {}, null, false],
    ['transparent + data-color-scheme=dark SKIPS (github first visit)',
     'rgba(0, 0, 0, 0)', null, null, { 'data-color-scheme': 'dark' }, null, false],
    ['transparent + dark meta theme-color SKIPS', 'rgba(0, 0, 0, 0)', null, null, {},
     { content: '#1e2327' }, false],
    ['LIGHT page with dark attrs STILL SEEDS (THE VETO — presence never overrides paint)',
     'rgb(255, 255, 255)', null, null, { 'data-color-scheme': 'dark' },
     { content: '#1e2327' }, true],
    ['plain transparent page SEEDS (the first-visit white-flash kill)',
     'rgba(0, 0, 0, 0)', null, null, {}, null, true],
    ['light text over dark ground SKIPS (the text test)',
     'rgba(0, 0, 0, 0)', 'rgb(232, 232, 232)', 'rgb(10, 11, 12)', {}, null, false],
  ];
  for (const c of cases) {
    const [name, hbg, bcolor, bbg, attrs, meta, expect] = c;
    const document = mkDoc();
    document.documentElement._cs = { backgroundColor: hbg };
    for (const k of Object.keys(attrs)) {
      document.documentElement.getAttribute = (a) => (a === k ? attrs[k] : null);
    }
    document.body = el('body', 800, 1800);
    document.body._cs = bcolor || bbg
      ? { color: bcolor || 'rgb(34, 34, 34)', backgroundColor: bbg || 'rgba(0, 0, 0, 0)' }
      : { backgroundColor: 'rgba(0, 0, 0, 0)' };
    if (meta) { document.querySelector = () => ({ getAttribute: () => meta.content }); }
    const injected = [];
    const inject = (id) => { injected.push(id); };
    const w = { addEventListener: () => {}, removeEventListener: () => {} };
    const fn = new Function('window', 'document', 'getComputedStyle', 'inject',
                            fs.readFileSync(process.argv[4], 'utf8'));
    fn(w, document, gcs, inject);
    const seeded = injected.indexOf('bolt-darkcss') >= 0;
    const ok = seeded === expect && (expect ? true : w.__boltDkPre === 0);
    if (!ok) {
      console.log('  probe FAIL: ' + name + ' (seeded=' + seeded
        + ' DkPre=' + w.__boltDkPre + ')');
      process.exitCode = 1;
    } else {
      console.log('  ok: ' + name);
    }
  }
}
'''

with open("/tmp/flags_probe.js", "w") as fh:
    fh.write(HARNESS)
with open("/tmp/b47_smart.js", "w") as fh:
    fh.write(SMART)
with open("/tmp/b47_pre.js", "w") as fh:
    fh.write(PREJS)
r1 = subprocess.run(["node", "/tmp/flags_probe.js", "walk", "/tmp/b47_smart.js",
                     "/tmp/b47_pre.js"], capture_output=True, text=True)
print("A. THE FLAGS PRESERVE (darkSmartJs walk):")
print(r1.stdout.strip() or r1.stderr.strip()[:400])
r2 = subprocess.run(["node", "/tmp/flags_probe.js", "seed", "/tmp/b47_smart.js",
                     "/tmp/b47_pre.js"], capture_output=True, text=True)
print("B. THE SEED GUARD (darkPreseedJs):")
print(r2.stdout.strip() or r2.stderr.strip()[:400])
bad = (r1.returncode or 0) + (r2.returncode or 0)
print("PROBE:", "GREEN (the beta47 law holds)" if bad == 0
      else "RED (%d leg(s) failing — the legacy law)" % bad)
sys.exit(0 if bad == 0 else 1)
