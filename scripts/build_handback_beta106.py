#!/usr/bin/env python3
"""build_handback_beta106.py — rebuilds HANDBACK.md as the ONE beta106 edition
(THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND) from the LIVE files: §0 is this
round (what shipped, the field-reconciliation table, the root cause with
file:line, Freebuff's branch review, the owner's device-acceptance checklist,
the disagreements, anchor-sliced code, the evidence, next-round candidates);
the beta105 edition follows below as history. Anchor-sliced, never hand-typed;
asserting. Run from the repo root AFTER the evidence files exist (the missing
ones are named as PENDING)."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TRAIL = dict(source_release="PENDING-TAG", releases_release="PENDING-TAG", run="PENDING-TAG",
             gate_slice="PENDING-TAG", robo="197/0/0/3", head="PENDING-TAG",
             bytes="PENDING-TAG", headroom="PENDING-TAG")
TRAIL["status"] = "PENDING — not tagged, not published"
try:
    import json
    meta = json.load(open("scripts/v1437b106/publish_meta.json", encoding="utf8"))
    for k in ("source_release", "releases_release", "run", "gate_slice", "robo", "head", "bytes", "headroom"):
        v = meta.get(k)
        if v not in (None, ""):
            TRAIL[k] = v
        elif str(meta.get("status", "")).startswith("HELD"):
            TRAIL[k] = "HELD (no tag, no publish)"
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
    p = os.path.join("scripts/v1437b106", name)
    if not os.path.isfile(p):
        return "(PENDING — %s not written yet)" % name
    t = rd(p).strip()
    return t[-6000:] if len(t) > 6000 else t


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


TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
DR = rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
SR = rd("app/src/main/java/com/bolt/browser/util/SplitRatio.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
SH = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
CR = rd("app/src/test/java/com/bolt/browser/core/ContainerRegistryTest.java")
CBT = rd("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")

S = {}
S["registry"] = slice_between(TAB, "    public static org.json.JSONArray readProfileList(",
                              "    /** the parsed registry of [root]", "registry")
S["proof"] = slice_between(TAB, "    public static void logRegistryOnce(Context c) {",
                           "    /** v1.4.37-beta105 (P2) — the registered dir", "proof", 3000)
S["job"] = slice_between(TAB, "    public static void reclaimContainerProfile(final Context c, final int n,",
                         "    /** v1.4.37-beta105 (P3) — THE ORPHAN RECLAIM", "job", 9000)
S["record"] = slice_between(TAB, "    static void recordContainerProfileDir(Context c, String name,",
                            "    static void forgetContainerProfileDir(Context c, String name) {", "record")
S["untracked"] = slice_between(TAB, "                // v1.4.37-beta106 (P1.3) — UNTRACKED DIRS.",
                               "            }\n            // v1.4.37-beta105 (P2) — the stale mappings", "untracked", 4000)
S["truth"] = slice_between(ST, "    /** the measurement (off the UI thread; bounded by [budgetMs]). */",
                           "    private fun measureData(top: File, n: String, w: Walker, s: Snap) {", "truth", 3500)
S["truthcat"] = slice_between(ST, "    private fun measureData(top: File, n: String, w: Walker, s: Snap) {",
                              "    /** {blob bytes, tabs carrying one} of a session file (never throws). */", "truthcat", 4500)
S["truthline"] = slice_between(ST, "    /** the diag line (privacy-safe: sizes, counts, timings only). */",
                               "    // ------------------------------------------------------------ triggers", "truthline", 2500)
S["budget"] = slice_between(CG, "    private fun budgetPass(ctx: Context, startup: Boolean, web: WebView?) {",
                            "    /** the category holding the most bytes", "budget", 7000)
S["oldest"] = slice_between(CG, "    fun trimHttpCacheOldestFirst(dir: File, target: Long): Long {",
                            "    /** every allowlisted cache directory that exists", "oldest", 3000)
S["deep"] = slice_between(DR, "            StorageTruth.Snap before = StorageTruth.measure(app, 1500L);",
                          "            return new long[]{measured};", "deep", 6000)
S["caps"] = slice_between(TM, "    public static final long HIST_TOTAL_CAP = 4L * 1024 * 1024;",
                          "    /** the serialize + write itself", "caps", 3000)
S["split"] = slice_between(SR, "    /** the top's weight for a finger at [w] (0..1 of the pair's height)",
                           "    // ------------------------------------------------------------ per-pair memory", "split", 2500)
S["handle"] = slice_between(BA, "            final FrameLayout divider = new FrameLayout(this);",
                            "            for (View v : new View[] { topView, botView }) {", "handle", 7000)
S["commit"] = slice_between(BA, "    /** commit the live ratio: the global default + the pair's memory +",
                            "    /** the 30/50/70 presets (the top's share), anchored on the handle. */", "commit", 3000)
S["presets"] = slice_between(BA, "    private void showSplitPresets(View anchor, final LinearLayout ll,",
                             "    /** v1.4.37-beta34 (P4) — THE ENTER:", "presets", 2500)
S["row"] = slice_between(SI, "        Row sb = action(R.drawable.ic_dl_arch, \"Storage budget\"",
                         "        // v1.3.38 — APP LOCK", "row", 1500)
S["index"] = slice_between(SH, "        // v1.4.37-beta106 (P1.2) — THE STORAGE BUDGET: one search opens the sheet",
                           "        return out;", "index", 1500)
S["test_nested"] = slice_between(CR, "    public void nestedRegistry_close_reclaimsTheProfile()",
                                 "    @Test\n    public void flatRegistry_close_stillReclaims()", "test_nested", 3000)
S["test_sweep"] = slice_between(CR, "    public void sweep_untrackedDirsGo_trackedAndYoungStay()",
                                "    /** the proof line: counts only", "test_sweep", 3500)

prev = rd("HANDBACK.md")
first, rest = prev.split("\n", 1)
MARKER = "### (history) the beta105 edition follows"
if first.startswith("# HANDBACK — v1.4.37-beta106"):
    # idempotent: already the beta106 edition — the history part is what follows the marker
    assert MARKER in prev, "beta106 edition without the history marker"
    rest = prev.split(MARKER, 1)[1].split("\n", 1)[1].lstrip("\n")
else:
    assert first.startswith("# HANDBACK — v1.4.37-beta105"), first[:60]
    rest = re.sub(r"^## \(1\) WHAT THE ROUND DID", "### (history) (1) WHAT THE BETA105 ROUND DID", rest, count=1)

HANDBACK = """# HANDBACK — v1.4.37-beta106 (THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND)

