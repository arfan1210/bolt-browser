#!/usr/bin/env python3
"""test_v1516.py — the v1.4.37-beta95 gate (ROUND 4 HOTFIX 4: the faithful
DECRYPT-COPY). The 188th rung.

Round 4's fourth hotfix. The owner's beta94 log read "container jar
readback … via=lossy" with NO "container clone=db" line: the file-level
DB clone never fired on the device (its dest-dir resolution failed —
"jar probe=unregistered"), so the LOSSY getCookie copy ran and mangled
Google AND chess.com (getCookie returns name=value only — no attributes).
(P1) THE FAITHFUL DECRYPT-COPY (core/CookieDb): main's own Cookies DB
     (the reliable location) is copied with -wal + -shm to a private
     temp dir, read, DECRYPTED with WebView's fixed OSCrypt key (tag
     "v10", PBKDF2-HMAC-SHA1(1, "peanuts", "saltysalt"), AES-128-CBC,
     IV = 16 spaces, PKCS padding; v24's SHA256(host_key) prefix
     verified on the RAW bytes then skipped), and every live cookie is
     re-set into the container's OWN profile CookieManager as a real
     Set-Cookie line built from the columns — Path / Domain / Secure /
     HttpOnly / SameSite / Expires. ALL hosts ride. The lossy copy is
     the LAST RESORT (DB absent/unreadable, nothing decrypted).
(P2) THE FRAGILE PATHS RETIRED: the file-level dest-dir clone
     (cloneDefaultCookieDb / freshProfileDir / the beta94 refresh / the
     want doors / the carried flag) is deleted; the beta93 recovery
     clear was already gone (beta94).
(P3) THE READBACK DIAG: "container jar readback google=N accounts=N
     chess=N via=<decrypt|lossy>" + "container decrypt rows=N set=M
     fail=K dbver=V" — counts only, never a value.
THE FENCE (the brief's own): the seed-once machine, the bounded await,
the conditional retry, the mid-flow ban and the beta93 search-crash fix
are UNTOUCHED (the mid-flow ban stops the decrypt-copy too — an aborted
copy writes NOTHING, not even the fallback).

Run: python3 scripts/test_v1516.py   (python3 + javac; the behaviour itself
runs under Robolectric — CookieDbTest; the transcribed probe is
scripts/SimDecrypt.java, compiled + run by section E)."""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
CD = rd("app/src/main/java/com/bolt/browser/core/CookieDb.java")
CDT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
SSPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 242" in GRADLE, "A1 versionCode 242")
need('versionName "1.4.37-beta95"' in GRADLE, "A2 versionName 1.4.37-beta95")
need("## [1.4.37-beta95]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta95 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta95]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE FAITHFUL DECRYPT-COPY (core/CookieDb.java — the upstream laws)")
need("public final class CookieDb" in CD, "B1 the class rides the tree")
need("0xfd, 0x62, 0x1f, (byte) 0xe5, (byte) 0xa2,\n            (byte) 0xb4, 0x02, 0x53, (byte) 0x9d, (byte) 0xfa, 0x14, 0x7c, (byte) 0xa9,\n            0x27, 0x27, 0x78" in CD,
     "B2 the v10 key = upstream's literal bytes (posix_key_provider.cc)")
need('"PBKDF2WithHmacSHA1"' in CD and '"saltysalt".getBytes' in CD
     and "1, 128)" in CD,
     "B3 the derivation: PBKDF2-HMAC-SHA1, 1 iteration, 128 bits, salt \"saltysalt\"")
need('"AES/CBC/NoPadding"' in CD and "IV[i] = 0x20;" in CD and 'TAG = "v10"' in CD,
     "B4 AES-128-CBC, no padding in the Cipher (the PKCS pad is stripped by hand), IV = 16 x 0x20, tag v10")
need("MessageDigest.getInstance(\"SHA-256\")" in CD and "dbver >= 24 && hostKey != null" in CD
     and "for (int i = 0; i < 32; i++) if (plain[i] != hash[i]) return null;" in CD
     and "off = 32;" in CD,
     "B5 the v24 SHA256(host_key) prefix is verified on the RAW bytes then skipped")
need("0xd0, (byte) 0xd0, (byte) 0xec, (byte) 0x9c," in CD
     and "decryptWith(EMPTY_KEY, body)" in CD,
     "B6 upstream's empty-password decrypt fallback rides (current Chromium)")
need('new File(new File(root, "Default"), "Cookies")' in CD
     and 'new File(root, "Cookies")' in CD and 'rn.startsWith("app_webview_")' in CD
     and 'if (rn.equals("app_webview")) return d;' in CD,
     "B7 main's DB: Default/Cookies first, then the root Cookies — the PLAIN "
     "app_webview root wins over any suffixed sibling")
need('{"", "-wal", "-shm"}' in CD and "java.nio.file.Files.copy(" in CD
     and "getCacheDir()" in CD,
     "B8 the DB + -wal + -shm copy to a private temp dir (Chromium holds the original)")
need('SELECT " + cols + " FROM cookies' in CD
     and "is_secure, is_httponly, samesite, top_frame_site_key, has_expires" in CD
     and "meta WHERE name = 'version'" in CD,
     "B9 the columns read (guarded by version) + the meta version")
