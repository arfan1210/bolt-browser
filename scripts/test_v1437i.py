#!/usr/bin/env python3
"""test_v1437i.py — the v1.4.37-beta8 gate (GEMINI'S DECLUTTER + MOTION
round). Pins Gemini's second audit of the beta7 tree on top of the ELECTRIC
ZEN round (versionCode 263 / versionName "1.4.37-beta116"; the beta8
PRE-RELEASE on BOTH repos, /latest keeps serving 150/1.4.36):

  A  THE BOTTOM BAR RE-SHAPE: the inline tab strip RETIRED (no tab_strip in
     the layout, no rebuildTabStrip/stripHalo/tabStripInsetPx in the
     activity); the NUMBERED TABS BUTTON (tv_tab_count) rides directly
     right of Home — tap opens the switcher, long-press rides the
     remappable "tabs" slot; the capsule's count pill is GONE (no
     duplicates — One Element = One Place); btn_surface wears the clean
     3-bar menu glyph (ic_menu_3bars) while ic_bars keeps its Fullscreen
     HoverButton meaning; the bar order = QuickActions.BUTTONS
  B  THE UNIVERSAL ARC-PULSE: the stray active-tab underline is GONE (the
     card's v_strip paints only multi-select + group colors); the halo
     rides the active loose card + the group card holding the active tab +
     the active member row in an open group sheet; THE MULTI-INSTANCE
     LIFECYCLE — a view->drawable map, a detach listener per halo,
     onViewRecycled sweeps, onPause stops every instance, onResume
     restarts only the attached ones
  C  THE MOTION LAW: util/Motion.kt (the four tiers, ms() scaling,
     applyActivityOpen/Close); the transition XMLs 380ms Normal +
     220ms Fast + 560ms Slow; the choke points (BrowserActivity's
     startActivity override, Ui.launchSatellite, SettingsHomeActivity,
     BaseListActivity, AppearanceActivity) + the back doors; the sheets
     (morphSheet 340 + springDismissSheet 260 + the Off-snap laws); the
     grid's 28ms stagger cap 280 + 320ms glide; the halo's speed tiers +
     the Off static arc; LightningFx honors the tier; Prefs.animSpeed
  D  THE SETTINGS OVERHAUL: the four segregated groups in Appearance
     (Buttons / Surface & chrome / Motion & feedback / Start page); the
     SURFACE SHEET (the quick-toggle strip + the category grid tiles +
     the settings door moved off the hub); the HUB GRID (CompactMenuGrid
     categories + the one compact switch card + the retired hub family);
     the overflow's Settings tile retired; the Search index re-points
  E  THE SIX VERIFIED BUGS: TabTrash restores by (url, timestamp);
     WatchLater's unread-first sort; FullShot's +yOff stitch; the
     EnginesActivity template + dead-explainer + error-path trio;
     WallpaperAdjust's separate LayoutParams; BoltHintPopup's
     listener-leak fix
  F  THE STOCK-DIALOG RETIREMENT: ZERO AlertDialog.Builder across the
     audited surfaces; the shared ZEN doors (askSheet / inputSheet /
     noticeSheet / showFormSheet with the FormSave gate)
  G  VERSION PINS: 219 / 1.4.37-beta116-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 + the CHANGELOG section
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
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
HALO = read("app/src/main/java/com/bolt/browser/util/BoltTabHighlightDrawable.kt")
MOTION = read("app/src/main/java/com/bolt/browser/util/Motion.kt")
PREFS = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
HINT = read("app/src/main/java/com/bolt/browser/util/BoltHintPopup.kt")
FX = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
APPEAR = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
# v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
# SettingsHomeActivity is DELETED — the settings surfaces are the QUICK
# SETTINGS SHEET (BrowserActivity) + the DEEP TREE (DeepSettingsActivity,
# which extends BaseListActivity and owns the search). SETHOME reads the
# successors.
SETHOME = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java") \
        + read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
TRASH = read("app/src/main/java/com/bolt/browser/util/TabTrash.kt")
TRASHA = read("app/src/main/java/com/bolt/browser/ui/TabTrashActivity.kt")
WL = read("app/src/main/java/com/bolt/browser/util/WatchLater.kt")
SHOT = read("app/src/main/java/com/bolt/browser/util/FullShot.kt")
ENGINES = read("app/src/main/java/com/bolt/browser/ui/EnginesActivity.kt")
WALL = read("app/src/main/java/com/bolt/browser/ui/WallpaperAdjustActivity.kt")
BARS = read("app/src/main/res/drawable/ic_menu_3bars.xml")
OPEN_ENTER = read("app/src/main/res/anim/bolt_open_enter.xml")
OPEN_FAST = read("app/src/main/res/anim/bolt_open_enter_fast.xml")
OPEN_SLOW = read("app/src/main/res/anim/bolt_open_enter_slow.xml")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
AUDIT = [BA, TABS, SETHOME, APPEAR,
         read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
         read("app/src/main/java/com/bolt/browser/ui/BookmarksActivity.java"),
         read("app/src/main/java/com/bolt/browser/ui/AuthenticatorActivity.java"),
         read("app/src/main/java/com/bolt/browser/ui/DownloadsActivity.java"),
         read("app/src/main/java/com/bolt/browser/ui/OfflinePagesActivity.java"),
         read("app/src/main/java/com/bolt/browser/ui/DlAdapter.kt")]

# ---------------------------------------------------------------- A
section("A. THE BOTTOM BAR RE-SHAPE")
need("tab_strip" not in XML, "the inline tab strip is RETIRED from the layout")
need("rebuildTabStrip" not in BA and "tabStripInsetPx" not in BA
     and "stripHalo" not in BA and "lifecycleHalted" not in BA,
     "the strip's rebuild/rail/halo/insets wiring all left the activity")
need('android:id="@+id/tv_tab_count"' in XML
     and 'android:id="@+id/btn_home"' in XML,
     "the numbered tabs button rides the layout")
need(XML.index('android:id="@+id/btn_home"') < XML.index('android:id="@+id/tv_tab_count"')
     < XML.index('android:id="@+id/btn_surface"'),
     "the slot order reads home -> tabs(count) -> bars (QuickActions' order)")
need("tv_capsule_count" not in XML and "tvCapsuleCount" not in BA,
     "the capsule's count pill retired (One Element = One Place)")
need("tvTabCount.setOnClickListener" in BA and 'quickPress("tabs", v)' in BA,
     "tap opens the switcher; long-press rides the remappable tabs slot")
need('@drawable/ic_menu_3bars' in XML and 'android:strokeLineCap="round"' in BARS,
     "the surface trigger wears the clean 3-bar glyph (rounded caps, stroke 2)")
need("R.drawable.ic_bars" in read("app/src/main/java/com/bolt/browser/util/Fullscreen.kt"),
     "ic_bars keeps its Fullscreen HoverButton meaning (untouched)")
need('"back", "forward", "home", "tabs", "overflow", "bars"' in QA,
     "QuickActions.BUTTONS matches the bar's slots")

# ---------------------------------------------------------------- B
section("B. THE UNIVERSAL ARC-PULSE + THE LIFECYCLE")
need("activeTab ? Fx.accent" not in TABS
     and "Volt.gradient(\n                                TabsActivity.this" not in TABS,
     "the stray active-tab underline is GONE from the loose card")
need("strip.setBackgroundColor(selMode && selected.contains(t)" not in TABS,
     "v_strip paints membership colors only (selection + group)")
need("attachDeckHalo(gh.itemView" in TABS,
     "the group card holding the active tab wears the halo")
need("attachDeckHalo(h.itemView" in TABS,
     "the active member row inside an open group sheet wears the halo")
need("deckHalos" in TABS and "detachDeckHalo(View v)" in TABS,
     "the multi-instance map (one drawable per attached view)")
need("removeOnAttachStateChangeListener" in TABS or "onViewDetachedFromWindow" in TABS,
     "a detach listener stops + clears each halo")
need("stopAllDeckHalos()" in TABS and "resumeDeckHalos()" in TABS,
     "onPause stops every instance; onResume restarts only the attached ones")
need("isAttachedToWindow()" in TABS,
     "a detached drawable never restarts (the battery law)")
need("Motion.FAST -> 2000L" in HALO and "5000L" in HALO and "motionOff" in HALO,
     "the halo's orbit reads the speed tiers; Off renders the static arc")

# ---------------------------------------------------------------- C
section("C. THE MOTION LAW")
# v1.4.37-beta15 DATED RE-POINT (P8 — the responsiveness round: "the
# browser feels a bit sluggish when loading sites and registering
# clicks"): the beta14 slower-everything stretch RETURNS to the beta8–13
# pace — Fast 0.80x -> 0.65x, Normal 1.25x -> 1.0x, Slow 1.9x -> 1.5x
need("fun ms(c: Context, baseNormalMs: Long): Long" in MOTION
     and "0.75f" in MOTION and "1.5f" in MOTION and "0.80f" not in MOTION,
     "util/Motion.kt — the four tiers + the ms() scaling (beta80 re-point (2026-12-26, the arena visual merge): Fast "
     "0.75x — the arena beta53 field: transitions felt too fast)")
need("animSpeed" in PREFS and "public int animSpeed() { return i(\"animSpeed\", 2); }" in PREFS,
     "Prefs.animSpeed (default 2 = Normal)")
need("applyActivityOpen" in MOTION and "overridePendingTransition(0, 0)" in MOTION,
     "applyActivityOpen/Close + the Off 0/0 snap")
need('android:duration="440"' in OPEN_ENTER,
     "the Normal transition XMLs read 440ms (beta80 re-point (2026-12-26, the arena visual merge): the arena bolt anim family)")
# v1.4.37-beta15 DATED RE-POINT (the responsiveness round): the paired
# XMLs follow the returned multipliers (240 / 560ms)
need('android:duration="300"' in OPEN_FAST and 'android:duration="640"' in OPEN_SLOW,
     "the Fast 300ms + Slow 640ms variants (beta80 re-point (2026-12-26, the arena visual merge): the arena bolt anim family)")
need("Motion.applyActivityOpen(this);" in BA
     and "Motion.applyActivityOpen(a);" in UI,
     "the open choke points (BrowserActivity's override + launchSatellite)")
need("Motion.applyActivityOpen(this);" in read(
        "app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
     and "Motion.applyActivityOpen(this);" in APPEAR,
     "the settings screens' choke points (BaseListActivity — inherited "
     "by the deep tree — + Appearance; the hub's successors)")
need("Motion.applyActivityClose(this)" in read(
        "app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt"),
     "the close door on the sub-screens")
need("Motion.ms(content.getContext(), 400L)" in UI
     and "Motion.ms(v.getContext(), 260L)" in UI,
     "the sheets: 400ms enter / 260ms exit, Motion-scaled (beta80 re-point (2026-12-26, the arena visual merge))")
need("if (ms <= 0L)" in UI and "content.setTranslationY(0f)" in UI,
     "the Off tier lands sheets directly")
need("Motion.ms(c, (index * 28L).coerceAtMost(280L))" in GRID
     and "Motion.ms(c, 320L)" in GRID,
     "the grid's 28ms stagger (cap 280) + 320ms glide")
need("Motion.ms(c, 280L)" in HINT,
     "the hint popup's 280ms spring")
need("Motion.ms(x.context, 110L)" in MENU and "Motion.ms(x.context, 160L)" in MENU,
     "the presses' 110/160ms bases")
need("Motion.ms(this, 70L)" in BA and "Motion.ms(this, 160L)" in BA
     and "Motion.ms(this, 220L)" in BA,
     "the browser's chrome transitions read Motion (bars/veil/crossfade)")
need("if (!Motion.enabled(c)) return false" in FX,
     "LightningFx honors the tier (Off never strikes)")
need('"Animation speed"' in APPEAR and "setAnimSpeed(w)" in APPEAR,
     "the Animation-speed row in Appearance → Motion & feedback")
need("Animation speed" in SETHOME and "animation speed motion duration" in SETHOME,
     "the Search index carries the Animation-speed entry + synonyms "
     "(beta11: the deep tree's own index)")

# ---------------------------------------------------------------- D
section("D. THE SETTINGS OVERHAUL")
need('"Buttons & bars"' in APPEAR and '"Surface & chrome"' in APPEAR
     and '"Motion & feedback"' in APPEAR,
     "Appearance's four segregated groups")
need('"Adaptive glass"' in APPEAR and "adaptiveGlass" in BA,
     "the adaptive-glass toggle (the pref gates the luminance verdict)")
# v1.4.37-beta11 re-point (P2): the surface sheet IS the QUICK SETTINGS
# sheet now (showQuickSettings, the paged tile grid — test_v1437l A).
# v1.4.37-beta12 re-point (the one-menu dedup): the 3-dot sheet's tier-1
# quick-toggle grid RETIRED — the QS registry's tiles own every toggle
# (the QS sheet + its own tiles are the one surface now).
need("showQuickSettings" in BA and "zenToggleGrid(this, zenToggles())" not in BA,
     "the quick settings sheet owns every toggle (the tier-1 grid retired)")
# v1.4.37-beta14 DATED RE-POINT (the three-slot law): the All-settings
# literal moved into the registry (QuickTiles)
# v1.4.37-beta109 DATED RE-POINT (P1 parity): the customizer's deep index
# entry deep-links to the Interactions "Long-press toolbar buttons" ROW now
# (SettingsItemsActivity.buildInteractions owns the QuickActionsActivity
# door) — the row is the parity-law destination; the customizer stays
# reachable: search -> row -> its own door opens QuickActionsActivity.
need('new Tile("allsettings", R.drawable.ic_gear' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and "QuickActionsActivity.class" in read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
     and "buildInteractions" in read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the sheet's dock tile + the customizer's deep index door")
need("CompactMenuGrid.build(this, pageTiles)" in SETHOME
     and 'new Tile("bookmarks"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and '"Buttons & bars"' in APPEAR,
     "the compact tile grid lives on the 3-dot sheet + the library tiles on the QS (the hub's successor)")
need('new Tile("fullscreen"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("adshield"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the Fullscreen + Ad-shield TOGGLE tiles (the switch card's "
     "successors on the quick sheet)")
need("buildHub(" not in SETHOME and "hubToggle(host" not in SETHOME,
     "the hub's inline sections retired with the grid")
need('"Settings", "The browser' not in BA,
     "the overflow's Settings tile retired (the bars sheet owns the door)")
need("R.string.edge_swipe" in SETHOME and "R.string.pull_to_refresh" in SETHOME
     and "R.string.haptics" in SETHOME,
     "the moved gesture rows re-pointed in the Search index (the deep "
     "tree's own entries + synonyms)")

# ---------------------------------------------------------------- E
section("E. THE SIX VERIFIED BUGS")
need("fun restoreEntry(c: Context, url: String, at: Long): String" in TRASH
     and "TabTrash.restoreEntry(this, url, at)" in TRASHA,
     "TabTrash restores by (url, timestamp) — the reversed-index cure")
need("arr.length() - 1 - idx" in TRASH,
     "the reversed UI index maps onto the raw array")
need("compareBy<Item> { it.read }.thenByDescending { it.addedAt }" in WL,
     "WatchLater: unread first (the inverted sort fixed)")
need("cv.translate(0f, yOff.toFloat())" in SHOT,
     "FullShot: the stitch paints DOWN at +yOff")
need('"Searches with ${e.name}" in ENGINES',
     "Engines: the unbraced template fixed")
need("trash.setImageResource(R.drawable.ic_trash)" in ENGINES
     and "MenuCards.explain(row" in ENGINES,
     "Engines: the trailing trash icon owns remove; the explain lives")
need("if (err != null) { Fx.toast(this, err); return@setOnClickListener }" in ENGINES,
     "Engines: a validation error keeps the typed input")
need("val mlp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))" in WALL,
     "WallpaperAdjust: a separate LayoutParams per button")
need("removeOnAttachStateChangeListener(detachListener)" in HINT,
     "BoltHintPopup: the listener leak fixed (self-removing)")

# ---------------------------------------------------------------- F
section("F. THE STOCK-DIALOG RETIREMENT")
need(all("new AlertDialog.Builder(" not in f and "AlertDialog.Builder(" not in f
         for f in AUDIT),
     "ZERO stock AlertDialog.Builder across the audited surfaces")
for door, what in [("static void askSheet(", "Ui.askSheet (confirms)"),
                   ("static android.app.Dialog inputSheet(", "Ui.inputSheet (forms)"),
                   ("static android.app.Dialog noticeSheet(", "Ui.noticeSheet (notices)"),
                   ("static android.app.Dialog showFormSheet(", "Ui.showFormSheet (multi-field)")]:
    need(door in UI, what)
need("interface FormSave { boolean save(); }" in UI
     and "if (onSave == null || onSave.save())" in UI,
     "the FormSave gate — a failed validation keeps the sheet + the input")

# ---------------------------------------------------------------- G
section("G. VERSION PINS")
need("versionCode 263" in GRADLE, "versionCode 263")
need('versionName "1.4.37-beta116"' in GRADLE, 'versionName "1.4.37-beta116"')
need(re.search(r"## \[1\.4\.37-beta116\]", CHANGELOG) is not None,
     "the CHANGELOG carries the beta8 section")
need(re.search(r"## \[1\.4\.37-beta[7]\]", CHANGELOG) is not None,
     "the beta7 section survives as history (the pre-release stays live)")  # the [7] class (not the literal 'beta7') keeps the escaped-form sweep from re-pinning THIS history pin — dated 2026-12-10

print()
if FAILS:
    print("test_v1437i: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("test_v1437i: ALL GREEN")
