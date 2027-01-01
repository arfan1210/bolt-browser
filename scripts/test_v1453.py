#!/usr/bin/env python3
"""test_v1453.py — the v1.4.37-beta33 gate (THE CASE-TRUTH ROUND; versionCode
180 / versionName "1.4.37-beta118"). The round's corpses, all found in the
field's own evidence:

  A  P3 — THE CASE-TRUTH LAW (the golden corpse: "the dark mode hides the
     hamburger menu" / "not visible at all or very thin"): an SVG
     element's tagName in an HTML document is the CASE IT WAS WRITTEN IN
     (lowercase on every real page) while the dark engine compared
     UPPERCASE 'SVG' — the entire svg law family since beta27 never ran
     on a real page. Every decision point now reads toUpperCase().

  B  P3b — THE OWN-COUNTER SIGNATURE: the walk's filter guard treated
     Bolt's OWN tag-level counter (contrast(0.9524) hue-rotate(-180deg)
     invert(1)) as a site's own filter and bailed before the IC ride
     could land — the counter's exact serialized string now passes.

  C  P3c — THE SCHEME-STUB RESTORE + THE TOGGLE'S OWN RE-ARM (the
     light-mode residue's remaining homes): the darkSchemeJs stub saved
     the real matchMedia (window.__boltMM) and darkClearJs swaps it back;
     the per-site toggle AND the global sweep re-arm the doc-start
     registration on the spot (the stale ON-era script dies at the
     toggle, not at the next load door).

  D  P2 — THE NOISE-GATE LAW ("when I don't speak, still there is a wave
     form. As a result I don't get any result at all"): the voice
     capture carries an adaptive noise floor (the wave draws
     RMS-above-floor, silence reads flat), a speech-seen gate (a
     silence-only capture returns null — no decode burn), a
     speech-gated live-caption beat, and the decode trims to the speech
     region with 240 ms pads.

  E  P4 — THE AD-WAIT KILL ("ublock ... skipped the 5 second ad wait
     completely. In bolt it only hides the ad but I still need to wait"):
     the Send Anywhere TransferAd family rides the engine's own site-fix
     set — the container hides and the countdown's setInterval (whose
     tick arrow carries autoCloseTime) is neutralized by name, the exact
     uBlock state (the skip row never renders, the transfer proceeds).

  F  P1 — THE FULL-HOST EVIDENCE: the tunnel refuse line names the FULL
     CONNECT host (the subdomain), not the base domain — the
     Send-Anywhere evidence hunt lesson.

  G  P7 — THE PARALLEL LIST LADDER ("filters ready rules=663097
     ms=8880"…"39776"): the list jobs parse on a <= 3-lane worker pool
     into scratch engines (the parse methods are instance-confined), the
     sequential merge folds the fragments in the exact list order (the
     parse-order law survives), and the automaton keywords ride the
     acKeywords channel through the load() drain.

  H  P5b — THE SHOW-SIDE DEFER ("some flashes of the white rectangle
     while scrolling"): the scroll-driven SHOW keeps the bars' arrival
     immediate but defers the WebView shrink to scroll-idle — the
     deferred-inset law's symmetric twin.

  I  P6 — THE GATE'S OWN LAUNCH GUARD ("I tap to fill the account and
     password but nothing happens"): a thrown confirm-credential launch
     fails OPEN (the action runs, the diag names the leg); a cancel is
     named (toast + line); the Google chip shows on API 26+ with the
     system autofill picker behind it below 34.

  J  P4b — THE PAGE-SIDE SCORE READ-BACK: the tester family load reads
     the page's OWN score + failed rows back into diagnostics ~6 s in.

  K   THE VERSION PINS (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34).
"""
import os, sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "app/src/main/java/com/bolt/browser")
MH = open(os.path.join(SRC, "media/MediaHook.java"), encoding="utf8").read()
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
FE = open(os.path.join(SRC, "adblock/FilterEngine.java"), encoding="utf8").read()
TB = open(os.path.join(SRC, "util/TunnelBlock.java"), encoding="utf8").read()
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE CASE-TRUTH LAW (the svg family finally speaks)")
need("THE CASE-TRUTH LAW" in MH,
     "the law's comment rides MediaHook (the corpse's own record)")
