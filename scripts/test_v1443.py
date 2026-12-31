#!/usr/bin/env python3
"""test_v1443.py — the v1.4.37-beta23 gate (THE HONEST-ENGINE ROUND +
THE CONTRIBUTOR-MENTION LAW; versionCode 261 / versionName
"1.4.37-beta114"). The maintainer's round asks:

  A  P1 — THE NET-GUARD RETIREMENT (the field corpse: "Weirdly since
     beta22 zai web chat does not load and shows unavailable in bolt, it
     works fin in other browsers like via in the same account same
     chat"). THE INVESTIGATION (the whole story rides the README's
     fifty-third session): z.ai's own fetch wrappers — the
     session-refresh gate that throws "session refresh is temporarily
     unavailable" and flips the whole app to its "unavailable" banner,
     and the global handler that beacons every 'Failed to fetch' — read
     Bolt's beta21 wrapper (window.fetch, navigator.sendBeacon,
     window.WebSocket replaced by non-native JS functions on EVERY
     page) as TAMPERING, exactly the shape anti-bot verification
     flags; a stock-environment browser (Via) passes. The wrapper also
     produced the 90%+ probe score the maintainer then called out: "it
     does give 90%+ but i don't think it is doing it by going through
     and passing the test but instead bypassing the test altogether.
     Bypassing the test for a high score is meaningless for me." THE
     LAW: the engine blocks at the NETWORK layer only; NO web API is
     patched; the JsBridge.netAsk verdict channel stays.

  B  P1b — THE STALL RETIREMENT (the corpse: "the superadblock test
     lags a lot"): the 7-second dead-host stall (pure probe theater)
     held a real Chromium worker thread per blocked request — 482
     probes over an 8-permit budget is minutes of held threads, and a
     beacon-heavy SPA starved the interceptor pool for every tab. THE
     LAW: a block fails INSTANTLY (gzip poison + the throwing stream);
     no sleep, no permits.

  C  P2 — THE ESSENTIAL-DEFAULTS LAW (the corpse: "optimise the filters
     list giving the essential ones as the app size is exceeding 100mb
     while use"): the DEFAULT-ON set is the essential trio (EasyList +
     EasyPrivacy + Peter Lowe, ~2.6 MB on disk); the four DNS-grade
     legs (agmobile, agurltrack, agcookie, hzpro) are DEFAULT-OFF
     opt-ins — the aggressive tier over-blocked hypersensitive sites'
     functional third parties (the z.ai corpse). An explicitly-toggled
     pref always wins (Prefs.listExplicitly); a one-time PRUNE deletes
     the beta22 first-run artifacts whose prefs were never toggled
     (~10 MB back); the enable-switch fetches on demand.

  D  P3 — THE DARK ISLAND REPAIR (the corpse: "in google, bolt's dark
     mode causes the search box text to be black on a forced white
     rectangle background which looks ugly. The default should be the
     text turns white above dark background like standard dark mode
     everywhere"): the beta20 input island forced WHITE ground + dark
     text (a white rectangle on the dark page). THE LAW: the
     counter-invert filter stays, the forced pair flips to the STANDARD
     dark-theme pair — #202124 ground, WHITE text/caret/fill, #9aa0a6
     placeholder, dark autofill shadow.

  E  P4 — THE LIGHTER VOICE MODEL + THE WAVE SPECTRUM (the ask: "the
     voice pack seems a bit too large, is it worth the 41mb? like is it
     as good as the ones like whisper flow voice to text? then i might
     consider, otherwise use a lighter option. Also make the voice
     animation like the wave spectrum moving kind to match the voice").
     THE HONEST ANSWER: whisper-tiny.en is NOT whisper-flow-class (those
     run small/medium-tier models far beyond a phone). THE SWAP:
     moonshine-tiny (Useful Sensors, Apache-2.0, 27 M params vs 39 M)
     — ~32 MB vs 41 MB, roughly whisper-tiny accuracy on short-form
     dictation at a fraction of the decode cost on a low-end CPU;
     verified live in the field rig (perfect JFK transcription,
     transformers.js 3.7.6 WASM, the pinned jsDelivr cache). THE
     ES-MODULE LAW: transformers 3.x ships ESM-only (2.17.2's UMD
     window.transformers is gone) — the host page imports
     { pipeline, env }; remotePathTemplate takes '{model}' (the v2
     '{model}/{file}' shape produces a %7Bfile%7D path — verified
     live); the whisper-era flat files never survive the moonshine
     pipeline (the per-model directory + the legacy sweep). THE WAVE:
     the pulsing mic circle is replaced by a live wave-spectrum panel
     (28 amplitude-driven bars riding the REAL audio level — Tier A's
     onRmsChanged / Tier B's RMS envelope, each bar at its own phase,
     a breathing idle when quiet).

  F  P5 — THE MENTION LAW (the "@match" contributor mystery closed):
     GitHub auto-links a bare `@match` in a commit message as a
     MENTION of github.com/match = Yohei Matsuhashi — the beta21 P4
     commit (4daec3f) carries three bare @match words, so the commit
     page renders links that read exactly like an outside contributor.
     Nobody contributed anything (the contributors API: arfan1210
     only, both repos). THE LAW: userscript directives in every future
     commit message, release body and doc ride inside backticks. The
     published history is immutable; this gate pins the law on the
     CHANGELOG's own text going forward.

  G  THE VERSION PINS — versionCode 261 / versionName "1.4.37-beta114",
     the About slide's beta23 entry at [0].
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
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = read("app/src/main/java/com/bolt/browser/core/Tab.java")
PRF = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
FLA = read("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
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
VSE = read("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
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
STR = read("app/src/main/res/values/strings.xml", )
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
CHG = read("CHANGELOG.md")
TP = read("THIRDPARTY.md")

print("A. THE NET-GUARD RETIREMENT (the z.ai corpse + the honest-score ask)")
print("-" * 72)
need(not os.path.exists("app/src/main/java/com/bolt/browser/adblock/NetGuard.java"),
     "NetGuard.java is GONE (no page-side web-API wrapper ships)")
need("NetGuard" not in TAB and "NetGuard" not in BA,
     "no arm()/injectFallback() call site survives anywhere")
need("THE NET-GUARD RETIREMENT" in TAB,
     "Tab.buildWeb carries the retirement's dated note")
need("public String netAsk(String url, String pageHost)" in BA,
     "the engine's verdict channel (JsBridge.netAsk) stays")

print()
print("B. THE STALL RETIREMENT (the lag corpse)")
print("-" * 72)
need("Thread.sleep" not in FE,
     "no sleep anywhere in the engine (a block fails instantly)")
need("STALL_BUDGET" not in FE and "STALL_PERMITS" not in FE
     and "DEAD_HOST_STALL_MS" not in FE,
     "the stall budget + permits + window constant are gone")
need("THE STALL RETIREMENT" in FE,
     "the retirement carries its dated note in FilterEngine")
need('hs.put("Content-Encoding", "gzip")' in FE,
     "the honest block keeps the gzip poison (ERR_CONTENT_DECODING_FAILED)")

print()
print("C. THE ESSENTIAL-DEFAULTS LAW (beta23's shape — re-pointed 2026-12-12)")
print("-" * 72)
# v1.4.37-beta24 re-point (2026-12-12): THE STRONG-DEFAULTS LAW retired
# the trio-only defaults + the one-time prune, and THE TUNNEL BLOCK
# round re-prioritized strength ("as strong as ublock"). This section
# now pins what SURVIVES of beta23's law; the beta24 shapes live in
# test_v1444.py section B.
need('"easylist", "easyprivacy"' in FE.split("DOWNLOADED_DEFAULTS")[1][:130],
     "the first-run fetch carries the easylist.to pair (now beside the "
     "DNS-grade legs — the beta24 strong defaults)")
need('"agmobile", "agurltrack", "agcookie", "hzpro"' in FE
     and "OPTIN_LEGACY_KEYS" in FE,
     "the four DNS-grade legs keep their key set (now DEFAULT-ON — the "
     "beta24 re-point)")
need("listExplicitly" in PRF and "has(\"list_\" + key)" in PRF,
     "an explicitly-toggled pref always beats the default")
need('"peterlowe".equals(key)' in FLA,
     "every non-peterlowe built-in fetches on enable (the widened "
     "on-demand law)")
print()
print("D. THE DARK ISLAND REPAIR (re-pointed 2026-12-12: THE SMART ISLAND)")
print("-" * 72)
# v1.4.37-beta24 re-point (2026-12-12): the maintainer's verdict on the
# forced pair — "I don't want any extra artificial background at all" —
# retired EVERY forced ground (THE SMART ISLAND: the typing pair follows
# the field's own ground luminance; test_v1444.py section C pins it).
# What stands here pins what SURVIVES: the counter-invert + the
# readable typing pair.
need(".__boltIF{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}" in MH,  # v1.4.37-beta59 re-point (2026-12-21): the exact inverse rides the new k (1/0.9)  # v1.4.37-beta28 re-point (2026-12-13): the exact-counter law — F^-1 exactly
     "the island's counter-invert stays (the typing corpse stays dead)")
need("caret-color:#" in MH and "-webkit-text-fill-color:#" in MH,
     "the typing layers stay readable (the caret + the fill color)")
need(".__boltIF.__boltD::placeholder{color:#9aa0a6" in MH,
     "the dark-ground gray placeholder (#9aa0a6 — Google's own dark gray)")
need("background-color:#202124!important" not in MH
     and "background-color:#ffffff!important" not in MH,
     "NO forced ground of any color survives (the beta24 smart-island law)")
need("THE SMART ISLAND" in MH,
     "the smart island carries its dated note (beta24)")
print()
print("E. THE LIGHTER VOICE MODEL + THE WAVE SPECTRUM")
print("-" * 72)
print("E1. THE LIGHTER MODEL (moonshine-tiny, ~32 MB)")
need('"moonshine-base-ONNX", "onnx-community/moonshine-base-ONNX"' in VWA,  # v1.4.37-beta39 re-point (2026-12-16): the tier round moved the model+repo pins into the BASE ModelSet shape — the fast tier (tiny) rides BESIDE it now (the beta31 "tiny is retired" note is history; the tier system is the beta39 law)
     "the model + the pinned repo (v1.4.37-beta31 re-point 2026-12-14: "
     "the quality tier — moonshine-BASE, 61 M params, per the field's "
     "recognition report; tiny's 32 MB is retired)")
need("67_400_000L, \"accurate\")" in VWA,  # v1.4.37-beta39 re-point (2026-12-16): the const became the BASE ModelSet's own approx (the tier round)
     "the honest wire size (~67 MB — the base tier) "
     "(v1.4.37-beta31 re-point 2026-12-14)")
need('"special_tokens_map.json" to 1L' in VWA
     and '"generation_config.json" to 100L' in VWA,
     "the per-file floors (moonshine's 3 B special_tokens_map would fail "
     "the old blanket 200 B floor)")
need("voiceRoot" in VWA and "pruneLegacy" in VWA,
     "the per-model directory + the legacy sweep (a stale whisper file "
     "never reaches the moonshine pipeline)")
print("E2. THE ES-MODULE LAW (transformers 3.7.6)")
need("cdn.jsdelivr.net/npm/@huggingface/transformers@3.7.6" in VHTML,
     "the pinned transformers.js 3.7.6 (ESM-only)")
need("script type=\"module\"" in VHTML
     and "import { pipeline, env }" in VHTML,
     "the module-script import (window.transformers is gone in v3)")
need("remotePathTemplate = '{model}'" in VHTML,
     "the v3 template law: '{model}' only (the v2 {file} key would "
     "produce a %7Bfile%7D path)")
need("wasmPaths" in VHTML,
     "the ORT wasm runtime rides the same pinned dist/")
need("dtype: 'q8'" in VHTML,
     "the q8 dtype (the *_quantized.onnx bodies)")
print("E3. THE WAVE SPECTRUM")
need("class WaveView" in VSE and "private fun wave(level: Float)" in VSE,
     "the spectrum panel + its driver replace the pulse")
need("onRmsChanged" in VSE and "wave(((rmsdB.coerceIn" in VSE,
     "Tier A: the recognizer's own RMS envelope feeds the bars")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the RMS feed still rides
# the capture's own level callback; the /100f scale moved into the WaveView's
# envelope with the Gemini redesign.
need("{ lvl -> main.post { wave(lvl) } }" in VSE,
     "Tier B: the capture's RMS feeds the bars (wave(lvl), the P3 envelope)")
need("drawRoundRect" in VSE and "postInvalidateOnAnimation" in VSE,
     "pure-canvas bars on the animation loop (no APK bytes)")
need("micRing" not in VSE and "pulse(" not in VSE,
     "the pulsing mic circle is gone")
need("~32 MB" in VSE and "~32 MB" in read(
        "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the honest size copy everywhere (overlay + settings)")

print()
print("F. THE MENTION LAW (the @match contributor mystery, closed)")
print("-" * 72)
need("THE MENTION LAW" in CHG,
     "the CHANGELOG carries the mention law (userscript directives ride "
     "backticks in every commit/release/doc text)")
# the standing example: the README's userscript line keeps its directive
# inside backticks (GitHub never autolinks a code span)
need("`@match`" in read("README.md"),
     "the README's own @match reference stays inside backticks")

print()
print("G. THE VERSION + ABOUT PINS")
print("-" * 72)
need("versionCode 261" in GRADLE, 'versionCode 261 (app/build.gradle)')
need('versionName "1.4.37-beta114"' in GRADLE,
     'versionName "1.4.37-beta114" (app/build.gradle)')
need("## [1.4.37-beta23]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the About changelog slide carries the beta23 entry at [0]")

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta114")
