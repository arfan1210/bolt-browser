#!/usr/bin/env python3
"""instant_load_probe_beta117.py — v1.4.37-beta110 (SPLIT TRUTH + CHROME FAB
+ TINYASR FINISH + SYSTEM ONLINE VOICE + HOUSE STYLE + LAUNCH GUARDS)
RED->GREEN instrument.

RED on the pristine beta109 tree (256 / beta109): no house crash record /
workspace reconcile / identity-resolved pick; global bars can be re-shown
over panes (no single owner, no FAB, no pane Fullscreen); the TinyASR finish
pass appends to the streaming commits (duplicated sentence); no System
(online) tier or consent; bespoke voice-model rows without badges; deepReclaim
on the launch critical path with 1500 ms breakdown passes; favicons cap not
exact; profile trim skips cacheDir. GREEN on this tree.

Usage: instant_load_probe_beta117.py [TREE]
"""
import os
import subprocess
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


def _slice(text, a, b, n=40000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
CR = rd("app/src/main/java/com/bolt/browser/util/CrashLog.java")
WS = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
TK = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
UI = rd("app/src/main/java/com/bolt/browser/util/Ui.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
FS = rd("app/src/main/java/com/bolt/browser/util/Fullscreen.kt")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
FV = rd("app/src/main/java/com/bolt/browser/util/FaviconStore.kt")
ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
CRT = rd("app/src/test/java/com/bolt/browser/ui/CrashReproTest.java")
CFT = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
TFT = rd("app/src/test/java/com/bolt/browser/util/TinyAsrFinishTest.java")
EXE = rd("scripts/release.sh")

print("A. the version")
need("versionCode 264" in GRADLE and 'versionName "1.4.37-beta117"' in GRADLE,
     "A1 versionCode 264 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta110 entry")

print("B. P1 — SPLIT CRASH + CRASH VISIBILITY + WORKSPACE RESTORE")
need(bool(CR) and 'new File(c.getFilesDir(), "crash")' in CR and '"last.txt"' in CR,
     "B1 CrashLog writes files/crash/last.txt")
need('"crash caught sig="' in CR and "peekLast" in CR and "clearLast" in CR,
     "B2 crash capture diag + next-launch read/clear")
need("getMessage" not in CR and "top 12 stack frames" in CR,
     "B3 the record is privacy-safe (signature + class/method/line frames only, no message)")
need("CrashLog.write(BoltApp.this, t, e)" in APP and '"crash last="' in APP
     and "CrashLog.setPending(true)" in APP and "CrashLog.clearLast(this)" in APP,
     "B4 BoltApp captures the crash + the next launch logs crash last= sig top= and clears it")
need('"crash restore workspace="' in BA and "Workspaces.reconcileLive(this)" in BA,
     "B5 BrowserActivity logs the crash restore with the workspace name + tab count")
need("const val PREF_LIVE" in WS and "fun markLive" in WS and "fun reconcileLive" in WS
     and "p.set(PREF_LIVE, act)" in WS and "Workspaces.markLive(this, s.name)" in WA,
     "B6 the last-active workspace is persisted on switch + reconciled at cold start")
need('out.putExtra("tab_tid", t.tid)' in TA and "pick_pane" in TA,
     "B7 the picker returns the tab id (never a list index)")
need('getLongExtra("tab_tid", Long.MIN_VALUE)' in BA and "pickTabForPaneByTid" in BA
     and "t.tid == tid" in BA and '" stale=1"' in BA,
     "B8 the pick result resolves by identity against the live list; stale id = no-op")
need("pickTabForPaneByTid(requestCode == REQ_SPLIT_PICK_BOT, tid" in BA,
     "B9 onActivityResult routes the pick through the identity door")
for tag in ("r1_pickResult_appliesByTid", "r2_pickAfterBackgroundResume_applies_andNoGhost",
            "r3_pickAfterRatioDrags_applies", "r4_pickSameTab_isNoop",
            "r5_pickOtherPaneTab_autoSwaps", "r6_pickAfterOverflowFullscreen_applies",
            "staleTid_isAnHonestNoop", "crashRecord_isWrittenAndPrivacySafe"):
    need(tag in CRT, "B10 CrashReproTest: " + tag)

print("C. P2 — ONE CHROME OWNER + PANE FULLSCREEN + THE FLOATING CHROME BUTTON")
need("protected boolean chromeHidden = false;" in BA and "protected boolean splitFullscreen = false;" in BA,
     "C1 chromeHidden + splitFullscreen state exist")
need("protected void refreshSplitPaneBarVisibility()" in BA
     and "boolean showPane = !chromeHidden && !splitFullscreen;" in BA
     and "splitGripView.setAlpha(showPane ? 1f : 0f)" in BA,
     "C2 pane bars + divider grip follow ONE visibility truth")
need("protected void setSplitFullscreen(boolean on, String src)" in BA
     and '"split fullscreen on="' in BA and '" src="' in BA,
     "C3 split fullscreen diag on=1|0 src=pane|global|page")
# v1.4.37-beta115 re-point carried (2027-01-01, zai-A, beta116 sweep): the
# stock PopupMenu retired onto the house choiceSheet (the P3 audit) — the
# Fullscreen door is a choiceSheet row now.
need('opts.add("Fullscreen")' in BA and 'setSplitFullscreen(!splitFullscreen, "pane")' in BA,
     "C4 every pane overflow owns a Fullscreen entry (a choiceSheet row)")
need('try { setSplitFullscreen(true, "page"); }' in BA
     and 'try { setSplitFullscreen(false, "page"); }' in BA,
     "C5 page video fullscreen rides the split fullscreen owner in/out")
need("protected void toggleChromeByFab()" in BA
     and '"chrome fab toggle hidden="' in BA
     and '(splitOn() ? "split" : "normal")' in BA,
     "C6 the FAB toggle + diag chrome fab toggle hidden=1|0 mode=normal|split")
_hb = _slice(BA, "protected void setupHoverButton()", "/** toggle fullscreen browsing")
need("toggleChromeByFab();" in _hb and 'prefs.b("chromeFab", true)' in _hb,
     "C7 the existing draggable HoverButton is the FAB, default ON via pref chromeFab")
need('"Hide or show bars"' in FS, "C8 FAB accessibility label")
_sh = _slice(BA, "protected void showBarsNow(boolean animate, boolean scrollDriven)", "\n    }")
need("if (splitOn()) { barsShown = true; barsAutoHidden = false; return; }" in _sh,
     "C9 showBarsNow early-returns in split (single owner)")
_hd = _slice(BA, "protected void hideBarsNow(boolean animate, boolean scrollDriven)", "if (customView != null) return;")
need("if (splitOn()) return;" in _hd, "C10 hideBarsNow early-returns in split")
need("protected void ensureBarsShown() {\n        if (splitOn()) return;" in BA,
     "C11 ensureBarsShown early-returns in split")
_rk = _slice(BA, "protected void reassertKbBarState(boolean kb)", "boolean hideNow")
need("if (splitOn()) { kbBarHidden = false; return; }" in _rk,
     "C12 reassertKbBarState never resurrects the global bar in split")
need("if (!splitOn() && !com.bolt.browser.util.Fullscreen.on(this)" in BA,
     "C13 the IME transition law is split-guarded")
need("if (splitOn()) {\n                    // v1.4.37-beta110 (P2.1) — THE RESUME GHOST KILL" in BA,
     "C14 onResume keeps the global bars GONE in split (resume ghost killed)")
need("if (splitOn()) {\n            // v1.4.37-beta110 (P2.1/P2.2) — exiting a page video in split" in BA,
     "C15 hideCustomViewInternal restores PANE chrome, never the global bars")
need('"Floating chrome button"' in SI and 'prefs.b("chromeFab", true)' in SI,
     "C16 Settings > Interactions row Floating chrome button (pref chromeFab)")
for tag in ("fabExists_togglesNormalChrome", "fabTogglesSplitPaneBarsOnly",
            "splitFullscreen_hidesAndRestoresAllChrome",
            "splitSurvivesResume_withoutGhostGlobalBar",
            "imeReassert_doesNotResurrectGlobalBarInSplit"):
    need(tag in CFT, "C17 ChromeFabTest: " + tag)

print("D. P3 — TINYASR FINISH CONTRACT + DEDUPE BELT + WAV PROBE")
_fin = _slice(VS, "TinyAsr.Engine.finish(session)", "voice engine=tinyasr stream=1")
need("val streamed = tinyCommitted.length" in _fin
     and "applyTinyEvents(ev)" in _fin
     and "tinyCommitted.setLength(0)" not in _fin,
     "D1 stopAndDecodeTiny keeps the streaming commits; finish APPENDS "
     "(beta112 repin: pinned upstream tinyasr.h v10 + session.rs finish_here "
     "at c2e03f26 — commit appends, replace fires ONLY with tinypar which Bolt "
     "never loads; the beta110 reset discarded the streamed sentence -> "
     "words=0. See scripts/v1437b112/qwen_plan_p1.md)")
need('"voice tinyasr finish mode="' in VS and '" commits="' in VS and '" words="' in VS,
     "D2 diag voice tinyasr finish mode=replace|reset commits=<n> words=<n>")
need("TinyAsr.dedupeHalves(finalText)" in VS and '"voice dedupe fired=1"' in VS,
     "D3 the dedupe belt runs on the final text with its diag")
need("fun dedupeHalves" in TK and "fun wordCount" in TK and "dp[bn.size] * 10 <= denom * 3" in TK,
     "D4 TinyAsr.dedupeHalves (<=30% token-ED) + wordCount exist")
for tag in ("dedupeCollapsesDuplicateHalves", "dedupeLeavesDistinctSentencesAlone",
            "finishReplaceResetsStreamingCommits", "twoSentenceFinishKeepsBothOnce"):
    need(tag in TFT, "D5 TinyAsrFinishTest: " + tag)
_q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                    capture_output=True, text=True)
need(_q.returncode == 0, "D6 tinyasr_finish_probe_beta110.py GREEN (WAV fixtures + 10/9 word finals)")
if _q.returncode != 0:
    print("      " + "\n      ".join((_q.stdout + _q.stderr).strip().split("\n")[-8:]))

print("E. P4 — SYSTEM (ONLINE) TIER + CONSENT + WASM VERDICT")
# v1.4.37-beta112 re-point (2026-12-31, zai P7): the System (online) tier is
# honestly relabeled "System speech (the phone's own service)" — the tier IS the
# device's recognizer (the owner's built-in-one question answered); the dead
# Online badge reads System now; the failure is an actionable notice sheet.
# Both the pre-beta112 strings and the honest beta112 forms pass.
need("fun askOnlineConsent(a: Activity, onOk: Runnable)" in VS
     and ('Ui.noticeSheet(a, "Use online voice?"' in VS
          or 'Ui.noticeSheet(a, "Use the system speech service?"' in VS)   # v1.4.37-beta112 re-point (P7)
     and '"voiceSysConsent"' in VS,
     "E1 honest first-use consent sheet (pref voiceSysConsent, never default)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the chip became the
# SELECTOR CAPSULE's System Speech (Built-in) half; the lane + its honest
# state label ride as before.
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need(('"System speech — 0 MB, partials as you speak"' in VS or 'sysLabel.text = "System"' in VS)
     and "private fun runOnlineLane()" in VS and "startSys(3)" in VS,
     "E2 the System (online) lane exists (kind 3, 0 MB, streaming partials)")
need("3 -> SpeechRecognizer.createSpeechRecognizer(a)" in VS
     and 'i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US")' in VS
     and "if (kind == 3) sysPartials++" in VS and "if (kind == 3) sysRms++" in VS,
     "E3 plain SpeechRecognizer, en-US default, partials + rms counters")
need('"voice engine=system stream=1 partials="' in VS and '" rms="' in VS,
     "E4 diag voice engine=system stream=1 partials=<n> rms=<n>")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine lane is
# retired — the dead system tier now falls to the TinyASR offer (never
# online by default still holds; the consent gate is unchanged).
need('"online" -> {' in VS and "else -> if (sysAvailable(a)) startSys(0) else showTinyDownloadState()" in VS
     and 'if (!Prefs.get(a).b("voiceSysConsent", false))' in VS,
     "E5 online is opt-in (consent-gated) and the default lane is unchanged (never online by default)")
need(('"System speech service unavailable — use a local engine"' in VS or 'noticeSheet(a,\n                            "System speech unavailable"' in VS)
     and '"voice engine=system unavailable=1 reason="' in VS,
     "E6 recognizer unavailable -> honest toast + diag + local fallback")
# v1.4.37-beta113 re-point (P2): the moonshine ("bolt") engine row is retired;
# the on-device engine behind the automatic ladder is TinyASR now.
need('Automatic (recommended)' in SI
     and '"The phone\'s offline engine first, TinyASR behind it"' in SI
     and ('{"online", "System (online) — 0 MB"' in SI
          or '{"online", "System speech (the phone\'s service) — 0 MB"' in SI),   # v1.4.37-beta112 re-point (P7)
     "E7 wasm lane relabeled honestly + the engine list carries the system speech tier")
need(('Ui.badge(this, "Online")' in SI or 'Ui.badge(this, "System")' in SI) and "VoiceSearch.askOnlineConsent(this, apply)" in SI,
     "E8 engine row carries the Online badge + Use asks consent")
need(os.path.isfile(os.path.join(ROOT, "scripts", "v1437b110", "WASM_VERDICT.md"))
     and "threads=1" in rd("scripts/v1437b110/WASM_VERDICT.md")
     and "iso=0" in rd("scripts/v1437b110/WASM_VERDICT.md"),
     "E9 the wasm verdict is recorded with the device evidence")

print("F. P5 — SETTINGS HOUSE STYLE (SHARED BUILDERS)")
need("public static TextView sheetHeading(Context c, String text)" in UI
     and "public static TextView sheetNote(Context c, String text)" in UI
     and "public static LinearLayout sheetRow(Context c)" in UI
     and "public static TextView badge(Context c, String text)" in UI
     and "row.setMinimumHeight(Fx.dp(c, 48));" in UI,
     "F1 Ui carries the shared sheetHeading / sheetNote / sheetRow (48 dp) / badge")
_svm = _slice(SI, "void showVoiceModels()", "dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);")
need(bool(_svm), "F2 showVoiceModels slice found")
need('com.bolt.browser.util.Ui.sheetHeading(this, "Voice models")' in _svm
     and "com.bolt.browser.util.Ui.sheetNote(this," in _svm,
     "F3 voice-models sheet uses the shared heading + note")
# v1.4.37-beta113 re-point (P2): the moonshine rows are gone — TinyASR +
# System carry the two-line cards (2 label lines + 1 action line).
need(_svm.count("com.bolt.browser.util.Ui.sheetRow(this)") >= 2
     and _svm.count('Ui.badge(this, "Local")') >= 1
     and (_svm.count('Ui.badge(this, "Online")') >= 1
          or _svm.count('Ui.badge(this, "System")') >= 1),   # v1.4.37-beta113 re-point (P2): TinyASR + System only (>=1 Local, >=1 System)
     "F4 every engine row is built with the shared row + Local/Online badge")
need("new LinearLayout(this)" not in _svm,
     "F5 no bespoke raw LinearLayout rows remain in showVoiceModels")
need('com.bolt.browser.util.Ui.sheetHeading(this, "Voice input")' in SI,
     "F6 the voice-engine sheet uses the shared heading")
need("settings parity entries=" in rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
     and "settings interactions built rows=" in SI,
     "F7 the parity + interactions rows diags are preserved")

print("G. P6 — LAUNCH DEFERRAL + DIET GUARDS")
need("protected void armDeepReclaimDeferred()" in BA and "}, 1500L);" in BA
     and BA.count("DeepReclaim.runOnce(") == 1
     and "armDeepReclaimDeferred();" in BA,
     "G1 deepReclaim is deferred 1500 ms off the critical path (single call site)")
_oc = _slice(BA, "protected void onCreate(", "protected void armDeepReclaimDeferred()")
need("DeepReclaim.runOnce" not in _oc, "G2 onCreate never runs DeepReclaim inline")
need(DR.count("StorageTruth.measure(app, 300L)") == 3 and "1500L" not in DR,
     "G3 the three breakdown passes are bounded to 300 ms (resumable)")
need("trimProfileCacheDir" in TAB and "containerProfileCacheDir(c, profileDir)" in TAB
     and "deleteTree(cd)" in TAB,
     "G4 profile trim also clears the REAL cache dir (cacheDir/Profile N)")
need("MAX_BYTES - 64L * 1024L" in FV and 'endsWith(".miss")' in FV
     and 'favicons evict freedBytes=$freed' in FV and 'total=${totalKb}kb"' in FV,
     "G5 favicon sweep aims 64 KB under the cap + trims .miss + logs the resulting class size")
need('cn == "crash" -> "crash"' in ST, "G6 StorageTruth counts crash in its own class")

print("H. THE FENCES")
need("python3 scripts/test_v1531.py" in EXE
     and EXE.index("test_v1530.py ||") < EXE.index("test_v1531.py ||"),
     "H1 release.sh wires test_v1531 after test_v1530")
need(os.path.isfile(os.path.join(ROOT, "scripts", "test_v1531.py")),
     "H2 the beta110 rung exists")
need(os.path.isfile(os.path.join(ROOT, "scripts", "repin_gates_1531.py")),
     "H3 the beta110 repin sweep exists")
need(os.path.isfile(os.path.join(ROOT, "scripts", "v1437b110", "WASM_VERDICT.md")),
     "H4 evidence dir scripts/v1437b110 carries the verdict")

if FAILS:
    print("\nRED %d — the v1.4.37-beta110 probe fails" % len(FAILS))
    sys.exit(1)
print("\nALL GREEN — the v1.4.37-beta110 probe passes")
