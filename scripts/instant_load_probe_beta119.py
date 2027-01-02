#!/usr/bin/env python3
"""instant_load_probe_beta119.py — v1.4.37-beta119 (THE ULTRA ADBLOCK YOUTUBE
COMPATIBILITY HOTFIX — the proof matrix, the diagnostics, the transparency)'s
RED->GREEN instrument.

THE BRIEF VERSUS THE TREE (reality wins): the headline defect — "the ultra
adblock does not let YouTube load" — was Bolt's OWN host-cover line on
YouTube's video resolver, not a filter list, and it was fixed and PUBLISHED as
beta118 (versionCode 266; FilterEngine.java UBLOCK_HOST_COVER, the beta118
lines removed; SiteBreakageGateTest). No list of the ultra set whole-host-
blocks a YouTube essential host. So beta119 does not re-fix it; beta119
PROVES the fix across the brief's test matrix, ships the brief's P2
diagnostics and the P1.5 transparency, and names a corpse the diagnostics
found (the dormant instant swap).

RED exit-1-BY-DESIGN on the beta118 head (wip/v1437 26219bf2): every needle
of sections B-F is absent there. GREEN on the beta119 tree.

Section A is the PUBLISH GATE (RED until the version ceremony — by design).
An optional tree path argument runs it against another checkout (the RED
proof on the beta118 head)."""
import os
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


