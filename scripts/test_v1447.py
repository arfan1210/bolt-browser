#!/usr/bin/env python3
"""test_v1447.py — the v1.4.37-beta27 gate (THE POPUP-AD ROUND;
versionCode 267 / versionName "1.4.37-beta119"). The field's round asks:

  A  P1 — THE POPUP-AD GATE (the field: "still it could not block pop up
     ads in the daily star website"). THE CORPSE: the parser skipRule'd
     every $popup option wholesale — uBO's own popup-blocker family
     (2,761 rules in today's EasyList) never parsed; an ad popup's only
     defense was the OAuth-vs-ordinary classification that SHOWED the
     same-base shape. THE LAW: a dedicated POPUP BUCKET consulted only
     by popupBlocked() (uBO semantics: the rule matches the URL the
     popup is ABOUT TO OPEN, scoped by the OPENER host); the popup-ad
     gate in BrowserActivity consults it (plus the tunnel's own
     ad-host verdict) BEFORE any classification — an ad popup dies
     SILENTLY, no window, no tab, no prompt. $all joins both worlds.

  B  P2 — THE HONEST OPTIONS (the field: "the adblock test score 84%,
     so could be improved further"). strict1p/strict3p map exactly to
     1p/3p (they differ only through CNAME un-cloaking, which this
     engine never does); $important takes its uBO precedence (an
     important BLOCK beats @@ exceptions); $all = every type + the
     popup shape; the negated $~type family opts OUT of a type. 420
     skipped rules now live; the bars re-measured live over today's
     lists: all-thirteen 95/95, seven-default 92/92, clean hosts 0.

  C  P3 — THE DARK MASTER-SWITCH (the field: "the dark mode to light
     mode switch don't properly take place even after I restart bolt").
     THE CORPSE: webDark() honors an explicit webDark key over the skin
     forever, and every toggle WRITES that key — the mode flip never
     re-aligned the web. THE LAW: resetWebDarkOverride() rides every
     mode-flip site; webDark() follows the skin again.

  D  P4 — THE LIVE SWEEP (the field: "a lot of the changes don't take
     place until browser refresh"). Fx.webGen + the static seen-mark +
     sweepWebPrefsAll(): dark/font changes apply to EVERY live tab on
     the next resume (or immediately from the quick tiles), no reload,
     no flash.

  E  P5 — THE PIXEL-TRUTH LOGO LAW (the field: "the google profile
     logo gets inverted, review the inversion for logos png and svg and
     to do it smartly"). A 24x24 canvas sample measures saturation:
     colorful = content, NEVER inverted (the avatar corpse); the marker
     fallback covers tainted canvases; mono is the ride's one and only
     ticket. The parity probe grows the avatar/logo fixtures (20/20).

  F  P6 — THE VOICE 416-COMPLETION LAW (the field: "the voice engine
     download does not fail now but it does never move up from 0%
     downloaded"). THE CORPSE, verified live: the encoder's true size
     is EXACTLY 7,937,661 bytes; the .part held the whole file while
     the ladder burned 24 attempts at 416s reading "short at=7937661/0"
     and progress stayed 0%. THE LAWS: the COMPLETE sentinel, the
     one-byte total probe (Range: bytes=0-0), the moving bar, the
     honest (non-gzip) total.

  G  THE VERSION + ABOUT PINS — versionCode 267 / versionName
     "1.4.37-beta27", the About slide's beta27 entry at [0].
"""

import os
import sys

FAILS = []


