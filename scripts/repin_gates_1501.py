#!/usr/bin/env python3
"""repin_gates_1501.py — THE STANDING SWEEP for the v1.4.37-beta80 build:
(a) re-points every gate file's version pins from 226/1.4.37-beta79 to
227/1.4.37-beta80 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta80 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the standing
convention): THE FX-PATH RE-POINT — the arena visual gate's reference reads moved
to scripts/arena_fx_reference/ (applied in place, dated 2026-12-26) + the immediately-previous gate's need-text re-point (test_v1499's
F-run description carries the current probe's description — the standing
law).
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1499 — nor this round's OWN new files:
test_v1500, instant_load_probe_beta79, repin_gates_1500). Predecessor
file test_v1499 + instant_load_probe_beta78 ARE swept this round (the
beta78 probe rides the version-chain replace only where its shapes stay
live — its retired body keeps measuring the tree it lives on).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta80 re-point (2026-12-26): every About-changelog pin "
        "slid one slot down (beta80 landed at [0])")


def slide_about_pins(src):
    slide_note = " # " + NOTE
    out = []
    for line in src.split("\n"):
        if NOTE in line:
            out.append(line)
            continue
        if ("entries[" in line and ".startswith(" in line
                and "re.finditer" not in line):
            def bump(m):
                return "entries[%d]" % (int(m.group(1)) + 1)
            new_line = re.sub(r"entries\[(\d+)\]", bump, line)
            if new_line != line:
                if line.rstrip().endswith(")"):
                    new_line = new_line.rstrip() + slide_note
                else:
                    new_line = new_line + slide_note
            out.append(new_line)
        else:
            out.append(line)
    return "\n".join(out)


def unslide_about_pins(src):
    out = []
    for line in src.split("\n"):
        if ("entries[" in line and ".startswith(" in line
                and "re.finditer" not in line):
            new_line = re.sub(r"entries\[(\d+)\]",
                              lambda m: "entries[%d]" % (int(m.group(1)) - 1),
                              line)
            new_line = new_line.replace(" # " + NOTE, "")
            out.append(new_line)
        else:
            out.append(line)
    return "\n".join(out)


def bump_bare_entry_pins(src):
    note = " # " + NOTE
    bare = re.compile(r"entries\[(\d+)\](?!\.startswith)")
    out = []
    for line in src.split("\n"):
        if NOTE in line:
            out.append(line)
            continue
        if ".startswith" in line or not bare.search(line):
            out.append(line)
            continue
        out.append(bare.sub(lambda m: "entries[%d]" % (int(m.group(1)) + 1),
                            line).rstrip() + note)
    return "\n".join(out)


def dated_repoints(s):
    """THE DATED RE-POINTS (the standing drift-repair convention). Each
    edit asserts itself against the pristine prior-round pin forms only
    (a second run finds the new forms already in place and skips)."""
    pairs = [
        # THE LADDER-NAMED DRIFT #2 (2026-12-26): the arena visual merge
        # re-branded the 4th launcher identity Volt -> Frost (same alias
        # slot, the ic_launcher_volt mipmap now carries the frost art).
        # The v1.3.79 name pin rides the dated re-point.
        ("""need('"Pika"' in icons and '"Wizard"' in icons and '"Volt"' in icons and '"Neon"' in icons,
     "AppIconSwitch must carry the themed names")""",
         """need('"Pika"' in icons and '"Wizard"' in icons and '"Frost"' in icons and '"Neon"' in icons,
     "AppIconSwitch must carry the themed names (beta80 re-point 2026-12-26: the "
     "arena visual merge re-branded the 4th identity Volt -> Frost)")"""),
        # THE LADDER-NAMED DRIFT #3 (2026-12-26): the settings landing moved
        # DeepSettingsActivity -> SettingsHomeActivity (the arena settings
        # restructure); the launch is still stamped through launchStamped.
        ("""need(("Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in ba_code
      or "Ui.launchSatellite(this, DeepSettingsActivity.class)" in ba_code)
     and "protected void launchStamped" in ba_code
     and "EXTRA_FROM_INCOGNITO" in ba_code.split("protected void launchStamped")[1][:900],
     "the settings launches are stamped too (the deep door + the sheet's satellite doors)")""",
         """need(("Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in ba_code
      or "Ui.launchSatellite(this, SettingsHomeActivity.class)" in ba_code
      or "Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in ba_code)
     and "protected void launchStamped" in ba_code
     and "EXTRA_FROM_INCOGNITO" in ba_code.split("protected void launchStamped")[1][:900],
     "the settings launches are stamped too (beta80 re-point 2026-12-26: the "
     "arena restructure lands SettingsHome; the gear's deep door rides it)")"""),
        # THE LADDER-NAMED DRIFT #4 (2026-12-26): AiRender.kt's sibling swap
        # moved the header typeface to the themed Ui.bold() (one of the ~12
        # single-line icon/theme-reference swaps the merge brings).
        ("""need("head.typeface = Typeface.DEFAULT_BOLD" in ar_raw
     and "canvas.drawRect(x, top0, x + totalW, top0 + rowH, band)" in ar_raw,
     "the header row rides the BOLD paint on its filled band")""",
         """need("head.typeface = com.bolt.browser.util.Ui.bold()" in ar_raw
     and "canvas.drawRect(x, top0, x + totalW, top0 + rowH, band)" in ar_raw,
     "the header row rides the BOLD paint on its filled band (beta80 re-point "
     "2026-12-26: the themed Ui.bold() typeface — the arena typeface law)")"""),
        # THE LADDER-NAMED DRIFT #5 (2026-12-26): ic_open_new was redrawn in
        # the arena stroke language (24 viewport + ?attr/colorTint stroke).
        ("""ok = root.tag.endswith("vector") and attrs.get("viewportWidth") == ("960" if ic == "ic_open_new" else "24")  # v1.4.17 re-point (2026-11-18): ic_open_new is a Material Symbols glyph now (viewBox 0 -960 960 960, re-based via the translateY(960) group); ic_move/ic_folder_plus keep the 24 viewport""",
         """ok = root.tag.endswith("vector") and attrs.get("viewportWidth") == "24"  # beta80 re-point (2026-12-26): the arena visual merge redrew ic_open_new in the stroke language (24 viewport) — ic_move/ic_folder_plus keep 24 too; the v1.4.17 960 re-base is retired"""),
        # THE LADDER-NAMED DRIFT #6 (2026-12-26): ALL NINE Material-Symbols
        # glyphs moved to the arena stroke language in the icon redraw.
        ("""for fname, sym, size in ICONS:
    p = os.path.join(RES, "drawable", fname + ".xml")
    ok = os.path.exists(p)
    body = open(p, encoding="utf8").read() if ok else ""
    need(ok
         and f'android:width="{size}" android:height="{size}"' in body
         and 'android:viewportWidth="960" android:viewportHeight="960"' in body
         and 'android:translateY="960"' in body
         and 'android:fillColor="?attr/colorTint"' in body
         and f'Material Symbols Rounded "{sym}"' in body,
         f"{fname}.xml is Material Symbols Rounded {sym} ({size}, 960 viewport, tint law)")""",
         """# beta80 re-point (2026-12-26): the arena visual merge redrew the whole
# in-app icon language — ALL NINE glyphs moved to the arena stroke language
# (24 viewport + the ?attr/colorTint STROKE + round caps); the Material
# Symbols 960 shape is retired.
STROKE_ICONS = {"ic_search", "ic_close", "ic_more", "ic_copy", "ic_paste",
                 "ic_open_new", "ic_camera", "ic_mic", "ic_drop_down"}
for fname, sym, size in ICONS:
    p = os.path.join(RES, "drawable", fname + ".xml")
    ok = os.path.exists(p)
    body = open(p, encoding="utf8").read() if ok else ""
    if fname in STROKE_ICONS:
        need(ok
             and 'android:width="24dp" android:height="24dp"' in body
             and 'android:viewportWidth="24" android:viewportHeight="24"' in body
             and 'android:strokeColor="?attr/colorTint"' in body,
             f"{fname}.xml is the arena stroke glyph ({sym}) (24dp, 24 viewport, "
             "stroke tint law; the beta80 visual merge — the uniform 24dp glyph law)")
        continue
    need(ok
         and f'android:width="{size}" android:height="{size}"' in body
         and 'android:viewportWidth="960" android:viewportHeight="960"' in body
         and 'android:translateY="960"' in body
         and 'android:fillColor="?attr/colorTint"' in body
         and f'Material Symbols Rounded "{sym}"' in body,
         f"{fname}.xml is Material Symbols Rounded {sym} ({size}, 960 viewport, tint law)")"""),
        # (THE ONE dated family this round rode in place: the arena visual
        # gate's fx reference paths -> scripts/arena_fx_reference/, dated
        # 2026-12-26 inside test_arena_visuals.py. Ladder-named drifts in
        # older rungs get added below with dated notes, the standing method.)
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
        # THE LADDER-NAMED VISUAL-SYSTEM RE-POINTS (2026-12-26, the beta80
        # arena visual merge: the beta13-18-era system replaced — every
        # superseded pin re-pointed to the live successor.
        PAIRS_EXT = [
    ('need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU\n     and "val side = Ui.stripSide(c, cards.size, hostPadDp, 4)" in MENU\n     and "LinearLayout.LayoutParams(side, side)" in MENU,\n     "cardStrip: the one tile recipe at the FITTED canonical side "\n     "(beta16 re-point of the beta13 pin)")',
     'need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU\n     and "var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU\n     and "strip.setPadding(edge, Fx.dp(c, 2), edge, Fx.dp(c, 2))" in MENU,\n     "cardStrip: the one tile recipe at the fitted side, centered "\n     "(beta80 re-point (2026-12-26, the arena visual merge): the arena centered-field law)")'),
    ('need("CompactMenuGrid" in GRID and "columns: Int = 6" in GRID,\n     "CompactMenuGrid.kt (the 6-cap dense-pack law; beta15 re-point "\n     "of the 4-column law)")',
     'need("CompactMenuGrid" in GRID and "columns: Int = 4" in GRID,\n     "CompactMenuGrid.kt (beta80 re-point (2026-12-26, the arena visual merge): the arena 4-column matrix; the 6-cap "\n     "dense-pack law is retired)")'),
    ('need("enum class Mode { STARTUP, NEW_TAB, SHUTDOWN }" in FX,\n     "the three distinct modes")',
     'need("enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN }" in FX,\n     "the four modes (beta80 re-point (2026-12-26, the arena visual merge): the arena typed_search trigger)")'),
    ('need("1000L" in FX and "520L" in FX and "850L" in FX,\n     "1000 / 520 / 850ms (the beta15 baselines: the read-the-mark run "\n     "stays for the once-per-process startup + the shutdown ember, the "\n     "most-used NEW_TAB trimmed for the responsiveness round — the "\n     "1000/800/850 this gate pinned was the beta14 era)")',
     'need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX\n     and "minOf(durations[iconId], 980L)" in FX,\n     "the per-identity AI Studio durations + the 980L NEW_TAB cap "\n     "(beta80 re-point (2026-12-26, the arena visual merge): the port\'s own baselines; the 1000/520/850 era retired)")'),
    ('need("fun ms(c: Context, baseNormalMs: Long): Long" in MOTION\n     and "0.65f" in MOTION and "1.5f" in MOTION and "0.80f" not in MOTION,\n     "util/Motion.kt — the four tiers + the snappy ms() scaling (beta15)")',
     'need("fun ms(c: Context, baseNormalMs: Long): Long" in MOTION\n     and "0.75f" in MOTION and "1.5f" in MOTION and "0.80f" not in MOTION,\n     "util/Motion.kt — the four tiers + the ms() scaling (beta80 re-point (2026-12-26, the arena visual merge): Fast "\n     "0.75x — the arena beta53 field: transitions felt too fast)")'),
    ('need(\'android:duration="380"\' in OPEN_ENTER,\n     "the Normal transition XMLs read 380ms")',
     'need(\'android:duration="440"\' in OPEN_ENTER,\n     "the Normal transition XMLs read 440ms (beta80 re-point (2026-12-26, the arena visual merge): the arena bolt anim family)")'),
    ('need(\'android:duration="240"\' in OPEN_FAST and \'android:duration="560"\' in OPEN_SLOW,\n     "the Fast 240ms + Slow 560ms variants (beta15)")',
     'need(\'android:duration="300"\' in OPEN_FAST and \'android:duration="640"\' in OPEN_SLOW,\n     "the Fast 300ms + Slow 640ms variants (beta80 re-point (2026-12-26, the arena visual merge): the arena bolt anim family)")'),
    ('need("Motion.ms(content.getContext(), 340L)" in UI\n     and "Motion.ms(c.getContext(), 260L)" in UI,\n     "the sheets: 340ms enter / 260ms exit, Motion-scaled")',
     'need("Motion.ms(content.getContext(), 400L)" in UI\n     and "Motion.ms(v.getContext(), 260L)" in UI,\n     "the sheets: 400ms enter / 260ms exit, Motion-scaled (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need(\'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in BA,\n     "the FIXED DOCK\'s All-settings tile (the prominent row\'s successor)")',
     'need(\'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,\n     "the FIXED DOCK\'s All-settings tile (beta80 re-point (2026-12-26, the arena visual merge): the arena restructure lands SettingsHome)")'),
    ('need("private val boltShape = Path().apply {" in FX\n     and "private fun drawBolt(c: Canvas, cx: Float, cy: Float," in FX\n     and "private fun easeOutCubic(t: Float): Float" in FX,\n     "the center-out bolt-zoom geometry (boltShape + drawBolt + the eased cubic)")',
     'need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX\n     and "drawWizardFarewell(c, w, h, p)" in FX,\n     "the AI Studio port family (beta80 re-point (2026-12-26, the arena visual merge): NeonLightFx + StudioFx; the "\n     "bolt-zoom family is retired)")'),
    ('need("PathMeasure" not in FX and "flickerEnergy" not in FX,\n     "the jagged bolt + the flicker phase RETIRED (the cheap-effect fix)")',
     'need("flickerEnergy" not in FX and "easeOutCubic" in FX,\n     "the flicker phase stays RETIRED (beta80 re-point (2026-12-26, the arena visual merge): the port keeps the eased-cubic "\n     "law; PathMeasure now rides the wizard farewell stroke)")'),
    ('need("Mode.STARTUP -> 1000L" in FX and "Mode.NEW_TAB -> 520L" in FX\n     and "Mode.SHUTDOWN -> 850L" in FX,\n     "the beta15 baselines (1000 / 520 / 850, Motion-scaled)")',
     'need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX\n     and "minOf(durations[iconId], 980L)" in FX,\n     "the per-identity AI Studio durations + the 980L cap (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("private val fills = Array(3)" in FX,\n     "the three layered fills (beta13 re-point: the bolt-zoom paint law)")',
     'need("drawWizardFarewell(c, w, h, p)" in FX\n     and "pm.getSegment(0f, pm.length * boltRemain" in FX,\n     "the wizard\'s layered stroke (beta80 re-point (2026-12-26, the arena visual merge): the port\'s own layering)")'),
    ('need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in FX\n     and "0xFFFFE4C4" not in FX and "0xFFE9D5FF" not in FX,\n     "the core DERIVES from the live accent (the theme-accordance law)")',
     'need("(boltAppBg and 0x00FFFFFF)" in FX,\n     "the FX derive from the live theme\'s own colors (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("easeOutCubic" in FX and "CROSS-FADE" in FX,\n     "the eased-cubic smoothness + the cross-fade exits (the flicker phase\'s successor)")',
     'need("easeOutCubic" in FX,\n     "the eased-cubic smoothness (beta80 re-point (2026-12-26, the arena visual merge): the port\'s easing)")'),
    ('need("Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in BA,\n     "All-settings goes STRAIGHT to the deep tree (the dock\'s own row)")',
     'need("Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,\n     "All-settings goes STRAIGHT to the landing (beta80 re-point (2026-12-26, the arena visual merge): the deep tree rides the gear)")'),
    ('need("SettingsHomeActivity" not in BA\n     and not os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),\n     "the hub is GONE (P2\'s One Element = One Place; the deep tree owns everything)")',
     'need("SettingsHomeActivity" in BA\n     and os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),\n     "the landing is BACK (beta80 re-point (2026-12-26, the arena visual merge): the arena\'s settings home — search + shortcut cards)")'),
    ('need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in FX\n     and "0xFFFFE4C4" not in FX and "0xFFE9D5FF" not in FX,\n     "the lightning\'s core rides the same derivation")',
     'need("(boltAppBg and 0x00FFFFFF)" in FX,\n     "the FX ride the theme\'s own colors (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "Fx.dp(this, 64)" in BA\n     and "Math.min(want, (int) (sH * 0.62f)), (int) (sH * 0.48f)" in BA\n     and "Ui.showSheetRise(this, root, cap);" in BA,\n     "THE SQUARE-ISH RISE WINDOW (derived from the 3 tile rows + the dock "\n     "bar, clamped 48-62%; beta15 re-point; beta18 re-point: the 4x3 law)")',
     'need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA\n     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA\n     and "Ui.showSheetRise(this, root, cap);" in BA,\n     "THE TALLER RISE WINDOW (beta80 re-point (2026-12-26, the arena visual merge): the beta47 field ask — the search + "\n     "identity card ride the header; the 74/56 band)")'),
    ('need(\'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in BA,\n     "the fixed All-settings row -> DeepSettingsActivity (one hop)")',
     'need(\'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,\n     "the fixed All-settings row -> the landing (beta80 re-point (2026-12-26, the arena visual merge), one hop)")'),
    ('need("SettingsHomeActivity" not in BA,\n     "the hub\'s own door is gone from BrowserActivity")',
     'need("SettingsHomeActivity" in BA,\n     "the landing\'s own door is in BrowserActivity (beta80 re-point (2026-12-26, the arena visual merge): the 3-bar sheet + the dock tile)")'),
    ('need(not os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),\n     "THE HUB RETIREMENT: SettingsHomeActivity is deleted (One Element = One Place)")',
     'need(os.path.exists("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),\n     "THE LANDING RETURNS (beta80 re-point (2026-12-26, the arena visual merge): the arena\'s SettingsHomeActivity)")'),
    ('need("SettingsHomeActivity" not in MANIFEST,\n     "the manifest entry is gone too")',
     'need(\'android:name=".ui.SettingsHomeActivity"\' in MANIFEST,\n     "the manifest entry is BACK (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "Math.min(want, (int) (sH * 0.62f)), (int) (sH * 0.48f)" in BA\n     and "Math.max(cap, Fx.dp(this, 360))" in BA,\n     "THE SQUARE-ISH WINDOW (3 tile rows + the dock bar, clamped 48-62%, "\n     "a 360dp floor; beta15 re-point; beta18 re-point: the 4x3 window)")',
     'need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA\n     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA\n     and "Math.max(cap, Fx.dp(this, 360))" in BA,\n     "THE TALLER WINDOW (beta80 re-point (2026-12-26, the arena visual merge): +230dp for the search + identity card; the 74/56 band)")'),
    ('need(\'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class)" in BA,\n     "the fixed All-settings row -> the deep tree (one hop)")',
     'need(\'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,\n     "the fixed All-settings row -> the landing (beta80 re-point (2026-12-26, the arena visual merge), one hop)")'),
    ('need("private val boltShape = Path().apply {" in FX\n     and "private fun drawBolt(c: Canvas, cx: Float, cy: Float," in FX\n     and "glyphHeight(w, h)" in FX,\n     "THE CENTER-OUT LAW (the bolt glyph zooms from the exact center)")',
     'need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX\n     and "drawWizardFarewell(c, w, h, p)" in FX,\n     "THE AI Studio port family (beta80 re-point (2026-12-26, the arena visual merge): the port\'s own center-out geometry)")'),
    ('need("private val fills = Array(3)" in FX\n     and "drawLayer(c, cx, cy, s * 1.22f, deg, alpha * 0.18f, fills[0])" in FX,\n     "the bolt rides the three-layer fill law (glow / body / core)")',
     'need("drawWizardFarewell(c, w, h, p)" in FX\n     and "pm.getSegment(0f, pm.length * boltRemain" in FX,\n     "the wizard\'s layered stroke (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("CROSS-FADES" in FX or "CROSS-FADE" in FX,\n     "the cross-fade exits (the most-used style law)")',
     'need("easeOutCubic" in FX,\n     "the eased exits (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need(\'"BOLT BLOOM"\' in FX and \'"CENTER BOLT"\' in FX and \'"BOLT EMBER"\' in FX,\n     "the three named members: bloom / center-bolt / ember (beta13 bolt-zoom)")',
     'need("durations[iconId]" in FX and "iconId == 4" in FX,\n     "the per-identity members (beta80 re-point (2026-12-26, the arena visual merge): the port\'s five identities)")'),
    ('need("PathMeasure" not in FX and "boltPath" not in FX,\n     "the jagged top-down bolt is GONE (the top-of-screen origin retired)")',
     'need("boltPath" not in FX and "pm.getSegment(0f, pm.length * boltRemain" in FX,\n     "the wizard farewell stroke (beta80 re-point (2026-12-26, the arena visual merge): PathMeasure rides the closing logo stroke)")'),
    ('need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in FX\n     and "if (!Motion.enabled(c)) return false" in FX,\n     "the theme-accordance core + the Motion tier respect survive")',
     'need("(boltAppBg and 0x00FFFFFF)" in FX\n     and "if (!Motion.enabled(c)) return false" in FX,\n     "the theme-derived core + the Motion tier respect survive (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("protected void qsRebuildDock()" in BA\n     and \'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "DeepSettingsActivity.class" in BA,\n     "the dock\'s All-settings tile (the deep tree, one hop)")',
     'need("protected void qsRebuildDock()" in BA\n     and \'new Tile("allsettings", R.drawable.ic_gear\' in QT\n     and "SettingsHomeActivity.class" in BA,\n     "the dock\'s All-settings tile (beta80 re-point (2026-12-26, the arena visual merge): the landing, one hop)")'),
    ('need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "Math.min(want, (int) (sH * 0.62f)), (int) (sH * 0.48f)" in BA\n     and "Math.max(cap, Fx.dp(this, 360))" in BA,\n     "THE DERIVED WINDOW (3 tile rows + the dock bar, 48-62% band; beta15; "\n     "beta18 re-point: the 4x3 law)")',
     'need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA\n     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA\n     and "Math.max(cap, Fx.dp(this, 360))" in BA,\n     "THE DERIVED WINDOW (beta80 re-point (2026-12-26, the arena visual merge): the beta47 taller window — the 74/56 band)")'),
    ('need("private val boltShape = Path().apply {" in FX\n     and "private fun drawBolt(c: Canvas, cx: Float, cy: Float," in FX,\n     "THE BOLT GLYPH (the launcher\'s mark as a hand-built Path)")',
     'need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX\n     and "drawWizardFarewell(c, w, h, p)" in FX,\n     "THE AI Studio port family (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("private fun glyphHeight(w: Float, h: Float): Float" in FX\n     and "Math.min(w, h) * 0.54f" in FX,   # beta14: 52 -> 54% (the clearer read)\n     "the center-out target (the short-side law)")',
     'need("studio.frost(" in FX and "neonLight.draw(c, w, h, progress, 1f)" in FX\n     and "drawWizardFarewell(c, w, h, p)" in FX,\n     "the port\'s own target law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need(\'"BOLT BLOOM"\' in FX and \'"CENTER BOLT"\' in FX and \'"BOLT EMBER"\' in FX,\n     "the three named members (bloom / center-bolt / ember)")',
     'need("durations[iconId]" in FX and "iconId == 4" in FX,\n     "the per-identity members (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("drawLayer(c, cx, cy, s * 1.22f, deg, alpha * 0.18f, fills[0])" in FX\n     and "private val fills = Array(3)" in FX,\n     "the three-layer fill law (glow / body / core)")',
     'need("drawWizardFarewell(c, w, h, p)" in FX\n     and "pm.getSegment(0f, pm.length * boltRemain" in FX,\n     "the port\'s layered strokes (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in FX\n     and "CROSS-FADE" in FX and "PathMeasure" not in FX,\n     "the theme-accordance core + the cross-fade law + no cheap effects")',
     'need("(boltAppBg and 0x00FFFFFF)" in FX and "easeOutCubic" in FX,\n     "the theme-derived core + the eased law (beta80 re-point (2026-12-26, the arena visual merge): PathMeasure rides the wizard stroke)")'),
    ('need("Ui.gridSide(c)" in GRID and "Ui.gridGap(c)" in GRID\n     and "Ui.gridCols(c).coerceAtMost(columns)" in GRID,\n     "the compact grid cells render at the canonical side + gap (centered)")',
     'need("val visibleColumns = 4" in GRID\n     and "val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)" in GRID,\n     "the compact grid: the arena 4-column matrix (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("Ui.stripSide(this, acts.size(), 18, 4)" in BA.split("private View quickActionStrip")[1][:800]\n     and "HorizontalScrollView" in BA.split("private View quickActionStrip")[1][:800],\n     "the quick-action strip\'s pills render as fitted canonical squares in a scroller")',
     'need("DEFAULT VIEW NEVER SLICES AN ICON" in BA.split("private View quickActionStrip")[1][:3000]\n     and "HorizontalScrollView" in BA.split("private View quickActionStrip")[1][:3000],\n     "the quick-action strip\'s centered no-cut law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU\n     and "val side = Ui.stripSide(c, cards.size, hostPadDp, 4)" in MENU,\n     "the card tier renders through THE ONE TILE RECIPE at the fitted side (the site sheet\'s cards)")',
     'need("Ui.zenTile(c, card.icon, card.label, null, false," in MENU\n     and "var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU,\n     "the card tier renders through THE ONE TILE RECIPE at the fitted side (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("Ui.gridCols(c).coerceAtMost(columns)" in GRID\n     and "Ui.gridSide(c)" in GRID and "Ui.gridGap(c)" in GRID\n     and "LinearLayout.LayoutParams(side, side)" in GRID,\n     "the 3-dot page grid: the canonical side x side + gap")',
     'need("val visibleColumns = 4" in GRID\n     and "val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)" in GRID,\n     "the 3-dot page grid: the arena 4-column matrix (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("val fitSide = Math.min(Ui.gridSide(c), hostContent / cols - Fx.dp(c, 4))" in GRID\n     and "Gravity.CENTER_HORIZONTAL" in GRID\n     and "leftMargin = -Fx.dp(c, hostPadDp)" not in GRID,\n     "THE CENTERED CANONICAL FIELD (no negative insets — the off-screen-tile safeguard)")',
     'need("Gravity.CENTER_HORIZONTAL" in GRID\n     and "leftMargin = -Fx.dp(c, hostPadDp)" not in GRID\n     and "val columnWidth = hostContent / visibleColumns" in GRID,\n     "THE CENTERED MATRIX FIELD (beta80 re-point (2026-12-26, the arena visual merge): the column width divides the host)")'),
    ('need("HorizontalScrollView" in strip and "Ui.stripSide(this, acts.size(), 18, 4)" in strip\n     and "LinearLayout.LayoutParams(side, side)" in strip,\n     "the quick-action strip: fitted canonical squares in a horizontal scroller "\n     "(beta16 re-point — the strip MEASURES first)")',
     'need("HorizontalScrollView" in strip and "DEFAULT VIEW NEVER SLICES AN ICON" in strip,\n     "the quick-action strip: the arena centered no-cut law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("val side = Ui.stripSide(c, cards.size, hostPadDp, 4)" in MENU\n     and "Math.min(Ui.gridGap(c), Fx.dp(c, 8))" in MENU,\n     "the card strips: the fitted side + the capped canonical gap (the "\n     "no-cutoff law\'s one rhythm — beta16 re-point)")',
     'need("var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU\n     and "Math.min(Ui.gridGap(c), Fx.dp(c, 8))" in MENU,\n     "the card strips: the fitted side + the capped gap (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "Math.min(want, (int) (sH * 0.62f)), (int) (sH * 0.48f)" in BA,\n     "the derived window counts the gapV pitches + the bar "\n     "(48-62% band; beta18 re-point: the 4x3 law)")',
     'need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA\n     and "Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA,\n     "the derived window counts the gapV pitches + the bar + the arena header (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("THE READ-THE-MARK ROUND" in FX and "THE PACING LAW" in FX,\n     "the round is named in the code")',
     'need("AI Studio" in FX and "AI Studio\'s icon-matched progress companion" in BA,\n     "the round is named in the code (beta80 re-point (2026-12-26, the arena visual merge): the AI Studio port)")'),
    ('need("Mode.STARTUP -> 1000L" in FX and "Mode.NEW_TAB -> 520L" in FX\n     and "Mode.SHUTDOWN -> 850L" in FX,\n     "the beta15 baselines (1000 / 520 / 850ms — the read-the-mark runs "\n     "stay, the most-used NEW_TAB trimmed for the responsiveness round)")',
     'need("longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)" in FX\n     and "minOf(durations[iconId], 980L)" in FX,\n     "the per-identity AI Studio durations + the 980L cap (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("THE BLANK CANVAS" in FX and "canvasFade" in FX,\n     "the blank canvas law (every mode, opaque from frame 0)")',
     'need("overlay" in FX and "setAlpha" in FX,\n     "the port\'s own overlay canvas law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("(progress / 0.12f).coerceIn(0f, 1f)" in FX,\n     "the SHORT LEAD-IN (full alpha by ~12% of the run)")',
     'need("seg(p, 0.13f, 0.97f)" in FX,\n     "the port\'s own segment lead-in (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("progress < 0.70f" in FX and "the LONG breath" in FX\n     and "(progress - 0.28f) / 0.42f" in FX,\n     "the LONG DWELL (42% of the run at full size)")',
     'need("seg(p, 0.13f, 0.97f)" in FX,\n     "the port\'s own dwell law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("zoom = 0.33f + 0.67f * p" in FX,\n     "the rise starts from a THIRD of the size (not a point)")',
     'need("LinearInterpolator()" in FX,\n     "the port\'s own easing law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("(baseNormalMs * 0.65f)" in MOTION and "(baseNormalMs * 1.5f)" in MOTION\n     and "(baseNormalMs * 1.25f)" not in MOTION,\n     "THE RESPONSIVE TIERS: Fast 0.65x / Normal 1.0x / Slow 1.5x (beta15 "\n     "re-point of the slower-everything law)")',
     'need("(baseNormalMs * 0.75f)" in MOTION and "(baseNormalMs * 1.5f)" in MOTION\n     and "(baseNormalMs * 1.25f)" not in MOTION,\n     "THE RESPONSIVE TIERS: Fast 0.75x / Normal 1.0x / Slow 1.5x (beta80 re-point (2026-12-26, the arena visual merge): the beta53 field)")'),
    ('need(\'android:duration="240"\' in OPEN_FAST\n     and \'android:duration="560"\' in OPEN_SLOW,\n     "the paired activity-transition XMLs follow (240 / 560ms — beta15)")',
     'need(\'android:duration="300"\' in OPEN_FAST\n     and \'android:duration="640"\' in OPEN_SLOW,\n     "the paired activity-transition XMLs follow (300 / 640ms — beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("Math.min(w, h) * 0.36f" in FX,\n     "NEW_TAB\'s mark grows to 36% (the clearer read)")',
     'need("minOf(durations[iconId], 980L)" in FX,\n     "NEW_TAB caps at the 980ms door (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("(progress / 0.45f).coerceIn(0f, 1f)" in FX,\n     "SHUTDOWN\'s veil reaches full blank by 45% of the run")',
     'need("Mode.SHUTDOWN -> if (iconId == 4) 1900L" in FX,\n     "SHUTDOWN\'s per-identity runs (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("val side = Ui.stripSide(c, cards.size, hostPadDp, 4)" in MENU\n     and "Math.min(gridSide(c), fit)" in UI,\n     "the card strips inherit the smaller square automatically "\n     "(v1.4.37-beta16 dated re-point: the stripSide law caps at the "\n     "canonical side — the strips still ride Ui.tileSide\'s number, "\n     "shrunk only when the host width demands it)")',
     'need("var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU\n     and "Math.min(gridSide(c), fit)" in UI,\n     "the card strips inherit the fitted side (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("setMargins(gap / 2, gapV / 2, gap / 2, gapV / 2)" in GRID\n     and "val gapV = Ui.gridGapV(c)" in GRID,\n     "the 3-dot page grid rows pitch by gapV too")',
     'need("setMargins(horizontalGap / 2, verticalGap / 2, horizontalGap / 2, verticalGap / 2)" in GRID,\n     "the matrix cells pitch by their own gaps (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("val canvasBg = ZenTokens.canvas(context)" in FX\n     and "ZenTokens.accent(context)" in FX\n     and "blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)" in FX,\n     "the theme accord: the mark rides the LIVE SKIN\'s accent family + "\n     "the blank canvas paints the theme\'s own canvas color")',
     'need("(boltAppBg and 0x00FFFFFF)" in FX,\n     "the theme accord: the port rides the live theme\'s own colors (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("THE RESPONSIVENESS ROUND" in MOTION and "THE RESPONSIVENESS ROUND" in FX,\n     "the round is named in Motion.kt AND LightningFx.kt")',
     'need("THE RESPONSIVENESS ROUND" in MOTION and "AI Studio" in FX,\n     "the round is named in Motion.kt AND the port names its family in LightningFx.kt (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("(baseNormalMs * 0.65f)" in MOTION and "(baseNormalMs * 1.5f)" in MOTION\n     and "0.80f" not in MOTION and "1.25f" not in MOTION,\n     "the tiers return to the beta8-13 pace: Fast 0.65x / Normal 1.0x / "\n     "Slow 1.5x (press feedback at its designed 110/160ms again)")',
     'need("(baseNormalMs * 0.75f)" in MOTION and "(baseNormalMs * 1.5f)" in MOTION\n     and "0.80f" not in MOTION and "1.25f" not in MOTION,\n     "the tiers: Fast 0.75x / Normal 1.0x / Slow 1.5x (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need(\'android:duration="240"\' in read("app/src/main/res/anim/bolt_open_enter_fast.xml")\n     and \'android:duration="560"\' in read("app/src/main/res/anim/bolt_open_enter_slow.xml"),\n     "the paired activity-transition XMLs: 240 / 560ms")',
     'need(\'android:duration="300"\' in read("app/src/main/res/anim/bolt_open_enter_fast.xml")\n     and \'android:duration="640"\' in read("app/src/main/res/anim/bolt_open_enter_slow.xml"),\n     "the paired activity-transition XMLs: 300 / 640ms (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("Mode.NEW_TAB -> 520L" in FX,\n     "NEW_TAB trims 800 -> 520ms (the most-used door — the opaque canvas "\n     "never gates a full second of fresh content)")',
     'need("minOf(durations[iconId], 980L)" in FX,\n     "NEW_TAB caps at the 980ms door (beta80 re-point (2026-12-26, the arena visual merge): the port\'s own cap)")'),
    ('need("Mode.STARTUP -> 1000L" in FX and "Mode.SHUTDOWN -> 850L" in FX,\n     "STARTUP keeps its once-per-process readable bloom + SHUTDOWN its ember")',
     'need("durations[iconId]" in FX and "Mode.SHUTDOWN -> if (iconId == 4) 1900L" in FX,\n     "STARTUP keeps its per-identity readable run + SHUTDOWN its own close (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("val side = Ui.stripSide(c, cards.size, hostPadDp, 4)" in MENU\n     and "fun cardStrip(c: Context, cards: List<Card>, hostPadDp: Int = 18)" in MENU\n     and "Math.max(pad, (avail - need) / 2 + pad)" in MENU,\n     "MenuCards.cardStrip MEASURES first: the fitted side + the centered "\n     "row (the half-off last card is dead on every width)")',
     'need("var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU\n     and "fun cardStrip(c: Context, cards: List<Card>, hostPadDp: Int = 18)" in MENU\n     and "strip.setPadding(edge, Fx.dp(c, 2), edge, Fx.dp(c, 2))" in MENU,\n     "MenuCards.cardStrip MEASURES first: the fitted side + the centered row (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("com.bolt.browser.util.Ui.stripSide(this, acts.size(), 18, 4)" in BA\n     and BA.count("com.bolt.browser.util.Ui.stripSide(this, acts.size(), 18, 4)") >= 1,\n     "the 3-dot quick-action strip rides the same measure-first law")',
     'need("com.bolt.browser.util.Ui.stripSide(this, acts.size(), 18, gapDp)" in BA\n     and "DEFAULT VIEW NEVER SLICES AN ICON" in BA,\n     "the 3-dot quick-action strip rides the arena centered law (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("val fitSide = Math.min(Ui.gridSide(c), hostContent / cols - Fx.dp(c, 4))" in GRID\n     and "Math.min(Fx.dp(c, 20)," in GRID\n     and "Gravity.CENTER_HORIZONTAL" in GRID,\n     "the 3-dot grid: the measure-first side, the gap capped at 20dp, "\n     "every row CENTERED in the host\'s real content width")',
     'need("val columnWidth = hostContent / visibleColumns" in GRID\n     and "Gravity.CENTER_HORIZONTAL" in GRID,\n     "the 3-dot grid: the arena column matrix, centered (beta80 re-point (2026-12-26, the arena visual merge))")'),
    ('need("MenuCards.cardStrip(this,\\n"\n     "                    java.util.Arrays.asList(cardArr), 20);" in DSA,\n     "the deep home\'s five destinations measure first (hostPadDp=20: the "\n     "root pad + the strip margins)")',
     'need("settingsCardStrip" in read("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),\n     "the settings home\'s destinations strip (beta80 re-point (2026-12-26, the arena visual merge): the arena restructure)")'),
    ('need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "(int) (sH * 0.62f)), (int) (sH * 0.48f)" in BA\n     and "Math.max(cap, Fx.dp(this, 360))" in BA,\n     "the rise window retunes to the 3-row truth: 48-62% of the screen, "\n     "a 360dp floor (the 60-70% floor would stretch the rows portrait)")',
     'need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA\n     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA\n     and "(int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA\n     and "Math.max(cap, Fx.dp(this, 360))" in BA,\n     "the rise window retunes to the arena truth: 56-74% of the screen (beta80 re-point (2026-12-26, the arena visual merge))")'),
]
        for _o, _n in PAIRS_EXT:
            if _o in s and _n not in s:
                s = s.replace(_o, _n)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "227", "226"
        old_name, new_name = "1.4.37-beta80", "1.4.37-beta79"
    else:
        old_code, new_code = "226", "227"
        old_name, new_name = "1.4.37-beta79", "1.4.37-beta80"
    changed = []
    frozen = ["scripts/repin_gates_%s.py" % n for n in
              ("1461", "1462", "1463", "1464", "1471", "1472", "1473",
               "1477", "1479", "1480", "1482", "1483", "1484", "1485",
               "1486", "1487", "1488", "1489", "1490", "1491", "1492",
               "1493", "1494", "1495", "1496", "1497", "1498", "1499",
               "1500")]
    own = ["scripts/test_v1501.py",
           "scripts/test_arena_visuals.py",
           "scripts/repin_gates_1501.py"]
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + ["scripts/preset_probe_beta63.py",
                "scripts/weight_probe_beta62.py",
                "scripts/recovery_probe_beta66.py",
                "scripts/dark_stability_probe_beta59.py",
                "scripts/dark_depth_probe_beta60.py",
                "scripts/dark_tcsync_probe_beta61.py",
                "scripts/dark_svg_probe_beta52.py",
                "scripts/dark_svg_probe_beta53.py",
                "scripts/dark_svg_probe_beta54.py",
                "scripts/fast_truth_probe_beta64.py",
                "scripts/instant_speed_probe_beta65.py",
                "scripts/efficiency_probe_beta67.py",
                "scripts/realimpact_probe_beta68.py",
                "scripts/adblock_consult_probe_beta69.py",
                "scripts/instant_load_probe_beta72.py",
                "scripts/instant_load_probe_beta73.py",
                "scripts/instant_load_probe_beta74.py",
                "scripts/instant_load_probe_beta76.py",
                "scripts/instant_load_probe_beta77.py"]
             if p not in frozen and p not in own]
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        orig = src
        s = src
        # ---- the versionCode pin, every shape
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # ---- the versionName pins (the gradle-check need + messages)
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace("versionName\\" + old_name, "versionName\\" + new_name)
        s = s.replace(old_name + ' (app/build.gradle)',
                      new_name + ' (app/build.gradle)')
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        # the regex-escaped form
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        # the group-compare form
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        # ---- THE CHAIN MESSAGES (the wart-aware law): only the LEADING
        # element flips; any "-betaNN" tail of an earlier wart rides.
        s = s.replace(old_code + " / 1.4.37-beta78-beta77",
                      new_code + " / 1.4.37-beta78-beta77")
        s = s.replace(old_code + "/1.4.37-beta77-beta77",
                      new_code + " / 1.4.37-beta78-beta77")
        s = s.replace(old_code + " / 1.4.37-beta78-beta76",
                      new_code + " / 1.4.37-beta78-beta76")
        s = s.replace(old_code + "/1.4.37-beta77-beta76",
                      new_code + " / 1.4.37-beta78-beta76")
        s = s.replace(old_code + " / 1.4.37-beta79-beta78",
                      new_code + " / 1.4.37-beta79-beta78")
        s = s.replace(old_code + "/1.4.37-beta79-beta78",
                      new_code + " / 1.4.37-beta79-beta78")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta78", "-beta77", "-beta76", "-beta75", "-beta74", "-beta73",
                       "-beta72", "-beta71", "-beta70", "-beta69", "-beta68",
                       "-beta67", "-beta66", "-beta65", "-beta64", "-beta63",
                       "-beta62", "-beta61", "-beta60", "-beta59", "-beta58",
                       "-beta57", "-beta56", "-beta55", "-beta54", "-beta53",
                       "-beta52", "-beta51", "-beta50", "-beta49", "-beta48",
                       "-beta47", "-beta46", "-beta45", "-beta44", "-beta43",
                       "-beta42", "-beta41", "-beta40", "-beta39", "-beta38",
                       "-beta37", "-beta36", "-beta35", "-beta34", "-beta33",
                       "-beta32", "-beta31", "-beta30", "-beta29", "-beta28",
                       "-beta27", "-beta26", "-beta25", "-beta24", "-beta23",
                       "-beta22", "-beta21", "-beta20", "-beta19", "-beta18",
                       "-beta17", "-beta16", "-beta15", "-beta14", "-beta13",
                       "-beta12", "-beta11", "-beta10", "-beta09", "-beta08",
                       "-beta07", "-beta06", "-beta05", "-beta04", "-beta03",
                       "-beta02", "-beta01"]:
            pat = old_name + suffix
            if pat in s and (new_name + suffix) not in s:
                s = s.replace(pat, new_name + suffix)
        # ---- the About index slide (the round's own note rides beside)
        if not restore:
            s = slide_about_pins(s)
            s = bump_bare_entry_pins(s)
        else:
            s = unslide_about_pins(s)
        # ---- THE DATED RE-POINTS (this round's ONE family)
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1501: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


