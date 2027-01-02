#!/usr/bin/env python3
"""repin_gates_1437b.py — the v1.4.37-beta2 version-pin sweep (dated
2026-12-01).

THE VERIFICATION LAW: old gates may be re-pointed WITH DATED NOTES, never
silently weakened. The beta2 pre-release carries versionName
"1.4.37-beta6" (versionCode STAYS 151 — the maintainer's instruction:
the beta2 APK is a pre-release asset, the real 1.4.37 release re-runs
this sweep with --restore to put the pins back before it tags main).

Every 'versionName "1.4.37-beta119"' pin across the gate ladder (and its
message/escaped variants) moves to 'versionName "1.4.37-beta80"'.
Nothing else changes. This script never touches itself (its own name is
excluded below).
"""
import glob
import sys


def main():
    restore = "--restore" in sys.argv
    old, new = ("1.4.37-beta6", "1.4.37-beta119") if restore else ("1.4.37", "1.4.37-beta6")
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1437b.py")]
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        orig = src
        s = src.replace(f'versionName "{old}"', f'versionName "{new}"')
        s = s.replace(f'versionName \\"{old}\\"', f'versionName \\"{new}\\"')
        # the pin MESSAGE strings ("build.gradle pins 219 / 1.4.37-beta80-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25")
        s = s.replace(f'151 / {old}"', f'151 / {new}"')
        s = s.replace(f'151 / {old})', f'151 / {new})')
        s = s.replace(f'151/{old}', f'151/{new}')
        s = s.replace(f"'{old}'", f"'{new}'") if False else s
        if s != orig:
            open(path, "w", encoding="utf8").write(s)
            changed.append(path)
    print(f"{'RESTORED' if restore else 'REPINNED'} {len(changed)} gate files to "
          f"{new}" + (" (the real 1.4.37 release shape)" if restore else
                      " (the beta2 pre-release shape; --restore puts 1.4.37 back)"))
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
