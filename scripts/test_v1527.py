#!/usr/bin/env python3
"""test_v1527.py — the v1.4.37-beta106 gate (THE STORAGE-TRUTH +
ADJUSTABLE-SPLIT ROUND). The 199th rung.

(A) version + changelog
(B) THE REGISTRY TRUTH (the root cause of the owner's via=none x7 / prune removed=0)
(C) STORAGE TRUTH + THE BUDGET + DEEP RECLAIM + CAPS (P1)
(D) THE ADJUSTABLE SPLIT DIVIDER (P2)
(E) the probe instrument + the behavioural probes
(F) fences: HANDBACK single beta106 edition, MAINTAINER record, CI label,
    the standing beta105 laws untouched (the beta105 probe GREEN here),
    the ladder wiring, the import keep

Run: python3 scripts/test_v1527.py
"""
import glob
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


def _slice(text, a, b, n=8000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd_opt("app/src/main/java/com/bolt/browser/core/TabManager.java")
BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
CG = rd_opt("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd_opt("app/src/main/java/com/bolt/browser/util/DataWipe.java")
PF = rd_opt("app/src/main/java/com/bolt/browser/util/Prefs.java")
ST = rd_opt("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
DR = rd_opt("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
SR = rd_opt("app/src/main/java/com/bolt/browser/util/SplitRatio.java")
SSD = rd_opt("app/src/main/java/com/bolt/browser/util/SwitchSnapDisk.java")
SI = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
CR = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerRegistryTest.java")
STT = rd_opt("app/src/test/java/com/bolt/browser/util/StorageTruthTest.java")
SRT = rd_opt("app/src/test/java/com/bolt/browser/util/SplitRatioTest.java")
CB = rd_opt("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")
REL = rd_opt("scripts/release.sh")
CI1 = rd_opt(".github/workflows/release.yml")
CI2 = rd_opt("scripts/ci/release.yml")
HB = rd_opt("HANDBACK.md")
MAINT = rd_opt("MAINTAINER.md")
PROBE = rd_opt("scripts/instant_load_probe_beta118.py")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 build.gradle 253 / 1.4.37-beta117")
# v1.4.37-beta109 DATED RE-POINT (zai review): the beta109+beta108 entries
# (the rounds' full documentation) now occupy 7439 chars before the beta106
# mention — the 6000-char window was calibrated for shorter entries; the LAW
# (the beta106 entry still exists in history right below) is unchanged.
# v1.4.37-beta109 second re-point (zai, after Freebuff's P3 reversal): the
# beta109+beta108+P3 entries are 9,909 chars before the beta106 mention.
# v1.4.37-beta115 ceremony re-point (zai-B, 2027-01-01): the beta115
# entry is 4,567 chars; the beta106 mention rides at 26,568 — the window
# recalibrates 24000->30000; the LAW (the beta106 entry still exists in
# history right below) is unchanged.
# v1.4.37-beta114 ceremony re-point (zai-B, 2027-01-01): the beta114
# entry is 5,380 chars; the beta106 mention rides at 21,982 — the window
# recalibrates 18000->24000; the LAW (the beta106 entry still exists in
# history right below) is unchanged.
# v1.4.37-beta113 re-point (zai-B, 2027-01-01): the beta113 entry is
# 4,930 chars; the beta106 mention rides at 16,599 — the window recalibrates
# 12000->18000; the LAW (the beta106 entry still exists in history right
# below) is unchanged.
# v1.4.37-beta116 ceremony recalibration (zai-B, 2027-01-01): the
# beta116 entry adds ~4.4k at the top — the beta106 mention rides at
# 32,166 now; the window recalibrates 30000->33000; the LAW (the entry
# still exists in history) is unchanged.
# v1.4.37-beta117 re-point (2027-01-01, zai-2 ceremony): the beta117 entry
# (the round's longest yet) pushed the beta106 entry to 37,818 — the window
# recalibrates 33000 -> 41000; the LAW (the entry still exists) is unchanged.
need("## [1.4.37-beta117]" in CHANGELOG and "beta106" in CHANGELOG.split("## [1.4.37-beta117]")[1][:41000],
     "A2 the CHANGELOG carries the beta106 entry")
need("STORAGE-TRUTH" in CHANGELOG or "STORAGE TRUTH" in CHANGELOG,
     "A3 the CHANGELOG names the round (THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND)")

print("B. THE REGISTRY TRUTH (P1.3)")
need("public static org.json.JSONArray readProfileList(org.json.JSONObject o)" in TAB,
     "B1 one Chromium-true registry reader")
_r = _slice(TAB, "public static org.json.JSONArray readProfileList(", "public static org.json.JSONObject readRegistry(")
need('o.optJSONObject("profile")' in _r and 'return o.optJSONArray("profile.list");' in _r,
     "B2 the NESTED profile.list is read first, the flat shape stays the fallback")
_bare = [ln for ln in TAB.splitlines()
         if 'optJSONArray("profile.list")' in ln and "return o.optJSONArray" not in ln
         and 'if (o.optJSONArray("profile.list")' not in ln]
_bare_ba = [ln for ln in BA.splitlines() if 'optJSONArray("profile.list")' in ln]
need(len(_bare) == 0 and len(_bare_ba) == 0, "B3 no reader asks the TOP-LEVEL object (Tab + BrowserActivity)")
_job = _slice(TAB, "public static void reclaimContainerProfile(", "public static long[] reclaimOrphanContainerProfiles(")
need("if (dir == null) {" not in _job and "ps.deleteProfile(name)" in _job,
     "B4 the API delete is never gated on the dir")
need('"container registry root="' in TAB and "REGISTRY_LOGGED" in TAB, "B5 the shape proof line, once per process")
need('"bolt_container_profile_dirs"' in TAB and "recordContainerProfileDir(c, name, seedBefore)" in TAB,
     "B6 OUR record (name -> dir) rides every construction")
need("UNTRACKED DIRS" in TAB and "PRUNE_GRACE_MS = 15000L" in TAB and '" untracked="' in TAB,
     "B7 the sweep sees untracked Profile dirs (grace window) and its line says so")
need("if (refs != null) kept.addAll(refs);" in TAB, "B8 a saved reference keeps its profile without a mapping (the beta105 sweep gap)")
need("containerProfileCacheDir(app, dir)" in _job and '" cacheBytes="' in _job
     and 0 <= _job.find("deleteTree(dir);") < _job.find("PROFILE_MAIN.post("),
     "B9 the directory work stays on the worker (the API call closes the bookkeeping only)")
DRT = rd_opt("app/src/test/java/com/bolt/browser/util/DeepReclaimTest.java")
need("run_evictsCacheClass_neverTheUsersData" in DRT and "runOnce_isOncePerVersionCode" in DRT,
     "E6b DeepReclaimTest rides the tree")

print("C. STORAGE TRUTH + THE BUDGET + DEEP RECLAIM + CAPS (P1)")
need("object StorageTruth" in ST and "Os.lstat" in ST and "st_blocks * 512L" in ST,
     "C1 block-accurate measurement (installd's unit)")
need('"storage breakdown phase="' in ST and 'breakdown(this, "startup"' in BA and '"shutdown"' in DW
     and 'breakdown(app, "close"' in TAB,
     "C2 the breakdown fires at startup, at shutdown, after each container close")
# v1.4.37-beta114 re-point (zai-B P6): the owner's during-use <= 50 MB
# TOTAL law — evict-to 64 -> 42 (warn 32 above it = 74), the http-cache
# hard cap 32 -> 20 (SOFT 24 -> 12 rides CacheGuard)
need("StorageTruth.measure(ctx, 300L)" in CG and "EVICT_TO_DEFAULT_MB = 42L" in CG
     and "WARN_ABOVE_MB = 32L" in CG and "HARD = 20L * 1024 * 1024" in CG,
     "C3 the true budget: evict-to 42 / warn 74 / http cache 20 MB (beta114)")
need("fun trimHttpCacheOldestFirst(" in CG and "sortedBy { it.at }" in CG, "C4 oldest-first eviction")
# v1.4.37-beta112 re-point (2026-12-31, zai P3): the search entry routes
# through the shared index sink (sink.deep builds the identical CAT/pick
# intent); the pre-beta112 inline form stays accepted.
need('"Storage budget", null, this::showStorageBudget' in SI
     and ('putExtra("pick", "storage_budget")' in SH
          or 'sink.deep("advanced", "storage_budget")' in SH),
     "C5 ONE Storage budget row (Advanced + the search index)")
need('"storage deepReclaim freedMB="' in DR and 'DeepReclaim.runOnce(this)' in BA
     and "deepReclaim-before" in DR and "deepReclaim-after" in DR,
     "C6 the one-time deep reclaim with before/after breakdowns")
need('sp.edit().putInt("done_vc", vc).commit();' in DR
     and DR.index('putInt("done_vc", vc)') < DR.index("Thread th = new Thread(() -> run(app)"),
     "C7 the flag is written first (never a loop)")
# the NEVER-TOUCH list: none of the user's data classes is a reclaim item
_items = _slice(DR, "long freed = 0L;", "StorageTruth.Snap after = ")
need("passwords" not in _items and "bookmarks" not in _items and "History" not in _items
     and "tabs.json" not in _items and "workspaces.json" not in _items,
     "C8 the deep reclaim never touches the vault, bookmarks, history db, tabs.json/workspaces.json")
need("static final int HIST_BLOB_CAP = 65536;" in TAB and "HIST_TOTAL_CAP = 4L * 1024 * 1024" in TM
     and "capHistBlobs(a);" in TM,
     "C9 hist blobs <= 64 KB/tab + <= 4 MB/session")
need("public static final int MAX_FILES = 20;" in SSD and "MAX_BYTES = 8_000_000L" in SSD,
     "C10 snapshots <= 20 files AND <= 8 MB")
need("StorageTruth.nodeBytes(f)" in TAB, "C11 freedBytes counts blocks (diag honesty)")

print("D. THE ADJUSTABLE SPLIT DIVIDER (P2)")
need("public final class SplitRatio" in SR and "public static float clamp(float w, int hPx, int minPanePx)" in SR
     and "public static float preset(int topPct)" in SR,
     "D1 SplitRatio (the pure logic)")
need("Fx.dp(this, 28))" in BA and "Fx.dp(this, 120)" in BA and '"Split divider' in BA,
     "D2 the 28 dp handle + the 120 dp min pane")
need("private void showSplitPresets(" in BA and "Top 30%" in BA and "Top 70%" in BA,
     "D3 the presets 30/50/70 on long-press")
need('"split ratio top="' in BA and 'commitSplitRatio(pairKey, "drag")' in BA
     and 'splitRatioLine("restore", pairKey)' in BA,
     "D4 the split ratio line (drag / preset / restore)")
need("public float splitRatio()" in PF and "public String splitPairs()" in PF
     and "SplitRatio.remember(pairKey, splitWeight)" in BA,
     "D5 persisted: global default + per-pair")
need("applySplitRatioClamped(ll, topLp, botLp, minPanePx)" in _slice(
    BA, "ll.addOnLayoutChangeListener(", "for (View v : new View[] { topView, botView })"),
     "D6 the min-pane law re-applies on resize (rotation / IME / bars)")
# the split trio stays coherent
# v1.4.37-beta113 re-point (P1): the exit line became the full-restore line
# ("split exit cleanup views=… hover=… bars=reset") — the trio stays coherent.
need('"split enter top="' in BA and '"split remount top="' in BA
     and '"split exit cleanup views="' in BA,
     "D7 split enter / remount / exit stay coherent")

print("E. THE INSTRUMENT + THE BEHAVIOURAL PROBES")
need("RED 46" in PROBE or "RED->GREEN" in PROBE, "E1 the probe documents its RED")
_p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                    capture_output=True, text=True)
need(_p.returncode == 0, "E2 the beta106 probe is GREEN on this tree")
if _p.returncode != 0:
    print("      " + "\n      ".join((_p.stdout + _p.stderr).strip().split("\n")[-12:]))
need("nestedRegistry_close_reclaimsTheProfile" in CR and "sweep_untrackedDirsGo_trackedAndYoungStay" in CR,
     "E3 ContainerRegistryTest rides the tree")
need("categoriesSumToAndroidData_cacheIsNeverData" in STT and "httpCache_oldestEntryGroupsGoFirst" in STT,
     "E4 StorageTruthTest rides the tree")
need("minPaneLaw_eachPaneKeepsItsMinimum" in STT or "minPaneLaw_eachPaneKeepsItsMinimum" in SRT,
     "E5 SplitRatioTest rides the tree")
need('\\"profile\\": {\\"list\\"' in CB, "E6 CacheBudgetTest's fixture is Chromium-true (nested)")

print("F. THE FENCES")
need(HB.startswith("# HANDBACK — v1.4.37-beta118")  # v1.4.37-beta118 re-point (2027-01-02; the stable re-point of 2027-01-01): the live header is the stable edition
     or "# HANDBACK — v1.4.37-beta106" in HB[:400],
     "F1 HANDBACK.md is the ONE beta106 edition")
need(HB.count("# HANDBACK — v1.4.37") == 1, "F2 exactly one edition header (stable re-point 2027-01-01: the one top-level HANDBACK header is the stable edition)")
need("THE BETA106 ROUND RECORD" in MAINT and len(MAINT.encode("utf8")) < 60000,
     "F3 MAINTAINER.md carries the beta106 record and stays under 60,000 B (%d B)" % len(MAINT.encode("utf8")))
_m = re.search(r"(\d+)/0/0/3; beta118", CI1)
need(_m is not None and "beta106" in CI2, "F4 the CI label carries beta106 on both copies")
if _m:
    need(_m.group(1) in CI2 and CI1.count(_m.group(1) + "/0/0/3") == CI2.count(_m.group(1) + "/0/0/3"),
         "F5 both CI copies carry the same Robolectric tally")
need("python3 scripts/test_v1527.py" in REL and REL.index("test_v1526.py ||") < REL.index("test_v1527.py ||"),
     "F6 the rung is wired after test_v1526")
need(CI1 == CI2, "F7 both CI copies are byte-identical")
# the import keep (minSdk 24): none of the API-26+ library calls ride the new code
_new = ST + DR + SR + _slice(TAB, "v1.4.37-beta106 (P1.3) — OUR OWN RECORD", "public static void reclaimContainerProfile(")
need("java.nio.file.Files" not in _new and "String.join(" not in _new and "java.time." not in _new,
     "F8 the import keep holds on the new code (minSdk 24)")

print("G. THE STANDING BETA105 LAWS UNTOUCHED")
_q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/instant_load_probe_beta105.py")],
                    capture_output=True, text=True)
need(_q.returncode == 0, "G1 the beta105 probe is GREEN on this tree (its pins re-pointed to 253/beta106)")
if _q.returncode != 0:
    print("      " + "\n      ".join((_q.stdout + _q.stderr).strip().split("\n")[-12:]))
need("close(idx, false);" in TM.split("public void close(int idx) {", 1)[1][:120]
     and "public void close(int idx, boolean keepIdentity)" in TM,
     "G2 the close law + its keep-identity exception ride on")
need('tm.close(tm.tabs.size - 1, true)' in rd_opt("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt"),
     "G3 the workspace switch is still the ONE keep caller")

print()
if FAILS:
    print("RED %d — the v1.4.37-beta106 gate fails" % len(FAILS))
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta106 gate passes")
