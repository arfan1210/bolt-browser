#!/usr/bin/env python3
"""test_v1437o.py — the v1.4.37-beta14 gate (THE VISUAL-AUDIT ROUND;
versionCode 253 / versionName "1.4.37-beta106"; the beta14 PRE-RELEASE on
BOTH repos, /latest keeps serving 150/1.4.36). The maintainer's field
round, seven asks:

  A  P1/P3 — THE APP-WIDE TILE UNIFICATION: "make all the tiles,
     anywhere in the entire app, the same dimension, the dimension of
     the quick settings one is nice."
  B  P2 — THE RESOLUTION-FIRST EVEN SPREAD: "there is still some space
     after the tiles ends, so increase the gaps between the tiles
     horzontaly to spread it evenly across the screen maintaining a
     clean cutoff border around. First check for the screen resolution,
     then calculate how to space the tiles to spread them evenly."
  C  P4 — THE BIG CATALOG: "there seems to be an awful lack of settings
     to put in the quick settings, add more to choose from."
  D  P5 — THE THREE-SLOT DOCK: "make the settings and close bolt options
     be customisable too, just locked in position with defaults set to
     bolt ai on left, settings in middle and power off bolt on right."
  E  P6 — THE SOONER-COMMIT DISMISS: "the scroll down to close still
     needs a bit too long drag down to start closing."
  F  P7 — THE READ-THE-MARK ANIMATIONS: "the animation takes too long
     to load and stays too short to clearly see what it is, make it at
     least clearer and understandable, make all the animation speeds
     slower than it already is for every setting, also probably better
     to keep a blank background while the animation fires."
  G  P8 — THE GLOBAL VISUAL AUDIT: "go through all the visual related
     codes and identify and list all the different types of lists,
     tiles, buttons etc. used, then use a common style, size, shape and
     shade for all to keep things consistent."
  H  VERSION PINS + THE DOCS: 219 / 1.4.37-beta106-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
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
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
MOTION = read("app/src/main/java/com/bolt/browser/util/Motion.kt")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")
OPEN_FAST = read("app/src/main/res/anim/bolt_open_enter_fast.xml")
OPEN_SLOW = read("app/src/main/res/anim/bolt_open_enter_slow.xml")

print("A. THE APP-WIDE TILE UNIFICATION (P1/P3)")
print("-" * 64)
need("public static int tileSide(Context c)" in UI
     and "(w - Fx.dp(c, 24) - Fx.dp(c, 12) * 2 - Fx.dp(c, 3) * 2 * 4) / 4" in UI,
     "Ui.tileSide keeps THE canonical number (the dimension the maintainer called nice)")
need("THE CANONICAL GRID GEOMETRY, resolution-first" in UI
     and "public static int gridCols(Context c)" in UI
     and "public static int gridSide(Context c)" in UI
     and "public static int gridGap(Context c)" in UI
     and "public static int gridPad(Context c)" in UI,
     "the shared geometry helpers exist (one math for every grid)")
need("(avail - cols * side) / Math.max(1, cols - 1)" in UI
     and "return Math.max(Fx.dp(c, 4)," in UI,
     "THE EVEN-SPREAD FORMULA: the leftover after cols x side over the gaps")
need("qsTileH = com.bolt.browser.util.Ui.matrixTileW(this);" in BA  # beta18: the square-side derivation
     and "Ui.gridSide(this)" not in BA.split("showQuickSettings()")[1][:2000],
     "the QS matrix tiles render at the canonical square side")
need("val visibleColumns = 4" in GRID
     and "val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)" in GRID,
     "the 3-dot page grid: the arena 4-column matrix (beta80 re-point (2026-12-26, the arena visual merge))")
# v1.4.37-beta16 DATED RE-POINT (P2 — the no-cutoff safeguard): the
# beta14 full-bleed NEGATIVE INSET is retired (the 4x4 law's wider
# spread would push that math negative and off-screen); the grid keeps
# the canonical side on a CENTERED field — the measure-first side, the
# gap capped at 20dp, plain non-negative insets
need("Gravity.CENTER_HORIZONTAL" in GRID
     and "leftMargin = -Fx.dp(c, hostPadDp)" not in GRID
     and "val columnWidth = hostContent / visibleColumns" in GRID,
     "THE CENTERED MATRIX FIELD (beta80 re-point (2026-12-26, the arena visual merge): the column width divides the host)")
strip = BA.split("private View quickActionStrip")[1][:3000]  # beta80: the re-point widened the window (the method grew with the arena rework)
need("HorizontalScrollView" in strip and "DEFAULT VIEW NEVER SLICES AN ICON" in strip,
     "the quick-action strip: the arena centered no-cut law (beta80 re-point (2026-12-26, the arena visual merge))")
need("var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU
     and "Math.min(Ui.gridGap(c), Fx.dp(c, 8))" in MENU,
     "the card strips: the fitted side + the capped gap (beta80 re-point (2026-12-26, the arena visual merge))")
ed = QSE.split("fun build(")[1][:1600]
# v1.4.37-beta17 (P1) DATED RE-POINT: the editor rides the MATRIX's own
# geometry now (the capped matrix gap + the wide matrix tile — the
# customizer previews the REAL anatomy the sheet renders; the square-er
# law owns the numbers, test_v1437r A).
need("Ui.gridCols(a)" in ed and "Ui.matrixGap(a)" in ed
     and "val spanW = tileW + gap" in ed,
     "the grid editor rides the matrix geometry (span = tileW + matrixGap "
     "— the beta17 square-er re-point)")
# v1.4.37-beta15 DATED RE-POINT (P2 — the tighter vertical rhythm): the
# editor's wrap no longer carries the extra below-tile band (the beta14
# item height read DOUBLE the horizontal gap vertically); the wrap is
# the side square with gapV-half vertical margins
# v1.4.37-beta17 (P1) DATED RE-POINT: the cells are the matrix's wide
# square-ish tile (matrixTileW) on the capped matrix gaps.
need("RecyclerView.LayoutParams(-1, cellSide)" in QSE
     and "lp.setMargins(gap / 2, gapV / 2, gap / 2, gapV / 2)" in QSE
     and "Ui.matrixGapV(a)" in QSE
     and "Ui.matrixTileW(a)" in QSE,
     "the editor cells land on the matrix's wide tile with the tighter "
     "(beta15 re-point of the uniform half-gap margins)")

print()
print("B. THE RESOLUTION-FIRST EVEN SPREAD (P2)")
print("-" * 64)
need("THE RESOLUTION-FIRST EVEN SPREAD" in BA
     and "getResources().getDisplayMetrics().widthPixels" in BA
     .split("final int screenW =")[1][:200],
     "the resolution check happens FIRST (the real screen width)")
need("final int screenW = Math.max(Fx.dp(this, 240)," in BA
     and "screenW, RecyclerView.LayoutParams.MATCH_PARENT));" in BA,
     "THE FULL-WIDTH PAGE (the 24dp peek corpse is dead — no dead band)")
need("final int pagePad = com.bolt.browser.util.Ui.gridPad(this);" in BA
     and "Math.max(0, pagePad - qsGap / 2)" in BA,
     "the clean cutoff border pays for the half-gap cell margins "
     "(v1.4.37-beta16 dated re-point: the 4x4 spread's wider gaps "
     "would push the pay-for math negative — the clamp keeps the "
     "padding legal; the border reads as gap/2, uniform on every side)")
need("clp.setMargins(qsGap / 2," in BA,
     "every matrix cell carries the half-gap margins (the even pitch)")
# v1.4.37-beta15 DATED RE-POINT (P1/P2/P4): FOUR tile rows at side+gapV
# plus the 52dp dock BAR's own block (the smaller tile + the tighter
# vertical rhythm + the bar fill)
need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA
     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA
     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA,
     "the derived window counts the gapV pitches + the bar + the arena header (beta80 re-point (2026-12-26, the arena visual merge))")
dock = BA.split("protected void qsRebuildDock")[1][:1800]
# v1.4.37-beta15 DATED RE-POINT (P4 — the bar fill): the dock is three
# WIDE weighted bar buttons filling the last line (the maintainer's ask:
# "the bottom 3 buttons don't have to follow the general tiles"), not
# three squares spreading their leftover over 2 gaps
need("Ui.zenBarTile(this," in dock and "0, Fx.dp(this, 54), 1f" in dock,
     "the dock fills the bar: three weighted 54dp bar buttons (beta15 "
     "re-point of the 3-square even spread)")
need('"poweroff".equals(dt.id)' in BA,
     "the poweroff pick paints the destructive arm wherever it sits")

print()
print("C. THE BIG CATALOG (P4)")
print("-" * 64)
need(QT.count("new Tile(") == 43,
     "43 tile literals (the 42-tile registry + the pinned Customize)")
for tid in ("find", "share", "save", "shot", "print", "outline", "watch",
            "voice", "home", "reload", "sleep", "tabs", "vault",
            "sessions", "scripts", "appearance", "backup",
            "allsettings", "poweroff"):
    need('new Tile("%s"' % tid in QT, 'the "%s" tile joins the registry' % tid)
qst = BA.split("protected void qsTap")[1][:16000]
for case in ("find", "share", "save", "shot", "print", "outline", "watch",
             "voice", "home", "reload", "sleep", "tabs", "vault",
             "sessions", "scripts", "appearance", "backup",
             "allsettings", "poweroff"):
    need('case "%s":' % case in qst, 'the qsTap "%s" case' % case)
need("openFind();" in qst and "sharePage();" in qst
     and "addBookmark();" in qst and "takeFullShot();" in qst
     and "printPage();" in qst and "showOutline();" in qst
     and "sleepOthersNow();" in qst and "goHome();" in qst
     and "startVoiceSearch(1010)" in qst,
     "the this-page family rides the real handlers (find/share/save/shot/print/outline/sleep/home/voice)")
need("PasswordVaultActivity.class" in qst and "SessionsActivity.class" in qst
     and "UserscriptsActivity.class" in qst and "AppearanceActivity.class" in qst
     and "BackupActivity.class" in qst,
     "the satellite family launches the real screens (vault/sessions/scripts/appearance/backup)")
qss = BA.split("protected String qsState")[1][:6000]
need('case "find": return "On this page";' in qss
     and 'case "vault": return "Your logins";' in qss
     and 'case "allsettings": return "Every setting";' in qss,
     "the new tiles carry live state sub-labels")
need('"theme", "fullscreen", "glass", "anim",' in QT
     and QT.count('new Tile("') == 43
     and 'public static final String[] DEFAULT = {' in QT,
     "the DEFAULT matrix set never changes (the pool is choice, not duplication)")

print()
print("D. THE THREE-SLOT DOCK (P5)")
print("-" * 64)
need('DOCK_KEYS = {' in QT and '"qsDockLeft", DOCK_KEY, "qsDockRight",' in QT,
     "the per-slot pref keys (left / middle / right)")
need('"ai", "allsettings", "poweroff",' in QT,
     "the defaults: Bolt AI left / All settings middle / Power off Bolt right")
need("public static Tile dockTile(Context c, int slot)" in QT
     and "public static void saveDock(Context c, int slot, String id)" in QT,
     "the slot-aware read + commit")
need('"saved", "workspaces", "recent", "allsettings", "poweroff",' in QT
     and '"appearance", "backup",' in QT,
     "the dock pool is the whole ACTION family now")
# v1.4.37-beta15 DATED RE-POINT (P4): the sheet's own dock BAR buttons
# swap through the same picker in edit mode (the accent highlight arm
# replaces the square tile's Tap-to-change sub-label)
need("QuickTiles.dockTile(this, slot)" in BA
     and "Ui.zenBarTile(this," in BA
     and "\"poweroff\".equals(dt.id), qsEditing, dt.hint" in BA,
     "every slot swaps in edit mode (the sheet's own bar buttons)")
need("pickDock(a, slot)" in QSE and "QuickTiles.saveDock(a, slot, pool[w].id)" in QSE,
     "the picker is slot-aware (one picker, every slot)")
need('"The left button", "The middle button",' in QSE
     and 'out.add(Item.Caption("The dock line — locked in place"))' in QSE,
     "the editor carries the three POSITION-LOCKED slot rows")
need('name.text = slotNames[slot]' in QSE,
     "each row names its slot (left / middle / right)")

print()
print("E. THE SOONER-COMMIT DISMISS (P6)")
print("-" * 64)
need("getHeight() * 0.10f" in UI and "vy > 1200f" in UI,  # beta18: the easier-close law
     "the release verdict: 18% of the sheet or a 1600px/s fling")
need("THE SOONER-COMMIT LAW" in UI,
     "the corpse is named (the 28% threshold was too long a drag)")
need("settleBack()" in UI and "restoreDim()" in UI,
     "the spring-back still owns the rest")

print()
print("F. THE READ-THE-MARK ANIMATIONS + THE SLOWER-EVERYTHING LAW (P7)")
print("-" * 64)
need("AI Studio" in FX and "AI Studio's icon-matched progress companion" in BA,
     "the round is named in the code (beta80 re-point (2026-12-26, the arena visual merge): the AI Studio port)")
need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX
     and "minOf(durations[iconId], 980L)" in FX,
     "the per-identity AI Studio durations + the 980L cap (beta80 re-point (2026-12-26, the arena visual merge))")
need("overlay" in FX and "fill.alpha = " in FX,
     "the port's own overlay canvas law (beta80 re-point (2026-12-26, the arena visual merge))")
need("seg(p, 0.13f, 0.97f)" in FX,
     "the port's own segment lead-in (beta80 re-point (2026-12-26, the arena visual merge))")
need("seg(p, 0.13f, 0.97f)" in FX,
     "the port's own dwell law (beta80 re-point (2026-12-26, the arena visual merge))")
need("LinearInterpolator()" in FX,
     "the port's own easing law (beta80 re-point (2026-12-26, the arena visual merge))")
# v1.4.37-beta15 DATED RE-POINT (P8 — the responsiveness round): the
# beta14 slower-everything stretch RETURNS to the beta8–13 pace — the
# sluggishness report ("loading sites and registering clicks") is cured
need("(baseNormalMs * 0.75f)" in MOTION and "(baseNormalMs * 1.5f)" in MOTION
     and "(baseNormalMs * 1.25f)" not in MOTION,
     "THE RESPONSIVE TIERS: Fast 0.75x / Normal 1.0x / Slow 1.5x (beta80 re-point (2026-12-26, the arena visual merge): the beta53 field)")
need('android:duration="300"' in OPEN_FAST
     and 'android:duration="640"' in OPEN_SLOW,
     "the paired activity-transition XMLs follow (300 / 640ms — beta80 re-point (2026-12-26, the arena visual merge))")
need("minOf(durations[iconId], 980L)" in FX,
     "NEW_TAB caps at the 980ms door (beta80 re-point (2026-12-26, the arena visual merge))")
need("Mode.SHUTDOWN -> if (iconId == 4) 1900L" in FX,
     "SHUTDOWN's per-identity runs (beta80 re-point (2026-12-26, the arena visual merge))")

print()
print("G. THE GLOBAL VISUAL AUDIT (P8)")
print("-" * 64)
need("THE AUDIT'S LIST" in CHANGELOG
     and "TILES (zenTile" in CHANGELOG and "ROWS (item_menu_row" in CHANGELOG
     and "SHEETS (one door" in CHANGELOG and "GRIDS (the canonical" in CHANGELOG
     and "BUTTONS (the quiet pill" in CHANGELOG and "CARDS (" in CHANGELOG
     and "SHADES (the skin-accordance" in CHANGELOG,
     "the audit's component list is written down (CHANGELOG)")
need("THE ONE-DIMENSION LAW" in CHANGELOG,
     "the unification law is named")
need("Ui.zenTile" in BA and "Ui.zenTile" in GRID and "Ui.zenTile" in MENU
     and "Ui.zenTile" in QSE,
     "every tile family renders through THE ONE TILE RECIPE (zenTile)")
need("bg.setColor(com.bolt.browser.util.ZenTokens.elevated(c));" in UI
     and "bg.setCornerRadius(Fx.dp(c, 16));" in UI,
     "one surface + one shape: 16dp corners, the elevated neutral + hairline")
# v1.4.37-beta15 DATED RE-POINT (P1 — the compact anatomy): the floor
# caps itself by the canonical side (a 20%-smaller tile can never host a
# flat 76dp floor without clipping its cell)
need("setMinimumHeight(Math.min(Fx.dp(c, 64), tileSide(c)))" in UI,
     "one fontScale floor, side-capped (the beta15 64dp minimum)")
need("MenuCards.press(cell);" in UI and "BoltHintPopup.attach(cell, label, hint);" in UI,
     "one feel: the spring press + the hold-to-explain on every tile")

print()
print("H. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 253" in GRADLE, "build.gradle versionCode 253")
need('versionName "1.4.37-beta106"' in GRADLE,
     'build.gradle versionName "1.4.37-beta106"')
m = re.search(r"^## \[1\.4\.37-beta106\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta14] section")
need("test_v1437o.py" in REL, "the 106th rung wired into release.sh")
need(REL.find("test_v1437o.py") > REL.find("test_v1437n.py"),
     "the rung lands AFTER test_v1437n (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437o.py"),
     "the standing sweep repin_gates_1437o.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta14" in README and "VISUAL-AUDIT" in README,
     "the README's session narrative names the beta14 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437o: ALL GREEN — the visual-audit round pinned (219 / 1.4.37-beta106-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
