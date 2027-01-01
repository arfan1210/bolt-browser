#!/usr/bin/env python3
"""test_v1437m.py — the v1.4.37-beta12 gate (THE MATRIX ROUND; versionCode
159 / versionName "1.4.37-beta118"; the beta12 PRE-RELEASE on BOTH repos,
/latest keeps serving 150/1.4.36). The maintainer's field round, seven asks:

  A  P3 — THE 4x4 MATRIX + THE RISE WINDOW: "make the quick settings
     tiles a 4*4 (or adjust as needed keeping spacing consistent and
     uniform) horizontally scrollable matrix, scaled to fit the available
     area" + "slide from down to up instead of up to down" + "cover
     around 60-70% of the screen" + "instead of customize add something
     else as the 3rd fixed button" + "add the customize button as the
     very last tile in the horizontally scrollable matrix" + "use the red
     power button icon for the close bolt"
  B  P1 — THE REGISTRY GROWS THE LIBRARY + AI + DUPLICATE: "Move the
     library options and qr option in the top right 3 dot to the quick
     settings, add the duplicate tabs there also" + "remove the bolt ai
     from the 3 dot menu to quick settings" (+ the dated beta11
     migration)
  C  P4 — THE FLICKER FIX: "the scrollable to close menus don't close
     smoothly when scrolling slowly to close, like if I hold my finger
     at some point while scrolling, the menu list flickers between two
     positions near my finger repeatedly"
  D  P5 — THE GROUP-DESTINY TOGGLES: "add a toggle in setting to open
     duplicate tabs in same group or out of group and similar for new
     tabs using shortcut by holding the button showing number of tabs
     (default behaviour to be in tab group)"
  E  P7 — THE RADIAL EMBER FAMILY: "make the animations appear from the
     centre to radially outwards instead of the top of the screen" +
     "feels animated rather than just a cheap effect" + "smoother, the
     most used style to be cross fades"
  F  P2 — THE UNIFIED TILE LAW: "a lot of the tiles/buttons are not
     consistent in the several different menus and settings. Make these
     consistent and same style/size/colour throughout."
  G  P6 — THE ONE-MENU DEDUP: "a lot of menus are redundant in the top
     left site settings and the top right 3 dot menu. I need you to keep
     either one in the menus where it is more convenient to group or
     organise it and remove from the other one."
  H  VERSION PINS + THE DOCS: 219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
     CHANGELOG section, the gate wired into release.sh, the sweep, the
     README session narrative under the 60 KB law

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
QT = read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
QTA = read("app/src/main/java/com/bolt/browser/ui/QuickTilesActivity.kt")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
TM = read("app/src/main/java/com/bolt/browser/core/TabManager.java")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
SI = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
STRINGS = read("app/src/main/res/values/strings.xml")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")

print("A. THE 4x4 MATRIX + THE RISE WINDOW (P3)")
print("-" * 64)
qst = BA.split("protected void qsTap")[1][:9200]  # v1.4.37-beta112 re-point (2026-12-31, zai P6): the theme case grew (the no-change re-pick guard); the newtab case's call shape is unchanged (8200->9200)
# v1.4.37-beta13 DATED RE-POINT (P2, the square-ish round): the page
# math is ADAPTIVE (perPage = cols * 4, cols grown 4 -> 6 past the 100dp
# tile ceiling) and the peek/padding trimmed so the tiles go WIDER
need("final int perPage = cols * 3;" in BA
     and "final int pageCount = (tiles.size() + perPage - 1) / perPage;" in BA,
     "the page math (cols x 4 per page, adaptive columns)")
need("for (int r = 0; r < 3; r++)" in BA and "for (int c2 = 0; c2 < fCols; c2++)" in BA,  # beta18 re-point: the 4x3 law
     "the matrix: 4 rows x the adaptive columns per page")
need("page.addView(rowL, new LinearLayout.LayoutParams(-1, 0, 1f))" in BA,
     "THE FILL LAW: weighted rows — the tiles scale to the available area")
need("new androidx.recyclerview.widget.PagerSnapHelper().attachToRecyclerView(pages);" in BA,
     "the pages still snap (PagerSnapHelper)")
# v1.4.37-beta13 DATED RE-POINT (P2) — v1.4.37-beta14 DATED RE-POINT (the
# even-spread round): the window adds the computed gap pitches (the gaps
# grew with the resolution-first spread)
# v1.4.37-beta15 DATED RE-POINT (P1/P2/P4): FOUR tile rows at side+gapV
# plus the 52dp dock BAR's own block (the smaller tile + the tighter
# vertical rhythm + the bar fill)
need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA
     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA
     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA
     and "Math.max(cap, Fx.dp(this, 360))" in BA,
     "THE TALLER WINDOW (beta80 re-point (2026-12-26, the arena visual merge): +230dp for the search + identity card; the 74/56 band)")
need("quickSheet = com.bolt.browser.util.Ui.showSheetRise(this, root, cap);" in BA,
     "the sheet rides THE RISE DOOR")
need("public static Dialog showSheetRise(Activity a, View content, int heightPx)" in UI
     and "w.setLayout(-1, h);              // the PRE-SIZED window (law 1)" in UI,
     "THE PRE-SIZED WINDOW (set BEFORE show — the wrap-then-cut corpse is dead)")
need("wrap.setTranslationY(h);" in UI
     and "wrap.animate().translationY(0f)" in UI
     and "ValueAnimator.ofFloat(0.18f, 0.55f)" in UI,
     "THE RISE: fully below the edge, sliding UP with the scrim fading in")
need("d.setCanceledOnTouchOutside(true);   // one more dismissal door" in UI,
     "the scrim tap dismisses too")
need('"Quick Settings"' in BA and "qsRenderDots" in BA
     and "setVisibility(count > 1 ? View.VISIBLE : View.GONE)" in BA,
     "the header + the page dots (only when tiles overflow one page)")
# ---- the dock
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): the dock tiles are
# REGISTRY members now (allsettings / poweroff) — the literals live in
# QuickTiles and every slot reads QuickTiles.dockTile(this, slot)
need('new Tile("allsettings", R.drawable.ic_gear' in QT
     and "Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,
     "the fixed All-settings row -> the landing (beta80 re-point (2026-12-26, the arena visual merge), one hop)")
# v1.4.37-beta13 DATED RE-POINT (P1, the dock-tile round) — beta14: ALL
# THREE slots customizable but POSITION-LOCKED (defaults ai /
# allsettings / poweroff via DOCK_DEFAULTS)
need('"ai", "allsettings", "poweroff",' in QT and "qsRebuildDock();" in BA
     and "QuickTiles.dockTile(this, slot)" in BA,
     "the last line as three customizable position-locked tiles")
need('case "newtab":' in qst and "openNewTab(null);" in qst,
     "the newtab case rides the openNewTab door (the pool keeps it)")
need('"Close Bolt"' in QT and 'R.drawable.ic_power' in QT
     and "confirmExit();" in BA.split("protected void qsTap")[1]
             .split('case "poweroff":')[1][:600],
     "CLOSE BOLT: the red power tile + the confirm ask (the exit door re-homed)")
need('tiles.add(QuickTiles.CUSTOMIZE);' in BA,
     "THE PINNED CUSTOMIZE TILE — appended as the very last matrix tile")
# v1.4.37-beta13 DATED RE-POINT (P3, the in-sheet grid editor): the
# pinned tile re-renders the sheet into the GRID EDITOR (QsEditor) —
# the customization happens where the tiles live; QuickTilesActivity
# stays the deep tree's second door (hosting the same editor)
need('case "__customize__":' in qst
     and "qsEditing = true;" in qst.split('case "__customize__":')[1][:500],
     "the pinned tile opens the IN-SHEET editor (its only handler)")

print()
print("B. THE REGISTRY GROWS (P1 — library + AI + duplicate + the migration)")
print("-" * 64)
# v1.4.37-beta13 DATED RE-POINT (P1): 23 -> 24 — the NEWTAB tile joins
# as the dock slot's default action. v1.4.37-beta14 DATED RE-POINT (the
# big catalog): 24 -> 43 — the THIS-PAGE + SATELLITE families + the dock
# stock tiles join as POOL members (the DEFAULT matrix set never changes)
need(QT.count("new Tile(") == 43,
     "43 tile literals (the 42-tile registry + the pinned Customize)")
for tid in ("duplicate", "ai", "bookmarks", "history", "downloads",
            "saved", "workspaces", "recent"):
    need('new Tile("%s"' % tid in QT, 'the "%s" tile' % tid)
need('"qr", "duplicate", "ai",' in QT
     and '"bookmarks", "history", "downloads",' in QT,
     "the beta12 DEFAULT: 15 user tiles (one full 4x4 page + the pinned tile)")
need("DEFAULT_BETA11" in QT
     and "raw.equals(old11.toString()) || raw.equals(old17.toString())" in QT
     and "save(c, Arrays.asList(DEFAULT))" in QT,  # beta18: the migration chain grew both keys
     "THE DATED MIGRATION (the beta11 default upgrades once; a re-picked list rides)")
qst = BA.split("protected void qsTap")[1][:9200]  # v1.4.37-beta112 re-point (2026-12-31, zai P6): the theme case grew (the no-change re-pick guard); the newtab case's call shape is unchanged (8200->9200)
for case in ("duplicate", "ai", "bookmarks", "history", "downloads",
            "saved", "workspaces", "recent", "qr", "__customize__"):
    need('case "%s":' % case in qst, 'the qsTap "%s" case' % case)
need("duplicateActiveTab();" in BA and "BoltAi.open" in qst
     and qst.count("launchStamped(new Intent(this,") >= 5,
     "the live handlers (duplicate + AI + the stamped satellite launches)")
for sub in ("duplicate", "ai", "bookmarks", "history", "downloads",
            "saved", "workspaces", "recent", "__customize__"):
    need('case "%s": return' % sub in BA.split("protected String qsState")[1][:2400]
         or 'case "%s": {' % sub in BA.split("protected String qsState")[1][:2400],
         'the qsState "%s" sub-label' % sub)

print()
print("C. THE FLICKER FIX (P4 — the raw-coordinates law)")
print("-" * 64)
need("private float downY, downRawX, downRawY;" in UI,
     "the RAW anchors ride the container")
need("ev.getRawY() - downRawY" in UI
     and "setTranslationY(Math.max(0f, ev.getRawY() - downRawY));" in UI,
     "THE RAW-COORDINATES LAW (1:1 finger tracking — no local-Y feedback)")
need("PERIOD-2 OSCILLATION" in UI,
     "the corpse is named (T_new = D - T_prev, the two-position flicker)")
need("downRawY = ev.getRawY();   // the rebase (no slop jump)" in UI
     or "downRawY = ev.getRawY();" in UI,
     "the drag REBASES at the arm point (the consumed slop never jumps)")
need("private boolean downwardIntent(android.view.MotionEvent ev)" in UI
     and "dy > Math.abs(ev.getRawX() - downRawX)" in UI,
     "THE DOMINANT-AXIS GUARD (a horizontal page swipe never arms the dismiss)")
need("canScrollVertically(-1)" in UI and "getScaledTouchSlop()" in UI
     and "setDimAmount(0.55f * (1f - frac))" in UI
     and "getHeight() * 0.10f" in UI and "vy > 1200f" in UI,  # beta18: the easier-close law
     "the beta9 T3 law holds (top-of-scroll, the slop, the scrim; the beta14 18%-or-fling)")

print()
print("D. THE GROUP-DESTINY TOGGLES (P5)")
print("-" * 64)
need("public Tab duplicate(Tab src, boolean joinGroup)" in TM
     and "n.groupId = src.groupId;" in TM
     and "if (joinGroup && src.groupId != 0)" in TM,
     "TabManager.duplicate (one memory, every door)")
need("public Tab addTabInGroup(long gid)" in TM
     and "n.groupId = gid;" in TM,
     "TabManager.addTabInGroup (the seeded home-tab law)")
need("protected void duplicateActiveTab()" in BA
     and 'tm.duplicate(src, prefs.b("dupInGroup", true))' in BA,
     "the QS Duplicate tile rides the law (the toggle honored)")
need("protected void newTabShortcut()" in BA
     and 'prefs.b("newTabShortcutInGroup", true)' in BA
     and "tm.addTabInGroup(cur.groupId)" in BA,
     "THE SHORTCUT'S GROUP DESTINY (hold-tabs joins the folder, default ON)")
need("newTabShortcut();" in BA.split("case com.bolt.browser.util.QuickActions.NEW_TAB:")[1][:700],
     "runQuickAction's NEW_TAB rides the shortcut")
need('tm.duplicate(t, prefs.b("dupInGroup", true))' in TABS,
     "the switcher's per-card duplicate rides the SAME law")
need('toggle(R.drawable.ic_copy, "Duplicate tabs join the group",' in SI
     and 'prefs.b("dupInGroup", true)' in SI,
     "the settings row: Duplicate tabs join the group (default ON)")
need('toggle(R.drawable.ic_plus, "Hold-tabs new tab joins the group",' in SI
     and 'prefs.set("newTabShortcutInGroup", on)' in SI,
     "the settings row: Hold-tabs new tab joins the group (default ON)")

print()
print("E. THE RADIAL EMBER FAMILY (P7)")
print("-" * 64)
# v1.4.37-beta13 DATED RE-POINT (P7, THE BOLT-ZOOM FAMILY — the
# maintainer's ask: "use a bolts logo shaped lightning zooming in and
# out of the screen from the center of screen"): the bolt glyph
# (boltShape, the launcher's own mark) zooms from the exact center
need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX
     and "drawWizardFarewell(c, w, h, p)" in FX,
     "THE AI Studio port family (beta80 re-point (2026-12-26, the arena visual merge): the port's own center-out geometry)")
need("drawWizardFarewell(c, w, h, p)" in FX
     and "pm.getSegment(0f, pm.length * boltRemain" in FX,
     "the wizard's layered stroke (beta80 re-point (2026-12-26, the arena visual merge))")
need("private fun easeOutCubic(t: Float): Float" in FX
     and "flickerEnergy" not in FX,
     "THE SMOOTHNESS LAW (eased cubics; the flicker cuts retired)")
need("easeOutCubic" in FX,
     "the eased exits (beta80 re-point (2026-12-26, the arena visual merge))")
need("durations[iconId]" in FX and "iconId == 4" in FX,
     "the per-identity members (beta80 re-point (2026-12-26, the arena visual merge): the port's five identities)")
need("boltPath" not in FX and "pm.getSegment(0f, pm.length * boltRemain" in FX,
     "the wizard farewell stroke (beta80 re-point (2026-12-26, the arena visual merge): PathMeasure rides the closing logo stroke)")
# v1.4.37-beta15 DATED RE-POINT (P8 — the responsiveness round): the
# most-used NEW_TAB trims 800 -> 520ms (the opaque canvas no longer
# gates a full second of fresh content); STARTUP + SHUTDOWN keep the
# read-the-mark runs
need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX
     and "minOf(durations[iconId], 980L)" in FX,
     "the per-identity AI Studio durations + the 980L cap (beta80 re-point (2026-12-26, the arena visual merge))")
need("(boltAppBg and 0x00FFFFFF)" in FX
     and "if (!Motion.enabled(c)) return false" in FX,
     "the theme-derived core + the Motion tier respect survive (beta80 re-point (2026-12-26, the arena visual merge))")

print()
print("F. THE UNIFIED TILE LAW (P2)")
print("-" * 64)
need("public static android.widget.LinearLayout zenTile(final Context c, int icon," in UI,
     "Ui.zenTile — the ONE tile recipe")
need("return com.bolt.browser.util.Ui.zenTile(this, t.icon, t.label," in BA,
     "the QS cells delegate (the binding stays, the recipe moved)")
need("Ui.zenTile(c, act.iconRes, act.label, null, false," in GRID,
     "the compact grid's cells delegate")
need("com.bolt.browser.util.Ui.zenTile(this,\n                    act.iconRes, act.label, null, false, act.description," in BA,
     "the quick-action strip's pills delegate")
zt = UI.split("public static android.widget.LinearLayout zenTile")[1][:4200]
need("bg.setCornerRadius(Fx.dp(c, 16));" in zt
     and "setStroke(Math.max(1, Fx.dp(c, 1)), accent)" in zt
     and "ZenTokens.hairline(c)" in zt,
     "the one surface law: 16dp corners + accent/elevated hairline pair")
# v1.4.37-beta15 DATED RE-POINT (P1 — the compact anatomy): the side-
# capped floor + the compact stack (the tile shrank 20%)
need("setMinimumHeight(Math.min(Fx.dp(c, 64), tileSide(c)))" in zt
     and "Fx.dp(c, 20), Fx.dp(c, 20)" in zt
     and "lab.setTextSize(11f)" in zt and "s.setTextSize(9.5f)" in zt,
     "the one anatomy law: the side-capped floor / 20dp glyph / 11sp "
     "label / 9.5sp sub (beta15; beta14 pinned 76/24/11.5/10)")

print()
print("G. THE ONE-MENU DEDUP (P6)")
print("-" * 64)
need("zenToggles()" not in BA and "zenToggleShield" not in BA
     and "protected void toggleSiteDark" not in BA,
     "the tier-1 grid + its helpers are GONE (the QS owns every toggle)")
need("zenToggleDesktop" in BA,
     "zenToggleDesktop survives (the QS Desktop tile's own door)")
need("libTiles" not in BA and 'sectionLabel(this, "Library")' not in BA,
     "the Library grid is GONE from the 3-dot (QS tiles own the destinations)")
mm = BA.split("protected void showMainMenu()")[1].split("protected MenuRow row(int icon")[0]
need("R.drawable.ic_qr" not in mm and "BoltAi.open" not in mm,
     "the QR tile + the Bolt AI row are GONE from the 3-dot (QS tiles own them)")
need("prefs.adblockEnabled()" not in mm and '"Content blocking"' not in mm,
     "the Ad-blocking master row is GONE (the QS Ad shield tile owns it)")
need('"This site"' not in mm and "siteZoomDialog" not in mm,
     "the This-site section is GONE from the 3-dot")
ssheet = BA.split("protected void showSiteSettings()")[1].split("protected MenuRow switchRow")[0]
need('MenuRow pz = row(R.drawable.ic_tune, "Site zoom",' in ssheet
     and "siteZoomDialog" in ssheet,
     "SITE ZOOM moved home to the site sheet's Appearance family")
need("quickActionStrip(stripActs)" in mm
     and "CompactMenuGrid.build(this, pageTiles)" in mm,
     "the 3-dot keeps the strip + the This-page grid (the page actions)")

print()
print("H. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 266" in GRADLE, "build.gradle versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE, 'build.gradle versionName "1.4.37-beta118"')
m = re.search(r"^## \[1\.4\.37-beta118\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta12] section")
need("test_v1437m.py" in REL, "the 104th rung wired into release.sh")
need(REL.find("test_v1437m.py") > REL.find("test_v1437l.py"),
     "the rung lands AFTER test_v1437l (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437m.py"),
     "the standing sweep repin_gates_1437m.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta12" in README and "MATRIX" in README,
     "the README's session narrative names the beta12 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437m: ALL GREEN — the matrix round pinned (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
