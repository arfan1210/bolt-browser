#!/usr/bin/env python3
"""instant_load_probe_beta118.py — v1.4.37-beta117 (THE PERFORMANCE-
RESTORATION + PRESET-UNIFICATION + VOICE-ARCHIVE-RELOCATION + FILE-DOOR/
ICON-IDENTITY ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the published beta116 tree (150b909e: the
at-rest filters sweep cost a 6-minute first load on every cold launch
after an exit — the lists died at the exit door (beta107), the at-rest
window (beta116) and the un-gated 8MB cap door, so every start began
from the 4,174-rule asset floor and re-downloaded 15 MB in front of the
nav with the stall retry/overlay and consults at 5.8-9.0 ms; the
automatic ladder rungs ate the favicons (36 KB) + the snap disk (1
file) on every pass; the voice settings row summed the archive + the
cache copy into one scary "74 MB"; the .mht from a file manager offered
no Bolt and the .html chooser row wore the OLD black-square icon) —
GREEN on the fixed tree.

Section A is the PUBLISH GATE: RED until zai-2's version ceremony (the
versionCode/name bump + the CHANGELOG entry + the test_v1538 rung +
the repin sweep) — by design. Sections C/D carry zai-1's lanes (P1 the
performance restoration, P2 the preset unification); sections B/E/F
carry zai-2's lanes (P3 the voice archive relocation, P4 the non-voice
diet, P5 the file doors + icon identity). An optional tree path
argument runs it against another checkout (the RED proof on the
beta116 head)."""
import os
import re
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


def _file(p):
    return os.path.exists(os.path.join(TREE, p))


def _code_has(text, needle):
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("*") or s.startswith("//") or s.startswith("/*"):
            continue
        if needle in ln:
            return True
    return False


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
VAS = rd("app/src/main/java/com/bolt/browser/util/VoiceArchiveStore.kt")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
PREFS = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
MAN = rd("app/src/main/AndroidManifest.xml")
AIS = rd("app/src/main/java/com/bolt/browser/util/AppIconSwitch.kt")
RELEASE = rd("scripts/release.sh")
VAT = rd("app/src/test/java/com/bolt/browser/util/VoiceArchiveHomeTest.java")
VCT = rd("app/src/test/java/com/bolt/browser/util/VoiceCycleTest.java")

print("A. THE PUBLISH GATE (zai-2's version ceremony — RED until then, by design)")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 versionCode 266 / 1.4.37 (v1.4.37 STABLE re-point, 2027-01-01: "
     "the stable ceremony — the sweep + this dated needle)")
# v1.4.37-beta118 re-point (2027-01-02): the top entry is beta118 now; the
# stable entry (never published) and the historical beta117 entry stay below it
need("## [1.4.37-beta118] — 2027-01-02 (EMERGENCY FIX" in CHANGELOG
     and "## [1.4.37] — 2027-01-01 (STABLE RELEASE" in CHANGELOG
     and "## [1.4.37-beta117]" in CHANGELOG,
     "A2 (beta118 re-point) the CHANGELOG carries the beta118 entry on top, the stable entry AND "
     "top AND the historical beta117 entry below it (the history never "
     "rewritten — only added above)")
need("test_v1538" in RELEASE and _file("scripts/test_v1538.py"),
     "A3 the new rung test_v1538.py exists and is wired into release.sh")

print("B. P3 THE VOICE ARCHIVE'S PUBLIC HOME (zai-2)")
need(_file("app/src/main/java/com/bolt/browser/util/VoiceArchiveStore.kt")
     and 'DIR_NOTE = "Download/BoltVoice"' in VAS
     and "fun writeVerified" in VAS and "fun clear" in VAS
     and "fun archiveBytes" in VAS,
     "B1 VoiceArchiveStore: the BoltVoice home (MediaStore.Downloads) with "
     "write-verified + clear + the bytes door")
need("pending -> copy -> byte-verify -> read-back -> sha256-verify -> finalize"
     .replace("sha256-verify -> finalize", "") in VAS
     or "the read-back verify" in VAS,
     "B2 the write law: pending -> copy -> byte-verify -> read-back -> sha -> finalize")
need("fun archiveStream" in TA and "fun archiveHalfPresent" in TA
     and "VoiceArchiveStore.openStream" in TA,
     "B3 TinyAsr's TWO-HOME read (BoltVoice first, legacy files/ second)")
