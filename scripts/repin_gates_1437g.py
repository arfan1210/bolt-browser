#!/usr/bin/env python3
"""repin_gates_1437g.py — the wip7 version-pin sweep (dated 2026-12-09).

THE VERIFICATION LAW: old gates may be re-pointed WITH DATED NOTES, never
silently weakened. The wip7 round (THE ZEN CALM REFACTOR — the second
1.4.37-beta6 refresh) keeps versionName "1.4.37-beta14" (the same beta
name; the beta6 pre-release asset gets REPLACED with the calm build) and
BUMPS versionCode 152 -> 153 so the refresh installs over the neon beta6
(a same-code asset swap would not update for anyone who already installed
152).

Every versionCode 152 pin (literal, regex r"versionCode\\s+152\\b",
comparison == "152", and the message-string forms) across the gate ladder
moves to 153. Nothing else changes — the versionName stays. This script
never touches itself. --restore puts 152 back.
"""
import glob
import sys


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "153", "152"
    else:
        old_code, new_code = "152", "153"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1437g.py")]
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        orig = src
        s = src
        # ---- the versionCode pin, every shape (the beta6 lesson: the plain
        # literal replace alone left nine rungs red — the code pins ALSO
        # ride regex shapes and comparison shapes)
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # message strings pairing the code with any beta suffix (the
        # versionName rides UNCHANGED — the same beta6 name)
        for suffix in ["", "-beta2", "-beta3", "-beta4", "-beta5", "-beta6"]:
            s = s.replace(old_code + " / 1.4.37" + suffix,
                          new_code + " / 1.4.37" + suffix)
            s = s.replace(old_code + "/1.4.37" + suffix,
                          new_code + "/1.4.37" + suffix)
        if s != orig:
            open(path, "w", encoding="utf8").write(s)
            changed.append(path)
    print(("RESTORED" if restore else "REPINNED") + " %d gate files to "
          % len(changed) + "versionCode " + new_code
          + " (versionName 1.4.37-beta6 unchanged; --restore puts 152 back)")
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
