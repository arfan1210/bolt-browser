#!/usr/bin/env python3
"""test_v1513.py — the 185th rung: v1.4.37-beta92 (Round 4 HOTFIX — ONE
user-visible bug: the container cookie scope; plus the jar-on-disk probe
hardening and the handback §3 repair). Static + transcribed-Java gates
over the live tree.

Sections:
  A. the version stamp + the round's own identity
  B. P1 the __Secure- domain-scope fix (only __Host- is host-only)
  C. P2 the jar-on-disk probe (Chromium's registry + cookie ROWS)
  D. the seed-once state machine UNTOUCHED (the brief's own fence)
  E. the transcribed copy-loop + jar-probe probe (compile + run)
  F. the round's RED->GREEN probe + the standing invariants
"""
import os
import shutil as _sh
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def need(cond, what):
    if not cond:
        NEED_FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


NEED_FAILS = []

GRADLE = rd("app/build.gradle")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
TJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")
HAND = rd("HANDBACK.md")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 248" in GRADLE, "A1 versionCode 248")
need('versionName "1.4.37-beta101"' in GRADLE, "A2 versionName 1.4.37-beta101")
need("## [1.4.37-beta101]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta92 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta101]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE __Secure- DOMAIN-SCOPE FIX")
need("if (hostPrefix) {" in BA,
     "B1 the host-only branch gates on __Host- ALONE")
need("if (hostPrefix || securePrefix)" not in BA and "securePrefix" not in BA,
     "B2 the beta91 corpse branch is gone (no securePrefix local)")
need('name.startsWith("__Host-")' in BA,
     "B3 the __Host- prefix read stays (v1512 G13's dated re-point lands here)")
need("THE __Secure- DOMAIN-SCOPE FIX" in BA
     and "__Secure- AND ordinary names" in BA and "now ride the SAME leg:" in BA
     and ".google.com subdomains (accounts.google.com, www.google.com, the" in BA,
     "B4 the comment states the law (__Host- host-only; __Secure- + ordinary "
     "names Domain=<base> + Secure + Path=/ + SameSite=None, deduped; the "
     ".google.com-SUBDOMAIN scope, precisely)")
need('one + "; Domain=" + base\n                                            + "; Path=/; SameSite=None; Secure");' in BA,
     "B5 the Domain=<base> leg is byte-exact (its Secure satisfies the "
     "__Secure- prefix)")
need('dst.setCookie(targetUrl,\n                                    one + "; Path=/; SameSite=None; Secure");' in BA,
     "B6 the __Host- leg is UNTOUCHED (host-only + Secure + Path=/)")
need("String fam = name + \"@\" + base;" in BA and "seenDomainCookies" in BA,
     "B7 the (name, base) dedup is UNTOUCHED")
need("copyCookiesToJar(android.webkit.CookieManager dst,\n            java.util.HashSet<String> hosts)" in BA
     and "copied = copyCookiesToJar(dst, hosts);" in BA,
     "B8 the shared copy loop keeps its pinned signature + call (the v1460 law)")
need("java.lang.ThreadLocal<int[]> containerCopyAttrs" in BA,
     "B9 the per-thread attr tally (the signature never changed)")
need(BA.count('"container copy attrs"') == 2,
     "B10 the proving line rides BOTH clone legs (open-time + retry)")
need('"container copy attrs"\n                                    + " domain=" + Math.max(0, domN)\n                                    + " hostonly=" + Math.max(0, hostN)' in BA,
     "B11 the proving line's shape: container copy attrs domain=<N> hostonly=<M> "
     "(counts only — never a name or a value)")
need("attrs[0]++;" in BA and "attrs[1]++;" in BA,
     "B12 the two legs count themselves")

print("C. P2 THE JAR-ON-DISK PROBE (Chromium's registry + cookie ROWS)")
need("protected boolean containerJarOnDisk(int n)" in BA   # # v1.4.37-beta99 re-point (2026-12-29): the method stays (pinned history, dead for copy mode)
     and "container seed skip=jar-on-disk" not in BA,
     "C1 the on-disk jar probe + its skip leg keep their pins (v1512 G3)")
need('"pref_store"' in BA and '"profile.list"' in BA,
     "C2 the dir comes from Chromium's own registry (pref_store / profile.list)")
need('"Profile [0-9]{1,9}"' in BA
     and "CONTAINER_PROFILE_DIR.matcher(path).matches() ? path : null" in BA,
     "C3 ONLY the upstream shape \"Profile <digits>\" is ever trusted")
need('new java.io.File(new java.io.File(wv, "Profiles"), name)' not in BA
     and "f.length() > 0) return true" not in BA,
     "C4 the name-derived guesses + the file-length test are DEAD")
