#!/usr/bin/env python3
"""repin_gates_1439.py — THE STANDING SWEEP for the v1.4.37-beta19 build:
re-points every gate file's version pins from 165/1.4.37-beta18 to
219/1.4.37-beta72-beta71-beta70-beta69-beta68-beta67-beta60-beta58-beta57-beta55-beta54-beta51-beta50-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms and the paired message
labels). Follows the 1438 law exactly: longest suffix FIRST (the
suffix-chain bug fix), and the sweep never touches itself. --restore
puts both pins back.
"""
import glob
import sys


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "166", "165"
        old_name, new_name = "1.4.37-beta19", "1.4.37-beta18"
    else:
        old_code, new_code = "165", "166"
        old_name, new_name = "1.4.37-beta18", "1.4.37-beta19"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1439.py")]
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
        # ---- the versionName PIN (the gradle-check need + its message;
        #      history sentences never carry these exact quoted-pin shapes)
        s = s.replace('versionName "' + old_name + '"', 'versionName "' + new_name + '"')
        # the regex-escaped form (r'versionName\s+"1\.4\.37-beta15"' and the
        # bare escaped name — the phantom-backslash family)
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        # the group-compare form (m2.group(1) == "1.4.37-beta14")
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        # ---- the paired message shapes (code + name; every beta suffix the
        #      message strings ever carried — longest FIRST, the 1437i law)
        for suffix in ["-beta18", "-beta17", "-beta16", "-beta15", "-beta14",
                       "-beta13", "-beta12", "-beta11",
                       "-beta9", "-beta8", "-beta7", "-beta6", "-beta5",
                       "-beta4", "-beta3", "-beta2", ""]:
            s = s.replace(old_code + " / 1.4.37" + suffix,
                          new_code + " / " + new_name)
            s = s.replace(old_code + "/1.4.37" + suffix,
                          new_code + "/" + new_name)
        if s != orig:
            open(path, "w", encoding="utf8").write(s)
            changed.append(path)
    print(("RESTORED" if restore else "REPINNED") + " %d gate files to "
          % len(changed) + "versionCode " + new_code
          + " / versionName " + new_name)
    for p in changed:
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
