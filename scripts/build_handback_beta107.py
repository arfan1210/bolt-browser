#!/usr/bin/env python3
"""build_handback_beta107.py — rebuilds HANDBACK.md as the ONE beta107 edition
(THE DEFAULT-SIZE TRUTH + SPLIT CONTROL ROUND) from the LIVE files: §0 is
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
            gate_slice="PENDING-TAG", robo="205/0/0/3", head="PENDING-TAG",
            bytes="PENDING-TAG", headroom="PENDING-TAG")
TRAIL["status"] = "PENDING — not tagged, not published (the records commit follows the tag)"
try:
    meta = json.load(open("scripts/v1437b107/publish_meta.json", encoding="utf8"))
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
    p = os.path.join("scripts/v1437b107", name)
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
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
STT = rd("app/src/test/java/com/bolt/browser/util/StorageTruthTest.java")
SRT = rd("app/src/test/java/com/bolt/browser/util/SplitRatioTest.java")
R2T = rd("app/src/test/java/com/bolt/browser/core/ReclaimV2Test.java")

S = {}
S["classify"] = slice_between(ST, "    /** the sub-class of one child INSIDE a WebView root or profile dir.",
                              "    /** the app's own small files under files/", "classify", 3500)
S["walk"] = slice_between(ST, "    @JvmStatic fun measure(ctx: Context, budgetMs: Long = 300L): Snap {",
                          "    /** the biggest children of a dir as \"name=kb\"", "walk", 5500)
S["ckpt"] = slice_between(ST, "    private fun save(ctx: Context, s: Snap, queue: MutableList<Item>, w: Walker) {",
                          "    // ------------------------------------------------------------ measure", "ckpt", 3500)
S["voicewasm"] = slice_between(VW, "    fun diskBytes(c: Context): Long {",
                               "    /** the voice-model ROOT (holds the per-model directories). */", "voicewasm", 1800)
S["vmrow"] = slice_between(SI, "        // v1.4.37-beta107 (P1.2) — THE VOICE MODELS ROW:",
                           "        // v1.3.38 — APP LOCK", "vmrow", 2200)
S["vmsheet"] = slice_between(SI, "    void showVoiceModels() {",
                             "    /** the 30/50/70 presets", 99999) if False else slice_between(
    SI, "    void showVoiceModels() {",
    "        }, \"bolt-voice-report\").start();\n    }", "vmsheet", 5000)
S["vmsearch"] = slice_between(SH, "        // v1.4.37-beta107 (P1.2) — THE VOICE MODELS: findable by \"voice\"",
                              "        return out;", "vmsearch", 1600)
S["feevict"] = slice_between(FE, "    public static long evictDownloadedLists(android.content.Context c) {",
                             "    public static File builtinUpdateFile(Prefs p, String key) {", "feevict", 2200)
S["exithooks"] = slice_between(DW, "        // v1.4.37-beta107 (P1.3/P3) — cache-class leaves with the app:",
                               "        if (wCache) {", "exithooks", 1600)
S["sweep"] = slice_between(TAB, "    /** v1.4.37-beta107 (P1.3) — THE DANGLING PROFILE PREFS:",
                           "    /** v1.4.37-beta107 (P3) — THE INACTIVE-CONTAINER DIET:", "sweep", 3800)
S["diet"] = slice_between(TAB, "    /** v1.4.37-beta107 (P3) — THE INACTIVE-CONTAINER DIET:",
                          "    /** v1.4.37-beta106 — the profile's CACHE dir:", "diet", 6500)
S["chips"] = slice_between(BA, "                // v1.4.37-beta107 (P2) — THE PER-PANE PICK CHIPS",
                           "            } catch (Throwable ignored) {}", "chips", 2600)
S["pickers"] = slice_between(BA, "    /** v1.4.37-beta107 (P2) — THE PER-PANE PICKER: the tab sheet scoped to",
                             "    /** the 30/50/70 presets (the top's share), anchored on the handle. */", "pickers", 7000)
S["dblswap"] = slice_between(BA, "                            // v1.4.37-beta107 (P2) — a DOUBLE-TAP on the handle",
                             "                        if (moved[0] && act == android.view.MotionEvent.ACTION_UP)", "dblswap", 1200)
S["t_hoard"] = slice_between(STT, "    public void theHoardIsNamed_voiceModels_favicons_trulyUnknown() throws Exception {",
                             "    @Test\n    public void webviewSubClasses_areSplitOut", "t_hoard", 1800)
S["t_walk"] = slice_between(STT, "    public void partialWalk_checkpoints_thenResumesAndCompletes() throws Exception {",
                            "    private static void assertFalse(boolean b)", "t_walk", 2000)
S["t_diet"] = slice_between(R2T, "    public void inactiveContainerDiet_cachesGo_loginStateStays() throws Exception {",
                            "    @Test\n    public void danglingProfilePrefs_go_liveOnesStay", "t_diet", 3200)
S["t_swap"] = slice_to_end(SRT, "    /** v1.4.37-beta107 (P2) — THE SWAP COMPLEMENT", "t_swap", 1600)

prev = rd("HANDBACK.md")
first, rest = prev.split("\n", 1)
MARKER = "### (history) the beta106 edition follows"
if first.startswith("# HANDBACK — v1.4.37-beta107"):
    # idempotent: already the beta107 edition — the history part is what follows the marker
    assert MARKER in prev, "beta107 edition without the history marker"
    rest = prev.split(MARKER, 1)[1].split("\n", 1)[1].lstrip("\n")
else:
    assert first.startswith("# HANDBACK — v1.4.37-beta106"), first[:60]
    rest = re.sub(r"^## \(0\) THE BETA106 ROUND",
                  "### (history) (0) THE BETA106 ROUND", rest, count=1)

HANDBACK = """# HANDBACK — v1.4.37-beta107 (THE DEFAULT-SIZE TRUTH + SPLIT CONTROL ROUND)

