#!/usr/bin/env python3
"""repin_gates_1512.py — THE STANDING SWEEP for the v1.4.37-beta91 build:
(a) re-points every gate file's version pins from 237/1.4.37-beta90 to
238/1.4.37-beta91 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, the CHANGELOG-top bracket form, and the accumulated
version-chain messages — the wart-aware law: only the LEADING element
flips).
(b) THE DATED RE-POINTS (the standing convention):
  - THE F-RUN PROBE RE-POINTS: every live F-run rung's invocation moves
    onto instant_load_probe_beta91 (the beta90 probe RETIRES behind it;
    the file stays as the round's own history) — the family: test_v1502 +
    test_v1503 + test_v1504 + test_v1505's H5 + test_v1506's F10 +
    test_v1507's F7 + test_v1508's F9 + test_v1509's F8 + test_v1510's
    G8 + test_v1511's own probe run.
  - THE CONTAINER-DOT RE-POINTS (beta91 P2): test_v1511's B1 (the group
    row's rim shape) + B3 (the sheet member's rim) re-point dated onto
    the CORNER DOT shapes; test_v1456's teal pin message re-points
    dated (the literal itself stays — the container teal now paints the
    dot; the rim + strip retired).
NO About-index slide this round — beta91 lives in CHANGELOG.md ONLY
(the STABLE-ONLY array retirement law, beta85's own dec-4 law).
NO versionCode band join this round: 238 rides the 230s band test_v1390
gained at beta83 (the next join opens at 240).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1421..1511 — nor this round's OWN new
files: test_v1512, instant_load_probe_beta91, repin_gates_1512).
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
    # (1) THE F-RUN PROBE RE-POINTS — every live F-run rung's invocation
    # moves onto the beta91 probe.
    PROBE_OLD = 'scripts/instant_load_probe_beta90.py'
    PROBE_NEW = 'scripts/instant_load_probe_beta91.py'
    pairs_probe = [
        # test_v1510's G8 form (re-pointed at 1511; the family's head).
        ('r = subprocess.run([sys.executable,\n                    os.path.join(ROOT, "scripts/instant_load_probe_beta90.py")],\n                   capture_output=True, text=True)\nneed(r.returncode == 0,\n     "G8 the probe is GREEN on this tree (instant_load_probe_beta90 — "\n     "the RED-on-pristine-beta89 instrument; the beta89 probe RETIRES "\n     "behind it, the standing convention)")',
         'r = subprocess.run([sys.executable,\n                    os.path.join(ROOT, "scripts/instant_load_probe_beta91.py")],\n                   capture_output=True, text=True)\nneed(r.returncode == 0,\n     "G8 the probe is GREEN on this tree (instant_load_probe_beta91 — "\n     "the RED-on-pristine-beta90 instrument; the beta90 probe RETIRES "\n     "behind it, the standing convention)")'),
        # the generic body (test_v1502 + test_v1503 + test_v1511's own run).
        ('"the probe is GREEN on this tree (instant_load_probe_beta90 — the "\n     "RED-on-pristine-beta89 instrument; the beta89 probe RETIRES behind "\n     "it, the standing convention)")',
         '"the probe is GREEN on this tree (instant_load_probe_beta91 — the "\n     "RED-on-pristine-beta90 instrument; the beta90 probe RETIRES behind "\n     "it, the standing convention)")'),
        # test_v1504's own shorter form.
        ('"the probe is GREEN on this tree (instant_load_probe_beta90 — the "\n     "RED-on-pristine-beta89 instrument)")',
         '"the probe is GREEN on this tree (instant_load_probe_beta91 — the "\n     "RED-on-pristine-beta90 instrument)")'),
        # test_v1505's H5 form.
        ('"H5 the probe is GREEN on this tree (instant_load_probe_beta90 — the "\n     "RED-on-pristine-beta89 instrument)")',
         '"H5 the probe is GREEN on this tree (instant_load_probe_beta91 — the "\n     "RED-on-pristine-beta90 instrument)")'),
    ]
    for old, new in pairs_probe:
        if old in s:
            s = s.replace(old, new)
        elif new in s:
            pass
        else:
            s = s.replace('os.path.join(ROOT, "scripts/instant_load_probe_beta90.py")',
                          'os.path.join(ROOT, "scripts/instant_load_probe_beta91.py")')

    # (2) THE CONTAINER-DOT RE-POINTS (beta91 P2, the owner's option B):
    # the beta90 rims retired for the corner-dot language — the two
    # beta90-era pins re-point dated onto the dot shapes (the pinned LAW
    # itself — the isolation reads on the row — is unchanged).
    pairs_dot = [
        # test_v1511 B1 (the group row).
        ('need("boolean containerInGroup = false;" in grp\n     and "ct.profileId > 0" in grp\n     and "gr.setStroke(rimPx, 0xFF00897B);" in grp,\n     "B1 the group row carries the container TEAL rim when ANY member is "\n     "a container tab (the same inset-rim shape the loose card wears)")',
         'need("boolean containerInGroup = false;" in grp\n     and "ct.profileId > 0" in grp\n     and "containerInGroup ? View.VISIBLE : View.GONE" in grp,\n     "B1 the group row carries the container mark when ANY member is a "\n     "container tab (beta91 P2 re-point, dated: the rim retired for the "\n     "same small muted CORNER DOT the loose card wears)")'),
        # test_v1511 B3 (the sheet member row).
        ('need("g.setStroke(rimPx, 0xFF00897B);" in sheet\n     and "h.itemView.setForeground(" in sheet,\n     "B3 the sheet member row: the container tab keeps its rim")',
         'need("h.containerDot != null" in sheet\n     and "tab.profileId > 0 ? View.VISIBLE : View.GONE" in sheet,\n     "B3 the sheet member row: the container tab keeps its mark "\n     "(beta91 P2 re-point, dated: the rim retired for the corner dot)")'),
    ]
    for old, new in pairs_dot:
        if old in s:
            s = s.replace(old, new)

    # (3) THE v1456 TESTER-CENSUS RE-POINT (beta91 P7, dated): the probe
    # still WALKS the status elements (the pinned law); the selector
    # widened for the fallback family ([data-status] + .result b).
    pairs_census = [
        ("need(\"querySelectorAll('b.status,.status')\" in BA,\n     \"the probe walks the status elements (not the innerText regex)\")",
         "need(\"querySelectorAll('b.status,.status,[data-status],.result b')\" in BA,\n     \"the probe walks the status elements (not the innerText regex; \"\n     \"beta91 P7 re-point, dated: the selector widened for the fallback \"\n     \"family — the walk-the-elements law itself unchanged)\")"),
    ]
    for old, new in pairs_census:
        if old in s:
            s = s.replace(old, new)

    # (4) THE v1456 TEAL-MESSAGE RE-POINT (dated): the literal stays (the
    # container teal now paints the CORNER DOT — containerDotBg keeps the
    # 0xFF00897B law); only the message's stale "rim + strip" wording
    # re-points so the next reader is not lied to.
    pairs_msg = [
        ('need("0xFF00897B" in TAB,\n     "the container teal (rim + strip)")',
         'need("0xFF00897B" in TAB,\n     "the container teal (beta91 P2 re-point, dated: the corner dot\'s "\n     "own color — the rim + the strip retired for the dot language)")'),
    ]
    for old, new in pairs_msg:
        if old in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "238", "237"
        old_name, new_name = "1.4.37-beta91", "1.4.37-beta90"
    else:
        old_code, new_code = "237", "238"
        old_name, new_name = "1.4.37-beta90", "1.4.37-beta91"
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
               "1509", "1510", "1511")]
    own = ["scripts/test_v1512.py",
           "scripts/instant_load_probe_beta91.py",
           "scripts/repin_gates_1512.py"]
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
        s = s.replace(old_code + " / 1.4.37-beta90-beta89",
                      new_code + " / 1.4.37-beta91-beta89")
        s = s.replace(old_code + "/1.4.37-beta90-beta89",
                      new_code + " / 1.4.37-beta91-beta89")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta89", "-beta88", "-beta87", "-beta86",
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
    print("repin_gates_1512: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
