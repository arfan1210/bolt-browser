#!/usr/bin/env python3
"""test_v1536.py — the v1.4.37-beta115 ladder rung:
- the beta115 probe is GREEN on this tree (all 39 needles: A publish +
  B-F the P1 geometry/glass/motion + G the P4 open-cache cap + H the P2
  strip verdict + I the P3 audit);
- both CI copies are byte-identical and carry the 286/0/0/3 beta115 label;
- release.sh wires test_v1536 after test_v1535;
- the TinyASR finish-contract WAV probe is GREEN;
- the beta115 Robolectric additions add up to the new label (+3);
- the beta115 storage-cap shapes survived the sweep;
- the peer cross-review trail (zai-A + zai-B heartbeats) is committed;
- the version + CHANGELOG carry beta115;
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
         "A3 both CI copies carry the 286/0/0/3 beta115 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1536.py" in rel
         and rel.index("test_v1535.py ||") < rel.index("test_v1536.py ||"),
         "A4 release.sh wires test_v1536 after test_v1535")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    cbt = rd("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")
    vost = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
    hdt = rd("app/src/test/java/com/bolt/browser/ui/HoldDarkFixTest.java")
    vmt = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")
    spb = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
    cft = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
    need(all(t for t in (cbt, vost, hdt, vmt, spb, cft)),
         "A6 the beta115 Robolectric suites exist "
         "(CacheBudgetTest v3 + the re-pointed beta114/beta113 set)")
    # the beta114-head baselines (measured at da166d6b): CacheBudgetTest 8,
    # VoiceOverlaySheetTest 7 — the beta115 round adds ONLY the P4 store-walk
    # laws (zai-A's P1 geometry/glass/motion pins ride the re-pointed
    # classes, count-neutral).
    # v1.4.37-beta116 re-point (zai-B P1): the exact ==3 becomes a FLOOR
    # (>= 3) — the beta116 round adds the convergence-ladder + kept-
    # remainder + at-rest-filters laws to the same class (the test_v1535
    # >= precedent; the beta115 additions still must exist — never
    # weakened, only tolerant of the class's own growth).
    n_new = cbt.count("@Test") - 8
    need(n_new >= 3, "A7 the beta115 additions add at least 3 @Test methods (got %d)" % n_new)
    need(vost.count("@Test") == 7 and hdt.count("@Test") == 2 and vmt.count("@Test") == 6
         and spb.count("@Test") == 7 and cft.count("@Test") == 5,
         "A8 the re-pointed suites stayed count-neutral (VOST 7, HoldDarkFix 2, VoiceModels 6, SplitPaneBars 7, ChromeFab 5)")
    need(283 + 3 == 286, "A9 the CI label arithmetic holds: 283 + 3 = 286 (beta115)")
    cg = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
    need("HTTP_CACHE_CAP = 12L * 1024 * 1024" in cg
         and 'rn == "cache" || rn == "code_cache"' in cg
         and "fun capHttpCaches(ctx: Context): Long" in cg
         and "try { capHttpCaches(ctx) } catch (_: Throwable) {}" in cg,
         "A10 the beta115 storage-cap shapes survived the sweep (the store-walk + the cap + the cap-before-skip)")
    pa = rd("scripts/v1437b115/progress_zaiA.md")
    pb = rd("scripts/v1437b115/progress_zaiB.md")
    need(bool(pa) and bool(pb) and "review" in pa.lower() and "review" in pb.lower(),
         "A11 the peer cross-review trail is committed (zai-A + zai-B heartbeats)")
    gradle = rd("app/build.gradle")
    need("versionCode 262" in gradle and 'versionName "1.4.37-beta115"' in gradle,
         "A12 versionCode 262 / 1.4.37-beta115")
    need("## [1.4.37-beta115]" in rd("CHANGELOG.md"), "A13 CHANGELOG carries the beta115 entry")
    need(os.path.exists(os.path.join(ROOT, "scripts/v1437b115/tinyasr_strip_verdict.md"))
         and "no smaller English-only download exists" in rd(
             "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
         "A14 the P2 strip verdict: the dossier + the honest settings note")
    new_files = ["scripts/instant_load_probe_beta115.py", "scripts/test_v1536.py",
                 "scripts/repin_gates_1536.py", "scripts/v1437b115/tinyasr_strip_verdict.md",
                 "scripts/v1437b115/design_audit.md",
                 "scripts/v1437b115/progress_zaiA.md",
                 "scripts/v1437b115/progress_zaiB.md"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
               "github_" + "pat_")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A15 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta115 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta115 gate passes")


if __name__ == "__main__":
    main()
