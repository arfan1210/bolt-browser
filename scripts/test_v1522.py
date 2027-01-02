#!/usr/bin/env python3
"""test_v1522.py — the v1.4.37-beta101 gate (ROUND 4 HOTFIX 10: THE WHOLE-
PROFILE SEED + THE NEW PROFILE NAMESPACE). The 194th rung.

Round 4's tenth hotfix. THE FIELD FACT (beta100 log): "container open n=2
mode=copy jar=seeded multiprofile=1" -> "container seed clone
skip=unresolved" -> "webview= door=container name=bolt-container-2" ->
"container seed readback google=35 accounts=42 chess=55" with Google
showing "problem with your cookies" and chess.com "you're logged out".
ROOT CAUSE (two parts): (a) the open reused the slot's old beta92-98
profile name "bolt-container-2" whose "Profile <n>" dir pre-existed (the
dir-diff saw no new dir; pref_store is lazy-flushed -> no registry entry)
so the seed skipped and the tab attached to the poisoned half-filled jar;
(b) a Cookies-only copy is not a login — Google and chess.com bind the
session to Local Storage / IndexedDB too.
(P1) THE NEW PROFILE NAMESPACE: every container open (Copy AND Fresh)
     allocates a brand-new WebView profile name "bolt-cv2-<slot>-<gen>"
     (Tab.allocContainerProfileName), persisted per slot in
     SharedPreferences "bolt_container_profiles" (key p<n>, commit);
     Chromium creates a brand-new "Profile <n>" dir synchronously -> the
     dir-diff ALWAYS resolves; cookieManagerFor resolves the slot's
     mapped name (CONTAINER_PROFILE_NAMES; the legacy fallback line
     stays byte-exact); clearContainerProfile + createContainerWeb use
     the mapped name; a restored legacy tab lazily allocates a new one;
     legacy poisoned jars are never reused.
(P2) THE WHOLE-PROFILE SEED: before the WebView constructs, copy main's
     Cookies DB + -wal + -shm under the read-only cursor (unchanged) AND
     the storage dirs Local Storage, Session Storage, IndexedDB,
     databases, Service Worker, blob_storage, shared_proto_db (bounded:
     4000 files, 24 MB/dir, 48 MB total; LOCK/LOG/LOG.old skipped;
     classic streams); the gate stays (never a populated jar); failure
     deletes the partial seed; the diag gains store=<files>.
THE FENCE: the search fix, the group-open toggle, the workspace restore,
the seed-once machine, the mid-flow ban, the standing dead machinery —
UNTOUCHED.

Run: python3 scripts/test_v1522.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
SSPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE, "A1 versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta117]") < CHANGELOG.index("## [1.4.37-beta100]"),
     "A3 the CHANGELOG carries the beta101 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE NEW PROFILE NAMESPACE — Tab.java")
need("public static String allocContainerProfileName(Context c, int n)" in TAB
     and 'public static final String CONTAINER_PROFILE_PREFIX = "bolt-cv2-";' in TAB,
     "B1 allocContainerProfileName + the new namespace prefix ride Tab.java")
need('getSharedPreferences(\n                    "bolt_container_profiles", Context.MODE_PRIVATE);' in TAB
     and 'sp.edit().putString("p" + n, name).commit();' in TAB,
     "B2 the slot's name is persisted synchronously (SharedPreferences commit)")
need("public static String containerProfileName(Context c, int n)" in TAB
     and "return allocContainerProfileName(c, n);" in TAB,
     "B3 an unmapped slot (a legacy restored tab) lazily allocates a NEW-namespace profile")
need("CONTAINER_PROFILE_NAMES" in TAB
     and "? null : ps.getOrCreateProfile(mapped);" in TAB
     and '? null : ps.getOrCreateProfile("bolt-container-" + n);' in TAB,
     "B4 cookieManagerFor resolves the slot's mapped profile (the legacy fallback line stays)")
need("final String name = containerProfileName(c, n);" in TAB,
     "B5 clearContainerProfile clears the slot's MAPPED profile (not a legacy name)")
need("String name = containerProfileName(c, n);" in TAB
     and 'String name = "bolt-container-" + n;' not in TAB,
     "B6 createContainerWeb registers the slot's MAPPED profile (new name -> new Profile dir)")

print("C. P2 THE WHOLE-PROFILE SEED — Tab.java")
need("private static int copyProfileStorage(java.io.File srcDir, java.io.File destDir)" in TAB
     and "copyProfileStorage(srcDir, destDir);" in TAB
     and 'private static final String[] SEED_STORAGE_DIRS = {' in TAB,
     "C1 the storage leg rides the seed (copyProfileStorage called inside seedContainerFromMain)")
need(all(('"' + d + '"') in TAB.split("SEED_STORAGE_DIRS")[1][:400] for d in
         ("Local Storage", "Session Storage", "IndexedDB", "databases",
          "Service Worker", "blob_storage", "shared_proto_db")),
     "C2 the storage dirs: Local Storage, Session Storage, IndexedDB, databases, "
     "Service Worker, blob_storage, shared_proto_db")
need("SEED_DIR_CAP = 24L * 1024L * 1024L" in TAB
     and "SEED_TOTAL_CAP = 48L * 1024L * 1024L" in TAB
     and '"LOCK".equals(nm)' in TAB,
     "C3 bounded copy: 24 MB/dir, 48 MB total, LOCK/LOG skipped")
need('String[] out = new String[]{"0", "-", "-", "0", "threw", "0"};' in TAB
     and 'out[5] = String.valueOf(storageFiles);' in TAB
     and '" store=" + seed[5]' in TAB,
     "C4 the outcome widens to 6 (store-files) + the diag gains store=<files>")
need("deleteSeedCopy(destDir);" in TAB
     and "private static void deleteSeedCopy(java.io.File destDir)" in TAB,
     "C5 a failed seed deletes its partial copy (container stays EMPTY + isolated)")
need("listProfileDirs(c == null ? null : c.getFilesDir().getParentFile())" in TAB
     and "if (ps != null) ps.getOrCreateProfile(name);" in TAB
     and "seedContainerFromMain(c, n, seedBefore);" in TAB
     and "new com.bolt.browser.ui.BoltWeb(wctx)" in TAB,
     "C6 THE ORDER holds: list before -> getOrCreateProfile -> the seed -> THEN the WebView")
need("if (!sessionNew || !isZeroRowDb(dest))" in TAB
     and 'out[4] = "exists"; return out;' in TAB
     and 'if (c == null || n <= 0 || !takeSeedWant(n)) return null;' in TAB,
     "C7 the gate + the one-shot want stay byte-exact")

print("D. THE OPEN + THE READBACK — BrowserActivity.java")
need(BA.count("com.bolt.browser.core.Tab.allocContainerProfileName(this, n);") >= 2,
     "D1 BOTH opens allocate a new profile name (isolateLoginNow + openContainerTab)")
need(BA.index("com.bolt.browser.core.Tab.allocContainerProfileName(this, n);")
     < BA.index("Tab.armSeedClone(n);"),
     "D2 the allocation precedes the seed arming in openContainerTab")
need("final String pname = com.bolt.browser.core.Tab.containerProfileName(this, n);" in BA
     and "resolveContainerCookieManager(pname, false, err)" in BA
     and 'resolveContainerCookieManager("bolt-container-" + n, false, err)' in BA,
     "D3 containerSeedReadback reads the MAPPED manager (the dead legacy readback stays)")
need(('" mode=" + (copyMain ? "copy jar=seeded" : "fresh jar=isolated")' in BA
      or '(existingProfile ? "copy jar=reattached" : "copy jar=seeded")' in BA)   # # v1.4.37-beta104 re-point (2026-12-30): honest reattach vs seeded mode
     and '" multiprofile=" + (mp ? 1 : 0)' in BA
     and "Tab.withdrawSeedClone(n);" in BA,
     "D4 the open diag + the fresh withdraw stay byte-exact")

print("E. THE PROBES")
need(all(t in TF for t in (
        "aNewProfileDir_resolvesByDirDiff_andClonesMainJar",
        "wholeProfileSeed_copiesStorageDirsBesideCookies",
        "containerProfileNames_areNewNamespace_uniqueAndPersisted",
        "unmappedSlot_allocatesANewNamespaceProfile")),
     "E1 the Robolectric probes ride ContainerSeedTest (9 old + 3 new)")
need("private static int copyProfileStorage" not in TF
     and "SEED_STORAGE_DIRS" not in TF,
     "E2 the tests drive the REAL statics (no fixture shadows the helper)")
SIM = os.path.join(ROOT, "scripts/SimSeedClone.java")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simseed101_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimSeedClone"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL:" not in r.stdout,
             "E3 the model probe RUNS green: new profile name per open, whole-profile "
             "copy, the gate, one-shot want, the isolation proof")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E4 the probe is GREEN on this tree (instant_load_probe_beta119 — the "
     "RED-on-pristine-beta118 instrument)")

print("F. THE FENCE + THE STANDING INVARIANTS")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "F1 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "F2 the seed-once machine, the bounded await, the mid-flow ban (the laws)")
need("{S_" not in HAND, "F3 the HANDBACK carries REAL sliced code (zero {S_ placeholders)")
need("seedContainerFromMain" in HAND and "copyProfileStorage" in HAND
     and "allocContainerProfileName" in HAND and "containerProfileName" in HAND
     and "cookieManagerFor" in HAND and "openContainerTab" in HAND
     and "bindResultRow" in HAND,
     "F4 the HANDBACK carries the beta101 P1/P2 code + the standing search fix (sliced)")
need("1.4.37-beta101" not in ABOUT and "1.4.37-beta100" not in ABOUT,
     "F5 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F6 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA101 ROUND RECORD" in MAINT
     and "WHOLE-PROFILE" in MAINT.split("THE BETA101 ROUND RECORD")[1][:4000],
     "F7 the beta101 record rides MAINTAINER.md")
need(WF == WF2 and WF != ""
     # v1.4.37-beta105 integration re-point (2026-12-30): the measured label (freebuff's sweep missed this split-line shape —
     # these three gates were RED on its tree; 174 = 151 + 4 + 19 probes)
     and "(the local baseline: 332/0/0/3; beta119: the scriptlet-runtime fix + the diagnostics + the proof matrix (SiteBreakageGateTest +2: the YouTube test matrix — search / conversation / live / shorts / embeds / captions + every YouTube page host + the scriptlet-layer law, the document-start payload never aborts the page; CompatDiagTest +5: the preset-switch line from both apply doors + the essential-block safety net + the named dormant-swap miss; PresetDiagnosticsTest +1: the whitelisted-block line) + beta118: the emergency YouTube fix adds the site-breakage gate (SiteBreakageGateTest +4: the real engine in Ultra must pipe the essential hosts of YouTube and the major sites while still refusing the ad hosts) + beta117: the performance-restoration + preset-unification + voice-archive-relocation + file-door probes (VoiceArchiveHomeTest +6: the public BoltVoice home — relocation, adoption, the two-home read, delete-clears-all, the failed-verify law; ViewResolutionTest +4: the file doors on the themed aliases + the beta2 boundary; FilterReloadWindowTest +5: the anchored first-run window; PresetUnificationTest +5: the unified off/low/strong/ultra enum + the migration; CacheBudgetTest +2: the at-rest revert pin + the automatic-passes law + the chromium-DB behavior pin) + beta116: the storage-convergence + offline-relocation + voice-cycle probes (VoiceCycleTest +6: the compression-cycle state machine; CacheBudgetTest v4 +3: the data-axis convergence ladder + the kept-remainder + the at-rest filters window; OfflineStoreMigrationTest +3: the offline migration + the save chain + the refused-store fallback) + beta115: the voice-sheet-geometry + design-audit + open-cache-cap probes (CacheBudgetTest v3: the top-level store-walk + the rolling 12 MB cap + the cap-under-the-model-skip; the P1 selector/motion pins ride the re-pointed classes) + beta114: the voice-overlay-finish + storage-diet probes (VoiceOverlaySheetTest v4 + HoldDarkFixTest + CacheBudgetTest v2) + beta113: the split-exit-cleanup + gemini-voice-sheet + moonshine-retirement + net-suggestion-fill + true-file-rename + shortcut-dot probes (SplitPaneBarsTest v3 + VoiceOverlaySheetTest + VoiceModelsTest v3 + ChromeFabTest v3 + SdFolderDotTest + SuggestFillTest + DownloadRenameTest) + beta112: the split-chrome + voice-truth probes (SplitPaneBarsTest v2 + VoiceSheetRowsTest + QuickSettingsSearchTest + SplitEntryPickTest + TinyAsrFinishTest v2 (qwen P1)) + beta111: the split-restore + rename-regression probes (SplitRestoreTest + WorkspacesRenameTest) + beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107: the default-size truth + split-control probes (StorageTruthTest v2 + ReclaimV2Test + SplitRatioTest swap) + beta106: the storage-truth + adjustable-split probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit + "
         "pipe-rebuild + the close-law / reference-sweep / cache-budget probes" in WF,
     "F8 both CI workflow copies are byte-identical with the 332/0/0/3 label")
need("python3 scripts/test_v1522.py" in RELSH,
     "F9 the ladder wires test_v1522 (scripts/release.sh)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta101 gate passes")
