#!/usr/bin/env python3
"""instant_load_probe_beta101.py — v1.4.37-beta101 Round 4 HOTFIX 10 (THE
WHOLE-PROFILE SEED + THE NEW PROFILE NAMESPACE)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta100 tree (the head effddce4's
code: version pins read 247/1.4.37-beta100; a container open reuses the
legacy "bolt-container-<n>" profile name, so a reused slot's pre-existing
Profile dir makes the dir-diff skip (skip=unresolved) and the tab attaches
to the poisoned half-filled jar; the seed copies only Cookies, no Local
Storage / IndexedDB storage dirs; no profile-name allocation) / GREEN on
this tree."""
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


BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
TF = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")

print("A. the version")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep): the version pin
# rides the repin convention (the beta105-108 probes' own form).
need("versionCode 264" in GRADLE
     and 'versionName "1.4.37-beta117"' in GRADLE,
     "A1 build.gradle 248 / 1.4.37-beta101")
need("## [1.4.37-beta101]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta101 entry")

print("B. P1 THE NEW PROFILE NAMESPACE")
need("public static String allocContainerProfileName(Context c, int n)" in TAB,
     "B1 Tab.allocContainerProfileName rides the tree")
need('CONTAINER_PROFILE_PREFIX = "bolt-cv2-"' in TAB,
     "B2 the new namespace prefix (bolt-cv2-)")
need('"bolt_container_profiles"' in TAB
     and 'putString("p" + n, name).commit()' in TAB,
     "B3 the slot's profile name is persisted synchronously")
need("CONTAINER_PROFILE_NAMES" in TAB
     and "ps.getOrCreateProfile(mapped)" in TAB,
     "B4 cookieManagerFor resolves the slot's mapped profile")
need("String name = containerProfileName(c, n);" in TAB
     and 'String name = "bolt-container-" + n;' not in TAB,
     "B5 createContainerWeb registers the mapped name (never the legacy name)")
need("final String name = containerProfileName(c, n);" in TAB,
     "B6 clearContainerProfile clears the mapped name")

print("C. P2 THE WHOLE-PROFILE SEED")
need("private static int copyProfileStorage(java.io.File srcDir, java.io.File destDir)" in TAB,
     "C1 Tab.copyProfileStorage rides the tree")
need('"Local Storage"' in TAB and '"IndexedDB"' in TAB
     and '"Session Storage"' in TAB and '"Service Worker"' in TAB
     and '"databases"' in TAB and '"blob_storage"' in TAB
     and '"shared_proto_db"' in TAB,
     "C2 the storage dirs ride the seed list")
need("copyProfileStorage(srcDir, destDir);" in TAB,
     "C3 the seed calls the storage leg")
need("SEED_DIR_CAP" in TAB and "SEED_TOTAL_CAP" in TAB
     and '"LOCK".equals(nm)' in TAB,
     "C4 bounded copy + LOCK/LOG skip")
need('" store=" + seed[5]' in TAB and "deleteSeedCopy(destDir);" in TAB,
     "C5 store=<files> diag + clean failure")

print("D. THE OPEN + THE READBACK")
need(BA.count("com.bolt.browser.core.Tab.allocContainerProfileName(this, n);") >= 2,
     "D1 both opens (isolateLoginNow + openContainerTab) allocate a new name")
need("final String pname = com.bolt.browser.core.Tab.containerProfileName(this, n);" in BA
     and "resolveContainerCookieManager(pname, false, err)" in BA,
     "D2 containerSeedReadback reads the mapped manager")

print("E. THE PROBES")
need("wholeProfileSeed_copiesStorageDirsBesideCookies" in TF
     and "containerProfileNames_areNewNamespace_uniqueAndPersisted" in TF
     and "unmappedSlot_allocatesANewNamespaceProfile" in TF,
     "E1 the three new Robolectric probes ride ContainerSeedTest")

print()
if FAILS:
    print("RED %d — the beta101 laws are absent (pristine beta100 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta101 probe passes on this tree")
