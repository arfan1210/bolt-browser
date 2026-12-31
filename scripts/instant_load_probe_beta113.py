#!/usr/bin/env python3
"""instant_load_probe_beta114.py — v1.4.37-beta113 (THE VOICE-ENGINE
SLIM-DOWN + VOICE-UI REDESIGN + SPLIT-EXIT CLEANUP + SEARCH/DOWNLOADS/
SHORTCUTS POLISH ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the published beta112 tree (1394fd6b: the split
exit left chromeHidden set + the always-visible FAB as the only way back
out of fullscreen; BOTH moonshine engines shipped with the base one
unusably slow and one model corrupted on the owner's device; the voice
overlay was the old oval/blob card with tier chips; network suggestions
carried no fill arrow; the in-group shortcut 3-dot was a dark surface2
slab reading as a solid black dot) — GREEN on the fixed tree.

Section A is the PUBLISH GATE: RED until zai-B's version ceremony (the
versionCode/name bump + the CHANGELOG entry + the test_v1534 rung +
the repin sweep) — that is by design; every other section is GREEN on
the round's tree. Section G is the P6 placeholder: zai-B adds its
needles when P6 (the true on-disk downloads rename) lands — the probe
grows with the round. An optional tree path argument runs it against
another checkout (used for the RED proof on the beta112 head)."""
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


