#!/usr/bin/env python3
"""instant_load_probe_beta113.py — v1.4.37-beta106 (THE STORAGE-TRUTH +
ADJUSTABLE-SPLIT ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta105 tree (252 / 1.4.37-beta105:
the four registry readers call optJSONArray("profile.list") on the TOP-LEVEL
object while Chromium's pref_store stores the list NESTED — so
containerProfileDir() was null on every real device, the close job returned
via=none BEFORE ProfileStore.deleteProfile (the owner's x7) and the sweep's
candidates came from that registry alone (prune removed=0); the budget line
summed File.length() over the whole data dir including cache/ (167 "mb"
against Android's 185 MB Data) and named no class; no breakdown, no deep
reclaim, hist blobs 128 KB/tab with no total, snapshots 40 files, the 6 dp
divider had no presets, no min-pane law, no persistence) — GREEN here.
An optional tree path argument runs it against another checkout."""
import glob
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


def _slice(text, a, b, n=8000):
    """the text between anchor [a] and anchor [b] after it ('' when absent)."""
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

print("A. the version")
need("versionCode 260" in GRADLE and 'versionName "1.4.37-beta113"' in GRADLE,
     "A1 versionCode 260 / 1.4.37-beta113")
need("## [1.4.37-beta113]" in CHANGELOG, "A2 the CHANGELOG carries the beta106 entry")

print("B. THE REGISTRY TRUTH (P1.3 — the close-time reclaim fires on device)")
need("public static org.json.JSONArray readProfileList(org.json.JSONObject o)" in TAB
     and 'o.optJSONObject("profile")' in TAB,
     "B1 one Chromium-true registry reader: the NESTED profile.list (+ the flat fallback)")
_reader = _slice(TAB, "public static org.json.JSONArray readProfileList(", "public static org.json.JSONObject readRegistry(")
_bare = [ln for ln in TAB.splitlines()
         if 'optJSONArray("profile.list")' in ln and "return o.optJSONArray" not in ln
         and 'if (o.optJSONArray("profile.list")' not in ln]
need(len(_bare) == 0, "B2 no reader asks the TOP-LEVEL object for profile.list (%d left)" % len(_bare))
need("public static void logRegistryOnce(Context c)" in TAB and '"container registry root="' in TAB
     and '" shape="' in TAB and '" entries="' in TAB,
     "B3 the proof line names the registry's shape once per process (counts only)")
_job = _slice(TAB, "public static void reclaimContainerProfile(", "public static long[] reclaimOrphanContainerProfiles(")
need("if (dir == null) {" not in _job
     and "ps.deleteProfile(name)" in _job,
     "B4 the API delete is never gated on the dir (beta105: via=none before deleteProfile)")
need('" dir="' in _job and '" why="' in _job and 'known ? "known" : "unknown"' in _job,
     "B5 the close line names dir=known|unknown and its trigger why=")
need("before - after" in _job and "profileDirsBytes(" in _job,
     "B6 freedBytes is the measured before-minus-after (never an estimate)")
need("static void recordContainerProfileDir(" in TAB and '"bolt_container_profile_dirs"' in TAB
     and "recordContainerProfileDir(c, name, seedBefore)" in TAB,
     "B7 OUR OWN name->dir record rides every construction")
need("static final long PRUNE_GRACE_MS = 15000L" in TAB and "UNTRACKED DIRS" in TAB
     and '" untracked="' in TAB and "pruneExtra()" in TAB,
     "B8 the sweep sees untracked Profile dirs (grace window) and its line says so")
need("if (refs != null) kept.addAll(refs);" in _slice(TAB, "public static int pruneContainerProfiles(Context c, final long[] bytesOut) {", "java.io.File[] kids = dataRoot.listFiles();"),
     "B9 a SAVED tab's reference keeps its profile even without a slot mapping (the beta105 sweep gap)")
