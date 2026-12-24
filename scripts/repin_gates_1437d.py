#!/usr/bin/env python3
"""repin_gates_1437d.py — the v1.4.37-beta4 version-pin sweep (dated
2026-12-02).

THE VERIFICATION LAW: old gates may be re-pointed WITH DATED NOTES, never
silently weakened. The beta4 pre-release carries versionName
"1.4.37-beta6" (versionCode STAYS 151 — the FIELD-FIRST GATE: the beta4
APK is a pre-release asset on the releases repo only, /latest keeps
serving 150/1.4.36; the real 1.4.37 release re-runs this sweep with
--restore to put the beta3 pins back before it tags main... the restore
target is the pinned "1.4.37" shape of the v1.4.37 release commit, so
the real release re-pins from beta4 to 1.4.37 explicitly).

Every 'versionName "1.4.37-beta3"' pin across the gate ladder (and its
message/escaped/bare-quoted variants) moves to 'versionName
"1.4.37-beta6"'. Nothing else changes. This script never touches itself.
"""
import glob
import sys


def main():
    restore = "--restore" in sys.argv
    old, new = ("1.4.37-beta6", "1.4.37-beta3") if restore \
        else ("1.4.37-beta3", "1.4.37-beta6")
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1437d.py")]
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        orig = src
        s = src.replace(f'versionName "{old}"', f'versionName "{new}"')
        s = s.replace(f'versionName \\"{old}\\"', f'versionName \\"{new}\\"')
        # the pin MESSAGE strings ("build.gradle pins 219 / 1.4.37-beta73-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25-betaN")
        s = s.replace(f'151 / {old}"', f'151 / {new}"')
        s = s.replace(f'151 / {old})', f'151 / {new})')
        s = s.replace(f'151/{old}', f'151/{new}')
        # the bare quoted pin in every comparison form (the beta3 sweep's
        # lesson: a disabled bare-form replace once missed test_v1389's
        # hand-pinned comparison — every quoted '1.4.37-betaN' in a gate
        # IS the version pin)
        s = s.replace(f"'{old}'", f"'{new}'")
        s = s.replace(f'"{old}"', f'"{new}"')
        # v1.4.37-beta4 (2026-12-02): the ESCAPED-DOT regex pins (the
        # v1.4.17 phantom-backslash corpse family — test_v1384..1435 carry
        # r'versionName\s+"1\.4\.37-beta3"' regexes whose token the plain
        # replaces never touch). The first sweep pass updated these gates'
        # MESSAGE strings while their regex pins still read beta3 — the
        # four v1.3.84-87 rungs failed the ladder on exactly that split.
        s = s.replace(old.replace(".", r"\."), new.replace(".", r"\."))
        if s != orig:
            open(path, "w", encoding="utf8").write(s)
            changed.append(path)
    print(f"{'RESTORED' if restore else 'REPINNED'} {len(changed)} gate files to "
          f"{new}" + (" (the beta3 pre-release shape)" if restore else
                      " (the beta4 pre-release shape; --restore puts beta3 back)"))
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
