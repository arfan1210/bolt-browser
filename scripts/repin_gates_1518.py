#!/usr/bin/env python3
"""repin_gates_1518.py — THE STANDING SWEEP for the v1.4.37-beta97 build:
(a) re-points every gate file's version pins from 243/1.4.37-beta96 to
244/1.4.37-beta97 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live rung's invocation moves onto
    instant_load_probe_beta97 (the beta96 probe RETIRES behind it; the
    file stays as the round's own history).
  - THE CALLBACK WRITE FORM IS RETIRED (beta97 P1): test_v1517's B12
    pinned the callback setCookie form + the ONE bounded latch — the form
    Chromium's AwCookieManager refuses on a thread without a running
    Looper ("SetCookie must be called on a thread with a running
    Looper."), which threw for EVERY write on the clone thread (the
    owner's beta96 log: set=0 fail=1785). Dated re-point onto the SYNC
    form + ABSENCE pins (test_v1518 pins the full law).
  - THE 240s BAND: 244 rides it (no join this round).
  - THE ROBOLECTRIC BASELINE LABEL on both CI copies: 125/0/0/3 ->
    127/0/0/3 (beta97: CookieDbTest re-cut 8 -> 10 — the sync-form probe
    + the refused-row read-back probe); the copies stay byte-identical
    (test_v1505 pins that).
NO About-index slide this round — beta97 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array law).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1517 — nor this round's OWN new
files: test_v1518, instant_load_probe_beta97, repin_gates_1518, and
the RETIRED beta96 probe which stays as history).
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
    # onto the beta97 probe (the path + EVERY message label shape).
    for old, new in (
            ('os.path.join(ROOT, "scripts/instant_load_probe_beta96.py")',
             'os.path.join(ROOT, "scripts/instant_load_probe_beta97.py")'),
            ('instant_load_probe_beta96 — the "', 'instant_load_probe_beta97 — the "'),
            ('RED-on-pristine-beta95 instrument', 'RED-on-pristine-beta96 instrument'),
            ('the beta95 probe RETIRES', 'the beta96 probe RETIRES'),
    ):
        s = s.replace(old, new)
    s = re.sub(r'instant_load_probe_beta9[56] — (the )?"',
               'instant_load_probe_beta97 — \\1"', s)

    # (2) THE CALLBACK WRITE FORM IS RETIRED (beta97 P1) — dated; the
    # target runs only on its own file (a content marker tells it).
    D = "# v1.4.37-beta97 re-point (2026-12-29): "

    def norm(x):
        """a dated re-point reads the same whether its comment carries one
        "#" or a second one left by an earlier sweep (idempotence)."""
        return x.replace("# # ", "# ")

    def need_replace(s, msg, new, label):
        """the need() statement whose LAST message literal contains [msg] ->
        [new]. The statement runs from its line start to the FIRST ")" +
        newline after the message starts."""
        pos = s.find(msg)
        if pos < 0:
            if norm(new.strip()) in norm(s):
                return s      # already re-pointed
            sys.exit("repin_gates_1518: %s: neither its old pin nor its new text" % label)
        a = s.rfind("\nneed(", 0, pos) + 1
        b = s.index(")\n", pos) + 2
        return s[:a] + new + s[b:]

    # test_v1517 B12: the callback form + latch -> the SYNC form + absence
    if 'need("dst.setCookie(url, line, ok -> {" in CD and "done.await(15, java.util.concurrent.TimeUnit.SECONDS)" in CD,' in s:
        s = need_replace(
            s, '"B12 the callback setCookie form + ONE bounded latch"',
            'need("dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD   # '
            + D + 'the callback form + latch RETIRED\n'
            '     and "dst.setCookie(url, line, ok -> {" not in CD and "CountDownLatch" not in CD,\n'
            '     "B12 the SYNC write form (setCookieSync — the Looper-free form; the callback form"\n'
            '     " demanded a running Looper and threw set=0 fail=1785 on the clone thread; "\n'
            '     "test_v1518 pins the read-back verification)")\n',
            "test_v1517 B12")
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "243", "244"
        old_name, new_name = "1.4.37-beta97", "1.4.37-beta96"
    else:
        old_code, new_code = "243", "244"
        old_name, new_name = "1.4.37-beta96", "1.4.37-beta97"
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
               "1516", "1517")]
    own = ["scripts/test_v1518.py",
           "scripts/instant_load_probe_beta97.py",
           "scripts/instant_load_probe_beta96.py",
           "scripts/repin_gates_1518.py"]
    # ---- THE ROBOLECTRIC BASELINE LABEL (both CI copies, dated)
    lab_old = "(the local baseline: 125/0/0/3; beta96: the merge-copy probes (CookieDbTest))"
    lab_new = "(the local baseline: 127/0/0/3; beta97: the sync merge-write probes (CookieDbTest))"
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
        s = s.replace(old_code + " / 1.4.37-beta96-beta89",
                      new_code + " / 1.4.37-beta97-beta89")
        s = s.replace(old_code + "/1.4.37-beta96-beta89",
                      new_code + " / 1.4.37-beta97-beta89")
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
    print("repin_gates_1518: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
