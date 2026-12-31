#!/usr/bin/env python3
"""test_v1437j.py — the v1.4.37-beta9 gate (GEMINI'S INTERACTION +
HIERARCHY round). Pins Gemini's third audit — seven audited tasks, every
one inspected-first — on top of the DECLUTTER + MOTION round (versionCode
156 / versionName "1.4.37-beta111"; the beta9 PRE-RELEASE on BOTH repos,
/latest keeps serving 150/1.4.36):

  A  T1 — THE TOP-BAR RELOAD/STOP: btn_reload rides activity_browser
     right of the capsule; the RELOAD↔X icon law + the HOME-STATE law +
     the showTab resync (updateBars); long-press = hardReload (the TRUE
     bypass: stopLoading + LOAD_NO_CACHE + the LOAD_DEFAULT restore); the
     QuickActions.HARD_RELOAD door routes through the same method; the
     overflow's Reload row RETIRED (zenReloadLabel lives as the button's
     spoken label)
  B  T2+T7-L3 — THE SURFACE CARDS: the grouped inset cards (Display &
     comfort: Darken websites + Night screen; Browsing: Ad shield, Data
     saver, Address bar) with ZenTokens.cardBg + internal hairlines; the
     prominent All-settings bottom row (the tile retired)
  C  T3 — THE SWIPE-DISMISS LAW: Ui.SwipeDismissLayout rides every sheet
     door (showSheetView + the menu renderer); top-of-scroll interception
     only; the scrim rides the finger; 28%-or-fling dismisses;
     Motion-scaled settle; Deep Settings stays the full-screen Activity
  D  T4 — THE LIGHTNING UPGRADE: full-screen PathMeasure propagation;
     the longer baseline (820/650/700, Motion-scaled); THREE layered
     strokes (no BlurMaskFilter, no software layer); the three phases;
     onDetachedFromWindow cancels the animator
  E  T5 — THE SOFT RING: bg_tabcount 1.25dp; the runtime painter's 1dp
     ~50%-alpha stroke (the numeral keeps full contrast)
  F  T6 — THE AUTO-CLOSE LAW: menuAction() wraps the 3-dot surface; the
     surface toggles that answer the page CLOSE; dismissAllOverlays
     closes the surface sheet
  G  T7-L1/L2/L4 + VERSION PINS: the site sheet's security header +
     Clean trackers home; the 3-dot quick strip (Share / Copy Link /
     Bookmark / Find / Translate) + the split grid; the deep tree's
     retitle + the scripts fold + the passwords door; 156 /
     1.4.37-beta9 + the CHANGELOG sections

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import sys

FAILS = []


def read(p):
    try:
        return open(p, encoding="utf8").read()
    except Exception:
        return ""


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
XML = read("app/src/main/res/layout/activity_browser.xml")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
TFX_ = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
TC = read("app/src/main/res/drawable/bg_tabcount.xml")
DEEP = read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
ITEMS = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
STRINGS = read("app/src/main/res/values/strings.xml")
QA = read("app/src/main/java/com/bolt/browser/util/QuickActions.java")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")

print("A. THE TOP-BAR RELOAD/STOP (T1)")
print("-" * 64)
need('<ImageButton android:id="@+id/btn_reload"' in XML,
     "btn_reload rides the top-bar XML")
need(XML.find('android:id="@+id/url_capsule"') < XML.find('android:id="@+id/btn_reload"'),
     "the button sits right of the URL capsule")
need('btnReload = findViewById(R.id.btn_reload);' in BA,
     "the findViewById assignment re-arms the null-safe wiring")
need('btnReload.setOnClickListener(v -> zenReload());' in BA,
     "tap = zenReload (the v1.4.35 RELOAD<->X law, one door)")
need('!t.isHome && t.loadingNow\n                    ? R.drawable.ic_close : R.drawable.ic_reload' in BA
     or ('ic_close : R.drawable.ic_reload' in BA and 'loadingNow' in BA),
     "updateBars' RELOAD<->X icon law")
need('btnReload.setVisibility(t.isHome ? View.GONE : View.VISIBLE);' in BA,
     "the HOME-STATE law (GONE on the home pane)")
need('zenReloadLabel()' in BA and 'setContentDescription(spoken)' in BA,
     "the spoken label rides the button ('Stop' while a load flies)")
mm = BA.split("protected void showMainMenu()")[1].split("protected MenuRow row(int icon")[0]
need("row(R.drawable.ic_reload, zenReloadLabel()" not in mm,
     "the overflow's Reload row retired (the button + pull-to-refresh own it)")
need("protected void hardReload()" in BA and "LOAD_NO_CACHE" in BA
     and "LOAD_DEFAULT" in BA,
     "hardReload = the TRUE bypass (LOAD_NO_CACHE + the LOAD_DEFAULT restore)")
need("postDelayed" in BA.split("protected void hardReload()")[1][:2200],
     "the restore backstop is posted (a missed finish can't strand NO_CACHE)")
hr = BA.split("QuickActions.HARD_RELOAD:")[1][:400] if "QuickActions.HARD_RELOAD:" in BA else ""
need("hardReload();" in hr,
     "QuickActions.HARD_RELOAD routes through the same door")
need('hardReload()' in BA.split('btnReload.setOnLongClickListener')[1][:200]
     if 'btnReload.setOnLongClickListener' in BA else False,
     "long-press = hard reload")

print()
print("B. THE SURFACE CARDS (T2 + T7-L3)")
print("-" * 64)
# v1.4.37-beta11 DATED RE-POINT (2026-12-10, P1 — THE QUICK SETTINGS
# SHEET): the beta9 surface cards became the quick sheet's TOGGLE TILES
# (QuickTiles registry + qsOn/qsState/qsTap in BrowserActivity — the
# card families, the builder and the dividers died with the old sheet;
# the TILE law is pinned by test_v1437l A).
QT = open("app/src/main/java/com/bolt/browser/util/QuickTiles.java",
          encoding="utf8").read()
need('new Tile("webdark"' in QT and 'new Tile("night"' in QT
     and 'new Tile("adshield"' in QT and 'new Tile("datasaver"' in QT
     and 'new Tile("barpos"' in QT,
     "the tile registry carries both card families' controls "
     "(display: webdark/night; browsing: adshield/datasaver/barpos)")
need("private View qsTileCell" in BA
     and "return com.bolt.browser.util.Ui.zenTile(this, t.icon, t.label," in BA,
     "the tile cell builder (the ON/OFF paint — the inset card's successor; "
     "v1.4.37-beta13 re-point: the elevated paint lives in Ui.zenTile now)")
need("ZenTokens.divider(this)" in BA,
     "the hairline between the pages and the fixed dock")
need('case "webdark": return prefs.webDark();' in BA
     and 'case "night": return com.bolt.browser.util.NightScreen.scheduled(this);' in BA,
     "Display & comfort's tiles read the REAL prefs (webDark + night)")
need('case "adshield": return prefs.adblockEnabled();' in BA
     and 'case "datasaver": return prefs.b("dataSaver", false);' in BA
     and 'case "barpos":' in BA and 'prefs.urlBarBottom() ? "Bottom" : "Top"' in BA,
     "Browsing's tiles read the REAL prefs (adshield/datasaver/barpos)")
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): All settings is a
# REGISTRY member now (the literal lives in QuickTiles; the launch rides qsTap)
need('new Tile("allsettings", R.drawable.ic_gear' in QT
     and "Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,
     "the FIXED DOCK's All-settings tile (beta80 re-point (2026-12-26, the arena visual merge): the arena restructure lands SettingsHome)")
need('"All settings", "The full settings hub' not in BA,
     "the All-settings grid tile retired (the dock row owns the door)")

print()
print("C. THE SWIPE-DISMISS LAW (T3)")
print("-" * 64)
need("public static class SwipeDismissLayout extends FrameLayout" in UI,
     "Ui.SwipeDismissLayout exists")
need("canScrollVertically(-1)" in UI,
     "top-of-scroll only (the scrolled sheet keeps its scroll)")
need("onInterceptTouchEvent" in UI and "getScaledTouchSlop()" in UI,
     "the intercept rides the touch slop")
need("setDimAmount(0.55f * (1f - frac))" in UI,
     "the scrim rides the finger (0.55 -> 0)")
# v1.4.37-beta14 DATED RE-POINT (the sooner-commit law): 18% + 1600px/s
need("getHeight() * 0.10f" in UI and "vy > 1200f" in UI,
     "10%-or-1200 dismisses (the sooner-commit law; beta18 re-point — the "
     "easier-close law lowered the verdict from 18%/1600)")
need("Motion.ms(getContext(), 240L)" in UI,
     "the settle-back is Motion-scaled (Off snaps)")
swv = UI.split("public static Dialog showSheetView(Activity a, View content)")[1][:1200]
need("SwipeDismissLayout wrap = new SwipeDismissLayout(a);" in swv
     and "wrap.bind(d);" in swv,
     "the shared sheet door wraps EVERY sheet")
menuDl = BA.split("protected void showSheetMenu(String title, View header,")[1][:9000]  # beta18: the site-font render grew the method
need("SwipeDismissLayout wrap =" in menuDl and "wrap.bind(d);" in menuDl,
     "the menu sheets' own renderer wraps too (3-dot + site + surface)")
# v1.4.37-beta19 DATED RE-POINT (the transition family): the dragged
# exit moved into TransitionFx.dismissDragged (the Slide tier keeps the
# door's exact historic exit; the Motion scale lives there now)
need("class SwipeDismissLayout" in UI
     and "TransitionFx.dismissDragged(dialog, this);" in UI
     and "Motion.ms(content.getContext(), 200L)" in TFX_,
     "the dragged exit is Motion-scaled (the transition router)")

print()
print("D. THE LIGHTNING UPGRADE (T4 — beta13 re-point: the bolt-zoom family")
print("-" * 64)
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, P7 — THE RADIAL EMBER
# FAMILY): the PathMeasure bolt propagation RETIRED with the jagged
# top-down strike — every mode paints LIVE center-radial geometry now
# (the rings + the blooms + the ember, measured from the exact viewport
# center each frame). The pin re-homes to the radial law: centerRadius
# + ringLayers + the eased-cubic smoothness (no flicker function).
# v1.4.37-beta13 DATED RE-POINT (2026-12-11, P7 — THE BOLT-ZOOM FAMILY,
# the maintainer's field ask: "the radial circle animation is not nice
# either. Maybe use a bolts logo shaped lightning zooming in and out of
# the screen from the center of screen"): the RINGS RETIRED — the mark
# itself is the animation now (the launcher's bolt glyph as a hand-built
# Path zooming in/out from the exact viewport center). The pin re-homes
# to the bolt law: boltShape + drawBolt + the eased-cubic smoothness.
need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX
     and "drawWizardFarewell(c, w, h, p)" in FX,
     "the AI Studio port family (beta80 re-point (2026-12-26, the arena visual merge): NeonLightFx + StudioFx; the "
     "bolt-zoom family is retired)")
need("flickerEnergy" not in FX and "easeOutCubic" in FX,
     "the flicker phase stays RETIRED (beta80 re-point (2026-12-26, the arena visual merge): the port keeps the eased-cubic "
     "law; PathMeasure now rides the wizard farewell stroke)")
# v1.4.37-beta15 DATED RE-POINT (P8 — the responsiveness round): the
# most-used NEW_TAB trims 800 -> 520ms (the opaque canvas no longer
# gates a full second of fresh content); STARTUP + SHUTDOWN keep the
# read-the-mark runs
need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX
     and "minOf(durations[iconId], 980L)" in FX,
     "the per-identity AI Studio durations + the 980L cap (beta80 re-point (2026-12-26, the arena visual merge))")
need("import android.graphics.BlurMaskFilter" not in FX
     and "BlurMaskFilter(" not in FX and "setLayerType(LAYER_TYPE_SOFTWARE" not in FX,
     "the heavy BlurMaskFilter + software layer RETIRED (usage gone; the history comments keep the words)")
need("drawWizardFarewell(c, w, h, p)" in FX
     and "pm.getSegment(0f, pm.length * boltRemain" in FX,
     "the wizard's layered stroke (beta80 re-point (2026-12-26, the arena visual merge): the port's own layering)")
# v1.4.37-beta10 DATED RE-POINT (2026-12-10, P3 — THE THEME-ACCORDANCE
# LAW): the core pair rides the halo's own derivation now (the live
# accent blended ~62% toward white — the theme's lit color on every
# skin) instead of the hardcoded white-gold / violet-white pair; pinned
# fully by test_v1437k section C.
need("(boltAppBg and 0x00FFFFFF)" in FX,
     "the FX derive from the live theme's own colors (beta80 re-point (2026-12-26, the arena visual merge))")
# v1.4.37-beta12 re-point (P7, the radial family): the flicker phase
# RETIRED — the smoothness law (every curve an eased cubic + the pure
# alpha cross-fade exits) owns the energy shape now
need("easeOutCubic" in FX,
     "the eased-cubic smoothness (beta80 re-point (2026-12-26, the arena visual merge): the port's easing)")
need("override fun onDetachedFromWindow()" in FX and "animator?.cancel()" in FX,
     "the detach cancel (the leak class)")

print()
print("E. THE TAB-COUNT BADGE (T5; the v1.4.37-beta10 re-point)")
print("-" * 64)
# v1.4.37-beta10 DATED RE-POINT (2026-12-10, P1 — THE HOME-FOOTPRINT
# LAW, the maintainer's field ask: "the border of the no. Of tabs got
# thinner, the box did not get smaller. Make it thick as before and make
# the box... the same size as the home button"): beta9's soft ring
# (1.25dp XML + the painter's 1dp ~50%-alpha stroke) is REVERSED — the
# stroke is thick + full-brightness again and the box shrinks to the
# home glyph's 26dp footprint inside the 46dp touch cell; pinned fully
# by test_v1437k section A.
need('android:width="1.5dp"' in TC and 'android:insetLeft="10dp"' in TC
     and 'android:insetRight="10dp"' in TC,
     "bg_tabcount: the thick 1.5dp stroke restored + the 10dp inset (the 26dp box)")
need("g.setStroke(Math.max(2, Fx.dp(this, 2)), ringColor)" in BA
     and "0x82000000" not in BA
     and "new android.graphics.drawable.InsetDrawable(" in BA,
     "the runtime painter: the 2dp full-brightness stroke on the inset box")
need("tvTabCount.setTextColor(tabCountGlyphColor());" in BA,
     "the numeral keeps the full-contrast verdict color")

print()
print("F. THE AUTO-CLOSE LAW (T6)")
print("-" * 64)
need("protected void menuAction(Runnable action)" in BA
     and "dismissAllOverlays();" in BA.split("protected void menuAction")[1][:200],
     "menuAction = dismiss-all + run")
need(BA.count("menuAction(") >= 25,
     "menuAction wraps the 3-dot surface (tiles + strip + tail; %d calls)"
     % BA.count("menuAction("))
need("closeQuickSettings();" in BA,
     "the quick sheet has its own close door")
# v1.4.37-beta11 re-point (P1): the T6 auto-close law rides the TILE
# taps — the fullscreen tile closes (the user sees the page), the
# background-only tiles re-render in place (the sheet stays open).
need("closeQuickSettings();       // T6: the user must SEE the page" in BA
     and "toggleFullscreenMode();      // the in-window door (the P6d law)" in BA,
     "the fullscreen tile closes the sheet (the user sees the page)")
need('prefs.set("dataSaver", !prefs.b("dataSaver", false));' in BA
     and "showQuickSettings();        // background-only — stays open" in BA,
     "the background-only tile stays open (the in-place re-render)")

print()
print("G. THE 4-LAYER HIERARCHY (T7) + VERSION PINS")
print("-" * 64)
need("protected void copyLink()" in BA and "ClipData.newPlainText(\"link\"" in BA,
     "LAYER 2: copyLink (the strip's new action)")
need("quickActionStrip(stripActs)" in BA,
     "LAYER 2: the quick-action strip renders")
need('sectionLabel(this, "Quick actions")' in BA,
     "LAYER 2: the quick grid (the beta16 taxonomy round's honest header — "
     "the old 'This page' lied; the Library grid retired to the QS in "
     "beta12)")
# v1.4.37-beta12 DATED RE-POINT (the one-menu dedup): the Library grid
# RETIRED from the 3-dot sheet — the QS registry's library tiles own
# every destination + the dock's Close Bolt owns the exit door
need('new Tile("workspaces"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("recent"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and "libTiles" not in BA,
     "LAYER 2: the Library tiles re-homed to the QS (Workspaces + Recently closed)")
need("toggleSiteClean()" not in mm and "siteCleanNow(domain)" in BA,
     "LAYER 1: Clean trackers moved home (the 3-dot row retired)")
need("secHeader" in BA and "SHIELD_EMERALD" in BA,
     "LAYER 1: the security/HTTPS badge header")
need('General &amp; search' in STRINGS and 'Appearance &amp; motion' in STRINGS
     and 'Tabs &amp; workspaces' in STRINGS and 'Privacy &amp; shield' in STRINGS
     and 'Media &amp; downloads' in STRINGS and 'Backup &amp; advanced' in STRINGS,
     "LAYER 4: the seven families' retitles (the keys unchanged)")
need('"Passwords, profiles & passkeys"' in DEEP,
     "LAYER 4: the passwords door row")
need("buildScripts(rows);" in ITEMS and 'cat(R.drawable.ic_script' not in DEEP
     or "buildScripts(rows);" in ITEMS,
     "LAYER 4: the scripts fold (buildScripts rides buildAdvanced; the cat row retired)")
need("BackupActivity" in ITEMS,
     "LAYER 4: the Backup door rides its named category")
need("versionCode 258" in GRADLE, "versionCode 258")
need('versionName "1.4.37-beta111"' in GRADLE, 'versionName "1.4.37-beta111"')
need(re.search(r"## \[1\.4\.37-beta111\]", CHANGELOG) is not None,
     "the CHANGELOG carries the beta9 section")
need(re.search(r"## \[1\.4\.37-beta8\]", CHANGELOG) is not None,
     "the beta8 section survives as history (the pre-release stays live)")

print()
if FAILS:
    print("test_v1437j: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437j: ALL GREEN")
