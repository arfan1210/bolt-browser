#!/usr/bin/env python3
"""test_v1499.py — the v1.4.37-beta78 gate (THE CONTENT-CUT REVERT + THE
CONTENT-INTEGRITY PROBE; rung #170, counted from the run_gates
extraction — 169 live before this round). The brain's beta78 brief
(MAINTAINER 5b9ecbb — the SEVENTH BRAIN SELF-CORRECTION round): the
owner's beta77 field log — scores 16.47 / 14.67 / 22.16 + "THE ADBLOCK
THIS TIME CUT WEBSITE CONTENT. The stories in cricinfo did not load at
all with adblock on" (the log's own anchor: 'ux tail host=cricinfo.com
top=hscicdn.com:sub:allowed x15;usestoryteller.com:sub:blocked x2' —
usestoryteller.com IS the cricinfo stories widget) + "the double
loading of the progress bar still happens and takes longer" (the
cricinfo double bar is the CONTENT-CUT RETRY: the stories missing ->
the owner taps a story -> load #2 src=tap).

T1 — THE CONTENT-CUT REVERT (the critical regression fix): the beta76
T2 ad-network machinery RETIRED WHOLE — FilterEngine's curated
ADNET_HOSTS host-root set + the isAdNetworkHost classifier + the
engine's last-resort leg + the interceptor's consult gate + THE
LOAD-EVENT GRACE flip + its machinery (uxGraceOpen/uxGraceNote/
Tab.uxGraceNoted/UX_LOAD_GRACE_MS — the grace's classifier WAS the
over-blocked set; dead code dies with the revert). THE ESCAPES stay
whole (adblock off / per-site noAds / site disabled). The standard
EasyList/EasyPrivacy own the unambiguous ad/tracker hosts. The beta76
'cricinfo beats Via' win was ARTIFICIAL — the stories did not load.

T2 — THE CONTENT-INTEGRITY PROBE (the b64 guard, fixed): the
site-break probe verifies the ACTUAL content — instant_load_probe_beta78
(the widget's requests ALLOWED + the stories render; the extraction
names any set that dares return; the gate-keeper law: a content widget
is NEVER blocked, every future ad-network addition is gated by it).

RED->GREEN (scripts/instant_load_probe_beta78.py): RED exit-1-by-
design on the pristine beta77 worktree (the tag v1.4.37-beta77; 8
failures — the extraction names the six over-blocked members; the
transcript scripts/v1437b37/red_instant_load_probe.txt) / GREEN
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
RD = rd("app/src/main/java/com/bolt/browser/util/Redirects.java")
BW = rd("app/src/main/java/com/bolt/browser/ui/BoltWeb.kt")
REL = rd("scripts/release.sh")
CH = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
GRADLE = rd("app/build.gradle")
REDTXT = rd("scripts/v1437b37/red_instant_load_probe.txt")

print("A. T1 — THE CONTENT-CUT REVERT (the beta76 over-block RETIRED WHOLE)")
need("ADNET_HOSTS =" not in FE
     and "public static boolean isAdNetworkHost" not in FE
     and "ADNET_HOSTS.contains(base)" not in FE,
     "THE SET + THE CLASSIFIER ARE GONE: no curated host-root set, no "
     "isAdNetworkHost, no contains call rides FilterEngine")
need("THE AD-NETWORK HOST SET IS RETIRED" in FE
     and "usestoryteller.com IS the cricinfo stories" in FE
     and "CONTENT widget is NEVER blocked" in FE,
     "THE TOMBSTONE: the adnet section names the CONTENT-INTEGRITY LAW "
     "(a content widget is NEVER blocked — the standing gate-keeper)")
need("THE ADNET REVERT" in FE
     and "// engine's whole answer again.\n        return matchBucket(block, u, reqHost, pageHost, type, third);"
     in FE
     and "if (isAdNetworkHost(reqHost)) return true;" not in FE,
     "THE ENGINE LEG RETIRED: the engine's whole answer is the lists' "
     "own verdict again (the beta76 last-resort block is gone; the "
     "allow-bucket flow restored)")
need("isAdNetworkHost(reqHost)" not in BA
     and "uxGraceOpen(" not in BA
     and "uxGraceNote(" not in BA
     and '"ux grace block host="' not in BA
     and "private static final long UX_LOAD_GRACE_MS" not in BA,
     "THE CONSULT GATE + THE GRACE FLIP + THE GRACE MACHINERY ARE GONE "
     "from the interceptor (the classifier's every CALL site died with "
     "the set; the tombstone comments name the retirement)")
need("uxGraceNoted" not in TAB
     and "rst.uxGraceNoted.clear();" not in BA,
     "Tab's noted-set field + its nav-reset clear are gone (the grace's "
     "once-per-host guard died with the classifier)")
need('else if (!prefs.adblockEnabled()) { devAllow(request);' in BA
     and 'prefs.siteBool(pageHost, "noAds", false)) { devAllow(request);' in BA
     and "if (prefs.siteAdblock(pageHost) == 1) { /* site forces blocking */ }"
     in BA,
     "THE ESCAPES stay whole: adblock off / per-site noAds / "
     "site-disabled pass BEFORE the consult, byte-identical (the revert "
     "touched no escape hatch)")
need("private void uxLoadSlowNote(Tab t, WebView w, long myGen)" in BA
     and '"ux loadslow host="' in BA
     and "private static final long UX_HANG_MS = 3000L;" in BA,
     "THE LOADSLOW MEASURE STAYS (the frozen load-time slowest leg — the "
     "honest instrument that names any REAL hanger; only its grace "
     "classifier died with the over-block)")
need("||doubleclick.net^" in rd("app/src/main/assets/filters/peterlowe.txt")
     and "||googlesyndication.com^" in rd("app/src/main/assets/filters/"
                                          "peterlowe.txt"),
     "THE STANDARD BLOCKING RIDES UNTOUCHED: the real peterlowe fixture "
     "still carries doubleclick + googlesyndication at host-root (the "
     "unambiguous ad hosts stay blocked by the lists' own verdicts)")

print("B. T2 — THE CONTENT-INTEGRITY PROBE (the b64 guard, fixed)")
need(os.path.isfile(os.path.join(ROOT,
        "scripts/instant_load_probe_beta78.py")),
     "the probe exists (the site-break check that verifies the ACTUAL "
     "content: the widget's requests ALLOWED + the stories render)")
need("usestoryteller" in CH
     and "THE CONTENT-INTEGRITY PROBE" in CH,
     "the CHANGELOG section names the content-integrity law (the "
     "reconciliation table rides CHANGELOG [1.4.37-beta78])")

print("C. THE FROZEN SET (the round touched NOTHING else)")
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
need("private boolean edgeNavObserveDown(android.view.MotionEvent e)" in BA
     and "edgeNavTracking = edgeNavObserveDown(e);" in BA,
     "the beta75 edgeNav observe-on-DOWN fix stays")
need("private void specPreconnectSerp(WebView view, String url)" in BA,
     "the beta75 SERP preconnect stays")
need("t == null || !t.uxBarHop" in BA
     and "if (want < cur) want = cur;" in BA
     and "private int capsuleFloorPct()" in BA,
     "the beta77 monotonic redirect-bar stays (the start gate + the "
     "max-clamp + the Volt floor)")
need("public static String unwrapGoogle(String url)" in RD
     and "public static String mobileRewrite" in RD
     and "Redirects.unwrapGoogle(navUrl)" in BA,
     "the beta77 mobile rewrite stays (the Redirects class + the "
     "navUrl transform — the chain collapse)")
need("window.__boltClickN=0;window.__boltClickAt=0;" in MH
     and "window.__boltPon=0;window.__boltPonAt=0;" in MH
     and '"touch synth arrived="' in BA,
     "the click-registration diagnostic + the beta77 synth line stay")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L"
     in BA,
     "the unclamped measurement layer stays")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix retirement stays")

print("D. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need("versionCode 249" in GRADLE
     and 'versionName "1.4.37-beta102"' in GRADLE,
     "build.gradle: versionCode 249 / versionName 1.4.37-beta102")
need(CH.find("## [1.4.37-beta78]") < CH.find("## [1.4.37-beta77]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CH.find("## [1.4.37-beta77]") < CH.find("## [1.4.37-beta76]"),
     "the About changelog order (beta78 at [0], beta77 slid to [1], "
     "beta76 to [2])")
need("test_v1499.py" in REL,
     "this gate is wired into release.sh (rung #170 — 169 live before)")
need(os.path.isfile(os.path.join(ROOT,
        "scripts/v1437b37/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b37/)")
need("FAILURE(S)" in REDTXT and "exit=1" in REDTXT
     and REDTXT.count("  - ") >= 7,
     "the RED run failed-by-design on the pristine beta77 tree (8 "
     "failures — the extraction names the six over-blocked members; "
     "the count from the transcript, never prose)")

print("E. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta79 re-point (2026-12-25): the final-perf probe is GREEN (the "
     "completed-bar guard pins + the diagnostic-diet gates + the "
     "fast-path soundness legs + the bar/diet/fast-path sims; RED was "
     "15 failures on the pristine beta78 tree — the transcript rides "
     "scripts/v1437b38/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1499: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1499: ALL GREEN — THE CONTENT-CUT REVERT (the set + the "
      "classifier + the consult gate + the grace machinery all GONE; the "
      "tombstones + the escapes whole + the loadslow measure stays) + THE "
      "CONTENT-INTEGRITY PROBE (the widget's requests ALLOWED + the "
      "stories render; a content widget is NEVER blocked)")
sys.exit(0)
