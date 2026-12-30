#!/usr/bin/env python3
"""test_v1437h.py — the v1.4.37-beta7 gate (ELECTRIC ZEN — the motion +
thumb-zone round). Pins the Gemini field-audit round on top of the wip7
calm tree (versionCode 253 / versionName "1.4.37-beta106"; the beta7
PRE-RELEASE on BOTH repos, /latest keeps serving 150/1.4.36):

  A  THE TEXT-OVERLAP LAWS (the audit's fontScale round): zenToggleGrid
     labels are MATCH-WIDTH inside weighted pills + the 62dp pill
     minimumHeight + includeFontPadding=false; cardStrip's 92dp card
     minimum; the hub state chip capped 118dp + the 52dp row minimum;
     zenRowCard's weighted text column with the 10dp trailing margin
  B  THE BOTTOM TAB STRIP + THE SURFACE TRIGGER (the thumb-zone law):
     activity_browser's tab_strip (+ the 3dp kinetic rail) above the
     bottom bar; rebuildTabStrip (2+ tabs only; the favicon pills; the
     cheap-signature guard); the rail's spring glide
     (OvershootInterpolator 1.2f 260ms) + the scroll tracking; the
     strip rides BOTH chrome layouts (applyChromeLayout's flip carries
     it above the docked URL row); showBars/hideBars/insets/skin-paint
     carry it with the bottom chrome group; btn_surface (ic_bars) opens
     the surface settings door + QuickActions' NEW "bars" remap slot
     (BUTTONS additive; every stored lp_* pref untouched)
  C  THE TITLE-ONLY SURFACE + BOLT HINT POPUP (util/BoltHintPopup.kt):
     the anchored non-focusable hold-to-explain card (the haptic tick +
     the Overshoot 1.4f pop-in + the auto-dismiss-on-detach); the hub
     rows carry ONLY icon + title + a REAL state (On/Off/live) — every
     inline description retired from the surface; the full texts live
     in the popup + the deep screens; WallpaperAdjustActivity MIGRATED
     onto ZenSubActivity (the missed screen — the generic-list hack gone)
  D  THE COMPACT MENU GRID (util/CompactMenuGrid.kt): the 4-column
     uniform icon grid (14dp tiles + hairline, 24dp glyph, 11.5sp
     single-line ellipsized label, 74dp minimum, the staggered entrance
     18ms/tile); the 16 daily tiles replace the primary list (One
     Element = One Place); the Desktop row retired (the tier-1 toggle
     owns it); reachability law: every action rides a tile or a row
  E  THE ARC-PULSE HALO (util/BoltTabHighlightDrawable.kt): the
     SweepGradient orbit (2dp stroke, 3.2s loop, the #FFE4C4 /
     #E9D5FF spark) + the ~15% ambient wash; the strip pill's background
     + the deck card's FOREGROUND (transparent center); THE BATTERY
     LAW: start/stop only between attach/pause — a paused or hidden
     surface never animates
  F  THE LIGHTNING FX + THE SOUND LAW (util/LightningFx.kt): the three
     distinct procedural modes (STARTUP 520ms once-per-process /
     NEW_TAB 310ms on openNewTab / SHUTDOWN 340ms before the ordered
     exit); the lightningFx pref default ON + areAnimatorsEnabled;
     uiSounds default OFF — the synthesized 90ms WAV in cacheDir (ZERO
     APK bytes), SoundPool USAGE_ASSISTANCE_SONIFICATION, 0.10f volume,
     never requests focus, muted outside RINGER_MODE_NORMAL; the two
     Appearance rows
  G  THE MICRO-INTERACTIONS: the spring press (0.92f/80ms down + the
     160ms Overshoot release — MenuCards.press + pressFxBar); the tab
     odometer; Ui.morphSheet (PathInterpolator 0.2/0.9/0.2/1, 240ms +
     the 0.55 scrim) on the shared door + the menu sheet; the glass
     crossfade (TransitionDrawable 220ms + the paint-signature guard);
     the HoverButton magnetic edge snap; the warm wallpaper inks;
     confirmExit's stock AlertDialog retired (the choice sheet)
  H  VERSION PINS: 219 / 1.4.37-beta106-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 + the CHANGELOG section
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


def section(t):
    print()
    print(t)
    print("-" * 66)


def need(cond, what):
    if cond:
        print("  PASS", what)
    else:
        print("  FAIL", what)
        FAILS.append(what)


SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(SRC)

BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
XML = read("app/src/main/res/layout/activity_browser.xml")
QA = read("app/src/main/java/com/bolt/browser/util/QuickActions.java")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
ZEN = read("app/src/main/java/com/bolt/browser/util/ZenTokens.kt")
HALO = read("app/src/main/java/com/bolt/browser/util/BoltTabHighlightDrawable.kt")
HINT = read("app/src/main/java/com/bolt/browser/util/BoltHintPopup.kt")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
FULL = read("app/src/main/java/com/bolt/browser/util/Fullscreen.kt")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
# v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
# SettingsHomeActivity is DELETED. The hub's interactive legacy re-homed:
# the weighted switch rows live in the DEEP TREE screens (BaseListActivity
# + Appearance), the hold-to-explain popup rides EVERY quick-settings tile
# + the 3-dot sheet's tiles (CompactMenuGrid), and the customizer carries
# the anchored rows (test_v1437l A). SETHOME now reads the successors.
SETHOME = read("app/src/main/java/com/bolt/browser/ui/QuickTilesActivity.kt") \
        + read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java") \
        + read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
APPEAR = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
ZENSUB = read("app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt")
WALL = read("app/src/main/java/com/bolt/browser/ui/WallpaperAdjustActivity.kt")
WALLPAPERS = read("app/src/main/java/com/bolt/browser/util/DefaultWallpapers.kt")
STRINGS = read("app/src/main/res/values/strings.xml")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")

# ---------------------------------------------------------------- A
section("A. THE TEXT-OVERLAP LAWS (the fontScale round)")
need("pill.minimumHeight = Fx.dp(c, 62)" in MENU,
     "zenToggleGrid: the 62dp pill minimumHeight")
need("label.includeFontPadding = false" in MENU and "val llp = LinearLayout.LayoutParams(-1, -2)" in MENU,
     "zenToggleGrid: match-width labels + no font padding")
# v1.4.37-beta13 DATED RE-POINT (P6, the canonical tile side): the
# cards render through THE ONE TILE RECIPE (Ui.zenTile) — the 40dp
# icon-container + 92dp-minimum chrome retired.
# v1.4.37-beta16 DATED RE-POINT (P2, the no-cutoff strip law): the card
# side is the caller's FITTED side now (Ui.stripSide — the largest
# square that fits the host's content width, capped at the canonical
# side; the half-off last card is dead on every width)
need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU
     and "var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU
     and "strip.setPadding(edge, Fx.dp(c, 2), edge, Fx.dp(c, 2))" in MENU,
     "cardStrip: the one tile recipe at the fitted side, centered "
     "(beta80 re-point (2026-12-26, the arena visual merge): the arena centered-field law)")
# v1.4.37-beta8 DATED RE-POINT (2026-12-10, P4): the hub's CARD ROWS
# retired with the category grid — the two live rows are the ONE compact
# switch card (toggleRow: 40dp icon + weighted text + the anchored hint);
# the text-overlap law rides the grid tiles' 74dp minimum (section D)
# v1.4.37-beta11 re-point (P2): the compact switch rows live in the deep
# tree (BaseListActivity's weighted text column + the 40dp glyph wells);
# the popup rides the quick sheet's tiles (pinned by test_v1437l A).
# v1.4.37-beta13 DATED RE-POINT (P3, the grid editor): the customizer
# lives in util/QsEditor.kt (QuickTilesActivity hosts it) — the dock
# slot's own row carries the weighted text column + the anchored hint
QSE = read("app/src/main/java/com/bolt/browser/util/QsEditor.kt")
need("LinearLayout.LayoutParams(0, -2, 1f)" in QSE
     and "BoltHintPopup.attach" in QSE,
     "the compact rows keep the weighted text column + the anchored "
     "hold-to-explain (the hub's successors)")
need("clp.rightMargin = Fx.dp(this, 10)" in ZENSUB
     and "t.includeFontPadding = false" in ZENSUB,
     "zenRowCard: the weighted text column + the 10dp trailing margin")

# ---------------------------------------------------------------- B
section("B. THE BOTTOM BAR (beta8: the inline strip retired)")
# v1.4.37-beta8 DATED RE-POINT (2026-12-10, P1 — Gemini's de-clutter §1):
# the inline tab strip RETIRED (pills, kinetic rail, halo, insets + the
# slide wiring all left with it; the numbered TABS BUTTON rides the bar
# right of Home — the full retirement is pinned by test_v1437i section A).
# The laws that stay HERE: the surface trigger + the bars remap slot.
need("tab_strip" not in XML and "rebuildTabStrip" not in BA
     and "tabStripInsetPx" not in BA,
     "the inline tab strip is GONE (no ids, no rebuild, no inset math)")
need("btn_surface" in XML and "@drawable/ic_menu_3bars" in XML,
     "the surface trigger wears the clean 3-bar menu glyph (beta8: "
     "ic_menu_3bars — the chevrons stay Fullscreen's)")
need('quickPress("bars", v)' in BA,
     "btn_surface's long-press rides the remap machinery (the bars slot)")
need('"bars"' in QA and '"back", "forward", "home", "tabs", "overflow", "bars"' in QA,
     "QuickActions: the NEW bars slot (BUTTONS additive — prefs compatible)")
need("case \"bars\":   return APPEARANCE;" in QA and "lp_bars" in STRINGS,
     "the bars default + its label")

# ---------------------------------------------------------------- C
section("C. THE TITLE-ONLY SURFACE + BOLT HINT POPUP")
need("PopupWindow" in HINT and "BoltHintPopup" in HINT,
     "BoltHintPopup.kt exists (the anchored hold-to-explain)")
need("HapticFeedbackConstants.LONG_PRESS" in HINT
     and "OvershootInterpolator(1.4f)" in HINT,
     "the haptic tick + the spring pop-in")
need(", false).apply {" in HINT or "ViewGroup.LayoutParams.WRAP_CONTENT, false)" in HINT,
     "NON-FOCUSABLE (the sheet keeps its touch stream)")
need("onViewDetachedFromWindow" in HINT,
     "auto-dismiss when the anchor leaves the window")
# v1.4.37-beta13 DATED RE-POINT (P3, the grid editor): the customizer's
# rows live in util/QsEditor.kt now (QuickTilesActivity is its host) —
# the anchored hint rides the editor's own rows
need("BoltHintPopup.attach" in read("app/src/main/java/com/bolt/browser/util/QsEditor.kt"),
     "the settings rows carry the popup (the toast retired from the surface)")
need('hubCard(' not in SETHOME,
     "THE TITLE-ONLY LAW (beta11 re-point): the hub's card rows are gone "
     "with the hub — the surfaces carry tiles + hints, never state lines")
need("CompactMenuGrid.action(" in SETHOME,
     "the state chip renders ONLY in the deep rows (the tile grids own the surface)")
need("WallpaperAdjustActivity : ZenSubActivity()" in WALL
     and "setContentView(R.layout.activity_generic_list)" not in WALL,
     "WallpaperAdjustActivity MIGRATED onto ZenSubActivity")

# ---------------------------------------------------------------- D
section("D. THE COMPACT MENU GRID")
# v1.4.37-beta15 DATED RE-POINT (the 20% smaller round): the default
# column CAP is 6 now — the smaller tile grows the column count through
# the dense-pack law (Ui.gridCols; 5 columns on every real phone), so a
# 3-dot tile rides the very same field a quick settings page paints
need("CompactMenuGrid" in GRID and "columns: Int = 4" in GRID,
     "CompactMenuGrid.kt (beta80 re-point (2026-12-26, the arena visual merge): the arena 4-column matrix; the 6-cap "
     "dense-pack law is retired)")
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, P2 — THE UNIFIED TILE LAW):
# the grid's cell builder DELEGATES to Ui.zenTile now — the same tile the
# quick settings sheet and the quick-action strip render (one style, size
# and colour: 16dp corners, 20dp glyph, 11sp single-line label, the
# side-capped minimumHeight floor — beta15's compact anatomy —, the spring
# press + the hold-to-explain);
# only the staggered kinetic entrance stays this grid's own (pinned below)
need("Ui.zenTile(c, act.iconRes, act.label, null, false," in GRID,
     "the cell IS the unified tile (Ui.zenTile — the beta12 recipe)")
zt = UI.split("public static android.widget.LinearLayout zenTile")[1][:4200] if "public static android.widget.LinearLayout zenTile" in UI else ""
# v1.4.37-beta15 DATED RE-POINT (P1 — the compact anatomy): the tile
# shrank 20%, so the floor caps itself by the canonical side (never
# above the cell it must fit) — min(64dp, tileSide) replaces the flat 76
need("setMinimumHeight(Math.min(Fx.dp(c, 64), tileSide(c)))" in zt,
     "the side-capped tile minimumHeight (the beta15 compact floor; "
     "beta14's 76dp and beta12's re-point of the 74 before it)")
need("lab.setIncludeFontPadding(false)" in zt and "lab.setMaxLines(1)" in zt
     and "lab.setEllipsize(android.text.TextUtils.TruncateAt.END)" in zt,
     "the single-line ellipsized label (the fontScale law)")
need("index * 28L" in GRID and "coerceAtMost(280L)" in GRID
     and "Motion.ms(c, 320L)" in GRID,
     "the staggered kinetic entrance (28ms/tile cap 280ms + the 320ms "
     "glide — beta8's Motion re-point; Off renders at rest)")
need("BoltHintPopup.attach(cell, label, hint)" in zt and "MenuCards.press(cell)" in zt
     and "Fx.dp(c, 20), Fx.dp(c, 20)" in zt and "lab.setTextSize(11f)" in zt
     and "s.setTextSize(9.5f)" in zt,
     "every tile: the hold-to-explain + the shared press + the beta15 "
     "compact anatomy (20dp glyph / 11sp label / 9.5sp sub)")
# v1.4.37-beta10 DATED RE-POINT (2026-12-10, P2 — THE ONE SURFACE MENU):
# the pin's text shape rode the SURFACE sheet's tiles variable (renamed
# customize/cats/lib with the merged grids — test_v1437k section B pins
# those); the 3-dot menu's own grid (showMainMenu) builds pageTiles —
# the shape this label always meant.
need("CompactMenuGrid.build(this, pageTiles)" in BA,
     "showMainMenu renders the grid tier")
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, the one-menu dedup): the
# tier-1 Desktop toggle retired WITH ITS GRID — the QS registry's
# desktop tile + zenToggleDesktop own the per-host law, the site sheet's
# Always-desktop switch owns the per-site group
need("rows.add(desk)" not in BA and
     'new Tile("desktop"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the Desktop ROW retired (the QS tile + the site sheet own it — One Element = One Place)")
need("openNewTab(null)" in BA and "takeFullShot()" in BA and "sleepOthersNow()" in BA
     and "confirmExit()" in BA and "sharePageAsQr" in BA,
     "the 16 tiles' actions (reachability law)")

# ---------------------------------------------------------------- E
section("E. THE ARC-PULSE HALO")
need("BoltTabHighlightDrawable" in HALO and "SweepGradient" in HALO,
     "BoltTabHighlightDrawable.kt (the sweep orbit)")
# v1.4.37-beta10 DATED RE-POINT (2026-12-10, P3 — THE THEME-ACCORDANCE
# LAW, the maintainer's field ask: "Tabs highlight animation does not
# change to match the other themes of the browser"): the hardcoded spark
# pair (0xFFFFE4C4 gold / 0xFFE9D5FF violet-white) is GONE — the spark
# head DERIVES from the live theme accent now (ColorUtils.blendARGB at
# 0.62 toward white; ZenTokens.accent reads Fx.accent), so the halo
# follows the browser's theme on every skin; pinned fully by test_v1437k
# section C.
need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in HALO
     and "0xFFFFE4C4" not in HALO and "0xFFE9D5FF" not in HALO,
     "the spark heads DERIVE from the live accent (the theme-accordance law)")
need("3200L" in HALO and "ValueAnimator.INFINITE" in HALO,
     "the 3.2s seamless loop")
need("paintFill: Boolean" in HALO and "if (paintFill)" in HALO,
     "the two modes (filled background / transparent foreground)")
# v1.4.37-beta8 DATED RE-POINT (2026-12-10, P2): the strip's stripHalo
# left with the strip — the halo rides the deck now (the loose card, the
# group card, the member row: pinned by test_v1437i section B)
need("new com.bolt.browser.util.BoltTabHighlightDrawable(" in TABS
     and "deckHalo" in TABS,
     "the deck's active card wears the halo foreground")
# v1.4.37-beta8 (P2 — the multi-instance law): BA's strip-scoped
# lifecycleHalted left with the strip; the deck keeps its own gate and
# the map's detach listeners own every recycled/dismissed view
need("deckLifecycleHalted" in TABS
     and "if (deckLifecycleHalted) halo.stop(); else halo.start();" in TABS,
     "THE BATTERY LAW: the paused flag stops the deck's animators (the "
     "multi-instance map is pinned by test_v1437i section B)")
need("onViewRecycled" in TABS,
     "a recycled active card never keeps an animator running")

# ---------------------------------------------------------------- F
section("F. THE LIGHTNING FX + THE SOUND LAW")
need("enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN, TICK }" in FX,  # v1.4.37-beta85 re-point (2026-12-27): the TICK detent mode joins (the shield slider's uiSounds-gated soft tick — the per-mode Sfx cache fix rides with it)
     "the four modes (beta80 re-point (2026-12-26, the arena visual merge): the arena typed_search trigger)")
# v1.4.37-beta14 DATED RE-POINT (the read-the-mark round): the baselines
# grew to 1000/800/850ms (the slower-everything law + the long dwell)
need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX
     and "minOf(durations[iconId], 980L)" in FX,
     "the per-identity AI Studio durations + the 980L NEW_TAB cap "
     "(beta80 re-point (2026-12-26, the arena visual merge): the port's own baselines; the 1000/520/850 era retired)")
need("playedStartup" in FX and "areAnimatorsEnabled" in FX,
     "once per process + reduced-motion respect")
need('"lightningFx", true' in FX and '"uiSounds", false' in FX,
     "the pref defaults (animations ON, sounds OFF)")
need("SoundPool" in FX and "USAGE_ASSISTANCE_SONIFICATION" in FX,
     "SoundPool w/ sonification usage (never requests focus)")
need("0.10f" in FX and "RINGER_MODE_NORMAL" in FX,
     "the 10% volume + the ringer law")
need("cacheDir" in FX and "bolt-crackle.wav" in FX,
     "the synthesized WAV (zero APK bytes — the size law)")
need('LightningFx.Mode.STARTUP' in BA and 'LightningFx.Mode.NEW_TAB' in BA
     and 'LightningFx.Mode.SHUTDOWN' in BA,
     "all three wired (startup / new tab / the ordered exit)")
need('"Lightning animations"' in APPEAR and '"Lightning sound effects"' in APPEAR,
     "the two Appearance rows")
need("performExitClear" in BA and "Mode.SHUTDOWN" in BA,
     "the collapse rides BEFORE the ordered exit (the wipe law untouched)")

# ---------------------------------------------------------------- G
section("G. THE MICRO-INTERACTIONS")
need("Motion.ms(x.context, 110L)" in MENU and "Motion.ms(x.context, 160L)" in MENU
     and "OvershootInterpolator(1.35f)" in MENU,
     "the spring press (0.92f at Motion 110ms + the 160ms overshoot "
     "release — beta8's Motion re-point)")
need("OvershootInterpolator(1.35f)" in BA,
     "pressFxBar's release springs too")
need("THE TAB-COUNTER ODOMETER" in BA and "withEndAction" in BA,
     "the tab-counter odometer")
need("public static void morphSheet(Dialog d, View content)" in UI
     and "PathInterpolator" in UI and "setDimAmount(0.55f)" in UI,
     "Ui.morphSheet (PathInterpolator 240ms + the 0.55 scrim)")
need("com.bolt.browser.util.Ui.morphSheet(d, sc)" in BA,
     "the menu sheet rides the morph")
need("protected void crossfadeBar(" in BA and "startTransition((int) cfMs)" in BA
     and "lastGlassSig" in BA,
     "the glass crossfade (TransitionDrawable + the paint-signature guard; "
     "Motion-scaled — beta8's re-point)")
need("THE MAGNETIC EDGE SNAP" in FULL and "OvershootInterpolator(1.15f)" in FULL,
     "the HoverButton magnetic edge snap")
need("ZenTokens.ACCENT_DARK" in WALLPAPERS and "0xFF00E5C0" not in WALLPAPERS,
     "the warm wallpaper inks (the teal retired)")
need("Ui.choiceSheet(this, getString(R.string.exit_browser)" in BA,
     "confirmExit's stock AlertDialog retired (the choice sheet)")

# ---------------------------------------------------------------- H
section("H. VERSION PINS")
need("versionCode 253" in GRADLE, "versionCode 253")
need('versionName "1.4.37-beta106"' in GRADLE, 'versionName "1.4.37-beta106"')
need(re.search(r"## \[1\.4\.37-beta106\]", CHANGELOG) is not None,
     "the CHANGELOG carries the beta8 section")  # v1.4.37-beta8 re-point (2026-12-10): the tree moved to 155/beta8, so this history gate rides the CURRENT pin (the beta7 section stays checked by test_v1437i's own pins)

print()
if FAILS:
    print("test_v1437h: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("test_v1437h: ALL GREEN")
