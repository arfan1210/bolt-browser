#!/usr/bin/env python3
"""test_v1496.py — the v1.4.37-beta75 gate (THE EDGE-NAV TAP FIX + THE
REDIRECT-BAR CONSOLIDATION + THE PRECONNECT PROBE; rung #167, counted
from the run_gates extraction — 166 live before this round). The
brain's beta75 brief (MAINTAINER b6abf28): the owner's beta74 field
log ANCHORED the touch dispatch drop — 'touch drop host=qwen.ai kb=0
load=done renderer=idle clickable=1 fling=0 pon=0 downToClick=-1' x3
paired with 'edgeNav down=1 side=left x=33 band=37' = the edgeNav
OnTouchListener (BrowserActivity L3248-3278) RETURNED TRACKING (TRUE)
on every ACTION_DOWN within the 22dp/~37px band, CONSUMING edge-band
taps so the WebView never saw the DOWN; the DOUBLE-LOAD is the
redirect/restore chain (qwen auth, youtube www->m — NOT a Bolt
reload); the perf tail is the page's OWN CDN resources
(hscicdn/alicdn/gstatic) + the main HTML server response —
network-bound, NOT ads.

T1 — THE EDGE-NAV OBSERVE-ON-DOWN / INTERCEPT-ON-MOVE LAW (the
headline): the overlay's touch consumption is RETIRED (a plain View
never consumes — the tap falls through and CLICKS first try); the
activity-level observer (edgeNavObserveDown — the z-faithful
edgeNavOwnsPoint arm gate + the selection-actionMode veto + the
down=/arm= diag lines byte-shaped) lets the DOWN fall through; only a
horizontal MOVE past slop (dx>14dp, dx>dy*1.5) pushes a synthetic
ACTION_CANCEL through super.dispatchTouchEvent (aborting the WebView's
pending click/scroll — the toolbar-swipe's own pattern) and owns the
swipe to the UP (EdgeNav.decide commits back/forward; the
haptic/spring/counters/commit-diag kept).

T2 — THE REDIRECT-BAR CONSOLIDATION (one bar per user tap): the
redirect-hop detector at the nav reset (src none|link + within ~6 s of
the previous hop's start-or-commit + NO user DOWN between the hops +
the same base domain OR an auth-shaped URL — the AUTH-HOLD law's own
classifiers) flags the doc (Tab.uxBarHop); the two show sites
(onPageStarted + onProgressChanged) skip ONLY the GONE->VISIBLE
re-show when the hop is flagged and the indicator is currently hidden
(barVisualHidden — the Volt sparkline on Volt); the per-hop
MEASUREMENT lines stay honest — only the visual consolidates.

T3 — THE PRECONNECT PROBE (Via parity; NO blocking change): the SERP's
own top-5 external hosts warm at the search commit
(Profile.preconnect, zero page bytes, the engine leg's own feature
gate + session dedupe) + the 'spec preconnect serp/hit' lines — the
ux-nav tap->commit deltas carry the proof.

RED->GREEN (scripts/instant_load_probe_beta75.py): RED exit-1-by-
design on the pristine beta74 worktree (the tag v1.4.37-beta74; the
transcript scripts/v1437b34/red_instant_load_probe.txt) / GREEN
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
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
REL = rd("scripts/release.sh")
CH = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
GRADLE = rd("app/build.gradle")
REDTXT = rd("scripts/v1437b34/red_instant_load_probe.txt")

print("A. T1 — THE EDGE-NAV OBSERVE-ON-DOWN / INTERCEPT-ON-MOVE LAW")
need("edgeNavView = new View(this);" in BA,
     "THE PLAIN OVERLAY: the touch-consuming anonymous OnTouchListener "
     "RETIRED — the overlay is the exclusion-rects host only; a plain View "
     "never consumes, the WebView beneath receives the touch")
need("edgeNavView = new View(this) {" not in BA
     and "return tracking;" not in BA,
     "the OLD DOWN-CONSUMER is GONE (the class that returned TRACKING on "
     "every in-band DOWN — the pon=0 dispatch-drop root, L3248-3278)")
need("private boolean edgeNavObserveDown(android.view.MotionEvent e)" in BA
     and "edgeNavTracking = edgeNavObserveDown(e);" in BA,
     "THE OBSERVER: the activity-level DOWN leg — arms the gesture state, "
     "FALLS THROUGH (the DOWN is never consumed, the tap clicks first try)")
need("private boolean edgeNavOwnsPoint(android.view.MotionEvent e)" in BA
     and "an overlay above owns this point" in BA,
     "THE Z-FAITHFUL HIT TEST: arms only where the old overlay was "
     "hit-tested — no view above it in flRoot contains the point; "
     "chrome/FAB/sheets keep their touches exactly as before")
need("((BoltWeb) ct.web).actionModeActive" in BA,
     "the selection-actionMode arm veto KEPT (the beta2 P5 law)")
need('"edgeNav down=1 side=" + side' in BA
     and '"edgeNav arm=1 door=bolt side="' in BA
     and '"edgeNav commit=" + (go' in BA,
     "the down=/arm=/commit diag lines keep their exact shapes")
need(BA.count("super.dispatchTouchEvent(c);") == 2,
     "THE INTERCEPT: the synthetic ACTION_CANCEL pushed through "
     "super.dispatchTouchEvent — the toolbar-swipe's own + the edgeNav's "
     "own — aborts the WebView's pending click/scroll")
need("Math.abs(dx) > Fx.dp(this, 14)" in BA
     and "Math.abs(dx) > Math.abs(dy) * 1.5f" in BA,
     "the old overlay's own slop (dx>14dp AND dx>dy*1.5) — the interception "
     "gate; a plain tap NEVER qualifies")
need("edgeSlide(dx);" in BA
     and "showEdgeIndicator(enLeftEdge, dx);" in BA
     and "edgeSpringBack(go);" in BA,
     "the peek/indicator/spring machinery rides the new site")
need("BrowserActivity.this, et.web, 1)" in BA,
     "the forward leg (HistoryNav.step) rides the new UP body")
need("boolean live = edgeNavTracking || tswipeArmed || scrollLive" in BA,
     "edgeNavTracking stays the armed flag the sampler's live guard reads")

print("B. T2 — THE REDIRECT-BAR CONSOLIDATION (one bar per user tap)")
need("public boolean uxBarHop = false;" in TAB,
     "THE HOP FLAG on Tab (per-document; reset at the nav)")
need("boolean srcOk = rst.uxSrc == 0 || rst.uxSrc == 2;" in BA,
     "gate (a): the hop's own src is none or link — a tap/typed/restore "
     "nav NEVER consolidates")
need("<= 6000L;" in BA
     and "nowH - Math.max(oStart," in BA,
     "gate (b): the chain window — within ~6 s of the previous hop's "
     "start-or-commit (the qwen auth chain's 4.65 s rides)")
need("uxLastDownAt <= oStart" in BA,
     "gate (c): NO user DOWN between the hops (a fresh tap is a NEW "
     "logical load)")
need("pb.equals(nb)" in BA
     and "Tab.isAuthRequestUrl(newU)" in BA
     and "Tab.isAuthResponseUrl(newU)" in BA,
     "gate (d): the host family — the same base domain (www->m) OR an "
     "auth-shaped URL (the AUTH-HOLD law's own classifiers)")
need("rst.uxBarHop = srcOk && windowOk && noUserDown" in BA,
     "THE VERDICT: all four gates required together")
need("if (!(t != null && t.uxBarHop && barVisualHidden())" in BA
     and "&& !(t != null && t.uxBarAt != 0L)) {" in BA,
     "beta79 re-point (2026-12-25): the onPageStarted show-site gate — "
     "the flagged hop still skips ONLY the GONE->VISIBLE re-show (the "
     "gate's first clause, byte-identical); the beta79 COMPLETED-BAR "
     "guard rides the second clause (uxBarAt != 0 — the subresource "
     "re-show after the usable completion is dead)")
need("if (!(bt != null && bt.uxBarHop && barVisualHidden())" in BA
     and "&& !(bt != null && bt.uxBarAt != 0L)) {" in BA,
     "beta79 re-point (2026-12-25): the onProgressChanged show-site gate — "
     "the same GONE->VISIBLE rule (a showing bar keeps updating — one "
     "continuous indicator) + the completed-bar guard's second clause")
need("private boolean barVisualHidden()" in BA
     and "vSpark == null || vSpark.getVisibility() != View.VISIBLE" in BA,
     "barVisualHidden (Volt reads the sparkline, the classic strip "
     "otherwise)")
need("completeLoadBar(t, w, \"usable\")" in BA,
     "the per-hop MEASUREMENT lines stay honest (completeLoadBar still "
     "emits per doc — only the visual consolidates)")

print("C. T3 — THE PRECONNECT PROBE (Via parity; NO blocking change)")
need("private void specPreconnectSerp(WebView view, String url)" in BA,
     "THE SERP LEG: the search-results preconnect method")
need("private final java.util.HashSet<String> specPreconnectedBases =" in BA,
     "the bases set (the hit test's own index)")
need("spec preconnect serp top=" in BA
     and "hosts=" + '" + android.text.TextUtils.join(",", bases)' in BA,
     "THE SERP LINE: 'spec preconnect serp top=<n> hosts=<bases>' (base "
     "domains only — the no-secret-diag law)")
need("spec preconnect hit host=" in BA
     and "specPreconnectedBases.contains(hb)" in BA,
     "THE HIT LINE: 'spec preconnect hit host=<base>' on a tap/link nav "
     "to a warmed base")
need("if(h.indexOf('/url?')===0)" in BA
     and "h.match(/[?&]q=([^&]+)/)" in BA,
     "the /url?q= redirect form decoded in the extraction")
need('"spec preconnect host=" + origin' in BA
     and '"spec preconnect skip reason=feature"' in BA,
     "the beta65 engine leg stays byte-identical (the frozen spec leg)")

print("D. THE FROZEN SET (the round touched NOTHING else)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in PR,
     "the E2 default stays ON (the beta72 promotion — 'do NOT touch it' "
     "honored again)")
need('"dark e2 host=" + host + " engine=algdark"' in BA,
     "the E2 per-host diag line stays")
need('String pageHost = Fx.hostOf(' in BA
     and "tabOf(view)" in BA,
     "the beta69 consult fix stays (the tab-derived pageHost)")
need("adprobe blocked=" in FE,
     "the ad-probe stays")
need("if (t.uxStartAt <= 0L) return;         // beta71: anchor at START"
     in BA,
     "the beta71 watchdog bar stays")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L"
     in BA,
     "the unclamped measurement layer stays")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix retirement stays")
need("private void touchDropRepair(long myDown)" in BA
     and "window.__boltTD" in BA
     and '"touch repair kb-click host=" + tdropHost' in BA,
     "the beta74 keyboard-open click fix stays byte-identical")
need("window.__boltClickN=0;window.__boltClickAt=0;"
     in MH
     and "window.__boltPon=0;window.__boltPonAt=0;" in MH
     and MH.count("window.__boltPon++") == 2,
     "the beta73 click-registration counter stays")
need("public final java.util.ArrayDeque<String> netTailRing =" in TAB
     and '"ux tail host=" + host' in BA,
     "the beta74 tail-request breakdown stays")

print("E. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need("versionCode 257" in GRADLE
     and 'versionName "1.4.37-beta110"' in GRADLE,
     "build.gradle: versionCode 257 / versionName 1.4.37-beta110")
need(CH.find("## [1.4.37-beta75]") < CH.find("## [1.4.37-beta74]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CH.find("## [1.4.37-beta74]") < CH.find("## [1.4.37-beta73]"),
     "the About changelog order (beta75 at [0], beta74 slid to [1], "
     "beta73 to [2])")
need("test_v1496.py" in REL,
     "this gate is wired into release.sh (rung #167 — 166 live before)")
need(os.path.isfile(os.path.join(ROOT,
        "scripts/v1437b34/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b34/)")
need("FAILURE(S)" in REDTXT and "exit=1" in REDTXT,
     "the RED run failed-by-design on the pristine beta74 tree (the count "
     "from the transcript, never prose)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta76 re-point (2026-12-25): the hanging-resource probe is GREEN "
     "here (the loadslow sim + the adnet classifier + the coverage "
     "policy + the grace table + the input-arrival 2x2 + the pinch "
     "mapping — the beta76 instrument carries the round's truth; the "
     "beta75 probe RETIRES behind it, the standing convention; RED was "
     "13 failures on the pristine beta75 tree — the transcript rides "
     "scripts/v1437b35/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1496: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1496: ALL GREEN — THE EDGE-NAV TAP FIX (the plain overlay + "
      "the observer + the intercept) + THE REDIRECT-BAR CONSOLIDATION "
      "(the detector + the two-site gate) + THE PRECONNECT PROBE (the "
      "SERP leg + the hit line) — rung #167")
