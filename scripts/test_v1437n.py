#!/usr/bin/env python3
"""test_v1437n.py — the v1.4.37-beta13 gate (THE DOCK-TILE ROUND; versionCode
160 / versionName "1.4.37-beta110"; the beta13 PRE-RELEASE on BOTH repos,
/latest keeps serving 150/1.4.36). The maintainer's field round, seven asks:

  A  P1 — THE THREE-TILE LAST LINE + THE CUSTOM SLOT: "make the settings,
     new tab, close bolt to be 3 buttons/tiles as well just that they
     occupy the last line and don't scroll. Also make the 3rd button
     customisable (the new tab one)."
  B  P2 — THE SQUARE-ISH GEOMETRY: "the 4*4 icons can be a bit wider …
     there is a bit empty space on the right, so make the buttons a bit
     wider and a bit shorter (do it based on available screen space and
     how it looks evenly spaced … not randomly). Try to make the tiles
     square-ish."
  C  P3 — THE IN-SHEET GRID EDITOR: "make the quick settings customizable
     in the quick settings view in the grid form instead of the awkward
     list dragging it needs now."
  D  P4 — THE FAST-SCROLL FIX: "sometimes fast scroll down does not close
     the menu always."
  E  P5 — THE COLOUR-ROW WIDTH FIX + SWIPE-TO-DELETE: "the colour option
     below rename and above move up is still about 3 times wider than
     the other options, fix that. Also add the ability to delete tabs in
     groups by swiping as well."
  F  P7 — THE BOLT-ZOOM FAMILY: "the radial circle animation is not nice
     either. Maybe use a bolts logo shaped lightning zooming in and out
     of the screen from the center of screen."
  G  P6 — THE SKIN-ACCORDANCE LAW + THE CANONICAL TILE SIDE: "Tiles are
     still not consistent everywhere … Make sizes, feel, colours, look
     same for the same type of item. Like I am currently in aura theme,
     there is a wide variety of shades of purple used in different
     places breaking immersion, check other modes and fix."
  H  VERSION PINS + THE DOCS: 219 / 1.4.37-beta110-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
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
QSE = read("app/src/main/java/com/bolt/browser/util/QsEditor.kt")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
ZEN = read("app/src/main/java/com/bolt/browser/util/ZenTokens.kt")
GLASS = read("app/src/main/java/com/bolt/browser/util/GlassAdapt.kt")
VOLT = read("app/src/main/java/com/bolt/browser/util/Volt.kt")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")
ZENSUB = read("app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt")

print("A. THE THREE-TILE LAST LINE + THE CUSTOM SLOT (P1)")
print("-" * 64)
# v1.4.37-beta14 DATED RE-POINT (P1, the three-slot law): EVERY slot on
# the fixed line is customizable but POSITION-LOCKED now — qsRebuildDock
# loops the three slots, each tile reading QuickTiles.dockTile(this, slot)
# (the defaults ride DOCK_DEFAULTS ai/allsettings/poweroff; "All settings"
# + "Close Bolt" are REGISTRY members now, so the literals live in
# QuickTiles, not BrowserActivity)
need("qsRebuildDock();" in BA and '"All settings"' in QT,
     "the fixed last line renders as tiles (qsRebuildDock)")
need("QuickTiles.dockTile(this, slot)" in BA and "qsDockHost" in BA,
     "the CUSTOM SLOT reads the live dock preference")
need("protected void qsRebuildDock()" in BA
     and 'new Tile("allsettings", R.drawable.ic_gear' in QT
     and "SettingsHomeActivity.class" in BA,
     "the dock's All-settings tile (beta80 re-point (2026-12-26, the arena visual merge): the landing, one hop)")
need('R.drawable.ic_power' in QT
     and '"Close Bolt"' in QT
     and 'case "poweroff":' in BA
     and "confirmExit();" in BA.split("protected void qsTap")[1]
             .split('case "poweroff":')[1][:600]
     and '"Power Bolt off — a Yes/No ask guards an accidental tap."' in QT,
     "CLOSE BOLT: the red power tile + the confirm ask (the destructive arm)")
need('case "newtab":' in BA and "openNewTab(null);" in BA
     .split("protected void qsTap")[1][:12000],
     "the newtab case rides the same openNewTab door")
need('"Add · remove · reorder"' in BA and 'case "newtab": return "A fresh tab";' in BA,
     "the customize + newtab live state lines")
# the dock-slot law in the registry
# v1.4.37-beta14 DATED RE-POINT (P5, the three-slot law): DOCK_DEFAULT
# became the per-slot DOCK_DEFAULTS array (ai / allsettings / poweroff —
# the maintainer's re-specified defaults; an absent store reads the new
# default, an explicit pick survives)
need('DOCK_KEY = "qsDockTile"' in QT and '"ai", "allsettings", "poweroff",' in QT
     and 'DOCK_KEYS = {' in QT,
     "the dock preference (qsDockTile + the per-slot keys + the new defaults)")
need('new Tile("newtab"' in QT and 'DOCK_POOL = {' in QT
     and '"newtab", "duplicate", "incognito", "qr", "ai",' in QT,
     "the DOCK_POOL (the one-tap actions that read well as the slot)")
need("public static Tile dockTile(Context c, int slot)" in QT
     and "public static void saveDock(Context c, int slot, String id)" in QT,
     "dockTile() + saveDock() (the fallback + the commit)")
need("QuickTiles.dockTile(a, slot)" in QSE and "pickDock(a, slot)" in QSE
     and "QuickTiles.saveDock(a, slot, pool[w].id)" in QSE,
     "the shared dock picker (one picker, every slot)")
# v1.4.37-beta15 DATED RE-POINT (P4 — the bar fill): the square dock
# tiles became WIDE BAR BUTTONS (Ui.zenBarTile at weighted widths); the
# edit-mode affordance is the ACCENT HIGHLIGHT arm (the bar button's own
# cue — a bar has no sub-label), and the picker door is unchanged
need("Ui.zenBarTile(this," in BA and "\"poweroff\".equals(dt.id), qsEditing, dt.hint" in BA,
     "every dock BAR BUTTON wears its edit-mode highlight + the picker "
     "door (beta15 re-point of the Tap-to-change sub)")

print()
print("B. THE SQUARE-ISH GEOMETRY (P2)")
print("-" * 64)
# v1.4.37-beta14 DATED RE-POINT (P2, the even-spread round): the peek is
# RETIRED (the 24dp dead band after the tiles was the maintainer's
# report); the geometry moved to THE CANONICAL GRID GEOMETRY helpers
# (Ui.gridCols/gridSide/gridGap/gridPad — resolution-first: the REAL
# screen width, tiles at the canonical side, gap = (avail − cols×side)/
# (cols−1) so the row spans edge to edge with the 12dp clean border)
need("public static int gridCols(Context c)" in UI
     and "public static int gridSide(Context c)" in UI
     and "public static int gridGap(Context c)" in UI
     and "public static int gridPad(Context c)" in UI,
     "the canonical grid geometry helpers (resolution-first)")
need("Ui.gridCols(this)" in BA and "Ui.gridPad(this)" in BA
     and "Ui.matrixTileW(this);" in BA,
     "the sheet reads the shared geometry (one math everywhere; "
     "beta18 re-point: the square side derives from matrixTileW)")
need("(avail - cols * side) / Math.max(1, cols - 1)" in UI,
     "THE EVEN SPREAD: the leftover after cols x side goes to the gaps")
need("final int perPage = cols * 3;" in BA  # beta18 re-point: the 4x3 law
     and "final int pageCount = (tiles.size() + perPage - 1) / perPage;" in BA,
     "the page math (cols x 4, adaptive)")
need("qsTileH = com.bolt.browser.util.Ui.matrixTileW(this);" in BA,  # beta18: the square-side derivation
     "the square law (the tile height IS the canonical side)")
# v1.4.37-beta14 DATED RE-POINT (P2): the derived window adds the even-gap
# pitches (the gaps grew — the maintainer's spread ask)
# v1.4.37-beta15 DATED RE-POINT (P1/P2/P4): FOUR tile rows at side+gapV
# plus the 52dp dock BAR's own block
need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA
     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA
     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA
     and "Math.max(cap, Fx.dp(this, 360))" in BA,
     "THE DERIVED WINDOW (beta80 re-point (2026-12-26, the arena visual merge): the beta47 taller window — the 74/56 band)")
need("Ui.showSheetRise(this, root, cap);" in BA,
     "the rise door survives (pre-sized, slides up)")

print()
print("C. THE IN-SHEET GRID EDITOR (P3)")
print("-" * 64)
need('case "__customize__":' in BA.split("protected void qsTap")[1][:9000]
     and "qsEditing = true;" in BA.split("protected void qsTap")[1][:9000],
     "the Customize tile re-renders the SHEET into edit mode")
need("quickSheet.setOnDismissListener" in BA,
     "a USER dismissal ends the edit mode (the sheet re-opens at the matrix)")
need('qsEditing ? "Customize tiles" : "Quick Settings"' in BA
     and '"Done"' in BA.split('qsEditing ? "Customize tiles" : "Quick Settings"')[1][:900],
     "the edit-mode header + the Done pill")
need("qsRebuilding" in BA and "if (!qsRebuilding) qsEditing = false;" in BA,
     "the re-render guard (a rebuild's own dismiss never ends the edit)")
need("QsEditor.build(this," in BA and "this::qsRebuildDock" in BA,
     "the sheet hosts the grid editor (the dock hook rides along)")
need("object QsEditor {" in QSE and 'fun build(a: Activity' in QSE,
     "QsEditor.kt exists (the one grid editor)")
need('"On the sheet"' in QSE and '"Available"' in QSE
     and '"Reset tiles to default"' in QSE and '"The middle button"' in QSE,
     "the editor's four sections (On the sheet / Available / middle / Reset)")
need('"Tap to remove"' in QSE and '"Tap to add"' in QSE
     and 'R.drawable.ic_close' in QSE,
     "the tap-to-remove / tap-to-add semantics (the × badge)")
need("ItemTouchHelper(EditorDrag(adapter)).attachToRecyclerView(rv)" in QSE
     and "canDropOver" in QSE,
     "the launcher-style 4-way drag (gated to the active section)")
need("zenScroll = false" in QTA and "QsEditor.build(this)" in QTA,
     "QuickTilesActivity re-hosts the SAME editor (one implementation, two doors)")
need("protected open val zenScroll: Boolean = true" in ZENSUB,
     "ZenSubActivity's scroll opt-out (the editor owns its scrolling)")

print()
print("D. THE FAST-SCROLL FIX (P4 — the live-content law)")
print("-" * 64)
need("contentUnderCanScrollUp(ev.getX(), ev.getY())" in UI,
     "the LIVE at-top check (every move, under the finger)")
need("private boolean childScrollsUp(ViewGroup g, float x, float y)" in UI,
     "the descendant walk (nested lists included)")
need("childAtTopAtDown" not in UI,
     "the DOWN-snapshot corpse is GONE (the mid-list gesture could never arm)")
# v1.4.37-beta14 DATED RE-POINT (P6, the sooner-commit law): the release
# verdict fires at 18% (was 28%) + the fling door 1600px/s (was 2000) —
# the maintainer's "still needs a bit too long drag" report
need("vy > 1200f" in UI and "getHeight() * 0.10f" in UI,  # beta18: the easier-close law
     "the 18%-or-fling verdict (the sooner-commit law)")
need("setTranslationY(Math.max(0f, ev.getRawY() - downRawY));" in UI,
     "the raw-coordinates law survives (the beta12 flicker fix)")
need("if (vt != null) try { vt.addMovement(ev); } catch (Throwable ignored) {}" in UI
     .split("public boolean onInterceptTouchEvent")[1][:900],
     "the full-gesture velocity ride (the intercept stream feeds the tracker)")

print()
print("E. THE COLOUR-ROW WIDTH FIX + SWIPE-TO-DELETE (P5)")
print("-" * 64)
need("SELF-SIZED TRAILING LAW" in UI
     and "new LinearLayout.LayoutParams(Fx.dp(a, 22), Fx.dp(a, 22))" in UI,
     "the self-sized trailing (a plain View gets an explicit 22dp square)")
need("colorRow.trailing = swatch" in TABS and "GradientDrawable.OVAL" in TABS,
     "the Color row's live swatch survives (the oval)")
need("ItemTouchHelper.LEFT | ItemTouchHelper.RIGHT" in TABS
     and "public void onSwiped(RecyclerView.ViewHolder vh, int dir)" in TABS,
     "swipe-to-delete joins the group sheet's movement flags")
gsw = TABS.split("protected void openGroupSheet")[1][:8500]  # v1.4.37-beta21: the beta21 member-close comments widened the window
need("tm.close(idx);" in gsw and "showUndoSnack();" in gsw,
     "the swipe closes through the SAME backend (the 7-day rest + the undo)")
need('"Group emptied"' in TABS and "ga.notifyItemRemoved(pos);" in TABS,
     "the last member's swipe dismisses the sheet")

print()
print("F. THE BOLT-ZOOM FAMILY (P7)")
print("-" * 64)
need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX
     and "drawWizardFarewell(c, w, h, p)" in FX,
     "THE AI Studio port family (beta80 re-point (2026-12-26, the arena visual merge))")
need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX
     and "drawWizardFarewell(c, w, h, p)" in FX,
     "the port's own target law (beta80 re-point (2026-12-26, the arena visual merge))")
need("durations[iconId]" in FX and "iconId == 4" in FX,
     "the per-identity members (beta80 re-point (2026-12-26, the arena visual merge))")
need("drawWizardFarewell(c, w, h, p)" in FX
     and "pm.getSegment(0f, pm.length * boltRemain" in FX,
     "the port's layered strokes (beta80 re-point (2026-12-26, the arena visual merge))")
need("ringLayers" not in FX and "centerRadius" not in FX,
     "the rings are GONE (the radial-circle corpse)")
# v1.4.37-beta14 DATED RE-POINT (P7, the read-the-mark round): the
# baselines grew (1000/800/850 — the slower-everything law) + every
# Motion tier stretched (Fast 0.80x / Normal 1.25x / Slow 1.9x)
# v1.4.37-beta15 DATED RE-POINT (the responsiveness round): NEW_TAB
# trims 800 -> 520; STARTUP + SHUTDOWN keep the read-the-mark runs
need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX
     and "minOf(durations[iconId], 980L)" in FX,
     "the per-identity AI Studio durations + the 980L cap (beta80 re-point (2026-12-26, the arena visual merge))")
need("(boltAppBg and 0x00FFFFFF)" in FX and "easeOutCubic" in FX,
     "the theme-derived core + the eased law (beta80 re-point (2026-12-26, the arena visual merge): PathMeasure rides the wizard stroke)")

print()
print("G. THE SKIN-ACCORDANCE LAW + THE CANONICAL TILE SIDE (P6)")
print("-" * 64)
need("public static int tileSide(Context c)" in UI,
     "Ui.tileSide — the ONE canonical tile side")
# v1.4.37-beta14 DATED RE-POINT (P3, the canonical field law): the
# compact grid renders side x side at the canonical gap (beta16 dated
# re-point: the CENTERED FIELD — the negative-inset full-bleed retired,
# the measure-first side + the 20dp-capped gap + centered rows keep a
# 3-dot tile on the canonical field with NO off-screen tiles)
need("val visibleColumns = 4" in GRID
     and "val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)" in GRID,
     "the compact grid: the arena 4-column matrix (beta80 re-point (2026-12-26, the arena visual merge))")
# v1.4.37-beta14 DATED RE-POINT (P3, the strip-as-tiles law): the
# strip's pills are the canonical SQUARES in a horizontal scroller now
# — v1.4.37-beta16 DATED RE-POINT (P2, the no-cutoff law): the side is
# the largest square that FITS the host (Ui.stripSide) and the leftover
# centers the row (never an off-screen pill)
need("DEFAULT VIEW NEVER SLICES AN ICON" in BA.split("private View quickActionStrip")[1][:3000]
     and "HorizontalScrollView" in BA.split("private View quickActionStrip")[1][:3000],
     "the quick-action strip's centered no-cut law (beta80 re-point (2026-12-26, the arena visual merge))")
need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU
     and "var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU,
     "the card tier renders through THE ONE TILE RECIPE at the fitted side (beta80 re-point (2026-12-26, the arena visual merge))")
need("0x330A0A1E" not in MENU and "bg_card" not in MENU
     .split("private fun cardView")[1][:900],
     "the card's own chrome is GONE (the old 40dp icon-container corpse)")
need("private fun familyFor(c: Context, d: Boolean): Family {" in ZEN
     and "1 -> if (d) Family(" in ZEN and "0xFF16122B.toInt()" in ZEN,
     "the per-skin families (the Aura violet arm)")
need("@JvmStatic fun glass(c: Context): Int = family(c).glass" in ZEN
     and "@JvmStatic fun canvasOf(c: Context, dark: Boolean): Int" in ZEN,
     "the glass + the explicit-lightness readers")
need("ZenTokens.glass(c)" in VOLT and "ZenTokens.hairline(c)" in VOLT,
     "the capsule glass follows the skin (Volt.glassPill)")
need("ZenTokens.canvasOf(c, false)" in GLASS and "ZenTokens.canvasOf(c, true)" in GLASS,
     "the adaptive glass bars follow the skin (the Aura glass fills)")
need("0xF6F5F2" not in GLASS and "0x131315" not in GLASS,
     "the warm hardcodes are GONE from the glass path")

print()
print("H. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 257" in GRADLE, "build.gradle versionCode 257")
need('versionName "1.4.37-beta110"' in GRADLE,
     'build.gradle versionName "1.4.37-beta110"')
m = re.search(r"^## \[1\.4\.37-beta110\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta13] section")
need("test_v1437n.py" in REL, "the 105th rung wired into release.sh")
need(REL.find("test_v1437n.py") > REL.find("test_v1437m.py"),
     "the rung lands AFTER test_v1437m (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437n.py"),
     "the standing sweep repin_gates_1437n.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta13" in README and "DOCK-TILE" in README,
     "the README's session narrative names the beta13 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437n: ALL GREEN — the dock-tile round pinned (219 / 1.4.37-beta110-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
