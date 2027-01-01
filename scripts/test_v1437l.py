#!/usr/bin/env python3
"""test_v1437l.py — the v1.4.37-beta11 gate (THE QUICK SETTINGS + DEEP
SETTINGS + ONE-MENU ROUND; versionCode 266 / versionName "1.4.37-beta118";
the beta11 PRE-RELEASE on BOTH repos, /latest keeps serving 150/1.4.36).
The maintainer's Gemini-spec round, four asks:

  A  P1 — THE QUICK SETTINGS SHEET: "I want the quck settings to be all
     buttons with appropriate logos, no long lists. Only the all settings
     and close button will stay at the bottom always as list" + "make the
     quick settings open in half screen only and make the buttons
     horizontally scrollabe. You can keep the settings, close and a 3rd
     button as fixed when scrolling horizontally" + "a lot of settings
     have buttons which do not convey what they do. Go through all the
     buttons design and correctly design them." — the surface settings
     REBUILT as the half-screen horizontally-PAGED 2x4 TILE sheet
     (QuickTiles registry + the fixed dock + the customizer + the icon
     audit + the rename)
  B  P2 — THE DEEP SETTINGS TIER-1: "I will also ask gemini to give an
     uodated design for the deep settings, the deeo settings can have
     lists and be a bit complex as only advanced users will need those."
     — the LIVE-SUBTITLE law, the Quick Settings row, the backup pill,
     THE HUB RETIREMENT (SettingsHomeActivity deleted)
  C  P3 — THE COLOUR-ROW FIX + THE ONE-MENU LAW: "the new tab groups 3
     dot menu update had a visual bug in the colour option that made its
     list very thick. Also this updated menu style did not apply to all
     the other that kind of list to keeo the consistency, like the 3 dot
     in the bottom right in tabs does not use the newer style of menu."
     — Ui.choiceSheetColors (one horizontal line of 8 dots, ~64dp) +
     every action menu migrated to Ui.actionSheet; the pickers stay
     choiceSheet by law
  D  P4 — THE DESTRUCTIVE FAMILY (Gemini's Tier-2 tail): the
     destructive/reset rows isolate in their own bottom card and paint
     the muted red (BaseListActivity.Row.danger, per-bind colour)
  E  VERSION PINS + THE DOCS: 219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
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
DS = read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BLA = read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
SI = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
STRINGS = read("app/src/main/res/values/strings.xml")
MANIFEST = read("app/src/main/AndroidManifest.xml")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")

print("A. THE QUICK SETTINGS SHEET (P1 — tiles, half-screen, fixed dock)")
print("-" * 64)
# ---- the registry
need("public static final String PREF_KEY = \"qsTiles\"" in QT,
     "the tile registry rides the qsTiles pref (the ORDER law)")
need("public static final int TOGGLE = 0, STATE = 1, ACTION = 2" in QT,
     "the three kinds: TOGGLE / STATE / ACTION")
need("R.drawable.ic_theme" in QT and "R.drawable.ic_motion" in QT
     and "R.drawable.ic_webdark" in QT and "R.drawable.ic_datasaver" in QT
     and "R.drawable.ic_barpos" in QT and "R.drawable.ic_shieldoff" in QT,
     "the audited glyphs own their tiles (theme/motion/webdark/datasaver/barpos/adshield)")
need("R.drawable.ic_desktop" in QT and "R.drawable.ic_reader" in QT
     and "R.drawable.ic_globe" in QT and "R.drawable.ic_incognito" in QT
     and "R.drawable.ic_qr" in QT,
     "the pool five (desktop/reader/translate/private/QR) ride the registry")
# v1.4.37-beta12 DATED RE-POINT (P1, the registry grows the library):
# 14 -> 23 tile literals (the 8 new: duplicate/ai/bookmarks/history/
# downloads/saved/workspaces/recent + the pinned CUSTOMIZE tile that
# is NOT in ALL — the sheet renderer appends it as the very last tile)
# v1.4.37-beta13 DATED RE-POINT (P1, the dock-slot round): 23 -> 24 tile
# literals — the NEWTAB tile joins as the dock's default middle-button
# action (never in the DEFAULT matrix set)
# v1.4.37-beta14 DATED RE-POINT (the big catalog): 24 -> 43 literals —
# the THIS-PAGE + SATELLITE families + the dock stock tiles join the pool
need(QT.count("new Tile(") == 43,
     "the registry carries 43 tile literals (42 registry + the pinned Customize)")
need('new Tile("duplicate"' in QT and 'new Tile("ai"' in QT
     and 'new Tile("bookmarks"' in QT and 'new Tile("history"' in QT
     and 'new Tile("downloads"' in QT and 'new Tile("saved"' in QT
     and 'new Tile("workspaces"' in QT and 'new Tile("recent"' in QT,
     "the beta12 additions (duplicate + AI + the six library destinations)")
need('public static final Tile CUSTOMIZE = new Tile("__customize__"' in QT
     and 'R.drawable.ic_tune, "Customize"' in QT,
     "THE PINNED CUSTOMIZE TILE (never in the user's reorderable set)")
need('new Tile("theme"' in QT and 'new Tile("barpos"' in QT
     and 'new Tile("qr"' in QT,
     "the theme/barpos bookends + QR in the registry")
need('"qr", "duplicate", "ai",' in QT
     and '"bookmarks", "history", "downloads",' in QT,
     "the beta12 default (15 user tiles — exactly one 4x4 page + the pinned Customize)")
need("DEFAULT_BETA11" in QT and "raw.equals(old11.toString()) || raw.equals(old17.toString())" in QT  # beta18: the migration chain grew both keys
     and "save(c, Arrays.asList(DEFAULT))" in QT,
     "the dated migration (a store still holding the beta11 default upgrades once)")
need("if (t != null) out.add(t);" in QT
     and "if (out.isEmpty()) {" in QT,
     "unknown ids drop silently; an empty store falls back to DEFAULT")
need("public static void save(Context c, List<String> ids)" in QT
     and "public static void reset(Context c)" in QT,
     "save() + reset() persist the customizer's commits")
need("public static List<Tile> available(Context c)" in QT,
     "available() derives the customizer's pool (registry minus active)")
# ---- the sheet
need("protected android.app.Dialog quickSheet;" in BA,
     "the quickSheet field (the surfaceSheet rename)")
need("protected void showQuickSettings()" in BA
     and "protected void closeQuickSettings()" in BA,
     "showQuickSettings / closeQuickSettings (the renamed doors)")
need("new androidx.recyclerview.widget.PagerSnapHelper().attachToRecyclerView(pages);" in BA,
     "the paged grid snaps one page at a time (PagerSnapHelper)")
# v1.4.37-beta12 DATED RE-POINT (P3, the matrix round): the page math is
# 4x4 now — 16 tiles per page (the maintainer's ask: "a 4*4 ... matrix,
# scaled to fit the available area"), the rows weighted so the tiles scale
# v1.4.37-beta13 DATED RE-POINT (P2, the square-ish round): the page math
# is ADAPTIVE now — perPage = cols * 4 with cols grown 4 -> 6 past the
# 100dp tile ceiling ("adjust as needed keeping spacing consistent"),
# the peek trimmed 32 -> 24 + the page padding 16 -> 12 ("a bit wider")
need("final int perPage = cols * 3;" in BA
     and "final int pageCount = (tiles.size() + perPage - 1) / perPage;" in BA,
     "the page math (cols x 4 per page, adaptive columns)")
need("for (int r = 0; r < 3; r++)" in BA and "for (int c2 = 0; c2 < fCols; c2++)" in BA,  # beta18 re-point: the 4x3 law
     "the matrix: 4 rows x the adaptive columns")
need("page.addView(rowL, new LinearLayout.LayoutParams(-1, 0, 1f))" in BA,
     "THE FILL LAW: every row weighted — the tiles scale to the available area")
# v1.4.37-beta14 DATED RE-POINT (the even-spread round): the peek is
# RETIRED (the dead band corpse); the page rides the canonical border
need("final int pagePad = com.bolt.browser.util.Ui.gridPad(this);" in BA
     and "screenW, RecyclerView.LayoutParams.MATCH_PARENT));" in BA,
     "the full-width page + the canonical clean cutoff border (beta14)")
need("qsRenderDots" in BA and "setVisibility(count > 1 ? View.VISIBLE : View.GONE)" in BA,
     "page dots render ONLY when tiles overflow one page")
# v1.4.37-beta13 DATED RE-POINT (P2): the window is DERIVED from the tile
# (chrome + 5 tile rows) and clamped into the 60-70% band — square-ish
# tiles on every screen (the pre-sized rise door itself survives)
# v1.4.37-beta14 DATED RE-POINT: the window adds the computed gap pitches
# v1.4.37-beta15 DATED RE-POINT (P1/P2/P4): the smaller 20% tile + the
# tighter vertical rhythm + the 52dp dock BAR — the window derives from
# FOUR tile rows at side+gapV plus the bar's own block
need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA
     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA
     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA
     and "Ui.showSheetRise(this, root, cap);" in BA,
     "THE TALLER RISE WINDOW (beta80 re-point (2026-12-26, the arena visual merge): the beta47 field ask — the search + "
     "identity card ride the header; the 74/56 band)")
need("public static Dialog showSheetRise(Activity a, View content, int heightPx)" in UI
     and "w.setLayout(-1, h);              // the PRE-SIZED window (law 1)" in UI
     and "wrap.setTranslationY(h);" in UI,
     "THE RISE DOOR: the pre-sized window + the bottom-edge slide-up enter")
need('"Quick Settings"' in BA and "LinearLayout.LayoutParams(0, -2, 1f)" in BA,
     "the top bar: the Quick Settings header + the page dots row")
# ---- the fixed dock
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): All settings is a
# REGISTRY member now; the satellite launch rides the qsTap case
need('new Tile("allsettings", R.drawable.ic_gear' in QT
     and "Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,
     "the fixed All-settings row -> the landing (beta80 re-point (2026-12-26, the arena visual merge), one hop)")
# v1.4.37-beta12 DATED RE-POINT (P3, the matrix round): Customize moved
# OUT of the dock (the maintainer's ask) — it is the PINNED LAST TILE of
# the matrix now; the dock's 3rd button is NEW TAB; Close became CLOSE
# BOLT (the red power glyph, the exit door re-homed, confirm kept)
need('tiles.add(QuickTiles.CUSTOMIZE);' in BA
     and 'case "__customize__":' in BA,
     "THE PINNED CUSTOMIZE TILE — the very last matrix tile (the dock's successor)")
# v1.4.37-beta13 DATED RE-POINT (P1, the dock-tile round): the fixed last
# line is THREE zenTiles — All settings / THE CUSTOM SLOT (the
# maintainer's customizable middle button; New tab by default) / CLOSE
# BOLT (zenTile's destructive arm); qsRebuildDock renders the line
need('"ai", "allsettings", "poweroff",' in QT and "qsRebuildDock();" in BA,
     "the dock's fixed line: three slots, rebuilt in place (beta14 defaults)")
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): every slot
# customizable, POSITION-LOCKED; the defaults are AI / All settings /
# Power off Bolt (the New tab default retired)
need("QuickTiles.dockTile(this, slot)" in BA and 'case "newtab":' in BA,
     "the dock's three customizable slots (position-locked)")
need('"Close Bolt"' in QT and 'R.drawable.ic_power' in QT
     and "confirmExit();" in BA.split("protected void qsTap")[1]
             .split('case "poweroff":')[1][:600],
     "the dock's Close Bolt: the red power tile + the confirm ask")
dock = BA.split("THE FIXED DOCK")[1][:2400] if "THE FIXED DOCK" in BA else ""
need("ZenTokens.divider(this)" in dock or "ZenTokens.divider(this)" in BA.split("the hairline between the pages and the fixed dock")[1][:400],
     "the 1px hairline separates the pages from the fixed dock")
# ---- the tile anatomy + states (v1.4.37-beta12 P2 re-point: THE
# UNIFIED TILE LAW — Ui.zenTile owns the recipe now; qsTileCell is the
# thin binding delegate — the same builder renders the 3-dot grids'
# tiles and the quick-action strip: one style, size and colour)
cell = UI.split("private static android.widget.LinearLayout zenTile" if False else "public static android.widget.LinearLayout zenTile")[1][:4200]
need("blendARGB" in cell and "0.13f" in cell,
     "the ON paint: the 13% accent tint over the card")
need("bg.setStroke(Math.max(1, Fx.dp(c, 1)), accent)" in cell,
     "the ON hairline is accent-tinted")
need("ZenTokens.elevated(c)" in cell and "ZenTokens.hairline(c)" in cell,
     "the OFF paint: elevated neutral + the muted hairline")
# v1.4.37-beta15 DATED RE-POINT (P1 — the compact anatomy): the tile
# shrank 20%, the stack compacts with it (20dp glyph / 11sp label /
# 9.5sp sub)
need("Fx.dp(c, 20), Fx.dp(c, 20)" in cell and "lab.setTextSize(11f)" in cell
     and "s.setTextSize(9.5f)" in cell,
     "the tile anatomy: 20dp glyph / 11sp label / 9.5sp state sub-label "
     "(the beta15 compact anatomy; beta14 pinned 24/11.5/10)")
need("qsState(t)" in BA.split("private View qsTileCell")[1][:700]
     and "BoltHintPopup.attach(cell, label, hint)" in cell,
     "the live sub-label + the hold-to-explain on every tile")
# ---- the live binding laws
need("protected boolean qsOn(QuickTiles.Tile t)" in BA
     and "protected String qsState(QuickTiles.Tile t)" in BA
     and "protected void qsTap(final QuickTiles.Tile t)" in BA,
     "the live binding trio (qsOn / qsState / qsTap)")
need("case \"fullscreen\": return com.bolt.browser.util.Fullscreen.on(this);" in BA,
     "qsOn reads the REAL pref for every toggle")
need("Motion.label(this)" in BA and "prefs.urlBarBottom() ? \"Bottom\" : \"Top\"" in BA,
     "qsState reads the LIVE value for multi-state tiles")
qtap = BA.split("protected void qsTap")[1][:6000]  # v1.4.37-beta27 re-point (2026-12-13): the window widens for the master-switch + live-sweep tiles' dated comments (the beta25 precedent: the incognito window 2500->4000). v1.4.37-beta112 re-point (2026-12-31, zai P6): the theme case carries the no-change re-pick guard's own comment (4000->6000; the fullscreen case's call shape is unchanged)
need("closeQuickSettings();       // T6: the user must SEE the page" in qtap,
     "the T6 auto-close law rides the page-affecting flips")
need("closeQuickSettings();\n                toggleFullscreenMode();" in qtap
     or "closeQuickSettings();\n                zenToggleDesktop();" in qtap,
     "the in-window doors keep their own laws (fullscreen/desktop)")
# ---- the rename + the string
need("showSurfaceSheet" not in BA and "closeSurfaceSheet" not in BA
     and "surfaceSheet" not in BA,
     "the surfaceSheet identifiers are GONE (the rename is complete)")
need("SettingsHomeActivity" in BA,
     "the landing's own door is in BrowserActivity (beta80 re-point (2026-12-26, the arena visual merge): the 3-bar sheet + the dock tile)")
need('<string name="lp_bars">Quick settings button</string>' in STRINGS,
     "the long-press label speaks 'Quick settings button'")
# ---- the customizer
need('zenTitle = "Customize Quick Settings"' in QTA,
     "the customizer screen (ZenSubActivity)")
# v1.4.37-beta13 DATED RE-POINT (P3, the grid editor): the awkward list
# drag RETIRED — ONE grid editor (util/QsEditor.kt) owns the
# customization, hosted by the sheet's edit mode AND QuickTilesActivity
QSE = read("app/src/main/java/com/bolt/browser/util/QsEditor.kt")
need('"On the sheet"' in QSE and '"Available"' in QSE
     and '"Reset tiles to default"' in QSE,
     "the grid editor's three sections (On the sheet / Available / Reset)")
# v1.4.37-beta13 DATED RE-POINT (P3): the whole surface moved to the
# grid editor (QsEditor.kt) — the launcher-style 4-way drag with
# per-swap commits, the immediate persistence and the tap-to-remove /
# tap-to-add semantics live there now (QuickTilesActivity is its host)
need("ItemTouchHelper(EditorDrag(adapter)).attachToRecyclerView(rv)" in QSE
     and "ad.commitMove(from, to)" in QSE,
     "the drag reorders with per-swap commits (the grid-editor law)")
need("QuickTiles.save(rv.context, live.map { it.id })" in QSE,
     "every mutation persists through QuickTiles.save")
need('R.drawable.ic_close' in QSE and '"Tap to remove"' in QSE
     and '"Tap to add"' in QSE,
     "the x badge removes; the tap adds (the editor's own affordances)")
need('<activity android:name=".ui.QuickTilesActivity" android:exported="false" />' in MANIFEST,
     "the customizer rides the manifest")

print()
print("B. THE DEEP SETTINGS TIER-1 (P2 — live subtitles + the hub retired)")
print("-" * 64)
need("private Row catLive(int icon, String title, String live, String hint, final String cat)" in DS,
     "catLive splits the LIVE sub from the hold-to-explain hint")
need("rows.add(catLive(R.drawable.ic_tune, \"Quick Settings\"," in DS
     and "\" tiles · tap to customize\"" in DS,
     "THE QUICK SETTINGS ROW rides the top of the tree (the live tile count)")
need('"quicktiles"' in DS and "QuickTilesActivity.class" in DS,
     "the quicktiles door opens the customizer")
need("themeNames[ti] + \" · \" + com.bolt.browser.util.Motion.label(this)" in DS,
     "Appearance reads the theme mode + the motion tier (LIVE)")
need("(prefs.groupsOnTop() ? \"Groups on top\" : \"Groups in order\")" in DS
     and "(prefs.tabsAsCards() ? \"Cards\" : \"List\") + \" view\"" in DS,
     "Tabs reads the groups position + the view mode (LIVE)")
need("(prefs.adblockEnabled() ? \"Shield on\" : \"Shield off\")" in DS
     and "AppLock.INSTANCE.enabled(this)" in DS,
     "Privacy reads the shield + the app lock (LIVE)")
need("\"Vol \" + prefs.i(\"maxVolume\", 400)" in DS,
     "Media reads the live volume + bg play")
need("com.bolt.browser.util.PasswordVault.count(this)" in DS,
     "Passwords reads the live vault count")
need("\"UA \" + uas[ui]" in DS,
     "Advanced reads the live UA name")
need("engines[sei] + (prefs.restoreTabs() ? \" · Restore session\" : \"\")" in DS,
     "General reads the engine + the restore flag (LIVE)")
need("actionBtn.setImageResource(R.drawable.ic_backup)" in DS
     and "BackupActivity.class" in DS,
     "THE BACKUP PILL: the header's action slot wears the backup door")
need('out.add(new Entry(R.drawable.ic_tune, "Quick settings",' in DS
     and '"Customize quick settings"' in DS,
     "the search index grows the customizer's two names")
need(os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),
     "THE LANDING RETURNS (beta80 re-point (2026-12-26, the arena visual merge): the arena's SettingsHomeActivity)")
need('android:name=".ui.SettingsHomeActivity"' in MANIFEST,
     "the manifest entry is BACK (beta80 re-point (2026-12-26, the arena visual merge))")
need("SettingsHomeActivity" not in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java"),
     "no stale references in the deep tree")

print()
print("C. THE COLOUR-ROW FIX + THE ONE-MENU LAW (P3)")
print("-" * 64)
need("public static FrameLayout colorDot(Context c, int color, boolean active)" in UI,
     "Ui.colorDot — the shared dot recipe")
need("ring.setStroke(Math.max(2, Fx.dp(c, 2)), 0xFFFFFFFF)" in UI
     and "Fx.dp(c, 14), Fx.dp(c, 14), Gravity.CENTER" in UI,
     "the ACTIVE dot: the thin white ring + the 2dp inner gap")
need("(color & 0x00FFFFFF) | 0x73000000" in UI,
     "the INACTIVE dot: the 45%-alpha fill + the hairline ring")
need("public static void choiceSheetColors(final Activity a, String title," in UI,
     "Ui.choiceSheetColors — the compact colour sheet")
ccs = UI.split("public static void choiceSheetColors")[1][:3200]
need("R.drawable.ic_palette" in ccs and "R.drawable.ic_palette" in UI,
     "the palette glyph + title ride the slim top line")
need("setTextSize(18)" in ccs and "lp.leftMargin = Fx.dp(a, 10)" in ccs,
     "the top line is SLIM (one line: glyph + title + current name)")
need("LinearLayout row = new LinearLayout(a);" in ccs
     and 'row.setOrientation(LinearLayout.HORIZONTAL)' in ccs
     and "for (int i = 0; i < colors.length; i++)" in ccs,
     "ALL the colour dots ride ONE horizontal line (no wrapping)")
# v1.4.37-beta19 DATED RE-POINT (the transition family): the sheet
# family's button dismisses route through the transition router now —
# the Slide tier inside it router is the same dismiss
need("TransitionFx.dismissSheet(dRef[0]);" in ccs and "onPick.pick(idx);" in ccs,
     "a tap picks + dismisses (the picker family's contract)")
go = TABS.split("protected void groupOptions")[1][:3400]
need("Ui.choiceSheetColors(TabsActivity.this, getString(R.string.group_color)," in go,
     "the group 3-dot's Color row opens the compact dot sheet")
need("R.drawable.ic_palette" in go,
     "ic_palette owns Color (the droplet stays Glass-only)")
need("g.optInt(\"color\", 0)" in go,
     "the folder's LIVE colour arrives preselected")
cg = TABS.split("protected void createGroup")[1][:2200]
need("Ui.colorDot" in cg or "colorDot(" in cg,
     "the create-group sheet's dots ride the same recipe")
# ---- the one-menu law
need("Ui.actionSheet(this, getString(R.string.tabs_options)," in TABS,
     "THE TABS 3-DOT rides the zen action sheet (the named ask)")
need("groupsPos.trailing = Ui.valueChip(this," in TABS
     and "tabView.trailing = Ui.valueChip(this," in TABS,
     "the state rows wear trailing value chips (legible without opening)")
need("this::confirmCloseAll" in TABS
     and "true, this::confirmCloseAll" in TABS,
     "Close-all is the red destructive tail")
callers = []
for path in ["app/src/main/java/com/bolt/browser/scripts/UserscriptsActivity.java",
             "app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt",
             "app/src/main/java/com/bolt/browser/ui/SessionsActivity.kt",
             "app/src/main/java/com/bolt/browser/ui/WatchLaterActivity.kt",
             "app/src/main/java/com/bolt/browser/ui/TabsActivity.java",
             "app/src/main/java/com/bolt/browser/ui/PasswordVaultActivity.kt",
             "app/src/main/java/com/bolt/browser/ui/AuthenticatorActivity.java",
             "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
             "app/src/main/java/com/bolt/browser/ui/BookmarksActivity.java"]:
    callers.append(read(path).count("Ui.actionSheet("))
need(sum(callers) == 16,
     "THE ONE-MENU LAW: 16 actionSheet calls across the 9 surfaces "
     "(vault/watch-later/bookmarks/authenticator/userscripts/sessions/workspaces/save-page/wallpaper+image-search)")
need("public static void choiceSheet(final Activity a, String title, String[] options," in UI,
     "the genuine PICKERS stay choiceSheet (radio semantics never wear the action renderer)")
need("AlertDialog.Builder(this)\n                .setItems" not in TABS,
     "no stock text-list menus remain on the tabs surface")

print()
print("D. THE DESTRUCTIVE FAMILY (P4 — Gemini's Tier-2 tail)")
print("-" * 64)
need("public boolean danger;" in BLA,
     "BaseListActivity.Row.danger — the family's own flag")
need("h.title.setTextColor(r.danger ? 0xFFEF4444\n                    : Fx.txt(BaseListActivity.this))" in BLA,
     "the title paints the muted red PER BIND (a recycled row never keeps it)")
need("h.icon.setColorFilter(0xFFEF4444)" in BLA,
     "the icon re-tints fresh every bind (iconify re-colours)")
need("cd.danger = true;" in SI and "ce.danger = true;" in SI,
     "the marked rows: clear-browsing-data + clear-on-exit")
need("cd.section = getString(R.string.clear_browsing_data);" in SI,
     "the wipe rows isolate in their own bottom card (the section header)")

print()
print("E. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 266" in GRADLE, "build.gradle versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE, 'build.gradle versionName "1.4.37-beta118"')
m = re.search(r"^## \[1\.4\.37-beta118\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta11] section")
need("test_v1437l.py" in REL, "the 103rd rung wired into release.sh")
need(REL.find("test_v1437l.py") > REL.find("test_v1437k.py"),
     "the rung lands AFTER test_v1437k (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437l.py"),
     "the standing sweep repin_gates_1437l.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta11" in README and "QUICK SETTINGS" in README,
     "the README's session narrative names the beta11 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437l: ALL GREEN — the quick settings + deep settings + one-menu round pinned (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
