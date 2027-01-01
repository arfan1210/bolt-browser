#!/usr/bin/env python3
"""repin_gates_1519.py — THE STANDING SWEEP for the v1.4.37-beta98 build:
(a) re-points every gate file's version pins from 244/1.4.37-beta97 to
245/1.4.37-beta98 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta98 (the beta97 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE CLOBBER GUARD IS THE LAW (beta98 P1): the four rungs that pin
    the construction-time retry guard (test_v1515 E3, test_v1516 E3,
    test_v1517 D3, test_v1518 D3) move onto the carried-guarded shape;
    test_v1516's C4 seedOk pin (the beta97 corpse's "ok"-only line)
    moves onto the restored law (any completed copy seeds DONE, only a
    throw fails).
  - THE KEYWORD WART RETIRED: the three era-record F5 pins (test_v1515,
    test_v1516, test_v1517) re-point onto TITLE-ANCHORED splits ("THE
    BETA9x ROUND RECORD") — the beta97 round's loop catch: the blind
    `old_name + '")'` flip moved a historical split anchor onto the
    NEWEST record, which then had to happen to carry the OLD keyword. A
    title anchor is immune to every future version flip.
  - THE 240s BAND: 245 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 127/0/0/3 ->
    128/0/0/3 (beta98: ContainerCookieJarTest 17 -> 18 — the
    clobber-guard probe with its control leg); the copies stay
    byte-identical (test_v1505 pins that).
NO About-index slide this round — beta98 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1518 — nor this round's OWN new
files: test_v1519, instant_load_probe_beta98, repin_gates_1519, and
the RETIRED beta97 probe which stays as history).
--restore puts the version pins back (the probe + dated re-points do
not restore — the retired-probe convention is the round's own
history)."""
import glob
import re
import sys