need("containerProfileCacheDir(app, dir)" in _job and '" cacheBytes="' in _job
     and 0 <= _job.find("deleteTree(dir);") < _job.find("PROFILE_MAIN.post("),
     "B10 the directory work stays on the worker; the UI-thread API call only closes Chromium's bookkeeping")

print("C. STORAGE TRUTH (P1.1 — measure the way Android does)")
need("object StorageTruth" in ST and "Os.lstat" in ST and "st_blocks * 512L" in ST,
     "C1 StorageTruth counts BLOCKS (st_blocks * 512 — installd's unit)")
for k in ("webViewDefault", "profiles", "httpCache", "snaps", "histBlobs", "filtersDerived",
          "dbs", "prefs", "vault", "downloads", "other"):
    need('"' + k + '"' in ST, "C2 the breakdown names the class: " + k)
need('"storage breakdown phase="' in ST and "data=" in ST and "cache=" in ST and "partial=" in ST,
     "C3 the line: storage breakdown phase= data= cache= … partial=")
need('breakdown(this, "startup"' in BA and '"shutdown"' in DW and 'breakdown(app, "close"' in TAB,
     "C4 the triggers: startup, shutdown (joined before the kill), after each container close")
need('"bolt-storage-truth"' in ST and "budgetMs: Long = 300L" in ST,
     "C5 off the UI thread, bounded (300 ms)")

print("D. THE BUDGET (P1.2 — the true figure, 64 / 96, one row)")
# v1.4.37-beta114 re-point (zai-B P6): the owner's during-use <= 50 MB
# TOTAL law — evict-to 64 -> 42 (App ~6.5 + Data <= 42 + cache ~0.5 < 49);
# the hard warning still rides 32 above it (74 MB)
need("StorageTruth.measure(ctx, 300L)" in CG and "EVICT_TO_DEFAULT_MB = 42L" in CG
     and "WARN_ABOVE_MB = 32L" in CG and "storageEvictMb()" in CG,
     "D1 the budget pass judges Android's Data: evict-to <=42 MB since beta114, hard warning 32 above")
# v1.4.37-beta114 re-point (zai-B P6): 32 -> 20 MB (the beta114 diet)
need("HARD = 20L * 1024 * 1024" in CG, "D2 the http cache hard cap is 20 MB since beta114")
need("fun trimHttpCacheOldestFirst(" in CG and "sortedBy { it.at }" in CG and '" biggest="' in CG,
     "D3 oldest-first eviction before whole empties; the line names the biggest class")
need("public long storageEvictMb()" in PF, "D4 the budget is a preference (default 42 since beta114)")
# v1.4.37-beta112 re-point (2026-12-31, zai P3): the entry routes through
# the shared settings index sink; the inline form stays accepted.
need('"Storage budget", null, this::showStorageBudget' in SI
     and ('putExtra("pick", "storage_budget")' in SH or 'sink.deep("advanced", "storage_budget")' in SH)
     and ('"Storage budget", getString(R.string.cat_advanced)' in SH
          or '"Storage budget", c.getString(R.string.cat_advanced)' in SH),
     "D5 ONE \"Storage budget\" row: in Advanced (2 taps) + in the search index (1 search)")

print("E. DEEP RECLAIM + CAPS (P1.4 / P1.5)")
need("public final class DeepReclaim" in DR and '"storage deepReclaim freedMB="' in DR
     and "deepReclaim-before" in DR and "deepReclaim-after" in DR and 'DeepReclaim.runOnce(this)' in BA,
     "E1 the one-time deep reclaim on upgrade, with before/after breakdowns")
need('sp.edit().putInt("done_vc", vc).commit();' in DR
     and DR.index("putInt(\"done_vc\", vc)") < DR.index("Thread th = new Thread(() -> run(app)"),
     "E2 the flag is written first (never a loop)")
need("SwitchSnapDisk.pruneDisk(dir)" in DR and '"Crashpad"' in DR and "FILTERS_CAP = 8L * 1024 * 1024" in DR,
     "E3 items: snapshots over cap, crash dumps, derived filter data over 8 MB")
