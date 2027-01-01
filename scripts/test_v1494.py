#!/usr/bin/env python3
"""test_v1494.py — the v1.4.37-beta73 gate (THE TOUCH-CLICK
REGISTRATION PINPOINT + THE DHAKATRIBUNE VARIANCE BAND ROUND; rung
#165, counted from the run_gates extraction — 164 live before this
round). The brain's beta73 brief (MAINTAINER 9f02c89): the beta72
touch-drop diagnostic measured DOWN->NAVIGATION and fired FALSE
POSITIVES (qwen CHAT taps that never navigate by design; home taps
misattributed to the omnibox's src=typed google-search nav 3.2 s
later); double-tap-zoom was REFUTED (viewport meta=strict on every
test site); the E2-default verdict-gate was verified CORRECT (the probe
runs only for unlearned hosts — do NOT touch it); the real issue is
DOWN->CLICK registration.

T1 — THE CLICK-REGISTRATION DIAGNOSTIC (measurement-only; the taps
fall through untouched; the WebView-bounds gate + the tap-shape gate
kept): (a) the PAGE-SIDE CLICK COUNTER (MediaHook.clickCounterJs —
__boltClickN counts DOM clicks with the page-clock __boltClickAt,
__boltPon counts pointerup/touchend — the input-arrival witness; THE
SPLIT discriminates dispatch-drop (pon=0) vs synth/tap-hold (pon=1) vs
registered; composed into core() behind the armed guard, main frame
only, once per document); (b) THE HIT-TEST GATE
(elementFromPoint+closest over the clickable family at the tap's own
CSS point — only a CLICKABLE target arms the drop check; the
qwen-chat/empty-area false positives die); (c) SRC-ATTRIBUTION (only
src=tap|link answers a pending tap, NEVER typed/restore/none — the
omnibox misattribution killed; the nav leg moved AFTER the attribution
ladder); (d) THE FLING FIELD (scrollLive at the DOWN). The line
'touch drop host= kb= load= renderer= clickable=1 fling= pon=
downToClick=<ms|-1>' + the late window ('(late)' the delayed click —
the synth-delay class; '(late nav)' the delayed src-gated nav).

T2 — THE DHAKATRIBUNE VARIANCE BAND: the per-nav finish-phase
breakdown 'ux phases host= commitToPaint= paintToFinish= adTailSettle=
tailReq=' — the Choreographer first-paint stamp at commit + the ~700 ms
ad-tail settle watcher (QUIET = no new consults between polls; 5-poll
cap; adTailSettle=-1 names the never-quiet tail) so the ad-tail network
variance separates from code.

RED->GREEN (scripts/instant_load_probe_beta73.py): RED exit-1-by-design
on the pristine beta72 worktree (27 failures — the DOWN->NAV signal,
no click counter, no hit-test gate, no src-attribution, no fling field,
no pon discriminator, no 'ux phases' line, no paint stamp, the version
pins 219/beta72; the transcript rides
scripts/v1437b32/red_instant_load_probe.txt) / GREEN here."""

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
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
GRADLE = rd("app/build.gradle")
REDTXT = rd("scripts/v1437b32/red_instant_load_probe.txt")

print("A. T1 — THE CLICK-COUNTER ARM (the page-side witness)")
need("public static String clickCounterJs()" in MH,
     "MediaHook.clickCounterJs exists (the brief's 'via the media hook' — "
     "the every-document core payload)")
need("+ clickCounterJs() + " in MH,
     "the counter is COMPOSED into core() (behind the __boltCoreArmed "
     "guard — main frame only, once per document, every page carries it)")
need("window.__boltClickN=0;window.__boltClickAt=0;" in MH
     and "window.__boltPon=0;window.__boltPonAt=0;" in MH,   # beta77 re-point 2026-12-25: the stamp split the literal
     "the counter arms all three bounded numbers")
need("addEventListener('click'" in MH
     and "addEventListener('pointerup'" in MH
     and "addEventListener('touchend'" in MH
     and MH.count("},true);") >= 3,
     "the three CAPTURE-phase document listeners (click + the synth path's "
     "pointerup/touchend)")