def _slice(text, a, b, n=9000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


def _file(p):
    return os.path.exists(os.path.join(TREE, p))


def _code_has(text, needle):
    """true when `needle` appears on a NON-comment line (the honest
    form of a reachability check: corpse-explaining comments don't
    count; live code does)."""
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("*") or s.startswith("//") or s.startswith("/*"):
            continue
        if needle in ln:
            return True
    return False


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FULL = rd("app/src/main/java/com/bolt/browser/util/Fullscreen.kt")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SPB = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
CFT = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
VMT = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")
VOST = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
SDT = rd("app/src/test/java/com/bolt/browser/ui/SdFolderDotTest.java")
SFT = rd("app/src/test/java/com/bolt/browser/ui/SuggestFillTest.java")
DE = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
DLA = rd("app/src/main/java/com/bolt/browser/ui/DlAdapter.kt")
DRT = rd("app/src/test/java/com/bolt/browser/core/DownloadRenameTest.java")
RELEASE = rd("scripts/release.sh")

print("A. THE PUBLISH GATE (zai-B's version ceremony — RED until then, by design)")
need("versionCode 261" in GRADLE and 'versionName "1.4.37-beta114"' in GRADLE,
     "A1 versionCode 261 / 1.4.37-beta114")
need("## [1.4.37-beta114]" in CHANGELOG, "A2 the CHANGELOG carries the beta113 entry")
need(_file("scripts/test_v1534.py") and "test_v1534" in RELEASE,
     "A3 the new rung test_v1534.py exists and is wired into release.sh")

print("B. P1 THE SPLIT-EXIT CLEANUP (owner a)")
_rest = _slice(BA, "protected void exitSplitView(boolean toast)", "protected void", 30000)
need("split exit cleanup views=" in _rest,
     "B1 the exit's diag names every restored view (the corpse's proving line)")
need("chromeHidden = false" in _rest and 'prefs.set("chromeHidden", false)' in _rest,
     "B2 the hidden-chrome state dies with the split (pref + memory)")
need("tg.setVisibility(View.VISIBLE)" in _rest and "bb.setVisibility(View.VISIBLE)" in _rest
     and "barsShown = true" in _rest,
     "B3 the top/bottom bars re-assert VISIBLE at translation 0")
need("setupHoverButton()" in _rest,
     "B4 the hover button re-arms on exit (the draggable law survives)")
_door = _slice(BA, "protected void syncHoverDoor(", "protected void", 4000)
need("hoverBtn.setVisible(fabOn && customView == null" in _door
     and "(chromeHidden || splitFullscreen || fullscreenOn())" in _door,
     "B5 syncHoverDoor is THE visibility law (hidden OR splitFullscreen -> the door)")
need("fun shown(): Boolean" in FULL,
     "B6 Fullscreen.shown() reports the door's state")
need("exitSplit_fullRestore_noHoverButtonNoHiddenChrome" in SPB
     and "splitFullscreen_showsTheRestoreDoor_restoredChromeHidesIt" in SPB,
     "B7 the SplitPaneBarsTest laws (2 new)")
need("restore-door law" in CFT or "RESTORE-DOOR LAW" in CFT,
     "B8 ChromeFabTest re-pointed to the restore-door law (dated)")

print("C. P2 MOONSHINE RETIRED (owner b)")
need(not _file("app/src/main/java/com/bolt/browser/util/VoiceWasm.kt"),
     "C1 VoiceWasm.kt is deleted from the tree")
need(not _code_has(VS, "VoiceWasm.") and not _code_has(VS, "startWasm")
     and not _code_has(VS, "stopAndDecode("),
     "C2 no wasm lane reference survives in live VoiceSearch code (comments don't count; stopAndDecodeTiny is the TinyASR lane's own)")
need('Prefs.get(c).s("voiceBackend", "tinyasr") == "tinyasr"' in TA,
     "C3 TinyASR is the recommended default (isActive reads tinyasr)")
need("fun purgeMoonshine(" in TA and "fun migrateLegacyVoicePrefs(" in TA,
     "C4 the upgrade purge + the legacy-pref migration live in TinyAsr")
need("TinyAsr.purgeMoonshine(app)" in DR and "TinyAsr.migrateLegacyVoicePrefs(app)" in DR
     and '"voice moonshine purge freedBytes="' in DR,
     "C5 the deep-reclaim pass runs the purge + names it with bytes")
need("!com.bolt.browser.util.TinyAsr.keepModels(app)" in DW
     and "TinyAsr.deleteAll(app)" in DW and '"voice evict shutdown freedBytes="' in DW,
     "C6 close-Bolt evicts the models unless the user keeps them")
# the no-moonshine-reachable needle (zai-B's flag, answered): the last
# user-facing string went with e287c71b's fix; the remaining mentions in
# source are comments + the functional purge path.
need('"Moonshine and TinyASR' not in VS and "TinyASR downloads once and runs on this" in VS,
     "C7 no moonshine string is reachable in the voice UI (the honest-fail sheet names TinyASR)")
need("The phone's offline engine first, TinyASR behind it" in SI,
     "C8 the ENGINES sheet names the new default")
need("moonshinePurge_deletesEveryMoonshineFile_includingCorrupted" in VMT
     and "legacyVoicePrefs_migrateToTheTinyAsrDefault" in VMT,
     "C9 VoiceModelsTest proves the purge + the migration on disk")

print("D. P3 THE GEMINI-SPEC VOICE SHEET (owner c)")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need('tinyLabel.text = "TinyASR"' in VS and 'sysLabel.text = "System"' in VS,
     "D1 the two-option selector capsule with its exact (short beta115) labels")
need('"Live Transcript"' in VS and "Transcribing speech in real-time" in VS
     and "Tap text to edit" in VS,
     "D2 the Live Transcript card + its footer (never 'Translating')")
need('"Pause or resume listening"' in VS and '"Tap to pause"' in VS
     and '"Tap to resume"' in VS,
     "D3 the coral mic's pause/resume affordances")
need("private fun outlinePill(" in VS and "private fun positionCoralPill(" in VS
     and "private fun togglePause(" in VS and "private fun enterEditing(" in VS
     and "caretTick" in VS,
     "D4 the machinery: pills, the sliding coral pill, pause-without-discard, edit, caret")
need("0xFF5E94F5" in VS and "0xFF8378EC" in VS,
     "D5 the WaveView restyle: the blue-violet-coral spectrum gradient")
need("resumePrefix" in VS,
     "D6 the resume prefix — pause never discards, resume continues")
need("theSheetCarriesTheGeminiAnatomy" in VOST
     and "theMicTogglesPause_resumeKeepsTheTranscript" in VOST
     and "clearEmptiesTheTranscript" in VOST,
     "D7 VoiceOverlaySheetTest drives the REAL overlay (3 laws)")

print("E. P7 THE IN-GROUP 3-DOT (owner f, zai-B)")
need("more.setColorFilter(Fx.txt(this))" in BA and '"Shortcut menu"' in BA,
     "E1 the circle survives + the glyph rides the live text token")
need(not _code_has(BA, "Ui.iconify(more, false)"),
     "E2 the iconify slab call is gone (the black blob's root cause)")
need("Fx.dp(this, 24), Fx.dp(this, 24)" in BA,
     "E3 the 24dp touch target")
need("the owner's black blob" in SDT.lower() or "black blob" in SDT.lower(),
     "E4 SdFolderDotTest pins the corpse")

print("F. P5 THE NET-COMPLETION FILL (owner d, zai-B)")
need('"webq:" + s' in BA and 'action.startsWith("webq:")' in BA,
     "F1 network completions carry their own webq action type")
need('fillSrc = "net"' in BA and '"omnibox fill src=" + src' in BA,
     "F2 the fill's diag names its source (net|local)")
need('else if (u.startsWith("webq:")) loadInTab(u.substring(5))' in BA,
     "F3 the row BODY still navigates the completion")
need("SuggestFillTest" in SFT,
     "F4 SuggestFillTest drives the real adapter path")

print("G. P6 THE TRUE ON-DISK RENAME (owner e, zai-B)")
need("public int rename(long id, String rawName)" in DE and "REN_COLLISION" in DE,
     "G1 DownloadEngine.rename with its honest answer codes")
need("DocumentsContract.renameDocument" in DE and "src.renameTo(dst)" in DE,
     "G2 the DISK file moves (SAF renameDocument + File.renameTo)")
need("if (dst.exists() && !dst.equals(src)) return REN_COLLISION;" in DE,
     "G3 the collision is refused BEFORE the move (renameTo would replace)")
need("od > 0 && nn.lastIndexOf('.') < 0" in DE,
     "G4 the extension is kept when the owner did not retype it")
need("it.name = nn;" in DE and "persist();" in DE and "dl rename ok=1 old=" in DE,
     "G5 the record + downloads.json follow in the same pass (the proving diag)")
need("renameDialog(act, it)" in DLA and "Ui.inputSheet" in DLA,
     "G6 the DONE sheet carries the rename act + its input sheet")
need("when (eng.rename(it.id, nn))" in DLA and "REN_COLLISION ->" in DLA,
     "G7 every refusal answers with its own honest toast")
need("movesTheRealFile_andTheRecordFollows" in DRT
     and "REN_COLLISION, eng.rename" in DRT,
     "G8 DownloadRenameTest drives the real file move + the persistence follow")

print()
if FAILS:
    print("RED %d — the beta113 laws are absent (pristine beta112 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta113 probe passes on this tree")
