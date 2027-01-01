#!/usr/bin/env python3
# dark_verdict_probe_beta57.py — THE PRE-THEME-RACE PROBE (the brain's
# beta57 brief, MAINTAINER 9015b0f): the commit door must SETTLE before it
# decides — never force/strip on the instant paint. Part A (behavioral,
# node mock-DOM): the REAL extracted darkIsNowJs — the settle verdict
# function is UNCHANGED this round (the frozen beta56 set: the chess.com
# class reads '1' with vp g=dk; the light-grounds guards keep the veto;
# the youtube dw branch; the transparent-grounds veto). Part B (node
# mock-DOM + FAKE CLOCK): the door SIMULATION whose policy is DETECTED
# from the live BrowserActivity — the beta56 door (an immediate
# darkIsNowJs at the door) decides at commit instant t=0, reads the
# PRE-THEME light paint and force-applies; when the site's JS theme
# lands at t=400ms the page sits dark UNDER Bolt's sheet =
# DOUBLE-INVERT = BRIGHT (the chess.com corpse); the beta57 door
# schedules the ~500ms SETTLE re-probe and decides THEN — the themed
# site reads dark at settle -> strip (never bright); the still-light
# site (cricinfo/TDS/anonymous-github, no late theme) forces; the
# native-dark-from-t=0 site (github) strips. Part C (static): the
# settle-armed breadcrumb, the guards at fire time, the verdict writes
# in BOTH stores on both legs, the 2.5 s heal backstop retained, the
# immediate beta56 cache-override leg GONE. RED on beta56 / GREEN here.
import os, re, subprocess, sys, tempfile
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
MH = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java')
BA = os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java')
MH_TEXT = open(MH, encoding='utf8', errors='replace').read()
BA_TEXT = open(BA, encoding='utf8', errors='replace').read()


