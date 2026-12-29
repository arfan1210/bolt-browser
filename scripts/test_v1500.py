#!/usr/bin/env python3
"""test_v1500.py — the v1.4.37-beta79 gate (THE FINAL PERF ROUND: THE
DOUBLE-BAR uxBarAt GUARD + THE DIAGNOSTIC DIET + THE CONSULT FAST-PATH;
rung #171, counted from the run_gates extraction — 170 live before this
round). The brain's beta79 brief (MAINTAINER aaf81bf — the FINAL perf
round, the owner's own words: "this will be the last performance round
for now so give your all"): the owner's beta78 field log — scores
15.14 / 15.62 / 16.35, the content-cut FIXED (usestoryteller allowed,
the stories load) + TWO reports: (1) "the double loading of the
progress bar still happens several times" (the subresource re-show
after the bar's usable completion — the onProgressChanged show site
gated only !(uxBarHop && barVisualHidden()), never the COMPLETED bar);
(2) "Speedometer 3.1 score was a measly 3.18" (the systemic drag — the
always-on instrumentation: 113 evaluateJavascript sites + 93
postDelayed, no debug gate + the per-request shouldInterceptRequest
app-side work).

T1 — THE COMPLETED-BAR GUARD (the double-bar root fix): both vProgress
show sites (the onProgressChanged sub-100 door + the onPageStarted door)
skip the re-show/resize when the tab's uxBarAt != 0 — a completed bar
stays hidden until the next onPageStarted resets uxBarAt=0. The hop
monotonic law (beta77) stays for the in-flight hop.

T2 — THE DIAGNOSTIC DIET: Prefs.diagInstrument() (default FALSE in
release; the Appearance "Field diagnostics" toggle) gates the
pure-diagnostic legs (the ~800/2400 ms touch-drop re-checks, the
latency probe, the per-gesture frame sampler, the scroll latch, the
ad-tail settle watcher, the loadslow resource-timing read). The
FUNCTIONAL legs stay (the hands' named split): the E2 dark verdict
probe, the cosmetic injection, the media hook + its click-counter arm,
the userscripts, the load-bar usable poll, the beta74 keyboard-open
repair (+ its __boltTD anchor read on the anchored class).

T3 — THE CONSULT FAST-PATH: FilterEngine.fastAllow re-runs the engine's
own probe legs (the automaton scan + the catch-all regexes + the block
host chain); a provably-clean request returns null BEFORE the verdict
lookup + the loadslow ring tracking + the DevLog ring write; a
possible-match falls through (the block decision never changes). The
consult diet counters + the net-consult line's avgNs=/fast= read.

RED->GREEN (scripts/instant_load_probe_beta79.py): RED exit-1-by-
design on the pristine beta78 worktree (the tag v1.4.37-beta78; 15
failures — no guard, no diet, no fast path, the version pins
225/beta78, no wiring; the transcript
scripts/v1437b38/red_instant_load_probe.txt) / GREEN here."""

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
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
REL = rd("scripts/release.sh")
CH = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
GRADLE = rd("app/build.gradle")
REDTXT = rd("scripts/v1437b38/red_instant_load_probe.txt")

print("A. T1 — THE COMPLETED-BAR GUARD (the double-bar root fix)")
need("THE COMPLETED-BAR GUARD" in BA
     and "&& !(bt != null && bt.uxBarAt != 0L)) {" in BA
     and "&& !(t != null && t.uxBarAt != 0L)) {" in BA,
     "BOTH SHOW SITES carry the guard: the sub-100 progress door + the "
     "onPageStarted door — a completed bar (uxBarAt != 0) NEVER re-shows "
     "or resizes; it stays hidden until the next onPageStarted resets "
     "uxBarAt=0 (the owner's 'several times' second progression is dead "
     "at the root)")
need("next onPageStarted resets uxBarAt=0 (the hop monotonic" in BA
     and "law above stays for the in-flight hop; this guard" in BA,
     "THE HOP LAW STAYS: the guard's own comment names the beta77 "
     "monotonic hop law untouched (the in-flight hop keeps updating)")
