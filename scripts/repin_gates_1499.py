#!/usr/bin/env python3
"""repin_gates_1499.py — THE STANDING SWEEP for the v1.4.37-beta78 build:
(a) re-points every gate file's version pins from 224/1.4.37-beta77 to
225/1.4.37-beta78 in every shape they were ever written (the plain pins,
the regex-escaped names, the group-compare forms, the paired message
labels, and the accumulated version-chain messages — the wart-aware law:
only the LEADING element flips), and slides every About-changelog INDEX
pin one slot down (the beta77 entry landed at [0]).
(b) THE DATED RE-POINTS (the ONE family this round — the standing
convention): THE BETA76 AD-NETWORK PINS -> THE REVERTED SHAPE —
test_v1497's section-A grace pins + section-B coverage pins +
test_v1498's frozen-set ad-network pin re-pointed to the beta78 REVERT
(the ADNET_HOSTS set + the classifier + the consult gate + the grace
machinery all RETIRED; the absence pins + the tombstones) + the F-run
re-point (every gate's probe run moves to instant_load_probe_beta78 —
the beta77 probe RETIRES behind the beta78 probe, the standing
convention).
Any seg-window drift the new code lines cause in older rungs is named
by the LADDER run and fixed with a dated note at that rung (the
standing method).
Follows the 1444 law: the IDEMPOTENCE GUARD, longest suffix FIRST, the
digit-lookahead guard, and the sweep never touches itself (nor the
frozen predecessor sweeps — 1461-1498 — nor this round's OWN new files:
test_v1499, instant_load_probe_beta78, repin_gates_1499). Predecessor
files test_v1497/1498 + instant_load_probe_beta77 ARE swept this round
(the beta77 probe rides the version-chain replace only where its shapes
stay live — its retired body keeps measuring the tree it lives on).
--restore puts the version pins back (the slide too)."""
import glob
import re
import sys

NOTE = ("v1.4.37-beta78 re-point (2026-12-25): every About-changelog pin "
        "slid one slot down (beta78 landed at [0])")


def slide_about_pins(src):
    slide_note = " # " + NOTE
    out = []
    for line in src.split("\n"):
        if NOTE in line:
            out.append(line)
            continue
        if ("entries[" in line and ".startswith(" in line
                and "re.finditer" not in line):
            def bump(m):
                return "entries[%d]" % (int(m.group(1)) + 1)
            new_line = re.sub(r"entries\[(\d+)\]", bump, line)
            if new_line != line:
                if line.rstrip().endswith(")"):
                    new_line = new_line.rstrip() + slide_note
                else:
                    new_line = new_line + slide_note
            out.append(new_line)
        else:
            out.append(line)
    return "\n".join(out)


def unslide_about_pins(src):
    out = []
    for line in src.split("\n"):
        if ("entries[" in line and ".startswith(" in line
                and "re.finditer" not in line):
            new_line = re.sub(r"entries\[(\d+)\]",
                              lambda m: "entries[%d]" % (int(m.group(1)) - 1),
                              line)
            new_line = new_line.replace(" # " + NOTE, "")
            out.append(new_line)
        else:
            out.append(line)
    return "\n".join(out)


def bump_bare_entry_pins(src):
    note = " # " + NOTE
    bare = re.compile(r"entries\[(\d+)\](?!\.startswith)")
    out = []
    for line in src.split("\n"):
        if NOTE in line:
            out.append(line)
            continue
        if ".startswith" in line or not bare.search(line):
            out.append(line)
            continue
        out.append(bare.sub(lambda m: "entries[%d]" % (int(m.group(1)) + 1),
                            line).rstrip() + note)
    return "\n".join(out)


