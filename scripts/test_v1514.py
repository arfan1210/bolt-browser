#!/usr/bin/env python3
"""test_v1514.py — the v1.4.37-beta93 gate (ROUND 4 HOTFIX 2: the
settings-search crash + the Google container fix). The 186th rung.

Round 4's second hotfix — TWO user-visible bugs the owner's beta92 field
review left (its B/C/D/E passed on the RMX2020):
(P1) THE SETTINGS-SEARCH CRASH — SettingsHomeActivity.bindResultRow keyed
     its pooled rows with FRAMEWORK ids (android.R.id.icon/title/text1);
     View.setTag(int, Object) throws IllegalArgumentException for any key
     whose package byte is not 0x7f ("The key must be an application-
     specific resource id"), so the FIRST pooled-row rebind — the first
     settings-search keystroke — killed the activity. THE FIX: three
     application ids in res/values/ids.xml (sh_pool_icon, sh_pool_title,
     sh_pool_cat) on BOTH setTag and getTag; the pool still never
     re-inflates.
(P2) THE GOOGLE CONTAINER FIX — three legs:
     1. THE REGISTRY-AWARE DB CLONE (Tab.createContainerWeb): the profile
        is registered BEFORE the clone; the copy lands in Chromium's REAL
        dir — the registry for an existing profile, else exactly ONE
        fresh unregistered "Profile <n>" dir numbered counter+1 (the
        pref_store registry lags ~1 s behind a brand-new profile); it
        runs ONLY when the destination has NO live Cookies DB and ONLY
        for a Copy-of-main open (allowDbClone / withdrawDbClone, one-shot).
     2. THE LOSSY COPY SKIPS GOOGLE (BrowserActivity.copyCookiesToJar):
        the google.<tld>/youtube.com family never rides the lossy loop;
        every other site keeps its carryover; the tally's [2] slot +
        "container copy google-skipped=1 hosts=<N>".
     3. THE RECOVERY CLEAR — once per container per version: a ROW
        DELETE on the container's own Cookies DB BEFORE its WebView
        constructs (Google's auth cookies are HttpOnly and Chromium
        refuses an app setCookie over an HttpOnly cookie — upstream
        cookie_monster.cc: skip_httponly && IsHttpOnly ->
        EXCLUDE_OVERWRITE_HTTP_ONLY), then the CookieManager sweep as the
        non-HttpOnly belt. A fresh DB clone is marked, never wiped; a
        locked jar is never marked (it retries); only Google rows are touched.
THE FENCE (the brief's own): the seed-once machine, the conditional
retry, the bounded await and the mid-flow ban are UNTOUCHED (the
beta92 rung test_v1513 pins them; this rung re-checks the fence's head).

Run: python3 scripts/test_v1514.py   (python3 only; the behaviour itself
runs under Robolectric — ContainerCloneTest, SettingsSearchPoolTest,
ContainerCookieJarTest's Google-skip probe)."""
import os
import subprocess
import sys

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
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
HAND = rd("HANDBACK.md")
MAINT = rd("MAINTAINER.md")
SSPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")
CJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 240" in GRADLE, "A1 versionCode 240")
need('versionName "1.4.37-beta93"' in GRADLE, "A2 versionName 1.4.37-beta93")
need("## [1.4.37-beta93]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta93 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta93]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE SETTINGS-SEARCH CRASH (application-id keyed tags)")
need('<item name="sh_pool_icon" type="id" />' in IDS
     and '<item name="sh_pool_title" type="id" />' in IDS
     and '<item name="sh_pool_cat" type="id" />' in IDS,
     "B1 the three application ids are declared (res/values/ids.xml)")
bind = SHA.split("private void bindResultRow(int slot, Entry e) {")[1]
bind = bind.split("row.setVisibility(android.view.View.VISIBLE);")[0]
need("android.R.id.icon" not in bind and "android.R.id.title" not in bind
     and "android.R.id.text1" not in bind and "android.R.id." not in bind,
     "B2 NO framework id keys the pool (the IllegalArgumentException corpse)")
need(bind.count("row.setTag(R.id.sh_pool_icon, ic)") == 1
     and bind.count("row.setTag(R.id.sh_pool_title, title)") == 1
     and bind.count("row.setTag(R.id.sh_pool_cat, cat)") == 1,
     "B3 the create leg tags by the application ids")
need(bind.count("row.getTag(R.id.sh_pool_icon)") == 1
     and bind.count("row.getTag(R.id.sh_pool_title)") == 1
     and bind.count("row.getTag(R.id.sh_pool_cat)") == 1,
     "B4 the pooled leg reads the SAME keys (setTag and getTag agree)")
