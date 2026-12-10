#!/usr/bin/env python3
"""repin_gates_1437h.py — the beta7 version-pin sweep (dated 2026-12-10).

THE VERIFICATION LAW: old gates may be re-pointed WITH DATED NOTES, never
silently weakened. The beta7 round (ELECTRIC ZEN) moves BOTH pins this
time: versionCode 153 -> 154 AND versionName "1.4.37-beta6" ->
"1.4.37-beta7" (a NEW beta name — the beta7 pre-release publishes beside
the beta6 one; the beta6 tags/releases stay live for history).

Every versionCode 153 pin (literal, regex, comparison and message shapes)
moves to 154, and every versionName "1.4.37-beta6" PIN (the gradle-check
need and the paired message shapes) moves to "1.4.37-beta7". HISTORY
NOTES ARE NEVER TOUCHED: dated re-point comments that SAY "the SECOND
beta6 refresh" keep their words (the sweep only replaces the pin string
'versionName "1.4.37-beta6"' — which never appears inside a history
sentence — and the "NNN / 1.4.37-beta6" message pairs). This script never
touches itself. --restore puts both pins back.
"""
import glob
import sys


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "154", "153"
        old_name, new_name = "1.4.37-beta7", "1.4.37-beta6"
    else:
        old_code, new_code = "153", "154"
        old_name, new_name = "1.4.37-beta6", "1.4.37-beta7"
    changed = []
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             if not p.endswith("repin_gates_1437h.py")]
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
        # the regex-escaped form (r'versionName\s+"1\.4\.37-beta6"' and the
        # bare escaped name — the v1.4.17 phantom-backslash family)
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        # the group-compare form (m2.group(1) == "1.4.37-beta6")
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        # ---- the paired message shapes (code + name; every beta suffix the
        #      message strings ever carried — beta2..beta6 are STALE labels
        #      older sweeps missed; they all tell the CURRENT pin now)
        for suffix in ["", "-beta2", "-beta3", "-beta4", "-beta5", "-beta6"]:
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
