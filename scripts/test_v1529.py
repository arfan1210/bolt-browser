#!/usr/bin/env python3
"""test_v1529.py — the v1.4.37-beta108 gate (THE VOICE-MODEL SETTINGS TRUTH +
STORAGE DIET ROUND). The 201st rung.

(A) version + changelog
(B) P1.1 the phantom search fixed by BUILDING the rows (Advanced)
(C) P1.2-P1.4 the row, the one-active-tier law, the net-loadable default
(D) P1.5 the budget has no dead-end (and never deletes a model)
(E) P3 the honest diet (prefs, no_backup, favicons, the diet line, the gap)
(F) the instrument + the behavioural probes
(G) fences: HANDBACK single beta108 edition, MAINTAINER record, CI label,
    the standing beta105/106/107 laws untouched, the ladder wiring,
    the import keep

Run: python3 scripts/test_v1529.py
"""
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
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


def _slice(text, a, b, n=60000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd_opt("app/build.gradle")
CHANGELOG = rd_opt("CHANGELOG.md")
SI = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd_opt("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
TA = rd_opt("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")   # v1.4.37-beta113 (P2)
VS = rd_opt("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
DW = rd_opt("app/src/main/java/com/bolt/browser/util/DataWipe.java")
DR = rd_opt("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
CG = rd_opt("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
ST = rd_opt("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
FV = rd_opt("app/src/main/java/com/bolt/browser/util/FaviconStore.kt")
TAB = rd_opt("app/src/main/java/com/bolt/browser/core/Tab.java")
VMT = rd_opt("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")
REL = rd_opt("scripts/release.sh")
CI1 = rd_opt(".github/workflows/release.yml")
CI2 = rd_opt("scripts/ci/release.yml")
HB = rd_opt("HANDBACK.md")
MAINT = rd_opt("MAINTAINER.md")
TRAIL = rd_opt("scripts/v1437b108/review_trail.md")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 build.gradle 255 / 1.4.37-beta117")
# v1.4.37-beta112 dated re-point (2026-12-31): the split anchor follows the
# newest entry (the repin law); the beta108 era keyword now sits 11.7k chars
# in (three newer entries ride ahead of it) — the window widens to keep the
# era keyword covered.
# v1.4.37-beta115 ceremony re-point (zai-B, 2027-01-01): the beta115
# entry is 4,567 chars; the PHANTOM SEARCH mention rides at 26,620 — the
# window recalibrates 26000->32000; the LAW (the beta108 entry still
# exists in history right below) is unchanged.
# v1.4.37-beta114 ceremony re-point (zai-B, 2027-01-01): the beta114
# entry is 5,380 chars; the PHANTOM SEARCH mention rides at 22,034 — the
# window recalibrates 20000->26000; the LAW (the beta108 entry still
# exists in history right below) is unchanged.
# v1.4.37-beta113 re-point (zai-B, 2027-01-01): the beta113 entry is
# 4,930 chars; the PHANTOM SEARCH mention rides at 16,651 — the window
# recalibrates 14000->20000; the LAW (the beta108 entry still exists in
# history right below) is unchanged.
# v1.4.37-beta116 ceremony recalibration (zai-B, 2027-01-01): the
# beta116 entry adds ~4.4k at the top — the PHANTOM SEARCH mention
# rides at 32,218 now; the window recalibrates 32000->35000; the LAW
# (the beta108 entry still carries the root cause) is unchanged.
# v1.4.37-beta117 re-point (2027-01-01, zai-2 ceremony): the beta117 entry
# pushed the beta108 root-cause text to 37,870 — the window recalibrates
# 35000 -> 43000; the LAW (the beta108 entry still carries the root cause)
# is unchanged.
need("## [1.4.37-beta117]" in CHANGELOG and "PHANTOM SEARCH" in CHANGELOG.split("## [1.4.37-beta117]")[1][:43000],
     "A2 the CHANGELOG carries the beta108 entry with the root cause")

print("B. P1.1 THE PHANTOM SEARCH FIXED BY BUILDING")
_adv = _slice(SI, "private void buildAdvanced(List<Row> rows) {", "\n    private void ")
_priv = _slice(SI, "private void buildPrivacy(List<Row> rows) {", "\n    private void ")
_row = 'action(R.drawable.ic_mic, "Voice models", null, this::showVoiceModels)'
_bud = 'action(R.drawable.ic_dl_arch, "Storage budget", null, this::showStorageBudget)'
need(_row in _adv and _bud in _adv, "B1 both rows are BUILT in the Advanced list")
need(_row not in _priv and _bud not in _priv, "B2 neither row stays in the Privacy list")
# v1.4.37-beta112 re-point (2026-12-31, zai P3): the entry moved into the
# shared settings index; the sink builds the identical CAT/pick intent.
need(('putExtra(DeepSettingsActivity.CAT, "advanced")' in _slice(SH, '"Voice models", getString(R.string.cat_advanced)', "}))")
     and 'putExtra("pick", "voice_models")' in SH)
     or 'sink.deep("advanced", "voice_models")' in SH,
     "B3 the search entry deep-links the list that holds the row")
need('"settings voice row shown models="' in SI, "B4 the proof line")

print("C. THE ROW + THE ONE-ACTIVE-TIER LAW + THE NET-LOADABLE DEFAULT")
_need = _slice(SI, "void showVoiceModels() {", "private void clearDataDialog() {")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine engines are
# retired — the sheet deletes the ONE model (TinyASR) + Delete all.
need('"Delete all models"' in _need and "TinyAsr.deleteAll(this)" in _need
     and "TinyAsr.delete(this)" in _need,
     "C1 per-model Delete + Delete all")
need('"voice models delete name=TinyASR' in _need
     and '"voice models delete name=all freedBytes="' in _need,   # v1.4.37-beta113 re-point (P2)
     "C2 the delete diag lines")
need('breakdown(this, "afterVoiceDelete"' in _need, "C3 the after-delete breakdown")
need("fun purgeMoonshine(" in TA and "fun migrateLegacyVoicePrefs(" in TA,   # v1.4.37-beta113 re-point (P2): the purge owns the retired store
     "C4 the retired-engine purge + the pref migration")
_dr = _slice(DR, "// v1.4.37-beta108 (P1.3)", "// v1.4.37-beta107 (P3)")
need("TinyAsr.purgeMoonshine(app)" in _dr and '"voice moonshine purge freedBytes="' in _dr,   # v1.4.37-beta113 re-point (P2)
     "C5 the upgrade pass purges the retired engine + names it")
need('b("keepVoiceModels", false)' in TA, "C6 the keep toggle defaults OFF"),   # v1.4.37-beta113 re-point (P2)
_dw = _slice(DW, "// v1.4.37-beta108 (P1.4)", "if (wCache) {")
need("!com.bolt.browser.util.TinyAsr.keepModels(app)" in _dw and '"voice evict shutdown freedBytes="' in _dw,
     "C7 close-Bolt evicts the models unless kept"),   # v1.4.37-beta113 re-point (P2)
need('keep.setText("Keep voice models between sessions")' in _need, "C8 the toggle rides the sheet")
need("TinyAsr.keepModels(a)" in VS and "TinyAsr.totalLabel()" in VS,   # v1.4.37-beta113 re-point (P2)
     "C9 the first-use prompt shows the size + the keep rule (no 'Downloads once')")

print("D. P1.5 THE BUDGET HAS NO DEAD-END")
_bp = _slice(CG, "private fun budgetPass(", "/** the category holding the most bytes")
need('if (big == "voiceModels")' in _bp and 'Ui.snackbar(a, msg, "Review", open)' in _bp
     and 'putExtra("pick", "voice_models")' in _bp,
     "D1 biggest=voiceModels raises a tap-able bar that opens the row")
need("VoiceWasm.deleteModel" not in _bp and "VoiceWasm.deleteModels" not in _bp
     and "VoiceWasm.evictUnusedTiers" not in _bp,
     "D2 the budget path NEVER deletes a voice model")

print("E. P3 THE HONEST DIET")
need("private fun safePrint(" in ST and "sizes.take(5)" in ST and "if (!SAFE_NAME.matches" not in ST,
     "E1 prefsTop: top 5, names sanitized, none skipped")
need('" prefsFiles="' in ST and '" prefsRest="' in ST, "E2 the line carries prefsFiles= + prefsRest=")
need('n == "no_backup" -> "@noBackup"' in ST and '"noBackup", "deDir"' in ST,
     "E3 no_backup is its own class; deDir is a class")
need("createDeviceProtectedStorageContext().dataDir" in ST and "1000-based" in ST,
     "E4 P3.6: the device-protected dir measured + the Android gap stated")
need("const val MAX_BYTES = 1024L * 1024L" in FV and "fun sweepOverBudget(" in FV
     and "FaviconStore.sweepOverBudget(app)" in DW and '"favicons evict freedBytes="' in DW,
     "E5 favicons: 1 MB, the store's own LRU, applied at shutdown")
need('"profile trim kept=" + keptN' in TAB and '" trimmed=" + trimmed' in TAB,
     "E6 the diet logs its summary even when it frees nothing")
need("PROFILE_PREF_NAME" in TAB, "E7 the dangling-prefs sweep accepts prefixed profile prefs names")
_items = _slice(DR, "long freed = 0L;", "StorageTruth.Snap after = ")
need("passwords" not in _items and "bookmarks" not in _items and "History" not in _items
     and "tabs.json" not in _items and "workspaces.json" not in _items,
     "E8 the deep reclaim still never touches the vault, bookmarks, history, sessions")

print("F. THE INSTRUMENT + THE BEHAVIOURAL PROBES")
_p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                    capture_output=True, text=True)
need(_p.returncode == 0, "F1 the beta108 probe is GREEN on this tree")
if _p.returncode != 0:
    print("      " + "\n      ".join((_p.stdout + _p.stderr).strip().split("\n")[-12:]))
for t in ("moonshinePurge_deletesEveryMoonshineFile_includingCorrupted", "legacyVoicePrefs_migrateToTheTinyAsrDefault",   # v1.4.37-beta113 re-point (P2)
          "keepToggle_defaultsOff_andPersists", "faviconBudget_isOneMegabyte_theStoresOwnLruAppliesIt",
          "prefsTop_namesLongAndOddNames_andTheLineCarriesTheRest",
          "danglingPrefsSweep_understandsPrefixedProfileNames"):
    need(t in VMT, "F2 VoiceModelsTest: " + t)

print("G. THE FENCES")
need(HB.startswith("# HANDBACK — v1.4.37-beta119")  # v1.4.37-beta118 re-point (2027-01-02; the stable re-point of 2027-01-01): the live header is the stable edition
     and HB.count("# HANDBACK — v1.4.37") == 1,
     "G1 HANDBACK.md is the ONE beta108 edition (one header)")
need("### (history) the beta107 edition follows" in HB and len(HB.encode("utf8")) > 300000,
     "G2 the edition stack is carried below the marker (%d B)" % len(HB.encode("utf8")))
need("THE BETA108 ROUND RECORD" in MAINT and len(MAINT.encode("utf8")) < 60000,
     "G3 MAINTAINER.md carries the beta108 record under 60,000 B (%d B)" % len(MAINT.encode("utf8")))
need("THE REVIEW TRAIL" in HB and "DOES NOT COMPILE" in TRAIL and "Kept" not in TRAIL,
     "G4 the review trail rides the branch + the HANDBACK names it")
need("moonshine-base" in HB.split("### (history) the beta107 edition follows")[0]
     and "Blood" in HB.split("### (history) the beta107 edition follows")[0],
     "G5 the HANDBACK carries the P2 dossiers (the default-tier truth + the Blood verdict)")
_m = re.search(r"(\d+)/0/0/3; beta119", CI1)
need(_m is not None and "beta108" in CI2, "G6 the CI label carries beta108 on both copies")
if _m:
    # v1.4.37-beta113 re-point (zai-B): the TALLY is 276 — it diverged from
    # the versionCode (260) for the first time this round.
        # v1.4.37-beta119 integration re-point (zai-A): 330 -> 332 (two beta119 laws joined)
    need(_m.group(1) in CI2 and _m.group(1) == "332"
         and CI1.count(_m.group(1) + "/0/0/3") == CI2.count(_m.group(1) + "/0/0/3"),
         "G7 both CI copies carry the same tally 332/0/0/3")
need("python3 scripts/test_v1529.py" in REL and REL.index("test_v1528.py ||") < REL.index("test_v1529.py ||"),
     "G8 the rung is wired after test_v1528")
need(CI1 == CI2, "G9 both CI copies are byte-identical")
_new = ST + FV + TA + _slice(DW, "// v1.4.37-beta108 (P1.4)", "if (wCache) {")   # v1.4.37-beta113 (P2)
need("java.nio.file.Files" not in _new and "String.join(" not in _new and "java.time." not in _new,
     "G10 the import keep holds on the new code (minSdk 24)")

print("H. THE STANDING LAWS UNTOUCHED")
for name in ("instant_load_probe_beta105.py", "instant_load_probe_beta106.py", "instant_load_probe_beta107.py"):
    _q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name)], capture_output=True, text=True)
    need(_q.returncode == 0, "H1 %s is GREEN on this tree" % name)
    if _q.returncode != 0:
        print("      " + "\n      ".join((_q.stdout + _q.stderr).strip().split("\n")[-12:]))

print()
if FAILS:
    print("RED %d — the v1.4.37-beta108 gate fails" % len(FAILS))
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta108 gate passes")