need("if (slot < rowPool.size()) {" in bind and "rowPool.add(row);" in bind,
     "B5 the pool still never re-inflates a row it already built")
need("public class SettingsSearchPoolTest" in SSPT
     and "firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "thePooledRowKeysAreApplicationIds" in SSPT,
     "B6 the Robolectric probe rides the tree (a REAL pooled bind, no throw)")

print("C. P2 LEG 1 THE REGISTRY-AWARE DB CLONE")
need('Pattern.compile("Profile [0-9]{1,9}")' in BA
     and ".containerProfileDirFromRegistry(registry, profileName)" in TJ
     and ".CONTAINER_PROFILE_DIR.matcher(dn).matches()) continue;" in TJ,
     "C1 the destination resolves through Chromium's registry (BrowserActivity's "
     "resolver + the upstream-only shape, reused on the Tab side)")
need("static String freshProfileDir(java.io.File root, java.io.File registry,"
     in TJ and "CONTAINER_PROFILE_DIR.matcher(" in TJ,
     "C2 the fresh-dir rule (a brand-new profile's dir, never a guess)")
need("if (!takeDbCloneWant(n)) {" in TJ and 'meta[1] = "nowant";' in TJ,
     "C3 the clone is gated on a Copy-of-main want (one-shot)")
need("if (dest.exists()) {" in TJ and "// never overwrite a live DB" in TJ
     and 'meta[1] = "exists";' in TJ,
     "C4 the first-time gate (a live Chromium's DB is never overwritten)")
need('for (String t : new String[]{"", "-journal", "-wal"})' in TJ
     and '"-shm"' not in TJ,
     "C5 the snapshot copies Cookies + -journal + -wal (never -shm: SQLite "
     "rebuilds the wal-index)")
need("SQLiteDatabase.OPEN_READONLY" in TJ and 'rawQuery("SELECT * FROM cookies"' in TJ
     and "locked = cur.moveToFirst();" in TJ,
     "C6 the copy rides a read-only SQLite read transaction (lock=1/0)")
need('"container clone=db files="' in TJ and " + \" how=\" + sCloneMeta[1]" in TJ
     and " + \" lock=\" + sCloneMeta[2]" in TJ,
     "C7 the proving line: container clone=db files=<N> dir=<Profile N> how=<reason> lock=<0|1>")
need("int files = cloneDefaultCookieDb(c, name);" in TJ
     and "public static int cloneDefaultCookieDb(Context c, String profileName)" in TJ,
     "C8 the pinned two-arg call + the signature (the v1460 era)")
web = TJ.split("public static WebView createContainerWeb")[1][:1400]
need("cloneDefaultCookieDb(c, name)" in web
     and web.index("cloneDefaultCookieDb(c, name)")
     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),
     "C9 the clone runs BEFORE the container WebView constructs (v1460's law)")

print("D. P2 LEG 2 THE LOSSY COPY SKIPS GOOGLE")
need('public static boolean isGoogleAuthBase(String base)' in TJ
     and '"youtube.com".equals(base)) return true;' in TJ
     and 'return base.startsWith("google.");' in TJ,
     "D1 the Google-family predicate (google.<tld> + youtube.com)")
skip = BA.index("if (com.bolt.browser.core.Tab.isGoogleAuthBase(base)\n")
win = BA[skip:skip + 400]
need(win.count("attrs[2]++;") == 1
     and win.index("attrs[2]++;") < win.index("continue;")
     < win.index("for (String hh : new String[]{h, base})"),
     "D2 the copy loop skips the Google family BEFORE any read (counted)")
need("attrs[2] = 0;" in BA and "new int[3]" in BA
     and "java.lang.ThreadLocal<int[]> containerCopyAttrs" in BA,
     "D3 the tally's [2] slot (reset per call; the signature never changed)")
need(BA.count('+ " google-skipped=1 hosts=" + gN') == 2
     and BA.count('"container copy"\n                                        + " google-skipped=1 hosts=" + gN') == 2,
     "D4 the proving line rides BOTH clone legs (open-time + retry)")
need("Tab.allowDbClone(n);" in BA and "containerWantsCopy.add(n);" in BA
     and BA.index("containerWantsCopy.add(n);") < BA.index("Tab.allowDbClone(n);")
     and BA.index("Tab.allowDbClone(n);") - BA.index("containerWantsCopy.add(n);") < 400,
     "D5 a Copy-of-main open ARMS the DB clone (the copy branch, at the want)")
need("Tab.withdrawDbClone(n);" in BA and "containerWantsCopy.remove(n)" in BA,
     "D6 a Fresh open WITHDRAWS the DB clone (a Fresh never clones)")
