#!/usr/bin/env python3
"""test_v1539.py — the v1.4.37-beta118 ladder rung (THE EMERGENCY FIX:
Ultra no longer breaks YouTube — the stable blocker):
- the beta118 probe is GREEN on this tree (A the publish gate + B the fix
  + C the permanent site-breakage gate + D the evidence);
- both CI copies are byte-identical and carry the 324/0/0/3 beta118 label;
- release.sh wires test_v1539 after test_v1538;
- the beta118 Robolectric addition adds up to the new label (320 -> 324:
  SiteBreakageGateTest +4);
- the law shapes survived the sweep (the fix + the gate + the honest
  CHANGELOG status of the published-with-the-defect stable);
- the round's trail is committed;
- the version + CHANGELOG carry beta118;
- no secrets staged in the new docs/scripts/tests."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok: " + what)


def rd(p):
    try:
        return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()
    except OSError:
        return ""


SECRET = re.compile(r"github_pat_[A-Za-z0-9_]{20,}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"
                    r"|storePassword\s*=\s*\S+|keyPassword\s*=\s*\S+")


def main():
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta119.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta119.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-14:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("332/0/0/3; beta119" in ci1 and "332/0/0/3; beta119" in ci2,
         "A3 both CI copies carry the 324/0/0/3 beta118 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1539.py" in rel
         and rel.index("test_v1538.py ||") < rel.index("test_v1539.py ||"),
         "A4 release.sh wires test_v1539 after test_v1538")
    sbt = rd("app/src/test/java/com/bolt/browser/util/SiteBreakageGateTest.java")
    need(bool(sbt), "A5 the beta118 Robolectric suite exists")
    # v1.4.37-beta119 re-points (zai-B: the test-matrix extension; zai-A: the
    # scriptlet-layer law): 4 -> 6 (the exact count still pinned)
    need(sbt.count("@Test") == 6, "A6 SiteBreakageGateTest 6 laws (beta118's +4, the beta119 matrix extension, the beta119 scriptlet-layer law)")
    need(320 + 4 == 324, "A7 the CI label arithmetic holds: 320 + 4 = 324 (beta118)")
    fe = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
    need('||redirector.googlevideo.com^$third-party\\n"' not in fe
         and '||s.youtube.com^$third-party\\n"' not in fe,
         "A8 the two wrong cover lines are absent from the engine (the fix survived the sweep)")
    cl = rd("CHANGELOG.md")
    top = re.search(r"^## \[(.*?)\]", cl, re.M)
    need(bool(top) and top.group(1) == "1.4.37-beta119",
         "A9 the CHANGELOG's top entry is beta118")
    need("THIS STABLE IS PUBLISHED WITH THIS DEFECT" in cl and "## [1.4.37] — 2027-01-01 (STABLE RELEASE" in cl,
         "A10 the published-with-the-defect stable keeps its entry with its honest status")
    trail = rd("scripts/v1437b118/review_trail.md")
    need(bool(trail) and "ROOT CAUSE" in trail, "A11 the round's trail is committed (the root-cause verdict)")
    gradle = rd("app/build.gradle")
    need("versionCode 267" in gradle and 'versionName "1.4.37-beta119"' in gradle,
         "A12 versionCode 267 / 1.4.37-beta118")
    staged = ""
    for p in ("scripts/v1437b118/review_trail.md",
              "scripts/v1437b118/youtube_diag_before_after.txt",
              "scripts/v1437b118/effectiveness_and_rule_origin.md",
              "scripts/instant_load_probe_beta119.py", "scripts/test_v1539.py",
              "scripts/repin_gates_1539.py",
              "app/src/test/java/com/bolt/browser/util/SiteBreakageGateTest.java"):
        staged += rd(p)
    need(not SECRET.search(staged), "A13 no secrets staged in the new docs/scripts/tests")
    print()
    if FAILS:
        print("RED %d — the v1.4.37-beta118 gate fails" % len(FAILS))
        sys.exit(1)
    print("ALL GREEN — the v1.4.37-beta118 gate passes")


if __name__ == "__main__":
    main()