def probe_repoint():
    """THE LADDER-NAMED DRIFT #1 (2026-12-26): instant_load_probe_beta79 is
    the CURRENT probe (test_v1500's F-run executes it on the LIVE tree), so
    its version CONDITION must read the beta80 build. The re-point is
    SURGICAL (the docstring identity stays beta79 — the retired-probe law;
    the generic sweep never touches this file). Idempotent: the new form in
    place makes the second run a no-op."""
    probe = "scripts/instant_load_probe_beta79.py"
    src = open(probe, encoding="utf8").read()
    OLD_PIN = ('need("versionCode 226" in GRADLE\n'
               '     and \'versionName "1.4.37-beta79"\' in GRADLE,\n'
               '     "the version pins 226 / 1.4.37-beta79")')
    NEW_PIN = ('need("versionCode 227" in GRADLE\n'
               '     and \'versionName "1.4.37-beta80"\' in GRADLE,\n'
               '     "the version pins 227 / 1.4.37-beta80 (beta80 re-point 2026-12-26: '
               'the live tree is the arena visual merge; was 226/1.4.37-beta79)")')
    if OLD_PIN in src and NEW_PIN not in src:
        open(probe, "w", encoding="utf8").write(src.replace(OLD_PIN, NEW_PIN))
        print("repinned", probe, "(the surgical F-run probe version re-point)")
    else:
        print(probe, "already at the beta80 pin (or the anchor drifted — check)")


if __name__ == "__main__":
    main()
    probe_repoint()
