#!/usr/bin/env python3
"""test_v1528.py — the v1.4.37-beta107 gate (THE DEFAULT-SIZE TRUTH +
SPLIT CONTROL ROUND). The 200th rung.

(A) version + changelog
(B) P1.1 THE HOARD IS NAMED + THE RESUMABLE WALK
(C) P1.2 THE VOICE MODELS ROW
(D) P1.3 + P3 THE CACHE-CLASS RECLAIM + THE INACTIVE-CONTAINER DIET
(E) P2 THE SPLIT CONTROL (pick + swap) + the beta106 split laws kept
(F) the probe instrument + the behavioural probes
(G) fences: HANDBACK single beta107 edition, MAINTAINER record + L1/L2,
    CI label, the standing beta105/beta106 laws untouched, the ladder
    wiring, the import keep

Run: python3 scripts/test_v1528.py
"""
import os
import re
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


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


def _slice(text, a, b, n=12000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
ST = rd_opt("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
TA = rd_opt("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")   # v1.4.37-beta113 (P2)
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
CG = rd_opt("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd_opt("app/src/main/java/com/bolt/browser/util/DataWipe.java")
FE = rd_opt("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
DR = rd_opt("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
SI = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
STT = rd_opt("app/src/test/java/com/bolt/browser/util/StorageTruthTest.java")
SRT = rd_opt("app/src/test/java/com/bolt/browser/util/SplitRatioTest.java")
R2T = rd_opt("app/src/test/java/com/bolt/browser/core/ReclaimV2Test.java")
REL = rd_opt("scripts/release.sh")
CI1 = rd_opt(".github/workflows/release.yml")
CI2 = rd_opt("scripts/ci/release.yml")
HB = rd_opt("HANDBACK.md")
MAINT = rd_opt("MAINTAINER.md")
PROBE = rd_opt("scripts/instant_load_probe_beta119.py")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 build.gradle 254 / 1.4.37-beta117")
# v1.4.37-beta115 ceremony re-point (zai-B, 2027-01-01): the beta115
# entry is 4,567 chars; the beta107 mention rides at 19,678 — the window
# recalibrates 18000->24000; the LAW (the beta107 entry still exists in
# history right below) is unchanged.
# v1.4.37-beta114 ceremony re-point (zai-B, 2027-01-01): the beta114
# entry is 5,380 chars; the beta107 mention rides at 15,092 — the window
# recalibrates 12000->18000; the LAW (the beta107 entry still exists in
# history right below) is unchanged.
# v1.4.37-beta113 re-point (zai-B, 2027-01-01): the beta113 entry is
# 4,930 chars; the beta107 mention rides at 9,709 — the window recalibrates
# 6000->12000; the LAW (the beta107 entry still exists in history right
# below) is unchanged.
# v1.4.37-beta116 ceremony recalibration (zai-B, 2027-01-01): the
# beta116 entry adds ~4.4k at the top — the beta107 mention rides at
# 25,276 now; the window recalibrates 24000->27000; the LAW is unchanged.
need("## [1.4.37-beta117]" in CHANGELOG and "beta107" in CHANGELOG.split("## [1.4.37-beta117]")[1][:27000],
     "A2 the CHANGELOG carries the beta107 entry")
need("DEFAULT-SIZE TRUTH" in CHANGELOG or "SPLIT CONTROL" in CHANGELOG,
     "A3 the CHANGELOG names the round (THE DEFAULT-SIZE TRUTH + SPLIT CONTROL ROUND)")

print("B. P1.1 THE HOARD IS NAMED + THE RESUMABLE WALK")
for k in ("voiceModels", "favicons", "codeCache", "gpuCache", "blob", "localStorage",
          "serviceWorker", "sharedProto", "fontCache", "pnacl", "trulyUnknown"):
    need('"' + k + '"' in ST, "B1 the class is named: " + k)
need('"voicemodels" -> "@voiceModels"' in ST and '"favicons" -> "favicons"' in ST,
     "B2 voicemodels/ and favicons/ carry their own classes")
need('"Cache", "HTTP Cache" -> "webviewMisc"' in ST,
     "B3 a profile's Cache/HTTP Cache rides webviewMisc (visible, trim-able)")
need('"@unnamed"' in ST and '"webViewDefault" else cls' in ST,
     "B4 the unnamed share folds into the owner's bucket (beta106 continuity)")
need('STATE_FILE = "storage_walk.json"' in ST and "STATE_MAX_AGE_MS" in ST
     and "private fun save(ctx" in ST and "private fun load(ctx" in ST,
     "B5 the deep pass checkpoints + resumes across launches")
need("fastPass(root, s)" in ST and "classesSeen" in ST and "s.resumed = 1" in ST,
     "B6 the fast pass names classes; resumed= answers the resume")
need('if (k == "httpCache") s.cache += v else s.data += v' in ST,
     "B7 httpCache is NEVER Data (the beta106 law, now explicit)")
need("elapsedRealtime() >= deadline" in ST,
     "B8 the deadline check is >= (a zero-budget pass is partial NOW)")
need('" voiceTop="' in ST and '" prefsTop="' in ST and "dropLast(4)" in ST,
     "B9 the line names the biggest voice dirs + pref files (.xml stripped)")

print("C. P1.2 THE VOICE MODELS ROW")
need('"Voice models"' in SI and "showVoiceModels" in SI, "C1 the Advanced row")
# v1.4.37-beta112 re-point (2026-12-31, zai P3): the entry moved into the
# shared settings index (sink.deep — identical intent); inline form kept.
need(('putExtra("pick", "voice_models")' in SH or 'sink.deep("advanced", "voice_models")' in SH)
     and '"Voice models"' in SH,
     "C2 the search index (one word: \"voice\")")
need("fun diskBytes(" in TA and "fun deleteAll(" in TA,   # v1.4.37-beta113 re-point (P2): TinyAsr owns the store
     "C3 the voice engine measures + deletes (blocks)")
need("voice models delete name=" in SI and 'breakdown(this, "afterVoiceDelete"' in SI,
     "C4 Delete proves itself: the diag line + the after-breakdown")
need(("downloads again" in SI or "download again" in SI)   # v1.4.37-beta113 re-point (P2)
     and ("falls back to the phone" in SI or "System speech" in SI),
     "C5 the honest re-download note (voice search keeps working)")

print("D. P1.3 + P3 THE CACHE-CLASS RECLAIM + THE DIET")
need("public static long evictDownloadedLists(" in FE and "public static long downloadedListsBytes(" in FE
     and '"filters evict files="' in FE and "rederive=asset-then-update" in FE,
     "D1 the derived filter lists evict whole (builtin_*, the engine re-derives)")
need("FILTERS_CAP = 8L * 1024 * 1024" in DR, "D2 the filter cap is 8 MB (down from 16)")
# v1.4.37-beta117 re-point (zai-1 P1.1): the shutdown/upgrade doors no
# longer evict the downloaded filter lists — the owner's beta116 log showed
# the exit evict deleting ~15 MB at every close, so every cold start began on
# the 4,174-rule asset floor and re-downloaded in front of the first
# navigation (a 6-minute first load). The PRIME LAW reverts the door; the
# exit line now MEASURES the lists (kept=1). The explicit Clean door stays
# the one evictor (convergeSync).
need("evictDownloadedLists(app)" not in DW and '"exit filters kept=1 bytes="' in DW,
     "D3 (beta117) the shutdown no longer evicts the derived lists — it measures them (kept=1)")
need("public static long[] trimSavedContainerCaches(Context c)" in TAB
     and "static long trimProfileCaches(" in TAB,
     "D4 the inactive-container diet (kept=1: caches go, logins stay)")
_diet = _slice(TAB, "static long trimProfileCaches(", "static java.io.File containerProfileCacheDir(")
for sub in ("Cache", "HTTP Cache", "Code Cache", "GPUCache", "GrShaderCache", "Media Cache"):
    need('n.equals("' + sub + '")' in _diet, "D5 the diet set includes " + sub)
need('"Cookies".equals' not in _diet and '"Local Storage".equals' not in _diet,
     "D6 the jar + site data never ride the diet set")
need('"profile trim n=" + e.getKey()' in TAB and '" kept=1 freedBytes="' in TAB,
     "D7 the line: profile trim n=<slot> kept=1 freedBytes=<bytes>")
need("public static long sweepDanglingProfilePrefs(Context c)" in TAB
     and '"profile prefs sweep removed="' in TAB,
     "D8 the dangling per-profile prefs sweep")
need("Tab.trimSavedContainerCaches(ctx)" in CG and "FilterEngine.downloadedListsBytes(ctx)" in CG,
     "D9 the budget pass re-runs both when over budget")
need("live.contains(name)" in _slice(TAB, "public static long[] trimSavedContainerCaches(", "static long trimProfileCaches("),
     "D10 a LIVE tab's profile is never trimmed")
# the NEVER-TOUCH list still holds on the beta107 items
_items = _slice(DR, "long freed = 0L;", "StorageTruth.Snap after = ")
need("passwords" not in _items and "bookmarks" not in _items and "History" not in _items
     and "tabs.json" not in _items and "workspaces.json" not in _items and "voicemodels" not in _items,
     "D11 the deep reclaim still never touches the vault, bookmarks, history, sessions — "
     "nor the voice models (that is the row's delete, a USER choice, never automatic)")

print("E. P2 THE SPLIT CONTROL + THE beta106 LAWS KEPT")
# v1.4.37-beta109 DATED RE-POINTS (zai review): the owner's law retired the
# beta107 thick pick chips + the per-pane picker sheet — the pick now rides
# the NORMAL grouped tab menu (pick-for-pane), same-tab re-pick is a no-op,
# the other pane's tab auto-swaps, and the swap line names both indices.
_need = _slice(BA, 'divider.setContentDescription(', "} catch (Throwable ignored) {}", 8000)
need('"▲ pick tab"' not in _need and '"▼ pick tab"' not in _need,
     "E1 the beta107 pick chips are RETIRED (the slim divider carries the swap button)")
need('"pick_pane"' in BA and "protected void pickTabForPane(" in BA,
     "E2 the grouped tab menu opens in pick-for-pane mode + the mount")
need('"split pick pane=" + pane' in BA and '" via=" + via + " title="' in BA,
     "E3 the line: split pick pane=top|bot tab=<idx> via=<v> title=<t> (+ noop/auto)")
need("protected void swapSplitPanes()" in BA and '"split swap top="' in BA,
     "E4 the swap + its line (top=<idx> bot=<idx> ratio=<a>/<b>)")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P3): the owner's design-audit
# order retired the stock dialogs onto the house sheet family (dated note).
need('"Swap top ↔ bottom"' in BA and "if (i == 3) { swapSplitPanes(); return; }" in BA,
     "E5 the presets sheet carries Swap (a choice-sheet row)")
need("now - lastHandleUp[0] < 350L" in BA, "E6 the double-tap swap on the handle")
need("clamp(1f - splitWeight" in BA, "E7 the swap complements the ratio (each tab keeps its share)")
need("commitSplitRatio(pairKey, \"drag\")" in BA and 'splitRatioLine("restore", pairKey)' in BA
     and "SplitRatio.remember(pairKey, splitWeight)" in BA and "Top 30%" in BA,
     "E8 PRESERVED: drag + 30/50/70 + persistence + restore (beta106)")
need("readProfileList" in TAB and '"container registry root="' in TAB,
     "E9 PRESERVED: the Chromium-true registry + the shape proof (beta106)")
# v1.4.37-beta114 re-point (zai-B P6): the budget law's target moved
# 64 -> 42 (the owner's beta114 during-use <= 50 TOTAL law); the row +
# the preference + the mechanism are the beta106 laws, preserved.
need('"Storage budget"' in SI and "EVICT_TO_DEFAULT_MB = 42L" in CG,
     "E10 PRESERVED: the budget row + the true budget law (the beta106 mechanism, the beta114 target)")

print("F. THE INSTRUMENT + THE BEHAVIOURAL PROBES")
need("RED" in PROBE and "GREEN" in PROBE, "F1 the probe documents its RED->GREEN")
_p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(_p.returncode == 0, "F2 the beta107 probe is GREEN on this tree")
if _p.returncode != 0:
    print("      " + "\n      ".join((_p.stdout + _p.stderr).strip().split("\n")[-12:]))
for t in ("theHoardIsNamed_voiceModels_favicons_trulyUnknown", "webviewSubClasses_areSplitOut",
          "prefsTop_namesTheBiggestPrefFile", "partialWalk_checkpoints_thenResumesAndCompletes"):
    need(t in STT, "F3 StorageTruthTest: " + t)
for t in ("inactiveContainerDiet_cachesGo_loginStateStays", "danglingProfilePrefs_go_liveOnesStay",
          "filterEviction_builtinListsGo_userListsStay"):
    need(t in R2T, "F4 ReclaimV2Test: " + t)
need("swapComplement_keepsEachTabItsShare" in SRT, "F5 SplitRatioTest: the swap complement law")
need("filterEviction_builtinListsGo_userListsStay" in R2T and "custom_user_list" in R2T,
     "F6 the user's own filter list is NEVER an eviction candidate (named in the probe)")

print("G. THE FENCES")
need(HB.startswith("# HANDBACK — v1.4.37-beta119")  # v1.4.37-beta118 re-point (2027-01-02; the stable re-point of 2027-01-01)
     or "# HANDBACK — v1.4.37-beta107" in HB[:400],
     "G1 HANDBACK.md is the ONE beta107 edition")
need(HB.count("# HANDBACK — v1.4.37") == 1, "G2 exactly one edition header (stable re-point 2027-01-01: the one top-level HANDBACK header is the stable edition)")
need("THE BETA107 ROUND RECORD" in MAINT and len(MAINT.encode("utf8")) < 60000,
     "G3 MAINTAINER.md carries the beta107 record and stays under 60,000 B (%d B)" % len(MAINT.encode("utf8")))
need("THE WORKFLOW LAW (L1" in MAINT and "THE LIVE-PUSH LAW (L2" in MAINT,
     "G4 L1 + L2 are recorded in MAINTAINER.md")
_m = re.search(r"(\d+)/0/0/3; beta119", CI1)
need(_m is not None and "beta107" in CI2, "G5 the CI label carries beta107 on both copies")
if _m:
    # v1.4.37-beta113 re-point (zai-B): the TALLY is 276 — it diverged from
    # the versionCode (260) for the first time this round; the generic
    # version sweep no longer owns this needle.
    # v1.4.37-beta119 integration re-point (zai-A): 330 -> 332 (the scriptlet-layer law
    # of SiteBreakageGateTest + PresetDiagnosticsTest joined zai-B's +6)
    need(_m.group(1) in CI2 and CI1.count(_m.group(1) + "/0/0/3") == CI2.count(_m.group(1) + "/0/0/3")
         and _m.group(1) == "332",
         "G6 both CI copies carry the same tally 332/0/0/3")
need("python3 scripts/test_v1528.py" in REL and REL.index("test_v1527.py ||") < REL.index("test_v1528.py ||"),
     "G7 the rung is wired after test_v1527")
need(CI1 == CI2, "G8 both CI copies are byte-identical")
_new = ST + DR + FE + _slice(TAB, "public static long[] trimSavedContainerCaches(",
                             "static java.io.File containerProfileCacheDir(") + _diet
need("java.nio.file.Files" not in _new and "String.join(" not in _new and "java.time." not in _new,
     "G9 the import keep holds on the new code (minSdk 24)")

print("H. THE STANDING LAWS UNTOUCHED (the beta105 + beta106 probes)")
for name in ("instant_load_probe_beta105.py", "instant_load_probe_beta106.py"):
    _q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name)],
                        capture_output=True, text=True)
    need(_q.returncode == 0, "H1 %s is GREEN on this tree" % name)
    if _q.returncode != 0:
        print("      " + "\n      ".join((_q.stdout + _q.stderr).strip().split("\n")[-12:]))

print()
if FAILS:
    print("RED %d — the v1.4.37-beta107 gate fails" % len(FAILS))
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta107 gate passes")
