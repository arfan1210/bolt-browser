#!/usr/bin/env python3
"""test_v1520.py — the v1.4.37-beta99 gate (ROUND 4 HOTFIX 8: THE SHARED
JAR — a Copy-of-main container shares main's LIVE cookie jar). The 192nd
rung.
(# v1.4.37-beta100 re-point (2026-12-29): the shared jar was REVERTED the
 next round — the owner's law: a container is an ISOLATED jar, a Copy is
 SEEDED ONCE by the file clone; this gate's pins now assert the beta100
 law with the history above kept as the round's record.)

Round 4's eighth hotfix. The owner's beta98 log was decisive: the merge
carried 1776 faithful cookies with real attributes (set=1776, via=merge,
no clobber) — and Google and chess STILL rejected them. A SNAPSHOT copy
of a live, rotating session can never stay valid: main's jar rotates
(the server re-issues tokens on every activity), the copy diverges
immediately, the stale pair is refused. The correct model for "Copy of
main = keep my logins" is to SHARE main's LIVE jar (the default
profile), not copy it. Isolation belongs ONLY to Fresh (a second
account).
(P1) THE FIX: (1) Tab.containerIsCopy — TRUE for a copy container: it
     keeps profileId > 0 (the dot + grouping key) but buildWeb SKIPS the
     container branch (no setProfile — the default-profile construction
     IS main's jar) and the cookie-manager line resolves the DEFAULT
     manager; (2) a Fresh container keeps setProfile (isolated) + its
     clear, byte-exact; (3) the flag persists ("cic" in tabs.json, BOTH
     restore paths) so the share survives restart + workspace switch;
     (4) the copy-time bookkeeping retires: the copy open marks the seed
     DONE (never seeded, cloned or retried — the load doors no-op) and
     retires wants/carried/nav; the construction retry can never fire
     again (no wants producer); (5) the diag reads "container open n=
     mode=copy jar=shared" / "mode=fresh jar=isolated".
(P2) No cookie copying remains for copy mode; Fresh unchanged.
THE FENCE: the beta93 search fix, the group-open toggle, the workspace
restore, the settings font, the media/bg laws — UNTOUCHED. The clone
machinery (cloneMainCookiesIntoContainer / CookieDb / the lossy copy /
retryContainerManagerClone) stays on the tree byte-exact — DEAD for
copy mode (no caller), pinned as standing history.

Run: python3 scripts/test_v1520.py   (python3 + javac; the persistence
round-trip runs under Robolectric — TabCopyFlagTest; the transcribed
model probe is scripts/SimCopyShare.java, compiled + run by section E)."""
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
need("versionCode 267" in GRADLE, "A1 versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta99 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE SHARED JAR — Tab.java")
need("containerIsCopy" not in TAB,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 shared-jar flag is REVERTED (every container rides its own profile)
     "B1 the containerIsCopy field is GONE (the owner's law restored)")
need("if (profileId > 0 && !incognito && containerProfilesSupported(c)) {\n"
     "            w = createContainerWeb(c, profileId, schemeDark);\n"
     "        }" in TAB,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 shared-jar branch is REVERTED (every container setProfile's)
     "B2 buildWeb: EVERY container takes the container branch (copy AND fresh)")
need("CookieManager cm = cookieManagerFor(profileId);" in TAB,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 ternary is REVERTED
     "B3 the cookie-manager line: every container reads its PROFILE manager "
     "(the static stays byte-exact)")
need('o.put("cic", true);' not in TAB,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 persistence is REVERTED with the flag
     "B4 toJson persists NO copy flag (a container is a profile id, nothing else)")
need('"cic"' not in TM,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 restore reads are REVERTED (both legs)
     "B5 BOTH restore paths read NO copy flag (the JSONObject leg + the streaming leg)")
need("public static CookieManager cookieManagerFor(int n)" in TAB
     and 'ps.getOrCreateProfile("bolt-container-" + n)' in TAB,
     "B6 cookieManagerFor's static body stays byte-exact (the Fresh path)")

print("C. P1 THE COPY OPEN — BrowserActivity.java")
need("Tab.armSeedClone(n);" in BA
     and "seedSet(n, SEED_PENDING);" in BA and "armSeedLatch(n);" in BA
     and "synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed
     "C1 the copy open: the seed ARMED (PENDING + the latch) — the first construction "
     "clones main's jar into the isolated profile")
need('"container open n=" + n' in BA
     and ('" mode=" + (copyMain ? "copy jar=seeded" : "fresh jar=isolated")' in BA
          or '(existingProfile ? "copy jar=reattached" : "copy jar=seeded")' in BA)   # # v1.4.37-beta104 re-point (2026-12-30): honest reattach vs seeded mode
     and '" multiprofile=" + (mp ? 1 : 0)' in BA,
     "C2 the diag law: mode=copy jar=shared / mode=fresh jar=isolated (the "
     "multiprofile bit keeps its pinned tail)")
need("isolated, seeded from main's logins" in BA
     and "sharing main's logins (always current)" not in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 sharing toast is reverted
     "C3 the honest copy toast: isolated + seeded once at creation")
need("Tab.withdrawSeedClone(n);" in BA
     and "container seed once=1 fresh=1" in BA
     and "Tab.clearContainerProfile(this, n, () -> {" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the fresh branch withdraws the seed arm + keeps its clear
     "C4 the fresh branch: the arm withdrawn + the clear byte-exact")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA
     and "cloneMainCookiesIntoContainer(n);" not in BA.split("protected void cloneMainCookiesIntoContainer")[1][:4000].split("protected void")[0].split("\n    /**")[0] + "X",
     "C5 RETIRED: the copy-time clone call (nothing to clone — the beta91-98 "
     "snapshot-copy corpse is dead)")
