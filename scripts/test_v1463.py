#!/usr/bin/env python3
"""test_v1463.py — the v1.4.37-beta43 gate (THE DARK-MODE-STICKS ROUND;
versionCode 219 / versionName "1.4.37-beta72").
ONE BUG ONLY (the brain's brief): dark-mode state doesn't stick / doesn't
apply live — github/cricinfo revert to light seconds after going dark, and
a per-site/global dark toggle needs a manual refresh. THE ROOT this round
verified against the beta42 field log + the live tree BEFORE any edit
(the standing review law): the RENDERER'S prefers-color-scheme follows the
THEME'S android:isLightTheme attribute (the Android docs' own law:
unspecified => light), NOT the configuration's night bit — the
beta35-42 nightCfgContext armed a night uiMode nobody read (the field read
renderer=0 for a NIGHT-BORN construct), the compensating darkSchemeJs
stub was the only dark half, and every dark-side clear branch
(native-site / spa-native / cache-native / late-flip) killed it — the
revert corpse.

  A  THE SCHEME-FLAG OVERLAYS: Theme.Bolt.WebScheme.Dark
     (isLightTheme=false) / Theme.Bolt.WebScheme.Light (true), parented on
     the manifest base — the WebView's own dialogs unchanged, the flag is
     the ONLY delta.

  B  THE THEME LEG: Tab.nightCfgContext carries the overlay pair
     (setTheme per the scheme) beside the night uiMode — the renderer's
     actual source finally agrees with the armed bit.

  C  THE LIVE TRACKING: Tab.assertScheme (the drift read off the wrapper
     base's own uiMode, the live base re-swap, the theme assert diag) +
     BrowserActivity.assertWebScheme wired at the FOUR doors where drift
     surfaces: the per-site toggle, the global sweep, the doc-start arm
     (pre-paint), the commit pass.

  D  THE STRIP-CLEAR SPLIT (the brief's law): darkStripJs = the cosmetic
     clear WITHOUT the matchMedia restore; the four dark-side branches
     call the STRIP; darkClearJs (the full clear, matchMedia restored)
     runs ONLY on the light-resolved legs (the off-clear, the toggles' and
     the sweep's OFF half).

  E  THE HONEST STUB MARKER: __boltMM exists only when matchMedia is
     actually wrapped (the marker moved below the real check) — stub=0 on
     a self-disarmed stub; theme commit's GREEN line for a dark site is
     dark=1 renderer=1 stub=0.

  F  THE PROBE (the in-sandbox RED->GREEN instrument): Robolectric
     SchemeThemeTest — the scheme context's THEME resolves the flag, the
     born WebView's wrapper base carries it, the live assert flips it and
     is idempotent. On the beta42 tree the flag legs fail (the derived
     context resolves the APP theme: the corpse's own state).

  G  THE STANDING LAW (beta41/42 legs, frozen): the nightCfgContext base
     swaps, the REAL theme-commit read (__boltMM), the canvas pair, the
     save-diag door, the algdark resolver gate — a regression anywhere
     would be silent."""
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


TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
STYLES = rd("app/src/main/res/values/styles.xml")
SMT = rd("app/src/test/java/com/bolt/browser/core/SchemeThemeTest.java")
GRADLE = rd("app/build.gradle")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE SCHEME-FLAG OVERLAYS (the renderer's own truth)")
need('<style name="Theme.Bolt.WebScheme.Dark" parent="Theme.Bolt">' in STYLES
     and '<item name="android:isLightTheme">false</item>' in seg(
         STYLES, '<style name="Theme.Bolt.WebScheme.Dark"', 400),
     "Theme.Bolt.WebScheme.Dark exists (parent Theme.Bolt, isLightTheme=false)")
need('<style name="Theme.Bolt.WebScheme.Light" parent="Theme.Bolt">' in STYLES
     and '<item name="android:isLightTheme">true</item>' in seg(
         STYLES, '<style name="Theme.Bolt.WebScheme.Light"', 400),
     "Theme.Bolt.WebScheme.Light exists (parent Theme.Bolt, isLightTheme=true)")

print("B. THE THEME LEG (nightCfgContext arms the flag the renderer reads)")
# 2026-12-24 side-branch dropdown fix (dated re-point): nightCfgContext is
# a ContextThemeWrapper over the caller with applyOverrideConfiguration — the
# Activity base keeps the window token so the native WebView <select> popup
# shows; the uiMode override and the scheme overlay pair still carry the law.
need("applyOverrideConfiguration(cfg)" in TJ
     and "ContextThemeWrapper(base" in TJ,
     "the configuration context stays (the uiMode half — the honest "
     "read-back the assert door reads)")
need("Theme_Bolt_WebScheme_Dark" in TJ and "Theme_Bolt_WebScheme_Light" in TJ,
     "nightCfgContext carries the scheme-flag overlay pair")
need("night ? com.bolt.browser.R.style.Theme_Bolt_WebScheme_Dark : com.bolt.browser.R.style.Theme_Bolt_WebScheme_Light" in TJ,
     "the overlay rides the night bit itself (one boolean, one truth)")

print("C. THE LIVE TRACKING (the brief's item 1 — no manual refresh)")
need("public static boolean assertScheme(Context real, WebView w," in TJ
     and '"theme assert host="' in TJ,
     "Tab.assertScheme exists with the theme assert diag line (fires only "
     "on a real drift correction)")
need("protected void assertWebScheme(WebView w, String url, String src)" in BA,
     "BrowserActivity.assertWebScheme exists (resolve + assert + the "
     "verdict-cache drop)")
need('assertWebScheme(t.web, t.url, "site-toggle")' in BA,
     "the per-site dark toggle re-asserts the tab's scheme LIVE")
need('assertWebScheme(t.web, t.url, "sweep")' in BA,
     "the global sweep re-asserts every live tab's scheme (the master "
     "switch's live half)")
need('assertWebScheme(view, url, "docstart")' in BA,
     "the doc-start door re-asserts PRE-PAINT (a day-born view loading a "
     "dark host post-toggle)")
need('assertWebScheme(view, url, "commit")' in BA,
     "the commit door re-asserts (the light direction's only door — a "
     "light host's doc-start payload builds empty)")
need("private void dropDarkVerdicts(String host)" in BA
     and "dropDarkVerdicts(host)" in BA,
     "the verdict-cache drop is the shared helper (verdicts measured under "
     "the other scheme die with the scheme)")

print("D. THE STRIP-CLEAR SPLIT (the brief's dark/light discipline)")
need("public static String darkStripJs()" in MH
     and "window.__boltMM" not in seg(MH, "public static String darkStripJs()", 4200),
     "MediaHook.darkStripJs exists WITHOUT the matchMedia restore (the "
     "cosmetic half only)")
# v1.4.37-beta59 re-point (2026-12-21): the count grew 5->7 (the cached-light branch's settle-strip + the theme-watch probe — the light-settle+watch halves; the LAW unchanged: every dark-resolved branch pulls Bolt's own paint only)
need("MediaHook.darkStripJs()" in BA and BA.count("MediaHook.darkStripJs()") == 9,  # v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's direct strip + its dedup-strip confirm; the retired settle legs took theirs — the LAW rides)
     "the SEVEN dark-side branches ride the strip (native-site, spa-native, "
     "cache-native, late-flip + the beta45 native-apply hold)")  # v1.4.37-beta45 re-point (2026-12-17): the count grew 4->5 (the FIX 2 native-dark-aware apply door — darkApplyOrHold — added the fifth strip; the LAW is unchanged, every dark-resolved branch pulls Bolt's own paint only)
need("MediaHook.darkClearJs()" in BA and BA.count("MediaHook.darkClearJs()") >= 5,
     "the full clear (matchMedia restored) stays on the LIGHT-resolved "
     "legs (the off-clear, the toggles' OFF half, the sweep's OFF half, "
     "the two post-clear verifies)")

print("E. THE HONEST STUB MARKER (stub= names the WRAPPED state)")
ds = seg(MH, "public static String darkSchemeJs()", 2600)
need("if(real&&real.matches)return;" in ds
     and ds.find("if(real&&real.matches)return;") < ds.find("window.__boltMM=om;"),
     "darkSchemeJs saves __boltMM only AFTER the real check (a renderer "
     "that truly reads dark self-disarms with the marker absent — stub=0)")

print("F. THE PROBE (the RED->GREEN instrument)")
need("class SchemeThemeTest" in SMT
     and "schemeContext_themeFlagTracksTheScheme" in SMT,
     "the theme-flag readback exists (the derived context's THEME resolves "
     "the scheme flag — the beta42 tree read the APP theme: RED)")
need("bornWebView_carriesTheSchemeThemeFlag" in SMT,
     "the born-WebView leg exists (the wrapper base carries the flag the "
     "renderer reads)")
need("assertScheme_liveFlipsTheThemeFlag_idempotent" in SMT,
     "the live-flip leg exists (the toggle's own move, idempotent when "
     "agreeing)")

print("G. THE STANDING LAW (beta41/42 legs, frozen)")
need(TJ.count("setBaseContext(nightCfgContext(") >= 2,
     "newSchemeWeb + createContainerWeb keep the nightCfgContext base swap")
need("window.__boltMM:window.matchMedia" in BA,
     "the REAL renderer read at page-commit keeps riding the __boltMM probe")
need(TJ.count("siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c)") == 2,
     "the beta42 canvas pair keeps BOTH paint sites (buildWeb + applyWebDark)")
need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:5400],
     "applyWebDark keeps the algdark resolver gate (the auto-darkener "
     "stays opted out — this round only tells the page the truth)") # v1.4.37-beta70 re-point (2026-12-24): the E2 device-leg comment block rides applyWebDark's head before the resolver gate — the window widens; the gate law itself is unchanged
need('"Save diagnostics (.txt)"' in BA
     or '"Save diagnostics (.txt)"' in rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the one-tap Save-diagnostics door survives the round")

print("H. THE VERSION PINS")
need("versionCode 219" in GRADLE, "versionCode 219")
need('versionName "1.4.37-beta72"' in GRADLE, 'versionName "1.4.37-beta72"')

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta43 gate passes")
