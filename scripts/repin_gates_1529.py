#!/usr/bin/env python3
"""repin_gates_1529.py — THE STANDING SWEEP for the v1.4.37-beta108 build:
re-points every gate file's version pins from 254/1.4.37-beta107 to
255/1.4.37-beta108 in every shape; re-points live rungs onto
instant_load_probe_beta107; relabels both CI copies' Robolectric baseline
205/0/0/3 -> 211/0/0/3 (beta108: +6 — VoiceModelsTest).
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
    "1524", "1525", "1526", "1527", "1528")]
OWN = ["scripts/test_v1529.py", "scripts/instant_load_probe_beta109.py",
       "scripts/repin_gates_1529.py"]

SUFFIXES = ["-beta%d" % n for n in range(107, -1, -1)]

LAB_OLD = ("(the local baseline: 205/0/0/3; beta107: the default-size truth + "
           "split-control probes (StorageTruthTest v2 + ReclaimV2Test + "
           "SplitRatioTest swap) + beta106: the storage-truth + adjustable-split "
           "probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + "
           "DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit "
           "+ pipe-rebuild + the close-law / reference-sweep / cache-budget probes "
           "(SplitViewTest + ContainerReclaimTest + ContainerIdentityTest + "
           "CacheBudgetTest))")
LAB_NEW = ("(the local baseline: 211/0/0/3; beta108: the voice-model settings truth "
           "+ storage diet probes (VoiceModelsTest) + beta107: the default-size truth + "
           "split-control probes (StorageTruthTest v2 + ReclaimV2Test + "
           "SplitRatioTest swap) + beta106: the storage-truth + adjustable-split "
           "probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + "
           "DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit "
           "+ pipe-rebuild + the close-law / reference-sweep / cache-budget probes "
           "(SplitViewTest + ContainerReclaimTest + ContainerIdentityTest + "
           "CacheBudgetTest))")
# the gates pin the label's PREFIX: the same prefix re-point carries them
LAB_PREFIX_OLD = "205/0/0/3; beta107: the default-size truth + split-control probes"
LAB_PREFIX_NEW = ("211/0/0/3; beta108: the voice-model settings truth + storage diet "
                  "probes (VoiceModelsTest) + beta107: the default-size truth + "
                  "split-control probes")


def dated_repoints(s):
    for old, new in (
        ('instant_load_probe_beta107.py', 'instant_load_probe_beta109.py'),
        ('instant_load_probe_beta107', 'instant_load_probe_beta109'),
        (LAB_PREFIX_OLD, LAB_PREFIX_NEW),
        ('byte-identical with the 205/0/0/3 label',
         'byte-identical with the 216/0/0/3 label'),
        ('RED-on-pristine-beta106 instrument', 'RED-on-pristine-beta108 instrument'),
        ('the beta107 probe RETIRES', 'the beta109 probe RETIRES'),
        ('m2.group(1) == "1.4.37-beta107"', 'm2.group(1) == "1.4.37-beta109"'),
        ('r"(\\d+)/0/0/3; beta107", CI1', 'r"(\\d+)/0/0/3; beta108", CI1'),
        # beta108's own law changes, dated:
        # (1) the favicon budget 50 MB -> 1 MB (P3.2) — the beta66-era gate
        #     pins the CURRENT cap (tightened, never weakened)
        ('const val MAX_BYTES = 50L * 1024 * 1024', 'const val MAX_BYTES = 1024L * 1024L'),
        ('"the size cap is 50 MB"', '"the size cap is 1 MB (beta108: P3.2 tightened it)"'),
        ('the favicon LRU eviction (1000 icons / 50 MB)', 'the favicon LRU eviction (1000 icons / 1 MB since beta108)'),
        # (2) the delete diag names the model (P1.2): the beta107 gate's
        #     literal pin re-points onto the richer line
        ('"voice models delete freedBytes=" in SI', '"voice models delete name=" in SI'),
        ('"voice models delete freedBytes=" in SI and', '"voice models delete name=" in SI and'),
        # (3) the beta107 gate's tally pin rides the CURRENT label
        ('and _m.group(1) == "205",', 'and _m.group(1) == "216",'),
        ('"G6 both CI copies carry the same tally 205/0/0/3"', '"G6 both CI copies carry the same tally 216/0/0/3"'),
        (LAB_OLD, LAB_NEW),
    ):
        s = s.replace(old, new)
    return s


def main():
    old_code, new_code = "254", "255"
    old_name, new_name = "1.4.37-beta107", "1.4.37-beta108"
    for p in (".github/workflows/release.yml", "scripts/ci/release.yml"):
        try:
            src = open(p, encoding="utf8").read()
        except OSError:
            continue
        if LAB_OLD in src:
            open(p, "w", encoding="utf8").write(src.replace(LAB_OLD, LAB_NEW))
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
                 "scripts/instant_load_probe_beta77.py", "scripts/instant_load_probe_beta79.py",
                 "scripts/instant_load_probe_beta104.py", "scripts/instant_load_probe_beta105.py",
                 "scripts/instant_load_probe_beta106.py", "scripts/instant_load_probe_beta107.py")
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
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace(old_name + " (app/build.gradle)", new_name + " (app/build.gradle)")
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
    print("repin_gates_1529: %d files re-pointed %s/%s -> %s/%s"
          % (len(changed), old_code, old_name, new_code, new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