need("dst.setCookie(url, line, ok -> {" in CD and "done.await(15, java.util.concurrent.TimeUnit.SECONDS)" in CD,
     "B10 the callback setCookie form + ONE bounded latch answer each verdict")
need('if (r.host.startsWith(".")) sb.append("; Domain=").append(r.host);' in CD
     and 'if (r.httponly != 0) sb.append("; HttpOnly");' in CD
     and 'else if (r.samesite == 0 && secure) sb.append("; SameSite=None");' in CD
     and '"; Expires="' in CD and "-11644473600000L" in CD,
     "B11 the Set-Cookie line carries Domain / HttpOnly / SameSite (None only with Secure) / Expires (µs since 1601)")
need("k.chips++;" in CD and "isExpired(r)" in CD and "return set > 0 && !aborted;" in CD,
     "B12 CHIPS rows + expired rows are skipped (counted); carried = landed and not aborted")
need("Diag" not in CD and "Log." not in CD,
     "B13 PRIVACY: the engine itself never logs (counts leave through the caller only)")
need("public static Copy copyInto(CookieManager dst, Context c, Abort abort)" in CD
     and "if (stop) {\n                        k.aborted = true;" in CD,
     "B14 the mid-flow ban is asked every 32 rows; an abort is named")

print("C. P1 WIRED + P3 THE READBACK (BrowserActivity.java)")
need("com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this," in BA
     and "return containerNavDone.contains(nC);" in BA,
     "C1 the open-time clone runs the decrypt-copy against the CONTAINER's manager, the ban asked")
need('"container decrypt"' in BA and '" rows=" + d.rows + " set=" + d.set + " fail=" + d.fail' in BA
     and '" dbver=" + d.dbver' in BA,
     "C2 the proving line: container decrypt rows=N set=M fail=K … dbver=V")
need('verdict = "decrypt";' in BA and 'via[0] = "decrypt";' in BA
     and 'verdict = "fallback-lossy";' in BA,
     "C3 carried -> decrypt; not carried -> the lossy fallback")
need("if (d.aborted) {" in BA and "midFlow[0] = true;" in BA
     and "final boolean held = navDone || midFlow[0];" in BA
     and "boolean seedOk = \"ok\".equals(v2) && !held;" in BA,
     "C4 an ABORTED copy writes nothing, not even the fallback (read as nav-committed)")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C5 the pinned seed line stays BYTE-EXACT (the fence)")
need("containerJarReadback(n, via[0]);" in BA
     and '"container jar readback"' in BA and '"https://www.chess.com/"' in BA,
     "C6 the readback rides the seed's own lane (via=<decrypt|lossy>)")

print("D. P2 THE FRAGILE PATHS RETIRED")
for sym in ("cloneDefaultCookieDb", "freshProfileDir", "refreshRefusal", "copyCookieSnapshot",
            "DB_CLONE_WANTED", "DB_CLONED", "dbCloneCarried", "allowDbClone",
            "withdrawDbClone", "takeDbCloneWant", "DB_REFRESH_MARKER", "containerSiblingLive"):
    need(sym not in TJ and sym not in BA, "D1 RETIRED: " + sym)
web = TJ.split("public static WebView createContainerWeb")[1][:1400]
need("ps.getOrCreateProfile(name)" in web
     and web.index("ps.getOrCreateProfile(name)")
     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),
     "D2 the profile is still registered BEFORE the container WebView constructs")
need('"container clone=db files="' not in TJ, "D3 RETIRED: the dest-dir clone's verdict line")

print("E. THE PROBES")
need("theKeyDerivation_matchesUpstreamsLiteralBytes" in CDT
     and "aRealEncryptedJar_readsDecryptsAndCopies" in CDT
     and "theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped" in CDT
     and "theMidFlowBan_stopsTheCopy" in CDT and "noDb_nothingCarries_theLossyFallbackMustRun" in CDT,
     "E1 the Robolectric probes ride the tree (a REAL SQLite jar the test encrypts itself)")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "E2 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA
     and "retryContainerManagerClone(t.profileId);" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "E3 the seed-once machine, the retry, the bounded await, the mid-flow ban")
SIM = os.path.join(ROOT, "scripts/SimDecrypt.java")
need(os.path.isfile(SIM), "scripts/SimDecrypt.java exists (the transcribed probe)")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simdec_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimDecrypt"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL" not in r.stdout,
             "E4 the probe RUNS green: the key equals upstream's literal bytes; a v10 "
             "blob round-trips to the original value with the SHA256(host) prefix "
             "verified on the raw bytes and skipped; a mismatched host, a foreign "
             "key, a bad length and a missing tag answer null; the empty-password "
             "fallback decrypts; the rebuilt line carries HttpOnly/Domain/SameSite/Expires")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta95.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E5 the probe is GREEN on this tree (instant_load_probe_beta95 — the "
     "RED-on-pristine-beta94 instrument; the beta94 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("pbkdf2" in HAND and "copyInto" in HAND and "bindResultRow" in HAND,
     "F2 the HANDBACK carries the beta95 P1 code + the standing search fix (sliced)")
need("1.4.37-beta95" not in ABOUT and "1.4.37-beta94" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("v1.4.37-beta95" in MAINT and "DECRYPT" in MAINT.split("v1.4.37-beta95")[1][:4000],
     "F5 the beta95 record rides MAINTAINER.md")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta95 gate passes")
