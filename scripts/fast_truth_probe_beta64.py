#!/usr/bin/env python3
# fast_truth_probe_beta64.py — THE FAST-TRUTH ROUND's PROBE (the brief's
# PROOF spec; pure Python + the REAL frozen fixtures + a Node DOM sim of
# the verdict law — the round's claims are arithmetic, source pins, and
# the verdict's own behavior over chatgpt-shaped shells). RED on the
# pristine beta63 tree (tag v1.4.37-beta63) / GREEN on the beta64 tree.
# Legs:
#   1  THE LEAK ARITHMETIC + THE GATE — the frozen fixtures' own network
#      counts: fast4 ~12K, fast4+adguardbase+hageziult ~318K — the
#      owner's 313047 sits in that band (the catalog opt-ins ARE the
#      ~305K-rule leak the ready line read). The live-code pins: the
#      loadInner gate (!lightStage && presetHeavyWave — no catalog/custom
#      leg parses under fast), the honest weight line (cat=/cd= + the
#      total sums EVERY source), presetWeightText's beside-sources, the
#      updateAll catalog fast gate, the catalog row's ride naming.
#      RED on beta63: the catalog loop rides every tier + the weight
#      line iterates WEIGHT_SOURCES only (the blind spot).
#   2  THE VERDICT LAW (Node DOM sim) — darkIsNowJs + darkCapableJs over
#      the chatgpt-shaped shells: the light pre-theme shell (capability
#      colorScheme 'dark light' + the renderer dark) reads LIGHT and
#      CAPABLE (the settle arms — no walk ever runs); the applied-dark
#      shell reads '1' (the strip); the cricinfo shell (light-only
#      colorScheme) reads INCAPABLE (no settle — the instant force,
#      today's law). + the Java wiring pins (darkCapableJs at the
#      no-cache light path + darkLightSettleArm + the family-before-veto
#      order in darkIsNowJs unchanged).
#   3  THE STREAMING THROTTLE — the walk's late-nodes MO buffers + ONE
#      trailing ~500ms pass (the cap-400 buffer, the timer law, the 12s
#      flush — the trailing pass ALWAYS lands) + the moc/mop census +
#      the mo-coalesce diag; the TC arm's ~400ms trailing gate (the
#      scroll/resize rAF door kept); the scriptlet domPass ~500ms
#      trailing debounce. RED on beta63: every observer fires
#      per-mutation.
#   4  THE TUNNEL FAST-PATH — install() gates on the tier (fast clears
#      the override), syncPreset rides the picker + the on-warm sweep,
#      the interceptor's fastpath leg + the diag line. RED on beta63:
#      install() is unconditional.
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT

FE = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'), encoding='utf8').read()
MH = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/media/MediaHook.java'), encoding='utf8').read()
BA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'), encoding='utf8').read()
FLA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java'), encoding='utf8').read()
TB = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/util/TunnelBlock.java'), encoding='utf8').read()
GRADLE = open(os.path.join(TREE, 'app/build.gradle'), encoding='utf8').read()

is64 = 'presetHeavyWave(sPreset)) {' in FE and 'darkCapableJs' in MH

fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

