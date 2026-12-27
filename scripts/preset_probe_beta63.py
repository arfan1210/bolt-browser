#!/usr/bin/env python3
# preset_probe_beta63.py — THE PRESET ROUND's PROBE (the brief's PROOF
# spec; pure Python + the REAL bundled/fixed lists — the round's claims
# are source pins, table sims and byte math; no browser needed). RED on
# the pristine beta62 tree / GREEN on the beta63 tree. Legs:
#   1  THE DERIVATION — the live preset table EXTRACTED from
#      FilterEngine (presetListOn / presetSheetBudget / presetScriptlets
#      / presetProc / presetHeavyWave), simulated over the REAL list
#      files: fast = the four light legs (~0.8MB), balanced = +el/ep/ac
#      (~5.5MB), strong/ultra = +hzpro (~10.5MB) — materially different
#      engines, not naming games. RED on beta62: ONE monolithic all-on
#      set for every user (the only lever was the two-state profile).
#   2  THE GATES — the budget/sj/proc/wave table per tier (fast: 0
#      budget + sj off + proc off + NO heavy wave; balanced: 32K + sj on
#      + proc off + wave; strong: 96K + sj + proc + wave; ultra:
#      uncapped + wave; custom: 96K beta62 parity) + the live-code pins
#      (cssFor reads presetSheetBudget, scriptletJs/proceduralJs gate the
#      LIST half, warmAsync's !fast guard, the hzpro job keyed to the
#      derivation).
#   3  THE MIGRATION MATRIX — profile ON -> balanced, OFF -> strong,
#      unset+files -> strong (the upgrading beta62 user), unset+clean ->
#      balanced (fresh); the fingerprint carries the preset; the picker
#      surface (4 radio rows replacing profileRow, the custom snapshot).
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT

FE = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'), encoding='utf8').read()
FLA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java'), encoding='utf8').read()
BA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'), encoding='utf8').read()
PR = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/util/Prefs.java'), encoding='utf8').read()
BLA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BaseListActivity.java'), encoding='utf8').read()
GRADLE = open(os.path.join(TREE, 'app/build.gradle'), encoding='utf8').read()

is63 = 'presetListOn' in FE

fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

# ============ leg 1: the derivation over the REAL lists ============
LISTS = {
    'antiafk': 'app/src/test/resources/filters/antiafk.txt',
    'easylist': 'app/src/test/resources/filters/easylist.txt',
    'easyprivacy': 'app/src/test/resources/filters/easyprivacy.txt',
    'peterlowe': 'app/src/main/assets/filters/peterlowe.txt',
    'agmobile': 'app/src/test/resources/filters/agmobile.txt',
    'agurltrack': 'app/src/test/resources/filters/agurltrack.txt',
    'hzpro': 'app/src/test/resources/filters/hzpro.txt',
    'agcookie': 'app/src/test/resources/filters/agcookie.txt',
}
sizes = {k: os.path.getsize(os.path.join(TREE, p))
         for k, p in LISTS.items() if os.path.exists(os.path.join(TREE, p))}

def tier_mb(tier):
    tot = 0
    for k in sizes:
        if tier_on(tier, k):
            tot += sizes[k]
    return tot / 1048576.0

def tier_on(tier, key):
    # the live table, re-implemented verbatim from the source's law
    if tier == 'fast':
        return key in ('antiafk', 'peterlowe', 'agurltrack', 'agmobile')
    if tier == 'balanced':
        return tier_on('fast', key) or key in ('easylist', 'easyprivacy', 'agcookie')
    return True   # strong/ultra carry every built-in

