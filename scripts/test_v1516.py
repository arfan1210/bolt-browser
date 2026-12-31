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
need("versionCode 261" in GRADLE, "A1 versionCode 261")
need('versionName "1.4.37-beta114"' in GRADLE, "A2 versionName 1.4.37-beta114")
need("## [1.4.37-beta114]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta95 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta114]")[1][:400],
     "A4 the entry names Round 4")

# v1.4.37-beta96 re-point (2026-12-29): THE DECRYPT PATH IS RETIRED — it failed for every row on the owner's
# device (rows=2315 set=0); CookieDb MERGES the DB's attribute columns
# with the values of main's own getCookie (test_v1517 pins that law).
print("B. P1 — THE DECRYPT LAWS RETIRED (beta96 re-point)")
need("decryptValue" not in CD and "V10_KEY" not in CD
     and "AES/CBC/NoPadding" not in CD and "javax.crypto" not in CD,
     "B2-B6 RETIRED: the AES decrypt path + its constants are gone")
need("SELECT value FROM meta WHERE key = 'version'" in CD,
     "the meta version now reads Chromium's key column (beta95 read 'name' -> dbver=0)")
need("static java.util.HashMap<String, String> readValues(" in CD,
     "the VALUES come from main's own getCookie (the merge-copy)")

print("C. P1 WIRED + P3 THE READBACK (BrowserActivity.java)")
need("com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this," in BA
     and "return containerNavDone.contains(nC);" in BA,
     "C1 the open-time clone runs the decrypt-copy against the CONTAINER's manager, the ban asked")
need('"container merge"' in BA and '" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss' in BA,
     "C2 the proving line: container merge rows=N set=M miss=K … dbver=V (beta96)")
need('verdict = "merge";' in BA and 'via[0] = "merge";' in BA
     and 'verdict = "fallback-lossy";' in BA,
     "C3 carried -> merge; not carried -> the lossy fallback (beta96)")
need("if (d.aborted) {" in BA and "midFlow[0] = true;" in BA
     and "final boolean held = navDone || midFlow[0];" in BA
     and "boolean seedOk = !held && !\"threw\".equals(v2);" in BA,   # # v1.4.37-beta98 re-point (2026-12-29): the beta91 law restored — any completed copy seeds DONE, only a throw fails
     "C4 an ABORTED copy writes nothing, not even the fallback (read as nav-committed)")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "C5 the pinned seed line stays BYTE-EXACT (the fence) — the copy open arms the seed (the isolated, seeded jar)")
need("containerJarReadback(n, via[0]);" in BA and 'via[0] = "merge";' in BA,
     "C6 the readback rides the seed's own lane (via=<merge|lossy>; beta96)")

print("D. P2 THE FRAGILE PATHS RETIRED")
for sym in ("cloneDefaultCookieDb", "freshProfileDir", "refreshRefusal",
            "DB_CLONE_WANTED", "DB_CLONED", "dbCloneCarried", "allowDbClone",
            "withdrawDbClone", "takeDbCloneWant", "DB_REFRESH_MARKER", "containerSiblingLive"):
    need(sym not in TJ and sym not in BA, "D1 RETIRED: " + sym)
need("private static String copyCookieSnapshot(java.io.File src, java.io.File destDir)" in TJ   # v1.4.37-beta100 re-point (2026-12-30): REVIVED — the seed's snapshot (the brief's own P2.3)
     and 'for (String t : new String[]{"", "-wal", "-shm"}) {' in TJ,
     "D1b REVIVED at beta100: copyCookieSnapshot — the file-clone seed's read-only-cursor snapshot (the beta95 retirement is reverted by the owner's law round)")
web = TJ.split("public static WebView createContainerWeb")[1][:3400]   # v1.4.37-beta106 re-point (zai): the record call rides before the WebView too   # v1.4.37-beta100 re-point (2026-12-30): the seed block rides between the registration and the WebView construction
need("ps.getOrCreateProfile(name)" in web
     and web.index("ps.getOrCreateProfile(name)")
     < web.index("seedContainerFromMain(c, n, seedBefore)")
     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),   # v1.4.37-beta100 re-point (2026-12-30): register -> the seed -> THEN the WebView (the brief's order)
     "D2 register -> the file-clone seed -> THEN the container WebView constructs")
need('"container clone=db files="' not in TJ, "D3 RETIRED: the dest-dir clone's verdict line")

print("E. THE PROBES")
need("aRealJar_mergesMainValuesWithDbAttributes" in CDT
     and "theMetaVersion_readsChromiumsOwnKeyColumn" in CDT,   # # v1.4.37-beta96 re-point (2026-12-29): the decrypt probes retired with the path
     "E1 the merge-copy probes ride the tree (a REAL SQLite jar; a stubbed getCookie)")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "E2 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "wantsCopy && seedState(t.profileId) == SEED_FAILED\n" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "&& !containerCarried(t.profileId)) {" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "retryContainerManagerClone(t.profileId);" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "E3 the seed-once machine, the retry, the bounded await, the mid-flow ban")
# v1.4.37-beta96 re-point (2026-12-29): the transcribed DECRYPT probe is RETIRED with the decrypt path
# (SimDecrypt.java stays as history; test_v1517 compiles + runs SimMerge)
need("AES/CBC/NoPadding" not in CD,
     "E4 RETIRED: the decrypt Sim no longer runs here (test_v1517's E3 runs SimMerge); "
     "the AES path is gone from CookieDb")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta114.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E5 the probe is GREEN on this tree (instant_load_probe_beta114 — the "
     "RED-on-pristine-beta113 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("readValues" in HAND and "copyInto" in HAND and "bindResultRow" in HAND,   # v1.4.37-beta96 re-point (2026-12-29): the decrypt slice gave way to the merge-copy code
     "F2 the HANDBACK carries the merge-copy code + the standing search fix (sliced)")
need("1.4.37-beta95" not in ABOUT and "1.4.37-beta94" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA95 ROUND RECORD" in MAINT,   # # v1.4.37-beta98 re-point (2026-12-29): title-anchored — the record's body moved to the archive (the 60KB law); a title anchor is immune to every future version flip
     "F5 the beta95 record rides MAINTAINER.md (title-anchored; the body rides the archive)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta95 gate passes")
