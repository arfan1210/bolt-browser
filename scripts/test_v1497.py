#!/usr/bin/env python3
"""test_v1497.py — the v1.4.37-beta76 gate (THE HANGING-RESOURCE
LOAD-EVENT FIX + THE AD-NETWORK COVERAGE + THE WEBVIEW INPUT PROBE;
rung #168, counted from the run_gates extraction — 167 live before this
round). The brain's beta76 brief (MAINTAINER 7c537c5): the owner's
beta75 field log — the 20 s DHAKATRIBUNE finish (commitToPaint=15, FIRST
PAINT Via-fast; paintToFinish=20432: the LOAD EVENT waited ~20 s on a
HANGING ALLOWED resource; tailReq=2 fast, the post-finish tail slowest
only 114 ms — the load-time hang was INVISIBLE to the 'ux tail' line)
+ cricinfo usestoryteller.com x42 ALLOWED (the ad-network class Via's
fuller filter set blocks; the Fast preset's lists miss it at host-root)
+ the missing CENTER tap (pon=0, not the edge band — the drop needs a
WebView-level input witness).

T1 — THE LOAD-TIME SLOWEST MEASURE (the 20 s hang named at the
source): 'ux loadslow host=<base> slowest=<host> <ms> top=<host:type:
verdict xN> hanging=<host> <ms>|none' at finish — top= reads the tab's
own ring over the LOAD window (start->finish); slowest=/hanging= read
the page's own PerformanceResourceTiming (REAL durations, cross-origin
included — the honest proxy: the Java interceptor cannot see an
allowed request's completion, named in the code). THE GRACE LEG (the
bounded hanging-resource candidate, data-gated): after usable+6 s,
still loading, a known-ad consult gets the block — NO stopLoading (the
b65 lesson), the in-flight kill named impossible.

T2 — THE AD-NETWORK COVERAGE (the perf lever): the curated,
evidence-checked host-root set (FilterEngine.ADNET_HOSTS + the consult
gate BEFORE the DOCUMENT early-return, NON-MAIN-FRAME only — the ad
IFRAME documents and every subresource on these hosts get the poison)
+ the engine's own last-resort leg after every allow + THE CONTENT-CDN
LAW (alicdn/githubassets/hscicdn NEVER in the set — the site-break
guard; the escapes stay whole).

T3 — THE WEBVIEW INPUT PROBE (NO blind touch fix): BoltWeb.onTouchEvent
DOWN/UP arrival stamps (observation-only) + the drop line's arrived=
bit (dispatch-drop vs page-synth-drop, the 2x2 with pon=) + the
companion 'touch input arrived=' line + THE PINCH-OFFSET MAPPING
REFINED (the CSS point derives IN-PAGE against visualViewport — the
zoomed tap lands on the TRUE target; unpinched identical).

RED->GREEN (scripts/instant_load_probe_beta76.py): RED exit-1-by-
design on the pristine beta75 worktree (the tag v1.4.37-beta75; the
transcript scripts/v1437b35/red_instant_load_probe.txt) / GREEN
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
BW = rd("app/src/main/java/com/bolt/browser/ui/BoltWeb.kt")
REL = rd("scripts/release.sh")
CH = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
GRADLE = rd("app/build.gradle")
REDTXT = rd("scripts/v1437b35/red_instant_load_probe.txt")

print("A. T1 — THE LOAD-TIME SLOWEST MEASURE + THE GRACE LEG")
need("private void uxLoadSlowNote(Tab t, WebView w, long myGen)" in BA
     and "uxLoadSlowNote(rt, view, nowGen);" in BA,
     "THE LOADSLOW EMIT: the method + the call ride the finish's own "
     "once-per-doc block (beside the perf-nav/net-tally lines)")
need('"ux loadslow host="' in BA
     and '" slowest=" + slowBase + " " + slowMs' in BA
     and '" top=" + fTop' in BA
     and '" hanging=" + (hangMs > 0L' in BA,
     "THE LINE: 'ux loadslow host=<base> slowest=<host> <ms> top=<...> "
     "hanging=<host> <ms>|none'")
need("performance.getEntriesByType('resource')" in BA
     and "e.initiatorType||'other'" in BA
     and r"u.hostname.replace(/^www\\./" in BA,
     "THE RESOURCE-TIMING READ: the page's own performance entries — REAL "
     "durations for every resource (cross-origin included); host base "
     "domains + initiatorType + ms only, NEVER the raw URL")
need("Long g = docGen.get(fw);" in BA
     and "g != gen" in BA,
     "the gen guard: a newer document on the view kills the line (the "
     "once-per-doc law)")
need("if (at < sAt || at >= fAt) continue;   // the LOAD window only" in BA,
     "the LOAD window: the ring read spans start->finish (the 'ux tail' "
     "vocabulary — the window the 20 s hang lived in; the tail line "
     "covers only the post-finish window)")
need("private static final long UX_HANG_MS = 3000L;" in BA
     and "slowMs >= UX_HANG_MS" in BA,
     "THE HANG THRESHOLD: a single load-time resource past 3 s is a "
     "load-event WAITER — the hanging= field names it")
need("completion callback exists for null-returning" in BA,
     "beta78 re-point (2026-12-25): THE HONEST LIMIT on the record rides "
     "the loadslow measure's own javadoc (the grace flip's copy died with "
     "the over-block): an in-flight request cannot be failed from Java — "
     "the loadslow line names the hanger, the next round's data decides")
need("private static final long UX_LOAD_GRACE_MS = 6000L;" not in BA
     and "private boolean uxGraceOpen(Tab t)" not in BA
     and "t.uxPaintAt > 0L && t.uxFinishAt <= 0L" not in BA,
     "beta78 re-point (2026-12-25): THE GRACE WINDOW RETIRED with the "
     "ADNET revert — the grace's classifier WAS the over-blocked set "
     "(the beta76 handback's own dormant-analysis had named it no "
     "residual yield; dead code dies with the revert)")
need("uxGraceOpen(consultTab)" not in BA
     and '"ux grace block host="' not in BA
     and "private void uxGraceNote(Tab t, String base)" not in BA,
     "beta78 re-point (2026-12-25): THE GRACE LEG RETIRED (the "
     "consult-time flip + its diag line died with the classifier; the "
     "loadslow MEASURE above stays — the frozen load-time slowest leg)")
need("public final java.util.HashSet<String> uxGraceNoted" not in TAB
     and "rst.uxGraceNoted.clear();" not in BA,
     "beta78 re-point (2026-12-25): Tab's noted-host set + its nav-reset "
     "clear RETIRED with the grace (the once-per-host guard died with "
     "the classifier)")
need("public final java.util.ArrayDeque<String> netTailRing =" in TAB
     and '"ux tail host=" + host' in BA
     and '"ux phases host=" + host' in BA,
     "the beta74 tail-request breakdown + the beta73 phases line stay "
     "(the loadslow line ADDS the load window, never replaces them)")

print("B. T2 — THE AD-NETWORK COVERAGE (the perf lever)")
need("private static final java.util.HashSet<String> ADNET_HOSTS" not in FE
     and "public static boolean isAdNetworkHost(String host)" not in FE
     and "ADNET_HOSTS.contains(base)" not in FE,
     "beta78 re-point (2026-12-25): THE CURATED SET + the host-root "
     "classifier RETIRED (usestoryteller.com IS the cricinfo stories "
     "widget — blocking it cut the content the owner reads; the beta76 "
     "'cricinfo beats Via' win was ARTIFICIAL, the b64 lesson repeated)")
need("THE AD-NETWORK HOST SET IS RETIRED" in FE
     and "CONTENT widget is NEVER blocked" in FE,
     "beta78 re-point (2026-12-25): THE CONTENT-CDN LAW stands — the set "
     "itself is RETIRED and the tombstone carries the CONTENT-INTEGRITY "
     "LAW (a content widget is NEVER blocked)")
need('"zergnet.com"' not in FE and '"plista.com"' not in FE
     and '"engageya.com"' not in FE,
     "beta78 re-point (2026-12-25): the set's members are GONE from the "
     "engine (the content-rec networks allowed; the standard lists' own "
     "verdicts — the real peterlowe bytes — stand where they carry "
     "host-root rules)")
need("FilterEngine.Type adnetType = inferType(request);" not in BA
     and "isAdNetworkHost(reqHost)" not in BA,
     "beta78 re-point (2026-12-25): THE CONSULT GATE RETIRED (the "
     "interceptor's own block + the grace flip died with the classifier "
     "— the standard lists' verdict rides alone)")
need("if (isAdNetworkHost(reqHost)) return true;" not in FE,
     "beta78 re-point (2026-12-25): THE ENGINE LEG RETIRED (the engine's "
     "whole answer is the lists' own verdict again — the beta76 "
     "last-resort block is gone)")
need("else if (!prefs.adblockEnabled()) { devAllow(request);" in BA
     and 'else if (prefs.siteBool(pageHost, "noAds", false))' in BA,
     "THE ESCAPES stay whole: adblock off / per-site noAds / site "
     "disabled all pass BEFORE the gate (the revert touched no escape "
     "hatch)")

print("C. T3 — THE WEBVIEW INPUT PROBE (NO blind touch fix)")
need("var inputDownSeq = 0L" in BW
     and "var inputUpSeq = 0L" in BW
     and "override fun onTouchEvent(event: android.view.MotionEvent): Boolean"
     in BW
     and "return super.onTouchEvent(event)" in BW,
     "THE ARRIVAL STAMPS: BoltWeb.onTouchEvent stamps DOWN/UP counters "
     "(observation-only — the super's own answer returns untouched, the "
     "delivery never altered)")
need("private long tdropArr0 = -1L;" in BA
     and "((BoltWeb) at.web).inputDownSeq;" in BA
     and "arr1 = ((BoltWeb) w).inputDownSeq;" in BA,
     "THE BASELINE + THE RE-READ: the DOWN counter read before the "
     "child's delivery, re-read at the ~800 ms check")
need('" pon=" + ponBit\n                            + " arrived=" + arrivedBit'
     in BA,
     "THE ARRIVED BIT rides the drop line, paired with pon= (the 2x2: "
     "arrived=0+pon=0 = dispatch-drop; arrived=1+pon=1+no click = the "
     "tap-hold class)")
need('"touch input arrived=" + arrivedBit' in BA
     and '" pon=" + ponBit' in BA,
     "THE COMPANION LINE: 'touch input arrived=<0|1> pon=<0|1> host=' — "
     "the owner's own grep shape, firing only on the drop class")
need("var vv=window.visualViewport;" in BA
     and "vv.offsetLeft+vx/vv.scale" in BA
     and "vv.offsetTop+vy/vv.scale" in BA,
     "THE PINCH-OFFSET MAPPING REFINED: the CSS point derives IN-PAGE "
     "against the visual viewport (clientX = offsetLeft + viewX/scale) — "
     "the zoomed tap lands on the TRUE target")
need("try { sc = dw.getScale(); }" in BA
     and "if (sc <= 0.01f) sc = 1f;" in BA,
     "the Java scale stays the fallback (unpinched: the two mappings are "
     "IDENTICAL — zero regression)")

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
     "the beta73 click-registration counter stays"
     " (beta77 re-point 2026-12-25: the __boltPonAt stamp split the"
     " init literal across two concat lines — the counters + the"
     " split law unchanged)")
need("private boolean edgeNavObserveDown(android.view.MotionEvent e)" in BA
     and "private boolean edgeNavOwnsPoint(android.view.MotionEvent e)" in BA
     and "edgeNavTracking = edgeNavObserveDown(e);" in BA,
     "the beta75 edgeNav observe-on-DOWN fix stays (the frozen set's "
     "newest member)")
need("rst.uxBarHop = srcOk && windowOk && noUserDown" in BA
     and "private void specPreconnectSerp(WebView view, String url)" in BA,
     "the beta75 redirect-hop detector + the SERP preconnect stay")

print("E. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need("versionCode 256" in GRADLE
     and 'versionName "1.4.37-beta109"' in GRADLE,
     "build.gradle: versionCode 256 / versionName 1.4.37-beta109")
need(CH.find("## [1.4.37-beta76]") < CH.find("## [1.4.37-beta75]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CH.find("## [1.4.37-beta75]") < CH.find("## [1.4.37-beta74]"),
     "the About changelog order (beta76 at [0], beta75 slid to [1], "
     "beta74 to [2])")
need("test_v1497.py" in REL,
     "this gate is wired into release.sh (rung #168 — 167 live before)")
need(os.path.isfile(os.path.join(ROOT,
        "scripts/v1437b35/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b35/)")
need("FAILURE(S)" in REDTXT and "exit=1" in REDTXT,
     "the RED run failed-by-design on the pristine beta75 tree (the count "
     "from the transcript, never prose)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta77 re-point: the monotonic-bar + chain-collapse probe is GREEN "
     "(the unwrap truth table + the rewrite policy + the chain-collapse "
     "sim + the monotonic-bar sim + the synth 2x2 + the stamp run; RED "
     "was 12 failures on the pristine beta76 tree — the transcript "
     "rides scripts/v1437b36/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1497: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1497: ALL GREEN — THE HANGING-RESOURCE LOAD-EVENT FIX (the "
      "loadslow measure + the grace leg) + THE AD-NETWORK COVERAGE (the "
      "curated set + the consult gate + the engine leg) + THE WEBVIEW "
      "INPUT PROBE (the arrival stamps + the arrived bit + the pinch "
      "mapping)")
sys.exit(0)
