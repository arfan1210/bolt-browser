#!/usr/bin/env python3
"""test_v1437f.py — the v1.4.37 wip6 gate (THE NEON UI-OVERHAUL ROUND).

v1.4.37-beta6 (WIP 7, 2026-12-09) — THE DATED RE-POINT: the wip7 ZEN
CALM REFACTOR re-tuned this round's work — the neon palette became warm
neutrals (every token moved to util/ZenTokens.kt, the single source of
truth), the Bolt Arc radial menu was REPLACED by the Zen Quick Sheet
(BoltArcMenu.kt DELETED), the capsule was de-duplicated (the top-bar
tune/reload/more buttons + the bottom tabs square/settings satellite
retired; the chrome is the 4-element capsule), the tab deck got the zen
pass + the two-button trash fix, and the Opera tiles retired. The NEW
design is pinned in scripts/test_v1437g.py (the 98th rung). THIS gate
keeps pinning what the wip6 round built and wip7 PRESERVED: the capsule
mechanics (the domain law, the scroll collapse, the sparkline routing,
the swipe scrub), the springs, the shield telemetry, the sixth-skin
structure (the theme pair, the default flip, the SKIN_IDS decoupling),
and the start-page telemetry. Every re-point below names the move.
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


VOLT = read("app/src/main/java/com/bolt/browser/util/Volt.kt")
FX = read("app/src/main/java/com/bolt/browser/util/Fx.java")
PREFS = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
STYLES = read("app/src/main/res/values/styles.xml")
COLORS = read("app/src/main/res/values/colors.xml")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
XML = read("app/src/main/res/layout/activity_browser.xml")
ARC = read("app/src/main/java/com/bolt/browser/ui/BoltArcMenu.kt")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
APPEAR = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
GRADLE = read("app/build.gradle")

# ---------------------------------------------------------------- A
section("A. THE DESIGN SYSTEM (util/Volt.kt — the wip7 warm re-tune)")
# wip7 re-point: every neon token moved to ZenTokens (pinned in
# test_v1437g section A); here we pin the DELEGATION + the survivors.
need("const val CANVAS_DARK = ZenTokens.CANVAS_DARK" in VOLT,
     "the canvas delegates to ZenTokens (the wip7 single source of truth)")
need("const val VOLT_CYAN = ZenTokens.ACCENT_DARK" in VOLT,
     "the accent pair delegates to the ONE calm accent (the cyan is gone)")
need("const val GLASS_DARK = ZenTokens.GLASS_DARK" in VOLT
     and "const val GLASS_LIGHT = ZenTokens.GLASS_LIGHT" in VOLT,
     "the glass fills delegate to the warm 80% band")
need("class HairlineDrawable" in VOLT and "LinearGradient" in VOLT,
     "the hand-drawn hairline carrier survives (the wip7 uniform rim)")
need(re.search(r"DAMP_SMOOTH\s*=\s*0\.78f", VOLT) is not None,
     "smooth spring damping 0.78f")
need(re.search(r"STIFF_SMOOTH\s*=\s*400f", VOLT) is not None,
     "smooth spring stiffness 400f (Spring.StiffnessMediumLow)")
need(re.search(r"DAMP_SNAPPY\s*=\s*0\.65f", VOLT) is not None,
     "snappy spring damping 0.65f")
need(re.search(r"STIFF_SNAPPY\s*=\s*1500f", VOLT) is not None,
     "snappy spring stiffness 1500f (Spring.StiffnessMedium)")
need(re.search(r"DAMP_BOUNCY\s*=\s*0\.68f", VOLT) is not None,
     "bouncy spring damping 0.68f")
need(re.search(r"STIFF_BOUNCY\s*=\s*400f", VOLT) is not None,
     "bouncy spring stiffness 400f")
need("semi-implicit Euler" in VOLT,
     "the spring runner is a native Euler integration (no dependency)")
need("EST_KB_PER_BLOCK = 15L" in VOLT and "ESTIMATE" in VOLT,
     "the ~15KB/request figure is an ESTIMATE constant, honestly labeled")
need("≈%,d MB Saved" in VOLT or "\u2248%,d MB Saved" in VOLT,
     "the telemetry line carries the ~ (estimate) marker")
need("Trackers Blocked" in VOLT, "the telemetry line names trackers")

# ---------------------------------------------------------------- B
section("B. THE SIXTH SKIN (id 5, the default — structure unchanged)")
need("Theme.Bolt.Voltage.Dark" in STYLES and "Theme.Bolt.Voltage.Light" in STYLES,
     "the Voltage theme pair (the style names ride; the palette is Zen)")
need("BoltDialog.Voltage.Dark" in STYLES and "BoltDialog.Voltage.Light" in STYLES,
     "the Voltage dialog pair")
need(STYLES.count("<item name=\"skinStyle\">5</item>") == 2,
     "both themes carry skinStyle 5")
for c in ["voltage_bg", "voltage_surface", "voltage_surface2", "voltage_text",
          "voltage_text_dim", "voltage_outline", "voltage_accent",
          "voltage_light_bg", "voltage_light_text", "voltage_light_accent"]:
    need(c in COLORS, "color %s exists" % c)
need('case 5: t = dark ? R.style.Theme_Bolt_Voltage_Dark : R.style.Theme_Bolt_Voltage_Light; break;'
     in FX, "Fx.theme() maps skin 5")
# wip7 re-point: the palette values are the warm Zen ones (test_v1437g B)
need("case 5: return dark ? 0xFF131315 : 0xFFF6F5F2;" in FX,
     "Fx.webBg skin 5 = the WARM canvas / paper (wip7 re-point)")
need("case 5: return 0xFF131315;" in FX, "Fx.webBgDark skin 5 (wip7 re-point)")
need("case 5: return dark ? 0xFFE8846B : 0xFFD4644A;" in FX,
     "Fx.skinAccent skin 5 = the calm terracotta (wip7 re-point)")
need("FLOATING-CHROME LAW" in FX and "g.setColor(0x00000000);" in FX,
     "Fx.barBg skin 5 = the transparent floating-chrome law")
need('return i("skin", 5);' in PREFS and "MAKEOVER DEFAULT" in PREFS,
     "the skin default stays flipped to 5 (the make-over rollout)")
need("SKIN_IDS = {5, 0, 1, 2, 3, 4}" in APPEAR,
     "Appearance lists the redesign skin first WITHOUT renumbering stored prefs")
need('"Zen"' in APPEAR, "the skin row renamed Zen (wip7 re-point)")

# ---------------------------------------------------------------- C
section("C. THE CAPSULE MECHANICS (the de-duplicated 4-element bar)")
# v1.4.37-beta8 DATED RE-POINT (2026-12-10, P1): tv_capsule_count retired
# with the inline tab strip — the numbered TABS BUTTON (tv_tab_count)
# rides the bottom bar right of Home; the capsule's 4 elements stay
for v in ["url_capsule", "url_pill", "bolt_arc", "tv_tab_count", "v_spark",
          "tv_url", "iv_lock", "v_progress", "bottombar"]:
    need(v in XML, "XML carries @+id/%s" % v)
# wip7 re-point: the retired chrome ids are pinned by their ABSENCE in
# test_v1437g C (One Element = One Place); here the 4 elements + the nav row.
need('android:src="@drawable/ic_more"' in XML and "iv_bolt" in XML,
     "the capsule's 4th element is the overflow glyph (wip7 re-point)")
need("openTabsView();" in BA and "tvTabCount.setOnClickListener" in BA,
     "the numbered tabs button opens the tab deck (beta8 re-point: the "
     "count pill retired with the strip)")
need('"Search or enter URL"' in BA and "Fx.hostOf(u)" in BA,
     "THE DOMAIN LAW: host + the blank placeholder")
need("capsuleDelta > Fx.dp(this, 24)" in BA, "the collapse fires past 24dp down")
need("capsuleDelta < -Fx.dp(this, 12)" in BA, "the expand fires past 12dp up")
need("DAMP_SMOOTH" in BA and "STIFF_SMOOTH" in BA, "the collapse rides the smooth spring")
need("capsuleCollapsed = false" in BA or "collapseCapsule(false)" in BA,
     "bars return EXPANDED (the fresh-state law)")
need("setCapsuleProgress(pct)" in BA
     and "int pct = newProgress;" in BA,
     "onProgressChanged routes the sparkline (beta77 re-point"
     " 2026-12-25: the monotonic hop clamp — pct = newProgress clamped"
     " up to capsuleFloorPct() while uxBarHop; a fresh load is"
     " byte-identical)")
need("setCapsuleProgress(8)" in BA, "the load-start stub lights the sparkline floor")
need("setCapsuleProgress(100)" in BA, "the sparkline retires at finish")
need("dx * 0.28f" in BA and "120" in BA, "the swipe scrub follows at 0.28 clamped 120dp")
need("DAMP_SNAPPY" in BA and "releaseCapsuleScrub" in BA,
     "the scrub springs home on the snappy spring")
need("applyVoltCapsule();" in BA, "the paint rides the skin pass")
need("glassPill" in BA, "the capsule paints Volt.glassPill (the warm 80% glass)")
need("zenReload()" in BA and "zenReloadLabel()" in BA,
     "the RELOAD<->X law rides zenReload (the wip7 re-point: the sheet's top row)")

# ---------------------------------------------------------------- D
section("D. THE ARC'S SUCCESSOR (the Zen Quick Sheet — wip7 re-point)")
# wip7 re-point: BoltArcMenu.kt is DELETED; the five actions survive as
# the quick-toggle grid + the sheet rows (pinned in test_v1437g D).
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, the one-menu dedup): the
# tier-1 quick-toggle grid RETIRED from the 3-dot sheet — the quick
# settings sheet's tiles own the toggles now (the QS registry's
# adshield/desktop/reader/night ids + zenToggleDesktop's per-host law),
# and the per-site switches own the site sheet. zenToggles() +
# zenToggleShield() are deleted with the grid; the empty-domain guard
# survives on zenToggleDesktop (the QS Desktop tile's own door).
need(not os.path.exists(os.path.join(SRC,
        "app/src/main/java/com/bolt/browser/ui/BoltArcMenu.kt")),
     "BoltArcMenu.kt DELETED (the radial arc retired; wip7)")
need("zenToggles()" not in BA and "zenToggleShield()" not in BA,
     "the tier-1 grid retired (zenToggles/zenToggleShield gone; the QS tiles own the toggles)")
need("zenToggleDesktop" in BA,
     "the arc's desktop law survives in zenToggleDesktop (the QS Desktop tile's door)")
need('"Open a website first"' in BA,
     "the honest empty-domain guards survive")
need('new Tile("adshield"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("desktop"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("reader"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
     and 'new Tile("night"' in read("app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "the arc's Reader/Desktop/Night/Shield actions live in the QS registry")
# v1.4.37-beta12: the session-blocks READ retired with the grid; the
# counter itself survives in Volt.kt (the badge's own reader)
need("fun sessionBlockedNow()" in read("app/src/main/java/com/bolt/browser/util/Volt.kt"),
     "the Shield counter survives in Volt (the badge's own reader)")
need("BoltArcMenu" not in BA, "no arc references remain in the host")

# ---------------------------------------------------------------- E
section("E. THE TAB DECK (the zen pass — wip7 re-point)")
need("applyVoltDeck" in TABS, "the deck paint pass")
need("0xF5131315" in TABS and "0xF5F6F5F2" in TABS,
     "the near-opaque WARM canvas (wip7 re-point)")
need("ZenTokens.card(TabsActivity.this)" in TABS,
     "the 16dp zen cards (the card surface + the 1px hairline)")
need("density * 1.5f" in TABS,
     "the active tab's 1.5dp accent outline")
need("dX / 28f" in TABS and "rot > 12f" in TABS and "rot < -12f" in TABS,
     "the spec's swipe law: rotation dX/28 coerced to ±12deg")
need("Math.abs(dX) / 500f" in TABS and "0.25f" in TABS,
     "the spec's swipe law: alpha 1-|dX|/500 floored at 0.25")
need("1f - 0.6f * f" in TABS,
     "the legacy shrink/fade swipe law survives for the other skins")
need("chip_workspaces" in read("app/src/main/res/layout/activity_tabs.xml"),
     "the segmented control grew the Workspaces segment (wip7)")
need('"Restore all"' in read("app/src/main/java/com/bolt/browser/ui/TabTrashActivity.kt"),
     "the tab-trash two-button fix (wip7)")

# ---------------------------------------------------------------- F
section("F. THE START PAGE (the telemetry survives; the glow warmed)")
need("Volt.glow(this)" in BA, "the ambient wash rides the start page")
need("if (voltHome && !wpSet)" in BA, "the wash NEVER tints a custom wallpaper")
need('"BOLT"' in BA and "applyWordmark" in BA, "the wordmark")
need("blockedAllTime(this)" in BA and "telemetryLine(this)" in BA,
     "the telemetry pill reads the real stats")
need("if (blocked > 0)" in BA, "a zero counter shows nothing (no fake numbers)")
need("6x7" not in BA.replace("v1.3.92", "").replace("THE PAGED MATRIX (the field spec", "")
     or "perPage = 42" in BA, "the 6x7 paged matrix geometry is UNCHANGED (perPage = 42)")

# ---------------------------------------------------------------- G
section("G. THE VERSION PINS + THE STATS WIRING")
need("versionCode 259" in GRADLE, "versionCode 259")
need('versionName "1.4.37-beta112"' in GRADLE, 'versionName "1.4.37-beta112"')
need("VoltStats.noteBlocked(BrowserActivity.this);" in BA.replace("\r", ""),
     "both network veto arms count real blocks")
need(BA.count("VoltStats.noteBlocked(BrowserActivity.this);") >= 2,
     "the counter rides BOTH veto sites (main + child)")
need("VoltStats.flush(this)" in BA, "the periodic flush rides onStop")
need(re.search(r"## \[1\.4\.37-beta112\]", read("CHANGELOG.md")) is not None,
     "the CHANGELOG carries the beta6 section")

print()
if FAILS:
    print("test_v1437f: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("test_v1437f: ALL GREEN")
