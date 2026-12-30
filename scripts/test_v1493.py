#!/usr/bin/env python3
"""test_v1493.py — the v1.4.37-beta72 gate (THE NATIVE-DARK PROMOTION +
THE TOUCH-DROP DIAGNOSTIC ROUND; rung #164, counted from the run_gates
extraction — 163 live before this round). The brain's beta72 brief
(MAINTAINER b2d13b9): the owner's E2 device read validated the native
paint — Bolt(E2) 33.13 s vs Via 29.87 s (cricinfo FASTER: 13.77 vs
14.67), the E1 filter engine was the ~15 s culprit; the new headline
is TOUCH RESPONSIVENESS ("I had to click multiple times and retries to
ensure the touch was registered") with the objective metrics CLEAN
(fps 60/59 ftJank=0, no touch-latency line) — the drop is not
main-thread, not the activity observers, not the omnibox keyboard.

T1 THE MAJOR LEVER: the E2 native darkener promoted to DEFAULT,
VERDICT-GATED (never blind): allowed(true) for a light/unknown-verdict
host (Chromium's auto-dark owns the paint), allowed(false) for a
LEARNED native-dark verdict (the site's own dark paints — no
double-dark). The VERDICT PROBE KEEPS LEARNING under the native paint
(the commit door's learning leg — the E2-trap guard: the probe reads
the page's OWN computed paint, the compositor's darkening filter never
reaches getComputedStyle, so the E2-era verdict is the site's own
truth); the born verdict rides BOTH stores (session + disk) and the
allowed-bit re-asserts in-document (the first-visit heal — the named
trade: a new native-dark host double-darkens briefly once, then
heals). The E1 paint legs (the inversion sheet, the 2.5 s late
re-probe, the lightresidue walks, the docstart dark riders) STAND DOWN
under the default; the engine choice rides Appearance (Native default /
Classic E1 — the 2-tap law) so the owner reaches the fallback in one
tap. The E2 device-test diag line STAYS.

T2 THE RESPONSIVENESS PINPOINT: the touch-drop diagnostic
(measurement-only; NO blind touch fix this round — the next field log
names the cause, the fix rides beta73): a tap-shape DOWN on the active
tab's own WebView snapshots the context (kb / load phase / the
renderer-busy proxy) and watches ~800 ms for a click/navigation; a
drop logs 'touch drop host= kb=<0|1> load=<phase> renderer=<busy|idle>
downToNav=<ms|-1>' (a nav arriving late names the delayed-click class);
paired with the touch-latency probe (the main-thread leg) + the
viewport-meta record per nav (the double-tap-zoom correlation).

RED->GREEN (scripts/instant_load_probe_beta72.py): RED exit-1-by-design
on the pristine beta71 tree (13 failures — the E1 default, the
stand-down learning, the device-test switch, no touch-drop diagnostic,
no viewport record; the transcript rides
scripts/v1437b31/red_instant_load_probe.txt) / GREEN here."""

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

