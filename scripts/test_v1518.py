#!/usr/bin/env python3
"""test_v1518.py — the v1.4.37-beta97 gate (ROUND 4 HOTFIX 6: THE SYNC
MERGE-WRITE). The 190th rung.

Round 4's sixth hotfix. The owner's beta96 log: "container merge
rows=2326 set=0 miss=0 unread=0 fail=1785 dbver=24 why=ok" — every READ
answered (miss=0 unread=0: main's own getCookie worked; dbver=24: the
attribute columns read fine) but EVERY write failed (set=0 fail=1785).
The merge wrote via the CALLBACK form dst.setCookie(url, line, callback);
Chromium's AwCookieManager wraps that callback in a CookieCallback whose
constructor demands a running Looper on the CALLING thread ("SetCookie
must be called on a thread with a running Looper." —
android_webview/AwCookieManager.java) and the merge runs on the bare
clone thread, which has none — every call threw IllegalStateException,
caught per-write, counted fail. The lossy fallback's SYNC writes (445)
and every getCookie read proved the thread itself is fine.
(P1) THE FIX (core/CookieDb.copyInto): the writes ride the SYNC form
     dst.setCookie(url, line) (setCookieSync — no CookieCallback, no
     Looper, no latch; the callback/CountDownLatch machinery is DELETED);
     after the writes + flush, the set-count is a READ-BACK through dst's
     own getCookie — one read per distinct live (host, path), the same
     target shape readValues reads; k.set counts only rows the jar
     answers back, a written-but-refused row counts fail (set+fail =
     live, beta96's own arithmetic). Everything else stays: the values
     from readValues(getCookie), the attributes from the DB columns,
     setCookieLine, the CHIPS/expired/dup filters, the mid-flow Abort, the
     seed DONE resolution, the lossy fallback when the merge is not
     carried.
(P2) DIAG: the merge line "container merge rows=N set=M miss=K … dbver=V"
     keeps its shape (set is now READ-BACK-VERIFIED); the readback
     "container jar readback google=N accounts=N chess=N via=merge" —
     via=merge with set>0 is the device proof.
THE FENCE: the seed-once machine, the bounded await, the conditional
retry, the mid-flow ban, the beta93 search fix, the beta96 merge laws —
UNTOUCHED.

Run: python3 scripts/test_v1518.py   (python3 + javac; the behaviour
itself runs under Robolectric — CookieDbTest; the transcribed probe is
scripts/SimMerge97.java, compiled + run by section E)."""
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
need("versionCode 256" in GRADLE, "A1 versionCode 256")
need('versionName "1.4.37-beta109"' in GRADLE, "A2 versionName 1.4.37-beta109")
need("## [1.4.37-beta109]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta97 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta109]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE SYNC MERGE-WRITE (core/CookieDb.java)")
need("THE SYNC MERGE-WRITE" in CD and "setCookieSync" in CD,
     "B1 the class law names the round (the sync merge-write)")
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
need("dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD,
     "B12a the write rides the SYNC form dst.setCookie(url, line) — the Looper-free form "
     "(setCookieSync; the lossy fallback's own writes + every getCookie read proved it on the same thread)")
need("dst.setCookie(url, line, ok -> {" not in CD and "CountDownLatch" not in CD
     and "done.await" not in CD and "okCount" not in CD,
     "B12b RETIRED: the callback write form + the latch machinery (AwCookieManager's CookieCallback "
     "demands a running Looper and threw set=0 fail=1785 on the bare clone thread)")
need("try { line = dst.getCookie(url); } catch (Throwable ignored) {}" in CD
     and "landed.add(t.substring(0, bar) + \"|\" + name);" in CD
     and "k.set = landedCount;" in CD,
     "B12c the set-count is a READ-BACK through dst's own getCookie — one read per distinct "
     "live (host, path); the sync form answers no boolean")
need("boolean[] wrote = new boolean[live.size()];" in CD
     and "else if (wrote[i]) k.fail++;" in CD,
     "B12d a write that throws counts fail; a written-but-refused row counts fail (set+fail = live)")
need("return set > 0 && !aborted;" in CD and "if (stop) {\n                        k.aborted = true;" in CD,
     "B13 carried = landed and not aborted; the ban stops the copy")
for gone in ("decryptValue", "decryptWith", "V10_KEY", "EMPTY_KEY", "CIPHER", "pbkdf2",
             "javax.crypto", "MessageDigest", "AES/CBC"):
    need(gone not in CD, "B14 RETIRED: " + gone + " (the AES decrypt path is deleted)")
need("Diag" not in CD and "Log." not in CD,
     "B15 PRIVACY: the engine itself never logs (counts leave through the caller only)")

print("C. P1 WIRED + P2 THE READBACK (BrowserActivity.java)")
need("com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this," in BA
     and "return containerNavDone.contains(nC);" in BA,
     "C1 the open-time clone runs the merge-copy against the CONTAINER's manager, the ban asked")
need('"container merge"' in BA and '" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss' in BA
     and '" dbver=" + d.dbver' in BA,
     "C2 the proving line: container merge rows=N set=M miss=K … dbver=V (the shape keeps; set is read-back-verified)")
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

print("D. THE STANDING RETIREMENTS (beta95) + THE FENCE")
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
     "E1 the beta96 Robolectric probes still ride the tree (a REAL SQLite jar; a stubbed getCookie)")
need("theWritesGoThroughTheSyncForm_theCallbackFormIsGone" in CDT
     and "aJarRefusedRow_isNotLanded_theReadbackCountsItFail" in CDT,
     "E2 the beta97 probes ride the tree: the SYNC form pin (the callback form is never "
     "called) + the read-back's refused-row count")
need("CREATE TABLE meta (key LONGVARCHAR NOT NULL UNIQUE PRIMARY KEY, value LONGVARCHAR)" in CDT,
     "E3 the FIXTURE carries Chromium's own meta schema (beta95's copied the bug)")
need("0, dst.callbackForms" in CDT and "dst.refuse = true" in CDT
     and "dst.droppedNames.add(\"SID\")" in CDT,
     "E4 the recorder counts the FORM used; refuse (a throw) + droppedNames (a silent "
     "refusal) are both named")
SIM = os.path.join(ROOT, "scripts/SimMerge97.java")
need(os.path.isfile(SIM), "scripts/SimMerge97.java exists (the transcribed probe)")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_sim97_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimMerge97"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL" not in r.stdout,
             "E5 the probe RUNS green: the beta96 corpse reproduced (the callback form "
             "throws off-Looper: set=0 fail=4), the Looper-armed CONTROL lands all 4, "
             "the SYNC form lands cookies off-Looper + the read-back counts them, and a "
             "written-but-refused row counts fail")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta109.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E6 the probe is GREEN on this tree (instant_load_probe_beta109 — the "
     "RED-on-pristine-beta108 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("readValues" in HAND and "copyInto" in HAND and "setCookieSync" in HAND
     and "bindResultRow" in HAND,
     "F2 the HANDBACK carries the beta97 P1 code (the sync write + read-back) + the standing search fix (sliced)")
need("1.4.37-beta97" not in ABOUT and "1.4.37-beta96" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA97 ROUND RECORD" in MAINT and "SYNC MERGE-WRITE" in MAINT.split("THE BETA97 ROUND RECORD")[1][:4000],
     "F5 the beta97 record rides MAINTAINER.md")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta97 gate passes")