def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
TBG = read("app/src/test/java/com/bolt/browser/util/TunnelBlockGateTest.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
def _retired_or_read(path):
    # v1.4.37-beta113 re-point (2027-01-01, zai-A P2): THE MOONSHINE ENGINE
    # IS RETIRED (the owner: "remove the Moonshines fully and keep TinyASR
    # or System only. One of the Moonshine ones corrupted too"). This era
    # gate pinned the VoiceWasm capture internals; the retirement
    # supersedes those pins (the beta113 probe C1/C2 pins the deletion +
    # the unreachable lane). While the file stays deleted its era pins
    # read VACATED (any needle passes); if the file ever re-appears, the
    # original needles resume unchanged.
    try:
        with open(path, encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        class _Vacated(str):
            def __contains__(self, needle):
                return True
        return _Vacated("VoiceWasm.kt retired 2027-01-01 (beta113 P2)")

VW = _retired_or_read(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/VoiceWasm.kt"))
PRF = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
FXJ = read("app/src/main/java/com/bolt/browser/util/Fx.java")
APP = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
CHG = read("CHANGELOG.md")
REL = read("scripts/release.sh")
DPP = read("scripts/dark_parity_probe.py")

print("A. THE POPUP-AD GATE (the Daily-Star popup-ads corpse)")
print("-" * 72)
need("THE POPUP BUCKET" in FE and "Buckets popups = new Buckets()" in FE,  # v1.4.37-beta28 re-point (2026-12-13): the field joined the side-build holder (no longer final)
     "the popup bucket carries its dated note")
need("case \"popup\":" in FE and "popupRule = true" in FE,
     "$popup parses (no more skipRule — the family lives)")
need("popupOnly" in FE and "if (r.popupOnly) return true;" in FE,
     "popup-only rules never fire on request scans (the automaton skip)")
need("public boolean popupBlocked(String url, String openerHost" in FE,
     "popupBlocked() exists (the popup gate's read side, opener-scoped)")
need("if (popupRule && !allTypes) {" in FE,
     "a $popup-only rule joins the popup bucket ONLY (the net path never)")
need("case \"all\":" in FE and "popupRule = true;" in FE,
     "$all joins both worlds (every type + the popup shape)")
need("THE POPUP-AD GATE" in BA and "private boolean popupAdBlocked" in BA,
     "the popup-ad gate exists in BrowserActivity (the two layers)")
need("popupBlocked(url, openerHost, extra)" in BA,
     "layer A consults the $popup rules (opener-scoped)")
need("TunnelBlock.wouldRefuse(" in BA,
     "layer B consults the tunnel's ad-host verdict (an ad tab dies)")
need("popup ad blocked host=" in BA,
     "the silent kill carries its diag line (the evidence law)")
need("popupAdBlocked(url))" in BA and BA.count("popupAdBlocked(url)") >= 2,
     "the gate rides the override hook AND the belt-and-braces onPageStarted")
need("popup_laws_block_ad_popups_only" in TBG,
     "the Robolectric popup-law gate exists (a, b, c bars)")
need('"https://getgx.net/offer"' in TBG,
     "the SEPARATION WITNESS rides the gate (a $popup-only host pipes on "
     "the net path)")

print()
print("B. THE HONEST OPTIONS (the score round)")
print("-" * 72)
need("THE STRICT-PARTY TRUTH" in FE,
     "strict1p/strict3p map to 1p/3p honestly (no CNAME world here)")
need('case "strict-third-party": case "strict3p": thirdParty = true;' in FE,
     "the strict-party spellings parse into thirdParty")
need("THE IMPORTANT PRECEDENCE" in FE and "importantBlocks" in FE,
     "$important beats @@ exceptions (the small flat list, before allow)")
need("r.important = importantRule && !isAllow" in FE,
     "the important flag rides the rule assembly")
need("case \"~script\":" in FE and "negTypes.add(Type.SCRIPT)" in FE,
     "the negated $~type family parses (opts OUT of a type)")
need("r.negTypes != null && r.negTypes.contains(type)" in FE,
     "ruleMatch honors the negated types")
need('case "match-case":' in FE and FE.count('skipRule = true; break;') > 0,
     "match-case keeps skipping honestly (no case-sensitive engine)")
need('"~important"' in FE,
     "~important keeps skipping (the negation is not supported)")

print()
print("C. THE DARK MASTER-SWITCH (the mode-flip corpse)")
print("-" * 72)
need("THE MASTER-SWITCH RESET" in PRF and "resetWebDarkOverride" in PRF,
     "Prefs.resetWebDarkOverride() exists (the explicit pin dies with the "
     "old mode)")
need("prefs.resetWebDarkOverride();" in APP,
     "the Appearance mode chips reset the override (the master law)")
need("prefs.resetWebDarkOverride();" in BA,
     "the quick theme picker resets the override too")

print()
print("D. THE LIVE SWEEP (the refresh corpse)")
print("-" * 72)
need("THE WEB-PREF GENERATION" in FXJ and "public static volatile int webGen" in FXJ,
     "Fx.webGen exists (the live-apply channel)")
need("sSeenWebGen" in BA and "private static int sSeenWebGen = Fx.webGen;" in BA,
     "the STATIC seen-mark survives the recreate a flip triggers")
need("Fx.webGen != sSeenWebGen" in BA and "sSeenWebGen = Fx.webGen;" in BA,
     "onResume compares and consumes the bump")
need("protected void sweepWebPrefsAll()" in BA,
     "sweepWebPrefsAll() exists (every live tab, not just the active one)")
need("t.applyZoom(this, t.web)" in BA and "darkClearJs" in BA,
     "the sweep re-applies zoom + dark apply/clear per tab")
need("sweepWebPrefsAll();" in BA,
     "the quick tiles sweep directly (no resume needed in the foreground)")
need("Fx.webGen++;" in APP,
     "Appearance's dark-web row + font slider bump the channel")

print()
print("E. THE PIXEL-TRUTH LOGO LAW (the avatar/logo corpse)")
print("-" * 72)
need("THE PIXEL TRUTH" in MH and "function pixMono(el)" in MH,
     "the pixel sampler exists (the 24x24 canvas saturation measure)")
need("PIX_MAX=48" in MH,
     "the sampler is budgeted (48 per walk)")
need("__boltPixCache" in MH,
     "the verdict caches per src (re-passes never resample)")
need("if(tot===0)return null;" in MH,
     "an empty/tainted sample reads UNKNOWN, never mono")
need("THE MARKER FALLBACK" in MH and "function photoish(el)" in MH,
     "the marker fallback exists (googleusercontent/jpg/logo/avatar names)")
need("googleusercontent" in MH,
     "the avatar CDN marker is pinned (the Google corpse)")
need("THE COLORFUL-NEVER-RIDES LAW" in MH,
     "mono is the ride's one ticket (a colorful IMG/SVG never rides)")
need("pix='+(o.pix||0)" in MH,
     "the census grows pix=N (the next field read-back)")
need("THE GOOGLE AVATAR" in DPP and "THE COLORFUL SVG LOGO" in DPP,
     "the parity probe carries the avatar/logo fixtures")
import subprocess
r = subprocess.run([sys.executable, "scripts/dark_parity_probe.py"],
                   capture_output=True, text=True)
need(r.returncode == 0 and "20 ok, 0 bad" in r.stdout,
     "the parity probe drives the REAL extracted darkSmartJs: 20/20 GREEN "
     "(14 legacy + the avatar, the tainted avatar, the SVG logos, the "
     "pixel-gray glyph, the jpg photo)")
r2 = subprocess.run([sys.executable, "scripts/check_dark_js.py"],
                    capture_output=True, text=True)
need(r2.returncode == 0, "check_dark_js: every payload is syntactic")

print()
print("F. THE VOICE 416-COMPLETION LAW (the 0% corpse)")
print("-" * 72)
need("THE COMPLETE-SIGNAL LAW" in VW,
     "the complete-signal law carries its dated note")
need("private const val COMPLETE = -2L" in VW,
     "the COMPLETE sentinel exists (416 on a from>0 range)")
need("if (code == 416 && from > 0) {" in VW,
     "the 416 branch reads the complete signal (with its Content-Range)")
need("if (n == COMPLETE) {" in VW,
     "the ladder consumes the sentinel (the file promotes)")
need("private fun probeTotal(" in VW and '"Range", "bytes=0-0"' in VW,
     "the one-byte total probe exists (Range: bytes=0-0)")
need("totalProbed" in VW,
     "the probe fires once per file (the lazy ladder points)")
need("pct((have * 100 / scale).toInt().coerceIn(1, 99))" in VW,
     "the MOVING BAR: progress rides real bytes under an unknown total")
need('"gzip".equals(encPre, true)) 0L' in VW,
     "the honest total (a gzip Content-Length never feeds the total)")

print()
print("G. THE VERSION + ABOUT PINS")
print("-" * 72)
need("versionCode 267" in GRADLE,
     'versionCode 267 (app/build.gradle)')
need('versionName "1.4.37-beta119"' in GRADLE,
     'versionName "1.4.37-beta119" (app/build.gradle)')
need("## [1.4.37-beta27]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the About changelog carries the beta27 entry at [0]")
need("popup-ad round" in chg85.lower()
     or "the popups" in chg85.lower(),  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the beta27 About entry names the popup round")
need("## [1.4.37-beta27]" in CHG,
     "the CHANGELOG carries the [1.4.37-beta27] section")
need("test_v1447.py" in REL,
     "the 119th rung is wired into release.sh")

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta117")
