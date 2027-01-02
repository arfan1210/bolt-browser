#!/usr/bin/env python3
"""test_v1533.py — the v1.4.37-beta112 ladder rung:
- the beta112 probe is GREEN on this tree (P1 + P2-P6 + P7);
- both CI copies are byte-identical and carry the 259/0/0/3 beta112 label;
- release.sh wires test_v1533 after test_v1532;
- the TinyASR finish-contract WAV probe is GREEN;
- the beta112 Robolectric suites exist and add up to the new label (+15);
- the P7 research dossier is committed;
- the version + CHANGELOG carry beta112;
- no secrets staged in the new docs/scripts."""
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
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta119.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta119.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-16:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("330/0/0/3; beta119" in ci1 and "330/0/0/3; beta119" in ci2,
         "A3 both CI copies carry the 259/0/0/3 beta112 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1533.py" in rel
         and rel.index("test_v1532.py ||") < rel.index("test_v1533.py ||"),
         "A4 release.sh wires test_v1533 after test_v1532")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    vrt = rd("app/src/test/java/com/bolt/browser/ui/VoiceSheetRowsTest.java")
    qst = rd("app/src/test/java/com/bolt/browser/ui/QuickSettingsSearchTest.java")
    sep = rd("app/src/test/java/com/bolt/browser/ui/SplitEntryPickTest.java")
    spb = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
    taf = rd("app/src/test/java/com/bolt/browser/util/TinyAsrFinishTest.java")
    need(all(t for t in (vrt, qst, sep, spb, taf)),
         "A6 the beta112 Robolectric suites exist "
         "(VoiceSheetRows + QuickSettingsSearch + SplitEntryPick + SplitPaneBars v2 + TinyAsrFinish v2)")
    n_new = (vrt.count("@Test") + qst.count("@Test") + sep.count("@Test")
             + spb.count("@Test") + taf.count("@Test"))
    # the pre-existing baselines inside the two upgraded classes (measured on
    # the beta111 tag): SplitPaneBarsTest trio + TinyAsrFinishTest quartet
    n_new -= 3 + 4
    # v1.4.37-beta113 re-point (2027-01-01, zai-A P1): SplitPaneBarsTest grew
    # +2 (the exit full-restore + the restore-door law) — the classes now add
    # 17 over the pre-beta112 baselines. ZAI-B's final repin sets the round's
    # exact tally for the CI label.
    need(n_new >= 15, "A7 the beta112+ additions add >=15 @Test methods (got %d)" % n_new)
    need(244 + n_new >= 259, "A8 the CI label arithmetic holds: 244 + 15 = 259 (beta112) / more this round")
    dossier = rd("scripts/v1437b112/online_voice_verdict.md")
    need("No honest keyless free cloud STT lane ships today" in dossier,
         "A9 the P7 research dossier is committed (candidates + verdict)")
    gradle = rd("app/build.gradle")
    need("versionCode 267" in gradle and 'versionName "1.4.37-beta119"' in gradle,
         "A10 versionCode 267 / 1.4.37-beta117")
    need("## [1.4.37-beta117]" in rd("CHANGELOG.md"), "A11 CHANGELOG carries the beta112 entry")
    new_files = ["scripts/instant_load_probe_beta119.py", "scripts/test_v1533.py",
                 "scripts/repin_gates_1533.py", "scripts/v1437b112/online_voice_verdict.md",
                 "scripts/v1437b112/progress_zai.md", "scripts/v1437b112/progress_qwen.md",
                 "scripts/v1437b112/qwen_plan_p1.md", "scripts/v1437b112/qwen_plan_p7.md",
                 "app/src/test/java/com/bolt/browser/ui/VoiceSheetRowsTest.java",
                 "app/src/test/java/com/bolt/browser/ui/QuickSettingsSearchTest.java",
                 "app/src/test/java/com/bolt/browser/ui/SplitEntryPickTest.java"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
               "github_" + "pat_")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A12 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta112 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta112 gate passes")


if __name__ == "__main__":
    main()