def js_of(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}",
                  MH_TEXT, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(p for p in parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")


ISNOW = js_of("darkIsNowJs")
fails = []


def need(cond, what):
    print(("  ok:   " if cond else "  FAIL: ") + what)
    if not cond:
        fails.append(what)


# ---- the door-shape detection (the sim's policy source of truth) ----
cached_i = BA_TEXT.find('if (cached != null) {')
door_seg = BA_TEXT[cached_i:cached_i + 16000] if cached_i > 0 else ''
IMMEDIATE = 'view.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {'
SETTLE = '}, 500);' in door_seg
IMMEDIATE_SHAPE = IMMEDIATE in door_seg and not SETTLE
SETTLE_SHAPE = SETTLE and IMMEDIATE not in door_seg

# ---- Part A harness (the beta56 mock-DOM, unchanged) ----
HARNESS = r'''
const fs = require('fs');
global.setInterval = () => 0;   // THE HANG law (the beta55 lesson)
global.setTimeout = () => 0;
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
function mkDoc(opts) {
  const html = el('html', null);
  html.getAttribute = (a) => (opts.attrs && opts.attrs[a]) != null ? opts.attrs[a] : null;
  html.hasAttribute = (a) => false;
  const body = el('body', html);
  html._cs = opts.htmlCs || {};
  body._cs = opts.bodyCs || {};
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [], querySelector: () => null,
    createElement: (t2) => el(t2) };
  return { document, html, body };
}
const ISNOW = fs.readFileSync(process.argv[2], 'utf8');
const CASES = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
for (const c of CASES) {
  const { document } = mkDoc(c.opts);
  const win = { innerWidth: 360, innerHeight: 800 };
  const mkHit = () => {
    const w = el('div', null);
    w._cs = { backgroundColor: c.hitBg };
    return w;
  };
  document.elementFromPoint = () => mkHit();
  let v;
  try {
    const f = new Function('window', 'document', 'getComputedStyle',
      'return (' + ISNOW + ')');
    v = f(win, document, gcs);
  } catch (e2) { v = 'throw'; }
  const vp = win.__boltDkVp || '';
  const ok = v === c.want && (c.wantVp ? vp === c.wantVp : true);
  if (!ok) {
    console.log('  FAIL: ' + c.name + ' (got ' + v + ' vp=' + vp
      + ', want ' + c.want + (c.wantVp ? ' vp=' + c.wantVp : '') + ')');
    process.exitCode = 1;
  } else {
    console.log('  ok: ' + c.name + ' -> ' + v + ' vp=' + vp);
  }
}
'''.strip()

CASES = [
    # the frozen beta56 verdict set — UNCHANGED through beta57; the
    # v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the
    # applied-theme family moved BEFORE the light-veto, so the attrs
    # guard case below FLIPS '0'->'1' by law (the chess.com shape).
    dict(name='chess.com: dark grounds + light board viewport reads NATIVE-DARK (the grounds-aware veto)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(38, 36, 25)'),
                   bodyCs=dict(backgroundColor='rgb(43, 40, 33)')),
         hitBg='rgb(240, 233, 219)', want='1', wantVp='d0l8x0gdk'),
    dict(name='cricinfo guard: light grounds + light viewport keeps the LIGHT veto (force-apply)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(249, 249, 249)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),
    dict(name='applied-theme guard (beta58 re-point): light grounds + light viewport + dark attrs reads NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   attrs=dict(**{'data-color-scheme': 'dark', 'theme': 'dark'})),
         hitBg='rgb(255, 255, 255)', want='1', wantVp='d0l8x0glt'),
    dict(name='youtube guard: dark viewport over white html reads DARK (dw branch, never the veto)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgba(0, 0, 0, 0)')),
         hitBg='rgb(15, 15, 15)', want='1', wantVp='d8l0x0glt'),
    dict(name='transparent-grounds guard: light viewport on transparent grounds keeps the veto',
         opts=dict(htmlCs=dict(backgroundColor='rgba(0, 0, 0, 0)'),
                   bodyCs=dict(backgroundColor='rgba(0, 0, 0, 0)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0gtr'),
    dict(name='dark-grounds guard: dark viewport reads DARK via dw (unchanged)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(20, 20, 20)'),
                   bodyCs=dict(backgroundColor='rgb(30, 30, 30)')),
         hitBg='rgb(30, 30, 30)', want='1', wantVp='d8l0x0gdk'),
    dict(name='chess.com mixed corners: light-majority island on dark grounds reads NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(26, 24, 19)'),
                   bodyCs=dict(backgroundColor='rgb(26, 24, 19)')),
         hitBg='rgb(235, 236, 239)', want='1', wantVp='d0l8x0gdk'),
]

print('A. THE SETTLE VERDICT FUNCTION (darkIsNowJs — unchanged, the frozen beta56 set)')
with tempfile.TemporaryDirectory() as td:
    isnow_path = os.path.join(td, 'isnow.js')
    open(isnow_path, 'w', encoding='utf8').write(ISNOW or '')
    cases_path = os.path.join(td, 'cases.json')
    open(cases_path, 'w').write(json.dumps(CASES))
    har_path = os.path.join(td, 'harness.js')
    open(har_path, 'w', encoding='utf8').write(HARNESS)
    r = subprocess.run(['node', har_path, isnow_path, cases_path],
                       capture_output=True, text=True, cwd=td)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr[:400])
need(r.returncode == 0,
     "Part A: the REAL darkIsNowJs verdicts are UNCHANGED (the chess.com class '1' vp g=dk; "
     "the light-grounds guards keep the veto; the youtube dw branch; the transparent-grounds veto)")

