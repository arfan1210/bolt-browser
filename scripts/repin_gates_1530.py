#!/usr/bin/env python3
"""repin_gates_1530.py — THE STANDING SWEEP for v1.4.37-beta109:
re-points every older gate/probe version pin 255/1.4.37-beta108 ->
256/1.4.37-beta109 in every shape; re-points live rungs onto
instant_load_probe_beta109; relabels both CI copies' Robolectric baseline
211/0/0/3 -> 216/0/0/3 (beta109: +5 — SettingsParityTest + SplitPaneBarsTest).
Idempotent; never touches itself or its own new probe/gate."""
import glob
import os
import sys

OWN = ["scripts/test_v1530.py", "scripts/instant_load_probe_beta109.py",
       "scripts/repin_gates_1530.py"]

SUFFIXES = ["-beta%d" % n for n in range(108, -1, -1)]

LAB_OLD = "(the local baseline: 211/0/0/3; beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107:"
LAB_NEW = "(the local baseline: 216/0/0/3; beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107:"


def dated_repoints(s):
    for old, new in (
        ("instant_load_probe_beta108.py", "instant_load_probe_beta109.py"),
        ("instant_load_probe_beta108", "instant_load_probe_beta109"),
        (LAB_OLD, LAB_NEW),
        ('"211/0/0/3; beta108"', '"216/0/0/3; beta109"'),
        ('== "211"', '== "216"'),
        ('tally 211/0/0/3', 'tally 216/0/0/3'),
        ('byte-identical with the 211/0/0/3 label',
         'byte-identical with the 216/0/0/3 label'),
        ('r"(\\d+)/0/0/3; beta108"', 'r"(\\d+)/0/0/3; beta109"'),
        ('RED-on-pristine-beta107 instrument', 'RED-on-pristine-beta108 instrument'),
        ('the beta108 probe RETIRES', 'the beta109 probe RETIRES'),
        ('m2.group(1) == "1.4.37-beta108"', 'm2.group(1) == "1.4.37-beta109"'),
        ('"481/0/0/3; beta108"', '"481/0/0/3; beta109"'),
    ):
        s = s.replace(old, new)
    return s


def main():
    old_code, new_code = "255", "256"
    old_name, new_name = "1.4.37-beta108", "1.4.37-beta109"
    for p in (".github/workflows/release.yml", "scripts/ci/release.yml"):
        if not os.path.exists(p):
            continue
        src = open(p, encoding="utf8").read()
        if LAB_OLD in src:
            open(p, "w", encoding="utf8").write(src.replace(LAB_OLD, LAB_NEW))
            print("relabeled", p)
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + sorted(glob.glob("scripts/beta9*_round.py"))
             + sorted(glob.glob("scripts/test_beta9*_round.py"))
             + sorted(glob.glob("scripts/instant_load_probe_beta*.py"))
             if p not in OWN and os.path.abspath(p) != os.path.abspath(__file__)]
    changed = []
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except OSError:
            continue
        orig = src
        s = src
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace(old_name + " (app/build.gradle)", new_name + " (app/build.gradle)")
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        s = s.replace("## [" + old_name + "]", "## [" + new_name + "]")
        for suffix in SUFFIXES:
            pat = old_name + suffix
            if pat in s and (new_name + suffix) not in s:
                idx = 0
                while True:
                    i = s.find(pat, idx)
                    if i < 0:
                        break
                    end = i + len(pat)
                    if end >= len(s) or not s[end].isdigit():
                        s = s[:i] + new_name + suffix + s[end:]
                        idx = i + len(new_name) + len(suffix)
                    else:
                        idx = end
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1530: %d files re-pointed %s/%s -> %s/%s"
          % (len(changed), old_code, old_name, new_code, new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