need("if (want < cur) want = cur;" in BA
     and "private int capsuleFloorPct()" in BA
     and "t == null || !t.uxBarHop" in BA,
     "the beta77 monotonic redirect-bar machinery stays whole (the "
     "start gate + the max-clamp + the Volt floor)")

print("B. T2 — THE DIAGNOSTIC DIET (the systemic Speedometer lever)")
need('public boolean diagInstrument() { return b("diagInstrument", '
     'false); }' in PR,
     "THE GATE: Prefs.diagInstrument() — default FALSE in release (the "
     "lean build)")
need("Field diagnostics" in AP
     and 'prefs.set("diagInstrument", on)' in AP,
     "THE APPEARANCE TOGGLE: the field-log round's instrument switch")
need(BA.count("prefs.diagInstrument()") == 8,
     "THE EIGHT GATES: the latency probe, the DOWN-leg split, the ~800 ms "
     "check, the loadslow call, the tail watcher, the tswipe sampler, the "
     "edgeNav sampler, the scroll latch — every pure-diagnostic leg rides "
     "the toggle")
need("if (prefs != null && prefs.diagInstrument()) {\n"
     "                ui.postDelayed(() -> touchDropCheck(myDown), 800L);"
     in BA,
     "THE ~800 ms CHECK leg is gated (the drop/input/synth lines ride "
     "field rounds only; the ~2400 ms late window it arms rides with it)")
need("(prefs.diagInstrument() || keyboardLikelyOpen())" in BA,
     "THE DOWN-LEG SPLIT: the __boltTD anchor read rides the anchored "
     "class (kb open at the DOWN) or a field round — a kb=0 tap pays ZERO "
     "page-side readtrips in the lean release")
need("ui.postDelayed(() -> touchDropRepair(myDown), 450L);" in BA
     and "window.__boltTD=c;" in BA,
     "THE FUNCTIONAL SPLIT: the beta74 keyboard-open repair (the 450 ms "
     "el.click() delivery) + its anchor read STAY (the diet never cuts a "
     "shipped fix)")
need("window.__boltClickN=0;window.__boltClickAt=0;" in MH
     and "window.__boltPon=0;window.__boltPonAt=0;" in MH,
     "THE CLICK-COUNTER ARM stays in the media hook's core payload (the "
     "repair's own safety reads the counters — a counter-less repair "
     "would double-deliver; three listeners + an increment is never the "
     "heavy leg)")
need("if (rt.uxBarAt == 0L) uxPollBar(rt, view);" in BA,
     "THE LOAD-BAR USABLE POLL stays (the product's own completion "
     "machinery — never dieted)")
need('"ux loadslow host="' in BA
     and "private void uxLoadSlowNote(Tab t, WebView w, long myGen)" in BA
     and "private static final long UX_HANG_MS = 3000L;" in BA,
     "THE LOADSLOW MEASURE stays (the honest instrument, gated for the "
     "lean release, live on the field rounds)")

print("C. T3 — THE CONSULT FAST-PATH (the per-request overhead)")
need("public boolean fastAllow(String url, String reqHost, String "
     "pageHost,\n                             Type type)" in FE,
     "THE ENGINE PRE-CHECK exists")
need("AcScan s = new AcScan(u, reqHost, pageHost, type, third);" in FE
     and "if (s.blockHit) return false;" in FE
     and "for (NetRule r : block.catchAll) {" in FE
     and "if (block.byHost.containsKey(h)) return false;" in FE,
     "THE SOUNDNESS SHAPE: the engine's OWN probe legs re-run (the "
     "automaton scan + the catch-all regexes + the host chain) — a "
     "host-only shortcut would be unsound (a generic /path/ rule matches "
     "ANY host); a possible-match falls through to the full verdict")
need("FilterEngine.get().fastAllow(url, reqHost,\n"
     "                                pageHost, type)" in BA
     and "return null;   // provably clean — the lean pass" in BA
     and "(siteRules == null || siteRules.isEmpty())" in BA,
     "THE INTERCEPTOR'S EARLY NULL before the verdict lookup + the "
     "loadslow ring tracking + the DevLog ring write; the owner's "
     "per-site rules always fall through")
