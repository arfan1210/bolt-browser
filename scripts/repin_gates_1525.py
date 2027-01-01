#!/usr/bin/env python3
"""repin_gates_1525.py — THE STANDING SWEEP for the v1.4.37-beta104 build:
re-points every gate file's version pins from 250/1.4.37-beta103 to
251/1.4.37-beta104 in every shape; re-points live rungs onto
instant_load_probe_beta104; relabels both CI copies' Robolectric baseline
146/0/0/3 -> 150/0/0/3 (beta104: +4 container/workspace probes).
Idempotent; never touches itself or its own new probe/gate."""
import glob
import sys

FROZEN = ["scripts/repin_gates_%s.py" % n for n in (
    "1421", "1423", "1424", "1425", "1426", "1427", "1428", "1429",
    "1430", "1431", "1432", "1433", "1434", "1435", "1436", "1437",
    "1437b", "1437c", "1437d", "1437e", "1437f", "1437g", "1437h",
    "1437i", "1437j", "1437k", "1437l", "1437m", "1437n", "1437o",
    "1437p", "1437q", "1437r", "1438", "1439", "1440", "1441", "1442",
    "1443", "1444", "1445", "1446", "1447", "1448", "1449", "1450",
    "1451", "1452", "1453", "1454", "1455", "1456", "1457", "1458",
    "1459", "1460", "1461", "1462", "1463", "1464", "1465", "1466",
    "1467", "1468", "1469", "1470", "1471", "1472", "1473", "1474",
    "1475", "1476", "1477", "1478", "1479", "1480", "1482", "1483",
    "1484", "1485", "1486", "1487", "1488", "1489", "1490", "1491",
    "1492", "1493", "1494", "1495", "1496", "1497", "1498", "1499",
    "1500", "1501", "1502", "1503", "1504", "1505", "1506", "1507",
    "1508", "1509", "1510", "1511", "1512", "1513", "1514", "1515",
    "1516", "1517", "1518", "1519", "1520", "1521", "1522", "1523",
    "1524")]
OWN = ["scripts/test_v1525.py", "scripts/instant_load_probe_beta104.py",
       "scripts/repin_gates_1525.py"]

SUFFIXES = ["-beta%d" % n for n in range(103, -1, -1)]


def dated_repoints(s):
    # F-run probe re-points
    for old, new in (
        ('os.path.join(ROOT, "scripts/instant_load_probe_beta103.py")',
         'os.path.join(ROOT, "scripts/instant_load_probe_beta104.py")'),
        ('instant_load_probe_beta103 — the "',
         'instant_load_probe_beta104 — the "'),
        ('RED-on-pristine-beta102 instrument', 'RED-on-pristine-beta103 instrument'),
        ('the beta103 probe RETIRES', 'the beta104 probe RETIRES'),
    ):
        s = s.replace(old, new)
    # Robolectric baseline label pins (old test_v1524 F8 + earlier F8s)
    lab_old = ("(the local baseline: 146/0/0/3; beta103: the API-24-safe "
               "compat + import-keep probes (CompatSafeTest))")
    lab_new = ("(the local baseline: 150/0/0/3; beta104: the persistent "
               "container identity + Android 12-14 compat probes "
               "(ContainerSeedTest + CompatSafeTest + WorkspacesTabTest))")
    s = s.replace(lab_old, lab_new)
    s = s.replace('"(the local baseline: 146/0/0/3; beta103: the API-24-safe compat + "',
                  '"(the local baseline: 150/0/0/3; beta104: the persistent container identity + "')
    s = s.replace('"import-keep probes (CompatSafeTest))" in WF',
                  '"Android 12-14 compat probes (ContainerSeedTest + CompatSafeTest + WorkspacesTabTest))" in WF')
    s = s.replace('byte-identical with the 146/0/0/3 label',
                  'byte-identical with the 150/0/0/3 label')
    # v1.4.37-beta104 integration re-point (2026-12-30): the fresh-slot scan
    # probe (+1) moves the Robolectric baseline 150/0/0/3 -> 151/0/0/3 on the
    # three beta101-103 gates that pin the label (their F8)
    for old, new in (
            ('"(the local baseline: 150/0/0/3; beta104: the persistent container identity + "',
             '"(the local baseline: 151/0/0/3; beta104: the persistent container identity + "'),
            ('"Android 12-14 compat probes (ContainerSeedTest + CompatSafeTest + WorkspacesTabTest))" in WF,',
             '"Android 12-14 compat probes + the fresh-slot scan (ContainerSeedTest + CompatSafeTest + WorkspacesTabTest))" in WF,   # v1.4.37-beta104 integration re-point (2026-12-30): +1 fresh-slot scan probe'),
            ('"F8 both CI workflow copies are byte-identical with the 150/0/0/3 label")',
             '"F8 both CI workflow copies are byte-identical with the 151/0/0/3 label")'),
    ):
        s = s.replace(old, new)
    return s