need("public static void allowDbClone(int n)" in TJ
     and "public static void withdrawDbClone(int n)" in TJ,
     "D7 the want's two doors ride Tab")

need("|| com.bolt.browser.core.Tab.isGoogleAuthHost(h)) {" in BA
     and "static final java.util.regex.Pattern GOOGLE_AUTH_HOST" in TJ,
     "D8 the HOST-level Google predicate rides the skip too (the ccTLDs the "
     "two-label base rule misses — the loop review's catch)")
clear = TJ.split("static int clearGoogleFamily(Context c, int n, String name) {")[1]
clear = clear[:clear.index("static int clearGoogleFamily(CookieManager cm")]
need("cookieManagerFor(n)" not in clear
     and 'ps.getOrCreateProfile("bolt-container-" + n)' in clear
     and "if (cm == null) return 0;" in clear,
     "D9 the sweep NEVER falls back to the DEFAULT profile's manager (the "
     "main jar's Google cookies are never touched — the loop review's catch)")

print("E. P2 LEG 3 THE RECOVERY CLEAR (the DB row delete + the sweep)")
need('GOOGLE_RECOVERY_MARKER = "ctrGoogleRecovery240"' in TJ,
     "E1 the marker is version-keyed (once per container, this version)")
need('db.delete("cookies", GOOGLE_ROW_WHERE, null)' in TJ
     and "host_key LIKE '%.google.%'" in TJ
     and "host_key LIKE '%youtube.com'" in TJ,
     "E2 the ROW DELETE on the container's own jar (the HttpOnly wall's door)")
need("static int googleRecoveryDb(Context c, int n, String name, boolean clonedNow)" in TJ
     and "int recDb = googleRecoveryDb(c, n, name, files > 0);" in TJ
     and web.index("googleRecoveryDb(c, n, name, files > 0)")
     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),
     "E3 phase A runs BEFORE the WebView loads the jar")
need("done.contains(\"|\" + n + \"|\") || clonedNow) return -2;" in TJ,
     "E5 a handled container, or a fresh DB clone, is never wiped")
need("boolean marked = clonedNow || recDb >= 0;" in TJ,
     "E6 a FAILED (locked) clear is never marked — it retries")
need('"container recovery google n=" + n' in TJ and ' + " swept=" + swept + " marked="' in TJ,
     "E7 the proving line: container recovery google n=<n> cloned=<0|1> db=<rows> swept=<n> marked=<0|1>")
need("googleRecoveryIfDue" not in TJ,
     "E8 the expire-line-only corpse is gone (it could never clear HttpOnly)")

print("F. THE ROBOLECTRIC PROBES + THE ROUND'S PROBE")
need("public class ContainerCloneTest" in CCT
     and "leg1_freshProfileDir_clonesTheDefaultJar_there" in CCT
     and "leg1_neverOverwritesALiveDb" in CCT
     and "leg1_theWantIsOneShot_andAFreshOpenNeverClones" in CCT
     and "leg3_theDbClear_deletesOnlyTheGoogleRows" in CCT
     and "leg3_aLockedJar_isNeverMarked" in CCT
     and "leg3_aFreshClone_isMarkedNeverWiped" in CCT
     and "leg3_theDeletedRows_rideTheSweep_asExactLines" in CCT
     and "theGoogleFamilyPredicate_alsoMatchesTheHost_ccTldsTheBaseRuleMisses" in CCT,
     "F1 the clone/gate/recovery probes ride the tree (REAL SQLite jars)")
need("lossyCopySkipsTheGoogleFamily_otherSitesStillCarryOver" in CJ,
     "F2 the Google-skip probe rides ContainerCookieJarTest (the REAL loop)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta93.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F3 the probe is GREEN on this tree (instant_load_probe_beta93 — the "
     "RED-on-pristine-beta92 instrument; the beta92 probe RETIRES behind "
     "it, the standing convention)")

print("G. THE STANDING INVARIANTS")
need("{S_" not in HAND, "G1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("bindResultRow" in HAND and "deleteGoogleRows" in HAND,
     "G2 the HANDBACK carries the beta93 P1/P2 code (sliced from source)")
need("1.4.37-beta93" not in ABOUT and "1.4.37-beta92" not in ABOUT,
     "G3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "G4 MAINTAINER.md < 60,000 B (the size policy)")
need("v1.4.37-beta93" in MAINT and "P1" in MAINT.split("v1.4.37-beta93")[1][:3000],
     "G5 the beta93 record rides MAINTAINER.md")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "G6 the beta92 __Secure- domain-scope fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "G7 the seed-once machine's head is UNTOUCHED (the brief's fence)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta93 gate passes")
