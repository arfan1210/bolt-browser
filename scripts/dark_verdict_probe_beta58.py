#!/usr/bin/env python3
# dark_verdict_probe_beta58.py — THE APPLIED-THEME CONSULT PROBE (the
# brain's beta58 brief, MAINTAINER 966a39f): chess.com is CACHE-LIGHT so
# beta57's settle (native-dark branch only) never runs for it, and
# darkIsNowJs's light-veto returns '0' BEFORE the applied-theme family —
# the site's own dark wrapper theme is never consulted. THE FIX LAW:
# the APPLIED-DARK-THEME signals (computed color-scheme:dark; the html
# theme attrs data-theme/data-mode/data-color-mode/data-theme-mode/
# data-color-scheme/color-scheme; the html dark attr; the html dark
# class) are consulted BEFORE the viewport light-veto -> native-dark
# regardless of a light content island (the board). Meta theme-color
# stays AFTER the veto (cricinfo/anonymous-github are meta-only).
# Part A (behavioral, node mock-DOM — the REAL extracted darkIsNowJs):
# RED on the pristine beta57 tree (the applied-dark + light-board +
# light-grounds shapes read '0'), GREEN on the fixed tree ('1').
# Guards: cricinfo (color-scheme light, no attrs) '0'; youtube dw-wins
# '1' d8l0x0glt; light no-applied-theme veto '0'; transparent grounds
# '0'; the meta-after-veto guard '0' (a dark meta NEVER rides the
# pre-veto consult); the dark-grounds island (the beta56 law) '1' g=dk.
# Part B (static pins): the live ladder order dw-win < family < veto <
# meta; ONE attrs list (moved, not duplicated); the grounds-aware veto
# unchanged; the door byte-untouched (the settle shape); the preseed
# byte-untouched (its own trimmed ladder); the SPA probe embeds the
# verdict function (the fix propagates for free); check_dark_js on the
# edited darkIsNowJs (the beta48 brace-corpse law).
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


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i > 0 else ''


ISNOW = js_of("darkIsNowJs")
fails = []


def need(cond, what):
    print(("  ok:   " if cond else "  FAIL: ") + what)
    if not cond:
        fails.append(what)


