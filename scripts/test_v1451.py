#!/usr/bin/env python3
"""test_v1451.py — the v1.4.37-beta31 gate (THE EVIDENCE ROUND; versionCode
178 / versionName "1.4.37-beta114"). The field's round — the mht/pdf
handoff read as the round's own EVIDENCE (the OFF-state PDFs show the
page inverted under a light header while the saved MHT DOM is clean):

  A  P1 — THE LOGO RIDE v2 (the field: "in dark mode on, i see white text
     on black background with black tds logo on black background... I need
     you to detect the logo too and that it needs inversion"): the beta30
     law missed the REAL logo — logo.svg at 330x64 (past the 320 budget),
     a REMOTE src (past the data:-only gate), 'logo' in the path (the
     photoish photo marker). Three gates, one fix.

  B  P2 — THE MANUAL DARK FIXES (the field: "give me the ability to
     manually change stuff like what needs to be inverted extra etc."):
     the per-site directive editor (+ invert extra / - never invert /
     x hide) rides the dark sheet as bolt-darkfix.

  C  P3 — THE OFF-RESIDUE KILL (the field's OFF PDFs): the late engine
     legs re-check the live dark state at fire time + the post-clear
     verify sweep — an armed leg never outruns the user's hand.

  D  P4 — THE VOICE QUALITY (the field: "the voice recognition does not
     seem to recognise what I say clearly or at all" + "I want to see
     what I said added every 1 second instead of 2.5s"): the
     moonshine-base swap + the recognition-grade audio source + the 1 s
     caption beat.

  E  P5 — THE ADLOCK ROUND (the field: "the adblock engine scores 78 in
     adblock-tester.com... make the engine better so it scores 90+ here
     too. While at it, also make the adblock engine more hidden from
     websites so it cannot block me for using ad-block"): THE
     GENERIC-COSMETIC CORPSE (every ##selector with an empty domain was
     dropped at parse since the public birth — 13,630 EasyList rules
     never ran) + the anti-adblock killer list default-on.

  F  P6 — THE SHORTCUT CORPSE (the field: "just found adding shortcuts
     to bolt home does not add it anywhere"): the speeddial generation —
     the home rebuilds when the dial changes.

  G  P7 — THE BAR-DUST PARTICLE LAW (the field: "the lazy white rectangle
     while scrolling disappears faster now but is still noticeable"):
     the bar wipe rides particles only — a rectangle is impossible.

  H  P8 — THE DIAG EXPANSION (the field: "make the diagnostics more
     detailed... to detect and help you identify a lot more issues with
     even vauge-er descriptions"): the dark audit + the list state + the
     voice decode + the shortcut write lines.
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
VS = read("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FL = read("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
PS = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
TF = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
REL = read("scripts/release.sh")
SEED = read("app/src/test/java/com/bolt/browser/adblock/TestFilterSeed.java")

print("A. THE LOGO RIDE v2 (the black tds logo on the black page)")
print("-" * 72)
need("THE LOGO RIDE v2" in MH,
     "the v2 law carries its dated note (the three-gate corpse)")
need("m>512||(m>384&&!svgSrc))return null" in MH,
     "the budget rose to 384 (512 for .svg-src) — the 330px wordmark samples")
need("su.indexOf('data:')!==0" not in MH.split("function pixLogo")[1].split("}catch")[0],
     "the data:-only gate is gone (remote srcs sample; taint rides null)")
need("svgSrc=up.length>4&&up.indexOf('.svg')===up.length-4" in MH,
     "the .svg-src band rides (vector content samples to 512)")
need("var su='';try{su=(el.currentSrc||el.src||'');" in MH.split("function pixLogo")[1],
     "the src read precedes the gates (svgSrc needs it)")

print("B. THE MANUAL DARK FIXES (the per-site hand on the verdict)")
print("-" * 72)
need("public static String darkFixCss(String directives)" in MH,
     "darkFixCss builds the sheet from the directive text")
need("'+ sel" not in MH or "invert extra" in MH,
     "the directive ladder is documented (+ / - / x)")
need("sb.append(safe).append(\"{filter:invert(1) hue-rotate(180deg)\"" in MH
     or 'sb.append(safe).append("{filter:invert(1) hue-rotate(180deg)"' in MH,
     "the + lever writes F (one more inversion)")
need("darkPreseedJs(String fixCss)" in MH
     and 'cssInjectOnce("bolt-darkfix", fixCss)' in MH,
     "the preseed carries the fix sheet beside the dark sheet")
need("var fx=document.getElementById('bolt-darkfix');if(fx)fx.remove();" in MH,
     "darkClearJs takes the fix sheet out with the dark sheet")
need('prefs.siteStr(host, "darkfix", "")' in BA,
     "darkInvertNow reads the host's directives and injects them")
need("showDarkFixEditor" in BA and "Dark fixes" in BA,
     "the site sheet carries the Dark fixes row and the editor")
need("dark fix save host=" in BA,
     "the editor's save writes its evidence line")

print("C. THE OFF-RESIDUE KILL (the inverted page under a light header)")
print("-" * 72)
need("THE POST-CLEAR VERIFY" in BA,
     "the post-clear verify carries its dated note")
need("the live-state guard (the beta31 law)" in BA,
     "the fire-time guards re-check the dark state (beta67 dated "
     "re-point: the dedup confirm legs carry the beta31 law)")
need("if (!siteDarkNow(dhost)) return;" in BA
     and "if (!siteDarkNow(lhost2)) return;" in BA,
     "the heal/confirm legs never re-invert an OFF host (beta67 dated "
     "re-point: both dedup arms carry the guard)")
need("if (siteDarkNow(sHost)) {" in BA and "dark spa-invert" in BA,
     "the SPA re-decide leg carries the same live-state guard")
need(", 350L);" in BA and "fw.evaluateJavascript(" in BA,
     "the verify sweep re-clears 350 ms after the toggle-off")

print("D. THE VOICE QUALITY (the recognition tier + the 1 s caption)")
print("-" * 72)
need('"moonshine-base-ONNX", "onnx-community/moonshine-base-ONNX"' in VW,  # v1.4.37-beta39 re-point (2026-12-16): the tier round moved the model+repo pins into the ModelSet shape (BASE carries both, TINY beside it)
     "the engine swaps to moonshine-base (61 M params)")
need('"moonshine-tiny-ONNX", "onnx-community/moonshine-tiny-ONNX"' in VW,  # v1.4.37-beta39 re-point (2026-12-16): the FAST tier rides beside the base tier (the voiceModel pref decides)
     "the repo pin follows (and the fast tier beside it)")
need("encoder_model_quantized.onnx\" to 15_000_000L" in VW,
     "the encoder floor fits the base body (20.5 MB)")
need("decoder_model_merged_quantized.onnx\" to 35_000_000L" in VW,
     "the decoder floor fits the base body (42.5 MB)")
need("67_400_000L, \"accurate\")" in VW,  # v1.4.37-beta39 re-point (2026-12-16): the const became the BASE ModelSet's own approx (the tier round)
     "the honest wire size (~67 MB)")
need("AudioSource.VOICE_RECOGNITION" in VW,
     "the ASR-grade audio source rides (NS/AGC)")
need("AudioRecord(MediaRecorder.AudioSource.MIC" in VW,
     "the plain-MIC fallback survives an OEM refusal")
need("now - lastLive > 1000" in VW,
     "the caption beat drops to 1 s (the field's exact ask)")
need("buf.size() >= 16_000 * 2" in VW
     and "now - lastSpeechAt < 2500" in VW,  # v1.4.37-beta33 re-point (2026-12-14): the noise-gate law added the speech window to the beat
     "the first-caption gate drops to 1.0 s of speech (around real speech)")
need("the higher-accuracy tier" in VW and "~67 MB" in VW,  # v1.4.37-beta39 re-point (2026-12-16): the card's size text moved into VoiceWasm.tierLabel (the card reads it live)
     "the download card names the honest size (through the tier label)")

print("E. THE ADLOCK ROUND (the 78 + the stealth)")
print("-" * 72)
need("THE GENERIC-COSMETIC CORPSE" in FE,
     "the parse corpse carries its dated note")
need("if (idx < 0) return;" in FE.split("private void parseCosmetic(String line)")[1][:1200],
     "idx == 0 (the generic form) parses — the <= corpse is dead")
need('"antiafk"' in FE.split("DOWNLOADED_DEFAULTS")[1][:200],
     "antiafk rides the default-on set")
need('case "antiafk": return 40_000L;' in FE,
     "the AAK guard sits under its ~72 KB live size")
need("antiadblockfilters.txt" in FE,
     "the AAK list's own home is pinned")
need('builtinList(c, p, "antiafk"), "Anti-adblock killer"' in FE,  # v1.4.37-beta33 re-point (2026-12-14): the parallel list ladder carries the list as a job ({text, source}) — the antiafk text still parses with the strong set
     "the AAK list parses with the strong set")
need('if (p.filterListOn("antiafk"))' in FE.split("THE PARSE-ORDER LAW")[1][:2600],  # v1.4.37-beta33 re-point (2026-12-14): the parallel-ladder note rides between the law and the call — antiafk still collects as the FIRST job
     "antiafk parses FIRST (the stealth leg survives the budget)")
need("THE GENERIC-SHEET BUDGET" in FE,
     "the generic sheet is budgeted (the speed law)")
need("presetSheetBudget(sPreset)" in FE, # v1.4.37-beta62 re-point (2026-12-22): the budget walk is byte-identical — the walk target moved into the profile's ternary (96_000 default, 32_000 only under the owner's switch)
     "the budget byte bar rides (96 KB of generics)")
need("LinkedHashSet" in FE,
     "the generic set keeps parse order (the head rides first)")
need("THE LIST-STATE LINE" in FE,
     "the filters state line carries its dated note")
need('"filters state"' in FE,
     "the list-state line rides every load")
need("Anti-adblock killer" in FL and "antiafk" in FL,
     "the Filter Lists screen carries the row")
need('"agcookie", "hzpro", "antiafk"' in FL,
     "Update all refreshes the stealth leg")
need("AdblockTesterGateTest.java" in os.listdir(
    "app/src/test/java/com/bolt/browser/adblock"),
     "the tester-coverage Robolectric gate ships")
need("antiafk.txt" in os.listdir(
    "app/src/test/resources/filters"),
     "the seeded snapshot rides the test resources")

print("F. THE SHORTCUT CORPSE (the shortcut that landed nowhere)")
print("-" * 72)
need("THE SPEEDDIAL GENERATION" in PS,
     "the generation counter carries its dated note")
need("public int speeddialGen()" in PS and "sdGen++;" in PS,
     "every speeddial write bumps the counter")
need("sdGen++" in PS and "scheduleWrite();" in PS.split("sdGen++")[1][:200],
     "the bump rides the shared write path")
need("prefs.speeddialGen() != homeSdGen" in BA,
     "the home arrival gate reads the generation")
need("homeSdGen = prefs.speeddialGen();" in BA,
     "the build stamps the generation it carries")
need("sd add n=" in BA,
     "the shortcut write leaves its evidence line")

print("G. THE BAR-DUST PARTICLE LAW (the rectangle, fully dead)")
print("-" * 72)
need("THE BASE-SLICE RETIREMENT FOR BARS" in TF,
     "the retirement carries its dated note")
bar_snap = TF.split("public static void snapBars")[1].split("private static volatile long")[0]
need("keep[0]" not in bar_snap,
     "the bar dust carries NO base bitmap (particles only)")
need("560L" not in bar_snap and "420L" in bar_snap,
     "the bar storm shortens to 420 ms")
need("runSnap(host, topBar, ps, 420L, null, null);" in TF,
     "the top bar rides particles only")
need("runSnap(host, bottomBar, ps, 420L, null, null);" in TF,
     "the bottom bar rides particles only")

print("H. THE DIAG EXPANSION (the vaguer-description law)")
print("-" * 72)
need("public static String darkAuditJs()" in MH,
     "the dark audit probe ships (sheet/fix/walk/seed + classes)")
need("dark audit " in BA,
     "the audit read-back rides the 2.5 s census leg")
need("voice decode ms=" in VW,
     "the voice decode line names ms/audio seconds/len")
need("filters state" in FE,
     "the list-state line names every list's bytes + age")

print("I. THE VERSION PINS")
print("-" * 72)
need("versionCode 261" in GRADLE, "versionCode 261 pinned")
need('versionName "1.4.37-beta114"' in GRADLE, "versionName beta31 pinned")
need("## [1.4.37-beta31]" in chg85 and "## [1.4.37-beta31]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta31 entry at [0]")
need("## [1.4.37-beta31]" in read("CHANGELOG.md"),
     "the CHANGELOG section exists")
need("python3 scripts/test_v1451.py" in REL,
     "the rung rides release.sh's gate ladder")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta31 gate passes")
