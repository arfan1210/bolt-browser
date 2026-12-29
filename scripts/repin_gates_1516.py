#!/usr/bin/env python3
"""repin_gates_1516.py — THE STANDING SWEEP for the v1.4.37-beta95 build:
(a) re-points every gate file's version pins from 241/1.4.37-beta94 to
242/1.4.37-beta95 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta95 (the beta94 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE FILE-LEVEL DB CLONE IS RETIRED (beta95 P2): test_v1460's four
    clone pins, test_v1514's section C and test_v1515's section B (the
    registry-aware clone, the one-time refresh) — whole sections of the
    older rungs — are re-pointed, dated, onto ABSENCE pins + the law that
    survives (the profile registers BEFORE the WebView constructs; the
    beta92 jar probe's resolver stays in BrowserActivity). Their
    ContainerCloneTest reads move onto CookieDbTest (the file is gone).
  - THE 240s BAND: 242 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 131/0/0/3 ->
    127/0/0/3 (beta95: CookieDbTest); the copies stay byte-identical
    (test_v1505 pins that).
NO About-index slide this round — beta95 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1515 — nor this round's OWN new
files: test_v1516, instant_load_probe_beta95, repin_gates_1516, and
the RETIRED beta94 probe which stays as history).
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
    # onto the beta95 probe (the path + EVERY message label shape).
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta94.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta95.py")'),
            ('instant_load_probe_beta94 — the "', 'instant_load_probe_beta95 — the "'),
            ('RED-on-pristine-beta93 instrument', 'RED-on-pristine-beta94 instrument'),
            ('the beta93 probe RETIRES', 'the beta94 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[34] — (the )?"',
               'instant_load_probe_beta95 — \\1"', s)

    # (2) THE FILE-LEVEL DB CLONE IS RETIRED (beta95 P2) — dated. Each
    # target runs ONLY on its own file (a content marker tells it; a file
    # that carries neither the old anchor nor the new text is not a target
    # and is left alone silently — the first form warned on EVERY file).
    D = "# v1.4.37-beta95 re-point (2026-12-29): "

    def span_replace(s, start, end, new, label):
        if start in s and end in s:
            a = s.index(start)
            b = s.index(end, a)
            return s[:a] + new + s[b:]
        if new.strip() in s:
            return s          # already re-pointed
        sys.exit("repin_gates_1516: %s: neither its old span nor its new text" % label)

    def need_replace(s, msg, new, label):
        """the need() statement whose LAST message literal contains [msg] ->
        [new]. The statement runs from its line start to the FIRST ")" +
        newline after the message starts (a single-line literal never
        contains a newline, so that is the need()'s own close)."""
        pos = s.find(msg)
        if pos < 0:
            if new.strip() in s:
                return s      # already re-pointed
            sys.exit("repin_gates_1516: %s: neither its old pin nor its new text" % label)
        a = s.rfind("\nneed(", 0, pos) + 1
        b = s.index(")\n", pos) + 2
        return s[:a] + new + s[b:]

    def cut(s, start_anchor, end_anchor, new):
        """from the start of the line carrying [start_anchor] through the
        end of [end_anchor] -> [new]."""
        pos = s.find(start_anchor)
        if pos < 0:
            if new.strip() in s:
                return s
            sys.exit("repin_gates_1516: %s: neither old nor new" % start_anchor[:60])
        a = s.rfind("\n", 0, pos) + 1
        b = s.index(end_anchor, pos) + len(end_anchor)
        return s[:a] + new + s[b:]

    # ---- test_v1460: the beta40-era clone pins
    if 'need("cloneDefaultCookieDb(Context c, String profileName)" in TJ,' in s \
            or "the file-level cookie-DB clone is RETIRED (beta95 P2)" in s:
        s = cut(s, 'need("cloneDefaultCookieDb(Context c, String profileName)" in TJ,',
                '"the db verdict line: container clone=db files=N")\n',
                D + "the file-level DB clone is RETIRED (the decrypt-copy, core/CookieDb, needs no directory)\n"
                'need("cloneDefaultCookieDb" not in TJ and "freshProfileDir" not in TJ,\n'
                '     "the file-level cookie-DB clone is RETIRED (beta95 P2)")\n'
                'db_call = TJ.split("public static WebView createContainerWeb")[1][:1400]\n'
                'need("ps.getOrCreateProfile(name)" in db_call\n'
                '     and db_call.index("ps.getOrCreateProfile(name)")\n'
                '         < db_call.index("new com.bolt.browser.ui.BoltWeb(wctx)"),\n'
                '     "the profile is registered BEFORE the container WebView constructs "\n'
                '     "(the clone that rode here is RETIRED — beta95)")\n'
                'need("container clone=db" not in TJ,\n'
                '     "RETIRED: the dest-dir clone\'s verdict line")\n')

    # ---- test_v1514: section C + the want/carried pins + the probe names + G2
    if 'print("C. P2 LEG 1 THE REGISTRY-AWARE DB CLONE")' in s \
            or 'print("C. P2 LEG 1 — RETIRED (beta95 re-point)")' in s:
        s = s.replace('CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")',
                      'CCT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")')
        s = span_replace(s, 'print("C. P2 LEG 1 THE REGISTRY-AWARE DB CLONE")',
                         'print("D. P2 THE LOSSY = COMPLETE FALLBACK (beta94 re-point)")',
                         D + "THE FILE-LEVEL CLONE IS RETIRED — the section's law (the registry-aware\n"
                         "# clone) is gone with it; the beta92 jar probe's resolver stays in\n"
                         "# BrowserActivity (containerJarOnDisk reads it).\n"
                         'print("C. P2 LEG 1 — RETIRED (beta95 re-point)")\n'
                         'need("cloneDefaultCookieDb" not in TJ and "freshProfileDir" not in TJ\n'
                         '     and "refreshRefusal" not in TJ,\n'
                         '     "C1-C9 RETIRED: the dest-dir clone + its refresh are gone (core/CookieDb "\n'
                         '     "carries the jar without a directory)")\n'
                         'need(\'Pattern.compile("Profile [0-9]{1,9}")\' in BA\n'
                         '     and "public static String containerProfileDirFromRegistry(" in BA,\n'
                         '     "C10 the beta92 jar probe\'s resolver stays in BrowserActivity (the seed gate reads it)")\n\n',
                         "test_v1514 section C")
        s = need_replace(s, '"D3 the lossy copy is SKIPPED when the DB clone carried (beta94 P2c)"',
                         D + "the carried flag retired with the clone\n"
                             'need("dbCloneCarried" not in BA and "dbCloneCarried" not in TJ,\n'
                             '     "D3 RETIRED: the carried-clone skip is gone (the decrypt-copy rides the clone itself)")\n',
                         "test_v1514 D3")
        s = need_replace(s, '"D5 a Copy-of-main open ARMS the DB clone (the copy branch, at the want)"',
                         D + "D5-D7 RETIRED with the clone: no want doors, no arm, no withdraw\n"
                             'need("allowDbClone" not in BA and "withdrawDbClone" not in BA,\n'
                             '     "D5 RETIRED: the DB-clone want doors are gone")\n', "test_v1514 D5")
        for msg in ('"D6 a Fresh open WITHDRAWS the DB clone (a Fresh never clones)"',
                    '"D7 the want\'s two doors ride Tab"'):
            s = need_replace(s, msg, "", "test_v1514 " + msg[:6])   # the pin retires into a comment-free pass
        s = need_replace(s, '"F1 the clone/refresh probes ride the tree (REAL SQLite jars)"',
                         'need("aRealEncryptedJar_readsDecryptsAndCopies" in CCT\n'
                         '     and "theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped" in CCT,   # ' + D + "ContainerCloneTest retired\n"
                         '     "F1 the decrypt-copy probes ride the tree (a REAL self-encrypted SQLite jar)")\n',
                         "test_v1514 F1")
        s = s.replace('need("bindResultRow" in HAND and "dbCloneCarried" in HAND,   # v1.4.37-beta94 re-point (2026-12-29): the retired recovery slice gave way to the carried-clone code',
                      'need("bindResultRow" in HAND and "copyInto" in HAND,   # ' + D + "the retired carried-clone slice gave way to the decrypt-copy code")
        s = need_replace(s, '"E1-E8 RETIRED: the recovery clear is gone; the one-time REFRESH "',
                         'need("refreshRefusal" not in TJ and "DB_REFRESH_MARKER" not in TJ,   # ' + D + "the one-time refresh retired with the clone\n"
                         '     "E1-E8 RETIRED: the recovery clear AND the beta94 refresh are gone")\n',
                         "test_v1514 E1")

    # ---- test_v1515: section B + C4/C5/C6/C8/E1/F2
    if 'print("B. P1 THE FAITHFUL DB-CLONE REFRESH (never a live DB; once per container)")' in s \
            or 'print("B. P1 — RETIRED (beta95 re-point)")' in s:
        s = s.replace('CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")',
                      'CCT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")')
        s = span_replace(s, 'print("B. P1 THE FAITHFUL DB-CLONE REFRESH (never a live DB; once per container)")',
                         'print("C. P2 THE LOSSY = COMPLETE FALLBACK")',
                         D + "THE FAITHFUL DB-CLONE REFRESH IS RETIRED — the file-level clone never\n"
                         "# fired on the device (its dest-dir resolution failed); the decrypt-copy\n"
                         "# (core/CookieDb) needs no directory.\n"
                         'print("B. P1 — RETIRED (beta95 re-point)")\n'
                         'need("refreshRefusal" not in TJ and "DB_REFRESH_MARKER" not in TJ\n'
                         '     and "cloneDefaultCookieDb" not in TJ and "DB_CLONED" not in TJ,\n'
                         '     "B1-B11 RETIRED: the one-time refresh + the file-level clone are gone")\n\n',
                         "test_v1515 section B")
        for msg, new in (
            ('"C4 the carried-clone flag rides Tab"',
             'need("dbCloneCarried" not in TJ and "dbCloneCarried" not in BA,\n'
             '     "C4 RETIRED: the carried-clone flag is gone (' + D + 'the decrypt-copy needs none)")\n'),
            ('"C5 the lossy call site: a carried clone SKIPS the lossy copy, resolves the "',
             'need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,\n'
             '     "C5 the lossy call site is the pinned beta91 line again (beta95: the decrypt-copy rides inside it)")\n'),
            ('"C8 a Fresh open withdraws the carried flag (a Fresh starts clean)"',
             'need("withdrawDbClone" not in TJ, "C8 RETIRED: a Fresh simply never arms the seed (no flag to withdraw)")\n'),
            ('"E1 the refresh probes ride the tree (REAL SQLite jars + a live sibling WebView)"',
             'need("aRealEncryptedJar_readsDecryptsAndCopies" in CCT\n'
             '     and "theMidFlowBan_stopsTheCopy" in CCT,   # ' + D + "ContainerCloneTest retired\n"
             '     "E1 the decrypt-copy probes ride the tree (a REAL self-encrypted SQLite jar)")\n'),
            ('"D3 the readback rides all three seed lanes"',
             'need("containerJarReadback(n, via[0]);" in BA\n'
             '     and \'via[0] = "decrypt";\' in BA,   # ' + D + "the readback names the seed\'s own lane\n"
             '     "D3 the readback rides the seed\'s lane (via=<decrypt|lossy>; the retry lane stays)")\n'),
            ('"F5 the beta94 record rides MAINTAINER.md"',
             'need("v1.4.37-beta95" in MAINT and "DECRYPT" in MAINT.split("v1.4.37-beta95")[1][:4000],\n'
             '     "F5 the beta95 record rides MAINTAINER.md")\n'),
            ('"F2 the HANDBACK carries the beta94 P1/P2/P3 code (sliced from source)"',
             'need("pbkdf2" in HAND and "copyInto" in HAND,   # ' + D + "the retired refresh slice gave way to the decrypt-copy code\n"
             '     "F2 the HANDBACK carries the decrypt-copy code (sliced from source)")\n'),
        ):
            s = need_replace(s, msg, new, "test_v1515 " + msg[:6])
        s = need_replace(s, '"C6 the beta91 seed line stays BYTE-EXACT (the fence)"', "",
                         "test_v1515 C6 (folded into C5)")
    return s

    def need_replace(s, msg, new, label):
        """the need() statement whose LAST message literal contains [msg]
        -> [new] (the statement runs from its line start to the close of
        that literal)."""
        pos = s.find(msg)
        if pos < 0:
            if new in s:
                return s      # already re-pointed
            sys.stderr.write("WARNING: %s: neither its old pin nor its new text\n" % label)
            return s
        a = s.rfind("\nneed(", 0, pos) + 1
        # the statement ends at the FIRST ")" followed by a newline after the
        # message starts — a single-line literal can never contain a newline,
        # so this is the need()'s own closing paren (never an escape inside
        # a later literal — the first cut matched one and broke a rung)
        b = s.index(")\n", pos) + 2
        return s[:a] + new + s[b:]

    D = "# v1.4.37-beta95 re-point (2026-12-29): "
    # ---- test_v1460: the beta40-era clone pins
    old1460 = ('need("cloneDefaultCookieDb(Context c, String profileName)" in TJ,')
    if old1460 in s:
        a = s.index(old1460)
        b = s.index('"the db verdict line: container clone=db files=N")\n', a)
        b += len('"the db verdict line: container clone=db files=N")\n')
        s = (s[:a] + D + "the file-level DB clone is RETIRED (the decrypt-copy, core/CookieDb, needs no directory)\n"
             + 'need("cloneDefaultCookieDb" not in TJ and "freshProfileDir" not in TJ,\n'
             + '     "the file-level cookie-DB clone is RETIRED (beta95 P2)")\n'
             + 'db_call = TJ.split("public static WebView createContainerWeb")[1][:1400]\n'
             + 'need("ps.getOrCreateProfile(name)" in db_call\n'
             + '     and db_call.index("ps.getOrCreateProfile(name)")\n'
             + '         < db_call.index("new com.bolt.browser.ui.BoltWeb(wctx)"),\n'
             + '     "the profile is registered BEFORE the container WebView constructs "\n'
             + '     "(the clone that rode here is RETIRED — beta95)")\n'
             + 'need("container clone=db" not in TJ,\n'
             + '     "RETIRED: the dest-dir clone\'s verdict line")\n' + s[b:])
    elif "the file-level cookie-DB clone is RETIRED (beta95 P2)" not in s:
        sys.stderr.write("WARNING: test_v1460 clone pins: neither old nor new\n")

    # ---- test_v1514: section C (the registry-aware clone) + D3/F1/G2
    s = s.replace('CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")',
                  'CCT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")')
    s = span_replace(s, 'print("C. P2 LEG 1 THE REGISTRY-AWARE DB CLONE")',
                     'print("D. P2 THE LOSSY = COMPLETE FALLBACK (beta94 re-point)")',
                     D + "THE FILE-LEVEL CLONE IS RETIRED — the section's law (the registry-aware\n"
                     "# clone) is gone with it; the beta92 jar probe's resolver stays in\n"
                     "# BrowserActivity (containerJarOnDisk reads it).\n"
                     'print("C. P2 LEG 1 — RETIRED (beta95 re-point)")\n'
                     'need("cloneDefaultCookieDb" not in TJ and "freshProfileDir" not in TJ\n'
                     '     and "refreshRefusal" not in TJ,\n'
                     '     "C1-C9 RETIRED: the dest-dir clone + its refresh are gone (core/CookieDb "\n'
                     '     "carries the jar without a directory)")\n'
                     'need(\'Pattern.compile("Profile [0-9]{1,9}")\' in BA\n'
                     '     and "public static String containerProfileDirFromRegistry(" in BA,\n'
                     '     "C10 the beta92 jar probe\'s resolver stays in BrowserActivity (the seed gate reads it)")\n\n',
                     "test_v1514 section C")
    s = need_replace(s, '"D3 the lossy copy is SKIPPED when the DB clone carried (beta94 P2c)"',
                     D + "the carried flag retired with the clone\n"
                         'need("dbCloneCarried" not in BA and "dbCloneCarried" not in TJ,\n'
                         '     "D3 RETIRED: the carried-clone skip is gone (the decrypt-copy rides the clone itself)")',
                     "test_v1514 D3")
    s = need_replace(s, '"F1 the clone/refresh probes ride the tree (REAL SQLite jars)")',
                     'need("aRealEncryptedJar_readsDecryptsAndCopies" in CCT\n'
                     '     and "theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped" in CCT,   # ' + D + "ContainerCloneTest retired\n"
                     '     "F1 the decrypt-copy probes ride the tree (a REAL self-encrypted SQLite jar)")',
                     "test_v1514 F1")
    s = s.replace('need("bindResultRow" in HAND and "dbCloneCarried" in HAND,   # v1.4.37-beta94 re-point (2026-12-29): the retired recovery slice gave way to the carried-clone code',
                  'need("bindResultRow" in HAND and "copyInto" in HAND,   # ' + D + "the retired carried-clone slice gave way to the decrypt-copy code")

    # ---- test_v1515: section B (the refresh) + C4/C5/C8/E1/F2
    s = s.replace('CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")',
                  'CCT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")')
    s = span_replace(s, 'print("B. P1 THE FAITHFUL DB-CLONE REFRESH (never a live DB; once per container)")',
                     'print("C. P2 THE LOSSY = COMPLETE FALLBACK")',
                     D + "THE FAITHFUL DB-CLONE REFRESH IS RETIRED — the file-level clone never\n"
                     "# fired on the device (its dest-dir resolution failed); the decrypt-copy\n"
                     "# (core/CookieDb) needs no directory.\n"
                     'print("B. P1 — RETIRED (beta95 re-point)")\n'
                     'need("refreshRefusal" not in TJ and "DB_REFRESH_MARKER" not in TJ\n'
                     '     and "cloneDefaultCookieDb" not in TJ and "DB_CLONED" not in TJ,\n'
                     '     "B1-B11 RETIRED: the one-time refresh + the file-level clone are gone")\n\n',
                     "test_v1515 section B")
    for msg, new, label in (
        ('"C4 the carried-clone flag rides Tab"',
         'need("dbCloneCarried" not in TJ and "dbCloneCarried" not in BA,\n'
         '     "C4 RETIRED: the carried-clone flag is gone (' + D + 'the decrypt-copy needs none)")', "test_v1515 C4"),
        ('"C5 the lossy call site: a carried clone SKIPS the lossy copy, resolves the "\n     "seed DONE; else the pinned lossy line runs"',
         'need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,\n'
         '     "C5 the lossy call site is the pinned beta91 line again (beta95: the decrypt-copy rides inside it)")', "test_v1515 C5"),
        ('"C8 a Fresh open withdraws the carried flag (a Fresh starts clean)"',
         'need("withdrawDbClone" not in TJ, "C8 RETIRED: a Fresh simply never arms the seed (no flag to withdraw)")', "test_v1515 C8"),
        ('"E1 the refresh probes ride the tree (REAL SQLite jars + a live sibling WebView)"',
         'need("aRealEncryptedJar_readsDecryptsAndCopies" in CCT\n'
         '     and "theMidFlowBan_stopsTheCopy" in CCT,   # ' + D + "ContainerCloneTest retired\n"
         '     "E1 the decrypt-copy probes ride the tree (a REAL self-encrypted SQLite jar)")', "test_v1515 E1"),
        ('"F2 the HANDBACK carries the beta94 P1/P2/P3 code (sliced from source)"',
         'need("pbkdf2" in HAND and "copyInto" in HAND,   # ' + D + "the retired refresh slice gave way to the decrypt-copy code\n"
         '     "F2 the HANDBACK carries the decrypt-copy code (sliced from source)")', "test_v1515 F2"),
    ):
        s = need_replace(s, msg, new, label)
    return s
    return s
    return s
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "242", "241"
        old_name, new_name = "1.4.37-beta95", "1.4.37-beta94"
    else:
        old_code, new_code = "241", "242"
        old_name, new_name = "1.4.37-beta94", "1.4.37-beta95"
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
               "1509", "1510", "1511", "1512", "1513", "1514", "1515")]
    own = ["scripts/test_v1516.py",
           "scripts/instant_load_probe_beta95.py",
           "scripts/instant_load_probe_beta94.py",
           "scripts/repin_gates_1516.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 131/0/0/3; beta94: the clone/fallback/readback probes)"
    lab_new = "(the local baseline: 127/0/0/3; beta95: the decrypt-copy probes (CookieDbTest))"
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
        s = s.replace(old_code + " / 1.4.37-beta94-beta89",
                      new_code + " / 1.4.37-beta95-beta89")
        s = s.replace(old_code + "/1.4.37-beta94-beta89",
                      new_code + " / 1.4.37-beta95-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta94", "-beta93", "-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
    print("repin_gates_1516: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
