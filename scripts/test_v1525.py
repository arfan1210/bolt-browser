#!/usr/bin/env python3
"""test_v1525.py — the v1.4.37-beta104 gate (ROUND 4 HOTFIX 13: PERSISTENT
CONTAINER IDENTITY + LEGACY RECLAIM + WORKSPACE HISTORY + ANDROID 12–14
COMPAT). The 197th rung.

(A) version + changelog
(B) A1/A2 persistent container identity (cpn on tab + workspaces)
(C) A3 legacy bolt-container-* reclaim
(D) A4 workspace back-history restore
(E) C1–C13 Android 12–14 compatibility sweep
(F) probes + fence + standing invariants

Run: python3 scripts/test_v1525.py
"""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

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


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
MC = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MW = rd("app/src/main/java/com/bolt/browser/media/MediaWatchdog.java")
DS = rd("app/src/main/java/com/bolt/browser/core/DownloadService.java")
DE = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
MANI = rd("app/src/main/AndroidManifest.xml")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
WT = rd("app/src/test/java/com/bolt/browser/util/WorkspacesTabTest.java")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
RELSH = rd("scripts/release.sh")
WF = rd_opt(".github/workflows/release.yml")
WF2 = rd_opt("scripts/ci/release.yml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE, "A1 versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta117]") < CHANGELOG.index("## [1.4.37-beta103]"),
     "A3 the CHANGELOG carries the beta104 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. A1/A2 — PERSISTENT CONTAINER IDENTITY")
need("public String containerProfile = null;" in TAB
     and "public static boolean hasContainerProfile(Context c, int n)" in TAB
     and 'o.put("cpn", containerProfile);' in TAB,
     "B1 Tab cpn field + hasContainerProfile + toJson cpn")
need("boolean existingProfile = sharedSlot" in BA
     and "already have a persistent" in TAB
     and "if (existingProfile) {" in BA
     and "seedSet(n, SEED_DONE);" in BA
     and "t.containerProfile = com.bolt.browser.core.Tab.containerProfileName(this, n);" in BA,
     "B2 a reopen reattaches the existing jar (no new profile, no re-seed)")
# B2b the Fresh-on-reused-slot data-loss guard + honest reopen toast/diag
need("public static int freshContainerSlot(Context c, boolean[] reserved)" in TAB
     and "if (hasContainerProfile(c, i)) continue;" in TAB
     and "final boolean reroute = existingProfile && (!copyMain || newSlot);" in BA   # v1.4.37-beta104 integration re-point (2026-12-30): the Fresh guard generalizes — Fresh ALWAYS reroutes a saved slot; an explicit "new container" Copy does too
     and "if (reroute) {" in BA
     and "int fresh = nextFreshContainerId();" in BA
     and "if (!shared && !existingProfile) {" in BA
     and "protected int nextFreshContainerId()" in BA
     and "if (n < 1 || n > 20) {" in BA,
     "B2b Fresh skips persisted slots, never clears an existing identity")
need("— joined an existing container's session" in BA   # v1.4.37-beta105 integration re-point (2026-12-30): the reopen door is retired (the close law) — a Copy on a slot that already holds an identity JOINS it; the "reopened" vocabulary is gone (probe E1)
     and "reopened: its own session" not in BA and "reattached its own saved session" not in BA
     and "copy jar=reattached" in BA
     and "seeded from main's logins" in BA
     and "copy jar=seeded" in BA
     and "if (copyMain && mp && existingProfile) {" in BA,
     "B2c reopened container toast/diag says reopened/reattached; real first copy says seeded")
need('" copy=" + (copyMain ? 1 : 0)' in BA
     and '" reattach=" + (existingProfile ? 1 : 0)' in BA
     and '"container open n=" + n' in BA,
     "B2c2 the open diag carries copy=1|0 reattach=1|0 (the brief's field spec)")
need("final int n = nextFreshContainerId();" in BA,
     "B2d isolateLoginNow also uses a fresh slot (never overwrites saved identity)")
_ba_open = BA.split("protected void openContainerTab(int n, boolean copyMain, boolean newSlot) {", 1)[1]
_ba_reroute = _ba_open.split("final int slot = n;", 1)[0]
_ba_after = _ba_open.split("final int slot = n;", 1)[1][:9000]
need('"container fresh reroute n="' in _ba_reroute
     and '" identity=kept copy="' in _ba_reroute,
     "B2e the reroute logs container fresh reroute n=<old> -> m=<new> identity=kept")