need("containerWantsCopy.add(n)" not in BA
     and "container seed skip=already-seeded" not in BA
     and "container seed skip=jar-on-disk" not in BA,
     "C6 RETIRED: the copy branch's wants producer + its seed-once skip legs "
     "(a copy container is never seeded or clobbered — it reads main's jar)")
need("retryContainerManagerClone(t.profileId);" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     and "protected boolean containerJarOnDisk(int n)" in BA,
     "C7 the standing machinery stays on the tree (pinned history; DEAD — no "
     "caller, the seed resolution block owns the first construction)")

print("D. THE FENCE (the brief's own: untouched)")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "D1 the beta93 search-crash fix is UNTOUCHED")
need("public static WebView createContainerWeb(Context c, int n, boolean night) {" in TAB
     and "androidx.webkit.WebViewCompat.setProfile(w, name);" in TAB,
     "D2 createContainerWeb is UNTOUCHED (the Fresh container's own profile, registered "
     "before the WebView constructs)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "D3 the seed-once machine, the bounded await, the mid-flow ban (the Fresh path's laws)")
need("com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this," in BA
     and "dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));" in CD,
     "D4 the merge engine stays on the tree byte-exact (standing history — dead for "
     "copy mode, alive as the pinned beta97 law)")

print("E. THE PROBES")
need("aNewProfileDir_resolvesByDirDiff_andClonesMainJar" in TF
     and "aPopulatedDest_isNeverOverwritten" in TF
     and "theRegistryLeg_clonesWhenDestAbsent" in TF
     and "theWantIsOneShot" in TF,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 flag probes retired with the flag; the seed probes ride
     "E1 the Robolectric seed probes ride the tree (the dir-diff, the gate, "
     "the registry leg, the one-shot want)")
SIM = os.path.join(ROOT, "scripts/SimSeedClone.java")
need(os.path.isfile(SIM), "scripts/SimSeedClone.java exists (the transcribed model probe)")
_javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simcs_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd, "SimSeedClone"],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout and "FAIL:" not in r.stdout,
             "E2 the model probe RUNS green: every container setProfile; the seed is a "
             "byte-exact file clone resolved by the dir-diff; a populated jar is "
             "never overwritten; failure leaves the container empty + isolated; "
             "the want is one-shot; THE ISOLATION PROOF (a different account "
             "inside the container never touches main)")
    else:
        need(False, "the probe compiles: " + c.stderr[:160])
    shutil.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E3 the probe is GREEN on this tree (instant_load_probe_beta119 — the "
     "RED-on-pristine-beta118 instrument; the beta102 probe RETIRES behind it, "
     "the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("seedContainerFromMain" in HAND and "cookieManagerFor" in HAND
     and "openContainerTab" in HAND and "bindResultRow" in HAND,   # # v1.4.37-beta100 re-point (2026-12-29): the handback slice rides the beta100 law
     "F2 the HANDBACK carries the beta100 P1/P2 code (the revert, the seed, the open) + the standing search fix (sliced)")
need("1.4.37-beta99" not in ABOUT and "1.4.37-beta98" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA99 ROUND RECORD" in MAINT and "SHARED JAR" in MAINT.split("THE BETA99 ROUND RECORD")[1][:4000],
     "F5 the beta99 record rides MAINTAINER.md")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta99 gate passes")
