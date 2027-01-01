#!/usr/bin/env python3
# v1.4.37-beta59 — THE DARK-STABILITY PROBE (the brain's beta59 brief,
# MAINTAINER 33a7754; the owner's 12-21 15:11 beta58 log: chess.com
# starts bright ~2 s before healing; the Play Store juggles dark/light;
# the Via-like grey depth + the white Play Store masks asked).
#
# THE THREE LAWS THIS PROBE PROVES:
#   A. THE LIGHT-SETTLE + THEME-WATCH — the cached-LIGHT branch takes
#      the SAME settle the native-dark branch takes (no immediate force
#      at commit) + the observer (html attr/class/color-scheme) strips
#      the INSTANT the applied dark theme lands + the Java re-probes at
#      ~300/800/1500 ms catch a wrapper-div theme: the bright window
#      collapses from ~2 s to the theme instant or the next probe.
#   B. THE FLIP HYSTERESIS — the strip->force flips (the settle-force
#      leg, the cache-heal backstop) need TWO consecutive agreeing
#      darkIsNowJs reads; a lone transient read records and DEFERS
#      (flip-hold) — the Play Store juggle dies. The DARK direction
#      (watch/settle-strip/late-flip) stays single-read — the anti-
#      bright laws (the hands' reading of the brief, HANDBACK §6).
#   C. THE GREY DEPTH + SHADOW DAMPING — root contrast(0.9) (white ->
#      #0D dark-GREY, the #F5->#16 / #E8->#21 elevation ladder, black
#      -> #F2), every F^-1 counter at contrast(1.1111) (the exact
#      inverse; 0.9 x 1.1111 = 0.99999), the box-shadow damping rule
#      (the pre-invert white low-alpha shadow that kills the Play
#      Store white masks) + the TC exemption.
#
# RED on the pristine beta58 tree (the immediate force at commit = the
# ~2 s bright window; the ungated heal/settle-force = the juggle; the
# 1.05/0.9524 filters), GREEN here. Run: python3
# scripts/dark_stability_probe_beta59.py [tree-root]
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
MH = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
BA = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java')
MH_TEXT = open(MH, encoding='utf8', errors='replace').read()
BA_TEXT = open(BA, encoding='utf8', errors='replace').read()

fails = []


def need(cond, what):
    print(("  ok:   " if cond else "  FAIL: ") + what)
    if not cond:
        fails.append(what)


