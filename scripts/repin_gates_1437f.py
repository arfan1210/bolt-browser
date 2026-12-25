#!/usr/bin/env python3
"""repin_gates_1437f.py — the v1.4.37-beta6 version-pin sweep (dated
2026-12-09).

THE VERIFICATION LAW: old gates may be re-pointed WITH DATED NOTES, never
silently weakened. The beta6 pre-release (THE NEON UI-OVERHAUL ROUND)
carries versionName "1.4.37-beta77" and BUMPS versionCode 151 -> 152 (the
FIELD-FIRST GATE still governs: the beta6 APK is a pre-release asset
only, /latest keeps serving 150/1.4.36; the real 1.4.37 release re-pins
from beta6 to "1.4.37" explicitly before it tags main).

Every versionCode 151 pin (literal, regex r"versionCode\\s+151\\b",
comparison == "151", and the message-string forms) and every
"1.4.37-beta5" pin across the gate ladder (message/escaped/bare-quoted/
regex variants — the beta3/beta4 sweep lessons) moves to the beta6 shape.
Nothing else changes. This script never touches itself. --restore puts
beta5 + 151 back.
"""
import glob
import sys


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_v, new_v = "1.4.37-beta6", "1.4.37-beta5"
        old_code, new_code = "152", "151"
    else:
        old_v, new_v = "1.4.37-beta5", "1.4.37-beta6"
        old_code, new_code = "151", "152"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1437f.py")]
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except Exception:
            continue
        orig = src
        s = src
        # ---- the versionCode pin, every shape (the beta6 lesson: the
        # plain literal replace alone left nine rungs red — the code pins
        # ALSO ride regex shapes and comparison shapes)
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # message strings pairing the code with any beta suffix
        for suffix in ["", "-beta2", "-beta3", "-beta4", "-beta5", "-beta6"]:
            s = s.replace(old_code + " / 1.4.37" + suffix,
                          new_code + " / 1.4.37" + suffix)
            s = s.replace(old_code + "/1.4.37" + suffix,
                          new_code + "/1.4.37" + suffix)
        # ---- the versionName pin, every quoting form
        s = s.replace('versionName "' + old_v + '"', 'versionName "' + new_v + '"')
        s = s.replace('versionName \\"' + old_v + '\\"',
                      'versionName \\"' + new_v + '\\"')
        # the pin MESSAGE strings ("build.gradle pins 219 / 1.4.37-beta77-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25-betaN")
        s = s.replace(old_code + " / " + old_v + '"', new_code + " / " + new_v + '"')
        s = s.replace(old_code + " / " + old_v + ")", new_code + " / " + new_v + ")")
        s = s.replace(old_code + "/" + old_v, new_code + "/" + new_v)
        s = s.replace("'" + old_v + "'", "'" + new_v + "'")
        s = s.replace('"' + old_v + '"', '"' + new_v + '"')
        # the ESCAPED-DOT regex pins (the v1.4.17 phantom-backslash corpse
        # family — the beta4 sweep's lesson)
        s = s.replace(old_v.replace(".", r"\."), new_v.replace(".", r"\."))
        if s != orig:
            open(path, "w", encoding="utf8").write(s)
            changed.append(path)
    print(("RESTORED" if restore else "REPINNED") + " %d gate files to "
          % len(changed) + "versionCode " + new_code + " / " + new_v
          + (" (the beta5 shape)" if restore
             else " (the beta6 pre-release shape; --restore puts beta5 + 151 back)"))
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
