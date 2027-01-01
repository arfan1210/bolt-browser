#!/usr/bin/env python3
"""repin_gates_1486.py — THE STANDING SWEEP for the v1.4.37-beta65 build:
(a) re-points every gate file's version pins from 212/1.4.37-beta65-beta64 to
212/1.4.37-beta65 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips; any "-betaNN-betaNN" double created by an
earlier round's wart law rides untouched mid-chain), and slides every
About-changelog INDEX pin one slot down (the beta65 entry landed at [0]).
(b) THE DATED RE-POINTS (the beta65 shapes): the strip count 7->8 (the
cached-force hysteresis's confirm leg is the EIGHTH darkStripJs branch —
the LAW unchanged), the webkit bump 1.15.0->1.18.0 (the startUpWebView
API), the test_v1465 res2-seg window 11000->22000 + the v1464/v1465
verdict-native-dark flip-window tails 400->6200 (the hysteresis block
pushed the audit/count/strip lines past the old windows — the standing
seg-window class; the ordering LAW unchanged). Follows the 1444 law: the
IDEMPOTENCE GUARD (a line noted by THIS sweep never slides again),
longest suffix FIRST, the digit-lookahead guard, and the sweep never
touches itself (nor the frozen predecessor sweeps — 1461/1462/1463/1464/
1471/1472/1473/1477/1479/1480/1482/1483/1484/1485 — nor this round's OWN
new files: test_v1486, instant_speed_probe_beta65).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta65 re-point (2026-12-23): every About-changelog pin "
        "slid one slot down (beta65 landed at [0])")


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
    """THE DATED RE-POINTS (the beta65 shapes). Each edit asserts itself
    against the pristine beta64-era pin forms only (a second run finds
    the new forms already in place and skips)."""
    pairs = [
        # 1. the late-flip's cached-force hysteresis confirm leg is the
        #    EIGHTH darkStripJs() branch in BrowserActivity — the
        #    strip-count pins ride 7->8 (the LAW unchanged: every
        #    dark-resolved branch pulls Bolt's own paint only)
        ('BA.count("MediaHook.darkStripJs()") == 7',
         'BA.count("MediaHook.darkStripJs()") == 8'),
        # 2. androidx.webkit 1.15.0 -> 1.18.0 (the startUpWebView API +
        #    the speculative-loading surface — leg B's own bump)
        ("implementation 'androidx.webkit:webkit:1.15.0'",
         "implementation 'androidx.webkit:webkit:1.18.0'"),
        # 3. the hysteresis block pushed the audit/count lines past the
        #    res2-seg's 11000 window end (the standing seg-window class;
        #    the ordering LAW unchanged: strip < audit < count)
        ('seg(BA, "w.evaluateJavascript(MediaHook.darkIsNowJs(), res2 -> {", 11000)',
         'seg(BA, "w.evaluateJavascript(MediaHook.darkIsNowJs(), res2 -> {", 22000)'),
        # 4. the first "(verdict native-dark)" anchor moved into the
        #    confirm leg — the v1464/v1465 flip-window tails widen to
        #    keep the beta44 shapes inside (the beta48 3300 head holds)
        ('BA[max(0, vj - 3300):vj + 400]',
         'BA[max(0, vj - 3300):vj + 6200]'),
        # 5. the instant-seed evidence line pushed the seed-reason pins
        #    past the 5200 window (v1467's SEED-FIRST seg — the standing
        #    seg-window class; the arms' LAW unchanged)
        ('seg(BA, "THE SEED-FIRST LAW", 5200)',
         'seg(BA, "THE SEED-FIRST LAW", 6200)'),
        # 6. THE BETA65 LAW ITSELF, pinned where the beta59-era gates said
        #    "darkInvertNow untouched by the hysteresis": the async-dark
        #    net STAYS single-read for UNKNOWN verdicts — the beta65
        #    hysteresis gates the CACHED-FORCE strip only, so the ONLY
        #    darkReadHyst occurrences inside darkInvertNow are the two
        #    cached-force hysteresis forms (the gate + the confirm's
        #    strip condition) — removing them leaves none (v1479 + the
        #    stability probe's double/single-quoted pins)
        ('need("darkReadHyst" not in diseg and "dark flip-hold " not in diseg,',
         'need("dark flip-hold " not in diseg and "darkReadHyst" not in diseg.replace("if (cachedForce && !darkReadHyst(", "").replace("if (stillDark && darkReadHyst(", ""),'),
        ("need('darkReadHyst' not in diseg and 'dark flip-hold ' not in diseg,",
         "need('dark flip-hold ' not in diseg and 'darkReadHyst' not in diseg.replace('if (cachedForce && !darkReadHyst(', '').replace('if (stillDark && darkReadHyst(', ''),"),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "212", "211"
        old_name, new_name = "1.4.37-beta65", "1.4.37-beta64"
    else:
        old_code, new_code = "211", "212"
        old_name, new_name = "1.4.37-beta64", "1.4.37-beta65"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + ["scripts/preset_probe_beta63.py",
                "scripts/dark_stability_probe_beta59.py",
                "scripts/dark_depth_probe_beta60.py",
                "scripts/dark_tcsync_probe_beta61.py",
                "scripts/dark_svg_probe_beta52.py",
                "scripts/dark_svg_probe_beta53.py",
                "scripts/dark_svg_probe_beta54.py",
                "scripts/fast_truth_probe_beta64.py"]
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
                     or p == "scripts/test_v1486.py"
                     or p == "scripts/instant_speed_probe_beta65.py")]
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
        s = s.replace(old_code + " / 1.4.37-beta65-beta63",
                      new_code + " / 1.4.37-beta65-beta63")
        s = s.replace(old_code + "/1.4.37-beta64-beta63",
                      new_code + "/1.4.37-beta65-beta63")
        s = s.replace(old_code + " / 1.4.37-beta65-beta62",
                      new_code + " / 1.4.37-beta65-beta62")
        s = s.replace(old_code + "/1.4.37-beta64-beta62",
                      new_code + "/1.4.37-beta65-beta62")
        s = s.replace(old_code + " / 1.4.37-beta65-beta61",
                      new_code + " / 1.4.37-beta65-beta61")
        s = s.replace(old_code + "/1.4.37-beta64-beta61",
                      new_code + "/1.4.37-beta65-beta61")
        s = s.replace(old_code + " / 1.4.37-beta65-beta60",
                      new_code + " / 1.4.37-beta65-beta60")
        s = s.replace(old_code + "/1.4.37-beta64-beta60",
                      new_code + "/1.4.37-beta65-beta60")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta63", "-beta62", "-beta61", "-beta60", "-beta59",
                       "-beta58", "-beta57", "-beta56", "-beta55", "-beta54",
                       "-beta53", "-beta52", "-beta51", "-beta50", "-beta49",
                       "-beta48", "-beta47", "-beta46", "-beta45", "-beta44",
                       "-beta43", "-beta42", "-beta41", "-beta40", "-beta39",
                       "-beta38", "-beta37", "-beta36", "-beta35", "-beta34",
                       "-beta33", "-beta32", "-beta31", "-beta30", "-beta29",
                       "-beta28", "-beta27", "-beta26", "-beta25", "-beta24",
                       "-beta23", "-beta22", "-beta21", "-beta20", "-beta19",
                       "-beta18", "-beta17", "-beta16", "-beta15", "-beta14",
                       "-beta13", "-beta12", "-beta11", "-beta9", "-beta8",
                       "-beta7", "-beta6", "-beta5", "-beta4", "-beta3",
                       "-beta2", ""]:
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
        # ---- THE DATED RE-POINTS (the beta65 shapes; skip in restore)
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
