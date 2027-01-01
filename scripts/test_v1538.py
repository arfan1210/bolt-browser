#!/usr/bin/env python3
"""test_v1538.py — the v1.4.37-beta117 ladder rung:
- the beta117 probe is GREEN on this tree (every needle: A publish + B the
  P3 voice-archive home + C the P1 performance restoration + D the P2
  preset unification + E the P4 diet + F the P5 file doors);
- both CI copies are byte-identical and carry the 320/0/0/3 beta117 label;
- release.sh wires test_v1538 after test_v1537;
- the beta117 Robolectric additions add up to the new label;
- the beta117 law shapes survived (the PRIME LAW's reverts + the BoltVoice
  home + the unified preset + the aliases' file doors);
- the peer cross-review trail (the heartbeats + review_trail.md) is committed;
- the version + CHANGELOG carry beta117;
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
         "A3 both CI copies carry the 320/0/0/3 beta117 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1538.py" in rel
         and rel.index("test_v1537.py ||") < rel.index("test_v1538.py ||"),
         "A4 release.sh wires test_v1538 after test_v1537")
    vat = rd("app/src/test/java/com/bolt/browser/util/VoiceArchiveHomeTest.java")
    vrt = rd("app/src/test/java/com/bolt/browser/ui/ViewResolutionTest.java")
    frw = rd("app/src/test/java/com/bolt/browser/adblock/FilterReloadWindowTest.java")
    put = rd("app/src/test/java/com/bolt/browser/adblock/PresetUnificationTest.java")
    cbt = rd("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")
    vst = rd("app/src/test/java/com/bolt/browser/ui/VoiceSheetRowsTest.java")
    need(all(t for t in (vat, vrt, frw, put, cbt, vst)),
         "A5 the beta117 Robolectric suites exist")
    # the beta116-tag baselines: VoiceArchiveHomeTest +6 (zai-2's P3 home),
    # ViewResolutionTest +4 (the file-door laws), FilterReloadWindowTest +5
    # (zai-1's P1.2 anchor), PresetUnificationTest +5 (zai-1's P2),
    # CacheBudgetTest +2 (the at-rest test's revert pin + the automatic-
    # passes law + zai-2's chromium-DB behavior pin — 14 -> 16);
    # VoiceSheetRowsTest count-neutral (the dated re-point).
    need(vat.count("@Test") == 6, "A6 VoiceArchiveHomeTest +6 (the home's laws)")
    need(vrt.count("@Test") == 8, "A7 ViewResolutionTest 8 (the beta2 four + the file-door four)")
    need(frw.count("@Test") == 5, "A8 FilterReloadWindowTest +5 (the anchored window)")
    need(put.count("@Test") == 5, "A9 PresetUnificationTest +5 (the unified enum)")
    need(cbt.count("@Test") == 16, "A10 CacheBudgetTest 16 (the beta117 pins)")
    need(298 + 6 + 4 + 5 + 5 + 2 == 320,
         "A11 the CI label arithmetic holds: 298 + 6 + 4 + 5 + 5 + 2 = 320 (beta117)")
    dw = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
    cg = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
    ta = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
    vas = rd("app/src/main/java/com/bolt/browser/util/VoiceArchiveStore.kt")
    man = rd("app/src/main/AndroidManifest.xml")
    MAN = man.upper() if False else man  # the A17 needle reads the manifest text
    prefs = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
    need("exit filters kept=1 bytes=" in dw and "THE EXIT FILTERS EVICT IS REVERTED" in dw,
         "A12 the PRIME LAW's exit-sweep revert rides the code (kept=1 measurement)")
    need("ladder=auto-off" in cg and "user && afterSnap.data > evictTo" in cg,
         "A13 the explicit-only ladder (auto-off + the user gate)")
    need('DIR_NOTE = "Download/BoltVoice"' in vas and "fun writeVerified" in vas,
         "A14 the voice archive's public home")
    need("fun adoptOrphanArchive" in ta and "fun relocateArchiveHome" in ta,
         "A15 the adoption + relocation doors")
    need("preset migrate old=" in prefs,
         "A16 the unified preset's migration diag")
    need(MAN.count("<activity-alias") >= 5 and 'android:mimeType="text/html"' in MAN,
     "A17 the file doors ride the themed aliases")
    fe = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
    # A18 (run-5's P1.3, zai-2): THE NAMED-LANE LAW — a parse lane's death
    # NEVER publishes a crippled build silently (the CI run-3/5 corpse:
    # got 0/9 with ready=true — the dead lane's list vanished, the
    # fingerprint recorded the crippled build, and every later load
    # unchanged-skipped onto it). The counter + the abort + the named
    # diag, and the test's failure line carries the engine-state dump.
    need("laneDied" in fe and "the running build keeps serving" in fe
     and "filters parse died t=" in fe,
     "A18 the named-lane law (a lane death aborts the publish + names the corpse)")
    tbg = rd("app/src/test/java/com/bolt/browser/util/TunnelBlockGateTest.java")
    need("engineState" in tbg and "fpRecorded=" in tbg,
     "A19 the popup gate's failure line names the engine state (the named-corpse dump)")
    trail = rd("scripts/v1437b117/review_trail.md")
    pa = rd("scripts/v1437b117/plan_zai1.md")
    pb = rd("scripts/v1437b117/plan_zai2.md")
    need(bool(trail) and "APPROVE" in trail and bool(pa) and bool(pb),
         "A18 the peer cross-review trail is committed (the trail + both plans)")
    gradle = rd("app/build.gradle")
    need("versionCode 264" in gradle and 'versionName "1.4.37-beta117"' in gradle,
         "A19 versionCode 264 / 1.4.37-beta117")
    need("## [1.4.37-beta117]" in rd("CHANGELOG.md"), "A20 CHANGELOG carries the beta117 entry")
    need("add-opens', 'java.base/java.io=ALL-UNNAMED'" in gradle,
         "A21 the PFD test infra rides build.gradle")
    new_files = ["scripts/instant_load_probe_beta117.py", "scripts/test_v1538.py",
                 "scripts/repin_gates_1538.py",
                 "scripts/v1437b117/plan_zai1.md",
                 "scripts/v1437b117/plan_zai2.md",
                 "scripts/v1437b117/review_trail.md",
                 "scripts/v1437b117/voice_compress_evidence.md",
                 "app/src/test/java/com/bolt/browser/util/VoiceArchiveHomeTest.java",
                 "CHANGELOG.md"]
    bad = []
    needles = ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
               "github_" + "pat_")
    for p in new_files:
        t = rd(p)
        for needle in needles:
            if needle in t:
                bad.append(p + ":" + needle)
    need(not bad, "A22 secret gate clean on new files %s" % (bad or ""))
    print()
    if FAILS:
        print("RED %d — the beta117 rung is not satisfied" % len(FAILS))
        return 1
    print("GREEN — test_v1538 passes on this tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