def main():
    old_code, new_code = "250", "251"
    old_name, new_name = "1.4.37-beta103", "1.4.37-beta104"
    lab_old = ("(the local baseline: 146/0/0/3; beta103: the API-24-safe "
               "compat + import-keep probes (CompatSafeTest))")
    lab_new = ("(the local baseline: 150/0/0/3; beta104: the persistent "
               "container identity + Android 12-14 compat probes "
               "(ContainerSeedTest + CompatSafeTest + WorkspacesTabTest))")
    for p in (".github/workflows/release.yml", "scripts/ci/release.yml"):
        try:
            src = open(p, encoding="utf8").read()
        except OSError:
            continue
        if lab_old in src:
            open(p, "w", encoding="utf8").write(src.replace(lab_old, lab_new))
            print("relabeled", p)
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + sorted(glob.glob("scripts/beta9*_round.py"))
             + sorted(glob.glob("scripts/test_beta9*_round.py"))
             + [p for p in (
                 "scripts/preset_probe_beta63.py", "scripts/weight_probe_beta62.py",
                 "scripts/recovery_probe_beta66.py", "scripts/dark_stability_probe_beta59.py",
                 "scripts/dark_depth_probe_beta60.py", "scripts/dark_tcsync_probe_beta61.py",
                 "scripts/dark_svg_probe_beta52.py", "scripts/dark_svg_probe_beta53.py",
                 "scripts/dark_svg_probe_beta54.py", "scripts/fast_truth_probe_beta64.py",
                 "scripts/instant_speed_probe_beta65.py", "scripts/efficiency_probe_beta67.py",
                 "scripts/realimpact_probe_beta68.py", "scripts/adblock_consult_probe_beta69.py",
                 "scripts/instant_load_probe_beta72.py", "scripts/instant_load_probe_beta73.py",
                 "scripts/instant_load_probe_beta74.py", "scripts/instant_load_probe_beta76.py",
                 "scripts/instant_load_probe_beta77.py", "scripts/instant_load_probe_beta79.py")
                if p not in FROZEN and p not in OWN]
             if p not in FROZEN and p not in OWN]
    changed = []
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except OSError:
            continue
        orig = src
        s = src
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        # v1.4.37-beta104 integration (2026-12-30): the versionName
        # equality-pin shape every earlier sweep carried was MISSING here —
        # test_v1389's V1 pin moved its code to 251 while its name stayed
        # "1.4.37-beta103" (a ladder failure the untested branch never saw).
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace(old_name + ' (app/build.gradle)', new_name + ' (app/build.gradle)')
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        s = s.replace("## [" + old_name + "]", "## [" + new_name + "]")
        for suffix in SUFFIXES:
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
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1525: %d files re-pointed %s/%s -> %s/%s"
          % (len(changed), old_code, old_name, new_code, new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
