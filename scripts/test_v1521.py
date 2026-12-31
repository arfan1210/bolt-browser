#!/usr/bin/env python3
"""test_v1521.py — the v1.4.37-beta100 gate (ROUND 4 HOTFIX 9: THE
FILE-CLONE SEED — the owner's law restored). The 193rd rung.

Round 4's ninth hotfix. THE OWNER'S LAW (beta99 violated it): a
container tab is an ISOLATED cookie jar — different accounts on the same
site in parallel. "Copy of main" = the isolated jar is SEEDED ONCE with
main's logins at creation, then evolves independently. "Fresh" =
isolated, empty. beta99's shared default jar broke the isolation (no
parallel different accounts at all).
(P1) THE REVERT: every container (copy AND fresh) gets its own profile
     again — createContainerWeb always setProfile("bolt-container-N");
     cookieManagerFor always returns the profile manager; the
     containerIsCopy flag, the "cic" persistence and the shared-jar
     branch are GONE (no container ever rides the default profile).
(P2) THE FILE-CLONE SEED (copy-of-main only, once per container id; no
     app-side decryption, no getCookie snapshot, NO lossy fallback —
     retire the lossy copy + merge call sites for seeding; they were
     the poison): (1) the ORDER — register the profile
     (getOrCreateProfile — the dir appears synchronously) → resolve the
     dest dir → clone main's DB → THEN construct the WebView (setProfile)
     → first nav; NOTHING touches the profile's CookieManager before the
     clone; (2) the DEST RESOLUTION is deterministic, two legs — exactly
     ONE new "Profile <n>" dir between the before/after listings
     (via=new-dir), else pref_store's profile.list name→path
     (via=registry; bounded poll <=3s); ambiguity → skip, never a guess;
     (3) the CLONE — main's Cookies DB + -wal + -shm copied under a
     read-only SQLite cursor on the source (beta93/94's
     copyCookieSnapshot revived); the GATE: dest has NO Cookies file, or
     a ZERO-ROW Cookies file in a profile created THIS session (replace
     only our own empty jar; NEVER a populated one); (4) FAILURE = CLEAN
     — any skip leaves the container EMPTY and isolated; (5) the seed
     resolves at the first construction (seedSet DONE + the latch opens)
     + the readback rides the container's OWN manager.
THE FENCE: the beta93 search fix, the group-open toggle, the workspace
restore, the settings font, the media/bg laws, the seed-once machine,
the mid-flow ban — UNTOUCHED. The clone machinery
(cloneMainCookiesIntoContainer / CookieDb / the lossy copy /
retryContainerManagerClone) stays on the tree byte-exact — DEAD (no
caller), pinned as standing history.

Run: python3 scripts/test_v1521.py   (python3 + javac; the seed laws run
under Robolectric — ContainerSeedTest; the transcribed model probe is
scripts/SimSeedClone.java, compiled + run by section E)."""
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


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
CD = rd("app/src/main/java/com/bolt/browser/core/CookieDb.java")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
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
     "A3 the CHANGELOG carries the beta100 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta114]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE REVERT — every container is ISOLATED")
need("containerIsCopy" not in TAB and "containerIsCopy" not in BA
     and "containerIsCopy" not in TM,
     "B1 the containerIsCopy flag is GONE (no shared-jar path anywhere)")
need('"cic"' not in TAB and '"cic"' not in TM,
     "B2 the \"cic\" persistence is GONE (toJson + both restore paths)")
need("if (profileId > 0 && !incognito && containerProfilesSupported(c)) {\n"
     "            w = createContainerWeb(c, profileId, schemeDark);\n"
     "        }" in TAB,
     "B3 buildWeb: EVERY container takes the container branch (copy AND fresh)")
need("CookieManager cm = cookieManagerFor(profileId);" in TAB
     and "containerIsCopy ? CookieManager.getInstance()" not in TAB,
     "B4 the cookie-manager line resolves the PROFILE manager (the static "
     "cookieManagerFor stays byte-exact)")
