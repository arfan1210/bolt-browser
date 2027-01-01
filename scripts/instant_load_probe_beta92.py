#!/usr/bin/env python3
"""instant_load_probe_beta92.py — v1.4.37-beta92 Round 4 HOTFIX (ONE
user-visible bug: the container cookie scope)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta91 tree (the head b22759c021's
code: version pins read 238/1.4.37-beta91; copyCookiesToJar's host-only
branch is `if (hostPrefix || securePrefix)` — it forces the __Secure- family
host-only, so Google's domain-wide __Secure-1PSID/3PSID/1PAPISID/3PAPISID
copies reach ONLY the visited host and the cross-subdomain sign-in breaks
(the owner's exact symptom); the on-disk jar probe guesses two name-derived
dirs (bolt-container-N under the root and under Profiles/) that no Chromium
layout ships and reads "file length > 0" as "non-empty" (a zero-cookie
SQLite jar is still a multi-KB file); no attr tally, no probe reason line)
/ GREEN on this tree."""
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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
def rd_opt(p):
    """a file the pristine tree does not carry yet reads EMPTY (a missing
    probe file is a FAIL, never a crash)."""
    try:
        return rd(p)
    except OSError:
        return ""


TJ = rd_opt("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

print("A. the version")
need("versionCode 239" in GRADLE
     and 'versionName "1.4.37-beta92"' in GRADLE,
     "A1 build.gradle 239 / 1.4.37-beta92")

print("B. P1 THE __Secure- DOMAIN-SCOPE FIX (only __Host- is host-only)")
need("if (hostPrefix) {" in BA,
     "B1 the host-only branch gates on __Host- ALONE")
need("if (hostPrefix || securePrefix)" not in BA
     and "securePrefix" not in BA,
     "B2 the beta91 corpse branch is gone (no securePrefix local, no ||)")
need('name.startsWith("__Host-")' in BA,
     "B3 the __Host- prefix read stays")
need("THE __Secure- DOMAIN-SCOPE FIX" in BA
     and "__Secure- AND ordinary names" in BA and "now ride the SAME leg:" in BA
     and ".google.com subdomains (accounts.google.com, www.google.com, the" in BA,
     "B4 the comment states the law (__Host- host-only; __Secure- + ordinary "
     "names Domain=<base> + Secure + Path=/ + SameSite=None, deduped; the "
     ".google.com-SUBDOMAIN scope, precisely)")
need('one + "; Domain=" + base\n                                            + "; Path=/; SameSite=None; Secure");' in BA,
     "B5 the Domain=<base> leg + its attrs are byte-exact (Secure "
     "satisfies the __Secure- prefix)")
need('dst.setCookie(targetUrl,\n                                    one + "; Path=/; SameSite=None; Secure");' in BA,
     "B6 the __Host- leg is UNTOUCHED (host-only + Secure + Path=/)")
need("String fam = name + \"@\" + base;" in BA and "seenDomainCookies" in BA,
     "B7 the (name, base) dedup is UNTOUCHED")
need("protected int copyCookiesToJar(android.webkit.CookieManager dst,\n            java.util.HashSet<String> hosts)" in BA,
     "B8 the pinned signature stays byte-exact (the v1460 + v1512 era pins)")
need("java.lang.ThreadLocal<int[]> containerCopyAttrs" in BA,
     "B9 the per-thread attr tally (the signature never changed)")
need(BA.count('"container copy attrs"') == 2
     and '" domain=" + Math.max(0, domN)\n                                    + " hostonly=" + Math.max(0, hostN)' in BA,
     "B10 the proving line rides BOTH clone legs (open-time + retry): "
     "\"container copy attrs domain=<N> hostonly=<M>\"")
need("attrs[0]++;" in BA and "attrs[1]++;" in BA,
     "B11 the two legs count themselves")

print("C. P2 THE JAR-ON-DISK PROBE HARDENING (Chromium's real layout)")
need("protected boolean containerJarOnDisk(int n)" in BA,
     "C1 the probe's pinned signature")
need('"pref_store"' in BA and '"profile.list"' in BA,
     "C2 the dir comes from Chromium's registry (pref_store / profile.list)")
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
     "C7 a declined probe NAMES its reason (counts + a reason word only)")
need("if (jar == null || !jar.isFile()) return -1;" in BA
     and "if (jar.length() <= 0) return 1;" in BA
     and "c.getLong(0) > 0 ? 2 : 1;" in BA,
     "C8 the four-state jar read (only rows>0 ever answers TRUE)")

print("D. THE SEED-ONCE STATE MACHINE UNTOUCHED (the brief's own fence)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA,
     "D1 the seed state machine")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "D2 the clone fires ONLY on a fresh arm")
need("else if (seedState(n) == SEED_NONE && containerJarOnDisk(n)) {" in BA
     and '"container seed skip=jar-on-disk"' in BA
     and '"container seed skip=already-seeded"' in BA,
     "D3 the skip legs (the probe's call site is byte-identical)")
need("wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA
     and "retryContainerManagerClone(t.profileId);" in BA,
     "D4 the CONDITIONAL construction retry")
need("l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA
     and "if (t != null && t.profileId > 0) awaitContainerSeed(t.profileId);" in BA
     and "if (t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "D5 the bounded await + both load doors")
need("containerNavDone.add(mc.profileId);" in BA
     and '"container seed"\n                                    + " skip=nav-committed' in BA,
     "D6 the mid-flow ban (the first-nav marker + the skip line)")
need('"container clone=" + v2' in BA and '" httponly=- retry=1"' in BA
     and "attrs=domain+ss" in BA,
     "D7 the v1460-era retry-verdict pins still ride")

print("E. THE BEHAVIOUR PROBES + THE STANDING INVARIANTS")
need("public class ContainerCookieJarTest" in TJ
     and "secureCopiesLandDomainScoped_hostCopiesStayHostOnly" in TJ
     and "domainScopedCopiesReachSiblingHosts_hostOnlyDoNot" in TJ
     and "schemaOnlyJar_answersFalse_evenThoughTheFileIsMultiKB" in TJ
     and "nonProfileShapes_areRefused_evenWithRowsBehindThem" in TJ,
     "E1 the Robolectric behaviour probes ride the tree (the REAL methods, "
     "a REAL SQLite jar, a Chromium-shaped registry)")
need("1.4.37-beta92" not in ABOUT and "1.4.37-beta91" not in ABOUT,
     "E2 the About array stays stable-only (no beta entries)")
need("## [1.4.37-beta92]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta92]") < CHANGELOG.index("## [1.4.37-beta91]"),
     "E3 the CHANGELOG carries beta92 ABOVE beta91")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta92 probe passes on this tree")
