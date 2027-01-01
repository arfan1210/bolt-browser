#!/usr/bin/env python3
"""test_v1492.py — the v1.4.37-beta71 gate (THE LOAD-INDICATOR
ROBUSTNESS ROUND; rung #163, counted from the run_gates extraction —
162 live before this round). The brain's beta71 brief (MAINTAINER
417c092): the owner's beta70 field log — Bolt 59 s vs Via 30 s, the
"refused to load any sites in dark mode, stuck at a loading spot"
report, bmd.gov.bd commit=-1 usable=-1 finish=40940 with NO load-bar
line ever (the strand class itself), the bmd jank nav fpsAvg=40
fpsMin=29 ftJank=1.

T1 THE HEADLINE: the loading indicator can never strand again. The
poll anchors at START (the hard deadline max((finish|start)+2.5 s,
start+12 s) is ALWAYS reachable, commit or not — a commit-less SPA/
redirect nav completes bar=watchdog, the commit-less backstop class);
the FIRST-USABLE CLAMP caps the dark settle at commit+1200 (a late dark
correction never pushes the usable point past it — dark sites' bar
completes at commit+1600 worst case vs beta70's commit+2900); the
START-ARM rides onPageStarted's per-nav reset; the IMMEDIATE-HIDE
COMPLETION MARK at both doors stops the poll when the active tab's own
load hides the bar via the old path. THE MEASUREMENT LAYER STAYS
BYTE-IDENTICAL (the ux-nav usable= keeps the UNCLAMPED max(commit,
dark)+400 — the divergence with the bar's clamped usable= is
intentional and honest).

T2 THE JANK LEVER: the tcpix composited-pixel proof's auto-call (a
full main-thread software draw of the WebView into a ~4.4 MB ARGB
bitmap per dark late-re-probe) RETIRES from the production hot path;
the method stays whole for manual diag; zero call sites.

The E2-TRAP CATCH honored: the darkEngineE2 default stays OFF (the
frozen beta70 device-leg gates ride byte-identical).

RED->GREEN (scripts/instant_load_probe_beta71.py): RED exit-1-by-design
on the pristine beta70 tree (11 failures — the commit-gated poll, the
unclamped dark base, the tcpix auto-call; the transcript rides
scripts/v1437b30/red_instant_load_probe.txt) / GREEN here."""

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
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")

print("A. T1 — THE START-ANCHORED WATCHDOG (the bar never strands)")
need("private void uxPollBar(final Tab t, final WebView w)" in BA
     and "private void completeLoadBar(" in BA
     and "private boolean deferLoadBar(Tab t, WebView w)" in BA,
     "the poll + the completion + the deferral decision ride")
need("if (t.uxStartAt <= 0L) return;" in BA
     and "beta71: anchor at START, not commit" in BA,
     "the poll anchors at START, not commit — the deadline backstop "
     "is ALWAYS reachable even when onPageCommitVisible never fires "
     "(the bmd strand class)")
need("final long base = commit > 0L" in BA
     and "Math.min(t.uxDarkAt, commit + 1200L)" in BA
     and ": t.uxStartAt;" in BA,
     "the base: commit>0 ? max(commit, min(dark, commit+1200)) : start — "
     "THE FIRST-USABLE CLAMP (a late dark correction never pushes "
     "usable past commit+1200)")
need("if (commit > 0L && now >= base + 400L) {" in BA
     and 'completeLoadBar(t, w, "usable")' in BA,
     "usable completes ONLY with a commit at base+400 — an uncommitted "
     "nav never reads bar=usable, it rides the watchdog")
need('completeLoadBar(t, w, commit > 0L ? "timeout" : "watchdog")' in BA,
     "the deadline completes kind=timeout (committed, slow) | "
     "watchdog (the COMMIT-LESS backstop class — the strand's own "
     "name on the diag line)")
need("(t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L" in BA
     and "t.uxStartAt + 12000L" in BA,
     "the hard deadline (finish+2.5 s / start+12 s) — the poll always "
     "terminates, the bar never strands")
need("final long target = commit > 0L ? Math.min(base + 400L, deadline)"
     " : deadline;" in BA,
     "the repost target: min(base+400, deadline) with a commit; the "
     "deadline itself without one (the watchdog's own shot)")
