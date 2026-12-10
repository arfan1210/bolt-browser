#!/usr/bin/env python3
"""test_v1437n.py — the v1.4.37-beta13 gate (THE DOCK-TILE ROUND; versionCode
160 / versionName "1.4.37-beta13"; the beta13 PRE-RELEASE on BOTH repos,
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
  H  VERSION PINS + THE DOCS: 160 / 1.4.37-beta13 in build.gradle, the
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
README = read("README.md")
REL = read("scripts/release.sh")
ZENSUB = read("app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt")

print("A. THE THREE-TILE LAST LINE + THE CUSTOM SLOT (P1)")
print("-" * 64)
need("qsRebuildDock();" in BA and '"All settings"' in BA,
     "the fixed last line renders as tiles (qsRebuildDock)")
need("QuickTiles.dockTile(this)" in BA and "qsDockHost" in BA,
     "the CUSTOM SLOT reads the live dock preference")
need("protected void qsRebuildDock()" in BA
     and "R.drawable.ic_gear" in BA.split("protected void qsRebuildDock")[1][:1500],
     "the dock's All-settings tile (the deep tree, one hop)")
need('R.drawable.ic_power' in BA
     and '"Close Bolt"' in BA
     and "confirmExit();" in BA.split("R.drawable.ic_power")[1][:1400]
     and '"Power Bolt off — a Yes/No ask guards an accidental tap."' in BA,
     "CLOSE BOLT: the red power tile + the confirm ask (the destructive arm)")
need('case "newtab":' in BA and "openNewTab(null);" in BA
     .split("protected void qsTap")[1][:9000],
     "the newtab case rides the same openNewTab door")
need('"Add · remove · reorder"' in BA and 'case "newtab": return "A fresh tab";' in BA,
     "the customize + newtab live state lines")
# the dock-slot law in the registry
need('DOCK_KEY = "qsDockTile"' in QT and 'DOCK_DEFAULT = "newtab"' in QT,
     "the dock preference (qsDockTile, New tab default)")
need('new Tile("newtab"' in QT and 'DOCK_POOL = {' in QT
     and '"newtab", "duplicate", "incognito", "qr", "ai",' in QT,
     "the DOCK_POOL (the one-tap actions that read well as the slot)")
need("public static Tile dockTile(Context c)" in QT
     and "public static void saveDock(Context c, String id)" in QT,
     "dockTile() + saveDock() (the fallback + the commit)")
need("QuickTiles.dockTile(a)" in QSE and "pickDock(a)" in QSE
     and "QuickTiles.saveDock(a, pool[w].id)" in QSE,
     "the shared dock picker (one picker, two doors)")
need('qsEditing ? "Tap to change" : qsState(dt)' in BA,
     "the middle tile wears its swap affordance in EDIT MODE")

print()
print("B. THE SQUARE-ISH GEOMETRY (P2)")
print("-" * 64)
need("final int peek = Fx.dp(this, 24);" in BA
     and "final int pagePad = Fx.dp(this, 12);" in BA,
     "the 24dp peek + the 12dp page padding (the wider-tiles ask)")
need("final int cellGap = Fx.dp(this, 3);" in BA,
     "the 6dp tile pitch (the spacing law never moves)")
need("while (cols < 6 && tileW > Fx.dp(this, 100)) {" in BA,
     "the adaptive column law (4 -> 6 past the 100dp tile ceiling)")
need("final int perPage = cols * 4;" in BA
     and "final int pageCount = (tiles.size() + perPage - 1) / perPage;" in BA,
     "the page math (cols x 4, adaptive)")
need("qsTileH = Math.max(Fx.dp(this, 64), tileW);" in BA,
     "the square-ish height (the tile height targets the width)")
need("int want = Fx.dp(this, 113) + 5 * qsTileH;" in BA
     and "Math.min(want, (int) (sH * 0.70f)), (int) (sH * 0.60f)" in BA
     and "Math.max(cap, Fx.dp(this, 380))" in BA,
     "THE DERIVED WINDOW (the tile math clamped into the 60-70% band)")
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
need("vy > 2000f" in UI and "getHeight() * 0.28f" in UI,
     "the 28%-or-fling verdict survives")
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
gsw = TABS.split("protected void openGroupSheet")[1][:6500]
need("tm.close(idx);" in gsw and "showUndoSnack();" in gsw,
     "the swipe closes through the SAME backend (the 7-day rest + the undo)")
need('"Group emptied"' in TABS and "ga.notifyItemRemoved(pos);" in TABS,
     "the last member's swipe dismisses the sheet")

print()
print("F. THE BOLT-ZOOM FAMILY (P7)")
print("-" * 64)
need("private val boltShape = Path().apply {" in FX
     and "private fun drawBolt(c: Canvas, cx: Float, cy: Float," in FX,
     "THE BOLT GLYPH (the launcher's mark as a hand-built Path)")
need("private fun glyphHeight(w: Float, h: Float): Float" in FX
     and "Math.min(w, h) * 0.52f" in FX,
     "the center-out target (the short-side law)")
need('"BOLT BLOOM"' in FX and '"CENTER BOLT"' in FX and '"BOLT EMBER"' in FX,
     "the three named members (bloom / center-bolt / ember)")
need("drawLayer(c, cx, cy, s * 1.22f, deg, alpha * 0.18f, fills[0])" in FX
     and "private val fills = Array(3)" in FX,
     "the three-layer fill law (glow / body / core)")
need("ringLayers" not in FX and "centerRadius" not in FX,
     "the rings are GONE (the radial-circle corpse)")
need("Mode.STARTUP -> 820L" in FX and "Mode.NEW_TAB -> 650L" in FX
     and "Mode.SHUTDOWN -> 700L" in FX,
     "the baselines survive (820 / 650 / 700, Motion-scaled)")
need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in FX
     and "CROSS-FADE" in FX and "PathMeasure" not in FX,
     "the theme-accordance core + the cross-fade law + no cheap effects")

print()
print("G. THE SKIN-ACCORDANCE LAW + THE CANONICAL TILE SIDE (P6)")
print("-" * 64)
need("public static int tileSide(Context c)" in UI,
     "Ui.tileSide — the ONE canonical tile side")
need("Ui.tileSide(c), 1f" in GRID,
     "the compact grid cells render at the canonical side")
need("Ui.tileSide(this), 1f" in BA,
     "the quick-action strip's pills render at the canonical side")
need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU
     and "Ui.tileSide(c), Ui.tileSide(c)" in MENU,
     "the card tier renders through THE ONE TILE RECIPE (the site sheet's cards)")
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
need("versionCode 160" in GRADLE, "build.gradle versionCode 160")
need('versionName "1.4.37-beta13"' in GRADLE,
     'build.gradle versionName "1.4.37-beta13"')
m = re.search(r"^## \[1\.4\.37-beta13\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta13] section")
need("test_v1437n.py" in REL, "the 105th rung wired into release.sh")
need(REL.find("test_v1437n.py") > REL.find("test_v1437m.py"),
     "the rung lands AFTER test_v1437m (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437n.py"),
     "the standing sweep repin_gates_1437n.py exists")
need(len(README.encode("utf8")) <= 60000,
     "the README 60 KB law holds (%d B)" % len(README.encode("utf8")))
need("beta13" in README and "DOCK-TILE" in README,
     "the README's session narrative names the beta13 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437n: ALL GREEN — the dock-tile round pinned (160 / 1.4.37-beta13)")
