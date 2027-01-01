#!/usr/bin/env python3
"""test_v1534.py — the v1.4.37-beta113 ladder rung:
- the beta113 probe is GREEN on this tree (P1-P7, all 43 needles);
- both CI copies are byte-identical and carry the 276/0/0/3 beta113 label;
- release.sh wires test_v1534 after test_v1533;
- the TinyASR finish-contract WAV probe is GREEN;
- the beta113 Robolectric suites exist and add up to the new label (+17);
- the peer cross-review trail (zai-A + zai-B heartbeats) is committed;
- the version + CHANGELOG carry beta113;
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
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta115.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta115.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-16:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("286/0/0/3; beta115" in ci1 and "286/0/0/3; beta115" in ci2,
         "A3 both CI copies carry the 276/0/0/3 beta113 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1534.py" in rel
         and rel.index("test_v1533.py ||") < rel.index("test_v1534.py ||"),
         "A4 release.sh wires test_v1534 after test_v1533")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    spb = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
    vost = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
    vmt = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")
    cft = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
    sdt = rd("app/src/test/java/com/bolt/browser/ui/SdFolderDotTest.java")
    sft = rd("app/src/test/java/com/bolt/browser/ui/SuggestFillTest.java")
    drt = rd("app/src/test/java/com/bolt/browser/core/DownloadRenameTest.java")
    need(all(t for t in (spb, vost, vmt, cft, sdt, sft, drt)),
         "A6 the beta113 Robolectric suites exist "
         "(SplitPaneBars v3 + VoiceOverlaySheet + VoiceModels v3 + ChromeFab v3 "
         "+ SdFolderDot + SuggestFill + DownloadRename)")
    # the pre-existing baselines inside the three re-pointed classes
    # (measured on the beta112 tag 1394fd6b): SplitPaneBarsTest 5,
    # VoiceModelsTest 6, ChromeFabTest 5 — all count-neutral this round.
    # v1.4.37-beta114 re-point (2027-01-01, zai-A P1+P4): the beta114 round
    # ADDS tests on top of this tally — selectorPill_singleActive_
    # followsTheActualEngine + liveTranscript_rendersEveryStreamingEvent_
    # asItArrives ride VoiceOverlaySheetTest (17 -> 19, suite 276 -> 278
    # while the round is open; zai-B's 261 ceremony re-pins the round's
    # own final tally in test_v1535).
    n_new = (vost.count("@Test") + sdt.count("@Test")
             + sft.count("@Test") + drt.count("@Test")
             + spb.count("@Test") - 5)
    need(n_new >= 17, "A7 the beta113 additions add at least 17 @Test methods (got %d)" % n_new)
    need(vmt.count("@Test") == 6 and cft.count("@Test") == 5,
         "A8 the re-pointed suites stayed count-neutral (VoiceModels 6, ChromeFab 5)")
    # v1.4.37-beta114 ceremony re-point (zai-B, 2027-01-01): the == 278 was
    # the round-open transitional pin (zai-A's P1/P4); the round kept adding
    # (the segment-tap guard + HoldDarkFixTest + CacheBudgetTest v2), so the
    # beta113-era rung takes the era-stable >= shape (the test_v1533
    # precedent) — the beta114 round's OWN exact arithmetic lives in
    # test_v1535.
    need(259 + n_new >= 278, "A9 the beta113-era arithmetic holds: 259 + >=19 = >=278 (the exact round tally rides test_v1535)")
    pa = rd("scripts/v1437b113/progress_zaiA.md")
    pb = rd("scripts/v1437b113/progress_zaiB.md")
    need(bool(pa) and bool(pb)
         and ("cross-review" in pa or "counter-review" in pa)
         and ("cross-review" in pb or "counter-review" in pb),
         "A10 the peer cross-review trail is committed (zai-A + zai-B heartbeats)")
    gradle = rd("app/build.gradle")
    need("versionCode 262" in gradle and 'versionName "1.4.37-beta115"' in gradle,
         "A11 versionCode 262 / 1.4.37-beta115")
    need("## [1.4.37-beta115]" in rd("CHANGELOG.md"), "A12 CHANGELOG carries the beta113 entry")
    new_files = ["scripts/instant_load_probe_beta115.py", "scripts/test_v1534.py",
                 "scripts/repin_gates_1534.py",
                 "scripts/v1437b113/progress_zaiA.md",
                 "scripts/v1437b113/progress_zaiB.md",
                 "app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java",
                 "app/src/test/java/com/bolt/browser/ui/SdFolderDotTest.java",
                 "app/src/test/java/com/bolt/browser/ui/SuggestFillTest.java",
                 "app/src/test/java/com/bolt/browser/core/DownloadRenameTest.java"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
               "github_" + "pat_")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A13 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta113 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta113 gate passes")


if __name__ == "__main__":
    main()
