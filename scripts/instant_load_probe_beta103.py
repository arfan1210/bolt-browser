#!/usr/bin/env python3
"""instant_load_probe_beta103.py — v1.4.37-beta103 Round 4 HOTFIX 12 (THE
API-24 SAFE ROUND + THE IMPORT KEEP)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta102 tree (the head d252b23b's
code: version pins read 249/1.4.37-beta102; live code still calls API-26+
library APIs on minSdk 24 — java.nio.file.Files, String.join,
java.time.LocalTime, ThreadLocal.withInitial, ConcurrentHashMap.newKeySet,
bare startForegroundService — and the backup import always wipes staging)
/ GREEN on this tree."""
import os
import re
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
    try:
        return rd(p)
    except OSError:
        return ""


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
DIAG = rd_opt("app/src/main/java/com/bolt/browser/util/Diag.java")
APP = rd_opt("app/src/main/java/com/bolt/browser/BoltApp.java")
CD = rd_opt("app/src/main/java/com/bolt/browser/core/CookieDb.java")
VAULT = rd_opt("app/src/main/java/com/bolt/browser/util/PasswordVault.kt")
FE = rd_opt("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BA = rd_opt("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
NS = rd_opt("app/src/main/java/com/bolt/browser/util/NightScreen.kt")
SC = rd_opt("app/src/main/java/com/bolt/browser/adblock/ShieldCompat.java")
MW = rd_opt("app/src/main/java/com/bolt/browser/media/MediaWatchdog.java")
MC = rd_opt("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
T103 = rd_opt("app/src/test/java/com/bolt/browser/util/CompatSafeTest.java")

print("A. the version")
# v1.4.37-beta116 re-point (2027-01-01, zai-A sweep): the version pin
# rides the repin convention (the beta105-108 probes' own form).
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 build.gradle 250 / 1.4.37-beta103")
need("## [1.4.37-beta103]" in CHANGELOG,
     "A2 the CHANGELOG carries the beta103 entry")

print("B. P1 THE API-24 SAFE FORMS")
need("private static byte[] readFileBytes(File f)" in DIAG
     and "Files.readAllBytes" not in DIAG,
     "B1 Diag: readFileBytes, no Files.readAllBytes")
need("private static boolean moveFileReplace(java.io.File src, java.io.File dst)" in APP
     and "Files.move" not in APP,
     "B2 BoltApp: moveFileReplace, no Files.move")
need("private static boolean copyBytes(File s, File d)" in CD
     and "java.nio.file" not in CD,
     "B3 CookieDb: copyBytes, no nio")
need("if (!tmp.renameTo(target))" in VAULT and "java.nio.file" not in VAULT,
     "B4 PasswordVault: renameTo + stream fallback, no nio")
need("j.append(t);" in FE and "String.join(" not in FE,
     "B5 FilterEngine: loop join, no String.join")
need('android.text.TextUtils.join(",", bases)' in BA
     and "protected int[] initialValue() { return new int[2]; }" in BA
     and "ThreadLocal.withInitial" not in BA,
     "B6 BrowserActivity: TextUtils.join + anonymous ThreadLocal")
need("java.util.Calendar.getInstance()" in NS and "java.time." not in NS,
     "B7 NightScreen: Calendar clock, no java.time")
need("java.util.Collections.newSetFromMap(new ConcurrentHashMap<String, Boolean>())" in SC
     and "newKeySet(" not in SC,
     "B8 ShieldCompat: Collections.newSetFromMap, no newKeySet")
need("ContextCompat.startForegroundService(context, i);" in MW
     and "ContextCompat.startForegroundService(c, i);" in MC,
     "B9 media: ContextCompat.startForegroundService")

print("C. P2 THE IMPORT KEEP")
need("boolean[] failed = new boolean[1];" in APP
     and "if (!failed[0]) deleteTree(staging);" in APP
     and "some stayed staged" in APP,
     "C1 BoltApp: refused import files stay staged")

print("D. THE REPO-WIDE SWEEP")
FORBIDDEN = ["java.nio.file.Files.", "java.time.LocalTime", "java.time.LocalDate",
             "java.time.Instant", "String.join(", "ThreadLocal.withInitial",
             "ConcurrentHashMap.newKeySet("]
hits = []
for dirpath, _, files in os.walk(os.path.join(TREE, "app/src/main/java")):
    for fn in files:
        if not (fn.endswith(".java") or fn.endswith(".kt")):
            continue
        p = os.path.join(dirpath, fn)
        for no, ln in enumerate(open(p, encoding="utf8", errors="replace"), 1):
            t = ln.strip()
            if t.startswith("//") or t.startswith("*") or t.startswith("/*"):
                continue
            for pat in FORBIDDEN:
                if pat in ln:
                    hits.append("%s:%d %s" % (fn, no, pat))
            if re.search(r'(?<!ContextCompat)\.startForegroundService\(', ln):
                hits.append("%s:%d bare .startForegroundService(" % (fn, no))
need(not hits, "D1 zero API-26+ library calls in live code (hits: %s)" % hits[:3])

print("E. THE PROBES")
need("diagTail_returnsWrittenLine" in T103
     and "nightScreenScheduled_resolvesWithoutThrowing" in T103
     and "shieldCaptcha_notesFirstSeenOnly" in T103,
     "E1 the three CompatSafeTest probes ride the tree")

print()
if FAILS:
    print("RED %d — the beta103 laws are absent (pristine beta102 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta103 probe passes on this tree")
