#!/usr/bin/env python3
"""instant_load_probe_beta105.py — v1.4.37-beta105 (Round 4 HOTFIX 14:
THE SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta104 tree (251 / 1.4.37-beta104:
split reads the never-set Tab.homeView, Done/Song on Tier A close the
card, voice.html keeps a rejected pipe promise, no SplitViewTest) /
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
VS = rd_opt("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
VH = rd_opt("app/src/main/assets/voice.html")
SV = rd_opt("app/src/test/java/com/bolt/browser/ui/SplitViewTest.java")

print("A. the version")
need("versionCode 252" in GRADLE
     and 'versionName "1.4.37-beta105"' in GRADLE,
     "A1 build.gradle 252 / 1.4.37-beta105")
need("## [1.4.37-beta105]" in CHANGELOG,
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
     and "capture?.cancel()" in VS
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

print()
if FAILS:
    print("RED %d — the beta105 laws are absent (pristine beta104 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta105 probe passes on this tree")