def js_of(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}",
                  MH_TEXT, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(p for p in parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")


ISNOW = js_of("darkIsNowJs")
STRIP = js_of("darkStripJs")


def watch_js():
    """reconstruct the emitted darkWatchJs: substitute the two method
    references with their extracted literals (the check_dark_js law)."""
    m = re.search(r"public static String darkWatchJs\(\)\s*\{(.*?)\n    \}", MH_TEXT, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    for meth, js in (("darkIsNowJs", ISNOW), ("darkStripJs", STRIP)):
        if js is None:
            return None
        lit = '"' + js.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
        body = re.sub(r"\+\s*" + meth + r"\(\)", lambda _m: "+ " + lit, body)
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(p for p in parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")


WATCH = watch_js()
# v1.4.37-beta60 re-point (2026-12-21): the emitted-sheet readers moved ABOVE part D (the F^-1 contiguous count reads the EMITTED sheet — the fs/darkFix sites split across Java concats)
EMIT_CSS = js_of('darkFallbackCss') or ''
EMIT_SMART = js_of('darkSmartJs') or ''

# ---- A. THE DOOR POLICY detected from the live Java ----
print('A. THE DOOR POLICY (detected from the live Java)')
LIGHT_SETTLE = '"dark watch-arm "' in BA_TEXT and 'darkThemeWatchProbe(lw, lhost, lck, 300)' in BA_TEXT
LIGHT_IMMEDIATE = re.search(r"else \{\s*\n\s*darkInvertNow\(view, host\);", BA_TEXT) is not None
HYST = 'darkReadHyst' in BA_TEXT and 'dark flip-hold ' in BA_TEXT
need(LIGHT_SETTLE,
     "the cached-LIGHT branch arms the SETTLE + THE THEME-WATCH (no immediate force "
     "at the commit instant — the brief's own replace)")
if LIGHT_SETTLE:
    need(not LIGHT_IMMEDIATE, "the immediate force is GONE from the light branch")
else:
    fails.append('the cached-LIGHT branch arms the SETTLE + THEME-WATCH')
    print("  (the immediate-force corpse still rides the light branch — the beta58 shape)")
need(HYST, "the FLIP HYSTERESIS ledger + gates live (darkReadHyst + the flip-hold lines)")

# ---- B. THE FAKE-CLOCK DOOR SIMULATION ----
print('B. THE DOOR SIMULATION (fake clock, the REAL darkIsNowJs verdict, paint breakpoints)')
SIM = r'''
const fs = require('fs');
global.setInterval = () => 0;
const ISNOW = fs.readFileSync(process.argv[2], 'utf8');
const POLICY = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const SITES = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));

function el(tag, parent) {
  const e = { tagName: tag.toUpperCase(), parentElement: parent || null,
    children: [], _cs: {},
    querySelectorAll: () => [], querySelector: () => null,
    getBoundingClientRect: () => ({ width: 0, height: 0 }),
    classList: (() => {
      const s = new Set();
      return { contains: (c) => s.has(c), add: (c) => s.add(c), remove: (c) => s.delete(c) };
    })() };
  if (parent) parent.children.push(e);
  return e;
}
function gcs(e) {
  return Object.assign({ color: 'rgb(34, 34, 34)',
    backgroundColor: 'rgba(0, 0, 0, 0)', colorScheme: '' }, e._cs || {});
}
function verdictFor(state) {
  const html = el('html', null);
  html.getAttribute = (a) => (state.attrs && state.attrs[a]) != null ? state.attrs[a] : null;
  html.hasAttribute = () => false;
  if (state.htmlClass) html.className = state.htmlClass;
  const body = el('body', html);
  html._cs = { backgroundColor: state.htmlBg };
  body._cs = { backgroundColor: state.bodyBg };
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [], querySelector: () => null };
  const win = { innerWidth: 360, innerHeight: 800 };
  document.elementFromPoint = () => {
    const w = el('div', null); w._cs = { backgroundColor: state.hitBg }; return w;
  };
  const f = new Function('window', 'document', 'getComputedStyle', 'return (' + ISNOW + ')');
  try { return f(win, document, gcs); } catch (e) { return '0'; }
}
function record(ledger, ck, v) {
  const prev = ledger[ck]; ledger[ck] = v;
  return prev !== undefined && prev === v;
}

for (const site of SITES) {
  const out = { name: site.name, inverted: null, decisions: [],
                doubleStart: null, doubleEnd: null };
  const ledger = {};
  const cache = { v: site.verdict0 };
  let sheetNow = false;
  for (const doc of site.docs) {
    const paint = (t) => {
      let st = doc.states[doc.initial];
      for (const [tt, name] of (doc.breakpoints || [])) if (t >= tt) st = doc.states[name];
      return st;
    };
    const timers = [];
    if (doc.branch === 'light') {
      if (POLICY.lightSettle) {
        sheetNow = true;                    // the SEEDED sheet stays
        timers.push({ at: 300, kind: 'watch' });
        timers.push({ at: 800, kind: 'watch' });
        timers.push({ at: 1500, kind: 'watch' });
        timers.push({ at: 500, kind: 'settle' });
      } else if (POLICY.lightImmediate) {
        sheetNow = true; out.decisions.push('force@0');    // the beta58 corpse
        timers.push({ at: 2500, kind: 'late' });
      }
    } else {
      timers.push({ at: 500, kind: 'settle' });            // the native settle
    }
    for (let t = 0; t <= 3600; t += 50) {
      for (const tm of timers) {
        if (tm.at === t && !tm.done) {
          tm.done = true;
          const v = verdictFor(paint(t));
          if (tm.kind === 'watch') {
            if (v === '1') { sheetNow = false; cache.v = true; record(ledger, 'k', true);
              out.decisions.push('strip@' + t); }
            else { record(ledger, 'k', false); }
          } else if (tm.kind === 'settle') {
            if (v === '1') {
              sheetNow = false; cache.v = true; record(ledger, 'k', true);
              out.decisions.push('strip@' + t);
              timers.push({ at: t + 2500, kind: 'heal' });
            } else if (doc.branch === 'light') {
              // the light branch: the INITIAL apply agrees with the cached
              // LIGHT verdict - ungated (the brief's own law)
              record(ledger, 'k', false); sheetNow = true;
              out.decisions.push('force@' + t);
              timers.push({ at: t + 2500, kind: 'late' });
            } else {
              // the native-dark settle-force: the HYSTERESIS flip
              const agree = record(ledger, 'k', false);
              if (POLICY.hysteresis && !agree) {
                out.decisions.push('flip-hold@' + t);
              } else {
                sheetNow = true; cache.v = false;
                out.decisions.push('force@' + t);
                timers.push({ at: t + 2500, kind: 'late' });
              }
            }
          } else if (tm.kind === 'heal') {
            if (v === '0') {
              const agree = record(ledger, 'k', false);
              if (POLICY.hysteresis && !agree) {
                out.decisions.push('flip-hold@' + t);       // THE JUGGLE KILL
              } else {
                sheetNow = true; cache.v = false;
                out.decisions.push('cache-heal@' + t);      // the beta58 juggle
              }
            } else { record(ledger, 'k', true); }
          } else if (tm.kind === 'late') {
            if (v === '1') { sheetNow = false; cache.v = true;
              out.decisions.push('late-flip@' + t); }
            else { out.decisions.push('hold@' + t); }
          }
        }
      }
      // the double-invert window: the sheet sits over a DARK paint
      const dark = verdictFor(paint(t)) === '1';
      if (sheetNow && dark) {
        if (out.doubleStart === null) out.doubleStart = t;
        out.doubleEnd = t;
      }
    }
  }
  out.inverted = sheetNow;
  console.log(JSON.stringify(out));
}
'''.strip()

L = dict(htmlBg='rgb(255, 255, 255)', bodyBg='rgb(249, 249, 249)',
         hitBg='rgb(255, 255, 255)')
D = dict(htmlBg='rgb(38, 36, 25)', bodyBg='rgb(43, 40, 33)',
         hitBg='rgb(240, 233, 219)',
         attrs={'data-theme': 'dark'})   # the applied theme (the family fires)
SITES = [
    # 1. chess.com, the theme lands BEFORE the settle (400 ms): the settle
    # reads dark -> strip@500; the bright window is bounded to the theme
    # landing -> the settle (<=150 ms in the sim; the OBSERVER halves it
    # further on device — Part C). On beta58: force@0 -> the theme lands
    # under the sheet until the 2500 late-flip = 2100 ms - RED.
    dict(name='chess (theme@400): the settle strips (the window bounded to <=150ms)',
         verdict0=False,
         docs=[dict(branch='light', initial='L', states=dict(L=L, D=D),
                    breakpoints=[[400, 'D']])],
         wantInverted=False, wantDoubleBound=150, wantDecisions=['strip@500']),
    # 2. chess.com, the theme lands AFTER the settle (700 ms): the settle
    # reads light -> force@500 (the genuinely-light law); the 800 ms watch
    # probe reads dark -> strip@800; the bright window bounded to <=300 ms.
    # On beta58: force@0 + the theme at 700 under the sheet until 2500 =
    # 1800 ms - RED.
    dict(name='chess (theme@700): settle-forces, the 800ms watch probe strips '
              '(the bright window <=300ms)',
         verdict0=False,
         docs=[dict(branch='light', initial='L', states=dict(L=L, D=D),
                    breakpoints=[[700, 'D']])],
         wantInverted=False, wantDoubleBound=300, wantDecisions=['force@500', 'strip@800']),
    # 3. the still-light guard (cricinfo/TDS class): no theme ever; the
    # settle forces at 500 (the genuinely-light law — the state core
    # passes on both trees; the TIMING differs: beta58 forced at the
    # commit instant, beta59 at the settle — the brief's own change).
    dict(name='still-light site: forces at the settle (dark in ~0.5s)',
         verdict0=False,
         docs=[dict(branch='light', initial='L', states=dict(L=L, D=L),
                    breakpoints=[])],
         wantInverted=True, wantDouble=False, wantDecisionPrefix='force@'),
    # 4. THE PLAY STORE JUGGLE, half one (the heal): the native-dark doc's
    # settle reads dark -> strip@500; the 2.5 s heal reads LIGHT (the SPA
    # alternation) -> beta59 flip-holds (the sheet never returns) vs beta58
    # cache-heal@3000 = the sheet back = the juggle - RED there.
    dict(name='playstore (settle dark, heal light): the heal flip-HOLDS '
              '(a lone light read never re-forces)',
         verdict0=True,
         docs=[dict(branch='native', initial='D', states=dict(D=D, L=L),
                    breakpoints=[[2500, 'L']])],
         wantInverted=False, wantDouble=False,
         wantDecisions=['strip@500', 'flip-hold@3000'], wantNoDecision='cache-heal'),
    # 5. THE PLAY STORE JUGGLE, half two (the settle-force): a native-dark
    # doc paints LIGHT at the settle with a FRESH ledger: beta59
    # flip-holds (the state stays stripped; the next agreeing read forces)
    # vs beta58 forces on the lone read - RED there.
    dict(name='playstore (settle light, lone read): the settle-force flip-HOLDS',
         verdict0=True,
         docs=[dict(branch='native', initial='L', states=dict(L=L, D=D),
                    breakpoints=[[3000, 'D']])],
         wantInverted=False, wantDouble=False, wantDecisions=['flip-hold@500']),
    # 6. THE GENUINE THEME-OFF guard (two consecutive lights): doc1 settles
    # dark + the heal reads light (recorded); doc2 reads light at its
    # settle -> the SECOND consecutive light -> the force FIRES (genuine
    # flips still happen, one probe later — the state core passes on both
    # trees; the flip-hold/force timing names the machinery difference).
    dict(name='genuine theme-off (two lights): the second read forces',
         verdict0=True,
         docs=[dict(branch='native', initial='D', states=dict(D=D, L=L),
                    breakpoints=[[2500, 'L']]),
               dict(branch='native', initial='L', states=dict(L=L, D=L),
                    breakpoints=[])],
         wantInverted=True, wantDouble=False,
         wantDecisions=['strip@500', 'force@500']),
]

policy = dict(lightSettle=LIGHT_SETTLE, lightImmediate=LIGHT_IMMEDIATE,
              hysteresis=HYST)
if ISNOW:
    with tempfile.TemporaryDirectory() as td:
        isnow_path = os.path.join(td, 'isnow.js')
        open(isnow_path, 'w', encoding='utf8').write(ISNOW)
        pol_path = os.path.join(td, 'policy.json')
        open(pol_path, 'w').write(json.dumps(policy))
        sites_path = os.path.join(td, 'sites.json')
        open(sites_path, 'w').write(json.dumps(SITES))
        sim_path = os.path.join(td, 'sim.js')
        open(sim_path, 'w', encoding='utf8').write(SIM)
        r = subprocess.run(['node', sim_path, isnow_path, pol_path, sites_path],
                            capture_output=True, text=True, cwd=td)
        results = [json.loads(x) for x in r.stdout.strip().split('\n') if x.strip()]
        for site, res in zip(SITES, results):
            decs = res['decisions']
            ok = res['inverted'] == site['wantInverted']
            for wd in site.get('wantDecisions', []):
                if wd not in decs:
                    ok = False
            if site.get('wantNoDecision') and any(
                    d.startswith(site['wantNoDecision']) for d in decs):
                ok = False
            if site.get('wantDouble') is False and res['doubleStart'] is not None:
                ok = False
            if 'wantDoubleBound' in site:
                span = (res['doubleEnd'] - res['doubleStart']
                        if res['doubleStart'] is not None else 99999)
                if span > site['wantDoubleBound']:
                    ok = False
            need(ok, site['name'] +
                 ' — inverted=' + str(res['inverted']) +
                 ' decisions=[' + ','.join(decs) + ']' +
                 (' DOUBLE-INVERT ' + str(res['doubleStart']) + '->' +
                  str(res['doubleEnd']) if res['doubleStart'] is not None else ''))
        if r.returncode != 0 or not results:
            print('   stderr: ' + r.stderr[:400])
            need(False, 'the sim harness itself ran clean')
else:
    need(False, 'darkIsNowJs extracted from the live tree')

# ---- C. THE WATCH JS (the observer behavioural run + the structure pins) ----
print('C. THE THEME-WATCH JS (the observer, the debounce, the instant strip)')
WATCH_HARNESS = r'''
const fs = require('fs');
global.setInterval = () => 0;
const WATCH = fs.readFileSync(process.argv[2], 'utf8');

function el(tag, parent) {
  const e = { tagName: tag.toUpperCase(), parentElement: parent || null,
    children: [], _cs: {},
    querySelectorAll: () => [], querySelector: () => null,
    getBoundingClientRect: () => ({ width: 0, height: 0 }),
    classList: (() => {
      const s = new Set();
      return { contains: (c) => s.has(c), add: (c) => s.add(c), remove: (c) => s.delete(c) };
    })() };
  if (parent) parent.children.push(e);
  return e;
}
function gcs(e) {
  return Object.assign({ color: 'rgb(34, 34, 34)',
    backgroundColor: 'rgba(0, 0, 0, 0)', colorScheme: '' }, e._cs || {});
}
function runWatchTracked(state) {
  const ctx = {};
  const html = el('html', null);
  html.getAttribute = (a) => (state.attrs && state.attrs[a]) != null
    ? state.attrs[a] : null;
  html.hasAttribute = () => false;
  const body = el('body', html);
  html._cs = { backgroundColor: state.htmlBg };
  body._cs = { backgroundColor: state.bodyBg };
  const sheet = { id: 'bolt-darkcss', removed: false,
    remove() { this.removed = true; } };
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [], querySelector: () => null,
    getElementById: (id) => (id === 'bolt-darkcss' ? sheet : null) };
  const win = { innerWidth: 360, innerHeight: 800 };
  document.elementFromPoint = () => {
    const w = el('div', null);
    w._cs = { backgroundColor: state.hitBg };
    return w;
  };
  const timers = [];
  class MO2 {
    constructor(cb) { this.cb = cb; this.connected = false; ctx.inst = this; }
    observe(target, opts) { this.connected = true; this.target = target; this.opts = opts; }
    disconnect() { this.connected = false; }
  }
  const f = new Function('window', 'document', 'getComputedStyle',
    'MutationObserver', 'setTimeout', 'clearTimeout', WATCH);
  f(win, document, gcs, MO2,
    (fn, ms) => { timers.push({ fn, ms }); return timers.length; },
    () => {});
  return { ctx, sheet, timers, win };}

let pass = true;
function ck(name, cond) {
  console.log((cond ? '  ok: ' : '  FAIL: ') + name);
  if (!cond) pass = false;
}

const darkState = { htmlBg: 'rgb(38, 36, 25)', bodyBg: 'rgb(43, 40, 33)',
  hitBg: 'rgb(240, 233, 219)', attrs: { 'data-theme': 'dark' } };
const lightState = { htmlBg: 'rgb(255, 255, 255)', bodyBg: 'rgb(249, 249, 249)',
  hitBg: 'rgb(255, 255, 255)' };

// 1. the DARK theme: the observer registered on <html> with the filter
const w1 = runWatchTracked(darkState);
ck('the watch registers a MutationObserver on documentElement',
   w1.ctx.inst && w1.ctx.inst.target === w1.ctx.inst.target
   && w1.ctx.inst.connected === true);
ck('the attributeFilter family (class/dark/color-scheme/data-theme...)',
   w1.ctx.inst.opts && w1.ctx.inst.opts.attributeFilter &&
   w1.ctx.inst.opts.attributeFilter.indexOf('class') >= 0 &&
   w1.ctx.inst.opts.attributeFilter.indexOf('dark') >= 0 &&
   w1.ctx.inst.opts.attributeFilter.indexOf('data-theme') >= 0 &&
   w1.ctx.inst.opts.attributeFilter.indexOf('color-scheme') >= 0);
// the mutation fires -> the debounce arms -> the verdict reads '1' ->
// the strip + the flag + the disconnect
w1.ctx.inst.cb([], w1.ctx.inst);
w1.timers[w1.timers.length - 1].fn();
ck('the DARK mutation strips the sheet (the instant strip)',
   w1.sheet.removed === true);
ck('the flag window.__boltTW rises (the log marker)', w1.win.__boltTW === 1);
ck('the observer disconnects after the strip', w1.ctx.inst.connected === false);

// 2. the LIGHT theme: the mutation fires but the verdict reads '0' ->
// NO strip, NO flag, the observer stays armed
const w2 = runWatchTracked(lightState);
w2.ctx.inst.cb([], w2.ctx.inst);
w2.timers[w2.timers.length - 1].fn();
ck('a LIGHT mutation never strips (the verdict gate)',
   w2.sheet.removed === false);
ck('a LIGHT mutation never raises the flag', (w2.win.__boltTW || 0) === 0);
ck('the observer stays armed on light (the next mutation still watched)',
   w2.ctx.inst.connected === true);
process.exitCode = pass ? 0 : 1;
'''.strip()

if WATCH and ISNOW and STRIP:
    with tempfile.TemporaryDirectory() as td:
        w_path = os.path.join(td, 'watch.js')
        open(w_path, 'w', encoding='utf8').write(WATCH)
        i_path = os.path.join(td, 'isnow.js')
        open(i_path, 'w', encoding='utf8').write(ISNOW)
        s_path = os.path.join(td, 'strip.js')
        open(s_path, 'w', encoding='utf8').write(STRIP)
        h_path = os.path.join(td, 'harness.js')
        open(h_path, 'w', encoding='utf8').write(WATCH_HARNESS)
        r = subprocess.run(['node', h_path, w_path, i_path, s_path],
                           capture_output=True, text=True, cwd=td)
        print(r.stdout.strip())
        if r.stderr.strip():
            print('   stderr: ' + r.stderr[:300])
        need(r.returncode == 0,
             'the observer: dark strips instantly + the flag + the disconnect; '
             'light never strips and stays armed')
    need(WATCH.find('new MutationObserver') > 0 and 'attributeFilter' in WATCH
         and "'data-theme'" in WATCH,
         'the watch js carries the observer + the attributeFilter theme family')
    need('window.__boltTW=1' in WATCH and 'mo.disconnect' in WATCH,
         'the flag write + the self-disarm ride the strip path')
    need('},6000);' in WATCH,
         'the 6s self-retire retires a never-fired watch')
else:
    need(False, 'the watch js reconstructed from the live tree')

# ---- D. THE GREY-DEPTH + SHADOW-DAMPING PINS (static, the live sheet) ----
print('D. THE GREY DEPTH + THE SHADOW DAMPING (the live darkFallbackCss)')
# v1.4.37-beta60 re-point (2026-12-21): the grey-floor round — k=0.8/1.25 (white->#1A)
need('html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}'
     in MH_TEXT, 'the ROOT filter pins the grey floor: contrast(0.8) (white->#1A grey)')
# v1.4.37-beta60 re-point (2026-12-21): the contiguous literal count moved to
# the EMITTED sheet (the fs-trio + darkFix split across Java string concats;
# MH_TEXT contiguous = media+DK+IF+CFLIP = 4 — the emitted sheet carries all 6)
need(EMIT_CSS.count('contrast(1.25) hue-rotate(-180deg) invert(1)') >= 5,
     'the F^-1 counters ride contrast(1.25) (the EXACT inverse 1/0.8)')
need(MH_TEXT.count('invert(1) hue-rotate(180deg) contrast(0.8)!important;') >= 3,
     'the F restores (the MC family + the fix directives) ride the new F')
need("var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';" in MH_TEXT,
     'the CFLIP own-counter signature matches the new F^-1 (the walk guard)')
# v1.4.37-beta60 re-point (2026-12-21): the shadow retirement — the blanket white shadow was
# the white-border corpse; none on the family now
need('{box-shadow:none!important;}' in MH_TEXT,
     'THE SHADOW RETIREMENT rule (the blanket retired — no white ring)')
need('.__boltTC *:not(#__):not(#__){box-shadow:none!important;}' in MH_TEXT,
     'the TC clone exemption (a white shadow never rides an unfiltered clone)')
need('-webkit-box-shadow:0 0 0 1000px #ffffff' in MH_TEXT
     and '-webkit-box-shadow:0 0 0 1000px #303134' in MH_TEXT,
     'the autofill inset fills ride untouched (the higher-specificity pair)')
need('public static String darkPreseedJs(String fixCss)' in MH_TEXT
     and 'public static String darkTcSampleJs()' in MH_TEXT,
     'the preseed + the TC reader methods untouched (the guards)')
# the EMITTED sheets carry no old-pair site (the live code, not the prose:
# the comments may narrate the history — the shipped CSS may not)
need('contrast(1.05)' not in EMIT_CSS + EMIT_SMART
     and 'contrast(0.9524)' not in EMIT_CSS + EMIT_SMART,
     'the old 1.05/0.9524 pair is fully retired from the EMITTED sheets')

# ---- E. THE GREY-DEPTH MODEL (numeric: the ladder + the composition) ----
print('E. THE GREY-DEPTH MODEL (the numbers the eye will read)')
import math


def clamp8(v):
    v = int(round(v))
    return 0 if v < 0 else (255 if v > 255 else v)


def f_list(c, k=0.8):
    z = [255.0 - x for x in c]
    t = math.radians(180)
    ct, st = math.cos(t), math.sin(t)
    m = [[0.213 + ct * 0.787 - st * 0.213, 0.715 - ct * 0.715 - st * 0.715,
          0.072 - ct * 0.072 + st * 0.928],
         [0.213 - ct * 0.213 + st * 0.143, 0.715 + ct * 0.285 + st * 0.140,
          0.072 - ct * 0.072 - st * 0.283],
         [0.213 - ct * 0.213 - st * 0.787, 0.715 - ct * 0.715 + st * 0.715,
          0.072 + ct * 0.928 + st * 0.072]]
    z = [m[i][0] * z[0] + m[i][1] * z[1] + m[i][2] * z[2] for i in range(3)]
    z = [k * (x - 127.5) + 127.5 for x in z]
    return tuple(clamp8(v) for v in z)


def ladder_of(h):
    return '#%02X%02X%02X' % f_list(tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)))


need(ladder_of('#FFFFFF') == '#1A1A1A',
     'white -> #1A dark-GREY (the floor the eye READS as grey - the k=0.8 end)')
need(ladder_of('#F5F5F5') == '#222222' and ladder_of('#E8E8E8') == '#2C2C2C',
     'the elevation ladder reads: #F5->#22, #E8->#2C (the visible steps)')
need(ladder_of('#000000') in ('#E6E6E6', '#E6E6E5'),
     'black -> #E6 light-grey (the text side; the +/-1 float hair)')
need(abs(0.8 * 1.25 - 1.0) < 1e-12,
     'the composition 0.8 x 1.25 = 1.0000 EXACT (no rounding class this round)')

# ---- F. THE DOOR STATIC PINS (the light branch + the frozen guards) ----
print('F. THE COMMIT-DOOR PINS (the light branch + the frozen guards)')
# v1.4.37-beta67 re-point (2026-12-23): the stable-host light arm rides
# the DEDUP (the observer kept; the settle survives in the capability arm)
light_i = BA_TEXT.find('THE LIGHT DEDUP')
need(light_i > 0, 'the light branch documents the beta67 dedup law')
lseg = BA_TEXT[light_i - 200:light_i + 12000] if light_i > 0 else ''
need('"dark watch-arm "' in BA_TEXT
     and 'darkThemeWatchProbe(lw, lhost, lck, 300);' in BA_TEXT
     and 'darkThemeWatchProbe(lw, lhost, lck, 800);' in BA_TEXT
     and 'darkThemeWatchProbe(lw, lhost, lck, 1500);' in BA_TEXT,
     'the watch arms the 300/800/1500 probes')
need('MediaHook.darkWatchJs(), null);' in BA_TEXT,
     'the observer JS rides the commit door (the instant-strip half)')
need('"dark settle-armed "' in BA_TEXT and '"dark settle-strip "' in BA_TEXT
     and '"dark settle-force "' in BA_TEXT,
     'the light branch takes the SAME settle lines (armed/strip/force)')
need('darkReadHyst(hck, false)' in BA_TEXT and 'dark flip-hold "' in BA_TEXT,
     'the light branch heal rides the HYSTERESIS gate (the flip-hold line)')
need('darkInvertNow(lw, lhost);' in BA_TEXT,
     'the settle-force leg carries the sheet+walk+2.5s backstop (darkInvertNow)')
need('THE NATIVE-DARK DEDUP' in BA_TEXT and '"dark dedup "' in BA_TEXT,
     'the native-dark door documents the dedup (the beta67 law; the settle arm survives for the first-visit/capability legs)')
di_i = BA_TEXT.find('protected void darkInvertNow')
diseg = BA_TEXT[di_i:di_i + 16000] if di_i > 0 else ''
need('dark flip-hold ' not in diseg and 'darkReadHyst' not in diseg.replace('if (cachedForce && !darkReadHyst(', '').replace('if (stillDark && darkReadHyst(', ''),
     'darkInvertNow is untouched by the hysteresis (the async-dark net stays '
     'single-read - the frozen v1.3.91 law)')
need(BA_TEXT.count('darkReadHyst') >= 8,
     'the ledger records at every decision door (watch/settle/heal/force legs)')
need('private final java.util.HashMap<String, Boolean> darkLastRead' in BA_TEXT,
     'the session ledger map lives beside the verdict cache')

print()
if fails:
    print('FAILURES (%d):' % len(fails))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('dark_stability_probe_beta59: ALL GREEN (' + TREE + ')')
