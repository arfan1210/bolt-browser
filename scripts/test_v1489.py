#!/usr/bin/env python3
"""test_v1489.py — the v1.4.37-beta68 gate (THE REAL-IMPACT MEASUREMENT
ROUND; rung #160, counted from the run_gates extraction — 159 live
before this round). The owner's 18:43 beta67 field log: Via ~30 s, Bolt
55 s. "There is a chance you can only detect when I tap for link to open
but not how long it took the resulting link to open and load up fully
including the ads filter, dark mode applied-removed-applied flashes etc.
Update the log too to be able to record these data to actually be able
to measure the real user impact." THE OWNER IS RIGHT — the standing
perf nav line measures WebView CALLBACKS, not tap->usable; the dark
tail, the flashes and the adblock phase are unmeasured. This round is
ADDITIVE DIAG ONLY (zero behavior change — the frozen set untouched by
construction; the gate pins the additive law itself).

T1 — THE 'ux nav' PER-NAV TIMELINE: 'ux nav host= src= tap=0 start=
commit= finish= dark= ready= flashes= blocked= allowed=' — every ms a
delta from the tap; the attribution ladder (link/typed/restore funnel
stamps, the fresh-DOWN tap leg on the active tab's own view, the honest
src=none for JS/redirect navs); the phase stamps at start/commit/
finish; the 15 dark-mutation stamps (the reversal law: a flash is a
family change returning to a seen family — an idempotent re-assert is
not a flash; the confirm touch covers the probe-only tail); the ready
poll (max(finish,last-dark)+~400 ms; the finish+2 s ready=timeout
fallback; the supersede force-emit); the summary keys uxReadyMed/
uxFlashMax/uxBlockedTot + DiagSummary.median.
T2 — THE RAW ADBLOCK-CONSULT TRUTH: 'net consult host= intercepts=
mainframe= sub= blocked= allowed=' — counted at the MAIN client's
shouldInterceptRequest ENTRY (before every early return), reset at the
tab's own start, emitted at finish beside the tally; the 3-way
discriminator (intercepts=0 = the SW-bypass class — the honest hooks
named in the CHANGELOG; >0 blocked=0 = the verdict path; >0 blocked>0
= healthy).
RED->GREEN (scripts/realimpact_probe_beta68.py): RED exit-1-by-design
on the pristine beta67 tree (the tap->usable path UNMEASURED) / GREEN
here."""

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
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
DS = rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")

print("A. T1 — THE UX-NAV TIMELINE (the per-tab fields + the line)")
need('public long uxTapAt = 0L;' in TAB
     and 'public int uxSrc = 0;' in TAB
     and 'public int uxFlashes = 0;' in TAB
     and 'public int uxEmitted = 0;' in TAB,
     "the timeline fields live ON THE TAB (the beta67 per-tab law — "
     "concurrent tabs never stomp each other's timelines)")
need('public long uxStartAt = 0L;' in TAB
     and 'public long uxCommitAt = 0L;' in TAB
     and 'public long uxFinishAt = 0L;' in TAB
     and 'public long uxDarkAt = 0L;' in TAB
     and 'public int uxDarkFam = 0;' in TAB,
     "the phase + family fields (start/commit/finish/dark + the "
     "reversal counter's own state)")
need('uxLastDownAt' in BA and 'uxTrigAt' in BA and 'uxTrigSrc' in BA
     and 'uxTrigView' in BA,
     "the attribution state (the DOWN stamp + the three funnel stamps)")
need('uxLastDownAt = android.os.SystemClock.uptimeMillis();' in BA,
     "the DOWN stamp rides dispatchTouchEvent (the user's clock)")
need('uxTrigSrc = 2;' in BA and 'uxTrigSrc = 3;' in BA
     and 'uxTrigSrc = 4;' in BA,
     "the LINK (shouldOverrideUrlLoading fall-through), TYPED (the "
     "omnibox loadInTab funnel) and RESTORE (the hist-rebuild door) "
     "stamps")
