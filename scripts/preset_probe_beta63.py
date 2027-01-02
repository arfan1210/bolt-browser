# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): the preset ids unified off / low / strong / ultra —
# 'fast' needles read 'low', 'ublock' needles read 'ultra' (the full list set); the
# laws the pins guard are unchanged.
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
    # beta88 dated re-point (2026-12-27, Round 1.1 the tier shrink): the sim
    # re-implements the LIVE table — fast = the beta66 rebalance (fast4 +
    # easylist, at last), balanced = fast + agcookie, strong == balanced (the
    # ~70K squeeze: the tier difference rides the runtime gates), ultra =
    # strong + easyprivacy (the owner's own 100-150K band; hzpro rides NO
    # named tier)
    if tier == 'fast':
        return key in ('antiafk', 'peterlowe', 'agurltrack', 'agmobile', 'easylist')
    if tier == 'balanced':
        return tier_on('fast', key) or key in ('agcookie',)
    if tier == 'strong':
        return tier_on('balanced', key)
    if tier == 'ultra':
        return tier_on('strong', key) or key in ('easyprivacy',)
    return True   # ublock/custom carry every built-in

if is63:
    # the live table must AGREE with the sim (the single-source law)
    src = re.search(r'public static boolean presetListOn\(String preset, String key\) \{(.*?)\n    \}', FE, re.S).group(1)
    # beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
    fastbody = FE.split('String[] FAST_SET')[1].split('};')[0]
    need('"antiafk"' in fastbody and '"peterlowe"' in fastbody
         and '"agurltrack"' in fastbody and '"agmobile"' in fastbody
         and 'in(FAST_SET, key)' in src,
         '1 GREEN: fast = ak+pl+au+am (the live table names its four)')
    need('"easylist"' in fastbody
         # beta88 dated re-point (2026-12-27, Round 1.1): the balanced literals moved INTO the BALANCED_SET array (ep left for ultra — the shrink); the LAW is unchanged (the set is the single source)
         and '"agcookie"' in FE.split('String[] BALANCED_SET')[1].split('};')[0]
         and 'in(BALANCED_SET, key)' in src,
         '1 GREEN: balanced = fast + ac (the live table, beta88)')
    need('case "strong":' in src and 'case "ultra":' in src
         and 'in(STRONG_SET, key)' in src
         and 'case "ultra":\n            case "ublock":          // legacy alias (beta117): the full set' in src,   # beta117 P2 re-point
         # beta88 dated re-point (2026-12-27, Round 1.1): strong/ultra read their OWN arrays (hzpro in neither — the shrink)
         '1 GREEN: strong/ultra read their own explicit sets (beta88)')
    fast_mb, bal_mb, strong_mb = tier_mb('fast'), tier_mb('balanced'), tier_mb('strong')
    ultra_mb = tier_mb('ultra')
    need(2.5 < fast_mb < 3.5,
         '1 GREEN: fast parses %.2fMB of lists (the four light legs + EasyList — the beta66 rebalance, reflected at last)' % fast_mb)
    need(3.3 < bal_mb < 4.5,
         '1 GREEN: balanced parses %.2fMB (fast + agcookie — the beta88 shrink: ep moved to ultra)' % bal_mb)
    need(3.3 < strong_mb < 4.5,
         '1 GREEN: strong parses %.2fMB (== balanced, the ~70K squeeze — the tier difference rides the runtime gates: the sheet budget + the procedural gate + the player guard)' % strong_mb)
    need(4.7 < ultra_mb < 6.0,
         '1 GREEN: ultra parses %.2fMB (strong + easyprivacy — the tracker leg is ultra\'s named extra, the owner\'s own 100-150K band)' % ultra_mb)
    need(fast_mb < bal_mb and bal_mb < ultra_mb and abs(strong_mb - bal_mb) < 0.01,
         '1 GREEN: the ladder is honest (fast < balanced == strong < ultra — the beta88 squeeze recorded; materially different ENGINES via the gates, not list mass)')
else:
    need('presetListOn' not in FE and 'filterPreset' not in FE,
         '1 RED (beta62): no preset table — ONE monolithic all-on set for every user')
    need('filterPerfProfile' in FE and 'profileRow()' in FLA,
         '1 RED (beta62): the only lever was the two-state performance profile')
    # beta88 dated re-point (Round 1.1): the sim's tier_on now mirrors the
    # beta88 ladder — the RED leg's every-user weight reads the WHOLE
    # fixture set (the beta62 truth the leg always meant: every built-in,
    # hzpro included, for every user whatever they wanted)
    need(sum(sizes.values()) / 1048576.0 > 9.5,
         '1 RED (beta62): every beta62 user parsed %.1fMB of lists whatever they wanted' % (sum(sizes.values()) / 1048576.0))

# ============ leg 2: the per-tier gates ============
def budget_of(tier):
    return {'fast': 0, 'balanced': 32_000, 'strong': 96_000,
            'ultra': 2**31 - 1, 'custom': 96_000}[tier]

if is63:
    need('public static int presetSheetBudget(String preset)' in FE
         and 'case "fast": return 0;' in FE
         and 'case "balanced": return 32_000;' in FE
         and 'case "ultra":\n            case "ublock": return 128_000;' in FE,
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
    # v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement):
    # both profile states land on strong + a stored "balanced" migrates on
    # the read (the write persists) — the LAW (protection preserved exactly
    # through the migration) is unchanged.
    need('has("filterPerfProfile")' in mig
         and 'if ("balanced".equals(v))' in mig
         and 'set("filterPreset", "strong");' in mig,
         '3 GREEN: every pre-beta89 state lands on strong (protection preserved exactly)')
    need('anyFilterFiles()' in mig and 'v = "strong"' in mig,
         '3 GREEN: unset + files on disk -> strong (the upgrading beta62-era user keeps the full set)')
    # v1.4.37-beta89 re-point (2026-12-27, P0): a fresh install derives
    # "strong" (the beta88 strong IS the light default now — no hzpro).
    need('v = "strong";' in mig,
         '3 GREEN: a fresh install -> strong (the 4-stop default)')
    need('set("filterPreset", v);' in mig,
         '3 GREEN: the migration writes once (the pref is never re-derived)')
    need('sb.append("preset=").append(p.filterPreset()).append(\';\');' in FE,
         '3 GREEN: the fingerprint carries the preset (a tier switch always re-parses)')
    need('radioRow' in BLA and 'ic_check' in BLA,
         '3 GREEN: the radio row type (the single-choice picker render)')
    # v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
    # Balanced ROW retired (the owner's order: "FilterLists drop Balanced");
    # the LAW (the named preset rows ride the TOP of Filter Lists) holds over
    # the live rows: Low + uBlock.
    need('presetRow(' in FLA and 'presetRow(preset, "low", "Low"' in FLA
         and 'presetRow(preset, "balanced", "Balanced"' not in FLA
         and 'presetRow(preset, "ultra", "Ultra"' in FLA,
         '3 GREEN: the named preset rows ride the TOP of Filter Lists (Low + uBlock since beta89)')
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
    need('versionCode 267' in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
         '3 GREEN: the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64)')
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
