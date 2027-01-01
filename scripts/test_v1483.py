#!/usr/bin/env python3
"""test_v1483.py — the v1.4.37-beta62 gate (THE WEIGHT ROUND; rung #154).
The REVISED brief's roots: (a) THE CRASH ROOT — BrowserActivity
applyRendererPolicies' waive gate `anyMedia && !media && !visible` never
waives ANYTHING in the no-media case (the owner's 22:00 log's entire
vector: anyMedia=false, 113 tabs), so every renderer sat at (IMPORTANT,
false) = platform MAX and trim-15 lmkd killed them as didCrash=true
prioAtExit=2 x4 -> the crash-loop escalation (a memory kill masqueraded
as a crash). THE FIX LAW: waive = !media && !visible (the belt: every
hidden non-media renderer waived-when-hidden ALWAYS; visible + media tabs
never; under REAL pressure lmkd reclaims gracefully, didCrash=false, the
v1.4.21 phoenix rebuild, no escalation); (b) THE SPEED ROOTS — the
~10.2s/~11MB monolithic filter parse contending the renderer + the
~107KB cosmetic docstart payload per document. THE FIX LAWS: the
two-wave warm (light wave immediate, giants idle-gated + background
priority, the 45 s cap), the per-list weight table + the owner's
performance-profile switch (default OFF — never a silent cut), the
cosmetic diet (the comma-grouped sheet at the SAME admitted selectors,
the lazy proc first pass, the composition line), the waive-vector diag
+ the pss/stage words + the weight-budget summary keys. RED->GREEN
(scripts/weight_probe_beta62.py — the decision table, the staging, the
byte budget): RED confirmed on the pristine beta61 worktree / GREEN
here (the no-media vector 0 -> 112 of 113; the sheet 103KB -> 23KB at
the same selectors)."""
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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
DS = rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")

print("A. THE WAIVE DECISION TABLE (BrowserActivity)")
need(BA.count("boolean waive = !media && !visible;") == 2,
     "the belt gate at BOTH compute sites (the signature walk + the apply walk)")
need("boolean waive = anyMedia && !media && !visible;" not in BA,
     "the anyMedia gate is GONE (the no-media never-waive corpse is dead)")
need("THE WAIVE BELT" in BA and "waive != sleep" in BA,
     "the doc law: the belt is a priority policy, never a sleep/kill")
need("didCrash=false -> the" in BA or "didCrash=false" in BA.split("onRenderProcessGone")[1][:4000],
     "the crash-guard comment keeps the didCrash=false reclaim law")
need("if (detail.didCrash()) {" in BA and "repair = true;" in BA,
     "the escalation ladder (cache wipe at 3, crash-notice >4) rides the TRUE-crash branch only")
need('" tabs=" + diagCounts[0] + " med=" + diagCounts[1]' in BA
     and '" vis=" + diagCounts[2] + " waive=" + diagCounts[3]' in BA,
     "the waive-vector diag: rendererPolicies <why> anyMedia tabs med vis waive")
need("lastPolicyCounts = diagCounts;" in BA,
     "the summary's awake reads the same counts (med+vis = never-waived)")

print("B. THE TWO-WAVE WARM (FilterEngine)")
need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "text.length() > LIGHT_WAVE_MAX" in FE
     and '"low".equals(sPreset)' in FE,
     "the light-wave job filter (beta67 dated re-point): the non-Fast "
     "LIGHT_WAVE_MAX split preserved; the fast branch defers ONLY "
     "easylist to the firstPaint wave")
need("addBuiltinJob(jobs, lightStage, \"antiafk\", builtinList(c, p, \"antiafk\"), \"Anti-adblock killer\");" in FE,
     "the pinned per-key builtinList shapes survive (the beta33 "
     "ladder's law; beta67 dated re-point: the call gained the key "
     "param for the fast-light-core rule)")
need("public synchronized void loadLight(Context c) { load(c, true); }" in FE
     and "private synchronized void load(Context c, boolean lightStage) {" in FE,
     "the light stage rides the SAME side-build law (loadLight -> load(c, true))")
need("if (fullParse && !lightStage) lastParsedFp = fp;" in FE,
     "the light stage never records the fingerprint (wave 2 always runs)")
need("WAVE2_IDLE_MS = 10_000L" in FE and "WAVE2_CAP_MS = 45_000L" in FE
     and "scheduleHeavyWarm" in FE,
     "the idle gate (10 s no-touch) + the 45 s hard cap (full protection always lands)")
need("FilterEngine.noteUserActivity()" in BA,
     "the touch stamp (dispatchTouchEvent -> the idle gate's clock)")
need("THREAD_PRIORITY_BACKGROUND" in FE,
     "the heavy wave's parse runs at background priority (the renderer keeps the CPU)")
need('" stage=light"' in FE and "pssMb()" in FE,
     "the ready line's stage word + the pss weight measure")
need("heavyWarmPending = false;" in FE,
     "a full load supersedes the pending wave 2 (the monitor serializes)")
# beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1) — the fetch legs gained the ultra-catalog join; the window widens.
# beta88 dated re-point (2026-12-27, Round 1.1 the tier shrink): the ultra-catalog join LEFT (the catalog rows ride ublock/custom only) and the beta88 dated note (~380 chars) rides at the method's head — the window widens 1700 -> 2100 to keep the first-landing re-warm leg in view; the LAW is unchanged (the first landing keeps its immediate re-warm).
need("boolean firstLanding" in FE.split("public static void fetchMissingAsync")[1][:2100]
     and 'new Thread(() -> get().load(app), "filters").start();' in FE,
     "the first-run fetch's own immediate first-landing re-warm keeps the beta22 progressive law")

print("C. THE WEIGHT TABLE + THE PROFILE + THE MEASURE")
need("LIST_WEIGHTS" in FE and "recordWeight" in FE and "filters weight" in FE,
     "the per-list weight table + its line (the owner's keep-or-cut data)")
need("wRules0 = bb != null ? bb.block.count + bb.allow.count : 0L" in FE
     and "recordWeight(source, bb.block.count + bb.allow.count - wRules0," in FE,
     "the weight record rides parse()'s bucket delta (the honest per-list landed rules)")
need("listWeightText" in FLA and "wt.isEmpty() ? \"\" : \" · \" + wt" in FLA,
     "the Filter Lists rows carry the measured weight")
need("presetSheetBudget(sPreset)" in FE,
     "the profile's budget leg (96KB default; 32KB only when the owner's switch is ON)")
need('if (p.filterListOn("hzpro"))' in FE,
     "the profile's hzpro skip is keyed to the pref (never a silent cut)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# Balanced ROW retired (the owner's order: "FilterLists drop Balanced"); the
# LAW (the preset picker replaced the profile switch) holds over Low+uBlock.
need('presetRow(preset, "low", "Low"' in FLA
     and 'presetRow(preset, "balanced", "Balanced"' not in FLA
     and 'presetRow(preset, "ultra", "Ultra"' in FLA,
     "the preset picker replaces the profile switch (the named rows: Low + uBlock since beta89)")
need("preset=" in FE and FE.count("preset=") >= 3,
     "the profile state word rides the weight + state lines")
need("weightBytes()" in FE and "fMB" in BA and "cKB" in BA and '"awake"' in BA,
     "the session summary's weight-budget keys (fMB/cKB/awake)")

print("D. THE COSMETIC DIET (FilterEngine.cssFor + the proc template)")
need("RULE_BODY" in FE and "GROUP_CHUNK = 32" in FE
     and "emitGroup" in FE and "selectorSane" in FE,
     "the grouped emitter: chunks of 32 share ONE rule body")
need("if (gen >= budget) break;" in FE and "gen += s.length() + 48;" in FE,
     "the budget walk unchanged (the +48 accounting — the beta31 law)")
need("if (!selectorSane(s) || !pseudoGroupSafe(s)) {" in FE
     and "sb.append(s).append(RULE_BODY);" in FE,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged emitter carries feat's pseudoGroupSafe beside selectorSane (the beta87 rides-alone law)
     "a suspect selector rides ALONE (the v1.3.80 group-kill law honored)")
need("document.addEventListener('DOMContentLoaded',first)" in FE
     and "else first();" in FE,
     "the lazy proc first pass (DOMContentLoaded, the scriptlet family's shape)")
need('" css=" + cp[0] + " proc=" + cp[1]' in BA
     and '" sj=" + cp[2] + " riders=" + cp[3]' in BA,
     "the composition line: cosmetic docstart bytes css= proc= sj= riders=")

print("E. THE FROZEN SET (the brief's own guards)")
need("onTrimMemory(int level)" in BA and ">= 60" in BA,
     "the trim table's sleep trigger class (>=60) untouched")
need("RUNNING_CRITICAL" in BA or "level == 15" in BA,
     "the level-15 thumbnail-only leg (renderers kept — the belt handles them now)")
TSL = rd("app/src/main/java/com/bolt/browser/util/TabSleep.kt")
need("recent" in TSL, "the recent-4/idle-10m exemptions (the cold-restore corpse law)")
need("RELOAD_QUIET_MS = 8000L" in FE and "requestReload" in FE,
     "the beta37 coalesce gate (the 8s debounce) rides the staging design")
need("filters coalesce skip=unchanged" in FE,
     "the unchanged-skip law keeps its own word")
need("fpsFromSamples" in DS and "percentiles" in DS,
     "the beta61 speed envelope (the fps derive + the percentiles untouched)")
need("darkPinnedForce" in BA,
     "the beta60 force-pin family untouched (the dark engine is not this round)")

print("F. THE VERSION PINS + THE PROBE")
need("versionCode 264" in GRADLE and 'versionName "1.4.37-beta117"' in GRADLE,
     "the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63)")
need('python3 scripts/test_v1483.py || { echo "ERROR: beta62 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1483.py") > REL.find("python3 scripts/test_v1482.py"),
     "release.sh runs this gate AFTER the beta61 gate II (rung #154 — "
     "before the single 'mark gates' close)")
pr = os.path.join(ROOT, "scripts", "weight_probe_beta62.py")
need(os.path.exists(pr), "the weight probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                        text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the weight probe is GREEN (the no-media vector 112 of 113; the "
         "staged warm; the sheet 23KB at the same selectors; the lazy proc)")

print()
if FAILS:
    print("test_v1483: %d FAILURE(S)" % len(FAILS))
    sys.exit(1)
print("test_v1483: ALL GREEN — the weight round's laws hold")
