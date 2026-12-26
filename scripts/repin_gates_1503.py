#!/usr/bin/env python3
"""repin_gates_1503.py — THE STANDING SWEEP for the v1.4.37-beta82 build:
(2026-12-27, beta84 STATUS NOTE — the stale-docstring cleanup: the
About-changelog pins this sweep slid now ride the trimmed 38-item array's
[11..21] era zone via repin_gates_1505's trim re-point, and every live
F-run rung now rides instant_load_probe_beta84. The descriptions below
are THIS sweep's own round history, not the current tree state.)
(a) re-points every gate file's version pins from 228/1.4.37-beta81 to
229/1.4.37-beta82 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta82 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the standing
convention): THE BETA81 SLIDER DRIFT — test_v1502 pinned the beta81
skinny SeekBar slider (the SeekBar itself, the snap-on-stop, the floating
level TextView above it, the accent_* track+thumb tint, the a11y line);
beta82 replaced the slider with ShieldLevelControl (the segmented pill,
programmatic) so the pin re-points onto the pill shapes with a dated
note, and its F-run probe invocation re-points to
instant_load_probe_beta82 (the beta81 probe RETIRES behind it — the
standing convention; the file stays as the round's own history).
The test_v1439 shield-sheet re-point rode P3's own push (the drift the
ladder's local run caught in-round).
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the frozen
predecessor sweeps — 1421..1502 — nor this round's OWN new files:
test_v1503, instant_load_probe_beta82, repin_gates_1503).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta82 re-point (2026-12-26): every About-changelog pin "
        "slid one slot down (beta82 landed at [0])")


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


def unslide_bare_entry_pins(src):
    bare = re.compile(r"entries\[(\d+)\](?!\.startswith)")
    out = []
    for line in src.split("\n"):
        if not bare.search(line) or ".startswith" in line:
            out.append(line)
            continue
        new_line = re.sub(r"entries\[(\d+)\]",
                          lambda m: "entries[%d]" % (int(m.group(1)) - 1),
                          line)
        new_line = new_line.replace(" # " + NOTE, "")
        out.append(new_line)
    return "\n".join(out)


def dated_repoints(s):
    """THE DATED RE-POINTS (the standing drift-repair convention). Each
    edit asserts itself against the pristine prior-round pin forms only
    (a second run finds the new forms already in place and skips)."""
    pairs = [
        # THE LADDER-NAMED DRIFT (2026-12-26, the beta82 segmented-pill
        # round): test_v1502's A-section pinned the beta81 SeekBar slider.
        # beta82 replaced it with ShieldLevelControl (the segmented pill).
        ('print("A. THE SLIDER ARRIVAL (the 5-stop control replaces the switch)")\n'
         'need("protected View shieldSliderHeader(long all, String saved)" in BA\n'
         '     and \'showSheetMenu("Shield", shieldSliderHeader(all, saved), null, rows)\' in BA,\n'
         '     "the sheet-header slot carries the slider (title -> slider -> rows)")\n'
         'need("sb.setMax(4);" in BA\n'
         '     and "final android.widget.SeekBar sb = new android.widget.SeekBar(this);" in BA,\n'
         '     "the SeekBar(max=4) — the discrete 5 stops (0..4)")\n'
         'need("""int d = Math.max(0, Math.min(4, Math.round(s.getProgress())));\n'
         '                s.setProgress(d);""" in BA\n'
         '     and "Math.round(progress))" in BA,\n'
         '     "THE SNAP: the rounded detent on change + the exact-detent re-set on stop")\n'
         'need(BA.find("box.addView(level);") < BA.find("box.addView(sb, slp);")\n'
         '     < BA.find("box.addView(sub);"),\n'
         '     "THE LEVEL NAME rides ABOVE the slider (title -> LEVEL -> seekbar -> sub), live")\n'
         'need(("getColor(R.color.accent_mono), getColor(R.color.accent_green)," in BA\n'
         '      and "getColor(R.color.accent), getColor(R.color.accent_orange)," in BA\n'
         '      and "getColor(R.color.accent_pink)" in BA\n'
         '      and "setProgressTintList(android.content.res.ColorStateList.valueOf(c));" in BA\n'
         '      and "setThumbTintList(android.content.res.ColorStateList.valueOf(c));" in BA),\n'
         '     "THE ESCALATING TINT: Off grey / Fast green / Balanced blue / Strong "\n'
         '     "amber / Ultra magenta — the palette\'s own accent_* family on track+thumb")\n'
         'need("performHapticFeedback(android.view.HapticFeedbackConstants.CLOCK_TICK)" in BA,\n'
         '     "the CLOCK_TICK haptic per detent crossing")\n'
         'need(\'s.setContentDescription("Block strength " + nm);\' in BA,\n'
         '     "the contentDescription announces the level")\n'
         'need("final boolean masterAtOpen = prefs.adblockEnabled();" in BA\n'
         '     and "final int start = masterAtOpen ? detentOfPreset(preset) : 0;" in BA\n'
         '     and \'if ("custom".equals(p)) return 3;\' in BA\n'
         '     and \'"Custom" : names[d]\' in BA,\n'
         '     "THE INITIAL POSITION: adblock off -> 0; else preset -> 1..4; custom "\n'
         '     "rides the strong slot with the honest Custom label")\n'
         'need("blocked all time" in BA.split("shieldSliderHeader(long all, String saved)")[1][:2600]\n'
         '     and "saved (estimate)" in BA.split("shieldSliderHeader(long all, String saved)")[1][:2600],\n'
         '     "the all-time counter + the saved estimate still ride the sheet (the "\n'
         '     "beta19 counter law, under the slider now)")',
         # the new, beta82 pill shapes (the probe/gate language of this round)
         'print("A. THE PILL ARRIVAL (beta82 re-point 2026-12-26: the slider became '
         'ShieldLevelControl)")\n'
         'KT = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/'
         'ShieldLevelControl.kt"), encoding="utf8", errors="replace").read() if '
         'os.path.exists(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/'
         'ShieldLevelControl.kt")) else ""\n'
         'need("protected View shieldPillHeader(long all, String saved)" in BA\n'
         '     and \'showSheetMenu("Shield", shieldPillHeader(all, saved), null, rows);\' in BA\n'
         '     and "shieldSliderHeader" not in BA,\n'
         '     "the sheet-header slot carries the SEGMENTED PILL (the beta81 '
         'slider\'s final shape — the SeekBar + the floating level label are GONE)")\n'
         'need("class ShieldLevelControl(" in KT and "package com.bolt.browser.util" in KT,\n'
         '     "ShieldLevelControl.kt rides util (programmatic — never Compose, never '
         'menu XML)")\n'
         'need(\'val NAMES = arrayOf("Off", "Fast", "Balanced", "Strong", "Ultra")\' in KT\n'
         '     and \'prefs.setFilterPreset(new String[]{"", "fast", "balanced", '
         '"strong", "ultra"}[d]);\' in BA,\n'
         '     "the five stops ARE Bolt\'s own presets (0..4 — renamed nothing)")\n'
         'need("Math.round((x - pad) / segW)" in KT\n'
         '     and "Math.max(0, Math.min(4, r))" in KT,\n'
         '     "THE SNAP: the nearest detent (round), clamped to the board")\n'
         'need("Motion.ms(context, 180L)" in KT and "DecelerateInterpolator()" in KT,\n'
         '     "the 180ms decelerate pill anim SCALED by the Motion pref (the Off '
         'tier snaps)")\n'
         'need("if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)" in KT\n'
         '     and "prefs.haptics(), start);" in BA,\n'
         '     "the CLOCK_TICK haptic per detent crossing, GATED on the haptics pref '
         '(beta82)")\n'
         'need(\'contentDescription = "Block strength " + NAMES\' in KT,\n'
         '     "the contentDescription announces the level (the a11y law, kept)")\n'
         'need("0xFF111316.toInt()" in KT and "0xFFF1F3F6.toInt()" in KT\n'
         '      and "0xFF34D399.toInt()" in KT and "0xFFF59E0B.toInt()" in KT,\n'
         '     "THE THEME-AWARE PALETTE: the dark set the spec drew + the light '
         'equivalents (beta82)")\n'
         'need(BA.count("applyShieldDetent(d);") == 1\n'
         '     and BA.find("applyShieldDetent(d);") > BA.find("pill.setSelectListener(d -> {"),\n'
         '     "THE COMMIT-ONLY LAW (beta82): the preset callback fires on '
         'release/tap — never a drag frame")\n'
         'need("final boolean masterAtOpen = prefs.adblockEnabled();" in BA\n'
         '     and "final int start = masterAtOpen ? detentOfPreset(preset) : 0;" in BA\n'
         '     and \'if ("custom".equals(p)) return 3;\' in BA\n'
         '     and \'"Custom" : names[d]\' in BA,\n'
         '     "THE INITIAL POSITION: adblock off -> 0; else preset -> 1..4; custom "\n'
         '     "rides the strong slot with the honest Custom label")\n'
         'need("blocked all time" in BA.split("protected View shieldPillHeader")[1][:3400]\n'
         '     and "saved (estimate)" in BA.split("protected View shieldPillHeader")[1][:3400],\n'
         '     "the all-time counter + the saved estimate still ride the sheet (the "\n'
         '     "beta19 counter law, under the pill now)")'),
        # the F-run probe invocation re-point (the retired-probe law)
        ('r = subprocess.run([sys.executable,\n'
         '                    os.path.join(ROOT, "scripts/instant_load_probe_beta81.py")],\n'
         '                   capture_output=True, text=True)\n'
         'need(r.returncode == 0,\n'
         '     "the probe is GREEN on this tree (instant_load_probe_beta81 — the "\n'
         '     "RED-on-pristine-beta80 instrument)")',
         'r = subprocess.run([sys.executable,\n'
         '                    os.path.join(ROOT, "scripts/instant_load_probe_beta82.py")],\n'
         '                   capture_output=True, text=True)\n'
         'need(r.returncode == 0,\n'
         '     "the probe is GREEN on this tree (instant_load_probe_beta82 — the "\n'
         '     "RED-on-pristine-beta81 instrument; the beta81 probe RETIRES behind "\n'
         '     "it, the standing convention)")'),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "229", "228"
        old_name, new_name = "1.4.37-beta82", "1.4.37-beta81"
    else:
        old_code, new_code = "228", "229"
        old_name, new_name = "1.4.37-beta81", "1.4.37-beta82"
    changed = []
    frozen = ["scripts/repin_gates_%s.py" % n for n in
              ("1421", "1423", "1424", "1425", "1426", "1427", "1428",
               "1429", "1430", "1431", "1432", "1433", "1434", "1435",
               "1436", "1437", "1437b", "1437c", "1437d", "1437e", "1437f",
               "1437g", "1437h", "1437i", "1437j", "1437k", "1437l", "1437m",
               "1437n", "1437o", "1437p", "1437q", "1437r", "1438", "1439",
               "1440", "1441", "1442", "1443", "1444", "1445", "1446",
               "1447", "1448", "1449", "1450", "1451", "1452", "1453",
               "1454", "1455", "1456", "1457", "1458", "1459", "1460",
               "1461", "1462", "1463", "1464", "1465", "1466", "1467",
               "1468", "1469", "1470", "1471", "1472", "1473", "1474",
               "1475", "1476", "1477", "1478", "1479", "1480", "1482",
               "1483", "1484", "1485", "1486", "1487", "1488", "1489",
               "1490", "1491", "1492", "1493", "1494", "1495", "1496",
               "1497", "1498", "1499", "1500", "1501", "1502")]
    own = ["scripts/test_v1503.py",
           "scripts/instant_load_probe_beta82.py",
           "scripts/repin_gates_1503.py"]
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
                "scripts/instant_load_probe_beta77.py",
                "scripts/instant_load_probe_beta78.py",
                "scripts/instant_load_probe_beta79.py"]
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
        s = s.replace(old_code + " / 1.4.37-beta81-beta80",
                      new_code + " / 1.4.37-beta81-beta80")
        s = s.replace(old_code + "/1.4.37-beta81-beta80",
                      new_code + " / 1.4.37-beta81-beta80")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta80", "-beta79", "-beta78", "-beta77", "-beta76",
                       "-beta75", "-beta74", "-beta73", "-beta72", "-beta71",
                       "-beta70", "-beta69", "-beta68", "-beta67", "-beta66",
                       "-beta65", "-beta64", "-beta63", "-beta62", "-beta61",
                       "-beta60", "-beta59", "-beta58", "-beta57", "-beta56",
                       "-beta55", "-beta54", "-beta53", "-beta52", "-beta51",
                       "-beta50", "-beta49", "-beta48", "-beta47", "-beta46",
                       "-beta45", "-beta44", "-beta43", "-beta42", "-beta41",
                       "-beta40", "-beta39", "-beta38", "-beta37", "-beta36",
                       "-beta35", "-beta34", "-beta33", "-beta32", "-beta31",
                       "-beta30", "-beta29", "-beta28", "-beta27", "-beta26",
                       "-beta25"]:
            pat = old_name + suffix
            if pat in s and (new_name + suffix) not in s:
                s = s.replace(pat, new_name + suffix)
        # ---- the About index slide (the round's own note rides beside)
        if not restore:
            s = slide_about_pins(s)
            s = bump_bare_entry_pins(s)
        else:
            s = unslide_about_pins(s)
            s = unslide_bare_entry_pins(s)
        # ---- THE DATED RE-POINTS (this round's ONE family)
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1503: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
