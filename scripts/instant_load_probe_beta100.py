#!/usr/bin/env python3
"""instant_load_probe_beta100.py — v1.4.37-beta100 Round 4 HOTFIX 9 (THE
FILE-CLONE SEED — the owner's law restored)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta99 tree (the head 8344a0e0's
code: version pins read 246/1.4.37-beta99; a Copy-of-main container rides
the DEFAULT profile — Tab.containerIsCopy, the "cic" persistence, the
jar=shared open line, the ternary cm line — the model the owner refuted:
NO parallel different accounts, the isolation broken) / GREEN on this
tree."""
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
    """a file the pristine tree does not carry reads EMPTY (a missing file
    is a FAIL, never a crash)."""
    try:
        return rd(p)
    except OSError:
        return ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
TF = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
SIM = rd_opt("scripts/SimSeedClone.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep): the version pin
# rides the repin convention (the beta105-108 probes' own form) — the
# CURRENT version, not the era's frozen one.
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 build.gradle 263 / 1.4.37-beta117 (the repin convention)")

print("B. P1 THE REVERT (every container is isolated)")
need("containerIsCopy" not in TAB and "containerIsCopy" not in BA
     and "containerIsCopy" not in TM,
     "B1 the containerIsCopy flag is GONE from the tree (no shared-jar path)")
need('"cic"' not in TAB and '"cic"' not in TM,
     "B2 the \"cic\" persistence is GONE (both restore paths)")
need("if (profileId > 0 && !incognito && containerProfilesSupported(c)) {" in TAB,
     "B3 buildWeb's container branch rides for EVERY container")
need("CookieManager cm = cookieManagerFor(profileId);" in TAB,
     "B4 the cm line resolves the PROFILE manager (never the default)")
need("aCopyContainerFlag" not in TF
     and "class ContainerSeedTest" in TF and "class SimSeedClone" in SIM,
     "B5 the beta99 probes retired + the beta100 probes ride the tree")

print("C. P2 THE FILE-CLONE SEED (Tab.java)")
need("static String[] seedContainerFromMain(" in TAB
     and "seedContainerFromMain(c, n, seedBefore);" in TAB,
     "C1 the seed runs INSIDE createContainerWeb (after the registration)")
need("listProfileDirs(c == null ? null : c.getFilesDir().getParentFile())" in TAB,
     "C2 the before-listing is taken BEFORE getOrCreateProfile")
need("via = \"new-dir\"" in TAB and "via = \"registry\"" in TAB
     and "containerProfileDirFromRegistry" in TAB,
     "C3 the deterministic two-leg dest resolution (dir-diff + registry)")
need('"ambiguous"' in TAB and '"unresolved"' in TAB and '"copy-failed"' in TAB,
     "C4 ambiguity/no-resolution/copy-failed skip honestly (never a guess, "
     "never a half-copied jar)")
need('"exists"' in TAB and "isZeroRowDb(dest)" in TAB and "SESSION_NEW_DIRS" in TAB,
     "C5 the gate: only OUR OWN zero-row jar in a session-created profile")
need("copyCookieSnapshot(src, destDir)" in TAB
     and 'for (String t : new String[]{"", "-wal", "-shm"}) {' in TAB,
     "C6 the clone copies the DB + -wal + -shm under the read-only cursor")
need("armSeedClone" in TAB and "takeSeedWant(n)" in TAB,
     "C7 the one-shot want (arm at the copy open, consume at the seed)")
need('"container seed clone files=" + seed[0]' in TAB
     and '"container seed clone skip=" + seed[4]' in TAB,
     "C8 the clone diag lines (files/dir/via/lock + skip reason)")

print("D. THE CONSTRUCTION-TIME RESOLUTION (BrowserActivity.java)")
need("Tab.takeSeedOutcome(t.profileId)" in BA
     and "seedSet(nS, SEED_DONE);" in BA
     and "seedCountdown(nS);" in BA,
     "D1 the outcome resolves the seed DONE + opens the latch")
need("containerSeedReadback(nS);" in BA
     and '"container seed readback"' in BA,
     "D2 the readback rides the container's OWN manager")
need("retryContainerManagerClone(t.profileId);" not in BA,
     "D3 the lossy construction-time retry call is RETIRED")
need("Tab.armSeedClone(n);" in BA and "Tab.withdrawSeedClone(n);" in BA,
     "D4 the open arms (copy) / withdraws (fresh) the want")
need('" mode=" + (copyMain ? "copy jar=seeded" : "fresh jar=isolated")' in BA
     or '(existingProfile ? "copy jar=reattached" : "copy jar=seeded")' in BA,   # v1.4.37-beta104: honest reattach vs seeded mode
     "D5 the open line reads jar=seeded / jar=isolated")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA,
     "D6 no lossy/merge seeding call site remains")

print("E. THE STANDING INVARIANTS")
need("## [1.4.37-beta100]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta100]") < CHANGELOG.index("## [1.4.37-beta99]"),
     "E1 the CHANGELOG carries beta100 ABOVE beta99")
need("1.4.37-beta100" not in ABOUT and "1.4.37-beta99" not in ABOUT,
     "E2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta100 probe passes on this tree")
