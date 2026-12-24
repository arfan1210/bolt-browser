#!/usr/bin/env python3
"""repin_gates_1490.py — THE STANDING SWEEP for the v1.4.37-beta69 build:
(a) re-points every gate file's version pins from 215/1.4.37-beta68 to
216/1.4.37-beta69 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta69 entry landed at [0]).
(b) THE DATED RE-POINTS: this round moved the pageHost derivation + the
catch diag + the two ux-nav guards — no behavioral pin legitimately
moved; the ONE dated re-point is realimpact_probe_beta68's version-
literal tree detection retiring into the FEATURE MARKER (the
recovery_probe_beta66 precedent — a version-literal probe breaks on
every later tree; the beta68 round did the same for
efficiency_probe_beta67). Any seg-window drift the new code lines cause
in older rungs is named by the LADDER run and fixed with a dated note at
that rung (the standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1489 — nor this round's OWN new files:
test_v1490, adblock_consult_probe_beta69, repin_gates_1490).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta69 re-point (2026-12-24): every About-changelog pin "
        "slid one slot down (beta69 landed at [0])")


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
    """THE DATED RE-POINTS (the beta68 shapes). Each edit asserts itself
    against the pristine beta68-era pin forms only (a second run finds
    the new forms already in place and skips). ORDER: the multi-line
    specific rewrites FIRST, the bare literal pairs LAST."""
    # 1. realimpact_probe_beta68's version-literal tree detection (the
    #    beta68-era mistake the beta69 round retires: a probe that pins
    #    its version LITERALLY breaks on every later tree; the
    #    recovery_probe_beta66 precedent is the feature marker — the
    #    is68 marker owns the GREEN/RED branch from beta69 on).
    s = re.sub(r"is68 = \(\"versionCode \d+\" in GRADLE\) and \(\'versionName"
               r" \"[^\"]+\"\' in GRADLE\)",
               "is68 = ('ux nav host=' in BA and 'net consult host=' in BA "
               "and 'uxPollReady' in BA)", s)
    pairs = [
        # 1. efficiency_probe_beta67's versionCode pin (the beta67-era
        #    mistake the beta68 ladder caught: a probe that pins its
        #    version LITERALLY breaks on every later tree; the
        #    recovery_probe_beta66 precedent is the feature marker).
        #    Dated re-point: the version pin retires, the is67 marker
        #    owns the GREEN/RED branch (the dedup feature — frozen).
        ("""    need('versionCode 214' in GRADLE and 'versionName "1.4.37-beta67"' in GRADLE,
         "V GREEN: versionCode 214 / versionName 1.4.37-beta67")""",
         """    need('dark dedup ' in BA and 'darkDedupLogged' in BA,
         "V GREEN (beta68 re-point): the beta67 features ride (the dedup "
         "marker owns the tree detection — the versionCode pin retired: "
         "a feature marker keeps a probe tree-portable, the "
         "recovery_probe_beta66 precedent)")"""),
    # 2. efficiency_probe_beta67's lab-verdict path: the /tmp copy the
        #    recycle eats falls back to the repo-committed transcript
        #    (the standing environmental class; no law changes).
        ("""    verdict = '/tmp/beta67lab/verdict.json'""",
         """    verdict = '/tmp/beta67lab/verdict.json'
    # v1.4.37-beta68 re-point: the /tmp copy dies with every recycle —
    # fall back to the repo-committed transcript (the same bytes).
    if not os.path.exists(verdict):
        verdict = os.path.join(ROOT, 'scripts/v1437b26/lab_verdict.json')"""),
    ]
    
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "216", "215"
        old_name, new_name = "1.4.37-beta69", "1.4.37-beta68"
    else:
        old_code, new_code = "215", "216"
        old_name, new_name = "1.4.37-beta68", "1.4.37-beta69"
    changed = []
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
                "scripts/realimpact_probe_beta68.py"]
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
                     or p == "scripts/repin_gates_1485.py"
                     or p == "scripts/repin_gates_1486.py"
                     or p == "scripts/repin_gates_1487.py"
                     or p == "scripts/repin_gates_1488.py"
                     or p == "scripts/repin_gates_1489.py"
                     or p == "scripts/efficiency_lab_beta67.py"
                     or p == "scripts/repin_gates_1490.py"
                     or p == "scripts/test_v1490.py"
                     or p == "scripts/adblock_consult_probe_beta69.py")]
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
                      new_code + "/1.4.37-beta67-beta66")
        s = s.replace(old_code + " / 1.4.37-beta67-beta65",
                      new_code + " / 1.4.37-beta67-beta65")
        s = s.replace(old_code + "/1.4.37-beta66-beta65",
                      new_code + "/1.4.37-beta67-beta65")
        s = s.replace(old_code + " / 1.4.37-beta67-beta64",
                      new_code + " / 1.4.37-beta67-beta64")
        s = s.replace(old_code + "/1.4.37-beta66-beta64",
                      new_code + "/1.4.37-beta67-beta64")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta66", "-beta65", "-beta64", "-beta63", "-beta62",
                       "-beta61", "-beta60", "-beta59", "-beta58", "-beta57",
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
        # ---- THE DATED RE-POINTS (the beta67 shapes; skip in restore)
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
