#!/usr/bin/env python3
"""repair_sweep_suffix_1437i.py — the beta8 double-suffix repair (2026-12-10).

THE BUG (inherited from repin_gates_1437h.py's loop order, compounding
every round): the paired-message sweep iterated its suffix list SHORT
FIRST — the "" rule matched the 'NNN / 1.4.37' PREFIX inside
'NNN / 1.4.37-beta7' and left the tail behind, so each round appended
another layer: 153/1.4.37-beta2 -> 154/1.4.37-beta7-beta2 ->
155/1.4.37-beta8-beta7-beta2. The pins and the CHECKS were always right;
only the human-readable failure MESSAGE strings grew the extra tails.

THE REPAIR: collapse every '-betaN' chain that trails the CURRENT pin
name down to one clean suffix — '155 / 1.4.37-beta8-beta7-beta2' reads
'155 / 1.4.37-beta8' (the message tells the CURRENT pin, which is what
the paired-message rule always meant to do). Never touches history
comments (no dated note ever carries '1.4.37-beta8-beta7'). This script
never modifies itself.
"""
import glob
import re
import sys

PIN = re.compile(r"(1\.4\.37-beta8)((?:-beta\d+)+)")


def main():
    changed = []
    for path in sorted(glob.glob("scripts/test_v*.py")) \
            + sorted(glob.glob("scripts/repin_gates_*.py")):
        if path.endswith("repair_sweep_suffix_1437i.py"):
            continue
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        fixed, n = PIN.subn(r"\1", src)
        if n:
            open(path, "w", encoding="utf8").write(fixed)
            changed.append((path, n))
    total = sum(n for _, n in changed)
    print("COLLAPSED %d double-suffix tails across %d gate files"
          % (total, len(changed)))
    for p, n in changed:
        print("  %s (%d)" % (p, n))
    # the no-space paired shape, if any survived
    for path in sorted(glob.glob("scripts/*.py")):
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        if "1.4.37-beta8-beta" in src or "beta8-beta7" in src:
            print("WARNING: still mangled ->", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
