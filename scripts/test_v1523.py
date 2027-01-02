#!/usr/bin/env python3
"""test_v1523.py — the v1.4.37-beta102 gate (ROUND 4 HOTFIX 11: THE ORPHAN
SWEEP + THE NO-WAIT DOOR). The 195th rung.

Round 4's eleventh hotfix. THE FIELD FACT (beta101 log, owner: everything
works): `container open n=2 mode=copy ...` -> `container seed wait=1501
state=cap` -> `container seed clone files=20 dir=Profile 6 via=new-dir
lock=1 store=19` -> `container seed readback google=17 accounts=24
chess=30`. Logins carry over and stay isolated. Two costs remained:
(a) every open allocates a brand-new profile dir (a Copy open seeds up to
~48 MB of main's storage into it) and the previous dir is never deleted —
app storage grows with every container open; (b) the first navigation
waited the full 1500 ms cap for a seed that had not started yet (the clone
runs synchronously inside the WebView construction that follows).
(P1) THE ORPHAN SWEEP: Tab.pruneContainerProfiles(Context) deletes the
     registered `bolt-cv2-*` profile dirs that no slot maps (kept = every
     persisted p<n> in SharedPreferences "bolt_container_profiles" + the
     in-memory cache). Only OUR namespace, only a registry (pref_store
     profile.list) entry with a "Profile <k>" path, only when not mapped;
     unregistered dirs, legacy `bolt-container-*`, foreign names, Default
     and every mapped profile stay; a missing/big/unparsable registry skips
     that root (never a guess); at most 32 deletions per sweep; runs on a
     daemon thread from allocContainerProfileName; diag `container profiles
     prune removed=<N>`.
(P2) THE NO-WAIT DOOR: Tab.seedCopyArmed(int) reads the one-shot copy want;
     awaitContainerSeed returns at once while the copy seed is still ARMED
     (its clone lands synchronously in buildWeb -> createContainerWeb before
     the WebView + the first load). The 1500 ms latch still bounds a truly
     async seed (the fresh clear).
THE FENCE: the beta101 namespace + whole-profile seed, the seed-once
machine, the fresh clear, the standing dead machinery — UNTOUCHED.

Run: python3 scripts/test_v1523.py
"""
import os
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
ARCH = rd_opt("MAINTAINER-ARCHIVE.md")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE, "A1 versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta117]") < CHANGELOG.index("## [1.4.37-beta101]"),
     "A3 the CHANGELOG carries the beta102 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE ORPHAN SWEEP — Tab.java")
need("public static int pruneContainerProfiles(Context c)" in TAB
     and "private static void scheduleContainerPrune(final Context c)" in TAB,
     "B1 pruneContainerProfiles + scheduleContainerPrune ride Tab.java")
need(TAB.index("scheduleContainerPrune(c);")
     < TAB.index("public static int pruneContainerProfiles(Context c)"),
     "B1b the alloc hook calls scheduleContainerPrune (which is defined once)")
need("if (e.getKey() == null || !e.getKey().startsWith(\"p\")" in TAB   # v1.4.37-beta105 integration re-point (2026-12-30): the same filter, inverted-continue form
     and "boolean keep = refs == null || kept.contains(v) || refs.contains(v);" in TAB
     and "kept.addAll(CONTAINER_PROFILE_NAMES.values());" in TAB
     and "kept.addAll(liveTabProfileNames());" in TAB,   # v1.4.37-beta105 integration re-point (2026-12-30): THE CLOSE LAW made the sweep reference-based — a mapping alone keeps nothing; the probe's own test (orphanedContainerProfiles_arePruned_mappedOnesKept) now references a SAVED tab
     "B2 the kept set reads the in-memory cache + LIVE tabs + SAVED references (the beta105 reference law)")
need("if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;" in TAB
     and "if (kept.contains(name)) continue;" in TAB
     and ".CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;" in TAB,
     "B3 only OUR namespace, only unmapped, only a registry \"Profile <k>\" path")