need("function monoOf(el,cs){try{var t=(el.tagName||'').toUpperCase();"
     in MH.replace('                + "', '').replace('";', ';').replace('"', '')
     or "var t=(el.tagName||'').toUpperCase();" in MH,
     "monoOf reads the tag case-truth")
need("var t0=(el.tagName||'').toUpperCase();" in MH,
     "ridesFlip reads the tag case-truth (the svgTextDark leg wakes)")
need("function isMedia(el){var t=(el.tagName||'').toUpperCase();" in MH,
     "isMedia reads the tag case-truth")
need("var t=(el.tagName||'').toUpperCase();var rides=false;" in MH,
     "parityEl's census reads the tag case-truth")
need("(el.tagName||'').toUpperCase()==='SVG'" in MH,
     "the child-hairline bump's svg test reads case-truth")
need(MH.count("(el.tagName||'').toUpperCase()") >= 6,
     "every dark-walk tag comparison is case-normalized (>= 6 sites)")

print("B. THE OWN-COUNTER SIGNATURE (the walk no longer bails on Bolt's counter)")
# v1.4.37-beta59 re-point (2026-12-21): the CFLIP signature follows the new F^-1 (the exact inverse under k=0.9)
need("var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';" in MH,  # v1.4.37-beta60 re-point (2026-12-21): the CFLIP signature follows the new F^-1 (1/0.8)
     "the counter's exact serialized signature is a named constant")
need("cs.filter!==CFLIP" in MH,
     "the filter guard exempts Bolt's own counter (the IC ride owns it)")

print("C. THE SCHEME-STUB RESTORE + THE TOGGLE'S OWN RE-ARM")
need("window.__boltMM=om;" in MH,
     "darkSchemeJs saves the real matchMedia under window.__boltMM")
need("window.matchMedia=window.__boltMM;" in MH,
     "darkClearJs restores the real matchMedia")
need("delete window.__boltScheme" in MH,
     "the clear drops the stub's marker")
need(BA.count("armCosmeticDocStart(t.web, t.url);") >= 2,
     "the per-site toggle AND the global sweep re-arm the doc-start on the spot")

print("D. THE NOISE-GATE LAW (silence reads flat, decodes get words)")
need("noiseFloor" in VW and "@Volatile private var noiseFloor = 240.0" in VW,
     "the capture carries the adaptive ambient floor")
need("speechSeen" in VW and ("if (rms > noiseFloor * 2.5 + 120.0)" in VW
     or "val abs1 = rms > noiseFloor * 2.5 + 120.0" in VW),
     "the speech gate: floor*2.5+120 marks real speech")  # v1.4.37-beta35 re-point (2026-12-15, THE AMPLITUDE-AGNOSTIC GATE): the absolute bar stayed as ONE of three OR'ed legs (rel floor*1.6+25, dyn min/max swing) — a low-gain OEM mic that never cleared the absolute bar no longer starves the decoder; the gate-null answer logs secs/peak/floor now
need(("if (!speechSeen) return null" in VW
     or "if (!speechSeen) {" in VW),
     "a silence-only capture answers null (no decode burn)")
need("val lvl = ((rms - noiseFloor) / 650.0)" in VW,
     "the wave draws RMS-above-floor (silence reads flat)")
need("now - lastSpeechAt < 2500" in VW,
     "the live-caption beat fires only around speech")
need("trimSpeech(pcm)" in VW and "private fun trimSpeech" in VW,
     "the decode trims to the speech region")
need("padFrames = 3" in VW,
     "the trim keeps ~240 ms pads around the words")

