#!/usr/bin/env python3
"""test_v1437f.py — the v1.4.37 wip6 gate (THE NEON UI-OVERHAUL ROUND).

Pins the complete Volt make-over (the "Obsidian Voltage / Daylight Paper"
master spec, faithfully replicated in the app's zero-dependency view
system):

  A  THE VOLT DESIGN SYSTEM (util/Volt.kt): every exact token (canvas
     07090E, glass 121722@90%, elevated 1B2232@94%, the 12%->4% hairline,
     cyan 38BDF8 -> indigo 818CF8, emerald/violet/coral, the Daylight
     Paper arms) + the spring constants (0.78/400 smooth, 0.65/1500
     snappy, 0.68/400 bouncy) + the 25ms radial stagger + the honest
     ~15KB/request ESTIMATE label + the polar fan math
  B  THE SIXTH SKIN (id 5, the new default): the voltage_* palette, the
     theme pair + dialog pair with skinStyle 5, every Fx arm (theme/webBg/
     webBgDark/radius/iconRadius/skinAccent/barBg transparent-chrome/
     cardBg glass), the Prefs default flip 0 -> 5, Appearance's SKIN_IDS
     decoupling (the stored pref never renumbers)
  C  THE BOLT CAPSULE: the XML structure (url_capsule/url_pill/bolt_arc/
     tv_capsule_count/v_spark, all legacy ids kept), the paint (glass +
     hairline + elevation + the gradient trigger + the 8%/14% chip), the
     DOMAIN display law + the emerald lock, the collapse (>24dp down /
     >12dp up on the smooth spring; bars return EXPANDED — the fresh-state
     law), the sparkline routing (progress + the load-start stub +
     finished), the swipe scrub (0.28x clamped 120dp + the snappy spring
     home)
  D  THE BOLT ARC: the polar fan (radius 360f px, -82..-8 mirrored
     down-right for the top-docked capsule), the bouncy spring + the
     25ms stagger, the scale/alpha law, the 0.55 scrim, Back ownership,
     the five actions wired to EXISTING handlers (the site-settings
     adblock toggle law verbatim + the per-host desktop override +
     openReader + the satellites), the honest empty-domain guards
  E  THE VOLT TAB DECK: the obsidian canvas, the SpaceChip law (14%
     white active), the gradient new-tab pill (the same handler), the
     20dp glass cards + hairline, the active gradient strip, the spec's
     swipe law (rotation dX/28 ±12°, alpha 1-|dX|/500 floored 0.25 —
     Volt only; the legacy shrink law survives)
  F  THE VOLT START PAGE: the ambient glow (NEVER over a custom
     wallpaper), the gradient BOLT wordmark, the telemetry pill (the
     REAL count + the labeled estimate; zero shows nothing), the glass
     tile shells (the 6x7 matrix geometry UNCHANGED — the pinned field
     law), the volt search pill
  G  THE VERSION PINS (152 / 1.4.37-beta6) + the VoltStats wiring (the
     two network veto arms count; the onStop flush; the session badge)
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
section("A. THE VOLT DESIGN SYSTEM (util/Volt.kt)")
for token, name in [
        ("0xFF07090E", "Canvas #07090E (OLED true-black)"),
        ("0xE6121722", "Glass #121722 @ 90%"),
        ("0xF01B2232", "Elevated #1B2232 @ 94%"),
        ("0x26FFFFFF", "hairline top 12% white"),
        ("0x0AFFFFFF", "hairline bottom 4% white"),
        ("0xFFF8FAFC", "primary text #F8FAFC"),
        ("0xFF94A3B8", "secondary text #94A3B8"),
        ("0xFF38BDF8", "VoltCyan #38BDF8"),
        ("0xFF818CF8", "VoltIndigo #818CF8"),
        ("0xFF10B981", "ShieldEmerald #10B981"),
        ("0xFFC084FC", "IncognitoViolet #C084FC"),
        ("0xFFFB7185", "DangerCoral #FB7185"),
        ("0xFFF8FAFC", "Daylight Paper canvas"),
        ("0xFF4F46E5", "the deep indigo light-mode accent"),
]:
    need(token in VOLT, "token %s = %s" % (name, token))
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
need(re.search(r"STAGGER_MS\s*=\s*25L", VOLT) is not None,
     "the 25ms radial fan stagger")
need("-82.0" in VOLT and "(74.0" in VOLT,
     "the polar fan angles -82deg..-8deg (the 74deg sweep)")
need("semi-implicit Euler" in VOLT,
     "the spring runner is a native Euler integration (no dependency)")
need("EST_KB_PER_BLOCK = 15L" in VOLT and "ESTIMATE" in VOLT,
     "the ~15KB/request figure is an ESTIMATE constant, honestly labeled")
need("≈%,d MB Saved" in VOLT or "\u2248%,d MB Saved" in VOLT,
     "the telemetry line carries the ~ (estimate) marker")
need("Trackers Blocked" in VOLT, "the telemetry line names trackers")
need("class HairlineDrawable" in VOLT and "LinearGradient" in VOLT,
     "the alpha-fade hairline is hand-drawn (a gradient stroke)")

# ---------------------------------------------------------------- B
section("B. THE SIXTH SKIN (id 5, the new default)")
need("Theme.Bolt.Voltage.Dark" in STYLES and "Theme.Bolt.Voltage.Light" in STYLES,
     "the Voltage theme pair")
need("BoltDialog.Voltage.Dark" in STYLES and "BoltDialog.Voltage.Light" in STYLES,
     "the Voltage dialog pair")
need(STYLES.count("<item name=\"skinStyle\">5</item>") == 2,
     "both Voltage themes carry skinStyle 5")
for c in ["voltage_bg", "voltage_surface", "voltage_surface2", "voltage_text",
          "voltage_text_dim", "voltage_outline", "voltage_accent",
          "voltage_light_bg", "voltage_light_text", "voltage_light_accent"]:
    need(c in COLORS, "color %s exists" % c)
need('case 5: t = dark ? R.style.Theme_Bolt_Voltage_Dark : R.style.Theme_Bolt_Voltage_Light; break;'
     in FX, "Fx.theme() maps skin 5")
need("case 5: return dark ? 0xFF07090E : 0xFFF8FAFC;" in FX,
     "Fx.webBg skin 5 (the OLED canvas / paper)")
need("case 5: return 0xFF07090E;" in FX, "Fx.webBgDark skin 5")
need("case 5: return 20;   // Voltage" in FX, "Fx.radius skin 5 = 20dp")
need("case 5: return 14;   // Voltage" in FX, "Fx.iconRadius skin 5 = 14dp")
need("case 5: return dark ? 0xFF38BDF8 : 0xFF4F46E5;" in FX,
     "Fx.skinAccent skin 5 = cyan/indigo")
need("g.setColor(0x00000000);" in FX and "FLOATING-CHROME LAW" in FX,
     "Fx.barBg skin 5 = the transparent floating-chrome law")
need("g.setColor(dark ? 0xE6121722 : 0xE6F7F8FC);" in FX,
     "Fx.cardBg skin 5 = the glass card + hairline")
need('return i("skin", 5);' in PREFS and "MAKEOVER DEFAULT" in PREFS,
     "the skin default flips 0 -> 5 (the make-over rollout)")
need("SKIN_IDS = {5, 0, 1, 2, 3, 4}" in APPEAR,
     "Appearance lists Voltage first WITHOUT renumbering stored prefs")
need("Obsidian Voltage" in APPEAR, "the Voltage skin row description")

# ---------------------------------------------------------------- C
section("C. THE BOLT CAPSULE (the floating omnibox)")
for v in ["url_capsule", "url_pill", "bolt_arc", "tv_capsule_count", "v_spark", "ic_bolt"]:
    need(v in XML, "XML carries @+id/%s" % v)
for legacy in ["btn_site_settings", "btn_reload", "btn_more", "tv_url", "iv_lock",
               "v_progress", "btn_tabs", "tv_tab_count", "bottombar"]:
    need(legacy in XML, "legacy id kept: %s" % legacy)
need("34dp" in XML and "50dp" in XML, "the 34dp trigger inside the 50dp capsule")
need("2.5dp" in XML, "the 2.5dp sparkline strip")
need("showBoltArc();" in BA, "the bolt trigger opens the arc")
need("openTabsView();" in BA and "tvCapsuleCount.setOnClickListener" in BA,
     "the counter chip opens the tab deck")
need('"Search or enter URL"' in BA and "Fx.hostOf(u)" in BA,
     "THE DOMAIN LAW: host + the blank placeholder (Volt only)")
need("SHIELD_EMERALD" in BA, "the emerald secure lock (Volt)")
need("capsuleDelta > Fx.dp(this, 24)" in BA, "the collapse fires past 24dp down")
need("capsuleDelta < -Fx.dp(this, 12)" in BA, "the expand fires past 12dp up")
need("DAMP_SMOOTH" in BA and "STIFF_SMOOTH" in BA, "the collapse rides the smooth spring")
need("capsuleCollapsed = false" in BA or "collapseCapsule(false)" in BA,
     "bars return EXPANDED (the fresh-state law)")
need("setCapsuleProgress(newProgress)" in BA, "onProgressChanged routes the sparkline")
need("setCapsuleProgress(8)" in BA, "the load-start stub lights the sparkline floor")
need("setCapsuleProgress(100)" in BA, "the sparkline retires at finish")
need("dx * 0.28f" in BA and "120" in BA, "the swipe scrub follows at 0.28 clamped 120dp")
need("DAMP_SNAPPY" in BA and "releaseCapsuleScrub" in BA,
     "the scrub springs home on the snappy spring")
need("applyVoltCapsule();" in BA, "the paint rides the skin pass")
need("0x14FFFFFF" in BA and "0x24FFFFFF" in BA, "the counter chip's 8%/14% whites")
need("glassPill" in BA, "the capsule paints Volt.glassPill")

# ---------------------------------------------------------------- D
section("D. THE BOLT ARC (the radial quick-menu)")
need("RADIUS_PX = 360f" in ARC, "the 360px ergonomic thumb-arc radius")
need("STAGGER_MS" in ARC, "the 25ms per-item stagger")
need("DAMP_BOUNCY" in ARC, "the bouncy fan spring")
need("0.4f + 0.6f * p" in ARC, "the scale 0.4 -> 1.0 law")
need("0x8C000000" in ARC, "the 0.55 black scrim (0x8C)")
need("ELEVATED_DARK" in ARC and "VOLT_CYAN" in ARC, "the elevated/volt-cyan node fills")
need("isShowing" in ARC and "dismiss" in ARC, "the overlay is dismissible + queryable")
need("BoltArcMenu.isShowing(this)" in BA and "BoltArcMenu.dismiss(this)" in BA,
     "BACK owns the arc dismissal (never the page history)")
for ids, handler in [
        ('"shield"', "setSite(domain, \"adblock\""),
        ('"shield"', "setSite(domain, \"noAds\""),
        ('"desktop"', "setSite(domain, \"desktop\""),
        ('"reader"', "openReader()"),
        ('"downloads"', "DownloadsActivity.class"),
        ('"settings"', "SettingsHomeActivity.class"),
]:
    need(ids in BA and handler in BA,
         "arc action %s -> the existing handler %s" % (ids, handler))
need("Open a website first" in BA, "the honest empty-domain guards")
need("sessionBlockedNow()" in BA, "the Shield badge reads the real session count")
need("volt arc shield=" in BA, "the open diag line (counts only — the no-secret law)")
need("ic_filter" in BA and "ic_reader" in BA and "ic_desktop" in BA
     and "ic_download" in BA and "ic_menu" in BA,
     "the five nodes use the app's real icon vocabulary")

# ---------------------------------------------------------------- E
section("E. THE VOLT TAB DECK")
need("applyVoltDeck" in TABS, "the deck paint pass")
need("0xF507090E" in TABS, "the near-opaque obsidian canvas (CanvasDark @ 96%)")
need("0x24FFFFFF" in TABS, "the SpaceChip active fill (14% white)")
need("New Private Tab" in TABS and '"New Tab"' in TABS,
     "the gradient + New Tab / New Private Tab pill labels")
need("Volt.gradient(this, incognitoProcess)" in TABS,
     "the pill's gradient (the violet pair on the incognito face)")
need("tm.addTab(new Tab());\n                finish();" in TABS.replace("\r", ""),
     "the pill carries the SAME add-tab handler")
need("setCornerRadius(Fx.dp(TabsActivity.this, 20))" in TABS,
     "the 20dp glass cards")
need("GLASS_DARK" in TABS and "GLASS_LIGHT" in TABS, "the card glass fill")
need("dX / 28f" in TABS and "rot > 12f" in TABS and "rot < -12f" in TABS,
     "the Volt swipe law: rotation dX/28 coerced to ±12deg")
need("Math.abs(dX) / 500f" in TABS and "0.25f" in TABS,
     "the Volt swipe law: alpha 1-|dX|/500 floored at 0.25")
need("1f - 0.6f * f" in TABS,
     "the legacy shrink/fade swipe law survives for the other skins")
need("Volt.gradient(\n                                TabsActivity.this, incognitoProcess)" in TABS
     or "strip.setBackground(com.bolt.browser.util.Volt.gradient" in TABS,
     "the active card's strip is the electric gradient")

# ---------------------------------------------------------------- F
section("F. THE VOLT START PAGE")
need("Volt.glow(this)" in BA, "the ambient radial glow")
need("if (voltHome && !wpSet)" in BA, "the glow NEVER tints a custom wallpaper")
need('"BOLT"' in BA and "applyWordmark" in BA, "the gradient BOLT wordmark")
need("blockedAllTime(this)" in BA and "telemetryLine(this)" in BA,
     "the telemetry pill reads the real stats")
need("if (blocked > 0)" in BA, "a zero counter shows nothing (no fake numbers)")
need("SHIELD_EMERALD" in BA, "the pill's emerald shield glyph")
need("0xB3121722" in BA, "the glass quick-dial tile shells (Volt arm)")
need("glassPill(this)" in BA, "the volt home search pill")
need("6x7" not in BA.replace("v1.3.92", "").replace("THE PAGED MATRIX (the field spec", "")
     or "perPage = 42" in BA, "the 6x7 paged matrix geometry is UNCHANGED (perPage = 42)")

# ---------------------------------------------------------------- G
section("G. THE VERSION PINS + THE STATS WIRING")
need("versionCode 152" in GRADLE, "versionCode 152")
need('versionName "1.4.37-beta6"' in GRADLE, 'versionName "1.4.37-beta6"')
need("VoltStats.noteBlocked(BrowserActivity.this);" in BA.replace("\r", ""),
     "both network veto arms count real blocks")
need(BA.count("VoltStats.noteBlocked(BrowserActivity.this);") >= 2,
     "the counter rides BOTH veto sites (main + child)")
need("VoltStats.flush(this)" in BA, "the periodic flush rides onStop")
need(re.search(r"## \[1\.4\.37-beta6\]", read("CHANGELOG.md")) is not None,
     "the CHANGELOG carries the beta6 section")

print()
if FAILS:
    print("test_v1437f: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("test_v1437f: ALL GREEN")
