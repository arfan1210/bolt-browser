#!/usr/bin/env python3
"""repin_gates_1488.py — THE STANDING SWEEP for the v1.4.37-beta67 build:
(a) re-points every gate file's version pins from 213/1.4.37-beta66 to
214/1.4.37-beta67 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips; any "-betaNN-betaNN" double created by an
earlier round's wart law rides untouched mid-chain), and slides every
About-changelog INDEX pin one slot down (the beta67 entry landed at [0]).
(b) THE DATED RE-POINTS (the beta67 shapes — THE EFFICIENCY ROUND):
(1) the WAVE-LAW re-points: the beta63 "fast runs no light stage" pins
(test_v1484's + test_v1485's + test_v1487's) become the beta67 FAST
LIGHT CORE + FIRST-PAINT law (fast stages the light core at launch —
the Fast-4, agmobile included — ONLY easylist defers; the heavy wave
fires on firstPaint, the 10 s idle timer retired for every tier, the
45 s cap the no-page backstop);
(2) the NET-TALLY re-points: test_v1487's D-leg + test_v1438's clear-site
pin become the PER-TAB law (the counters live on Tab — keyed by the
view's own tab, reset at the tab's own start, read at the tab's own
finish; the activity globals RETIRED — the rapid-switch 0/0 corpse).
Follows the 1444 law: the IDEMPOTENCE GUARD (a line noted by THIS sweep
never slides again), longest suffix FIRST, the digit-lookahead guard, and
the sweep never touches itself (nor the frozen predecessor sweeps —
1461/1462/1463/1464/1471/1472/1473/1477/1479/1480/1482/1483/1484/1485/
1486/1487 — nor this round's OWN new files: test_v1488,
efficiency_probe_beta67, efficiency_lab_beta67 — nor ITSELF
(repin_gates_1488: the 1444 law's own clause, the beta67 sweep's
self-touch caught by the pair review).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta67 re-point (2026-12-23): every About-changelog pin "
        "slid one slot down (beta67 landed at [0])")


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
    """THE DATED RE-POINTS (the beta67 shapes). Each edit asserts itself
    against the pristine beta66-era pin forms only (a second run finds
    the new forms already in place and skips). ORDER: the multi-line
    specific rewrites FIRST, the bare literal pairs LAST."""
    pairs = [
        # 1. test_v1487's B-leg wave-law pin -> the beta67 FAST LIGHT
        #    CORE + FIRST-PAINT law (the dated law replacement)
        ("""need('return !"fast".equals(preset);' in FE
     and '!fast && !lightWarmStarted' in FE,
     "the wave law unchanged (fast runs no light stage, no heavy wave — "
     "the single full load IS the first wave, EasyList included)")""",
         """need('!lightWarmStarted && !heavyWarmPending' in FE
     and '"easylist".equals(key)) return;' in FE,
     "the beta67 wave law (dated re-point): fast stages the LIGHT core "
     "at launch (the Fast-4, agmobile included — ONLY easylist defers) "
     "and the heavy wave fires on FIRST-PAINT (the 10 s idle timer "
     "retired; the 45 s cap the no-page backstop)")"""),
        # 2. test_v1484's fast-nowave pin -> the beta67 fast-light-core law
        ("""need('"fast".equals(preset(app))' in FE and "!fast && !lightWarmStarted" in FE,
     "fast runs NO heavy wave (warmAsync never stages — the load IS complete)")""",
         """need('!lightWarmStarted && !heavyWarmPending' in FE
     and '"easylist".equals(key)) return;' in FE,
     "the beta67 fast light core (dated re-point): fast stages the "
     "light legs at launch, easylist rides the firstPaint wave")"""),
        # 3. test_v1485's fast-nowave pin -> the beta67 law
        ("""need('"fast".equals(preset(app))' in FE and '!fast && !lightWarmStarted' in FE,
     "fast runs NO light stage and NO heavy wave (the beta63 law — untouched)")""",
         """need('!lightWarmStarted && !heavyWarmPending' in FE
     and '"easylist".equals(key)) return;' in FE,
     "the beta67 fast light core (dated re-point): the light stage "
     "runs under fast too, ONLY easylist defers to firstPaint")"""),
        # 4. test_v1487's D-leg tally pins -> the PER-TAB law (the
        #    activity globals retired — the 0/0 race dies by construction)
        ("""need('private int netTallyBlocked = 0;' in BA
     and 'private void noteNetTally(boolean blocked)' in BA,
     "the per-page counters + the IO-safe note")""",
         """need('private void noteNetTally(WebView view, boolean blocked)' in BA
     and 'netTallyBlocked' not in BA,
     "the PER-TAB counters + the IO-safe note (beta67 dated re-point: "
     "the counters live on Tab, keyed by the view — the activity "
     "globals RETIRED)")"""),
        ("""need('netTallyBlocked = 0;' in BA and 'netTallyAllowed = 0;' in BA,
     "the reset rides onPageStarted beside the block log")""",
         """need('rst.netBlocked = 0;' in BA and 'rst.netAllowed = 0;' in BA,
     "the reset rides the TAB's own onPageStarted (beta67: keyed by "
     "the starting view's own tab)")"""),
        ("""need('noteNetTally(false); return null; }' in BA or
     ('devAllow(request); noteNetTally(false)' in BA),
     "the early-exit allows count (adblock off / noAds / site disabled)")""",
         """need('devAllow(request); noteNetTally(view, false)' in BA,
     "the early-exit allows count per tab (adblock off / noAds / site "
     "disabled — beta67: the view-keyed note)")"""),
        ("""need('if (rd == null) noteNetTally(false);' in BA
     and 'noteNetTally(true);' in BA,
     "the engine verdict counts both ways (the pass and the refused — "
     "the tunnel-defer too)")""",
         """need('if (rd == null) noteNetTally(view, false);' in BA
     and 'noteNetTally(view, true);' in BA,
     "the engine verdict counts both ways per tab (the pass and the "
     "refused — the tunnel-defer too)")"""),
        # 5. test_v1438's clear-site pin -> the per-tab clear shape (the
        #    LAW unchanged: cleared at every onPageStarted — the shape
        #    moved onto the tab's own counters)
        ("""need("notePageBlock(reqHost, type, rd);" in BA
     and "private final java.util.ArrayDeque<String> pageBlockLog" in BA
     and "pageBlockLog.clear();" in BA
     and "netTallyBlocked = 0;" in BA,
     "THE PER-PAGE BLOCK LOG: recorded at every verdict, cleared at "
     "every onPageStarted (hosts + types only; beta66 — the net tally "
     "resets at the same clear site)")""",
         """need("notePageBlock(reqHost, type, rd);" in BA
     and "private final java.util.ArrayDeque<String> pageBlockLog" in BA
     and "pageBlockLog.clear();" in BA
     and "rst.netBlocked = 0;" in BA,
     "THE PER-PAGE BLOCK LOG: recorded at every verdict, cleared at "
     "every onPageStarted (hosts + types only; beta67 dated re-point — "
     "the per-tab tally resets at the same clear site)")"""),
        # 9. recovery_probe_beta66's tally pin (test_v1487's F-leg
        #    re-runs it on the live tree; the beta67 per-tab law re-point)
        ("""    need('private void noteNetTally(boolean blocked)' in BA
         and '"net tally host="' in BA,
         "4 GREEN: the counters + the per-page tally line")""",
         """    need('private void noteNetTally(WebView view, boolean blocked)' in BA
         and '"net tally host="' in BA,
         "4 GREEN: the counters + the per-page tally line (beta67 "
         "dated re-point: the note is view-keyed — the per-tab law)")"""),
        # 10. v1440's CACHE-HEAL marker + v1451's LIVE-STATE guards ->
        #     the beta67 shapes (the laws SURVIVE: the dedup legs carry
        #     the fire-time guards; the first-visit capability leg keeps
        #     its own 2.5 s heal — the uppercase markers retired with
        #     the stable-host cascade)
        ("""need("THE CACHE HEAL" in BA and "dark cache-heal" in BA,
     "a wrong native-dark verdict heals (invert + the cache entry fixed)")""",
         """need("dark cache-heal" in BA and "dark dedup-force " in BA
     and "dark dedup-strip " in BA,
     "a wrong verdict heals (beta67 dated re-point: the stable-cached "
     "hosts heal at document rate through the dedup flip gates; the "
     "first-visit capability leg keeps its 2.5 s heal)")"""),
        ("""need("THE LIVE-STATE GUARD" in BA,
     "the 2.5 s cache-heal leg re-checks the dark state at fire time")""",
         """need("the live-state guard (the beta31 law)" in BA,
     "the fire-time guards re-check the dark state (beta67 dated "
     "re-point: the dedup confirm legs carry the beta31 law)")"""),
        ("""need("if (!siteDarkNow(fhost)) return;" in BA,
     "the heal leg never re-inverts an OFF host")""",
         """need("if (!siteDarkNow(dhost)) return;" in BA
     and "if (!siteDarkNow(lhost2)) return;" in BA,
     "the heal/confirm legs never re-invert an OFF host (beta67 dated "
     "re-point: both dedup arms carry the guard)")"""),
        # 6. THE LIGHT-WAVE FILTER literal (test_v1483 + test_v1484 +
        #    weight_probe_beta62 pin the beta62 one-literal shape; the
        #    beta67 body splits it per-branch under the fast core rule —
        #    the non-Fast split PRESERVED, the fast branch names the
        #    easylist-only deferral)
        ("""need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)" in FE,
     "the light-wave job filter: a giant never rides wave 1")""",
         """need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "text.length() > LIGHT_WAVE_MAX" in FE
     and '"fast".equals(sPreset)' in FE,
     "the light-wave job filter (beta67 dated re-point): the non-Fast "
     "LIGHT_WAVE_MAX split preserved; the fast branch defers ONLY "
     "easylist to the firstPaint wave")"""),
        ("""need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)" in FE,
     "the two-wave warm's light-wave job filter untouched (non-Fast)")""",
         """need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "text.length() > LIGHT_WAVE_MAX" in FE
     and '"fast".equals(sPreset)' in FE,
     "the two-wave warm's light-wave job filter (beta67 dated "
     "re-point): the non-Fast split preserved; fast's own rule "
     "defers only easylist")"""),
        ("""    need('LIGHT_WAVE_MAX = 400_000L' in FE and 'addBuiltinJob' in FE
         and 'lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)' in FE,
         '2 GREEN: the light-wave job filter (a giant never rides wave 1)')""",
         """    need('LIGHT_WAVE_MAX = 400_000L' in FE and 'addBuiltinJob' in FE
         and 'text.length() > LIGHT_WAVE_MAX' in FE
         and '"fast".equals(sPreset)' in FE,
         '2 GREEN (beta67 dated re-point): the light-wave job filter '
         '(the non-Fast split preserved; fast defers only easylist)')"""),
        # 7. test_v1483's per-key builtinList pin -> the beta67 key
        #    param (the beta33 ladder's law rides, the call gained
        #    the key)
        ("""need("addBuiltinJob(jobs, lightStage, builtinList(c, p, \\"antiafk\\"), \\"Anti-adblock killer\\");" in FE,
     "the pinned per-key builtinList shapes survive (the beta33 ladder's law)")""",
         """need("addBuiltinJob(jobs, lightStage, \\"antiafk\\", builtinList(c, p, \\"antiafk\\"), \\"Anti-adblock killer\\");" in FE,
     "the pinned per-key builtinList shapes survive (the beta33 "
     "ladder's law; beta67 dated re-point: the call gained the key "
     "param for the fast-light-core rule)")"""),
        # 8. preset_probe_beta63's fast-no-stage pin -> the beta67 law
        ("""    need('"fast".equals(preset(app))' in FE and '!fast && !lightWarmStarted' in FE,
         '2 GREEN: fast runs NO heavy wave (warmAsync never stages — the load IS complete)')""",
         """    need('!lightWarmStarted && !heavyWarmPending' in FE
         and '"easylist".equals(key)) return;' in FE,
         '2 GREEN (beta67 dated re-point): fast stages the LIGHT core '
         '(easylist alone defers — the firstPaint wave carries it)')"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "214", "213"
        old_name, new_name = "1.4.37-beta67", "1.4.37-beta66"
    else:
        old_code, new_code = "213", "214"
        old_name, new_name = "1.4.37-beta66", "1.4.37-beta67"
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
                     or p == "scripts/repin_gates_1487.py"
                     or p == "scripts/repin_gates_1488.py"
                     or p == "scripts/test_v1488.py"
                     or p == "scripts/efficiency_probe_beta67.py"
                     or p == "scripts/efficiency_lab_beta67.py")]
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
