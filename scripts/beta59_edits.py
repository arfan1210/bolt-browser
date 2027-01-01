#!/usr/bin/env python3
"""beta59_edits.py — the v1.4.37-beta59 DATED RE-POINT script (the
beta58 lesson: the full local ladder pre-pass surfaces the live-value
gates; every re-point carries the dated comment naming the law). The
beta59 changes that the gates pinned the OLD shapes of:
  (1) the strip-branch count 5 -> 7 (the cached-LIGHT branch's
      settle-strip + the theme-watch probe — the two halves of the
      light-settle+watch; the LAW unchanged: every dark-resolved
      branch pulls Bolt's own paint only);
  (2) the settle-force leg count 2 -> 4 (the light branch's settle adds
      the second leg — the Diag + logDarkVp pair per leg);
  (3) the F/F^-1 literals (contrast(1.05)->0.9, contrast(0.9524)->
      1.1111) + the CFLIP signature + the IF/fs counter pins;
  (4) the beta58 immediate-force pin RETIRES (the light branch now arms
      the settle+watch — test_v1478's own pin flips meaning);
  (5) the loss-table values (#C04338-class -> #B44B3F-class under the
      new k; the tc probe's control + the fidelity table (the fidelity
      probe itself was re-pointed by hand with its own dated header)).
Exact anchors only; idempotent (a second run changes nothing)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-21"
D = "v1.4.37-beta59 re-point (%s)" % DATE

CHANGED = []


def sub_file(path, pairs, count_check=True):
    p = ROOT / path
    s = p.read_text(encoding="utf8")
    orig = s
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
            if old not in s:
                CHANGED.append((path, old[:60]))
    if s != orig:
        p.write_text(s, encoding="utf8")
    return s != orig


def main():
    # ---- (1) the strip count 5 -> 7 across the twelve gates ----
    note1 = ("# %s: the count grew 5->7 (the cached-light branch's settle-strip "
             "+ the theme-watch probe — the light-settle+watch halves; the LAW "
             "unchanged: every dark-resolved branch pulls Bolt's own paint only)\n" % D)
    for g in ("test_v1463", "test_v1464", "test_v1465", "test_v1466",
              "test_v1467", "test_v1468", "test_v1469", "test_v1470",
              "test_v1471", "test_v1472", "test_v1473", "test_v1474"):
        p = ROOT / ("scripts/%s.py" % g)
        s = p.read_text(encoding="utf8")
        # the count pin (two shapes: the plain == 5 and the in-BA compound)
        s2 = s.replace(
            'need(BA.count("MediaHook.darkStripJs()") == 5,',
            note1 + 'need(BA.count("MediaHook.darkStripJs()") == 7,')
        s2 = s2.replace(
            'need("MediaHook.darkStripJs()" in BA and BA.count("MediaHook.darkStripJs()") == 5,',
            note1 + 'need("MediaHook.darkStripJs()" in BA and '
            'BA.count("MediaHook.darkStripJs()") == 7,')
        # the message labels name the count honestly
        s2 = s2.replace("the FIVE dark-side branches", "the SEVEN dark-side branches")
        s2 = s2.replace("(native-site, spa-native, cache-native, late-flip "
                        "+ the beta45 native-apply hold)",
                        "(native-site, spa-native, cache-native, late-flip, the "
                        "beta45 native-apply hold + the beta59 light-settle + "
                        "theme-watch)")
        s2 = s2.replace("(native-site, spa-native, cache-native, late-flip "
                        "+ the native-apply hold)",
                        "(native-site, spa-native, cache-native, late-flip, the "
                        "native-apply hold + the beta59 light-settle + theme-watch)")
        if s2 != s:
            p.write_text(s2, encoding="utf8")
            CHANGED.append((g, "strip count 5->7"))

    # ---- (3a) the fullscreen counter pins (v1468-1474) ----
    for g in ("test_v1468", "test_v1469", "test_v1470", "test_v1471",
              "test_v1472", "test_v1473", "test_v1474"):
        p = ROOT / ("scripts/%s.py" % g)
        s = p.read_text(encoding="utf8")
        s2 = s.replace("video:fullscreen{filter:contrast(0.9524)",
                       "video:fullscreen{filter:contrast(1.1111)")
        s2 = s2.replace(":fullscreen{filter:contrast(0.9524)",
                        ":fullscreen{filter:contrast(1.1111)")
        s2 = s2.replace("::backdrop{filter:contrast(0.9524)",
                        "::backdrop{filter:contrast(1.1111)")
        if s2 != s:
            p.write_text(s2, encoding="utf8")
            CHANGED.append((g, "fs counters 0.9524->1.1111"))

    # ---- (3b) F ITSELF pins (v1469-1474) ----
    fold = "html{filter:invert(1) hue-rotate(180deg) contrast(1.05)!important;}"
    fnew = "html{filter:invert(1) hue-rotate(180deg) contrast(0.9)!important;}"
    for g in ("test_v1469", "test_v1470", "test_v1471", "test_v1472",
              "test_v1473", "test_v1474"):
        sub_file(("scripts/%s.py" % g),
                 [(fold, fnew + "  # %s: the grey-depth round — F compresses "
                   "(k=0.9; white->#0D, the #F5->#16/#E8->#21 ladder)" % D)])
    # v1475's tuple pin
    sub_file("scripts/test_v1475.py",
             [(fold, fnew),
              ("the F(F^-1) loss table: #C04338/#E5B671/#B84032/#028AEE; "
               "mono + white exact",
               "the F(F^-1) loss table under the beta59 k (the fidelity "
               "probe's dated re-point)")])

    # ---- (3c) the v1394 pins (the html contrast + the compose + the print) ----
    sub_file("scripts/test_v1394.py", [
        ('need("contrast(1.05)" in media, "the html inversion contrast is 1.05 (was 0.9)")',
         '# %s: the grey-depth round — k back to 0.9 (the v1.3.94 raise retired;\n'
         '   # white -> #0D dark-GREY, the elevation ladder survives)\n'
         'need("contrast(0.9)" in media, "the html inversion contrast is 0.9 '
         '(the beta59 grey-depth round; the v1.3.94 1.05 raise retired)")' % D),
        ('need("contrast(0.9524)" in media, "the DK compensation is the exact inverse (1/1.05)")',
         'need("contrast(1.1111)" in media, "the DK compensation is the exact '
         'inverse (1/0.9 = 1.1111)")'),
        ("function c(x){ // contrast(1.05) then contrast(0.9524) on value x",
         "function c(x){ // %s: contrast(0.9) then contrast(1.1111) on value x" % D),
        ("  return contrast(contrast(x, 1.05), 0.9524);",
         "  return contrast(contrast(x, 0.9), 1.1111);"),
        ('print("  OK  contrast 1.05 x 0.9524 composes to identity (node-proven)")',
         'print("  OK  contrast 0.9 x 1.1111 composes to identity (node-proven)")'),
    ])

    # ---- (3d) the input-island pins (v1440 + v1443) ----
    ifold = ".__boltIF{filter:contrast(0.9524) hue-rotate(-180deg) invert(1)!important;}"
    ifnew = ".__boltIF{filter:contrast(1.1111) hue-rotate(-180deg) invert(1)!important;}"
    for g in ("test_v1440", "test_v1443"):
        sub_file(("scripts/%s.py" % g),
                 [(ifold, ifnew + "  # %s: the exact inverse rides the new k "
                   "(1/0.9)" % D)])

    # ---- (3e) the v1448 exact-inverse pins ----
    sub_file("scripts/test_v1448.py", [
        ("'contrast(0.9524) hue-rotate(-180deg) invert(1)' in MH",
         "'contrast(1.1111) hue-rotate(-180deg) invert(1)' in MH"),
        ("MH.count('contrast(0.9524) hue-rotate(-180deg) invert(1)') >= 3",
         "MH.count('contrast(1.1111) hue-rotate(-180deg) invert(1)') >= 3"),
        ("'invert(1) hue-rotate(180deg) contrast(1.05)!important;' in MH",
         "'invert(1) hue-rotate(180deg) contrast(0.9)!important;' in MH"),
    ])

    # ---- (3f) the CFLIP signature pin (v1453) ----
    sub_file("scripts/test_v1453.py", [
        ('need("var CFLIP=\'contrast(0.9524) hue-rotate(-180deg) invert(1)\';" in MH,',
         '# %s: the CFLIP signature follows the new F^-1 (the exact inverse '
         'under k=0.9)\n'
         'need("var CFLIP=\'contrast(1.1111) hue-rotate(-180deg) '
         'invert(1)\';" in MH,' % D),
    ])

    # ---- (2) the settle-force leg count 2 -> 4 (gates + probes) ----
    note2 = ("# %s: the count grew 2->4 (the light branch's settle adds the "
             "second force leg — the Diag + logDarkVp pair per leg; the LAW "
             "unchanged)\n" % D)
    for path, old, new in [
        ("scripts/test_v1476.py",
         'need(\'"dark settle-force "\' in cseg and cseg.count(\'"dark settle-force "\') == 2,',
         note2 + 'need(\'"dark settle-force "\' in cseg and '
         'cseg.count(\'"dark settle-force "\') == 4,'),
        ("scripts/test_v1478.py",
         'need(BA.count(\'"dark settle-force "\') == 2,',
         note2 + 'need(BA.count(\'"dark settle-force "\') == 4,'),
        ("scripts/dark_verdict_probe_beta56.py",
         "need(BA_TEXT.count('\"dark settle-force \"') == 2",
         note2 + "need(BA_TEXT.count('\"dark settle-force \"') == 4"),
        ("scripts/dark_verdict_probe_beta57.py",
         "need(BA_TEXT.count('\"dark settle-force \"') == 2",
         note2 + "need(BA_TEXT.count('\"dark settle-force \"') == 4"),
        ("scripts/dark_verdict_probe_beta58.py",
         "need(BA_TEXT.count('\"dark settle-force \"') == 2",
         note2 + "need(BA_TEXT.count('\"dark settle-force \"') == 4"),
    ]:
        p = ROOT / path
        s = p.read_text(encoding="utf8")
        if old in s:
            s = s.replace(old, new)
            p.write_text(s, encoding="utf8")
            CHANGED.append((path, "settle-force count 2->4"))
        # the message that names 'exactly one settle-force leg'
        s = p.read_text(encoding="utf8")
        s2 = s.replace("'exactly one settle-force leg: the Diag breadcrumb + its logDarkVp vp tail')",
                       "'the settle-force legs (the native-dark settle + the beta59 light settle): "
                       "each the Diag breadcrumb + its logDarkVp tail')")
        s2 = s2.replace('"exactly one settle-force leg: the Diag breadcrumb + its logDarkVp vp tail")',
                       '"the settle-force legs (the native-dark settle + the beta59 light settle): '
                       'each the Diag breadcrumb + its logDarkVp tail")')
        if s2 != s:
            p.write_text(s2, encoding="utf8")
            CHANGED.append((path, "settle-force message"))

    # ---- (4) the beta58 immediate-force pin RETIRES (test_v1478) ----
    sub_file("scripts/test_v1478.py", [
        ('need("darkInvertNow(view, host);" in cseg,\n'
         '     "the cached-LIGHT branch keeps its immediate force (chess.com\'s path '
         '— the fix rides the verdict function, not the door)")',
         '# %s: the immediate force RETIRED by the beta59 light-settle+watch '
         '(the brain\'s brief:\n'
         '# the cached-light branch takes the SAME settle the native-dark branch '
         'takes — the pin flips meaning)\n'
         'need("darkInvertNow(view, host);" not in cseg\n'
         '     and "THE LIGHT-SETTLE + THE THEME-WATCH" in cseg,\n'
         '     "the cached-LIGHT branch arms the settle+watch (the immediate force '
         'retired — the beta59 door)")' % D),
    ])

    # ---- (5) the tc probe control value under the new k ----
    tc_old = ("need(R['counter_before_walk_cp'] == '#C04338', 'control: counter "
              "path before the walk is the loss class (read %s)' % "
              "R['counter_before_walk_cp'])")
    tc_new = ("# " + D + ": the control re-pointed under the new k (0.9/1.1111 — the "
              "counter-path loss value; the clones stay lossless)\n"
              "need(R['counter_before_walk_cp'] == '#B44B3F', 'control: counter path "
              "before the walk is the loss class (read %s)' % R['counter_before_walk_cp'])")
    sub_file("scripts/dark_tc_probe_beta55.py", [(tc_old, tc_new)])

    print("beta59_edits: %d re-points applied" % len(CHANGED))
    for path, what in CHANGED:
        print("  %s: %s" % (path, what))
    if "--check" in sys.argv:
        sys.exit(1 if CHANGED else 0)


if __name__ == "__main__":
    main()