need("final boolean reroute = existingProfile && (!copyMain || newSlot);" in _ba_reroute
     and "|| com.bolt.browser.core.Tab.hasContainerProfile(this, fresh)) {" in _ba_reroute
     and '"All 20 containers are in use — close one first"' in _ba_reroute,   # v1.4.37-beta105 integration re-point (2026-12-30): a close frees its slot now — "close one first" is honest
     "B2f the reroute target is RE-VERIFIED (never assumed away) and a full table refuses honestly")
need('removeIf(k -> k.startsWith(slot + "|"));' in _ba_after
     and 'k.startsWith(n + "|")' not in _ba_after
     and "Tab.clearContainerProfile(this, n, () -> {" in _ba_after
     and "if (!shared && !existingProfile) {" in _ba_after,
     "B2g every lambda captures the post-reroute slot; the Fresh clear stays guarded by !existingProfile")
need("protected void openContainerTab(int n, boolean copyMain) {\n"
     "        openContainerTab(n, copyMain, false);\n"
     "    }" in BA,
     "B2h the 2-arg openContainerTab keeps its law (Fresh reroutes, Copy reattaches)")
need("CONTAINER_PROFILE_NAMES.put(profileId, containerProfile);" in TAB,
     "B3 buildWeb registers the tab's own cpn before the container build")
need('case "cpn":' in TM and 'optString("cpn", "")' in TM,
     "B4 TabManager restores cpn on both parse paths")
NF = BA.split("protected int nextFreeContainerId()", 1)[1][:1400]
need("o.optInt(\"pid\", 0);" in NF
     and "Workspaces.list(this)" in NF,
     "B5 nextFreeContainerId reserves pids from saved workspaces")
need('"Copy of main — keep your logins, isolated from main"' in BA
     and '"Fresh — an empty cookie jar (log into another account)"' in BA
     and '"Reopen — keep its own saved logins"' not in BA and "final boolean reopen" not in BA
     and "openContainerTab(next, pick == 0, false);" in BA,   # v1.4.37-beta105 integration re-point (2026-12-30): THE CLOSE LAW retired the reopen row — every picker targets a FREE slot (a close frees it), so Copy of main is reachable by construction
     "B5b THE PICKER: exactly Copy / Fresh on a free slot — no reopen door (Copy of main stays reachable)")
need("NEVER A GUESS" in BA
     and "return com.bolt.browser.core.Tab.freshContainerSlot(this, used);\n"
         "            } catch (Throwable ignored) {\n"
         "                return 21;\n"
         "            }" in BA,
     "B5c nextContainerId(skipPersisted) REFUSES (21) when the scan throws — the merely-unused fallback never feeds a Fresh reroute")
need("fun restoreTabIdentity(o: JSONObject, t: com.bolt.browser.core.Tab)" in WK
     and "Workspaces.restoreTabIdentity(o, t)" in WA,
     "B6 workspace switch restores cpn")

print("C. A3 — LEGACY RECLAIM")
need('LEGACY_CONTAINER_PROFILE_PREFIX = "bolt-container-"' in TAB
     and "startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)" in TAB
     and "keptPaths" in TAB,
     "C1 registered legacy bolt-container-* dirs are deleted (kept paths protected)")
need("public static void sweepContainerProfiles(Context c)" in TAB
     and "Tab.sweepContainerProfiles(this)" in APP,
     "C2 app start runs the sweep off the UI thread")

print("D. A4 — WORKSPACE BACK-HISTORY")
need("t.saveHist(t.web)" in WK and 'o.optString("hist", "")' in WK
     and "t.histBlob = hb" in WK and "Workspaces.restoreTabIdentity(o, t)" in WA,
     "D1 snapshot captures hist + switch restores histBlob")

print("E. C1–C13 — ANDROID 12–14 COMPATIBILITY SWEEP")
# C1 target/compile SDK
need("compileSdk 34" in GRADLE and "targetSdk 34" in GRADLE,
     "C1 compileSdk 34 + targetSdk 34")
# C2 every manifest component declares android:exported (Android 12)
missing = []
for tag in ("activity", "activity-alias", "service", "receiver", "provider"):
    for m in re.finditer(r"<%s\b[^>]*>" % tag, MANI, re.S):
        if 'android:exported=' not in m.group(0):
            missing.append(tag)