need("static final int HIST_BLOB_CAP = 65536;" in TAB and "HIST_TOTAL_CAP = 4L * 1024 * 1024" in TM
     and "public static void capHistBlobs(JSONArray a)" in TM and "capHistBlobs(a);" in TM,
     "E4 hist blobs <= 64 KB per tab and <= 4 MB per session (oldest tab first)")
need("public static final int MAX_FILES = 20;" in SSD and "MAX_BYTES = 8_000_000L" in SSD,
     "E5 snapshots on disk <= 20 files AND <= 8 MB")
need("StorageTruth.nodeBytes(f)" in TAB, "E6 Tab.treeBytes counts blocks (diag honesty)")

print("F. THE ADJUSTABLE SPLIT DIVIDER (P2)")
need("public final class SplitRatio" in SR and "public static float clamp(float w, int hPx, int minPanePx)" in SR
     and "public static float preset(int topPct)" in SR and "public static String key(long a, long b)" in SR,
     "F1 SplitRatio: the min-pane clamp, the presets, the order-independent pair key")
need("Fx.dp(this, 28))" in BA and "Fx.dp(this, 120)" in BA and '"Split divider' in BA,
     "F2 the handle: a 28 dp band with a visible grip; each pane >= 120 dp")
need("private void showSplitPresets(" in BA and "Top 30%" in BA and "Top 70%" in BA
     and "getLongPressTimeout()" in BA,
     "F3 presets 30/50/70 on long-press (a drag cancels it)")
need('"split ratio top="' in BA and '" src="' in BA and 'commitSplitRatio(pairKey, "drag")' in BA
     and 'splitRatioLine("restore", pairKey)' in BA and '"layout"' in BA,
     "F4 the line split ratio top=<pct> bot=<pct> src=drag|preset|restore (layout on resize)")
need("public float splitRatio()" in PF and "public String splitPairs()" in PF
     and "SplitRatio.remember(pairKey, splitWeight)" in BA and "SplitRatio.recall(" in BA,
     "F5 persisted: the global default + the per-pair memory (restored on enter)")
_need = _slice(BA, "ll.addOnLayoutChangeListener(", "for (View v : new View[] { topView, botView })")
need("applySplitRatioClamped(ll, topLp, botLp, minPanePx)" in _need,
     "F6 the min-pane law re-applies on every height change (rotation / IME / bars)")

print("G. THE BEHAVIOURAL PROBES")
need("nestedRegistry_close_reclaimsTheProfile" in CR and "noRegistry_ourRecord_resolvesTheDir" in CR
     and "unknownDir_lineNamesIt_andTheTrigger" in CR
     and "sweep_untrackedDirsGo_trackedAndYoungStay" in CR
     and "registryLine_namesTheShape_countsOnly" in CR,
     "G1 ContainerRegistryTest rides the tree (the nested registry = RED on beta105)")
need("categoriesSumToAndroidData_cacheIsNeverData" in STT and "blockAccounting_oneByteIsOneUnit_emptyIsZero" in STT
     and "histBlobs_totalCap_dropsTheOldestTabsFirst" in STT
     and "httpCache_oldestEntryGroupsGoFirst" in STT,
     "G2 StorageTruthTest rides the tree")
need("minPaneLaw_eachPaneKeepsItsMinimum" in SRT and "pairMemory_remembersRecalls_persistsAndStaysBounded" in SRT,
     "G3 SplitRatioTest rides the tree")
DRT = rd_opt("app/src/test/java/com/bolt/browser/util/DeepReclaimTest.java")
need("run_evictsCacheClass_neverTheUsersData" in DRT and "runOnce_isOncePerVersionCode" in DRT,
     "G3b DeepReclaimTest rides the tree (cache-class out, the user's data stays, once per version)")
need('\\"profile\\": {\\"list\\"' in CB, "G4 CacheBudgetTest's fixture writes Chromium's NESTED registry")

print()
if FAILS:
    print("RED %d — the beta106 laws are absent (pristine beta105 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta106 probe passes on this tree")
