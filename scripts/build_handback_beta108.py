#!/usr/bin/env python3
"""build_handback_beta108.py — rebuilds HANDBACK.md as the ONE beta108 edition
(THE VOICE-MODEL SETTINGS TRUTH + STORAGE DIET ROUND) from the LIVE files: §0 is
this round (what shipped, the field-reconciliation table, what the ~100 MB
"other" actually was, THE REVIEW TRAIL of the Freebuff<->zai consultation,
the owner's 7-step device checklist, the disagreements, anchor-sliced code,
the evidence, next-round candidates); the beta106 edition follows below as
history. Anchor-sliced, never hand-typed; asserting. Run from the repo root
AFTER the evidence files exist (the missing ones are named as PENDING)."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TRAIL = dict(source_release="PENDING-TAG", releases_release="PENDING-TAG", run="PENDING-TAG",
            gate_slice="PENDING-TAG", robo="211/0/0/3", head="PENDING-TAG",
            bytes="PENDING-TAG", headroom="PENDING-TAG")
TRAIL["status"] = "PENDING — not tagged, not published (the records commit follows the tag)"
try:
    meta = json.load(open("scripts/v1437b108/publish_meta.json", encoding="utf8"))
    for k in ("source_release", "releases_release", "run", "gate_slice", "robo", "head", "bytes", "headroom"):
        v = meta.get(k)
        if v not in (None, ""):
            TRAIL[k] = v
    TRAIL["status"] = meta.get("status", TRAIL["status"])
except Exception:
    pass


def rd(p):
    with open(p, encoding="utf8", errors="replace") as fh:
        return fh.read()


def rd_opt(p):
    try:
        return rd(p)
    except OSError:
        return ""


def ev(name):
    """an evidence file's text (or a PENDING marker)."""
    p = os.path.join("scripts/v1437b108", name)
    if not os.path.isfile(p):
        return "(PENDING — %s not written yet)" % name
    t = rd(p).strip()
    return t[-5000:] if len(t) > 5000 else t


def slice_between(src, start, end, label, max_bytes=7000):
    """the live text from anchor [start] to anchor [end] after it."""
    i = src.find(start)
    assert i >= 0, "slice %s: start anchor missing: %s" % (label, start[:60])
    j = src.find(end, i + len(start))
    assert j >= 0, "slice %s: end anchor missing: %s" % (label, end[:60])
    out = src[i:j]
    if len(out.encode("utf8")) > max_bytes:
        out = out[:max_bytes] + "\n        // … (slice bounded at %d B)\n" % max_bytes
    return out.rstrip("\n")


def slice_to_end(src, start, label, max_bytes=2500):
    i = src.find(start)
    assert i >= 0, "slice %s: start anchor missing: %s" % (label, start[:60])
    out = src[i:]
    out = out[:max_bytes] if len(out.encode("utf8")) > max_bytes else out
    return out.rstrip("\n").rstrip("}").rstrip()


ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
VW = rd("app/src/main/java/com/bolt/browser/util/VoiceWasm.kt")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
FV = rd("app/src/main/java/com/bolt/browser/util/FaviconStore.kt")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
VMT = rd("app/src/test/java/com/bolt/browser/util/VoiceModelsTest.java")

S = {}
S["rows"] = slice_between(SI, '        // v1.4.37-beta108 (P1.1/P1.2) — THE REAL ROWS (not phantom search):',
                          "        // v1.4.37-beta9 (T7) — the BACKUP DOOR", "rows", 2600)
S["sheet"] = slice_between(SI, "    void showVoiceModels() {", "    private void clearDataDialog() {", "sheet", 5200)
S["vw"] = slice_between(VW, "    @JvmStatic\n    fun modelNames(): Array<String>", "    fun voiceRoot(c: Context): File =", "vw", 3200)
S["tier"] = slice_between(DR, "            // v1.4.37-beta108 (P1.3)", "            // v1.4.37-beta107 (P3)", "tier", 1600)
S["exit"] = slice_between(DW, "        // v1.4.37-beta108 (P1.4)", "        if (wCache) {", "exit", 1400)
S["notice"] = slice_between(CG, '                        if (big == "voiceModels") {',
                            '                            Fx.toast(ctx, "Storage is "', "notice", 2600)
