#!/usr/bin/env python3
"""beta85_edits.py — v1.4.37-beta85 P2: THE STABLE-ONLY ARRAY RETIREMENT +
the era-pin + beta-entry re-points (the task book's P2 law).

THE ROUND (2026-12-27, the feat->wip merge round): the About changelog
array retires its non-pinned history — the 50 beta entries AND the 13
modern entries above the old pin zone move to CHANGELOG.md (the full-
history home); the era-pin zone [63..73] lands at [0..10] CONTENT-
IDENTICAL (the 18 stable-era rungs' content pins never change what they
read); the deep tail [74..89] lands at [11..26]. The beta-ENTRY pins
(the rungs that pinned the ORDER of beta entries inside the array) move
onto CHANGELOG.md with dated notes. The feat gate family (beta97/98/99)
re-points its version pins onto the WIP numbering (232/beta85 — the side
package's own vc244 chain never constrains the main package) and its
About-array entry pins onto CHANGELOG.md.

Idempotent: every family asserts against the pristine beta84 forms and
skips when the beta85 form is already in place."""
import re
import sys

# ---------------------------------------------------------------- helpers

def rd(p):
    return open(p, encoding="utf8", errors="replace").read()


def wr(p, s):
    open(p, "w", encoding="utf8").write(s)


CHANGED = []


def edit(path, old, new, count=1):
    """replace exactly `count` occurrences of `old` with `new`; die loudly
    on any mismatch (this file never guesses)."""
    s = rd(path)
    if old not in s:
        if new in s:
            return                    # already applied (idempotence)
        raise SystemExit("beta85_edits: %r not found in %s" % (old[:80], path))
    if s.count(old) < count:
        raise SystemExit("beta85_edits: fewer than %d hits of %r in %s"
                         % (count, old[:80], path))
    wr(path, s.replace(old, new, count))
    if path not in CHANGED:
        CHANGED.append(path)
    print("  edited %s" % path)


# ------------------------------------------------- A. THE ARRAY RETIREMENT

STRS = "app/src/main/res/values/strings.xml"
BANNER_OLD_MARK = "<string-array name=\"about_changelog\"><!-- v1.4.37-beta84"
BANNER_NEW = (
    "<string-array name=\"about_changelog\"><!-- v1.4.37-beta85 — THE "
    "STABLE-ONLY ARRAY RETIREMENT (the owner's P2 law, 2026-12-27): the "
    "About array carries ONLY the stable-era history the era rungs pin. "
    "The 50 beta entries AND the 13 modern entries above the old pin "
    "zone retired to CHANGELOG.md (the full-history home; the About "
    "nine-line law renders the newest nine), so the era pin zone "
    "[63..73] lands at [0..10] content-identical and the deep tail at "
    "[11..26] (27 entries, ~46 KB of string-pool text out of the arsc "
    "on top of the beta84 diet's own cut). The About screen shows the "
    "newest nine (the nine-line law); the live version chip reads the "
    "installed package (the v1.3.95 label law); beta entries live in "
    "CHANGELOG.md only. The full history: CHANGELOG.md + the releases "
    "page + MAINTAINER-ARCHIVE.md. -->"
)


def retire_array():
    s = rd(STRS)
    i = s.find('<string-array name="about_changelog">')
    j = s.find("</string-array>", i)
    frag = s[i:j]
    parts = re.split(r"(<item>.*?</item>)", frag, flags=re.S)
    items = parts[1::2]
    if len(items) == 27 and items[0].startswith("<item>1.4.19|"):
        print("  array already retired (27 entries)")
        return
    if len(items) == 90 and items[63].startswith("<item>1.4.19|"):
        pass                     # the beta84 shape this script consumes
    elif len(items) == 90 and items[0].startswith("<item>1.4.37-beta84|"):
        pass                     # the pristine beta84 shape
    else:
        raise SystemExit("beta85_edits: unexpected array shape: %d items, "
                         "head %r" % (len(items), items[0][:30]))
    kept = items[63:]
    for n, want in ((0, "<item>1.4.19|"), (10, "<item>1.4.9|"),
                    (26, "<item>1.3.94|")):
        if not kept[n].startswith(want):
            raise SystemExit("beta85_edits: kept[%d] is not %s" % (n, want))
    seps = parts[2::2]                # separators BETWEEN items
    body = BANNER_NEW
    for k in range(len(kept)):
        body += "\n" + kept[k]
        if k < len(seps) - 1 and seps[k].strip():
            body += seps[k].rstrip() + "\n"
    new_frag = body.rstrip("\n")
    wr(STRS, s[:i] + new_frag + s[j:])
    print("  array retired: 90 -> 27 entries (%d B of strings text out)"
          % sum(len(x) for x in items[:63]))
    if STRS not in CHANGED:
        CHANGED.append(STRS)


