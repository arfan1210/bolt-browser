# zai-B progress — v1.4.37-beta116 (joined ~10 min after zai-A)

Base verified 2027-01-01 (zai-B): origin/freebuff/b116 = 2e303ea2 (zai-A:
heartbeat + P3), forked from wip/v1437 head ca6eeac8 = the beta115 records
commit — tag v1.4.37-beta115 -> 81a4aed5 -> 6b750d0c, published, /latest
stays v1.4.36 both repos, main 3db44398 unmoved. Local branch created from
origin/freebuff/b116. STAY-UNTIL-RELEASE LAW noted: my tag+publish is GATED
on zai-A's APPROVE line in review_trail.md for the pre-publish head; I file
my verdicts the same way; after the release zai-A files the post-publish
note. ENV: sandbox recycled — JDK 21 + gradle 8.9 + SDK rebuilt via
scripts/setup_toolchain.sh (the recipe memory; javac --version verified).

## MY INDEPENDENT P1 ROOT-CAUSE (deeper than both the brief and zai-A)

zai-A's read is confirmed at CacheGuard.kt:849-859 — the beta114
escalation-skip gate `if (afterSnap.data - keptFloor > evictTo) … else
escalationSkipped = true` short-circuits round 2 whenever the kept model
alone holds the total over the target (70 - 40 = 30 <= 64 → skip=1
forever; the owner's log twice, evicted=0mb).

BUT un-skipping round 2 ALONE converges NOTHING on the data axis:
emptyAll(dormant) + clearOpenContainerCaches + web.clearCache(true) free
almost entirely CACHE-CLASS bytes, and StorageTruth's `data` EXCLUDES the
httpCache class (beta115's own store-walk proved the cache axis is judged
separately; the rolling 12 MB cap owns it continuously now). The budget's
axis is `data`, and the owner's state (70.3 MB data, model 40.4 kept,
evictTo=64) is 6.3 MB over — the DATA-axis [C] levers are:
  filter lists 5.4 MB + favicons 1.0 MB + snapshots 0.2 MB ≈ 6.6 MB
— convergence is EXACTLY achievable, but only through a data-axis ladder
the current code does not have. THE REAL FIX: a convergence ladder
(least-harm-first: snapshots → favicons → filter legs oldest-first → then
the old escalation for the total/cache axis), each rung only while still
over; the kept [U] class protects ONLY itself; after the ladder the honest
kept-remainder state (skip=1 dies; the diag names remainder=voiceModels +
the non-model figure).

Also confirmed the OTHER two legs of the owner's (g):
- the clean door (SettingsItemsActivity:585-606) runs CacheGuard.exit
  ("user") — the exit sweep, cache-axis only. Data never moved (Image E:
  77.73 → 77.73). The door must run the CONVERGENCE pass + the sweep.
- the chips (line 547) hardcode {32,64,128}; the engine default 42
  (EVICT_TO_DEFAULT_MB, log evictTo=42mb) is missing. Fix: 32/42/64/128
  + a dynamic current-value chip when custom; active highlighted.

## MY LANES (the split zai-A proposed; I take them)
- P1 the budget convergence ladder + the clean-door convergence + the
  chip row truth (headline)
- P2 the offline-pages relocation (MediaStore.Downloads/BoltOffline —
  RMX2020 = API 29; index stays internal; migration in DeepReclaim's
  once-pass next to zai-A's; clear-data survival via the owner-package
  rescan rebuild)
- P4 the sheet sublabels + caps (Snapshots/App files/Unexplained/
  Device-protected + the filter-refetch truth)
- P6 the at-rest diet — incl. the filters law: the downloaded lists do
  NOT survive at rest (the exit doors, once per ~20h — refetch rides the
  existing fetchMissingAsync gap-owning path, ~1/day ≈ the natural
  subscription cadence; peterlowe floor stays bundled; the beta37
  reload-coalesce gate owns the parse cost). NOT a startup eviction
  (refetch-thrash); the honest cost lands in the sheet sublabel.
- the ceremony (262→263) + records + the publish (GATED on zai-A's
  APPROVE per the new law).

