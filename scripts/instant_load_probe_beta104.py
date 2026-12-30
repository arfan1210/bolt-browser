#!/usr/bin/env python3
"""instant_load_probe_beta104.py — v1.4.37-beta104 (Round 4 HOTFIX 13:
PERSISTENT CONTAINER IDENTITY + LEGACY RECLAIM + WORKSPACE HISTORY +
ANDROID 12–14 COMPAT)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta103 tree (250 / 1.4.37-beta103:
no persistent cpn identity, legacy bolt-container-* dirs kept, no
workspace hist restore, bare registerReceiver + 2-arg startForeground +
unguarded exact alarm) / GREEN on this tree."""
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
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd_opt("app/src/main/java/com/bolt/browser/core/TabManager.java")
BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
WK = rd_opt("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd_opt("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
MC = rd_opt("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MANI = rd_opt("app/src/main/AndroidManifest.xml")
APP = rd_opt("app/src/main/java/com/bolt/browser/BoltApp.java")
TF = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
WT = rd_opt("app/src/test/java/com/bolt/browser/util/WorkspacesTabTest.java")

print("A. the version")
need("versionCode 251" in GRADLE
     and 'versionName "1.4.37-beta104"' in GRADLE,
     "A1 build.gradle 251 / 1.4.37-beta104")
need("## [1.4.37-beta104]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta104 entry")

print("B. PERSISTENT IDENTITY (A1/A2)")
need("public String containerProfile = null;" in TAB
     and "public static boolean hasContainerProfile(Context c, int n)" in TAB
     and 'o.put("cpn", containerProfile);' in TAB,
     "B1 Tab cpn field + hasContainerProfile + toJson cpn")
need("boolean existingProfile = sharedSlot" in BA
     and "t.containerProfile = com.bolt.browser.core.Tab.containerProfileName(this, n);" in BA,
     "B2 openContainerTab reattaches an existing slot identity")
need("public static int freshContainerSlot(Context c, boolean[] reserved)" in TAB
     and "if (!copyMain && existingProfile) {" in BA
     and "if (!shared && !existingProfile) {" in BA,
     "B2b Fresh-on-reused-slot guard: never clear a persisted identity")
need('case "cpn":' in TM and 'optString("cpn", "")' in TM,
     "B3 TabManager restores cpn on both parse paths")
need("fun restoreTabIdentity(o: JSONObject, t: com.bolt.browser.core.Tab)" in WK
     and "Workspaces.restoreTabIdentity(o, t)" in WA,
     "B4 workspace switch restores cpn")

print("C. LEGACY RECLAIM (A3)")
need('LEGACY_CONTAINER_PROFILE_PREFIX = "bolt-container-"' in TAB
     and "startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)" in TAB
     and "public static void sweepContainerProfiles(Context c)" in TAB,
     "C1 legacy namespace reclaimed by the sweep")
need("Tab.sweepContainerProfiles(this)" in APP,
     "C2 app start runs the sweep")

print("D. WORKSPACE BACK-HISTORY (A4)")
need("t.saveHist(t.web)" in WK and 'o.optString("hist", "")' in WK,
     "D1 workspace snapshot captures + restore reads hist")

print("E. ANDROID 12-14 COMPAT (C)")
need("ContextCompat.registerReceiver(this, screenRx, f," in MC
     and "ContextCompat.registerReceiver(this, noisy," in MC,
     "E1 dynamic receivers use RECEIVER_NOT_EXPORTED")
need("ServiceCompat.startForeground(this, NOTIF_ID, build()," in MC
     and "FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK" in MC,
     "E2 media service startForeground carries explicit type")
need("canScheduleExactAlarms()" in MC
     and "SCHEDULE_EXACT_ALARM" in MANI,
     "E3 exact-alarm permission gate + manifest permission")

print("F. THE PROBES")
need("hasContainerProfile_tracksPersistedIdentity" in TF
     and "legacyContainerProfiles_areReclaimedOnSweep" in TF
     and "restoreTabIdentity_restoresHistAndContainerProfile" in WT,
     "F1 the beta104 Robolectric probes ride the tree")

print()
if FAILS:
    print("RED %d — the beta104 laws are absent (pristine beta103 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta104 probe passes on this tree")
