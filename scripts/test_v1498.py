#!/usr/bin/env python3
"""test_v1498.py — the v1.4.37-beta77 gate (THE MONOTONIC
REDIRECT-BAR FIX + THE TAP UP-ARRIVAL PROBE + THE REDIRECT-CHAIN
COLLAPSE; rung #169, counted from the run_gates extraction — 168 live
before this round). The brain's beta77 briefs (the user prompt's
monotonic-bar brief at MAINTAINER 4cebc1a + the repo-head
redirect-chain-collapse brief at 6a6436bd — the union the hands
shipped, both field-log reads honored): the owner's beta76 field log —
scores 12.33 / 13.91 / 13.45 IMPROVED (hanging=none everywhere, the
ad-network coverage WORKED, cricinfo 13.45 BEATS Via 14.17) with two
remaining complaints: (1) "the second reloads give the illusion that
bolt is not loading as fast — it is really just loading fully during
the SECOND progression of the top progress bar" (the double-load =
the google /url?q= -> www.youtube.com -> m.youtube.com chain; the
beta75 consolidation gated the bar VISIBILITY on a hop but NOT the
WIDTH — L16439 resets vProgress to 20dp on the www->m hop and the bar
re-progresses); (2) "tap registering still feels like an issue" (the
input probe names arrived=1 pon=0 + the 1052 ms late nav — the tap
REGISTERED, the delay was the CHAIN resolving).

T1 — THE MONOTONIC REDIRECT-BAR (the prompt's headline): the bar
width never resets/shrinks within a logical navigation — the
onPageStarted width=20dp reset is gated by !uxBarHop (a fresh load
resets; a redirect hop keeps the current width); onProgressChanged
clamps to max(current, newProgress-width) while uxBarHop; the Volt
sparkline floors the same way (capsuleFloorPct); the frozen beta75
GONE->VISIBLE gates stay; the bar completes at the FINAL hop's usable
(the per-hop measurement lines stay honest).

T2 — THE TAP UP-ARRIVAL PROBE (NO blind touch fix): the BoltWeb UP
counter read (the release witness — up=) + __boltPonAt (the page's
pointerup page-clock stamp — MediaHook's arm) + 'touch synth
arrived= up= downToPointer= downToClick=' naming UP-never-arrived vs
renderer-synth vs SPA-preventDefault.

T3 — THE REDIRECT-CHAIN COLLAPSE (the YT www hop eliminated): the
google /url?q= unwrap (the open-redirect guard: only an absolute
http(s) target; the adult/non-web/3rd-party doors re-run on the REAL
target) + the curated www.youtube.com -> m.youtube.com rewrite (the
DESKTOP-PREF guard: a site set to desktop is never rewritten; the
field-proven hop only — the widen-never-blind law) + the collapse's
own diag lines + ONE load (return true aborts the indirection hop).
The UA evidence on the record: the default UA is ALREADY the mobile
chromeUa (a UA change cannot remove the www->m hop — the rewrite is
the parity Via ships).

RED->GREEN (scripts/instant_load_probe_beta77.py): RED exit-1-by-
design on the pristine beta76 worktree (the tag v1.4.37-beta76; the
transcript scripts/v1437b36/red_instant_load_probe.txt) / GREEN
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
PC = rd("app/src/main/java/com/bolt/browser/util/PasskeyCompat.java")
REL = rd("scripts/release.sh")
CH = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
GRADLE = rd("app/build.gradle")
REDTXT = rd("scripts/v1437b36/red_instant_load_probe.txt")
try:
    RD = rd("app/src/main/java/com/bolt/browser/util/Redirects.java")
except Exception:
    RD = ""

print("A. T1 — THE MONOTONIC REDIRECT-BAR (the anchored double-progression fix)")
need("t == null || !t.uxBarHop" in BA
     and BA.count("t == null || !t.uxBarHop") == 2
     and "if (t == null || !t.uxBarHop) {\n                vProgress.getLayoutParams().width = Fx.dp(BrowserActivity.this, 20);" in BA
     and "if (t == null || !t.uxBarHop) setCapsuleProgress(8);" in BA,
     "THE START GATE: the width=20dp reset AND the Volt setCapsuleProgress(8) "
     "floor are both gated by !uxBarHop (a redirect hop keeps the current "
     "width — the hop never restarts the bar at 20dp)")
need("if (want < cur) want = cur;" in BA
     and "THE MONOTONIC HOP WIDTH" in BA,
     "THE PROGRESS CLAMP: while uxBarHop the strip width is "
     "max(current, newProgress-width) — never a jump back mid-chain")
need("private int capsuleFloorPct()" in BA
     and "capsuleFloorPct();" in BA,
     "THE VOLT SPARKLINE FLOOR: the spark's own monotonic clamp (the same "
     "one-progression law on both skins)")
need(BA.count("if (!(t != null && t.uxBarHop && barVisualHidden())") == 1
     and BA.count("if (!(bt != null && bt.uxBarHop && barVisualHidden())") == 1,
     "beta79 re-point (2026-12-25): the frozen beta75 GONE->VISIBLE gates "
     "stay at BOTH show sites (a suppressed hop never re-flashes — the "
     "gate's first clause, byte-identical; the beta79 completed-bar guard "
     "rides the second clause at each site)")
need("v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION" in BA
     and "rst.uxBarHop = srcOk && windowOk && noUserDown" in BA,
     "the beta75 consolidation + the hop detector stay (the frozen "
     "belt under the monotonic width)")
need("completeLoadBar(t, w, \"usable\")" in BA
     or 'completeLoadBar(t, w, "usable")' in BA,
     "the per-hop measurement stays honest (completeLoadBar still emits "
     "per doc — the bar completes at the FINAL hop's usable)")

print("B. T2 — THE TAP UP-ARRIVAL PROBE (NO blind touch fix)")
need("private long tdropUpArr0 = -1L;" in BA
     and "tdropUpArr0 = ((BoltWeb) at.web).inputUpSeq;" in BA,
     "THE UP BASELINE: the BoltWeb inputUpSeq read at the DOWN-note "
     "(the release witness the beta76 stamp planted — this round reads "
     "it)")
need("up1 = ((BoltWeb) w).inputUpSeq;" in BA
     and "int upBit = (tdropUpArr0 >= 0L && up1 > tdropUpArr0) ? 1 : 0;" in BA,
     "THE UP BIT at the check: the counter re-read comparison (up=0 = "
     "the UP never reached the WebView)")
need('"touch synth arrived="' in BA
     and '" up=" + upBit' in BA
     and '" downToPointer=" + downToPointer' in BA
     and '" downToClick=-1"' in BA,
     "THE SYNTH LINE: 'touch synth arrived=<0|1> up=<0|1> "
     "downToPointer=<ms|-1> downToClick=-1' — names "
     "UP-never-arrived vs renderer-synth vs SPA-preventDefault")
need("window.__boltPonAt=0;" in MH
     and MH.count("window.__boltPonAt=Date.now();") == 2,
     "THE POINTER STAMP: __boltPonAt rides BOTH the pointerup and "
     "touchend listeners (the renderer's first-synthesized-pointer "
     "witness — downToPointer's source)")
need("long downToPointer = -1L;" in BA
     and "ponAt - tdropPage0" in BA,
     "THE downToPointer COMPUTE: the page's own pointer stamp minus "
     "the DOWN snapshot's page clock (the honest per-page ms)")
need("window.__boltClickN=0;window.__boltClickAt=0;" in MH
     and MH.count("window.__boltPon++") == 2,
     "the beta73 click-registration counter stays (the split counters "
     "law untouched — the stamp ADDS, never replaces)")
need('"touch input arrived=" + arrivedBit' in BA
     and '" arrived=" + arrivedBit' in BA,
     "the beta76 drop line + companion line stay byte-identical (the "
     "synth line ADDS the release witness, never replaces)")

print("C. T3 — THE REDIRECT-CHAIN COLLAPSE (the google unwrap + the mobile rewrite)")
need("package com.bolt.browser.util;" in RD
     and "public static String unwrapGoogle(String url)" in RD
     and "public static String mobileRewrite" in RD
     and "private static String swapHost" in RD,
     "THE REDIRECTS CLASS: unwrapGoogle + mobileRewrite + the raw host "
     "swap (the chain-collapse mechanism)")
need('if (!(target.startsWith("http://") || target.startsWith("https://"))) return null;'
     in RD,
     "THE OPEN-REDIRECT GUARD: only an absolute http(s) q target ever "
     "unwraps (a search string / non-web scheme stays wrapped)")
need('!base.startsWith("google.")' in RD
     and '!path.equals("/url")' in RD
     and 'u.getQueryParameter("q")' in RD
     and 'u.getQueryParameter("url")' in RD,
     "THE UNWRAP SHAPE: the google-family base domain + the /url path + "
     "the q (or url) param — the verifiable SERP shapes")
need('"www.youtube.com".equals(host)' in RD
     and '"m.youtube.com"' in RD
     and "siteBool(host, \"desktop\", false)" in RD,
     "THE REWRITE SET + THE DESKTOP-PREF GUARD: the curated "
     "www.youtube.com->m.youtube.com hop only; a site the user set to "
     "desktop is NEVER rewritten (the same siteBool key applyUaFor "
     "reads)")
need('if (!authority.equalsIgnoreCase(fromHost)) return null;' in RD,
     "THE AUTHORITY LAW: the raw authority must equal the host (a "
     "port/userinfo-carrying authority never swaps — the belt covers "
     "it)")
need("String navUrl = url;" in BA
     and "Redirects.unwrapGoogle(navUrl)" in BA
     and "Redirects.mobileRewrite(" in BA
     and "if (!navUrl.equals(url)) {" in BA
     and "view.loadUrl(navUrl);" in BA
     and "return true;" in BA,
     "THE TRANSFORM: shouldOverrideUrlLoading re-runs the whole normal "
     "flow on the TRANSFORMED url; the final leg loads it ONCE "
     "(return true aborts the indirection hop)")
need('"redirect unwrap from=google q="' in BA
     and '"mobile rewrite host=www.youtube.com->m.youtube.com"' in BA,
     "THE COLLAPSE'S DIAG LINES: base domains only (the no-secret-diag "
     "law)")
need("if (prefs.blockAdult() && FilterEngine.get().isAdultHost(host))" in BA
     and 'String host = Fx.hostOf(navUrl);' in BA,
     "THE DOORS JUDGE THE REAL TARGET: the adult door reads the "
     "transformed host (never the google indirection)")
need('navUrl.startsWith("http") ) {' in BA
     and "armCosmeticDocStart(view, navUrl)" in BA
     and "armUserscriptsDocStart(view, navUrl)" in BA,
     "the ux-nav LINK stamp + the doc-start arms ride the TRANSFORMED "
     "nav (the attribution + the cosmetic registration stay correct "
     "through the collapse)")
need("installUserscript(navUrl);" in BA,
     "the userscript .user.js door reads the TRANSFORMED url (an "
     "unwrapped target still hits the install door)")
need('return "Mozilla/5.0 (Linux; Android 10; K)' in PC
     and 'uaIndex()' in TAB,
     "THE YT UA PARITY EVIDENCE (the round's investigation, on the "
     "record): the default UA is ALREADY the mobile chromeUa (idx 0 -> "
     "chromeUa; the arrays' Default (mobile) first entry) — the "
     "www->m hop is the server's redirect FOR that UA; the parity is "
     "the rewrite, never a UA change")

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
need("private static final java.util.HashSet<String> ADNET_HOSTS" not in FE
     and "isAdNetworkHost(reqHost)" not in BA,
     "beta78 re-point (2026-12-25): the beta76 ad-network coverage is "
     "REVERTED (the over-block cut the cricinfo stories — the set + both "
     "consult sites retired; the standard lists' own verdicts ride; the "
     "content-integrity probe instant_load_probe_beta78 gates every "
     "future addition)")
need("if (t.uxStartAt <= 0L) return;         // beta71: anchor at START"
     in BA,
     "the beta71 watchdog bar stays")
need("private boolean edgeNavObserveDown(android.view.MotionEvent e)" in BA
     and "private boolean edgeNavOwnsPoint(android.view.MotionEvent e)" in BA
     and "edgeNavTracking = edgeNavObserveDown(e);" in BA,
     "the beta75 edgeNav observe-on-DOWN fix stays")
need("private void specPreconnectSerp(WebView view, String url)" in BA,
     "the beta75 SERP preconnect stays")
need("private void uxLoadSlowNote(Tab t, WebView w, long myGen)" in BA
     and '"ux loadslow host="' in BA,
     "the beta76 load-time slowest measure stays")
need("private void touchDropRepair(long myDown)" in BA
     and "window.__boltTD" in BA
     and '"touch repair kb-click host=" + tdropHost' in BA,
     "the beta74 keyboard-open click fix stays byte-identical")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L"
     in BA,
     "the unclamped measurement layer stays")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix retirement stays")
need("var vv=window.visualViewport;" in BA
     and "vv.offsetLeft+vx/vv.scale" in BA,
     "the beta76 visualViewport pinch mapping stays")

print("E. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "build.gradle: versionCode 266 / versionName 1.4.37-beta117")
need(CH.find("## [1.4.37-beta77]") < CH.find("## [1.4.37-beta76]")  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CH.find("## [1.4.37-beta76]") < CH.find("## [1.4.37-beta75]"),
     "the About changelog order (beta77 at [0], beta76 slid to [1], "
     "beta75 to [2])")
need("test_v1498.py" in REL,
     "this gate is wired into release.sh (rung #169 — 168 live before)")
need(os.path.isfile(os.path.join(ROOT,
        "scripts/v1437b36/red_instant_load_probe.txt")),
     "the RED transcript exists (scripts/v1437b36/)")
need("FAILURE(S)" in REDTXT and "exit=1" in REDTXT,
     "the RED run failed-by-design on the pristine beta76 tree (the count "
     "from the transcript, never prose)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta78 re-point: the content-integrity probe is GREEN (the revert "
     "static pins + the extraction + the truth table with the honest "
     "peterlowe split + the real fixture leg + the cricinfo page sim + "
     "the gate-keeper law; RED was 8 failures on the pristine beta77 "
     "tree — the transcript rides "
     "scripts/v1437b37/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1498: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1498: ALL GREEN — THE MONOTONIC REDIRECT-BAR (the hop never "
      "resets the width; the frozen GONE->VISIBLE belt) + THE TAP "
      "UP-ARRIVAL PROBE (the synth line + the pointer stamp; NO blind fix) "
      "+ THE REDIRECT-CHAIN COLLAPSE (the google unwrap + the mobile "
      "rewrite + the guards + the UA-parity evidence)")
sys.exit(0)