def dated_repoints(s):
    """THE DATED RE-POINTS (the beta75 probe -> the beta76 probe; the
    standing retirement convention). Each edit asserts itself against
    the pristine beta76-era pin forms only (a second run finds the new
    forms already in place and skips)."""
    pairs = [
        # THE F-RUN RE-POINT (every gate's probe run -> the beta78 probe):
        # the beta77 probe RETIRES behind the beta78 probe.
        ("""r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta77.py")],
                   capture_output=True, text=True)""",
         """r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta78.py")],
                   capture_output=True, text=True)"""),
        # THE LADDER-NAMED DRIFT (test_v1497's honest-limit pin): the phrase
        # rode the grace-flip comment (retired with the over-block); the
        # live copy rides the loadslow measure's own javadoc.
        ("""need("cancellation for null-returning interceptor consults" in BA,
     "THE HONEST LIMIT on the record: an in-flight request cannot be "
     "failed from Java — the loadslow line names the hanger, the next "
     "round's data decides (the brief's own data-gated law)")""",
         """need("completion callback exists for null-returning" in BA,
     "beta78 re-point (2026-12-25): THE HONEST LIMIT on the record rides "
     "the loadslow measure's own javadoc (the grace flip's copy died with "
     "the over-block): an in-flight request cannot be failed from Java — "
     "the loadslow line names the hanger, the next round's data decides")"""),
        # test_v1498 section F's need text (the immediately-previous gate
        # carries the current re-point description — the standing law).
        ("""need(r.returncode == 0,
     "the beta77 monotonic-bar + chain-collapse probe is GREEN (the unwrap "
     "truth table + the rewrite policy + the chain-collapse sim + the "
     "monotonic-bar sim + the synth 2x2 + the stamp run; RED was 12 "
     "failures on the pristine beta76 tree — the transcript rides "
     "scripts/v1437b36/red_instant_load_probe.txt)")""",
         """need(r.returncode == 0,
     "beta78 re-point: the content-integrity probe is GREEN (the revert "
     "static pins + the extraction + the truth table with the honest "
     "peterlowe split + the real fixture leg + the cricinfo page sim + "
     "the gate-keeper law; RED was 8 failures on the pristine beta77 "
     "tree — the transcript rides "
     "scripts/v1437b37/red_instant_load_probe.txt)")"""),
        # THE BETA76 AD-NETWORK PINS -> THE REVERTED SHAPE (the ONE family
        # this round): test_v1497 section A's grace pins (contiguous block).
        ("""need("private static final long UX_LOAD_GRACE_MS = 6000L;" in BA
     and "private boolean uxGraceOpen(Tab t)" in BA
     and "t.uxPaintAt > 0L && t.uxFinishAt <= 0L" in BA,
     "THE GRACE WINDOW: usable (first paint) + 6 s, still loading — the "
     "window in which a known-ad consult gets the block")
need("uxGraceOpen(consultTab)" in BA
     and 'rd = "";' in BA
     and '"ux grace block host="' in BA
     and "private void uxGraceNote(Tab t, String base)" in BA,
     "THE GRACE LEG: the consult-time flip (rd=\\"\\" — the block rides the "
     "existing verdict flow) + the bounded once-per-host diag line")
need("public final java.util.HashSet<String> uxGraceNoted" in TAB
     and "rst.uxGraceNoted.clear();" in BA,
     "the grace's noted-host set on Tab, cleared with the ring at the "
     "nav reset (the once-per-host-per-document guard)")""",
         """need("private static final long UX_LOAD_GRACE_MS = 6000L;" not in BA
     and "private boolean uxGraceOpen(Tab t)" not in BA
     and "t.uxPaintAt > 0L && t.uxFinishAt <= 0L" not in BA,
     "beta78 re-point (2026-12-25): THE GRACE WINDOW RETIRED with the "
     "ADNET revert — the grace's classifier WAS the over-blocked set "
     "(the beta76 handback's own dormant-analysis had named it no "
     "residual yield; dead code dies with the revert)")
need("uxGraceOpen(consultTab)" not in BA
     and '"ux grace block host="' not in BA
     and "private void uxGraceNote(Tab t, String base)" not in BA,
     "beta78 re-point (2026-12-25): THE GRACE LEG RETIRED (the "
     "consult-time flip + its diag line died with the classifier; the "
     "loadslow MEASURE above stays — the frozen load-time slowest leg)")
need("public final java.util.HashSet<String> uxGraceNoted" not in TAB
     and "rst.uxGraceNoted.clear();" not in BA,
     "beta78 re-point (2026-12-25): Tab's noted-host set + its nav-reset "
     "clear RETIRED with the grace (the once-per-host guard died with "
     "the classifier)")"""),
        # test_v1497 section B (the WHOLE coverage section -> the revert).
        ("""need("private static final java.util.HashSet<String> ADNET_HOSTS" in FE
     and "public static boolean isAdNetworkHost(String host)" in FE
     and '"usestoryteller.com"' in FE,
     "THE CURATED SET + the host-root classifier (the field-proven x42 "
     "host first)")
_adnet_block = FE[FE.find("ADNET_HOSTS ="):FE.find("ADNET_HOSTS =") + 900]
need(all(h not in _adnet_block for h in
         ("alicdn.com", "githubassets.com", "hscicdn.com", "gstatic")),
     "THE CONTENT-CDN LAW: the page's OWN CDNs are NOT in the set (the "
     "b64 fast-truth lesson — alicdn/githubassets/hscicdn are content, "
     "never ads)")
need('"zergnet.com"' in FE and '"plista.com"' in FE
     and '"nativo.com", "nativo.net"' in FE
     and '"engageya.com"' in FE,
     "the set's members: the genuine ad/content-rec networks verified "
     "MISSED at host-root by the Fast preset's live lists (the evidence "
     "comment rides the set)")
need("String base = Fx.baseDomain(host);" in FE
     and "ADNET_HOSTS.contains(base)" in FE,
     "host-root semantics: ANY subdomain matches via the base-domain "
     "derivation")
need("FilterEngine.Type adnetType = inferType(request);" in BA
     and "isAdNetworkHost(reqHost)) {" in BA
     and BA.count("isAdNetworkHost(reqHost)") == 2,
     "THE CONSULT GATE: the interceptor's own block for these hosts (the "
     "gate + the grace flip — two sites, the same classifier)")
need("if (!request.isForMainFrame()\\n"
     "                        && com.bolt.browser.adblock.FilterEngine\\n"
     "                                .isAdNetworkHost(reqHost)) {\\n"
     "                    noteNetTally(view, true, Fx.baseDomain(u.getHost()), false);"
     in BA,
     "the gate rides BEFORE the DOCUMENT early-return: the ad IFRAME "
     "documents and every subresource get the poison — the "
     "hanging-resource fix (the load event stops WAITING on a failed "
     "resource)")
need("a navigation TO an ad host is the" in BA,
     "the DOCUMENT law on the record: a main-frame navigation to an ad "
     "host is the user's own — never blocked")
need("noteNetTally(view, true, Fx.baseDomain(u.getHost()), false);" in BA
     and "return FilterEngine.blockedResponse();" in BA,
     "the gate's block rides the existing machinery: the tally + the "
     "ring (the x42->0 measure), the DevLog block row, the shield "
     "telemetry, the per-page block log, the poison")
need("if (isAdNetworkHost(reqHost)) return true;" in FE
     and "last-resort block, placed AFTER every allow" in FE,
     "THE ENGINE LEG: the engine's own answer stays coherent (after "
     "EVERY allow — the conservative order the b64 lesson demands)")
need("else if (!prefs.adblockEnabled()) { devAllow(request);" in BA
     and 'else if (prefs.siteBool(pageHost, "noAds", false))' in BA,
     "THE ESCAPES stay whole: adblock off / per-site noAds / site "
     "disabled all pass BEFORE the gate")""",
         """need("private static final java.util.HashSet<String> ADNET_HOSTS" not in FE
     and "public static boolean isAdNetworkHost(String host)" not in FE
     and "ADNET_HOSTS.contains(base)" not in FE,
     "beta78 re-point (2026-12-25): THE CURATED SET + the host-root "
     "classifier RETIRED (usestoryteller.com IS the cricinfo stories "
     "widget — blocking it cut the content the owner reads; the beta76 "
     "'cricinfo beats Via' win was ARTIFICIAL, the b64 lesson repeated)")
need("THE AD-NETWORK HOST SET IS RETIRED" in FE
     and "CONTENT widget is NEVER blocked" in FE,
     "beta78 re-point (2026-12-25): THE CONTENT-CDN LAW stands — the set "
     "itself is RETIRED and the tombstone carries the CONTENT-INTEGRITY "
     "LAW (a content widget is NEVER blocked)")
need('"zergnet.com"' not in FE and '"plista.com"' not in FE
     and '"engageya.com"' not in FE,
     "beta78 re-point (2026-12-25): the set's members are GONE from the "
     "engine (the content-rec networks allowed; the standard lists' own "
     "verdicts — the real peterlowe bytes — stand where they carry "
     "host-root rules)")
need("FilterEngine.Type adnetType = inferType(request);" not in BA
     and "isAdNetworkHost(reqHost)" not in BA,
     "beta78 re-point (2026-12-25): THE CONSULT GATE RETIRED (the "
     "interceptor's own block + the grace flip died with the classifier "
     "— the standard lists' verdict rides alone)")
need("if (isAdNetworkHost(reqHost)) return true;" not in FE,
     "beta78 re-point (2026-12-25): THE ENGINE LEG RETIRED (the engine's "
     "whole answer is the lists' own verdict again — the beta76 "
     "last-resort block is gone)")
need("else if (!prefs.adblockEnabled()) { devAllow(request);" in BA
     and 'else if (prefs.siteBool(pageHost, "noAds", false))' in BA,
     "THE ESCAPES stay whole: adblock off / per-site noAds / site "
     "disabled all pass BEFORE the gate (the revert touched no escape "
     "hatch)")"""),
        # test_v1498's frozen-set ad-network pin -> the reverted shape.
        ("""need("private static final java.util.HashSet<String> ADNET_HOSTS" in FE
     and "isAdNetworkHost(reqHost)" in BA
     and BA.count("isAdNetworkHost(reqHost)") == 2,
     "the beta76 ad-network coverage stays (the consult gate + the "
     "grace flip — two sites, the same classifier)")""",
         """need("private static final java.util.HashSet<String> ADNET_HOSTS" not in FE
     and "isAdNetworkHost(reqHost)" not in BA,
     "beta78 re-point (2026-12-25): the beta76 ad-network coverage is "
     "REVERTED (the over-block cut the cricinfo stories — the set + both "
     "consult sites retired; the standard lists' own verdicts ride; the "
     "content-integrity probe instant_load_probe_beta78 gates every "
     "future addition)")"""),
    ]
    for old, new in pairs:
        if old in s and new not in s:
            s = s.replace(old, new)
    return s


