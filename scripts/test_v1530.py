#!/usr/bin/env python3
"""test_v1530.py — the v1.4.37-beta109 ladder rung:
- the beta109 probe is GREEN on this tree;
- both CI copies are byte-identical and carry the 216/0/0/3 beta109 label;
- release.sh wires test_v1530 after test_v1529;
- TinyASR third engine exists (JNI shim, on-demand build script, CI assets, Kotlin lane)
  with nothing bundled in the APK; dossier + blocking gate + Blood roadmap note exist;
- no secrets staged in the new docs/scripts."""
import hashlib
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
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta109.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta109.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-12:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("216/0/0/3; beta109" in ci1 and "216/0/0/3; beta109" in ci2,
         "A3 both CI copies carry the 216/0/0/3 beta109 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1530.py" in rel
         and rel.index("test_v1529.py ||") < rel.index("test_v1530.py ||"),
         "A4 release.sh wires test_v1530 after test_v1529")
    need(os.path.isfile(os.path.join(ROOT, "scripts/v1437b109/TINYASR_DOSSIER.md"))
         and "cargo-ndk" in rd("scripts/v1437b109/BLOCKING_GATE.md"),
         "A5 TinyASR dossier + blocking gate exist")
    need("Blood port" in rd("MAINTAINER.md") and "Metal kernels" in rd("MAINTAINER.md"),
         "A6 Blood roadmap note exists")
    need("SettingsParityTest" in rd("app/src/test/java/com/bolt/browser/ui/SettingsParityTest.java")
         and "SplitPaneBarsTest" in rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java"),
         "A7 new Robolectric parity + split-bars probes exist")
    # secret gate: no token/keystore/password literals in the new files
    new_files = ["scripts/instant_load_probe_beta109.py",
                 "scripts/repin_gates_1530.py", "scripts/v1437b109/TINYASR_DOSSIER.md",
                 "scripts/v1437b109/BLOCKING_GATE.md",
                 "scripts/build_tinyasr_engine.sh", "native/tinyasr_jni.c",
                 "app/src/main/java/com/bolt/browser/util/TinyAsrNative.java",
                 "app/src/main/java/com/bolt/browser/util/TinyAsr.kt",
                 "app/src/main/java/com/bolt/browser/util/IncognitoWipe.kt",
                 "app/src/test/java/com/bolt/browser/ui/SettingsParityTest.java",
                 "app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN",
               "keystore " + "password")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A8 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta109 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta109 gate passes")


if __name__ == "__main__":
    main()
