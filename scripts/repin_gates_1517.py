#!/usr/bin/env python3
"""repin_gates_1517.py — THE STANDING SWEEP for the v1.4.37-beta96 build:
(a) re-points every gate file's version pins from 242/1.4.37-beta95 to
243/1.4.37-beta96 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta96 (the beta95 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE AES DECRYPT PATH IS RETIRED (beta96 P1): test_v1516's section B
    (the upstream decrypt laws read in CookieDb's source), its decrypt
    proving-line / verdict / readback-lane pins, its SimDecrypt block and
    its CookieDbTest names — dated re-points onto the MERGE law + ABSENCE
    pins; test_v1514 F1 and test_v1515 E1/F2 follow onto the merge probes
    and the merge handback. Never green-vacuous.
  - THE 240s BAND: 243 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 127/0/0/3 ->
    125/0/0/3 (beta96: CookieDbTest re-cut 10 -> 8); the copies stay
    byte-identical (test_v1505 pins that).
NO About-index slide this round — beta96 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1516 — nor this round's OWN new
files: test_v1517, instant_load_probe_beta96, repin_gates_1517, and
the RETIRED beta95 probe which stays as history).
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
    # onto the beta96 probe (the path + EVERY message label shape).
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta95.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta96.py")'),
            ('instant_load_probe_beta95 — the "', 'instant_load_probe_beta96 — the "'),
            ('RED-on-pristine-beta94 instrument', 'RED-on-pristine-beta95 instrument'),
            ('the beta94 probe RETIRES', 'the beta95 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[45] — (the )?"',
               'instant_load_probe_beta96 — \\1"', s)

    # (2) THE AES DECRYPT PATH IS RETIRED (beta96 P1) — dated; each target
    # runs only on its own file (a content marker tells it).
    D = "# v1.4.37-beta96 re-point (2026-12-29): "

    def norm(x):
        """a dated re-point reads the same whether its comment carries one
        "#" or a second one left by an earlier sweep (idempotence)."""
        return x.replace("# # ", "# ")

    def span_replace(s, start, end, new, label):
        if start in s and end in s:
            a = s.index(start)
            b = s.index(end, a)
            return s[:a] + new + s[b:]
        if norm(new.strip()) in norm(s):
            return s          # already re-pointed
        sys.exit("repin_gates_1517: %s: neither its old span nor its new text" % label)

    def need_replace(s, msg, new, label):
        """the need() statement whose LAST message literal contains [msg] ->
        [new]. The statement runs from its line start to the FIRST ")" +
        newline after the message starts (a single-line literal never
        contains a newline, so that is the need()'s own close)."""
        pos = s.find(msg)
        if pos < 0:
            if norm(new.strip()) in norm(s):
                return s      # already re-pointed
            sys.exit("repin_gates_1517: %s: neither its old pin nor its new text" % label)
        a = s.rfind("\nneed(", 0, pos) + 1
        b = s.index(")\n", pos) + 2
        return s[:a] + new + s[b:]

    def cut(s, start_anchor, end_anchor, new):
        """from the start of the line carrying [start_anchor] through the
        end of [end_anchor] -> [new]."""
        pos = s.find(start_anchor)
        if pos < 0:
            if norm(new.strip()) in norm(s):
                return s
            sys.exit("repin_gates_1517: %s: neither old nor new" % start_anchor[:60])
        a = s.rfind("\n", 0, pos) + 1
        b = s.index(end_anchor, pos) + len(end_anchor)
        return s[:a] + new + s[b:]

    # ---- test_v1516: section B (the decrypt laws) + the decrypt pins + the Sim block + the probe names
    if 'print("B. P1 THE FAITHFUL DECRYPT-COPY (core/CookieDb.java — the upstream laws)")' in s \
            or 'print("B. P1 — THE DECRYPT LAWS RETIRED (beta96 re-point)")' in s:
        s = span_replace(s, 'print("B. P1 THE FAITHFUL DECRYPT-COPY (core/CookieDb.java — the upstream laws)")',
                         'print("C. P1 WIRED + P3 THE READBACK (BrowserActivity.java)")',
                         D + "THE DECRYPT PATH IS RETIRED — it failed for every row on the owner's\n"
                         "# device (rows=2315 set=0); CookieDb MERGES the DB's attribute columns\n"
                         "# with the values of main's own getCookie (test_v1517 pins that law).\n"
                         'print("B. P1 — THE DECRYPT LAWS RETIRED (beta96 re-point)")\n'
                         'need("decryptValue" not in CD and "V10_KEY" not in CD\n'
                         '     and "AES/CBC/NoPadding" not in CD and "javax.crypto" not in CD,\n'
                         '     "B2-B6 RETIRED: the AES decrypt path + its constants are gone")\n'
                         'need("SELECT value FROM meta WHERE key = \'version\'" in CD,\n'
                         '     "the meta version now reads Chromium\'s key column (beta95 read \'name\' -> dbver=0)")\n'
                         'need("static java.util.HashMap<String, String> readValues(" in CD,\n'
                         '     "the VALUES come from main\'s own getCookie (the merge-copy)")\n\n',
                         "test_v1516 section B")
        for msg, new in (
            ('"C2 the proving line: container decrypt rows=N set=M fail=K … dbver=V"',
             'need(\'"container merge"\' in BA and \'" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss\' in BA,\n'
             '     "C2 the proving line: container merge rows=N set=M miss=K … dbver=V (beta96)")\n'),
            ('"C3 carried -> decrypt; not carried -> the lossy fallback"',
             'need(\'verdict = "merge";\' in BA and \'via[0] = "merge";\' in BA\n'
             '     and \'verdict = "fallback-lossy";\' in BA,\n'
             '     "C3 carried -> merge; not carried -> the lossy fallback (beta96)")\n'),
            ('"C6 the readback rides the seed\'s own lane (via=<decrypt|lossy>)"',
             'need("containerJarReadback(n, via[0]);" in BA and \'via[0] = "merge";\' in BA,\n'
             '     "C6 the readback rides the seed\'s own lane (via=<merge|lossy>; beta96)")\n'),
            ('"E1 the Robolectric probes ride the tree (a REAL SQLite jar the test encrypts itself)"',
             'need("aRealJar_mergesMainValuesWithDbAttributes" in CDT\n'
             '     and "theMetaVersion_readsChromiumsOwnKeyColumn" in CDT,   # ' + D + "the decrypt probes retired with the path\n"
             '     "E1 the merge-copy probes ride the tree (a REAL SQLite jar; a stubbed getCookie)")\n'),
            ('"F2 the HANDBACK carries the beta95 P1 code + the standing search fix (sliced)"',
             'need("readValues" in HAND and "copyInto" in HAND and "bindResultRow" in HAND,   # ' + D + "the decrypt slice gave way to the merge-copy code\n"
             '     "F2 the HANDBACK carries the merge-copy code + the standing search fix (sliced)")\n'),
        ):
            s = need_replace(s, msg, new, "test_v1516 " + msg[:6])
        # the SimDecrypt block -> an absence pin on the source (the block is not a single need)
        blk_start = 'SIM = os.path.join(ROOT, "scripts/SimDecrypt.java")'
        blk_end = '    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")\n'
        if blk_start in s:
            a = s.index(blk_start)
            b = s.index(blk_end, a) + len(blk_end)
            s = s[:a] + (D + "the transcribed DECRYPT probe is RETIRED with the decrypt path\n"
                         "# (SimDecrypt.java stays as history; test_v1517 compiles + runs SimMerge)\n"
                         "need(\"AES/CBC/NoPadding\" not in CD,\n"
                         "     \"E4 RETIRED: the decrypt Sim no longer runs here (test_v1517's E3 runs SimMerge); "
                         "the AES path is gone from CookieDb\")\n") + s[b:]
        elif "E4 RETIRED: the decrypt Sim no longer runs here" not in s:
            sys.exit("repin_gates_1517: test_v1516 Sim block: neither old nor new")

    # ---- test_v1514 F1 + test_v1515 E1/F2: the probe names + the handback names
    if "aRealEncryptedJar_readsDecryptsAndCopies" in s:
        s = s.replace('need("aRealEncryptedJar_readsDecryptsAndCopies" in CCT\n'
                      '     and "theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped" in CCT,',
                      'need("aRealJar_mergesMainValuesWithDbAttributes" in CCT\n'
                      '     and "theMetaVersion_readsChromiumsOwnKeyColumn" in CCT,   # ' + D + "the decrypt probes retired")
    if "aRealEncryptedJar_readsDecryptsAndCopies" in s:
        s = s.replace('need("aRealEncryptedJar_readsDecryptsAndCopies" in CCT\n'
                      '     and "theMidFlowBan_stopsTheCopy" in CCT,',
                      'need("aRealJar_mergesMainValuesWithDbAttributes" in CCT\n'
                      '     and "theMidFlowBan_stopsTheCopy" in CCT,   # ' + D + "the decrypt probes retired")
    s = s.replace('need("pbkdf2" in HAND and "copyInto" in HAND,   # # v1.4.37-beta95 re-point (2026-12-29): the retired refresh slice gave way to the decrypt-copy code',
                  'need("readValues" in HAND and "copyInto" in HAND,   # ' + D + "the decrypt slice gave way to the merge-copy code")
    if '"D3 the readback rides the seed\'s lane (via=<decrypt|lossy>' in s \
            or 'via=<merge|lossy>; the retry lane stays' in s:
        s = need_replace(s, '"D3 the readback rides the seed\'s lane (via=<decrypt|lossy>; the retry lane stays)"',
                         'need("containerJarReadback(n, via[0]);" in BA\n'
                         '     and \'via[0] = "merge";\' in BA,   # ' + D + "the readback lane follows the seed\n"
                         '     "D3 the readback rides the seed\'s lane (via=<merge|lossy>; the retry lane stays)")\n',
                         "test_v1515 D3")
    s = s.replace('need("pbkdf2" in HAND and "copyInto" in HAND,   # v1.4.37-beta95 re-point (2026-12-29): the retired refresh slice gave way to the decrypt-copy code',
                  'need("readValues" in HAND and "copyInto" in HAND,   # ' + D + "the decrypt slice gave way to the merge-copy code")
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "243", "242"
        old_name, new_name = "1.4.37-beta96", "1.4.37-beta95"
    else:
        old_code, new_code = "242", "243"
        old_name, new_name = "1.4.37-beta95", "1.4.37-beta96"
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
               "1509", "1510", "1511", "1512", "1513", "1514", "1515", "1516")]
    own = ["scripts/test_v1517.py",
           "scripts/instant_load_probe_beta96.py",
           "scripts/instant_load_probe_beta95.py",
           "scripts/repin_gates_1517.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 127/0/0/3; beta95: the decrypt-copy probes (CookieDbTest))"
    lab_new = "(the local baseline: 125/0/0/3; beta96: the merge-copy probes (CookieDbTest))"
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
        s = s.replace(old_code + " / 1.4.37-beta95-beta89",
                      new_code + " / 1.4.37-beta96-beta89")
        s = s.replace(old_code + "/1.4.37-beta95-beta89",
                      new_code + " / 1.4.37-beta96-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta95", "-beta94", "-beta93", "-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
    print("repin_gates_1517: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
