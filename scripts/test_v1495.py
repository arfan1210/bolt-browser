#!/usr/bin/env python3
"""test_v1495.py — the v1.4.37-beta74 gate (THE KEYBOARD-OPEN CLICK
FIX + THE TAIL-REQUEST BREAKDOWN; rung #166, counted from the
run_gates extraction — 165 live before this round). The brain's
beta74 brief (MAINTAINER 1828442): the beta73 field log ANCHORED the
touch drop — 'touch drop host=qwen.ai kb=1 load=done renderer=idle
clickable=1 fling=0 pon=1 downToClick=-1' = the keyboard-open
tap->click synthesis failure (the input ARRIVED at the page, the
target was CLICKABLE, the keyboard was OPEN, no click synthesized);
the ux-phases line proves first paint COMPETITIVE (commitToPaint
5-51 ms) — the perf gap is the TAIL (paintToFinish + adTailSettle).

T1 — THE KEYBOARD-OPEN CLICK FIX (the headline): when a tap DOWN hits
a CLICKABLE element (the hit-test) while the IME is open
(keyboardLikelyOpen) and no click synthesizes, the click MUST
synthesize on the DOWN target: the page-side __boltTD anchor (the
DOWN read stores the elementFromPoint+closest element at the tap's
own CSS point) + THE REPAIR LEG at ~450 ms (armed at the tap-shape
UP; el.click() on the __boltTD target — a REAL click event that
bubbles: the counter reads it, the page's handlers fire); the gates
ALL required (hit=1, kb=1 — the ANCHORED class ONLY, no blind fix
for un-anchored classes; the baselines landed; no src-gated nav
answer; page-side atomic: no click yet + the input ARRIVED); the
proof line 'touch repair kb-click host=<base> downToClick=<ms>'; the
~800 ms check then reads the incremented counter -> clean SILENT
(the drop line STOPS for the covered class); the element-gone repair
leaves the drop line as the honest failure channel; a normal clean
tap stays SILENT (no regression). The refuted candidate recorded
(defer-the-IME-hide-resize: the system resize is not deferrable
app-side; Bolt's own padding already rides the beta36 mid-IME hold).

T2 — THE TAIL-REQUEST BREAKDOWN (measurement-only; NO blind blocking
change — the b64 Fast-truth lesson): the 128-entry verdict-consult
ring on Tab (recorded at noteNetTally, the ONE chokepoint; reset with
the document) + the 'ux tail host=<base> top=<host:type:verdict xN>
[;<entry2>] blocked=<n> allowed=<n> slowest=<host> <ms>' line at the
settle — the ad-initiator chain BY NAME (blockable) vs the page's own
lazy resources (the careful trade) + the slowest holder (the
latest-arriving consult's delay past the finish, the honest proxy).
The perf FIX rides beta75 from this data.

RED->GREEN (scripts/instant_load_probe_beta74.py): RED exit-1-by-
design on the pristine beta73 worktree (the tag v1.4.37-beta73; the
transcript scripts/v1437b33/red_instant_load_probe.txt) / GREEN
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
REDTXT = rd("scripts/v1437b33/red_instant_load_probe.txt")

print("A. T1 — THE KEYBOARD-OPEN CLICK FIX (the anchored repair)")
need("+ \"window.__boltTD=c;\"" in BA,
     "THE DOWN-TARGET ANCHOR: the DOWN read stores the hit-test element "
     "(elementFromPoint+closest at the tap's own CSS point) in "
     "window.__boltTD — the repair's delivery target")
need("private void touchDropRepair(long myDown)" in BA,
     "THE REPAIR LEG exists (touchDropRepair)")
need("ui.postDelayed(() -> touchDropRepair(myDown), 450L);" in BA,
     "the repair arms at ~450 ms post-DOWN (the tap-shape UP already "
     "confirmed a TAP; the native synthesis — when it works — lands "
     "within a frame or two of the UP, so a click that has not landed "
     "by ~450 ms is dead for the anchored class)")
need("if (tdropHit == 0 || tdropKb == 0 || tdropAnswered) return;" in BA
     and "if (tdropClick0 < 0L || tdropPon0 < 0L) return;" in BA,
     "the Java-side gates: hit=1 + kb=1 (THE ANCHORED CLASS ONLY — the "
     "brief's law: a kb=0 drop is un-anchored and NO blind fix rides "
     "it) + no in-window nav answer + the baselines landed")
need("\"(function(){try{var el=window.__boltTD;\"" in BA
     and "\"if(!el||!el.isConnected)return '0';\"" in BA
     and "\"el.click();return '1';\"" in BA
     and "\"if((window.__boltClickN||0)>\" + tdropClick0" in BA
     and "\"if(!((window.__boltPon||0)>\" + tdropPon0" in BA,
     "the repair expression: el.click() ON THE DOWN TARGET — atomic "
     "page-side gates (no click yet + the input ARRIVED: the dispatch "
     "worked, the synthesis failed) in one roundtrip")
need('"touch repair kb-click host=" + tdropHost' in BA
     and '" downToClick=" + ms' in BA,
     "THE PROOF LINE: 'touch repair kb-click host=<base> "
     "downToClick=<ms>' (the user-perceived delivery latency — the "
     "fix's own evidence channel)")
need('" downToClick=-1"' in BA
     and "int ponBit = (ponN > tdropPon0) ? 1 : 0;" in BA,
     "the drop line STAYS as the failure channel (the element-gone "
     "repair + the un-anchored classes keep their honest line)")
need("if (clickN > tdropClick0) { tdropAt = 0L; return; }" in BA,
     "the ~800 ms check reads the incremented counter -> clean, SILENT "
     "(the drop line STOPS for the covered class — the brief's own "
     "acceptance criterion)")
need("upAt - tdropAt > 250L || dx > 40f || dy > 40f" in BA
     and "if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()" in BA,
     "the tap-shape gate + the WebView-bounds gate KEPT (a normal "
     "clean tap stays SILENT — no regression)")
need("IME-corpse class, refused" in CH
     and "converges to the pre-IME values" in CH
     and "deferrable" in CH,
     "the investigated-and-refuted candidate rides the round record "
     "(defer-the-IME-hide-resize — the brief's candidate #1, refuted "
     "with evidence: the system resize is not deferrable app-side and "
     "Bolt's own padding already rides the beta36 mid-IME hold, the "
     "kbBarHidden release converges)")

print("B. T2 — THE TAIL-REQUEST BREAKDOWN (measurement-only)")
need("public final java.util.ArrayDeque<String> netTailRing =" in TAB,
     "THE TAIL RING on Tab (the bounded verdict-consult log)")
need("t.netTailRing.addLast(" in BA
     and "if (t.netTailRing.size() > 128) t.netTailRing.pollFirst();" in BA,
     "the ring records at noteNetTally (the ONE chokepoint every "
     "verdict site already rides) under netTallyMon, bounded at 128")
need("private void noteNetTally(WebView view, boolean blocked," in BA
     and "String reqBase, boolean mainFrame) {" in BA
     and BA.count("Fx.baseDomain(u.getHost())") == 6,   # beta76 re-point (2026-12-25): 6 -> 8 — the ad-network coverage round added its consult gate + the load-event grace's own noted-host line (both ride the same base-domain derivation law). beta78 re-point (2026-12-25): 8 -> 6 — THE CONTENT-CUT REVERT retired both beta76 legs (the over-blocked ADNET set + its grace classifier); the six standing sites are the original verdict chokepoints
     "noteNetTally's signature + ALL verdict call sites ride the "
     "base + the main-frame bit (base domains only — the "
     "no-secret-diag law)")
need("rst.netTailRing.clear();" in BA,
     "the ring resets with the document (beside the counters)")
need('"ux tail host=" + host' in BA
     and '" top=" + top' in BA
     and '" blocked=" + tb' in BA
     and '" allowed=" + ta' in BA
     and '" slowest=" + slowHost + " " + slowMs' in BA,
     "THE BREAKDOWN LINE: 'ux tail host=<base> top=<host:type:verdict "
     "xN>[;<entry2>] blocked=<n> allowed=<n> slowest=<host> <ms>'")
need("groups.get(y)[0] - groups.get(x)[0]" in BA
     and "Math.min(2, keys.size())" in BA,
     "the top-2 groups by count (the ad-initiator chain BY NAME — "
     "blockable — vs the page's own lazy resources — the careful "
     "trade)")
need("if (at < finishAt) continue;   // the tail window only" in BA
     and "fetch durations are not visible to" in BA,
     "the tail-window filter + the slowest holder named honestly (the "
     "latest-arriving consult's delay past the finish — the honest "
     "measurable proxy; the renderer-side fetch durations are not "
     "visible to the interceptor)")

print("C. THE FROZEN SET (the round touched NOTHING else)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in PR,
     "the E2 default stays ON (the beta72 promotion — 'do NOT touch "
     "it' honored again)")
need("THE VERDICT-LEARNING LEG" in BA
     and "darkVerdictDiskPut(ck, nativeDark);" in BA
     and "vt.applyWebDark(" in BA,
     "the verdict-gate + the learning leg + the allowed-bit re-assert "
     "stay byte-identical")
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
need('"dark e2 host=" + host + " engine=algdark"' in BA,
     "the E2 per-host diag line stays")
need('String pageHost = Fx.hostOf(' in BA
     and "tabOf(view)" in BA,
     "the beta69 consult fix stays (the tab-derived pageHost)")
need("window.__boltClickN=0;window.__boltClickAt=0;"
     in MH
     and "window.__boltPon=0;window.__boltPonAt=0;" in MH
     and MH.count("window.__boltPon++") == 2,
     "the beta73 click-registration counter stays byte-identical (THE "
     "SPLIT — the diagnostic the fix rides)")
need('"ux phases host="' in BA
     and '" commitToPaint="' in BA
     and '" adTailSettle="' in BA
     and '" tailReq="' in BA,
     "the beta73 finish-phase breakdown line stays")

print("D. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need("versionCode 254" in GRADLE
     and 'versionName "1.4.37-beta107"' in GRADLE,
     "build.gradle: versionCode 254 / versionName 1.4.37-beta107")
need(CH.find("## [1.4.37-beta74]") < CH.find("## [1.4.37-beta73]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CH.find("## [1.4.37-beta73]") < CH.find("## [1.4.37-beta72]"),
     "the About changelog order (beta74 at [0], beta73 slid to [1], "
     "beta72 to [2])")
need("test_v1495.py" in REL,
     "this gate is wired into release.sh (rung #166 — 165 live before)")
need(os.path.isfile(os.path.join(ROOT, "scripts/v1437b33/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b33/)")
need("FAILURE(S)" in REDTXT and "exit=1" in REDTXT,
     "the RED run failed-by-design on the pristine beta73 tree (the "
     "count from the transcript, never prose)")

print("E. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta75 re-point: the edge-nav tap probe is GREEN (the plain "
     "overlay + the observer + the intercept + the redirect-hop "
     "detector + the SERP preconnect; RED was 28 failures on the "
     "pristine beta74 tree — the transcript rides "
     "scripts/v1437b34/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1495: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1495: ALL GREEN — THE KEYBOARD-OPEN CLICK FIX (the "
      "__boltTD anchor + the repair leg at ~450 ms + the proof line + "
      "the failure channel) + THE TAIL-REQUEST BREAKDOWN (the ring + "
      "the 'ux tail' line) — rung #166")