# ---- Part A harness (the beta56/57 mock-DOM, EXTENDED: the attrs mock
# gains computed colorScheme, html className, the bare dark attr, and a
# META mock — the applied-theme family is only honest if its whole
# signal class is modelled) ----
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
  html.hasAttribute = (a) => !!(opts.htmlDarkAttr && a === 'dark');
  if (opts.htmlClass) html.className = opts.htmlClass;
  const body = el('body', html);
  html._cs = opts.htmlCs || {};
  body._cs = opts.bodyCs || {};
  const document = { documentElement: html, body: body,
    querySelectorAll: () => [],
    querySelector: (sel) => {
      if (opts.meta && sel.indexOf('theme-color') >= 0) {
        return { getAttribute: (n) => (n === 'content' ? opts.meta : null) };
      }
      return null;
    },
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
    # THE CHESS.COM CLASS (the beta58 corpse): the site's own dark theme
    # is APPLIED (the html theme attrs), but the bright board fills the
    # viewport and the html/body grounds read light (the theme lives on
    # a wrapper) — the light-veto used to return '0' before the family
    # ever ran. RED on beta57 ('0'), GREEN on beta58 ('1').
    dict(name='chess.com attrs: applied dark theme (html attrs) + light board + light grounds -> NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(247, 247, 247)'),
                   attrs=dict(**{'data-theme': 'dark', 'color-scheme': 'dark'})),
         hitBg='rgb(240, 233, 219)', want='1', wantVp='d0l8x0glt'),
    dict(name='chess.com computed colorScheme: color-scheme:dark over light grounds + light board -> NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)',
                               colorScheme='dark'),
                   bodyCs=dict(backgroundColor='rgb(247, 247, 247)')),
         hitBg='rgb(240, 233, 219)', want='1', wantVp='d0l8x0glt'),
    dict(name='chess.com html class: the dark class over light grounds + light board -> NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(247, 247, 247)'),
                   htmlClass='theme-dark'),
         hitBg='rgb(240, 233, 219)', want='1', wantVp='d0l8x0glt'),
    # THE CRICINFO GUARD (the brain's guard list): color-scheme LIGHT,
    # no dark attrs, no dark class — the veto fires exactly as before.
    dict(name='cricinfo guard: light grounds + light viewport + color-scheme LIGHT keeps the LIGHT veto',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)',
                              colorScheme='light'),
                   bodyCs=dict(backgroundColor='rgb(249, 249, 249)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),
    # THE ANONYMOUS-GITHUB GUARD (meta-only): a DARK meta theme-color
    # over light grounds + light viewport + no applied-theme signal —
    # the meta stays AFTER the veto, so the veto wins: '0'.
    dict(name='meta-after-veto guard: dark meta theme-color + no applied theme keeps the LIGHT veto',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)',
                              colorScheme='light'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   meta='#1e2327'),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),
    # THE YOUTUBE GUARD: the dw branch wins FIRST — a dark viewport never
    # needs the family (dw-wins-first unchanged).
    dict(name='youtube guard: dark viewport over white html reads DARK (dw branch, never the family)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgba(0, 0, 0, 0)')),
         hitBg='rgb(15, 15, 15)', want='1', wantVp='d8l0x0glt'),
    # THE BETA56 ISLAND LAW (unchanged): a light CONTENT island over
    # DARK grounds reads native-dark through the veto's gd='dk' branch
    # — with NO applied-theme signal, exactly as before.
    dict(name='dark-grounds island: light board over dark grounds (no applied theme) -> NATIVE-DARK (the beta56 law)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(38, 36, 25)'),
                   bodyCs=dict(backgroundColor='rgb(43, 40, 33)')),
         hitBg='rgb(240, 233, 219)', want='1', wantVp='d0l8x0gdk'),
    # THE PLAIN LIGHT PAGE (no applied theme, light grounds): the veto.
    dict(name='light no-applied-theme page: light grounds + light viewport keeps the LIGHT veto (force-apply)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(249, 249, 249)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),
    # THE TRANSPARENT-GROUNDS GUARD: no applied theme -> the veto keeps
    # its beta48 shape (g=tr).
    dict(name='transparent-grounds guard: light viewport on transparent grounds (no applied theme) keeps the veto',
         opts=dict(htmlCs=dict(backgroundColor='rgba(0, 0, 0, 0)'),
                   bodyCs=dict(backgroundColor='rgba(0, 0, 0, 0)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0gtr'),
    # THE PLAY-STORE-MOBILE CLASS: light everything, no theme, no
    # signals — the verdict stays '0' (the settle-force class).
    dict(name='play-store mobile class: light everything, no theme -> LIGHT (the force verdict)',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(248, 249, 250)')),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),
]

print('A. THE VERDICT FUNCTION (darkIsNowJs — the REAL extracted JS on this tree)')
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
     "Part A: the applied-dark-theme shapes read NATIVE-DARK (attrs/computed colorScheme/html class over a light island) "
     "and every guard keeps its verdict (cricinfo light; meta-after-veto; youtube dw; the dark-grounds island; "
     "the plain/transparent light vetoes)")

# ---- Part B: static pins on the live ladder ----
print('B. THE LADDER PINS (the live darkIsNowJs + the untouched door)')
probe = seg(MH_TEXT, "public static String darkIsNowJs()", 9000)
vp_i = probe.find("window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;")
dw_i = probe.find("if(dw>=4&&dw>lw)return '1';")
fam_i = probe.find("colorScheme||''")
attrs_i = probe.find("var attrs=['data-theme'")
veto_i = probe.find("if(lw>=4&&lw>dw){")
gd_i = probe.find("if(gd==='dk')return '1';")
meta_i = probe.find("meta[name=")
need(vp_i > 0, 'the vp diag write exists (d/l/x/g segments)')
need(dw_i > 0 and vp_i < dw_i,
     'the dw-win rides AFTER the vp diag write (the diag read-back order unchanged)')
need(fam_i > 0 and dw_i < fam_i,
     'THE APPLIED-THEME FAMILY sits AFTER the dw-win (dw-wins-first — the youtube guard: a dark viewport never needs the family)')
need(veto_i > 0 and fam_i < veto_i,
     'THE APPLIED-THEME FAMILY sits BEFORE the light-veto (the beta58 law: an applied dark theme outranks a light content island)')
need(attrs_i > 0 and attrs_i < veto_i,
     "the html theme-attr consult (data-theme/data-mode/data-color-mode/data-theme-mode/data-color-scheme/color-scheme) rides in the pre-veto family")
need(meta_i > veto_i,
     'the meta theme-color consult stays AFTER the light-veto (the anonymous-github guard — the meta never rides the pre-veto consult)')
need('if(h.hasAttribute(' in probe[:veto_i],
     'the bare html dark attr rides in the pre-veto family')
need("(h.className||'')" in probe[:veto_i],
     'the html dark class consult rides in the pre-veto family')
need(probe.count("var attrs=[") == 1,
     'exactly ONE attrs list in the verdict function (the family MOVED whole, not duplicated — the old post-veto copies retired)')
need("if(gd==='dk')return '1';" in probe and "return '0';}" in probe,
     'the grounds-aware veto is unchanged below the family (dark grounds -> native-dark; light/transparent keep the veto)')
need("var gd='tr';" in probe and "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');" in probe,
     'the grounds verdict (bodyBg — html-first, the CSS canvas law) is unchanged')
need('t>=0.55&&(bodyBg!==null&&bodyBg<=0.35)' in probe,
     'the text-test ground read (bodyBg) is unchanged')
# the door stays the settle shape, byte-untouched this round
cached_i = BA_TEXT.find('if (cached != null) {')
door_seg = BA_TEXT[cached_i:cached_i + 16000] if cached_i > 0 else ''
# v1.4.37-beta67 re-point (2026-12-23): the stable-cached hosts ride the
# DEDUP (the verdict applies directly + ONE ~500 ms confirm; the settle
# survives in the capability/pin legs)
need('dark dedup "' in door_seg and '}, 500);' in door_seg,
     'the commit door keeps the ~500 ms confirm shape (the dedup applies directly — the door beta67 law)')
need('dw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {' in door_seg,
     'the confirm re-probe still rides darkIsNowJs (the fix rides the verdict function BOTH doors share)')
# v1.4.37-beta59 re-point (2026-12-21): the count grew 2->4 (the light branch's settle adds the second force leg — the Diag + logDarkVp pair per leg; the LAW unchanged)
# v1.4.37-beta60 re-point (2026-12-21): the count grew 4->6 (the force-pin's own settle adds the '(pinned)' Diag + its logDarkVp pair)
# v1.4.37-beta67 re-point (2026-12-23): the count shrank 6->4 (the stable-host settle retired with the dedup)
need(BA_TEXT.count('"dark settle-force "') == 4,
     'the settle-force leg count (the capability + pin legs keep theirs; the stable hosts ride the dedup-force)')
# the preseed keeps its own trimmed ladder (byte-untouched)
pre = seg(MH_TEXT, "public static String darkPreseedJs(String fixCss)", 4000)
need(pre.find("colorScheme||''") > 0 and pre.find("var ats=") > pre.find("colorScheme||''"),
     'the preseed keeps its own trimmed family (its doc-start ladder is byte-untouched — the theme has not landed at doc-start)')
# the SPA re-decide embeds darkIsNowJs by reference -> inherits the fix
need('"return " + darkIsNowJs() + ";"' in MH_TEXT,
     'darkSpaProbeJs embeds darkIsNowJs by reference (the SPA re-decide inherits the applied-theme consult for free)')

# ---- Part C: the standing syntax gate on the edited verdict function ----
print('C. THE SYNTAX GATE (check_dark_js — the beta48 brace-corpse law)')
CHK = os.path.join(TREE, 'scripts/check_dark_js.py')
if os.path.abspath(TREE) == os.path.abspath(ROOT):
    r = subprocess.run(['python3', CHK], capture_output=True, text=True,
                       cwd=ROOT)
    out = (r.stdout or '') + (r.stderr or '')
    print('\n'.join('   ' + ln for ln in out.strip().split('\n')[:14]))
    need(r.returncode == 0 and 'darkIsNowJs' in out
         and ('SYNTAX ERROR' not in out),
         'check_dark_js node-checks darkIsNowJs green after the family move (a broken probe never ships twice)')
else:
    print('   (skipped on the out-of-tree run — the syntax gate rides the fixed tree)')

print()
if fails:
    print('FAILURES (%d):' % len(fails))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('dark_verdict_probe_beta58: ALL GREEN (%s)' % TREE)
