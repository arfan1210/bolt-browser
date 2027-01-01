#!/usr/bin/env python3
"""instant_load_probe_beta118.py — v1.4.37-beta107 (THE DEFAULT-SIZE TRUTH +
SPLIT CONTROL ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta106 tree (253 / 1.4.37-beta106: the
breakdown's "other" bucket carried ~100 MB unnamed — both voice tiers
(files/voicemodels, base ~67 MB + tiny ~32 MB), the favicons dir and every
unnamed WebView subtree class folded into other/webViewDefault; the 300 ms
walk hit its deadline on the Realme and reported partial=1 every launch with
nothing resumable; the 8 MB prefs and the filtersDerived re-derivable 16 MB
were untrimmable; no Voice models row anywhere in Settings; a kept=1
container's internal Cache/Code Cache/GPUCache sat on the Data floor between
runs; the split handle had no per-pane picker and no swap) — GREEN here.
An optional tree path argument runs it against another checkout."""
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
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


def _slice(text, a, b, n=12000):
    """the text between anchor [a] and anchor [b] after it ('' when absent)."""
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
ST = rd_opt("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")   # v1.4.37-beta113 (P2): VoiceWasm is retired
BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
CG = rd_opt("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd_opt("app/src/main/java/com/bolt/browser/util/DataWipe.java")
FE = rd_opt("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
DR = rd_opt("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
SI = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
STT = rd_opt("app/src/test/java/com/bolt/browser/util/StorageTruthTest.java")
SRT = rd_opt("app/src/test/java/com/bolt/browser/util/SplitRatioTest.java")
R2T = rd_opt("app/src/test/java/com/bolt/browser/core/ReclaimV2Test.java")

print("A. the version")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 versionCode 266 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta107 entry")

print("B. P1.1 THE HOARD IS NAMED (every class, no faceless 'other')")
for k in ("voiceModels", "favicons", "codeCache", "gpuCache", "blob", "localStorage",
          "serviceWorker", "sharedProto", "fontCache", "pnacl", "webviewMisc",
          "trulyUnknown"):
    need('"' + k + '"' in ST, "B1 the breakdown names the class: " + k)
need('"voicemodels" -> "@voiceModels"' in ST and '"favicons" -> "favicons"' in ST,
     "B2 files/voicemodels and files/favicons carry their own classes")
need('"Cache", "HTTP Cache" -> "webviewMisc"' in ST,
     "B3 a profile's Cache/HTTP Cache rides webviewMisc (visible, trim-able — not buried in profiles)")
need('"@unnamed"' in ST and '"webViewDefault" else cls' in ST,
     "B4 the unnamed share folds into the owner's bucket (webViewDefault / profiles)")
_classes = _slice(ST, 'val CATEGORIES = arrayOf(', ')')
need(all('"' + k + '"' in _classes for k in ("voiceModels", "trulyUnknown", "webviewMisc")),
     "B5 the CATEGORIES array carries the new classes end to end (the line prints them all)")
need('" voiceTop="' in ST and '" prefsTop="' in ST and "dropLast(4)" in ST,
     "B6 the line names the biggest voice dirs and pref files (.xml stripped)")

print("C. P1.1 THE RESUMABLE WALK (partial=1 converges across launches)")
need('STATE_FILE = "storage_walk.json"' in ST and "STATE_MAX_AGE_MS" in ST
     and "private fun save(ctx" in ST and "private fun load(ctx" in ST,
     "C1 the deep pass checkpoints itself (queue + categories on disk, age-bounded)")
need('" resumed="' in ST and '" pending="' in ST and "s.resumed = 1" in ST,
     "C2 the Snap carries resumed= / pending= (the line says which)")
need("fastPass(root, s)" in ST and "classesSeen" in ST,
     "C3 the fast pass names every class even while the deep pass drains")
need("if (k == \"httpCache\") s.cache += v else s.data += v" in ST,
     "C4 httpCache is Android's Cache share — NEVER in Data (the beta106 law)")
need("elapsedRealtime() >= deadline" in ST,
     "C5 the deadline check is >= (a zero-budget pass is partial NOW, not after a free tick)")

print("D. P1.2 THE VOICE MODELS ROW (found, sized, deletable)")
need('"Voice models"' in SI and '"voice_models"' in SI and "showVoiceModels" in SI,
     "D1 the Advanced list carries the Voice models row (deep-link pick=voice_models)")
need('"Voice models"' in SH and ('putExtra("pick", "voice_models")' in SH
     or 'sink.deep("advanced", "voice_models")' in SH),  # v1.4.37-beta112 re-point (2026-12-31, zai P3): the entry routes through the shared index sink
     "D2 the search index finds it (one search: \"voice\")")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine engine is
# RETIRED (VoiceWasm deleted); TinyAsr owns the voice-disk truth now.
need("fun diskBytes(" in TA and "fun deleteAll(" in TA,
     "D3 the voice engine measures and deletes the model store")
need("voice models delete name=" in SI and 'breakdown(this, "afterVoiceDelete"' in SI,
     "D4 Delete frees the bytes and PROVES it: the diag line + the after-breakdown")
need(("downloads again" in SI or "download again" in SI)   # v1.4.37-beta113 re-point (P2)
     and ("falls back to the phone" in SI or "System speech" in SI),
     "D5 the sheet says the models re-download on next use (honest fallback note)")

print("E. P1.3 RECLAIM THE CACHE-CLASS (never user data)")
need("public static long evictDownloadedLists(" in FE and "public static long downloadedListsBytes(" in FE
     and '"filters evict files="' in FE and "rederive=asset-then-update" in FE,
     "E1 the derived filter lists evict whole (builtin_* only, re-derivable, the line says so)")
need("FILTERS_CAP = 8L * 1024 * 1024" in DR, "E2 the filter cap is 8 MB (down from 16)")
# v1.4.37-beta117 re-point (zai-1 P1.1): the shutdown/upgrade doors no
# longer evict the downloaded filter lists — the owner's beta116 log showed
# the exit evict deleting ~15 MB at every close, so every cold start began on
# the 4,174-rule asset floor and re-downloaded in front of the first
# navigation (a 6-minute first load). The PRIME LAW reverts the door; the
# exit line now MEASURES the lists (kept=1). The explicit Clean door stays
# the one evictor (convergeSync).
need("evictDownloadedLists(app)" not in DW and '"exit filters kept=1 bytes="' in DW,
     "E3 (beta117) the shutdown no longer evicts the derived lists — it measures them (kept=1)")
need("Tab.trimSavedContainerCaches(app)" in DW and '"exit profile trim kept=1 profiles="' in DW,
     "E4 the shutdown runs the inactive-container diet")
need("Tab.trimSavedContainerCaches(ctx)" in CG and "FilterEngine.downloadedListsBytes(ctx)" in CG,
     "E5 the budget pass re-runs both when over budget")

print("F. P3 THE INACTIVE-CONTAINER DIET (kept=1: caches go, logins stay)")
need("public static long[] trimSavedContainerCaches(Context c)" in TAB
     and "static long trimProfileCaches(" in TAB,
     "F1 the diet trims cache-class subtrees INSIDE kept=1 profile dirs")
_diet = _slice(TAB, "static long trimProfileCaches(", "static java.io.File containerProfileCacheDir(")
for sub in ("Cache", "HTTP Cache", "Code Cache", "GPUCache", "GrShaderCache", "Media Cache"):
    need('n.equals("' + sub + '")' in _diet, "F2 the diet's cache-class set includes " + sub)
need('"Cookies"' not in _diet.replace('"Cookies, Local Storage, IndexedDB, Service Worker', "")
     or '"Cookies".equals(n)' not in _diet,
     "F3 the jar never rides the diet set (Cookies/Local Storage stay)")
need('"profile trim n=" + e.getKey()' in TAB and '" kept=1 freedBytes="' in TAB,
     "F4 the line: profile trim n=<slot> kept=1 freedBytes=<bytes>")
need("public static long sweepDanglingProfilePrefs(Context c)" in TAB
     and '"profile prefs sweep removed="' in TAB,
     "F5 the dangling per-profile prefs sweep (dir gone + unregistered = dead weight)")
need("live.contains(name)" in _slice(TAB, "public static long[] trimSavedContainerCaches(", "static long trimProfileCaches("),
     "F6 a LIVE tab's profile is never trimmed")

print("G. P2 THE SPLIT CONTROL (pick + swap, the beta106 laws kept)")
_need = _slice(BA, 'divider.setContentDescription(', "} catch (Throwable ignored) {}", 8000)
# v1.4.37-beta109 (P2): the thick pick chips retire; each pane carries its
# own bar and the title button opens the normal grouped tab menu.
need('"▲ pick tab"' not in _need and '"▼ pick tab"' not in _need
     and "buildSplitPaneBar" in BA and "openSplitTabMenu" in BA,
     "G1 the thick pick chips are retired; per-pane bars + grouped tab-menu pick")
need("protected void pickTabForPane(" in BA and "pickTabResult" in rd(
         "app/src/main/java/com/bolt/browser/ui/TabsActivity.java"),
     "G2 the grouped tab menu is the pick door + the mount")
need('"split pick pane=" + pane' in BA and '" via=" + via' in BA,
     "G3 the line: split pick pane=top|bot via=tabmenu (noop=1 / auto=swap)")
need("protected void swapSplitPanes()" in BA and '"split swap top="' in BA,
     "G4 the swap: members exchange, the ratio complements, the line names it")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P3): the stock PopupMenu retired
# onto the house choice sheet — the Swap door is a row now.
need('"Swap top ↔ bottom"' in BA and "if (i == 3) { swapSplitPanes(); return; }" in BA,
     "G5 the presets sheet carries Swap (a choice-sheet row)")
need("lastHandleUp" in BA and "now - lastHandleUp[0] < 350L" in BA and "swapSplitPanes();" in BA,
     "G6 a double-tap on the handle swaps")
need("splitWeight = com.bolt.browser.util.SplitRatio.clamp(1f - splitWeight" in BA
     or "SplitRatio.clamp(1f - splitWeight" in BA,
     "G7 the swap complements the ratio (each tab keeps its screen share)")
need("commitSplitRatio(pairKey, \"drag\")" in BA and 'splitRatioLine("restore", pairKey)' in BA
     and "SplitRatio.remember(pairKey, splitWeight)" in BA,
     "G8 PRESERVED: drag + presets + persistence + restore (beta106)")

print("H. THE BEHAVIOURAL PROBES (RED on the pristine beta106 tree)")
for t in ("theHoardIsNamed_voiceModels_favicons_trulyUnknown", "webviewSubClasses_areSplitOut",
          "prefsTop_namesTheBiggestPrefFile", "partialWalk_checkpoints_thenResumesAndCompletes"):
    need(t in STT, "H1 StorageTruthTest: " + t)
for t in ("inactiveContainerDiet_cachesGo_loginStateStays", "danglingProfilePrefs_go_liveOnesStay",
          "filterEviction_builtinListsGo_userListsStay"):
    need(t in R2T, "H2 ReclaimV2Test: " + t)
need("swapComplement_keepsEachTabItsShare" in SRT, "H3 SplitRatioTest: the swap complement law")

print("I. PRESERVED (the beta106 laws the owner verified on device)")
need("public static org.json.JSONArray readProfileList(org.json.JSONObject o)" in TAB,
     "I1 the Chromium-true nested registry reader")
need('"container registry root="' in TAB and '" shape="' in TAB, "I2 the registry shape proof line")
need('"Storage budget"' in SI and '"Storage budget"' in SH, "I3 the Storage budget row + search entry")
# v1.4.37-beta114 re-point (zai-B P6): the budget law target 64 -> 42
need("Evict to under 64 MB" in CG or "EVICT_TO_DEFAULT_MB = 42L" in CG, "I4 the true budget law (42 MB since beta114)")
need("MAX_FILES = 20" in rd_opt("app/src/main/java/com/bolt/browser/util/SwitchSnapDisk.java"),
     "I5 the snapshot caps")
need("HIST_TOTAL_CAP = 4L * 1024 * 1024" in rd_opt("app/src/main/java/com/bolt/browser/core/TabManager.java"),
     "I6 the hist blob caps")

print()
if FAILS:
    print("RED %d — the beta107 laws are absent (pristine beta106 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta107 probe passes on this tree")
