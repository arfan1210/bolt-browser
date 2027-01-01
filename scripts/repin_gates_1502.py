#!/usr/bin/env python3
"""repin_gates_1502.py — THE STANDING SWEEP for the v1.4.37-beta81 build:
(a) re-points every gate file's version pins from 227/1.4.37-beta80 to
228/1.4.37-beta81 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta81 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the standing
convention): THE SHIELD-SHEET DRIFT — test_v1439's D-section pinned the
beta19-era shield sheet ("This site — " + host rides the sheet, the binary
master switch); beta81 replaced the switch with the 5-stop slider and
retired the this-site row to the site menu, so the pin re-points onto the
beta81 shape with a dated note.
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the frozen
predecessor sweeps — 1421..1501 — nor this round's OWN new files:
test_v1502, instant_load_probe_beta81, repin_gates_1502). The
instant_load_probe_beta79 version pin is re-pointed SURGICALLY below (the
retired-probe law: the docstring identity stays beta79; the pin reads the
live build).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta81 re-point (2026-12-26): every About-changelog pin "
        "slid one slot down (beta81 landed at [0])")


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
        # THE LADDER-NAMED DRIFT (2026-12-26, the beta81 shield-slider
        # round): test_v1439's D-section pinned the beta19-era shield sheet
        # (the binary master switch + the "This site" row). beta81 replaced
        # the switch with the 5-stop slider and retired the this-site row
        # to the site menu's own door.
        ("""need("protected void showShieldSettings()" in BA
     and '"Block ads and trackers"' in BA
     and '"Filter lists"' in BA
     and '"Block elements"' in BA
     and '"This site — " + host' in BA,
     "the shield sheet: the master switch + the all-time counter, the "
     "per-page log, this site, filter lists, the element blocker")""",
         """need("protected void showShieldSettings()" in BA
     and '"Block ads and trackers"' in BA
     and '"Filter lists"' in BA
     and '"Block elements"' in BA
     and '"This site — " + host' not in BA
     and "shieldSliderHeader(all, saved)" in BA,
     "the shield sheet: the 5-stop slider + the all-time counter, the "
     "per-page log, filter lists, the element blocker (beta81 re-point "
     "2026-12-26: the master switch became the shield slider; the "
     "this-site row retired to the site menu's own door)")"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "228", "227"
        old_name, new_name = "1.4.37-beta81", "1.4.37-beta80"
    else:
        old_code, new_code = "227", "228"
        old_name, new_name = "1.4.37-beta80", "1.4.37-beta81"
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
               "1497", "1498", "1499", "1500", "1501")]
    own = ["scripts/test_v1502.py",
           "scripts/instant_load_probe_beta81.py",
           "scripts/repin_gates_1502.py"]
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
        s = s.replace(old_code + " / 1.4.37-beta80-beta79",
                      new_code + " / 1.4.37-beta80-beta79")
        s = s.replace(old_code + "/1.4.37-beta80-beta79",
                      new_code + " / 1.4.37-beta80-beta79")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta79", "-beta78", "-beta77", "-beta76", "-beta75",
                       "-beta74", "-beta73", "-beta72", "-beta71", "-beta70",
                       "-beta69", "-beta68", "-beta67", "-beta66", "-beta65",
                       "-beta64", "-beta63", "-beta62", "-beta61", "-beta60",
                       "-beta59", "-beta58", "-beta57", "-beta56", "-beta55",
                       "-beta54", "-beta53", "-beta52", "-beta51", "-beta50",
                       "-beta49", "-beta48", "-beta47", "-beta46", "-beta45",
                       "-beta44", "-beta43", "-beta42", "-beta41", "-beta40",
                       "-beta39", "-beta38", "-beta37", "-beta36", "-beta35",
                       "-beta34", "-beta33", "-beta32", "-beta31", "-beta30",
                       "-beta29", "-beta28", "-beta27", "-beta26", "-beta25"]:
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
    print("repin_gates_1502: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


def probe_repoint():
    """THE SURGICAL PROBE VERSION RE-POINT (the standing law): the
    CURRENT probe riding the previous gate's F-run (instant_load_probe_beta79,
    executed by test_v1500 on the LIVE tree) must read the beta81 build.
    The docstring identity stays beta79 (the retired-probe law; the generic
    sweep never touches this file). Idempotent."""
    probe = "scripts/instant_load_probe_beta79.py"
    src = open(probe, encoding="utf8").read()
    OLD_PIN = ('need("versionCode 227" in GRADLE\n'
               '     and \'versionName "1.4.37-beta80"\' in GRADLE,\n'
               '     "the version pins 227 / 1.4.37-beta80 (beta80 re-point 2026-12-26: '
               'the live tree is the arena visual merge; was 226/1.4.37-beta79)")')
    NEW_PIN = ('need("versionCode 228" in GRADLE\n'
               '     and \'versionName "1.4.37-beta81"\' in GRADLE,\n'
               '     "the version pins 228 / 1.4.37-beta81 (beta81 re-point 2026-12-26: '
               'the live tree is the shield-slider round; was 227/1.4.37-beta80)")')
    if OLD_PIN in src and NEW_PIN not in src:
        open(probe, "w", encoding="utf8").write(src.replace(OLD_PIN, NEW_PIN))
        print("repinned", probe, "(the surgical F-run probe version re-point)")
    else:
        print(probe, "already at the beta81 pin (or the anchor drifted — check)")


if __name__ == "__main__":
    main()
    probe_repoint()
