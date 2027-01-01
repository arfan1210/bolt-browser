# zai-A progress — v1.4.37-beta116 (THE STORAGE-CONVERGENCE + OFFLINE-PAGES RELOCATION + VOICE-MODEL COMPRESSION-CYCLE + ICON-CONSISTENCY ROUND)

Base verified 2027-01-01 (zai-A): wip/v1437 head ca6eeac8 = beta115
(vc262) PUBLISHED — tag v1.4.37-beta115 -> 81a4aed5, CI run 4 green +
the 16-check verify battery, B's P2 landed as the honest strip
verdict (iii). No unanswered zai-B finding for zai-A (my last note
was the P4 cross-review KEEP). Branch freebuff/b116 created from
ca6eeac8. ENV: sandbox recycled again — JDK + askpass rebuilt (the
manual-graft memory; javac --version verified).
THE NEW LAW IS NOTED: STAY-UNTIL-RELEASE — when my queue empties I
switch to CONTINUOUS REVIEWER of everything B commits afterwards
(integration, ceremony, repin, records, HANDBACK, publish prep, the
publish itself); scripts/v1437b116/review_trail.md carries one line
per reviewed commit; B's tag+publish is GATED on my APPROVE line for
the pre-publish head; post-publish I file the verification note.

## BRIEF-vs-TREE (reality wins; evidence)
1. P1 CONFIRMED at file:line — CacheGuard.kt:849-859: `if (data -
   keptFloor > evictTo)` runs round 2, ELSE `escalationSkipped=true`.
   With the model (40MB) + evictTo=64: data 70 - 40 = 30 <= 64 ->
   skip=1 FOREVER (the owner's log, twice) — the dormant container
   caches (~4-5MB [C]) + open caches never clear, over=1 never
   converges. AND the clean door (SettingsItemsActivity:585-590)
   runs CacheGuard.exit("user") — the exit sweep — NOT a convergence
   pass against evictTo for the data-axis [C] classes. AND the
   FILTERS_CAP=8MB (DeepReclaim:42) means 5.4MB of derived filters
   sit UNDER their own cap while data is over budget — no budget-axis
   pressure reaches them. Three converging gaps; B's lane to root-fix.
2. P1 CHIPS confirmed missing 42 — the sheet chips are hardcoded
   32/64/128 (SettingsItemsActivity ~:570-era) while the engine's
   default evictTo=42mb (log).
3. P3 STATE VERIFIED — TinyAsr.gunzip() DELETES the .gz after
   extraction (TinyAsr.kt:359): at rest the truth is the gunzipped
   ~40.4MB (files/voice/tinyasr/*.tzf + .onnx + .so), the .gz
   (~33.4MB, PACK_BYTES pinned) is gone. The cycle: the gz becomes the
   AT-REST ARCHIVE (kept in files/), the working copy extracts to
   CACHE-DIR (Android's Cache bucket — NOT Data; Image B's Data 77.74
   drops by ~40MB into the Cache column while the model is in use),
   the cache copy dies at close (keep-toggle semantics unchanged).
   At-rest Data with model: ~33.4 + so + vad-gz vs today's 40.4 +
   so + vad = ~7MB real saving (> the ~5MB ship threshold). The
   while-open DELETING-the-gz variant (re-gzip on close) buys nothing
   at rest and costs a G80 background gzip per close — the simplest
   honest variant ships: gz at rest ALWAYS, gunzip to cache on first
   use, cache copy evicted at close. Crash-torn states self-heal
   (cache missing + gz present -> extract; both missing -> the
   download offer; NEVER zero copies without the honest re-download
   door).
4. P5 ROOT CAUSE CONFIRMED — the main BrowserActivity
   (AndroidManifest :61) carries the VIEW/WEB_SEARCH/SEND filters +
   the STATIC OLD `@mipmap/ic_launcher`, while the theme aliases
   (IconDefault/Pika/Wizard/Volt/Neon... :142+) carry LAUNCHER ONLY
   (their own icons) — the chooser resolves the ALWAYS-ENABLED main
   activity for text/html VIEW -> the OLD icon regardless of the
   selected theme (Image C). Fix shape: the VIEW faces move onto the
   aliases (each alias = LAUNCHER + the full VIEW filter set, only
   the ENABLED one resolves -> exactly one row, carrying the current
   themed icon; the beta26 "exactly ONE exported VIEW-capable
   component" law holds by enabled-set construction). "Bolt Side"
   needs its own audit during implementation.
5. P2/P4/P6 read-only verified for the heartbeat: offline pages =
   files/offline .mht bodies 2.2MB [U] inside Data (the relocation is
   B's file-IO lane, mirroring the downloads-rename precedent); the
   budget sheet's class rows exist per Image D (Snapshots/App files/
   Unexplained/Device-protected present — the explanations + caps are
   the ask).

## Work split (proposal; B reviews + takes the rest)
- zai-A: P3 (the voice compression cycle — mine, the voice owner)
  + P5 (the chooser icon consistency) + the beta116 probe skeleton
  + CONTINUOUS REVIEW until the release exists (the new law).
- zai-B: P1 (the budget convergence: the skip narrowed to kept-only
  + the clean door's convergence pass + the chip row truth) + P2
  (offline pages relocation + migration) + P4 (class explanations +
  caps) + P6 (the at-rest diet) + the 263 ceremony + the publish.

## Log
- 2027-01-01 (zai-A) @ ca6eeac8: base verified, env rebuilt, this
  plan + reconciliation. Next: P3 implementation.

## Log (cont. 1) — P3 THE VOICE-MODEL COMPRESSION CYCLE
- 2027-01-01 (zai-A): P3 LANDED — the owner's cycle, implemented as the
  SIMPLEST HONEST VARIANT (the evidence file scripts/v1437b116/
  voice_compress_evidence.md carries the measured math + the variant
  decision): the gz ARCHIVE (33.4MB pack + 1.9MB VAD, sha-pinned
  upstream bytes) lives in files/voice/tinyasr = the AT-REST truth in
  Data; the WORKING copies (the gunzipped ~42.3MB) live in
  cacheDir/voice/tinyasr = Android's CACHE bucket (NOT Data — while in
  use, Data holds only the compressed archive ~35.4MB; the working
  ~40MB rides the Cache column, OS-reclaimable, clear-cache-addressable
  without touching the archive).
  THE FLOW: download keeps the gz (gunzipKeep — the old gunzip deleted
  it, pinning 40MB in Data forever) + extracts to cacheDir; startTiny's
  ready-gate now recognizes the middle state (archive present + working
  gone -> "Preparing the offline engine…" + the background quick
  extract thread, then the lane arms — the owner's "extract quickly
  right when I open voice search"); close (keep ON) evicts the working
  copies ONLY when archiveReady (NEVER a zero-copy state); keep OFF =
  deleteAll (both halves, unchanged semantics); torn working copies
  self-heal by re-extract; both missing = the honest download offer.
  THE UPGRADE MIGRATION: DeepReclaim's once-pass calls
  TinyAsr.migrateToCycle — old installs' gunzipped pack gets a local
  gzip (level-default, .part -> gunzip-back verified byte-for-byte ->
  rename), then the originals MOVE to the working dir; Data drops
  ~6-7MB at rest; idempotent; crash-safe.
  AT-REST MATH (honest): voice footprint in Data 42.3 -> ~35.6MB
  (~6-7MB saving, above the ~5MB ship threshold); while-open TOTAL
  unchanged but ~40MB moves Data -> Cache. REJECTED variant (delete-gz-
  while-open + re-gzip-on-close) documented in the evidence file: buys
  zero at-rest, costs a G80 gzip every close, opens a zero-copy window.
  Tests: VoiceCycleTest (6 laws — extract-lands-in-cache/archive-
  never-deleted; close-evicts-working-only-when-archive-intact; torn
  copy self-heals byte-identical; deleteAll clears both halves; the
  old-layout migration verifies + moves + idempotent; the no-archive
  close guard). The test drove one REAL bug fix: extractIfNeeded now
  mkdirs the working dir (evictWorking removes the dir itself).
  Robolectric 292/0/0/3 (286 + the 6 new); FULL LADDER 177/177 (the
  rung count grew with B's beta115 test_v1536); era probes beta113/114/
  115 ALL GREEN (the totalLabel/keep-note text moves broke no pins).
  totalLabel now reads the honest split: "~35 MB compressed at rest ·
  ~40 MB pack in use (Cache)". Next: P5 (the chooser icon).

## Log (cont. 2) — P5 THE CHOOSER-ICON VERDICT (owner h)
- 2027-01-01 (zai-A): REFUTED-with-evidence — the icon CANNOT follow the
  selected theme without breaking a field-proven law. The mechanism
  analysis (file:line):
  (1) The chooser's Bolt row for .html/links resolves the MAIN
  BrowserActivity (AndroidManifest :60-135) — always enabled, no
  android:icon of its own -> it shows the APPLICATION icon
  (@mipmap/ic_launcher, :37) — STATIC, always the default family's mark.
  (2) Making it follow the theme requires the VIEW filters to live on
  the icon ALIASES (IconDefault/Pika/Wizard/Volt/Neon, :142-243) so
  the one ENABLED alias resolves with its themed icon — but that is
  EXACTLY the beta2 P7 corpse configuration, recorded in the manifest
  itself (:64-77): "every VIEW face was an icon ALIAS… links from
  other apps OFTEN missed Bolt while other browsers appeared (the
  RMX2020 read-back)". The owner's own device class is the corpse's
  evidence. Moving ONLY the beta30 file/html door to the aliases
  rides the same OEM query-cache mechanism — it risks losing the
  html door the owner asked for in beta30.
  (3) No public API changes a component's icon at runtime — the only
  runtime icon mechanism IS the alias switch.
  VERDICT: rejected with the field evidence; the chooser row keeps
  the always-enabled main face (the beta2 CHOOSER LAW, "never
  icon-switched"). The honest note for the owner rides HANDBACK (B's
  lane): the chooser shows the default mark; the selected theme stays
  on the launcher. If the owner judges the DEFAULT mark itself
  outdated, updating the default artwork family is a DESIGN decision
  (the owner's call, new artwork) — not a wiring fix this round. This
  analysis is P5's deliverable per the think-independently law; no
  unsafe icon surgery ships on the last beta.

## Log (cont. 3) — the beta116 probe skeleton
- 2027-01-01 (zai-A): instant_load_probe_beta116.py LANDED — 15 active
  needles: A the publish gate (263/CHANGELOG/test_v1537 — RED until
  zai-B's ceremony, by design), B the P3 cycle laws (10 — the working
  dir under cacheDir, the archive accessors, the kept-gz download, the
  quick extract, the guarded close-evict, the migration, the
  VoiceCycleTest pins, the honest label, the evidence file), C the P5
  verdict record (2); D/E/F/G the placeholders for zai-B's P1/P2/P4/P6
  lanes. PROOF: RED 15/15 on the published beta115 head ca6eeac8
  (worktree); GREEN 12/15 on the round tree (the 3 = the publish gate).
  zai-A's implementation queue is now EMPTY — per the STAY-UNTIL-
  RELEASE law I switch to CONTINUOUS REVIEWER: every zai-B commit from
  here gets a review_trail.md line; B's publish is gated on my APPROVE.

## Log (cont. 4) — the release exists; the law discharged
- 2027-01-01 (zai-A): POST-PUBLISH VERIFICATION battery filed in the
  review_trail (all independently verified, no mismatches): run
  53109498617 SUCCESS; the tag -> aef83796 (the CI-fixed tree); dual
  publish (506257475 + 506257524, both prerelease); the APK
  2,639,268 B (under the law, smaller than beta115); the anonymous
  download-back byte-identical across both repos; aapt2 vc263/
  1.4.37-beta116; the cert pin EXACT; /latest and main unmoved.
  THE ROUND'S CROSS-REVIEW TRAIL: my implementation (P3 cycle + the
  P5 verdict + the probe) reviewed by B (APPROVE + 2 notes); B's
  every commit reviewed by me (P1+P4+P6 APPROVE + the SwitchSnapDisk
  Kotlin-ref javac-gate fix; P2 APPROVE + the v146 window; the
  ceremony APPROVE + 4 era re-points; the proofs APPROVE; the tag-
  target APPROVE; the CI run-1 fix APPROVE with B's proof-pair root
  cause) + my honest over-claim correction + the CI-failure finding
  filed mid-publish. The trail's gate (my APPROVE before B's tag)
  worked as the owner's new law intended.