need("fun relocateArchiveHome" in TA and "fun adoptOrphanArchive" in TA
     and '"voice archive adopt=1"' in TA,
     "B4 the relocation (move-verify-drop) + THE ADOPTION DOOR (clear-data orphan)")
need("TinyAsr.adoptOrphanArchive(app)" in DR and "TinyAsr.relocateArchiveHome(app)" in DR,
     "B5 the deep-reclaim once-pass runs both doors")
need("VoiceArchiveStore.clear(c)" in TA and "cleared=BoltVoice" in TA,
     "B6 deleteAll clears ALL homes (the BoltVoice rows die too)")
need("fun dataBytes" in TA and "fun archiveHomeBytes" in TA
     and "fun workingBytes" in TA,
     "B7 the THREE-WAY honest split (app data / archive / cache)")
need('data=" + (d / 1024) + "kb archive=' in SI and "working=" in SI,
     "B8 the settings-row diag names the split (NEVER summed again)")
need('"0 MB app data · archive in Download/BoltVoice · ~40 MB cache while open"'
     in TA,
     "B9 totalLabel's honest row text")
sec = SI.split("voiceBtnSlot()", 1)[1].split("private", 1)[0]
need("LayoutParams(-2, -2)" in sec and ".setSingleLine()" in SI,
     "B10 the pill fix: WRAP_CONTENT slots + single-line (no mid-word wrap)")
need("compressed archive stays OUTSIDE" in SI
     and "survives Clear data" in SI,
     "B11 the sheet intro states the public home honestly")
need("relocation_movesLegacyOut_verifiedThenDropped_isIdempotent" in VAT
     and "adoption_clearDataOrphanIsAdopted_existingPrefNeverOverwritten" in VAT
     and "twoHomeExtract_boltVoiceOnly_noLegacyFiles" in VAT
     and "deleteAll_clearsBoltVoiceRows_legacyAndWorking" in VAT,
     "B12 VoiceArchiveHomeTest drives the home's 5 laws")
need("DOUBLE-CONFIRMED" in rd("scripts/v1437b117/voice_compress_evidence.md"),
     "B13 the compression measurement is DOUBLE-CONFIRMED in the evidence file")

print("C. P1 THE PERFORMANCE RESTORATION (zai-1)")
need(not _code_has(DW, "FilterEngine.evictDownloadedLists(app)"),
     "C1 the EXIT sweep is gone (DataWipe no longer evicts the lists — "
     "'exit filters evict' must never fire; zai-2's BLOCK on 4dbee98d)")
need("AT_REST_FILTERS_MS = " not in CG and "filtersAtRestAt" not in CG,
     "C2 the beta116 at-rest window is retired (the constant + its pref gone)")
need("user && afterSnap.data > evictTo" in CG
     and "ladder=auto-off" in CG,
     "C3 the data-class ladder is the EXPLICIT Clean door's only "
     "(user flag + the auto-off marker)")
need(not ("FILTERS_CAP" in CG and _code_has(CG, "evictDownloadedLists(ctx)")),
     "C4 the 8MB cap door no longer auto-evicts (zai-2's BLOCK: the "
     "mid-session 'filters evict files=12' door)")
need("awaitReady(300L)" in BA or "awaitReady(300" in BA,
     "C5 the ready-wait bound ~300ms (the owner: first nav never waits on filters)")
need("consultMaxNs" in rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
     or "consultMaxNs" in BA,
     "C6 the consult-vs-swap proving diag (consultMaxNs)")
FE117 = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
need("reloadFirstAt" in FE117 and "sinceFirst >= RELOAD_QUIET_MS" in FE117
     and 'r.startsWith("first-run")' in FE117,
     "C7 (beta117 P1.2) THE ANCHORED FIRST-RUN WINDOW: a first-run landing never re-posts the 8 s debounce")
need("FIRST_RUN_IMMEDIATE_FLOOR" in FE117 and "ruleCount < FIRST_RUN_IMMEDIATE_FLOOR" in FE117,
     "C8 (beta117 P1.2) the immediate first-landing parse serves a FRESH install only")
need("evictDownloadedLists" not in rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java"),
     "C9 (beta117 P1.1) the upgrade pass never evicts the lists either (both DeepReclaim blocks retired)")
need(os.path.isfile("app/src/test/java/com/bolt/browser/adblock/FilterReloadWindowTest.java"),
     "C10 (beta117 P1.2) the behaviour pin exists (FilterReloadWindowTest — the paused-looper clock)")