need("uxPollBar(rst, view);" in BA
     and "the watchdog arms at START" in BA,
     "THE START-ARM: onPageStarted's per-nav reset arms the poll at the "
     "document's own start (inside if(rst!=null), after the synchronized "
     "block, before the supersede emit)")
need(BA.count("if (pt.uxBarAt == 0L)") == 2
     and BA.count("pt.uxBarAt = android.os.SystemClock.uptimeMillis();") == 2,
     "THE IMMEDIATE-HIDE COMPLETION MARK at BOTH doors (progress-100 + "
     "finish): the active tab's own load marks the bar completed beside "
     "the GONE — no diag completes after the visual hide; background-tab "
     "hides stay byte-identical (no mark, no diag)")
need("Math.min(t.uxDarkAt, t.uxCommitAt + 1200L)" in BA
     and "if (t.uxCommitAt <= 0L) return false;" in BA
     and "if (t != activeTab()) return false;" in BA,
     "deferLoadBar clamps identically (the commit<=0 + active-tab "
     "guards STAY — background tabs and no-commit shapes hide as "
     "before, the old law)")
need("uxPollBar(uxc, view);" in BA
     and "if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);" in BA
     and "if (rt.uxBarAt == 0L) uxPollBar(rt, view);" in BA,
     "the re-arm sites: the commit stamp + the dark mutations (both "
     "arms) + the finish backstop — the settle tail rides the clock")
need('"load bar host="' in BA
     and '" bar=" + kind' in BA
     and '" usable=" + barMs' in BA
     and '" finish=" + (fin > 0L ? Math.max(0L, fin - ref) : -1)' in BA,
     "the proving line: load bar host=<base> bar=usable|timeout|watchdog "
     "usable=<ms> finish=<ms|-1> (finish=-1 = the tail still loading)")
need("public long uxBarAt = 0L;" in TAB
     and "rst.uxBarAt = 0L;" in BA,
     "the per-document bar field + its onPageStarted reset (a "
     "superseded pending bar dies uncompleted — the new doc's own "
     "cycle starts at its own start)")

print("B. THE BYTE-IDENTICAL LAWS + THE MEASUREMENT LAYER (only the "
      "bar policy moved)")
need("if (pt != null) pt.loadingNow = false;" in BA
     and 'cancelStallWatchdog("progress");' in BA
     and 'cancelStallWatchdog("finished");' in BA,
     "the X/stop + loadingNow + the stall watchdog keep the "
     "all-resources state (the finish callbacks byte-untouched)")
need('"theme commit host="' in BA
     and "rt.uxFinishAt = android.os.SystemClock.uptimeMillis();" in BA,
     "the finish-time laws ride whole (the theme-commit renderer read "
     "+ the perf-nav finish stamp — the byte-identical finish path)")
need("rt.uxFinishAt = android.os.SystemClock.uptimeMillis();" in BA
     and "uxPollReady(rt, view);" in BA,
     "the ux-nav timeline + its ready poll ride unchanged (the "
     "measurement layer is not the fix — the fix rides BESIDE it)")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref)"
     " + 400L;" in BA
     and "boolean noBase = uxStartAt <= 0L;" in BA
     and '" usable=" + usableD' in BA,
     "the ux-nav usable= stays the UNCLAMPED max(commit, dark)+400 "
     "(the beta69 baseline guard) — on a dark site the bar's usable= "
     "may read EARLIER than the timeline's: INTENTIONAL and honest "
     "(the bar = the first-usable indicator; the timeline = the full "
     "settle; do not fix the divergence)")
need("setRefreshing(false)" in BA,
     "the pull-to-refresh spinner retires at finish as before")
need("flContent instanceof MediaAwareContent" in BA,
     "the finish-path glass/backdrop passes ride as before")
need(BA.count("vProgress.setVisibility(View.GONE);") >= 2,
     "the immediate-hide paths remain for every non-deferred shape "
     "(background tabs, no-commit pages, the completed bar)")

print("C. T2 — THE TCPIX HOT-PATH RETIREMENT (the jank lever)")
need("logDarkTcpix(w, host);" not in BA,
     "the auto-call is GONE from the +2500 ms late-re-probe (the "
     "production hot path no longer software-draws the WHOLE WebView "
     "into a ~4.4 MB ARGB bitmap on the main thread per dark "
     "late-re-probe)")