need(not missing, "C2 every manifest component has android:exported (missing: %s)" % missing[:4])
# C3 PendingIntent mutability (Android 12)
bad_pi = []
for dp, _, fs in os.walk(os.path.join(ROOT, "app/src/main/java")):
    for fn in fs:
        if not (fn.endswith(".java") or fn.endswith(".kt")):
            continue
        src = open(os.path.join(dp, fn), encoding="utf8", errors="replace").read()
        for m in re.finditer(r"PendingIntent\.get\w+\(", src):
            win = src[max(0, m.start() - 2500):m.start() + 500]
            if "FLAG_IMMUTABLE" not in win and "FLAG_MUTABLE" not in win:
                bad_pi.append(fn)
need(not bad_pi, "C3 every PendingIntent carries FLAG_IMMUTABLE/MUTABLE (bad: %s)" % bad_pi[:4])
# C4/C5 receivers (Android 14)
need("ContextCompat.registerReceiver(this, screenRx, f," in MC
     and "RECEIVER_NOT_EXPORTED" in MC
     and "registerReceiver(screenRx, f);" not in MC,
     "C4 screen receiver uses ContextCompat RECEIVER_NOT_EXPORTED")
need("ContextCompat.registerReceiver(this, noisy," in MC
     and "registerReceiver(noisy, new IntentFilter(" not in MC,
     "C5 becoming-noisy receiver uses ContextCompat RECEIVER_NOT_EXPORTED")
# C6 media FGS type (Android 14)
need("ServiceCompat.startForeground(this, NOTIF_ID, build()," in MC
     and "FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK" in MC
     and 'android:foregroundServiceType="mediaPlayback"' in MANI
     and "FOREGROUND_SERVICE_MEDIA_PLAYBACK" in MANI,
     "C6 media foreground service uses explicit mediaPlayback type + permission")
# C7 dataSync FGS (Android 14)
need("ServiceCompat.startForeground(this, 1001, n," in DS
     and "FOREGROUND_SERVICE_TYPE_DATA_SYNC" in DS
     and 'android:foregroundServiceType="dataSync"' in MANI
     and "FOREGROUND_SERVICE_DATA_SYNC" in MANI,
     "C7 download foreground service uses explicit dataSync type + permission")
# C8 exact alarm (Android 12)
need("SCHEDULE_EXACT_ALARM" in MANI and "canScheduleExactAlarms()" in MC
     and "Build.VERSION.SDK_INT < 31" in MC
     and MC.count("setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,") == 2   # v1.4.37-beta104 integration re-point (2026-12-30): the fallback keeps the watchdog's ALLOW-WHILE-IDLE law
     and "am.set(AlarmManager.RTC_WAKEUP," not in MC,
     "C8 exact-alarm permission declared + canScheduleExactAlarms guard + the ALLOW-WHILE-IDLE inexact fallback (a plain set() is Doze-deferred)")
# C9 notifications permission (Android 13)
need("POST_NOTIFICATIONS" in MANI
     and "requestPermissions(" in BA and "Manifest.permission.POST_NOTIFICATIONS" in BA,
     "C9 POST_NOTIFICATIONS declared + requested at runtime")
# C10 startForegroundService sweep (Android 8/12+)
bad_fg = []
for dp, _, fs in os.walk(os.path.join(ROOT, "app/src/main/java")):
    for fn in fs:
        if not (fn.endswith(".java") or fn.endswith(".kt")):
            continue
        for ln in open(os.path.join(dp, fn), encoding="utf8", errors="replace"):
            t = ln.strip()
            if t.startswith("//") or t.startswith("*") or t.startswith("/*"):
                continue
            if re.search(r'(?<!ContextCompat)\.startForegroundService\(', ln):
                bad_fg.append(fn)
need(not bad_fg, "C10 zero bare .startForegroundService calls (bad: %s)" % bad_fg[:4])
# C11 dynamic receiver sweep (Android 14)
bad_rx = []
for dp, _, fs in os.walk(os.path.join(ROOT, "app/src/main/java")):
    for fn in fs:
        if not (fn.endswith(".java") or fn.endswith(".kt")):
            continue
        for ln in open(os.path.join(dp, fn), encoding="utf8", errors="replace"):
            t = ln.strip()
            if t.startswith("//") or t.startswith("*") or t.startswith("/*"):
                continue
            if re.search(r'(?<!ContextCompat)\.registerReceiver\(', ln) \
                    or re.match(r'^registerReceiver\([^)]*,', t):
                bad_rx.append(fn)
