#!/usr/bin/env python3
"""repin_gates_1521.py — THE STANDING SWEEP for the v1.4.37-beta100 build:
(a) re-points every gate file's version pins from 246/1.4.37-beta99 to
247/1.4.37-beta100 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta100 (the beta99 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE OWNER'S LAW (beta100 P1): beta99's shared default jar is
    REVERTED — every container (copy AND fresh) rides its own profile.
    The eight rungs' beta99 re-point shapes (test_v1512 G4, test_v1513
    D2, test_v1514 G7, test_v1515 C5, test_v1516 C5, test_v1517 C5,
    test_v1518 C5, test_v1519 C5) move onto the NEW law: the copy open
    ARMS the file-clone seed (Tab.armSeedClone + seedSet PENDING).
  - THE LOSSY CONSTRUCTION-TIME RETRY IS RETIRED (beta100 P2): the seed
    is the construction-time FILE CLONE inside createContainerWeb — the
    retry CALL's pins (test_v1512 G5, test_v1513 D3, test_v1515 E3,
    test_v1516 E4, test_v1517 F3, test_v1518 F3, test_v1519 B6 + the
    B5 guard line) move onto ABSENCE pins.
  - THE COOKIE-MANAGER CALL SITE (test_v1506 A6): the beta99 ternary is
    reverted — buildWeb's line is cookieManagerFor(profileId) again.
  - THE PREDECESSOR RUNG (test_v1520 — the beta99 gate): its shared-jar
    pins (the containerIsCopy field/branch/ternary/"cic" persistence,
    the flag-setting opens, the jar=shared diag, the sharing toast, the
    TabCopyFlagTest/SimCopyShare probes) flip onto the beta100 law; the
    fence pins (the dead machinery byte-exact) stay.
  - THE 240s BAND: 247 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 130/0/0/3 ->
    137/0/0/3 (beta100: ContainerSeedTest +9 — the file-clone seed
    probes; TabCopyFlagTest -2, the beta99 flag is gone); the copies
    stay byte-identical (test_v1505 pins that).
NO About-index slide this round — beta100 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1520 — nor this round's OWN new
files: test_v1521, instant_load_probe_beta100, repin_gates_1521, and
the RETIRED beta99 probe which stays as history).
--restore puts the version pins back (the probe + dated re-points do
not restore — the retired-probe convention is the round's own
history)."""
import glob
import re
import sys

D = "# v1.4.37-beta100 re-point (2026-12-29): "

# the retired copy-clone seed line — every gate that pins it
SEED_LINE = 'if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);'


