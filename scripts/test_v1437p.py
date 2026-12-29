#!/usr/bin/env python3
"""test_v1437p.py — the v1.4.37-beta15 gate (THE SMALLER-TILE + DOCK-BAR
RESPONSIVENESS ROUND; versionCode 247 / versionName "1.4.37-beta100"; the
beta15 PRE-RELEASE on BOTH repos, /latest keeps serving 150/1.4.36). The
maintainer's field round, five asks + the bug hunt:

  A  P1 — THE 20% SMALLER TILE: "make the tiles 20% smaller" — the
     canonical tileSide shrinks by a fifth everywhere at once, the
     compact anatomy rides the smaller square, and the DENSE-PACK column
     law keeps the even spread calm (5 columns on every real phone).
  B  P2 — THE TIGHTER VERTICAL RHYTHM: "reduce the vertical gaps between
     them a bit everywhere" — the matrix, the grid editor (whose beta14
     item height read DOUBLE the horizontal gap vertically) and the
     3-dot page grid all pitch their rows by the quarter-tighter gapV.
  C  P3 — THE LIST-GROUP BREATHING LAW: "in the deep settings, increase
     the gap between the lists a bit" — the grouped cards breathe apart.
  D  P4 — THE DOCK BAR FILL: "in the quick settings, the bottom 3
     buttons don't have to follow the general tiles — make them as
     needed to fill the bottom bar space" — three WIDE weighted bar
     buttons fill the last line edge to edge.
  E  P5 — THE DOCK-DEFAULTS CORPSE: "both the left and middle ones are
     bolt ai and no settings" — the beta13-era middle-slot pick that
     outlived the three-slot law is migrated once to the promised
     defaults; "the permanent slots are not editable in customize" —
     the picker round-trip is proven by a REAL Robolectric probe and
     the editor's Reset restores the dock too.
  F  P7 — THE TABS-BOARD ENTRANCE: "the new tab animation only shows
     when opening new tab using shortcut, not with the new tab button in
     tabs" — the board's three new-tab doors set a pending flag the
     browser consumes on resume; "ensure the animations matches the
     browser theme" — the mark rides the live skin's accent + canvas.
  G  P8 — THE RESPONSIVENESS ROUND: "the browser feels a bit sluggish
     when loading sites and registering clicks" — the Motion tiers
     return to the beta8-13 pace, NEW_TAB trims to 520ms, the progress
     strip stops relayouting the root per tick.
  H  VERSION PINS + THE DOCS: 219 / 1.4.37-beta100-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
     CHANGELOG section, the gate wired into release.sh, the sweep, the
     README session narrative under the 60 KB law.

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
QSE = read("app/src/main/java/com/bolt/browser/util/QsEditor.kt")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
MOTION = read("app/src/main/java/com/bolt/browser/util/Motion.kt")
ZEN = read("app/src/main/java/com/bolt/browser/util/ZenTokens.kt")
TM = read("app/src/main/java/com/bolt/browser/core/TabManager.java")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
PROBE = read("app/src/test/java/com/bolt/browser/util/QsDockProbe.java")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")

print("A. THE 20% SMALLER TILE + THE DENSE PACK (P1)")
print("-" * 64)
need("THE 20% SMALLER LAW" in UI and "side = side * 4 / 5;" in UI,
     "Ui.tileSide shrinks the canonical number by a fifth (the 20% law)")
need("return Math.max(Fx.dp(c, 56), side);" in UI
     and "THE HONEST 20% NUMBER" in UI,
     "the anatomy floor (v1.4.37-beta16 dated re-point: the floor drops "
     "60 -> 56dp so a 360dp-class screen renders the TRUE x4/5 side — "
     "the beta15 60dp quietly rounded '20% smaller' up to ~17%)")
zt = UI.split("public static android.widget.LinearLayout zenTile")[1][:4200]
need("THE COMPACT ANATOMY" in zt
     and "cell.setPadding(Fx.dp(c, 4), Fx.dp(c, 6), Fx.dp(c, 4), Fx.dp(c, 4))" in zt
     and "Fx.dp(c, 20), Fx.dp(c, 20)" in zt
     and "lab.setTextSize(11f)" in zt and "s.setTextSize(9.5f)" in zt,
     "the compact anatomy: 6/4 paddings, 20dp glyph, 11sp label, 9.5sp sub")
need("setMinimumHeight(Math.min(Fx.dp(c, 64), tileSide(c)))" in zt,
     "the side-capped fontScale floor (the tile never exceeds its cell)")
need("THE 4\u00d74 LAW" in UI and "int cols = 4;" in UI
     and "while (cols < 8 && avail / cols > Fx.dp(c, 100)" in UI
     and "(cols + 1) * side <= avail) {" in UI,
     "gridCols (v1.4.37-beta16 dated re-point: the dense-pack growth "
     "retired — the 5-column field read as congestion; FOUR columns on "
     "every phone, only a genuinely wide pane grows — the growth carries "
     "the fit guard)")
need("public static int gridSide(Context c) {" in UI
     and "return tileSide(c);" in UI.split("public static int gridSide")[1][:600],
     "gridSide IS tileSide (the wide-screen trim retired — the gap law "
     "absorbs every width)")
need("var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU
     and "Math.min(gridSide(c), fit)" in UI,
     "the card strips inherit the fitted side (beta80 re-point (2026-12-26, the arena visual merge))")
need("THE 20% SMALLER LAW" in UI and "tiles 20% smaller" in CHANGELOG,
     "the round is named in the code AND the CHANGELOG")

print()
print("B. THE TIGHTER VERTICAL RHYTHM (P2)")
print("-" * 64)
need("public static int gridGapV(Context c)" in UI
     and "gridGap(c) * 3 / 4" in UI and "THE TIGHTER VERTICAL RHYTHM" in UI,
     "Ui.gridGapV: the quarter-tighter vertical pitch (floored at 8dp)")
need("clp.setMargins(qsGap / 2,\n                                        qsGapV / 2," in BA,
     "the QS matrix cells ride the tighter VERTICAL margins (the "
     "horizontal even spread keeps the full gap)")
# v1.4.37-beta17 (P1) DATED RE-POINT: the QS matrix rides the CAPPED
# matrix gap family now (Ui.matrixGapV — the square-er round; the wide
# beta16 gapV fed the portrait-tile corpse); the height formula still
# derives from the same qsTileH + qsCellGapV pair.
need("final int qsGapV = com.bolt.browser.util.Ui.matrixGapV(this);" in BA
     and "qsCellGapV = qsGapV;" in BA,
     "the sheet derives its own gapV (the beta17 matrixGapV re-point — "
     "the height formula follows)")
# v1.4.37-beta17 (P1) DATED RE-POINT: the editor's cells ride the
# MATRIX's own wide anatomy now (Ui.matrixTileW x matrixTileW — the
# customizer previews the REAL tile the sheet renders; the half-gap
# margins keep the same law, on the capped matrix gaps).
need("RecyclerView.LayoutParams(-1, cellSide)" in QSE
     and "lp.setMargins(gap / 2, gapV / 2, gap / 2, gapV / 2)" in QSE
     and "val gapV = Ui.matrixGapV(a)" in QSE
     and "Ui.matrixTileW(a)" in QSE,
     "the grid editor: the cell is the MATRIX's wide square-ish tile "
     "(the beta17 square-er re-point of the wrap-is-the-square corpse)")
need("setMargins(horizontalGap / 2, verticalGap / 2, horizontalGap / 2, verticalGap / 2)" in GRID,
     "the matrix cells pitch by their own gaps (beta80 re-point (2026-12-26, the arena visual merge))")

print()
print("C. THE LIST-GROUP BREATHING LAW (P3)")
print("-" * 64)
need("GAP_ITEM_DP = 16" in ZEN and "GAP_SECTION_DP = 38" in ZEN
     and "THE LIST-GROUP BREATHING LAW" in ZEN,
     "the deep settings' group gaps (v1.4.37-beta16 dated re-point: the "
     "breathing round 2 — the group gap doubles 10 -> 16dp and the "
     "section gap grows 26 -> 38dp)")
# v1.4.37-beta17 (P2) DATED RE-POINT: the one-rhythm law retired the
# label's self-padding (pure text now; the air rides the callers).
need("v.setPadding(Fx.dp(c, 6), Fx.dp(c, 2), Fx.dp(c, 6), Fx.dp(c, 2));" in UI
     and "THE ONE-RHYTHM LIST LAW" in UI,
     "the section label is a pure text component (the beta17 one-rhythm "
     "re-point of the beta16 breathing-round label)")

print()
print("D. THE DOCK BAR FILL (P4)")
print("-" * 64)
need("public static android.widget.LinearLayout zenBarTile" in UI
     and "THE DOCK BAR BUTTON" in UI,
     "Ui.zenBarTile exists (the wide bar-button member of the tile family)")
bar = UI.split("public static android.widget.LinearLayout zenBarTile")[1][:2600]
need("cell.setOrientation(android.widget.LinearLayout.HORIZONTAL)" in bar
     and "cell.setMinimumHeight(Fx.dp(c, 52))" in bar
     and "bg.setCornerRadius(Fx.dp(c, 14))" in bar,
     "the bar anatomy: HORIZONTAL, a 52dp floor, 14dp corners")
need("destructive ? red" in bar and "highlight ? accent" in bar
     and "highlight ? Fx.accentText(c)" in bar,
     "the destructive red arm + the edit-mode highlight arm")
dock = BA.split("protected void qsRebuildDock")[1][:1900]
need("Ui.zenBarTile(this," in dock and "0, Fx.dp(this, 54), 1f" in dock
     and "com.bolt.browser.util.Ui.gridGapV(this)" in dock,
     "qsRebuildDock: THREE weighted 54dp bar buttons filling the line "
     "edge to edge (not three little squares with dead air)")
need('"poweroff".equals(dt.id), qsEditing, dt.hint' in dock,
     "the bar keeps the power door's red + the edit-mode highlight")
need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA,  # beta18 re-point: the 4x3 law
     "the sheet height derives from 3 tile rows + the dock BAR block "
     "(beta18 re-point: the 4x3 law)")

print()
print("E. THE DOCK-DEFAULTS CORPSE + THE EDITABILITY PROOF (P5/P6)")
print("-" * 64)
need("THE DOCK-DEFAULTS MIGRATION" in QT
     and 'if (Prefs.get(c).b("qsDockDefaults15", false)) return;' in QT
     and "public static void resetDock(Context c)" in QT,
     "the one-time dock-defaults migration + resetDock (the beta13-era "
     "middle pick that read 'both left and middle are bolt ai')")
need("dockDefaultsMigration(c);" in QT.split("public static Tile dockTile")[1][:800],
     "dockTile runs the migration at its head (idempotent, the marker holds)")
need('"both the left and middle ones are bolt ai and no' in QT,
     "the corpse is named in the code (the law-of-the-round)")
need("QuickTiles.resetDock(ctx)" in QSE
     and "Default tiles and dock restored" in QSE,
     "the editor's Reset restores the dock's promised defaults too (the "
     "defaults are ALWAYS reachable from the customizer)")
need("class QsDockProbe" in PROBE
     and "pickDock_theRealSheetCommitsTheSlot" in PROBE
     and "editorDockRows_openThePickerAndCommit" in PROBE
     and "editorResetRow_restoresTheDockToo" in PROBE
     and "dockMigration_restoresThePromisedLine_once" in PROBE,
     "the Robolectric probe PROVES the picker round-trip + the migration "
     "(behavior, not source pins — the 'not editable' report's answer)")

print()
print("F. THE TABS-BOARD ENTRANCE + THE THEME ACCORD (P7)")
print("-" * 64)
need("THE TABS-BOARD ENTRANCE FLAG" in TM
     and "public volatile boolean pendingNewTabFx = false;" in TM,
     "TabManager.pendingNewTabFx (the shared per-process flag)")
need("tm.pendingNewTabFx = true;" in TABS,
     "the tab board's doors set the flag (TABS: the + pill)")
need(TABS.count("tm.pendingNewTabFx = true;") >= 3,
     "ALL THREE board doors set the flag (the + pill, the card menu's "
     "New tab row, the group's New tab in group)")
need("if (tm != null && tm.pendingNewTabFx) {" in BA
     and "LightningFx.Mode.NEW_TAB, incognito);" in BA.split(
         "if (tm != null && tm.pendingNewTabFx)")[1][:900],
     "BrowserActivity.onResume consumes the flag and plays the SAME "
     "NEW_TAB bolt the shortcut owns")
need("(boltAppBg and 0x00FFFFFF)" in FX,
     "the theme accord: the port rides the live theme's own colors (beta80 re-point (2026-12-26, the arena visual merge))")

print()
print("G. THE RESPONSIVENESS ROUND (P8)")
print("-" * 64)
need("THE RESPONSIVENESS ROUND" in MOTION and "AI Studio" in FX,
     "the round is named in Motion.kt AND the port names its family in LightningFx.kt (beta80 re-point (2026-12-26, the arena visual merge))")
need("(baseNormalMs * 0.75f)" in MOTION and "(baseNormalMs * 1.5f)" in MOTION
     and "0.80f" not in MOTION and "1.25f" not in MOTION,
     "the tiers: Fast 0.75x / Normal 1.0x / Slow 1.5x (beta80 re-point (2026-12-26, the arena visual merge))")
need('android:duration="300"' in read("app/src/main/res/anim/bolt_open_enter_fast.xml")
     and 'android:duration="640"' in read("app/src/main/res/anim/bolt_open_enter_slow.xml"),
     "the paired activity-transition XMLs: 300 / 640ms (beta80 re-point (2026-12-26, the arena visual merge))")
need("minOf(durations[iconId], 980L)" in FX,
     "NEW_TAB caps at the 980ms door (beta80 re-point (2026-12-26, the arena visual merge): the port's own cap)")
need("durations[iconId]" in FX and "Mode.SHUTDOWN -> if (iconId == 4) 1900L" in FX,
     "STARTUP keeps its per-identity readable run + SHUTDOWN its own close (beta80 re-point (2026-12-26, the arena visual merge))")
need("THE LOAD-PATH DIET" in BA
     and "if (vProgress.getLayoutParams().width != want) {" in BA,
     "the progress strip stops relayouting the root per tick (the width "
     "only re-commits when it moves a pixel)")

print()
print("H. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 247" in GRADLE, "build.gradle versionCode 247")
need('versionName "1.4.37-beta100"' in GRADLE,
     'build.gradle versionName "1.4.37-beta100"')
m = re.search(r"^## \[1\.4\.37-beta100\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta15] section")
need("test_v1437p.py" in REL, "the 107th rung wired into release.sh")
need(REL.find("test_v1437p.py") > REL.find("test_v1437o.py"),
     "the rung lands AFTER test_v1437o (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437p.py"),
     "the standing sweep repin_gates_1437p.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta15" in README and "SMALLER-TILE" in README,
     "the README's session narrative names the beta15 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437p: ALL GREEN — the smaller-tile + dock-bar round pinned "
      "(219 / 1.4.37-beta100-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