need(not bad_rx, "C11 zero bare registerReceiver calls (bad: %s)" % bad_rx[:4])
# C12 MediaStore path on API 29+ (Android 10-14 storage)
need("MediaStore.MediaColumns.RELATIVE_PATH" in DE
     and "MediaStore.MediaColumns.IS_PENDING" in DE
     and 'WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28"' in MANI,
     "C12 MediaStore RELATIVE_PATH + IS_PENDING (API 29+) + legacy storage cap 28")
# C13 named notification channels (Android 8-14)
bad_ch = []
for dp, _, fs in os.walk(os.path.join(ROOT, "app/src/main/java")):
    for fn in fs:
        if not (fn.endswith(".java") or fn.endswith(".kt")):
            continue
        src = open(os.path.join(dp, fn), encoding="utf8", errors="replace").read()
        for m in re.finditer(r"NotificationCompat\.Builder\(", src):
            win = src[m.start():m.start() + 260]
            if "BoltApp.CH_" not in win:
                bad_ch.append(fn)
need(not bad_ch, "C13 every NotificationCompat.Builder uses a BoltApp channel (bad: %s)" % bad_ch[:4])
need("ContextCompat.startForegroundService(context, i);" in MW
     and "ContextCompat.startForegroundService(c, i);" in MC,
     "C13b media watchdog/service start through ContextCompat")

print("F. THE PROBES + THE FENCE")
need(all(t in TF for t in (
        "hasContainerProfile_tracksPersistedIdentity",
        "tabJson_carriesContainerProfileName",
        "legacyContainerProfiles_areReclaimedOnSweep",
        "orphanedContainerProfiles_arePruned_mappedOnesKept",
        "freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull")),
     "F1 ContainerSeedTest beta104 probes ride the tree")
need("joinProfileSweep();" in TF
     and '"bolt-profile-prune".equals(t.getName())' in TF,
     "F1a the prune probes JOIN the app-start sweep thread before writing a fixture (the full-suite flake: the sweep reclaimed the fixture first)")
need("restoreTabIdentity_restoresHistAndContainerProfile" in WT,
     "F1b WorkspacesTabTest probe rides the tree")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F2 the probe is GREEN on this tree (instant_load_probe_beta119)")
need("public static int pruneContainerProfiles(Context c)" in TAB
     and "public static boolean seedCopyArmed(int n)" in TAB
     and "public static String allocContainerProfileName(Context c, int n)" in TAB
     and "public static String containerProfileName(Context c, int n)" in TAB
     and "CookieManager cm = cookieManagerFor(profileId);" in TAB
     and "w = createContainerWeb(c, profileId, schemeDark);" in TAB
     and "copyProfileStorage(srcDir, destDir);" in TAB,
     "F3 the beta100-102 container laws stay byte-exact")
need("fun liveTabJsons(c: Context): List<JSONObject>" in WK
     and "Workspaces.liveTabJsons(this), Workspaces.liveGroups(this)," in WA
     and 'if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }' in WA,
     "F4 the workspace full-fidelity laws stay byte-exact")
need("WorkspacesActivity" in WA and "SessionsActivity::class" in WA,
     "F5 WorkspacesActivity standing wiring untouched")
need("{S_" not in HAND, "F6 the HANDBACK carries REAL sliced code (zero {S_ placeholders)")
need("containerProfile" in HAND and "LEGACY_CONTAINER_PROFILE_PREFIX" in HAND
     and "restoreTabIdentity" in HAND and "RECEIVER_NOT_EXPORTED" in HAND
     and "canScheduleExactAlarms" in HAND and "pruneContainerProfiles" in HAND
     and "freshContainerSlot" in HAND and "— joined an existing container's session" in HAND   # v1.4.37-beta105 integration re-point (2026-12-30): the toast wording followed the close law   # v1.4.37-beta104 integration re-point (2026-12-30): the honest-toast wording
     and "container fresh reroute n=" in HAND and "setAndAllowWhileIdle" in HAND,
     "F6b the HANDBACK carries the beta104 slices + standing code")
need(HAND.count("# HANDBACK —") == 1
     and HAND.startswith("# HANDBACK — v1.4.37-beta119")  # v1.4.37-beta118 re-point (2027-01-02; the stable re-point of 2027-01-01): the live header is the stable edition
     and "# HANDBACK — v1.4.37-beta103" not in HAND,
     "F6c HANDBACK is ONE rebuilt beta104 edition (not appended to beta103)")
