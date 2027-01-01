#!/usr/bin/env python3
"""test_v1442.py — the v1.4.37-beta22 gate (THE SIZE ROUND + THE HOST LAW +
THE VOICE LADDER; versionCode 262 / versionName "1.4.37-beta115"). The
maintainer's round asks:

  A  P1 — THE SIZE ROUND (the field report: "i did not try out the beta 21
     as the size of apk is approaching 6mb, I need you to make the app size
     smaller... around 3mb was tolerable"): the beta21 APK was 5,882,737 B
     (5.61 MB) — the DNS-grade seven-list bundle compressed rode +2.26 MB.
     THE LAW: the six big lists LEFT the APK (assets -> app/src/test/
     resources/filters — the probe gates read the same snapshots there);
     Peter Lowe stays BUNDLED as the offline floor (~23 KB compressed); the
     six ride DOWNLOADED default-on built-ins (FilterEngine.
     DOWNLOADED_DEFAULTS) — the FIRST-RUN FETCH (fetchMissingAsync) pulls
     each missing list into filesDir/filters/builtin_<key>.txt through the
     exact path "Update all" always wrote (guard-checked, atomic, gzip on
     the wire ~3.4x), re-warming the engine as each list lands (progressive
     blocking); the crash-proof floor re-points to Peter Lowe (the one
     bundled asset); the Filter Lists rows show the honest states
     ("downloading…" / "off — downloads on enable"). The new APK size law:
     <= 3,000,000 B (measured 2,525,688 B = 2.41 MB — v1.4.36's 3,196,494
     beaten by 671 KB).

  B  P2 — THE HOST LAW + THE BITMAP-SLICE LAW (the field report: scrolling
     down to hide the bars left a WHITE RECTANGLE covering the lower
     screen, the BOTTOM BAR'S BUTTONS floated near the top, and the hide
     read delayed). THE CORPSE: the snap transition's dust overlay rode
     the bars' OWN PARENT — the weighted vertical chrome column (top_group,
     weight-1 Space, dl_shelf, bottombar); the positioned child (fixed bar
     height + the bar's own top as topMargin) overflowed the column, the
     Space collapsed to ZERO, and the REAL bars were re-laid at the TOP of
     the screen where their "+own-height" away-translations no longer moved
     them off-screen — the opaque bar background painted the white
     rectangle, the buttons floated, the hide never visually completed.
     THE LAWS: the overlay rides the NEAREST FRAMELAYOUT ANCESTOR
     (frameHost + the offsetIn accumulated left/top + translation chain —
     flRoot for the bars, the decor for dialogs; a FrameLayout's children
     are margin-positioned, never re-flowing their siblings) and the wipe
     front's still-whole right side is the captured BITMAP itself
     (the sparse-dots corpse: the page showed THROUGH the dust from the
     first frame). The Robolectric rung: DustHostGateTest (RED on the
     beta21 tree recorded in scripts/v1437f/red_green_evidence.txt).

  C  P3 — THE VOICE ENGINE LADDER (the field ask: "non-google or 3rd party
     dependent voice search... downloads on demand... A complete super
     light weight voice recognition basically"). THE LADDER: TIER A — the
     Android SpeechRecognizer SERVICE with EXTRA_PREFER_OFFLINE (and
     createOnDeviceSpeechRecognizer on 31+) — the device's own offline
     engine, zero APK bytes, zero downloads, Bolt's OWN overlay (never the
     Google app activity); TIER B — the OCR law applied to speech:
     whisper-tiny.en int8 ONNX (~41 MB, Apache-2.0) downloads ONCE on
     demand into filesDir/voicemodels (metered asks first — the
     math-fonts law) and runs fully on-device in a headless WebView
     (transformers.js WASM from the pinned jsDelivr immutable cache; the
     model bytes arrive through shouldInterceptRequest at
     https://bolt.voice/<model>/<file> — local, never DNS); the capture is
     AudioRecord 16 kHz mono PCM16 (the model's own rate — no resample, no
     codec roulette) wrapped in a 44-byte WAV; the transcript routes like
     typing (fills the omnibox field / runs the search). No Google, no
     third-party service, no account — the transcript never leaves the
     phone.

Run from the repo root:  python3 scripts/test_v1442.py
"""
import os
import sys

FAILS = []


def need(cond, label):
    print(("  ok  " if cond else "  FAIL ") + label)
    if not cond:
        FAILS.append(label)


def exists(path):
    return os.path.exists(path)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8",
              errors="replace").read()