def main():
    restore = "--restore" in sys.argv
    if restore:
        old_code, new_code = "225", "224"
        old_name, new_name = "1.4.37-beta78", "1.4.37-beta77"
    else:
        old_code, new_code = "224", "225"
        old_name, new_name = "1.4.37-beta77", "1.4.37-beta78"
    changed = []
    frozen = ["scripts/repin_gates_%s.py" % n for n in
              ("1461", "1462", "1463", "1464", "1471", "1472", "1473",
               "1477", "1479", "1480", "1482", "1483", "1484", "1485",
               "1486", "1487", "1488", "1489", "1490", "1491", "1492",
               "1493", "1494", "1495", "1496", "1497", "1498")]
    own = ["scripts/test_v1499.py",
           "scripts/instant_load_probe_beta78.py",
           "scripts/repin_gates_1499.py",
           "scripts/efficiency_lab_beta67.py"]
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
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
                "scripts/instant_load_probe_beta77.py"]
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
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        # ---- the versionName pins (the gradle-check need + messages)
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace("versionName\\" + old_name, "versionName\\" + new_name)
        s = s.replace(old_name + ' (app/build.gradle)',
                      new_name + ' (app/build.gradle)')
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        # the regex-escaped form
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        # the group-compare form
        s = s.replace('== "' + old_name + '"', '== "' + new_name + '"')
        # ---- THE CHAIN MESSAGES (the wart-aware law): only the LEADING
        # element flips; any "-betaNN" tail of an earlier wart rides.
        s = s.replace(old_code + " / 1.4.37-beta67-beta66",
                      new_code + " / 1.4.37-beta67-beta66")
        s = s.replace(old_code + "/1.4.37-beta66-beta66",
                      new_code + " / 1.4.37-beta67-beta66")
        s = s.replace(old_code + " / 1.4.37-beta67-beta65",
                      new_code + " / 1.4.37-beta67-beta65")
        s = s.replace(old_code + "/1.4.37-beta66-beta65",
                      new_code + " / 1.4.37-beta67-beta65")
        s = s.replace(old_code + " / 1.4.37-beta67-beta64",
                      new_code + " / 1.4.37-beta67-beta64")
        s = s.replace(old_code + "/1.4.37-beta66-beta64",
                      new_code + " / 1.4.37-beta67-beta64")
        # the paired message shapes (longest FIRST, the 1437i law). THE
        # DIGIT-LOOKAHEAD GUARD: a match only counts when the next
        # character is NOT a digit.
        for suffix in ["-beta74", "-beta73", "-beta72", "-beta71", "-beta70",
                       "-beta69", "-beta68", "-beta67", "-beta66", "-beta65",
                       "-beta64", "-beta63", "-beta62", "-beta61", "-beta60",
                       "-beta59", "-beta58", "-beta57", "-beta56", "-beta55",
                       "-beta54", "-beta53", "-beta52", "-beta51", "-beta50",
                       "-beta49", "-beta48", "-beta47", "-beta46", "-beta45",
                       "-beta44", "-beta43", "-beta42", "-beta41", "-beta40",
                       "-beta39", "-beta38", "-beta37", "-beta36", "-beta35",
                       "-beta34", "-beta33", "-beta32", "-beta31", "-beta30",
                       "-beta29", "-beta28", "-beta27", "-beta26", "-beta25",
                       "-beta24", "-beta23", "-beta22", "-beta21", "-beta20",
                       "-beta19", "-beta18", "-beta17", "-beta16", "-beta15",
                       "-beta14", "-beta13", "-beta12", "-beta11", "-beta10",
                       "-beta09", "-beta08", "-beta07", "-beta06", "-beta05",
                       "-beta04", "-beta03", "-beta02", "-beta01"]:
            # (the accumulated wart chains — none this deep; kept for the
            # law's shape)
            pat = old_name + suffix
            if pat in s and (new_name + suffix) not in s:
                s = s.replace(pat, new_name + suffix)
        # ---- the About index slide (the round's own note rides beside)
        if not restore:
            s = slide_about_pins(s)
            s = bump_bare_entry_pins(s)
        else:
            s = unslide_about_pins(s)
        # ---- THE DATED RE-POINTS (this round's ONE family)
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1499: %d files re-pointed %s -> %s"
          % (len(changed), old_code + "/" + old_name,
             new_code + "/" + new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
