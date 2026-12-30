#!/usr/bin/env python3
"""test_v1437g.py — the v1.4.37 wip7 gate (THE ZEN CALM REFACTOR).

Pins the complete warm-neutral re-tune of the wip6 neon overhaul (the
spec's six sections, faithfully replicated in the app's zero-dependency
view system — versionCode 254 / versionName "1.4.37-beta107", the SECOND
beta6 refresh; the pre-release asset is REPLACED, /latest keeps serving
150/1.4.36):

  A  THE ZEN DESIGN TOKENS (util/ZenTokens.kt, the single source of
     truth): every exact warm-neutral token (canvas 131315 / F6F5F2, card
     1C1C1F / FFFFFF, elevated 252529 / ECEAE4, hairline 0x18FFFFFF /
     0x14000000, text F2F1EE / 1A1A1C, the ONE calm accent E8846B /
     D4644A, private violet A78BFA) + the spatial law (16dp screen / 16x14
     card / 8dp item / 20dp section / 16-24-999dp radii / 0dp elevation)
     + Volt.kt's DELEGATION (the neon cyan 38BDF8 + indigo pair + the icy
     07090E canvas GONE; the gradient renders SOLID)
  B  THE PALETTE SWEEP: Fx skin-5 arms warm (webBg/webBgDark/skinAccent/
     cardBg), colors.xml voltage_* warm, GlassAdapt (ALPHA 78%, the warm
     fills — the icy 0E0E1A / FAFAFF GONE), LockActivity paints the
     ZenTokens canvas + text (the theme-respect law), ReaderMode's warm
     editorial backgrounds + the accent links (was 1A73E8 / 8AB4F8), the
     calm hover (36dp edge-docked 65% pill that dims idle)
  C  THE DE-DUPLICATED CAPSULE (One Element = One Place): the top bar IS
     the capsule — 4 elements only (the SHIELD door, the DOMAIN pill, the
     single TAB COUNT pill, the single OVERFLOW); btn_site_settings /
     btn_reload / btn_more / btn_tabs / tv_tab_count / btn_menu RETIRED
     from the chrome; the persistent-incognito hat law; QuickActions'
     vocabulary: menu+more MERGED into "overflow", reload retired
  D  THE ZEN QUICK SHEET: BoltArcMenu.kt DELETED (the radial arc retired);
     showMainMenu = the calm grounded sheet — MenuCards.zenToggleGrid (the
     4-column 14dp elevated pills + 1px hairline + 0.95f press + the
     non-modal toast hints) over zenToggles (Ad Shield / Reader / Desktop
     / Night — the arc's own laws + the honest empty-domain guards), then
     the action list (Reload at the top via zenReload, New tab, New
     private tab, Bookmarks, Watch later, History, Downloads, Find, the
     ONE Share / QR choice row, Settings) + the long tail (reachability is
     law); MenuCards.explain = the NON-MODAL toast
  E  THE ZEN TAB DECK: the segmented control reads [ Tabs / Workspaces ]
     | [ Private ] (chip_workspaces = the door, hidden private/disabled),
     the new-group + new-incognito chips RETIRED (New group rides the
     More sheet; the Private segment is THE incognito door), the floating
     dock [ Trash | + New Tab | More ], applyVoltDeck paints the warm
     canvas + the SOLID calm-accent pill, the tab cards = the 16dp
     surface + 1px hairline with the 1.5dp accent outline on the active
     tab; THE TAB-TRASH FIX: TWO distinct buttons (Restore all + Empty
     trash w/ the choice-sheet confirmation — the old single
     "Restore all · Empty trash" only ever ran restoreAll)
  F  THE SUB-SCREEN SYSTEM: ui/ZenSubActivity.kt (the 0dp top bar + the
     1px bottom hairline + the 18sp medium title + the canvas + the
     zenRowCard / ZenGroup builders); the six spec-named screens +
     Workspaces migrated OFF the activity_generic_list injection pattern;
     the nested MenuCards.cardStrip retired from Sessions + Workspaces;
     BaseListActivity ALIGNED (the generic-list zen chrome: 52dp header +
     hairline + 16dp padding; the 2-col tile grid + item_card_row +
     TileTitles abbreviations RETIRED — full clear titles; the GROUPED
     INSET CARDS: touching rows overlap their strokes 1px = the internal
     hairline; 0dp elevation); TileTitles.shorter = the IDENTITY; the
     WORKSPACES CONSOLIDATION (Profiles + Sessions under the Workspaces
     door — the browser-menu Profiles row retired)
  G  THE POPUP ELIMINATION + THE VERSION PINS: no AlertDialog.Builder in
     the named files (SiteDark / Profiles / Engines / Sessions / History
     / FilterLists / Userscripts / MenuCards) — everything rides
     Ui.showSheet / Ui.choiceSheet; 219 / 1.4.37-beta107-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, ".."))
FAILS = []


def read(rel):
    p = os.path.join(SRC, rel)
    if not os.path.exists(p):
        return ""
    return open(p, encoding="utf8", errors="replace").read()


def need(cond, msg):
    if cond:
        print("  ok  -", msg)
    else:
        print("  FAIL-", msg)
        FAILS.append(msg)


def section(t):
    print()
    print(t)


ZEN = read("app/src/main/java/com/bolt/browser/util/ZenTokens.kt")
VOLT = read("app/src/main/java/com/bolt/browser/util/Volt.kt")
FX = read("app/src/main/java/com/bolt/browser/util/Fx.java")
COLORS = read("app/src/main/res/values/colors.xml")
GLASS = read("app/src/main/java/com/bolt/browser/util/GlassAdapt.kt")
LOCK = read("app/src/main/java/com/bolt/browser/ui/LockActivity.kt")
READER = read("app/src/main/java/com/bolt/browser/util/ReaderMode.kt")
HOVER = read("app/src/main/java/com/bolt/browser/util/Fullscreen.kt")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
XML = read("app/src/main/res/layout/activity_browser.xml")
QA = read("app/src/main/java/com/bolt/browser/util/QuickActions.java")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
ARC_PATH = os.path.join(SRC, "app/src/main/java/com/bolt/browser/ui/BoltArcMenu.kt")
TABS_XML = read("app/src/main/res/layout/activity_tabs.xml")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
# v1.4.37-beta8 (2026-12-10, P2): the halo drawable — where the private
# identity's muted violet rides now that the count pill retired
HALO = read("app/src/main/java/com/bolt/browser/util/BoltTabHighlightDrawable.kt")
TRASH = read("app/src/main/java/com/bolt/browser/ui/TabTrashActivity.kt")
ZENSUB = read("app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt")
WELCOME_SCREENS = {n: read("app/src/main/java/com/bolt/browser/ui/" + n)
                   for n in ("WatchLaterActivity.kt", "TabTrashActivity.kt",
                             "ProfilesActivity.kt", "EnginesActivity.kt",
                             "SessionsActivity.kt", "QuickActionsActivity.kt",
                             "WorkspacesActivity.kt")}
BASELIST = read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
GENERIC = read("app/src/main/res/layout/activity_generic_list.xml")
TILES = read("app/src/main/java/com/bolt/browser/util/TileTitles.java")
SETHOME = read("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
APPEAR = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
GRADLE = read("app/build.gradle")

# ---------------------------------------------------------------- A
section("A. THE ZEN DESIGN TOKENS (util/ZenTokens.kt)")
for token, name in [
        ("0xFF131315", "dark canvas #131315"),
        ("0xFF1C1C1F", "dark card #1C1C1F"),
        ("0xFF252529", "dark elevated #252529"),
        ("0x18FFFFFF", "dark hairline 9% white"),
        ("0xFFF2F1EE", "dark primary text #F2F1EE"),
        ("0xFF9B9A97", "dark secondary text #9B9A97"),
        ("0xFFE8846B", "THE calm accent (dark) #E8846B"),
        ("0xFFF6F5F2", "light canvas #F6F5F2"),
        ("0xFFFFFFFF", "light card #FFFFFF"),
        ("0xFFECEAE4", "light elevated #ECEAE4"),
        ("0x14000000", "light hairline 8% black"),
        ("0xFF1A1A1C", "light primary text #1A1A1C"),
        ("0xFF6B6A66", "light secondary text #6B6A66"),
        ("0xFFD4644A", "THE calm accent (light) #D4644A"),
        ("0xFFA78BFA", "the private/incognito violet #A78BFA"),
        ("0xCC1C1C1F", "the warm 80% glass (dark)"),
        ("0xCCF6F5F2", "the warm 80% glass (light)"),
]:
    need(token in ZEN, "token %s = %s" % (name, token))
# the spatial & shape law (v1.4.37-beta15 P3, dated re-point: the
# list-group breathing law grew the gaps 8 -> 10 and 20 -> 26dp — the
# deep settings' grouped cards breathe apart; v1.4.37-beta16 P3 dated
# re-point: the breathing round 2 — the group gap doubles 10 -> 16dp
# and the section gap grows 26 -> 38dp, the "still feels too tightly
# packed" verdict's answer)
for pin in ["PAD_SCREEN_DP = 16", "PAD_CARD_H_DP = 16", "PAD_CARD_V_DP = 14",
            "GAP_ITEM_DP = 16", "GAP_SECTION_DP = 38",
            "RADIUS_CARD_DP = 16", "RADIUS_SHEET_DP = 24", "RADIUS_PILL_DP = 999"]:
    need(pin in ZEN, "the spatial law: %s" % pin)
# the Volt delegation: the neon is GONE, the accent is ONE
need("0xFF38BDF8" not in VOLT and "0xFF818CF8" not in VOLT
     and "0xFF07090E" not in VOLT,
     "the neon cyan/indigo/icy-OLED tokens are GONE from Volt.kt")
need("const val CANVAS_DARK = ZenTokens.CANVAS_DARK" in VOLT
     and "const val VOLT_CYAN = ZenTokens.ACCENT_DARK" in VOLT
     and "const val INCOGNITO_VIOLET = ZenTokens.ACCENT_INCOGNITO" in VOLT,
     "Volt.kt DELEGATES to ZenTokens (the single source of truth)")
need("start == end" in VOLT or "accentEnd(c: Context): Int = ZenTokens.accent(c)" in VOLT,
     "the gradient pair renders SOLID (one accent, no gradients)")

# ---------------------------------------------------------------- B
section("B. THE PALETTE SWEEP")
need("case 5: return dark ? 0xFF131315 : 0xFFF6F5F2;" in FX,
     "Fx.webBg skin 5 = the warm canvas / paper")
need("case 5: return 0xFF131315;" in FX, "Fx.webBgDark skin 5 = the warm canvas")
need("case 5: return dark ? 0xFFE8846B : 0xFFD4644A;" in FX,
     "Fx.skinAccent skin 5 = the calm terracotta")
need("0xCC1C1C1F" in FX and "ZenTokens.hairline(c)" in FX,
     "Fx.cardBg skin 5 = the warm glass card + the hairline")
for c, v in [("voltage_bg", "#131315"), ("voltage_surface", "#1C1C1F"),
             ("voltage_surface2", "#252529"), ("voltage_accent", "#E8846B"),
             ("voltage_light_bg", "#F6F5F2"), ("voltage_light_accent", "#D4644A")]:
    need('<color name="%s">%s</color>' % (c, v) in COLORS,
         "colors.xml %s = %s" % (c, v))
need("0x38BDF8" not in COLORS, "no neon cyan in colors.xml")
# v1.4.37-beta13 DATED RE-POINT (2026-12-11, P6 — THE SKIN-ACCORDANCE
# LAW): the warm literal fills RETIRED — the glass reads the LIVE
# SKIN'S OWN family through ZenTokens.canvasOf (Aura violet, never the
# Zen warm pair against it); the 78% alpha band + the icy-blue-black
# ban survive verbatim
need("ALPHA = 0xC7" in GLASS and "ZenTokens.canvasOf" in GLASS
     and "ZenTokens.hairlineOf" in GLASS
     and "0x0E0E1A" not in GLASS and "0xFAFAFF" not in GLASS,
     "GlassAdapt: the 78% band; the fills follow the skin (beta13 re-point)")
need("ZenTokens.canvas(this)" in LOCK and "ZenTokens.textPrimary(this)" in LOCK,
     "LockActivity paints the ZenTokens canvas + text (the theme-respect law)")
need('dark -> { bg = "#131315"; fg = "#F2F1EE"' in READER.replace('"', '"')
     or 'bg = "#131315"' in READER, "ReaderMode's warm dark reading background")
need('"#F6F5F2"' in READER, "ReaderMode's warm paper reading background")
need('val link = if (dark) "#E8846B" else "#D4644A"' in READER,
     "ReaderMode links wear the calm accent (was #1A73E8/#8AB4F8)")
need("Fx.dp(activity, 36)" in HOVER and "0.45f" in HOVER and "65%" in HOVER,
     "the calm hover: the 36dp edge-docked pill that dims idle (was 44dp white)")
need("armIdleDim" in HOVER, "the hover's idle-dim timer")

# ---------------------------------------------------------------- C
section("C. THE DE-DUPLICATED CAPSULE (One Element = One Place)")
# v1.4.37-beta8 DATED RE-POINT (2026-12-10, P1): tv_tab_count LEFT the
# retirement list — the numbered TABS BUTTON rides the bottom bar right
# of Home now (the capsule's count pill retired with the inline strip:
# tv_capsule_count is GONE, no duplicate count anywhere)
# v1.4.37-beta9 DATED RE-POINT (2026-12-10, Gemini's T1): btn_reload LEFT
# the retirement list too — the TOP-BAR RELOAD/STOP RETURNS right of the
# capsule (Chrome/Firefox style; the updateBars RELOAD↔X + home-state
# laws; long-press = the true bypass-cache hardReload). The de-dup law it
# rides: the overflow's Reload ROW retired with the button's return —
# one door, one place, still.
for gone in ["btn_site_settings", "btn_more", "btn_tabs",
             "btn_menu", "tv_capsule_count"]:
    need(gone not in XML, "the chrome retired %s from activity_browser.xml" % gone)
for element in ["iv_lock", "tv_url", "tv_tab_count", "bolt_arc", "iv_bolt",
                 "btn_back", "btn_forward", "btn_home", "btn_reload"]:
    need(element in XML, "the chrome keeps @+id/%s" % element)
need('android:src="@drawable/ic_more"' in XML,
     "the capsule's 4th element is the OVERFLOW glyph (ic_more)")
need("showSiteSettings()" in BA and "ivLock.setOnClickListener" in BA,
     "element 1 — the SHIELD opens the site sheet")
need("quickPress(\"tabs\", v)" in BA,
     "element 3 — the numbered tabs button: tap = the switcher, long-press "
     "= the remappable tabs slot (beta8 re-point)")
need("quickPress(\"overflow\", v)" in BA,
     "element 4 — the overflow's long-press rides the merged slot")
need("zenReload()" in BA and "zenReloadLabel()" in BA,
     "zenReload/zenReloadLabel — the RELOAD<->X law's one door (the sheet's top)")
need("ivLock.setImageResource(R.drawable.ic_lock)" in BA
     and "THE PERSISTENT-INCOGNITO LAW" in BA,
     "the shield NEVER swaps to the incognito hat")
need("incognitoAccent(context)" in HALO
     or "incognitoAccent" in TABS,
     "the private identity rides the halo's + the switcher's muted violet "
     "(beta8 re-point: the count pill retired with the strip; the violet "
     "lives in BoltTabHighlightDrawable + TabsActivity's Private segment)")
need('case "overflow":' in QA and 'case "menu":' not in QA
     and 'case "reload":' not in QA,
     "QuickActions vocabulary: menu+more MERGED into overflow; reload retired")
need('case "tabs": case "overflow": return NEW_TAB;' in QA,
     "the merged overflow's default long-press = New tab")

# ---------------------------------------------------------------- D
section("D. THE ZEN QUICK SHEET (the arc's successor)")
need(not os.path.exists(ARC_PATH), "BoltArcMenu.kt is DELETED (the radial arc retired)")
need("VoltSprings.polar" not in VOLT,
     "the polar fan math retired with the arc")
need("zenToggleGrid" in MENU and "class Toggle" in MENU,
     "MenuCards.zenToggleGrid (the 4-column quick-toggle grid)")
# v1.4.37-beta7 DATED RE-POINT (2026-12-10, P6): the press physics upgraded
# to THE SPRING LAW (the spec §6) — 0.92f down in 80ms + the 160ms
# OvershootInterpolator release; the toast hint stays the zen law.
need("0.92f" in MENU and "OvershootInterpolator" in MENU
     and "Fx.toast(c, t.hint)" in MENU,
     "the toggle pills: the spring press + the NON-MODAL toast hint")
need("Fx.toast(c, title + \" — \" + text)" in MENU,
     "MenuCards.explain = the non-modal toast (the AlertDialog explainer retired)")
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, the one-menu dedup): the
# tier-1 quick-toggle grid RETIRED from the 3-dot sheet — the quick
# settings sheet's own tiles own the four toggles now (the registry's
# adshield/desktop/reader/night ids; zenToggleDesktop keeps the per-host
# law); zenToggleShield + the zenToggles data builder are deleted. The
# sheet keeps [the quick-action strip] + [the 16-tile page grid] + the
# tail; the reachability law is UNCHANGED (every action rides a tile or
# a row — the toggles ride the QS tiles).
need("zenToggles()" not in BA,
     "the tier-1 grid retired (the QS tiles own the four toggles)")
need('new Tile("adshield"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("desktop"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("reader"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("night"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the toggles: Ad Shield / Reader / Desktop / Night (the QS registry)")
need('"Open a website first"' in BA and "zenToggleDesktop" in BA,
     "the arc's honest empty-domain guards + the desktop law survive")
# v1.4.37-beta7 DATED RE-POINT (2026-12-10, the Electric Zen P4): the
# primary list rows became the COMPACT GRID's tiles — the sheet keeps
# [the strip] + [the 16-tile grid] + the Reload row + the tail; the
# reachability law is UNCHANGED (every action rides a tile or a row).
need("zenReloadLabel()" in BA and '"Private"' in BA,
     "the sheet: Reload keeps its door + the private window rides the Private tile")
need("CompactMenuGrid.build" in BA and "CompactMenuGrid.action" in BA,
     "THE COMPACT 4-COLUMN GRID (the 16 tiles replace the primary list)")
need("sharePageAsQr" in BA and "startQrScan" in BA and '"Share"' in BA,
     "the Share + QR tiles (the choice-sheet split survives, two tiles)")
need('"Screenshot"' in BA and '"Save AI response"' in BA
     and '"Voice search"' in BA,
     "every retired wip6 card reachable (Screenshot tile + the rows; reachability is law)")
need("MenuCards.zenToggleGrid(this, zenToggles())" not in BA,
     "showMainMenu no longer carries the tier-1 toggle grid (the QS owns it)")

# ---------------------------------------------------------------- E
section("E. THE ZEN TAB DECK + THE TAB-TRASH FIX")
need("chip_workspaces" in TABS_XML and "chip_normal" in TABS_XML
     and "chip_incognito" in TABS_XML,
     "the segmented control: [ Tabs / Workspaces ] | [ Private ]")
for gone in ["btn_new_group", "btn_new_incognito"]:
    need(gone not in TABS_XML, "the switcher retired %s (the de-dup law)" % gone)
for dock in ["btn_t_trash", "btn_new_tab", "btn_t_menu"]:
    need(dock in TABS_XML, "the floating dock keeps @+id/%s" % dock)
need("WorkspacesActivity.class" in TABS,
     "the Workspaces segment opens the workspaces screen (the door)")
need("getString(R.string.new_group)" in TABS,
     "New group rides the More sheet (the retired chip's role)")
need("0xF5131315" in TABS and "0xF5F6F5F2" in TABS,
     "applyVoltDeck paints the warm canvas (was the obsidian/paper neon pair)")
need("incognitoAccent(this)" in TABS,
     "the dock's + New Tab = the SOLID accent (violet on the private face)")
need("ZenTokens.card(TabsActivity.this)" in TABS,
     "the zen tab card: the 16dp surface + the 1px hairline")
need("density * 1.5f" in TABS, "the active tab's 1.5dp accent outline")
need("Ui.choiceSheet" in TABS, "the tabs options menu rides the zen choice sheet")
need('"Restore all"' in TRASH and '"Empty trash"' in TRASH
     and 'sweep = Ui.quiet(this, "Restore all' not in TRASH,
     "THE TAB-TRASH FIX: two distinct buttons (the ambiguous combo retired)")
need("TabTrash.clear(this)" in TRASH and "Ui.choiceSheet" in TRASH,
     "Empty Trash confirms through the choice sheet before wiping")

# ---------------------------------------------------------------- F
section("F. THE SUB-SCREEN SYSTEM (ZenSubActivity + the alignment)")
need("abstract class ZenSubActivity" in ZENSUB,
     "ui/ZenSubActivity.kt exists (the base)")
for pin in ["18f", "zenRowCard", "class ZenGroup",
            "PAD_CARD_H_DP", "PAD_CARD_V_DP", "GAP_ITEM_DP", "GAP_SECTION_DP"]:
    need(pin in ZENSUB, "the base carries %s" % pin)
need("ZenTokens.hairline(this)" in ZENSUB and "ZenTokens.canvas(this)" in ZENSUB,
     "the base: the canvas + the 1px bottom hairline")
need("setElevation" not in ZENSUB,
     "the base's top bar sets NO elevation (the 0dp law - no shadow calls)")
for name, src in WELCOME_SCREENS.items():
    need(": ZenSubActivity()" in src
         and "setContentView(R.layout.activity_generic_list)" not in src,
         "%s migrated onto ZenSubActivity" % name)
need("cardStrip" not in WELCOME_SCREENS["SessionsActivity.kt"]
     and "cardStrip" not in WELCOME_SCREENS["WorkspacesActivity.kt"],
     "the nested card strips retired from Sessions + Workspaces")
need('android:layout_height="52dp"' in GENERIC and "v_g_hairline" in GENERIC
     and 'android:paddingStart="16dp"' in GENERIC,
     "the generic list chrome aligned: 52dp header + hairline + 16dp padding")
need("TileTitles.shorter(" not in BASELIST,
     "BaseListActivity renders the FULL title (the abbreviations retired)")
need("inflate(R.layout.item_card_row" not in BASELIST
     and not os.path.exists(os.path.join(SRC,
         "app/src/main/res/layout/item_card_row.xml")),
     "the Opera-style tile layout DELETED")
need("first ? zr : 0" in BASELIST,
     "the GROUPED INSET CARDS: outer-corner rounding (first/last rows)")
need("outRect.top = -Math.max(1" in BASELIST,
     "touching rows inside a group (the 1px stroke overlap = the internal hairline)")
need("h.itemView.setElevation(0f)" in BASELIST, "the 0dp elevation law in the rows")
need("private static final Map<String, String> SHORT = new HashMap<>();" in TILES
     and '"Pull refresh"' not in TILES,
     "TileTitles' SHORT map is EMPTY (the identity law)")
need("measureTileTitle" not in SETHOME and '"Zen"' in APPEAR,
     "the hub's zen rows (measureTileTitle retired) + the skin renamed Zen")
need("ProfilesActivity.class" not in BA,
     "the browser-menu Profiles row retired (the ONE-ROUTE law)")
need('"In workspaces"' in WELCOME_SCREENS["WorkspacesActivity.kt"]
     and "ProfilesActivity::class" in WELCOME_SCREENS["WorkspacesActivity.kt"]
     and "SessionsActivity::class" in WELCOME_SCREENS["WorkspacesActivity.kt"],
     "Profiles + Sessions consolidated UNDER the Workspaces screen")

# ---------------------------------------------------------------- G
section("G. THE POPUP ELIMINATION + THE VERSION PINS")
for name in ("ui/SiteDarkActivity.kt", "ui/ProfilesActivity.kt",
             "ui/EnginesActivity.kt", "ui/SessionsActivity.kt",
             "ui/HistoryActivity.java", "ui/FilterListsActivity.java",
             "scripts/UserscriptsActivity.java", "util/MenuCards.kt"):
    src = read("app/src/main/java/com/bolt/browser/" + name)
    need("AlertDialog.Builder" not in src,
         "%s carries no stock AlertDialog.Builder" % name)
need("Ui.choiceSheet" in read("app/src/main/java/com/bolt/browser/ui/SiteDarkActivity.kt"),
     "SiteDark's reset-all rides the choice sheet")
need("Ui.showSheet" in read("app/src/main/java/com/bolt/browser/scripts/UserscriptsActivity.java"),
     "Userscripts' editors ride the zen sheets")
need("versionCode 254" in GRADLE, "versionCode 254")
need('versionName "1.4.37-beta107"' in GRADLE, 'versionName "1.4.37-beta107"')
need(re.search(r"## \[1\.4\.37-beta107\]", read("CHANGELOG.md")) is not None,
     "the CHANGELOG carries the beta6 section")

print()
if FAILS:
    print("test_v1437g: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("test_v1437g: ALL GREEN")