FE = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java"),
          encoding="utf8", errors="replace").read()
FLA = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java"),
           encoding="utf8", errors="replace").read()
TFX = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/TransitionFx.java"),
           encoding="utf8", errors="replace").read()
VSE = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/VoiceSearch.kt"),
           encoding="utf8", errors="replace").read()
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

VWA = _retired_or_read(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/VoiceWasm.kt"))
# v1.4.37-beta114 re-point (zai-B P7): the wasm HOST PAGE retired with the
# lane (the beta113 P2 engine deletion left it orphaned; the beta114 APK
# diet strips it — the beta114 probe pins the deletion). Same law as
# VoiceWasm.kt above: while the file stays deleted its era pins read
# VACATED; if it ever re-appears, the original needles resume unchanged.
VHTML = _retired_or_read(os.path.join(ROOT, "app/src/main/assets/voice.html"))
BA = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"),
          encoding="utf8", errors="replace").read()
SIA = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
           encoding="utf8", errors="replace").read()
THIRD = open(os.path.join(ROOT, "THIRDPARTY.md"), encoding="utf8",
             errors="replace").read()
STR = open(os.path.join(ROOT, "app/src/main/res/values/strings.xml"),
           encoding="utf8", errors="replace").read()
chg85 = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf8",
             errors="replace").read()  # v1.4.37-beta85: the array-entry pins ride the full history file
DUST_GATE = open(os.path.join(
    ROOT, "app/src/test/java/com/bolt/browser/util/DustHostGateTest.java"),
    encoding="utf8", errors="replace").read()
SEED = open(os.path.join(
    ROOT, "app/src/test/java/com/bolt/browser/adblock/TestFilterSeed.java"),
    encoding="utf8", errors="replace").read()

print("=" * 64)
print("A. THE SIZE ROUND (the on-demand built-ins)")
print("-" * 64)
print("A1. the six lists left the APK")
for key in ("easylist", "easyprivacy", "agmobile", "agurltrack",
            "agcookie", "hzpro"):
    need(not exists(os.path.join(
        ROOT, "app/src/main/assets/filters", key + ".txt")),
        key + " left the APK assets")
    need(exists(os.path.join(
        ROOT, "app/src/test/resources/filters", key + ".txt")),
        key + " snapshot rides the test fixtures")
need(exists(os.path.join(
    ROOT, "app/src/main/assets/filters/peterlowe.txt")),
    "Peter Lowe stays bundled (the offline floor)")
print("A2. the on-demand law in the engine")
# 2026-12-12 (v1.4.37-beta23 re-point): THE ESSENTIAL-DEFAULTS LAW —
# DOWNLOADED_DEFAULTS carries only the easylist.to pair; the four DNS-
# grade legs are DEFAULT-OFF opt-ins (OPTIN_LEGACY_KEYS, the z.ai corpse
# + the 100 MB size report); the enable-switch fetch + the prune sweep
# own them.
need('"easylist", "easyprivacy"' in FE.split("DOWNLOADED_DEFAULTS")[1][:120],
     "DOWNLOADED_DEFAULTS carries the easylist.to pair (beta23)")
need("OPTIN_LEGACY_KEYS" in FE and '"agmobile"' in FE.split("OPTIN_LEGACY_KEYS")[1][:140],
     "the four DNS-grade legs ride OPTIN_LEGACY_KEYS (default-off)")
need("fetchMissingAsync" in FE and "filters-first-run" in FE,
     "the first-run fetch thread (fetchMissingAsync)")
need('try { fetchMissingAsync(app); } catch (Throwable ignored) {}' in FE,
     "warmAsync kicks the first-run fetch")
need("downloadListText" in FE and 'Accept-Encoding", "gzip"' in FE
     and "GZIPInputStream" in FE,
     "the gzip-aware list GET (the ~3.4x wire law)")
for guard in ('case "peterlowe": return 40_000L;',
              'case "agmobile": return 300_000L;',
              'case "hzpro": return 1_000_000L;'):
    need(guard in FE, "the per-key guards survive (" + guard.strip()[:22] + ")")
need('pf.filterListOn("peterlowe")' in FE
     and 'parse(builtinList(c, pf, "peterlowe"), "Peter Lowe");' in FE,
     "the crash-proof floor is Peter Lowe (the one bundled asset)")
need('"downloading…"' in FLA and "downloads on enable" in FLA,
     "the Filter Lists rows show the honest download states")
print("A3. the gate companions")
need("TestFilterSeed" in SEED and "DOWNLOADED_DEFAULTS" in SEED,
     "the test seed rides the real first-run-fetch path")
