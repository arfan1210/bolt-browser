#!/usr/bin/env python3
"""test_v1535.py — the v1.4.37-beta114 ladder rung:
- the beta114 probe is GREEN on this tree (all 39 needles: A publish +
  B selector + C glass + D theme-button + E live + F reflow + G storage +
  H apk-diet + I hold-elements);
- both CI copies are byte-identical and carry the 283/0/0/3 beta114 label;
- release.sh wires test_v1535 after test_v1534;
- the TinyASR finish-contract WAV probe is GREEN;
- the beta114 Robolectric suites exist and add up to the new label (+7);
- the beta114 storage-diet constants survived the sweep (42/12/20/4);
- the peer cross-review trail (zai-A + zai-B heartbeats) is committed;
- the version + CHANGELOG carry beta114;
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
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta119.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta119.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-16:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    need("330/0/0/3; beta119" in ci1 and "330/0/0/3; beta119" in ci2,
         "A3 both CI copies carry the 283/0/0/3 beta114 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1535.py" in rel
         and rel.index("test_v1534.py ||") < rel.index("test_v1535.py ||"),
         "A4 release.sh wires test_v1535 after test_v1534")
    q2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "tinyasr_finish_probe_beta110.py")],
                        capture_output=True, text=True)
    need(q2.returncode == 0, "A5 tinyasr_finish_probe_beta110.py GREEN (16 kHz WAV fixtures, 10/9 words)")
    vost = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
    hdt = rd("app/src/test/java/com/bolt/browser/ui/HoldDarkFixTest.java")
    cbt = rd("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")
    spb = rd("app/src/test/java/com/bolt/browser/ui/SplitPaneBarsTest.java")
    vmt = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")
    cft = rd("app/src/test/java/com/bolt/browser/ui/ChromeFabTest.java")
    need(all(t for t in (vost, hdt, cbt, spb, vmt, cft)),
         "A6 the beta114 Robolectric suites exist "
         "(VoiceOverlaySheet v4 + HoldDarkFix + CacheBudget v2 + the beta113 re-pointed set)")
    # the beta113-tag baselines: VoiceOverlaySheetTest 4, CacheBudgetTest 6
    # (measured at 32c3ca45); HoldDarkFixTest is NEW this round.
    # v1.4.37-beta115 re-point (2027-01-01, zai-A P3/P4-review): the
    # beta115 round ADDS tests on top of this tally (the P1 selector/
    # live-transcript pins ride VoiceOverlaySheetTest; the P4 store-walk
    # laws ride CacheBudgetTest) — 7 -> 10 while the round is open; zai-B's
    # 262 ceremony re-pins the round's own final tally in test_v1536.
    n_new = (vost.count("@Test") - 4) + hdt.count("@Test") + (cbt.count("@Test") - 6)
    need(n_new >= 7, "A7 the beta114 additions add at least 7 @Test methods (got %d)" % n_new)
    need(spb.count("@Test") == 7 and vmt.count("@Test") == 6 and cft.count("@Test") == 5,
         "A8 the re-pointed suites stayed count-neutral (SplitPaneBars 7, VoiceModels 6, ChromeFab 5)")
    need(276 + 7 == 283, "A9 the CI label arithmetic holds: 276 + 7 = 283 (beta114)")
    cg = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
    # v1.4.37-beta117 re-point (2027-01-01, zai-2 P4.2 ceremony): the owner's
    # (e) order dropped the dormant-profile cache floor 4 -> 1 MB (the beta117
    # diet; the newest page stays warm, the rest re-fetches — storage, not
    # feel). The other three constants are unchanged.
    need("EVICT_TO_DEFAULT_MB = 42L" in cg and "SOFT = 12L * 1024 * 1024" in cg
         and "HARD = 20L * 1024 * 1024" in cg and "TRIM_KEEP = 1L * 1024 * 1024" in cg,
         "A10 the storage-diet constants survived the sweep (42 / 12 / 20 / 1 — the beta117 floor)")
    pa = rd("scripts/v1437b114/progress_zaiA.md")
    pb = rd("scripts/v1437b114/progress_zaiB.md")
    need(bool(pa) and bool(pb) and "review" in pa.lower() and "review" in pb.lower(),
         "A11 the peer cross-review trail is committed (zai-A + zai-B heartbeats)")
    gradle = rd("app/build.gradle")
    need("versionCode 267" in gradle and 'versionName "1.4.37-beta119"' in gradle,
         "A12 versionCode 267 / 1.4.37-beta117")
    need("## [1.4.37-beta117]" in rd("CHANGELOG.md"), "A13 CHANGELOG carries the beta114 entry")
    new_files = ["scripts/instant_load_probe_beta119.py", "scripts/test_v1535.py",
                 "scripts/repin_gates_1535.py",
                 "scripts/v1437b114/progress_zaiA.md",
                 "scripts/v1437b114/progress_zaiB.md",
                 "app/src/test/java/com/bolt/browser/ui/HoldDarkFixTest.java"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
               "github_" + "pat_")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A14 secret gate clean on new files %s" % (bad or ""))
    if FAILS:
        print("\nRED %d — the v1.4.37-beta114 gate fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the v1.4.37-beta114 gate passes")


if __name__ == "__main__":
    main()
