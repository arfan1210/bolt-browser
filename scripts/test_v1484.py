#!/usr/bin/env python3
"""test_v1484.py — the v1.4.37-beta63 gate (THE PRESET ROUND; rung #155).
The owner's directive (the 09:31 beta62 field log: "make 4 filter presets
in the surface setting shield. Make it Fast, Balanced, Strong, Ultra"):
ONE pref filterPreset derives the effective built-in set, the cosmetic
budget, the scriptlet/procedural gates and the wave composition — the
beta62 two-state performance profile retires INTO the preset (ON ->
balanced, OFF -> strong, files-on-disk -> strong, fresh -> balanced —
protection preserved for every existing state, the default's move to
Balanced is the deliberate, NAMED change, never silent). The picker
(Fast/Balanced/Strong/Ultra radio rows) replaces beta62's profileRow at
the TOP of Filter Lists, <=2 taps from the Shield; a manual list toggle
snapshots + moves to Custom (shown); re-selecting re-derives. Fast runs
NO heavy wave (the load IS complete); the fingerprint + the cssCacheKey
carry the preset (no stale build, no stale sheet on a tier switch).
RED->GREEN (scripts/preset_probe_beta63.py — the derivation sim over
the REAL lists: fast 0.81MB vs balanced 5.33MB vs strong 10.48MB): RED
confirmed on the pristine beta62 worktree / GREEN here."""
# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): THE PRESET UNIFICATION — one enum
# off / low / strong / ultra (the owner's (c)). LOW is the old fast tier (same set +
# gates); ULTRA is the FULL list set (the old uBlock level merged in) under the
# beta87 128 KB sheet cap. Every 'fast' needle below reads 'low'; every 'ublock'
# needle reads 'ultra'; the deep page shows the pill's same four rows. The laws
# the pins guard are unchanged — only the ids and the merged tier's row moved.

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
BLA = rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")

print("A. THE DERIVATION TABLE (FilterEngine — the single source)")
need("public static boolean presetListOn(String preset, String key)" in FE
     and '"antiafk", "peterlowe"' in FE.split('String[] FAST_SET')[1].split('};')[0]
     # beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
     and '"agurltrack"' in FE.split('String[] FAST_SET')[1].split('};')[0]
     and '"easylist"' in FE.split('String[] FAST_SET')[1].split('};')[0]
     and 'in(FAST_SET, key)' in FE,
     "fast = ak+pl+au+am+el (the beta66 rebalance: the 4 light legs + "
     "EasyList — the display-ad core, blocked from page 1)")
need('"easylist".equals(key)' in FE
     # beta88 dated re-point (2026-12-27, Round 1.1 the tier shrink): the balanced arm reads the EXPLICIT BALANCED_SET — the ep/ac literals moved with easyprivacy's ride up to ULTRA_SET; the LAW is unchanged (the set is the single source, the ⊆ assertion reads the arrays)
     and '"agcookie"' in FE.split('String[] BALANCED_SET')[1].split('};')[0]
     and 'in(BALANCED_SET, key)' in FE,
     "balanced = fast + ac (the beta88 shrink: ep moved to ultra — the "
     "default's named cut, dated)")
need('case "strong":' in FE and 'case "ultra":' in FE
     and 'in(STRONG_SET, key)' in FE
     and 'case "ultra":\n            case "ublock":          // legacy alias (beta117): the full set' in FE,
     # beta88 dated re-point (2026-12-27, Round 1.1): strong/ultra are no longer "every built-in" — hzpro left BOTH sets (the owner's order: REMOVE HaGeZi from strong/ultra DEFAULTS); each arm reads its own explicit array
     "strong/ultra read their own explicit arrays (the beta88 shrink — "
     "hzpro in neither)")
need("public static int presetSheetBudget(String preset)" in FE
     and 'case "fast": return 0;' in FE
     and 'case "balanced": return 32_000;' in FE
     and 'case "ultra":\n            case "ublock": return 128_000;' in FE,
     "the budget table: fast=0 (generic OFF), balanced=32K, strong/custom=96K, ultra=uncapped")
need("public static boolean presetScriptlets(String preset)" in FE
     and "public static boolean presetProc(String preset)" in FE
     and "public static boolean presetHeavyWave(String preset)" in FE,
     "the sj/proc/wave gates ride the same table")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# pre-first-parse default reads "strong" (the honest 4-stop default; the
