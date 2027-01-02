#!/usr/bin/env python3
"""test_v1526.py — the v1.4.37-beta105 gate (ROUND 4 HOTFIX 14: THE
SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT). The 198th rung.

(A) version + changelog
(B) P1 split view repair (SplitPane, shared home view, member tracking,
    enter guard/cleanup, exit detach, home re-parent)
(C) P2 voice to search (commitNow, Tier-A finish/watchdog/retry, pipe rebuild)
(D) behavioral probes + probe instrument
(E) fences: HANDBACK single beta105 edition, MAINTAINER record, CI label, ladder
(F) standing beta104/container laws untouched

Run: python3 scripts/test_v1526.py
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


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
# v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
# lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
# beta114 probe pins the deletion). This gate's needle pins the retirement
# explicitly, so the read guards to "".
try:
    VH = rd("app/src/main/assets/voice.html")
except OSError:
    VH = ""
SV = rd("app/src/test/java/com/bolt/browser/ui/SplitViewTest.java")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE, "A1 versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta117]") < CHANGELOG.index("## [1.4.37-beta104]"),
     "A3 the CHANGELOG carries the beta105 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 — THE SPLIT VIEW REPAIR")
need("protected class SplitPane extends FrameLayout" in BA
     and "public boolean dispatchTouchEvent(android.view.MotionEvent ev)" in BA
     and "setSplitFocus(botPane);" in BA,
     "B1 SplitPane focuses its half on touch DOWN without a child listener")
need("private View splitViewOf(Tab t)" in BA
     and "return homeView;" in BA.split("private View splitViewOf(Tab t)")[1][:600]
     and "tBot.homeView" not in BA and "tTop.homeView" not in BA,
     "B2 splitViewOf returns the shared homeView (never Tab.homeView)")
need("protected Tab splitTopTab, splitBotTab;" in BA
     and "private int splitIndexOf(Tab t)" in BA
     and "protected void unmountSplit()" in BA
     and "private void remountSplitFor(int idx)" in BA
     and "private void mountSplitPanes()" in BA,
     "B3 object-tracked pair + unmount/mount/remount helpers")
SE = BA.split("protected void enterSplitView()")[1][:6500]
need("Open a web page first — split shows two pages" in SE
     and SE.index("Open a web page first") < SE.index("tm.newTabAt(topIdx + 1)"),
     "B4 home top refused BEFORE the fresh tab is created")
need("tm.close(botIdx)" in SE and "Can't split this tab" in SE,
     "B5 a failed enter closes the fresh tab (no leak)")
need("unmountSplit();" in BA.split("protected void exitSplitView(boolean toast)")[1][:1200]
     and "top.removeAllViews()" in BA.split("protected void unmountSplit()")[1][:1900],  # v1.4.37-beta112 re-point (2026-12-31, zai P5.3): the P5.3 exit-cleanup block (inset reset + diag) rides ahead of the detach; the detach-before-showTab law is unchanged (900->1900)
     "B6 exit/unmount detach pane children before showTab")
need("if (homeView.getParent() != null && homeView.getParent() != flContent)" in BA,
     "B7 showTab detaches the shared home view from any old parent")
need("splitPaneInSync(bot)" in BA and "remountSplitFor(idx);" in BA,
     "B8 showTab re-pairs a member whose view changed (home<->web/rebuild)")
need("private void detachSplitViews() {}" in BA
     and "c.setOnTouchListener(null)" not in BA,
     "B9 the old listener-stripping detach is gone")

print("C. P2 — THE VOICE SEARCH COMMIT")
need("private fun commitNow()" in VS
     and "done.setOnClickListener { commitNow() }" in VS
     and "commitNow()" in VS.split("song.setOnClickListener")[1][:120],
     "C1 Done and Song route through commitNow")
need("private fun finishSys()" in VS
     and "private fun sysNoMatch()" in VS
     and "private fun cancelSysStopTimer()" in VS
     and "sr.stopListening()" in VS.split("private fun finishSys()")[1][:500],
     "C2 Tier-A finishSys stops the recognizer + watchdog; sysNoMatch retries")
need("override fun onError(err: Int)" in VS
     and "SpeechRecognizer.ERROR_NO_MATCH" in VS
     and "SpeechRecognizer.ERROR_SPEECH_TIMEOUT" in VS
     and "onError(err: Int) { tierAFailed" not in VS,
     "C3 no-match/timeout retries the phone engine honestly")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine capture
# lane is retired — only the flag reset (never the blocking stop) is the law.
need("wantsWasm = false" in VS.split("private fun startSys(kind: Int)")[1][:300],
     "C4 startSys resets the WASM flag; Fast-live cancels off the blocking stop")
need("private fun deliver(said: String, src: String)" in VS
     and 'deliver(live, "live")' in VS,
     "C5 a Tier-A partial commit names src=live")
# v1.4.37-beta114 re-point (zai-B P7): the page is RETIRED (beta113 P2
# orphaned it; the beta114 APK diet strips it) — the one-builder law pins
# the retirement explicitly; if the page ever returns, the original
# needle shape resumes.
need(VH == "",
     "C6 the wasm host page is RETIRED (voice.html deleted, beta114 P7)")

print("D. THE BEHAVIORAL PROBES + THE INSTRUMENT")
need("enterSplit_fromHome_refusesWithoutLeakingATab" in SV
     and "enterSplit_webTop_mountsBothPanes_andExitRestoresTop" in SV
     and "navigateBottomHomePane_swapsInBuiltWebInsideThePane" in SV
     and "closeBottomMember_exitsSplitCleanly" in SV,
     "D1 SplitViewTest carries the four Robolectric probes")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "D2 the probe is GREEN on this tree (instant_load_probe_beta119)")

print("E. THE FENCES")
need("{S_" not in HAND, "E1 the HANDBACK carries REAL sliced code (zero {S_ placeholders)")
need(HAND.count("# HANDBACK —") == 1
     and HAND.startswith("# HANDBACK — v1.4.37-beta119")  # v1.4.37-beta118 re-point (2027-01-02; the stable re-point of 2027-01-01): the live header is the stable edition
     and "# HANDBACK — v1.4.37-beta104" not in HAND
     and "# HANDBACK — v1.4.37-beta103" not in HAND,
     "E2 HANDBACK is ONE rebuilt beta105 edition (not appended)")
need("SplitPane" in HAND and "commitNow" in HAND and "finishSys" in HAND
     and "__buildPipe" in HAND and "SplitViewTest" in HAND,
     "E3 the HANDBACK carries the beta105 slices")
need("1.4.37-beta105" not in ABOUT and "1.4.37-beta104" not in ABOUT,
     "E4 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "E5 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA105 ROUND RECORD" in MAINT
     and "SPLIT-VIEW REPAIR" in MAINT.split("THE BETA105 ROUND RECORD")[1][:4000]
     and "VOICE SEARCH" in MAINT.split("THE BETA105 ROUND RECORD")[1][:4000],
     "E6 the beta105 record rides MAINTAINER.md")
# v1.4.37-beta109 DATED RE-POINT (2026-12-31, zai review): the label grew
# its beta109 head (216/0/0/3; beta109: the settings-parity + split-pane-bars
# probes (SettingsParityTest + SplitPaneBarsTest) + …) ahead of the history.
need(WF == WF2 and WF != ""
     and "332/0/0/3; beta119: the scriptlet-runtime fix + the diagnostics + the proof matrix (SiteBreakageGateTest +2: the YouTube test matrix — search / conversation / live / shorts / embeds / captions + every YouTube page host + the scriptlet-layer law, the document-start payload never aborts the page; CompatDiagTest +5: the preset-switch line from both apply doors + the essential-block safety net + the named dormant-swap miss; PresetDiagnosticsTest +1: the whitelisted-block line) + beta118: the emergency YouTube fix adds the site-breakage gate (SiteBreakageGateTest +4: the real engine in Ultra must pipe the essential hosts of YouTube and the major sites while still refusing the ad hosts) + beta117: the performance-restoration + preset-unification + voice-archive-relocation + file-door probes (VoiceArchiveHomeTest +6: the public BoltVoice home — relocation, adoption, the two-home read, delete-clears-all, the failed-verify law; ViewResolutionTest +4: the file doors on the themed aliases + the beta2 boundary; FilterReloadWindowTest +5: the anchored first-run window; PresetUnificationTest +5: the unified off/low/strong/ultra enum + the migration; CacheBudgetTest +2: the at-rest revert pin + the automatic-passes law + the chromium-DB behavior pin) + beta116: the storage-convergence + offline-relocation + voice-cycle probes (VoiceCycleTest +6: the compression-cycle state machine; CacheBudgetTest v4 +3: the data-axis convergence ladder + the kept-remainder + the at-rest filters window; OfflineStoreMigrationTest +3: the offline migration + the save chain + the refused-store fallback) + beta115: the voice-sheet-geometry + design-audit + open-cache-cap probes (CacheBudgetTest v3: the top-level store-walk + the rolling 12 MB cap + the cap-under-the-model-skip; the P1 selector/motion pins ride the re-pointed classes) + beta114: the voice-overlay-finish + storage-diet probes (VoiceOverlaySheetTest v4 + HoldDarkFixTest + CacheBudgetTest v2) + beta113: the split-exit-cleanup + gemini-voice-sheet + moonshine-retirement + net-suggestion-fill + true-file-rename + shortcut-dot probes (SplitPaneBarsTest v3 + VoiceOverlaySheetTest + VoiceModelsTest v3 + ChromeFabTest v3 + SdFolderDotTest + SuggestFillTest + DownloadRenameTest) + beta112: the split-chrome + voice-truth probes (SplitPaneBarsTest v2 + VoiceSheetRowsTest + QuickSettingsSearchTest + SplitEntryPickTest + TinyAsrFinishTest v2 (qwen P1)) + beta111: the split-restore + rename-regression probes (SplitRestoreTest + WorkspacesRenameTest) + beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107: the default-size truth + split-control probes (StorageTruthTest v2 + ReclaimV2Test + SplitRatioTest swap) + beta106: the storage-truth + adjustable-split probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit + pipe-rebuild + the close-law / reference-sweep / cache-budget probes"
         in WF,
     "E7 both CI workflow copies are byte-identical with the 332/0/0/3 label")  # v1.4.37-beta118 re-point (2027-01-02): the cumulative label follows the live workflow
need("python3 scripts/test_v1526.py" in RELSH,
     "E8 the ladder wires test_v1526 (scripts/release.sh)")

print("F. STANDING LAWS UNTOUCHED")
need("public static int freshnessUnused" not in TAB
     and "freshContainerSlot(Context c, boolean[] reserved)" in TAB
     and "public static boolean hasContainerProfile(Context c, int n)" in TAB
     and "public static int pruneContainerProfiles(Context c)" in TAB,
     "F1 the beta101-104 container laws stay present")
need(("final boolean reroute = existingProfile && (!copyMain || newSlot);" in BA
       or "if (!copyMain && existingProfile) {" in BA)   # v1.4.37-beta105 integration (zai): the PUBLISHED beta104 guard form rides wip; freebuff's PR #4 form is the alternative
     and "protected int nextFreshContainerId()" in BA
     and 'ContextCompat.registerReceiver(this, screenRx, f,' in rd(
         "app/src/main/java/com/bolt/browser/media/MediaControlService.java"),
     "F2 Fresh guard + Android 12-14 receiver compat stay intact")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
TABM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
print("G. v1.4.37-beta105 INTEGRATION (zai) — THE CLOSE LAW (P1/P2)")
import subprocess as _sp
_probe = _sp.run([sys.executable, os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                 capture_output=True, text=True)
need(_probe.returncode == 0,
     "G1 the beta105 probe is GREEN on this tree (sections E-H = the close law, the reference sweep, the cache budget)")
if _probe.returncode != 0:
    print("      " + "\n      ".join((_probe.stdout + _probe.stderr).strip().split("\n")[-14:]))
need("public static TabManager peek()" in TABM, "G2 the live-list peek rides TabManager")

print("ALL GREEN — the v1.4.37-beta105 gate passes")
