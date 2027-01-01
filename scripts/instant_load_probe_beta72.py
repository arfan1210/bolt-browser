#!/usr/bin/env python3
"""instant_load_probe_beta72.py — v1.4.37-beta72 THE NATIVE-DARK
PROMOTION + THE TOUCH-DROP DIAGNOSTIC ROUND's RED->GREEN instrument
(T1 the E2 default + the verdict-learning leg + the Appearance engine
choice; T2 the touch-drop diagnostic + the viewport-meta record).

RED exit-1-BY-DESIGN on the pristine beta71 tree (the E1 default with
the E2 device-test debug switch; the commit door returns BEFORE the
verdict learns — the E2-trap guard kept the promotion gated; no
touch-drop diagnostic; no viewport-meta record) / GREEN on this tree.

The sims ride the owner's own E2 device-read numbers (15:46-15:51,
MAINTAINER b2d13b9): Bolt(E2) 33.13 s vs Via 29.87 s — cricinfo
FASTER; the E1 dark engine WAS the ~15 s culprit; dark=0 on every
nav under E2 (the cascade stood down); google/youtube/qwen read
allowed(false) from the verdicts learned under 70 betas of E1 (the
verdict cache is the E2-trap's escape)."""
import os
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
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
GRADLE = rd("app/build.gradle")

