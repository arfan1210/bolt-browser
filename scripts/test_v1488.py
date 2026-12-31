#!/usr/bin/env python3
"""test_v1488.py — the v1.4.37-beta67 gate (THE EFFICIENCY ROUND — the
per-page dark cascade dedup, the real-idle refill, the per-tab net tally,
the heavy parse off the launch path; rung #159, counted from the
run_gates extraction — 158 live before this round). The owner's 16:35
beta66 field log: Via 32 s, Bolt 51 s (still ~19 s behind); the per-nav
finish is ~1-2 s per page (comparable to Via) — the ~19 s cumulative gap
is the PER-PAGE OVERHEAD stacked across the day's sites: the dark
settle/watch/late-flip cascade re-arming on every SPA nav, the ~300 ms
WebView constructions landing in interactive gaps, the 0/0 net tally,
the 1.2 s EasyList parse riding launch.

THIS ROUND (MAINTAINER c45588c's brief, critically reviewed; the loop
law 9b5b3a4 governed: plan -> produce from sources -> review -> 3 clean
cycles before any push):
(A) T1 — THE E2 GATED-NATIVE-DARKENING BAKE-OFF WENT LAB-FIRST AND THE
    LAB SAID NO WITH EVIDENCE (playwright chromium-1200 = Chromium
    143.0.7499.4: the WebContentsForceDark engine family unreachable —
    every flag shape, http and data origins, headless and headed, read
    the untouched paint; the engine is an Android-WebView-only path in
    the modern tree). THE SWAP DID NOT SHIP (the brief's own law: lab+
    device prove clean or the fallback); the E1 filter engine stays THE
    engine (the beta40 opt-OUT stays the ONLY setAlgorithmicDarkening
    call). THE SHIPPED FALLBACK — THE SPA REPETITION-DEDUP: a repeat
    visit with a STABLE cached verdict applies the verdict DIRECTLY +
    ONE confirm probe (~500 ms); retired for stable hosts: the
    300/800/1500 watch probes, the 500 ms settle re-arm, the 2.5 s
    late-flip/heal re-arms; KEPT: the theme-watch observer, the pin's
    settle leg, the first-visit probe chain + settle + heal, the SPA
    re-decide; the flip gates keep their hysteresis at DOCUMENT rate.
(B) T2 — THE REAL-IDLE REFILL WINDOW: the last-touch instant stamped on
    DOWN and UP/CANCEL alike; no WebView construction within ~1200 ms of
    the last touch (the re-arm lands at exactly the remaining window);
    'web pool refill deferred=idle window=' once per burst.
(C) T3 — THE PER-TAB NET TALLY: the counters live ON THE TAB (keyed by
    the view's own tab; reset at the tab's own onPageStarted, counted
    at the tab's verdict sites, read at the tab's own finish — the
    rapid-switch 0/0 race dies by construction); the adult-block leg
    counts too.
(D) T4 — THE HEAVY PARSE OFF LAUNCH: the fast LIGHT CORE (the four
    light legs INCLUDING agmobile — the named ~480 ms core) publishes at
    launch, ONLY easylist defers; the heavy wave fires on FIRST-PAINT
    (FilterEngine.onFirstPaint from the commit door; the 45 s cap is the
    no-page backstop; the 10 s idle timer is retired for EVERY tier;
    the paint-before-schedule latch closes the race on both halves); the
    non-Fast LIGHT_WAVE_MAX split byte-identical.
(E) THE FROZEN SET: Fast-truth + EasyList-in-Fast (the parse SET
    unchanged — only the TIMING moved), the picker, the waive belt +
    crash-guard, the coalesce + preset fingerprint, the tunnel
    fast-path, the beta41/35/40 scheme laws, the beta56 verdict + beta65
    hysteresis + verdict heal (the first-visit paths byte-identical),
    the beta61 scroll envelope, the 3 MB APK law.
RED->GREEN (scripts/efficiency_probe_beta67.py): RED confirmed on the
pristine beta66 tree (tag v1.4.37-beta66, exit 1 by design) / GREEN
here (exit 0)."""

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
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")

print("A. T1 — THE E2 BAKE-OFF RECORD + THE SPA REPETITION-DEDUP")
need('e2Allowed = pe.darkEngineE2()' in TAB
     and '!nativeDarkVerdict(c, url)' in TAB,
     "the E2 swap ships GATED (beta70 re-point: the device-leg law — the "
     "debug toggle + the native-dark verdict gate; the lab's negative is "
     "honored BY the gate — the swap never ships BLIND, OFF keeps the "
     "E1 opt-out byte-identical, the filter engine owns every default "
     "page)")
