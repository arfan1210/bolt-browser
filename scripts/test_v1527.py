#!/usr/bin/env python3
"""test_v1527.py — the v1.4.37-beta106 gate (ROUND 4 HOTFIX 15: STORAGE
RECLAMATION + REOPEN REMOVAL + CACHE BUDGET). The 199th rung.

(A) version + changelog
(B) P1 reopen removed (picker + toasts + undo clears identity)
(C) P2 close-time reclaim + diag + stale mappings
(D) P3 cache budget (50 MB/profile, 200 MB total, close-bolt wipe)
(E) behavioral probes + probe instrument + fences
(F) standing beta104/105 laws untouched

Run: python3 scripts/test_v1527.py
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
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 253" in GRADLE, "A1 versionCode 253")
need('versionName "1.4.37-beta106"' in GRADLE, "A2 versionName 1.4.37-beta106")
need("## [1.4.37-beta106]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta106]") < CHANGELOG.index("## [1.4.37-beta105]"),
     "A3 the CHANGELOG carries the beta106 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta106]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 — THE REOPEN DOOR REMOVED")
need("Reopen — keep its own saved logins" not in BA
     and "openContainerTab(copySlot, true);" not in BA
     and "reattached its own saved session" not in BA
     and "reopen one" not in BA,
     "B1 no reopen option / reopen toast / reopen error copy in the picker")
need("openContainerTab(next, pick == 0);" in BA
     and "Copy of main — keep your logins, isolated from main" in BA
     and "Fresh — an empty cookie jar (log into another account)" in BA,
     "B2 the picker offers only the Copy of main / Fresh new-container doors")
need("final int closePid = t.profileId;" in TM
     and "t.profileId = 0;" in TM
     and "t.containerProfile = null;" in TM
     and "closeShared" in TM,
     "B3 close clears the closed tab identity (undo restores a plain tab)")
need("freshContainerSlot(Context c, boolean[] reserved)" in TAB
     and "if (!copyMain && existingProfile) {" in BA
     and "protected int nextFreshContainerId()" in BA,
     "B4 Fresh still reroutes to a new slot; workspace identities stay protected")

print("C. P2 — STORAGE RECLAMATION")
need("public static long[] reclaimContainerProfile(Context c, int n, String name)" in TAB
     and "public static long[] reclaimContainerProfileAndLog(Context c, int n, String name)" in TAB
     and "public static String peekContainerProfileName(Context c, int n)" in TAB,
     "C1 reclaim + log + peek helpers ride Tab")
need('"container close n=" + n' in TAB
     and '" profile=" + (name == null || name.isEmpty() ? "-" : name)' in TAB
     and '" delete=" + (r[0] == 1L ? 1 : 0)' in TAB
     and '" freedBytes=" + r[1]' in TAB,
     "C2 the exact diag: container close n=N profile=<name> delete=1|0 freedBytes=<size>")
need("sp.edit().remove(\"p\" + n).commit();" in TAB
     and "CONTAINER_PROFILE_NAMES.remove(n);" in TAB
     and "deleteTreeCount(dir)" in TAB,
     "C3 reclaim deletes the profile dir and drops the slot mapping")
need("reclaimContainerProfileAndLog(appC, pid, pname);" in TM
     and "bolt-container-close" in TM
     and "CacheGuard.enforceBudget(appC)" in TM,
     "C4 TabManager.close runs reclaim off the UI thread immediately")
need("public static int reclaimStaleMappings(Context c)" in TAB
     and "reclaimStaleMappings(app);" in TAB
     and "public static long wipeClosedContainerProfiles(Context c, java.util.Set<String> keepNames)" in TAB,
     "C5 stale mappings + app-wide closed-profile wipe ride Tab")

print("D. P3 — CACHE STRATEGY BUDGET")
need("private const val PROFILE_CACHE_CAP = 50L * 1024 * 1024" in CG
     and "private const val DATA_BUDGET = 200L * 1024 * 1024" in CG,
     "D1 50 MB profile cache cap + 200 MB total app-data budget")
need("fun enforceBudget(ctx: Context): Long" in CG
     and "fun enforceBudgetAsync(ctx: Context)" in CG
     and '"cache evict profile="' in CG
     and '"cache budget total="' in CG,
     "D2 enforceBudget trims per-profile over 50 MB and total over 200 MB with diag")
need("k.name.startsWith(\"Profile \")" in CG
     and "profiles.add(k)" in CG,
     "D3 named Profile <n> dirs join the cache walk")
need("CacheGuard.enforceBudgetAsync(BrowserActivity.this)" in BA
     and BA.index("CacheGuard.enforceBudgetAsync(BrowserActivity.this)")
         < BA.index("WIP 6 P2: the Volt sparkline retires"),
     "D4 page finish calls the rate-limited budget pass")
need("Tab.wipeClosedContainerProfiles(app, openContainerNames(app))" in DW
     and "Tab.wipeClosedContainerProfiles(app, keepContainers)" in DW
     and "private static java.util.HashSet<String> openContainerNames(Context app)" in DW,
     "D5 Close Bolt + Clear browsing data wipe every non-open container profile")

print("E. THE PROBES + THE FENCES")
need("closeContainerTab_deletesProfileDir_immediately" in TF
     and "cacheBudget_evictsProfileOver50MB" in TF
     and "cacheBudget_tenContainers_stayUnder200MB" in TF,
     "E1 ContainerSeedTest carries the three beta106 Robolectric probes")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta106.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E2 the probe is GREEN on this tree (instant_load_probe_beta106)")
need("{S_" not in HAND, "E3 the HANDBACK carries REAL sliced code (zero {S_ placeholders)")
need(HAND.count("# HANDBACK —") == 1
     and HAND.startswith("# HANDBACK — v1.4.37-beta106")
     and "# HANDBACK — v1.4.37-beta105" not in HAND,
     "E4 HANDBACK is ONE rebuilt beta106 edition (not appended)")
need("reclaimContainerProfile" in HAND and "enforceBudget" in HAND
     and "wipeClosedContainerProfiles" in HAND and "CacheGuard" in HAND
     and "ContainerSeedTest" in HAND,
     "E5 the HANDBACK carries the beta106 slices")
need("1.4.37-beta106" not in ABOUT and "1.4.37-beta105" not in ABOUT,
     "E6 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "E7 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA106 ROUND RECORD" in MAINT
     and "STORAGE RECLAMATION" in MAINT.split("THE BETA106 ROUND RECORD")[1][:4000]
     and "CACHE BUDGET" in MAINT.split("THE BETA106 ROUND RECORD")[1][:4000],
     "E8 the beta106 record rides MAINTAINER.md")
need(WF == WF2 and WF != ""
     and "162/0/0/3; beta106: close-reclaim + cache-budget + storage breakdown/deep-reclaim + split-ratio probes" in WF,
     "E9 both CI workflow copies are byte-identical with the 162/0/0/3 label")
need("python3 scripts/test_v1527.py" in RELSH,
     "E10 the ladder wires test_v1527 (scripts/release.sh)")

print("F. STANDING LAWS UNTOUCHED")
need("protected class SplitPane extends FrameLayout" in BA
     and "private fun commitNow()" in rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt"),
     "F1 beta105 split view + voice search stay present")
need("ContextCompat.registerReceiver(this, screenRx, f," in rd(
        "app/src/main/java/com/bolt/browser/media/MediaControlService.java")
     and "Workspaces.restoreTabIdentity(o, t)" in rd(
        "app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt"),
     "F2 beta104 Android 12-14 compat + workspace switching stay present")
need("public static int pruneContainerProfiles(Context c)" in TAB
     and "public static String allocContainerProfileName(Context c, int n)" in TAB
     and "LEGACY_CONTAINER_PROFILE_PREFIX = \"bolt-container-\"" in TAB,
     "F3 beta101-104 container isolation laws stay present")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta106 gate passes")