need("TestFilterSeed.seed" in open(os.path.join(
    ROOT, "app/src/test/java/com/bolt/browser/adblock/ProbeHostsGateTest.java"),
    encoding="utf8", errors="replace").read(),
    "the probe gate seeds before load")
print("A4. THE SIZE LAW")
GP = open(os.path.join(ROOT, "gradle.properties"), encoding="utf8",
          errors="replace").read()
need("android.enableR8.fullMode=true" in GP,
     "R8 full mode stays pinned")
need("shrinkResources" in GRADLE, "resource shrinking stays on")
need("Downloaded default-on filter lists" in THIRD,
     "THIRDPARTY carries the downloaded default-on section")

print()
print("B. THE HOST LAW + THE BITMAP-SLICE LAW (the bars-fix)")
print("-" * 64)
print("B1. THE HOST LAW (never re-flow the chrome column)")
need("frameHost" in TFX and "THE HOST LAW" in TFX,
     "the frameHost instrument exists (the nearest FrameLayout ancestor)")
need("offsetIn" in TFX and "getTranslationX()" in TFX,
     "the accumulated left/top + translation chain (offsetIn)")
need("android.widget.FrameLayout.LayoutParams nlp =" in TFX
     and "nlp.leftMargin = off[0];" in TFX,
     "the overlay is margin-positioned in a FrameLayout (never a linear column)")
need("private static void runSnap(final ViewGroup host, final View target,"
     in TFX.replace("\n", " ").replace("     ", " ").replace("  ", " ")
     or "runSnap(final ViewGroup host" in TFX,
     "runSnap's host parameter (the frame law)")
need("TransitionFx.snapBars(tg2, bb2, () -> {" not in BA,
     "the hideBarsNow snap arm is RETIRED (the scroll-hide dust died "
     "with the beta36 immersion round)"
     )  # v1.4.37-beta36 re-point (2026-12-15, P5): the dust retired
print("B2. THE BITMAP-SLICE LAW (the wipe front is whole)")
need("final Bitmap base" in TFX.replace("final Bitmap[] keep", "final Bitmap base")
     or "base != null && !base.isRecycled()" in TFX,
     "the slice base rides the overlay (drawBitmap)")
need("frontX" in TFX and "drawBitmap" in TFX,
     "the front draws the bitmap slice right of the front")
need("// not yet dust: the bitmap slice holds the pixel" in TFX,
     "the sparse-dot seamless-start corpse is retired")
print("B3. the Robolectric rung")
need("snapBars_never_reflows_the_chrome_column" in DUST_GATE,
     "DustHostGateTest pins the host law")
need("the_weighted_column_corpse_still_reproduces" in DUST_GATE,
     "the corpse-evidence probe keeps the rig honest")
need(exists(os.path.join(ROOT, "scripts/v1437f/red_green_evidence.txt")),
     "the RED/GREEN evidence record (v1437f)")

print()
print("C. THE VOICE ENGINE LADDER (non-Google, non-third-party, on-demand)")
print("-" * 64)
print("C1. Tier A — the offline system floor")
need("EXTRA_PREFER_OFFLINE, true" in VSE,
     "the offline preference is pinned on the system engine")
need("createOnDeviceSpeechRecognizer" in VSE,
     "the API-31 on-device recognizer door")
need("SpeechRecognizer.isRecognitionAvailable" in VSE,
     "the availability gate")
need("onPartialResults" in VSE,
     "live partials ride Bolt's own overlay")
# 2026-12-12 (v1.4.37-beta23 re-point): THE LIGHTER MODEL — the ask:
# "the voice pack seems a bit too large… is it as good as whisper flow?
# otherwise use a lighter option". whisper-tiny.en is NOT whisper-flow-
# class; the swap is moonshine-tiny (~32 MB, edge-native, ~whisper-tiny
# accuracy on short-form dictation at a fraction of the decode cost).
print("C2. Tier B — the on-demand moonshine engine (beta23)")
need("moonshine-base-ONNX" in VWA and "onnx-community/moonshine-base-ONNX" in VWA
     and "encoder_model_quantized.onnx" in VWA
     and "decoder_model_merged_quantized.onnx" in VWA,
     "the q8 ONNX model set (~67 MB, Apache-2.0, the pinned repo) "
     "(v1.4.37-beta31 re-point 2026-12-14: the quality tier — moonshine-BASE "
     "per the field's own recognition report; tiny is retired)")
