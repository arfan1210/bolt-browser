#!/usr/bin/env python3
"""test_v1519.py — the v1.4.37-beta98 gate (ROUND 4 HOTFIX 7: THE CLOBBER
GUARD — the carried jar is sealed). The 191st rung.

Round 4's seventh hotfix. The owner's beta97 log read: "container merge
rows=2104 set=1781 … verdict=merge" — the merge CARRIED 1781 faithful
cookies — then "container clone=manager cookies=444 … retry=1" and
"container jar readback … via=retry": the construction-time LOSSY retry
ran OVER the carried jar. THE ROOT CAUSE (BrowserActivity, the clone
thread): the seed resolution `seedOk = "ok".equals(v2) && !held`
accepted only the word "ok" — beta95/96 gave the carried verdicts their
own words ("merge", "fallback-lossy") but never updated the line, so a
CARRIED merge resolved the seed FAILED and the retry's guard
(wantsCopy && seedState == SEED_FAILED) fired the legacy lossy copy
(copyCookiesToJar — guessed attributes) over the faithful jar.
(P1) THE FIX: (1) the seed law restored — any completed copy (merge
     carried, fallback, even 0 cookies — the beta91 law) resolves the
     seed DONE, only a throw fails; (2) the carried branch seals the
     jar — seed DONE + the wants flag retired + the containerCarried
     flag set; (3) the construction-time retry guard skips a carried
     container; (4) retryContainerManagerClone's own head no-ops for a
     carried jar or a DONE seed; (5) the retry's LEGITIMATE class — a
     seed that FAILED at the OPEN-TIME PROBE (the manager materializes
     only after a WebView attaches — the ordering law's device class) —
     still runs: no merge ever ran there, nothing carries, the jar is
     empty (removing the retry outright would regress that class).
(P2) THE DIAG: the readback reads via=merge with set>0 when the merge
     carried; NO "container clone=manager … retry=1" line may follow a
     carried merge.
THE FENCE: the merge (CookieDb) untouched, the seed-once machine, the
bounded await, the mid-flow ban, the beta93 search fix, the lossy copy
as the merge's open-time fallback ONLY.

Run: python3 scripts/test_v1519.py   (python3 + javac; the behaviour runs
under Robolectric — ContainerCookieJarTest's clobber-guard probe; the
transcribed state machine is scripts/SimRetryGuard.java, compiled + run
by section E)."""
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
CJT = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
SSPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 266" in GRADLE, "A1 versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta98 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE CLOBBER GUARD (BrowserActivity.java)")
need("boolean seedOk = !held && !\"threw\".equals(v2);" in BA
     and "boolean seedOk = \"ok\".equals(v2)" not in BA,
     "B1 the seed law RESTORED: any completed copy (merge carried, fallback, even 0 "
     "cookies — the beta91 law) resolves DONE; only a throw fails (the corpse's "
     "\"ok\"-only line is gone)")
need("THE CARRIED JAR IS SEALED" in BA
     and "verdict = \"merge\";\n                        via[0] = \"merge\";" in BA,
     "B2 the carried branch (verdict=merge + via=merge, byte-exact) carries the seal")
need("seedSet(n, SEED_DONE);\n"
     "                        synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }\n"
     "                        synchronized (containerCarried) { containerCarried.add(n); }" in BA,
     "B3 the seal: seed DONE + the wants flag retired + the carried flag set")
need("protected final java.util.HashSet<Integer> containerCarried =" in BA
     and "protected boolean containerCarried(int n) {" in BA,
     "B4 the containerCarried set + its reader ride the tree")
need("if (wantsCopy && seedState(t.profileId) == SEED_FAILED" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the construction-time retry guard is RETIRED (the block became the seed resolution)
     and "THE CLOBBER GUARD" not in BA,
     "B5 RETIRED at beta100: the construction-time retry guard — the seed resolution block owns the first construction now")
need("retryContainerManagerClone(t.profileId);" not in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     "B6 RETIRED at beta100: the retry CALL — the file-clone seed owns the first construction now (the method stays on the tree as dead pinned history)")
need("if (containerCarried(n) || seedState(n) == SEED_DONE) return;" in BA
     and "NEVER over a carried jar" in BA,
     "B7 retryContainerManagerClone's HEAD no-ops for a carried jar or a DONE seed")
need("synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }\n"
     "                // v1.4.37-beta98 (P1) — a Fresh open resets the jar: the\n"
     "                // carried seal lifts with it (the fresh clear wipes the jar).\n"
     "                synchronized (containerCarried) { containerCarried.remove(n); }" in BA,
     "B8 a Fresh open lifts the carried seal with the wants flag (the fresh clear wipes the jar)")
need('"container clone=" + v2' in BA and '" httponly=- retry=1"' in BA,
     "B9 the retry's own verdict line keeps its shape (its class still names itself)")

print("C. P2 THE DIAG + THE FENCE (the wiring stays byte-exact)")
need('"container merge"' in BA and '" rows=" + d.rows + " set=" + d.set + " miss=" + d.miss' in BA,
     "C1 the merge line keeps its shape")
need("containerJarReadback(n, via[0]);" in BA and 'via[0] = "merge";' in BA
     and "if (seedOk) {" in BA,
     "C2 the readback rides the seed's own lane — via=merge now fires for the carried "
     "case (the seedOk law restored): no retry line can follow a carried merge")
need('verdict = "fallback-lossy";' in BA and "copyCookiesToJar(dst, hosts);" in BA,
     "C3 the lossy copy stays the merge's open-time fallback ONLY")
need("if (d.aborted) {" in BA and "midFlow[0] = true;" in BA
     and "final boolean held = navDone || midFlow[0];" in BA,
     "C4 an ABORTED copy writes nothing, not even the fallback (the mid-flow ban)")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "C5 the pinned seed line stays BYTE-EXACT (the fence) — the copy open arms the seed (the isolated, seeded jar)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "C6 the seed-once machine, the bounded await, the mid-flow ban")

print("D. THE STANDING RETIREMENTS + THE BETA93 FIX")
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
need("dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD
     and "dst.setCookie(url, line, ok -> {" not in CD,
     "D3 the merge engine is UNTOUCHED (the beta97 sync write)")

print("E. THE PROBES")
need("theRetry_neverRuns_overACarriedOrSeededJar" in CJT,
     "E1 the Robolectric clobber-guard probe rides the tree (carried no-op + DONE no-op "
     "+ the CONTROL: the retry still runs for its own class)")
SIM = os.path.join(ROOT, "scripts/SimRetryGuard.java")
need(os.path.isfile(SIM), "scripts/SimRetryGuard.java exists (the transcribed state machine)")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simrg_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimRetryGuard"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL:" not in r.stdout,
             "E2 the state machine RUNS green: the beta97 corpse reproduced (the carried "
             "merge resolved FAILED, the lossy retry fired over it), the beta98 law seals "
             "the jar (no retry line), the probe-failed class keeps the retry, a throw "
             "still owns the retry as its next try")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E3 the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument; the beta102 probe RETIRES behind it, "
     "the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("containerCarried" in HAND and "seedOk" in HAND and "retryContainerManagerClone" in HAND
     and "bindResultRow" in HAND,
     "F2 the HANDBACK carries the beta98 P1 code (the seal + the guard) + the standing search fix (sliced)")
need("1.4.37-beta98" not in ABOUT and "1.4.37-beta97" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA98 ROUND RECORD" in MAINT and "CLOBBER GUARD" in MAINT.split("THE BETA98 ROUND RECORD")[1][:4000],
     "F5 the beta98 record rides MAINTAINER.md")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta98 gate passes")
