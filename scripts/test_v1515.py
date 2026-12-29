#!/usr/bin/env python3
"""test_v1515.py — the v1.4.37-beta94 gate (ROUND 4 HOTFIX 3: the faithful
DB-clone refresh). The 187th rung.

Round 4's third hotfix. WebView's cookie encryption key is a FIXED
process-wide key (Chromium's PosixKeyProvider — the "peanuts"/"saltysalt"
derivation, initialized once in AwBrowserProcess), so a raw Cookies-DB
clone between profiles decrypts perfectly and carries EVERY cookie with
its original attributes (HttpOnly / Domain / SameSite / expiry). THE
FAITHFUL DB CLONE IS THE CARRYOVER; the lossy CookieManager copy is an
attribute-guessing COMPLETE FALLBACK only.
(P1) THE FAITHFUL DB-CLONE REFRESH — beta93 refused to overwrite an
     existing dest DB, so a container whose jar an earlier lossy copy
     left mangled never got the faithful clone. Now a dest that ALREADY
     EXISTS refreshes ONCE per container per version (marker
     ctrDbRefresh241) and ONLY when no sibling tab of this container
     holds a live WebView (how=exists-live otherwise — a live DB is
     NEVER overwritten); the old Cookies/-wal/-journal/-shm are deleted
     before main's snapshot lands.
(P2) THE LOSSY = COMPLETE FALLBACK — (a) the beta93 Google skip is
     deleted (the fallback carries Google too); (b) the beta93 recovery
     clear + Google predicates are deleted; (c) a carried DB clone
     (Tab.DB_CLONED) skips the lossy copy at its call site and resolves
     the seed DONE (the pinned seed line stays byte-exact).
(P3) THE READBACK DIAG — "container jar readback google=N accounts=N
     chess=N via=<db-clone|lossy|retry>": three FIXED hosts, cookie-NAME
     counts only (never a value, never a visited host).
THE FENCE (the brief's own): the seed-once machine, the bounded await,
the conditional retry, the mid-flow ban and the beta93 search-crash fix
are UNTOUCHED (pinned).

Run: python3 scripts/test_v1515.py   (python3 only; the behaviour runs
under Robolectric — ContainerCloneTest, ContainerCookieJarTest,
SettingsSearchPoolTest)."""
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
need("versionCode 241" in GRADLE, "A1 versionCode 241")
need('versionName "1.4.37-beta94"' in GRADLE, "A2 versionName 1.4.37-beta94")
need("## [1.4.37-beta94]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta94 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta94]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE FAITHFUL DB-CLONE REFRESH (never a live DB; once per container)")
need('DB_REFRESH_MARKER = "ctrDbRefresh241"' in TJ,
     "B1 the refresh marker is version-keyed (once per container, this version)")
need("static String refreshRefusal(Context c, int n, java.io.File dest) {" in TJ
     and 'if (containerSiblingLive(c, n)) return "exists-live";' in TJ
     and 'done.contains("|" + n + "|")) return "exists";' in TJ,
     "B2 the two refusals: a live sibling WebView, an already-refreshed container")
need("static boolean containerSiblingLive(Context c, int n) {" in TJ
     and "TabManager.get(c).tabs" in TJ
     and "t.profileId == n && t.web != null) return true;" in TJ,
     "B3 the sibling check: any OTHER tab of this container with web != null")
need("if (dest.exists()) {" in TJ and "String refusal = refreshRefusal(c, n, dest);" in TJ
     and '// NEVER overwrite a live DB' in TJ,
     "B4 the gate: NEVER overwrite a live DB — a stale one refreshes once")
need('for (String t : new String[]{"", "-wal", "-journal", "-shm"}) {' in TJ
     and 'new java.io.File(destRoot, "Cookies" + t).delete();' in TJ,
     "B5 the old Cookies/-wal/-journal/-shm are deleted BEFORE the snapshot lands")
need('how = "refresh";' in TJ and 'if ("refresh".equals(how)) markDbRefresh(c, n);' in TJ,
     "B6 how=refresh; the marker is set only AFTER the snapshot carried")
need("int files = cloneDefaultCookieDb(c, name);" in TJ
     and "if (files > 0) markDbCloneCarried(n);" in TJ
     and '|| "exists-live".equals(sCloneMeta[1])' in TJ,
     "B7 a carried clone is recorded; exists-live is logged (files=0)")
web = TJ.split("public static WebView createContainerWeb")[1][:1400]
need("cloneDefaultCookieDb(c, name)" in web
     and web.index("cloneDefaultCookieDb(c, name)")
     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)"),
     "B8 the clone runs BEFORE the container WebView constructs (v1460's law)")
need("SQLiteDatabase.OPEN_READONLY" in TJ and 'rawQuery("SELECT * FROM cookies"' in TJ
     and 'for (String t : new String[]{"", "-journal", "-wal"})' in TJ,
     "B9 the snapshot: a read-only read transaction; -shm never copied")
need('"container clone=db files="' in TJ and " + \" how=\" + sCloneMeta[1]" in TJ
     and " + \" lock=\" + sCloneMeta[2]" in TJ,
     "B10 the verdict line: container clone=db files=<N> dir=<Profile N> how=<word> lock=<0|1>")
