#!/usr/bin/env python3
"""repin_gates_1505.py — THE STANDING SWEEP for the v1.4.37-beta84 build:
(a) re-points every gate file's version pins from 230/1.4.37-beta83 to
231/1.4.37-beta84 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta84 entry landed at [0]).
(b) THE DATED RE-POINTS (the standing convention, TWO families this round):
    (1) the F-run probe invocations re-point onto instant_load_probe_beta84
    — EVERY live F-run rung (test_v1502 AND test_v1503 AND test_v1504; the
    beta83 probe RETIRES behind the beta84 one; the file stays as the
    round's own history).
    (2) THE ARRAY-TRIM RE-POINT (the beta84 hygiene law, REVISED by the
    ladder's own differential: the contiguous trim broke ~50 era rungs'
    content pins — the array is a pinned history structure, so the diet
    that rides is the 18-entry SCATTERED unpinned set): the era pins at
    the post-slide [81..91] zone map -18 to [63..73] CONTENT-IDENTICAL
    (every removal sits below the pin zone), and every re-pointed line's
    accumulated dated-note chain (the chain-debt doubles) collapses to
    the ONE dated note (the one-note-per-line law).
Any seg-window drift the new code lines cause in older rungs is named by
the LADDER run and fixed with a dated note at that rung (the standing
method).
NO versionCode band join this round: 231 rides the 230s band test_v1390
gained at beta83 (the next join opens at 240).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the frozen
predecessor sweeps — 1421..1504 — nor this round's OWN new files:
test_v1505, instant_load_probe_beta84, repin_gates_1505).
--restore puts the version pins back (the slide too; the trim re-point
does not restore — the array trim is the round's shipped state)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta84 re-point (2026-12-27): every About-changelog pin "
        "slid one slot down (beta84 landed at [0])")

TRIM_NOTE = ("v1.4.37-beta84 re-point (2026-12-27): every About-changelog "
             "pin slid one slot down (beta84 landed at [0]) — AND THE "
             "SCATTERED ARRAY DIET: 18 unpinned entries above the pin zone "
             "left the array, so this era pin lands at [63..73] "
             "content-identical (the slide + the -18 diet compose; the full "
             "history rides CHANGELOG.md + MAINTAINER-ARCHIVE.md; the "
             "ONE-note law collapsed the stacked chain)")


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
        # (1) the F-run probe invocation re-point (the retired-probe law,
        # extended at beta83 — EVERY live F-run rides the current probe):
        # test_v1502 + test_v1503 share the convention-extended text.
        ('r = subprocess.run([sys.executable,\n                    os.path.join(ROOT, "scripts/instant_load_probe_beta83.py")],\n                   capture_output=True, text=True)\nneed(r.returncode == 0,\n     "the probe is GREEN on this tree (instant_load_probe_beta83 — the "\n     "RED-on-pristine-beta82 instrument; the beta82 probe RETIRES behind "\n     "it, the standing convention)")',
         'r = subprocess.run([sys.executable,\n                    os.path.join(ROOT, "scripts/instant_load_probe_beta84.py")],\n                   capture_output=True, text=True)\nneed(r.returncode == 0,\n     "the probe is GREEN on this tree (instant_load_probe_beta84 — the "\n     "RED-on-pristine-beta83 instrument; the beta83 probe RETIRES behind "\n     "it, the standing convention)")'),
        # the same law one rung further back (test_v1504's own shorter form).
        ('r = subprocess.run([sys.executable,\n                    os.path.join(ROOT, "scripts/instant_load_probe_beta83.py")],\n                   capture_output=True, text=True)\nneed(r.returncode == 0,\n     "the probe is GREEN on this tree (instant_load_probe_beta83 — the "\n     "RED-on-pristine-beta82 instrument)")',
         'r = subprocess.run([sys.executable,\n                    os.path.join(ROOT, "scripts/instant_load_probe_beta84.py")],\n                   capture_output=True, text=True)\nneed(r.returncode == 0,\n     "the probe is GREEN on this tree (instant_load_probe_beta84 — the "\n     "RED-on-pristine-beta83 instrument)")'),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def trim_repoint(s):
    """THE ARRAY-TRIM RE-POINT (the beta84 hygiene law, the scattered
    diet). Runs AFTER the slide + the bare bump, on the POST-slide era-pin
    zone [81..91]: each literal index maps -18 (every removal sits below
    the pin zone — a UNIFORM shift) onto the SAME content at [63..73], and
    the line's trailing dated-note chain — the accumulated chain-debt
    doubles — collapses to the ONE dated TRIM_NOTE. Idempotent: the
    [81..91] zone no longer exists once mapped."""
    pat = re.compile(r"entries\[(8[1-9]|9[01])\]")
    out = []
    for line in s.split("\n"):
        if not pat.search(line):
            out.append(line)
            continue
        new_line = pat.sub(lambda m: "entries[%d]" % (int(m.group(1)) - 18),
                           line)
        # collapse the trailing dated-note chain to the one note
        cut = -1
        for marker in ("  # ", " #"):
            i = new_line.find(marker)
            if i != -1 and (cut == -1 or i < cut):
                cut = i
        if cut != -1:
            tail = new_line[cut:]
            if "re-point" in tail or "slid" in tail:
                code = new_line[:cut].rstrip()
                new_line = code + "  # " + TRIM_NOTE
        else:
            new_line = new_line.rstrip() + "  # " + TRIM_NOTE
        out.append(new_line)
    return "\n".join(out)


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "231", "230"
        old_name, new_name = "1.4.37-beta84", "1.4.37-beta83"
    else:
        old_code, new_code = "230", "231"
        old_name, new_name = "1.4.37-beta83", "1.4.37-beta84"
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
               "1497", "1498", "1499", "1500", "1501", "1502", "1503",
               "1504")]
    own = ["scripts/test_v1505.py",
           "scripts/instant_load_probe_beta84.py",
           "scripts/repin_gates_1505.py"]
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
        s = s.replace(old_code + " / 1.4.37-beta83-beta82",
                      new_code + " / 1.4.37-beta83-beta82")
        s = s.replace(old_code + "/1.4.37-beta83-beta82",
                      new_code + " / 1.4.37-beta83-beta82")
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
        # ---- THE DATED RE-POINTS (this round's families)
        s = dated_repoints(s)
        if not restore:
            s = trim_repoint(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1505: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
