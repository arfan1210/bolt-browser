#!/usr/bin/env python3
"""repin_gates_1523.py — THE STANDING SWEEP for the v1.4.37-beta102 build:
(a) re-points every gate file's version pins from 248/1.4.37-beta101 to
249/1.4.37-beta102 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated version-chain
messages — the wart-aware law: only the LEADING element flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta101 (the beta100 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 137/0/0/3 ->
    140/0/0/3 (beta101: ContainerSeedTest +3 — the whole-profile seed +
    the profile-namespace probes); the copies stay byte-identical
    (test_v1505 pins that).
  - test_v1521 (the beta100 gate) keeps its pins: the legacy fallback
    line, the dead readback line and the 9 old seed probes are all still
    on the tree byte-exact — only its version pins + the E3 probe path
    are re-pointed (the blind flips + the probe re-point).
NO About-index slide this round — beta101 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1521 — nor this round's OWN new files:
test_v1522, instant_load_probe_beta101, repin_gates_1523, and the
RETIRED beta100 probe which stays as history).
--restore puts the version pins back (the probe + dated re-points do
not restore — the retired-probe convention is the round's own history)."""
import glob
import re
import sys

D = "# v1.4.37-beta101 re-point (2026-12-29): "

# the retired copy-clone seed line — every gate that pins it
SEED_LINE = 'if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);'


def dated_repoints(s):
    """THE DATED RE-POINTS. Each edit asserts itself against the pristine
    prior-round pin forms only — AFTER the blind version flips ran."""
    # (1) THE F-RUN PROBE RE-POINTS
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta101.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta102.py")'),
            ('instant_load_probe_beta101 — the "',
             'instant_load_probe_beta102 — the "'),
            ('RED-on-pristine-beta100 instrument',
             'RED-on-pristine-beta101 instrument'),
            ('the beta100 probe RETIRES', 'the beta101 probe RETIRES'),
    ):
        s = s.replace(old, new)
    # (2) THE ROBOLECTRIC BASELINE LABEL PIN (test_v1522 F8)
    s = s.replace('(the local baseline: 140/0/0/3; beta101: the whole-profile seed + ',
                  '(the local baseline: 143/0/0/3; beta102: the orphan-profile prune + ')
    s = s.replace('"profile-namespace probes (ContainerSeedTest))" in WF',
                  '"the no-wait door probes (ContainerSeedTest))" in WF')
    s = s.replace('byte-identical with the 140/0/0/3 label',
                  'byte-identical with the 143/0/0/3 label')
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "249", "248"
        old_name, new_name = "1.4.37-beta102", "1.4.37-beta101"
    else:
        old_code, new_code = "248", "249"
        old_name, new_name = "1.4.37-beta101", "1.4.37-beta102"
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
               "1509", "1510", "1511", "1512", "1513", "1514", "1515",
               "1516", "1517", "1518", "1519", "1520", "1521", "1522")]
    own = ["scripts/test_v1523.py",
           "scripts/instant_load_probe_beta102.py",
           "scripts/instant_load_probe_beta101.py",
           "scripts/instant_load_probe_beta100.py",
           "scripts/repin_gates_1523.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 140/0/0/3; beta101: the whole-profile seed + profile-namespace probes (ContainerSeedTest))"
    lab_new = "(the local baseline: 143/0/0/3; beta102: the orphan-profile prune + the no-wait door probes (ContainerSeedTest))"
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
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # ---- the versionName pins
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace(old_name + ' (app/build.gradle)',
                      new_name + ' (app/build.gradle)')
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        s = s.replace("## [" + old_name + "]", "## [" + new_name + "]")
        # ---- THE CHAIN MESSAGES (the wart-aware law)
        s = s.replace(old_code + " / 1.4.37-beta100-beta89",
                      new_code + " / 1.4.37-beta101-beta89")
        s = s.replace(old_code + "/1.4.37-beta100-beta89",
                      new_code + " / 1.4.37-beta101-beta89")
        for suffix in ["-beta98", "-beta97", "-beta96", "-beta95", "-beta94", "-beta93", "-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
        # ---- THE DATED RE-POINTS (after the blind flips)
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1523: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