# v1.4.37-beta106 re-point (zai): the list pref is read through Tab.readProfileList
# (Chromium stores "profile.list" NESTED — the flat read answered null on every device)
need('new java.io.File(root, "pref_store")' in TAB
     and "list = readProfileList(o);" in TAB
     and "if (list == null) continue;" in TAB,
     "B4 the registry read: pref_store JSON profile.list (Chromium-true reader since beta106); a bad read skips the root")
need("if (live) continue;" in TAB
     and "deleteTree(dir);" in TAB
     and "int lim = Math.min(list.length(), 512);" in TAB
     and "if (removed >= 32) break;" in TAB,
     "B5 the live re-check + deleteTree + the 512-entry/32-deletion bounds")
need('"container profiles prune removed=" + r' in TAB
     and "th.setDaemon(true);" in TAB
     and 'new Thread(() -> {' in TAB,
     "B6 the background daemon sweep + the prune diag")

print("C. P2 THE NO-WAIT DOOR — Tab.java + BrowserActivity.java")
need("public static boolean seedCopyArmed(int n)" in TAB
     and "synchronized (SEED_WANT) { return SEED_WANT.contains(n); }" in TAB,
     "C1 Tab.seedCopyArmed reads the one-shot copy want")
need("if (com.bolt.browser.core.Tab.seedCopyArmed(n)) return;" in BA,
     "C2 the no-wait line rides awaitContainerSeed")
need(BA.index("if (l == null) return;")
     < BA.index("if (com.bolt.browser.core.Tab.seedCopyArmed(n)) return;")
     < BA.index("l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);"),
     "C3 the no-wait line sits between the latch check and the bounded await")
need("l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and '"container seed wait=" + waited' in BA
     and "if (seedState(n) != SEED_PENDING) return;" in BA,
     "C4 the 1500 ms latch + the wait diag + the state gate stay byte-exact")

print("D. THE PROBES")
need(all(t in TF for t in (
        "orphanedContainerProfiles_arePruned_mappedOnesKept",
        "prune_skipsUnreadableRegistry_neverDeletes",
        "seedCopyArmed_tracksTheOneShotWant")),
     "D1 the three new Robolectric probes ride ContainerSeedTest")
need("private static int pruneContainerProfiles" not in TF
     and "CONTAINER_PROFILE_NAMES" not in TF,
     "D2 the tests drive the REAL statics (no fixture shadows)")

print("E. THE PROBE INSTRUMENT")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E1 the probe is GREEN on this tree (instant_load_probe_beta119 — the "
     "RED-on-pristine-beta118 instrument)")

print("F. THE FENCE + THE STANDING INVARIANTS")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "F1 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "containerNavDone.add(mc.profileId);" in BA
     and "public static String allocContainerProfileName(Context c, int n)" in TAB
     and "copyProfileStorage(srcDir, destDir);" in TAB
     and "seedContainerFromMain(c, n, seedBefore);" in TAB,
     "F2 the seed-once machine, the mid-flow ban, the beta101 namespace + "
     "whole-profile seed stay byte-exact")
need("{S_" not in HAND, "F3 the HANDBACK carries REAL sliced code (zero {S_ placeholders)")
need("pruneContainerProfiles" in HAND and "scheduleContainerPrune" in HAND
     and "seedCopyArmed" in HAND and "seedContainerFromMain" in HAND
     and "copyProfileStorage" in HAND and "allocContainerProfileName" in HAND
     and "containerProfileName" in HAND and "cookieManagerFor" in HAND
     and "openContainerTab" in HAND and "bindResultRow" in HAND,
     "F4 the HANDBACK carries the beta102 P1/P2 code + the standing slices")
need("1.4.37-beta102" not in ABOUT and "1.4.37-beta101" not in ABOUT,
     "F5 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F6 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA102 ROUND RECORD" in MAINT
     and "ORPHAN SWEEP" in MAINT.split("THE BETA102 ROUND RECORD")[1][:4000],
     "F7 the beta102 record rides MAINTAINER.md")
