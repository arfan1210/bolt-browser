#!/usr/bin/env python3
"""instant_load_probe_beta97.py — v1.4.37-beta97 Round 4 HOTFIX 6 (the
SYNC MERGE-WRITE)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta96 tree (the head 2431996e's
code: version pins read 243/1.4.37-beta96; core/CookieDb writes via the
CALLBACK form dst.setCookie(url, line, callback) — the form Chromium's
AwCookieManager refuses on a thread without a running Looper
("SetCookie must be called on a thread with a running Looper."),
so EVERY write threw on the Looper-less clone thread: the owner's
beta96 log read set=0 fail=1785; no sync write form, no read-back
verification) / GREEN on this tree."""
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
CD = rd_opt("app/src/main/java/com/bolt/browser/core/CookieDb.java")
CDT = rd_opt("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")
SIM = rd_opt("scripts/SimMerge97.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
need("versionCode 244" in GRADLE
     and 'versionName "1.4.37-beta97"' in GRADLE,
     "A1 build.gradle 244 / 1.4.37-beta97")

print("B. P1 THE SYNC MERGE-WRITE (core/CookieDb)")
need("THE SYNC MERGE-WRITE" in CD and "setCookieSync" in CD,
     "B1 the class law names the round")
need("dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD,
     "B2 the write rides the SYNC form dst.setCookie(url, line) — the "
     "Looper-free form the lossy fallback proved on the same thread")
need("dst.setCookie(url, line, ok -> {" not in CD and "CountDownLatch" not in CD,
     "B3 RETIRED: the callback write form + the latch (AwCookieManager's "
     "CookieCallback demands a running Looper — threw set=0 fail=1785)")
need("k.set = landedCount;" in CD
     and "try { line = dst.getCookie(url); } catch (Throwable ignored) {}" in CD,
     "B4 the set-count is a READ-BACK through dst's own getCookie (the sync "
     "form answers no boolean)")
need("SELECT value FROM meta WHERE key = 'version'" in CD
     and "values = readValues(src, live, k);" in CD,
     "B5 the beta96 merge laws stay (the key column; the values from main's getCookie)")
need("theWritesGoThroughTheSyncForm_theCallbackFormIsGone" in CDT
     and "aJarRefusedRow_isNotLanded_theReadbackCountsItFail" in CDT,
     "B6 the beta97 Robolectric probes ride the tree")
need("class SimMerge97" in SIM and "running Looper" in SIM,
     "B7 the transcribed probe rides the tree (the chromium guard transcribed)")

print("C. THE WIRING + P2 THE READBACK")
need('"container merge"' in BA and '" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss' in BA,
     "C1 container merge rows=N set=M miss=K rides the open-time clone (the line's shape keeps)")
need('verdict = "merge";' in BA and 'via[0] = "merge";' in BA,
     "C2 verdict + readback lane = merge (via=merge with set>0 is the device proof)")
need('verdict = "fallback-lossy";' in BA,
     "C3 the lossy copy is the fallback when the merge is not carried")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C4 the pinned seed line stays byte-exact")

print("D. THE FENCE (the brief's own: untouched)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "D1 the seed-once machine + the bounded await stay")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "D2 the beta92 domain-scope legs stay (the fallback's legs)")

print("E. THE STANDING INVARIANTS")
need("## [1.4.37-beta97]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta97]") < CHANGELOG.index("## [1.4.37-beta96]"),
     "E1 the CHANGELOG carries beta97 ABOVE beta96")
need("1.4.37-beta97" not in ABOUT and "1.4.37-beta96" not in ABOUT,
     "E2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta97 probe passes on this tree")