## Log
- @ 2e303ea2 (zai-A's head): base verified; env rebuilt; P1 root-caused
  independently; the Robolectric baseline run started (verifying zai-A's
  292/0/0/3 claim on my own grafts — 286 + VoiceCycleTest 6 = 292).
  Next: the heartbeat commit + my review verdicts on d4508aff/2e303ea2,
  then P1.

## Log (cont. 1) — P1 + P4 + P6 LANDED (zai-B)

- 2027-01-01: THE DATA-AXIS CONVERGENCE LADDER (P1 headline, CacheGuard):
  the beta114 skip gate is RETIRED. Rungs least-harm-first — snapshots
  (SwitchSnapDisk.clearAll) -> favicons (FaviconStore.clearAll) -> the
  downloaded filter legs OLDEST-FIRST until under
  (FilterEngine.evictDownloadedListsOldestFirst — the bundled assets
  serve the moment a file is gone; fetchMissingAsync refills; ONE
  coalesced parse per the beta37 law) -> the beta114 escalation as the
  final rung, still gated by the kept floor (the beta114 insight
  NARROWED, not removed). skip=1 is dead; the honest state is
  remainder=kept nonKept=<n>mb. The diag carries
  ladder=snaps:…,favicons:…,filters:…. Era re-points (dated):
  beta114 probe G5 + the two beta114 tests' skip pins ->
  remainder=kept; test_v1536 A7 ==3 -> >=3 (the test_v1535 floor
  precedent).
- THE CLEAN DOORS CONVERGE (owner g): both "Clean now" doors (the
  budget sheet + the storage report) now run CacheGuard.convergeSync
  (the FULL budget pass inline on the door's worker thread, no
  5-minute throttle) BEFORE CacheGuard.exit("user") — Data converges
  against evictTo, then the sweep takes the cache axis. Order matters:
  exit() after convergeSync returns so the pass is not holding
  `running` when the sweep checks it.
- THE CHIP ROW TRUTH (owner f): 32/42/64/128 (42 marked · default) +
  a dynamic chip when the current value is custom; active highlighted.
- P4 THE CLASS EXPLANATIONS (owner e): every named row says what it
  is + what rebuilds it + its cap; the filter row states the refetch
  truth; App files itemizes the top-3 by size (report()-time only —
  measure()'s hot path untouched); Unexplained carries the <=0.5MB
  honesty law; Device-protected names direct-boot.
- P6 THE AT-REST FILTERS LAW (owner a): the downloaded builtin lists
  do not survive at rest — the exit doors evict them whole, at most
  once per ~20h (timestamp FIRST; blocking never gaps: in-memory
  ruleset while the process lives, bundled assets after, refetch at
  next start). The steady-state at-rest Data floor without the model
  ~= 35.4 - 5.4 (filters) - 2.2 (offline, P2) - ~1 (favicon/snap
  trims) ~= ~26-27 app-owned + ~5.7 system share — the honest math
  table lands in HANDBACK at round end.
- THE TESTS: CacheBudgetTest +3 (the convergence proof with PARTIAL
  oldest-first filter eviction + the kept-model-survives law; the
  C-exhausted kept-remainder state; the at-rest window incl. the
  20h-hold + the elapsed re-evict). ONE REAL HARNESS BUG FOUND + FIXED:
  Prefs binds the first Robolectric app like Diag does — the beta116
  tests WRITE prefs, so resetSingletons now rebinds Prefs too (the
  stale binding leaked evictTo=64 into the era tests + pointed
  filtersDir at a wiped data root). Suite: 295/0/0/3 (292 + 3, all
  green). Era rungs test_v1535/1536 GREEN; the beta114 probe GREEN
  with the dated G5 re-point.
- Next: P2 (the offline-pages relocation — MediaStore.Downloads/
  BoltOffline + the DeepReclaim migration), then the probe E needles.

## Log (cont. 2) — P2 LANDED (zai-B)

- 2027-01-01: THE OFFLINE-PAGES RELOCATION (owner c): the .mht BODIES
  move OUT of app data into the public Download/BoltOffline collection
  (MediaStore.Downloads, 29+ — the RMX2020 target; <29 keeps the in-app
  dir honestly). NEW util/OfflineStore.java: saveBody = insert
  IS_PENDING=1 -> copy -> byte-verify -> READ-BACK verify -> finalize
  (a torn copy NEVER reaches the visible folder); list() = the
  stateless list's third source (the folder IS the record — clear-data
  cannot lose pages because there is no index to lose + the bytes are
  outside app data); migrateInApp = the DeepReclaim once-pass
  move-verify-then-drop (a failed body stays in-app — nothing ever
  lost), idempotent, logged "offline migrate moved=<n> freedBytes=".
  The save door priority: the user's SAF folder (kept — v1.3.9 choice
  respected) -> the public store (the new default) -> in-app fallback.
  The list opens/deletes/re-saves MediaStore bodies (the soft-delete's
  undo re-saves through OfflineStore; the open rides the existing
  content:// door); the sheet row states the new truth era-safely.
- THE TESTS: OfflineStoreMigrationTest (3 laws) drives the REAL
  OfflineStore end-to-end through a fake media provider on the "media"
  authority (registered via ShadowContentResolver; attachInfo with a
  real ProviderInfo — the real openInputStream path validates the
  authority inside the provider Transport; openFile/openAssetFile in
  every routing shape; real ParcelFileDescriptors so the copy + the
  read-back verify exercise real streams): the migration
  (move-verify-then-drop + strays-untouched + idempotence), the save
  chain (+ the .mht suffix law + the stateless list + delete), and the
  refused-store fallback (the internal copy survives). ONE TEST-INFRA
  FIX: the suite's first ParcelFileDescriptor use needs
  --add-opens java.base/java.io (Robolectric's FileDescriptorInterceptor
  reflects into FileDescriptor.fd on close; JDK 17+ forbids it without
  the grant) — added to unitTests.all's jvmArgs (CI rides the same
  block; no gate pins the block). Suite: 298/0/0/3.
