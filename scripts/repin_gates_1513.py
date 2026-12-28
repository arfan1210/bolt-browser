#!/usr/bin/env python3
"""repin_gates_1513.py — THE STANDING SWEEP for the v1.4.37-beta92 build:
(a) re-points every gate file's version pins from 238/1.4.37-beta91 to
239/1.4.37-beta92 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta92 (the beta91 probe RETIRES behind it; the
    file stays as the round's own history) — test_v1512's own probe run
    + the nine members re-pointed at beta91 (test_v1502 + test_v1503 +
    test_v1504 + test_v1505's H5 + test_v1506's F10 + test_v1507's F7 +
    test_v1508's F9 + test_v1509's F8 + test_v1510's G8 + test_v1511's run).
  - THE __Secure- DOMAIN-SCOPE RE-POINT (beta92 P1): test_v1512's G13
    ("the __Host-/__Secure- host-only split") re-points dated onto the
    beta92 law — ONLY __Host- is host-only; __Secure- rides the Domain
    leg. (The old pin had gone GREEN-VACUOUS: an unrelated
    expireCookies line still carries the `startsWith("__Secure-")`
    substring, so the old "in BA" test could no longer see the copy
    loop's branch — a pin that cannot fail is not a pin.)
NO About-index slide this round — beta92 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
NO versionCode band join this round: 239 rides the 230s band test_v1390
gained at beta83 (the next join opens at 240).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1512 — nor this round's OWN new
files: test_v1513, instant_load_probe_beta92, repin_gates_1513, and
the RETIRED beta91 probe which stays as history).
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
    # onto the beta92 probe (the path + EVERY message label shape). The
    # beta91 sweep re-pointed only some wrap shapes: test_v1506/1507/1508/
    # 1509/1511 still LABELLED the beta90 instrument and test_v1510 the
    # beta91 one while each ran the newer probe — a failure there named
    # the wrong instrument. Both older labels are re-pointed here.
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta91.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta92.py")'),
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta90.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta92.py")'),
            ('instant_load_probe_beta91 — the "', 'instant_load_probe_beta92 — the "'),
            ('instant_load_probe_beta90 — the "', 'instant_load_probe_beta92 — the "'),
            ('RED-on-pristine-beta90 instrument', 'RED-on-pristine-beta91 instrument'),
            ('RED-on-pristine-beta89 instrument', 'RED-on-pristine-beta91 instrument'),
            ('the beta90 probe RETIRES', 'the beta91 probe RETIRES'),
            ('the beta89 probe RETIRES', 'the beta91 probe RETIRES'),
    ):
        s = s.replace(old, new)
    # the label's other wrap shape ("… — \"" with no "the" on that line)
    s = re.sub(r'instant_load_probe_beta9[01] — (the )?"',
               'instant_load_probe_beta92 — \\1"', s)

    # (2) THE __Secure- DOMAIN-SCOPE RE-POINT (beta92 P1, dated): only
    # __Host- is host-only; __Secure- rides the Domain=<base> leg.
    pairs_scope = [
        ('need("name.startsWith(\\"__Host-\\")" in BA and "name.startsWith(\\"__Secure-\\")" in BA,\n     "G13 the __Host-/__Secure- host-only split")',
         'need("if (hostPrefix) {" in BA and "boolean securePrefix" not in BA,\n     "G13 ONLY __Host- is host-only — __Secure- names ride the Domain leg "\n     "(beta92 P1 re-point, dated: the beta91 host-only split was the "\n     "cross-subdomain sign-in corpse)")'),
    ]
    for old, new in pairs_scope:
        if old in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "239", "238"
        old_name, new_name = "1.4.37-beta92", "1.4.37-beta91"
    else:
        old_code, new_code = "238", "239"
        old_name, new_name = "1.4.37-beta91", "1.4.37-beta92"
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
               "1509", "1510", "1511", "1512")]
    own = ["scripts/test_v1513.py",
           "scripts/instant_load_probe_beta92.py",
           "scripts/instant_load_probe_beta91.py",
           "scripts/repin_gates_1513.py"]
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
        s = s.replace(old_code + " / 1.4.37-beta91-beta89",
                      new_code + " / 1.4.37-beta92-beta89")
        s = s.replace(old_code + "/1.4.37-beta91-beta89",
                      new_code + " / 1.4.37-beta92-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
    print("repin_gates_1513: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
