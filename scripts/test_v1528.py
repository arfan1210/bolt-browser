#!/usr/bin/env python3
"""test_v1528.py — the v1.4.37-beta106 gate (ROUND 4 HOTFIX 15 EXPANDED:
THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND). The 200th ladder rung.

(A) version + expanded changelog
(B) P1.1/P1.6 true breakdown + honest measured bytes
(C) P1.2 budget guard uses the true measurement + Storage budget row
(D) P1.3 close-time reclaim via=close + wipe paths
(E) P1.4/P1.5 deep reclaim once + caps 32/20/8/64K/4/16
(F) P2 adjustable split divider (drag, presets, min pane, persist/restore, diag)
(G) probes + ladder wiring + standing gates untouched

Run: python3 scripts/test_v1528.py
"""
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


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
ST = rd_opt("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
PREFS = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
SSD = rd("app/src/main/java/com/bolt/browser/util/SwitchSnapDisk.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
SV = rd("app/src/test/java/com/bolt/browser/ui/SplitViewTest.java")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. VERSION + EXPANDED ROUND")
need("versionCode 253" in GRADLE
     and 'versionName "1.4.37-beta106"' in GRADLE,
     "A1 versionCode 253 / 1.4.37-beta106")
top = CHANGELOG.split("## [1.4.37-beta105]")[0]
need("## [1.4.37-beta106]" in top
     and "STORAGE-TRUTH" in top and "ADJUSTABLE SPLIT" in top,
     "A2 CHANGELOG beta106 entry names the storage-truth + adjustable-split round")
need("Round 4" in top, "A3 the entry names Round 4")

print("B. P1.1 + P1.6 — TRUE STORAGE BREAKDOWN, HONEST BYTES")
need("object StorageTruth" in ST
     and "data class Breakdown" in ST
     and "fun measure(ctx: Context): Breakdown" in ST,
     "B1 StorageTruth owns the Breakdown + measure")
need(all(k in ST for k in [
        "webViewDefaultMB=", "webViewProfilesMB=", "httpCacheMB=",
        "snapsMB=", "histBlobsMB=", "filtersDerivedMB=", "dbsMB=",
        "prefsMB=", "vaultMB=", "downloadsMB=", "otherMB=", "totalMB=",
        "cacheClassMB="]),
     "B2 every breakdown class field is logged with its MB name")
need("if (n == \"cache\" || n == \"code_cache\")" in ST
     and "topCache += duBounded(c, ::expired)" in ST
     and "walkFiles(c, \"files\", \"\")" in ST
     and "isWebRoot(n) -> walkWeb" in ST,
     "B3 totalMB walks dataDir excluding top-level cache/code_cache (Android's Data definition)")
need('Diag.log(app, b.line("startup"))' in ST
     and "StorageTruth.onAppStart(this)" in APP
     and "StorageTruth.measure(ctx).line(\"shutdown\"" in CG
     and "StorageTruth.logNow(appC, \"container-close\")" in TM,
     "B4 breakdown logged at startup, SHUTDOWN and after each container close")
need("val measured = Math.max(0L, before.totalBytes - after.totalBytes)" in ST
     and "out[0] = measured" in ST and "out[1] = deleted[0]" in ST
     and "expectedBytes=" in ST,
     "B5 reclaim lines report real measured freed bytes (no estimates)")

print("C. P1.2 — BUDGET GUARD ON THE TRUE MEASUREMENT + SETTINGS ROW")
need("storageEvictToMB" in PREFS and "storageWarnMB" in PREFS
     and "64" in PREFS and "96" in PREFS,
     "C1 default thresholds evict-to 64 MB / hard warn 96 MB in Prefs")
need("val evictTo = prefs.storageEvictToMB()" in CG
     and "StorageTruth.evictCacheClassTo(app, evictTo)" in CG
     and "after.cacheClassBytes > warnAt || after.totalBytes > DATA_BUDGET" in CG
     and "\"storage budget total=\"" in CG
     and "\" cacheClassMB=\"" in CG,
     "C2 enforceBudget evicts cache-class to <=64 MB and warns at >=96 MB using the true measure")
need("\"Storage budget\"" in SI and "showStorageBudget" in SI
     and "Storage budget" in SH
     and "storageEvictToMB" in SI and "storageWarnMB" in SI,
     "C3 ONE Storage budget row in Settings (<=2 taps) + 1 settings search hit")

print("D. P1.3 — CLOSE-TIME RECLAIM + WIPE")
need("via=close ms=" in TAB
     and "\"container close n=\" + n" in TAB
     and "\" delete=\" + (r[0] == 1L ? 1 : 0)" in TAB
     and "\" freedBytes=\" + r[1]" in TAB,
     "D1 exact close diag: delete=1 freedBytes=... via=close ms=...")
need("reclaimContainerProfileAndLog(appC, pid, pname);" in TM
     and "StorageTruth.logNow(appC, \"container-close\")" in TM
     and "bolt-container-close" in TM,
     "D2 reclaim runs off the UI thread and logs the post-close breakdown")
need("Tab.wipeClosedContainerProfiles(app, openContainerNames(app))" in DW
     and "Tab.wipeClosedContainerProfiles(app, keepContainers)" in DW
     and "\"container close wipe=1 freedBytes=\"" in DW
     and "via=shutdown" in DW,
     "D3 Close Bolt / Clear browsing data wipe non-open profiles with measured freed bytes")

print("E. P1.4 + P1.5 — DEEP RECLAIM ONCE + CAPS")
need("fun deepReclaim(ctx: Context, force: Boolean = false): LongArray" in ST
     and "\"storage deepReclaim freedMB=\"" in ST
     and "\" items=\" + out[1]" in ST
     and ".storage_deep_253" in ST
     and "if (!force && deepReclaimDone(app)) return out" in ST
     and "before.line(\"deep-before\")" in ST
     and "after.line(\"deep-after\")" in ST,
     "E1 one-time deep reclaim with marker, freedMB/items log and before/after breakdown")
need("public static long[] deepReclaimContainerProfiles(Context c)" in TAB
     and "keptPaths.add(path)" in TAB
     and "keep.contains(name)" in TAB
     and "passwords.dat" in ST and "bookmarks.json" in ST
     and "history.json" in ST,
     "E2 deep reclaim protects live tabs/workspaces profiles and never touches vault/bookmarks/history")
need("const val HTTP_CACHE_CAP = 32L * 1024 * 1024" in ST
     and "const val SNAPS_MAX_FILES = 20" in ST
     and "const val SNAPS_MAX_BYTES = 8L * 1024 * 1024" in ST
     and "const val HIST_CAP_PER_TAB = 64L * 1024" in ST
     and "const val HIST_CAP_TOTAL = 4L * 1024 * 1024" in ST
     and "const val FILTER_DERIVED_CAP = 16L * 1024 * 1024" in ST,
     "E3 caps: HTTP 32 MB, snaps 20 + 8 MB, hist 64 KB/tab + 4 MB, derived 16 MB")
need("HIST_BLOB_CAP = 65536" in TAB
     and "Tab.HIST_BLOB_CAP" in TM
     and "histBudget -= hb.length()" in TM
     and "64L * 1024" in WK
     and "4L * 1024 * 1024" in WK,
     "E4 hist caps applied on load (TabManager) and save (Workspaces)")
need("MAX_FILES_CAP = 20" in SSD and "withinDiskCap" in SSD
     and "withinDiskCap(total, files)" in BA,
     "E5 runtime snapshot save/prune enforces 20 files + 8 MB")
need("StorageTruth.clearDerivedOnShutdown(app)" in DW
     and "fun clearDerivedOnShutdown(ctx: Context): Long" in ST
     and "trimFilterDerived(app, 0L, deleted)" in ST
     and "clearProfileCaches(app, deleted)" in ST,
     "E6 Close Bolt clears HTTP cache + derived filter precompiles")

print("F. P2 — ADJUSTABLE SPLIT DIVIDER")
need("protected class SplitHandle extends View" in BA
     and "Fx.dp(this, 28)" in BA
     and "pressH.postDelayed(longPress" in BA and "showSplitRatioPresets" in BA
     and "canvas.drawRoundRect" in BA,
     "F1 draggable >=28dp handle with visible grip + long-press presets")
need("protected void applySplitRatio(float ratio, String src, boolean persist)" in BA
     and "Fx.dp(this, 120) / (float) avail" in BA
     and "split ratio top=" in BA and "splitPct(1f - r)" in BA
     and "+ \" src=\" + src" in BA,
     "F2 live drag + 120 dp minimum pane height + ratio diag")
need("float r = pick == 0 ? 0.30f : pick == 2 ? 0.70f : 0.50f;" in BA
     and "applySplitRatio(r, \"preset\", true)" in BA
     and "\"30 / 70\", \"50 / 50\", \"70 / 30\"" in BA,
     "F3 presets 30/50/70 via long-press (one gesture, one tap)")
need("prefs.setSplitRatio(r)" in BA
     and "public float splitRatio()" in PREFS
     and "public void setSplitRatio(float v)" in PREFS
     and "splitRatio" in PREFS,
     "F4 ratio persists globally in Prefs")
need("applySplitRatio(splitWeight, \"restore\", false)" in BA
     and "split enter top=" in BA and "ratio=" in BA
     and "split remount top=" in BA and "split exit" in BA,
     "F5 ratio restored per split and rides enter/remount/exit coherently")
need("onConfigurationChanged" in BA and "applySplitRatio(splitWeight, null, false)" in BA,
     "F6 rotation re-clamps the ratio without remount flash")
need("splitRatio_presetsPersistAndRestore" in SV
     and "splitRatio_dragLiveAndReleasePersistsAndClamps" in SV,
     "F7 SplitViewTest pins presets/persistence/restore + drag/clamp")

print("G. PROBES + LADDER + STANDING GATES")
need("storageBreakdown_reportsEveryClassAndTrueTotal" in TF
     and "storageDeepReclaim_freesGarbageAndPreservesUserData" in TF
     and "storageBudget_evictsCacheClassTo64MB" in TF
     and "closeContainerTab_deletesProfileDir_immediately" in TF
     and "cacheBudget_evictsProfileOver50MB" in TF
     and "cacheBudget_tenContainers_stayUnder200MB" in TF,
     "G1 ContainerSeedTest carries close + breakdown + deep reclaim + budget probes")
need("storageBudget_evictsCacheClassTo64MB" in TF
     and "splitRatio_presetsPersistAndRestore" in SV,
     "G2 the new storage + split-ratio Robolectric probes ride the suite")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta106.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "G3 instant_load_probe_beta106 is GREEN here")
need("python3 scripts/test_v1528.py" in RELSH,
     "G4 the ladder wires test_v1528 after test_v1527 (scripts/release.sh)")
need(WF == WF2 and WF != "" and "162/0/0/3" in WF
     and "beta106" in WF,
     "G5 both CI workflow copies stay byte-identical with the 162/0/0/3 label")
need("test_v1527.py" in RELSH and "test_v1528.py" in RELSH
     and RELSH.index("test_v1527.py") < RELSH.index("test_v1528.py"),
     "G6 test_v1528 is the next rung after test_v1527")
need("{S_" not in HAND
     and "StorageTruth" in HAND
     and "deepReclaim" in HAND
     and "split ratio top=" in HAND
     and "Storage budget" in HAND
     and "StorageTruth" in MAINT
     and "ADJUSTABLE-SPLIT" in MAINT.upper().replace(" ", "-"),
     "G7 HANDBACK + MAINTAINER carry the expanded beta106 record")
need(len(MAINT.encode("utf8")) < 60000,
     "G8 MAINTAINER.md < 60,000 B")
need("protected class SplitPane extends FrameLayout" in BA
     and "public static long[] reclaimContainerProfile(Context c, int n, String name)" in TAB
     and "private const val PROFILE_CACHE_CAP = 50L * 1024 * 1024" in CG
     and "private const val DATA_BUDGET = 200L * 1024 * 1024" in CG
     and "protected int nextFreshContainerId()" in BA,
     "G9 beta101-105 laws untouched (split pane, containers, legacy caps, Fresh)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the expanded v1.4.37-beta106 gate passes")
