#!/usr/bin/env python3
"""instant_load_probe_beta96.py — v1.4.37-beta96 Round 4 HOTFIX 5 (the
MERGE-COPY)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta95 tree (the head 8e8e56a0's
code: version pins read 242/1.4.37-beta95; core/CookieDb DECRYPTS the
values with the peanuts/v10 AES recipe — the path that failed for every
row on the owner's device — and reads the meta version from the column
"name" (Chromium's is "key"), so dbver read 0; no getCookie value merge,
no "container merge" line) / GREEN on this tree."""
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
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
CD = rd_opt("app/src/main/java/com/bolt/browser/core/CookieDb.java")
CDT = rd_opt("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")
SIM = rd_opt("scripts/SimMerge.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
need("versionCode 243" in GRADLE
     and 'versionName "1.4.37-beta96"' in GRADLE,
     "A1 build.gradle 243 / 1.4.37-beta96")

print("B. P1 THE MERGE-COPY (core/CookieDb)")
need("SELECT value FROM meta WHERE key = 'version'" in CD,
     "B1 the meta version reads Chromium's OWN key column ('key')")
need("static java.util.HashMap<String, String> readValues(CookieManager src, List<Row> rows, Copy k)" in CD
     and 'src.getCookie(url);' in CD,
     "B2 the VALUES come from MAIN's own getCookie")
need("k.miss++;" in CD and "values = readValues(src, live, k);" in CD,
     "B3 a row main does not answer is a miss; only live rows are read")
for gone in ("decryptValue", "V10_KEY", "AES/CBC/NoPadding", "javax.crypto"):
    need(gone not in CD, "B4 RETIRED: " + gone)
need("theMetaVersion_readsChromiumsOwnKeyColumn" in CDT
     and "aRealJar_mergesMainValuesWithDbAttributes" in CDT,
     "B5 the Robolectric probes ride the tree")
need("class SimMerge" in SIM, "B6 the transcribed probe rides the tree")

print("C. THE WIRING + P3 THE READBACK")
need('"container merge"' in BA and '" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss' in BA,
     "C1 container merge rows=N set=M miss=K rides the open-time clone")
need('verdict = "merge";' in BA and 'via[0] = "merge";' in BA, "C2 verdict + readback lane = merge")
need('verdict = "fallback-lossy";' in BA, "C3 the lossy copy is the fallback only")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C4 the pinned seed line stays byte-exact")

print("D. THE FENCE (the brief's own: untouched)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "D1 the seed-once machine + the bounded await stay")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "D2 the beta92 domain-scope legs stay (the fallback's legs)")

print("E. THE STANDING INVARIANTS")
need("## [1.4.37-beta96]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta96]") < CHANGELOG.index("## [1.4.37-beta95]"),
     "E1 the CHANGELOG carries beta96 ABOVE beta95")
need("1.4.37-beta96" not in ABOUT and "1.4.37-beta95" not in ABOUT,
     "E2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta96 probe passes on this tree")