versionCode 254 / "1.4.37-beta107" on wip/v1437 (main UNMOVED). Base = the
wip/v1437 head (8d5f6ff2; beta106 was never published — it ended HELD per
the handoff law, and the L1 violation case is recorded in MAINTAINER's
WORKFLOW LAW section). Written by zai (reviewer first, then co-executor)
for the next brain: this file is COMMITTED, not chatted. §0 is this round;
the beta106 edition follows as history. THE REVIEW TRAIL of the
Freebuff<->zai consultation is §0.4; the owner's device checklist is §0.5.

## (0) THE BETA107 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **THE HOARD IS NAMED (P1.1)**: `other` splits into voiceModels, favicons, codeCache, gpuCache, blob, localStorage, serviceWorker, sharedProto, fontCache, pnacl, webviewMisc (a profile's Cache/HTTP Cache — VISIBLE because trim-able), trulyUnknown (the residual); the unnamed share keeps beta106's buckets (webViewDefault / profiles) | DONE | probe B; StorageTruthTest (the hoard, the sub-classes) |
| **THE WALK RESUMES (P1.1)**: `partial=1` converges — the deep pass checkpoints `files/storage_walk.json` (categories + pending queue, 6 h max age); the fast pass names class EXISTENCE always (`seen=`); the resumed pass answers `resumed=1`; the deadline check is `>=` (a zero-budget pass is partial NOW) | DONE | probe C; partialWalk_checkpoints_thenResumesAndCompletes |
| **THE VOICE MODELS ROW (P1.2)**: Settings > Advanced, findable by one search word ("voice"); per-tier truth (BOTH dirs are keepers: base ~67 MB + tiny ~32 MB — that IS the ~100 MB); Delete = model FILES only (the tier choice survives); the honest note (voice search falls back to the phone's engine, the model downloads again on next use); `voice models delete freedBytes=` + `phase=afterVoiceDelete` | DONE | probe D; the vmrow/vmsheet/vmsearch slices |
| **THE CACHE-CLASS RECLAIM (P1.3)**: filtersDerived (15.9 MB on the owner's log) evicts at shutdown + caps 8 MB (16->8) in the budget pass and the deep reclaim (`filters evict files= freedBytes= rederive=asset-then-update`; custom/user lists NEVER candidates); the dangling per-profile prefs sweep (`profile prefs sweep removed= freedBytes=`) | DONE | probe E; filterEviction_builtinListsGo_userListsStay |
| **THE INACTIVE-CONTAINER DIET (P3)**: kept=1 (saved in another workspace, no live tab) loses Cache/HTTP Cache/Code Cache/GPUCache/shader/media INSIDE its profile dir at shutdown and on budget-over; Cookies, Local Storage, IndexedDB, Service Worker stay; `exit profile trim kept=1 profiles= freedBytes=` + `profile trim n=<slot> kept=1 freedBytes=` | DONE | probe F; inactiveContainerDiet_cachesGo_loginStateStays |
| **THE SPLIT CONTROL (P2)**: the pick chips ("▲ pick tab" / "▼ pick tab") ride the handle band; the tab sheet scoped to that pane (choosing mounts it THERE, the other pane untouched; choosing the other pane's tab SWAPS); `Swap top <-> bottom` rides the presets menu + a DOUBLE-TAP on the handle; the ratio complements so each tab keeps its screen share; `split pick pane=top|bot tab= title=` / `split swap ratio=top= bot=` | DONE | probe G; swapComplement_keepsEachTabItsShare |
| **PRESERVED**: the beta106 laws the owner verified (close reclaim via=tree, prune registry=nested, the breakdown line, the budget row + eviction, the caps, shutdown cache clear, workspace switch keeps containers + groups, drag/presets/persistence, Android 12-14 guards, launch ~800 ms) | UNTOUCHED | the beta105 AND beta106 probes both GREEN here; Robolectric 205/0/0/3 |
| L1 (Actions-only builds) + L2 (live push) | RECORDED | MAINTAINER.md, verbatim-intent, with the beta106 violation case |

### 0.2 THE FIELD RECONCILIATION (the owner's beta106 log, line by line)

| the reported line | verdict | the diag evidence that decides it |
|---|---|---|
| `storage breakdown … other=102408kb/102385kb/102227kb` (~100 MB UNCLASSIFIED; the owner suspected local voice models) | **PROVEN FIXED** (the classes) + **CONFIRMED** (the suspicion): `files/voicemodels/` keeps BOTH tiers (moonshine-base-ONNX ~67 MB + moonshine-tiny-ONNX ~32 MB — pruneLegacy keeps both names) + `files/favicons/` + every unnamed WebView subtree. The line now carries voiceModels= favicons= codeCache= gpuCache= blob= localStorage= serviceWorker= sharedProto= fontCache= pnacl= webviewMisc= trulyUnknown=; ` voiceTop=moonshine-base-ONNX=` names the tier | probe RED 59 on the beta106 head -> GREEN; StorageTruthTest |
| `partial=1` (the bounded walk never finishes) | **PROVEN FIXED**: the resumable walk (checkpoint + resumed=); the second launch completes and the checkpoint file is gone | partialWalk_checkpoints_thenResumesAndCompletes |
| `filtersDerived=15888kb` (re-derivable, untrimmable) | **PROVEN FIXED**: evict at shutdown + 8 MB cap; the engine rebuilds from the bundled assets and re-updates (`filters evict files= freedBytes= rederive=asset-then-update`) | filterEviction_builtinListsGo_userListsStay |
| `prefs=8356kb` (8 MB SharedPreferences — absurd; classify what's inside) | **PARTLY FIXED, DEVICE-PENDING**: the dangling per-profile prefs sweep removes the beta92-105 corpses (`profile prefs sweep removed=`); ` prefsTop=<name>=<kb>x4` names the biggest files ON THE DEVICE (the 8 MB cannot be named from code — the checklist reads it); the >4 KB value migration is NOT shipped (see §0.4 disagreements) | the sweep test; prefsTop_namesTheBiggestPrefFile |
| `webViewDefault=7028kb` | **PROVEN FIXED** (classified): the sub-classes split out of the unnamed share; the default profile's own HTTP cache is Android-Cache (cache/), budget-evicted | webviewSubClasses_areSplitOut |
| `container close … delete=1 freedBytes=~3MB via=tree` x5 | **PRESERVED** (owner-verified; untouched) | the beta106 probe GREEN here |
| `delete=0 kept=1` x2 (saved containers' internal caches never trimmed) | **PROVEN FIXED**: the diet trims kept=1 profiles' cache-class at shutdown + budget-over | inactiveContainerDiet_cachesGo_loginStateStays |
| `split ratio … src=drag/src=restore` | **PRESERVED** | the beta106 probe GREEN |
| NO picker/swap lines (the P2 gap) | **PROVEN FIXED**: `split pick pane=` / `split swap ratio=top=` ride the round | probe G |
| idle Data floor 148 MB, must become <=50 MB | **MECHANISM SHIPPED, DEVICE-PENDING**: the voice delete (~99 MB of it on the owner's install) + the shutdown evicts + the diet; the 7-step checklist (§0.5) decides the number | the checklist |

### 0.3 WHAT THE ~100 MB "other" ACTUALLY WAS (file:dir evidence)

- `files/voicemodels/moonshine-base-ONNX/` ~67 MB — VoiceWasm.BASE, kept by
  pruneLegacy even when the TINY tier is selected (a tier switch never frees
  the other: BOTH names are keepers by design — the re-download cost law);
- `files/voicemodels/moonshine-tiny-ONNX/` ~32 MB — VoiceWasm.TINY, same;
- `files/favicons/` — the FaviconDb's cached bitmaps, now its own class;
- the unnamed WebView subtrees (Network Persistent State, Web Data, Sync
  Data, Optimization Guide, component updaters…) — now split into the
  sub-classes + the owner-bucket residual `trulyUnknown` (<=10 MB is the
  law; anything bigger on a device is a NAMED corpse for the next round).

### 0.4 THE REVIEW TRAIL (the Freebuff<->zai consultation, L2's first round)

Freebuff pushed NOTHING to freebuff/b107 (checked at round end): the branch
carried only zai's live commits, so no Freebuff execution arrived to review
and no Freebuff review of zai's commits arrived either. zai integrated on
its own review + the gate ladder; the trail (the full text rides
scripts/v1437b107/review_trail.txt) records the absence honestly. WHO
CAUGHT WHAT — the review this round was zai's probe ladder against zai's
own code: (1) the carried beta106 StorageTruthTest caught the v2 rewrite's
real cache regression (s.cache never re-absorbed httpCache — cache would
have read 0 on device); (2) the new webviewSubClasses probe caught the
invisible profile cache-class (folded into `profiles`); (3) the partialWalk
probe caught the same-ms deadline hole; (4) the prefsTop probe caught the
.xml suffix riding the printed name; (5) the swap test pinned the ratio-
complement law BEFORE the swap code was trusted; (6) the probe itself was
corrected against reality five times (string shapes) — always by making
the assertion match the LIVE code after verifying the code by other means,
never by weakening a check.

**DISAGREEMENTS WITH THE BRIEF (reality wins)**: (a) prefs >4 KB
compaction NOT shipped — no known pref key plausibly carries one; the
pointer indirection adds migration risk for an unproven gain; the honest
path is prefsTop naming the device's actual files first (the checklist
reads it; the next round targets what it names). (b) "release via
workflow_dispatch": release.yml AUTO-RUNS on a pushed v* tag AND its
concurrency group (`bolt-release`, no cancel) would queue a dispatch as a
SECOND run — a double-publish risk; the tag push alone is the correct
Actions-only publish (L1 satisfied: the build/sign/publish all happen in
Actions). (c) the brief's class list said `crashpad`; the class is `crash`
(beta106 continuity). (d) probe RED count is 59, not 46 (v2 asserts more
classes — the number is the probe's own output). (e) the ±5% Data
reconciliation: the DEFINITION is reconciled (blocks, cache excluded,
external files included); the resumable walk's partial state is HONEST in
the line (partial=/pending=/resumed=) — the checklist reads it after the
second launch.

### 0.5 THE OWNER'S DEVICE CHECKLIST (run blind; each step names its proof line)

1. First launch after install: expect `storage breakdown phase=startup …
   partial=` once (first walk checkpoints) then `resumed=1` on the second
   launch; the line names voiceModels= favicons= trulyUnknown= seen=N.
2. Settings > Advanced > Voice models: the sheet shows per-tier sizes
   (both tiers named) + the total; Search "voice" finds the row in 1 tap.
3. Voice models > Delete: expect `voice models delete freedBytes=~99MB`
   followed by `storage breakdown phase=afterVoiceDelete …
   voiceModels=0kb`.
4. Idle after (3): Android Settings > Apps > Bolt > Storage: Data
   <=50 MB (voice models deleted) or <=120 MB (models kept) — the
   breakdown names the model share either way.
5. Open 5 containers, browse, close all: Data returns within ±2 MB of
   the pre-test value (`container close … delete=1 freedBytes= …
   via=tree` per container; `exit profile trim kept=1` lines at exit).
6. Split: enter split view; tap "▲ pick tab" / "▼ pick tab", choose
   different tabs into each pane; drag the ratio; long-press > "Swap top
   <-> bottom" AND double-tap the handle; exit and re-enter — ratio,
   pair and history restored (`split pick pane=`, `split swap ratio=`,
   `split ratio … src=restore`).
7. A workspace with a saved container: switch away, shutdown Bolt,
   relaunch, switch back — the container is STILL LOGGED IN and the log
   carries `profile trim n=<slot> kept=1 freedBytes=` (the diet ran: the
   caches went, the jar stayed). Close Bolt: the caches clear.

### 0.6 THE CODE (anchor-sliced from the live files)

StorageTruth v2 — the classifier (every class, the trim-able cache-class
visible, the unnamed share folded to its owner):

    {classify}

the walk (checkpoint, resume, the fast pass, the >= deadline):

    {walk}

the checkpoint's save/load:

    {ckpt}

VoiceWasm — measure + delete (blocks):

    {voicewasm}

the Settings row + the search index:

    {vmrow}

    {vmsearch}

the sheet (per-tier truth, Delete + the proof lines):

    {vmsheet}

FilterEngine — the eviction + its bytes:

    {feevict}

DataWipe — the shutdown hooks:

    {exithooks}

Tab — the dangling prefs sweep:

    {sweep}

the inactive-container diet:

    {diet}

BrowserActivity — the pick chips in the handle band:

    {chips}

the picker + the swap:

    {pickers}

the double-tap:

    {dblswap}

the behavioural probes:

    {t_hoard}

    {t_walk}

    {t_diet}

    {t_swap}

### 0.7 THE EVIDENCE (scripts/v1437b107/) + the publish trail

- probe_red_beta106head.txt — RED 59, exit 1, on the pristine beta106
  head (8d5f6ff2)
- probe_green_beta107branch.txt — GREEN on this tree
- robo_tally.txt — 205/0/0/3 (197 + 8; the five probe-driven fixes named)
- review_trail.txt — the consultation record (Freebuff absent; who caught
  what; the integration decision)
- ladder.txt — the full gate ladder (see below)
- publish_meta.json + the records commit (follows the tag)

PUBLISH TRAIL (L1 — Actions-only): {status}
- Robolectric: {robo}
- gate slice: {gate_slice}
- CI run: {run}
- source repo release: {source_release}
- releases repo release: {releases_release}
- final wip head: {head}
- APK: {bytes}
- /latest stays v1.4.36 on both repos (a beta is NEVER /latest)
- cert pin: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (verified against the CI run's own printout BEFORE any release object)

### 0.8 NEXT-ROUND CANDIDATES

(1) prefsTop's named files decide the prefs compaction question (the 8 MB
prefs is still open). (2) If idle Data still >50 MB with models kept, the
breakdown names the next hoard (trulyUnknown <=10 MB is the law). (3)
Split: pane-independent scroll-position memory + a "close pane" gesture.
(4) The diet could run on workspace-switch too (today: shutdown +
budget-over). (5) offline=2.2 MB: prove re-downloadability or keep it
honest. (6) If Freebuff's beta107 execution arrives, it reviews into
beta108 (their branch was empty at this round's end — recorded honestly).

{MARKER}

{rest}"""

HANDBACK = HANDBACK.replace("{classify}", S["classify"]).replace("{walk}", S["walk"])
HANDBACK = HANDBACK.replace("{ckpt}", S["ckpt"]).replace("{voicewasm}", S["voicewasm"])
HANDBACK = HANDBACK.replace("{vmrow}", S["vmrow"]).replace("{vmsheet}", S["vmsheet"])
HANDBACK = HANDBACK.replace("{vmsearch}", S["vmsearch"]).replace("{feevict}", S["feevict"])
HANDBACK = HANDBACK.replace("{exithooks}", S["exithooks"]).replace("{sweep}", S["sweep"])
HANDBACK = HANDBACK.replace("{diet}", S["diet"]).replace("{chips}", S["chips"])
HANDBACK = HANDBACK.replace("{pickers}", S["pickers"]).replace("{dblswap}", S["dblswap"])
HANDBACK = HANDBACK.replace("{t_hoard}", S["t_hoard"]).replace("{t_walk}", S["t_walk"])
HANDBACK = HANDBACK.replace("{t_diet}", S["t_diet"]).replace("{t_swap}", S["t_swap"])
for k, v in TRAIL.items():
    HANDBACK = HANDBACK.replace("{" + k + "}", str(v))
HANDBACK = HANDBACK.replace("{MARKER}", MARKER)
HANDBACK = HANDBACK.replace("{rest}", rest)

open("HANDBACK.md", "w", encoding="utf8").write(HANDBACK)
print("HANDBACK.md rebuilt as the beta107 edition:",
      len(HANDBACK.encode("utf8")), "bytes; status:", TRAIL["status"])
print("history carried:", len(rest.encode("utf8")), "bytes below the marker")
assert "{S_" not in HANDBACK and "{classify}" not in HANDBACK, "unfilled placeholder"
assert "{rest}" not in HANDBACK and "{MARKER}" not in HANDBACK, "unfilled structural placeholder"
assert len(rest.encode("utf8")) > 100000, "the edition stack is missing (the history is the law)"
