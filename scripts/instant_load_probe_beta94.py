#!/usr/bin/env python3
"""instant_load_probe_beta94.py — v1.4.37-beta94 Round 4 HOTFIX 3 (the
faithful DB-clone refresh)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta93 tree (the head 81e22996's
code: version pins read 240/1.4.37-beta93; cloneDefaultCookieDb refuses
to overwrite an EXISTING dest DB — "if (dest.exists()) … meta[1] =
'exists'", so a container whose jar an earlier lossy copy left mangled
never got the faithful clone; the lossy copy SKIPS Google
(isGoogleAuthBase/isGoogleAuthHost); the recovery clear DELETES Google
rows (googleRecoveryDb / deleteGoogleRows); no carried-clone flag, no
readback diag) / GREEN on this tree."""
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
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")

print("A. the version")
need("versionCode 241" in GRADLE
     and 'versionName "1.4.37-beta94"' in GRADLE,
     "A1 build.gradle 241 / 1.4.37-beta94")

print("B. P1 THE FAITHFUL DB-CLONE REFRESH")
need("if (dest.exists()) {" in TJ
     and "String refusal = refreshRefusal(c, n, dest);" in TJ,
     "B1 an EXISTING dest refreshes (the beta93 never-overwrite corpse is gone)")
need('DB_REFRESH_MARKER = "ctrDbRefresh241"' in TJ
     and 'if (containerSiblingLive(c, n)) return "exists-live";' in TJ,
     "B2 once per container per version; NEVER while a sibling tab holds a live WebView")
need('for (String t : new String[]{"", "-wal", "-journal", "-shm"}) {' in TJ
     and 'if ("refresh".equals(how)) markDbRefresh(c, n);' in TJ,
     "B3 the old DB siblings die first; the marker follows the snapshot")
need("if (files > 0) markDbCloneCarried(n);" in TJ,
     "B4 a carried clone is recorded")

print("C. P2 LOSSY = COMPLETE FALLBACK")
need("isGoogleAuthBase" not in BA and "isGoogleAuthHost" not in BA,
     "C1 the Google skip is DELETED (the fallback carries Google too)")
need("googleRecovery" not in TJ and "deleteGoogleRows" not in TJ
     and "clearGoogleFamily" not in TJ,
     "C2 the recovery clear is DELETED")
need("if (copyMain && com.bolt.browser.core.Tab.dbCloneCarried(n)) {" in BA
     and '"container seed skip=db-clone"' in BA,
     "C3 the lossy copy is SKIPPED when the DB clone carried")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" in BA,
     "C4 the pinned seed line stays byte-exact")

print("D. P3 THE READBACK DIAG")
need('"container jar readback"' in BA
     and '"https://www.chess.com/"' in BA
     and 'containerJarReadback(n, "db-clone")' in BA,
     "D1 container jar readback google=N accounts=N chess=N rides the seed lanes")

print("E. THE FENCE (the brief's own: untouched)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "E1 the seed-once machine + the bounded await stay")
need("if (hostPrefix) {" in BA and "securePrefix" not in BA,
     "E2 the beta92 domain-scope legs stay (the fallback's legs)")

print("F. THE STANDING INVARIANTS")
need("## [1.4.37-beta94]" in CHANGELOG
     and CHANGELOG.index("## [1.4.37-beta94]") < CHANGELOG.index("## [1.4.37-beta93]"),
     "F1 the CHANGELOG carries beta94 ABOVE beta93")
need("1.4.37-beta94" not in ABOUT and "1.4.37-beta93" not in ABOUT,
     "F2 the About array stays stable-only (no beta entries)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta94 probe passes on this tree")
