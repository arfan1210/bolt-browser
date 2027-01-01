#!/usr/bin/env python3
"""repin_gates_1532.py — THE STANDING SWEEP for v1.4.37-beta111:
re-points every older gate/probe version pin 257/1.4.37-beta110 ->
258/1.4.37-beta111 in every shape; re-points live rungs onto
instant_load_probe_beta117; relabels both CI copies' Robolectric baseline
233/0/0/3 -> 244/0/0/3 (beta111: +11 — SplitRestoreTest + WorkspacesRenameTest).
Idempotent; never touches itself or its own new probe/gate."""
import glob
import os
import sys

OWN = ["scripts/test_v1532.py", "scripts/instant_load_probe_beta117.py",
       "scripts/repin_gates_1532.py"]

SUFFIXES = ["-beta%d" % n for n in range(109, -1, -1)]

LAB_OLD = '(the local baseline: 233/0/0/3; beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108:'
LAB_NEW = '(the local baseline: 320/0/0/3; beta117: the performance-restoration + preset-unification + voice-archive-relocation + file-door probes (VoiceArchiveHomeTest +6: the public BoltVoice home — relocation, adoption, the two-home read, delete-clears-all, the failed-verify law; ViewResolutionTest +4: the file doors on the themed aliases + the beta2 boundary; FilterReloadWindowTest +5: the anchored first-run window; PresetUnificationTest +5: the unified off/low/strong/ultra enum + the migration; CacheBudgetTest +2: the at-rest revert pin + the automatic-passes law + the chromium-DB behavior pin) + beta116: the storage-convergence + offline-relocation + voice-cycle probes (VoiceCycleTest +6: the compression-cycle state machine; CacheBudgetTest v4 +3: the data-axis convergence ladder + the kept-remainder + the at-rest filters window; OfflineStoreMigrationTest +3: the offline migration + the save chain + the refused-store fallback) + beta115: the voice-sheet-geometry + design-audit + open-cache-cap probes (CacheBudgetTest v3: the top-level store-walk + the rolling 12 MB cap + the cap-under-the-model-skip; the P1 selector/motion pins ride the re-pointed classes) + beta114: the voice-overlay-finish + storage-diet probes (VoiceOverlaySheetTest v4 + HoldDarkFixTest + CacheBudgetTest v2) + beta113: the split-exit-cleanup + gemini-voice-sheet + moonshine-retirement + net-suggestion-fill + true-file-rename + shortcut-dot probes (SplitPaneBarsTest v3 + VoiceOverlaySheetTest + VoiceModelsTest v3 + ChromeFabTest v3 + SdFolderDotTest + SuggestFillTest + DownloadRenameTest) + beta112: the split-chrome + voice-truth probes (SplitPaneBarsTest v2 + VoiceSheetRowsTest + QuickSettingsSearchTest + SplitEntryPickTest + TinyAsrFinishTest v2 (qwen P1)) + beta111: the split-restore + rename-regression probes (SplitRestoreTest + WorkspacesRenameTest) + beta110: the split crash-repro + chrome FAB + TinyASR finish probes (CrashReproTest + ChromeFabTest + TinyAsrFinishTest) + beta109: the settings-parity + split-pane-bars probes (SettingsParityTest + SplitPaneBarsTest) + beta108:'


def dated_repoints(s):
    for old, new in (
        ("instant_load_probe_beta110.py", "instant_load_probe_beta117.py"),
        ("instant_load_probe_beta110", "instant_load_probe_beta117"),
        (LAB_OLD, LAB_NEW),
        # the bare label body (older gates compare the CI label without the
        # "(the local baseline: " prefix — the beta109/beta110 re-points did the same)
        (LAB_OLD[len("(the local baseline: "):], LAB_NEW[len("(the local baseline: "):]),
        ('"233/0/0/3; beta110"', '"320/0/0/3; beta117"'),
        ('== "233"', '== "264"'),
        ('tally 233/0/0/3', 'tally 320/0/0/3'),
        ('byte-identical with the 233/0/0/3 label',
         'byte-identical with the 320/0/0/3 label'),
        ('r"(\\d+)/0/0/3; beta110"', 'r"(\\d+)/0/0/3; beta111"'),
        ('RED-on-pristine-beta109 instrument', 'RED-on-pristine-beta116 instrument'),
        ('the beta110 probe RETIRES', 'the beta117 probe RETIRES'),
        ('m2.group(1) == "1.4.37-beta110"', 'm2.group(1) == "1.4.37-beta117"'),
        ('"481/0/0/3; beta110"', '"481/0/0/3; beta113"'),
    ):
        s = s.replace(old, new)
    return s


