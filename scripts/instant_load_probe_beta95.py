#!/usr/bin/env python3
"""instant_load_probe_beta95.py — v1.4.37-beta95 Round 4 HOTFIX 4 (the
faithful DECRYPT-COPY)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta94 tree (the head 01671bf5's
code: version pins read 241/1.4.37-beta94; there is no core/CookieDb and
no "container decrypt" line — the carryover was the file-level dest-dir
DB clone (cloneDefaultCookieDb / freshProfileDir / the beta94 refresh),
which never fired on the owner's device, plus the lossy getCookie copy;
the lossy call site carried a db-clone skip) / GREEN on this tree."""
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
SIM = rd_opt("scripts/SimDecrypt.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
need("versionCode 242" in GRADLE
     and 'versionName "1.4.37-beta95"' in GRADLE,
     "A1 build.gradle 242 / 1.4.37-beta95")

print("B. P1 THE FAITHFUL DECRYPT-COPY (core/CookieDb)")
need("public final class CookieDb" in CD
     and '"PBKDF2WithHmacSHA1"' in CD and '"saltysalt"' in CD
     and '"AES/CBC/NoPadding"' in CD and 'TAG = "v10"' in CD,
     "B1 the engine: the fixed-key decrypt (tag v10, peanuts/saltysalt, AES-128-CBC)")
need("MessageDigest.getInstance(\"SHA-256\")" in CD and "off = 32;" in CD,
     "B2 the v24 SHA256(host_key) prefix is verified on the raw bytes then skipped")
need('"", "-wal", "-shm"' in CD, "B3 main's DB + siblings copy to a private temp dir")
need("dst.setCookie(url, line, ok -> {" in CD and '" ; HttpOnly"' not in CD
     and '"; HttpOnly"' in CD and '"; Domain="' in CD,
     "B4 every real attribute rides the rebuilt Set-Cookie line")
need("theKeyDerivation_matchesUpstreamsLiteralBytes" in CDT
     and "aRealEncryptedJar_readsDecryptsAndCopies" in CDT,
     "B5 the Robolectric probes ride the tree")
need("class SimDecrypt" in SIM, "B6 the transcribed probe rides the tree")

print("C. THE WIRING + P3 THE READBACK")
need('"container decrypt"' in BA and '" rows=" + d.rows + " set=" + d.set + " fail=" + d.fail' in BA,
     "C1 container decrypt rows=N set=M fail=K rides the open-time clone")
need('verdict = "fallback-lossy";' in BA, "C2 the lossy copy is the LAST RESORT only")
need("containerJarReadback(n, via[0]);" in BA, "C3 the readback names the seed's lane")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C4 the pinned seed line stays byte-exact")

print("D. P2 THE FRAGILE PATHS RETIRED")
for sym in ("cloneDefaultCookieDb", "freshProfileDir", "refreshRefusal", "dbCloneCarried",
            "allowDbClone", "withdrawDbClone"):
    need(sym not in TJ and sym not in BA, "D1 RETIRED: " + sym)
web = TJ.split("public static WebView createContainerWeb")[1][:1400] \
    if "public static WebView createContainerWeb" in TJ else ""
need("ps.getOrCreateProfile(name)" in web
     and web.index("ps.getOrCreateProfile(name)") < web.index("new com.bolt.browser.ui.BoltWeb(wctx)")
     if web else False,
     "D2 the profile is still registered BEFORE the container WebView constructs")

print("E. THE FENCE (the brief's own: untouched)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "E1 the seed-once machine + the bounded await stay")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "E2 the beta92 domain-scope legs stay (the fallback's legs)")

print("F. THE STANDING INVARIANTS")
need("## [1.4.37-beta95]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta95]") < CHANGELOG.index("## [1.4.37-beta94]"),
     "F1 the CHANGELOG carries beta95 ABOVE beta94")
need("1.4.37-beta95" not in ABOUT and "1.4.37-beta94" not in ABOUT,
     "F2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta95 probe passes on this tree")