def dated_repoints(s):
    """THE DATED RE-POINTS. Each edit asserts itself against the pristine
    prior-round pin forms only — AFTER the blind version flips ran (the
    markers below name the post-flip shapes)."""

    # (1) THE F-RUN PROBE RE-POINTS
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta99.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta100.py")'),
            ('instant_load_probe_beta99 — the "', 'instant_load_probe_beta100 — the "'),
            ('RED-on-pristine-beta98 instrument', 'RED-on-pristine-beta99 instrument'),
            ('the beta98 probe RETIRES', 'the beta99 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[89] — (the )?"',
               'instant_load_probe_beta100 — \\1"', s)

    # (2) THE OWNER'S LAW — the eight rungs' beta99 re-point shapes move
    # onto the NEW law: the copy open ARMS the file-clone seed
    s = s.replace(
        '     and "t.containerIsCopy = true;" in BA and "seedSet(n, SEED_DONE);" in BA,',
        '     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # ' + D
        + "the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)")
    s = s.replace(
        ' — the copy open retires the clone (the shared jar)")',
        ' — the copy open arms the seed (the isolated, seeded jar)")')

    # (5) THE PREDECESSOR RUNG (test_v1520 — the beta99 gate) flips onto
    # the beta100 law
    s = s.replace(
        'TF = rd("app/src/test/java/com/bolt/browser/core/TabCopyFlagTest.java")',
        'TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")')
    s = s.replace(
        'need("public boolean containerIsCopy = false;" in TAB\n'
        '     and "shares main\'s LIVE cookie jar" in TAB,\n'
        '     "B1 the containerIsCopy field rides the tree (the beta91-98 history in its doc)")',
        'need("containerIsCopy" not in TAB,   # ' + D
        + "the beta99 shared-jar flag is REVERTED (every container rides its own profile)\n"
        '     "B1 the containerIsCopy field is GONE (the owner\'s law restored)")')
    s = s.replace(
        'need("if (profileId > 0 && !containerIsCopy && !incognito\\n"\n'
        '     "                && containerProfilesSupported(c)) {\\n"\n'
        '     "            w = createContainerWeb(c, profileId, schemeDark);\\n"\n'
        '     "        }" in TAB,\n'
        '     "B2 buildWeb: a copy container SKIPS the container branch (no setProfile — the "\n'
        '     "default-profile construction below IS main\'s live jar); a Fresh container keeps it")',
        'need("if (profileId > 0 && !incognito && containerProfilesSupported(c)) {\\n"\n'
        '     "            w = createContainerWeb(c, profileId, schemeDark);\\n"\n'
        '     "        }" in TAB,   # ' + D
        + "the beta99 shared-jar branch is REVERTED (every container setProfile's)\n"
        '     "B2 buildWeb: EVERY container takes the container branch (copy AND fresh)")')
    s = s.replace(
        'need("CookieManager cm = containerIsCopy ? CookieManager.getInstance()\\n"\n'
        '     "                : cookieManagerFor(profileId);" in TAB,\n'
        '     "B3 the cookie-manager line: a copy container reads the DEFAULT manager; "\n'
        '     "a Fresh container keeps its profile manager (the static stays byte-exact)")',
        'need("CookieManager cm = cookieManagerFor(profileId);" in TAB,   # ' + D
        + "the beta99 ternary is REVERTED\n"
        '     "B3 the cookie-manager line: every container reads its PROFILE manager "\n'
        '     "(the static stays byte-exact)")')
    s = s.replace(
        'need(\'if (profileId > 0 && containerIsCopy) o.put("cic", true);\' in TAB,\n'
        '     "B4 toJson persists the flag (\\"cic\\") beside the id")',
        'need(\'o.put("cic", true);\' not in TAB,   # ' + D
        + "the beta99 persistence is REVERTED with the flag\n"
        '     "B4 toJson persists NO copy flag (a container is a profile id, nothing else)")')
    s = s.replace(
        'need(\'t.containerIsCopy = o.optBoolean("cic", false);\' in TM\n'
        '     and \'case "cic": t.containerIsCopy = jr.nextBoolean(); break;\' in TM,\n'
        '     "B5 BOTH restore paths read the flag (the JSONObject leg + the streaming leg)")',
        'need(\'"cic"\' not in TM,   # ' + D
        + "the beta99 restore reads are REVERTED (both legs)\n"
        '     "B5 BOTH restore paths read NO copy flag (the JSONObject leg + the streaming leg)")')
    s = s.replace(
        'need("t.containerIsCopy = true;" in BA\n'
        '     and "synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }" in BA\n'
        '     and "seedSet(n, SEED_DONE);" in BA,\n'
        '     "C1 the copy open: the flag set, the wants/carried/nav flags retired, the seed "\n'
        '     "DONE (never seeded, cloned or retried)")',
        'need("Tab.armSeedClone(n);" in BA\n'
        '     and "seedSet(n, SEED_PENDING);" in BA and "armSeedLatch(n);" in BA\n'
        '     and "synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }" in BA,   # ' + D
        + "the copy open ARMS the file-clone seed\n"
        '     "C1 the copy open: the seed ARMED (PENDING + the latch) — the first construction "\n'
        '     "clones main\'s jar into the isolated profile")')
    s = s.replace(
        'and \'" mode=" + (copyMain ? "copy jar=shared" : "fresh jar=isolated")\' in BA',
        'and \'" mode=" + (copyMain ? "copy jar=seeded" : "fresh jar=isolated")\' in BA   # ' + D
        + "every container is isolated; a copy is SEEDED")
    s = s.replace(
        'need("sharing main\'s logins (always current)" in BA\n'
        '     and "copying logins, isolated from main" not in BA,\n'
        '     "C3 the honest copy toast: SHARING, never the retired isolated-copy lie")',
        'need("isolated, seeded from main\'s logins" in BA\n'
        '     and "sharing main\'s logins (always current)" not in BA,   # ' + D
        + "the beta99 sharing toast is reverted\n"
        '     "C3 the honest copy toast: isolated + seeded once at creation")')
    s = s.replace(
        'need("t.containerIsCopy = false;" in BA\n'
        '     and "container seed once=1 fresh=1" in BA\n'
        '     and "Tab.clearContainerProfile(this, n, () -> {" in BA,\n'
        '     "C4 the fresh branch sets the flag false + keeps its clear (byte-exact)")',
        'need("Tab.withdrawSeedClone(n);" in BA\n'
        '     and "container seed once=1 fresh=1" in BA\n'
        '     and "Tab.clearContainerProfile(this, n, () -> {" in BA,   # ' + D
        + "the fresh branch withdraws the seed arm + keeps its clear\n"
        '     "C4 the fresh branch: the arm withdrawn + the clear byte-exact")')
    s = s.replace(
        'need("retryContainerManagerClone(t.profileId);" in BA\n'
        '     and "protected boolean containerJarOnDisk(int n)" in BA,\n'
        '     "C7 the standing machinery stays on the tree (pinned history; dead for copy "\n'
        '     "mode — no wants producer can ever arm the retry)")',
        'need("retryContainerManagerClone(t.profileId);" not in BA   # ' + D
        + "the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)\n"
        '     and "protected boolean containerJarOnDisk(int n)" in BA,\n'
        '     "C7 the standing machinery stays on the tree (pinned history; DEAD — no "\n'
        '     "caller, the seed resolution block owns the first construction)")')
    s = s.replace(
        'need("aCopyContainerFlag_roundTripsThroughJson" in TF\n'
        '     and "aFreshContainer_savesNoFlag_andRestoresIsolated" in TF,\n'
        '     "E1 the Robolectric persistence probes ride the tree (toJson + the REAL "\n'
        '     "TabManager restore: the flag survives; a Fresh container saves no flag)")',
        'need("aNewProfileDir_resolvesByDirDiff_andClonesMainJar" in TF\n'
        '     and "aPopulatedDest_isNeverOverwritten" in TF\n'
        '     and "theRegistryLeg_clonesWhenDestAbsent" in TF\n'
        '     and "theWantIsOneShot" in TF,   # ' + D
        + "the beta99 flag probes retired with the flag; the seed probes ride\n"
        '     "E1 the Robolectric seed probes ride the tree (the dir-diff, the gate, "\n'
        '     "the registry leg, the one-shot want)")')
    s = s.replace(
        'SIM = os.path.join(ROOT, "scripts/SimCopyShare.java")\n'
        'need(os.path.isfile(SIM), "scripts/SimCopyShare.java exists (the transcribed model probe)")',
        'SIM = os.path.join(ROOT, "scripts/SimSeedClone.java")\n'
        'need(os.path.isfile(SIM), "scripts/SimSeedClone.java exists (the transcribed model probe)")')
    s = s.replace(
        'r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimCopyShare"],',
        'r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimSeedClone"],')
    s = s.replace(
        '"E2 the model probe RUNS green: the snapshot goes STALE while the share "\n'
        '             "stays LIVE; the copy container never setProfile (default jar); a Fresh "\n'
        '             "container still setProfile; the flag round-trips through tabs.json; a "\n'
        '             "pre-beta99 save keeps its era\'s behavior; the copy open retires the "\n'
        '             "clone/seed/retry bookkeeping")',
        '"E2 the model probe RUNS green: every container setProfile; the seed is a "\n'
        '             "byte-exact file clone resolved by the dir-diff; a populated jar is "\n'
        '             "never overwritten; failure leaves the container empty + isolated; "\n'
        '             "the want is one-shot; THE ISOLATION PROOF (a different account "\n'
        '             "inside the container never touches main)")')
    s = s.replace(
        'need("containerIsCopy" in HAND and "cookieManagerFor" in HAND\n'
        '     and "openContainerTab" in HAND and "bindResultRow" in HAND,\n'
        '     "F2 the HANDBACK carries the beta99 P1 code (the field, the branch, the open) + the standing search fix (sliced)")',
        'need("seedContainerFromMain" in HAND and "cookieManagerFor" in HAND\n'
        '     and "openContainerTab" in HAND and "bindResultRow" in HAND,   # ' + D
        + "the handback slice rides the beta100 law\n"
        '     "F2 the HANDBACK carries the beta100 P1/P2 code (the revert, the seed, the open) + the standing search fix (sliced)")')
    # the header's own round description (the gate stays a HISTORICAL pin
    # of its round; the dated note names the revert)
    if '(# v1.4.37-beta100 re-point' not in s:
        s = s.replace(
        '"""test_v1520.py — the v1.4.37-beta99 gate (ROUND 4 HOTFIX 8: THE SHARED\nJAR — a Copy-of-main container shares main\'s LIVE cookie jar). The 192nd\nrung.',
        '"""test_v1520.py — the v1.4.37-beta99 gate (ROUND 4 HOTFIX 8: THE SHARED\nJAR — a Copy-of-main container shares main\'s LIVE cookie jar). The 192nd\nrung.\n(# v1.4.37-beta100 re-point (2026-12-29): the shared jar was REVERTED the\n next round — the owner\'s law: a container is an ISOLATED jar, a Copy is\n SEEDED ONCE by the file clone; this gate\'s pins now assert the beta100\n law with the history above kept as the round\'s record.)')

    # (3b) THE GUARD-LINE PINS RETIRE (test_v1512 G5, test_v1513 D4,
    # test_v1515 E4, test_v1517 D3, test_v1518 D3): the construction-time
    # retry guard block was REPLACED by the seed-resolution block — the
    # guard-line pins move onto ABSENCE + the new law
    s = s.replace(
        '"wantsCopy && seedState(t.profileId) == SEED_FAILED\\n" in BA',
        '"wantsCopy && seedState(t.profileId) == SEED_FAILED\\n" not in BA   # ' + D
        + "the retry guard is RETIRED (the block became the seed resolution)")
    for _pfx in ("# # # ", "# # "):
        s = s.replace(
            'and "&& !containerCarried(t.profileId)) {" in BA   ' + _pfx + 'v1.4.37-beta98 re-point (2026-12-29): the CLOBBER GUARD — the retry may never fire over a carried jar',
            'and "&& !containerCarried(t.profileId)) {" not in BA   # ' + D
            + "the retry guard is RETIRED (the block became the seed resolution)")
    s = s.replace(
        '"G5 the CONDITIONAL construction retry (never after a successful seed) — never over a carried jar")',
        '"G5 the construction retry — RETIRED at beta100: the seed resolution block owns the first construction")')
    s = s.replace(
        '"D4 the CONDITIONAL construction retry (never after a successful seed) — never over a carried jar")',
        '"D4 the construction retry — RETIRED at beta100: the seed resolution block owns the first construction")')
    # (3c) THE REVIVED SNAPSHOT (test_v1516): beta95 retired the whole
    # file-clone machine; beta100's P2 REVIVES copyCookieSnapshot (the
    # brief's own order) — the retirement list drops it + a revival pin
    # rides beside; the order window widens (the seed block now sits
    # between the registration and the WebView construction)
    s = s.replace(
        'for sym in ("cloneDefaultCookieDb", "freshProfileDir", "refreshRefusal", "copyCookieSnapshot",',
        'for sym in ("cloneDefaultCookieDb", "freshProfileDir", "refreshRefusal",')
    if 'D1b REVIVED at beta100' not in s:
        s = s.replace(
            'need(sym not in TJ and sym not in BA, "D1 RETIRED: " + sym)',
            'need(sym not in TJ and sym not in BA, "D1 RETIRED: " + sym)\n'
        'need("private static String copyCookieSnapshot(java.io.File src, java.io.File destDir)" in TJ   # v1.4.37-beta100 re-point (2026-12-30): REVIVED — the seed\'s snapshot (the brief\'s own P2.3)\n'
        '     and \'for (String t : new String[]{"", "-wal", "-shm"}) {\' in TJ,\n'
        '     "D1b REVIVED at beta100: copyCookieSnapshot — the file-clone seed\'s read-only-cursor snapshot (the beta95 retirement is reverted by the owner\'s law round)")')
    s = s.replace(
        'web = TJ.split("public static WebView createContainerWeb")[1][:1400]',
        'web = TJ.split("public static WebView createContainerWeb")[1][:2600]   # v1.4.37-beta100 re-point (2026-12-30): the seed block rides between the registration and the WebView construction')
    s = s.replace(
        'need("ps.getOrCreateProfile(name)" in web\n'
        '     and web.index("ps.getOrCreateProfile(name)")\n'
        '     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),\n'
        '     "D2 the profile is still registered BEFORE the container WebView constructs")',
        'need("ps.getOrCreateProfile(name)" in web\n'
        '     and web.index("ps.getOrCreateProfile(name)")\n'
        '     < web.index("seedContainerFromMain(c, n, seedBefore)")\n'
        '     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),   # v1.4.37-beta100 re-point (2026-12-30): register -> the seed -> THEN the WebView (the brief\'s order)\n'
        '     "D2 register -> the file-clone seed -> THEN the container WebView constructs")')

    # (3) THE LOSSY CONSTRUCTION-TIME RETRY IS RETIRED — every pin of the
    # retry CALL moves onto an ABSENCE pin (the seed is the
    # construction-time file clone now)
    s = s.replace(
        '"retryContainerManagerClone(t.profileId);" in BA',
        '"retryContainerManagerClone(t.profileId);" not in BA,   # ' + D
        + "the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)")
    # test_v1519 B5's guard line + B6's own label
    s = s.replace(
        'need("if (wantsCopy && seedState(t.profileId) == SEED_FAILED\\n"\n'
        '     "                        && !containerCarried(t.profileId)) {" in BA\n'
        '     and "THE CLOBBER GUARD" in BA,\n'
        '     "B5 the construction-time retry guard skips a carried container (the retry may "\n'
        '     "only fire for a container whose merge did NOT carry and whose seed is not DONE)")',
        'need("if (wantsCopy && seedState(t.profileId) == SEED_FAILED" not in BA   # ' + D
        + "the construction-time retry guard is RETIRED (the block became the seed resolution)\n"
        '     and "THE CLOBBER GUARD" not in BA,\n'
        '     "B5 RETIRED at beta100: the construction-time retry guard — the seed resolution '
        'block owns the first construction now")')
    s = s.replace(
        '"B6 the retry CALL stays — its legitimate class (the open-time probe failed) keeps its only leg")',
        '"B6 RETIRED at beta100: the retry CALL — the file-clone seed owns the first '
        'construction now (the method stays on the tree as dead pinned history)")')

    # (4) THE COOKIE-MANAGER CALL SITE (test_v1506 A6): the beta99 ternary
    # is REVERTED — buildWeb's line is cookieManagerFor(profileId) again
    s = s.replace(
        'need("CookieManager cm = containerIsCopy ? CookieManager.getInstance()" in TAB   # # v1.4.37-beta99 re-point (2026-12-29): the copy tab reads the DEFAULT jar\n'
        '     and ": cookieManagerFor(profileId);" in TAB,\n'
        '     "A6 the container cookie (a copy tab -> the default jar; a Fresh tab -> cookieManagerFor)")',
        'need("CookieManager cm = cookieManagerFor(profileId);" in TAB,   # ' + D
        + "the beta99 ternary is reverted (every container reads its OWN profile manager)\n"
        '     "A6 the container cookie (buildWeb -> cookieManagerFor(profileId))")')

    # (3e) test_v1460's semicolon-less retry shape (the beta40 ordering-law
    # pin): the CALL retires with the seed resolution
    s = s.replace(
        'need("retryContainerManagerClone(final int n)" in BA\n'
        '     and "retryContainerManagerClone(t.profileId)" in BA,\n'
        '     "the construction-time manager retry (leg 1, the ordering law: "',
        'need("retryContainerManagerClone(final int n)" in BA\n'
        '     and "retryContainerManagerClone(t.profileId)" not in BA,   # v1.4.37-beta100 re-point (2026-12-30): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)\n'
        '     "RETIRED at beta100: the construction-time manager retry CALL (the method stays as dead pinned history; the seed resolution block owns the first construction — "')
    s = s.replace(
        '"construct the WebView FIRST, then getCookieManager)")',
        '"the file-clone seed runs BEFORE the WebView constructs)")')

    # (3d) THE ORDER WINDOW IN test_v1460 (the beta40 gate, the db_call
    # variant of test_v1516 D2): the seed block rides between the
    # registration and the WebView construction — the window widens + the
    # pin asserts the seed's own position
    s = s.replace(
        'db_call = TJ.split("public static WebView createContainerWeb")[1][:1400]',
        'db_call = TJ.split("public static WebView createContainerWeb")[1][:2600]   # v1.4.37-beta100 re-point (2026-12-30): the seed block rides between the registration and the WebView construction')
    s = s.replace(
        'need("ps.getOrCreateProfile(name)" in db_call\n'
        '     and db_call.index("ps.getOrCreateProfile(name)")\n'
        '         < db_call.index("new com.bolt.browser.ui.BoltWeb(wctx)"),\n'
        '     "the profile is registered BEFORE the container WebView constructs "\n'
        '     "(the clone that rode here is RETIRED — beta95)")',
        'need("ps.getOrCreateProfile(name)" in db_call\n'
        '     and db_call.index("ps.getOrCreateProfile(name)")\n'
        '         < db_call.index("seedContainerFromMain(c, n, seedBefore)")\n'
        '         < db_call.index("new com.bolt.browser.ui.BoltWeb(wctx)"),   # v1.4.37-beta100 re-point (2026-12-30): register -> the seed -> THEN the WebView\n'
        '     "the profile is registered BEFORE the container WebView constructs "\n'
        '     "(the file-clone seed rides between them — beta100)")')

    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "247", "246"
        old_name, new_name = "1.4.37-beta100", "1.4.37-beta99"
    else:
        old_code, new_code = "246", "247"
        old_name, new_name = "1.4.37-beta99", "1.4.37-beta100"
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
               "1516", "1517", "1518", "1519", "1520")]
    own = ["scripts/test_v1521.py",
           "scripts/instant_load_probe_beta100.py",
           "scripts/instant_load_probe_beta99.py",
           "scripts/repin_gates_1521.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 130/0/0/3; beta99: the copy-flag persistence probes (TabCopyFlagTest))"
    lab_new = "(the local baseline: 137/0/0/3; beta100: the file-clone seed probes (ContainerSeedTest))"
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
        s = s.replace(old_code + " / 1.4.37-beta99-beta89",
                      new_code + " / 1.4.37-beta100-beta89")
        s = s.replace(old_code + "/1.4.37-beta99-beta89",
                      new_code + " / 1.4.37-beta100-beta89")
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
    print("repin_gates_1521: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