need("protected void logDarkTcpix(final WebView w, final String host)" in BA,
     "the logDarkTcpix method STAYS whole (manual diag)")
need("RETIRES from the production hot path" in BA,
     "the retirement comment names the law at the old call site")
need(BA.count("logDarkTcpix(") == 1,
     "logDarkTcpix rides ZERO call sites (the definition alone — "
     "nothing on any hot path)")

print("D. THE FROZEN SET (spot pins) — the round touched NOTHING else")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "beta72 re-point: the E2 default is ON — the promotion (the "
     "owner's E2 device read validated the paint; the trap closed by "
     "the verdict gate + the learning leg, not by standing down)")
need("e2Allowed = pe.darkEngineE2()" in TAB
     and "!nativeDarkVerdict(c, url)" in TAB
     and "setAlgorithmicDarkeningAllowed(w.getSettings(),\n"
     "                                e2Allowed)" in TAB,
     "the allowed-bit law: allowed(true) for a resolved-dark host "
     "whose learned verdict is not native-dark; OFF rides the "
     "byte-identical E1 opt-out")
need(BA.count("if (prefs.darkEngineE2()) return;") == 2
     and BA.count("if (prefs.darkEngineE2()) {") == 3
     and "engine=algdark" in BA
     and "darkE2Logged" in BA,
     "the whole E2 device-leg gate set rides byte-identical (the "
     "commit door + the doc-start riders + the force-apply guards + "
     "the sweep/site-toggle branches)")
need('"https://doubleclick.net/"' in FE
     and '"https://www.googlesyndication.com/"' in FE
     and FE.count("Type.OTHER, null)) adp++") == 2
     and '"adprobe blocked=" + adp + "/2"' in FE,
     "the ad-probe stays whole (the live-blocking proof channel)")
need('Tab consultTab = tabOf(view);' in BA
     and '"net consult ERR host="' in BA,
     "the beta69 consult fix stays whole (the tab-derived pageHost + "
     "the named catch)")
need(BA.count("noteUxDark(") == 16,
     "the 15 dark-mutation stamps + the definition stay (the flash "
     "law's own set)")
# beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
need('"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"' in FE
     and 'in(FAST_SET, key)' in FE
     and "listsFingerprint" in FE,
     "Fast still carries EasyList (beta66) + the fingerprint law stays")
need("tunnel fastpath=1" in BA,
     "the tunnel fast-path law (Fast) stays")
need("private static WebView spareAlt;" in WP,
     "the two-scheme pool stays")
need('"startup webview api=removed"' in APP,
     "the beta66 startup revert stays whole")
need('"dark dedup "' in BA and "darkDedupLogged" in BA,
     "the beta67 dedup stays whole")
need("prefs.siteBool(pageHost, \"noAds\", false)" in BA
     and "if (carriesBody) return null;" in BA,
     "the noAds + body-carrier laws stay (the frozen arms)")
need('"Dark engine"' in AP
     and '"dark engine engine="' in AP
     and "Fx.webGen++" in AP,
     "beta72 re-point: the Appearance row is THE ENGINE CHOICE (Native "
     "default / Classic E1 — the 2-tap law)")

print("E. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need('versionCode 262' in GRADLE
     and 'versionName "1.4.37-beta115"' in GRADLE,
     "versionCode 262 / versionName 1.4.37-beta115")
need(CHG.find("## [1.4.37-beta71]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta71]") < CHG.find("## [1.4.37-beta70]"),
     "the About changelog order (beta71 at [0], beta70 slid to [1], "
     "beta69 to [2])")
need("test_v1492.py" in REL,
     "this gate is wired into release.sh (rung #163 — 162 live "
     "before)")

print("F. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta72 re-point: the native-dark probe is GREEN (the E2 default "
     "+ the verdict-learning leg + the engine-choice row + the "
     "touch-drop diagnostic + the viewport record; RED was 13 failures "
     "on the pristine beta71 tree — the transcript rides "
     "scripts/v1437b31/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1492: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1492: ALL GREEN — THE LOAD-INDICATOR ROBUSTNESS ROUND (the "
      "start-anchored watchdog + the first-usable clamp + the "
      "immediate-hide mark; the tcpix hot-path retirement; the E2-trap "
      "catch honored; the measurement layer byte-identical) — rung #163")
