#!/usr/bin/env python3
"""repin_gates_1493.py — THE STANDING SWEEP for the v1.4.37-beta72 build:
(a) re-points every gate file's version pins from 218/1.4.37-beta71 to
219/1.4.37-beta72 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta72 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the brain's beta72
brief: "the beta71 E2-gate pins -> the E2-default shape"):
  1. test_v1491 (rung #162) pins the E2 default OFF and the beta70
     device-test switch row — both re-point to the PROMOTION shape (the
     default ON; the Appearance ENGINE CHOICE row).
  2. test_v1492 (rung #163) pins the same E2 default OFF + the
     device-test row + the "rides byte-identical" gate-set message —
     re-pointed to the E2-default shape (the learning leg named; the
     counts HOLD); section F's probe re-points to
     instant_load_probe_beta72.py (the beta71 probe RETIRES behind the
     beta72 probe — the standing convention).
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1492 — nor this round's OWN new files:
test_v1493, instant_load_probe_beta72, repin_gates_1493). Predecessor
files test_v1492 + instant_load_probe_beta71 ARE swept this round (the
beta71 lesson applied: a carried-over predecessor IS swept).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta72 re-point (2026-12-24): every About-changelog pin "
        "slid one slot down (beta72 landed at [0])")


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
    """THE DATED RE-POINTS (the beta71-era shapes -> the E2-default
    shape). Each edit asserts itself against the pristine beta71-era pin
    forms only (a second run finds the new forms already in place and
    skips)."""
    pairs = [
        # 1a. test_v1491's E2 default pin: OFF -> ON (the promotion).
        ("""need('public boolean darkEngineE2() { return b("darkEngineE2", false); }' in PR,
     "the debug pref (default OFF — E1 filter is the shipped law)")""",
         """need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "beta72 re-point: the E2 default is ON — the PROMOTION (the owner's "
     "E2 device read validated the paint; the verdict gate + the "
     "commit door's learning leg closed the E2-trap by LEARNING)")"""),
        # 1b. test_v1491's Appearance row pin: the device-test switch ->
        # the ENGINE CHOICE row (the 2-tap law).
        ("""need('"Native dark engine (device test)"' in AP
     and '"dark e2 toggle on="' in AP
     and "Fx.webGen++" in AP,
     "the Appearance row: the ten-minute device read's own switch (the "
     "flip live-sweeps through the standing webGen channel)")""",
         """need('"Dark engine"' in AP
     and '"dark e2 toggle on="' in AP
     and "Fx.webGen++" in AP,
     "beta72 re-point: the Appearance row is THE ENGINE CHOICE (Native "
     "default / Classic E1 — the 2-tap law; the toggle diag + the "
     "webGen live sweep keep riding)")"""),
        # 2a. test_v1492's E2 default pin: OFF -> ON (the promotion).
        ("""need('public boolean darkEngineE2() { return b("darkEngineE2", false); }' in PR,
     "the E2 debug pref stays default OFF (the E2-trap catch honored — "
     "the verdict-learning stand-down makes a blind default a "
     "double-dark machine)")""",
         """need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "beta72 re-point: the E2 default is ON — the promotion (the "
     "owner's E2 device read validated the paint; the trap closed by "
     "the verdict gate + the learning leg, not by standing down)")"""),
        # 2b. test_v1492's gate-set counts pin: the message re-points to
        # the promotion shape (the counts themselves HOLD — verified
        # against the live tree this round).
        ("""need(BA.count("if (prefs.darkEngineE2()) return;") == 2
     and BA.count("if (prefs.darkEngineE2()) {") == 3
     and "engine=algdark" in BA
     and "darkE2Logged" in BA,
     "the whole E2 device-leg gate set rides byte-identical (the "
     "commit door + the doc-start riders + the force-apply guards + the "
     "sweep/site-toggle branches)")""",
         """need(BA.count("if (prefs.darkEngineE2()) return;") == 2
     and BA.count("if (prefs.darkEngineE2()) {") == 3
     and "engine=algdark" in BA
     and "darkE2Logged" in BA,
     "beta72 re-point: the E2 gate set rides the PROMOTION shape (the "
     "commit door with its verdict-learning leg + the doc-start riders "
     "+ the force-apply guards + the sweep/site-toggle branches — the "
     "counts hold, the native engine is the default now)")"""),
        # 2c. test_v1492's Appearance row pin: the device-test switch ->
        # the ENGINE CHOICE row.
        ("""need('"Native dark engine (device test)"' in AP
     and '"dark e2 toggle on="' in AP
     and "Fx.webGen++" in AP,
     "the E2 Appearance row stays whole")""",
         """need('"Dark engine"' in AP
     and '"dark e2 toggle on="' in AP
     and "Fx.webGen++" in AP,
     "beta72 re-point: the Appearance row is THE ENGINE CHOICE (Native "
     "default / Classic E1 — the 2-tap law)")"""),
        # 2d. test_v1492 section F's probe: the beta71 probe RETIRES
        # behind the beta72 probe (the standing convention).
        ("""r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta71.py")],
                   capture_output=True, text=True)""",
         """r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta72.py")],
                   capture_output=True, text=True)"""),
        ("""need(r.returncode == 0,
     "the beta71 robust-bar probe is GREEN (the start-anchored "
     "watchdog + the first-usable clamp + the immediate-hide mark + "
     "the tcpix retirement; the three sims ride the owner's own "
     "field numbers — the bmd strand closes at start+12000 "
     "bar=watchdog, the settle tail completes at commit+1600; RED "
     "was 11 failures on the pristine beta70 tree — the transcript "
     "rides scripts/v1437b30/red_instant_load_probe.txt)")""",
         """need(r.returncode == 0,
     "beta72 re-point: the native-dark probe is GREEN (the E2 default "
     "+ the verdict-learning leg + the engine-choice row + the "
     "touch-drop diagnostic + the viewport record; RED was 13 failures "
     "on the pristine beta71 tree — the transcript rides "
     "scripts/v1437b31/red_instant_load_probe.txt)")"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "219", "218"
        old_name, new_name = "1.4.37-beta72", "1.4.37-beta71"
    else:
        old_code, new_code = "218", "219"
        old_name, new_name = "1.4.37-beta71", "1.4.37-beta72"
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
                "scripts/realimpact_probe_beta68.py",
                "scripts/adblock_consult_probe_beta69.py"]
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
                     or p == "scripts/repin_gates_1491.py"
                     or p == "scripts/repin_gates_1492.py"
                     or p == "scripts/repin_gates_1493.py"
                     or p == "scripts/test_v1493.py"
                     or p == "scripts/instant_load_probe_beta72.py")]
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
        # ---- THE DATED RE-POINTS (skip in restore)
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
