#!/usr/bin/env python3
"""repin_gates_1484.py — THE STANDING SWEEP for the v1.4.37-beta63 build:
(a) re-points every gate file's version pins from 209/1.4.37-beta62 to
210/1.4.37-beta63 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips; any "beta62-beta60" double created by an
earlier round's wart law rides untouched mid-chain), and slides every
About-changelog INDEX pin one slot down (the beta63 entry landed at [0]);
(b) THE DATED RE-POINTS (the beta63 preset-round shapes): beta62's
performance profile retired INTO the preset — test_v1451's budget pin and
test_v1483's budget/hzpro/switch/state-word pins re-point to the preset
forms (the walk byte-identical; only its bar moved into the preset's
table; the hzpro job keys to the derivation; the profileRow pins become
the picker pins; profile=1 becomes preset=<name>), and weight_probe_
beta62's four profile legs re-point to the preset legs. Follows the 1444
law: the IDEMPOTENCE GUARD (a line noted by THIS sweep never slides
again), longest suffix FIRST, the digit-lookahead guard, and the sweep
never touches itself (nor the frozen predecessor sweeps — 1461/1462/
1463/1464/1471/1472/1473/1477/1479/1480/1482/1483 — nor this round's OWN
new files: test_v1484, preset_probe_beta63).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta63 re-point (2026-12-22): every About-changelog pin "
        "slid one slot down (beta63 landed at [0])")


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
    """THE DATED RE-POINTS (the beta63 preset-round shapes). Each edit
    asserts itself against the pristine beta62-era pin forms only (a
    second run finds the new forms already in place and skips)."""
    # 1. the budget walk's bar moved into the preset's table (the walk
    #    byte-identical): test_v1451 + test_v1483 (double-quote need form)
    pairs = [
        ('need("sPerfProfile ? 32_000 : 96_000" in FE,',
         'need("presetSheetBudget(sPreset)" in FE,'),
        # 2. the hzpro job keys to the derivation (no side gate)
        ('need(\'p.listEnabled("hzpro") && !sPerfProfile\' in FE,',
         'need(\'if (p.filterListOn("hzpro"))\' in FE,'),
        # 3. the profile switch retired into the picker (the FULL
        #    three-line pin, re-pointed as the picker pin)
        ('need(\'b("filterPerfProfile", false)\' in FLA and "profileRow()" in FLA\n     and "Performance profile" in FLA,',
         'need(\'presetRow(preset, "fast", "Fast"\' in FLA and \'"balanced", "Balanced"\' in FLA,'),
        # 4. the profile state word became the preset tag
        ('need("profile=1" in FE and FE.count("profile=1") >= 2,',
         'need("preset=" in FE and FE.count("preset=") >= 3,'),
        # 5. test_v1451's parse-order gate reads the EFFECTIVE set
        ("need('if (p.listEnabled(\"antiafk\"))' in FE.split(\"THE PARSE-ORDER LAW\")[1][:2600],",
         "need('if (p.filterListOn(\"antiafk\"))' in FE.split(\"THE PARSE-ORDER LAW\")[1][:2600],"),
        # 6. weight_probe_beta62's four profile legs (single-quote forms)
        ("need('sPerfProfile ? 32_000 : 96_000' in FE,",
         "need('presetSheetBudget(sPreset)' in FE,"),
        ("need('b(\"filterPerfProfile\", false)' in FLA and 'filterPerfProfile' in FE,",
         "need('filterPreset' in FLA and 'filterListOn' in FE,"),
        ("need('p.listEnabled(\"hzpro\") && !sPerfProfile' in FE,",
         "need('if (p.filterListOn(\"hzpro\"))' in FE,"),
        ("need('profileRow()' in FLA and 'Performance profile' in FLA,",
         "need('presetRow(preset, \"fast\", \"Fast\"' in FLA and '\"balanced\", \"Balanced\"' in FLA,"),
        # 7. test_v1442's crash floor reads the effective set (the preset era)
        ("need('pf.listEnabled(\"peterlowe\")' in FE",
         "need('pf.filterListOn(\"peterlowe\")' in FE"),
        # 8. test_v1390's versionCode band: the 210s join (beta63 = 210)
        ("versionCode 19[0-9]\\b|versionCode 20[0-9]\\b\"",
         "versionCode 19[0-9]\\b|versionCode 20[0-9]\\b|versionCode 21[0-9]\\b\""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new, 1)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "210", "209"
        old_name, new_name = "1.4.37-beta63", "1.4.37-beta62"
    else:
        old_code, new_code = "209", "210"
        old_name, new_name = "1.4.37-beta62", "1.4.37-beta63"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + ["scripts/weight_probe_beta62.py"]
             if not (p == "scripts/repin_gates_1461.py"
                     or p == "scripts/repin_gates_1462.py"
                     or p == "scripts/repin_gates_1463.py"
                     or p == "scripts/repin_gates_1464.py"
                     or p == "scripts/repin_gates_1471.py"
                     or p == "scripts/repin_gates_1472.py"
                     or p == "scripts/repin_gates_1473.py"
                     or p == "scripts/repin_gates_1477.py"
                     or p == "scripts/repin_gates_1479.py"
                     or p == "scripts/repin_gates_1480.py"
                     or p == "scripts/repin_gates_1482.py"
                     or p == "scripts/repin_gates_1483.py"
                     or p == "scripts/repin_gates_1484.py"
                     or p == "scripts/test_v1484.py"
                     or p == "scripts/preset_probe_beta63.py")]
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
        s = s.replace(old_code + " / 1.4.37-beta62-beta61",
                      new_code + " / 1.4.37-beta63-beta61")
        s = s.replace(old_code + "/1.4.37-beta62-beta61",
                      new_code + "/1.4.37-beta63-beta61")
        s = s.replace(old_code + " / 1.4.37-beta62-beta60",
                      new_code + " / 1.4.37-beta63-beta60")
        s = s.replace(old_code + "/1.4.37-beta62-beta60",
                      new_code + "/1.4.37-beta63-beta60")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta61", "-beta60", "-beta59", "-beta58", "-beta57",
                       "-beta56", "-beta55", "-beta54", "-beta53", "-beta52",
                       "-beta51", "-beta50", "-beta49", "-beta48", "-beta47",
                       "-beta46", "-beta45", "-beta44", "-beta43", "-beta42",
                       "-beta41", "-beta40", "-beta39", "-beta38", "-beta37",
                       "-beta36", "-beta35", "-beta34", "-beta33", "-beta32",
                       "-beta31", "-beta30", "-beta29", "-beta28", "-beta27",
                       "-beta26", "-beta25", "-beta24", "-beta23", "-beta22",
                       "-beta21", "-beta20", "-beta19", "-beta18", "-beta17",
                       "-beta16", "-beta15", "-beta14", "-beta13", "-beta12",
                       "-beta11", "-beta9", "-beta8", "-beta7", "-beta6",
                       "-beta5", "-beta4", "-beta3", "-beta2", ""]:
            pat = re.compile(re.escape(old_code + " / 1.4.37" + suffix)
                             + r"(?![0-9])")
            s = pat.sub(new_code + " / " + new_name, s)
            pat2 = re.compile(re.escape(old_code + "/1.4.37" + suffix)
                              + r"(?![0-9])")
            s = pat2.sub(new_code + "/" + new_name, s)
        # ---- the badge/registry group-compare forms
        s = s.replace("reading " + old_code + " / " + old_name,
                      "reading " + new_code + " / " + new_name)
        s = s.replace(old_code + " / " + old_name,
                      new_code + " / " + new_name)
        # ---- THE DATED RE-POINTS (the beta63 shapes; skip in restore)
        if not restore:
            s = dated_repoints(s)
        # ---- THE ONE-SLOT SLIDE (the About-changelog index pins)
        if restore:
            s = unslide_about_pins(s)
        else:
            s = slide_about_pins(s)
            s = bump_bare_entry_pins(s)
        if s != orig:
            try:
                open(path, "w", encoding="utf8").write(s)
                changed.append(path)
            except Exception:
                pass
    print("repin %d files %s -> %s" % (len(changed), old_name, new_name))
    for p in changed:
        print("  " + p)


if __name__ == "__main__":
    main()