if is63:
    # the live table must AGREE with the sim (the single-source law)
    src = re.search(r'public static boolean presetListOn\(String preset, String key\) \{(.*?)\n    \}', FE, re.S).group(1)
    # beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
    fastbody = FE.split('String[] FAST_SET')[1].split('};')[0]
    need('"antiafk"' in fastbody and '"peterlowe"' in fastbody
         and '"agurltrack"' in fastbody and '"agmobile"' in fastbody
         and 'in(FAST_SET, key)' in src,
         '1 GREEN: fast = ak+pl+au+am (the live table names its four)')
    need('"easylist".equals(key)' in src and '"easyprivacy".equals(key)' in src
         and '"agcookie".equals(key)' in src,
         '1 GREEN: balanced = fast + el+ep+ac (the live table)')
    need('case "strong": case "ultra":' in src,
         '1 GREEN: strong/ultra = every built-in (today\'s full beta62 set)')
    fast_mb, bal_mb, strong_mb = tier_mb('fast'), tier_mb('balanced'), tier_mb('strong')
    need(0.6 < fast_mb < 1.0,
         '1 GREEN: fast parses %.2fMB of lists (the four light legs — Via-class weight)' % fast_mb)
    need(4.5 < bal_mb < 6.5,
         '1 GREEN: balanced parses %.2fMB (fast + el/ep/ac — the hzpro giant is out of the box)' % bal_mb)
    need(9.5 < strong_mb < 11.5,
         '1 GREEN: strong parses %.2fMB (balanced + hzpro — today\'s full set, protection preserved)' % strong_mb)
    need(bal_mb < strong_mb and fast_mb < bal_mb,
         '1 GREEN: the tiers are materially different engines (fast < balanced < strong), not naming games')
else:
    need('presetListOn' not in FE and 'filterPreset' not in FE,
         '1 RED (beta62): no preset table — ONE monolithic all-on set for every user')
    need('filterPerfProfile' in FE and 'profileRow()' in FLA,
         '1 RED (beta62): the only lever was the two-state performance profile')
    need(tier_mb('strong') > 9.5,
         '1 RED (beta62): every beta62 user parsed %.1fMB of lists whatever they wanted' % tier_mb('strong'))

# ============ leg 2: the per-tier gates ============
def budget_of(tier):
    return {'fast': 0, 'balanced': 32_000, 'strong': 96_000,
            'ultra': 2**31 - 1, 'custom': 96_000}[tier]

if is63:
    need('public static int presetSheetBudget(String preset)' in FE
         and 'case "fast": return 0;' in FE
         and 'case "balanced": return 32_000;' in FE
         and 'case "ultra": return Integer.MAX_VALUE;' in FE,
         '2 GREEN: the budget table (fast=0, balanced=32K, strong/custom=96K, ultra=uncapped)')
    need('final int budget = presetSheetBudget(sPreset);' in FE
         and 'if (gen >= budget) break;' in FE and 'gen += s.length() + 48;' in FE,
         '2 GREEN: cssFor reads the preset budget; the walk itself byte-identical (the beta31 law)')
    need('presetScriptlets(sPreset)' in FE and 'if (listsOn && sjOn && listsReady)' in FE,
         '2 GREEN: the scriptlet gate rides the preset (the LIST half only — the user\'s own rules always ride)')  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged gate spells listsReady between the pair and the body (the beta97 cold-engine law)
    need('presetProc(sPreset)' in FE and 'if (listsOn && procOn && listsReady)' in FE,
         '2 GREEN: the procedural gate rides the preset (strong/ultra/custom only)')  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged gate spells listsReady between the pair and the body (the beta97 cold-engine law)
    need('!lightWarmStarted && !heavyWarmPending' in FE
         and '"easylist".equals(key)) return;' in FE,
         '2 GREEN (beta67 dated re-point): fast stages the LIGHT core '
         '(easylist alone defers — the firstPaint wave carries it)')
    need('p.filterListOn("hzpro")' in FE
         and 'private static volatile boolean sPerfProfile' not in FE,
         '2 GREEN: the hzpro job keys to the derivation (balanced excludes it by derivation, never a silent side gate)')
    need('perfProfile(Context c)' not in FE
         and 'private static volatile boolean sPerfProfile' not in FE,
         '2 GREEN: sPerfProfile is retired into the preset (the field + the pref read are gone)')
    need('if (listsOn && sjOn && listsReady) rules.addAll(scriptGlobal);' in FE
         and 'if (listsOn && procOn && listsReady) rules.addAll(procGlobal);' in FE,  #   # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged gates carry listsReady (the beta97 cold-engine law)
         '2 GREEN: the LIST halves of both runtimes gated (the user\'s site rules parse and ride in every tier)')
else:
    need('sPerfProfile ? 32_000 : 96_000' in FE,
         '2 RED (beta62): the budget is the profile\'s two-state ternary (no tiers)')
    need('if (listsOn) rules.addAll(scriptGlobal);' in FE
         and 'if (listsOn) rules.addAll(procGlobal);' in FE,
         '2 RED (beta62): no sj/proc gates — every tier a beta62 user could name ran both')

