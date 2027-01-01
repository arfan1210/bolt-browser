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
