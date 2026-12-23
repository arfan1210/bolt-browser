#!/usr/bin/env python3
#!/usr/bin/env python3
# dark_verdict_probe_beta56.py — THE VERDICT-MARGINS PROBE (the brain's
# beta56 brief, MAINTAINER b0f050c): the dark verdict must read the CURRENT
# PAINT in BOTH directions. Part A (behavioral, node mock-DOM): the REAL
# extracted darkIsNowJs — (a) the chess.com class (dark grounds + light
# board viewport) must read '1' (native-dark; the beta48 veto force-inverted
# it to BRIGHT), the vp diag carrying g=dk; the light-grounds guards
# (cricinfo/TDS/anonymous-github) keep the veto -> '0'; the youtube
# dark-container-over-white-html case never reaches the veto -> '1'; the
# transparent-grounds veto -> '0'. Part B (static, the commit door): the
# cached-native-dark branch RE-PROBES darkIsNowJs before any strip — paint
# dark -> strip + the 2.5 s heal; paint LIGHT -> force-apply + the verdict
# healed in BOTH stores + the 'dark cache-override' breadcrumb (the Play
# Store mobile corpse: the desktop-UA render poisoned the verdict).
# RED on beta55 / GREEN here.
import os, re, subprocess, sys, tempfile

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


