#!/usr/bin/env python3
"""repin_gates_1487.py — THE STANDING SWEEP for the v1.4.37-beta66 build:
(a) re-points every gate file's version pins from 213/1.4.37-beta66-beta65
to 213/1.4.37-beta66 in every shape they were ever written (the plain
pins, the regex-escaped names, the group-compare forms, the paired
message labels, and the accumulated version-chain messages — the
wart-aware law: only the LEADING element flips; any "-betaNN-betaNN"
double created by an earlier round's wart law rides untouched
mid-chain), and slides every About-changelog INDEX pin one slot down
(the beta66 entry landed at [0]).
(b) THE DATED RE-POINTS (the beta66 shapes — the regression-recovery
round): (1) the webkit REVERT 1.18.0->1.15.0 (the beta65 bump was needed
only for the startUpWebView API this round removes — the PRECONNECT
surface verified present in the 1.15.0 jar); (2) the startUpWebView-call
pins -> THE REMOVED LAW (the ordering-flaw corpse: the app-start diag
block loaded the provider on main and defeated the off-thread init —
the call is gone, the api=removed evidence line rides instead); (3) the
Fast-composition pin -> THE REBALANCED LAW (fast = the 4 light legs +
EASYLIST — the display-ad core, the owner's adblock intuition). Follows
the 1444 law: the IDEMPOTENCE GUARD (a line noted by THIS sweep never
slides again), longest suffix FIRST, the digit-lookahead guard, and the
sweep never touches itself (nor the frozen predecessor sweeps — 1461/
1462/1463/1464/1471/1472/1473/1477/1479/1480/1482/1483/1484/1485/1486 —
nor this round's OWN new files: test_v1487, recovery_probe_beta66).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta66 re-point (2026-12-23): every About-changelog pin "
        "slid one slot down (beta66 landed at [0])")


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
    """THE DATED RE-POINTS (the beta66 shapes). Each edit asserts itself
    against the pristine beta65-era pin forms only (a second run finds
    the new forms already in place and skips). ORDER: the multi-line
    specific rewrites FIRST (their old texts carry the 1.18.0 literal
    verbatim), the GLOBAL webkit literal LAST (it catches test_v1460
    and any stragglers once the specific rewrites have already claimed
    their own copies)."""
    pairs = [
        # 1. test_v1486's C-leg webkit need (the message + the condition
        #    both re-point to the beta66 revert law)
        ("""need("implementation 'androidx.webkit:webkit:1.18.0'" in GRADLE,
     "androidx.webkit 1.15.0 -> 1.18.0 (the startUpWebView + "
     "speculative-loading surface)")""",
         """need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE,
     "androidx.webkit back at 1.15.0 (the beta66 revert — the beta65 "
     "bump was needed only for the removed startup API)")"""),
        # 2. THE startUpWebView REMOVED LAW — test_v1486's C-leg pins
        #    (the official-call + the ordering pair + the api lines) become
        #    the beta66 pins: no call, the api=removed line, the prewarm
        #    still the damper
        ("""need('WebViewCompat.startUpWebView' in APP
     and 'WebViewStartUpConfig.Builder(' in APP,
     "the official startup call (the background-executor recipe)")""",
         """need('WebViewCompat.startUpWebView' not in APP
     and 'WebViewStartUpConfig.Builder(' not in APP,
     "the startup call is REMOVED (beta66: the app-start diag block "
     "loaded the provider on main and defeated the off-thread init)")"""),
        ("""need(APP.find('WebViewCompat.startUpWebView')
         > APP.find('setDataDirectorySuffix'),
     "the suffix-first law holds (the call sits AFTER the incognito suffix)")""",
         """need('"startup webview api=removed"' in APP,
     "the revert's own evidence line (once per process — beta66)")"""),
        ("""need(APP.find('WebViewCompat.startUpWebView')
         < APP.find('"app start v'),
     "the call sits BEFORE the provider-loading app-start diag block")""",
         """need('"startup webview api=1 ms="' not in APP,
     "the api=1/api=0 lines are gone with the call (the beta66 revert)")"""),
        ("""need('"startup webview api=1 ms="' in APP and '"startup webview api=0 cls="' in APP,
     "the api=1/api=0 lines (the refusal names its class)")""",
         """need('"startup webview api=removed"' in APP
     and '"startup webview api=1 ms="' not in APP,
     "the api=removed line replaces the api=1/api=0 pair (the beta66 "
     "revert — the provider race dies)")"""),
        # 3. the beta65 probe's own leg-3 GREEN block becomes the removed law
        #    (the probe re-runs on the beta66 tree from test_v1486's section F)
        ("""    need("implementation 'androidx.webkit:webkit:1.18.0'" in GRADLE,
         "3 GREEN: androidx.webkit 1.15.0 -> 1.18.0")
    need('WebViewCompat.startUpWebView' in APP,
         "3 GREEN: the official startup call exists")
    need(APP.find('WebViewCompat.startUpWebView') > APP.find('setDataDirectorySuffix')
         and APP.find('WebViewCompat.startUpWebView') < APP.find('"app start v'),
         "3 GREEN: the ordering law (after the suffix, before the "
         "provider-loading diag block)")
    need('"startup webview api=1 ms="' in APP and '"startup webview api=0 cls="' in APP,
         "3 GREEN: the api=1/api=0 evidence lines")""",
         """    need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE,
         "3 GREEN (beta66 re-point): androidx.webkit back at 1.15.0 — "
         "the bump was needed only for the removed startup API")
    need('WebViewCompat.startUpWebView' not in APP,
         "3 GREEN (beta66 re-point): the startup call is REMOVED (the "
         "ordering flaw — the provider race the revert kills)")
    need('"startup webview api=removed"' in APP,
         "3 GREEN (beta66 re-point): the revert's evidence line rides")
    need('"startup webview api=1 ms="' not in APP,
         "3 GREEN (beta66 re-point): the api=1 line is gone with the call")"""),
        # 4. THE FAST REBALANCE (ROOT 2): test_v1484's composition pin now
        #    requires the easylist term (the display-ad core — the beta66
        #    law: fast = the 4 light legs + EasyList)
        ("""need("public static boolean presetListOn(String preset, String key)" in FE
     and '"antiafk".equals(key) || "peterlowe".equals(key)' in FE
     and '"agurltrack".equals(key) || "agmobile".equals(key)' in FE,
     "fast = ak+pl+au+am (the four light legs — the live table's own words)")""",
         """need("public static boolean presetListOn(String preset, String key)" in FE
     and '"antiafk".equals(key) || "peterlowe".equals(key)' in FE
     and '"agurltrack".equals(key) || "agmobile".equals(key)' in FE
     and '|| "easylist".equals(key);' in FE,
     "fast = ak+pl+au+am+el (the beta66 rebalance: the 4 light legs + "
     "EasyList — the display-ad core, blocked from page 1)")"""),
        # 6. the v1438 per-page-block-log pin: the onPageStarted clear
        #    site grew the beta66 net-tally reset (the multi-line
        #    synchronized block replaced the one-line literal — the
        #    LAW unchanged: cleared at every onPageStarted)
        ("""need("notePageBlock(reqHost, type, rd);" in BA
     and "private final java.util.ArrayDeque<String> pageBlockLog" in BA
     and "synchronized (pageBlockLog) { pageBlockLog.clear(); }" in BA,
     "THE PER-PAGE BLOCK LOG: recorded at every verdict, cleared at "
     "every onPageStarted (hosts + types only)")""",
         """need("notePageBlock(reqHost, type, rd);" in BA
     and "private final java.util.ArrayDeque<String> pageBlockLog" in BA
     and "pageBlockLog.clear();" in BA
     and "netTallyBlocked = 0;" in BA,
     "THE PER-PAGE BLOCK LOG: recorded at every verdict, cleared at "
     "every onPageStarted (hosts + types only; beta66 — the net tally "
     "resets at the same clear site)")"""),
        # 5. the GLOBAL webkit literal LAST (test_v1460's pin restores the
        #    original v1460 value 1.15.0 — the beta65 sweep had moved it)
        ("implementation 'androidx.webkit:webkit:1.18.0'",
         "implementation 'androidx.webkit:webkit:1.15.0'"),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "213", "212"
        old_name, new_name = "1.4.37-beta66", "1.4.37-beta65"
    else:
        old_code, new_code = "212", "213"
        old_name, new_name = "1.4.37-beta65", "1.4.37-beta66"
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
                "scripts/fast_truth_probe_beta64.py",
                "scripts/instant_speed_probe_beta65.py"]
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
                     or p == "scripts/test_v1487.py"
                     or p == "scripts/recovery_probe_beta66.py")]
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
        s = s.replace(old_code + " / 1.4.37-beta66-beta65",
                      new_code + " / 1.4.37-beta66-beta65")
        s = s.replace(old_code + "/1.4.37-beta65-beta65",
                      new_code + "/1.4.37-beta66-beta65")
        s = s.replace(old_code + " / 1.4.37-beta66-beta64",
                      new_code + " / 1.4.37-beta66-beta64")
        s = s.replace(old_code + "/1.4.37-beta65-beta64",
                      new_code + "/1.4.37-beta66-beta64")
        s = s.replace(old_code + " / 1.4.37-beta66-beta63",
                      new_code + " / 1.4.37-beta66-beta63")
        s = s.replace(old_code + "/1.4.37-beta65-beta63",
                      new_code + "/1.4.37-beta66-beta63")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta65", "-beta64", "-beta63", "-beta62", "-beta61",
                       "-beta60", "-beta59", "-beta58", "-beta57", "-beta56",
                       "-beta55", "-beta54", "-beta53", "-beta52", "-beta51",
                       "-beta50", "-beta49", "-beta48", "-beta47", "-beta46",
                       "-beta45", "-beta44", "-beta43", "-beta42", "-beta41",
                       "-beta40", "-beta39", "-beta38", "-beta37", "-beta36",
                       "-beta35", "-beta34", "-beta33", "-beta32", "-beta31",
                       "-beta30", "-beta29", "-beta28", "-beta27", "-beta26",
                       "-beta25", "-beta24", "-beta23", "-beta22", "-beta21",
                       "-beta20", "-beta19", "-beta18", "-beta17", "-beta16",
                       "-beta15", "-beta14", "-beta13", "-beta12", "-beta11",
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
        # ---- THE DATED RE-POINTS (the beta66 shapes; skip in restore)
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
