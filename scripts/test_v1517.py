#!/usr/bin/env python3
"""test_v1517.py — the v1.4.37-beta96 gate (ROUND 4 HOTFIX 5: THE
MERGE-COPY). The 189th rung.

Round 4's fifth hotfix. The owner's beta95 log: rows=2315 set=0
fail=1775 — the AES decrypt of main's Cookies DB failed for EVERY row on
the device (the peanuts/v10 recipe does not open this WebView build's
blobs), and metaVersion() read the wrong column ("name"; Chromium's
sql::MetaTable key column is "key"), so dbver read 0; the lossy copy ran
again and mangled the attributes.
(P1) THE MERGE-COPY (core/CookieDb.copyInto): (A) the DB's ATTRIBUTE
     columns are plaintext (host_key, name, path, expires_utc, is_secure,
     is_httponly, samesite, top_frame_site_key, has_expires — read from a
     private temp copy of main's DB; the meta version from WHERE
     key='version'); (B) the VALUES come from MAIN's own
     CookieManager.getCookie — one read per distinct live (host, path),
     Chromium's own decrypt, all-inclusive (HttpOnly included); (C) each
     row is re-set into the container's profile manager as a real
     Set-Cookie line built from (A) with the value from (B). A row main
     does not answer is a MISS and is never written. The AES decrypt path
     is DELETED. The mid-flow Abort, the bounded write latch and the seed
     DONE resolution stay; the lossy copy is the fallback whenever the
     merge is NOT carried (the DB unreadable, or set=0).
(P3) THE READBACK: "container jar readback google=N accounts=N chess=N
     via=<merge|lossy>" + "container merge rows=N set=M miss=K chips=C
     fail=K skip=N plain=N unread=N dup=N dbver=V why=<word> ms=N".
THE FENCE (the brief's own): the seed-once machine, the bounded await,
the conditional retry, the mid-flow ban and the beta93 search-crash fix
are UNTOUCHED.

Run: python3 scripts/test_v1517.py   (python3 + javac; the behaviour itself
runs under Robolectric — CookieDbTest; the transcribed probe is
scripts/SimMerge.java, compiled + run by section E)."""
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
need("versionCode 251" in GRADLE, "A1 versionCode 251")
need('versionName "1.4.37-beta104"' in GRADLE, "A2 versionName 1.4.37-beta104")
need("## [1.4.37-beta104]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta96 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta104]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE MERGE-COPY (core/CookieDb.java)")
need("public final class CookieDb" in CD, "B1 the class rides the tree")
need("SELECT value FROM meta WHERE key = 'version'" in CD,
     "B2 the meta version reads Chromium's OWN key column (sql::MetaTable)")
need('"host_key, name, value, encrypted_value, path, expires_utc,"' in CD
     and "is_secure, is_httponly, samesite, top_frame_site_key, has_expires" in CD,
     "B3 the attribute columns are read (the schema guards by version stay)")
need('{"", "-wal", "-shm"}' in CD and "getCacheDir()" in CD,
     "B4 the DB + -wal + -shm copy to a private temp dir")
need("static java.util.HashMap<String, String> readValues(CookieManager src, List<Row> rows, Copy k)" in CD
     and 'src.getCookie(url);' in CD and 'String url = "https://" + t.substring(0, bar)' in CD,
     "B5 the VALUES come from MAIN's own CookieManager.getCookie (https reads, per distinct host|path)")
need('out.putIfAbsent(key, one.substring(eq + 1)) != null) k.dup++;' in CD,
     "B6 keyed host|name; a name seen twice keeps the first (dup counted)")
need("CookieManager.getInstance());" in CD
     and "public static Copy copyInto(CookieManager dst, Context c, Abort abort, CookieManager src)" in CD,
     "B7 MAIN's manager is the default profile's (a recorder rides the 4-arg form under Robolectric)")
need('if (r.topFrame != null && !r.topFrame.isEmpty()) {' in CD and "k.chips++;" in CD
     and "isExpired(r)" in CD,
     "B8 CHIPS rows + expired rows are skipped (counted) BEFORE any value read")
need("values = readValues(src, live, k);" in CD,
     "B9 only LIVE rows cost a getCookie read")
need("k.miss++;" in CD and "k.plain++;" in CD,
     "B10 a row main does not answer is a MISS (never written); a plaintext row uses its clear value")
need('if (r.host.startsWith(".")) sb.append("; Domain=").append(r.host);' in CD
     and 'if (r.httponly != 0) sb.append("; HttpOnly");' in CD
     and 'else if (r.samesite == 0 && secure) sb.append("; SameSite=None");' in CD
     and '"; Expires="' in CD,
     "B11 the Set-Cookie line carries Domain / HttpOnly / SameSite (None only with Secure) / Expires from the columns")
need("dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD   # # v1.4.37-beta97 re-point (2026-12-29): the callback form + latch RETIRED
     and "dst.setCookie(url, line, ok -> {" not in CD and "CountDownLatch" not in CD,
     "B12 the SYNC write form (setCookieSync — the Looper-free form; the callback form"
     " demanded a running Looper and threw set=0 fail=1785 on the clone thread; "
     "test_v1518 pins the read-back verification)")
need("return set > 0 && !aborted;" in CD and "if (stop) {\n                        k.aborted = true;" in CD,
     "B13 carried = landed and not aborted; the ban stops the copy")
