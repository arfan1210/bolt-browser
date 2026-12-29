#!/usr/bin/env python3
"""test_v1462.py — the v1.4.37-beta42 gate (THE DARK-CANVAS ROUND;
versionCode 247 / versionName "1.4.37-beta100").
ONE BUG ONLY (the brain's brief): the dark CANVAS / snap-letterbox on
light pages under a dark UI. The beta41 renderer fix LANDED (the field
log proves it: TDS reads theme commit dark=0 renderer=0 stub=0 and
lightresidue n=0 cause=clean) — but the WebView background still
followed the SKIN, so a light page sat on a dark canvas ("flash
canvas=dark page=light door=switch snap=1" + the black rectangle
mid-scroll). THE LAW this round carries: the canvas is the PAGE'S
stand-in, not the UI's — every surface that stands in for a page paints
the PAGE-RESOLVED pair (resolvedSiteDark ? webBgDark : webBgLight),
never the skin's theme-aware webBg. The brief's fix list, verified
against the live tree FIRST (the standing review law — all five paint
sites existed exactly as the brief read them):

  A  THE PAIR: Fx.webBgLight = the LIGHT arm of the webBg switch
     (per-skin light values, theme-blind — the mirror of webBgDark);
     plus the text pair webTxtDark/webTxtLight (the skeleton's own
     title colors — the skin's text on a page-resolved canvas inverts
     the contrast at exactly the cross-skin switch).

  B  THE CONSTRUCTION PAINT: Tab.buildWeb's canvas line and
     Tab.applyWebDark's re-assert BOTH paint siteDark ? webBgDark :
     webBgLight (the brief named buildWeb; applyWebDark is the repaint
     target itself — leaving it on webBg would re-darken the canvas at
     every navigation door).

  C  THE REPAINT COMPARE: BrowserActivity.repaintCanvasNow's expect
     uses the pair — under a dark skin a light-resolved page now
     EXPECTS the light canvas (the old compare agreed with the corpse:
     it "expected" the skin's dark value and could never flag it).

  D  THE SWITCH STAND-INS: addSwitchSkeleton + addSnapOverlay paint the
     pair for the skeleton bg / the snap letterbox bars; the flash line
     reads the canvas's ACTUAL arm (canvasIsDark, pre-repaint) instead
     of the skin's color — the brief's own diag spec: canvas=light
     page=light on TDS under a dark UI.

  E  THE PROBE (the in-sandbox RED->GREEN instrument): Robolectric
     CanvasPairTest — a DARK skin + a light-resolved host constructs a
     WebView whose canvas IS webBgLight (the beta41 tree painted
     webBg's dark arm: RED); the per-site-dark hosts keep the dark arm
     under both skins (the no-regression legs).

  F  THE STANDING LAW (beta41's legs, frozen): the algdark resolver
     gate, the nightCfgContext base swaps, the REAL theme-commit read,
     the save-diag door — a regression anywhere would be silent."""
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
    with open(os.path.join(ROOT, p), encoding="utf-8", errors="replace") as fh:
        return fh.read()


FX = rd("app/src/main/java/com/bolt/browser/util/Fx.java")
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
CPT = rd("app/src/test/java/com/bolt/browser/util/CanvasPairTest.java")
GRADLE = rd("app/build.gradle")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""

print("A. THE PAIR (the light arm + the text pair)")
need("public static int webBgLight(Context c)" in FX
     and "0xFFF4F1FD" in FX.split("public static int webBgLight")[1][:700]
     and "0xFFFAFAFD" in FX.split("public static int webBgLight")[1][:700],
     "Fx.webBgLight exists with the per-skin light arms (Aura 0xFFF4F1FD, "
     "Classic 0xFFFAFAFD — the mirror of webBgDark)")
need("public static int webTxtLight(Context c)" in FX
     and "public static int webTxtDark(Context c)" in FX,
     "the text pair exists (webTxtLight/webTxtDark — the skeleton's own "
     "readable colors on the page-resolved canvas)")

print("B. THE CONSTRUCTION PAINT (the brief's item 2 + its repaint target)")
need("w.setBackgroundColor(siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c));" in TJ,
     "Tab's canvas lines paint the PAGE-RESOLVED pair (buildWeb AND "
     "applyWebDark — the expression count)")