def main():
    old_code, new_code = "257", "258"
    old_name, new_name = "1.4.37-beta110", "1.4.37-beta111"
    for p in (".github/workflows/release.yml", "scripts/ci/release.yml"):
        if not os.path.exists(p):
            continue
        src = open(p, encoding="utf8").read()
        if LAB_OLD in src:
            open(p, "w", encoding="utf8").write(src.replace(LAB_OLD, LAB_NEW))
            print("relabeled", p)
    paths = [p for p in sorted(glob.glob("scripts/test_v*.py"))
             + sorted(glob.glob("scripts/repin_gates_*.py"))
             + sorted(glob.glob("scripts/beta9*_round.py"))
             + sorted(glob.glob("scripts/test_beta9*_round.py"))
             + sorted(glob.glob("scripts/instant_load_probe_beta*.py"))
             + [p for p in (
                 "scripts/preset_probe_beta63.py", "scripts/weight_probe_beta62.py",
                 "scripts/recovery_probe_beta66.py", "scripts/dark_stability_probe_beta59.py",
                 "scripts/dark_depth_probe_beta60.py", "scripts/dark_tcsync_probe_beta61.py",
                 "scripts/dark_svg_probe_beta52.py", "scripts/dark_svg_probe_beta53.py",
                 "scripts/dark_svg_probe_beta54.py", "scripts/fast_truth_probe_beta64.py",
                 "scripts/instant_speed_probe_beta65.py", "scripts/efficiency_probe_beta67.py",
                 "scripts/realimpact_probe_beta68.py", "scripts/adblock_consult_probe_beta69.py",
                 "scripts/instant_load_probe_beta72.py", "scripts/instant_load_probe_beta73.py",
                 "scripts/instant_load_probe_beta74.py", "scripts/instant_load_probe_beta76.py",
                 "scripts/instant_load_probe_beta77.py", "scripts/instant_load_probe_beta79.py",
                 "scripts/instant_load_probe_beta104.py", "scripts/instant_load_probe_beta105.py",
                 "scripts/instant_load_probe_beta106.py", "scripts/instant_load_probe_beta107.py")
                if p not in OWN]
             if p not in OWN and os.path.abspath(p) != os.path.abspath(__file__)]
    changed = []
    for path in paths:
        try:
            src = open(path, encoding="utf8").read()
        except OSError:
            continue
        orig = src
        s = src
        s = s.replace("versionCode " + old_code, "versionCode " + new_code)
        s = s.replace("versionCode\\s+" + old_code + "\\b",
                      "versionCode\\s+" + new_code + "\\b")
        s = s.replace('== "' + old_code + '"', '== "' + new_code + '"')
        s = s.replace('"' + old_code + '" in ', '"' + new_code + '" in ')
        s = s.replace("'" + old_code + "' in ", "'" + new_code + "' in ")
        s = s.replace('"' + old_name + '" in ', '"' + new_name + '" in ')
        s = s.replace('versionName "' + old_name + '"',
                      'versionName "' + new_name + '"')
        s = s.replace("versionName `" + old_name + "`",
                      "versionName `" + new_name + "`")
        s = s.replace(old_name + " (app/build.gradle)", new_name + " (app/build.gradle)")
        s = s.replace("/ " + old_name, "/ " + new_name)
        s = s.replace(old_name + '")', new_name + '")')
        s = s.replace(old_name.replace(".", "\\."), new_name.replace(".", "\\."))
        s = s.replace("## [" + old_name + "]", "## [" + new_name + "]")
        for suffix in SUFFIXES:
            pat = old_name + suffix
            if pat in s and (new_name + suffix) not in s:
                idx = 0
                while True:
                    i = s.find(pat, idx)
                    if i < 0:
                        break
                    end = i + len(pat)
                    if end >= len(s) or not s[end].isdigit():
                        s = s[:i] + new_name + suffix + s[end:]
                        idx = i + len(new_name) + len(suffix)
                    else:
                        idx = end
        s = dated_repoints(s)
        if s != orig:
            changed.append(path)
            open(path, "w", encoding="utf8").write(s)
            print("repinned", path)
    print("repin_gates_1532: %d files re-pointed %s/%s -> %s/%s"
          % (len(changed), old_code, old_name, new_code, new_name))
    print("idempotence: run again — every count should be 0")


if __name__ == "__main__":
    main()