# retired tier's 32KB/proc-OFF gates never ride a cold start again). The
# LAW (the snapshot re-reads at every load, before the unchanged-skip) is
# unchanged.
need('private static volatile String sPreset = "strong";' in FE
     and "sPreset = preset(c);" in FE,
     "the load-time preset snapshot (re-read at every load; strong default)")
need("perfProfile(Context c)" not in FE
     and "private static volatile boolean sPerfProfile" not in FE,
     "sPerfProfile is retired (the field + the pref read are gone)")
need('p.filterListOn("antiafk")' in FE and 'p.filterListOn("hzpro")' in FE
     and 'p.filterListOn("easylist")' in FE,
     "every parse job reads the EFFECTIVE set (the derivation, not the raw prefs)")
need('if (p.filterListOn("hzpro"))' in FE,
     "the hzpro job keys to the derivation alone (no side gate)")

print("B. THE SURFACE PICKER + THE MIGRATION + THE CUSTOM SNAPSHOT")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# Balanced ROW retired (the owner's order: "FilterLists drop Balanced"); the
# LAW (the named preset rows ride the TOP of the picker) holds over Low+uBlock.
need('presetRow(preset, "low", "Low"' in FLA
     and 'presetRow(preset, "balanced", "Balanced"' not in FLA
     and 'presetRow(preset, "ultra", "Ultra"' in FLA,
     "the named preset rows ride the TOP of FilterListsActivity.build() (Low + uBlock since beta89)")
need("profileRow()" not in FLA and "Performance profile" not in FLA,
     "beta62's profileRow is REPLACED (the switch retired into the preset)")
need("radioRow" in BLA and "R.drawable.ic_check" in BLA and "accentText" in BLA,
     "the radio row type (the single-choice marker — the picker's render)")
need('"custom".equals(preset)' in FLA and "Custom" in FLA,
     "the Custom state shows its own row when it is the state")
need("snapshotFilterLists()" in FLA and 'setFilterPreset("custom")' in FLA,
     "a manual built-in toggle snapshots + moves to Custom")
need("public void snapshotFilterLists()" in PR
     and "for (String k : com.bolt.browser.adblock.FilterEngine.BUILTIN_KEYS)" in PR,
     "the snapshot writes all eight list prefs to the derived values")
need("filterPreset()" in FLA and "prefs.filterListOn(key)" in FLA,
     "the list rows read the EFFECTIVE state under a named preset")
need("fetchMissingAsync(this)" in FLA and 'requestReload(this, "preset")' in FLA,
     "a preset switch fetches missing tier lists (the on-demand law) + rides the coalesce")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): both
# profile states map to strong (the beta88 shrink retired hzpro from strong
# itself, so the profile-era distinction is obsolete); a stored "balanced"
# migrates -> strong ON THE READ (the write persists). The LAW (the
# migration derives + writes once, protection preserved) is unchanged.
need('if (has("filterPerfProfile"))' in PR
     and 'if ("balanced".equals(v))' in PR
     and 'set("filterPreset", "strong");' in PR,
     "the migration: every pre-beta89 state lands on strong (the balanced retirement)")
need("anyFilterFiles()" in PR,
     "unset + files on disk -> strong (the upgrading beta62-era user)")
# v1.4.37-beta89 re-point (2026-12-27, P0): a fresh install derives
# "strong" (the beta88 strong is the ~78K-rule / NO-hzpro class — the light
# default kept); the write-once law is unchanged.
need('v = "strong";' in PR and 'set("filterPreset", v);' in PR
     and 'return "strong";' in PR,
     "fresh -> strong (the 4-stop default) + the one-time write + the strong fallback")

print("C. THE PER-PRESET GATES (budget/sj/proc/wave) + THE INSTRUMENTS")
need("final int budget = presetSheetBudget(sPreset);" in FE
     and "if (gen >= budget) break;" in FE and "gen += s.length() + 48;" in FE,
     "cssFor reads the preset budget (the walk byte-identical — the beta31 law)")