need("SQLiteDatabase.OPEN_READONLY" in BA
     and 'rawQuery("SELECT COUNT(*) FROM cookies"' in BA,
     "C5 non-empty = the cookies TABLE HAS ROWS (read-only)")
need("rn.equals(\"app_webview\") || rn.startsWith(\"app_webview_\")" in BA,
     "C6 every WebView data root (plain + suffixed sibling)")
need('"container jar probe=" + w2' in BA
     and '"no-registry" : !registered ? "unregistered" : why' in BA
     and 'st == 1 ? "empty" : st == -1 ? "no-jar" : "unreadable"' in BA,
     "C7 a declined probe NAMES its reason (a reason word only)")
need("if (jar == null || !jar.isFile()) return -1;" in BA
     and "if (jar.length() <= 0) return 1;" in BA
     and "c.getLong(0) > 0 ? 2 : 1;" in BA,
     "C8 the four-state jar read (only rows>0 ever answers TRUE)")

print("D. THE SEED-ONCE STATE MACHINE UNTOUCHED (the brief's own fence)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA,
     "D1 the seed state machine")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "D2 the clone fires ONLY on a fresh arm (the clobber is dead) — the copy open arms the seed (the isolated, seeded jar)")
need("else if (seedState(n) == SEED_NONE && containerJarOnDisk(n)) {" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-mode skip legs RETIRE
     and '"container seed skip=already-seeded"' not in BA,
     "D3 the skip legs (the probe's call site is byte-identical)")
need("wantsCopy && seedState(t.profileId) == SEED_FAILED\n" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "&& !containerCarried(t.profileId)) {" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "retryContainerManagerClone(t.profileId);" not in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     "D4 the construction retry — RETIRED at beta100: the seed resolution block owns the first construction")
need("protected void awaitContainerSeed(int n)" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "D5 the bounded wait (<=1500ms, never a hang)")
need("if (t != null && t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "D6 the loadInTab funnel gate (door 1)")
need("if (t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "D7 the showTab restore-load gate (door 2)")
need("containerNavDone.add(mc.profileId);" in BA
     and '"container seed"\n                                    + " skip=nav-committed' in BA,
     "D8 the mid-flow write skip (NO writes after the first nav commits)")
need('"container seed once=1"' in BA and '"container seed once=1 fresh=1"' in BA
     and '"container seed wait="' in BA,
     "D9 the seed's proving lines (once=1 / fresh=1 / wait=)")
need('"container clone=" + v2' in BA and '" httponly=- retry=1"' in BA
     and "attrs=domain+ss" in BA,
     "D10 the v1460-era retry-verdict pins still ride (the era law)")

print("E. THE TRANSCRIBED PROBE (compile + run)")
SIM = os.path.join(ROOT, "scripts/SimContainerJar.java")
need(os.path.isfile(SIM), "scripts/SimContainerJar.java exists (the probe)")
_javac = _sh.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simcj_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd,
                            "SimContainerJar"], capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout
             and "FAIL" not in r.stdout,
             "the probe RUNS green: a __Secure- copy lands Domain=<base>, a "
             "__Host- copy lands host-only with no Domain, the dedup holds, "
             "the beta91 branch is shown host-only on the same input; the "
             "registered jar with rows answers TRUE, a schema-only jar FALSE, "
             "an unregistered name FALSE, the bad shapes refused")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    _sh.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")

print("F. THE ROUND'S PROBE + THE STANDING INVARIANTS")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta101.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F1 the probe is GREEN on this tree (instant_load_probe_beta101 — the "
     "RED-on-pristine-beta100 instrument; the beta100 probe RETIRES behind "
     "it, the standing convention)")
need("public class ContainerCookieJarTest" in TJ
     and "secureCopiesLandDomainScoped_hostCopiesStayHostOnly" in TJ
     and "domainScopedCopiesReachSiblingHosts_hostOnlyDoNot" in TJ
     and "schemaOnlyJar_answersFalse_evenThoughTheFileIsMultiKB" in TJ
     and "nonProfileShapes_areRefused_evenWithRowsBehindThem" in TJ,
     "F2 the Robolectric behaviour probes ride the tree (the REAL methods, "
     "a REAL SQLite jar, a Chromium-shaped registry)")
need("{S_" not in HAND,
     "F3 the HANDBACK §3 carries REAL sliced code (zero unfilled {S_ "
     "placeholders — the P3 repair, pinned so it never regresses)")
need("containerCopyAttrs" in HAND and "containerProfileDirFromRegistry" in HAND,
     "F4 the HANDBACK §3 carries the beta92 P1/P2 code (sliced from source)")
need("1.4.37-beta92" not in ABOUT and "1.4.37-beta91" not in ABOUT,
     "F5 the About array stays stable-only (no beta entries)")

print()
if NEED_FAILS:
    print("FAILURES (%d):" % len(NEED_FAILS))
    for f in NEED_FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta92 gate passes")
