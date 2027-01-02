#!/usr/bin/env python3
"""repin_gates_stable.py — THE STABLE SWEEP for v1.4.37 (2027-01-01):
re-points every gate/probe CURRENT-version pin 264/"1.4.37-beta117" ->
265/"1.4.37" (the stable ceremony; the owner's directive).
Deliberately NOT done (audited, each for cause):
  - NO tally relabel: the "320/0/0/3; beta117:" label describes the
    SUITE COMPOSITION's era (stable adds no tests; the 320-test suite is
    the beta117 build) — every "330/0/0/3; beta119" needle stays green.
  - NO "## [1.4.37-beta117]" pair: those needles anchor the HISTORICAL
    beta117 entry (test_v1527/1529's split()[1] windows + the order pins)
    — all shift-immune with the entry left in place.
  - The m2.group(1) == "1.4.37-beta117" shapes ride the bare quoted-name
    replace like every other shape.
Idempotent; never touches itself. THE TALLY/VERSIONCODE DIVERGENCE LAW
(standing since beta113): the tally (320) and the versionCode (265)
diverge — no tally-shaped needle is touched here."""
import glob
import os
import sys

OWN = ["scripts/repin_gates_stable.py"]


def main():
    old_code, new_code = "264", "265"
    old_name, new_name = "1.4.37-beta117", "1.4.37"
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
        # the versionCode shapes
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # THE NAME: every QUOTED shape at once (in / == / ) / , — the
        # single-quoted exact form is safe: '## [1.4.37-beta117]' never
        # contains the exact quoted substring '1.4.37-beta117')
        s = s.replace('"' + old_name + '"', '"' + new_name + '"')
        s = s.replace("'" + old_name + "'", "'" + new_name + "'")
        # THE REGEX-ESCAPED SHAPES (the beta117 sweep's own pairs, initially
        # dropped here — the 31-failure ladder run named them): the
        # escaped-dot name (versionName "1\.4\.37-beta117" inside
        # re.search) and the versionCode\s+NNN\b form. The escaped-name
        # pair also re-points the ^## \[1\.4\.37-beta117\] top-entry
        # regexes onto the stable entry (the current-entry pins).
        s = s.replace(old_name.replace(".", "\\."),
                      new_name.replace(".", "\\."))
        s = s.replace("versionCode\\s+" + old_code,
                      "versionCode\\s+" + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_stable: %d files re-pointed %s/%s -> %s/%s"
          % (len(changed), old_code, old_name, new_code, new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
