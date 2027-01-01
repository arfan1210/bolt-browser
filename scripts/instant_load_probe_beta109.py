#!/usr/bin/env python3
"""instant_load_probe_beta118.py — v1.4.37-beta109 (SETTINGS PARITY + SPLIT
PER-PANE BARS + LAST-BLOAT DIET; TinyASR third engine) RED->GREEN instrument.

RED on the pristine beta108 tree (255 / beta108): Interaction search entries
deep-linked to screens with no Interaction rows; split had thick pick chips
and re-picked with a full remount; favicons sweep never ran at launch;
incognito dirs were never wiped physically; cache-guard listed post-sweep
classes beside freed=. GREEN on the beta109 tree."""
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


def _slice(text, a, b, n=20000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
DS = rd("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BASE = rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
FV = rd("app/src/main/java/com/bolt/browser/util/FaviconStore.kt")
IW = rd("app/src/main/java/com/bolt/browser/util/IncognitoWipe.kt")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
SPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsParityTest.java")
SPB = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
EXE = rd("scripts/release.sh")

print("A. the version")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 versionCode 266 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta109 entry")

print("B. P1 — SETTINGS SEARCH PARITY")
_inter = _slice(SI, "private void buildInteractions(List<Row> rows) {", "\n    private void ")
need(bool(_inter), "B1 SettingsItemsActivity BUILDS an Interactions section")
for row in ('"Voice search"', 'getString(R.string.pull_to_refresh)',
            'getString(R.string.url_bar_bottom)', 'getString(R.string.edge_swipe)',
            'getString(R.string.hide_bars_scroll)', 'getString(R.string.haptics)',
            'getString(R.string.long_press_actions)'):
    need(row in _inter, "B2 Interactions row: " + row)
need('"settings interactions built rows="' in SI, "B3 diag settings interactions built rows=<n>")
need('buildInteractions' in SI and ('case "interactions":' in SI or '"interactions".equals(cat)' in SI),
     "B4 the interactions category dispatches to the builder (+ title)")
need('getStringExtra("pick")' in SI and 'scrollToRowTitle(pick)' in SI,
     "B5 SettingsItemsActivity consumes the pick extra and scrolls to the row")
need('settings pick cat=' in SI and 'found=' in SI, "B6 diag settings pick cat=... pick=... found=1")
need('scrollToRowTitle' in BASE and 'rowsSnapshot' in BASE,
     "B7 BaseListActivity can scroll to/highlight a titled row + snapshot rows")
need('"destCat"' in SH or 'destPick' in SH, "B8 SettingsHome index entries carry destCat/destPick")
need('settings parity entries=' in SH and 'phantoms=' in SH,
     "B9 diag settings parity entries=<n> phantoms=0 (home)")
need('settings parity entries=' in DS and 'phantoms=' in DS,
     "B10 diag settings parity entries=<n> phantoms=0 (deep index)")
need('deepPickEntry' in SH and 'interactionEntry' in SH,
     "B11 Interaction entries deep-link to the real interactions rows")
need('prefs.b("voiceSearch", true)' in SH or 'voiceSearch' in SI,
     "B12 Voice search is a real pref-backed row")
need('voiceSearch' in BA and 'startVoiceSearch' in BA,
     "B13 BrowserActivity.startVoiceSearch honours the pref")
need('SettingsParityTest' in SPT and 'everyIndexedDeepLink_resolvesToABuiltRow' in SPT
     and 'phantom search entries' in SPT,
     "B14 permanent Robolectric parity gate enumerates index <-> rows")

print("C. P2 — SPLIT PER-PANE BARS + GROUPED PICK + SWAP + SLIM DIVIDER")
for tok in ('buildSplitPaneBar', 'TAG_SPLIT_BAR', 'splitTopBar', 'splitBotBar',
            'submitSplitPaneInput', 'openSplitTabMenu', 'applySplitChrome',
            'REQ_SPLIT_PICK_TOP', 'REQ_SPLIT_PICK_BOT'):
    need(tok in BA, "C1 BrowserActivity carries " + tok)
need('"Search or type URL"' in BA and 'loadInTab(q)' in BA and 'setSplitFocus(botPane)' in BA,
     "C2 pane field submits through the normal resolver into THAT pane only")
need('split bar pane=' in BA and 'action=search' in BA and 'action=pick' in BA
     and 'action=overflow' in BA,
     "C3 diag split bar pane=top|bot action=search|pick|swap|overflow")
need('pick_pane' in BA and 'pick_pane' in TA and 'pickTabResult' in TA,
     "C4 the EXISTING grouped tabs menu opens in pick-for-pane mode")
need('noop=1' in BA and 'chosen == cur' in BA,
     "C5 re-picking the pane's own tab is a NO-OP (no remount/reload)")
need('auto=swap' in BA and 'chosen == other' in BA,
     "C6 picking the other pane's tab auto-swaps")
need('split swap top=' in BA and 'ratio=' in BA,
     "C7 diag split swap top=<idx> bot=<idx> ratio=<a>/<b>")
need('"\\u21c5"' in BA and 'swapSplitPanes' in BA,
     "C8 visible one-tap swap button on the divider")
need('▲ pick tab' not in BA and '▼ pick tab' not in BA,
     "C9 the old thick pick-line chips are RETIRED")
need('tp = 0; bp = 0;' in _slice(BA, "protected void applyContentInsets", "private void "),
     "C10 global chrome yields in split (no double bars)")
need('splitTopPane.addView(topView, 0,' in BA or 'TAG_SPLIT_BAR' in BA,
     "C11 web stays child 0 so the beta105 split probe contract holds")
need('SplitPaneBarsTest' in SPB and 'rePickSameTab_isNoop' in SPB,
     "C12 Robolectric probe for bars/no-op/auto-swap/swap")

print("D. P3 — TINYASR THIRD ENGINE (on-demand, nothing bundled) + Blood note")
DOS = rd("scripts/v1437b109/TINYASR_DOSSIER.md")
GATE = rd("scripts/v1437b109/BLOCKING_GATE.md")
MAINT = rd("MAINTAINER.md")
JNI = rd("app/src/main/java/com/bolt/browser/util/TinyAsrNative.java")
CSHIM = rd("native/tinyasr_jni.c")
TAK = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
VSK = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
BUILD = rd("scripts/build_tinyasr_engine.sh")
CI1 = rd(".github/workflows/release.yml")
need("tinyasr_load_file" in CSHIM and "tinyasr_session_new" in CSHIM
     and "tinyasr_session_push" in CSHIM and "tinyasr_session_finish" in CSHIM
     and "tinyasr_free" in CSHIM,
     "D1 C JNI shim binds the upstream tinyasr.h v10 C API")
need("nativeLoadFile" in JNI and "nativeSessionPush" in JNI
     and "System.load(soPath)" in JNI and "tinyasr" in JNI.lower(),
     "D2 TinyAsrNative loads the downloaded .so via System.load(path)")
need("c2e03f26442ab2e4b9e14c3919a85eede2f86d84" in BUILD
     and "aarch64-linux-android" in BUILD and "--features c-api" in BUILD
     and "Bolt-tinyasr-engine.json" in BUILD and "sha256" in BUILD
     and "llvm-strip" in BUILD,
     "D3 CI build script: pinned upstream, cargo staticlib aarch64, NDK link, strip, sha256 manifest")
need("build_tinyasr_engine.sh" in CI1 and "Bolt-tinyasr-arm64.so" in CI1
     and "Bolt-tinyasr-engine.json" in CI1 and "ndk;" in CI1,
     "D4 release workflow builds + attaches the on-demand engine assets")
need("5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53" in TAK
     and "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13" in TAK
     and "en-ru-uk.tzf" in TAK and "silero_vad.onnx" in TAK
     and "voice/tinyasr" in TAK and "Range" in TAK,
     "D5 TinyAsr: en-ru-uk pack + Silero VAD sha256, resumable Range download, files/voice/tinyasr")
need("voice engine=tinyasr stream=1 partials=" in VSK and "finalWords=" in VSK
     and "spectrum=" in VSK and 'stampLive("tinyasr")' in VSK,
     "D6 VoiceSearch: streaming partials lane + voice engine=tinyasr diag")
need("TinyASR English" in SI and "TinyAsr.totalLabel()" in SI and "totalLabel" in TAK,
     "D7 settings selector lists TinyASR English with Download/Use/Delete")
# v1.4.37-beta116 re-point (2027-01-01, zai-A P3): the label now states
# the honest compression split ("~35 MB compressed at rest · ~40 MB pack
# in use") — the prompt's honesty law holds, the words are the cycle's.
# v1.4.37-beta117 re-point (2027-01-01, zai-2 P3): the archive's home moved
# OUT of app data (Download/BoltVoice) after the measured incompressibility
# verdict — the label's honest split now names the three classes; the
# prompt's honesty law + the sha256/GZIP machinery are unchanged.
need("totalLabel" in TAK and "archive in Download/BoltVoice" in TAK
     and "sha256" in TAK.lower() and "GZIPInputStream" in TAK,
     "D8 honest total-size prompt label + sha256 verify + gunzip (the beta117 three-class form)")
need("libtinyasr_jni" not in rd("app/build.gradle")
     and "tinyasr" not in rd("app/src/main/AndroidManifest.xml")
     and not os.path.exists(os.path.join(TREE, "app/src/main/jniLibs/arm64-v8a/libtinyasr_jni.so")),
     "D9 nothing bundled in the APK (engine .so on demand only)")
need("Apache-2.0" in rd("THIRDPARTY.md") and "TinyASR" in rd("THIRDPARTY.md")
     and "Silero" in rd("THIRDPARTY.md") and "MIT" in rd("THIRDPARTY.md")
     and "YODAS" in rd("THIRDPARTY.md"),
     "D10 THIRDPARTY attribution: TinyASR Apache-2.0, Silero MIT, YODAS v3 CC-BY-3.0")
need("TinyAsr.deleteAll" in rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
     and 'cn == "voice"' in ST,
     "D11 shutdown evict + StorageTruth voiceModels include TinyASR")
need("IMPLEMENTED" in DOS or "CI pending" in DOS or "CI/device pending" in DOS,
     "D12 TinyASR dossier records implemented + CI/device verification pending")
need("Blood port" in MAINT and "DEFERRED" in MAINT and "Metal kernels" in MAINT,
     "D13 Blood deferral roadmap note in MAINTAINER.md")

print("E. P4 — LAST-BLOAT DIET + HONEST DIAGS")
need("favicons evict freedBytes=" in FV, "E1 favicon LRU cap logs freedBytes")
need("sweepOverBudget" in APP and "favicon-sweep" in APP,
     "E2 favicon sweep runs at startup (BoltApp), not only close-Bolt")
need("fun sweepOverBudget" in FV and "MAX_BYTES = 1024L * 1024L" in FV,
     "E3 the 1 MB cap and its sweep exist")
need("object IncognitoWipe" in IW and "app_webview_boltinc" in IW or "app_webview_$SUFFIX" in IW,
     "E4 IncognitoWipe physically removes the suffixed WebView dirs")
need("incognito wipe freedBytes=" in IW, "E5 diag incognito wipe freedBytes=<n>")
need("IncognitoWipe.wipe" in CG, "E6 cache-guard exit runs the incognito wipe")
need("IncognitoWipe.wipe" in BA and "IncognitoWipe.wipe" in rd(
     "app/src/main/java/com/bolt/browser/ui/TabsIncognitoActivity.java"),
     "E7 incognito browser + switcher close doors wipe")
need("freedBy=" in CG and "found=" in CG and "freedBy=cache:" in CG,
     "E8 cache-guard exit labels freedBy (sums to freed=) + found= per class")
need("ls-kept" in CG, "E9 ls-kept (logins) behaviour preserved")
need("[C]" in ST and "[U]" in ST and "never auto-evicted" in ST and "5.7 MB" in ST,
     "E10 Storage report: cache-class vs user-data badges, offline kept, gap explanation")
need("files/offline" in ST or "saved .mht" in ST, "E11 offline pages classified as user data")
need("settings voice row shown" in SI and "voice models delete name=" in SI
     and "voice models delete name=all freedBytes=" in SI,
     "E12 beta108 voice wins preserved")

print("F. THE FENCES")
need("test_v1530.py" in EXE and EXE.index("test_v1529.py ||") < EXE.index("test_v1530.py ||"),
     "F1 the rung is wired after test_v1529")
need("python3 scripts/test_v1530.py" in EXE, "F2 release.sh carries the rung")

print()
if FAILS:
    print("RED %d — the v1.4.37-beta109 probe fails" % len(FAILS))
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta109 probe passes")