# ---- Part B: the fake-clock door simulation ----
print('B. THE SETTLE SIMULATION (node mock-DOM + fake clock, the door policy from the live Java)')
SIM = r'''
const fs = require('fs');
global.setInterval = () => 0;   // THE HANG law
global.setTimeout = () => 0;
const ISNOW = fs.readFileSync(process.argv[2], 'utf8');
const DOOR = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const SITES = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));

function el(tag, parent) {
  const e = { tagName: tag.toUpperCase(), parentElement: parent || null,
    children: [], _cs: {},
    querySelectorAll: () => [], querySelector: () => null,
    getBoundingClientRect: () => ({ width: 0, height: 0 }),
    classList: (() => { const s = new Set();
      return { contains: (c) => s.has(c), add: (c) => s.add(c), remove: (c) => s.delete(c) }; })() };
  if (parent) parent.children.push(e);
  return e;
}
function gcs(e) {
  return Object.assign({ color: 'rgb(34, 34, 34)',
    backgroundColor: 'rgba(0, 0, 0, 0)', colorScheme: '' }, e._cs || {});
}
// the verdict read against the site's CURRENT paint (the REAL darkIsNowJs)
function verdictFor(state) {
  const html = el('html', null);
  html.getAttribute = () => null; html.hasAttribute = () => false;
  const body = el('body', html);
  html._cs = { backgroundColor: state.htmlBg };
  body._cs = { backgroundColor: state.bodyBg };
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [], querySelector: () => null, createElement: (t) => el(t) };
  const win = { innerWidth: 360, innerHeight: 800 };
  document.elementFromPoint = () => { const w = el('div', null);
    w._cs = { backgroundColor: state.hitBg }; return w; };
  const f = new Function('window', 'document', 'getComputedStyle', 'return (' + ISNOW + ')');
  const v = f(win, document, gcs);
  return { v: v, vp: win.__boltDkVp || '' };
}

// THE FAKE CLOCK
let now = 0;
const timers = [];
function postDelayed(fn, ms) { timers.push({ fn: fn, at: now + ms, fired: false }); }
function runDue() {
  for (const t of timers) {
    if (!t.fired && t.at <= now) { t.fired = true; t.fn(); }
  }
}

function simulate(site) {
  now = 0; timers.length = 0;   // the fake clock is PER-SITE (no cross-site leak)
  const S = { inverted: false, verdictNativeDark: true /* the cached branch */,
             doubleInvertAt: null, decisions: [], nativeDarkPaint: false };
  const paint = () => now >= site.themeAt ? site.post : site.pre;
  const commit = () => {
    if (DOOR.shape === 'immediate') {
      // the beta56 door: the re-probe + the decision at COMMIT INSTANT
      const r = verdictFor(paint());
      if (r.v === '1') { S.inverted = false; S.verdictNativeDark = true; S.decisions.push('strip@' + now); }
      else { S.inverted = true; S.verdictNativeDark = false; S.decisions.push('force@' + now); }
    } else {
      // the beta57 door: the SETTLE re-probe at ~500 ms decides
      postDelayed(() => {
        const r = verdictFor(paint());
        if (r.v === '1') { S.inverted = false; S.verdictNativeDark = true; S.decisions.push('strip@' + now); }
        else { S.inverted = true; S.verdictNativeDark = false; S.decisions.push('force@' + now); }
      }, DOOR.delay);
    }
  };
  commit();
  for (let t = 0; t <= 3000; t += 50) {
    now = t;
    runDue();
    S.nativeDarkPaint = now >= site.themeAt;
    if (S.inverted && S.nativeDarkPaint && S.doubleInvertAt === null) {
      S.doubleInvertAt = now;   // the BRIGHT corpse: dark paint UNDER the inversion
    }
  }
  return S;
}

let bad = 0;
for (const site of SITES) {
  const S = simulate(site);
  const ok = (S.inverted === site.wantInverted)
    && (site.wantDoubleInvert === false ? S.doubleInvertAt === null : true)
    && (site.wantDecision ? S.decisions.some(d => d.startsWith(site.wantDecision)) : true);
  if (!ok) bad++;
  console.log((ok ? '  ok: ' : '  FAIL: ') + site.name
    + ' — inverted=' + S.inverted + ' decisions=[' + S.decisions.join(', ')
    + ']' + (S.doubleInvertAt !== null ? ' DOUBLE-INVERT@' + S.doubleInvertAt + 'ms' : ''));
}
process.exitCode = bad ? 1 : 0;
'''.strip()

