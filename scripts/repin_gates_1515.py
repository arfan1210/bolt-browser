#!/usr/bin/env python3
"""repin_gates_1515.py — THE STANDING SWEEP for the v1.4.37-beta94 build:
(a) re-points every gate file's version pins from 240/1.4.37-beta93 to
241/1.4.37-beta94 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta94 (the beta93 probe RETIRES behind it; the
    file stays as the round's own history) — test_v1514's own probe run
    + the members re-pointed at beta93.
  - THE EXISTS-GATE RE-POINT (beta94 P1) in test_v1460: a STALE dest
    refreshes once (refreshRefusal); NEVER a live DB — the law's words
    moved onto the beta94 gate's own shape (dated).
  - THE RETIRED beta93 PINS in test_v1514 (dated, never green-vacuous):
    the Google skip (D1-D4, D8), the recovery clear (D9, E1-E8, G2) and
    the probe names they pinned are RETIRED — re-pointed onto the beta94 law
    (absence pins + the carried-clone call site); C4/C5 follow the
    refresh gate + the -shm delete list.
  - THE 240s BAND: 241 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 134/0/0/3 ->
    131/0/0/3 (beta94: the clone/fallback/readback probes); the copies
    stay byte-identical (test_v1505 pins that).
NO About-index slide this round — beta94 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1514 — nor this round's OWN new
files: test_v1515, instant_load_probe_beta94, repin_gates_1515, and
the RETIRED beta93 probe which stays as history).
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
    # onto the beta94 probe (the path + EVERY message label shape).
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta93.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta94.py")'),
            ('instant_load_probe_beta93 — the "', 'instant_load_probe_beta94 — the "'),
            ('RED-on-pristine-beta92 instrument', 'RED-on-pristine-beta93 instrument'),
            ('the beta92 probe RETIRES', 'the beta93 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[23] — (the )?"',
               'instant_load_probe_beta94 — \\1"', s)

    # (2) THE test_v1460 EXISTS-GATE RE-POINT (beta94 P1, dated)
    pairs_1460 = [
        ('need("if (dest.exists()) {" in TJ          # v1.4.37-beta93 re-point (2026-12-29): the registry-aware clone resolves the dest inside a loop over the WebView roots; the gate is a block that tags how=exists\n'
         '     and "// never overwrite a live DB" in TJ,\n'
         '     "the first-time gate (a live Chromium\'s DB is never overwritten)")',
         'need("if (dest.exists()) {" in TJ          # v1.4.37-beta94 re-point (2026-12-29): a STALE dest refreshes once (refreshRefusal); a sibling\'s live WebView refuses\n'
         '     and "refreshRefusal(c, n, dest)" in TJ and "// NEVER overwrite a live DB" in TJ,\n'
         '     "the first-time gate (a live Chromium\'s DB is never overwritten)")'),
    ]
    for old, new in pairs_1460:
        if old in s:
            s = s.replace(old, new)

    # (3) THE RETIRED beta93 PINS in test_v1514 (dated, never green-vacuous)
    if "print(\"D. P2 LEG 2 THE LOSSY COPY SKIPS GOOGLE\")" in s \
            and "print(\"F. THE ROBOLECTRIC PROBES + THE ROUND'S PROBE\")" in s:
        a = s.index('print("D. P2 LEG 2 THE LOSSY COPY SKIPS GOOGLE")')
        b = s.index('print("F. THE ROBOLECTRIC PROBES + THE ROUND\'S PROBE")')
        retired = (
            '# v1.4.37-beta94 re-point (2026-12-29): the beta93 Google skip + the\n'
            '# recovery clear are RETIRED (the faithful DB clone is the carryover;\n'
            '# test_v1515 pins the new law) — every retired pin is re-pointed onto\n'
            '# an ABSENCE pin, never left green-vacuous.\n'
            'print("D. P2 THE LOSSY = COMPLETE FALLBACK (beta94 re-point)")\n'
            'need("isGoogleAuthBase" not in BA and "isGoogleAuthHost" not in BA\n'
            '     and "GOOGLE_AUTH_HOST" not in TJ,\n'
            '     "D1 RETIRED: the Google-skip block + predicates are gone")\n'
            'need("attrs[2]" not in BA and "google-skipped" not in BA and "new int[2]" in BA,\n'
            '     "D2 RETIRED: the tally\'s [2] slot + the google-skipped lines")\n'
            'need("if (copyMain && com.bolt.browser.core.Tab.dbCloneCarried(n)) {" in BA\n'
            '     and \'"container seed skip=db-clone"\' in BA,\n'
            '     "D3 the lossy copy is SKIPPED when the DB clone carried (beta94 P2c)")\n'
            'need("Tab.allowDbClone(n);" in BA and "containerWantsCopy.add(n);" in BA\n'
            '     and BA.index("containerWantsCopy.add(n);") < BA.index("Tab.allowDbClone(n);")\n'
            '     and BA.index("Tab.allowDbClone(n);") - BA.index("containerWantsCopy.add(n);") < 400,\n'
            '     "D5 a Copy-of-main open ARMS the DB clone (the copy branch, at the want)")\n'
            'need("Tab.withdrawDbClone(n);" in BA and "containerWantsCopy.remove(n)" in BA,\n'
            '     "D6 a Fresh open WITHDRAWS the DB clone (a Fresh never clones)")\n'
            'need("public static void allowDbClone(int n)" in TJ\n'
            '     and "public static void withdrawDbClone(int n)" in TJ,\n'
            '     "D7 the want\'s two doors ride Tab")\n'
            'need("googleRecovery" not in TJ and "clearGoogleFamily" not in TJ\n'
            '     and "GOOGLE_RECOVERY" not in TJ,\n'
            '     "D9 RETIRED: the sweep (and its default-manager guard) is gone")\n'
            '\n'
            'print("E. P2 LEG 3 — RETIRED (beta94 re-point)")\n'
            'need("deleteGoogleRows" not in TJ and "googleRows" not in TJ\n'
            '     and "DB_REFRESH_MARKER = \\"ctrDbRefresh241\\"" in TJ\n'
            '     and "refreshRefusal(c, n, dest)" in TJ,\n'
            '     "E1-E8 RETIRED: the recovery clear is gone; the one-time REFRESH "\n'
            '     "replaces the mangled state wholesale (beta94 P1)")\n'
            '\n'
        )
        s = s[:a] + retired + s[b:]
    pairs_1514 = [
        # G2: the retired deleteGoogleRows slice no longer rides the handback
        ('need("bindResultRow" in HAND and "deleteGoogleRows" in HAND,\n'
         '     "G2 the HANDBACK carries the beta93 P1/P2 code (sliced from source)")',
         'need("bindResultRow" in HAND and "dbCloneCarried" in HAND,   # v1.4.37-beta94 re-point (2026-12-29): the retired recovery slice gave way to the carried-clone code\n'
         '     "G2 the HANDBACK carries the search-fix code + the beta94 carried-clone code (sliced from source)")'),
        # C4: the gate is now the refresh gate
        ('need("if (dest.exists()) {" in TJ and "// never overwrite a live DB" in TJ\n'
         '     and \'meta[1] = "exists";\' in TJ,\n'
         '     "C4 the first-time gate (a live Chromium\'s DB is never overwritten)")',
         'need("if (dest.exists()) {" in TJ          # v1.4.37-beta94 re-point (2026-12-29): a STALE dest refreshes once; a live one never\n'
         '     and "refreshRefusal(c, n, dest)" in TJ and "// NEVER overwrite a live DB" in TJ,\n'
         '     "C4 the gate (a live Chromium\'s DB is never overwritten)")'),
        # C5: -shm now appears in the REFRESH's delete list; the snapshot still never copies it
        ('need(\'for (String t : new String[]{"", "-journal", "-wal"})\' in TJ\n'
         '     and \'"-shm"\' not in TJ,\n'
         '     "C5 the snapshot copies Cookies + -journal + -wal (never -shm: SQLite "\n'
         '     "rebuilds the wal-index)")',
         'need(\'for (String t : new String[]{"", "-journal", "-wal"})\' in TJ\n'
         '     and \'new String[]{"", "-wal", "-journal", "-shm"}\' in TJ   # v1.4.37-beta94 re-point: -shm appears in the REFRESH\'s delete list\n'
         '     and \'rawQuery("SELECT * FROM cookies"\' in TJ,\n'
         '     "C5 the snapshot copies Cookies + -journal + -wal (never -shm); the refresh deletes the -shm sibling")'),
        # F1/F2: the probe names they pinned
        ('need("public class ContainerCloneTest" in CCT\n'
         '     and "leg1_freshProfileDir_clonesTheDefaultJar_there" in CCT\n'
         '     and "leg1_neverOverwritesALiveDb" in CCT\n'
         '     and "leg1_theWantIsOneShot_andAFreshOpenNeverClones" in CCT\n'
         '     and "leg3_theDbClear_deletesOnlyTheGoogleRows" in CCT\n'
         '     and "leg3_aLockedJar_isNeverMarked" in CCT\n'
         '     and "leg3_aFreshClone_isMarkedNeverWiped" in CCT\n'
         '     and "leg3_theDeletedRows_rideTheSweep_asExactLines" in CCT\n'
         '     and "theGoogleFamilyPredicate_alsoMatchesTheHost_ccTldsTheBaseRuleMisses" in CCT,\n'
         '     "F1 the clone/gate/recovery probes ride the tree (REAL SQLite jars)")',
         'need("public class ContainerCloneTest" in CCT\n'
         '     and "leg1_freshProfileDir_clonesTheDefaultJar_there" in CCT\n'
         '     and "leg1_theWantIsOneShot_andAFreshOpenNeverClones" in CCT\n'
         '     and "leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive" in CCT\n'
         '     and "leg1_aSiblingWithALiveWebView_neverOverwrites" in CCT\n'
         '     and "theRetiredBeta93MachineryIsGone" in CCT,   # v1.4.37-beta94 re-point (2026-12-29): the leg-3 probes retired with the recovery clear\n'
         '     "F1 the clone/refresh probes ride the tree (REAL SQLite jars)")'),
        ('need("lossyCopySkipsTheGoogleFamily_otherSitesStillCarryOver" in CJ,\n'
         '     "F2 the Google-skip probe rides ContainerCookieJarTest (the REAL loop)")',
         'need("lossyFallbackCarriesGoogle_andEveryOtherSite" in CJ\n'
         '     and "theReadbackDi_countsNames_onlyAndRidesOneLine" in CJ,   # v1.4.37-beta94 re-point (2026-12-29)\n'
         '     "F2 the complete-fallback + readback probes ride ContainerCookieJarTest")'),
    ]
    applied = 0
    missing = 0
    for old, new in pairs_1514:
        if old in s:
            s = s.replace(old, new)
            applied += 1
        elif new not in s:
            missing += 1
    if missing:
        sys.stderr.write("WARNING: %d of %d test_v1514 pins in NEITHER their old nor "
                         "their new form\n" % (missing, len(pairs_1514)))
    return s
    return s
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "241", "240"
        old_name, new_name = "1.4.37-beta94", "1.4.37-beta93"
    else:
        old_code, new_code = "240", "241"
        old_name, new_name = "1.4.37-beta93", "1.4.37-beta94"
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
               "1509", "1510", "1511", "1512", "1513", "1514")]
    own = ["scripts/test_v1515.py",
           "scripts/instant_load_probe_beta94.py",
           "scripts/instant_load_probe_beta93.py",
           "scripts/repin_gates_1515.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 134/0/0/3; beta93: +21 behaviour probes)"
    lab_new = "(the local baseline: 131/0/0/3; beta94: the clone/fallback/readback probes)"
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
        s = s.replace(old_code + " / 1.4.37-beta93-beta89",
                      new_code + " / 1.4.37-beta94-beta89")
        s = s.replace(old_code + "/1.4.37-beta93-beta89",
                      new_code + " / 1.4.37-beta94-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta93", "-beta92", "-beta91", "-beta90", "-beta89", "-beta88", "-beta87", "-beta86",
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
    print("repin_gates_1515: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