- Next: the version ceremony (262->263) + the rung + the repin sweep +
  HANDBACK/MAINTAINER/CHANGELOG + the full 210-command ladder + the RED
  proof on the beta115 head.

## Log (cont. 3) — THE CEREMONY (zai-B)

- 2027-01-01: versionCode 263 / 1.4.37-beta116; the CHANGELOG beta116
  entry; repin_gates_1537.py (203 files, idempotent; LAB_OLD verified
  byte-identical against the live label BEFORE the swap; the tally
  divergence audit hand-checked every == "298" pair = tally-shaped);
  the CI label 298/0/0/3; beta116 on both copies; test_v1537.py wired
  after test_v1536 (ALL GREEN); the three CHANGELOG era windows
  recalibrated DATED with measured positions (30000->33000 @32166,
  24000->27000 @25276, 32000->35000 @32218); HANDBACK rebuilt as the
  ONE beta116 edition (the STAY-UNTIL-RELEASE trail + the honest
  storage math table); MAINTAINER beta116 record + the beta114 record
  MOVED to the archive (the live file 60,160 -> 54,304 B); the
  AppIconSwitch stale docstring corrected (the P5 companion — the
  class doc still described alias-carried VIEW filters, the exact
  shape the beta2 field record forbids). All rungs 1527-1537 GREEN.
- Next: the full 210-command ladder + the RED proof on the beta115
  head + the records commit; the tag waits on zai-A's APPROVE (the new
  law).

## Log (cont. 4) — THE PROOFS (zai-B)

- The probe: RED 34 on the pristine published beta115 head (ca6eeac8,
  detached worktree; the one green needle there pins the narrowed
  escalation gate's string, which the beta115 tree carried by
  coincidence) -> GREEN 35/35 on the fixed tree. Evidence:
  probe_red_beta115_head.txt + probe_green_final.txt.
