#!/usr/bin/env python3
"""repin_gates_1435.py — the v1.4.35 standing sweep (single-run, idempotent).

The workflow law: every prior version gate pins the CURRENT release's
versionCode/versionName (so any release runs the entire suite green) and the
About-changelog POSITION pins slide one slot down when a new version lands
at [0]. This script re-points them for 148/1.4.34 -> 149/1.4.35 with dated
notes (1.4.35 lands at [0]).

Mechanics copied from repin_gates_1434.py exactly: the version literals
replace to their final form; the slide bumps entries[N].startswith pins AND
bare entries[N] pins by +1 with a dated note on the SAME line (guarded — a
line already carrying a v1.4.35 re-point note is never touched again).

The dated CONTENT re-points of this round (the QR guesswork-table deletion
pins in test_v1429/31/32/33/34, the pure-angle + QrPreviewGeom re-points in
test_v1388/1430, the showTab anchor in test_reloadgate, the incognito window
in test_v1385, the cosmetic per-document token in test_v1431) are NOT this
sweep's mechanical version slides — they were re-fed by hand in this session
with dated notes (THE ALWAYS-FILL LAW + THE PURE ANGLE LAW + THE GREENNESS
PLANE + THE RELOAD-TO-X LAW + THE STALL WATCHDOG + THE DESKTOP VIEWPORT +
THE PER-DOCUMENT GATES).
"""
import glob
import re

NOTE = ("  # v1.4.35 re-point (2026-11-30): 148/1.4.34 -> 149/1.4.35 "
        "(the always-fill + greenness round)")
NOTE_SLIDE = ("  # v1.4.35 re-point (2026-11-30): every About-changelog pin "
              "slid one slot down (1.4.35 landed at [0])")

changed = {}


def bump_versions(src):
    """148/1.4.34 -> 149/1.4.35 in CODE literals only (the dated history
    comments mention 148/1.4.34 too and must survive untouched)."""
    out = src
    out = out.replace('"versionCode 148"', '"versionCode 149"')
    out = out.replace('versionCode 148\\b', 'versionCode 149\\b')
    out = out.replace("'versionName \"1.4.34\"'", "'versionName \"1.4.35\"'")
    out = out.replace('versionName "1\\.4\\.34"', 'versionName "1\\.4\\.35"')
    out = out.replace('pins 148 / 1.4.34', 'pins 149 / 1.4.35')
    out = out.replace('says 148/1.4.34', 'says 149/1.4.35')
    # the escaped-form pins (the v1.4.17 phantom-backslash corpse family)
    out = out.replace('versionCode\\s+148\\b', 'versionCode\\s+149\\b')
    out = out.replace('versionName\\s+"1\\.4\\.34"', 'versionName\\s+"1\\.4\\.35"')
    # single-quoted + == comparison forms
    out = out.replace("'versionCode 148'", "'versionCode 149'")
    out = out.replace('== "148"', '== "149"')
    out = out.replace('== "1.4.34"', '== "1.4.35"')
    out = out.replace("== '1.4.34'", "== '1.4.35'")
    # the check-format pins that embed the pair in a message
    out = out.replace('148/1.4.34', '149/1.4.35')
    return out


def slide_changelog_pins(src):
    """entries[N].startswith("1.4.X|") -> entries[N+1] with a dated note.
    GUARDED: lines already carrying the v1.4.35 note are left alone."""
    pat = re.compile(r'entries\[(\d+)\]\.startswith\("1\.4\.(\d+)\|"\)')
    out_lines = []
    for line in src.split("\n"):
        m = pat.search(line)
        if m and "v1.4.35 re-point" not in line:
            n = int(m.group(1))
            line2 = pat.sub(f'entries[{n + 1}].startswith("1.4.\\2|")', line)
            line2 = line2 + NOTE_SLIDE
            out_lines.append(line2)
        else:
            out_lines.append(line)
    return "\n".join(out_lines)


def bump_bare_entry_pins(src):
    """the standing sweep law, second half (mechanics copied from
    repin_gates_1434.py's bump_bare_entry_pins): NON-startswith
    entries[N] content checks slide too — every entries[N] on an
    un-noted, non-startswith line becomes entries[N+1]."""
    bare = re.compile(r'entries\[(\d+)\](?!\.startswith)')
    out_lines = []
    for line in src.split("\n"):
        if "v1.4.35 re-point" in line:
            out_lines.append(line)      # already slid by a prior run
            continue
        if ".startswith" in line:
            out_lines.append(line)      # the startswith pass owns those
            continue
        if not bare.search(line):
            out_lines.append(line)
            continue

        def bump(m):
            return f"entries[{int(m.group(1)) + 1}]"
        out_lines.append(bare.sub(bump, line).rstrip() + NOTE_SLIDE)
    return "\n".join(out_lines)


for path in sorted(glob.glob("scripts/test_*.py")):
    src = open(path, encoding="utf8").read()
    orig = src
    src = bump_versions(src)
    src = slide_changelog_pins(src)
    src = bump_bare_entry_pins(src)
    if src != orig:
        open(path, "w", encoding="utf8").write(src)
        changed[path] = True

print(f"repin_gates_1435: {len(changed)} file(s) updated:")
for p in changed:
    print("  - " + p)