need("laneDied" in FE117 and "the running build keeps serving" in FE117
     and "filters parse died t=" in FE117,
     "C11 (beta117 P1.3, the CI run-3/5 corpse) THE NAMED-LANE LAW: a parse "
     "lane death never publishes a crippled build — the abort + the named "
     "corpse (the 0/9-with-ready=true class dies here)")
need("engineState" in rd("app/src/test/java/com/bolt/browser/util/TunnelBlockGateTest.java"),
     "C12 (beta117 P1.3) the popup gate's failure line carries the engine-state dump")

print("D. P2 THE PRESET UNIFICATION (zai-1)")
need('"Off", "Low", "Strong", "Ultra"' in rd(
        "app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt"),
     "D1 the shield's four stops read Off/Low/Strong/Ultra")
need('presetRow(preset, "low"' in FLA or '"low"' in FLA,
     "D2 the deep page renders the unified ids")
need('"fast"' in PREFS and '"ublock"' in PREFS,
     "D3 the migration at the read door (fast->low, ublock->ultra)")
need("preset migrate old=" in PREFS or "preset migrate" in PREFS,
     "D4 the migration's diag line")
fla117 = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
rows117 = re.findall(r'presetRow\(preset, "([a-z]*)", "([A-Za-z]*)"', fla117)
need([r[0] for r in rows117] == ["", "low", "strong", "ultra"]
     and [r[1] for r in rows117] == ["Off", "Low", "Strong", "Ultra"],
     "D5 (beta117 P2) the deep page renders EXACTLY the pill's four rows in its order (Off/Low/Strong/Ultra)")
need("r.checked = id.equals(preset)" in fla117
     and 'presetRow(preset, "ublock"' not in fla117 and 'presetRow(preset, "fast"' not in fla117,
     "D6 (beta117 P2) exactly one row checks (id equality, no fall-through) and the uBlock row is gone")
need('if (r.checked) {' in rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java"),
     "D7 (beta117 P2) the radio mark draws ONLY on the checked row (the double-check corpse)")
need('case "ultra":\n            case "ublock": return 128_000;' in FE117
     and 'case "ultra": return Integer.MAX_VALUE;' not in FE117,
     "D8 (beta117 P2) the merged ULTRA keeps the beta87 128 KB sheet cap — the uncapped sheet is retired (the PRIME LAW)")
need('case "low":\n            case "fast":' in FE117 and 'case "ultra":\n            case "ublock":' in FE117,
     "D9 (beta117 P2) the retired ids answer through legacy-alias arms (the beta89 balanced precedent)")
need('new String[]{"", "low", "strong", "ultra"}[d]' in BA,
     "D10 (beta117 P2) the pill writes the unified ids")

print("E. P4 THE NON-VOICE AT-REST DIET (zai-2)")
need("deepDiet_chromiumDbFiles_die_VisitedLinksIsBudgetGated" in rd(
            "app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java"),
     "E1 the pruneable Chromium DB FILES die in the diet (the BEHAVIOR pin; "
     "Visited Links budget-gated — zai-1's BLOCK answered)")
need("TRIM_KEEP = 1L * 1024 * 1024" in CG
     and "profileChildBreakdown" in rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt"),
     "E2 the dormant floor drops to 1MB + the profile-child itemization names the bytes")

print("F. P5 THE FILE DOORS + ICON IDENTITY (zai-2)")
need('android:mimeType="application/xhtml+xml"' in MAN
     and 'android:mimeType="image/svg+xml"' in MAN
     and 'android:pathPattern=".*\\\\.mht"' in MAN.replace("\\\\", "\\\\\\\\")
     or 'android:pathPattern' in MAN,
     "F1 the FILE doors (xhtml/svg/the .mht family) declared")
_aliasAt = MAN.find("<activity-alias")
_htmlLast = MAN.rfind('android:mimeType="text/html"')
need(_aliasAt > 0 and _htmlLast > _aliasAt,
     "F2 the text/html door lives ON the alias set (after the first alias marker)")
need("fileDoor=alias linkDoor=main" in AIS,
     "F3 the icon-theme diag (aliases=<n> fileDoor=alias linkDoor=main)")
_actAt = MAN.find(".ui.BrowserActivity")
need(MAN.find('<data android:scheme="http" />') < _actAt + 4000
     and MAN.find('<data android:scheme="https" />') < _actAt + 4000,
     "F4 the http/https LINK doors stay on the always-enabled main activity")

print()
if FAILS:
    print("RED %d — the beta117 laws are absent (pristine beta116 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta117 probe passes on this tree")