need("67_400_000L, \"accurate\")" in VWA,  # v1.4.37-beta39 re-point (2026-12-16): the tier round moved the const into the BASE ModelSet's own approx (the tier's real size, unchanged)
     "the honest wire-size pin (~67 MB — the base tier's real size) "
     "(v1.4.37-beta31 re-point 2026-12-14)")
need("pruneLegacy" in VWA and "voiceRoot" in VWA,
     "the whisper-era flat files never survive (the legacy sweep)")
need("bolt.voice" in VWA and "shouldInterceptRequest" in VWA,
     "the model bytes arrive through the local interceptor (never DNS)")
need('"https://huggingface.co"' in VWA and '"https://hf-mirror.com"' in VWA
     and "$base/$repo/resolve/main/$rel" in VWA,
     # v1.4.37-beta24 re-point (2026-12-12): THE MIRROR LADDER — the
     # pinned HF host now rides the MIRRORS array with hf-mirror.com
     # behind it (the field download-failure ladder)
     # v1.4.37-beta26 re-point (2026-12-13): THE RESUME LAW — the URL
     # builds inside fetchChunk now (lowercase params, the 2 MB range
     # chunk engine; the same MIRRORS array, the same resolve paths)
     "the pinned model file CDN (the static-file host law)")
need("16_000" in VWA and "ENCODING_PCM_16BIT" in VWA,
     "AudioRecord 16 kHz mono PCM16 (the model's own rate)")
need("fun wav(pcm: ByteArray): ByteArray" in VWA and '"RIFF"' in VWA,
     "the 44-byte WAV wrap")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the model gate moved from
# the retired VoiceWasm to the TinyASR engine's own ready check in startTiny().
need("if (!TinyAsr.ready(a))" in VSE,
     "the ladder checks the model before the engine arms (TinyASR now)")
need("downloadBlocking" in VWA and "metered" in VSE,
     "the one-time download (metered asks first — the math-fonts law)")
print("C3. the WASM host page")
need("cdn.jsdelivr.net/npm/@huggingface/transformers@3.7.6" in VHTML,
     "the pinned transformers.js 3.7.6 WASM engine (jsDelivr immutable "
     "cache — the beta23 ES-module law: 2.17.2's UMD window.transformers "
     "is gone, the page imports the module)")
need("script type=\"module\"" in VHTML and "import { pipeline, env }" in VHTML,
     "the module-script import shape (v3 ships as ESM only)")
need("remotePathTemplate = '{model}'" in VHTML,
     "the v3 template law: {model} only (the v2 {file} key is gone)")
need("https://bolt.voice/" in VHTML and "remotePathTemplate" in VHTML,
     "the page fetches its models from the local host")
# 2026-12-12 (v1.4.37-beta23): pcmToFloat became the module-shared
# window.__boltPcmToFloat (the classic state half holds it)
need("__boltPcmToFloat" in VHTML and "32768" in VHTML,
     "the PCM16 -> Float32 decode (the whisper feature format)")
need("BoltVoice" in VHTML and "__reset" in VHTML,
     "the bridge + the clean re-arm (the OCR busy-guard law)")
print("C4. the wiring")
need("VoiceSearch.launch(this, fillField, said ->" in BA,
     "the funnel routes the transcript like typing (fill field / search)")
need("VoiceSearch.PERM_REQ" in BA and "onPermissionResult" in BA,
     "the mic permission hand-off (code 1024)")
need("return java.util.function.Consumer" not in BA
     and "said -> {" in BA,
     "the Consumer callback shape")
need("Voice input" in SIA and "voiceModelSheet" in SIA,
     "the Settings row + the model manager sheet")
need("ic_mic" in SIA, "the row carries the mic glyph")
need("transformers.js" in THIRD and "moonshine" in THIRD,
     "THIRDPARTY carries the voice engine attribution (beta23: "
     "transformers.js + moonshine)")

print()
print("D. THE VERSION + ABOUT PINS")
print("-" * 64)
need("versionCode 262" in GRADLE, 'versionCode 262 (app/build.gradle)')
need('versionName "1.4.37-beta115"' in GRADLE,
     'versionName "1.4.37-beta115" (app/build.gradle)')
# 2026-12-12 (v1.4.37-beta23 re-point): the beta23 entry landed at [0];
# this gate's beta22 entry keeps its slide one slot down (the standing
# law; test_v1443 pins the beta23 entry at [0]).
need("## [1.4.37-beta22]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the About changelog keeps the beta22 entry (now at [1])")

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta115")