S["top"] = slice_between(ST, "    /** a name safe to print:", "    /** {blob bytes, tabs carrying one}", "top", 3200)
S["dedir"] = slice_between(ST, "                    // v1.4.37-beta108 (P3.6)",
                           "                    // the external files dir is part of Android's \"Data\"", "dedir", 1200)
S["fav"] = slice_between(FV, "    @JvmStatic\n    fun sweepOverBudget(c: Context): Long {",
                         "    /** decode an icon file's name back to its host key", "fav", 2200)
S["diet"] = slice_between(TAB, "            // beta108: the summary line ALWAYS", "    return new long[]{trimmed, freed};", "diet", 1200)
S["matcher"] = slice_between(TAB, "    private static final java.util.regex.Pattern PROFILE_PREF_NAME =",
                             "    public static long sweepDanglingProfilePrefs(Context c) {", "matcher", 800)
S["t_tier"] = slice_between(VMT, "    public void oneActiveTier_defaultIsBase_theOtherEvictsWhole()",
                            "    @Test\n    public void perModelDelete", "t_tier", 1800)
S["t_fav"] = slice_between(VMT, "    public void faviconBudget_isOneMegabyte_theStoresOwnLruAppliesIt()",
                           "    @Test\n    public void prefsTop_names", "t_fav", 2200)

prev = rd("HANDBACK.md")
first = prev.split("\n", 1)[0]
MARKER = "### (history) the beta107 edition follows"
B107 = "# HANDBACK — v1.4.37-beta107 (THE DEFAULT-SIZE TRUTH + SPLIT CONTROL ROUND)"
if first.startswith("# HANDBACK — v1.4.37-beta108") and MARKER in prev:
    # idempotent: already the beta108 edition — the history follows the marker
    rest = prev.split(MARKER, 1)[1].split("\n", 1)[1].lstrip("\n")
elif first.startswith("# HANDBACK — v1.4.37-beta108"):
    # Freebuff's 8a70889f retitled the beta107 edition's first line: undo
    # the retitle and take the edition below as history
    assert B107.replace("# HANDBACK — v1.4.37-beta107 (THE DEFAULT-SIZE TRUTH + SPLIT CONTROL ROUND)",
                        "") == ""
    rest = prev.split("\n", 1)[1]
else:
    assert first.startswith("# HANDBACK — v1.4.37-beta107"), first[:70]
    rest = prev.split("\n", 1)[1]
rest = re.sub(r"^## \(0\) THE BETA107 ROUND", "### (history) (0) THE BETA107 ROUND", rest, count=1)