need("public static CookieManager cookieManagerFor(int n)" in TAB
     and 'ps.getOrCreateProfile("bolt-container-" + n)' in TAB,
     "B5 cookieManagerFor's static body stays byte-exact")
need("androidx.webkit.WebViewCompat.setProfile(w, name);" in TAB,
     "B6 createContainerWeb ALWAYS setProfile's the container WebView")

print("C. P2 THE FILE-CLONE SEED — Tab.java")
need("listProfileDirs(c == null ? null : c.getFilesDir().getParentFile())" in TAB
     and "if (ps != null) ps.getOrCreateProfile(name);" in TAB
     and "seedContainerFromMain(c, n, seedBefore);" in TAB
     and "putSeedOutcome(n, seed);" in TAB,
     "C1 THE ORDER inside createContainerWeb: list before → getOrCreateProfile "
     "→ the seed → THEN the WebView constructs (setProfile follows)")
need("static String[] seedContainerFromMain(" in TAB
     and "if (c == null || n <= 0 || !takeSeedWant(n)) return null;" in TAB,
     "C2 the seed consumes the one-shot want (null = not a seeded open)")
need('via = "new-dir"' in TAB
     and "containerProfileDirFromRegistry" in TAB
     and 'via = "registry"' in TAB,
     "C3 THE DEST RESOLUTION: the dir-diff (exactly ONE new dir) then the "
     "registry (name→path) — deterministic, two legs")
need('"ambiguous"' in TAB and '"unresolved"' in TAB
     and "out[4] = \"ambiguous\"; return out;" in TAB
     and '"copy-failed"' in TAB,
     "C4 ambiguity/unresolved/copy-failed → an honest skip (never a guess, "
     "never a half-copied jar)")
need("if (!sessionNew || !isZeroRowDb(dest))" in TAB
     and 'out[4] = "exists"; return out;' in TAB
     and "SESSION_NEW_DIRS" in TAB
     and '"", "-journal", "-wal", "-shm"' in TAB,
     "C5 THE GATE: a populated dest NEVER overwritten; only our own "
     "zero-row jar in a session-created profile is replaced")
need("private static String copyCookieSnapshot(java.io.File src, java.io.File destDir)" in TAB
     and 'db.rawQuery("SELECT * FROM cookies", null)' in TAB
     and 'locked = cur.moveToFirst();' in TAB
     and 'for (String t : new String[]{"", "-wal", "-shm"}) {' in TAB,
     "C6 THE CLONE: the read-only cursor holds the source while the DB + "
     "-wal + -shm copy (beta93/94's snapshot revived)")
need("private static boolean isZeroRowDb(java.io.File dbf)" in TAB
     and 'SELECT COUNT(*) FROM cookies' in TAB,
     "C7 the zero-row test reads the jar itself (never a length guess)")
need('"container seed clone files=" + seed[0]' in TAB
     and '" dir=" + seed[1] + " via=" + seed[2]' in TAB
     and '" lock=" + seed[3]' in TAB
     and '"container seed clone skip=" + seed[4]' in TAB,
     "C8 the diag law: files=N dir=Profile K via=new-dir|registry lock=0|1 / "
     "skip=<reason>")
need("public static void armSeedClone(int n)" in TAB
     and "public static void withdrawSeedClone(int n)" in TAB
     and "public static String[] takeSeedOutcome(int n)" in TAB,
     "C9 the arm/withdraw/outcome statics (the open arms; the construction "
     "consumes)")

print("D. THE OPEN + THE CONSTRUCTION RESOLUTION — BrowserActivity.java")
need("Tab.armSeedClone(n);" in BA
     and "seedSet(n, SEED_PENDING);" in BA
     and "armSeedLatch(n);" in BA
     and "Tab.withdrawSeedClone(n);" in BA,
     "D1 the copy open arms the seed (PENDING + the latch); the fresh open "
     "withdraws it")
need(('" mode=" + (copyMain ? "copy jar=seeded" : "fresh jar=isolated")' in BA
      or '(existingProfile ? "copy jar=reattached" : "copy jar=seeded")' in BA)   # # v1.4.37-beta104 re-point (2026-12-30): honest reattach vs seeded mode
     and '" multiprofile=" + (mp ? 1 : 0)' in BA
     and "jar=shared" not in BA,
     "D2 the diag law: mode=copy jar=seeded / mode=fresh jar=isolated (the "
     "multiprofile bit keeps its pinned tail)")
