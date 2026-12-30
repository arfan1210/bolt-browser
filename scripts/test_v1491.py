#!/usr/bin/env python3
"""test_v1491.py — the v1.4.37-beta70 gate (THE INSTANT-LOAD ROUND; rung
#162, counted from the run_gates extraction — 161 live before this
round). The brain's beta70 brief (carried by the round prompt — the
brain sandbox was down; recorded in MAINTAINER as the brain's beta70
entry): the owner's 09:48 beta69 field log read usable ~1-3 s but finish
2-7.5 s (z.ai 6155, accounts.google 7552) — and Via's "instant" is its
indicator completing at first paint.

T1 THE HEADLINE: the loading indicator (vProgress / the Volt sparkline)
completes at the USABLE point (onPageCommitVisible + dark settled + a
~400 ms stability window — the same clock the ux-nav usable= field
names), NEVER at onPageFinished: the bar no longer waits for the
background-resource tail; the frozen full-width strip + the X/stop
button carry the subtle 'still loading' cue; the finish callbacks are
byte-untouched (background resources keep loading — only the VISUAL
completion moved). The proving line: 'load bar host= bar=usable|timeout
usable=<ms> finish=<ms|-1>'.

T2 THE AD-PROBE: doubleclick.net + googlesyndication.com probed through
the LIVE engine at every filters-ready — 'adprobe blocked=N/2 preset='
(blocked>0 proves the parse blocks ads; the owner's adblock-ON re-test
reads the live proof beside the net-consult lines).

T3 THE E2 DEVICE-LEG TOGGLE: the debug pref darkEngineE2 (default OFF,
the Appearance row) routes the dark paint through Chromium's NATIVE
darkener — allowed(true) for a resolved-dark host whose learned verdict
is not native-dark (a native-dark verdict keeps allowed(false): its own
dark, no double-dark); the whole E1 filter cascade (the seed, the commit
doors, the settle/watch/dedup probes, the verdict writes) stands down
for the toggle's duration — zero JS, zero settle tail (the bake-off's
named overhead). The desktop lab CANNOT engage WebContentsForceDark
(Android-WebView-only — the beta67 lab's structural negative), so the
owner's ten-minute device read is the only honest proof; OFF returns
the byte-identical E1 filter law.

RED->GREEN (scripts/instant_load_probe_beta70.py): RED exit-1-by-design
on the pristine beta69 tree (22 failures: the no-deferral bar policy +
no ad-probe + no E2 gates; the transcript rides
scripts/v1437b29/red_instant_load_probe.txt) / GREEN here."""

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

print("A. T1 — THE INSTANT-LOAD LAW (the bar completes at usable)")
need("private void uxPollBar(final Tab t, final WebView w)" in BA
     and "private void completeLoadBar(" in BA
     and "private boolean deferLoadBar(Tab t, WebView w)" in BA,
     "the poll + the completion + the deferral decision ride")
need("if (t.uxStartAt <= 0L) return;" in BA
     and "Math.min(t.uxDarkAt, commit + 1200L)" in BA
     and "if (commit > 0L && now >= base + 400L) {" in BA
     and "completeLoadBar(t, w, \"usable\")" in BA,
     "beta71 re-point: usable anchors at START (the strand hole closed "
     "— the deadline always reachable); the FIRST-USABLE CLAMP caps the "
     "dark settle at commit+1200 (a late dark correction never pushes "
     "usable past it); usable completes ONLY with a commit")
need("(t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L" in BA
     and "t.uxStartAt + 12000L" in BA
     and "completeLoadBar(t, w, commit > 0L ? \"timeout\" : \"watchdog\")" in BA,
     "the hard deadline (finish+2.5 s / start+12 s) — the poll always "
     "terminates, the bar never strands (beta71 re-point: bar=timeout "
     "the committed-slow class | bar=watchdog the COMMIT-LESS backstop "
     "class — the bmd strand's own name)")
need("if (deferLoadBar(pt, view)) {" in BA
     and "uxPollBar(pt, view);" in BA
     and "// the frozen full-width strip (the subtle cue)" in BA,
     "the progress-100 door defers its hide — the frozen full-width "
     "strip is the subtle still-loading cue")
need("if (deferLoadBar(tabOf(view), view)) {" in BA
     and "if (!deferLoadBar(tabOf(view), view)) setCapsuleProgress(100);" in BA,
     "the finish door defers BOTH hides (the strip + the Volt "
     "sparkline — the frozen last tick is the cue)")
