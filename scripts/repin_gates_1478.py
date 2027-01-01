#!/usr/bin/env python3
"""repin_gates_1478.py — THE STANDING SWEEP for the v1.4.37-beta58 build:
re-points every gate file's version pins from 204/1.4.37-beta57 to
219/1.4.37-beta72-beta71-beta70-beta69-beta68-beta67-beta60-beta58 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms and the paired message
labels), then slides every About-changelog INDEX pin one slot down (the
beta56 entry landed at [0] — the standing one-slot law). Follows the
1444 law exactly: the IDEMPOTENCE GUARD (a line noted by THIS sweep never
slides again), the restored bare-pin bump, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the frozen
predecessors — this round excludes 1461/1462/1463/1464/1471/1472/
1473/1477: they carry the colliding old/new literals of their own
rounds; and — the beta58 improvement on the record — the round's OWN
new files (test_v1478, dark_verdict_probe_beta58, beta58_edits) ride
the exclusion too: their prose carries honest beta57 history that the
bare replace would mangle into the accumulated version-chain debt
the diagnostics round already owns).
--restore puts the pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta58 re-point (2026-12-21): every About-changelog pin "
        "slid one slot down (beta58 landed at [0])")


def slide_about_pins(src):
    """THE ONE-SLOT SLIDE (the standing law): every entries[N] index pin
    rides down one slot; the dated note appends to the comment chain on
    each line it touches. THE IDEMPOTENCE GUARD (the beta24 lesson): a
    line already noted by THIS sweep never slides again."""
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
    """THE STANDING SWEEP LAW, second half (restored by the beta24
    edition after the beta23 round dropped it): NON-startswith
    entries[N] checks slide too — every entries[N] on an un-noted,
    non-startswith line becomes entries[N+1]."""
    note = " # " + NOTE
    bare = re.compile(r'entries\[(\d+)\](?!\.startswith)')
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


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "205", "204"
        old_name, new_name = "1.4.37-beta58", "1.4.37-beta57"
    else:
        old_code, new_code = "204", "205"
        old_name, new_name = "1.4.37-beta57", "1.4.37-beta58"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not (p == "scripts/repin_gates_1461.py"
                     or p == "scripts/repin_gates_1462.py"
                     or p == "scripts/repin_gates_1463.py"
                     or p == "scripts/repin_gates_1464.py"
                     or p == "scripts/repin_gates_1471.py"
                     or p == "scripts/repin_gates_1472.py"
                     or p == "scripts/repin_gates_1473.py"
                     or p == "scripts/repin_gates_1477.py"
                     or p == "scripts/repin_gates_1478.py"
                     or p == "scripts/test_v1478.py"
                     or p == "scripts/dark_verdict_probe_beta58.py"
                     or p == "scripts/beta58_edits.py")]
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
        # the paired message shapes (longest FIRST, the 1437i law).
        # THE DIGIT-LOOKAHEAD GUARD (the beta233 lesson, 2026-12-12): the
        # bare replace matched the PREFIX of an already-replaced newer
        # name — a match only counts when the next character is NOT a
        # digit.
        for suffix in ["-beta56", "-beta55", "-beta54", "-beta53", "-beta52", "-beta51", "-beta50", "-beta49", "-beta48", "-beta47", "-beta36", "-beta35", "-beta34", "-beta33",
                       "-beta32", "-beta31", "-beta30", "-beta29",
                       "-beta28", "-beta27", "-beta26", "-beta25",
                       "-beta24", "-beta23", "-beta22", "-beta21",
                       "-beta20", "-beta19", "-beta18", "-beta17",
                       "-beta16", "-beta15", "-beta14", "-beta13",
                       "-beta12", "-beta11", "-beta9", "-beta8", "-beta7",
                       "-beta6", "-beta5", "-beta4", "-beta3", "-beta2",
                       ""]:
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
        # ---- (no in-rung content re-points this round beyond the v1476
        # section-B + the beta56-probe Part B settle re-points, which rode
        # this round's own hand edits with dated comments)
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