need('now2 - uxTrigAt <= 2500L' in BA
     and 'now2 - uxLastDownAt <= 1200L' in BA,
     "the attribution ladder windows (trigger <=2.5 s; tap <=1.2 s)")
need('at2 != null && at2.web == view' in BA,
     "src=tap requires the starting view IS the active tab's own (the "
     "prefetch-mislabel guard)")
need('if (rst.uxSrc == 0) rst.uxTapAt = 0L;' in BA,
     "src=none reads its deltas from the nav's own start (tap=0 "
     "start=0 — the tap-latency numbers never poisoned)")
need('"ux nav host="' in BA and '" src="' in BA and 'tap=0' in BA
     and '" start="' in BA and '" commit="' in BA and '" finish="' in BA
     and '" dark="' in BA and '" ready="' in BA and '" flashes="' in BA
     and '" blocked=" + nb' in BA and '" allowed=" + na' in BA,
     "the line's exact shape (the brief's own channel — every ms a "
     "delta from the tap)")
need('"(timeout" ' not in BA and '"timeout"' in BA,
     "ready=timeout marks the finish+2 s fallback (the literal)")

print("B. T1 — THE FLASH LAW + THE READY POLL")
need(BA.count('noteUxDark(') == 16,
     "16 noteUxDark occurrences (1 definition + 15 call sites — the "
     "whole mutation set: the force machine, the walk-reassert, the "
     "doc-start seed, the fs restore, the theme-watch, the settle-strip, "
     "the heal late-flip, the late-flip, the native-apply, the "
     "spa-native, the dedup strips x2, the native-site, the site "
     "dark-OFF clear, the fs strip)")
need('if (t.uxDarkFam == 2 && t.uxSeenA) t.uxFlashes++;' in BA
     and 'if (t.uxDarkFam == 1 && t.uxSeenS) t.uxFlashes++;' in BA,
     "THE REVERSAL LAW: a flash is a FAMILY CHANGE returning to a "
     "seen family — the idempotent re-assert (seed->force-apply of the "
     "same sheet) is NOT a flash (the loop's own catch, held in the "
     "law)")
need('private void uxDarkTouch(' in BA
     and BA.count('uxDarkTouch(') == 2,
     "the confirm touch (the native-dark dedup's agreeing ~500 ms probe "
     "extends the ready window without a mutation)")
need('private void uxPollReady(' in BA
     and 'base + 400L' in BA and 't.uxFinishAt + 2000L' in BA,
     "the ready poll: max(finish, last-dark) + ~400 ms; the fallback "
     "anchored at finish+2 s (an oscillating page reads its own name)")
need('if (oFinish > 0L && oEmitted == 0)' in BA
     and 'emitUxNavVals(rst, oTap' in BA,
     "the SUPERSEDE force-emit (a newer nav's start emits the "
     "un-emitted doc's timeout line from the pre-reset snapshot — no "
     "truth dies silently)")
need('Math.max(20L, wait)' in BA,
     "the poll re-posts at the earlier of the stability window and the "
     "deadline (bounded, always terminates)")
need('private void emitUxNav(' in BA
     and 'private void emitUxNavVals(' in BA
     and 'uxReadyVals' in BA,
     "the emission pair (the live path + the snapshot path) and the "
     "ready-samples list")

print("C. T1 — THE SUMMARY KEYS + THE MEDIAN")
need('"uxReadyMed"' in BA and '"uxFlashMax"' in BA
     and '"uxBlockedTot"' in BA,
     "the summary keys (median ready / max flashes / total blocked — "
     "the brief's own ask)")
need('public static Integer median(' in DS
     and 'Arrays.sort(samples)' in DS,
     "DiagSummary.median (sorted copy, the even middle averaged — PURE, "
     "gate-compiled)")