def _code(text, needle):
    """the needle appears on a line that is CODE (not a comment)."""
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("//") or s.startswith("*") or s.startswith("/*"):
            continue
        if needle in s:
            return True
    return False


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
SBT = rd("app/src/test/java/com/bolt/browser/util/SiteBreakageGateTest.java")
CDT = rd("app/src/test/java/com/bolt/browser/util/CompatDiagTest.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
RELEASE = rd("scripts/release.sh")
CI1 = rd(".github/workflows/release.yml")
CI2 = rd("scripts/ci/release.yml")

print("A. THE PUBLISH GATE (the version ceremony — RED until then, by design)")
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 versionCode 267 / 1.4.37-beta119 (266 is beta118's — the brief's 266 "
     "is the brain's arithmetic slip)")
need("## [1.4.37-beta119] — 2027-01-02 (THE ULTRA ADBLOCK YOUTUBE" in CHANGELOG
     and "## [1.4.37-beta118] — 2027-01-02 (EMERGENCY FIX" in CHANGELOG,
     "A2 the CHANGELOG carries the beta119 entry on top; the beta118 entry "
     "below it is untouched (history never rewritten)")
need("test_v1540" in RELEASE and _file("scripts/test_v1540.py"),
     "A3 the new rung test_v1540.py exists and is wired into release.sh")
# v1.4.37-beta119 (zai-A, the integration): the label is the REAL tally — zai-B's 330
# + the scriptlet-layer law (SiteBreakageGateTest 6) + PresetDiagnosticsTest 1 = 332
need(CI1 == CI2 and CI1 != "" and "332/0/0/3; beta119" in CI1,
     "A4 both CI copies are byte-identical and carry the 332/0/0/3 beta119 label")

print("B. THE PROOF MATRIX (the brief's P1.3 on the real ultra engine)")
need(SBT.count("@Test") == 6 and "void youtube_scriptletPayload_neverAbortsThePage(" in SBT,
     "B1 SiteBreakageGateTest carries 6 laws (beta118's 4 + the matrix + zai-A's scriptlet-layer law)")
need("youtube_matrix_searchConversationLiveShortsEmbeds_areNeverBlocked" in SBT
     and '"https://www.youtube.com/youtubei/v1/search?key=' in SBT
     and '"https://www.youtube.com/youtubei/v1/comment_service/get_comments?key=' in SBT
     and '"https://www.youtube.com/live_chat?v=' in SBT
     and '"https://www.youtube-nocookie.com/embed/' in SBT
     and '"https://www.youtube.com/api/timedtext?v=' in SBT,
     "B2 the matrix names search / comments / live chat / embeds / captions")
need('"www.youtube-nocookie.com", "youtu.be"}' in SBT and '"tv.youtube.com"' in SBT,
     "B3 the essential hosts are measured from EVERY YouTube page host (the -party rules change with it)")
need("private static void ensureEngine()" in SBT and "if (loaded) return;" in SBT
     and "import org.junit.BeforeClass;" not in SBT,
     "B4 the gate boots alone (the lazy one-time load; the @BeforeClass corpse retired)")

print("C. P2.1 — THE PRESET-SWITCH LINE (both apply doors)")
need(_code(FE, '"filter preset switch old=" + presetWord(prev)'),
     "C1 the line rides the engine (CODE, not a comment)")
need('System.currentTimeMillis() - t0, "parse")' in FE
     and 'System.currentTimeMillis() - swapT0, "swap")' in FE,
     "C2 BOTH doors: the debounced parse's publish AND the instant cached swap")
need("if (!lightStage) {\n                notePresetSwitch(c, prevPreset" in FE,
     "C3 a light/core stage is not a switch (the full publish's count is the tier's)")
need('private static volatile String publishedPreset = "";' in FE
     and "final String prevPreset = publishedPreset;" in FE,
     "C4 the old= preset is the LAST PUBLISHED build's (never a guess)")

print("D. P2.2 — THE ESSENTIAL-BLOCK SAFETY NET")
need("public static final String[] COMPAT_ESSENTIAL_HOSTS = {" in FE
     and '"redirector.googlevideo.com", "manifest.googlevideo.com", "i.ytimg.com"' in FE
     and "ads.youtube.com" not in FE.split("COMPAT_ESSENTIAL_HOSTS")[1].split("};")[0],
     "D1 the compat set names YouTube's essentials and never an ad host")
need("public static boolean isCompatEssential(String host)" in FE
     and 'h.endsWith(".googlevideo.com")' in FE,
     "D2 every googlevideo edge host is essential (YouTube's own media CDN)")
need("if (hit) noteEssentialBlock(url, pageHost, type, extraSiteRules);" in FE
     and "return hit;" in FE,
     "D3 the net rides the ONE funnel every consult path shares (blocked "
     "requests only — the allow path pays nothing)")
need('"filter blocked essential host=" + host' in FE
     and '" leg=" + leg + " src="' in FE,
     "D4 the line names host / rule / preset / page / leg / src")
need("public String explainBlock(String url, String pageHost, Type type," in FE,
     "D5 the provenance walker (diagnostic only, never on the consult path)")
need("try { essentialNoted.clear(); } catch (Throwable ignored) {}" in FE
     and "if (essentialNoted.contains(host)) return;" in FE,
     "D6 once per host per published build (a new build re-reports)")
# v1.4.37-beta119 (zai-A, the integration) — THE BRIEF'S LINE IS THE LAW: 2.2 names it
# verbatim ("filter blocked whitelisted host=<h> rule=<r> preset=<p>") and the owner's device
# checklist step 6 looks for exactly those words in the log; a line renamed by us would make
# that step unverifiable. It fires for a BLOCKED request on a host a whitelist entry names.
need('"filter blocked whitelisted host=" + reqHost' in FE
     and '" rule=" + rule + " preset=" + presetWord(sPreset)' in FE
     and "private void noteWhitelistedBlock(" in FE,
     "D7 the whitelist line is the brief's verbatim (a BLOCKED request on a whitelisted domain)")
need("if (hit) try { noteWhitelistedBlock(url, pageHost, type, extraSiteRules); }" in FE
     and "wlNoted" in FE,
     "D8 the whitelist line rides the same one funnel, once per host per published build")

print("E. P1.5 — THE TRANSPARENCY")
need("public static String tierMembership(String key)" in FE
     and 'if (presetListOn("low", key)) sb.append("Low");' in FE,
     "E1 the tier words derive from the engine's own predicate")
need('" · in " + FilterEngine.tierMembership(key)' in FLA,
     "E2 every built-in row names the presets that carry it")
need('if ("ultra".equals(id)) {' in FLA and "YouTube's video hosts and the major " in FLA
     and "without a whitelist" in FLA,
     "E3 the Ultra row's hold-to-explain carries the compatibility note")
FLA_CODE = "\n".join(ln for ln in FLA.splitlines()
                     if not ln.strip().startswith(("//", "*", "/*")))
need("rides in Custom + Ultra tiers only" in FLA and "— part of the Ultra tier" in FLA
     and "uBlock tier" not in FLA_CODE and "Part of the Ultra tier — pick Low" in FLA,
     "E4 the dead 'uBlock tier' words read Ultra in every USER-FACING string (the toast included; the beta117 unification)")
need("THE COMMENT ABOVE IS HISTORY" in FE and "ULTRA DERIVES THE FULL CATALOG again" in FE,
     "E5 the stale beta88 doc paragraph at presetCatalogOn carries its dated supersede")

print("F. THE DORMANT INSTANT SWAP — NAMED, NOT ENABLED")
need('"preset swap miss tier=" + presetWord(preset)' in FE
     and "why=state-key-null" in FE,
     "F1 the swap miss is NAMED (the beta88 instant swap has been a silent miss on any device without the Peter Lowe update file)")
need("if (!f.exists()) return null;   // the missing-file guard" in FE,
     "F2 the guard itself is UNCHANGED (enabling a zero-field-miles path is not a hotfix's work — its own round)")

print("G. THE BEHAVIOUR PINS")
need(CDT.count("@Test") == 5 and "public class CompatDiagTest" in CDT,
     "G1 CompatDiagTest carries 5 laws")
need("presetSwitch_lineRidesBothApplyDoors_parseAndInstantSwap" in CDT
     and "presetSwap_door_missesByName_whileABundledListHasNoFile" in CDT
     and "essentialBlock_safetyNet_namesTheRule_oncePerHost_perBuild" in CDT
     and "explainBlock_namesTheLegForARealListRule_andNullWhenAllowed" in CDT
     and "compatSet_namesTheEssentialHosts_andNeverAnAdHost" in CDT,
     "G2 the five laws: both doors / the named miss / the net / the walker / the set")

print()
if FAILS:
    print("instant_load_probe_beta119: %d FAILURE(S) — tree=%s" % (len(FAILS), TREE))
    sys.exit(1)
print("instant_load_probe_beta119: GREEN — tree=%s (the proof matrix + the "
      "diagnostics + the transparency over beta118's fix)" % TREE)
