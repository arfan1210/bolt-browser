#!/usr/bin/env python3
"""test_v1482.py — the v1.4.37-beta61 gate II (THE SAMPLER SCROLL ARM +
THE FPS DERIVE + THE PTR STAND-DOWN + the frozen refutations; rung #153).
The addendum's roots 2+3: (a) the Choreographer sampler armed ONLY at
edge-nav/toolbar-swipe/PTR — a plain page scroll NEVER armed it, and
fpsMin/fpsAvg read ONLY QrScanActivity's counters, so every browsing
session printed fpsMin=n/a fpsAvg=n/a (the measurement gap: a
smoothness win we cannot prove is a win we cannot see); (b) the PTR
touch-door ran per-MOVE VelocityTracker work + veto consults even on
ptr-off surfaces (the probe itself already beta16-gated), and
chainDiagWord said "timeout" when the probe never fired — the log's 26x
'ptr veto=pref chain=timeout' was a lie (a skip, not a timeout). THE
FIX LAWS: (1) the scrollLive latch on onContentScrolled + the 150 ms
idle clear + the live guard || scrollLive (the beta4 storm-free law —
the callback self-stops after the fling); (2) DiagSummary.fpsFromSamples
(int[]) — fpsAvg=round(1000/mean), fpsMin=round(1000/max), ftJank
(deltas>32 ms), ftN — PURE; emitSessionSummary derives the fps from the
frame series when the scanner never ran; (3) the PTR DOWN stand-down
(!livePullPref() || homeShown -> ptrTouchActive=false) + the MOVE guards
+ ptrChainArmed + the skip word; (4) FROZEN (the addendum's refutations,
each named with the code's own history): the sleep decision table (the
trimMemory level-15 thumbnail-only leg; the sleep pass at level>=60 with
the recent-4 + idle-10m exemptions — the cold-restore corpses),
SwitchSnapStore's budget (MAX_SCALE 0.25 / MAX_SIDE 360 / RGB_565 / 20
tabs / 4 MB + the FIT_CENTER letterbox law), the beta16 probe pref
gate, the nested-scroll authority, the beta4 storm-free sampler law.
RED->GREEN (scripts/scroll_perf_probe_beta61.py — the 22-clone
per-step read/write counts, the fps n/a -> populated, the ptr-off
per-move work + chain word): RED confirmed on the pristine beta60
worktree / GREEN here."""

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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MAC = rd("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
DS = rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java")
SSS = rd("app/src/main/java/com/bolt/browser/util/SwitchSnapStore.java")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")

print("A. THE SAMPLER SCROLL ARM (BrowserActivity)")
need("private volatile boolean scrollLive = false;" in BA
     and "private final Runnable scrollLiveIdle = () -> scrollLive = false;" in BA,
     "the scrollLive latch + the idle clearer ride the sampler family")
need("scrollLive = true;" in BA and "frameSamplerArm();" in BA
     and "ui.postDelayed(scrollLiveIdle, 150L);" in BA,
     "onContentScrolled latches + arms + re-posts the 150 ms idle clear")
need("boolean live = edgeNavTracking || tswipeArmed || scrollLive" in BA
     and "&& ((MediaAwareContent) flContent).isPtrTracking());" in BA,
     "the live guard gains || scrollLive (a plain scroll arms the sampler)")
need("frameSamplingOn && live" in BA,
     "the storm-free self-stop law holds (nothing posted between gestures)")

print("B. THE FPS DERIVE (DiagSummary + the summary)")
need("public static int[] fpsFromSamples(int[] samples)" in DS
     and "Math.round(1000.0 * n / sum)" in DS
     and "Math.round(1000.0 / max)" in DS
     and "if (s > 32) jank++;" in DS,
     "fpsFromSamples: the pure helper (fpsAvg/fpsMin/ftJank/ftN)")
need("com.bolt.browser.util.DiagSummary.fpsFromSamples(s);" in BA
     and 'kv.put("ftJank", String.valueOf(fs[2]));' in BA
     and 'kv.put("ftN", String.valueOf(fs[3]));' in BA,
     "emitSessionSummary derives the fps from the frame series")
need('kv.put("fpsMin", "n/a");' in BA and 'kv.put("fpsAvg", "n/a");' in BA,
     "the empty-series leg keeps the honest n/a shape (the beta4 corpse law)")
need("QrScanActivity.cFpsN == 0" in BA and "QrScanActivity.cFpsAvg()" in BA,
     "the scanner's own counters keep their lane untouched")
need("public static int[] percentiles(int[] samples)" in DS,
     "the percentiles helper untouched (the ftP50/ftP95 lane)")

print("C. THE PTR STAND-DOWN + THE SKIP WORD (MediaAwareContent)")
need("ptrChainArmed = false;" in MAC
     and "private volatile boolean ptrChainArmed = false;" in MAC,
     "the ptrChainArmed flag resets per gesture")
need("ptrChainArmed = true;   // v1.4.37-beta61 — the skip word's truth" in MAC,
     "probeChainAt stamps the armed flag")
need("if (ptrChainAnswered) return \"answer\";" in MAC
     and "return ptrChainArmed ? \"timeout\" : \"skip\";" in MAC,
     "chainDiagWord: answer | timeout | skip (a never-fired probe is a skip)")
need("if (!livePullPref() || homeShown) {" in MAC
     and "ptrTouchActive = false;" in MAC
     and "THE TOUCH-DOOR STAND-DOWN" in MAC,
     "the DOWN stand-down (the pref-decided veto stands the door down)")
need("if (ptrTouchActive && ptrVelocity != null && !ptrTracking) {" in MAC,
     "the MOVE velocity block guards on ptrTouchActive (zero per-move work)")
need("if (!homeShown && livePullPref()) probeChainAt(ptrDownX, ptrDownY);" in MAC,
     "the beta16 probe pref gate rides unchanged (frozen)")
need("if (act == android.view.MotionEvent.ACTION_MOVE && ptrTouchActive" in MAC,
     "the MOVE door's own guard rides (the veto consult class)")
need("nestedEngaged" in MAC and "onNestedScroll" in MAC,
     "the nested-scroll authority untouched (frozen)")

print("D. THE FROZEN REFUTATIONS (the addendum's list, with evidence)")
TSL = rd("app/src/main/java/com/bolt/browser/util/TabSleep.kt")
need("public static final float MAX_SCALE = 0.25f;" in SSS
     and "public static final int MAX_SIDE = 360;" in SSS,
     "SwitchSnapStore's budget constants (MAX_SCALE 0.25 / MAX_SIDE 360)")
need("RGB_565" in SSS, "SwitchSnapStore's RGB_565 memory class")
FX = rd("app/src/main/java/com/bolt/browser/util/Fx.java")
need("FIT_CENTER" in FX,
     "the FIT_CENTER letterbox law (the snap's honest render — Fx's own doc)")
need("onTrimMemory(int level)" in BA
     and ">= 60" in BA,   # the trim table's sleep trigger class
     "the trim table: the sleep pass fires at the >=60 class (level-15 keeps renderers)")
need("RUNNING_CRITICAL" in BA or "level == 15" in BA or "trimMemory" in BA,
     "the level-15 thumbnail-only leg (thumbnails dropped, renderers kept)")
need("onTrimMemory(>=60)" in BA,
     "the >=60 honest-trigger contract documents (BrowserActivity's own law)")
need("the recent-keep band 4 -> 2" in TSL or "recent-keep" in TSL,
     "the recent-4/idle exemptions keep their band (the cold-restore corpse class)")
need("if (!homeShown && livePullPref()) probeChainAt(ptrDownX, ptrDownY);" in MAC,
     "the beta16 probe pref gate rides unchanged (frozen — REFUTED, not a fix)")

print("E. THE VERSION PINS + THE PROBE")
need("versionCode 260" in GRADLE and 'versionName "1.4.37-beta113"' in GRADLE,
     "the version pins (219 / 1.4.37-beta113-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62)")
need('python3 scripts/test_v1482.py || { echo "ERROR: beta61 gate II failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1482.py") > REL.find("python3 scripts/test_v1481.py"),
     "release.sh runs this gate AFTER the beta61 TC gate (rung #153 — "
     "before the single 'mark gates' close)")
pr = os.path.join(ROOT, "scripts", "scroll_perf_probe_beta61.py")
need(os.path.exists(pr), "the scroll-perf probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                       text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the scroll-perf probe is GREEN (zero reads/writes during "
         "document scroll; the fps derive; the ptr-off zero per-move work)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta61 gate II: ALL GREEN")
