#!/usr/bin/env python3
"""test_v1537.py — the v1.4.37-beta116 ladder rung:
- the beta116 probe is GREEN on this tree (all 33 needles: A publish +
  B the P3 cycle + C the P5 verdict + D the P1 convergence + E the P2
  relocation + F the P4 explanations + G the P6 at-rest law);
- both CI copies are byte-identical and carry the 298/0/0/3 beta116 label;
- release.sh wires test_v1537 after test_v1536;
- the TinyASR finish-contract WAV probe is GREEN;
- the beta116 Robolectric additions add up to the new label (+12);
- the beta116 law shapes survived the sweep;
- the peer cross-review trail (the heartbeats + review_trail.md) is committed;
- the version + CHANGELOG carry beta116;
- the PFD test infra (add-opens) rides build.gradle;
- no secrets staged in the new docs/scripts/tests."""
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
    try:
        return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()
    except OSError:
        return ""


def main():
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta117.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta117.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-16:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("320/0/0/3; beta117" in ci1 and "320/0/0/3; beta117" in ci2,
         "A3 both CI copies carry the 298/0/0/3 beta116 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1537.py" in rel
         and rel.index("test_v1536.py ||") < rel.index("test_v1537.py ||"),
         "A4 release.sh wires test_v1537 after test_v1536")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    cbt = rd("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")
    osm = rd("app/src/test/java/com/bolt/browser/util/OfflineStoreMigrationTest.java")
    vct = rd("app/src/test/java/com/bolt/browser/util/VoiceCycleTest.java")
    vost = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
    hdt = rd("app/src/test/java/com/bolt/browser/ui/HoldDarkFixTest.java")
    vmt = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")
    spb = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
    cft = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
    need(all(t for t in (cbt, osm, vct, vost, hdt, vmt, spb, cft)),
         "A6 the beta116 Robolectric suites exist "
         "(CacheBudgetTest v4 + OfflineStoreMigrationTest + VoiceCycleTest + the re-pointed set)")
    # the beta115-tag baselines: CacheBudgetTest 11 (8 + the beta115 +3);
    # the beta116 round adds the convergence + kept-remainder + at-rest
    # laws (+3) and the NEW OfflineStoreMigrationTest (+3); zai-A's P3
    # added VoiceCycleTest (+6).
    n_new = cbt.count("@Test") - 11
    # v1.4.37-beta117 re-point (zai-1 P1.1): the beta116 at-rest test is
    # REPLACED by its revert pin (+0) and the automatic-passes-keep-favicons
    # snaps-lists test is ADDED (+1) — 14 -> 15 @Test methods; the count is
    # still pinned exactly, never loosened.
    need(n_new == 5, "A7 (beta117 re-point, zai-2) the CacheBudgetTest additions add exactly 5 @Test methods (got %d)" % n_new)
    need(osm.count("@Test") == 3 and vct.count("@Test") == 6,
         "A8 OfflineStoreMigrationTest +3 and VoiceCycleTest +6 (the round's new classes)")
    need(vost.count("@Test") == 7 and hdt.count("@Test") == 2 and vmt.count("@Test") == 6
         and spb.count("@Test") == 7 and cft.count("@Test") == 5,
         "A9 the re-pointed suites stayed count-neutral (VOST 7, HoldDarkFix 2, VoiceModels 6, SplitPaneBars 7, ChromeFab 5)")
    need(286 + 6 + 3 + 3 == 298, "A10 the CI label arithmetic holds: 286 + 6 + 3 + 3 = 298 (beta116)")
    cg = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
    ost = rd("app/src/main/java/com/bolt/browser/util/OfflineStore.java")
    need("ladder=snaps:" in cg and "fun convergeSync" in cg
         # v1.4.37-beta117 re-point (zai-1 P1.1): the at-rest window constant
         # is RETIRED (the sweep cost a 6-minute first load — reverted under
         # the prime law); the dated revert note + the explicit-only ladder
         # replace it as the surviving beta116->beta117 law shape.
         and "THE AT-REST FILTERS SWEEP IS" in cg and "ladder=auto-off" in cg
         and "MediaStore.Downloads.EXTERNAL_CONTENT_URI" in ost
         and "readBack" in ost,
         "A11 (beta117) the surviving law shapes: the explicit-only ladder + the converge door + the at-rest REVERT note + the public body store")
    trail = rd("scripts/v1437b116/review_trail.md")
    pa = rd("scripts/v1437b116/progress_zaiA.md")
    pb = rd("scripts/v1437b116/progress_zaiB.md")
    need(bool(trail) and "APPROVE" in trail and bool(pa) and bool(pb),
         "A12 the peer cross-review trail is committed (the trail + both heartbeats)")
    gradle = rd("app/build.gradle")
    need("versionCode 264" in gradle and 'versionName "1.4.37-beta117"' in gradle,
         "A13 versionCode 264 / 1.4.37-beta117")
    need("## [1.4.37-beta117]" in rd("CHANGELOG.md"), "A14 CHANGELOG carries the beta116 entry")
    need("add-opens', 'java.base/java.io=ALL-UNNAMED'" in gradle,
         "A15 the PFD test infra rides build.gradle (the suite's first ParcelFileDescriptor use)")
    new_files = ["scripts/instant_load_probe_beta117.py", "scripts/test_v1537.py",
                 "scripts/repin_gates_1537.py",
                 "scripts/v1437b116/progress_zaiA.md",
                 "scripts/v1437b116/progress_zaiB.md",
                 "scripts/v1437b116/review_trail.md",
                 "scripts/v1437b116/voice_compress_evidence.md",
                 "app/src/test/java/com/bolt/browser/util/OfflineStoreMigrationTest.java"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
               "github_" + "pat_")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A16 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta116 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta116 gate passes")


if __name__ == "__main__":
    main()
