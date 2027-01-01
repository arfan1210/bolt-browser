#!/usr/bin/env python3
"""repin_gates_1492.py — THE STANDING SWEEP for the v1.4.37-beta71 build:
(a) re-points every gate file's version pins from 217/1.4.37-beta70 to
218/1.4.37-beta71 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta71 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the brain's beta71
brief): test_v1491 (rung #162) section A pins the OLD bar shape and
re-points to the beta71 law — the start-anchor + the first-usable clamp
+ the watchdog ternary + the ADDed start-arm pin; section G's probe
re-points to instant_load_probe_beta71.py (the beta70 probe is RETIRED
behind the beta71 probe per the brief's own option — it carries the
beta70-era sim whose numbers describe the superseded law; the sweep's
version-pin bump alone keeps it current as the standing convention
dictates). Any seg-window drift the new code lines cause in older rungs
is named by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1491 — nor this round's OWN new files:
test_v1492, instant_load_probe_beta71, repin_gates_1492). Predecessor
files test_v1491 + instant_load_probe_beta70 ARE swept this round (the
beta70 lesson: a carried-over exclusion left a predecessor unpinned and
the ladder caught it).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta71 re-point (2026-12-24): every About-changelog pin "
        "slid one slot down (beta71 landed at [0])")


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
    """THE DATED RE-POINTS (the beta70-era shapes). Each edit asserts
    itself against the pristine beta70-era pin forms only (a second run
    finds the new forms already in place and skips)."""
    pairs = [
        # 1. test_v1491's section-A base-formula pin: the OLD bar shape
        #    (max(commit, dark) + 400, no commit gate on the completion)
        #    re-points to the beta71 law — the start anchor + the
        #    first-usable clamp + the commit-gated usable completion.
        ("""need("final long base = Math.max(t.uxCommitAt, t.uxDarkAt);" in BA
     and "if (now >= base + 400L) {" in BA
     and "completeLoadBar(t, w, \\"usable\\")" in BA,
     "usable = max(commit, last-dark) + ~400 ms — the same clock the "
     "ux-nav usable= field names")""",
         """need("if (t.uxStartAt <= 0L) return;" in BA
     and "Math.min(t.uxDarkAt, commit + 1200L)" in BA
     and "if (commit > 0L && now >= base + 400L) {" in BA
     and "completeLoadBar(t, w, \\"usable\\")" in BA,
     "beta71 re-point: usable anchors at START (the strand hole closed "
     "— the deadline always reachable); the FIRST-USABLE CLAMP caps the "
     "dark settle at commit+1200 (a late dark correction never pushes "
     "usable past it); usable completes ONLY with a commit")"""),
        # 2. test_v1491's deadline pin: bar=timeout gains the watchdog
        #    ternary (the commit-less backstop class named).
        ("""need("(t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L" in BA
     and "t.uxStartAt + 12000L" in BA
     and "completeLoadBar(t, w, \\"timeout\\")" in BA,
     "the hard deadline (finish+2.5 s / start+12 s) — the poll always "
     "terminates, the bar never strands (bar=timeout names the class)")""",
         """need("(t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L" in BA
     and "t.uxStartAt + 12000L" in BA
     and "completeLoadBar(t, w, commit > 0L ? \\"timeout\\" : \\"watchdog\\")" in BA,
     "the hard deadline (finish+2.5 s / start+12 s) — the poll always "
     "terminates, the bar never strands (beta71 re-point: bar=timeout "
     "the committed-slow class | bar=watchdog the COMMIT-LESS backstop "
     "class — the bmd strand's own name)")"""),
        # 3. THE ADDED START-ARM pin rides behind the re-arm-site pin
        #    (the ADD the beta71 brief demands for test_v1491).
        ("""need("uxPollBar(uxc, view);" in BA
     and "if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);" in BA
     and "if (rt.uxBarAt == 0L) uxPollBar(rt, view);" in BA,
     "the re-arm sites: the commit stamp + the dark mutations (both "
     "arms) + the finish backstop — the settle tail rides the clock")""",
         """need("uxPollBar(uxc, view);" in BA
     and "if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);" in BA
     and "if (rt.uxBarAt == 0L) uxPollBar(rt, view);" in BA,
     "the re-arm sites: the commit stamp + the dark mutations (both "
     "arms) + the finish backstop — the settle tail rides the clock")
need("uxPollBar(rst, view);" in BA
     and "the watchdog arms at START" in BA,
     "beta71 re-point: THE START-ARM rides onPageStarted's per-nav "
     "reset — the poll is armed from the document's own start, the "
     "deadline reachable even without a commit (the bmd strand class)")"""),
        # 4. Section G's probe re-point: the beta70 probe RETIRES behind
        #    the beta71 probe (the brief's own option).
        ("""r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta70.py")],
                   capture_output=True, text=True)""",
         """r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta71.py")],
                   capture_output=True, text=True)"""),
        ("""need(r.returncode == 0,
     "the instant-load probe is GREEN (the bar completes at the usable "
     "point over the owner's own field numbers; the ad-probe + the E2 "
     "stand-down pinned; RED was 22 failures on the pristine beta69 "
     "tree — the transcript rides scripts/v1437b29/)")""",
         """need(r.returncode == 0,
     "the beta71 robust-bar probe is GREEN (the start-anchored "
     "watchdog + the first-usable clamp + the immediate-hide mark + "
     "the tcpix retirement; RED was 11 failures on the pristine "
     "beta70 tree — the transcript rides "
     "scripts/v1437b30/red_instant_load_probe.txt)")"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "217", "218"
        old_name, new_name = "1.4.37-beta70", "1.4.37-beta71"
    else:
        old_code, new_code = "217", "218"
        old_name, new_name = "1.4.37-beta70", "1.4.37-beta71"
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
                     or p == "scripts/test_v1492.py"
                     or p == "scripts/instant_load_probe_beta71.py")]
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
