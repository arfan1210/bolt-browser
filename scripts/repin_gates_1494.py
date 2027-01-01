#!/usr/bin/env python3
"""repin_gates_1494.py — THE STANDING SWEEP for the v1.4.37-beta73 build:
(a) re-points every gate file's version pins from 219/1.4.37-beta72 to
220/1.4.37-beta73 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta73 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the brain's beta73
brief: "the beta72 touch-drop pins -> the click-registration shape"):
  1. test_v1493 (rung #164) section B pins the beta72 DOWN->NAV line
     ('downToNav=-1' + the late-nav discriminator + the pre-attribution
     nav leg) — re-pointed to the beta73 click-registration shape (the
     clickable=/fling=/pon=/downToClick= line, the late-click + late-nav
     lines, the src-gated nav leg AFTER the attribution ladder).
  2. test_v1493 section E's probe re-points to
     instant_load_probe_beta73.py (the beta72 probe RETIRES behind the
     beta73 probe — the standing convention).
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1493 — nor this round's OWN new files:
test_v1494, instant_load_probe_beta73, repin_gates_1494). Predecessor
files test_v1493 + instant_load_probe_beta72 ARE swept this round (the
beta71 lesson applied: a carried-over predecessor IS swept — but the
beta72 probe itself is NOT version-swept: its body pins the beta72-era
shapes by design and is retired behind the beta73 probe; only its
version-chain messages ride the wart-aware replace).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta73 re-point (2026-12-24): every About-changelog pin "
        "slid one slot down (beta73 landed at [0])")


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
    """THE DATED RE-POINTS (the beta72 touch-drop shapes -> the
    click-registration shape). Each edit asserts itself against the
    pristine beta72-era pin forms only (a second run finds the new forms
    already in place and skips)."""
    pairs = [
        # 1a. test_v1493's drop-line pin: downToNav -> the click line.
        ("""need('"touch drop host="' in BA
     and '" kb=" + tdropKb' in BA
     and '" load=" + tdropPhase' in BA
     and '" renderer=" + tdropRenderer' in BA
     and '" downToNav=-1"' in BA,
     "the drop line: 'touch drop host=<base> kb=<0|1> load=<phase> "
     "renderer=<busy|idle> downToNav=-1' — the dropped-touch class the "
     "owner named ('I had to click multiple times and retries to ensure "
     "the touch was registered')")""",
         """need('"touch drop host="' in BA
     and '" kb=" + tdropKb' in BA
     and '" load=" + tdropPhase' in BA
     and '" renderer=" + tdropRenderer' in BA
     and '" clickable=1"' in BA
     and '" fling=" + tdropFling' in BA
     and '" pon=" + ponBit' in BA
     and '" downToClick=-1"' in BA,
     "beta73 re-point: the drop line measures DOWN->CLICK now — "
     "'touch drop host= kb= load= renderer= clickable=1 fling=<0|1> "
     "pon=<0|1> downToClick=-1' (only a CLICKABLE target arms the line; "
     "pon discriminates the dispatch drop from the synth class — the "
     "beta72 DOWN->NAV false positives are dead)")"""),
        # 1b. test_v1493's late-nav pin -> the late-click + late-nav pair.
        ("""need('" downToNav=" + (now - tdropAt) + " (late)"' in BA,
     "the late-nav discriminator: a nav arriving in the ~3.2 s late "
     "window logs its own ms — input-dispatch (the tap never clicks, "
     "-1) vs renderer-busy (the click delayed, the ms) vs "
     "keyboard-re-focus (the kb= field) — the three suspects the "
     "device-read named, distinguished on ONE line family")""",
         """need('" downToClick=" + ms + " (late)"' in BA
     and '" (late nav)"' in BA,
     "beta73 re-point: the late window keeps BOTH delayed lines — the "
     "delayed CLICK (downToClick=<ms> late, the page-clock delta — the "
     "synth-delay class) + the delayed src-gated nav (late nav)")"""),
        # 1c. test_v1493's legs pin: the pre-attribution nav leg ->
        # the src-gated post-attribution leg.
        ("""need("touchDropNoteDown(e);" in BA
     and "touchDropNoteUp(e);" in BA
     and "touchDropNoteNav(view);" in BA
     and "private void touchDropCheck(long myDown)" in BA,
     "the diagnostic's legs: the DOWN leg in dispatchTouchEvent "
     "(measurement-only — taps fall through untouched, nothing "
     "intercepts), the tap-shape gate at the UP (UP within ~250 ms + "
     "little travel — scrolls/flings/long-presses stay silent), the NAV "
     "leg at onPageStarted (the view match filters background-tab "
     "loads), the ~800 ms window check")""",
         """need("touchDropNoteDown(e);" in BA
     and "touchDropNoteUp(e);" in BA
     and "touchDropNoteNav(view, rst.uxSrc);" in BA
     and "private void touchDropCheck(long myDown)" in BA,
     "beta73 re-point: the diagnostic's legs — the DOWN leg in "
     "dispatchTouchEvent (measurement-only; the ONE page-side read "
     "snapshots the counters + the hit verdict), the tap-shape gate at "
     "the UP, the SRC-GATED nav leg AFTER the attribution ladder (only "
     "src=tap|link answers — the omnibox misattribution killed), the "
     "~800 ms counter check")"""),
        # 1d. test_v1493 section E's probe: the beta72 probe RETIRES.
        ("""r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta72.py")],
                   capture_output=True, text=True)""",
         """r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta73.py")],
                   capture_output=True, text=True)"""),
        ("""need(r.returncode == 0,
     "the beta72 native-dark probe is GREEN (the E2 default + the "
     "verdict-learning leg + the engine-choice row + the touch-drop "
     "diagnostic + the viewport record; RED was 13 failures on the "
     "pristine beta71 tree — the transcript rides "
     "scripts/v1437b31/red_instant_load_probe.txt)")""",
         """need(r.returncode == 0,
     "beta73 re-point: the click-registration probe is GREEN (the "
     "counter arm + the hit-test gate + the src-attribution + the "
     "finish-phase breakdown; RED was 27 failures on the pristine "
     "beta72 tree — the transcript rides "
     "scripts/v1437b32/red_instant_load_probe.txt)")"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "220", "219"
        old_name, new_name = "1.4.37-beta73", "1.4.37-beta72"
    else:
        old_code, new_code = "219", "220"
        old_name, new_name = "1.4.37-beta72", "1.4.37-beta73"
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
                "scripts/adblock_consult_probe_beta69.py",
                "scripts/instant_load_probe_beta72.py"]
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
                     or p == "scripts/repin_gates_1490.py"
                     or p == "scripts/repin_gates_1491.py"
                     or p == "scripts/repin_gates_1492.py"
                     or p == "scripts/repin_gates_1493.py"
                     or p == "scripts/efficiency_lab_beta67.py"
                     or p == "scripts/test_v1494.py"
                     or p == "scripts/instant_load_probe_beta73.py"
                     or p == "scripts/repin_gates_1494.py")]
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
                       "-beta11", "-beta10", "-beta09", "-beta08", "-beta07",
                       "-beta06", "-beta05", "-beta04", "-beta03", "-beta02",
                       "-beta01"]:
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
    print("repin_gates_1494: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