print("A. T1 — THE E2 DEFAULT + THE VERDICT GATE (the promotion)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "the darkEngineE2 default is ON — THE PROMOTION (the owner's E2 "
     "device read validated the paint: the native engine is THE engine)")
need("THE PROMOTION:" in PR
     and "the owner's E2 device read validated the native paint" in PR,
     "the pref's own law comment names the promotion + its evidence "
     "(verdict-gated, never blind)")
need("e2Allowed = pe.darkEngineE2()" in TAB
     and "!nativeDarkVerdict(c, url)" in TAB
     and "setAlgorithmicDarkeningAllowed(w.getSettings(),\n"
     "                                e2Allowed)" in TAB,
     "the allowed-bit law: allowed(true) for a resolved-dark host whose "
     "learned verdict is not native-dark (Chromium's auto-dark owns the "
     "paint); a LEARNED native-dark verdict keeps allowed(false) — the "
     "site's own dark, no double-dark (the v1.3.90 corpse class stays "
     "gated)")
need("THE PROMOTION'S LEARNING" in BA
     and "THE VERDICT-LEARNING LEG" in BA,
     "the commit door's promotion law: the VERDICT PROBE STILL LEARNS "
     "under the native paint (the E2-trap guard — the probe reads the "
     "page's OWN computed paint; the compositor's filter never reaches "
     "getComputedStyle, the verdict is never poisoned)")
need("final String ck = darkCacheKey(host, base);" in BA
     and "darkVerdictDiskPut(ck, nativeDark);" in BA,
     "the learning leg: the probe runs ONLY for a still-unlearned host "
     "(the first-visit chain stays, the verdict must be born) and the "
     "born verdict rides BOTH stores (session + disk — a fresh "
     "install heals across processes)")
need("vt.applyWebDark(" in BA
     and "the allowed-bit re-reads the BORN" in BA,
     "the in-document heal: the allowed-bit re-asserts against the born "
     "verdict right at the learning leg (a native-dark host's own paint "
     "takes over — the named trade, one brief first-visit double-dark)")
need("the pin law rides the E2 probe too" in BA,
     "the pin law rides the E2 probe (a pinned host's verdict writes "
     "LIGHT — the darkener stays forced on it)")
need('"dark e2 host=" + host + " engine=algdark"' in BA
     and "darkE2Logged" in BA,
     "the E2 per-host diag line STAYS (the field ask's read channel — "
     "the fresh-host heal read rides it)")
need(BA.count("if (prefs.darkEngineE2()) {") == 3
     and BA.count("if (prefs.darkEngineE2()) return;") == 2
     and "siteDarkNow(host) && !prefs.darkEngineE2()" in BA,
     "the E1 paint legs STAND DOWN under the default: the docstart dark "
     "riders drop (the arm gate), the one-and-only FORCE-APPLY method "
     "and the native-aware apply door guard themselves; the site-toggle "
     "+ sweep branches re-assert the allowed bit (the E2 shape rides the "
     "three doors + the two guards, byte-identical to the beta70 device "
     "leg)")
need('"Dark engine"' in AP
     and '"Native" : "Dark Reader style"' in AP
     and "prefs.set(\"darkEngineE2\", nativeOn)" in AP
     and '"dark engine engine="' in AP
     and "Fx.webGen++" in AP,
     "the Appearance ENGINE CHOICE row (the 2-tap law): Native (default) "
     "/ Classic E1 fallback — one tap reaches the fallback; the toggle "
     "diag + the webGen live sweep keep riding on the flip")
need('"https://doubleclick.net/"' in FE
     and '"https://www.googlesyndication.com/"' in FE
     and FE.count("Type.OTHER, null)) adp++") == 2
     and '"adprobe blocked=" + adp + "/2"' in FE,
     "the ad-probe stays whole (the live-blocking proof channel — the "
     "owner's read read blocked=7 on dhakatribune, the adblock question "
     "closed)")

print("B. T2 — THE TOUCH-DROP DIAGNOSTIC (measurement-only; no blind fix)")
need('"touch drop host="' in BA
     and '" kb=" + tdropKb' in BA
     and '" load=" + tdropPhase' in BA
     and '" renderer=" + tdropRenderer' in BA
     and '" clickable=1"' in BA
     and '" fling=" + tdropFling' in BA
     and '" pon=" + ponBit' in BA
     and '" downToClick=-1"' in BA,
     "beta73 re-point: the drop line measures DOWN->CLICK now — "
     "'touch drop host= kb= load= renderer= clickable=1 fling=<0|1> "
     "pon=<0|1> downToClick=-1' (only a CLICKABLE target arms the line; "
     "pon discriminates the dispatch drop from the synth class — the "
     "beta72 DOWN->NAV false positives are dead)")
need('" downToClick=" + ms + " (late)"' in BA
     and '" (late nav)"' in BA,
     "beta73 re-point: the late window keeps BOTH delayed lines — the "
     "delayed CLICK (downToClick=<ms> late, the page-clock delta — the "
     "synth-delay class) + the delayed src-gated nav (late nav)")
need("touchDropNoteDown(e);" in BA
     and "touchDropNoteUp(e);" in BA
     and "touchDropNoteNav(view, rst.uxSrc);" in BA
     and "private void touchDropCheck(long myDown)" in BA,
     "beta73 re-point: the diagnostic's legs — the DOWN leg in "
     "dispatchTouchEvent (measurement-only; the ONE page-side read "
     "snapshots the counters + the hit verdict), the tap-shape gate at "
     "the UP, the SRC-GATED nav leg AFTER the attribution ladder (only "
     "src=tap|link answers — the omnibox misattribution killed), the "
     "~800 ms counter check")
need("private boolean keyboardLikelyOpen()" in BA
     and "getWindowVisibleDisplayFrame" in BA
     and "private String uxPhaseWord(Tab t)" in BA,
     "the context sources: kb= reads the IME covering >~1/6 of the "
     "decor view (the visible-frame compare — the keyboard-re-focus "
     "suspect's own evidence), load= reads the tab's own ux-nav "
     "timeline phase, renderer= reads the busy proxy (the document load "
     "window in flight — Java cannot read the renderer's own queue, the "
     "next field log decides)")
need('"viewport host="' in BA
     and "width\\\\s*=\\\\s*device-width" in BA,
     "THE VIEWPORT-META RECORD per nav (the double-tap-zoom "
     "correlation leg): strict = device-width / loose = a meta without "
     "it / none — the ~300 ms single-tap hold on non-strict pages is a "
     "named suspect; the line rides beside the touch-drop lines")
need('"touch latency="' in BA
     and "armTouchLatencyProbe()" in BA,
     "the touch-latency probe stays paired (the main-thread leg — the "
     "objective metrics were clean, the drop diagnostic rides beside it)")

print("C. THE FROZEN SET (spot pins) — the round touched NOTHING else")
need("if (t.uxStartAt <= 0L) return;" in BA
     and "Math.min(t.uxDarkAt, commit + 1200L)" in BA
     and 'completeLoadBar(t, w, commit > 0L ? "timeout" : "watchdog")' in BA,
     "the beta71 start-anchored watchdog stays whole (the strand hole "
     "closed — the bar never strands)")
need(BA.count("if (pt.uxBarAt == 0L)") == 2
     and BA.count("pt.uxBarAt = android.os.SystemClock.uptimeMillis();") == 2,
     "the immediate-hide completion mark at both doors stays whole")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref)"
     " + 400L;" in BA
     and '" usable=" + usableD' in BA,
     "the ux-nav measurement layer stays BYTE-IDENTICAL (the unclamped "
     "usable= — the beta69 baseline guard)")
