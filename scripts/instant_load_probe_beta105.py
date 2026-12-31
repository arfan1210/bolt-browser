#!/usr/bin/env python3
"""instant_load_probe_beta113.py — v1.4.37-beta105 (Round 4 HOTFIX 14:
THE SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT + THE STORAGE RECLAMATION +
CLEANUP ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta104 tree (251 / 1.4.37-beta104:
split reads the never-set Tab.homeView, Done/Song on Tier A close the
card, voice.html keeps a rejected pipe promise, no SplitViewTest; a closed
container kept its profile dir + slot forever and the picker offered to
reopen it, the sweep kept every mapped profile, CacheGuard saw the Default
profile only, Close Bolt never reclaimed an orphan container) — and on
freebuff's split/voice tree 6e384568 for sections E-H (GREEN on this tree).
Sections E-H are the zai integration round (the close law, the reference
sweep, the cache budget); sections A-D are freebuff's."""
import os
import re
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
VS = rd_opt("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
VH = rd_opt("app/src/main/assets/voice.html")
SV = rd_opt("app/src/test/java/com/bolt/browser/ui/SplitViewTest.java")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd_opt("app/src/main/java/com/bolt/browser/core/TabManager.java")
WSA = rd_opt("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
CG = rd_opt("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd_opt("app/src/main/java/com/bolt/browser/util/DataWipe.java")
SEED = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
RC = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerReclaimTest.java")
CI = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerIdentityTest.java")
CB = rd_opt("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")
import glob
UI_SOURCES = ""
for f in glob.glob(os.path.join(TREE, "app/src/main/java/com/bolt/browser/ui/*")) \
        + [os.path.join(TREE, "app/src/main/res/values/strings.xml")]:
    if f.endswith((".java", ".kt", ".xml")):
        # code only — a comment may NAME the retired door
        UI_SOURCES += "\n".join(l for l in rd_opt(os.path.relpath(f, TREE)).split("\n")
                                if not l.strip().startswith(("//", "*", "/*", "<!--"))) + "\n"


def _slice(text, a, b, n=6000):
    """the text between anchor [a] and anchor [b] after it ('' when absent)."""
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]

print("A. the version")
need("versionCode 260" in GRADLE
     and 'versionName "1.4.37-beta113"' in GRADLE,
     "A1 build.gradle 252 / 1.4.37-beta113")
need("## [1.4.37-beta113]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta105 entry")

print("B. SPLIT VIEW REPAIR (P1)")
need("protected class SplitPane extends FrameLayout" in BA
     and "dispatchTouchEvent(android.view.MotionEvent ev)" in BA,
     "B1 the SplitPane focus route owns touches (no child listener clobber)")
need("private View splitViewOf(Tab t)" in BA
     and "return homeView;" in BA.split("private View splitViewOf(Tab t)")[1][:600]
     and "tBot.homeView" not in BA and "tTop.homeView" not in BA,
     "B2 splitViewOf returns the shared homeView (beta104 read Tab.homeView)")
need("protected Tab splitTopTab, splitBotTab;" in BA
     and "private int splitIndexOf(Tab t)" in BA
     and "protected void unmountSplit()" in BA
     and "private void remountSplitFor(int idx)" in BA,
     "B3 object-tracked pair + unmount + remount")
need("Open a web page first — split shows two pages" in BA
     and "tm.close(botIdx)" in BA,
     "B4 home top refused before creating the tab; failure closes the fresh tab")
need("unmountSplit();" in BA.split("protected void exitSplitView(boolean toast)")[1][:900]
     and "top.removeAllViews()" in BA,
     "B5 exit detaches pane views before showTab (home addView no longer throws)")
need("homeView.getParent() != null && homeView.getParent() != flContent" in BA,
     "B6 showTab detaches the shared home view from an old parent")

print("C. VOICE SEARCH COMMIT (P2)")
need("private fun commitNow()" in VS
     and "done.setOnClickListener { commitNow() }" in VS
     and "commitNow()" in VS.split("song.setOnClickListener")[1][:120],
     "C1 Done and Song route through commitNow (Tier A no longer closes empty)")
need("private fun finishSys()" in VS
     and "private fun sysNoMatch()" in VS
     and "private fun cancelSysStopTimer()" in VS,
     "C2 Tier A stop/watchdog/retry helpers exist")
need("onError(err: Int)" in VS
     and "SpeechRecognizer.ERROR_NO_MATCH" in VS
     and "SpeechRecognizer.ERROR_SPEECH_TIMEOUT" in VS
     and "onError(err: Int) { tierAFailed" not in VS,
     "C3 no-match/timeout retries the phone engine, not the download offer")
need("wantsWasm = false" in VS.split("private fun startSys(kind: Int)")[1][:300]
     # v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine capture
     # lane is retired; only the flag reset is the law.
     and "capture?.stop()" not in VS,
     "C4 startSys resets the WASM flag; Fast-live cancels off the blocking stop")
need("function __buildPipe()" in VH
     and "pipe = __buildPipe()" in VH
     and "pipe = null;" in VH.split("function __buildPipe()")[1][:700]
     and "window.__boltWarm = 0;" in VH.split("function __buildPipe()")[1][:700],
     "C5 voice.html one builder; rejected build resets pipe + warm flag")

print("D. THE BEHAVIORAL PROBES")
need("enterSplit_fromHome_refusesWithoutLeakingATab" in SV
     and "enterSplit_webTop_mountsBothPanes_andExitRestoresTop" in SV
     and "navigateBottomHomePane_swapsInBuiltWebInsideThePane" in SV
     and "closeBottomMember_exitsSplitCleanly" in SV,
     "D1 SplitViewTest carries the four Robolectric probes")

print("E. THE CLOSE LAW (P1/P2 — a closed container is gone for good)")
# UI_SOURCES = every UI file, comments stripped (a comment may NAME the
# retired door — the literals are what the user can read)
need('"Reopen — keep its own saved logins"' not in UI_SOURCES
     and '"reopened: its own session is intact"' not in UI_SOURCES
     and '"reopen one instead"' not in UI_SOURCES
     and '"reopen one first"' not in UI_SOURCES
     and "final boolean reopen" not in UI_SOURCES
     and '"Reopen' not in UI_SOURCES and ">Reopen" not in UI_SOURCES,
     "E1 no reopen/reattach door in any picker, sheet or string")
_picker = _slice(BA, "protected void openNextContainerTab()",
                 "protected void openContainerTab(int n, boolean copyMain)")
need('"Copy of main — keep your logins, isolated from main"' in _picker
     and '"Fresh — an empty cookie jar (log into another account)"' in _picker
     and "openContainerTab(next, pick == 0, false);" in _picker,
     "E2 the picker offers exactly the two honest choices on a FREE slot")
need("public void close(int idx, boolean keepIdentity)" in TM
     and "close(idx, false);" in TM.split("public void close(int idx) {", 1)[1][:120],
     "E3 TabManager.close gained the keep-identity mode; the 1-arg form is a user close")
_close = _slice(TM, "public void close(int idx, boolean keepIdentity) {",
                "public Tab reopenLast()")
need("Tab.reclaimContainerProfile(appCtx, t.profileId," in _close
     and '"close");' in _close,
     "E4 a user close reclaims the container profile at once")
_keep = _slice(_close, "if (keepIdentity) {", "} else {", 600)
need("lastClosed = null;" in _keep and "lastClosedAt = -1;" in _keep,
     "E5 a saved-space close is never undoable (nothing crosses a workspace switch)")
need("delete=0 freedBytes=0 kept=1" in _close,
     "E6 the kept close names itself in the diag (kept=1)")
_all = _slice(TM, "public void closeAll()", "public void pruneGroupsOf(")
need('"close-all"' in _all and "gone.put(t.containerProfile, t.profileId);" in _all
     and _all.index("tabs.clear();") < _all.index("reclaimContainerProfile"),
     "E7 close-all reclaims every container profile, the list emptied FIRST, one job per name")
_keepers = 0
for f in glob.glob(os.path.join(TREE, "app/src/main/java/com/bolt/browser/**/*.*"), recursive=True):
    if f.endswith((".java", ".kt")):
        _keepers += len(re.findall(r"tm\.close\([^()]*?,\s*true\)", rd_opt(os.path.relpath(f, TREE))))
need(_keepers == 1 and "tm.close(tm.tabs.size - 1, true)" in WSA,
     "E8 the workspace switch is the ONE keep-identity caller")
_undo = _slice(TM, "public Tab reopenLast()", "public void move(int from, int to)")
need("allocContainerProfileName(appCtx, t.profileId)" in _undo
     and "jar=fresh" in _undo and "closed containers lose their logins" in _undo
     and "others == 0" in _undo,
     "E9 undo restores the tab on a BRAND-NEW jar (an honest toast), never the deleted name")
_job = _slice(TAB, "public static void reclaimContainerProfile(", "public static long[] reclaimOrphanContainerProfiles(", 9000)   # v1.4.37-beta106 re-point (zai): the job grew (the record leg, the worker-first block)
need('"container close n="' in _job and '" delete="' in _job
     and '" freedBytes="' in _job and "via=" in _job,
     "E10 the reclaim line: container close n=N profile=<name> delete=1|0 freedBytes=<size>")
need("ps.deleteProfile(name)" in _job and "PROFILE_MAIN.post(" in _job,
     "E11 the delete rides the profile API on the UI thread (ProfileStore.deleteProfile(String))")
need(0 <= _job.find("liveTabUsesProfile(name)") < _job.find("forgetContainerProfile(app, n, name)")
     and "deleteTree(dir);" in _job and "+ 2000L" in _job,
     "E12 the shared-slot check precedes the forget; a bounded wait, then the direct tree delete")
_forgot = _slice(TAB, "public static void forgetContainerProfile(", "public static java.util.HashSet<String> liveTabProfileNames()")
need('name.equals(sp.getString("p" + n, null))' in _forgot
     and "name.equals(CONTAINER_PROFILE_NAMES.get(n))" in _forgot,
     "E13 the forget is NAME-GUARDED (a slot re-mapped since is never touched)")
need(BA.count("All 20 containers are in use — close one first") == 2
     and "All 20 containers are in use — close a container tab first" in BA
     and "joined an existing container's session" in BA,
     "E14 honest toasts: a close frees a slot now; a Copy on a live identity joins it")

print("F. THE REFERENCE SWEEP (the prune catches edge cases; beta104 jars go)")
need("savedContainerProfileRefs(" in TAB and "kept.addAll(liveTabProfileNames());" in TAB
     and "public static java.util.HashSet<String> liveTabProfileNames()" in TAB,
     "F1 the sweep keeps what LIVE tabs, SAVED tabs and the cache name")
_need = _slice(TAB, "boolean keep = refs == null", "java.io.File[] kids = dataRoot.listFiles();", 3000)
need("|| kept.contains(v) || refs.contains(v)" in _need
     and "legacySlots.contains(" in _need,
     "F2 an unreadable session keeps everything; a legacy pid-only tab keeps its slot's mapping")
_refs = _slice(TAB, "public static java.util.HashSet<String> savedContainerProfileRefs(",
               "private static void collectTabRef(")
need('for (String fn : new String[]{"tabs.json", "workspaces.json"})' in _refs
     and "if (txt == null) return null;" in _refs
     and _refs.count("return null;") >= 3,
     "F3 tabs.json + workspaces.json are the saved references; a bad parse is never a guess")
_stale = _slice(TAB, "the stale mappings follow their orphans", "return removed;", 1500)
need("cur.equals(sv[1])" in _stale and 'sp.edit().remove(sv[0]).commit();' in _stale,
     "F4 stale mappings leave with their orphans, name-guarded")
need("public static TabManager peek()" in TM and "TabManager.peek()" in TAB,
     "F5 a background sweep asks who is live without building the manager")

print("G. THE CACHE BUDGET (P3 — every profile; the app data dir under 200 MB)")
need("private fun profileDirs(root: File)" in CG
     and 'PROFILE_DIR = Regex("Profile [0-9]{1,9}")' in CG
     and 'listOf(File(root, "Default"), root)' not in CG
     and CG.count("profileDirs(root)") >= 4,
     "G1 CacheGuard walks every container profile (Default-only was the beta104 gap)")
need("DATA_BUDGET = 200L * 1024 * 1024" in CG and '"storage budget ' in CG
     and "reclaimOrphanContainerProfiles(ctx)" in CG and "clearOpenContainerCaches(" in CG,
     "G2 the 200 MB budget: orphans whole, not-open caches emptied, open caches through the API")
need("PROFILE_CACHE_BUDGET" not in CG and "perProfilePass" not in CG,
     "G3 no decoration: the shared 24/40 MB budget IS the per-profile ceiling (no dead 50 MB pass)")
need("Tab.reclaimOrphanContainerProfiles(app)" in DW
     and "Tab.wipeContainerJars(app, wCookies, wStorage)" in DW
     and '"exit clear containers orphans="' in DW,
     "G4 Close Bolt reclaims orphans synchronously; the checklist reaches every container jar")
need("getAllProfiles()" not in TAB and "ps.getAllProfileNames()" in TAB,
     "G5 the webkit API as it really is (1.15: getAllProfileNames / deleteProfile(String))")

print("H. THE BEHAVIOURAL PROBES")
need("closingAContainerTab_reclaimsItsProfileAtOnce" in RC
     and "aSharedSlot_keepsTheProfileUntilTheLastTabCloses" in RC
     and "undoAfterClose_getsABrandNewJar_neverTheOldName" in RC
     and "sweep_mappedButUnreferenced_isReclaimed_withItsMapping" in RC
     and "sweep_anUnreadableSessionFile_keepsEverything" in RC,
     "H1 ContainerReclaimTest rides the tree (the close law + the reference sweep, beta104-runnable)")
need("aSavedSpaceClose_keepsTheIdentity_andNothingIsUndoable" in CI
     and "sweep_talliesTheBytesItFrees" in CI,
     "H2 ContainerIdentityTest rides the tree (the keep-identity close + the byte tally)")
need("startupSweep_seesContainerProfiles_andEmptiesTheirCaches" in CB
     and "tenContainers_openedBrowsedClosed_stayUnderBudget" in CB
     and "overBudget_siteDataOnly_namesItAndDeletesNothing" in CB
     and "exitSweep_emptiesContainerCaches_keepsTheJars" in CB,
     "H3 CacheBudgetTest rides the tree (the brief's acceptance probes)")
need("v1.4.37-beta105 (P2) re-point" in SEED
     and '"pid":61,"cpn":"" + kept + ""}]' in SEED.replace("\\", ""),
     "H4 the beta102 mapped-kept probe is re-pointed to a SAVED tab (the reference law)")

print()
if FAILS:
    print("RED %d — the beta105 laws are absent (pristine beta104 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta105 probe passes on this tree")