SITES = [
    # THE CHESS.COM CLASS: pre-theme-light grounds+paint, the JS theme
    # lands at t=400ms (the dark-grounds + light-board island state).
    # The settle reads dark -> strip; the beta56 immediate door forces
    # at t=0 -> the theme lands under the sheet -> DOUBLE-INVERT = BRIGHT.
    dict(name='chess.com (theme at 400ms): settles DARK -> strip, never double-invert',
         themeAt=400,
         pre=dict(htmlBg='rgb(255, 255, 255)', bodyBg='rgb(255, 255, 255)',
                  hitBg='rgb(255, 255, 255)'),
         post=dict(htmlBg='rgb(38, 36, 25)', bodyBg='rgb(43, 40, 33)',
                   hitBg='rgb(240, 233, 219)'),
         wantInverted=False, wantDoubleInvert=False, wantDecision='strip@500'),
    # THE PLAY-STORE-MOBILE CLASS (the still-light site — the cricinfo/
    # TDS/anonymous-github guard): no late theme, still light at 500ms
    # -> the settle forces (dark within ~0.5 s, no white wait).
    dict(name='still-light site (no late theme): settles LIGHT -> force-apply',
         themeAt=100000,
         pre=dict(htmlBg='rgb(255, 255, 255)', bodyBg='rgb(249, 249, 249)',
                  hitBg='rgb(255, 255, 255)'),
         post=dict(htmlBg='rgb(255, 255, 255)', bodyBg='rgb(249, 249, 249)',
                   hitBg='rgb(255, 255, 255)'),
         wantInverted=True, wantDoubleInvert=False, wantDecision='force@500'),
    # THE GITHUB CLASS: native-dark from t=0 (no pre-theme light) — the
    # settle reads dark -> strip (the regression guard).
    dict(name='github (native-dark from t=0): settles DARK -> strip',
         themeAt=0,
         pre=dict(htmlBg='rgb(13, 17, 23)', bodyBg='rgb(6, 8, 12)',
                  hitBg='rgb(22, 27, 34)'),
         post=dict(htmlBg='rgb(13, 17, 23)', bodyBg='rgb(6, 8, 12)',
                   hitBg='rgb(22, 27, 34)'),
         wantInverted=False, wantDoubleInvert=False, wantDecision='strip@500'),
]

DOOR = dict(shape='settle' if SETTLE_SHAPE else 'immediate', delay=500)
with tempfile.TemporaryDirectory() as td:
    isnow_path = os.path.join(td, 'isnow.js')
    open(isnow_path, 'w', encoding='utf8').write(ISNOW or '')
    door_path = os.path.join(td, 'door.json')
    open(door_path, 'w').write(json.dumps(DOOR))
    sites_path = os.path.join(td, 'sites.json')
    open(sites_path, 'w').write(json.dumps(SITES))
    sim_path = os.path.join(td, 'sim.js')
    open(sim_path, 'w', encoding='utf8').write(SIM)
    r = subprocess.run(['node', sim_path, isnow_path, door_path, sites_path],
                       capture_output=True, text=True, cwd=td)
    print('  [door policy detected from the live Java: %s]' % DOOR['shape'])
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr[:400])
need(SETTLE_SHAPE,
     "the live door is the SETTLE shape (the ~500 ms re-probe; the immediate beta56 "
     "re-probe at the door is GONE — the sim above shows the double-invert it caused)")
need(r.returncode == 0,
     "Part B: the settle decides — the themed site strips at settle (never bright); "
     "the still-light site forces; the native-dark site strips")

