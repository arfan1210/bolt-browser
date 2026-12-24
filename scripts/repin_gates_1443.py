#!/usr/bin/env python3
"""repin_gates_1443.py — THE STANDING SWEEP for the v1.4.37-beta23 build:
re-points every gate file's version pins from 169/1.4.37-beta22 to
219/1.4.37-beta72-beta71-beta70-beta69-beta68-beta67-beta60-beta58-beta57-beta55-beta54-beta51-beta50-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms and the paired message
labels), then slides every About-changelog INDEX pin one slot down (the
beta23 entry landed at [0] — the standing one-slot law). Follows the
1439 law exactly: longest suffix FIRST, and the sweep never touches
itself. --restore puts the pins back (the slide too)."""
import glob
import re
import sys


def slide_about_pins(src):
    """THE ONE-SLOT SLIDE (the standing law): every entries[N] index pin
    rides down one slot; the dated note appends to the comment chain on
    each line it touches."""
    slide_note = (" # v1.4.37-beta23 re-point (2026-12-12): every "
                  "About-changelog pin slid one slot down (beta23 landed "
                  "at [0])")
    out = []
    for line in src.split("\n"):
        if ("entries[" in line and ".startswith(" in line
                and "re.finditer" not in line):
            def bump(m):
                return "entries[%d]" % (int(m.group(1)) + 1)
            new_line = re.sub(r"entries\[(\d+)\]", bump, line)
            if new_line != line and "v1.4.37-beta23 re-point" not in line:
                # append the dated note once per line (the chain grows)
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
            new_line = new_line.replace(
                " # v1.4.37-beta23 re-point (2026-12-12): every "
                "About-changelog pin slid one slot down (beta23 landed "
                "at [0])", "")
            out.append(new_line)
        else:
            out.append(line)
    return "\n".join(out)


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "170", "169"
        old_name, new_name = "1.4.37-beta23", "1.4.37-beta22"
    else:
        old_code, new_code = "169", "170"
        old_name, new_name = "1.4.37-beta22", "1.4.37-beta23"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1443.py")]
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
        # name ("169 / 1.4.37-beta2" prefixes "169 / 1.4.37-beta73",
        # appending a stray digit) — a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta22", "-beta21", "-beta20", "-beta19",
                       "-beta18", "-beta17", "-beta16", "-beta15",
                       "-beta14", "-beta13", "-beta12", "-beta11",
                       "-beta9", "-beta8", "-beta7", "-beta6", "-beta5",
                       "-beta4", "-beta3", "-beta2", ""]:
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
        # ---- THE ONE-SLOT SLIDE (the About-changelog index pins)
        if restore:
            s = unslide_about_pins(s)
        else:
            s = slide_about_pins(s)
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
