#!/usr/bin/env python3
"""instant_load_probe_beta119.py — v1.4.37-beta108 (THE VOICE-MODEL SETTINGS
TRUTH + STORAGE DIET ROUND)'s RED->GREEN instrument. Started by Freebuff
(8a70889f, 10 checks); extended by zai to the full law set.

RED exit-1-BY-DESIGN on the pristine beta107 tree (254 / 1.4.37-beta107: the
"Voice models" and "Storage budget" rows were built in buildPrivacy while
their search entries deep-link CAT=advanced — search showed them under
Advanced and the tap opened a list with no such row; both voice tiers were
keepers forever; the budget named biggest=voiceModels and offered nothing;
prefsTop explained 36kb of a 4260kb class and skipped any name over 48
chars; favicons had a 50 MB budget; no keep toggle, no shutdown evict, no
per-model delete; the diet logged nothing when it freed nothing) — GREEN
here. An optional tree path argument runs it against another checkout."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    try:
        with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _slice(text, a, b, n=9000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
FV = rd("app/src/main/java/com/bolt/browser/util/FaviconStore.kt")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
VMT = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")

print("A. the version")
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 versionCode 267 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta108 entry")

print("B. P1.1 THE PHANTOM SEARCH IS FIXED BY BUILDING THE ROWS")
_adv = _slice(SI, "private void buildAdvanced(List<Row> rows) {", "\n    private void ", 60000)
_needle = 'action(R.drawable.ic_mic, "Voice models", null, this::showVoiceModels)'
_needle2 = 'action(R.drawable.ic_dl_arch, "Storage budget", null, this::showStorageBudget)'
_priv = _slice(SI, "private void buildPrivacy(List<Row> rows) {", "\n    private void ", 80000)
need(_needle in _adv, "B1 the Voice models row is BUILT in the Advanced list (the search entry's own category)")
need(_needle2 in _adv, "B2 the Storage budget row is BUILT in the Advanced list too (the same phantom)")
need(_needle not in _priv and _needle2 not in _priv, "B3 neither row stays behind in the Privacy list")
# v1.4.37-beta112 re-point (2026-12-31, zai P3): the Voice models search
# entry moved into the SHARED settings index (SettingsHomeActivity
# .buildIndexFor + the Sink interface — one index, the settings home and
# the quick settings sheet both read it). The deep-link intent is
# IDENTICAL: the entry routes through sink.deep("advanced", "voice_models")
# which builds exactly the CAT=advanced + pick=voice_models intent the
# inline lambda used to build. The pre-beta112 inline form stays accepted.
need(('putExtra(DeepSettingsActivity.CAT, "advanced")' in _slice(SH, '"Voice models", getString(R.string.cat_advanced)', "}))")
     and 'putExtra("pick", "voice_models")' in SH)
     or ('sink.deep("advanced", "voice_models")' in SH
         and 'public interface Sink' in SH),
     "B4 the search entry deep-links CAT=advanced + pick=voice_models (the list that now holds the row)")
need('"settings voice row shown models="' in SI, "B5 the diag: settings voice row shown models=<n> bytes=<kb>")

print("C. P1.2 THE ROW: per-model truth + delete each + delete all")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine engine is
# RETIRED — TinyAsr owns the voice model store (the era law stays: the
# engine names, sizes and deletes its models).
need("fun diskBytes(" in TA and "fun deleteAll(" in TA and "fun isActive(" in TA,
     "C1 the voice engine names, sizes, deletes and ranks the models")
# v1.4.37-beta117 window-widening (2027-01-01, zai-2 P3): the voice models
# sheet grew (the beta117 split line + the two-home row) — the needle texts
# are unchanged; the window just reads far enough to hold them again.
_need = _slice(SI, "void showVoiceModels() {", "private void clearDataDialog() {", 14000)
need('"Delete"' in _need and "TinyAsr.delete(this)" in _need,   # v1.4.37-beta113 re-point (P2): TinyASR-only
     "C2 the sheet lists the model with its own Delete")
need('(tact ? "(active)" : "(unused)")' in _need, "C3 each model says active / unused")
need('"voice models delete name=TinyASR' in _need,   # v1.4.37-beta113 re-point (P2)
     "C4 the diag: voice models delete name=<model> freedBytes=<kb>")
need('"Delete all models"' in _need and "TinyAsr.deleteAll(this)" in _need,
     "C5 Delete all + its diag")
need('breakdown(this, "afterVoiceDelete"' in _need, "C6 a breakdown follows the delete (voiceModels= must drop to match)")

print("D. P1.3 THE ONE-ACTIVE-TIER LAW")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the one-active-tier law
# became THE MOONSHINE PURGE — the owner retired BOTH tiers, so the upgrade
# pass now deletes every moonshine file once + migrates the legacy prefs.
need("fun purgeMoonshine(" in TA and "fun migrateLegacyVoicePrefs(" in TA,
     "D1 the upgrade purge removes the retired engine's files + pins")
_need = _slice(DR, "// v1.4.37-beta108 (P1.3)", "// v1.4.37-beta107 (P3)")
need("TinyAsr.purgeMoonshine(app)" in _need and '"voice moonshine purge freedBytes="' in _need,
     "D2 the upgrade deep-reclaim pass runs the purge + names it")

print("E. P1.4 THE NET-LOADABLE DEFAULT")
need('b("keepVoiceModels", false)' in TA,   # v1.4.37-beta113 re-point (P2): the toggle rides TinyAsr
     "E1 the keep toggle defaults OFF")
_need = _slice(DW, "// v1.4.37-beta108 (P1.4)", "if (wCache) {")
need("!com.bolt.browser.util.TinyAsr.keepModels(app)" in _need and "TinyAsr.deleteAll(app)" in _need
     and '"voice evict shutdown freedBytes="' in _need,   # v1.4.37-beta113 re-point (P2)
     "E2 close-Bolt evicts the models unless the user opted to keep them")
need('keep.setText("Keep voice models between sessions")' in SI and "setKeepModels(this, on)" in SI,
     "E3 the toggle rides the sheet")
need('TinyAsr.keepModels(a)' in VS and "TinyAsr.totalLabel()" in VS,   # v1.4.37-beta113 re-point (P2)
     "E4 the first-use prompt shows the tier size + the keep rule (honest re-download)")

print("F. P1.5 THE BUDGET HAS NO DEAD-END")
need('if (big == "voiceModels")' in CG and "Ui.snackbar(a, msg, \"Review\", open)" in CG
     and 'putExtra("pick", "voice_models")' in CG,
     "F1 biggest=voiceModels raises a TAP-ABLE bar that opens the row")
need('"storage budget notice=voiceModels bytes="' in CG, "F2 the diag: storage budget notice=voiceModels bytes=")
need("VoiceWasm.deleteModel" not in _slice(CG, "private fun budgetPass(", "/** the category holding the most bytes"),
     "F3 the budget path NEVER auto-deletes a model")

print("G. P3 THE HONEST DIET")
need("private fun safePrint(" in ST and "sizes.take(5)" in ST, "G1 prefsTop: top 5, names sanitized")
need("if (!SAFE_NAME.matches" not in ST, "G2 no name is skipped for its shape any more")
need('" prefsFiles="' in ST and '" prefsRest="' in ST, "G3 the line carries the share the list cannot explain")
need('n == "no_backup" -> "@noBackup"' in ST and '"noBackup", "deDir"' in ST,
     "G4 no_backup is its own class")
need("createDeviceProtectedStorageContext().dataDir" in ST and "1000-based" in ST,
     "G5 P3.6: the device-protected dir is measured; the sheet states the Android gap")
need("const val MAX_BYTES = 1024L * 1024L" in FV and "fun sweepOverBudget(" in FV
     and "FaviconStore.sweepOverBudget(app)" in DW and '"favicons evict freedBytes="' in DW,
     "G6 favicons: 1 MB budget in the store's own LRU, applied at shutdown")
need('"profile trim kept=" + keptN' in TAB and '" trimmed=" + trimmed' in TAB,
     "G7 the diet logs its summary even when it frees nothing")
need("PROFILE_PREF_NAME" in TAB, "G8 the dangling-prefs sweep accepts prefixed profile prefs names")

print("H. THE BEHAVIOURAL PROBES")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine probes became
# the PURGE + MIGRATION probes (TinyAsr.purgeMoonshine / migrateLegacyVoicePrefs).
for t in ("moonshinePurge_deletesEveryMoonshineFile_includingCorrupted",
          "legacyVoicePrefs_migrateToTheTinyAsrDefault",
          "keepToggle_defaultsOff_andPersists", "faviconBudget_isOneMegabyte_theStoresOwnLruAppliesIt",
          "prefsTop_namesLongAndOddNames_andTheLineCarriesTheRest",
          "danglingPrefsSweep_understandsPrefixedProfileNames"):
    need(t in VMT, "H1 VoiceModelsTest: " + t)

print()
if FAILS:
    print("RED %d — the beta108 laws are absent (pristine beta107 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta108 probe passes on this tree")