need(os.path.exists(os.path.join(ROOT, "scripts/efficiency_lab_beta67.py")),
     "the E2 lab rides the tree (the bake-off's decision evidence — the "
     "structural negative, the engine family unreachable on the desktop "
     "chromium)")
need('THE SPA REPETITION-DEDUP' in BA and 'darkDedupLogged' in BA,
     "the dedup is the shipped T1 deliverable (the brief's named fallback)")
need('"dark dedup "' in BA and 'engine=filter' in BA,
     "the dedup line once per host per session (verdict + engine= — the "
     "E2 decision record rides the diag)")
need('THE NATIVE-DARK DEDUP' in BA,
     "the native-dark verdict applies DIRECTLY (the strip at the commit "
     "instant — no settle re-arm)")
need('THE LIGHT DEDUP' in BA and 'darkSheetWalkReassert' in BA,
     "the light arm: the sheet+walk re-assert in the confirm (the "
     "seed-guard's rare skip heals there — the loop's catch)")
need('darkWatchJs(), null' in BA,
     "the theme-watch observer KEPT (the chess.com corpse's killer — "
     "not on the skip list)")
need('darkLightSettleArm(view, host, ck);' in BA,
     "the pin's settle leg stays (byte-identical pin path)")
need('darkSpaProbeJs' in BA and 'dark spa-native' in BA,
     "the SPA re-decide stays whole (the beta26 zai law)")
dedup_branch = BA[BA.find('THE SPA REPETITION-DEDUP'):
                  BA.find('v1.4.18 — THE COMMIT BREADCRUMB')]
need('darkThemeWatchProbe' not in dedup_branch,
     "the cached branch arms NO 300/800/1500 watch probes (the skip list)")
need('}, 2500);' not in dedup_branch,
     "the cached branch arms NO 2.5 s heal/late-flip re-arm (the skip list)")
need('darkInvertNow(' in BA and '"dark late-flip-hold "' in BA
     and 'if (cachedForce && !darkReadHyst(' in BA,
     "the beta65 hysteresis stays whole inside darkInvertNow (the google "
     "juggle fix — the frozen law)")

print("B. T2 — THE REAL-IDLE REFILL WINDOW")
need('private static volatile long lastTouchAtMs = 0L;' in WP
     and 'IDLE_WINDOW_MS = 1200L' in WP,
     "the last-touch stamp + the ~1200 ms window (no construction within "
     "it of a touch — real idle, not touchLive=false)")
need('lastTouchAtMs = android.os.SystemClock.uptimeMillis();' in WP,
     "the stamp rides BOTH edges (DOWN arms it, UP/CANCEL re-arms it at "
     "the lift — the lift moment counts)")
need('"web pool refill deferred=idle window="' in WP,
     "the deferred=idle line (once per burst — the window's own evidence)")
need('"web pool refill deferred=touch rearm=500ms"' in WP,
     "the beta66 touchLive gate keeps its shape (the finger-down leg)")
need('if (touchLive) {' in WP and 'refillH.postDelayed(refillRun, 500L)' in WP,
     "the finger-down re-arm stays")
need('WebPool.noteTouchActive(true)' in BA
     and 'WebPool.noteTouchActive(false)' in BA,
     "BrowserActivity.dispatchTouchEvent feeds the latch (DOWN/UP+CANCEL)")
need('spikeLine(lastRefillMs, "pool")' in WP,
     "the pool's constructions stay measured (main spike= src=pool >32 ms)")
need('isTouchActive()' in TM and 'postDelayed(() ->' in TM,
     "the restore's posted merge keeps its own gate (the beta66 law)")

print("C. T3 — THE PER-TAB NET TALLY")
need('public int netBlocked = 0;' in TAB and 'netTallyMon' in TAB,
     "the counters live ON THE TAB (the 0/0 corpse's root removed)")
need('private void noteNetTally(WebView view, boolean blocked,' in BA,
     "the note is keyed by the view's own tab (IO-safe; beta74 "
     "re-point: the signature gained the tail-ring args — the "
     "per-tab law unchanged)")
need('netTallyBlocked = 0;' not in BA and 'netTallyBlocked' not in BA,
     "the activity-global counters are RETIRED")
need('noteNetTally(view, false,' in BA and 'noteNetTally(view, true,' in BA,
     "every verdict site counts per tab (allows + blocks; beta74 "
     "re-point: the 4-arg comma forms — the law unchanged)")
need(('noteNetTally(view, true, Fx.baseDomain(u.getHost()),'
      '\n                            request.isForMainFrame());'
      '\n                    return FilterEngine.blockedResponse();') in BA
     or 'noteNetTally(view, true,' in BA.split('isAdultHost')[2][:600]
     if 'isAdultHost' in BA else False,
     "the adult-host block leg counts (a refused request the tally "
     "never saw; beta74 re-point: the 4-arg comma form, the window "
     "re-anchored on the interceptor's own isAdultHost — the law "
     "unchanged)")
