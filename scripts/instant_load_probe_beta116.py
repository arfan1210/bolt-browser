#!/usr/bin/env python3
"""instant_load_probe_beta116.py — v1.4.37-beta116 (THE STORAGE-CONVERGENCE
+ OFFLINE-PAGES RELOCATION + VOICE-MODEL COMPRESSION-CYCLE +
ICON-CONSISTENCY ROUND)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the published beta115 tree (ca6eeac8: the budget
clean door ran the exit sweep while the keep-skip froze the escalation —
three cleans freed 0 MB with Data untouched at 77.74; the chip row showed
32/64/128 while the engine's evictTo=42; the saved .mht pages lived
inside app Data; the voice model's gz was deleted at install so the full
40 MB pack sat in Data at rest; the chooser's Bolt row showed a static
icon that never follows the selected theme) — GREEN on the fixed tree.

Section A is the PUBLISH GATE: RED until zai-B's version ceremony (the
versionCode/name bump + the CHANGELOG entry + the test_v1537 rung) —
by design. Sections G/H/J/K/L carry zai-B's lanes (P1 the convergence,
P2 the offline relocation, P4 the class caps, P6 the at-rest diet, the
records) — the needles land with each fix; the probe grows with the
round, every law lands WITH its needles. An optional tree path argument
runs it against another checkout (the RED proof on the beta115 head)."""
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
    try:
        with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _file(p):
    return os.path.exists(os.path.join(TREE, p))


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
VCT = rd("app/src/test/java/com/bolt/browser/util/VoiceCycleTest.java")
HB = rd("scripts/v1437b116/progress_zaiA.md")
EV = rd("scripts/v1437b116/voice_compress_evidence.md")
RELEASE = rd("scripts/release.sh")

print("A. THE PUBLISH GATE (zai-B's version ceremony — RED until then, by design)")
need("versionCode 263" in GRADLE and 'versionName "1.4.37-beta116"' in GRADLE,
     "A1 versionCode 263 / 1.4.37-beta116")
need("## [1.4.37-beta116]" in CHANGELOG, "A2 the CHANGELOG carries the beta116 entry")
need("test_v1537" in RELEASE and _file("scripts/test_v1537.py"),
     "A3 the new rung test_v1537.py exists and is wired into release.sh")

print("B. P3 THE VOICE COMPRESSION CYCLE (owner d, zai-A)")
need("fun workRoot(c: Context)" in TA and "cacheDirectory()" in TA,
     "B1 the WORKING dir lives under cacheDir (the Cache bucket, not Data)")
need("fun asrArchive(c: Context)" in TA and "fun vadArchive(c: Context)" in TA,
     "B2 the gz ARCHIVE has its own accessors (the at-rest truth in files/)")
need("gunzipKeep(gz, asrFile(ctx))" in TA,
     "B3 the download KEEPS the gz (the old gunzip deleted it — the 40MB-at-rest corpse)")
need("fun extractIfNeeded(c: Context)" in TA and "Preparing the offline engine" in VS,
     "B4 the quick extract rides the voice-open gate (the middle state heals)")
need("fun evictWorking(c: Context)" in TA and "evictWorking(app)" in DW,
     "B5 the close step evicts the working copies (the cycle's close)")
need("archiveReady(app)" in DW and "else if" in DW,
     "B6 the close-evict is GUARDED on archiveReady (never a zero-copy state)")
need("fun migrateToCycle(c: Context)" in TA and "migrateToCycle(app)" in DR,
     "B7 the upgrade migration re-gzips old installs' packs (verified, then moved)")
need("theCycle_oldLayoutMigrates_archiveVerified_moveNotLoss" in VCT
     and "theCycle_tornWorkingCopy_selfHeals" in VCT
     and "theCycle_deleteAll_clearsBothHalves" in VCT,
     "B8 VoiceCycleTest pins the state machine (migration, self-heal, deleteAll)")
need("~35 MB compressed at rest" in TA,
     "B9 the label states the honest split (compressed at rest / in use)")
need(_file("scripts/v1437b116/voice_compress_evidence.md") and "REJECTED" in EV,
     "B10 the measured math + the variant decision recorded")

print("C. P5 THE CHOOSER ICON VERDICT (owner h, zai-A)")
need("P5 THE CHOOSER-ICON VERDICT" in HB and "rejected with the field evidence" in HB,
     "C1 the honest verdict recorded (the alias-filter mechanism is field-broken on this device class)")
need("beta2" in HB,
     "C2 the chooser-law citation rides the record (the manifest's own field history)")

print("D. P1 THE BUDGET CONVERGENCE (owner a/f/g, zai-B's lane — needles land with the fix)")
print("     (the keep-skip narrowed to the kept class alone; the clean door")
print("      converges against [C] classes oldest-first; the chip row shows")
print("      every holdable evictTo incl. 42; zai-B adds the needles here)")

print("E. P2 THE OFFLINE-PAGES RELOCATION (owner c, zai-B's lane — needles land with the fix)")
print("     (the .mht bodies move to shared storage; the record stays in-app;")
print("      the upgrade migration; zai-B adds the needles here)")

print("F. P4 THE CLASS EXPLANATIONS + CAPS (owner e, zai-B's lane — needles land with the fix)")
print("     (Snapshots/App files/Unexplained/Device-protected explained +")
print("      capped; zai-B adds the needles here)")

print("G. P6 THE AT-REST DIET (owner a, zai-B's lane — needles land with the fix)")
print("     (at-rest Data without model <= ~25MB / Total <= ~45MB; the honest")
print("      math table; zai-B adds the needles here)")

print()
if FAILS:
    print("RED %d — the beta116 laws are absent (pristine beta115 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta116 probe passes on this tree")