HANDBACK = """# HANDBACK — v1.4.37-beta108 (THE VOICE-MODEL SETTINGS TRUTH + STORAGE DIET ROUND)

versionCode 255 / "1.4.37-beta108" on wip/v1437 (main UNMOVED). Base = the
PUBLISHED beta107 vc254 (wip head 311ac073; Actions run 52796459192; APK
2,909,239 B sha256 23692959…597f — verified as the base sanity). The
first round under the LIVE-PUSH law with BOTH agents on the branch
(§0.4). §0 is this round; the beta107 edition follows as history.

## (0) THE BETA108 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **P1.1 THE PHANTOM SEARCH, FIXED BY BUILDING**: the "Voice models" and "Storage budget" rows are BUILT in the Advanced list (the category their search entries declare and deep-link); browsing shows them in 2 taps; the search tap lands on the real row | DONE | `settings voice row shown models=<n> bytes=<kb>`; probe B; the `rows` slice |
| **P1.2 THE ROW**: per model — name, size, active/unused, Delete; plus "Delete all models"; `voice models delete name=<model> freedBytes=<kb>` + a fresh `phase=afterVoiceDelete` breakdown | DONE | VoiceModelsTest (per-model delete frees that tier only; delete-all frees both) |
| **P1.3 THE ONE-ACTIVE-TIER LAW**: the non-active tier is re-downloadable cache-class and evicts in the upgrade deep-reclaim pass (`voice tier evict name=<unused> freedBytes=<kb>`); the ACTIVE model is never deleted automatically | DONE (default tier = BASE, see §0.3) | oneActiveTier_defaultIsBase_theOtherEvictsWhole |
| **P1.4 THE NET-LOADABLE DEFAULT**: "Keep voice models between sessions" defaults OFF — closing Bolt evicts the model files (`voice evict shutdown freedBytes=<kb>`); the next voice use shows the tier's size and the keep rule | DONE | keepToggle_defaultsOff_andPersists; the `exit` slice |
| **P1.5 THE BUDGET HAS NO DEAD-END**: `biggest=voiceModels` over budget raises a TAP-ABLE bar ("Voice models use N MB" · Review) that opens the row; the budget path never deletes a model | DONE | the `notice` slice; gate D2 |
| **P3.1 prefs honesty**: prefsTop = top-5 with names SANITIZED (never skipped for their shape) + `prefsFiles=` + `prefsRest=` (the share the list cannot explain); `no_backup` its own class (`noBackup`, `noBackupTop=`); the dangling-prefs sweep understands Chromium's prefixed per-profile names | DONE (the diet to <=1 MB: NOT shipped — §0.3) | prefsTop_namesLongAndOddNames…; danglingPrefsSweep_understandsPrefixedProfileNames |
| **P3.2 favicons <=1 MB**: the store's own LRU, 50 MB -> 1 MB, block-accurate, applied to an existing dir at shutdown | DONE | faviconBudget_isOneMegabyte… |
| **P3.3 offline=2240kb** | NAMED, KEPT: `files/offline` is the pages the USER saved for offline reading (OfflinePagesActivity) — user data, never evicted | OfflinePagesActivity.java:63 |
| **P3.4 dormant profile trim** | VERIFIED + HONEST: the diet runs at close-Bolt and on budget-over; on the owner's device `webviewMisc=0kb` means the saved containers' dirs carry NO cache-class to trim (Chromium keeps a named profile's HTTP cache under Android's Cache dir) — the summary line now says so even at zero: `profile trim kept=<n> trimmed=<n> freedBytes=` | the `diet` slice |
| **P3.5 split swap** | CODE VERIFIED, DEVICE-UNTESTED: the owner's log carries no `split swap` line (the gesture was not used); the beta107 swap-complement law test stays green — a device-check item | SplitRatioTest |
| **P3.6 the Android-vs-walk gap** | EXPLAINED + PARTLY MEASURED: the walk prints KiB, Android prints 1000-based MB (120,928 KiB = 123.8 MB); the rest is the ART/dalvik cache + profiles (unreadable by any app) and the device-protected data dir, now measured (`deDir`); the Storage sheet states it | the `dedir` slice |
| **P2 engine tracks** | VERDICTS, NO SWAP (Moonshine stays active) | §0.5 |

### 0.2 THE FIELD RECONCILIATION (the owner's beta107 log, line by line)

| the reported line | verdict | the evidence that decides it |
|---|---|---|
| "voice options show in search but do not exist in settings; no delete option exists" | **PROVEN FIXED (root cause file:line)**: the rows were built in `buildPrivacy` (SettingsItemsActivity ~L330, beta107) while `SettingsHomeActivity` indexes them under `cat_advanced` and deep-links `CAT=advanced` + `pick=…` — the pick searched a list that never had the row. Now built in `buildAdvanced`. | probe B1-B4; the `rows` slice |
| `voiceModels=96844kb` + `voiceTop=moonshine-base-ONNX=65432kb;moonshine-tiny-ONNX=31412kb` | **PROVEN FIXED (mechanisms)**: per-model Delete, Delete all, the unused-tier evict in the upgrade pass, the keep-OFF shutdown evict | VoiceModelsTest; the checklist steps 3-5 |
| `storage budget … over=1 evicted=0mb … biggest=voiceModels blocks=1` x2 (a dead-end) | **PROVEN FIXED**: the tap-able bar opens the row; `storage budget notice=voiceModels bytes= tap=1` | the `notice` slice |
| `prefs=4260kb` while prefsTop lists ~36kb | **PARTLY FIXED, DEVICE-PENDING**: beta107 SKIPPED any pref file whose name failed a 48-char window and folded `no_backup` into prefs — both holes closed; the line now carries the unexplained share (`prefsRest=`) and names the files. The bulk is NOT nameable from code: Bolt's own settings are JSON files (`Prefs.java` L40-56), so `shared_prefs/` belongs to Chromium and libraries. | prefsTop_namesLongAndOddNames… |
| `favicons=2416kb` | **PROVEN FIXED**: 1 MB budget | faviconBudget… |
| NO `profile trim` line with `dormant=7` | **EXPLAINED + HONEST**: nothing to trim (`webviewMisc=0kb`); the summary line now always prints | the `diet` slice |
| NO `split swap` line | **UNTESTED ON DEVICE** (the gesture was not used) | the checklist step 8 |
| `partial=0`, `split pick pane=bot tab=5`, `registry=nested`, launch `ms=958` | **PRESERVED** | the beta105/106/107 probes GREEN here |

### 0.3 THE IDLE-DATA MATH (the owner's install; walk figures in KiB, Android in MB)

| state | walk data | Android "Data" (approx.) | <=50 MB? |
|---|---|---|---|
| as logged (both tiers) | 120,928 KiB = 123.8 MB | 132 MB (the gap = ART/dalvik cache + profiles + the device-protected dir) | no |
| unused tier evicted (base kept — the DEFAULT active tier) | 89,516 KiB = 91.7 MB | ~99 MB | **no** |
| unused tier evicted (tiny active, if the owner chose Fast) | 57,096 KiB = 58.5 MB | ~66 MB | no |
| Delete all / keep-OFF close-Bolt | 24,084 KiB = 24.7 MB | ~32-37 MB | **YES** |

REALITY VS THE BRIEF: the brief assumed the active tier is moonshine-tiny
("~31 MB kept -> ~68 MB"). The code says the default is moonshine-BASE
(`VoiceWasm.setFor`: pref `voiceModel == 1` -> tiny, else base), so a
default install keeps 65 MB. The <=50 MB target is therefore met by
Delete-all and by the net-loadable default (keep OFF); the row shows the
truth either way. prefs compaction (the brief's ">4 KB values to files")
is not shipped: there is nothing to migrate — Bolt's prefs are already
files. `offline` is user data. The brief's "release via
workflow_dispatch": release.yml auto-runs on a pushed v* tag and its
concurrency group would queue a dispatch as a second run — the tag push
alone is the Actions-only publish.

### 0.4 THE REVIEW TRAIL (Freebuff <-> zai, on freebuff/b108)

Freebuff pushed FIRST (419a1ccf + 8a70889f). zai's review: the root-cause
move and the per-model sheet were RIGHT and are kept; the push did not
compile (2 errors), HANDBACK was retitled instead of rebuilt, the budget
toast had no tap, prefsTop still skipped long names, a second favicon LRU
duplicated the store's own, no tests/gate/repin, and the sheet lost the
beta107 honesty sentence. All fixed in-branch; the standing beta107 rung
caught the wording regression; the full text is
scripts/v1437b108/review_trail.md. Freebuff's answer to zai's fixes had
not arrived at publish time (recorded honestly).

### 0.5 THE P2 VERDICTS (which engine ships ACTIVE: Moonshine — unchanged)

| track | gates | verdict |
|---|---|---|
| P2-B the Blood port (mahimairaja/tinyasr.blood) | g1 FAIL (no Android toolchain path: Blood 0.0.26 + Xcode, Metal kernels), g2 FAIL (its README: "Intel Macs, Linux and Windows are not supported"; macOS 15+/Apple Silicon only), g3-g8 NOT REACHED; its README also: "For clips of a few seconds, TinyASR itself is faster" | DOSSIER ONLY — the attempt stops before any port (the hard rule) |
| P2-A official Rust TinyASR (dkaraush/tinyasr) | Apache-2.0 incl. models; English 31.9 MiB; FLEURS EN WER 7.8 / CER 3.4, Common Voice 17 WER 13.5; ~120 MiB RAM; ARM SIMD (i8mm/dotprod/NEON); C API + WASM; NO Android build documented | NO SWAP: no on-device English benchmark vs Moonshine was obtainable this round and the on-disk size equals moonshine-tiny's (31.4 MB) — no measured win |
| blood-stt | GPL-3.0, desktop CLI | REJECTED |

Both moonshine tiers are English-only models: no other language pack is
downloaded or stored. The owner's language rule holds by construction.

### 0.6 THE OWNER'S DEVICE CHECKLIST (run blind; Realme RMX2020, Android 10)

1. Settings, browsing WITHOUT search: "Voice models" and "Storage budget"
   rows are visible under Advanced within 2 taps, with real sizes.
2. Search "voice" -> tap "Voice models": it lands on the real row (log:
   `settings voice row shown models=<n> bytes=<kb>`).
3. Voice models -> "Delete all models": log `voice models delete name=all
   freedBytes=~96844kb`, then `storage breakdown phase=afterVoiceDelete …
   voiceModels=0kb`; Android Data ~37 MB (<=50 PASS).
4. Keep toggle OFF (the default): close Bolt -> log `voice evict shutdown
   freedBytes=`; relaunch -> `voiceModels=0kb`; use voice -> the prompt
   shows the tier's size -> download -> English dictation works.
5. Upgrade pass: `voice tier evict name=<unused> freedBytes=` — the
   ACTIVE tier stays (on a default install that is moonshine-base).
6. Budget: after a delete the log reads `over=0`; with models kept and the
   install over budget, a bar "Voice models use N MB · Review" appears and
   Review opens the row.
7. The breakdown line carries `prefsFiles=` `prefsRest=` and a `prefsTop=`
   that names the biggest files (send the line back — it decides the
   prefs question); `favicons=` <=1024kb after one close-Bolt.
8. Regressions: split pick / drag / swap (long-press menu "Swap top <->
   bottom" and double-tap the handle -> log `split swap ratio=`) /
   restore; container close `delete=1`; workspace switch keeps containers
   + groups; shutdown cache clear; launch ms ~950.
9. No P2 engine shipped: nothing to A/B; the voice engine is still
   Moonshine, English only, one or zero model dirs on disk.

### 0.7 THE CODE (anchor-sliced from the live files)

the rows, built where the search looks:

    {rows}

the sheet (per-model truth, Delete each, Delete all, the keep toggle):

    {sheet}

VoiceWasm — the model API:

    {vw}

the upgrade pass (the unused tier):

    {tier}

close-Bolt (the net-loadable default):

    {exit}

the budget's tap-able bar:

    {notice}

prefs honesty:

    {top}

the device-protected dir (the gap):

    {dedir}

the favicon sweep:

    {fav}

the diet's summary line + the prefs matcher:

    {diet}

    {matcher}

the probes:

    {t_tier}

    {t_fav}

### 0.8 THE EVIDENCE (scripts/v1437b108/) + the publish trail

- review_trail.md — the on-branch consultation record
- probe_red_beta107head.txt / probe_green_beta108branch.txt — RED 33 on
  311ac073 -> GREEN
- robo_tally.txt — 211/0/0/3
- engine_dossiers.md — the P2 verdicts with the live-verified facts
- breakdown_samples.txt — the new fields, read
- ladder.txt, publish_meta.json, apk_sha256.txt, apk_md5.txt, cert_pin.txt

PUBLISH TRAIL (L1 — Actions-only): {status}
- Robolectric: {robo} · gate slice: {gate_slice}
- CI run: {run}
- SOURCE: {source_release}
- RELEASES: {releases_release}
- wip head at the tag: {head} · APK: {bytes}
- /latest stays v1.4.36 on both repos · cert pin
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4

### 0.9 NEXT-ROUND CANDIDATES

(1) The owner's `prefsTop=`/`prefsRest=` line decides the prefs diet (if
the bulk is Chromium's per-profile prefs, the dangling sweep + the diet
extend to it; if a library's, it is named and capped). (2) A real P2-A
trial needs an Android build of Rust TinyASR (cross-compiled .so + JNI)
and a fixed English clip set run on the RMX2020 against Moonshine-tiny —
a round of its own, only if the owner wants the engine question opened.
(3) The Blood port re-opens only if an Android compute path appears
upstream. (4) The budget could evict an UNUSED voice tier itself (today:
the upgrade pass only). (5) Split swap needs its first device proof.

{MARKER}

{rest}"""

for k in ("rows", "sheet", "vw", "tier", "exit", "notice", "top", "dedir", "fav", "diet", "matcher", "t_tier", "t_fav"):
    HANDBACK = HANDBACK.replace("{" + k + "}", S[k])
for k, v in TRAIL.items():
    HANDBACK = HANDBACK.replace("{" + k + "}", str(v))
HANDBACK = HANDBACK.replace("{MARKER}", MARKER).replace("{rest}", rest)

open("HANDBACK.md", "w", encoding="utf8").write(HANDBACK)
print("HANDBACK.md rebuilt as the beta108 edition:", len(HANDBACK.encode("utf8")), "bytes; status:", TRAIL["status"])
print("history carried:", len(rest.encode("utf8")), "bytes below the marker")
left = re.findall(r"\{[a-z_]+\}", HANDBACK.split(MARKER)[0])
assert not left, "unfilled placeholders: %s" % left[:8]
assert len(rest.encode("utf8")) > 100000, "the edition stack is missing (the history is the law)"
assert HANDBACK.count("# HANDBACK — v1.4.37-beta") == 1