need(TJ.count("siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c)") == 2,
     "BOTH canvas paint sites ride the pair (buildWeb's born-canvas + "
     "applyWebDark's re-assert — the repaint target the switch doors call)")
need("siteDark ? Fx.webBgDark(c) : Fx.webBg(c)" not in TJ,
     "the theme-aware webBg light arm is RETIRED from Tab's canvas lines")

print("C. THE REPAINT COMPARE (the shared truth)")
need("int expect = sd ? Fx.webBgDark(this) : Fx.webBgLight(this);"
     in seg(BA, "repaintCanvasNow(Tab t)", 1400),
     "repaintCanvasNow expects the page-resolved pair (a stale dark canvas "
     "under a light page is a mismatch and gets repainted)")
need("private boolean canvasIsDark(View w)" in BA,
     "the canvas's own arm read exists (canvasIsDark — the flash line's "
     "honest source)")
need("== Fx.webBgDark(this);" in seg(BA, "canvasIsDark(View w)", 700),
     "canvasIsDark compares against the dark arm (the value the pair paints)")

print("D. THE SWITCH STAND-INS (skeleton + snap letterbox + the diag)")
need("sk.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));"
     in BA,
     "the missing-snap skeleton paints the pair")
need("ov.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));"
     in BA,
     "the snap overlay's letterbox bars paint the pair")
need("tv.setTextColor(sd ? Fx.webTxtDark(this) : Fx.webTxtLight(this));" in BA,
     "the skeleton title rides the pair's own text arm (readable on the "
     "page-resolved canvas)")
need("boolean wasDark = canvasIsDark(" in BA,
     "the flash lines read the canvas's ACTUAL arm pre-repaint (both the "
     "skeleton and the snap sites)")
need(BA.count("+ (wasDark ? \"dark\" : \"light\")") == 3, # v1.4.37-beta47 re-point (2026-12-18): the count grew 2->3 (the canvasDoorRepaint helper joined the two switch sites — site-toggle + sweep now log the same canvas-arm flash line; the LAW the pin guards — every flash line reads the canvas's OWN arm pre-repaint — is unchanged)
     "the flash lines print canvas= from the canvas itself (three doors "
     "now: switch x2 + the beta47 canvas doors)")

print("E. THE PROBE (the RED->GREEN instrument)")
need("class CanvasPairTest" in CPT
     and "darkSkin_lightHost_bornLightCanvas" in CPT,
     "the construction-level probe exists: a dark skin + a light-resolved "
     "host => the canvas IS webBgLight (beta41 painted the dark arm)")
need("darkSkin_siteDarkOverride_bornDarkCanvas" in CPT
     and "lightSkin_siteDarkOverride_bornDarkCanvas" in CPT,
     "the no-regression legs exist (per-site-dark keeps the dark canvas "
     "under both skins)")
need("pairTable_perSkin" in CPT
     and "textPair_perSkin" in CPT
     and "resolver_darkSkin_lightHost_resolvesLight" in CPT,
     "the always-on legs exist (the pair table + the text pair + the "
     "resolver — the sandbox-visible truth)")
need("Assume.assumeTrue" in CPT and "backgroundsMaterialize" in CPT,
     "the readback legs ride the honest Assume guard (this sandbox's "
     "WebView backgrounds never materialize — the legs skip here and run "
     "where backgrounds exist)")

print("F. THE STANDING LAW (beta41's legs, frozen)")
need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:5400],
     "applyWebDark keeps the WEBVIEW feature gate (the algdark resolver)") # v1.4.37-beta70 re-point (2026-12-24): the E2 device-leg comment block rides applyWebDark's head before the resolver gate — the window widens; the gate law itself is unchanged
need(TJ.count("setBaseContext(nightCfgContext(") >= 2,
     "newSchemeWeb + createContainerWeb keep the nightCfgContext base swap")
need("window.__boltMM:window.matchMedia" in BA,
     "the REAL renderer read at page-commit keeps riding the __boltMM probe")
need('"Save diagnostics (.txt)"' in BA
     or '"Save diagnostics (.txt)"' in rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the one-tap Save-diagnostics door survives the round")

print("G. THE VERSION PINS")
need("versionCode 247" in GRADLE, "versionCode 247")
need('versionName "1.4.37-beta100"' in GRADLE, 'versionName "1.4.37-beta100"')

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta42 gate passes")
