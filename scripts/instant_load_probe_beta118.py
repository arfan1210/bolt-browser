#!/usr/bin/env python3
"""instant_load_probe_beta118.py — v1.4.37-beta118 (THE EMERGENCY FIX:
Ultra no longer breaks YouTube — the stable blocker)'s RED->GREEN
instrument.

RED exit-1-BY-DESIGN on the stable tree (tag v1.4.37, versionCode 265 —
PUBLISHED with this defect by CI run 53162241698):
the Ultra-only host cover carried "||redirector.googlevideo.com^$third-
party" and "||s.youtube.com^$third-party" — the redirector is YouTube's
own video resolver on a different registrable domain, so it read as
third-party to youtube.com and the tunnel (a HOST-root verdict) refused
every connection to it; the player could resolve no video. GREEN on the
fixed tree.

Section A is the PUBLISH GATE (RED until the version ceremony — by
design). Section B pins the fix; section C the permanent gate; section D
the evidence. An optional tree path argument runs it against another
checkout (the RED proof on the stable head)."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    try:
        with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _file(p):
    return os.path.exists(os.path.join(TREE, p))


def _code_has(text, needle):
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("*") or s.startswith("//") or s.startswith("/*"):
            continue
        if needle in ln:
            return True
    return False


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
SBT = rd("app/src/test/java/com/bolt/browser/util/SiteBreakageGateTest.java")
RELEASE = rd("scripts/release.sh")

def _code(text, needle):
    """the needle appears on a line that is CODE (not a comment)."""
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("//") or s.startswith("*") or s.startswith("/*"):
            continue
        if needle in s:
            return True
    return False

print("A. THE PUBLISH GATE (the version ceremony — RED until then, by design)")
# v1.4.37-beta119 re-point (2027-01-02, zai-B): the live version moved on
# (267 / beta119 — the beta119 hotfix over this fix); this older probe's
# version needle follows the live tree like every swept rung
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 versionCode 267 / 1.4.37-beta119 (the live version — beta119 rides over this fix)")
# v1.4.37-beta119 re-point (2027-01-02): the beta119 entry sits on top now; the
# beta118 entry, the stable entry (published with the defect) stay below it
need("## [1.4.37-beta119] — 2027-01-02 (THE ULTRA ADBLOCK YOUTUBE" in CHANGELOG
     and "## [1.4.37-beta118] — 2027-01-02 (EMERGENCY FIX" in CHANGELOG
     and "## [1.4.37] — 2027-01-01 (STABLE RELEASE" in CHANGELOG
     and "THIS STABLE IS PUBLISHED WITH THIS DEFECT" in CHANGELOG,
     "A2 (beta119 re-point) the CHANGELOG carries the beta119 entry on top, the beta118 entry and the stable entry (with its honest PUBLISHED-WITH-THIS-DEFECT status) below it (history never rewritten)")
need("test_v1539" in RELEASE and _file("scripts/test_v1539.py"),
     "A3 the new rung test_v1539.py exists and is wired into release.sh")

print("B. THE FIX (the engine's own rule, not a filter list)")
need(not _code(FE, '"||redirector.googlevideo.com^$third-party')
     and not _code(FE, '"||s.youtube.com^$third-party'),
     "B1 the two wrong cover lines are gone from CODE (the redirector + the s.youtube host)")
need("THE YOUTUBE REDIRECTOR LINES ARE" in FE,
     "B2 the dated note names the cause (the beta118 P0)")
need('parse(UBLOCK_HOST_COVER, "uBlock host cover");' in FE,
     "B3 the host cover itself still parses (every other cover line untouched)")
need('"+ "||ads.youtube.com^$third-party' in FE.replace(" ", "") or '||ads.youtube.com^$third-party' in FE,
     "B4 the ads.youtube.com cover line stays (ad blocking unchanged)")
need("@@||redirector.googlevideo.com/videoplayback?$domain=youtube.com" in FE,
     "B5 the beta88 player allow set stays")

print("C. THE PERMANENT GATE (the site-breakage law in CI)")
# v1.4.37-beta119 re-points (zai-B: the test-matrix extension +1; zai-A: the
# scriptlet-layer law youtube_scriptletPayload_neverAbortsThePage +1): 4 -> 6;
# the beta118 laws are still pinned BY NAME, the class total by exact count
NEED118 = ("youtube_essentialHosts_areNeverRefused_byTheTunnel", "youtube_essentialPaths_areNeverBlocked",
           "youtube_ads_areStillBlocked_underUltra", "majorSites_essentialHosts_areNeverRefused_byTheTunnel")
need("public class SiteBreakageGateTest" in SBT and SBT.count("@Test") == 6
     and all(("void " + n + "(") in SBT for n in NEED118),
     "C1 SiteBreakageGateTest exists with its 4 beta118 laws (by name) + the two beta119 laws (6 @Test)")
need('p.setFilterPreset("ultra");' in SBT and "TestFilterSeed.seedCatalog(cx);" in SBT,
     "C2 the gate runs the REAL engine in ULTRA over every list (the maximum set)")
need('"redirector.googlevideo.com"' in SBT and "youtube_essentialHosts_areNeverRefused_byTheTunnel" in SBT,
     "C3 the YouTube essential-host law names the redirector")
need("youtube_ads_areStillBlocked_underUltra" in SBT and "ad_break" in SBT,
     "C4 the ad-still-blocked law rides the same gate (the fix removes no blocking)")
need("majorSites_essentialHosts_areNeverRefused_byTheTunnel" in SBT,
     "C5 the major-sites law rides the gate (Google, GitHub, Wikipedia, Reddit, X, Instagram)")
_g = GRADLE.index("unitTests.all {")
_uncond = GRADLE[_g:GRADLE.index("if (roboDir.isDirectory())", _g)]
need("maxHeapSize = '1536m'" in _uncond,
     "C6 THE TEST HEAP IS A TEST REQUIREMENT: maxHeapSize rides the UNCONDITIONAL unitTests block (CI run 3 died in the default 512m heap — the roboDir trap, second instance)")
need("@BeforeClass" in SBT and SBT.count("eng.load(cx)") == 1,
     "C7 the gate loads the full set ONCE per class (four per-method loads exhausted the runner's heap)")

print("D. THE EVIDENCE")
need(_file("scripts/v1437b118/youtube_diag_before_after.txt")
     and _file("scripts/v1437b118/effectiveness_and_rule_origin.md")
     and _file("scripts/v1437b118/review_trail.md"),
     "D1 the round's evidence is committed (the before/after engine run, the effectiveness + rule-origin record, the trail)")

print()
if FAILS:
    print("RED %d — the beta118 laws are absent (the stable ceremony tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta118 probe passes on this tree")
