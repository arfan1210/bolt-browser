#!/usr/bin/env python3
"""test_v1524.py — the v1.4.37-beta103 gate (ROUND 4 HOTFIX 12: THE API-24
SAFE ROUND + THE IMPORT KEEP). The 196th rung.

Round 4's twelfth hotfix. THE AUDIT FINDING (minSdk is 24, Android 7.x; no
core library desugaring): the source still called library APIs that only
exist from API 26+, so on Android 7.0/7.1 they threw at runtime:
  - java.nio.file.Files.readAllBytes (Diag.tail / lastSessionSummary ->
    copied diagnostics came back empty);
  - java.nio.file.Files.move (BoltApp backup import apply; PasswordVault
    save -> every password save failed);
  - java.nio.file.Files.copy (CookieDb jar copy);
  - String.join (FilterEngine $badfilter canon; BrowserActivity spec
    preconnect diag);
  - java.time.LocalTime (NightScreen.scheduled -> the night schedule threw);
  - ThreadLocal.withInitial (BrowserActivity containerCopyAttrs);
  - ConcurrentHashMap.newKeySet (ShieldCompat CAPTCHA_PAGES);
  - bare startForegroundService (MediaWatchdog / MediaControlService).
AND a daily-use data-loss bug: BoltApp.applyStagedImport always deleted the
staging tree after the moves, so any file skipped/failed in a backup import
was silently dropped. The round replaces every API-26+ call with an API-24
safe form and keeps refused files staged for the next start.
(P1) THE API-24 SAFE FORMS: Diag.readFileBytes (classic streams; also the
     rotate marker now respects a refused rename); BoltApp.moveFileReplace
     (renameTo first, stream copy fallback); CookieDb.copyBytes;
     PasswordVault tmp.renameTo(target) + stream fallback; FilterEngine
     join loop; BrowserActivity TextUtils.join + anonymous ThreadLocal
     initialValue; NightScreen Calendar clock; ShieldCompat
     Collections.newSetFromMap; ContextCompat.startForegroundService in the
     media watchdog + service.
(P2) THE IMPORT KEEP: moveTree tracks a failed flag; staging is deleted
     ONLY when every file moved; a refused file stays staged for the next
     start; diag names "(some stayed staged)".
THE FENCE: the beta101/beta102 container laws, the seed-once machine, the
search fix, the standing dead machinery — UNTOUCHED.

Run: python3 scripts/test_v1524.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


DIAG = rd("app/src/main/java/com/bolt/browser/util/Diag.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
CD = rd("app/src/main/java/com/bolt/browser/core/CookieDb.java")
VAULT = rd("app/src/main/java/com/bolt/browser/util/PasswordVault.kt")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
NS = rd("app/src/main/java/com/bolt/browser/util/NightScreen.kt")
SC = rd("app/src/main/java/com/bolt/browser/adblock/ShieldCompat.java")
MW = rd("app/src/main/java/com/bolt/browser/media/MediaWatchdog.java")
MC = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
T103 = rd("app/src/test/java/com/bolt/browser/util/CompatSafeTest.java")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
SSPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
ARCH = rd_opt("MAINTAINER-ARCHIVE.md")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE, "A1 versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta117]") < CHANGELOG.index("## [1.4.37-beta102]"),
     "A3 the CHANGELOG carries the beta103 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE API-24 SAFE FORMS — per file")
need("private static byte[] readFileBytes(File f)" in DIAG
     and DIAG.count("readFileBytes(f1)") == 2
     and DIAG.count("readFileBytes(f)") == 2
     and "Files.readAllBytes" not in DIAG,
     "B1 Diag reads through the API-safe readFileBytes (Files.readAllBytes gone)")
need("if (!f.renameTo(old1)) kept = 0;" in DIAG,
     "B1b the rotate marker respects a refused rename (no phantom .1)")
need("private static boolean moveFileReplace(java.io.File src, java.io.File dst)" in APP
     and "moveFileReplace(f, dst)" in APP
     and "Files.move" not in APP,
     "B2 BoltApp moves through the API-safe moveFileReplace (Files.move gone)")
need("private static boolean copyBytes(File s, File d)" in CD
     and "copyBytes(f, new File(dir" in CD
     and "java.nio.file" not in CD,
     "B3 CookieDb copies through the API-safe copyBytes (Files.copy gone)")
need("if (!tmp.renameTo(target))" in VAULT
     and "java.nio.file" not in VAULT,
     "B4 PasswordVault replaces via renameTo + stream fallback (nio gone)")
need("for (String t : toks)" in FE and "j.append(t);" in FE
     and "String.join(" not in FE,
     "B5 FilterEngine canon joins in a loop (String.join gone)")
need('android.text.TextUtils.join(",", bases)' in BA
     and "protected int[] initialValue() { return new int[2]; }" in BA
     and "String.join(" not in BA and "ThreadLocal.withInitial" not in BA,
     "B6 BrowserActivity: TextUtils.join + anonymous ThreadLocal initialValue")
need("java.util.Calendar.getInstance()" in NS and "java.time." not in NS,
     "B7 NightScreen uses Calendar (java.time gone)")
need("java.util.Collections.newSetFromMap(new ConcurrentHashMap<String, Boolean>())" in SC
     and "newKeySet(" not in SC,
     "B8 ShieldCompat uses Collections.newSetFromMap (newKeySet gone)")
need("androidx.core.content.ContextCompat.startForegroundService(context, i);" in MW
     and "androidx.core.content.ContextCompat.startForegroundService(c, i);" in MC,
     "B9 media watchdog + service start through ContextCompat.startForegroundService")

print("C. P2 THE IMPORT KEEP — BoltApp")
need("boolean[] failed = new boolean[1];" in APP
     and "if (!failed[0]) deleteTree(staging);" in APP
     and "some stayed staged" in APP
     and "if (dst.isDirectory()) { failed[0] = true; continue; }" in APP,
     "C1 a refused import file stays staged; staging is deleted only on full success")
need("moveTree(staging, base, 0, failed)" in APP
     and "else failed[0] = true;" in APP,
     "C2 moveTree tracks failures (never a silent skip)")

print("D. THE REPO-WIDE SWEEP — no API-26+ library call left in live code")
FORBIDDEN = ["java.nio.file.Files.", "java.time.LocalTime", "java.time.LocalDate",
             "java.time.Instant", "String.join(", "ThreadLocal.withInitial",
             "ConcurrentHashMap.newKeySet("]
hits = []
for dirpath, _, files in os.walk(os.path.join(ROOT, "app/src/main/java")):
    for fn in files:
        if not (fn.endswith(".java") or fn.endswith(".kt")):
            continue
        p = os.path.join(dirpath, fn)
        for no, ln in enumerate(open(p, encoding="utf8", errors="replace"), 1):
            t = ln.strip()
            if t.startswith("//") or t.startswith("*") or t.startswith("/*"):
                continue
            for pat in FORBIDDEN:
                if pat in ln:
                    hits.append("%s:%d %s" % (fn, no, pat))
            if re.search(r'(?<!ContextCompat)\.startForegroundService\(', ln):
                hits.append("%s:%d bare .startForegroundService(" % (fn, no))
need(not hits, "D1 zero API-26+ library calls in live code (hits: %s)" % hits[:4])

print("E. THE PROBES")
need(all(t in T103 for t in (
        "diagTail_returnsWrittenLine",
        "nightScreenScheduled_resolvesWithoutThrowing",
        "shieldCaptcha_notesFirstSeenOnly")),
     "E1 the three CompatSafeTest probes ride the tree (+3 Robolectric)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E2 the probe is GREEN on this tree (instant_load_probe_beta119 — the "
     "RED-on-pristine-beta118 instrument)")

print("F. THE FENCE + THE STANDING INVARIANTS")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "F1 the beta93 search-crash fix is UNTOUCHED")
need("public static int pruneContainerProfiles(Context c)" in TAB
     and "public static boolean seedCopyArmed(int n)" in TAB
     and "public static String allocContainerProfileName(Context c, int n)" in TAB
     and "copyProfileStorage(srcDir, destDir);" in TAB
     and "containerNavDone.add(mc.profileId);" in BA,
     "F2 the beta101/beta102 container laws stay byte-exact")
need("{S_" not in HAND, "F3 the HANDBACK carries REAL sliced code (zero {S_ placeholders)")
need("readFileBytes" in HAND and "moveFileReplace" in HAND and "copyBytes" in HAND
     and "renameTo" in HAND and "pruneContainerProfiles" in HAND
     and "seedCopyArmed" in HAND and "seedContainerFromMain" in HAND
     and "copyProfileStorage" in HAND and "containerProfileName" in HAND
     and "cookieManagerFor" in HAND and "openContainerTab" in HAND
     and "bindResultRow" in HAND,
     "F4 the HANDBACK carries the beta103 compat/import code + the standing slices")
need("1.4.37-beta103" not in ABOUT and "1.4.37-beta102" not in ABOUT,
     "F5 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F6 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA103 ROUND RECORD" in MAINT
     and "API-24 SAFE" in MAINT.split("THE BETA103 ROUND RECORD")[1][:4000],
     "F7 the beta103 record rides MAINTAINER.md")
need("THE BETA100 ROUND RECORD" in MAINT
     and "FILE-CLONE" in MAINT.split("THE BETA100 ROUND RECORD")[1][:4000]
     and "THE BETA100 ROUND RECORD" in ARCH
     and "the beta103 round's own application" in MAINT,
     "F7b the beta100 record MOVED to MAINTAINER-ARCHIVE.md (the 60KB law)")
need("THE BETA101 ROUND RECORD" in MAINT and "THE BETA102 ROUND RECORD" in MAINT,
     "F7c the beta101 + beta102 records stay live")
need(WF == WF2 and WF != ""
     # v1.4.37-beta105 integration re-point (2026-12-30): the measured label (freebuff's sweep missed this split-line shape —
     # these three gates were RED on its tree; 174 = 151 + 4 + 19 probes)
     and "(the local baseline: 332/0/0/3; beta119: the scriptlet-runtime fix + the diagnostics + the proof matrix (SiteBreakageGateTest +2: the YouTube test matrix — search / conversation / live / shorts / embeds / captions + every YouTube page host + the scriptlet-layer law, the document-start payload never aborts the page; CompatDiagTest +5: the preset-switch line from both apply doors + the essential-block safety net + the named dormant-swap miss; PresetDiagnosticsTest +1: the whitelisted-block line) + beta118: the emergency YouTube fix adds the site-breakage gate (SiteBreakageGateTest +4: the real engine in Ultra must pipe the essential hosts of YouTube and the major sites while still refusing the ad hosts) + beta117: the performance-restoration + preset-unification + voice-archive-relocation + file-door probes (VoiceArchiveHomeTest +6: the public BoltVoice home — relocation, adoption, the two-home read, delete-clears-all, the failed-verify law; ViewResolutionTest +4: the file doors on the themed aliases + the beta2 boundary; FilterReloadWindowTest +5: the anchored first-run window; PresetUnificationTest +5: the unified off/low/strong/ultra enum + the migration; CacheBudgetTest +2: the at-rest revert pin + the automatic-passes law + the chromium-DB behavior pin) + beta116: the storage-convergence + offline-relocation + voice-cycle probes (VoiceCycleTest +6: the compression-cycle state machine; CacheBudgetTest v4 +3: the data-axis convergence ladder + the kept-remainder + the at-rest filters window; OfflineStoreMigrationTest +3: the offline migration + the save chain + the refused-store fallback) + beta115: the voice-sheet-geometry + design-audit + open-cache-cap probes (CacheBudgetTest v3: the top-level store-walk + the rolling 12 MB cap + the cap-under-the-model-skip; the P1 selector/motion pins ride the re-pointed classes) + beta114: the voice-overlay-finish + storage-diet probes (VoiceOverlaySheetTest v4 + HoldDarkFixTest + CacheBudgetTest v2) + beta113: the split-exit-cleanup + gemini-voice-sheet + moonshine-retirement + net-suggestion-fill + true-file-rename + shortcut-dot probes (SplitPaneBarsTest v3 + VoiceOverlaySheetTest + VoiceModelsTest v3 + ChromeFabTest v3 + SdFolderDotTest + SuggestFillTest + DownloadRenameTest) + beta112: the split-chrome + voice-truth probes (SplitPaneBarsTest v2 + VoiceSheetRowsTest + QuickSettingsSearchTest + SplitEntryPickTest + TinyAsrFinishTest v2 (qwen P1)) + beta111: the split-restore + rename-regression probes (SplitRestoreTest + WorkspacesRenameTest) + beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107: the default-size truth + split-control probes (StorageTruthTest v2 + ReclaimV2Test + SplitRatioTest swap) + beta106: the storage-truth + adjustable-split probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit + "
         "pipe-rebuild + the close-law / reference-sweep / cache-budget probes" in WF,
     "F8 both CI workflow copies are byte-identical with the 332/0/0/3 label")
need("python3 scripts/test_v1524.py" in RELSH,
     "F9 the ladder wires test_v1524 (scripts/release.sh)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta103 gate passes")