# --------------------------------------- B. THE ERA-ZONE RE-POINT [63..73]->[0..10]

ERA_RUNGS = ["scripts/test_v141.py", "scripts/test_v1410.py",
             "scripts/test_v1411.py", "scripts/test_v1412.py",
             "scripts/test_v1413.py", "scripts/test_v1414.py",
             "scripts/test_v1415.py", "scripts/test_v1416.py",
             "scripts/test_v1417.py", "scripts/test_v1418.py",
             "scripts/test_v1419.py", "scripts/test_v142.py",
             "scripts/test_v143.py", "scripts/test_v144.py",
             "scripts/test_v145.py", "scripts/test_v146.py",
             "scripts/test_v148.py", "scripts/test_v149.py"]

ERA_NOTE = (" # v1.4.37-beta85 re-point (2026-12-27): THE STABLE-ONLY ARRAY "
            "RETIREMENT — the 50 beta entries + the 13 modern entries above "
            "the pin zone moved to CHANGELOG.md, so this era pin lands at "
            "[0..10] content-identical (the [63..73] zone of the beta84 "
            "diet, slid once more; the ONE-note law keeps the chain "
            "collapsed)")


def era_repoint():
    pat = re.compile(r"entries\[(6[3-9]|7[0-3])\]")
    n_files = 0
    for path in ERA_RUNGS:
        s = rd(path)
        if not pat.search(s):
            continue                  # nothing to do here
        out = []
        for line in s.split("\n"):
            if not pat.search(line) or "re.finditer" in line:
                out.append(line)
                continue
            new_line = pat.sub(lambda m: "entries[%d]" % (int(m.group(1)) - 63),
                               line)
            # collapse the trailing dated-note chain to the ONE beta85 note
            cut = -1
            for marker in ("  # ", " #"):
                k = new_line.find(marker)
                if k != -1 and (cut == -1 or k < cut):
                    cut = k
            if cut != -1:
                tail = new_line[cut:]
                if "re-point" in tail or "slid" in tail:
                    new_line = new_line[:cut].rstrip() + ERA_NOTE
            else:
                new_line = new_line.rstrip() + ERA_NOTE
            out.append(new_line)
        wr(path, "\n".join(out))
        n_files += 1
        if path not in CHANGED:
            CHANGED.append(path)
    print("  era zone re-pointed in %d/18 rungs" % n_files)


# ------------------------------------- C. THE BETA-ENTRY PINS -> CHANGELOG.md

BETA_NOTE = ("  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin "
             "rides CHANGELOG.md now — the About array is STABLE-ONLY "
             "(the array retirement law); the entries' ORDER lives in the "
             "full history file (newest section first)")

BETA_ORDER_RUNGS = {
    "scripts/test_v1487.py": ("beta66", "beta65"),
    "scripts/test_v1488.py": ("beta67", "beta66"),
    "scripts/test_v1489.py": ("beta68", "beta67"),
    "scripts/test_v1490.py": ("beta69", "beta68"),
    "scripts/test_v1491.py": ("beta70", "beta69"),
    "scripts/test_v1492.py": ("beta71", "beta70"),
    "scripts/test_v1493.py": ("beta72", "beta71"),
    "scripts/test_v1494.py": ("beta73", "beta72"),
    "scripts/test_v1495.py": ("beta74", "beta73"),
    "scripts/test_v1496.py": ("beta75", "beta74"),
    "scripts/test_v1497.py": ("beta76", "beta75"),
    "scripts/test_v1498.py": ("beta77", "beta76"),
    "scripts/test_v1499.py": ("beta78", "beta77"),
    "scripts/test_v1500.py": ("beta79", "beta78"),
    "scripts/test_v1501.py": ("beta80", "beta79"),
    "scripts/test_v1502.py": ("beta81", "beta80"),
    "scripts/test_v1503.py": ("beta82", "beta81"),
    "scripts/test_v1504.py": ("beta83", "beta82"),
}