need("takeDbCloneWant(n)" in TJ and "allowDbClone" in TJ and "withdrawDbClone" in TJ,
     "B11 the Copy-of-main want gate stays (a Fresh/restore never clones)")

print("C. P2 THE LOSSY = COMPLETE FALLBACK")
need("isGoogleAuthBase" not in BA and "isGoogleAuthHost" not in BA
     and "isGoogleAuthBase" not in TJ and "isGoogleAuthHost" not in TJ
     and "GOOGLE_AUTH_HOST" not in TJ,
     "C1 the beta93 Google-skip block + predicates are DELETED (the fallback "
     "carries Google too)")
import re as _re
need("attrs[2]" not in BA and "new int[2]" in BA
     and "google-skipped" not in BA and not _re.search(r"\bgN\b", BA),
     "C2 the tally is back to its two legs; the google-skipped lines are gone")
need("googleRecovery" not in TJ and "deleteGoogleRows" not in TJ
     and "clearGoogleFamily" not in TJ and "GOOGLE_RECOVERY" not in TJ
     and "googleRows" not in TJ and "container recovery google" not in TJ,
     "C3 the beta93 recovery clear is DELETED (no Google-only wipe survives)")
need('private static final java.util.HashSet<Integer> DB_CLONED' in TJ
     and "public static boolean dbCloneCarried(int n) {" in TJ,
     "C4 the carried-clone flag rides Tab")
need("if (copyMain && com.bolt.browser.core.Tab.dbCloneCarried(n)) {" in BA
     and "if (seedState(n) == SEED_PENDING) seedSet(n, SEED_DONE);" in BA
     and '"container seed skip=db-clone"' in BA
     and "} else if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C5 the lossy call site: a carried clone SKIPS the lossy copy, resolves the "
     "seed DONE; else the pinned lossy line runs")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C6 the beta91 seed line stays BYTE-EXACT (the fence)")
need('name.startsWith("__Host-")' in BA and "if (hostPrefix) {" in BA
     and "securePrefix" not in BA,
     "C7 the fallback keeps the beta92 legs (__Host- host-only, __Secure- domain)")
need('synchronized (DB_CLONED) { DB_CLONED.remove(Integer.valueOf(n)); }' in TJ,
     "C8 a Fresh open withdraws the carried flag (a Fresh starts clean)")

print("D. P3 THE READBACK DIAG (three FIXED hosts, NAME counts only)")
need('"https://www.google.com/"' in BA and '"https://accounts.google.com/"' in BA
     and '"https://www.chess.com/"' in BA
     and '"container jar readback"' in BA
     and '" google=" + Math.max(0, g) + " accounts=" + Math.max(0, a)' in BA
     and '" chess=" + Math.max(0, ch) + " via=" + via' in BA,
     "D1 the one line: container jar readback google=N accounts=N chess=N via=<lane>")
need("Diag.logSync(logTo, line)" in BA and "static String readbackCounts(" in BA
     and 'new Thread(() -> readbackJob(cm, logTo, via),' in BA
     and "resolveContainerCookieManager(\"bolt-container-\" + n, false, err)" in BA,
     "D2 the profile manager resolves on the UI thread; the reads ride a "
     "background thread; the line is written sync")
need('containerJarReadback(n, "db-clone")' in BA and 'containerJarReadback(n, "lossy")' in BA
     and 'containerJarReadback(n, "retry")' in BA,
     "D3 the readback rides all three seed lanes")

print("E. THE PROBES + THE FENCE")
need("leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive" in CCT
     and "leg1_aSiblingWithALiveWebView_neverOverwrites" in CCT
     and "leg1_refresh_needsTheWant_aRestoreNeverTouchesTheJar" in CCT
     and "leg1_refresh_deletesTheOldWalJournalShmSiblings" in CCT
     and "theCarriedFlag_markedByTheConstruction_withdrawnByAFreshOpen" in CCT
     and "theRetiredBeta93MachineryIsGone" in CCT,
     "E1 the refresh probes ride the tree (REAL SQLite jars + a live sibling WebView)")
need("lossyFallbackCarriesGoogle_andEveryOtherSite" in CJ
     and "theReadbackDi_countsNames_onlyAndRidesOneLine" in CJ,
     "E2 the complete-fallback + readback probes ride the tree (the REAL loop)")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "android.R.id.icon" not in SHA.split("private void bindResultRow(int slot, Entry e) {")[1][:2200]
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "E3 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA
     and "retryContainerManagerClone(t.profileId);" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "E4 the seed-once machine, the retry, the bounded await, the mid-flow ban")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta94.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E5 the probe is GREEN on this tree (instant_load_probe_beta94 — the "
     "RED-on-pristine-beta93 instrument; the beta93 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("refreshRefusal" in HAND and "readbackCounts" in HAND,
     "F2 the HANDBACK carries the beta94 P1/P2/P3 code (sliced from source)")
need("1.4.37-beta94" not in ABOUT and "1.4.37-beta93" not in ABOUT,
     "F3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "F4 MAINTAINER.md < 60,000 B (the size policy)")
need("v1.4.37-beta94" in MAINT and "REFRESH" in MAINT.split("v1.4.37-beta94")[1][:4000],
     "F5 the beta94 record rides MAINTAINER.md")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta94 gate passes")
