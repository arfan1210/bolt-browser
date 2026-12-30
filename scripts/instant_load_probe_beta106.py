#!/usr/bin/env python3
"""instant_load_probe_beta106.py — v1.4.37-beta106 (Round 4 HOTFIX 15:
STORAGE RECLAMATION + REOPEN REMOVAL + CACHE BUDGET)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta104 tree (251 / 1.4.37-beta104:
picker still offers Reopen, close leaves the container profile on disk, no
50 MB profile cap / 200 MB data budget, no close-time reclaim diag) /
GREEN on this tree."""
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
TF = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")

print("A. the version")
need("versionCode 253" in GRADLE
     and 'versionName "1.4.37-beta106"' in GRADLE,
     "A1 build.gradle 253 / 1.4.37-beta106")
need("## [1.4.37-beta106]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta106 entry")

print("B. REOPEN REMOVED (P1)")
need("Reopen — keep its own saved logins" not in BA
     and "openContainerTab(copySlot, true);" not in BA
     and "reattached its own saved session" not in BA
     and "openContainerTab(next, pick == 0);" in BA,
     "B1 the picker has no reopen door and no reopen toast")

print("C. STORAGE RECLAMATION (P2)")
need("public static long[] reclaimContainerProfile(Context c, int n, String name)" in TAB
     and "public static long[] reclaimContainerProfileAndLog(Context c, int n, String name)" in TAB
     and '"container close n=" + n' in TAB
     and '" profile=" + (name == null || name.isEmpty() ? "-" : name)' in TAB
     and '" delete=" + (r[0] == 1L ? 1 : 0)' in TAB
     and '" freedBytes=" + r[1]' in TAB,
     "C1 close-time reclaim + exact diag format")
need("reclaimContainerProfileAndLog(appC, pid, pname);" in TM
     and "bolt-container-close" in TM
     and "Tab.peekContainerProfileName(appCtx, closePid)" in TM,
     "C2 TabManager.close reclaims the closed container off the UI thread")
need("public static int reclaimStaleMappings(Context c)" in TAB
     and "reclaimStaleMappings(app);" in TAB,
     "C3 app-start sweep drops stale mappings")
need("closeContainerTab_deletesProfileDir_immediately" in TF,
     "C4 the close-reclaim Robolectric probe rides ContainerSeedTest")

print("D. CACHE BUDGET (P3)")
need("private const val PROFILE_CACHE_CAP = 50L * 1024 * 1024" in CG
     and "private const val DATA_BUDGET = 200L * 1024 * 1024" in CG
     and "fun enforceBudget(ctx: Context): Long" in CG
     and "fun enforceBudgetAsync(ctx: Context)" in CG
     and '"cache evict profile="' in CG
     and '"cache budget total="' in CG,
     "D1 50 MB profile cap + 200 MB data budget + diag lines")
need("enforceBudgetAsync(BrowserActivity.this)" in BA
     and "CacheGuard.enforceBudget(appC)" in TM,
     "D2 page finish + container close hold the budget line")
need("Tab.wipeClosedContainerProfiles(app, openContainerNames(app))" in DW
     and "Tab.wipeClosedContainerProfiles(app, keepContainers)" in DW
     and "openContainerNames(app)" in DW,
     "D3 Close Bolt + Clear browsing data wipe non-open container profiles")
need("cacheBudget_evictsProfileOver50MB" in TF
     and "cacheBudget_tenContainers_stayUnder200MB" in TF,
     "D4 the cache budget Robolectric probes ride ContainerSeedTest")

print()
if FAILS:
    print("RED %d — the beta106 laws are absent (pristine beta104 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta106 probe passes on this tree")