HARNESS = r'''
const fs = require('fs');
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

# ---- Part A: the behavioral cases (every sample point hits the same bg) ----
CASES = [
    # (a) THE CHESS.COM CLASS: dark grounds + a light BOARD covering the
    # viewport — the light is a CONTENT island on a native-dark page.
    dict(name='chess.com: dark grounds + light board viewport reads NATIVE-DARK (the grounds-aware veto)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(38, 36, 25)'),
                   bodyCs=dict(backgroundColor='rgb(43, 40, 33)')),
         hitBg='rgb(240, 233, 219)', want='1', wantVp='d0l8x0gdk'),
    # the cricinfo guard: light grounds keep the veto -> force-dark
    dict(name='cricinfo guard: light grounds + light viewport keeps the LIGHT veto (force-apply)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(249, 249, 249)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),
    # v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the
    # applied-theme family now rides BEFORE the light-veto — an applied
    # dark theme outranks a light content island (the chess.com cache-
    # light corpse this round fixes) — so this shape FLIPS '0'->'1' by
    # law. The TDS/anonymous-github guard itself is meta-only and keeps
    # its own shape in the beta58 probe (the meta stays AFTER the veto).
    dict(name='applied-theme guard (beta58 re-point): light grounds + light viewport + dark attrs reads NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   attrs=dict(**{'data-color-scheme': 'dark', 'theme': 'dark'})),
         hitBg='rgb(255, 255, 255)', want='1', wantVp='d0l8x0glt'),
    # the youtube guard: a dark container over a white html reads DARK via
    # dw (the grounds never reach the veto) — unchanged
    dict(name='youtube guard: dark viewport over white html reads DARK (dw branch, never the veto)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgba(0, 0, 0, 0)')),
         hitBg='rgb(15, 15, 15)', want='1', wantVp='d8l0x0glt'),
    # transparent grounds: the veto keeps its beta48 shape (g=tr)
    dict(name='transparent-grounds guard: light viewport on transparent grounds keeps the veto',
         opts=dict(htmlCs=dict(backgroundColor='rgba(0, 0, 0, 0)'),
                   bodyCs=dict(backgroundColor='rgba(0, 0, 0, 0)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0gtr'),
    # dark grounds + DARK viewport: the dw branch answers (grounds never
    # flip a dark viewport)
    dict(name='dark-grounds guard: dark viewport reads DARK via dw (unchanged)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(20, 20, 20)'),
                   bodyCs=dict(backgroundColor='rgb(30, 30, 30)')),
         hitBg='rgb(30, 30, 30)', want='1', wantVp='d8l0x0gdk'),
    # mixed: dark grounds + light majority (lw=5 < 4? no — 4+1=5 light) is
    # still the light-island class -> '1'
    dict(name='chess.com mixed corners: light-majority island on dark grounds reads NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(26, 24, 19)'),
                   bodyCs=dict(backgroundColor='rgb(26, 24, 19)')),
         hitBg='rgb(235, 236, 239)', want='1', wantVp='d0l8x0gdk'),
]

with tempfile.TemporaryDirectory() as td:
    isnow_path = os.path.join(td, 'isnow.js')
    open(isnow_path, 'w', encoding='utf8').write(ISNOW or '')
    cases_path = os.path.join(td, 'cases.json')
    # the meta theme-color mock: darkIsNowJs's document.querySelector
    # returns null in the harness (the family legs stay inert)
    import json
    open(cases_path, 'w').write(json.dumps(CASES))
    har_path = os.path.join(td, 'harness.js')
    open(har_path, 'w', encoding='utf8').write(HARNESS)
    r = subprocess.run(['node', har_path, isnow_path, cases_path],
                       capture_output=True, text=True, cwd=td)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr[:400])
need(r.returncode == 0,
     "Part A: the REAL darkIsNowJs reads the verdicts (the chess.com class '1' "
     "with vp g=dk; the light-grounds guards keep the veto; the youtube dw "
     "branch unchanged; transparent grounds keep the veto)")

# ---- Part B: the commit door (static pins on the live BrowserActivity)
# v1.4.37-beta57 re-point (2026-12-20): the door now SETTLES (~500 ms)
# before deciding — the pins follow the settle shape (the re-probe rides
# INSIDE the postDelayed settle; the override leg renamed settle-force);
# the LAW is unchanged: the cache is a seed-gate hint, never the commit
# decision, the current paint decides.
print('B. THE SETTLE RE-PROBE (the Play Store corpse; the beta57 shape; v1.4.37-beta67 re-point 2026-12-23: the STABLE-CACHED hosts ride the dedup — the confirm re-probe precedes any FLIP, the first-visit/capability legs keep the settle)')
cached_i = BA_TEXT.find('if (cached != null) {')
need(cached_i > 0, 'the commit door cache branch exists')
if cached_i > 0:
    seg = BA_TEXT[cached_i:cached_i + 16000]
    dedup_i = seg.find('THE NATIVE-DARK DEDUP')
    isnow_i = seg.find('dw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {')
    force_i = seg.find('darkInvertNow(dw, dhost);')
    strip_i = seg.find('view.evaluateJavascript(MediaHook.darkStripJs(), null);')
    need(dedup_i > 0 and dedup_i < isnow_i,
         'the cached-native-dark branch documents the DEDUP (beta67 re-point: the stable verdict applies directly)')
    need(isnow_i > 0 and force_i > isnow_i,
         'the CONFIRM re-probe PRECEDES any flip (the ~500 ms law the dedup keeps: the instant paint never decides a flip — the document-rate confirm does)')
    need(strip_i > 0 and strip_i < isnow_i,
         'the known-verdict strip lands at the door (the idempotent apply); the re-probe gates the FLIP, not the apply')
    # the verdict heals in BOTH stores inside the dedup-force leg
    fseg = seg[force_i - 1200:force_i + 400]
    need('darkVerdictCache.put(dck, false)' in fseg
         and 'darkVerdictDiskPut(dck, false)' in fseg,
         'the dedup-force heals the verdict in BOTH stores (memory + disk — at document rate now)')
    need('darkInvertNow(dw, dhost);' in fseg,
         'the dedup-force applies the inversion at the second light')
    # the strip-only beta55 shape is GONE: a darkStripJs directly inside the
    # cached branch BEFORE any darkIsNowJs re-probe
    beta55_shape = re.search(r'if \(cached\) \{\s*// v1\.4\.37-beta43[^"]{0,400}?'
                             r'view\.evaluateJavascript\(MediaHook\.darkStripJs\(\), null\);',
                             BA_TEXT, re.S)
    need(not beta55_shape,
         'the blind strip (beta55 shape: darkStripJs before any re-probe) is GONE')
# v1.4.37-beta59 re-point (2026-12-21): the count grew 2->4 (the light branch's settle adds the second force leg — the Diag + logDarkVp pair per leg; the LAW unchanged)
# v1.4.37-beta60 re-point (2026-12-21): the count grew 4->6 (the force-pin's own settle adds the '(pinned)' Diag + its logDarkVp pair)
# v1.4.37-beta67 re-point (2026-12-23): the count shrank 6->4 (the stable-cached native-dark settle's force pair RETIRED with the dedup — the capability/pin legs keep theirs; the LAW rides the dedup-force at document rate)
need(BA_TEXT.count('"dark settle-force "') == 4
     and BA_TEXT.count('logDarkVp(rw, "dark settle-force " + rhost)') == 0,
     'the settle-force legs (the capability + the pin settles; beta67: the stable hosts ride the dedup-force)')
need("vp g" not in MH_TEXT and "'g'+gd" in MH_TEXT
     and "var gd='tr';" in MH_TEXT,
     "the grounds segment rides the vp diag (g=dk|lt|tr)")
need("if(lw>=4&&lw>dw){" in MH_TEXT and "if(gd==='dk')return '1';" in MH_TEXT,
     'the veto is now the grounds-aware branch (dark grounds -> native-dark)')

print()
if fails:
    print('FAILURES (%d):' % len(fails))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('dark_verdict_probe_beta56: ALL GREEN (%s)' % TREE)