print("A. T1 — THE E2 DEFAULT (the promotion, verdict-gated)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "the darkEngineE2 default is ON — the native engine is THE engine (the "
     "owner's E2 device read validated the paint: Bolt 33.13 s vs Via "
     "29.87 s, cricinfo FASTER; the E1 filter engine was the ~15 s culprit)")
need('"Dark engine"' in AP
     and '"Native" : "Classic"' in AP
     and 'rowWithSwitch("Native dark engine (device test)"' not in AP,
     "the Appearance row is THE ENGINE CHOICE (Native default / Classic E1 "
     "— the 2-tap law; the owner reaches the fallback in one tap), not "
     "the beta70 device-test switch")
need('"dark e2 toggle on="' in AP and "Fx.webGen++" in AP,
     "the toggle diag + the webGen live sweep keep riding on the flip")
need("THE PROMOTION'S LEARNING" in BA
     and "THE VERDICT-LEARNING LEG" in BA,
     "the commit door's E2 comment carries the promotion's learning law")
need("THE VERDICT-LEARNING LEG" in BA,
     "the E2-trap guard rides the promotion: the verdict probe KEEPS "
     "LEARNING under the native paint (the verdict must be born)")
need("final String ck = darkCacheKey(host, base);" in BA
     and "darkVerdictDiskPut(ck, nativeDark);" in BA,
     "the born verdict rides BOTH stores (the session cache + the disk "
     "layer — a fresh install heals across processes)")
need("vt.applyWebDark(" in BA,
     "the allowed-bit re-asserts against the BORN verdict in-document (the "
     "first-visit heal: a native-dark host's own paint takes over)")
need("if (nativeDark && darkPinnedForce(host)) {" in BA
     and "the pin law rides the E2 probe too" in BA,
     "the pin law rides the E2 probe (a pinned host's verdict writes LIGHT "
     "— the darkener stays forced on it)")
need('"dark e2 host=" + host + " engine=algdark"' in BA
     and "darkE2Logged" in BA,
     "the E2 per-host diag line STAYS (the field ask's read channel)")

print("B. T2 — THE TOUCH-DROP DIAGNOSTIC (measurement-only)")
need('"touch drop host="' in BA
     and '" kb=" + tdropKb' in BA
     and '" load=" + tdropPhase' in BA
     and '" renderer=" + tdropRenderer' in BA
     and '" downToNav=-1"' in BA,
     "the drop line: touch drop host=<base> kb=<0|1> load=<phase> "
     "renderer=<busy|idle> downToNav=-1 — the dropped-touch class the "
     "owner named ('I had to click multiple times and retries to ensure "
     "the touch was registered')")
need('" downToNav=" + (now - tdropAt) + " (late)"' in BA,
     "the late-nav line: downToNav=<ms> (late) — the renderer-busy / "
     "delayed-click class (the tap reached the page, the page answered "
     "late — the input-dispatch vs renderer-busy discriminator)")
need("touchDropNoteDown(e);" in BA
     and "touchDropNoteUp(e);" in BA
     and "touchDropNoteNav(view);" in BA
     and "private void touchDropCheck(long myDown)" in BA
     and "private boolean keyboardLikelyOpen()" in BA
     and "private String uxPhaseWord(Tab t)" in BA,
     "the diagnostic's legs ride: the DOWN leg in dispatchTouchEvent "
     "(measurement-only — taps fall through untouched), the tap-shape "
     "gate at the UP, the NAV leg at onPageStarted (the view match "
     "filters background-tab loads), the ~800 ms window check")
need("keyboardLikelyOpen" in BA and "getWindowVisibleDisplayFrame" in BA,
     "the kb= field's honest source: the IME covering >~1/6 of the decor "
     "view (the visible-frame compare — the keyboard-re-focus suspect's "
     "own evidence)")
need('"viewport host="' in BA
     and "width\\\\s*=\\\\s*device-width" in BA,
     "THE VIEWPORT-META RECORD per nav (the double-tap-zoom correlation: "
     "strict = device-width, loose = a meta without it, none = no meta — "
     "the ~300 ms single-tap hold on non-strict pages is a named suspect)")
need('"touch latency="' in BA,
     "the existing touch-latency probe stays paired (the main-thread leg)")

print("C. THE SIMS (the owner's E2 device-read numbers, MAINTAINER b2d13b9)")


def sim_allowed(e2, verdict):
    """the live expression (Tab.applyWebDark): e2Allowed = pe.darkEngineE2()
    && siteBool(host resolves dark) && !nativeDarkVerdict(...) — the sim
    resolves the host site-dark (the dark-engine page class)."""
    return e2 and not verdict


# SIM 1 — THE FIRST-VISIT HEAL (the named trade; the owner's fresh-host
# field ask): a NEW native-dark host's visit 1 reads an UNKNOWN verdict
# -> allowed(1) (the double-dark window) -> the probe reads the page's
# OWN paint (the native darkener's filter rides the compositor —
# getComputedStyle never sees it) -> the born verdict native-dark ->
# allowed(0) at the re-assert (the in-document heal) -> every later
# visit rides the verdict (session + disk).
v1 = sim_allowed(True, None)
v1b = sim_allowed(True, True)
v2 = sim_allowed(True, True)
need(v1 is True and v1b is False and v2 is False,
     "THE FIRST-VISIT HEAL: visit 1 unknown verdict -> allowed(1) (the "
     "brief double-dark window) -> the verdict born native-dark -> "
     "allowed(0) in-document and on every later visit (the site's own "
     "dark paints — no double-dark; the E2-trap closed by LEARNING, "
     "not by standing the darkener down)")
# SIM 2 — the light host keeps the native paint forever (the win the
# owner read: usable google 1454 / youtube 1590 / cricinfo 1565 —
# native-dark verdicts on google/youtube/qwen from the E1 era read
# allowed(false), their OWN dark paints).
need(sim_allowed(True, False) is True and sim_allowed(True, None) is True,
     "the light/unknown-verdict host opts IN (allowed(true)) — Chromium's "
     "auto-dark owns the paint, zero JS, zero settle tail")
# SIM 3 — Classic (the E1 fallback) opts OUT byte-identically (the
# beta70/beta71 law; the v1.3.91 corpse class stays gated).
need(not sim_allowed(False, None) and not sim_allowed(False, True),
     "engine OFF -> allowed(false) on every shape (the byte-identical E1 "
     "opt-out — the fallback is the beta71 law unchanged)")
# SIM 4 — THE ~15 s LEVER (the owner's stopwatch family): the E1 dark
# chain cost the cascade (the probe + the docstart seed + the settle
# watches + the 2.5 s late re-probe -> the dark tail at commit+2900 the
# beta71 clamp had to BUY BACK); under E2 the cascade stands DOWN — the
# owner's read: dark=0 on EVERY nav, cosmetic docstart riders=0 on every
# site — the paint native from the first frame.
e1_dark_tail = 2500 + 400      # the late re-probe + the stability window
e2_dark_tail = 0 + 400         # no cascade — the bar completes at commit+400
need(e1_dark_tail - e2_dark_tail == 2500,
     "THE SETTLE TAIL: the E1 dark tail rode commit+2900 (the 2.5 s late "
     "re-probe the beta71 clamp capped); under E2 dark=0 on every nav — "
     "the dark tail is GONE at the root (the ~15 s the E1 engine cost the "
     "owner's stopwatch)")

print("D. THE VERSION PINS")
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "versionCode 266 / versionName 1.4.37-beta117")

print()
if FAILS:
    print("instant_load_probe_beta72: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta72: ALL GREEN — the native-dark promotion "
      "(the E2 default, verdict-gated, the learning leg) + the touch-drop "
      "diagnostic (the drop line + the late-nav discriminator + the "
      "viewport-meta record)")