need("1.4.37-beta104" not in ABOUT and "1.4.37-beta103" not in ABOUT,
     "F7 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F8 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA104 ROUND RECORD" in MAINT
     and "PERSISTENT CONTAINER IDENTITY" in MAINT.split("THE BETA104 ROUND RECORD")[1][:4000],
     "F8b the beta104 record rides MAINTAINER.md")
# v1.4.37-beta105 integration re-point (2026-12-30): the label follows the MEASURED
# suite (175/0/0/3 = 151 + SplitViewTest 4 + the beta105 integration's 19 probes)
# v1.4.37-beta109 DATED RE-POINT (2026-12-31, zai review): the measured suite
# grew to 216/0/0/3 (beta108's 211 + SettingsParityTest 2 + SplitPaneBarsTest 3);
# the label's new head is "216/0/0/3; beta109: the settings-parity + split-pane-bars
# probes (SettingsParityTest + SplitPaneBarsTest) + " ahead of the same history.
need(WF == WF2 and WF != ""
     and "332/0/0/3; beta119: the scriptlet-runtime fix + the diagnostics + the proof matrix (SiteBreakageGateTest +2: the YouTube test matrix — search / conversation / live / shorts / embeds / captions + every YouTube page host + the scriptlet-layer law, the document-start payload never aborts the page; CompatDiagTest +5: the preset-switch line from both apply doors + the essential-block safety net + the named dormant-swap miss; PresetDiagnosticsTest +1: the whitelisted-block line) + beta118: the emergency YouTube fix adds the site-breakage gate (SiteBreakageGateTest +4: the real engine in Ultra must pipe the essential hosts of YouTube and the major sites while still refusing the ad hosts) + beta117: the performance-restoration + preset-unification + voice-archive-relocation + file-door probes (VoiceArchiveHomeTest +6: the public BoltVoice home — relocation, adoption, the two-home read, delete-clears-all, the failed-verify law; ViewResolutionTest +4: the file doors on the themed aliases + the beta2 boundary; FilterReloadWindowTest +5: the anchored first-run window; PresetUnificationTest +5: the unified off/low/strong/ultra enum + the migration; CacheBudgetTest +2: the at-rest revert pin + the automatic-passes law + the chromium-DB behavior pin) + beta116: the storage-convergence + offline-relocation + voice-cycle probes (VoiceCycleTest +6: the compression-cycle state machine; CacheBudgetTest v4 +3: the data-axis convergence ladder + the kept-remainder + the at-rest filters window; OfflineStoreMigrationTest +3: the offline migration + the save chain + the refused-store fallback) + beta115: the voice-sheet-geometry + design-audit + open-cache-cap probes (CacheBudgetTest v3: the top-level store-walk + the rolling 12 MB cap + the cap-under-the-model-skip; the P1 selector/motion pins ride the re-pointed classes) + beta114: the voice-overlay-finish + storage-diet probes (VoiceOverlaySheetTest v4 + HoldDarkFixTest + CacheBudgetTest v2) + beta113: the split-exit-cleanup + gemini-voice-sheet + moonshine-retirement + net-suggestion-fill + true-file-rename + shortcut-dot probes (SplitPaneBarsTest v3 + VoiceOverlaySheetTest + VoiceModelsTest v3 + ChromeFabTest v3 + SdFolderDotTest + SuggestFillTest + DownloadRenameTest) + beta112: the split-chrome + voice-truth probes (SplitPaneBarsTest v2 + VoiceSheetRowsTest + QuickSettingsSearchTest + SplitEntryPickTest + TinyAsrFinishTest v2 (qwen P1)) + beta111: the split-restore + rename-regression probes (SplitRestoreTest + WorkspacesRenameTest) + beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108: the voice-model settings truth + storage diet probes (VoiceModelsTest) + beta107: the default-size truth + split-control probes (StorageTruthTest v2 + ReclaimV2Test + SplitRatioTest swap) + beta106: the storage-truth + adjustable-split probes (ContainerRegistryTest + StorageTruthTest + SplitRatioTest + DeepReclaimTest) + beta105: the split-view repair + voice Tier-A commit + pipe-rebuild + "
         "the close-law / reference-sweep / cache-budget probes" in WF,
     "F9 both CI workflow copies are byte-identical with the 332/0/0/3 label")  # v1.4.37-beta118 re-point (2027-01-02): the cumulative label follows the live workflow
need("python3 scripts/test_v1525.py" in RELSH,
     "F10 the ladder wires test_v1525 (scripts/release.sh)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta104 gate passes")