# ---- Part C: static pins on the live commit door ----
print('C. THE COMMIT-DOOR PINS (the dedup shape; v1.4.37-beta67 re-point 2026-12-23: the stable-cached hosts apply directly + ONE ~500 ms confirm; the settle survives in the capability/pin legs)')
need(cached_i > 0, 'the commit door cache branch exists')
if cached_i > 0:
    seg = door_seg
    dedup_i = seg.find('THE NATIVE-DARK DEDUP')
    isnow_i = seg.find('dw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {')
    strip_i = seg.find('view.evaluateJavascript(MediaHook.darkStripJs(), null);')
    confirm_i = seg.find('}, 500);')
    need(dedup_i > 0 and dedup_i < isnow_i,
         'the cached-native-dark branch documents the DEDUP (the ~500 ms confirm law rides the re-probe)')
    need('}, 500);' in seg and confirm_i > isnow_i,
         'the confirm re-probe closes at ~500 ms (the postDelayed delay pin)')
    need('dark dedup "' in seg and 'engine=filter' in seg,
         "the door logs the dedup breadcrumb: 'dark dedup <host> verdict= engine=filter'")
    need('if (tabOf(dw) == null) return;' in seg
         and 'if (da != null && dw == da.web && customView != null) return;' in seg
         and 'if (!siteDarkNow(dhost)) return;' in seg
         and 'if (!siteDarkNow(lhost2)) return;' in seg,
         'the confirms ride the live-state guards at fire time (tabOf + customView + siteDarkNow — both arms)')
    # the dedup-strip leg: strip + the native-dark verdict in BOTH stores
    # (the LIGHT arm's strip — the branch's second stripJs site)
    strip2_i = seg.find('MediaHook.darkStripJs()', strip_i + 40) if strip_i > 0 else -1
    sseg = seg[strip2_i - 200:strip2_i + 1400] if strip2_i > 0 else ''
    need('darkVerdictCache.put(lck2, true);' in sseg
         and 'darkVerdictDiskPut(lck2, true);' in sseg,
         'the dedup-strip leg writes the native-dark verdict in BOTH stores (the second dark — at document rate)')
    need('dark dedup-strip "' in seg and '(2 darks) isDarkNow=1' in seg,
         "the dedup-strip breadcrumb: 'dark dedup-strip <host> (2 darks) isDarkNow=1'")
    # the dedup-force leg: force + the light verdict in BOTH stores
    fseg = seg[seg.find('"dark dedup-force "') - 1200:seg.find('"dark dedup-force "') + 400] if '"dark dedup-force "' in seg else ''
    need('darkVerdictCache.put(dck, false);' in fseg
         and 'darkVerdictDiskPut(dck, false);' in fseg
         and 'darkInvertNow(dw, dhost);' in fseg,
         'the dedup-force leg heals the verdict light in BOTH stores + force-applies (the second light — at document rate)')
    # v1.4.37-beta59 re-point (2026-12-21): the count grew 2->4 (the light branch's settle adds the second force leg — the Diag + logDarkVp pair per leg; the LAW unchanged)
    # v1.4.37-beta60 re-point (2026-12-21): the count grew 4->6 (the force-pin's own settle adds the '(pinned)' Diag + its logDarkVp pair)
    # v1.4.37-beta67 re-point (2026-12-23): the count shrank 6->4 (the stable-host settle retired with the dedup; the capability/pin legs keep theirs)
    need(BA_TEXT.count('"dark settle-force "') == 4
         and BA_TEXT.count('logDarkVp(rw, "dark settle-force " + rhost)') == 0,
         "the settle-force legs (the capability + the pin settles — the stable hosts ride the dedup-force)")
    # the beta56 immediate cache-override is RETIRED
    need('"dark cache-override "' not in BA_TEXT,
         'the beta56 immediate cache-override Diag literal is GONE (retired by the settle)')
    need(IMMEDIATE not in seg,
         'no immediate darkIsNowJs re-probe at the door (the commit instant never decides)')

need("vp g" not in MH_TEXT and "'g'+gd" in MH_TEXT
     and "var gd='tr';" in MH_TEXT,
     "the grounds segment rides the vp diag (g=dk|lt|tr — the settle verdict function untouched)")
need("if(lw>=4&&lw>dw){" in MH_TEXT and "if(gd==='dk')return '1';" in MH_TEXT,
     'the grounds-aware veto is unchanged (dark grounds -> native-dark)')

print()
if fails:
    print('FAILURES (%d):' % len(fails))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('dark_verdict_probe_beta57: ALL GREEN (%s)' % TREE)