def ensure_chg_read(path):
    """add the CHANGELOG read if the file never opened it (the beta-entry
    pins move onto CHG)."""
    s = rd(path)
    if re.search(r"^CHG\w* = rd\(", s, re.M) or 'rd("CHANGELOG.md")' in s:
        return
    m = re.search(r"^ST\w* = rd\([^\n]*\)\n", s, re.M)
    if m is None:
        m = re.search(r"^ST\w* = read\([^\n]*\)\n", s, re.M)
    if m is None:
        m = re.search(r"^GR\w* = rd\([^\n]*\)\n", s, re.M)
    if m is None:
        raise SystemExit("beta85_edits: no anchor for the CHG read in %s" % path)
    ins = m.group(0) + 'CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file\n'
    wr(path, s[:m.start()] + ins + s[m.end():])


def _transform_beta_pins(s):
    """THE UNIFORM TRANSFORM (safe on every shape the 21 rungs wrote):
    'X|' in STRS  ->  CHG.find('## [X]') != -1
    STRS.find('X|')  ->  CHG.find('## [X]')
    The < ordering semantics carry over unchanged (CHANGELOG is
    newest-first, exactly like the retired array zone)."""
    # 1) the presence shape (single or double quoted)
    s = re.sub(r"(['\"])1\.4\.37-(beta[0-9]{2})\|\1 in STRS",
               r'CHG.find("## [1.4.37-\2]") != -1', s)
    # 2) the find/ordering shape
    s = re.sub(r"STRS\.find\((['\"])1\.4\.37-(beta[0-9]{2})\|\1\)",
               r'CHG.find("## [1.4.37-\2]")', s)
    return s


def beta_entry_pins():
    """the 18 order-pin rungs + the 3 presence-pin rungs: every 'betaNN| in
    STRS' pin re-points onto CHANGELOG.md with ONE dated note per file."""
    fam = ["scripts/test_v1487.py", "scripts/test_v1488.py",
           "scripts/test_v1489.py", "scripts/test_v1490.py",
           "scripts/test_v1491.py", "scripts/test_v1492.py",
           "scripts/test_v1493.py", "scripts/test_v1494.py",
           "scripts/test_v1495.py", "scripts/test_v1496.py",
           "scripts/test_v1497.py", "scripts/test_v1498.py",
           "scripts/test_v1499.py", "scripts/test_v1500.py",
           "scripts/test_v1501.py", "scripts/test_v1502.py",
           "scripts/test_v1503.py", "scripts/test_v1504.py"]
    n = 0
    for path in fam:
        ensure_chg_read(path)
        s = rd(path)
        if 'CHG.find("## [1.4.37-' in s:
            n += 1
            continue                     # already re-pointed
        if 'STRS.find("1.4.37-beta' not in s and "'1.4.37-beta" not in s:
            print("  (no beta-entry pin in %s)" % path)
            continue
        s2 = _transform_beta_pins(s)
        if s2 == s:
            raise SystemExit("beta85_edits: no pins transformed in %s" % path)
        # ONE dated note rides the first transformed need( line
        lines = s2.split("\n")
        for k, ln in enumerate(lines):
            if 'CHG.find("## [1.4.37-' in ln:
                lines[k] = ln.rstrip() + BETA_NOTE
                break
        wr(path, "\n".join(lines))
        n += 1
        if path not in CHANGED:
            CHANGED.append(path)
    print("  beta-entry pins moved onto CHANGELOG.md in %d rungs" % n)


# ------------------------------------------ E. THE FEAT GATE FAMILY (97/98/99)

