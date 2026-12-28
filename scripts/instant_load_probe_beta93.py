#!/usr/bin/env python3
"""instant_load_probe_beta93.py — v1.4.37-beta93 Round 4 HOTFIX 2 (the
settings-search crash + the Google container fix)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta92 tree (the head a1575978's
code: version pins read 239/1.4.37-beta92; bindResultRow keys its pooled
rows by android.R.id.icon/title/text1 — framework ids, keys that
View.setTag(int, …) REFUSES, so the first pooled rebind crashes the
activity on the first settings-search keystroke; the container copy loop
carries Google's auth family lossily (no google-skipped leg, no tally
slot [2]); the cookie-DB clone writes name-derived dirs no Chromium
reads, is never registry-resolved, never wants-gated; no recovery
clear) / GREEN on this tree."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    """a file the pristine tree does not carry yet reads EMPTY (a missing
    probe file is a FAIL, never a crash)."""
    try:
        return rd(p)
    except OSError:
        return ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
SSPT = rd_opt("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
CCT = rd_opt("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")

print("A. the version")
need("versionCode 240" in GRADLE
     and 'versionName "1.4.37-beta93"' in GRADLE,
     "A1 build.gradle 240 / 1.4.37-beta93")

print("B. P1 THE SETTINGS-SEARCH CRASH (application-id keyed tags)")
bind = SHA.split("private void bindResultRow(int slot, Entry e) {")
bind = bind[1].split("row.setVisibility(android.view.View.VISIBLE);")[0] if len(bind) > 1 else SHA
need("android.R.id.icon" not in bind and "android.R.id.title" not in bind
     and "android.R.id.text1" not in bind,
     "B1 NO framework id keys the pooled rows (the crash's root cause)")
need(bind.count("row.setTag(R.id.sh_pool_") == 3
     and bind.count("row.getTag(R.id.sh_pool_") == 3,
     "B2 setTag and getTag agree on the three application ids")
need('<item name="sh_pool_icon" type="id" />' in IDS
     and '<item name="sh_pool_title" type="id" />' in IDS
     and '<item name="sh_pool_cat" type="id" />' in IDS,
     "B3 the three application ids are declared")
need("firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate" in SSPT,
     "B4 the Robolectric probe rides the tree")

print("C. P2 THE GOOGLE CONTAINER FIX")
need("if (com.bolt.browser.core.Tab.isGoogleAuthBase(base)\n" in BA
     and "attrs[2]++;" in BA,
     "C1 the lossy copy skips the Google family (leg 2)")
need(BA.count('+ " google-skipped=1 hosts=" + gN') == 2,
     "C2 the proving line rides BOTH clone legs")
need("|| com.bolt.browser.core.Tab.isGoogleAuthHost(h)) {" in BA,
     "C2b the HOST-level Google predicate rides the skip (ccTLDs)")
need("Tab.allowDbClone(n);" in BA and "Tab.withdrawDbClone(n);" in BA,
     "C3 the DB clone is wanted by a Copy-of-main open alone, withdrawn by a Fresh open")
need(".containerProfileDirFromRegistry(registry, name)" in TJ
     and "static String freshProfileDir(" in TJ,
     "C4 the clone's destination is registry-resolved (the fresh-dir rule second) (leg 1)")
need('GOOGLE_RECOVERY_MARKER = "ctrGoogleRecovery240"' in TJ
     and 'db.delete("cookies", GOOGLE_ROW_WHERE, null)' in TJ,
     "C5 the recovery clear is a ROW DELETE, version-keyed (leg 3)")
web = TJ.split("public static WebView createContainerWeb")[1][:1400] \
    if "public static WebView createContainerWeb" in TJ else ""
need("googleRecoveryDb(c, n, name, files > 0);" in web
     and web.index("googleRecoveryDb(c, n, name, files > 0);")
     < web.index("new com.bolt.browser.ui.BoltWeb(wctx)")
     if web else False,
     "C6 the clear runs BEFORE the container WebView loads the jar")
need("public class ContainerCloneTest" in CCT and "leg1_neverOverwritesALiveDb" in CCT,
     "C7 the Robolectric probes ride the tree (REAL SQLite jars)")

print("D. THE BETA92 FENCE (the brief's own: untouched and verified)")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "D1 the __Secure- domain-scope fix stays")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "D2 the seed-once machine's head stays")
need("wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA
     and "retryContainerManagerClone(t.profileId);" in BA,
     "D3 the conditional construction retry stays")

print("E. THE STANDING INVARIANTS")
need("## [1.4.37-beta93]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta93]") < CHANGELOG.index("## [1.4.37-beta92]"),
     "E1 the CHANGELOG carries beta93 ABOVE beta92")
need("1.4.37-beta93" not in ABOUT and "1.4.37-beta92" not in ABOUT,
     "E2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta93 probe passes on this tree")