need("Tab.takeSeedOutcome(t.profileId)" in BA
     and "seedSet(nS, SEED_DONE);" in BA
     and "seedCountdown(nS);" in BA
     and "containerSeedReadback(nS);" in BA,
     "D3 THE SEED RESOLUTION at the first construction: the outcome resolves "
     "DONE + the latch opens + the readback fires")
need('"container seed readback"' in BA
     and "resolveContainerCookieManager(\"bolt-container-\" + n, false, err)" in BA
     and "https://accounts.google.com/" in BA,
     "D4 the readback rides the container's OWN manager (counts only)")
need("retryContainerManagerClone(t.profileId);" not in BA
     and "if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA
     and "containerWantsCopy.add(n)" not in BA,
     "D5 NO lossy/merge seeding call site remains (the beta95-98 poison is "
     "retired; the retry/wants producers can never arm)")
need("seedSet(n, SEED_DONE);" in BA
     and "container seed once=1 fresh=1" in BA
     and "Tab.clearContainerProfile(this, n, () -> {" in BA,
     "D6 the fresh branch keeps its clear (byte-exact — the seed-once "
     "machine rides)")
need("retryContainerManagerClone" in BA
     and "protected boolean containerJarOnDisk(int n)" in BA,
     "D7 the standing machinery stays on the tree (pinned history — DEAD, no "
     "caller)")

print("E. THE PROBES")
need("aNewProfileDir_resolvesByDirDiff_andClonesMainJar" in TF
     and "aPopulatedDest_isNeverOverwritten" in TF
     and "aZeroRowSessionDest_isReplaced" in TF
     and "aZeroRowForeignDest_isNeverTouched" in TF
     and "theRegistryLeg_clonesWhenDestAbsent" in TF
     and "twoNewDirs_isAmbiguous" in TF
     and "notArmed_returnsNull" in TF
     and "noMainJar_skips" in TF
     and "theWantIsOneShot" in TF,
     "E1 the Robolectric seed probes ride the tree (dir-diff, the gate, the "
     "registry leg, ambiguity, the one-shot want, the honest skips)")
SIM = os.path.join(ROOT, "scripts/SimSeedClone.java")
need(os.path.isfile(SIM), "scripts/SimSeedClone.java exists (the transcribed model probe)")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simseed_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimSeedClone"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL:" not in r.stdout,
             "E2 the model probe RUNS green: every container setProfile; the "
             "seed is a byte-exact file clone resolved by the dir-diff; a "
             "populated jar is never overwritten; the registry leg re-seeds "
             "an absent jar; failure leaves the container empty + isolated; "
             "the want is one-shot; THE ISOLATION PROOF (a different "
             "account inside the container never touches main)")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta114.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E3 the probe is GREEN on this tree (instant_load_probe_beta114 — the "
     "RED-on-pristine-beta113 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE FENCE + THE STANDING INVARIANTS")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "F1 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "F2 the seed-once machine, the bounded await, the mid-flow ban (the laws)")
need("com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this," in BA
     and "dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD,
     "F3 the merge engine stays on the tree byte-exact (standing history — "
     "dead for seeding, alive as the pinned beta97 law)")
need("{S_" not in HAND, "F4 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("seedContainerFromMain" in HAND and "cookieManagerFor" in HAND
     and "openContainerTab" in HAND and "bindResultRow" in HAND,
     "F5 the HANDBACK carries the beta100 P1/P2 code + the standing search fix (sliced)")
need("1.4.37-beta100" not in ABOUT and "1.4.37-beta99" not in ABOUT,
     "F6 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F7 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA100 ROUND RECORD" in MAINT
     and "FILE-CLONE" in MAINT.split("THE BETA100 ROUND RECORD")[1][:4000],
     "F8 the beta100 record rides MAINTAINER.md")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta100 gate passes")