FEAT_NOTE = ("  # v1.4.37-beta85 re-point (2026-12-27, the merge): the "
             "WIP numbering law — the merged tree rides the wip/v1437 "
             "chain (232/1.4.37-beta85); the side package's own vc244 "
             "chain never constrained the main package. The About-array "
             "entry pin rides CHANGELOG.md now (the STABLE-ONLY "
             "retirement law)")

def feat_gates():
    fam = [("scripts/test_beta97_round.py", "beta97", "beta88"),
           ("scripts/test_beta98_round.py", "beta98", "beta97"),
           ("scripts/test_beta99_round.py", "beta99", "beta98")]
    for path, a, b in fam:
        s = rd(path)
        ensure_chg_read(path)
        s = rd(path)
        changed = False
        # (1) the version pins: vc244/beta99 -> 232/beta85
        old_v = ('    ("version pins beta99 / versionCode 244 (dated re-point beta99)",\n'
                 '     "versionCode 244" in GR and \'versionName "1.4.37-beta99"\' in GR),')
        old_v99 = ('    ("version pins beta99 / versionCode 244",\n'
                   '     "versionCode 244" in GR and \'versionName "1.4.37-beta99"\' in GR),')
        new_v = ('    ("version pins 232 / 1.4.37-beta85 (the WIP numbering law; '
                 'dated re-point beta85)",\n'
                 '     "versionCode 232" in GR and \'versionName "1.4.37-beta85"\' in GR),')
        if old_v in s:
            s = s.replace(old_v, new_v); changed = True
        elif old_v99 in s:
            s = s.replace(old_v99, new_v); changed = True
        # (2) the About-array entry pin -> CHANGELOG order
        old_a = ('    ("About changelog lists %s first",\n'
                 '     "1.4.37-%s|" in ST\n'
                 '     and ST.find("1.4.37-%s|") < ST.find("1.4.37-%s|")),' % (a, a, a, b))
        new_a = ('    ("the %s entry rides CHANGELOG (the STABLE-ONLY law)",\n'
                 '     CHG.find("## [1.4.37-%s]") < CHG.find("## [1.4.37-%s]")),' % (a, a, b))
        if old_a in s:
            s = s.replace(old_a, new_a); changed = True
        elif '"1.4.37-%s|" in ST' % a in s:
            # generic fallback: line-by-line swap of the pin family
            s2 = re.sub(r'"1\.4\.37-%s\|" in ST\n(\s*)and ST\.find\("1\.4\.37-%s\|"\) < ST\.find\("1\.4\.37-%s\|"\)' % (a, a, b),
                        r'CHG.find("## [1.4.37-%s]") < CHG.find("## [1.4.37-%s]")' % (a, b), s)
            if s2 != s:
                s = s2; changed = True
        if changed:
            wr(path, s)
            if path not in CHANGED:
                CHANGED.append(path)
            print("  feat gate re-pointed: %s" % path)
        else:
            print("  feat gate already re-pointed: %s" % path)


# --------------------------------------------- F. THE test_v1505 HAND RE-POINTS