need('statMax("uxFlashMax", uxFlashes);' in BA
     and 'statAdd("uxBlockedTot", nb);' in BA,
     "the aggregates ride the standing stats (max/add at emission)")
need('uxReadyVals.size() > 256' in BA,
     "the samples cap (256, oldest dropped — a long session's bounded "
     "median)")

print("D. T2 — THE RAW CONSULT COUNTER")
need('public int netIntercepts = 0, netMain = 0, netSub = 0;' in TAB,
     "the consult counters live ON THE TAB (under the tally monitor — "
     "the IO-thread mutation law)")
need('ct.netIntercepts++' in BA and 'isForMainFrame()' in BA,
     "the counter at the METHOD ENTRY (before every early return — the "
     "raw truth of whether the renderer consults the app at all)")
need('rst.netIntercepts = 0;' in BA,
     "the reset at the tab's own onPageStarted (beside the tally — "
     "per page)")
need('"net consult host="' in BA and '" intercepts="' in BA
     and '" mainframe="' in BA and '" sub="' in BA,
     "the consult line (the 0/0-vs-bypass discriminator's own truth)")
need('1 RED (beta67)' in rd("scripts/realimpact_probe_beta68.py"),
     "the probe carries the RED legs (the beta67 tree's unmeasured "
     "path named leg by leg — exit 1 by design)")

print("E. THE ADDITIVE LAW (zero behavior change — the round's own law)")
import re
need(len(re.findall(r'evaluateJavascript\(\s*MediaHook\.darkStripJs\(\)', BA)) == 9,
     "the strip-decision evals are UNCHANGED in count (9 — every "
     "decision site byte-identical; the stamps only observe)")
need('if (carriesBody) return null;' in BA,
     "the body-carrier law untouched (the frozen set)")
need('if (request.isForMainFrame()) ct.netMain++;' in BA
     and 'ct.netMain++;\n                        else ct.netSub++;' in BA,
     "the counter block returns NOTHING (a pure stamp — no early "
     "return added)")
need('"dark dedup "' in BA and 'darkDedupLogged' in BA,
     "the beta67 dedup stays whole (the frozen set — the round touches "
     "no verdict)")
need('e2Allowed = pe.darkEngineE2()' in TAB
     and '!nativeDarkVerdict(c, url)' in TAB,
     "the E2 swap ships GATED (beta70 re-point: the device-leg law — "
     "the debug toggle + the native-dark verdict gate; OFF keeps the "
     "byte-identical E1 opt-out — the desktop lab could never prove it "
     "blind, the beta67 record stands honored)")

print("F. THE FROZEN SET (spot pins) + THE VERSION PINS")
# beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
need('"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"' in FE and 'in(FAST_SET, key)' in FE,
     "Fast still carries EasyList (beta66)")
need('listsFingerprint' in FE and 'sb.append("preset=")' in FE,
     "the preset fingerprint + the unchanged-skip law stay")
need('tunnel fastpath=1' in BA,
     "the tunnel fast-path law (Fast) stays")
need('private static WebView spareAlt;' in WP,
     "the two-scheme pool stays")
need('"startup webview api=removed"' in APP,
     "the beta66 startup revert stays whole")
need('versionCode 252' in GRADLE
     and 'versionName "1.4.37-beta105"' in GRADLE,
     "versionCode 252 / versionName 1.4.37-beta105")
need(CHG.find("## [1.4.37-beta68]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta68]") < CHG.find("## [1.4.37-beta67]"),
     "the About changelog order (beta68 at [0], beta67 slid to [1])")
need('test_v1489.py' in REL,
     "this gate is wired into release.sh (rung #160 — 159 live before)")

print("G. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/realimpact_probe_beta68.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "the realimpact probe is GREEN (the timeline + the flash law + "
     "the ready poll + the consult truth)")

print()
if FAILS:
    print("test_v1489: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1489: ALL GREEN — the real-impact measurement round "
      "(rung #160)")
