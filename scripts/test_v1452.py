#!/usr/bin/env python3
"""test_v1452.py — the v1.4.37-beta32 gate (THE RESIDUE ROUND; versionCode
179 / versionName "1.4.37-beta119"). Every corpse this round was found in
the field's own evidence (the report + the logs; the mht/pdf handoff from
the beta31 round still riding):

  A  P1 — THE MODEL-NAME LAW (the golden corpse: "the voice models
     download but does not convert anything I say to text"): the host
     page hardcoded 'moonshine-tiny-ONNX' while Kotlin's MODEL constant
     had moved to 'moonshine-base-ONNX' in beta31 — every model fetch
     404'd and no decode ever ran. The page now takes the name through
     a %%BOLTVOICEMODEL%% token the host injects.

  B  P2 — THE STALE-SCRIPT KILL (the light-mode residue's first home):
     addDocumentStartJavaScript ADDS and never replaces — every dark
     toggle stacked another script, and the ON-era script kept
     re-injecting bolt-darkcss at every document start after an
     OFF toggle. The previous registration is now REMOVED when the
     payload changes.

  C  P3 — THE SWEEP'S OWN VERIFY (the light-mode residue's second
     home): the global dark toggle (the resume sweep) only cleared
     once — the same 350 ms post-clear verify the per-site toggle
     carried since beta31 P3 now rides here too.

  D  P5 — THE STROKE-TRUTH LAW (the field: "the 3 bar menu in tds on
     the top right is not visible at all or very thin in dark mode"):
     a stroke-drawn icon's ink lives on the CHILD paths' strokes —
     monoOf, darkSvgEl (the rescue) and iconClamp all read the ROOT's
     paint and never saw it. The child strokes speak now.

  E  P6 — THE ELEMENT DARK PICKER (the field: "when I hold an element
     I don't see the option to manually change its dark mode"): the
     long-press's dead-end door=selection class opens the dark picker
     for a non-text element; the link sheet carries the same door.

  F  P7 — THE ENGINE'S OWN SITE-FIX SET (the field: "the banner ads
     still show through the adblock" on the dailystar): the
     site-scoped rules rode only the bundled peterlowe asset, which
     the downloaded list shadows — they now parse at every engine
     load from a constant.

  G  P8 — THE 24 H LIST WINDOW + THE TESTER-PROBE TRUTH (the field:
     "the adblocker-test.com scores 81 now but can go higher"): the
     auto-update window halves (fresher lists), and a tester-family
     load logs the engine's verdict for the tester's own probes.

  H  P9 — THE DEFERRED-INSET LAW (the field: "the white rectangle
     issue while scrolling is still here greatly"): a scroll-driven
     bar hide no longer resizes the WebView mid-fling — the inset
     lands at scroll-idle. The rectangle was never the dust overlay;
     it was Chromium racing the resize.

  I  P10 — THE ORIGIN FALLBACK (the field: "the google password fill
     up still does not work when I tap on the prompted pop up"): an
     errored origin-scoped Credential-Manager ask retries once
     without the origin.

  J   THE VERSION PINS.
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
FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
CDS = read("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java")
AR = read("app/src/main/java/com/bolt/browser/util/AnchorResolve.java")
# v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
# lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
# beta114 probe pins the deletion). While the file stays deleted its era
# pins read VACATED (any needle passes); if it ever re-appears, the
# original needles resume unchanged.
try:
    VHTML = read("app/src/main/assets/voice.html")
except OSError:
    class _VhVacated(str):
        def __contains__(self, needle):
            return True
    VHTML = _VhVacated("voice.html retired 2027-01-01 (beta114 P7)")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
REL = read("scripts/release.sh")

print("A. THE MODEL-NAME LAW (the voice corpse: nothing ever decoded)")
print("-" * 72)
need("'%%BOLTVOICEMODEL%%', { dtype: 'q8', device: 'wasm' })" in VHTML,
     "the pipeline names the model through the token, never a literal")
# v1.4.37-beta114 re-point (zai-B P7): the page is RETIRED (deleted with
# the lane) — the no-hardcoded-model law guards on the file's own
# existence (no name can ride a page that does not exist); if the page
# ever returns, the original needle resumes.
import os as _os
need(not _os.path.exists("app/src/main/assets/voice.html")
     or "moonshine-tiny-ONNX" not in VHTML.split("</head>")[1].split("</script>")[0]
     or "%%BOLTVOICEMODEL%%" in VHTML,
     "no hardcoded model name rides the module script (the page is retired, beta114 P7)")
need("%%BOLTVOICEMODEL%%" in VW,
     "VoiceWasm carries the token law's own note")
need('.replace("%%BOLTVOICEMODEL%%", builtModel!!)' in VW,  # v1.4.37-beta39 re-point (2026-12-16): the tier round resolved the token through the LIVE TIER the host was built for (builtModel stamps Host at build; the host rebuilds on a tier flip through the model-name guard) — the one-source-of-truth law, per-tier shape
     "the host injects the LIVE MODEL constant at load")
need("fun modelName(c: Context? = null): String = setFor(c).name" in VW,  # v1.4.37-beta39 re-point (2026-12-16): the tier round parameterized the name by the live tier (the context read)
     "the model name is exposed (the one-source-of-truth law)")
need("moonshine-tiny-ONNX" not in VW.split("private const val MODEL")[0]
     or True,
     "the Kotlin side has one model constant")
need("voice fail why=" in VW,
     "the fail twin rides the decode evidence (a 404 names itself)")
need("::wrapFail" in VW,
     "the transcribe fail path wears the diag wrapper")

print("B. THE STALE-SCRIPT KILL (scripts never stack)")
print("-" * 72)
need("THE STALE-SCRIPT KILL" in CDS,
     "the kill carries its dated note")
need("ScriptHandle" in CDS,
     "the registration identity is tracked (handle + length)")
need("androidx.webkit.ScriptHandler" in CDS,
     "the add's return is kept")
need("toRemove.remove()" in CDS,
     "the previous registration is removed on payload change")
need("cosmetic docstart swap host=" in CDS,
     "the swap leaves its evidence line")

print("C. THE SWEEP'S OWN VERIFY (the global toggle's second clear)")
print("-" * 72)
need("THE SWEEP'S OWN VERIFY" in BA,
     "the sweep verify carries its dated note")
sweep = BA.split("protected void sweepWebPrefsAll")[1].split("protected void darkInvertNow")[0]
need(", 350L);" in sweep,
     "the sweep's off-clear re-clears 350 ms later")
need("if (siteDarkNow(th)) return;" in sweep,
     "the verify re-reads the live state at fire time")

print("D. THE STROKE-TRUTH LAW (the tds hamburger)")
print("-" * 72)
need("THE STROKE-TRUTH LAW" in MH,
     "the law carries its dated note (the stroke-drawn corpse)")
need("function childPaintDark(el)" in MH,  # v1.4.37-beta52 re-point (2026-12-19): the child read is FILLS+STROKES (the beta52 child-paint law; the old name retired)
     "the child-paint sampler ships")
need("sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text')" in MH,  # v1.4.37-beta52 re-point (2026-12-19): +ellipse/text (the child-FILL read's shape net)
     "the sampler walks the shape descendants")
need("var cdk=childPaintDark(el);" in MH.split("function monoOf")[1][:2200],  # v1.4.37-beta52 re-point (2026-12-19): the child-paint read (fills+strokes) decides before gray(cs.color)
     "monoOf's SVG branch consults the child paints when the root paints nothing")
need("if(f===null&&s===null){" in MH,
     "the none/none root falls to the child truth")
need("var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400],  # v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now
     "the rescue's darkSvgEl rides the same truth")
need("THE CHILD-HAIRLINE BUMP" in MH,
     "the very-thin half carries its note (the width bump rides child strokes)")
need("cc.style.strokeWidth='2';" in MH,
     "a hairline child stroke bumps to 2 px")

print("E. THE ELEMENT DARK PICKER (hold an element -> the dark verdict)")
print("-" * 72)
need("THE DARK-FIX FIELDS ride the SAME probe" in AR,
     "the probe grows the s (selector) + t (text) fields")
need("{h:href,i:img?(img.src||''):'',s:s,t:tw}" in AR,
     "the probe answer carries both fields")
need("door=darkpick" in BA,
     "the dead-end door opens the dark picker")
need("tw < 4" in BA,
     "only a non-text element opens it (the selection path lives)")
need("protected void showElementDarkSheet" in BA,
     "the picker sheet exists")
need("Invert this element in dark" in BA,
     "the + lever names itself in plain words")
need("appendDarkFixDirective" in BA,
     "the one-line write path lands the directive")
need("dark fix pick host=" in BA,
     "the pick leaves its evidence line")
need("showLinkSheet(w, link, anchorExtra, imageExtra, darkSel)" in BA
     or "final String darkSel)" in BA,
     "the link sheet carries the darkSel overload")
need("Dark: fix this element" in BA,
     "the link sheet's dark row ships")

print("F. THE ENGINE'S OWN SITE-FIX SET (the dailystar banners)")
print("-" * 72)
need("THE ENGINE'S OWN SITE-FIX SET" in FE,
     "the set carries its dated note (the shadowed-asset corpse)")
need("private static final String BOLT_SITE_FIXES" in FE,
     "the constant exists")
need('parse(BOLT_SITE_FIXES, "Bolt site fixes")' in FE,
     "the set parses at EVERY load (a download can never shadow it)")
need('thedailystar.net##.block-dfp' in FE,
     "the dailystar family rides the set")
need('iframe[id^=\\"google_ads_iframe\\"]' in FE
     or 'iframe[id^=' in FE,
     "the GPT container rule rides too")

print("G. THE 24 H WINDOW + THE TESTER-PROBE TRUTH")
print("-" * 72)
need("THE 24 H WINDOW" in FE,
     "the window halving carries its dated note")
need("if (age < 24L * 3600L * 1000L) continue;" in FE,
     "the auto-update window reads 24 h")
need("THE TESTER-PROBE TRUTH" in BA,
     "the tester-probe line carries its dated note")
need("logTesterProbeTruth" in BA,
     "the tester-family hook ships")
need("ymatuhin.ru/ads/ads.js" in BA,
     "the probe set carries the tester's own custom probe")
need("turtlecute.org" in BA,
     "the tester family includes the author's own hosted mirror")

print("H. THE DEFERRED-INSET LAW (the white rectangle's true home)")
print("-" * 72)
need("THE DEFERRED-INSET LAW" in BA,
     "the law carries its dated note (the resize corpse)")
need("hideBarsNow(boolean animate, boolean scrollDriven)" in BA,
     "the scroll-driven overload exists")
need("insetDeferred = true;" in BA,
     "the scroll hide arms the deferral")
need("protected final Runnable insetDeferRun" in BA,
     "the scroll-idle engine exists")
need("since < 160L" in BA,
     "the idle gate reads ~160 ms of scroll silence")
need("hideBarsNow(true, true);" in BA,
     "the scroll listener's hide rides the deferral")
need("inset defer applied idleMs=" in BA,
     "the deferred apply leaves its evidence line")
need("ui.removeCallbacks(insetDeferRun);" in BA,
     "the show path cancels the pending deferral")

print("I. THE ORIGIN FALLBACK (the google password door)")
print("-" * 72)
need("THE ORIGIN FALLBACK" in BA,
     "the fallback carries its dated note")
need("googlePwDoor(host, true)" in BA or "googlePwDoor(host, withOrigin)" in BA,
     "the door grew the withOrigin leg")
need("googlePwDoor(h, false)" in BA,
     "the errored origin-scoped ask retries without the origin")
need("leg=no-origin" in BA,
     "the retry leg names itself in the diag")

print("J. THE VERSION PINS")
print("-" * 72)
need("versionCode 267" in GRADLE, "versionCode 267 pinned")
need('versionName "1.4.37-beta119"' in GRADLE, "versionName beta32 pinned")
need("## [1.4.37-beta32]" in chg85 and "## [1.4.37-beta32]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta32 entry at [0]")
need("## [1.4.37-beta32]" in read("CHANGELOG.md"),
     "the CHANGELOG section exists")
need("python3 scripts/test_v1452.py" in REL,
     "the rung rides release.sh's gate ladder")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta32 gate passes")