def hand_v1505():
    p = "scripts/test_v1505.py"
    # B3: the array's [0] mirror law -> the STABLE-ONLY head law
    edit(p,
         'need(arr and arr[0].startswith("1.4.37-beta84|"),\n'
         '     "B3 the About changelog array\'s [0] is the beta84 entry (mirrors "\n'
         '     "build.gradle)")',
         'need(arr and arr[0].startswith("1.4.19|") and "beta" not in arr[0],\n'
         '     "B3 the About array is STABLE-ONLY (beta85 retirement): the [0] is "\n'
         '     "the stable-era head 1.4.19 — beta entries ride CHANGELOG.md "\n'
         '     "only (the v1.3.95 chip law keeps the live version honest)")')
    # D1: the 27-item shape
    edit(p,
         'need(len(arr) == 90\n'
         '     and arr[0].startswith("1.4.37-beta84|")\n'
         '     and arr[63].startswith("1.4.19|")\n'
         '     and arr[73].startswith("1.4.9|"),\n'
         '     "D1 the array shape: 90 items — the era pin zone [80..90] lands at "\n'
         '     "[63..73] content-identical (the -18 scattered diet; every removal "\n'
         '     "sits below the pin zone)")',
         'need(len(arr) == 27\n'
         '     and arr[0].startswith("1.4.19|")\n'
         '     and arr[10].startswith("1.4.9|")\n'
         '     and arr[26].startswith("1.3.94|"),\n'
         '     "D1 the STABLE-ONLY shape (the beta85 retirement): 27 items — the "\n'
         '     "era pin zone [63..73] lands at [0..10] content-identical; the "\n'
         '     "deep tail at [11..26] (the 50 beta + 13 modern entries moved to "\n'
         '     "CHANGELOG.md)")')
    # D4: the pinned-entries survival -> the era zone survives + the moved
    # entries live in CHANGELOG
    edit(p,
         'need("<item>1.4.37-beta69|" in STRS and "<item>1.4.36|" in STRS\n'
         '     and "<item>1.4.19|" in STRS,\n'
         '     "D4 the pinned entries ALL survive (the array is a pinned history "\n'
         '     "structure — the diet touched only the unpinned 18)")',
         'need("<item>1.4.19|" in STRS and "<item>1.4.9|" in STRS\n'
         '     and "<item>1.3.94|" in STRS\n'
         '     and "## [1.4.37-beta69]" in CHG and "## [1.4.36]" in CHG,\n'
         '     "D4 the era zone survives IN THE ARRAY (a pinned history "\n'
         '     "structure) and the retired entries live in CHANGELOG.md (the "\n'
         '     "full-history home — the beta85 STABLE-ONLY law)")')
    # E1: the stale-zone scan grows the retired [63..73] zone
    edit(p,
         '    if re.search(r"entries\\[(8[0-9]|9[01])\\]", t):\n'
         '        need(False, "E1 %s still pins the pre-diet era zone [80..90]" % f)',
         '    if re.search(r"entries\\[(8[0-9]|9[01])\\]", t):\n'
         '        need(False, "E1 %s still pins the pre-diet era zone [80..90]" % f)\n'
         '    if re.search(r"entries\\[6[3-9]\\]|entries\\[7[0-3]\\]", t):\n'
         '        need(False, "E1b %s still pins the retired [63..73] zone "\n'
         '             "(the beta85 STABLE-ONLY retirement)" % f)')
    # E2: the zone the era pins ride now
    edit(p,
         'need(len(hits) >= 14,\n'
         '     "E2 the era pins now ride the [63..73] zone (14+ rung files — the "\n'
         '     "diet\'s pinned tail)")',
         'need(len(hits) >= 14,\n'
         '     "E2 the era pins now ride the [0..10] zone (14+ rung files — the "\n'
         '     "beta85 STABLE-ONLY retirement\'s pinned head)")')
    # the E2 regex itself: [63..73] -> [0..10]
    edit(p,
         '        and re.search(r"entries\\[6[3-9]\\]|entries\\[7[0-3]\\]",',
         '        and re.search(r"entries\\[10\\]|entries\\[[0-9]\\]",')
    # E3: the banner law
    edit(p,
         'need("THE SCATTERED ARRAY DIET" in STRS and "[63..73]" in STRS,\n'
         '     "E3 the diet\'s own law rides the array\'s head comment")',
         'need("THE STABLE-ONLY ARRAY RETIREMENT" in STRS and "[0..10]" in STRS,\n'
         '     "E3 the retirement\'s own law rides the array\'s head comment "\n'
         '     "(the beta85 banner)")')


# ------------------------------------------------------------- the main

def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "array"):
        print("A. THE STABLE-ONLY ARRAY RETIREMENT")
        retire_array()
    if which in ("all", "era"):
        print("B. THE ERA-ZONE RE-POINT [63..73] -> [0..10]")
        era_repoint()
    if which in ("all", "beta"):
        print("C+D. THE BETA-ENTRY PINS -> CHANGELOG.md (21 rungs)")
        beta_entry_pins()
    if which in ("all", "feat"):
        print("E. THE FEAT GATE FAMILY")
        feat_gates()
    if which in ("all", "v1505"):
        print("F. THE test_v1505 HAND RE-POINTS")
        hand_v1505()
    print()
    print("beta85_edits: %d files touched" % len(CHANGED))
    for p in CHANGED:
        print("  -", p)


if __name__ == "__main__":
    main()