# ---------------- helpers: extract a JS payload from MediaHook ----------------
def extract_method(text, name):
    m = re.search(r"public static String " + name + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    js = "".join(parts)
    return js.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

def node_verdict(js, opts):
    """run one JS payload over the mock DOM; returns the raw result string."""
# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): THE PRESET UNIFICATION — one enum
# off / low / strong / ultra (the owner's (c)). LOW is the old fast tier (same set +
# gates); ULTRA is the FULL list set (the old uBlock level merged in) under the
# beta87 128 KB sheet cap. Every 'fast' needle below reads 'low'; every 'ublock'
# needle reads 'ultra'; the deep page shows the pill's same four rows. The laws
# the pins guard are unchanged — only the ids and the merged tier's row moved.
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(js)
        path = f.name
    env = r'''
// the mock DOM (chatgpt-shaped shells; the verdict law needs exactly:
// documentElement/body computed styles, the colorScheme token, the html
// attrs/class, matchMedia, the meta, elementFromPoint (null -> neutral))
var window = {
  innerWidth: 400, innerHeight: 800,
};
var HTML_ATTRS = SHELL.attrs || {};
var html = {
  className: SHELL.htmlClass || '',
  getAttribute: function(k){ return k in HTML_ATTRS ? HTML_ATTRS[k] : null; },
  hasAttribute: function(k){ return k in HTML_ATTRS; },
};
var body = {};
var rootComputed = {
  backgroundColor: SHELL.htmlBg || 'rgba(0,0,0,0)',
  colorScheme: SHELL.colorScheme || 'normal',
  color: SHELL.bodyColor || 'rgba(0,0,0,0)',
};
var bodyComputed = {
  backgroundColor: SHELL.bodyBg || 'rgba(0,0,0,0)',
  color: SHELL.bodyColor || 'rgba(0,0,0,0)',
};
function getComputedStyle(el){ return el === html ? rootComputed : bodyComputed; }
window.getComputedStyle = getComputedStyle;
window.matchMedia = function(q){
  return { matches: !!SHELL.rendererDark && q.indexOf('dark') >= 0 };
};
var meta = SHELL.meta ? { getAttribute: function(){ return SHELL.meta; } } : null;
var document = {
  documentElement: html, body: body,
  querySelector: function(sel){
    if (sel.indexOf('color-scheme') >= 0) return SHELL.metaColorScheme ? { getAttribute: function(){ return SHELL.metaColorScheme; } } : null;
    return null;
  },
  elementFromPoint: function(){ return null; },
};
var result = eval(PAYLOAD);
process.stdout.write(String(result));
'''
    runner = ("var SHELL = %s;\nvar PAYLOAD = %s;\n" % (
        json.dumps(opts), json.dumps(js))) + env
    try:
        r = subprocess.run(['node', '-e', runner], capture_output=True,
                           text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else 'ERR:' + r.stderr.strip()[:200]
    except Exception as e:
        return 'ERR:' + str(e)[:200]
    finally:
        os.unlink(path)

# ============ leg 1: the leak arithmetic + the fast-truth gate ============
D = os.path.join(TREE, 'app/src/test/resources/filters')
D2 = os.path.join(TREE, 'app/src/main/assets/filters')

def count_network_rules(path):
    n = 0
    with open(path, encoding='utf8', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line or line[0] in ('!', '['):
                continue
            if '#@#' in line: continue
            if '##+js(' in line: continue
            if '##' in line: continue
            n += 1
    return n

lists = {
    'antiafk': os.path.join(D, 'antiafk.txt'),
    'peterlowe': os.path.join(D2, 'peterlowe.txt'),
    'agmobile': os.path.join(D, 'agmobile.txt'),
    'agurltrack': os.path.join(D, 'agurltrack.txt'),
    'adguardbase': os.path.join(D, 'adguardbase.txt'),
    'hageziult': os.path.join(D, 'hageziult.txt'),
}
if all(os.path.exists(p) for p in lists.values()):
    fast4 = sum(count_network_rules(lists[k]) for k in
                ('antiafk', 'peterlowe', 'agmobile', 'agurltrack'))
    withcat = fast4 + count_network_rules(lists['adguardbase']) + count_network_rules(lists['hageziult'])
    need(9000 <= fast4 <= 14000,
         '1 GREEN: the four Fast lists parse %d network rules (~12K — the tier the picker names)' % fast4)
    need(280000 <= withcat <= 360000,
         '1 GREEN: fast4 + adguardbase + hageziult = %d — the owner\'s 313047 sits in that band '
         '(the live downloads differ a few K: THE CATALOG OPT-INS ARE THE LEAK)' % withcat)
    need(withcat - fast4 > 290000,
         '1 GREEN: the catalog pair alone carries %d rules past the Fast load (the 4.2 s parse / the PSS)' % (withcat - fast4))

if is64:
    need('if (!lightStage && presetHeavyWave(sPreset)) {' in FE,
         '1 GREEN: the fast-truth gate — the catalog + custom lists parse only in NON-fast tiers')
    need('THE FAST-TRUTH GATE (the 305K-rule catalog' in FE,
         '1 GREEN: the gate\'s own law is dated in the source (the leak named)')
    need('w.append(" cat=")' in FE and 'w.append(" cd=")' in FE,
         '1 GREEN: the weight line prints cat=/cd= (the catalog + custom legs named)')
    need('totR += catR + cdR;' in FE,
         '1 GREEN: the weight total sums EVERY parsed source (the blind spot dies)')
    need('THE BESIDE SOURCES' in FE and 'if (!"low".equals(preset))' in FE,
         '1 GREEN: presetWeightText carries the beside sources per tier (the picker names the real weight)')
    # v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
    # custom row's ride word names the Low tier's boundary now; the LAW (the
    # rows NAME the ride state under fast, never a silent cut) is unchanged.
    need('rides above the Low tier' in FLA,
         '1 GREEN: the catalog + custom rows NAME the ride state under fast (never silent)')
    need('keys.remove(cat[0]);' in FLA,
         '1 GREEN: update-all skips catalog refreshes under fast (no multi-MB downloads the tier never parses)')
else:
    need('if (!lightStage) {' in FE and 'presetHeavyWave(sPreset)) {' not in FE,
         '1 RED (beta63): the catalog + custom lists ride EVERY tier (the leak itself)')
    need('cat=' not in FE.split('weightLine()')[1][:2600],
         '1 RED (beta63): the weight line iterates the built-in keys only — the catalog parses '
         'invisibly (the rules=313047 vs total=8178 contradiction class)')

# ============ leg 2: the verdict law (the ChatGPT native-dark strip) ============
if is64:
    need('public static String darkCapableJs()' in MH,
         '2 GREEN: the capability consult exists (the settle\'s own gate)')
    need('darkCapableJs(), cap ->' in BA and 'reason=capable-settle' in BA,
         '2 GREEN: the no-cache light path consults the capability + names the settle')
    need('darkLightSettleArm(view, host,' in BA and 'private void darkLightSettleArm' in BA,
         '2 GREEN: the settle arm (the cached-light branch\'s own machinery, extracted verbatim)')
    isn = extract_method(MH, 'darkIsNowJs') or ''
    need(isn and isn.find('colorScheme') != -1 and isn.find('colorScheme') < isn.find('if(lw>=4&&lw>dw)'),
         '2 GREEN: darkIsNowJs keeps the applied-theme family BEFORE the light-veto (a painted-dark chatgpt strips today)')
    cap = extract_method(MH, 'darkCapableJs')
    if isn and cap:
        # the shells: chatgpt-light (pre-theme, capability + dark renderer),
        # chatgpt-dark (theme applied), cricinfo (light-only capability),
        # renderer-light (no settle — the scheme never darkens it)
        r1 = node_verdict(cap, dict(rendererDark=True, colorScheme='dark light',
                                    bodyBg='rgb(255,255,255)'))
        need(r1 == '1', '2 GREEN: darkCapableJs reads 1 over the chatgpt light shell '
                        '(capability + dark renderer — the settle arms; got %r)' % r1)
        r2 = node_verdict(isn, dict(rendererDark=True, colorScheme='dark',
                                     bodyBg='rgb(32,32,32)', htmlClass='dark',
                                     attrs={'data-color-mode': 'dark'}))
        need(r2 == '1', '2 GREEN: darkIsNowJs reads 1 over the chatgpt dark shell '
                        '(the applied-theme family — the strip path; got %r)' % r2)
        r3 = node_verdict(cap, dict(rendererDark=True, colorScheme='light',
                                    bodyBg='rgb(255,255,255)'))
        need(r3 == '0', '2 GREEN: darkCapableJs reads 0 over the cricinfo shell '
                        '(light-only colorScheme — no settle, the instant force; got %r)' % r3)
        r4 = node_verdict(cap, dict(rendererDark=False, colorScheme='dark light',
                                    bodyBg='rgb(255,255,255)'))
        need(r4 == '0', '2 GREEN: darkCapableJs reads 0 when the renderer is LIGHT '
                        '(a capability page never self-darkens — no settle hold; got %r)' % r4)
else:
    need('darkCapableJs' not in MH,
         '2 RED (beta63): no capability consult — the light commit read forces instantly '
         '(the chatgpt walk rides every first document)')

# ============ leg 3: the streaming throttle ============
if is64:
    need('var pend=[];' in MH and 'pend.push(nd);}}' in MH,
         '3 GREEN: the walk\'s late-nodes observer BUFFERS added nodes (never walks per-mutation)')
    need('cnt.moc++' in MH and 'cnt.mop++' in MH and 'moc:0,mop:0' in MH,
         '3 GREEN: the moc/mop census keys (the batches seen / the passes run)')
    need('},500);});' in MH and 'if(window.__boltDKtm)return;' in MH,
         '3 GREEN: ONE trailing pass per ~500 ms window (the timer re-arms on every batch)')
    need('try{if(pend.length&&window.__boltDKrun){' in MH,
         '3 GREEN: the 12 s flush — the window\'s close walks the still-pending buffer '
         '(the trailing pass ALWAYS lands)')
    need('THE STREAMING THROTTLE (the ChatGPT' in MH,
         '3 GREEN: the throttle\'s own law is dated in the source')
    need('var rqT=function(){if(window.__boltTCt)return;' in MH
         and 'function(muts){rqT();}' in MH,
         '3 GREEN: the TC arm\'s body-MO rides the ~400 ms trailing gate (one sync per window)')
    need("window.addEventListener('scroll',sl,true);" in MH
         and 'window.__boltTCr=requestAnimationFrame(' in MH,
         '3 GREEN: the scroll/resize doors keep the rAF glue (the clone follows motion instantly)')
    need('var tm=null;' in FE and '},500);' in FE
         and 'THE STREAMING THROTTLE (the scriptlet family' in FE,
         '3 GREEN: the scriptlet domPass observer takes the same ~500 ms trailing debounce')
    need('dark mo-coalesce ' in BA,
         '3 GREEN: the mo-coalesce diag line rides the census reader (n=/passes=)')
else:
    need('var pend=[];' not in MH,
         '3 RED (beta63): the late observer walks every added subtree in the callback (the per-token tax)')
    need('rqT' not in MH,
         '3 RED (beta63): the TC arm MO fires a rAF sync on every mutation frame')

# ============ leg 4: the tunnel fast-path ============
if is64:
    need('presetFast(c)' in TB and 'if (presetFast(c)) {' in TB,
         '4 GREEN: install() gates on the tier (fast clears the override — no loopback hop)')
    need('public static void syncPreset(Context c)' in TB,
         '4 GREEN: the preset-sync entry (fast clears / every other tier installs)')
    need('TunnelBlock.syncPreset' in FLA and 'TunnelBlock.syncPreset' in BA,
         '4 GREEN: the sync rides the picker tap + the on-warm sweep (every load completion)')
    need('tunnel fastpath=1' in BA and 'tunnelFastLogged' in BA,
         '4 GREEN: the interceptor\'s direct-block leg names itself (the fastpath diag)')
else:
    need('presetFast' not in TB,
         '4 RED (beta63): install() is unconditional — every tier pays the loopback hop')

# ============ the version pins ============
if is64:
    need('versionCode 266' in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
         '5 GREEN: the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65)')
else:
    need('versionCode 210' in GRADLE and 'versionName "1.4.37-beta63"' in GRADLE,
         '5 RED (beta63): the beta63 pins (the RED tree\'s own)')

print()
if fails:
    print('fast_truth_probe_beta64 (%s): %d FAILURE(S)' % ('GREEN legs' if is64 else 'RED legs', len(fails)))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('fast_truth_probe_beta64 (%s): ALL GREEN' % ('beta64' if is64 else 'RED confirmed on beta63'))