need("consultFast.incrementAndGet();" in BA
     and "private final java.util.concurrent.atomic.AtomicLong consultNs ="
     in BA
     and '" avgNs=" + (consultNs.get()' in BA
     and '" fast=" + consultFast.get())' in BA
     and BA.count("consultN.incrementAndGet();") == 2,
     "THE CONSULT DIET COUNTERS: the atomics + both legs' accounting + "
     "the net-consult line's avgNs=/fast= read (the fast path must CUT "
     "the avg — the proving line)")
need('else if (!prefs.adblockEnabled()) { devAllow(request);' in BA
     and 'prefs.siteBool(pageHost, "noAds", false)) { devAllow(request);' in BA
     and "if (prefs.siteAdblock(pageHost) == 1) { /* site forces blocking */ }"
     in BA
     and "String rd = FilterEngine.get().verdict(url, pageHost, type, "
     "siteRules);" in BA,
     "THE BLOCK DECISION RIDES UNCHANGED: the escapes + the full verdict "
     "stay byte-identical for every possible-match (the fast path only "
     "skips the provably-clean class)")

print("D. THE FROZEN SET (the round touched NOTHING else)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in PR,
     "the E2 default stays ON (the beta72 promotion honored again)")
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
need("private boolean edgeNavObserveDown(android.view.MotionEvent e)" in BA
     and "edgeNavTracking = edgeNavObserveDown(e);" in BA,
     "the beta75 edgeNav observe-on-DOWN fix stays")
need("private void specPreconnectSerp(WebView view, String url)" in BA,
     "the beta75 SERP preconnect stays")
need("public static String unwrapGoogle(String url)" in rd(
        "app/src/main/java/com/bolt/browser/util/Redirects.java")
     and "public static String mobileRewrite" in rd(
        "app/src/main/java/com/bolt/browser/util/Redirects.java")
     and "Redirects.unwrapGoogle(navUrl)" in BA,
     "the beta77 mobile rewrite stays (the Redirects class + the navUrl "
     "transform — the chain collapse)")
need("ADNET_HOSTS =" not in FE
     and "public static boolean isAdNetworkHost" not in FE
     and "isAdNetworkHost(reqHost)" not in BA,
     "the beta78 content-integrity revert stays (no curated set, no "
     "classifier — the stories load)")
need('"touch synth arrived="' in BA,
     "the click-registration diagnostic + the beta77 synth line stay "
     "(the field-log legs ride the toggle)")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L"
     in BA,
     "the unclamped measurement layer stays")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix retirement stays")

print("E. THE VERSION PINS + THE ABOUT ORDER + THE WIRING + THE RED")
need("versionCode 248" in GRADLE
     and 'versionName "1.4.37-beta101"' in GRADLE,
     "build.gradle: versionCode 248 / versionName 1.4.37-beta101")
need(CH.find("## [1.4.37-beta79]") < CH.find("## [1.4.37-beta78]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CH.find("## [1.4.37-beta78]") < CH.find("## [1.4.37-beta77]"),
     "the About changelog order (beta79 at [0], beta78 slid to [1], "
     "beta77 to [2])")
need("test_v1500.py" in REL,
     "this gate is wired into release.sh (rung #171 — 170 live before)")
need("THE FINAL PERF ROUND" in CH
     and "THE COMPLETED-BAR GUARD" in CH,
     "the CHANGELOG section names the round (the field-reconciliation "
     "table rides CHANGELOG [1.4.37-beta79])")
need(os.path.isfile(os.path.join(ROOT,
        "scripts/v1437b38/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b38/)")
need("FAILURE(S)" in REDTXT and "exit=1" in REDTXT
     and REDTXT.count("  - ") >= 14,
     "the RED run failed-by-design on the pristine beta78 tree (15 "
     "failures — no guard, no diet, no fast path, the pins 225/beta78; "
     "the count from the transcript, never prose)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "the beta79 probe is GREEN (the static pins + the bar sim + the "
     "diet sim + the fast-path sim with the soundness leg; RED was 15 "
     "failures on the pristine beta78 tree — the transcript rides "
     "scripts/v1437b38/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1500: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1500: ALL GREEN — THE FINAL PERF ROUND (the completed-bar "
      "guard at both show sites + the diagnostic diet with the functional "
      "split + the consult fast-path with the soundness legs) + the "
      "frozen set whole")
sys.exit(0)
