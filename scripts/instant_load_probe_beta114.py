#!/usr/bin/env python3
"""instant_load_probe_beta117.py — v1.4.37-beta114 (THE VOICE-OVERLAY
FINISH + SIZE-DIET ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the published beta113 tree (06318462: the
selector's coral pill sat on the SYSTEM half while TinyASR was the
working engine — and one System tap stuck it there forever, the
engine choice never persisted; the sys-fail fall showed a stale
Download state over a ready model; the voice sheet was a near-full-
screen slab with its controls in the wrong places; the Done button
carried no Download lane of its own; the live-transcript binding had
no pin) — GREEN on the fixed tree.

Section A is the PUBLISH GATE: RED until zai-B's version ceremony (the
versionCode/name bump + the CHANGELOG entry + the test_v1535 rung) —
that is by design; every other section is GREEN on the round's tree.
Sections G/H/I carry zai-B's lanes (P6 storage, P7 APK, the
hold-elements toggle) — the needles land with each fix; the probe
grows with the round, every law lands WITH its needles. An optional
tree path argument runs it against another checkout (used for the
RED proof on the beta113 head)."""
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


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
VOST = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
AA = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
HDT = rd("app/src/test/java/com/bolt/browser/ui/HoldDarkFixTest.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
PF = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
RELEASE = rd("scripts/release.sh")

print("A. THE PUBLISH GATE (zai-B's version ceremony — RED until then, by design)")
need("versionCode 264" in GRADLE and 'versionName "1.4.37-beta117"' in GRADLE,
     "A1 versionCode 264 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta114 entry")
need("test_v1535" in RELEASE and os.path.exists(os.path.join(
        TREE, "scripts/test_v1535.py")),
     "A3 the new rung test_v1535.py exists and is wired into release.sh")

print("B. P1 THE SELECTOR SINGLE-ACTIVE (owner a)")
need("positionCoralPill(TinyAsr.isActive(a))" in VS,
     "B1 the pill follows the ACTUAL active engine (the inverted argument fixed)")
need("voice selector active=" in VS,
     "B2 the selector's own diag line (active=tinyasr|system)")
need("if (TinyAsr.isActive(a)) TinyAsr.setActive(a, false)" in VS,
     "B3 the System choice PERSISTS (the pill can never get stuck)")
need("if (TinyAsr.ready(a)) startTiny() else showTinyDownloadState()" in VS,
     "B4 the sys-fail fall honors the model (no stale Download over a ready engine)")
need("selectorPill_singleActive_followsTheActualEngine" in VOST,
     "B5 the single-active law is test-pinned")

print("C. P2 THE COMPACT GLASS OVERLAY (owner c)")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the beta115 geometry —
# the square-ish CENTERED card (full-ish width, glass over blur, dim 0.32).
need("lp.width = a.resources.displayMetrics.widthPixels - Fx.dp(a, 28)" in VS
     and "Gravity.CENTER_HORIZONTAL or Gravity.CENTER_VERTICAL" in VS,
     "C1 the window is the square-ish centered card (beta115: screen-28dp, centered)")
need("setDimAmount(0.32f)" in VS,
     "C2 the light dim — the page stays visible behind the sheet (beta115: 0.32)")
need("setCanceledOnTouchOutside(true)" in VS,
     "C3 the tap-outside dismissal (the backdrop is the cancel affordance)")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the beta115 geometry —
# the square-ish CENTERED card (full-ish width, glass over blur, dim 0.32).
need("0x9E1D1E23" in VS and "glassBackdrop()" in VS and "StackBlur.blur" in VS,
     "C4 the glass surface (beta115: the fill at ~62% over the blurred backdrop)")

print("D. P3 THE THEME DONE/DOWNLOAD BUTTON (owner b,g)")
need("private fun filledPill(" in VS and 'filledPill("Done")' in VS,
     "D1 Done/Download is the theme-coloured filled pill")
need('"Download " + TinyAsr.totalLabel()' in VS
     and "TinyAsr.downloadBlocking(a)" in VS,
     "D2 the download runs INLINE in the sheet (no settings jump, progress in-sheet)")

print("E. P4 THE LIVE TRANSCRIPT (owner h)")
need('"voice live update words="' in VS,
     "E1 the live-line diag (counts only — the privacy law)")
need("liveTranscript_rendersEveryStreamingEvent_asItArrives" in VOST,
     "E2 the binding is a pinned law (partials render while speaking)")

print("F. P5 THE REFLOW + THE SONG VERDICT (owner d,e,f)")
need("bar.addView(song" in VS and "bar.addView(clear, clp)" in VS,
     "F1 the action row [Song][Clear][Done/Download] rides BELOW the transcript")
need('"voice song action=route"' in VS,
     "F2 the Song verdict's diag (wired: the YT-Music leg, not a showpiece)")
need("Transcribing speech in real-time · Tap text to edit" in VS,
     "F3 the folded footer (the card's middle is the live preview)")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need('tinyLabel.text = "TinyASR"' in VS and 'sysLabel.text = "System"' in VS,
     "F4 exactly TWO selector options (no excess chips — short beta115 labels)")

print("G. P6 THE STORAGE DIET (owner i, zai-B)")
need("SOFT = 12L * 1024 * 1024" in CG and "HARD = 20L * 1024 * 1024" in CG,
     "G1 the renderer-cache diet: SOFT 24->12, HARD 32->20 (dated)")
need("EVICT_TO_DEFAULT_MB = 42L" in CG and 'l("storageEvictMb", 42L)' in PF,
     "G2 THE OWNER'S TOTAL LAW: the budget 64->42 (App ~6.5 + Data <=42 + cache ~0.5 < 50)")
# v1.4.37-beta117 re-point (2027-01-01, zai-2 P4.2): the owner's (e) order —
# dormant profiles' cache legs drop toward <=1.5 MB TOTAL (4 -> 1 MB each;
# the newest page stays warm, the rest re-fetches — storage, not feel).
need("TRIM_KEEP = 1L * 1024 * 1024" in CG,
     "G3 dormant profiles keep their newest 1 MB each (4 -> 1, the beta117 diet)")
need('afterSnap.data - keptFloor > evictTo' in CG
     and 'afterSnap.cat["voiceModels"] ?: 0L' in CG,
     "G4 THE MODEL-AWARE ESCALATION SKIP: the deliberate voiceModels keep never thrashes the session")
need('" keep=voiceModels"' in CG and '" remainder=kept' in CG
     and 'ladder=snaps:' in CG,
     "G5 the honest diag names the keep + the kept-remainder marker "
     "(beta116 P1 re-point, dated: the beta114 skip=1 marker retired — "
     "the data-axis convergence ladder replaced the skip; a kept [U] "
     "class protects only itself, the diag names remainder=kept)")
need("WARN_ABOVE_MB = 32L" in CG and "biggest(afterSnap)" in CG,
     "G6 the preserves: the warning still rides 32 above; the toast door names the biggest class")
need("keepModels" in TA,
     "G7 the close-Bolt evict keep-toggle survives (default OFF)")

print("H. P7 THE APK SIZE DIET (owner j, zai-B)")
import os as _os
need(not _os.path.exists(os.path.join(TREE,
        "app/src/main/assets/voice.html")),
     "H1 the retired wasm HOST PAGE is stripped (13,082 B — orphaned by the beta113 P2 engine deletion)")
need("voice.html" not in VS and "BOLTVOICEMODEL" not in VS,
     "H2 no code reference survives (the lane's own page died with the lane)")
need("resConfigs 'en'" in GRADLE,
     "H3 THE ENGLISH-ONLY RES CONFIG (the UI never shipped a second language; the AndroidX locale tables go)")
need("minifyEnabled true" in GRADLE and "shrinkResources true" in GRADLE,
     "H4 R8 full mode + resource shrinking verified ON (the v1.3.41 law)")
need(all(_os.path.exists(os.path.join(TREE, p)) for p in (
        "app/src/main/assets/webauthn_compat.js",
        "app/src/main/assets/scr_ocr.html",
        "app/src/main/assets/filters/peterlowe.txt",
        "app/src/main/assets/fonts")),
     "H5 the strip removed ONLY the orphan — the passkey/OCR/filter/font assets survive")
need("retired 2027-01-01 (beta114 P7)" in open(os.path.join(TREE,
        "scripts/test_v1455.py"), encoding="utf8", errors="replace").read(),
     "H6 the era gates read the retirement VACATED (the beta113 _retired_or_read law)")

print("I. THE HOLD-ELEMENTS TOGGLE (the owner's additional task, zai-B)")
need('if (darkHoldEligible && prefs.b("darkFixHold", false))' in BA,
     "I1 the bare-element hold door is OPT-IN (darkFixHold, default OFF)")
need('if (darkSel != null && !darkSel.trim().isEmpty()\n                        && prefs.b("darkFixHold", false))' in BA,
     "I2 the link sheet's dark row obeys the SAME toggle")
need('(darkHoldEligible\n                                                        ? "hold-off" : "no-anchor")' in BA,
     "I3 the refusal diag names reason=hold-off (the honest door=selection)")
need('rowWithSwitch("Hold for dark fixes"' in AA
     and 'prefs.b("darkFixHold", false)' in AA,
     "I4 the Appearance Dark-web section carries the toggle (default OFF)")
need('"Hold for dark fixes"' in SHA
     and '82 since' in SHA,
     "I5 the shared settings index carries the entry (81 -> 82, dated)")
need("holdForDarkFixes_defaultOff_theAppearanceRowBindsAndWrites" in HDT
     and "theSharedIndexCarriesTheHoldEntry" in HDT,
     "I6 HoldDarkFixTest pins the default-off law + the index entry")

print()
if FAILS:
    print("RED %d — the beta114 laws are absent (pristine beta113 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta114 probe passes on this tree")