need('Tab consultTab = tabOf(view);' in BA
     and '"net consult ERR host="' in BA,
     "the beta69 consult fix stays whole (the tab-derived pageHost + "
     "the named catch)")
need(BA.count("noteUxDark(") == 16,
     "the 15 dark-mutation stamps + the definition stay (the flash "
     "law's own set)")
need("logDarkTcpix(w, host);" not in BA
     and BA.count("logDarkTcpix(") == 1,
     "the beta71 tcpix hot-path retirement stays whole (the method "
     "alone — nothing on any hot path)")
need('"dark dedup "' in BA and "darkDedupLogged" in BA,
     "the beta67 dedup stays whole (the Classic engine's own law)")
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
need("prefs.siteBool(pageHost, \"noAds\", false)" in BA
     and "if (carriesBody) return null;" in BA,
     "the noAds + body-carrier laws stay (the frozen arms)")
need("if (tabOf(lw2) == null) return;" in BA,
     "the E1 chain's own guards ride whole under Classic (the dedup "
     "confirm's live-state law, spot-pinned)")

print("D. THE VERSION PINS + THE ABOUT ORDER + THE WIRING")
need('versionCode 254' in GRADLE
     and 'versionName "1.4.37-beta107"' in GRADLE,
     "versionCode 254 / versionName 1.4.37-beta107")
need(CHG.find("## [1.4.37-beta72]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta72]") < CHG.find("## [1.4.37-beta71]")
     and CHG.find("## [1.4.37-beta71]") < CHG.find("## [1.4.37-beta70]"),
     "the About changelog order (beta72 at [0], beta71 slid to [1], "
     "beta70 to [2])")
need("test_v1493.py" in REL,
     "this gate is wired into release.sh (rung #164 — 163 live "
     "before)")

print("E. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta79.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "beta73 re-point: the click-registration probe is GREEN (the "
     "counter arm + the hit-test gate + the src-attribution + the "
     "finish-phase breakdown; RED was 27 failures on the pristine "
     "beta72 tree — the transcript rides "
     "scripts/v1437b32/red_instant_load_probe.txt)")

print()
if FAILS:
    print("test_v1493: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1493: ALL GREEN — THE NATIVE-DARK PROMOTION (the E2 default, "
      "verdict-gated, the learning leg, the engine choice) + THE "
      "TOUCH-DROP DIAGNOSTIC (the drop line + the late-nav discriminator "
      "+ the viewport record; no blind fix) — rung #164")