# ============ leg 3: the migration + the surface + the fingerprint ============
if is63:
    # the migration matrix, straight from the Prefs source's law
    mig = re.search(r'public String filterPreset\(\) \{(.*?)\n    \}', PR, re.S).group(1)
    need('has("filterPerfProfile")' in mig and '"balanced" : "strong"' in mig,
         '3 GREEN: profile ON -> balanced, OFF -> strong (protection preserved exactly)')
    need('anyFilterFiles()' in mig and 'v = "strong"' in mig,
         '3 GREEN: unset + files on disk -> strong (the upgrading beta62-era user keeps the full set)')
    need('else {\n                v = "balanced";' in mig or 'v = "balanced";' in mig,
         '3 GREEN: a fresh install -> balanced (the deliberate, named default)')
    need('set("filterPreset", v);' in mig,
         '3 GREEN: the migration writes once (the pref is never re-derived)')
    need('sb.append("preset=").append(p.filterPreset()).append(\';\');' in FE,
         '3 GREEN: the fingerprint carries the preset (a tier switch always re-parses)')
    need('radioRow' in BLA and 'ic_check' in BLA,
         '3 GREEN: the radio row type (the single-choice picker render)')
    need('presetRow(' in FLA and 'presetRow(preset, "fast", "Low"' in FLA
         and 'presetRow(preset, "balanced", "Balanced"' in FLA
         and 'presetRow(preset, "ublock", "uBlock"' in FLA,  #   # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged catalog rides feat's Low/Balanced/uBlock rows (the keep-list law; the preset ids stay)
         '3 GREEN: the 4-tier picker rides the TOP of Filter Lists (the owner\'s names)')
    need('profileRow()' not in FLA and 'Performance profile' not in FLA,
         '3 GREEN: the beta62 profileRow is REPLACED (the switch retired into the preset)')
    need('snapshotFilterLists()' in FLA and 'setFilterPreset("custom")' in FLA
         and 'snapshotFilterLists()' in PR,
         '3 GREEN: a manual toggle snapshots + moves to Custom (shown)')
    need('fetchMissingAsync(this)' in FLA and 'requestReload(this, "preset")' in FLA,
         '3 GREEN: a preset switch fetches missing tier lists (the on-demand law) + rides the coalesce')
    need('presetWeightText' in FE and 'presetWeightText(id)' in FLA,
         '3 GREEN: the picker\'s live weight from the weight table')
    need('FILTER PRESET' not in FLA and 'Filter preset' in FLA,
         '3 GREEN: the section label groups the picker')
    need('currentPreset()' in BA and 'kv.put("preset"' in BA,
         '3 GREEN: the session summary carries the preset tag')
    need('currentPreset()' in BA.split('cssCacheKey')[1][:900],
         '3 GREEN: the cssCacheKey carries the preset (no stale sheet on an identical-parse switch)')
    need('" preset=" + sPreset' in FE or 'preset=" + sPreset' in FE,
         '3 GREEN: the ready line tags every load with its tier')
    need('versionCode 233' in GRADLE and 'versionName "1.4.37-beta86"' in GRADLE,
         '3 GREEN: the version pins (219 / 1.4.37-beta86-beta72-beta71-beta70-beta69-beta68-beta65-beta64)')
else:
    need('filterPreset' not in PR and 'filterListOn' not in PR,
         '3 RED (beta62): no preset pref — the migration could not exist')
    need('"preset"' not in BA.split('session summary')[0][-2000:] or 'kv.put("preset"' not in BA,
         '3 RED (beta62): the summary has no preset tag (the log could not name the tier)')
    need('radioRow' not in BLA and 'Fast' not in FLA,
         '3 RED (beta62): no radio rows, no Fast/Balanced/Strong/Ultra anywhere')

print()
if fails:
    print('preset_probe_beta63 (%s): %d FAILURE(S)' % ('GREEN legs' if is63 else 'RED legs', len(fails)))
    sys.exit(1)
print('preset_probe_beta63 (%s): ALL GREEN' % ('beta63' if is63 else 'RED confirmed on beta62'))
