#!/usr/bin/env python3
"""repin_gates_1498.py — THE STANDING SWEEP for the v1.4.37-beta77 build:
(a) re-points every gate file's version pins from 223/1.4.37-beta76 to
224/1.4.37-beta77 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta76 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the standing
convention): test_v1497's section-F probe re-pointed from
instant_load_probe_beta76 to instant_load_probe_beta77 — the beta76
probe RETIRES behind the beta77 probe.
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1497 — nor this round's OWN new files:
test_v1498, instant_load_probe_beta77, repin_gates_1498). Predecessor
files test_v1497 + instant_load_probe_beta76 ARE swept this round (the
beta76 probe rides the version-chain replace only where its shapes
stay live — its retired body keeps measuring the tree it lives on).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta77 re-point (2026-12-25): every About-changelog pin "
        "slid one slot down (beta77 landed at [0])")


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
    """THE DATED RE-POINTS (the beta75 probe -> the beta76 probe; the
    standing retirement convention). Each edit asserts itself against
    the pristine beta76-era pin forms only (a second run finds the new
    forms already in place and skips)."""
    pairs = [
        # test_v1497 section F: the beta76 probe RETIRES.
        ("""r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta76.py")],
                   capture_output=True, text=True)""",
         """r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta77.py")],
                   capture_output=True, text=True)"""),
        ("""need(r.returncode == 0,
     "the beta76 hanging-resource probe is GREEN (the loadslow sim + the "
     "adnet classifier + the coverage policy + the grace table + the "
     "input-arrival 2x2 + the pinch mapping; RED was the pristine beta75 "
     "tree — the transcript rides "
     "scripts/v1437b35/red_instant_load_probe.txt)""",
         """need(r.returncode == 0,
     "beta77 re-point: the monotonic-bar + chain-collapse probe is GREEN "
     "(the unwrap truth table + the rewrite policy + the chain-collapse "
     "sim + the monotonic-bar sim + the synth 2x2 + the stamp run; RED "
     "was 12 failures on the pristine beta76 tree — the transcript "
     "rides scripts/v1437b36/red_instant_load_probe.txt)"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "224", "223"
        old_name, new_name = "1.4.37-beta77", "1.4.37-beta76"
    else:
        old_code, new_code = "223", "224"
        old_name, new_name = "1.4.37-beta76", "1.4.37-beta77"
    changed = []
    frozen = ["scripts/repin_gates_%s.py" % n for n in
              ("1461", "1462", "1463", "1464", "1471", "1472", "1473",
               "1477", "1479", "1480", "1482", "1483", "1484", "1485",
               "1486", "1487", "1488", "1489", "1490", "1491", "1492",
               "1493", "1494", "1495", "1496", "1497")]
    own = ["scripts/test_v1498.py",
           "scripts/instant_load_probe_beta77.py",
           "scripts/repin_gates_1498.py",
           "scripts/efficiency_lab_beta67.py"]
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
                "scripts/instant_load_probe_beta76.py"]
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
        s = s.replace(old_code + " / 1.4.37-beta67-beta66",
                      new_code + " / 1.4.37-beta67-beta66")
        s = s.replace(old_code + "/1.4.37-beta66-beta66",
                      new_code + " / 1.4.37-beta67-beta66")
        s = s.replace(old_code + " / 1.4.37-beta67-beta65",
                      new_code + " / 1.4.37-beta67-beta65")
        s = s.replace(old_code + "/1.4.37-beta66-beta65",
                      new_code + " / 1.4.37-beta67-beta65")
        s = s.replace(old_code + " / 1.4.37-beta67-beta64",
                      new_code + " / 1.4.37-beta67-beta64")
        s = s.replace(old_code + "/1.4.37-beta66-beta64",
                      new_code + " / 1.4.37-beta67-beta64")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta74", "-beta73", "-beta72", "-beta71", "-beta70",
                       "-beta69", "-beta68", "-beta67", "-beta66", "-beta65",
                       "-beta64", "-beta63", "-beta62", "-beta61", "-beta60",
                       "-beta59", "-beta58", "-beta57", "-beta56", "-beta55",
                       "-beta54", "-beta53", "-beta52", "-beta51", "-beta50",
                       "-beta49", "-beta48", "-beta47", "-beta46", "-beta45",
                       "-beta44", "-beta43", "-beta42", "-beta41", "-beta40",
                       "-beta39", "-beta38", "-beta37", "-beta36", "-beta35",
                       "-beta34", "-beta33", "-beta32", "-beta31", "-beta30",
                       "-beta29", "-beta28", "-beta27", "-beta26", "-beta25",
                       "-beta24", "-beta23", "-beta22", "-beta21", "-beta20",
                       "-beta19", "-beta18", "-beta17", "-beta16", "-beta15",
                       "-beta14", "-beta13", "-beta12", "-beta11", "-beta10",
                       "-beta09", "-beta08", "-beta07", "-beta06", "-beta05",
                       "-beta04", "-beta03", "-beta02", "-beta01"]:
            # (the accumulated wart chains — none this deep; kept for the
            # law's shape)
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
    print("repin_gates_1498: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