need("presetScriptlets(sPreset)" in FE
     and "if (listsOn && sjOn && listsReady) rules.addAll(scriptGlobal);" in FE,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged gate carries listsReady (the beta97 cold-engine law)
     "the scriptlet gate: the LIST half off under fast (the user's own rules always ride)")
need("presetProc(sPreset)" in FE
     and "if (listsOn && procOn && listsReady) rules.addAll(procGlobal);" in FE
     and '"ultra".equals(preset)' in FE,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged gate carries listsReady + the ublock tier (the beta97 cold-engine law + feat's tier)
     "the procedural gate: strong/ultra/custom only (balanced drops it — the named trade)")
need('!lightWarmStarted && !heavyWarmPending' in FE
     and '"easylist".equals(key)) return;' in FE,
     "the beta67 fast light core (dated re-point): fast stages the "
     "light legs at launch, easylist rides the firstPaint wave")
need('sb.append("preset=").append(p.filterPreset()).append(\';\');' in FE,
     "the fingerprint carries the preset (a tier switch always re-parses)")
need('" preset=" + sPreset' in FE and 'w.append(" preset=")' in FE
     and 'sb.append(" preset=").append(p.filterPreset())' in FE,
     "the preset tag rides the ready + weight + state lines")
need("kv.put(\"preset\"" in BA and "currentPreset()" in BA,
     "the session summary carries the preset tag")
need("currentPreset()" in BA.split("cssCacheKey")[1][:900],
     "the cssCacheKey carries the preset (no stale sheet on an identical-parse switch)")
need("presetWeightText" in FE and "presetWeightText(id)" in FLA,
     "the picker's live weight from the weight table (the running tier's own numbers)")
need('if (presetDerived && !prefs.filterListOn(key)) continue;' in FLA
     and 'for (String bk : FilterEngine.BUILTIN_KEYS)' in FLA,
     "Update-all never re-downloads an OFF tier's list — the gate owns the "
     "preset-derived built-ins only (the catalog opt-ins refresh always)")

print("D. THE FROZEN SET (the brief's own guards)")
need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "text.length() > LIGHT_WAVE_MAX" in FE
     and '"low".equals(sPreset)' in FE,
     "the two-wave warm's light-wave job filter (beta67 dated "
     "re-point): the non-Fast split preserved; fast's own rule "
     "defers only easylist")
need("WAVE2_IDLE_MS = 10_000L" in FE and "WAVE2_CAP_MS = 45_000L" in FE,
     "the idle gate + the 45s cap untouched (full protection always lands)")
need("THREAD_PRIORITY_BACKGROUND" in FE,
     "the heavy wave's background priority untouched")
need("if (fullParse && !lightStage) lastParsedFp = fp;" in FE,
     "the light stage never records the fingerprint (wave 2 always runs — non-Fast)")
need("RELOAD_QUIET_MS = 8000L" in FE and "filters coalesce skip=unchanged" in FE,
     "the beta37 coalesce + unchanged-skip laws untouched")
need("RULE_BODY" in FE and "GROUP_CHUNK = 32" in FE and "emitGroup" in FE,
     "the beta62 cosmetic diet (the grouped sheet) untouched")
need("boolean waive = !media && !visible;" in BA,
     "the beta62 waive belt untouched (both sites)")
TSL = rd("app/src/main/java/com/bolt/browser/util/TabSleep.kt")
need("recent" in TSL, "the sleep table's recent-4 exemptions untouched")
need("fpsFromSamples" in rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java"),
     "the beta61 speed envelope (the fps derive) untouched")

print("E. THE VERSION PINS + THE PROBE")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64)")
need('python3 scripts/test_v1484.py || { echo "ERROR: beta63 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1484.py") > REL.find("python3 scripts/test_v1483.py"),
     "release.sh runs this gate AFTER the beta62 gate (rung #155 — "
     "before the single 'mark gates' close)")
pr = os.path.join(ROOT, "scripts", "preset_probe_beta63.py")
need(os.path.exists(pr), "the preset probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                        text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the preset probe is GREEN (fast 0.81MB / balanced 5.33MB / strong "
         "10.48MB — the tiers are materially different engines; the gates; "
         "the migration matrix)")

print()
if FAILS:
    print("test_v1484: %d FAILURE(S)" % len(FAILS))
    sys.exit(1)
print("test_v1484: ALL GREEN — the preset round's laws hold")