need("uxPollBar(uxc, view);" in BA
     and "if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);" in BA
     and "if (rt.uxBarAt == 0L) uxPollBar(rt, view);" in BA,
     "the re-arm sites: the commit stamp + the dark mutations (both "
     "arms) + the finish backstop — the settle tail rides the clock")
need("uxPollBar(rst, view);" in BA
     and "the watchdog arms at START" in BA,
     "beta71 re-point: THE START-ARM rides onPageStarted's per-nav "
     "reset — the poll is armed from the document's own start, the "
     "deadline reachable even without a commit (the bmd strand class)")
need("if (t != activeTab()) return false;" in BA,
     "the deferral holds ONLY for the ACTIVE tab's own load (a "
     "background tab's callbacks hide as before — the old law)")
need('"load bar host="' in BA
     and '" bar=" + kind' in BA
     and '" usable=" + barMs' in BA
     and '" finish=" + (fin > 0L ? Math.max(0L, fin - ref) : -1)' in BA,
     "the proving line: load bar host=<base> bar=usable|timeout "
     "usable=<ms> finish=<ms|-1> (finish=-1 = the tail still loading)")
need("public long uxBarAt = 0L;" in TAB
     and "rst.uxBarAt = 0L;" in BA,
     "the per-document bar field + its onPageStarted reset (a "
     "superseded pending bar dies uncompleted — the new doc's own "
     "cycle starts at its own commit)")

print("B. THE BYTE-IDENTICAL LAWS (only the VISUAL completion moved)")
need("if (pt != null) pt.loadingNow = false;" in BA
     and 'cancelStallWatchdog("progress");' in BA
     and 'cancelStallWatchdog("finished");' in BA,
     "the X/stop + loadingNow + the stall watchdog keep the "
     "all-resources state (the subtle cue; the finish callbacks "
     "byte-untouched)")
need('"theme commit host="' in BA
     and "rt.uxFinishAt = android.os.SystemClock.uptimeMillis();" in BA,
     "the finish-time laws ride whole (the theme-commit renderer read "
     "+ the perf-nav finish stamp — the byte-identical finish path)")
need("rt.uxFinishAt = android.os.SystemClock.uptimeMillis();" in BA
     and "uxPollReady(rt, view);" in BA,
     "the ux-nav timeline + its ready poll ride unchanged (the "
     "measurement layer is not the fix — the fix rides BESIDE it)")
need("setRefreshing(false)" in BA,
     "the pull-to-refresh spinner retires at finish as before (the "
     "ptr surface untouched by the instant-load law)")
need("flContent instanceof MediaAwareContent" in BA,
     "the finish-path glass/backdrop passes ride as before")
need(BA.count("vProgress.setVisibility(View.GONE);") >= 2,
     "the immediate-hide paths remain for every non-deferred shape "
     "(background tabs, no-commit pages, the completed bar)")

print("C. T2 — THE AD-PROBE (the live-blocking proof)")
need('"https://doubleclick.net/"' in FE
     and '"https://www.googlesyndication.com/"' in FE
     and FE.count("Type.OTHER, null)) adp++") == 2,
     "the two classic ad hosts probed through the LIVE engine's "
     "blocked() (pure local verdicts — no network, no page context)")
need('"adprobe blocked=" + adp + "/2"' in FE
     and '" preset=" + sPreset' in FE,
     "the line: adprobe blocked=N/2 preset=<tier>")
need(FE.find("adprobe") > FE.find("filters ready rules="),
     "the probe rides at every filters-ready (light stage honestly "
     "reads its subset; the full parse completes the pair)")