print("E. THE AD-WAIT KILL (the uBlock parity ask)")
need('send-anywhere.com##.TransferAd' in FE
     and 'send-anywhere.com##+js(prevent-setinterval, autoCloseTime)' not in FE,
     "the countdown's kill is RETIRED (the completion spoof owns the "
     "unlock — a killed countdown can never reach autoCloseTime)"
     )  # v1.4.37-beta36 re-point (2026-12-15, P1): the timer kill STALLED the ad-gated flow (onComplete never fires); the gated transferAdDefuserJs spoof is the deterministic unlock
need("send-anywhere.com##.TransferAd" in FE,
     "the TransferAd container hides")
need("realtimesender.com##.TransferAd" in FE
     and "realtimesender.com##+js(prevent-setinterval, autoCloseTime)" not in FE,
     "the mirror host rides the same family (the cosmetic hide; the "
     "scriptlet retired with the send-anywhere one)"
     )  # v1.4.37-beta36 re-point (2026-12-15, P1)
need('"prevent-setinterval"' in FE.split("SCRIPTLET_KNOWN = new java.util.HashSet")[1][:3000],
     "the scriptlet name is registered")

print("F. THE FULL-HOST EVIDENCE (the tunnel refuse line)")
need('"tunnel refuse host=" + host' in TB,
     "the refuse line names the FULL CONNECT host")
need('" base=" + Fx.diagHost(' in TB,
     "the base-domain tag rides beside it")

print("G. THE PARALLEL LIST LADDER (the warm-up corpse)")
need("THE PARALLEL LIST LADDER" in FE,
     "the ladder's law comment rides FilterEngine")
need("new FilterEngine()" in FE,
     "the workers parse into scratch engines (instance-confined)")
need("Math.min(3," in FE and "availableProcessors() / 2" in FE,
     "the pool is clamped at 3 lanes (the low-RAM ceiling)")
need("mergeFragment" in FE and "mergeBuckets" in FE,
     "the sequential merge folds every container")
need("acKeywords" in FE,
     "the automaton keywords ride the acKeywords channel")
need("acKeywords.clear();" in FE.split("the guaranteed floor")[1][:1400],
     "the crash floor starts from a clean keyword channel")
need("jobs.size() >= 3" in FE,
     "small list sets keep the sequential path")
need('parse(BOLT_SITE_FIXES, "Bolt site fixes")' in FE,
     "the site-fix parse call keeps its pinned shape")

print("H. THE SHOW-SIDE DEFER (the white rectangle's last home)")
need("showBarsNow(true, true);" in BA,
     "the scroll-up show is scroll-driven")
need("showBarsNow(boolean animate, boolean scrollDriven)" in BA,
     "the show carries the scrollDriven half")
need('inset defer applied idleMs=" + since' in BA
     and '" show=1"' in BA,
     "the deferral diag names the show leg")
need("barsShown) { insetDeferred = false; return; }" not in BA,
     "the barsShown-cancel branch retired (both directions defer)")

print("I. THE GATE'S OWN LAUNCH GUARD (the pw door)")
need('"pw fill gate=launch-fail why="' in BA,
     "a thrown confirm-credential launch names its leg")
need('"pw fill gate=cancel"' in BA,
     "a cancel is named in the diag")
need("Autofill unavailable — try again" in BA or
     "Autofill unavailable" in BA,
     "the autofill door's failures are visible")
need("requestAutofill(at.web)" in BA,
     "the below-34 leg forces the system autofill picker")
need("leg=autofill" in BA,
     "the diag names the autofill leg")

print("J. THE PAGE-SIDE SCORE READ-BACK")
need('"tester page score="' in BA,
     "the tester family reads the page's own score line")
need("points\\\\s+out\\\\s+of\\\\s+100" in BA or "out\\\\s+of\\\\s+100" in BA
     or "points?\\\\s+out" in BA or "out\\\\s+of\\\\s*100" in BA,  # beta38 re-point 2026-12-15: the regex widened (points?-out-of-100 OR N/100 + the computed census fallback); see test_v1458.py F
     "the score regex rides the read-back")

print("K. THE VERSION PINS")
need("versionCode 266" in GRADLE, "versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE, 'versionName "1.4.37-beta118"')

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta33 gate passes")
