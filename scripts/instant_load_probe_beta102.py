#!/usr/bin/env python3
"""instant_load_probe_beta102.py — v1.4.37-beta102 Round 4 HOTFIX 11 (THE
ORPHAN SWEEP + THE NO-WAIT DOOR)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta101 tree (the head 5ec553ef's
code: version pins read 248/1.4.37-beta101; every container open leaves
the previous profile dir on disk forever — no prune; awaitContainerSeed
always waits the full latch cap on an armed copy seed — no no-wait door)
/ GREEN on this tree."""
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
need("versionCode 267" in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 build.gradle 249 / 1.4.37-beta102")
need("## [1.4.37-beta102]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta102 entry")

print("B. P1 THE ORPHAN SWEEP")
need("public static int pruneContainerProfiles(Context c)" in TAB,
     "B1 Tab.pruneContainerProfiles rides the tree")
need("private static void scheduleContainerPrune(final Context c)" in TAB
     and "scheduleContainerPrune(c);" in TAB,
     "B2 the background sweep + its alloc hook")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep; the reader moved in
# beta106 P1.3 — the Chromium-true NESTED profile.list restructure, dated
# there): the registry read is readProfileList (both shapes; the flat form
# stays for the fixtures) + the same namespace/kept filters.
need('return o.optJSONArray("profile.list");' in TAB
     and 'o.optJSONObject("profile").optJSONArray("list") != null' in TAB
     and "CONTAINER_PROFILE_PREFIX" in TAB,
     "B3 the registry read + the namespace/kept filter")
need("deleteTree(dir);" in TAB and "if (removed >= 32) break;" in TAB
     and '"container profiles prune removed=" + r' in TAB,
     "B4 deleteTree + the 32 cap + the prune diag")

print("C. P2 THE NO-WAIT DOOR")
need("public static boolean seedCopyArmed(int n)" in TAB
     and "SEED_WANT.contains(n)" in TAB,
     "C1 Tab.seedCopyArmed rides the tree")
need("if (com.bolt.browser.core.Tab.seedCopyArmed(n)) return;" in BA
     and BA.index("if (l == null) return;")
         < BA.index("if (com.bolt.browser.core.Tab.seedCopyArmed(n)) return;")
         < BA.index("l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);"),
     "C2 the no-wait line before the bounded await (the latch stays)")

print("D. THE PROBES")
need("orphanedContainerProfiles_arePruned_mappedOnesKept" in TF
     and "prune_skipsUnreadableRegistry_neverDeletes" in TF
     and "seedCopyArmed_tracksTheOneShotWant" in TF,
     "D1 the three new Robolectric probes ride ContainerSeedTest")

print()
if FAILS:
    print("RED %d — the beta102 laws are absent (pristine beta101 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta102 probe passes on this tree")
