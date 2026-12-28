#!/usr/bin/env python3
"""repin_gates_1514.py — THE STANDING SWEEP for the v1.4.37-beta93 build:
(a) re-points every gate file's version pins from 239/1.4.37-beta92 to
240/1.4.37-beta93 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta93 (the beta92 probe RETIRES behind it; the
    file stays as the round's own history) — test_v1513's own probe run
    + the members re-pointed at beta92.
  - THE test_v1460 EXISTS-GATE RE-POINT (beta93 P2 leg 1): the beta40-era
    pin `"dest.exists()) continue;  // never overwrite a live DB"` named the
    retired clone's loop shape; the beta93 registry-aware clone resolves
    the destination inside a loop over the WebView roots and the gate
    is a block that tags how=exists — re-pointed dated onto the block
    (same law: a live Chromium's DB is never overwritten).
  - THE 240s BAND JOINS test_v1390's versionCode regex (beta93 = 240;
    239 rode the 230s band).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 113/0/0/3 ->
    132/0/0/3 (beta93: +19 behaviour probes); the copies stay
    byte-identical (test_v1505 pins that).
NO About-index slide this round — beta93 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1513 — nor this round's OWN new
files: test_v1514, instant_load_probe_beta93, repin_gates_1514, and
the RETIRED beta92 probe which stays as history).
--restore puts the version pins back (the probe + dated re-points do
not restore — the retired-probe convention is the round's own
history)."""
import glob
import re
import sys


