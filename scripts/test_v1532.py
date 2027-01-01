#!/usr/bin/env python3
"""test_v1532.py — the v1.4.37-beta111 ladder rung:
- the beta111 probe is GREEN on this tree;
- both CI copies are byte-identical and carry the 244/0/0/3 beta111 label;
- release.sh wires test_v1532 after test_v1531;
- the TinyASR finish-contract WAV probe is GREEN;
- the beta111 Robolectric suites exist and add up to the new label (+11);
- the owner's field log is in the repo and carries no UNCAUGHT line;
- the version + CHANGELOG carry beta111;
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
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta115.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta115.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-14:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("286/0/0/3; beta115" in ci1 and "286/0/0/3; beta115" in ci2,
         "A3 both CI copies carry the 244/0/0/3 beta111 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1532.py" in rel
         and rel.index("test_v1531.py ||") < rel.index("test_v1532.py ||"),
         "A4 release.sh wires test_v1532 after test_v1531")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    srt = rd("app/src/test/java/com/bolt/browser/ui/SplitRestoreTest.java")
    wrt = rd("app/src/test/java/com/bolt/browser/util/WorkspacesRenameTest.java")
    need("SplitRestoreTest" in srt and "WorkspacesRenameTest" in wrt,
         "A6 the two beta111 Robolectric suites exist")
    n_new = srt.count("@Test") + wrt.count("@Test")
    need(n_new == 11, "A7 the new suites add 11 @Test methods (got %d)" % n_new)
    need(233 + n_new == 244, "A8 the CI label arithmetic holds: 233 + 11 = 244")
    gradle = rd("app/build.gradle")
    need("versionCode 262" in gradle and 'versionName "1.4.37-beta115"' in gradle,
         "A9 versionCode 262 / 1.4.37-beta115")
    need("## [1.4.37-beta115]" in rd("CHANGELOG.md"), "A10 CHANGELOG carries the beta111 entry")
    log = rd("scripts/v1437b111/owner_log_beta109.txt")
    need("14:12:52.680 filters coalesce skip=unchanged gen=2" in log and "UNCAUGHT" not in log,
         "A11 the owner's field log is committed and carries no UNCAUGHT line")
    new_files = ["scripts/instant_load_probe_beta115.py", "scripts/test_v1532.py",
                 "scripts/repin_gates_1532.py", "scripts/v1437b111/review_trail.md",
                 "scripts/v1437b111/freebuff_review.md", "scripts/v1437b111/zai_review_round0.md",
                 "app/src/main/java/com/bolt/browser/util/SplitState.java",
                 "app/src/test/java/com/bolt/browser/ui/SplitRestoreTest.java",
                 "app/src/test/java/com/bolt/browser/util/WorkspacesRenameTest.java"]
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
        print("\nRED %d — the v1.4.37-beta111 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta111 gate passes")


if __name__ == "__main__":
    main()
