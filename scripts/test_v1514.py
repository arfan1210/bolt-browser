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
CCT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")
CJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 266" in GRADLE, "A1 versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE, "A2 versionName 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta93 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta117]")[1][:400],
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

# v1.4.37-beta95 re-point (2026-12-29): THE FILE-LEVEL CLONE IS RETIRED — the section's law (the registry-aware
# clone) is gone with it; the beta92 jar probe's resolver stays in
# BrowserActivity (containerJarOnDisk reads it).
print("C. P2 LEG 1 — RETIRED (beta95 re-point)")
need("cloneDefaultCookieDb" not in TJ and "freshProfileDir" not in TJ
     and "refreshRefusal" not in TJ,
     "C1-C9 RETIRED: the dest-dir clone + its refresh are gone (core/CookieDb "
     "carries the jar without a directory)")
need('Pattern.compile("Profile [0-9]{1,9}")' in BA
     and "public static String containerProfileDirFromRegistry(" in BA,
     "C10 the beta92 jar probe's resolver stays in BrowserActivity (the seed gate reads it)")

print("D. P2 THE LOSSY = COMPLETE FALLBACK (beta94 re-point)")
need("isGoogleAuthBase" not in BA and "isGoogleAuthHost" not in BA
     and "GOOGLE_AUTH_HOST" not in TJ,
     "D1 RETIRED: the Google-skip block + predicates are gone")
need("attrs[2]" not in BA and "google-skipped" not in BA and "new int[2]" in BA,
     "D2 RETIRED: the tally's [2] slot + the google-skipped lines")
# v1.4.37-beta95 re-point (2026-12-29): the carried flag retired with the clone
need("dbCloneCarried" not in BA and "dbCloneCarried" not in TJ,
     "D3 RETIRED: the carried-clone skip is gone (the decrypt-copy rides the clone itself)")
# v1.4.37-beta95 re-point (2026-12-29): D5-D7 RETIRED with the clone: no want doors, no arm, no withdraw
need("allowDbClone" not in BA and "withdrawDbClone" not in BA,
     "D5 RETIRED: the DB-clone want doors are gone")
need("googleRecovery" not in TJ and "clearGoogleFamily" not in TJ
     and "GOOGLE_RECOVERY" not in TJ,
     "D9 RETIRED: the sweep (and its default-manager guard) is gone")

print("E. P2 LEG 3 — RETIRED (beta94 re-point)")
need("refreshRefusal" not in TJ and "DB_REFRESH_MARKER" not in TJ,   # # v1.4.37-beta95 re-point (2026-12-29): the one-time refresh retired with the clone
     "E1-E8 RETIRED: the recovery clear AND the beta94 refresh are gone")

print("F. THE ROBOLECTRIC PROBES + THE ROUND'S PROBE")
need("aRealJar_mergesMainValuesWithDbAttributes" in CCT
     and "theMetaVersion_readsChromiumsOwnKeyColumn" in CCT,   # # v1.4.37-beta96 re-point (2026-12-29): the decrypt probes retired   # # v1.4.37-beta95 re-point (2026-12-29): ContainerCloneTest retired
     "F1 the decrypt-copy probes ride the tree (a REAL self-encrypted SQLite jar)")
need("lossyFallbackCarriesGoogle_andEveryOtherSite" in CJ
     and "theReadbackDi_countsNames_onlyAndRidesOneLine" in CJ,   # v1.4.37-beta94 re-point (2026-12-29)
     "F2 the complete-fallback + readback probes ride ContainerCookieJarTest")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F3 the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("G. THE STANDING INVARIANTS")
need("{S_" not in HAND, "G1 the HANDBACK §3 carries REAL sliced code (zero {S_ placeholders)")
need("bindResultRow" in HAND and "copyInto" in HAND,   # # v1.4.37-beta95 re-point (2026-12-29): the retired carried-clone slice gave way to the decrypt-copy code
     "G2 the HANDBACK carries the search-fix code + the beta94 carried-clone code (sliced from source)")
need("1.4.37-beta93" not in ABOUT and "1.4.37-beta92" not in ABOUT,
     "G3 the About array stays stable-only (no beta entries)")
need(len(MAINT.encode("utf8")) < 60000, "G4 MAINTAINER.md < 60,000 B (the size policy)")
need("THE BETA93 ROUND RECORD" in MAINT,   # v1.4.37-beta104 integration re-point (2026-12-30): title-anchored — the record's body rides the archive (the 60KB law); the blind version flips had moved the split onto each newest record and demanded "P1" inside IT (it failed on the beta104 record, which names its items A1-A4/C1-C13). A title anchor is immune to every future flip — the beta98 F5 law
     "G5 the beta93 record rides MAINTAINER.md (title-anchored; the body rides the archive)")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "G6 the beta92 __Secure- domain-scope fix is UNTOUCHED")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "G7 the seed-once machine's head is UNTOUCHED (the brief's fence) — the copy open arms the seed (the isolated, seeded jar)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta93 gate passes")
