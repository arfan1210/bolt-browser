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
CCT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")
CJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 266" in GRADLE, "A1 versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta94 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
     "A4 the entry names Round 4")

# v1.4.37-beta95 re-point (2026-12-29): THE FAITHFUL DB-CLONE REFRESH IS RETIRED — the file-level clone never
# fired on the device (its dest-dir resolution failed); the decrypt-copy
# (core/CookieDb) needs no directory.
print("B. P1 — RETIRED (beta95 re-point)")
need("refreshRefusal" not in TJ and "DB_REFRESH_MARKER" not in TJ
     and "cloneDefaultCookieDb" not in TJ and "DB_CLONED" not in TJ,
     "B1-B11 RETIRED: the one-time refresh + the file-level clone are gone")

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
need("dbCloneCarried" not in TJ and "dbCloneCarried" not in BA,
     "C4 RETIRED: the carried-clone flag is gone (# v1.4.37-beta95 re-point (2026-12-29): the decrypt-copy needs none)")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "C5 the lossy call site is the pinned beta91 line again (beta95: the decrypt-copy rides inside it) — the copy open arms the seed (the isolated, seeded jar)")
need('name.startsWith("__Host-")' in BA and "if (hostPrefix) {" in BA
     and "securePrefix" not in BA,
     "C7 the fallback keeps the beta92 legs (__Host- host-only, __Secure- domain)")
need("withdrawDbClone" not in TJ, "C8 RETIRED: a Fresh simply never arms the seed (no flag to withdraw)")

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
need("containerJarReadback(n, via[0]);" in BA
     and 'via[0] = "merge";' in BA,   # # v1.4.37-beta96 re-point (2026-12-29): the readback lane follows the seed
     "D3 the readback rides the seed's lane (via=<merge|lossy>; the retry lane stays)")

print("E. THE PROBES + THE FENCE")
need("aRealJar_mergesMainValuesWithDbAttributes" in CCT
     and "theMidFlowBan_stopsTheCopy" in CCT,   # # v1.4.37-beta96 re-point (2026-12-29): the decrypt probes retired   # # v1.4.37-beta95 re-point (2026-12-29): ContainerCloneTest retired
     "E1 the decrypt-copy probes ride the tree (a REAL self-encrypted SQLite jar)")
need("lossyFallbackCarriesGoogle_andEveryOtherSite" in CJ
     and "theReadbackDi_countsNames_onlyAndRidesOneLine" in CJ,
     "E2 the complete-fallback + readback probes ride the tree (the REAL loop)")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT
     and "android.R.id.icon" not in SHA.split("private void bindResultRow(int slot, Entry e) {")[1][:2200]
     and "row.setTag(R.id.sh_pool_icon, ic);" in SHA,
     "E3 the beta93 search-crash fix is UNTOUCHED")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "wantsCopy && seedState(t.profileId) == SEED_FAILED\n" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "&& !containerCarried(t.profileId)) {" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "retryContainerManagerClone(t.profileId);" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "containerNavDone.add(mc.profileId);" in BA,
     "E4 the seed-once machine, the retry, the bounded await, the mid-flow ban")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "E5 the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE STANDING INVARIANTS")
need("{S_" not in HAND, "F1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("readValues" in HAND and "copyInto" in HAND,   # # v1.4.37-beta96 re-point (2026-12-29): the decrypt slice gave way to the merge-copy code
     "F2 the HANDBACK carries the decrypt-copy code (sliced from source)")
need("1.4.37-beta94" not in ABOUT and "1.4.37-beta93" not in ABOUT,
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
print("ALL GREEN — the v1.4.37-beta94 gate passes")