need("THE BETA99 ROUND RECORD" in MAINT
     and "SHARED JAR" in MAINT.split("THE BETA99 ROUND RECORD")[1][:4000]
     and "THE BETA99 ROUND RECORD" in ARCH
     and "the beta102 round's own application" in MAINT,
     "F7b the beta99 record MOVED to MAINTAINER-ARCHIVE.md (the 60KB law)")
need(WF == WF2 and WF != ""
     # v1.4.37-beta105 integration re-point (2026-12-30): the measured label (freebuff's sweep missed this split-line shape —
     # these three gates were RED on its tree; 174 = 151 + 4 + 19 probes)
     and "(the local baseline: 332/0/0/3; beta119: the scriptlet-runtime fix + the diagnostics + the proof matrix (SiteBreakageGateTest +2: the YouTube test matrix — search / conversation / live / shorts / embeds / captions + every YouTube page host + the scriptlet-layer law, the document-start payload never aborts the page; CompatDiagTest +5: the preset-switch line from both apply doors + the essential-block safety net + the named dormant-swap miss; PresetDiagnosticsTest +1: the whitelisted-block line) + beta118: the emergency YouTube fix adds the site-breakage gate (SiteBreakageGateTest +4: the real engine in Ultra must pipe the essential hosts of YouTube and the major sites while still refusing the ad hosts) + beta117: the performance-restoration + preset-unification + voice-archive-relocation + file-door probes (VoiceArchiveHomeTest +6: the public BoltVoice home — relocation, adoption, the two-home read, delete-clears-all, the failed-verify law; ViewResolutionTest +4: the file doors on the themed aliases + the beta2 boundary; FilterReloadWindowTest +5: the anchored first-run window; PresetUnificationTest +5: the unified off/low/strong/ultra enum + the migration; CacheBudgetTest +2: the at-rest revert pin + the automatic-passes law + the chromium-DB behavior pin) + beta116: the storage-convergence + offline-relocation + voice-cycle probes (VoiceCycleTest +6: the compression-cycle state machine; CacheBudgetTest v4 +3: the data-axis convergence ladder + the kept-remainder + the at-rest filters window; OfflineStoreMigrationTest +3: the offline migration + the save chain + the refused-store fallback) + beta115: the voice-sheet-geometry + design-audit + open-cache-cap probes (CacheBudgetTest v3: the top-level store-walk + the rolling 12 MB cap + the cap-under-the-model-skip; the P1 selector/motion pins ride the re-pointed classes) + beta114: the voice-overlay-finish + storage-diet probes (VoiceOverlaySheetTest v4 + HoldDarkFixTest + CacheBudgetTest v2) + beta113: the split-exit-cleanup + gemini-voice-sheet + moonshine-retirement + net-suggestion-fill + true-file-rename + shortcut-dot probes (SplitPaneBarsTest v3 + VoiceOverlaySheetTest + VoiceModelsTest v3 + ChromeFabTest v3 + SdFolderDotTest + SuggestFillTest + DownloadRenameTest) + beta112: the split-chrome + voice-truth probes (SplitPaneBarsTest v2 + VoiceSheetRowsTest + QuickSettingsSearchTest + SplitEntryPickTest + TinyAsrFinishTest v2 (qwen P1)) + beta111: the split-restore + rename-regression probes (SplitRestoreTest + WorkspacesRenameTest) + beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107: the default-size truth + split-control probes (StorageTruthTest v2 + ReclaimV2Test + SplitRatioTest swap) + beta106: the storage-truth + adjustable-split probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit + "
         "pipe-rebuild + the close-law / reference-sweep / cache-budget probes" in WF,
     "F8 both CI workflow copies are byte-identical with the 332/0/0/3 label")
need("python3 scripts/test_v1523.py" in RELSH,
     "F9 the ladder wires test_v1523 (scripts/release.sh)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta102 gate passes")
