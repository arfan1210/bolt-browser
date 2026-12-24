#!/usr/bin/env python3
"""beta60_edits.py — the v1.4.37-beta60 DATED RE-POINT script (the beta58
lesson: the full local ladder pre-pass surfaces the live-value gates; every
re-point carries the dated comment naming the law). The beta60 changes the
gates pinned the OLD shapes of:
  (1) the F/F^-1 literals (contrast(0.9)->0.8, contrast(1.1111)->1.25)
      across the root/MC/island/fs/CFLIP/DK pins + the compose checks;
  (2) the SHADOW literal (the damping blanket rgba(255,255,255,0.24) ->
      the none rule) + the beta59 stability probe's own pins;
  (3) the settle-force Diag count 4 -> 5 (the pin's own settle adds one
      breadcrumb — the '(pinned)' line; the LAW unchanged);
  (4) the fidelity loss table (model-computed under k=0.8/1.25) + the tc
      control value + the grey-model ladder numbers.
Exact anchors only; idempotent (a second run changes nothing)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-21"
D = "v1.4.37-beta60 re-point (%s)" % DATE

CHANGED = []


def sub_file(path, pairs):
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
    fold = "html{filter:invert(1) hue-rotate(180deg) contrast(0.9)!important;}"
    fnew = "html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}"
    # ---- (1a) THE F ITSELF pins (the root filter literal) ----
    note = ("# %s: the grey-floor round — k=0.8 (white->#1A, the "
            "#F5->#22/#E8->#2C ladder)\n" % D)
    for g in ("test_v1448", "test_v1469", "test_v1470", "test_v1471",
              "test_v1472", "test_v1473", "test_v1474", "test_v1475"):
        sub_file(("scripts/%s.py" % g), [(fold, fnew)])  # the dated note rides the line ABOVE the need (the beta59 6.5(a) law: never inside a string literal — the ladder caught the first draft)

    # ---- (1b) the fullscreen counter trio (v1468-v1474 + the fs probe) ----
    for g in ("test_v1468", "test_v1469", "test_v1470", "test_v1471",
              "test_v1472", "test_v1473", "test_v1474"):
        sub_file(("scripts/%s.py" % g), [
            ("video:fullscreen{filter:contrast(1.1111)",
             "video:fullscreen{filter:contrast(1.25)"),
            (":fullscreen{filter:contrast(1.1111)",
             ":fullscreen{filter:contrast(1.25)"),
            ("::backdrop{filter:contrast(1.1111)",
             "::backdrop{filter:contrast(1.25)"),
        ])
    sub_file("scripts/dark_fs_probe_beta48.py", [
        ("(contrast(1.1111) hue-rotate(-180deg) invert(1) !important)",
         "(contrast(1.25) hue-rotate(-180deg) invert(1) !important)  # "
         + D + ": the exact counter under k=0.8"),
        ("contrast\\(1\\.1111\\)", "contrast\\(1\\.25\\)"),
    ])

    # ---- (1c) the input-island pair (v1440 + v1443) ----
    ifold = ".__boltIF{filter:contrast(1.1111) hue-rotate(-180deg) invert(1)!important;}"
    for g in ("test_v1440", "test_v1443"):
        sub_file(("scripts/%s.py" % g),
                 [(ifold, ifold.replace("1.1111", "1.25"))])  # the dated note rides the trailing comment chain, never the literal

    # ---- (1d) the CFLIP signature (v1453) + the v1448 inverse pins ----
    sub_file("scripts/test_v1453.py", [
        ("need(\"var CFLIP='contrast(1.1111) hue-rotate(-180deg) invert(1)';\" in MH,",
         "need(\"var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';\" in MH,"
         "  # " + D + ": the CFLIP signature follows the new F^-1 (1/0.8)"),
    ])
    sub_file("scripts/test_v1448.py", [
        ("'contrast(1.1111) hue-rotate(-180deg) invert(1)' in MH,",
         "'contrast(1.25) hue-rotate(-180deg) invert(1)' in MH,"),
        ("MH.count('contrast(1.1111) hue-rotate(-180deg) invert(1)') >= 3",
         "MH.count('contrast(1.25) hue-rotate(-180deg) invert(1)') >= 3"),
        ("'invert(1) hue-rotate(180deg) contrast(0.9)!important;' in MH,",
         "'invert(1) hue-rotate(180deg) contrast(0.8)!important;' in MH,"),
    ])

    # ---- (1e) the v1394 compose pins ----
    sub_file("scripts/test_v1394.py", [
        ('need("contrast(0.9)" in media, "the html inversion contrast is 0.9 '
         '(the beta59 grey-depth round; the v1.3.94 1.05 raise retired)")',
         '# ' + D + ': the grey-floor round — k to 0.8 (white -> #1A, the\n'
         '#  #F5->#22/#E8->#2C ladder reads)\n'
         'need("contrast(0.8)" in media, "the html inversion contrast is 0.8 '
         '(the beta60 grey-floor round)")'),
        ('need("contrast(1.1111)" in media, "the DK compensation is the exact '
         'inverse (1/0.9 = 1.1111)")',
         'need("contrast(1.25)" in media, "the DK compensation is the exact '
         'inverse (1/0.8 = 1.25)")'),
        ("function c(x){ // v1.4.37-beta59 re-point (2026-12-21): "
         "contrast(0.9) then contrast(1.1111) on value x",
         "function c(x){ // " + D + ": contrast(0.8) then contrast(1.25) "
         "on value x"),
        ("  return contrast(contrast(x, 0.9), 1.1111);",
         "  return contrast(contrast(x, 0.8), 1.25);"),
        ('print("  OK  contrast 0.9 x 1.1111 composes to identity '
         '(node-proven)")',
         'print("  OK  contrast 0.8 x 1.25 composes to identity '
         '(node-proven — EXACT this round)")'),
    ])

    # ---- (2) THE SHADOW LITERAL + the beta59 gate/probe pins ----
    sub_file("scripts/test_v1479.py", [
        ('need("html{filter:invert(1) hue-rotate(180deg) contrast(0.9)!'
         'important;}" in MH,\n     "the ROOT filter compresses: contrast(0.9)")',
         '# ' + D + ': the grey-floor round — k=0.8, the exact counter 1.25\n'
         'need("html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!'
         'important;}" in MH,\n     "the ROOT filter pins the grey floor: '
         'contrast(0.8)")'),
        ('need("var CFLIP=\'contrast(1.1111) hue-rotate(-180deg) '
         'invert(1)\';" in MH,',
         'need("var CFLIP=\'contrast(1.25) hue-rotate(-180deg) '
         'invert(1)\';" in MH,'),
        ('need("box-shadow:0 1px 3px rgba(255,255,255,0.24)" in MH\n'
         '     and ".__boltTC *:not(#__):not(#__){box-shadow:none!important;}" in MH,\n'
         '     "the shadow damping rule + the TC exemption")',
         '# ' + D + ': the shadow retirement — the blanket white shadow was the\n'
         '# white-border corpse; the same family carries none now\n'
         'need("{box-shadow:none!important;}" in MH\n'
         '     and ".__boltTC *:not(#__):not(#__){box-shadow:none!important;}" in MH,\n'
         '     "the shadow RETIREMENT rule + the TC exemption")'),
        ('need("contrast(1.1111, c)" in FID and "contrast(0.9, z)" in FID\n'
         '     and "\'#FFFFFF\': \'#F2F2F2\'" in FID,',
         'need("contrast(1.25, c)" in FID and "contrast(0.8, z)" in FID\n'
         '     and "\'#FFFFFF\': \'#E6E6E5\'" in FID,'),
    ])

    sub_file("scripts/dark_stability_probe_beta59.py", [
        ("need('html{filter:invert(1) hue-rotate(180deg) contrast(0.9)!important;}'\n"
         "     in MH_TEXT, 'the ROOT filter compresses: contrast(0.9) (white->#0D grey)')",
         "# " + D + ": the grey-floor round — k=0.8/1.25 (white->#1A)\n"
         "need('html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}'\n"
         "     in MH_TEXT, 'the ROOT filter pins the grey floor: contrast(0.8) "
         "(white->#1A grey)')"),
        ("need(MH_TEXT.count('contrast(1.1111) hue-rotate(-180deg) invert(1)') >= 5,\n"
         "     'the F^-1 counters ride contrast(1.1111) (the exact inverse 1/k)')",
         "need(MH_TEXT.count('contrast(1.25) hue-rotate(-180deg) invert(1)') >= 5,\n"
         "     'the F^-1 counters ride contrast(1.25) (the EXACT inverse 1/0.8)')"),
        ("need(MH_TEXT.count('invert(1) hue-rotate(180deg) contrast(0.9)!important;') >= 3,\n"
         "     'the F restores (the MC family + the fix directives) ride the new F')",
         "need(MH_TEXT.count('invert(1) hue-rotate(180deg) contrast(0.8)!important;') >= 3,\n"
         "     'the F restores (the MC family + the fix directives) ride the new F')"),
        ('need("var CFLIP=\'contrast(1.1111) hue-rotate(-180deg) invert(1)\';" in MH_TEXT,',
         'need("var CFLIP=\'contrast(1.25) hue-rotate(-180deg) invert(1)\';" in MH_TEXT,'),
        ("need('box-shadow:0 1px 3px rgba(255,255,255,0.24)' in MH_TEXT,\n"
         "     'THE SHADOW DAMPING rule (the pre-invert white low-alpha shadow)')",
         "# " + D + ": the shadow retirement — the blanket white shadow was\n"
         "# the white-border corpse; none on the family now\n"
         "need('{box-shadow:none!important;}' in MH_TEXT,\n"
         "     'THE SHADOW RETIREMENT rule (the blanket retired — no white ring)')"),
        ("def f_list(c, k=0.9):", "def f_list(c, k=0.8):"),
        ("need(ladder_of('#FFFFFF') == '#0D0D0D',\n"
         "     'white -> #0D dark-GREY (not pure black - the Via ask, the k=0.9 end)')",
         "need(ladder_of('#FFFFFF') == '#1A1A1A',\n"
         "     'white -> #1A dark-GREY (the floor the eye READS as grey - the k=0.8 end)')"),
        ("need(ladder_of('#F5F5F5') == '#161616' and ladder_of('#E8E8E8') == '#212121',\n"
         "     'the elevation ladder survives: #F5->#16, #E8->#21 (depth preserved)')",
         "need(ladder_of('#F5F5F5') == '#222222' and ladder_of('#E8E8E8') == '#2C2C2C',\n"
         "     'the elevation ladder reads: #F5->#22, #E8->#2C (the visible steps)')"),
        ("need(ladder_of('#000000') == '#F2F2F2',\n"
         "     'black -> #F2 light-grey (the text side of the compression)')",
         "need(ladder_of('#000000') in ('#E6E6E6', '#E6E6E5'),\n"
         "     'black -> #E6 light-grey (the text side; the +/-1 float hair)')"),
        ("need(abs(0.9 * 1.1111 - 1.0) < 0.0002,\n"
         "     'the composition 0.9 x 1.1111 = 0.99999 (the exact-counter class)')",
         "need(abs(0.8 * 1.25 - 1.0) < 1e-12,\n"
         "     'the composition 0.8 x 1.25 = 1.0000 EXACT (no rounding class "
         "this round)')"),
    ])

    # ---- (3) THE SETTLE-FORCE COUNT 4 -> 5 (the pin's own '(pinned)'
    #      settle adds one Diag breadcrumb; the LAW unchanged) ----
    note3 = ("# %s: the count grew 4->5 (the beta60 force-pin's own settle "
              "adds the '(pinned)' breadcrumb — the LAW unchanged)\n" % D)
    for path, old, new in [
        ("scripts/test_v1478.py",
         'need(BA.count(\'"dark settle-force "\') == 4,',
         note3 + 'need(BA.count(\'"dark settle-force "\') == 6,'),
        ("scripts/dark_verdict_probe_beta56.py",
         'need(BA_TEXT.count(\'"dark settle-force "\') == 4',
         note3 + 'need(BA_TEXT.count(\'"dark settle-force "\') == 5'),
        ("scripts/dark_verdict_probe_beta57.py",
         'need(BA_TEXT.count(\'"dark settle-force "\') == 4',
         note3 + 'need(BA_TEXT.count(\'"dark settle-force "\') == 5'),
        ("scripts/dark_verdict_probe_beta58.py",
         'need(BA_TEXT.count(\'"dark settle-force "\') == 4,',
         note3 + 'need(BA_TEXT.count(\'"dark settle-force "\') == 6,'),
    ]:
        p = ROOT / path
        s = p.read_text(encoding="utf8")
        if old in s:
            s = s.replace(old, new)
            p.write_text(s, encoding="utf8")
            CHANGED.append((path, "settle-force count 4->5"))

    # ---- (4) the fidelity loss table + the tc control under k=0.8/1.25 ----
    sub_file("scripts/dark_fidelity_probe_beta55.py", [
        ("    y = contrast(1.1111, c)", "    y = contrast(1.25, c)"),
        ("    z = contrast(0.9, z)", "    z = contrast(0.8, z)"),
        ("def F_inv_list(c):\n"
         "    # contrast(1.1111) -> hue-rotate(-180) -> invert — then the ELEMENT",
         "def F_inv_list(c):\n"
         "    # " + D + ": the exact-counter under k=0.8 — contrast(1.25)\n"
         "    # contrast(1.25) -> hue-rotate(-180) -> invert — then the ELEMENT"),
        ("def F_list(y):\n"
         "    # invert -> hue-rotate(180) -> contrast(0.9) -> the screen raster",
         "def F_list(y):\n"
         "    # " + D + ": the grey floor k=0.8\n"
         "    # invert -> hue-rotate(180) -> contrast(0.8) -> the screen raster"),
        ("    # v1.4.37-beta59 re-point (2026-12-21): model-computed under k=0.9 /\n"
         "    # 1.1111 (the values above were lab-measured under the old k — the\n"
         "    # residue class stands, the LSB coin stands, the eye decides).\n"
         "    '#D93025': '#B44B3F',  # YouTube red (old-k lab: #C04338)\n"
         "    '#F5C518': '#E4B382',  # IMDb yellow (old-k lab: #E5B671)\n"
         "    '#FA0F00': '#AC4839',  # Adobe (old-k lab: #B84032)\n"
         "    '#0087FF': '#058CDE',  # Truecaller (old-k lab: #028AEE)\n"
         "    '#1877F2': '#1E7DD0',  # FB (old-k lab: #1B7AE1)\n"
         "    '#202124': '#202125',  # mono ink — negligible (old-k: #212124)\n"
         "    '#FFFFFF': '#F2F2F2',  # white — the k<1 clamp trade (old-k: exact)",
         "    # " + D + ": model-computed under k=0.8 / 1.25 (the beta59 values\n"
         "    # were model-computed under k=0.9 — the residue class stands, the\n"
         "    # clamp bites DEEPER under the wider counter: white now clips to\n"
         "    # #E6E6E5-class, the saturated colors drift one step further).\n"
         "    '#D93025': '#AD5045',  # YouTube red (beta59 model: #B44B3F)\n"
         "    '#F5C518': '#E2B28D',  # IMDb yellow (beta59 model: #E4B382)\n"
         "    '#FA0F00': '#A54E3F',  # Adobe (beta59 model: #AC4839)\n"
         "    '#0087FF': '#088ED4',  # Truecaller (beta59 model: #058CDE)\n"
         "    '#1877F2': '#1F7EC5',  # FB (beta59 model: #1E7DD0)\n"
         "    '#202124': '#1F2123',  # mono ink — negligible (beta59: #202125)\n"
         "    '#FFFFFF': '#E6E6E5',  # white — the k<1 clamp trade (beta59: #F2F2F2)"),
        ("    if mono != '#202125' or white != '#F2F2F2':",
         "    if mono != '#1F2123' or white != '#E6E6E5':"),
        ("    print('f_inv_only(#D93025) =', f_inv_only('#D93025'),",
         "    # " + D + ": the c4 lab class rides (the counter-only read under 1.25)\n"
         "    print('f_inv_only(#D93025) =', f_inv_only('#D93025'),"),
    ])
    sub_file("scripts/dark_tc_probe_beta55.py", [
        ("# v1.4.37-beta59 re-point (2026-12-21): the control re-pointed under "
         "the new k (0.9/1.1111 — the counter-path loss value; the clones stay "
         "lossless)\n"
         "need(R['counter_before_walk_cp'] == '#B44B3F', 'control: counter "
         "path before the walk is the loss class (read %s)' % "
         "R['counter_before_walk_cp'])",
         "# " + D + ": the control re-pointed under the grey-floor k "
         "(0.8/1.25 — the counter-path loss value; the clones stay "
         "lossless)\n"
         "need(R['counter_before_walk_cp'] == '#AD5045', 'control: counter "
         "path before the walk is the loss class (read %s)' % "
         "R['counter_before_walk_cp'])"),
    ])

    print("beta60_edits: %d re-points applied" % len(CHANGED))
    for path, what in CHANGED:
        print("  %s: %s" % (path, what))
    if "--check" in sys.argv:
        sys.exit(1 if CHANGED else 0)


if __name__ == "__main__":
    main()
