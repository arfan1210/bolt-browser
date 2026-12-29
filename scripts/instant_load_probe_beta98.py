#!/usr/bin/env python3
"""instant_load_probe_beta98.py — v1.4.37-beta98 Round 4 HOTFIX 7 (THE
CLOBBER GUARD — the carried jar is sealed)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta97 tree (the head 607adeb2's
code: version pins read 244/1.4.37-beta97; the clone thread's seed
resolution still reads seedOk = "ok".equals(v2) && !held — so a CARRIED
merge (verdict="merge") resolved the seed FAILED and the
construction-time lossy retry fired over the carried jar: the owner's
log read merge set=1781 then clone=manager cookies=444 retry=1, the
readback via=retry; no carried flag, no carried seal, no retry head
no-op) / GREEN on this tree."""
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
CJT = rd_opt("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")
SIM = rd_opt("scripts/SimRetryGuard.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
need("versionCode 245" in GRADLE
     and 'versionName "1.4.37-beta98"' in GRADLE,
     "A1 build.gradle 245 / 1.4.37-beta98")

print("B. P1 THE CLOBBER GUARD (BrowserActivity.java)")
need("boolean seedOk = !held && !\"threw\".equals(v2);" in BA,
     "B1 the seed law restored: a completed copy (any verdict but a throw) seeds DONE")
need("THE CARRIED JAR IS SEALED" in BA
     and "synchronized (containerCarried) { containerCarried.add(n); }" in BA,
     "B2 the carried branch seals the jar (the carried flag set)")
need("protected final java.util.HashSet<Integer> containerCarried =" in BA,
     "B3 the containerCarried set rides the tree")
need("&& !containerCarried(t.profileId)) {" in BA,
     "B4 the construction-time retry guard skips a carried container")
need("if (containerCarried(n) || seedState(n) == SEED_DONE) return;" in BA,
     "B5 the retry's HEAD no-ops for a carried jar or a DONE seed")
need("retryContainerManagerClone(t.profileId);" in BA,
     "B6 the retry call stays (its own class: the open-time probe failed)")
need("theRetry_neverRuns_overACarriedOrSeededJar" in CJT,
     "B7 the Robolectric clobber-guard probe rides the tree")
need("class SimRetryGuard" in SIM and "CLOBBER GUARD" in SIM,
     "B8 the transcribed state machine rides the tree")

print("C. THE FENCE (the brief's own: untouched)")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C1 the pinned seed line stays byte-exact")
need("l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA,
     "C2 the seed-once machine + the bounded await stay")
need('"container merge"' in BA and 'via[0] = "merge";' in BA,
     "C3 the merge line + the merge lane stay")

print("D. THE STANDING INVARIANTS")
need("## [1.4.37-beta98]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta98]") < CHANGELOG.index("## [1.4.37-beta97]"),
     "D1 the CHANGELOG carries beta98 ABOVE beta97")
need("1.4.37-beta98" not in ABOUT and "1.4.37-beta97" not in ABOUT,
     "D2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta98 probe passes on this tree")
