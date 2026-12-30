#!/usr/bin/env python3
"""instant_load_probe_beta106.py — v1.4.37-beta106 (Round 4, THE
STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta105 tree (commit 6e384568: no
StorageTruth breakdown/deep reclaim, no via=close reclaim log, no 32/20/64K/
16MB caps, no adjustable divider/persistence) / GREEN on this tree.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd_opt("app/src/main/java/com/bolt/browser/core/TabManager.java")
CG = rd_opt("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd_opt("app/src/main/java/com/bolt/browser/util/DataWipe.java")
ST = rd_opt("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
PREFS = rd_opt("app/src/main/java/com/bolt/browser/util/Prefs.java")
APP = rd_opt("app/src/main/java/com/bolt/browser/BoltApp.java")
SI = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
SSD = rd_opt("app/src/main/java/com/bolt/browser/util/SwitchSnapDisk.java")
WK = rd_opt("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
TF = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
SV = rd_opt("app/src/test/java/com/bolt/browser/ui/SplitViewTest.java")

print("A. the version")
need("versionCode 253" in GRADLE
     and 'versionName "1.4.37-beta106"' in GRADLE,
     "A1 build.gradle 253 / 1.4.37-beta106")
need("## [1.4.37-beta106]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta106 entry")

print("B. STORAGE TRUTH (P1.1/P1.2/P1.4/P1.6)")
need("object StorageTruth" in ST
     and "fun measure(ctx: Context): Breakdown" in ST
     and all(k in ST for k in [
         "\"webViewDefaultMB=\"", "\"webViewProfilesMB=\"", "\"httpCacheMB=\"",
         "\"snapsMB=\"", "\"histBlobsMB=\"", "\"filtersDerivedMB=\"",
         "\"dbsMB=\"", "\"prefsMB=\"", "\"vaultMB=\"", "\"downloadsMB=\"",
         "\"otherMB=\"", "\"totalMB=\"", "\"cacheClassMB=\""]),
     "B1 the breakdown names every class + totalMB + cacheClassMB")
need("fun deepReclaim(ctx: Context, force: Boolean = false): LongArray" in ST
     and "\"storage deepReclaim freedMB=\"" in ST
     and "val before = measure(app)" in ST and "val after = measure(app)" in ST
     and "val measured = Math.max(0L, before.totalBytes - after.totalBytes)" in ST,
     "B2 one-time deep reclaim + honest before/after measured bytes")
need("StorageTruth.onAppStart(this)" in APP
     and "b.line(\"startup\")" in ST
     and "StorageTruth.measure(ctx).line(\"shutdown\"" in CG
     and "StorageTruth.logNow(appC, \"container-close\")" in TM,
     "B3 breakdown at startup, shutdown and after each container close")
need("const val HTTP_CACHE_CAP = 32L * 1024 * 1024" in ST
     and "const val SNAPS_MAX_FILES = 20" in ST
     and "const val SNAPS_MAX_BYTES = 8L * 1024 * 1024" in ST
     and "const val HIST_CAP_PER_TAB = 64L * 1024" in ST
     and "const val HIST_CAP_TOTAL = 4L * 1024 * 1024" in ST
     and "const val FILTER_DERIVED_CAP = 16L * 1024 * 1024" in ST,
     "B4 caps: HTTP 32MB, snaps 20/8MB, hist 64KB/4MB, filter derived 16MB")
need("HIST_BLOB_CAP = 65536" in TAB
     and "hb.length() > Tab.HIST_BLOB_CAP" in TM
     and "histBudget -= hb.length()" in TM
     and "64L * 1024" in WK and "4L * 1024 * 1024" in WK,
     "B5 hist caps enforced in tabs + workspaces saves")
need("MAX_FILES_CAP = 20" in SSD and "withinDiskCap" in SSD
     and "withinDiskCap(total, files)" in BA,
     "B6 snapshot disk prune uses the 20-file/8MB cap")
need("storageEvictToMB" in PREFS and "storageWarnMB" in PREFS
     and "\"Storage budget\"" in SI and "showStorageBudget" in SI
     and "\"Storage budget\"" in SH,
     "B7 Storage budget row (Settings -> Privacy <=2 taps; 1 search hit) + thresholds")
need("evictCacheClassTo(app, evictTo)" in CG
     and "\"storage budget total=\"" in CG
     and "\"cache budget total=\"" in CG,
     "B8 enforceBudget uses the true cache-class measurement + thresholds")

print("C. CLOSE-TIME RECLAIM + WIPE (P1.3)")
need("via=close ms=" in TAB
     and "reclaimContainerProfileAndLog(appC, pid, pname)" in TM
     and "bolt-container-close" in TM,
     "C1 close-time reclaim logs via=close ms and runs off the UI thread")
need("Tab.wipeClosedContainerProfiles(app, openContainerNames(app))" in DW
     and "Tab.wipeClosedContainerProfiles(app, keepContainers)" in DW
     and "clearDerivedOnShutdown(app)" in DW,
     "C2 Clear browsing data + Close Bolt wipe non-open profiles and derived filters")

print("D. ADJUSTABLE SPLIT (P2)")
need("protected class SplitHandle extends View" in BA
     and "Fx.dp(this, 28)" in BA
     and "protected void applySplitRatio(float ratio, String src, boolean persist)" in BA
     and "split ratio top=" in BA and "src=\" + src" in BA,
     "D1 draggable >=28dp handle with visible grip + ratio diag")
need("Fx.dp(this, 120)" in BA
     and "splitPct(1f - r)" in BA
     and "showSplitRatioPresets" in BA
     and "0.30f" in BA and "0.70f" in BA and "0.50f" in BA,
     "D2 min 120dp panes + 30/50/70 presets")
need("prefs.splitRatio()" in BA and "prefs.setSplitRatio(r)" in BA
     and "public float splitRatio()" in PREFS and "public void setSplitRatio(float v)" in PREFS
     and "applySplitRatio(splitWeight, \"restore\", false)" in BA,
     "D3 divider ratio persisted globally and restored per split")
need("applySplitRatio(splitWeight, null, false)" in BA
     and "split enter top=" in BA and "ratio=\" + enterRatio" in BA
     and "split remount top=" in BA,
     "D4 ratio survives resize/rotation and rides enter/remount lines coherently")

print("E. PROBES")
need("closeContainerTab_deletesProfileDir_immediately" in TF
     and "storageBreakdown_reportsEveryClassAndTrueTotal" in TF
     and "storageDeepReclaim_freesGarbageAndPreservesUserData" in TF
     and "storageBudget_evictsCacheClassTo64MB" in TF,
     "E1 ContainerSeedTest carries close + breakdown + deep reclaim + budget probes")
need("splitRatio_presetsPersistAndRestore" in SV
     and "splitRatio_dragLiveAndReleasePersistsAndClamps" in SV,
     "E2 SplitViewTest carries divider persistence + drag/clamp probes")

print()
if FAILS:
    print("RED %d — the beta106 laws are absent (pristine beta105 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta106 probe passes on this tree")