def dated_repoints(s):
    """THE DATED RE-POINTS. Each edit asserts itself against the pristine
    prior-round pin forms only — AFTER the blind version flips ran (the
    markers below name the post-flip shapes; a second run finds the new
    forms already in place and skips)."""
    # (1) THE F-RUN PROBE RE-POINTS — every live rung's invocation moves
    # onto the beta98 probe (the path + EVERY message label shape).
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta97.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta98.py")'),
            ('instant_load_probe_beta97 — the "', 'instant_load_probe_beta98 — the "'),
            ('RED-on-pristine-beta96 instrument', 'RED-on-pristine-beta97 instrument'),
            ('the beta96 probe RETIRES', 'the beta97 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[67] — (the )?"',
               'instant_load_probe_beta98 — \\1"', s)

    # (2) THE CLOBBER GUARD IS THE LAW (beta98 P1) — dated; the markers
    # read the post-flip shapes (no version strings ride these pins, so
    # the flip does not touch them).
    D = "# v1.4.37-beta98 re-point (2026-12-29): "

    def norm(x):
        """a dated re-point reads the same whether its comment carries one
        "#" or a second one left by an earlier sweep (idempotence)."""
        return x.replace("# # ", "# ")

    # (2a) the construction-time retry guard: the four rungs' pin moves
    # onto the carried-guarded shape (a file that carries neither form
    # never had the pin — it passes untouched; the ladder's own gates
    # fail loudly on a wrong pin)
    old_guard = '     and "wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA\n'
    new_guard = ('     and "wantsCopy && seedState(t.profileId) == SEED_FAILED\\n" in BA\n'
                 '     and "&& !containerCarried(t.profileId)) {" in BA   # ' + D
                 + 'the CLOBBER GUARD — the retry may never fire over a carried jar\n')
    if old_guard in s:
        s = s.replace(old_guard, new_guard)

    # (2a') the SAME guard re-point in the need-leading shape (test_v1512
    # G5 + test_v1513 D4 — the ladder's own catch: the first sweep run
    # missed these two shapes)
    for old_lead, msg in (
            ('need("wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA\n'
             '     and "retryContainerManagerClone(t.profileId);" in BA,\n'
             '     "G5 the CONDITIONAL construction retry (never after a successful seed)")\n',
             "G5 the CONDITIONAL construction retry (never after a successful seed)"),
            ('need("wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA\n'
             '     and "retryContainerManagerClone(t.profileId);" in BA,\n'
             '     "D4 the CONDITIONAL construction retry (never after a successful seed)")\n',
             "D4 the CONDITIONAL construction retry (never after a successful seed)"),
    ):
        if old_lead in s:
            s = s.replace(old_lead,
                          'need("wantsCopy && seedState(t.profileId) == SEED_FAILED\\n" in BA\n'
                          '     and "&& !containerCarried(t.profileId)) {" in BA   # ' + D
                          + 'the CLOBBER GUARD — the retry may never fire over a carried jar\n'
                          '     and "retryContainerManagerClone(t.profileId);" in BA,\n'
                          '     "%s — never over a carried jar")\n' % msg)

    # (2b) test_v1516's C4 seedOk pin: the beta97 corpse's "ok"-only line
    # moves onto the restored law
    old_seed = '     and "boolean seedOk = \\"ok\\".equals(v2) && !held;" in BA,\n'
    new_seed = ('     and "boolean seedOk = !held && !\\"threw\\".equals(v2);" in BA,   # ' + D
                + 'the beta91 law restored — any completed copy seeds DONE, only a throw fails\n')
    if old_seed in s:
        s = s.replace(old_seed, new_seed)

    # (3) THE KEYWORD WART RETIRED — the era-record F5 pins move onto
    # TITLE-ANCHORED splits (the markers read the post-flip shapes: the
    # split anchors were "v1.4.37-beta98" after the blind flip)
    for marker, old_need, new_need in (
        ('F5 the beta95 record rides MAINTAINER.md")',
         'need("v1.4.37-beta95" in MAINT and "DECRYPT" in MAINT.split("v1.4.37-beta98")[1][:4000],\n'
         '     "F5 the beta95 record rides MAINTAINER.md")\n',
         'need("THE BETA95 ROUND RECORD" in MAINT,   # ' + D + 'title-anchored — the record\'s body moved to the archive (the 60KB law); a title anchor is immune to every future version flip\n'
         '     "F5 the beta95 record rides MAINTAINER.md (title-anchored; the body rides the archive)")\n'),
        ('F5 the beta96 record rides MAINTAINER.md")',
         'need("v1.4.37-beta96" in MAINT and "MERGE" in MAINT.split("v1.4.37-beta98")[1][:4000],\n'
         '     "F5 the beta96 record rides MAINTAINER.md")\n',
         'need("THE BETA96 ROUND RECORD" in MAINT and "MERGE" in MAINT.split("THE BETA96 ROUND RECORD")[1][:4000],   # ' + D + 'title-anchored — the keyword wart retired\n'
         '     "F5 the beta96 record rides MAINTAINER.md (title-anchored)")\n'),
    ):
        pos = s.find(marker)
        if pos >= 0:
            a = s.rfind("\nneed(", 0, pos) + 1
            b = s.index(")\n", pos) + 2
            block = s[a:b]
            if block != old_need:
                sys.exit("repin_gates_1519: %s: the old pin block did not match" % marker[:40])
            s = s[:a] + new_need + s[b:]
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "245", "244"
        old_name, new_name = "1.4.37-beta98", "1.4.37-beta97"
    else:
        old_code, new_code = "244", "245"
        old_name, new_name = "1.4.37-beta97", "1.4.37-beta98"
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
               "1516", "1517", "1518")]
    own = ["scripts/test_v1519.py",
           "scripts/instant_load_probe_beta98.py",
           "scripts/instant_load_probe_beta97.py",
           "scripts/repin_gates_1519.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 127/0/0/3; beta97: the sync merge-write probes (CookieDbTest))"
    lab_new = "(the local baseline: 128/0/0/3; beta98: the clobber-guard probes (ContainerCookieJarTest))"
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
        s = s.replace(old_code + " / 1.4.37-beta97-beta89",
                      new_code + " / 1.4.37-beta98-beta89")
        s = s.replace(old_code + "/1.4.37-beta97-beta89",
                      new_code + " / 1.4.37-beta98-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta96", "-beta95", "-beta94", "-beta93", "-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
        # ---- THE DATED RE-POINTS (this round's family; run AFTER the
        # blind flips — the markers read the post-flip shapes)
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1519: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