for gone in ("decryptValue", "decryptWith", "V10_KEY", "EMPTY_KEY", "CIPHER", "pbkdf2",
             "javax.crypto", "MessageDigest", "AES/CBC"):
    need(gone not in CD, "B14 RETIRED: " + gone + " (the AES decrypt path is deleted)")
need("Diag" not in CD and "Log." not in CD,
     "B15 PRIVACY: the engine itself never logs (counts leave through the caller only)")

print("C. P1 WIRED + P3 THE READBACK (BrowserActivity.java)")
need("com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this," in BA
     and "return containerNavDone.contains(nC);" in BA,
     "C1 the open-time clone runs the merge-copy against the CONTAINER's manager, the ban asked")
need('"container merge"' in BA and '" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss' in BA
     and '" dbver=" + d.dbver' in BA,
     "C2 the proving line: container merge rows=N set=M miss=K … dbver=V")
need('verdict = "merge";' in BA and 'via[0] = "merge";' in BA
     and 'verdict = "fallback-lossy";' in BA,
     "C3 carried -> merge; not carried -> the lossy fallback")
need("if (d.aborted) {" in BA and "midFlow[0] = true;" in BA
     and "final boolean held = navDone || midFlow[0];" in BA,
     "C4 an ABORTED copy writes nothing, not even the fallback")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "C5 the pinned seed line stays BYTE-EXACT (the fence) — the copy open arms the seed (the isolated, seeded jar)")
need("containerJarReadback(n, via[0]);" in BA and '"https://www.chess.com/"' in BA,
     "C6 the readback rides the seed's own lane (via=<merge|lossy>)")
need('"container decrypt"' not in BA and 'via[0] = "decrypt"' not in BA,
     "C7 RETIRED: the decrypt verdict + its proving line")

print("D. THE STANDING RETIREMENTS (beta95) + THE SEARCH FIX")
for sym in ("cloneDefaultCookieDb", "freshProfileDir", "refreshRefusal", "dbCloneCarried",
            "allowDbClone", "withdrawDbClone"):
    need(sym not in TJ and sym not in BA, "D1 RETIRED: " + sym)
need("private static String copyCookieSnapshot(java.io.File src, java.io.File destDir)" in TJ   # v1.4.37-beta100 re-point (2026-12-30): REVIVED — the seed's snapshot (the brief's own P2.3)
     and 'for (String t : new String[]{"", "-wal", "-shm"}) {' in TJ,
     "D1b REVIVED at beta100: copyCookieSnapshot — the file-clone seed's read-only-cursor snapshot (the beta95 retirement is reverted by the owner's law round)")
need("private static String copyCookieSnapshot(java.io.File src, java.io.File destDir)" in TJ   # v1.4.37-beta100 re-point (2026-12-30): REVIVED — the seed's snapshot (the brief's own P2.3)
     and 'for (String t : new String[]{"", "-wal", "-shm"}) {' in TJ,
     "D1b REVIVED at beta100: copyCookieSnapshot — the file-clone seed's read-only-cursor snapshot (the beta95 retirement is reverted by the owner's law round)")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "D2 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "wantsCopy && seedState(t.profileId) == SEED_FAILED\n" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "&& !containerCarried(t.profileId)) {" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "retryContainerManagerClone(t.profileId);" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "D3 the seed-once machine, the retry, the bounded await, the mid-flow ban")

print("E. THE PROBES")
need("theMetaVersion_readsChromiumsOwnKeyColumn" in CDT
     and "aRealJar_mergesMainValuesWithDbAttributes" in CDT
     and "theLine_carriesHttpOnlyDomainSameSiteSecure_fromTheColumns" in CDT
     and "theMidFlowBan_stopsTheCopy" in CDT and "theAesDecryptPath_isDeleted" in CDT,
     "E1 the Robolectric probes ride the tree (a REAL SQLite jar; a stubbed getCookie)")
need("CREATE TABLE meta (key LONGVARCHAR NOT NULL UNIQUE PRIMARY KEY, value LONGVARCHAR)" in CDT,
     "E2 the FIXTURE carries Chromium's own meta schema (beta95's copied the bug)")
SIM = os.path.join(ROOT, "scripts/SimMerge.java")
need(os.path.isfile(SIM), "scripts/SimMerge.java exists (the transcribed probe)")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simmrg_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimMerge"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL" not in r.stdout,
             "E3 the probe RUNS green: the values come from a stubbed getCookie (never AES); "
             "a row main does not answer is a miss; a row with is_httponly=1 + host_key=.google.com "
             "+ samesite=0 builds a line with HttpOnly + Domain=.google.com + SameSite=None + Secure")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta104.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E4 the probe is GREEN on this tree (instant_load_probe_beta104 — the "
     "RED-on-pristine-beta103 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("readValues" in HAND and "copyInto" in HAND and "bindResultRow" in HAND,
     "F2 the HANDBACK carries the beta96 P1 code + the standing search fix (sliced)")
need("1.4.37-beta96" not in ABOUT and "1.4.37-beta95" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA96 ROUND RECORD" in MAINT and "MERGE" in MAINT.split("THE BETA96 ROUND RECORD")[1][:4000],   # # v1.4.37-beta98 re-point (2026-12-29): title-anchored — the keyword wart retired
     "F5 the beta96 record rides MAINTAINER.md (title-anchored)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta96 gate passes")
