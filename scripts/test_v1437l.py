#!/usr/bin/env python3
"""test_v1437l.py — the v1.4.37-beta11 gate (THE QUICK SETTINGS + DEEP
SETTINGS + ONE-MENU ROUND; versionCode 158 / versionName "1.4.37-beta11";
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
  E  VERSION PINS + THE DOCS: 158 / 1.4.37-beta11 in build.gradle, the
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
README = read("README.md")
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
need(QT.count("new Tile(") == 14,
     "the registry carries 14 tiles (9 default + the 5-tile pool)")
need('new Tile("theme"' in QT and 'new Tile("barpos"' in QT
     and 'new Tile("qr"' in QT,
     "the default nine's bookends (theme first, barpos last)")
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
need("pageCount = (tiles.size() + 7) / 8" in BA,
     "the 2x4 page math (8 tiles per page)")
need("Fx.dp(this, 32)" in BA.split("final int pageW")[1][:300]
     if "final int pageW" in BA else False,
     "the 32dp next-page peek makes horizontal scrolling obvious")
need("qsRenderDots" in BA and "setVisibility(count > 1 ? View.VISIBLE : View.GONE)" in BA,
     "page dots render ONLY when tiles overflow one page")
need("getResources().getDisplayMetrics().heightPixels * 0.5f" in BA
     and "quickSheet.getWindow().setLayout(-1, cap)" in BA,
     "THE HALF-SCREEN LAW: the window caps at 50% of the viewport")
need('"Quick Settings"' in BA and "LinearLayout.LayoutParams(0, -2, 1f)" in BA,
     "the top bar: the Quick Settings header + the page dots row")
# ---- the fixed dock
need('"All settings"' in BA
     and "Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in BA,
     "the fixed All-settings row -> DeepSettingsActivity (one hop)")
need('"Customize"' in BA
     and "QuickTilesActivity.class" in BA.split('"Customize"')[1][:600],
     "the fixed Customize button -> the tile customizer (the 3rd fixed button)")
need('"Close"' in BA and "closeQuickSettings();" in BA.split('"Close"')[1][:600],
     "the fixed Close button dismisses the sheet")
dock = BA.split("THE FIXED DOCK")[1][:2400] if "THE FIXED DOCK" in BA else ""
need("ZenTokens.divider(this)" in dock or "ZenTokens.divider(this)" in BA.split("the hairline between the pages and the fixed dock")[1][:400],
     "the 1px hairline separates the pages from the fixed dock")
# ---- the tile anatomy + states
cell = BA.split("private View qsTileCell")[1][:4200]
need("blendARGB" in cell and "0.13f" in cell,
     "the ON paint: the 13% accent tint over the card")
need("bg.setStroke(Math.max(1, Fx.dp(this, 1)), accent)" in cell,
     "the ON hairline is accent-tinted")
need("ZenTokens.elevated(this)" in cell and "ZenTokens.hairline(this)" in cell,
     "the OFF paint: elevated neutral + the muted hairline")
need("Fx.dp(this, 24), Fx.dp(this, 24)" in cell and "setTextSize(11.5f)" in cell
     and "setTextSize(10f)" in cell,
     "the tile anatomy: 24dp glyph / 11.5sp label / 10sp state sub-label")
need("qsState(t)" in cell and "BoltHintPopup.attach" in cell,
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
qtap = BA.split("protected void qsTap")[1][:3600]
need("closeQuickSettings();       // T6: the user must SEE the page" in qtap,
     "the T6 auto-close law rides the page-affecting flips")
need("closeQuickSettings();\n                toggleFullscreenMode();" in qtap
     or "closeQuickSettings();\n                zenToggleDesktop();" in qtap,
     "the in-window doors keep their own laws (fullscreen/desktop)")
# ---- the rename + the string
need("showSurfaceSheet" not in BA and "closeSurfaceSheet" not in BA
     and "surfaceSheet" not in BA,
     "the surfaceSheet identifiers are GONE (the rename is complete)")
need("SettingsHomeActivity" not in BA,
     "the hub's own door is gone from BrowserActivity")
need('<string name="lp_bars">Quick settings button</string>' in STRINGS,
     "the long-press label speaks 'Quick settings button'")
# ---- the customizer
need('zenTitle = "Customize Quick Settings"' in QTA,
     "the customizer screen (ZenSubActivity)")
need('"ACTIVE TILES"' in QTA and '"AVAILABLE TILES"' in QTA
     and '"Reset to default"' in QTA,
     "the customizer's three sections (Active / Available / Reset)")
need("ItemTouchHelper(dragCb).attachToRecyclerView(activeRv)" in QTA
     and "notifyItemMoved(from, to)" in QTA,
     "the drag reorders with per-swap commits (the group-sheet law)")
need("QuickTiles.save(this, active.map { it.id })" in QTA,
     "every mutation persists through QuickTiles.save")
need("R.drawable.ic_close" in QTA and "contentDescription = \"Remove\"" in QTA
     and "R.drawable.ic_plus" in QTA,
     "the x removes; the + adds (the customizer's own glyphs)")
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
need(not os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),
     "THE HUB RETIREMENT: SettingsHomeActivity is deleted (One Element = One Place)")
need("SettingsHomeActivity" not in MANIFEST,
     "the manifest entry is gone too")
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
need("dRef[0].dismiss();" in ccs and "onPick.pick(idx);" in ccs,
     "a tap picks + dismisses (the picker family's contract)")
go = TABS.split("protected void groupOptions")[1][:4200]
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
need("versionCode 158" in GRADLE, "build.gradle versionCode 158")
need('versionName "1.4.37-beta11"' in GRADLE, 'build.gradle versionName "1.4.37-beta11"')
m = re.search(r"^## \[1\.4\.37-beta11\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta11] section")
need("test_v1437l.py" in REL, "the 103rd rung wired into release.sh")
need(REL.find("test_v1437l.py") > REL.find("test_v1437k.py"),
     "the rung lands AFTER test_v1437k (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437l.py"),
     "the standing sweep repin_gates_1437l.py exists")
need(len(README.encode("utf8")) <= 60000,
     "the README 60 KB law holds (%d B)" % len(README.encode("utf8")))
need("beta11" in README and "QUICK SETTINGS" in README,
     "the README's session narrative names the beta11 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437l: ALL GREEN — the quick settings + deep settings + one-menu round pinned (158 / 1.4.37-beta11)")