need("window.__boltClickN++" in MH
     and MH.count("window.__boltPon++") == 2
     and "window.__boltClickAt=Date.now()" in MH,
     "THE SPLIT: clicks increment __boltClickN (+ the page-clock "
     "__boltClickAt); pointerup/touchend increment __boltPon — the "
     "input-arrival witness (a unified counter would misfile the "
     "input-arrived-but-no-click class as REGISTERED — the hands' "
     "refinement over the brief's unified counter, named in the method's "
     "own comment with the evidence)")

print("B. T1 — THE DOWN / CHECK / LATE / NAV LADDER")
need("el.closest('a,button," in BA
     and "[role=button],[onclick],input,select,textarea," in BA
     and "label'):null;" in BA,
     "THE HIT-TEST: elementFromPoint+closest over the clickable family "
     "(a/button/role/onclick/input/select/textarea/label) at the tap's "
     "CSS point (view px / page scale)")
need("tdropClick0 = -1L" in BA and "tdropPon0 = -1L" in BA
     and "tdropHit = 0" in BA and "tdropPage0 = 0L" in BA
     and "tdropFling = 0" in BA and "tdropAnswered = false" in BA,
     "the baseline fields (the page clock + both counters + the hit "
     "verdict + the fling bit + the src-gated answer bit)")
need("tdropFling = scrollLive ? 1 : 0;" in BA,
     "THE FLING FIELD reads the scrollLive latch at the DOWN (the "
     "first-tap-stops-a-fling suspect)")
need("try { sc = dw.getScale(); }" in BA
     and "if (sc <= 0.01f) sc = 1f;" in BA,
     "the CSS-point mapping rides the page scale (guarded)")
need("if (tdropHit == 0) { tdropAt = 0L; return; }" in BA,
     "THE HIT-TEST GATE at the check — a non-clickable target never arms "
     "the line (the qwen-chat false-positive class dead)")
need("if (clickN > tdropClick0) { tdropAt = 0L; return; }" in BA,
     "a click registered in-window = clean, SILENT")
need("if (tdropAnswered) { tdropAt = 0L; return; }" in BA,
     "a src-gated nav answered in-window = clean, SILENT")
need("if (tdropClick0 < 0L) { tdropAt = 0L; return; }" in BA,
     "a DOWN read that never landed = the honest silence (no baseline, "
     "no line)")
need('" clickable=1"' in BA and '" fling=" + tdropFling' in BA
     and '" pon=" + ponBit' in BA and '" downToClick=-1"' in BA,
     "THE DROP LINE: 'touch drop host= kb= load= renderer= clickable=1 "
     "fling=<0|1> pon=<0|1> downToClick=-1'")
need("int ponBit = (ponN > tdropPon0) ? 1 : 0;" in BA,
     "the input-arrival bit: pon=0 = the input never dispatched (the "
     "true dispatch drop); pon=1 = the input arrived but no click "
     "synthesized (the synth/tap-hold class)")
need("private void touchDropLate(long myDown)" in BA
     and '" downToClick=" + ms + " (late)"' in BA
     and "clickAt - tdropPage0" in BA,
     "the LATE WINDOW: a delayed click logs downToClick=<ms> (late) — "
     "the ms is the page-clock delta from the DOWN snapshot (the "
     "page's own clock)")
need("private void touchDropNoteNav(WebView view, int src)" in BA
     and "if (src != 1 && src != 2) return;" in BA
     and '" (late nav)"' in BA,
     "SRC-ATTRIBUTION: only src=tap|link answers a pending tap (NEVER "
     "typed/restore/none — the omnibox misattribution killed); the late "
     "window keeps its delayed-nav line")
need("touchDropNoteNav(view, rst.uxSrc);" in BA,
     "the nav leg rides AFTER the attribution ladder (the computed src)")
need("super.onPageStarted(view, url, favicon);" in BA
     and "touchDropNoteNav(view);\n" not in BA,
     "the OLD pre-attribution call site is gone (the misattribution "
     "root)")
need("downToNav" not in BA.replace("downToNav is RETIRED", "")
     .replace("'touch drop host=<base> kb=<0|1> load=<phase>", ""),
     "the beta72 DOWN->NAV signal is RETIRED (the comment-truth law)")
need("if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()" in BA,
     "the WebView-bounds gate KEPT")
