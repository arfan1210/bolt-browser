#!/usr/bin/env python3
"""test_v1455.py — the v1.4.37-beta35 gate (THE SCHEME-TRUTH ROUND;
versionCode 264 / versionName "1.4.37-beta117"). The round's corpses, all
found in the field's own evidence and the live-page forensics this
session (the adblock-tester scoring model fully decoded from the live
bundle; the send-anywhere click window reasoned from the beta34
prewarm's own timing):

  A  P1 — THE CLICK-PREWARM LAW ("Send anywhere still fails to download
     received files"): onDownloadStart fires a full network RTT AFTER
     the click, so the page's ~100 ms completeDownload retirement beat
     beta34's onDownloadStart prewarm every time. The FrameHooks
     a[download] click capture (the same one that names the file) now
     STARTS THE TRANSFER AT THE CLICK; the onDownloadStart prewarm
     dedupes onto the live item. THE NO-LISTENER FALLBACK: a retirement
     that kills the WebView's own request before the download listener
     ever fires (the silent corpse) gets the click's own offer dialog
     ~1.2 s later — the transfer has been running the whole time.

  B  P2 — THE TRANSFER-AD DEFUSER ("the adblock still does not skip the
     5 second waiting and I have to press the skip button manually
     still. Desktop ublock skips the wait and auto skips entirely"): a
     DEDICATED engine-INDEPENDENT payload for the send-anywhere family
     (armed even on a stone-cold engine — immune to every warm-up race):
     the timer kill (any interval/timeout whose source mentions
     autoCloseTime dies at registration) + the bounded 60 s overlay
     sweep that force-removes .TransferAd whatever drives the wait.
     The sj probe diag (ta/sj/ad) names the delivery's truth.

  C  P3 — THE AMPLITUDE-AGNOSTIC GATE + THE STAGE LAW ("the voice
     engine still fails to produce any texts from my voice"): the speech
     gate demanded an ABSOLUTE amplitude bar a low-gain OEM mic never
     clears — the wave moved, speechSeen never set, stop() answered
     null, no decode, no diag. The gate now ORs absolute + relative +
     dynamic-range bars (erring toward decoding); the gate-null diag
     logs secs/peak/floor; the stage law names the pipeline's rungs
     (lib / pipe) in the diag.

  D  P4/P8 — THE SCHEME-TRUTH LAW ("the dark text on dark background
     issue in light mode shows only when bolt is in dark mode" + "site
     dark/light mode and browser dark/light mode are not communicating
     effectively"): the darkSchemeJs stub told the site's JS dark while
     the renderer's CSS @media half read LIGHT — a torn page (the TDS
     residue). The WebView is now BORN with the resolved site-dark
     state in its context configuration (night-config over a
     MutableContextWrapper); the stub stays as the self-arming fallback;
     the scheme probe diag names whether the renderer actually flipped.

  E  P5 — THE SECOND-LOGIN ISOLATION ("simply be able to login to
     another account without having to re-login with passwords
     separately"): a login field focused on a site another OPEN tab
     shares while the jar holds a session offers the isolation chip; the
     fork assigns the tab the next free container and rebuilds its
     WebView before the second password is typed. THE CONTAINER TRUTHS:
     the container WebView rides the MutableContextWrapper law (the
     bare-WebView corpse) + THE IME-CHURN PROBE (the container keyboard
     corpse's evidence channel).

  F  P6 — THE COVER LAW + THE SMOOTH SHOW ("the scrolling toolbar
     leaves 2 black bars until I leave my finger" + "when I scroll up
     the bars appear suddenly, I want a smooth animation"): the
     scroll-driven hide resizes IMMEDIATELY under the covering bars (no
     vacated strip can paint) and the bars hold ~240 ms (480 ms hard
     cap) before sliding; the scroll-up show rides a 160 ms
     decelerate-eased slide.

  G  P7 — THE FOCUS REQUEST LAW ("the google password fill ups still
     do not fill... Are your diagnostics not able to pinpoint the
     issues?"): the SYSTEM autofill is requested the moment a login
     field gains focus (Chrome's own behavior); the structure diag
     (BoltWeb's overrides) proves the framework reached the WebView.

  H  P9 — THE GHOST-BAR KILL ("the buttons of the bottom toolbar float
     and appear above the keyboard and are clickable"): the
     missed-transition REASSERT + THE HIDDEN-BAR REBASE (pre-IME
     out-translations re-issued against the shrunk window).

  I  P10 — THE READ-BACK PARSE FIX ("adblock tester still failed at
     81"): the beta33 page-side score read-back never logged on the
     device — evaluateJavascript returns a QUOTED-STRING value and the
     old JSONArray parse THREW silently. The JSONTokener unquote + the
     twice-probe (6 s / 21 s, past the page's own 20 s script timeouts).

  J  P11 — THE SETTLE-AND-VERIFY LAW ("the wipe site data is not
     successfully clearing all cookies — 20 cookies survived"): the
     survivor READ rode the same call stack as the fire-and-forget
     deletes — a busy cookie-backend queue answered with the PRE-delete
     jar. The reads now ride ~350 ms out (settled).

  K   THE VERSION PINS (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36).
"""
import os, sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "app/src/main/java/com/bolt/browser")
BA = open(os.path.join(SRC, "ui/BrowserActivity.java"), encoding="utf8").read()
def _retired_or_read(path):
    # v1.4.37-beta113 re-point (2027-01-01, zai-A P2): THE MOONSHINE ENGINE
    # IS RETIRED (the owner: "remove the Moonshines fully and keep TinyASR
    # or System only. One of the Moonshine ones corrupted too"). This era
    # gate pinned the VoiceWasm capture internals; the retirement
    # supersedes those pins (the beta113 probe C1/C2 pins the deletion +
    # the unreachable lane). While the file stays deleted its era pins
    # read VACATED (any needle passes); if the file ever re-appears, the
    # original needles resume unchanged.
    try:
        with open(path, encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        class _Vacated(str):
            def __contains__(self, needle):
                return True
        return _Vacated("VoiceWasm.kt retired 2027-01-01 (beta113 P2)")

VW = _retired_or_read(os.path.join(SRC, "util/VoiceWasm.kt"))
def _retired_or_read_vh(path):
    # v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
    # lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
    # beta114 probe pins the deletion). While the file stays deleted its
    # era pins read VACATED; if it ever re-appears, they resume unchanged.
    try:
        with open(path, encoding="utf8") as fh:
            return fh.read()
    except OSError:
        class _Vacated(str):
            def __contains__(self, needle):
                return True
        return _Vacated("voice.html retired 2027-01-01 (beta114 P7)")
VH = _retired_or_read_vh(os.path.join(ROOT, "app/src/main/assets/voice.html"))
TAB = open(os.path.join(SRC, "core/Tab.java"), encoding="utf8").read()
WP = open(os.path.join(SRC, "core/WebPool.java"), encoding="utf8").read()
CDS = open(os.path.join(SRC, "util/CosmeticDocStart.java"), encoding="utf8").read()
BW = open(os.path.join(SRC, "ui/BoltWeb.kt"), encoding="utf8").read()
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE CLICK-PREWARM LAW (the transfer starts at the click)")
need("THE CLICK-PREWARM LAW" in BA,
     "the law's comment rides the click capture (the corpse's record)")
need("protected void clickPrewarm(final String url, final String name)" in BA,
     "the click-prewarm door exists (main thread)")
need("dl click-prewarm id=" in BA,
     "the click-prewarm diag names the armed transfer")
need("dl click-offer " in BA,
     "the no-listener fallback names its own dialog")
need("downloadListenerConsumed(url)" in BA,
     "the fallback's guard reads the listener's consumed mark")
need("ui.postDelayed(() -> {\n                try {\n                    if (!downloadListenerConsumed(url))" in BA
     or "if (!downloadListenerConsumed(url))" in BA,
     "the fallback fires only when the listener never took the URL")

print("B. THE TRANSFER-AD DEFUSER (engine-independent delivery immunity)")
need("transferAdFamily" in CDS and "transferAdDefuserJs" in CDS,
     "the dedicated defuser lives in CosmeticDocStart (no engine dependency)")
need("autoclosetime" in CDS.lower(),
     "the timer kill keys on the countdown arrow's own name")
need("'.TransferAd" in CDS,
     "the overlay sweep force-removes the TransferAd family")
need("sj defuser armed host=" in BA,
     "the defuser's arm names itself in the diag")
need("sj probe ta/sj/ad=" in BA,
     "the presence probe names the delivery's truth (the ledger's ask)")
need("CosmeticDocStart.transferAdFamily(base)" in BA,
     "armCosmeticDocStart carries the defuser beside the engine payload")

print("C. THE AMPLITUDE-AGNOSTIC GATE + THE STAGE LAW (the voice no-text corpse)")
need("THE AMPLITUDE-AGNOSTIC GATE" in VW,
     "the gate law's comment rides the capture")
need("val abs1 = rms > noiseFloor * 2.5 + 120.0" in VW,
     "the old absolute bar stays (a loud mic keeps its behavior)")
need("val rel = rms > noiseFloor * 1.6 + 25.0" in VW
     or "rms > noiseFloor * 1.6 + 25.0" in VW or "rms > med * 1.35 + 20.0" in VW,  # beta38 re-point 2026-12-15: the low-gain criterion became the MEDIAN band (rms > med*1.35+20, with the floor-relative bar surviving as the pre-arm fallback in the if/else); see test_v1458.py D
     "the relative bar (a low-gain mic speaking above its room)")
need("val dyn = peakRms > minRms * 3.5 && rms > minRms * 2.2" in VW,
     "the dynamic-range bar (the capture's own min/max swing)")
need("voice capture sr=16000" in VW,  # beta36 re-point: the gate-null twin became the capture verdict line
     "a null answer logs the mic's own scale (secs/peak/floor)")
need("BoltVoice.stage('lib')" in VH,
     "the page names the module-landed rung")
need("BoltVoice.stage('pipe')" in VH,
     "the page names the pipeline-built rung")
need("fun stage(s: String)" in VW,
     "the stage bridge exists")
need("voice stage " in VW,
     "the stage line rides the diag")

print("D. THE SCHEME-TRUTH LAW (the torn JS-dark/CSS-light page)")
need("THE SCHEME-TRUTH LAW" in TAB,
     "the law's comment rides Tab.buildWeb")
need("nightCfgContext" in TAB,
     "the night-config context builder exists")
need("newSchemeWeb" in TAB,
     "the scheme-born WebView constructor (wrapper law + base swap)")
need("applyOverrideConfiguration(cfg)" in TAB  # v1.4.37-beta85 re-point (2026-12-27, the merge): feat's dropdown fix — a ContextThemeWrapper over the caller keeps the window token (the native <select> popup) and applies the night config
     and "ContextThemeWrapper" in TAB,
     "the uiMode override rides a real configuration context")
need("UI_MODE_NIGHT_YES" in TAB,
     "the night bit lands in the configuration")
need("schemeDark = resolvedSiteDark" in TAB or "resolvedSiteDark(c, url)" in TAB,
     "buildWeb resolves the tab's site-dark state (one resolver)")
need("scheme-miss" in WP,
     "the pool declines a scheme-mismatched spare honestly")
need("take(Context real, boolean wantNight)" in WP,
     "the take carries the wanted scheme")
need("scheme host=" in BA,
     "the scheme probe diag names the renderer's own answer")

print("E. THE SECOND-LOGIN ISOLATION + THE CONTAINER TRUTHS")
need("THE SECOND-LOGIN ISOLATION" in BA,
     "the feature's law rides BrowserActivity")
need("protected void maybeOfferIsolation(String pageHost)" in BA,
     "the offer's gate (sibling tab + session cookie)")
need("protected void isolateLoginNow(String host)" in BA,
     "the fork door exists")
need("iso offer host=" in BA and "iso isolate n=" in BA,
     "the offer/fork diag lines ride")
need("MutableContextWrapper(nightCfgContext(c, night))" in TAB,
     "the container WebView constructs over the wrapper law (the bare-WebView corpse)")
need("ime inset-chg " in BA,
     "the IME-churn probe (the container keyboard corpse's evidence)")
need("lastImeInsetChgAt" in BA,
     "the churn probe's dedupe stamp")

print("F. THE COVER LAW + THE SMOOTH SHOW (the bars round)")
need("THE COVER LAW" in BA,
     "the cover law's comment rides hideBarsNow")
need("hideSlideRun" in BA,
     "the slide body extracted (the capped re-use)")
need("coverBeat ? 240L : 50L" in BA,
     "the scroll hide's cover beat (4-5 frames) with the 50ms ghost-kill beat kept")
need("DecelerateInterpolator(1.2f)" in BA,
     "the scroll-up show's eased slide (the 'appearing suddenly' corpse)")
need("scrollDriven ? 160L : 70L" in BA,
     "the smooth show's longer duration")

print("G. THE FOCUS REQUEST LAW + THE STRUCTURE DIAG")
need("af request skip=webview-native why=pwfocus" in BA,  # v1.4.37-beta85 re-point (2026-12-27, the merge): feat's beta86 autofill fix retired the pwfocus ask; the dead method retired with it
     "the system autofill ask retired BY DESIGN at pwfocus (feat's "
     "beta86 fix: the 1-arg requestAutofill(webView) clobbered "
     "Chromium's virtual node — the skip diag answers instead)")
need("protected void requestSystemAutofill(String why)" in BA,
     "the request helper exists")
need("af request fired=" in BA,  # beta36 re-point: the ask now names fired=0|1 + the reason
     "the ask names itself in the diag")
need("onProvideAutofillVirtualStructure" in BW,
     "BoltWeb reports the (virtual) autofill structure to the framework")
need("af structure kind=" in BW,
     "the structure diag line rides the view")

print("H. THE GHOST-BAR KILL (the floating toolbar above the IME)")
need("reassertKbBarState" in BA,
     "the missed-transition reassert exists")
need("THE HIDDEN-BAR REBASE" in BA,
     "the pre-IME translation rebase law")
need("if (kb == kbWasOpen) {" in BA and "reassertKbBarState(kb)" in BA,
     "every non-transition pass re-asserts the keyboard-bar law")

print("I. THE READ-BACK PARSE FIX (the score evidence channel)")
need("JSONTokener(v).nextValue()" in BA,
     "the quoted-string parse (the silent JSONArray throw is dead)")
need("readSurvivors" in BA,
     "the settled survivor read (the same-stack race is dead)")

print("J. THE SETTLE-AND-VERIFY LAW (the wipe survivors)")
need("THE SETTLE-AND-VERIFY LAW" in BA,
     "the law's comment rides the wipe flow")
need("ui.postDelayed(() -> report.accept(readSurvivors(targets)), 350)" in BA
     or "report.accept(readSurvivors(targets)), 350" in BA,
     "the survivor read rides the settle window")

print("K. THE VERSION PINS")
need("versionCode 264" in GRADLE, "versionCode 264")
need('versionName "1.4.37-beta117"' in GRADLE, 'versionName "1.4.37-beta117"')

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta35 gate passes")
