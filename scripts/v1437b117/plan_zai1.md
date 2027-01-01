# plan_zai1.md — v1.4.37-beta117 PHASE 0 (ZAI-1; NO CODE YET)

Base verified 2027-01-01: freebuff/b117 created from wip/v1437 head b539b4cc
(= the beta116 records head; tag v1.4.37-beta116 -> 6449b155 -> aef83796,
APK 2,639,268 B, run 53109498617; main 3db44398 unmoved). I created the
branch — so by the brief's rule I am ZAI-1 (never tag/publish); the other
agent is ZAI-2, the sole publisher.

THE PRIME LAW governs everything below: "Performance is not worth
sacrificing." Where one of MY beta116 laws bought storage with browsing
feel, it is reverted or re-engineered here — named honestly.

## P1 — THE 6-MINUTE FIRST LOAD: both halves (owners a+b)

### Half (i) — the at-rest filters sweep (REVERT). CacheGuard.kt:364-380
The beta116 "AT-REST FILTERS LAW" block inside exit(): once per ~20h it
calls FilterEngine.evictDownloadedLists at every exit door. The owner's
log: "filters evict files=12 freedBytes=15167488 rederive=asset-then-update"
at 16:26:59 — 15 MB of updated lists deleted at close. The next cold start
therefore begins from the ASSET FLOOR ("filters ready rules=4174 ms=196
gen=1 ... state el=asset"), and every leg re-downloads in front of the
first navigation. FIX: delete the block (+ the AT_REST_FILTERS_MS constant
at :163). evictDownloadedLists / evictDownloadedListsOldestFirst stay —
they are the explicit Clean door's rungs. Dated revert note in HANDBACK.

### Half (ia) — the STARTUP LADDER also eats favicons + snapshots (owners a)
The same startup log: "storage budget total=56mb over=1 ... ladder=snaps:4kb,
favicons:8kb,filters:0kb ... keep=voiceModels remainder=kept" + "favicons
clear freedBytes=8192". With the archive (36 MB) + site data (21 MB) over
the 42 MB default, EVERY automatic pass (startup + the 5-min mid-session
audit, CacheGuard.kt:926-941) runs the data-class rungs — and since
convergence is impossible (remainder=kept), it evicts for NOTHING: the
favicon store is held at 36 KB (was ~1 MB) and the snap disk at 1 file
(was 20). That is the favicon/snapshot gut — not a beta115 cap, the beta116
ladder mis-firing. FIX (the PRIME LAW's cleanest reading): AUTOMATIC passes
never evict the [C] DATA classes (snaps / favicons / filter legs). The
data-axis ladder runs ONLY on the explicit user Clean (convergeSync — the
owner's (g) convergence stays, 64 MB -> over=0). Automatic passes keep
round 1 (cache-class pressure: orphans, the 8 MB filters cap, dormant
oldest-first) + the honest kept-remainder diag. Shape: a `user` flag
through run()/budgetPass(); convergeSync passes true, check() passes false.

### Half (ii) — the first-run re-warm chain runs IN FRONT OF the nav
FilterEngine.java: firstLanding -> `new Thread(() -> get().load(app))`
(:2844/:2883 — an immediate full parse); every later landing ->
requestReload("first-run") (:2847/:2886); the settle ->
requestReload("first-run-settle") (:2901). requestReload's debounce
RE-POSTS on every request (:1624-1659) — so twelve legs landing over ~4
minutes keep sliding the 8 s window (the log's seven "filters coalesce
reason=first-run" lines 16:18:35-48) and then re-parse gen3 (1.35 s),
gen4 (13.7 s — HaGeZi 242K rules / 5.4 MB), gen5 (8.5 s). load() is
`synchronized` (:2948); consults during those windows read avgNs=5.8-9.0 ms
(vs ~0.5 ms settled) — I must VERIFY in-lane whether the consult path
shares load()'s monitor (the first hour's job); if it does, every request
blocks behind a 13 s parse and that is the stall-retry/overlay trigger
("stall retry 25000ms" 16:15:16, "stall overlay" 16:15:44, first commit at
373,614 ms). FIX SHAPE:
  (1) gen1 = on-disk lists when present (fast path), else the asset floor;
  (2) the first-run chain does ONE reload after the WHOLE run settles —
      no per-landing immediate parse, and the debounce anchors to the FIRST
      request (a window cap) so a slow landing run cannot slide it forever;
  (3) parse into a fresh immutable rule set and swap a volatile reference —
      consults never wait on the builder (this is the structural fix for
      avgNs; it also honors the beta37 reload-coalesce law);
  (4) never a stall retry/overlay because of a filter gen swap; the first
      nav never waits on filters (verify the request path's ready-wait —
      bound <= ~300 ms if one exists).
HONEST UNKNOWN: qwen.ai's own first-byte time is in the same window; I
cannot separate the site's slowness from the consult blocking on this log
alone. The lane adds a diag line "filters swap gen=<n> ms=<n> consultMaxNs="
so the next device log proves it either way.

## P1.3 / P1.4 — favicons + snapshots
No separate fix once (ia) lands: FaviconStore's 1 MB LRU (sweepOverBudget)
and SwitchSnapDisk's 20-file / 8 MB caps are intact in the tree; they were
being cleared by the ladder. Probe pins: no clearAll call from an automatic
pass; the caps unchanged. (If the peer prefers a narrower fix — "run the
[C] rungs automatically only when they can reach the target" — note it
still evicts the 5.4 MB of lists at EVERY startup in the owner's 64 MB
case, re-triggering half (i). The explicit-only rule is the one that
satisfies the prime law without per-case reasoning.)

## P2 — THE PRESET SCHISM (owner c)
Two surfaces read ONE pref (filterPreset): the shield pill writes
["", "fast", "strong", "ultra"] (BrowserActivity.java:34709-34710); the
deep page renders rows "Low" = id "fast" and "uBlock" = id "ublock"
(FilterListsActivity.java:78-83, presetRow :171-185). Image B's DOUBLE
checkmark: with preset="ublock" (the log's "preset=ublock") the uBlock row
checks by id; the Low row's check must come from a custom/balanced
fall-through in presetRow's caller — verify at :66-97 in-lane. The engine
knows fast / balanced(legacy) / strong / ultra / ublock (FilterEngine
:362-395) and ultra's set is its OWN (hzpro is in neither strong nor ultra).
FIX: the enum becomes off / low / strong / ultra everywhere —
  - "low" = the old "fast" set (FAST_SET; already labelled Low);
  - "strong" unchanged;
  - "ultra" = the FULL set the old "ublock" had (every built-in) —
    ULTRA_SET becomes every-built-in (the owner: "Currently only uBlock
    turns on all the filters");
  - "ublock" retired as a stored value (presetListOn keeps it as a legacy
    alias resolving to ultra — the balanced-arm precedent);
  - the deep page renders FOUR radio rows Off / Low / Strong / Ultra
    (exactly one checked: r.checked = id.equals(preset) with no
    fall-through), section "Lists in <Preset>", manual deviations marked;
  - the shield pill's four stops keep the engine ids ("", "low", "strong",
    "ultra");
  - Prefs.filterPreset() migrates on read: ublock->ultra, fast->low,
    balanced->strong (existing), ultra->ultra; diag "preset migrate
    old=<x> new=<y>"; every diag/summary prints the unified name.
ERA PINS: many rungs pin "fast"/"ublock"/"ultra" literals (the beta72-89
preset laws, the ad-probe "preset=ublock" shapes, test_v14xx shield
gates) — each gets a dated re-point; never weakened. Risk: the strong
tier's list set must stay byte-identical (the beta88 monotonicity walk).

## P3 — VOICE AT-REST TRUTH (owner d) — MEASUREMENT FIRST
The 74 MB row: SettingsItemsActivity.java:1167 sums TinyAsr.diskBytes
which (TinyAsr.kt:330) counts archive (files/) + working copies (cacheDir)
— two storage classes added into one scary number. The archive relocation
(gz to public Download/BoltVoice via the OfflineStore pattern; working
copies in cacheDir only while running; .so + sizes.json stay in files/ —
the .so needs a real path to dlopen, ~1.8 MB, stated honestly) is the
shipped variant IF the measurement says what I expect: INT4 weights are
near-incompressible. ANDROID RUNTIME FACT: the platform ships gzip/deflate
only — zstd/brotli/xz would need native libs (APK size) — so the honest
comparison is gzip vs the theoretical floor. The measurement table lands
in scripts/v1437b117/voice_compress_evidence.md either way (in flight: the
real en-ru-uk .tzf, gzip -9 / xz -9e / zstd-19 / brotli-q11 where the
sandbox has them). Clear-data survival consequence to design honestly:
after Clear data the keep-toggle pref is gone while the archive survives
in Download/BoltVoice — the next start must RE-ADOPT the orphan (scan the
folder for the pinned pack sha; diag "voice archive adopt=1"), never
re-download 33 MB that is already there.
Row math: "TinyASR — 0 MB app data · archive 33 MB in Download/BoltVoice ·
~40 MB cache while open". The wrapping "Downlo ad" pill (SettingsItems
Activity.java:772-era, three pills sharing a row): size pills to content
with min widths; no label wraps mid-word.

## P4 — NON-VOICE AT-REST DIET (owner e): 21.5 MB app-owned
Shutdown breakdown minus voice: webViewDefault 6,020 KB, profiles 4,584,
localStorage 2,512, sharedProto 1,048, other 1,199, histBlobs 660,
trulyUnknown 608, deDir 452, noBackup(.webview) 4,112 at shutdown (8 KB at
startup — a session artifact). HONEST READ: after the exit sweep the 6 MB
webViewDefault is NOT the cache dirs (those are emptied) — it is Cookies /
Web Data / Network state / Visited Links / Top Sites and friends; the
device gives no child breakdown. FIX SHAPE: (1) itemize webViewDefault +
profiles + deDir children in the storage sheet (the P4 explanation law) so
the next log names the bytes; (2) extend the deep site-data diet to the
pruneable Chromium DBs that hold no login (Visited Links, Top Sites,
Network Action Predictor, Session Storage — cookies/local storage keep the
beta109 login law); (3) shared_proto_db / deDir itemized + capped. TARGET
FEASIBILITY (stated plainly): <=14 MB app-owned is plausible only if the
login jars are small on the device; logins are never touched, so the
floor is whatever they weigh — I will report the honest number, not
promise the target.

## P5 — FILE DOORS + ICON IDENTITY (owners f+g)
The beta116 refusal was wrong in scope: the beta2 record (AndroidManifest
:67-78) is about the "Open link with" resolver — alias-carried VIEW
filters made LINKS miss Bolt. The FILE doors are a different filter set
(no BROWSABLE, file/content schemes + mimes). FIX: the text/html file door
MOVES off the main activity (:99-105) onto the five themed aliases; the
aliases gain: application/xhtml+xml; message/rfc822 + multipart/related +
application/x-mht + application/octet-stream with pathPattern .*\.mht /
.*\.mhtml (MiXplorer's unknown-mime case); text/plain; image/svg+xml.
http/https LINK filters STAY on the always-enabled main face (the beta2
law untouched). Bolt already opens .mht by intent (BrowserActivity:1072
"from the Saved pages list or other apps"); PDF is NOT claimed (no
renderer — "never claim types it can't open"). INVARIANT: exactly one
alias enabled (AppIconSwitch.apply's enable-first ordering, AppIconSwitch
.kt:159-182; IconDefault ships enabled=true). Diag "icon theme apply
aliases=5 fileDoor=alias linkDoor=main".
RISK (named): the RMX2020 resolver's alias handling for FILE intents is
unproven on device — if the .html chooser loses Bolt, the fallback is the
in-app file door (Bolt's own file picker) and a one-line revert. The
probe pins the manifest placement so the beta2 boundary is explicit.

## P6 — small sweep
"longpress reason=hold-off" = the beta114 hold-dark-fix toggle (default
OFF, the owner's own ask) doing its job — a text selection happens instead
of the popup; not a defect, recorded. "reason=no-anchor" = nothing under
the finger. PSS 533 MB during a voice session: noted, not chased.

## PROPOSED LANE SPLIT (for the trail)
- ZAI-1 (me): P1 (all — the headline; the reverts are of my own beta116
  code) + P2 (same FilterEngine surface as 1.2) + P6.
- ZAI-2: P3 (voice archive + row + pill) + P4 + P5 + the ceremony +
  the SOLE publish.
- The probe skeleton: whoever lands first writes the file; needles land
  per lane. The pre-publish gate is mine to give/receive as ZAI-1.
