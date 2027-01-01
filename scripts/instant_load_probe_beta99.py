#!/usr/bin/env python3
"""instant_load_probe_beta99.py — v1.4.37-beta99 Round 4 HOTFIX 8 (THE
SHARED JAR — a Copy-of-main container shares main's LIVE cookie jar)'s
RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta98 tree (the head 3dff16d1's
code: version pins read 245/1.4.37-beta98; a Copy-of-main container is
built on its OWN isolated profile with a SNAPSHOT copy of main's jar —
openContainerTab arms the seed + the clone, buildWeb setProfile's the
container WebView unconditionally for profileId>0; no containerIsCopy
flag, no "cic" persistence, no jar=shared open line — the model the
owner's beta98 log refuted: a faithful 1776-cookie merge was still
rejected) / GREEN on this tree."""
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
TF = rd_opt("app/src/test/java/com/bolt/browser/core/TabCopyFlagTest.java")
SIM = rd_opt("scripts/SimCopyShare.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
need("versionCode 246" in GRADLE
     and 'versionName "1.4.37-beta99"' in GRADLE,
     "A1 build.gradle 246 / 1.4.37-beta99")

print("B. P1 THE SHARED JAR (Tab.java + TabManager.java)")
need("public boolean containerIsCopy = false;" in TAB,
     "B1 the containerIsCopy field rides the tree")
need("!containerIsCopy" in TAB
     and "containerProfilesSupported(c))" in TAB,
     "B2 buildWeb skips the container branch for a copy tab (the default jar — main's live one)")
need("containerIsCopy ? CookieManager.getInstance()" in TAB,
     "B3 the cookie-manager line resolves the DEFAULT manager for a copy tab")
need('o.put("cic", true);' in TAB
     and 'optBoolean("cic", false)' in TM,
     "B4 the flag persists + restores (\"cic\")")
need('" mode=" + (copyMain ? "copy jar=shared" : "fresh jar=isolated")' in BA,
     "B5 the open line reads jar=shared / jar=isolated")
need("t.containerIsCopy = true;" in BA and "t.containerIsCopy = false;" in BA,
     "B6 the open sets the flag: copy=true, fresh=false")
need("aCopyContainerFlag_roundTripsThroughJson" in TF
     and "class SimCopyShare" in SIM,
     "B7 the probes ride the tree")

print("C. THE RETIREMENT (the copy-time clone)")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA,
     "C1 the copy-time clone call is RETIRED (nothing to clone)")
need("containerWantsCopy.add(n)" not in BA,
     "C2 the wants producer is RETIRED (the construction retry can never arm)")

print("D. THE STANDING INVARIANTS")
need("## [1.4.37-beta99]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta99]") < CHANGELOG.index("## [1.4.37-beta98]"),
     "D1 the CHANGELOG carries beta99 ABOVE beta98")
need("1.4.37-beta99" not in ABOUT and "1.4.37-beta98" not in ABOUT,
     "D2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta99 probe passes on this tree")
