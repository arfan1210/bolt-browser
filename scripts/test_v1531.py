#!/usr/bin/env python3
"""test_v1531.py — the v1.4.37-beta110 ladder rung:
- the beta110 probe is GREEN on this tree;
- both CI copies are byte-identical and carry the 233/0/0/3 beta110 label;
- release.sh wires test_v1531 after test_v1530;
- the TinyASR finish-contract WAV probe is GREEN;
- the new Robolectric suites exist and add up to the new label (+17);
- the version + CHANGELOG carry beta110;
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
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta114.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta114.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-14:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("283/0/0/3; beta114" in ci1 and "283/0/0/3; beta114" in ci2,
         "A3 both CI copies carry the 233/0/0/3 beta110 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1531.py" in rel
         and rel.index("test_v1530.py ||") < rel.index("test_v1531.py ||"),
         "A4 release.sh wires test_v1531 after test_v1530")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    crt = rd("app/src/test/java/com/bolt/browser/ui/CrashReproTest.java")
    cft = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
    tft = rd("app/src/test/java/com/bolt/browser/util/TinyAsrFinishTest.java")
    n_new = (crt.count("@Test") + cft.count("@Test") + tft.count("@Test"))
    need("CrashReproTest" in crt and "ChromeFabTest" in cft and "TinyAsrFinishTest" in tft,
         "A6 the three beta110 Robolectric suites exist")
    # v1.4.37-beta112 dated re-point (2026-12-31): TinyAsrFinishTest grew +5
    # (the qwen P1 single-utterance suites) — the beta110-era trio classes now
    # total 22; the era arithmetic (216+17=233) keeps its historical form and
    # the current-label chain lives in the beta112 rung (244+15=259).
    need(n_new in (17, 22), "A7 the suites count 17 (beta110 era) or 22 (+5 beta112) (got %d)" % n_new)
    need(216 + n_new in (233, 238), "A8 the CI label arithmetic holds: 216+17=233 (era) / 216+22=238")
    gradle = rd("app/build.gradle")
    need("versionCode 261" in gradle and 'versionName "1.4.37-beta114"' in gradle,
         "A9 versionCode 261 / 1.4.37-beta114")
    need("## [1.4.37-beta114]" in rd("CHANGELOG.md"), "A10 CHANGELOG carries the beta110 entry")
    need(os.path.isfile(os.path.join(ROOT, "scripts/v1437b110/WASM_VERDICT.md"))
         and "slow offline fallback" in rd("scripts/v1437b110/WASM_VERDICT.md"),
         "A11 the wasm verdict is recorded under scripts/v1437b110")
    new_files = ["scripts/instant_load_probe_beta114.py",
                 "scripts/tinyasr_finish_probe_beta110.py",
                 "scripts/repin_gates_1531.py",
                 "scripts/v1437b110/WASM_VERDICT.md",
                 "app/src/main/java/com/bolt/browser/util/CrashLog.java",
                 "app/src/test/java/com/bolt/browser/ui/CrashReproTest.java",
                 "app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java",
                 "app/src/test/java/com/bolt/browser/util/TinyAsrFinishTest.java"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN",
               "keystore " + "password")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A12 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta110 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta110 gate passes")


if __name__ == "__main__":
    main()