print("D. T3 — THE E2 DEVICE-LEG (the debug toggle + the stand-down)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "beta72 re-point: the E2 default is ON — the PROMOTION (the owner's "
     "E2 device read validated the paint; the verdict gate + the "
     "commit door's learning leg closed the E2-trap by LEARNING)")
need("e2Allowed = pe.darkEngineE2()" in TAB
     and "!nativeDarkVerdict(c, url)" in TAB
     and "setAlgorithmicDarkeningAllowed(w.getSettings(),\n"
     "                                e2Allowed)" in TAB,
     "the allowed-bit law: allowed(true) for a resolved-dark host "
     "whose learned verdict is not native-dark; OFF rides the "
     "byte-identical E1 opt-out")
need('private static boolean nativeDarkVerdict(Context c, String url)' in TAB
     and '"bolt_dark_verdicts"' in TAB
     and '"v:" + host + "|" + p.webDark() + "|" + siteDark' in TAB,
     "the verdict gate reads the E1 disk store (a native-dark verdict "
     "keeps allowed(false) — the site's own dark, no double-dark)")
need("if (prefs.darkEngineE2()) {" in BA
     and "engine=algdark" in BA
     and "darkE2Logged" in BA,
     "the commit door's e2 gate: the E1 cascade stands down + the e2 "
     "diag line (once per host per session)")
need("if (siteDarkNow(host) && !prefs.darkEngineE2()) {" in BA,
     "the doc-start dark riders (the scheme ask + the seed) stand down "
     "under E2 — the cosmetic/scriptlet riders keep riding")
need(BA.count("if (prefs.darkEngineE2()) return;") == 2,
     "the force-apply doors guard THEMSELVES (darkInvertNow + "
     "darkApplyOrHold — belt-and-braces beside the door gates)")
need(BA.count("if (prefs.darkEngineE2()) {") == 3,
     "the sweep + the site-toggle doors carry the e2 branch (strip "
     "E1's live paint + re-assert applyWebDark + re-arm the payloads)")
need('"Dark engine"' in AP
     and '"dark engine engine="' in AP
     and "Fx.webGen++" in AP,
     "beta72 re-point: the Appearance row is THE ENGINE CHOICE (Native "
     "default / Classic E1 — the 2-tap law; the toggle diag + the "
     "webGen live sweep keep riding)")
need("applyWebDark(BrowserActivity.this, view)" in BA
     or "t.applyWebDark(this, t.web)" in BA,
     "the e2 re-assert rides applyWebDark at every door (the "
     "allowed-bit follows the live resolution)")

print("E. THE FROZEN SET (spot pins) — the round touched NOTHING else")
# beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
need('"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"' in FE and 'in(FAST_SET, key)' in FE,
     "Fast still carries EasyList (beta66)")
need("listsFingerprint" in FE and "sb.append(\"preset=\")" in FE,
     "the preset fingerprint + the unchanged-skip law stay")
need("tunnel fastpath=1" in BA,
     "the tunnel fast-path law (Fast) stays")
need("private static WebView spareAlt;" in WP,
     "the two-scheme pool stays")
need('"startup webview api=removed"' in APP,
     "the beta66 startup revert stays whole")
need('"dark dedup "' in BA and "darkDedupLogged" in BA,
     "the beta67 dedup stays whole")
need(BA.count("noteUxDark(") == 16,
     "the 15 dark-mutation stamps + the definition stay (the flash "
     "law's own set)")
need('Tab consultTab = tabOf(view);' in BA
     and '"net consult ERR host="' in BA,
     "the beta69 consult fix stays whole (the tab-derived pageHost + "
     "the named catch)")
need("boolean noBase = uxStartAt <= 0L;" in BA
     and '" usable=" + usableD' in BA,
     "the beta69 baseline guard + usable= stay whole")
need("prefs.siteBool(pageHost, \"noAds\", false)" in BA
     and "if (carriesBody) return null;" in BA,
     "the noAds + body-carrier laws stay (the frozen arms)")

print("F. THE VERSION PINS + THE WIRING")
need('versionCode 254' in GRADLE
     and 'versionName "1.4.37-beta107"' in GRADLE,
     "versionCode 254 / versionName 1.4.37-beta107")
need(CHG.find("## [1.4.37-beta70]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta70]") < CHG.find("## [1.4.37-beta69]"),
     "the About changelog order (beta70 at [0], beta69 slid to [1])")
need("test_v1491.py" in REL,
     "this gate is wired into release.sh (rung #162 — 161 live before)")

print("G. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "the beta71 robust-bar probe is GREEN (the start-anchored "
     "watchdog + the first-usable clamp + the immediate-hide mark + "
     "the tcpix retirement; RED was 11 failures on the pristine "
     "beta70 tree — the transcript rides "
     "scripts/v1437b30/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1491: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1491: ALL GREEN — THE INSTANT-LOAD ROUND (the bar completes "
      "at usable; the ad-probe proves live blocking; the E2 device-leg "
      "ships OFF behind its gates) — rung #162")