need("upAt - tdropAt > 250L || dx > 40f || dy > 40f" in BA,
     "the tap-shape gate KEPT (UP<250 ms, travel<40 px)")
need("meta[name=viewport]" in BA and "armTouchLatencyProbe();" in BA,
     "the viewport record + the touch-latency pairing STAY")

print("C. T2 — THE FINISH-PHASE BREAKDOWN (the variance band)")
need("public long uxPaintAt = 0L;" in TAB
     and "public long uxTailAt = 0L;" in TAB
     and "public int uxTailBase = 0, uxTailSeen = 0;" in TAB
     and "public boolean uxTailPending = false;" in TAB,
     "the Tab's finish-phase fields")
need("rst.uxPaintAt = 0L;" in BA and "rst.uxTailPending = false;" in BA,
     "the fields reset with the document")
need("postFrameCallback(ftn ->" in BA
     and "pt.uxPaintAt = android.os" in BA,
     "THE FIRST-PAINT STAMP (one Choreographer frame callback at the "
     "commit — the API-29-honest proxy, once per document)")
need("private void uxTailWatch(final Tab t, final WebView w," in BA
     and "uxTailWatch(tw, view, tStart, 1), 700L" in BA
     and "poll >= 5" in BA,
     "THE AD-TAIL WATCHER: armed at finish, ~700 ms polls, the 5-poll "
     "cap, one-watcher-per-tab")
need("boolean quiet = (ni == t.uxTailSeen);" in BA,
     "QUIET = no new consults between consecutive polls (the settle "
     "verdict)")
need('"ux phases host="' in BA and '" commitToPaint="' in BA
     and '" paintToFinish="' in BA and '" adTailSettle="' in BA
     and '" tailReq="' in BA,
     "THE BREAKDOWN LINE: 'ux phases host= commitToPaint= paintToFinish= "
     "adTailSettle= tailReq=' (adTailSettle=-1 names the never-quiet "
     "tail)")

print("D. THE FROZEN SET (the round touched NOTHING else)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "the E2 default stays ON (the beta72 promotion — 'do NOT touch it')")
need("THE VERDICT-LEARNING LEG" in BA
     and "darkVerdictDiskPut(ck, nativeDark);" in BA
     and "vt.applyWebDark(" in BA,
     "the verdict-gate + the learning leg + the allowed-bit re-assert "
     "stay byte-identical")
need("adprobe blocked=" in FE,
     "the ad-probe stays")
need("if (t.uxStartAt <= 0L) return;         // beta71: anchor at START" in BA,
     "the beta71 watchdog bar stays")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L" in BA,
     "the unclamped measurement layer stays")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix retirement stays")
need('"dark e2 host=" + host + " engine=algdark"' in BA,
     "the E2 per-host diag line stays")

print("E. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need("versionCode 264" in GRADLE
     and 'versionName "1.4.37-beta117"' in GRADLE,
     "build.gradle: versionCode 264 / versionName 1.4.37-beta117")
need(CHG.find("## [1.4.37-beta73]") < CHG.find("## [1.4.37-beta72]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta72]") < CHG.find("## [1.4.37-beta71]"),
     "the About changelog order (beta73 at [0], beta72 slid to [1], "
     "beta71 to [2])")
need("test_v1494.py" in REL,
     "this gate is wired into release.sh (rung #165 — 164 live before)")
need(os.path.isfile(os.path.join(ROOT, "scripts/v1437b32/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b32/)")
need("27 FAILURE(S)" in REDTXT,
     "the RED run measured 27 failures on the pristine beta72 tree (the "
     "count from the transcript, never prose)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "the beta73 click-registration probe is GREEN (the counter arm + "
     "the hit-test gate + the src-attribution + the fling field + the "
     "pon discriminator + the late window + the finish-phase breakdown; "
     "RED was 27 failures on the pristine beta72 tree — the transcript "
     "rides scripts/v1437b32/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1494: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1494: ALL GREEN — THE TOUCH-CLICK REGISTRATION DIAGNOSTIC "
      "(the counter + the hit-test gate + the src-attribution + the fling "
      "field + the pon discriminator + the late window) + THE FINISH-PHASE "
      "BREAKDOWN (the paint stamp + the ad-tail settle watcher) — rung #165")
