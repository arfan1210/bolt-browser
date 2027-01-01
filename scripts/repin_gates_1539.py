#!/usr/bin/env python3
"""repin_gates_1539.py — THE STANDING SWEEP for v1.4.37-beta118 (the
emergency YouTube fix, 2027-01-02): re-points every older gate/probe
CURRENT-version pin 265/"1.4.37" -> 266/"1.4.37-beta118" in every shape
(the 265/"1.4.37" pins are the stable ceremony's — that stable was never
released: its run was cancelled on this defect); relabels the CI
Robolectric baseline 320/0/0/3 -> 324/0/0/3 (beta118: SiteBreakageGateTest
+4); re-points the live rungs onto instant_load_probe_beta118.
THE TALLY/VERSIONCODE DIVERGENCE LAW (standing since beta113): the
Robolectric tally (324) and the versionCode (266) diverge — every tally-
shaped needle is audited by hand with a dated note.
Idempotent; never touches itself or its own new probe/gate. The previous
rung (test_v1538) and ITS probe keep each other (the beta117 pair)."""
import glob
import os
import sys

OWN = ["scripts/test_v1539.py", "scripts/instant_load_probe_beta118.py",
       "scripts/repin_gates_1539.py",
       # the previous round probe carries a HAND re-point for its CHANGELOG-top
       # needle (three entries: beta118 on top, the unpublished stable, beta117)
       "scripts/instant_load_probe_beta117.py"]

def dated_repoints(s):
    for old, new in (
        ("instant_load_probe_beta117.py", "instant_load_probe_beta118.py"),
        ("instant_load_probe_beta117", "instant_load_probe_beta118"),
        ('"320/0/0/3; beta117"', '"324/0/0/3; beta118"'),
        ('== "320"', '== "324"'),
        ('tally 320/0/0/3', 'tally 324/0/0/3'),
        ('byte-identical with the 320/0/0/3 label',
         'byte-identical with the 324/0/0/3 label'),
        ('r"(\\d+)/0/0/3; beta117"', 'r"(\\d+)/0/0/3; beta118"'),
        ('RED-on-pristine-beta116 instrument', 'RED-on-pristine-beta117 instrument'),
        ('the beta117 probe RETIRES', 'the beta118 probe RETIRES'),
        ('m2.group(1) == "1.4.37"', 'm2.group(1) == "1.4.37-beta118"'),
    ):
        s = s.replace(old, new)
    return s


def main():
    # (the CI label was relabeled by hand before this sweep — both copies are
    #  byte-identical and parse as YAML; the tally-shaped needles follow below)
    old_code, new_code = "265", "266"
    old_name, new_name = "1.4.37", "1.4.37-beta118"
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + sorted(glob.glob("scripts/beta9*_round.py"))
             + sorted(glob.glob("scripts/test_beta9*_round.py"))
             + sorted(glob.glob("scripts/instant_load_probe_beta*.py"))
             + [p for p in (
                 "scripts/preset_probe_beta63.py", "scripts/weight_probe_beta62.py",
                 "scripts/recovery_probe_beta66.py", "scripts/dark_stability_probe_beta59.py",
                 "scripts/dark_depth_probe_beta60.py", "scripts/dark_tcsync_probe_beta61.py",
                 "scripts/dark_svg_probe_beta52.py", "scripts/dark_svg_probe_beta53.py",
                 "scripts/dark_svg_probe_beta54.py", "scripts/fast_truth_probe_beta64.py",
                 "scripts/instant_speed_probe_beta65.py", "scripts/efficiency_probe_beta67.py",
                 "scripts/realimpact_probe_beta68.py", "scripts/adblock_consult_probe_beta69.py",
                 "scripts/instant_load_probe_beta72.py", "scripts/instant_load_probe_beta73.py",
                 "scripts/instant_load_probe_beta74.py", "scripts/instant_load_probe_beta76.py",
                 "scripts/instant_load_probe_beta77.py", "scripts/instant_load_probe_beta79.py",
                 "scripts/instant_load_probe_beta104.py", "scripts/instant_load_probe_beta105.py",
                 "scripts/instant_load_probe_beta106.py", "scripts/instant_load_probe_beta107.py",
                 "scripts/tinyasr_finish_probe_beta110.py")]
             if p not in OWN and os.path.abspath(p) != os.path.abspath(__file__)]
    changed = []
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except OSError:
            continue
        orig = src
        s = src
        # THE VERSIONCODE SHAPES (version-shaped only)
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # THE NAME: EXACT PIN SHAPES ONLY. The old name is the bare series
        # name "1.4.37", so every generic "prefix + suffix" shape the older
        # sweeps used would also rewrite historical and lineage strings
        # (the first ladder run: 70 history gates red) — none is used here.
        s = s.replace('versionName "' + old_name + '"', 'versionName "' + new_name + '"')
        s = s.replace('versionName `' + old_name + '`', 'versionName `' + new_name + '`')
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace('"' + old_name + '")', '"' + new_name + '")')
        s = s.replace("'" + old_name + "' in ", "'" + new_name + "' in ")
        s = s.replace('m2.group(1) == "' + old_name + '"', 'm2.group(1) == "' + new_name + '"')
        s = s.replace("## [" + old_name + "]", "## [" + new_name + "]")
        # the REGEX-ESCAPED name at a versionName pin: r'versionName\s+"1\.4\.37"'
        # (the escaped name immediately followed by the closing quote — a
        # lineage string is never followed by one)
        s = s.replace(old_name.replace(".", "\\.") + '"', new_name.replace(".", "\\.") + '"')
        s = s.replace("\\[" + old_name.replace(".", "\\.") + "\\]",
                      "\\[" + new_name.replace(".", "\\.") + "\\]")
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1539: %d files re-pointed %s/%s -> %s/%s"
          % (len(changed), old_code, old_name, new_code, new_name))
    print("idempotence: run again — every count should be 0")
    print("TALLY-DIVERGENCE AUDIT: the sweep never touches a == NNN pair that")
    print("means the TALLY (324) — those are pinned by hand with dated notes")


if __name__ == "__main__":
    main()