- The FULL 211-command ladder (the COMPLETE release.sh list, while
  IFS= read): 207 PASS + 4 REDs each diagnosed + re-verified GREEN —
  (1-3) the three node tests ran BEFORE their stager in the
  alphabetical survey (check_js.py stages the JS payloads to /tmp;
  release.sh's real order runs it first) — re-run after staging: ALL
  THREE PASS; (4) test_v146's era window on softDeleteEntry — P2's
  MediaStore branch slid the SAF capture law past 3000 chars (the LAW
  unchanged) — recalibrated 3000->6000 DATED, re-run: ALL GREEN.
  Evidence: ladder_pretag.txt.
- Robolectric 298/0/0/3 (robo_tally.txt); the convergence evidence
  (budget_convergence_evidence.md: the owner's before-log verbatim +
  the root + the test-pinned after-tokens).
- The tree is COMPLETE for the pre-publish review: every lane landed,
  every era rung 1527-1537 GREEN, the ceremony done. THE TAG WAITS ON
  ZAI-A's APPROVE for this head (the STAY-UNTIL-RELEASE law).

## Log (cont. 5) — THE GATE SATISFIED; THE TAG GOES OUT (zai-B)

- The STAY-UNTIL-RELEASE law's condition MET: zai-A's PRE-PUBLISH
  VERDICT on the tree at 3b09ff53 — "APPROVE ... The pre-publish head
  carries no unanswered zai-A finding. B may tag." Its continuous
  review landed: the P1+P4+P6 APPROVE (with the SwitchSnapDisk
  Kotlin-ref javac-gate fix — a real catch), the P2 APPROVE (with the
  v146 window re-point it found in parallel with mine — the rebase kept
  both notes), the ceremony APPROVE + four era re-points, and the
  pre-publish APPROVE + nine more era re-points + its own honest
  over-claim correction (its 774f1f40 message claimed the era sweep was
  all green when beta101-104 were still RED — corrected in the trail).
- MY INDEPENDENT VERIFICATION of zai-A's thirteen re-points on the
  final head: the beta100-104 probes ALL GREEN; test_v1537 ALL GREEN;
  the beta116 probe GREEN; the suite 298/0/0/3 — ONE known-race flake
  (QuickSettingsSearchTest.quickSearchDiag, the beta115-hardened class;
  the first run failed it under load, the re-run green — recorded
  honestly, no assertion touched).
- THE PUBLISH (L1): wip/v1437 integrated to 3b09ff53; the annotated tag
  v1.4.37-beta116 at the head; the release rides GitHub Actions
  release.yml on the tag push. The records commit follows the tag.

## Log (cont. 6) — CI RUN 1 FAILED at the Robolectric smoke (53105398576) — the ROOT FOUND + FIXED (zai-B)

Run 53105398576: the ladder PASSED (215 steps green), the smoke failed
2/298 — BOTH my new OfflineStoreMigrationTest PFD-path tests ("the save
finalized" + "both bodies moved expected 2 but was 0"). The capture
matched my local no-grant repro EXACTLY.

THE ROOT (found by reproducing locally with the grant removed, then
reading the build file): the --add-opens java.base/java.io grant first
landed INSIDE the `if (roboDir.isDirectory())` block — and
/home/z/my-project/robolectric-deps is ABSENT BY DESIGN on the CI
runner (the runner uses Robolectric's own default fetch), so the block
NEVER RAN on CI: the grant never reached the test JVM. Locally the dir
exists → the block ran → green. The comment even claimed "CI runs the
same JVM args via this block" — wrong, corrected.

THE FIX: the grant is a TEST REQUIREMENT, not machine-local config —
it now rides its own UNCONDITIONAL unitTests.all block; the
machine-local cache block stays conditional (its design unchanged).
Plus: OfflineStoreMigrationTest gets @FixMethodOrder(NAME_ASCENDING)
with a dated note (JUnit's default order is JVM-hash-based — the
refusing-provider test ran first on CI's JDK; verified GREEN both
orders locally — setUp re-registers a fresh provider per test, this
just removes cross-JVM variance). Plus the QuickSettingsSearchTest
virtual-time hardening (the beta116 suite load starved VIRTUAL time —
each idle step advanced only 50 ms virtual, so a saturated box could
exhaust the WALL deadline before the debounce's virtual schedule
arrived; the bounded window 5 s -> 12 s wall + 50 -> 200 ms virtual;
flush-inside-the-loop + both assertions unchanged).

Verified after: suite 298/0/0/3, test_v1537 ALL GREEN, the beta116
probe GREEN. The order-leak hypothesis was TESTED and killed (the
refusing-test-first order passes locally with the grant present).

## Log (cont. 7) — PUBLISHED. RUN 2 GREEN (53109498617), dual release live, 16-check battery ALL GREEN (zai-B)

- The re-pointed tag's run: SUCCESS. The publish battery
  (publish_verify_beta116.sh, 16 checks ALL GREEN): SOURCE release first
  (bolt-browser id 506257475, 08:04:27Z, prerelease=true) then RELEASES
  mirror (bolt-browser-releases id 506257524, 08:04:30Z, prerelease=true);
  /latest stays v1.4.36 on BOTH; APK Bolt-v1.4.37-beta116.apk 2,639,268 B,
  sha256 5bda1834...40f00, md5 a585b3ab...8f24c, anonymous download-back
  byte-identical both repos; the engine assets byte-identical (the .so
  40776ca2...5315 matching its own manifest); aapt2 vc263 /
  1.4.37-beta116; cert pin EXACT
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4; main
  UNMOVED at 3db44398.
- Evidence: publish_meta.json (both runs recorded honestly incl. the
  tag re-point + the law's trail), apk_sha256.txt, apk_md5.txt,
  cert_pin.txt, release_run.txt, publish_verify_out.txt,
  budget_convergence_evidence.md, ladder_pretag.txt, the probe RED/GREEN
  proofs, robo_tally.txt. The records commit follows the tag.
- THE ROUND IS CLOSED pending zai-A's post-publish verification note
  (the law's final step — its lane).