need('"net tally host="' in BA and '" bytesBlocked=" + (nb * 48L)' in BA,
     "the tally line at the perf-nav beat (the 48 KB/request estimate)")
need('Tab rt = tabOf(view);' in BA and 'rt.netBlocked' in BA,
     "the read is the FINISHING view's own tab's counters")
need('Tab rst = tabOf(view);' in BA and 'rst.netBlocked = 0;' in BA,
     "the reset is the STARTING view's own tab's counters")

print("D. T4 — THE HEAVY PARSE OFF THE LAUNCH PATH")
need('boolean fast = "fast".equals(preset(app));' not in FE,
     "the beta63 no-light-stage-for-fast exclusion is GONE (fast runs "
     "the light core at launch — the dated law replacement)")
need('!lightWarmStarted && !heavyWarmPending' in FE,
     "warmAsync stages the light load for EVERY tier (fast included)")
need('"easylist".equals(key)) return;' in FE,
     "under fast ONLY easylist defers from the light stage (the Fast-4 "
     "light core, agmobile included)")
need('text.length() > LIGHT_WAVE_MAX' in FE,
     "the non-Fast LIGHT_WAVE_MAX split stays byte-identical (frozen)")
need('public static void onFirstPaint(Context c)' in FE
     and 'firstPaintSeen = true;' in FE,
     "the firstPaint fire door (the latch ALWAYS sets — the paint-before-"
     "schedule race's first half)")
need('if (firstPaintSeen) {\n                heavyWarmTick.run();' in FE,
     "scheduleHeavyWarm fires at once when the paint already came (the "
     "race's second half — the loop's catch)")
need('postDelayed(heavyWarmTick, WAVE2_CAP_MS)' in FE,
     "the arm rides at the CAP (the no-page backstop); the 10 s idle "
     "timer is retired")
need('"filters heavy warm fire trigger="' in FE,
     "the fire line names the trigger (firstPaint|cap)")
need('FilterEngine.onFirstPaint(' in BA,
     "BrowserActivity's commit door fires the wave (the first real "
     "navigation's commit)")
need('if (!lightStage && presetHeavyWave(sPreset)) {' in FE,
     "the fast-truth catalog gate unchanged (catalog + custom OFF fast)")
need('presetScriptlets(String preset)' in FE
     and 'presetSheetBudget(String preset)' in FE,
     "the budget/scriptlet gates untouched")

print("E. THE FROZEN SET + THE VERSION PINS")
# beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET — the pinned literals moved INTO the set; the LAW unchanged (fast still carries EasyList from page 1)
need('"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"'
     in FE.split('String[] FAST_SET')[1].split('};')[0]
     and 'in(FAST_SET, key)' in FE,
     "Fast still carries EasyList in the parse SET (the beta66 law — "
     "only the TIMING moved: launch -> firstPaint; beta86: the SET)")
need('"antiafk", "peterlowe"' in FE.split('String[] FAST_SET')[1].split('};')[0]
     and '"agurltrack"' in FE.split('String[] FAST_SET')[1].split('};')[0],
     "the Fast-4 legs unchanged (beta86: the explicit FAST_SET)")
need('listsFingerprint' in FE and 'sb.append("preset=")' in FE,
     "the preset fingerprint + the unchanged-skip law stay")
need('tunnel fastpath=1' in BA,
     "the tunnel fast-path law (Fast) stays")
need('boolean cachedForce = false;' in BA
     and '"dark instant-seed "' in BA,
     "the beta65 hysteresis + the instant-seed line stay whole")
need('private static WebView spareAlt;' in WP and 'spareAltNight' in WP,
     "the two-scheme pool stays")
need('armDeferredRestore' in TM and 'bgRestorePending' in TM,
     "the deferred restore stays")
need('WebPool.prewarm(BoltApp.this)' in APP
     and '"startup webview api=removed"' in APP,
     "the beta66 startup revert stays whole (the api=removed line)")
need('versionCode 255' in GRADLE
     and 'versionName "1.4.37-beta108"' in GRADLE,
     "versionCode 255 / versionName 1.4.37-beta108")
need(CHG.find("## [1.4.37-beta67]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta67]") < CHG.find("## [1.4.37-beta66]"),
     "the About changelog order (beta67 at [0], beta66 slid to [1])")
need('test_v1488.py' in REL,
     "this gate is wired into release.sh (rung #159 — 158 live before)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/efficiency_probe_beta67.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "the efficiency probe is GREEN (the dedup + the per-tab tally + the "
     "idle window + the parse timing + the ad-probe)")

print()
if FAILS:
    print("test_v1488: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1488: ALL GREEN — the efficiency round (rung #159)")
