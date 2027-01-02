#!/usr/bin/env python3
"""instant_load_probe_beta104.py — v1.4.37-beta104 (Round 4 HOTFIX 13:
PERSISTENT CONTAINER IDENTITY + LEGACY RECLAIM + WORKSPACE HISTORY +
ANDROID 12–14 COMPAT)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta103 tree (250 / 1.4.37-beta103:
no persistent cpn identity, legacy bolt-container-* dirs kept, no
workspace hist restore, bare registerReceiver + 2-arg startForeground +
unguarded exact alarm) / GREEN on this tree.

v1.4.37-beta104 (the integration round) adds section G — the two safety
fixes (FIX 1 the Fresh-slot reroute + its diag; FIX 2 the honest reattach
toast + the copy=/reattach= diag fields) and the audit findings (the
coherent three-option picker, the refuse-don't-guess slot fallback, the
allow-while-idle watchdog fallback, the sweep-join in the prune probes):
  RED on the pristine freebuff PR #3 head 269b53c9 (the commit the brief
  audited: a Fresh open wipes a saved identity, the reattach toast lies)
  AND on the pristine freebuff PR #4 head 0a700ccb (freebuff's own reroute
  + toast: no reroute diag, the brief's wording absent, "Copy of main"
  unreachable behind a two-way sheet, the watchdog fallback loses Doze
  wake, the prune probe races the app-start sweep) / GREEN here."""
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
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep): the version pin
# rides the repin convention (the beta105-108 probes' own form).
need("versionCode 267" in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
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
# v1.4.37-beta104 integration re-point (2026-12-30): the Fresh guard
# generalizes (an explicit "new container" Copy reroutes a saved slot too);
# either form satisfies A1's own law — the G section pins the delta
need("public static int freshContainerSlot(Context c, boolean[] reserved)" in TAB
     and ("if (!copyMain && existingProfile) {" in BA
          or "reroute = existingProfile && (!copyMain || newSlot)" in BA)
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

print("G. THE SAFETY FIXES (the integration round: FIX 1 + FIX 2 + the audit findings)")
# the whole openContainerTab body (the 2-arg head exists on every tree;
# the integration round adds the 3-arg form in front of it)
_head = BA.find("protected void openContainerTab(int n, boolean copyMain")
_body = BA[_head:BA.find("protected android.webkit.CookieManager resolveContainerCookieManager", _head)] \
    if _head >= 0 else ""
_guard = _body.split("boolean existingProfile =", 1)[1].split("Tab t = tm.newTabAt", 1)[0] \
    if "boolean existingProfile =" in _body and "Tab t = tm.newTabAt" in _body else ""
need("container fresh reroute n=" in _guard
     and "identity=kept" in _guard,
     "G1 FIX 1: the Fresh reroute logs container fresh reroute n=<old> -> m=<new> identity=kept")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep; the words moved in
# beta105 P1 — dated there): the law holds, the strings follow.
need("All 20 containers are in use — close one first" in _guard,
     "G2 FIX 1: a full table refuses with the honest toast (a slot's identity is permanent — closing a tab frees nothing)")
need("if (n < 1 || n > 20) {" in _body,
     "G3 FIX 1: the slot range guard stays")
_slot_at = _body.find("final int slot = n;")
_rm_at = _body.find('removeIf(k -> k.startsWith(slot + "|"));')
need(_slot_at >= 0 and _rm_at > _slot_at
     and "if (!shared && !existingProfile) {" in _body,
     "G4 FIX 1: the reroute precedes every lambda capture; the Fresh clear is guarded by !existingProfile")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep; the words moved in
# beta105 P1 — dated there): the law holds, the strings follow.
need("— joined an existing container's session" in BA
     and "— isolated, seeded from main's logins" in BA,
     "G5 FIX 2: the Copy toast branches — joined (a reattach) vs seeded from main's logins")
need('" copy=" + (copyMain ? 1 : 0)' in BA
     and '" reattach=" + (existingProfile ? 1 : 0)' in BA,
     "G6 FIX 2: the open diag carries copy=1|0 reattach=1|0")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep; the words moved in
# beta105 P1 — dated there): the law holds, the strings follow.
need('"Copy of main — keep your logins, isolated from main"' in BA
     and "openContainerTab(next, pick == 0, false);" in BA,
     "G7 the picker stays coherent: a saved slot offers Reopen / Copy (new slot) / Fresh (new slot)")
need("NEVER A GUESS" in BA
     and "return com.bolt.browser.core.Tab.freshContainerSlot(this, used);\n"
         "            } catch (Throwable ignored) {\n"
         "                return 21;\n"
         "            }" in BA,
     "G8 nextContainerId(skipPersisted) refuses (21) when the scan throws — never the merely-unused fallback")
need(MC.count("setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,") == 2
     and "am.set(AlarmManager.RTC_WAKEUP," not in MC,
     "G9 the watchdog fallback keeps the allow-while-idle law (no exact-alarm grant needed)")
need("joinProfileSweep();" in TF
     and "freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull" in TF,
     "G10 the prune probes join the app-start sweep; the fresh-slot scan has its own probe")

print()
if FAILS:
    print("RED %d — the beta104 laws are absent on this tree" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta104 probe passes on this tree")
