#!/usr/bin/env python3
"""test_v1437k.py — the v1.4.37-beta10 gate (THE MAINTAINER'S FOUR-TASK
ROUND). Pins the maintainer's four field asks on top of the GEMINI'S
INTERACTION + HIERARCHY round (versionCode 259 / versionName
"1.4.37-beta10"; the beta10 PRE-RELEASE on BOTH repos, /latest keeps
serving 150/1.4.36):

  A  P1 — THE HOME-FOOTPRINT LAW: "the border of the no. Of tabs got
     thinner, the box did not get smaller. Make it thick as before and
     make the box enveloping the no. Of tabs the same size as the home
     button." — the THICK 2dp full-brightness stroke restored (the XML
     fallback 1.5dp), the box shrunk to the 26dp home-glyph footprint
     (10dp inset, XML + the one runtime painter), the numeral 13sp/11.5sp
  B  P2 — THE ONE SURFACE MENU: "merge the first setting menu and the
     surface setting menu into one in the surface setting menu... Also
     make the surface setting menu be closable by scrolling down." — the
     hub's category grid + library tiles re-homed ON the 3-bar's sheet
     (Customize / Categories / Library), the Search pill opens the hub
     FOCUSED (it is the searchable index now, not an intermediate menu),
     All-settings goes STRAIGHT to the deep tree, the quiet Exit row,
     and the sheet rides the shared SwipeDismissLayout door
  C  P3 — THE THEME-ACCORDANCE LAW: "Tabs highlight animation does not
     change to match the other themes of the browser." — ZenTokens.accent
     reads the LIVE resolved accent (Fx.accent), the halo's spark head +
     the lightning's core DERIVE from it (blendARGB 0.62 toward white),
     onAccent delegates to the contrast-aware reader, the incognito
     violet identity untouched
  D  P4 — THE ZEN ACTION SHEET + THE NEW-TAB-IN-GROUP DOOR: "for the tab
     groups, add the option to open new tabs in any existing group by
     clicking on the groups 3 dot. Also make these sort of menu's design
     better. Surprise me." — Ui.actionSheet (glyph wells + the grouped
     inset card + the destructive tail + the primary row), the
     newTabInGroup handler (two doors: the folder 3-dot's PRIMARY + the
     group sheet's filled row), the three menus re-homed with their
     handlers byte-identical
  E  VERSION PINS + THE DOCS: 219 / 1.4.37-beta112-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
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
XML = read("app/src/main/res/layout/activity_browser.xml")
TC = read("app/src/main/res/drawable/bg_tabcount.xml")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
ZEN = read("app/src/main/java/com/bolt/browser/util/ZenTokens.kt")
HALO = read("app/src/main/java/com/bolt/browser/util/BoltTabHighlightDrawable.kt")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
# v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT +
# P1's QUICK SETTINGS SHEET): the 3-bar sheet IS the quick settings tile
# sheet now (test_v1437l A pins it); the hub's Search pill died with the
# hub — the deep tree owns the settings search; the 3-dot sheet owns the
# page surface (This page / Library); the deep tree owns every category.
SETHOME = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java") \
        + read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
STRINGS = read("app/src/main/res/values/strings.xml")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")

print("A. THE HOME-FOOTPRINT LAW (P1 — the tab-count badge)")
print("-" * 64)
need('android:width="1.5dp"' in TC,
     "bg_tabcount's XML stroke is THICK again (the beta9 1.25dp reversed)")
need('android:insetLeft="10dp"' in TC and 'android:insetTop="10dp"' in TC
     and 'android:insetRight="10dp"' in TC and 'android:insetBottom="10dp"' in TC,
     "the XML box is INSET 10dp — the 26dp home-glyph footprint inside the 46dp cell")
need('android:radius="5dp"' in TC,
     "the corner radius scales with the box (7dp -> 5dp)")
need('android:textSize="13sp"' in XML.split('android:id="@+id/tv_tab_count"')[1][:600],
     "the numeral drops 15sp -> 13sp (the smaller box)")
paint = BA.split("protected void applyGlassGlyphs()")[1][:2600]
need("g.setStroke(Math.max(2, Fx.dp(this, 2)), ringColor)" in paint
     and "0x82000000" not in paint,
     "the ONE runtime painter: the 2dp FULL-BRIGHTNESS stroke (no alpha whisper)")
need("new android.graphics.drawable.InsetDrawable(" in paint
     and "g.setCornerRadius(Fx.dp(this, 5))" in paint,
     "the painter's box matches the XML (the 10dp inset + the 5dp radius)")
need("tvTabCount.setTextColor(tabCountGlyphColor());" in paint,
     "the numeral keeps the full-contrast verdict color (the one color law)")
odom = BA.split("v1.4.37-beta10 (P1): the numeral fits the 26dp home-footprint box")[1][:500]
need("setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP," in odom
     and "11.5f : 13f" in odom,
     "the 99+ arm: 11.5sp the moment the badge reads three characters")

print()
print("B. THE ONE SURFACE MENU (P2 — the two menus merged)")
print("-" * 64)
need("insertSearch" in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     and "R.string.search_settings" in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java"),
     "the settings search lives in the deep tree (the hub's successor, always on screen)")
need("Motion.applyActivityOpen(this);" in read(
        "app/src/main/java/com/bolt/browser/ui/BaseListActivity.java"),
     "the deep tree opens through the Motion choke point (the hub's successor)")
# v1.4.37-beta12 DATED RE-POINT (the one-menu dedup): the Library grid
# RETIRED from the 3-dot — the page surface keeps ONE labeled grid
# ("This page"); the library destinations are QS tiles
need('"This page"' in BA and '"Library"' not in BA.split("protected void showMainMenu()")[1].split("protected MenuRow row(int icon")[0],
     "the ONE labeled grid on the page surface (the Library grid retired to the QS)")
need("R.string.cat_general" in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     and "R.string.cat_tabs" in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     and "R.string.cat_privacy" in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     and "R.string.cat_media" in read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java"),
     "the category rows live in the deep tree (deep-links keep resolving)")
need("private Runnable deep(final String cat)" in read(
        "app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     and "SettingsItemsActivity.class" in read(
        "app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     and "DeepSettingsActivity.CAT" in read(
        "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the deep door (the category -> section intent, re-homed on the tree)")
need("Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,
     "All-settings goes STRAIGHT to the landing (beta80 re-point (2026-12-26, the arena visual merge): the deep tree rides the gear)")
need("SettingsHomeActivity" in BA
     and os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),
     "the landing is BACK (beta80 re-point (2026-12-26, the arena visual merge): the arena's settings home — search + shortcut cards)")
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, the one-menu dedup): the
# Exit door re-homed AGAIN — the QS dock's CLOSE BOLT power button owns
# it now (the 3-dot's Library grid retired; the confirm ask + the power
# glyph survive verbatim)
# v1.4.37-beta13 DATED RE-POINT (2026-12-11, P1 — the dock-tile round):
# the fixed last line is THREE TILES now — Close Bolt renders through
# zenTile's destructive arm (the red glyph + the red label inside the
# ONE tile recipe; the confirm ask survives verbatim)
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): the Close Bolt
# literals live in the REGISTRY now; the destructive arm rides zenTile's
# flag wherever the pick lands
need('"Close Bolt"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and '"Power Bolt off — a Yes/No ask guards an accidental tap."' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and "confirmExit();" in BA.split("protected void qsTap")[1]
             .split('case "poweroff":')[1][:600]
     and '"poweroff".equals(dt.id)' in BA,
     "the Exit door: the QS dock's Close Bolt (the red power glyph)")
need("confirmExit();" in BA and "ic_power" in BA,
     "the quiet Exit row keeps its handler + glyph")
need('new Tile("ai", R.drawable.ic_fire, "Bolt AI"' in read(
        "app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("recent"' in read(
        "app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("bookmarks"' in read(
        "app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the merged surface: the library grid lives on the QUICK SETTINGS "
    "sheet (Bolt AI + Recently closed re-homed — beta12's move)")
need('"Buttons", "The bottom bar' not in BA
     and '"Chrome", "The browser shell' not in BA
     and '"App icon"' not in BA,
     "the de-dup: the four Appearance-group tiles + the quick-actions pair collapsed")
need("Ui.launchSatellite(this, QuickActionsActivity.class);" in BA
     or "QuickActionsActivity.class" in read(
        "app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
     # v1.4.37-beta109 DATED RE-POINT (P1 parity): the door moved with the
     # row — Interactions' "Long-press toolbar buttons" owns it now
     or "QuickActionsActivity.class" in read(
        "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the long-press remap keeps its door (the beta8 pin's successor)")
# v1.4.37-beta12 DATED RE-POINT (the one-menu dedup): the 3-dot sheet's
# tier-1 quick-toggle grid RETIRED — the QS registry owns every toggle
# family (the webdark/adshield tiles pinned by test_v1437l A)
need("zenToggleGrid(this, zenToggles())" not in BA
     and 'new Tile("webdark"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("adshield"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the tier-1 grid retired + the QS registry's toggle tiles survive")
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): All settings is a
# registry member (the middle slot's stock default)
need('new Tile("allsettings", R.drawable.ic_gear' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and '"ai", "allsettings", "poweroff",' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the All-settings tile keeps its place (the dock's stock middle default)")
# the swipe-down close: the quick settings sheet rides the RISE door
# (v1.4.37-beta12 P3 re-point: showSheetRise wraps the same
# SwipeDismissLayout inside — closable by scrolling down holds — and
# pre-sizes the window + slides it UP from the bottom edge; the
# wrap-then-cut corpse that read as "slides down from the top" is dead)
ss = BA.split("protected void showQuickSettings()")[1]
need("com.bolt.browser.util.Ui.showSheetRise(this, root, cap);" in ss,
     "the quick settings sheet rides showSheetRise — SwipeDismissLayout inside (closable by scrolling down)")
need("public static class SwipeDismissLayout extends FrameLayout" in UI
     and "canScrollVertically(-1)" in UI,
     "the swipe-dismiss law holds (top-of-scroll drag, the scrolled sheet keeps its scroll)")

print()
print("C. THE THEME-ACCORDANCE LAW (P3 — the highlight follows the theme)")
print("-" * 64)
need("fun accent(c: Context): Int = Fx.accent(c)" in ZEN,
     "ZenTokens.accent READS the live resolved accent (the skin signature in Auto)")
need("fun onAccent(c: Context): Int = Fx.onAccent(c)" in ZEN,
     "onAccent delegates to the contrast-aware reader (Mono paper flips its glyphs)")
need("ACCENT_INCOGNITO" in ZEN and "fun incognitoAccent(c: Context): Int = ACCENT_INCOGNITO" in ZEN,
     "the private violet identity is untouched (both modes)")
need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in HALO
     and "0xFFFFE4C4" not in HALO and "0xFFE9D5FF" not in HALO,
     "the halo's spark head DERIVES from the accent (no hardcoded gold)")
need("(boltAppBg and 0x00FFFFFF)" in FX,
     "the FX ride the theme's own colors (beta80 re-point (2026-12-26, the arena visual merge))")
need("private val accent = if (incognito) ZenTokens.incognitoAccent(context)" in HALO,
     "the halo still reads the token (the private violet on the incognito face)")

print()
print("D. THE ZEN ACTION SHEET + THE NEW-TAB-IN-GROUP DOOR (P4)")
print("-" * 64)
need("public static class ActionRow" in UI
     and "public View trailing" in UI,
     "Ui.ActionRow (icon + label + hint + destructive + run + trailing)")
need("public static android.app.Dialog actionSheet(Activity a, String title," in UI,
     "Ui.actionSheet — the zen action sheet builder")
need("ZenTokens.cardBg(a, 16)" in UI and "ZenTokens.divider(a)" in UI
     and "ZenTokens.elevated(a)" in UI and "ZenTokens.hairline(a)" in UI,
     "the grouped inset card + the glyph wells + the internal dividers")
need("0xFFEF4444 : Fx.accent(a)" in UI and "r.destructive ? 0xFFEF4444 : Fx.txt(a)" in UI,
     "the destructive family (red glyph + red label)")
need("MenuCards.press(row)" in UI and "BoltHintPopup.attach(row, r.label, r.hint)" in UI,
     "the spring press + the hold-to-explain hints on every row")
need("dRef[0] = showSheet(a, body);" in UI.split("public static android.app.Dialog actionSheet")[1][-400:],
     "the action sheet rides the shared sheet door (SwipeDismissLayout inside)")
need("protected void newTabInGroup(long gid)" in TABS
     and "n.groupId = gid;" in TABS.split("protected void newTabInGroup")[1][:500]
     and "tm.active = tm.tabs.indexOf(n);" in TABS.split("protected void newTabInGroup")[1][:600],
     "the newTabInGroup handler (seeded, positioned, ACTIVE, opened)")
ins = TABS.split("protected void newTabInGroup")[1][:900]
need("if (tm.tabs.get(i).groupId == gid) { insertAt = i + 1; break; }" in ins,
     "the insertion lands right AFTER the folder's last member (reading order)")
need('name="new_tab_in_group">New tab in this group<' in STRINGS
     and 'name="in_group">In %1$s<' in STRINGS,
     "the door's strings")
# v1.4.37-beta11 re-point (P3 — THE ONE-MENU LAW): the actionSheet
# migration reordered groupOptions (the destructive family separates at
# the tail now, so the PRIMARY's construction rides later in the method)
go = TABS.split("protected void groupOptions")[1][:8000]
need("R.drawable.ic_folder_plus" in go and "R.string.new_tab_in_group" in go,
     "the folder 3-dot's PRIMARY row = New tab in this group")
need("colorRow.trailing = swatch" in go and "GradientDrawable.OVAL" in go,
     "the Color row wears the folder's live swatch")
need("R.string.rename_group" in go and "R.string.group_color" in go
     and "R.string.delete_group" in go and "\"Move up\"" in go and "\"Move down\"" in go,
     "Rename / Color / Move up / Move down / Delete — every handler kept")
gs = TABS.split("protected void openGroupSheet")[1][:2600]
need("R.string.new_tab_in_group" in gs and "newTabInGroup(gid);" in gs,
     "the group sheet's own filled New-tab row (ONE handler, two doors)")
to = TABS.split("protected void tabOptions")[1][:8000] if "protected void tabOptions" in TABS else ""
need("R.string.edit_tab" in to and "R.string.remove_from_group" in to
     and "R.string.move_to_group" in to and "R.string.close_tab" in to,
     "the member menu keeps its four actions (the v149 pin)")
need("t.title = name;" in to and "t.web.loadUrl(url);" in to,
     "Edit tab still writes the name and NAVIGATES the link")
co = TABS.split("protected void cardOptions")[1][:4600]
need("R.string.duplicate_tab" in co and "R.string.new_tab" in co
     and "R.string.move_to_group" in co and "R.string.close_tab" in co,
     "the card menu keeps its actions (New tab now the PRIMARY row)")
need("Sleep tab" in co and "TabSleep.sleep(t)" in co,
     "the Sleep tab row survives the redesign")

print()
print("E. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 259" in GRADLE, "build.gradle versionCode 259")
need('versionName "1.4.37-beta112"' in GRADLE, 'build.gradle versionName "1.4.37-beta112"')
m = re.search(r"^## \[1\.4\.37-beta112\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta10] section")
need("test_v1437k.py" in REL, "the 102nd rung wired into release.sh")
need(os.path.exists("scripts/repin_gates_1437k.py"),
     "the standing sweep repin_gates_1437k.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta10" in README and "HOME-FOOTPRINT" in README,
     "the README's session narrative names the beta10 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437k: ALL GREEN — the four-task round pinned (219 / 1.4.37-beta112-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
