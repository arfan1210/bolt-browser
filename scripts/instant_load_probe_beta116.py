#!/usr/bin/env python3
"""instant_load_probe_beta118.py — v1.4.37-beta116 (THE STORAGE-CONVERGENCE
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
SIA = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
FS = rd("app/src/main/java/com/bolt/browser/util/FaviconStore.kt")
SSD = rd("app/src/main/java/com/bolt/browser/util/SwitchSnapDisk.java")
OS = rd("app/src/main/java/com/bolt/browser/util/OfflineStore.java")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
OPA = rd("app/src/main/java/com/bolt/browser/ui/OfflinePagesActivity.java")

print("A. THE PUBLISH GATE (zai-B's version ceremony — RED until then, by design)")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "A1 versionCode 266 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta116 entry")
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
# v1.4.37-beta117 re-point (2027-01-01, zai-2 P3): the archive's home moved
# OUT of app data (Download/BoltVoice — the owner's (d) order after the
# measured incompressibility verdict); the label now names the three classes.
need('"0 MB app data · archive in Download/BoltVoice · ~40 MB cache while open"' in TA,
     "B9 the label states the honest split (the beta117 three-class form)")
need(_file("scripts/v1437b116/voice_compress_evidence.md") and "REJECTED" in EV,
     "B10 the measured math + the variant decision recorded")

print("C. P5 THE CHOOSER ICON VERDICT (owner h, zai-A)")
need("P5 THE CHOOSER-ICON VERDICT" in HB and "rejected with the field evidence" in HB,
     "C1 the honest verdict recorded (the alias-filter mechanism is field-broken on this device class)")
need("beta2" in HB,
     "C2 the chooser-law citation rides the record (the manifest's own field history)")

print("D. P1 THE BUDGET CONVERGENCE (owner a/f/g, zai-B)")
need("ladder=snaps:" in CG and "kb,favicons:" in CG and "kb,filters:" in CG,
     "D1 THE DATA-AXIS LADDER rides the budget diag (snaps -> favicons -> filter legs)")
need("evictDownloadedListsOldestFirst(ctx, est() - evictTo)" in CG
     and "fun clearAll(c: Context): Long" in FS and "public static long clearAll(java.io.File dir)" in SSD,
     "D2 the three rung primitives (SwitchSnapDisk.clearAll + FaviconStore.clearAll + the oldest-first filter evict)")
need("[U] class protects ONLY itself" in CG and "remainder=kept" in CG,
     "D3 THE LAW: a kept [U] class protects ONLY itself; the kept-remainder state is named honestly (skip=1 retired)")
need("afterSnap.data - keptFloor > evictTo" in CG,
     "D4 the escalation rung stays gated so a kept model never thrashes the live session (the beta114 insight, narrowed)")
need("fun convergeSync(app: Context): Boolean" in CG
     and "CacheGuard.convergeSync(this)" in SIA
     and "convergeSync" in SIA and "CacheGuard.exit(this, \"user\")" in SIA,
     "D5 the Clean door CONVERGES first, then sweeps (both clean doors)")
need("{32L, 42L, 64L, 128L}" in SIA and "· default" in SIA and "!optList.contains(curMb)" in SIA,
     "D6 the chip row shows every engine value (32/42/64/128 + the dynamic current chip, active highlighted)")

print("E. P2 THE OFFLINE-PAGES RELOCATION (owner c, zai-B)")
need("class OfflineStore" in OS and "MediaStore.Downloads.EXTERNAL_CONTENT_URI" in OS,
     "E1 THE PUBLIC BODY STORE: MediaStore.Downloads (Download/BoltOffline) — outside app data")
need("IS_PENDING" in OS and "readBack" in OS,
     "E2 the crash-safe save: pending -> copy -> byte-verify -> READ-BACK verify -> finalize (never a torn visible body)")
need("OfflineStore.migrateInApp(app)" in DR and "offline migrate moved=" in OS,
     "E3 the upgrade migration rides DeepReclaim's once-pass (move-verify-then-drop, idempotent, logged)")
need("OfflineStore.available())" in BA and "OfflineStore.saveBody(" in BA,
     "E4 the save door's priority: SAF choice -> the public store (new default) -> in-app fallback")
need("e.media" in OPA and "OfflineStore.list(this)" in OPA and "\"downloads\"" in OPA,
     "E5 the stateless list walks the public store (open/delete/re-save work; the media sub-label)")
need("bodies live in Download/BoltOffline" in ST and "never auto-evicted" in ST,
     "E6 the sheet's offline row tells the new truth (era-safe: the beta109 pins survive)")

print("F. P4 THE CLASS EXPLANATIONS + CAPS (owner e, zai-B)")
need("tab-switcher thumbnails, re-captured as you browse · cap 20 files / 8 MB" in ST,
     "F1 the Snapshots row explains the class + its cap")
# v1.4.37-beta117 re-point (zai-1 P1.1): the at-rest sweep is REVERTED (it
# cost a 6-minute first load per cold launch — the owner's beta116 log). The
# row keeps the refetch truth and now says the lists STAY at rest.
need("Peter Lowe's floor ships bundled — blocking never gaps; kept at rest for a fast start — Clean evicts oldest-first" in ST,
     "F2 the Filter lists row says the refetch truth (beta117: kept at rest — the sweep is reverted)")
need("topAppFiles(ctx)" in ST and "Bolt's own settings/state files" in ST,
     "F3 the App files row explains the class + itemizes the top-3 by size")
need("must stay ≤ 0.5 MB or the walk is missing a hoard" in ST
     and "direct-boot prefs (works before you unlock) · kept ≤ ~0.3 MB" in ST,
     "F4 the Unexplained + Device-protected rows explain + state their caps")

print("G. P6 THE AT-REST DIET (owner a, zai-B) — v1.4.37-beta117: REVERTED")
# v1.4.37-beta117 re-point (zai-1 P1.1): G1-G4 pinned the beta116 at-rest
# filters sweep (AT_REST_FILTERS_MS, the filtersAtRestAt gate, the evict
# diag, the law comment). The owner's beta116 field log proved the law
# bought ~15 MB with a 6-MINUTE FIRST LOAD on every cold launch (the lists
# deleted at exit, the next start on the asset floor + a re-download storm
# in front of the first navigation). The beta117 PRIME LAW ("performance is
# not worth sacrificing") reverts it; the pins now assert the ABSENCE of
# the sweep and the presence of its dated revert note. The storage side of
# the beta116 diet is carried by the explicit Clean door (convergeSync).
need("AT_REST_FILTERS_MS" not in CG and "filtersAtRestAt" not in CG
     and "filters atrest evict" not in CG,
     "G1 (beta117) the at-rest filters sweep is gone — constant, gate and evict diag alike")
need("THE AT-REST FILTERS SWEEP IS" in CG and "is retired with its exit-door sweep" in CG,
     "G2 (beta117) the dated revert notes name the prime law (exit() + the retired constant)")
need("fun convergeSync" in CG and "evictDownloadedListsOldestFirst" in CG,
     "G3 (beta117) the explicit Clean door still converges the filter legs (the beta116 convergence law survives)")
need(",filters:" in CG and "ladder=auto-off" in CG,
     "G4 (beta117) automatic passes report ladder=auto-off (no data-class eviction without the user's Clean)")

print()
if FAILS:
    print("RED %d — the beta116 laws are absent (pristine beta115 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta116 probe passes on this tree")