versionCode 253 / "1.4.37-beta106" on wip/v1437 (main UNMOVED). Base = the
PUBLISHED beta105 vc252 (94087959). Written by zai (reviewer first, then
co-executor under the handoff law) for the next brain: this file is
COMMITTED, not chatted. §0 is this round; the beta105 edition follows as
history (§0.8 is the evidence; §0.5 is the owner's device checklist).

## (0) THE BETA106 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **THE REGISTRY TRUTH (P1.3)**: all four pref_store readers read Chromium's NESTED `profile.list` (flat = fallback); a once-per-process proof line `container registry root= bytes= shape= entries= counter= paths=` | DONE | probe B1-B3; ContainerRegistryTest |
| **THE CLOSE NEVER GATES ON THE DIR**: `ProfileStore.deleteProfile` always runs when no live tab rides the name; Bolt's OWN record `name → dir` is written at every construction; freedBytes = measured before-minus-after in BLOCKS; the line adds `dir=known|unknown` + `why=` | DONE | probe B4-B7; ContainerRegistryTest (nested / flat / no-registry / unknown) |
| **A SAVED REFERENCE KEEPS ITS PROFILE WITHOUT A MAPPING** — beta105's sweep folded saved-tab references into the kept set only through the mapping loop (found by this round's DeepReclaimTest) | DONE | probe B9; DeepReclaimTest.run_evictsCacheClass_neverTheUsersData |
| **THE DIRECTORY WORK STAYS ON THE WORKER**: the profile dir and its `<cacheDir>/Profile <n>` are deleted on the reclaim thread FIRST; the UI-thread `deleteProfile` only closes Chromium's bookkeeping (upstream: `base::DeletePathRecursively` → true for a missing path, so `DeleteContext`'s CHECK holds) — beta105 would have stalled the UI at every close on a low-end device | DONE | probe B10; ContainerRegistryTest (delete=1, cacheBytes=) |
| **THE UNTRACKED-DIR SWEEP**: a `Profile <n>` dir no readable registry lists (not a kept name's record, older than 15 s) is reclaimed — the beta104-era corpses; `container profiles prune removed=N cands= untracked= grace= registry= freedBytes=` | DONE | probe B8; ContainerRegistryTest.sweep_untrackedDirsGo… |
| **STORAGE TRUTH (P1.1)**: a block-accurate, bounded, off-UI breakdown in Android's own Data/Cache definition, by class, at startup / shutdown / after each close / around the deep reclaim | DONE (the DEFINITION; the device's number is the owner's to read) | probe C1-C5; StorageTruthTest |
| **THE TRUE BUDGET (P1.2)**: evict-to <=64 MB of cache-class, hard warning >=96 MB, oldest-first HTTP-cache eviction, `biggest=<class>`; ONE row "Storage budget" (Advanced = 2 taps; search = 1) | DONE | probe D1-D5 |
| **DEEP RECLAIM on upgrade (P1.4)**: once per versionCode — exit sweep, orphan/legacy/untracked profiles, snapshots over cap, derived filter data over 16 MB, crash dumps; before/after breakdowns | DONE | probe E1-E3 |
| **CAPS (P1.5)**: hist blob 64 KB/tab + 4 MB/session (oldest first); snapshots <=20 files AND <=8 MB; http cache <=32 MB | DONE | probe E4-E6; StorageTruthTest |
| **THE ADJUSTABLE DIVIDER (P2)**: 28 dp handle + grip, live drag, 120 dp min pane (re-applied on resize), long-press presets 30/50/70, persisted global + per-pair, `split ratio top= bot= src=…` | DONE (Robolectric: the pure logic; the touch path is the owner's to feel) | probe F1-F6; SplitRatioTest |
| PRESERVED (P3): containers, workspace switch keeps containers + groups, split enter/exit, voice, Android 12-14 guards, bar/IME, launch path | UNTOUCHED | the beta105 probe GREEN here; Robolectric 197/0/0/3 |

### 0.2 FIELD RECONCILIATION — the owner's beta105 log, line by line

| The owner's line / reading | Verdict | The evidence that decides it |
|---|---|---|
| `container close n=11 profile=bolt-cv2-11-mya36hyi-7 delete=0 freedBytes=0 via=none` (x7) — "close-time reclaim never fires" | **PROVEN FIXED (root cause found)** | `via=none` was Tab.reclaimContainerProfile's early return when `containerProfileDir()` answered null — and it ALWAYS did: the registry reader asked the TOP-LEVEL object for `profile.list` while Chromium stores it NESTED (§0.3). The Robolectric fixtures wrote the flat shape, so beta105's 12 probes passed while every real device answered none. Now: the API delete runs regardless; with a nested fixture the dir is gone and the line reads `delete=1 … dir=known why=close` (ContainerRegistryTest.nestedRegistry_close_reclaimsTheProfile — RED on the beta105 tree). DEVICE PROOF PENDING: the first close on the owner's device. |
| `container profiles prune removed=0` at every open and at restart — "reconcile with the seeded Profile dirs that DID exist" | **PROVEN FIXED** | Same cause: the sweep's candidates came from that registry alone, and it read nothing. Now the sweep ALSO sees every untracked `Profile <n>` dir; the first beta106 launch reclaims them (`removed=N untracked=N registry=nested`). |
| `storage budget total=167mb over=0` vs Android's Data 185 MB — "blind to >=18 MB" | **PROVEN FIXED (the definition)** | beta105 summed `File.length()` over the WHOLE data dir INCLUDING `cache/` and `code_cache/`; Android's Data counts BLOCKS, excludes both cache dirs and includes the external files dir. StorageTruth measures like installd. DEVICE PROOF PENDING: `storage breakdown phase=startup data=<kb>` vs the Settings figure (±5% = ±9 MB at 185). |
| "THE COMPLAINT IS THE PERSISTENT 181–185 MB DATA FLOOR" | **OPEN — now MEASURABLE** | No sandbox can know what the floor is; this round names it: `storage breakdown phase=deepReclaim-before … webViewDefault= profiles= crash= dbs= …` is the first line of the owner's next log, and the deep reclaim takes every cache-class item in it (orphan profiles, crash dumps, over-cap snapshots/filter data). If the floor is site data of live/saved containers (`webViewDefault`/`profiles`), it is the user's and the line says so. |
| Android Cache 3.15 -> 52.65 MB during 7 container opens -> 0.729 after shutdown | **EXPLAINED** | Each named profile's HTTP cache is `<cacheDir>/Profile <n>/HTTP Cache` (Chromium `BuildCachePath`): ~7 MB per container, "Cache" (never "Data"), emptied by the exit sweep (the owner's reading). The 32 MB hard cap now trims it mid-session too. |
| `snap retain disk=40` ("how many MB?") | **ANSWERED + CAPPED** | 40 snapshot files on disk under the old 40-file / 8 MB budget (<= 8 MB). Now <=20 files AND <=8 MB; the breakdown's `snaps=<kb>` names the real figure. |
| `perf launch ms=801 … blobs=23 blobN=10` ("hist blobs MB?") | **REFUTED (a misread of the field names)** | `blobs=` is MILLISECONDS to refill the saved histories, `blobN=` the COUNT of tabs refilled — not MB. The per-tab blob cap is a constant (`HIST_BLOB_CAP`, 128 KB -> 64 KB this round; 4 MB per session); `storage breakdown … histBlobs=<kb>` is the real figure. launch ms=801 is the owner's baseline (P3). |
| `filters state el=2220KB/0d … hz=5420KB/6d ak=71KB/0d`, `preset precompile tier=ultra rules=126603 ms=1817` ("derived — cache-class?") | **PARTLY** | The lists on disk (`files/filters/builtin_*.txt`, ~10.9 MB total on the owner's device) are the SOURCE lists — re-fetchable but needed offline: measured as `filtersDerived`, capped at 16 MB (oldest built-in list first). The ultra precompile is RAM-only (`precompileH`/volatile flags; no disk write) — nothing to cap on disk. `ms=1817` is the compile time on an idle spare thread. |
| `split enter top=132 bot=133` ("fixed 50/50") | **PROVEN FIXED** | The pair now restores its own ratio (or the global default) on enter: `split ratio top=<pct> bot=<pct> src=restore pair=0|1`; drag -> `src=drag`, long-press 30/50/70 -> `src=preset:30`. |
| `tunnel on port=35233 v1.4.37-beta106` beside `app start v1.4.37-beta105 vc=252` | **EXPLAINED** | The tunnel line prints `BuildConfig.VERSION_NAME`; the diag log spans launches (rotate-keep-tail), so a build labelled 1.4.37-beta106 ran on the device at some point — Freebuff's mislabelled c6323cf3 build (vc253) is the likely one (§0.4). An equal-versionCode install is allowed; beta106 vc253 installs over either. |

### 0.3 THE ROOT CAUSE, WITH FILE:LINE

- `components/prefs/json_pref_store.cc` (upstream, read this round): `SetValue`
  → `prefs_.SetByDottedPath(key, std::move(value))`; `RemoveByDottedPath`.
- `android_webview/browser/aw_browser_context_store.h`:
  `constexpr char kProfileListPref[] = "profile.list"; kProfileCounterPref[] = "profile.counter"`.
  → on disk: `{"profile":{"list":[{"name":…,"path":"Profile 15"}],"counter":N}, …}`.
- The beta105 tree (94087959): `Tab.java` `containerProfileDir()` line ~1614
  `list = o.optJSONArray("profile.list");` (the sweep ~1412, `registeredProfileNames`
  ~1883) and `BrowserActivity.containerProfileDirFromRegistry` ~11906 — four
  top-level reads; `reclaimContainerProfile` lines ~1726-1731: `if (dir == null) {
  log "… delete=0 freedBytes=0 via=none"; return; }` BEFORE the `PROFILE_MAIN.post`
  that calls `deleteProfile`.
- Also pinned upstream this round (so nobody re-chases it): the stored path is
  RELATIVE (`CHECK_EQ(path_string.find_first_of(kSeparators), npos)`), the
  default profile is implicit (never listed), the list is in the persistent
  allowlist since the feature landed (`aw_feature_list_creator.cc`
  `kPersistentPrefsAllowlist`), `ImportantFileWriter`'s commit interval is 1 s on
  Android, and `DeleteContext` removes the dir AND `<cacheDir>/<relative>/`
  synchronously on the UI thread.

### 0.4 FREEBUFF'S BRANCH, REVIEWED (the handoff law)

`origin/freebuff/a783cc09899430780c05ac00-wip` tip **c6323cf3** — "v1.4.37-beta106
(vc253): storage reclamation + reopen removal + cache budget", on 6e384568,
NOT on wip: the PREVIOUS brief's scope with this round's label. Reviewed, NOT merged:
1. `TabManager.close()` has no keep-identity mode — the workspace switch
   empties the live list through that same close (WorkspacesActivity.kt), so it
   would have wiped every saved workspace container, the feature the owner
   verified on beta105.
2. The dir lookup was registry-only, with the flat-shape bug (§0.3) — on the
   owner's device it would have answered `via=none` exactly like beta105.
3. It never called `ProfileStore.deleteProfile` (tree delete only): Chromium's
   registry entry and in-memory profile stayed behind.
4. It removed the `p<n>` mapping unguarded (a slot re-mapped since is never
   touched in the published law).
5. Its file names (`instant_load_probe_beta106.py`, `test_v1527.py`,
   `build_handback_beta106.py`, `scripts/v1437b106/*`) collide with this
   round's — a merge would have forced renames on one side.
What was right in it (and is in this round independently): storage
reclamation at close, the reopen removal, a cache budget.

**FREEBUFF'S beta106 EXECUTION, REVIEWED (tip faff3534, five commits pushed
during this round: 9cf4cbb2 "storage truth breakdown, deep reclaim, caps,
budget UI, adjustable split divider" … faff3534 "add zai review note in
HANDBACK"). VERDICT: RED — not a base to ship; the wip line carries the
round. Blocking findings, each checked against their tree:**
1. THE ROOT CAUSE IS NOT FIXED. Their `Tab.readProfileList(File registry)`
   ends in `new JSONObject(txt).optJSONArray("profile.list")` (and a bare
   `o.optJSONArray("profile.list")` remains at ~1636) — the flat top-level
   read. On the owner's device that answers null exactly as beta92-105 did:
   `container close … via=none` x7 and `container profiles prune removed=0`
   would REPRODUCE. (Chromium stores the list NESTED — §0.3; their
   ContainerRegistry-equivalent has no nested fixture.)
2. `ProfileStore.deleteProfile` appears NOWHERE in their Tab.java: Chromium's
   registry entry and in-memory profile are never closed.
3. THE WORKSPACE-SWITCH TRAP IS BACK. Their TabManager has no
   `close(idx, keepIdentity)`, and WorkspacesActivity.kt (~345) empties the
   live list through the plain user close — a switch would treat every saved
   container tab as a user close and reclaim its profile: the beta105 feature
   the owner verified (PRESERVE list), regressed.
4. Their line sits on 6e384568 (pre-beta105 integration): CI label
   162/0/0/3 — it lacks the published beta105's close law, reference sweep
   and cache budget (175/0/0/3) that this round builds on.
Not merged. REVERSE REVIEW (their review of zai's commits): ABSENT at this
edition — no commit, PR or comment addresses the wip line. Per the law the
publish is HELD until it is green. REVIEW STATUS OF
THIS ROUND: Freebuff's review of zai's commits is PENDING at the time of this
edition — per the law, no tag / publish until it is green (the owner is told
so in the final report).

### 0.5 OWNER DEVICE-ACCEPTANCE CHECKLIST (Realme RMX2020, Android 10 — run blind)

1. Install beta106 over the current build (Settings > Apps > Bolt > install
   from the APK; the version must read 1.4.37-beta106 / 253). Do NOT clear data.
2. Open Bolt ONCE and leave it on the home page for ~15 s. Then open the
   container picker once (no container needed). Export the DevLog (crash-notice
   page > copy diagnostics) and check these lines exist:
   - `container registry root=app_webview … shape=nested entries=<n>` — the
     proof the registry is read now (shape=nested is the expected word);
   - `container profiles prune removed=<n> … untracked=<n> registry=nested freedBytes=<n>`
     — the beta104-era corpses going (removed may be > 0 the first time only);
   - `storage deepReclaim freedMB=<n> items=… before=<n> after=<n>` with its
     `storage breakdown phase=deepReclaim-before` / `-after` lines — WHAT the
     floor was (the class with the biggest kb is the answer);
   - `storage breakdown phase=startup data=<kb> cache=<kb> …` and
     `storage budget total=<n>mb over=0|1 … evictTo=64mb warn=96mb`.
3. **The storage readings** (Settings > Apps > Bolt > Storage, after "Force
   stop" so the figure settles): Data should be at least ~half of the old
   181-185 MB unless the breakdown names `webViewDefault`/`profiles` (site data
   of live/saved logins — never touched by design); Cache <= 5 MB. Compare the
   Settings "Data" figure with `data=<kb>` of the last breakdown: within
   ±5 % (±9 MB) is the pass.
4. **Close-time reclaim**: open a container (Copy or Fresh), visit one page,
   close it with the X. Within ~5 s the log shows
   `container close n=<n> profile=… delete=1 freedBytes=<n> via=api|tree dir=known why=close`
   — `delete=1` is the pass (`via=none dir=unknown` is the corpse to send).
   The Settings "Data" figure drops by about freedBytes (±blocks).
5. **Shutdown**: use the power tile > Close Bolt. Reopen Settings: Cache <= 5 MB;
   the log's last line before the kill is `storage breakdown phase=shutdown …`.
6. **The divider**: open a page, Split view. Drag the handle: the panes resize
   live; neither pane gets smaller than 120 dp. Long-press the handle: pick
   "Top 30% · bottom 70%". Exit split, split the SAME tab pair again: the 30/70
   comes back (`split ratio … src=restore pair=1`). Rotate the phone: the ratio
   holds (`src=layout` only if the min-pane law had to clamp). Switch workspace
   and back, split again: the last ratio is the default (`src=restore`).
7. **Workspace switch keeps containers + groups** (regression): open two
   containers in a group, switch workspace, switch back: both containers keep
   their logins and the group; the log shows `container close … delete=0 … kept=1`
   only (never `delete=1` on a switch).
8. **The Storage budget row**: Settings > search "Storage budget" > one tap: the
   sheet shows Android Data / Cache and where it lives. Pick 32 MB, Clean now,
   reopen: the figure is smaller; the log has `storage budget set evictTo=32mb
   door=settings` and `storage budget clean door=user`.
Send the DevLog back; `storage breakdown phase=deepReclaim-before` is the
line the next round starts from.

### 0.6 DISAGREEMENTS WITH THE BRIEF (reality wins; noted, not hidden)

- `via=close` -> the line keeps `via=api|tree|gone|none` (the mechanism) and
  adds `why=close` (the trigger). The acceptance is `delete=1`.
- The breakdown prints KB, not MB (a 20 KB vault would read "0 MB"), with the
  brief's class names; `histBlobs` is chars (they live inside tabs.json), the
  other classes are blocks.
- "Orphan hist blobs of dead tabs": blobs are FIELDS of saved tabs, not files;
  the cap applies at the next session write; tabs.json / workspaces.json are
  never rewritten by the deep reclaim (the brief's own NEVER-TOUCH list).
- "Derived filter precompile <=16 MB": the precompile is RAM-only; the cap is on
  the filter files on disk.
- "totalMB must match Android's Data within ±5 %": the definition matches; the
  proof is the owner's Settings figure (step 3).
- "Neither tags nor publishes until the other's review is green": honored —
  see the report's publish status.

### 0.7 THE CODE (anchor-sliced from the live files)

Tab.readProfileList (the Chromium-true reader) + the proof line:
```java
{registry}```
```java
{proof}```
THE CLOSE JOB (the API delete never gated on the dir; measured freed bytes):
```java
{job}```
OUR OWN RECORD (name -> dir at every construction):
```java
{record}```
THE UNTRACKED-DIR SWEEP:
```java
{untracked}```
StorageTruth — the measurement, the classes, the line:
```kotlin
{truth}```
```kotlin
{truthcat}```
```kotlin
{truthline}```
CacheGuard.budgetPass (the true figure, 64/96, oldest-first) + the eviction:
```kotlin
{budget}```
```kotlin
{oldest}```
DeepReclaim.run (the items; never the user's data):
```java
{deep}```
The session's blob total:
```java
{caps}```
SplitRatio (the pure logic) + the handle + the commit/presets:
```java
{split}```
```java
{handle}```
```java
{commit}```
```java
{presets}```
The Storage budget row + its search entry:
```java
{row}```
```java
{index}```
The probes (the nested registry = the behavioural RED on beta105):
```java
{test_nested}```
```java
{test_sweep}```

### 0.8 THE EVIDENCE (scripts/v1437b106/)

- THE PRISTINE RED (static): instant_load_probe_beta106.py on the pristine
  PUBLISHED beta105 tree (94087959):
```
{red_probe}```
- THE PRISTINE RED (behavioural): the round's probes run on the pristine beta105
  worktree (a copy of ContainerRegistryTest that still compiles there — see
  scripts/v1437b106/make_red_copy.py — plus CacheBudgetTest with the NESTED
  fixture):
```
{red_robo}```
- THE GREEN SIDE: the probe GREEN; the Robolectric suite {robo} (beta105's 175
  + ContainerRegistryTest 8 + StorageTruthTest 6 + SplitRatioTest 6 + DeepReclaimTest 2):
```
{probe_green}```
- GATE Ladder (pre-tag): {ladder}
- STATUS: {status}
- PUBLISH TRAIL: SOURCE release {source_release} / RELEASES release
  {releases_release} / CI run {run} / gate slice {gate_slice} / head {head} /
  apk {bytes} B (headroom {headroom}) — the local signed build for device
  acceptance: 2,909,243 B, sha256 in apk_sha256.txt (the CI artifact is built
  at tag time and fills this trail in the records commit).
- apk sha256: {sha256}
- signer cert: {cert}

### 0.9 NEXT-ROUND CANDIDATES

- The owner's `storage breakdown phase=deepReclaim-before` decides the next
  storage move: a `webViewDefault`-heavy floor is main-profile site data (a
  per-site "clear this site's data" door), a `crash`-heavy one is renderer
  crashes to chase, a `dbs`-heavy one is our own history to prune by age.
- The breakdown's `other` class can be split further (bookmarks, offline
  pages, scripts) once a device log says it matters.
- Close Bolt's checklist could offer "evict to <budget> now" (the sheet's
  Clean now does it interactively).
- A per-container "forget this container's site data" action (the owner's
  "close = bye-bye" law, applied to a saved workspace container without
  closing it).
- Freebuff's review of this round (the handoff law's other half).

---

### (history) the beta105 edition follows — Round 4 HOTFIX 14 + THE STORAGE RECLAMATION + CLEANUP ROUND

{rest}"""

# a safe placeholder fill (the template carries literal JSON braces — no str.format)
vals = dict(S)
vals.update({k: str(v) for k, v in TRAIL.items()})
vals["red_probe"] = ev("red_probe_beta106_pristine_beta105_94087959.txt")
vals["red_robo"] = ev("red_robolectric_beta106_pristine_beta105.txt")
vals["probe_green"] = ev("probe_green_worktree.txt")
_l = ev("ladder_pretag.txt")
vals["ladder"] = "PENDING" if _l.startswith("(PENDING") else _l.strip().split("\n")[-1]
vals["sha256"] = ev("apk_sha256.txt")
vals["cert"] = ev("cert_pin.txt")
vals["rest"] = rest
out = HANDBACK
for k in ("red_probe", "red_robo", "probe_green", "ladder", "sha256", "cert", "rest", "robo", "status",
          "source_release", "releases_release", "run", "gate_slice", "head", "bytes", "headroom"):
    out = out.replace("{" + k + "}", vals[k])
for k in S:
    out = out.replace("{" + k + "}", vals[k])
for k in S:
    assert ("{%s}" % k) not in out, "unfilled slice " + k
open("HANDBACK.md", "w", encoding="utf8").write(out)
print("HANDBACK.md rebuilt as the beta106 edition: %d B (%d slices)" % (len(out.encode("utf8")), len(S)))
