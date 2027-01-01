#!/usr/bin/env python3
"""repin_gates_1482.py — THE STANDING SWEEP for the v1.4.37-beta61 build:
(a) re-points every gate file's version pins from 207/1.4.37-beta60 to
208/1.4.37-beta61 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware
law: only the LEADING element flips, the "beta60-beta60" double rides
untouched mid-chain), and slides every About-changelog INDEX pin one
slot down (the beta61 entry landed at [0]); (b) THE DATED RE-POINTS
(the beta61 TC changes): the census cnt literal gains the doc-anchor
tail (tcm/tcev/tcl/tci) in every gate that pins it (the census-literal
family), and test_v1475's TC literal pins re-point to the beta61 shapes
(position:absolute, tcSync(inn), the tcPos dirty-check, the doc-coords
anim heuristic, the cap-eviction shape). Follows the 1444 law: the
IDEMPOTENCE GUARD (a line noted by THIS sweep never slides again), the
restored bare-pin bump, longest suffix FIRST, the digit-lookahead guard,
and the sweep never touches itself (nor the frozen predecessor sweeps —
1461/1462/1463/1464/1471/1472/1473/1477/1479/1480 — nor this round's
OWN new files: test_v1481, test_v1482, the two beta61 probes, the
beta61 lab/edits scripts).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta61 re-point (2026-12-21): every About-changelog pin "
        "slid one slot down (beta61 landed at [0])")
CENSUS_NOTE = (" v1.4.37-beta61 re-point (2026-12-21): the census grew the "
               "doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)")
TC_NOTE = (" v1.4.37-beta61 re-point (2026-12-21): the TC doc-anchor round "
           "flipped the shape this pin reads")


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
    """THE DATED RE-POINTS (the beta61 TC shapes). Each edit asserts
    itself against the pristine-pin forms only (a second run finds the
    new forms already in place and skips)."""
    # 1. the census cnt literal (the census-literal family, x12 gates)
    old_census = "tccap:0,tcs:0};"
    new_census = "tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0};"
    if old_census in s and new_census not in s:
        lines = s.split("\n")
        for i, line in enumerate(lines):
            if old_census in line and "beta61 re-point" not in line:
                lines[i] = line.replace(old_census, new_census)
                if line.rstrip().endswith(")") or line.rstrip().endswith(";"):
                    lines[i] = lines[i].rstrip() + " #" + CENSUS_NOTE
        s = "\n".join(lines)
    # 2. test_v1475's TC family pins
    pairs = [
        ('.__boltTC{position:fixed!important;inset:auto!important;margin:0',
         '.__boltTC{position:absolute!important;inset:auto!important;margin:0'),
        ('"function tcSync()", "function tcBuild()", "function tcKill()"',
         '"function tcSync(inn)", "function tcBuild()", "function tcKill()"'),
        ("s.setProperty('left',r.left+'px','important');",
         "if(rec.px!==x){s.setProperty('left',x+'px','important');rec.px=x;ch=1;}"),
        ("if(se===rec.se&&(r.left!==rec.lx||r.top!==rec.ly)){rec.anim++;}else{rec.anim=0;}",
         "if(se===rec.se&&(x!==rec.lx||y!==rec.ly)){rec.anim++;}else{rec.anim=0;}"),
        ("if(window.__boltTCs.length>=24){cnt.tccap++;",
         "if(window.__boltTCs.length>=24){"),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new, 1)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "208", "207"
        old_name, new_name = "1.4.37-beta61", "1.4.37-beta60"
    else:
        old_code, new_code = "207", "208"
        old_name, new_name = "1.4.37-beta60", "1.4.37-beta61"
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
                     or p == "scripts/repin_gates_1479.py"
                     or p == "scripts/repin_gates_1480.py"
                     or p == "scripts/repin_gates_1482.py"
                     or p == "scripts/test_v1481.py"
                     or p == "scripts/test_v1482.py"
                     or p == "scripts/beta60_edits.py")]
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
        # ---- THE CHAIN MESSAGES (the wart-aware law): the beta60 round
        # left a "beta60-beta60" double mid-chain on test_v1475's label —
        # the double rides untouched; only the LEADING element flips.
        s = s.replace(old_code + " / 1.4.37-beta60-beta60",
                      new_code + " / 1.4.37-beta61-beta60")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta59", "-beta58", "-beta57", "-beta56", "-beta55",
                       "-beta54", "-beta53", "-beta52", "-beta51", "-beta50",
                       "-beta49", "-beta48", "-beta47", "-beta46", "-beta45",
                       "-beta44", "-beta43", "-beta42", "-beta41", "-beta40",
                       "-beta39", "-beta38", "-beta37", "-beta36", "-beta35",
                       "-beta34", "-beta33", "-beta32", "-beta31", "-beta30",
                       "-beta29", "-beta28", "-beta27", "-beta26", "-beta25",
                       "-beta24", "-beta23", "-beta22", "-beta21", "-beta20",
                       "-beta19", "-beta18", "-beta17", "-beta16", "-beta15",
                       "-beta14", "-beta13", "-beta12", "-beta11", "-beta9",
                       "-beta8", "-beta7", "-beta6", "-beta5", "-beta4",
                       "-beta3", "-beta2", ""]:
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
        # ---- THE DATED RE-POINTS (the beta61 TC shapes; skip in restore)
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
