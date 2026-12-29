#!/usr/bin/env python3
"""repin_gates_1520.py — THE STANDING SWEEP for the v1.4.37-beta99 build:
(a) re-points every gate file's version pins from 245/1.4.37-beta98 to
246/1.4.37-beta99 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta99 (the beta98 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE COPY-TIME CLONE IS RETIRED (beta99 P1): a Copy-of-main container
    shares main's LIVE jar — nothing to clone. The seed line
    `if (copyMain && seedState(n) == SEED_PENDING)
    cloneMainCookiesIntoContainer(n);` is pinned by EIGHT rungs (test_
    v1512 G4, test_v1513 D2, test_v1514 G7, test_v1515 C5, test_v1516
    C5, test_v1517 C5, test_v1518 C5, test_v1519 C5) — each moves onto
    an ABSENCE pin + the shared-jar law. The copy-mode seed-once skip
    legs (test_v1512 G2/G3 + test_v1513 C1/D3) move onto absence pins.
  - THE COOKIE-MANAGER CALL SITE (test_v1506 A6): buildWeb's line is
    now the copy-branch ternary (a copy tab reads the DEFAULT jar).
  - THE 240s BAND: 246 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 128/0/0/3 ->
    130/0/0/3 (beta99: TabCopyFlagTest +2 — the copy-flag persistence
    round-trip); the copies stay byte-identical (test_v1505 pins that).
NO About-index slide this round — beta99 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1519 — nor this round's OWN new
files: test_v1520, instant_load_probe_beta99, repin_gates_1520, and
the RETIRED beta98 probe which stays as history).
--restore puts the version pins back (the probe + dated re-points do
not restore — the retired-probe convention is the round's own
history)."""
import glob
import re
import sys

D = "# v1.4.37-beta99 re-point (2026-12-29): "

# the retired copy-clone seed line — every gate that pins it
SEED_LINE = 'if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);'


def dated_repoints(s):
    """THE DATED RE-POINTS. Each edit asserts itself against the pristine
    prior-round pin forms only — AFTER the blind version flips ran (the
    markers below name the post-flip shapes)."""

    # (1) THE F-RUN PROBE RE-POINTS
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta98.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta99.py")'),
            ('instant_load_probe_beta98 — the "', 'instant_load_probe_beta99 — the "'),
            ('RED-on-pristine-beta97 instrument', 'RED-on-pristine-beta98 instrument'),
            ('the beta97 probe RETIRES', 'the beta98 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[78] — (the )?"',
               'instant_load_probe_beta99 — \\1"', s)

    # (2) THE COPY-TIME CLONE IS RETIRED — every need() that pins the
    # seed line (need-leading and continuation shapes both) moves onto
    # the ABSENCE pin + the shared-jar law
    if ('"' + SEED_LINE + '" in BA' in s) and ('not in BA' not in s.split(SEED_LINE)[1][:40]):
        pos = 0
        while True:
            i = s.find('"' + SEED_LINE + '" in BA', pos)
            if i < 0:
                break
            a = s.rfind("\nneed(", 0, i) + 1
            # a continuation line (the need( starts earlier): re-anchor to
            # the statement's need( — walk back over continuation lines
            while a > 0:
                prev = s.rfind("\n", 0, a - 1) + 1
                line = s[prev:a - 1] if a > 1 else ""
                if line.strip().startswith(("need(", "and ", "(")):
                    if line.strip().startswith("need("):
                        break
                    a = prev
                else:
                    break
            b = s.index(")\n", i) + 2
            block = s[a:b]
            # the gate's own message label (the last string literal)
            msgs = re.findall(r'"([^"]*?)":?\)?\s*$', block.strip())
            label = msgs[-1] if msgs else "the seed line"
            new_block = ('need("' + SEED_LINE + '" not in BA   # ' + D
                         + 'the copy-time clone is RETIRED (a copy container shares main\'s live jar — nothing to clone)\n'
                         '     and "t.containerIsCopy = true;" in BA and "seedSet(n, SEED_DONE);" in BA,\n'
                         '     "' + label + ' — the copy open retires the clone (the shared jar)")\n')
            s = s[:a] + new_block + s[b:]
            pos = a + len(new_block)
    # (3) THE COPY-MODE SEED-SKIP LEGS RETIRE (test_v1512 G2/G3 +
    # test_v1513 C1/D3)
    s = s.replace(
        "need('\"container seed skip=already-seeded\"' in BA,\n"
        "     \"G2 the this-process skip leg\")",
        "need('\"container seed skip=already-seeded\"' not in BA,   # " + D
        + "the copy-mode skip leg RETIRES (the share needs no seed)\n"
        "     \"G2 RETIRED: the this-process skip leg (the shared jar is never seeded)\")")
    s = s.replace(
        "need(\"protected boolean containerJarOnDisk(int n)\" in BA\n"
        "     and \"container seed skip=jar-on-disk\" in BA,",
        "need(\"protected boolean containerJarOnDisk(int n)\" in BA   # " + D
        + "the method stays (pinned history, dead for copy mode)\n"
        "     and \"container seed skip=jar-on-disk\" not in BA,")
    s = s.replace(
        "need(\"else if (seedState(n) == SEED_NONE && containerJarOnDisk(n)) {\" in BA\n"
        "     and '\"container seed skip=already-seeded\"' in BA,",
        "need(\"else if (seedState(n) == SEED_NONE && containerJarOnDisk(n)) {\" not in BA   # " + D
        + "the copy-mode skip legs RETIRE\n"
        "     and '\"container seed skip=already-seeded\"' not in BA,")
    # (4) THE COOKIE-MANAGER CALL SITE (test_v1506 A6)
    s = s.replace(
        'need("CookieManager cm = cookieManagerFor(profileId);" in TAB,\n'
        '     "A6 the container cookie (buildWeb -> cookieManagerFor(profileId))")',
        'need("CookieManager cm = containerIsCopy ? CookieManager.getInstance()" in TAB   # ' + D
        + 'the copy tab reads the DEFAULT jar\n'
        '     and ": cookieManagerFor(profileId);" in TAB,\n'
        '     "A6 the container cookie (a copy tab -> the default jar; a Fresh tab -> cookieManagerFor)")')
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "246", "245"
        old_name, new_name = "1.4.37-beta99", "1.4.37-beta98"
    else:
        old_code, new_code = "245", "246"
        old_name, new_name = "1.4.37-beta98", "1.4.37-beta99"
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
               "1516", "1517", "1518", "1519")]
    own = ["scripts/test_v1520.py",
           "scripts/instant_load_probe_beta99.py",
           "scripts/instant_load_probe_beta98.py",
           "scripts/repin_gates_1520.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 128/0/0/3; beta98: the clobber-guard probes (ContainerCookieJarTest))"
    lab_new = "(the local baseline: 130/0/0/3; beta99: the copy-flag persistence probes (TabCopyFlagTest))"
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
        s = s.replace(old_code + " / 1.4.37-beta98-beta89",
                      new_code + " / 1.4.37-beta99-beta89")
        s = s.replace(old_code + "/1.4.37-beta98-beta89",
                      new_code + " / 1.4.37-beta99-beta89")
        for suffix in ["-beta97", "-beta96", "-beta95", "-beta94", "-beta93", "-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
    print("repin_gates_1520: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