def dated_repoints(s):
    """THE DATED RE-POINTS. Each edit asserts itself against the pristine
    prior-round pin forms only (a second run finds the new forms already
    in place and skips)."""
    # (1) THE F-RUN PROBE RE-POINTS — every live rung's invocation moves
    # onto the beta93 probe (the path + EVERY message label shape).
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta92.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta93.py")'),
            ('instant_load_probe_beta92 — the "', 'instant_load_probe_beta93 — the "'),
            ('RED-on-pristine-beta91 instrument', 'RED-on-pristine-beta92 instrument'),
            ('the beta91 probe RETIRES', 'the beta92 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[12] — (the )?"',
               'instant_load_probe_beta93 — \\1"', s)

    # (2) THE test_v1460 EXISTS-GATE RE-POINT (beta93 P2 leg 1, dated)
    pairs_1460 = [
        ('need("dest.exists()) continue;         // never overwrite a live DB" in TJ,\n'
         '     "the first-time gate (a live Chromium\'s DB is never overwritten)")',
         'need("if (dest.exists()) {" in TJ          # v1.4.37-beta93 re-point (2026-12-29): the registry-aware clone resolves the dest inside a loop over the WebView roots; the gate is a block that tags how=exists\n'
         '     and "// never overwrite a live DB" in TJ,\n'
         '     "the first-time gate (a live Chromium\'s DB is never overwritten)")'),
    ]
    for old, new in pairs_1460:
        if old in s:
            s = s.replace(old, new)

    # (3) THE 240s BAND JOIN (test_v1390, dated)
    band_old = 'versionCode 23[0-9]\\b", gradle) is not None,  # v1.4.37-beta83 re-point (2026-12-26)'
    band_new = ('versionCode 23[0-9]\\b|versionCode 24[0-9]\\b", gradle) is not None,'
                '  # v1.4.37-beta93 re-point (2026-12-29): the 240s band joins (beta93 = 240)'
                '  # v1.4.37-beta83 re-point (2026-12-26)')
    if band_old in s:
        s = s.replace(band_old, band_new)
    return s
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "240", "239"
        old_name, new_name = "1.4.37-beta93", "1.4.37-beta92"
    else:
        old_code, new_code = "239", "240"
        old_name, new_name = "1.4.37-beta92", "1.4.37-beta93"
    changed = []
    frozen = ["scripts/repin_gates_%s.py" % n for n in
              ("1421", "1423", "1424", "1425", "1426", "1427", "1428",
               "1429", "1430", "1431", "1432", "1433", "1434", "1435",
               "1436", "1437", "1437b", "1437c", "1437d", "1437e", "1437f",
               "1437g", "1437h", "1437i", "1437j", "1437k", "1437l", "1437m",
               "1437n", "1437o", "1437p", "1437q", "1437r", "1438", "1439",
               "1440", "1441", "1442", "1443", "1444", "1445", "1446",
               "1447", "1448", "1449", "1450", "1451", "1452", "1453",
               "1454", "1455", "1456", "1457", "1458", "1459", "1460",
               "1461", "1462", "1463", "1464", "1465", "1466", "1467",
               "1468", "1469", "1470", "1471", "1472", "1473", "1474",
               "1475", "1476", "1477", "1478", "1479", "1480", "1482",
               "1483", "1484", "1485", "1486", "1487", "1488", "1489",
               "1490", "1491", "1492", "1493", "1494", "1495", "1496",
               "1497", "1498", "1499", "1500", "1501", "1502", "1503",
               "1504", "1505", "1506", "1507", "1508",
               "1509", "1510", "1511", "1512", "1513")]
    own = ["scripts/test_v1514.py",
           "scripts/instant_load_probe_beta93.py",
           "scripts/instant_load_probe_beta92.py",
           "scripts/repin_gates_1514.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 113/0/0/3; beta92: +15 behaviour probes)"
    lab_new = "(the local baseline: 132/0/0/3; beta93: +19 behaviour probes)"
    for p in (".github/workflows/release.yml", "scripts/ci/release.yml"):
        try:
            src = open(p, encoding="utf8").read()
        except Exception:
            continue
        if lab_old in src:
            open(p, "w", encoding="utf8").write(src.replace(lab_old, lab_new))
            print("relabeled", p)
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + sorted(glob.glob("scripts/beta9*_round.py"))
             + sorted(glob.glob("scripts/test_beta9*_round.py"))
             + ["scripts/preset_probe_beta63.py",
                "scripts/weight_probe_beta62.py",
                "scripts/recovery_probe_beta66.py",
                "scripts/dark_stability_probe_beta59.py",
                "scripts/dark_depth_probe_beta60.py",
                "scripts/dark_tcsync_probe_beta61.py",
                "scripts/dark_svg_probe_beta52.py",
                "scripts/dark_svg_probe_beta53.py",
                "scripts/dark_svg_probe_beta54.py",
                "scripts/fast_truth_probe_beta64.py",
                "scripts/instant_speed_probe_beta65.py",
                "scripts/efficiency_probe_beta67.py",
                "scripts/realimpact_probe_beta68.py",
                "scripts/adblock_consult_probe_beta69.py",
                "scripts/instant_load_probe_beta72.py",
                "scripts/instant_load_probe_beta73.py",
                "scripts/instant_load_probe_beta74.py",
                "scripts/instant_load_probe_beta76.py",
                "scripts/instant_load_probe_beta77.py",
                "scripts/instant_load_probe_beta78.py",
                "scripts/instant_load_probe_beta79.py"]
             if p not in frozen and p not in own]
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
        # the NAME's 'in <file>' shape (v1511's CHANGELOG-top pin family)
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # ---- the versionName pins (the gradle-check need + messages)
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace(old_name + ' (app/build.gradle)',
                      new_name + ' (app/build.gradle)')
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        # the regex-escaped form
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        # the group-compare form
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        # the CHANGELOG-top bracket form
        s = s.replace("## [" + old_name + "]", "## [" + new_name + "]")
        # ---- THE CHAIN MESSAGES (the wart-aware law): only the LEADING
        # element flips; any "-betaNN" tail of an earlier wart rides.
        s = s.replace(old_code + " / 1.4.37-beta92-beta89",
                      new_code + " / 1.4.37-beta93-beta89")
        s = s.replace(old_code + "/1.4.37-beta92-beta89",
                      new_code + " / 1.4.37-beta93-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
                       "-beta85", "-beta84",
                       "-beta83", "-beta82", "-beta81", "-beta80", "-beta79",
                       "-beta78", "-beta77", "-beta76", "-beta75",
                       "-beta74", "-beta73", "-beta72", "-beta71",
                       "-beta70", "-beta69", "-beta68", "-beta67",
                       "-beta66", "-beta65", "-beta64", "-beta63",
                       "-beta62", "-beta61", "-beta60", "-beta59",
                       "-beta58", "-beta57", "-beta56", "-beta55",
                       "-beta54", "-beta53", "-beta52", "-beta51",
                       "-beta50", "-beta49", "-beta48", "-beta47",
                       "-beta46", "-beta45", "-beta44", "-beta43",
                       "-beta42", "-beta41", "-beta40", "-beta39",
                       "-beta38", "-beta37", "-beta36", "-beta35",
                       "-beta34", "-beta33", "-beta32", "-beta31",
                       "-beta30", "-beta29", "-beta28", "-beta27",
                       "-beta26", "-beta25"]:
            pat = old_name + suffix
            if pat in s and (new_name + suffix) not in s:
                idx = 0
                while True:
                    i = s.find(pat, idx)
                    if i < 0:
                        break
                    end = i + len(pat)
                    if end >= len(s) or not s[end].isdigit():
                        s = s[:i] + new_name + suffix + s[end:]
                        idx = i + len(new_name) + len(suffix)
                    else:
                        idx = end
        # ---- THE DATED RE-POINTS (this round's family)
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1514: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
