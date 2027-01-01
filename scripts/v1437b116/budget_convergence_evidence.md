# budget_convergence_evidence.md — v1.4.37-beta116 (P1, zai-B)

## BEFORE (the owner's verbatim beta115 log — three Clean taps, door=user)

```
01-01 11:10:26.426 cache guard exit door=user 0mb freed=7mb freedBy=cache:0mb,appcache:7mb,... files:voice=40mb | files:filters=5mb | files:offline=2mb
01-01 11:10:28.284 cache guard exit door=user 0mb freed=0mb freedBy=cache:0mb,appcache:0mb,...
01-01 11:10:29.405 cache guard exit door=user 0mb freed=0mb freedBy=cache:0mb,appcache:0mb,...
01-01 11:15:32.487 storage budget total=70mb over=1 evicted=0mb after=70mb orphans=0 dormant=5 open=1 overAfter=1 cache=8mb oldestFirst=0mb biggest=voiceModels keep=voiceModels skip=1 blocks=1 evictTo=64mb warn=96mb
01-01 11:28:33.223 storage budget total=70mb over=1 evicted=0mb after=70mb orphans=0 dormant=5 open=1 overAfter=1 cache=8mb oldestFirst=0mb biggest=voiceModels keep=voiceModels skip=1 blocks=1 evictTo=64mb warn=96mb
```

Image E after the 64 MB clean: Total 90.89 / Data 77.73 / Cache 6.89 —
Data UNCHANGED. The clean door ran the EXIT SWEEP (cache axis only);
the budget pass froze at the beta114 skip gate
(`if (afterSnap.data - keptFloor > evictTo) … else escalationSkipped = true`
— 70 - 40 = 30 ≤ 64 → skip=1 forever, evicted=0mb, twice).

## THE ROOT (deeper than the pre-read)

Un-skipping the old round 2 alone converges NOTHING on the data axis:
its levers (emptyAll(dormant), clearOpenContainerCaches,
web.clearCache(true)) free CACHE-CLASS bytes, and StorageTruth's
`data` excludes the httpCache class (StorageTruth.kt:419-422 —
`if (k == "httpCache") s.cache += v else s.data += v`). The budget's
axis is `data`, and the owner's over-amount (70.3 - 64 = 6.3 MB) is
exactly coverable by the [C] DATA classes: filter lists 5.4 + favicons
1.0 + snapshots 0.2 ≈ 6.6 MB — a ladder the code never had.

## AFTER (the beta116 law — the Robolectric proofs, CacheBudgetTest)

### budgetLadder_convergesDataWithKeptModel_filtersOldestFirst — PASS
The fixture mirrors the owner's state: model kept (40 MB, deliberate
[U]), dormant profiles' IndexedDB ([U] mass), snaps 0.22 + favicons
1.0 + three filter legs 4/2.5/1.3 MB staggered by mtime, evictTo=64.
The pass asserts the EXACT convergence shape:
- the diag carries `storage budget total=` + ` ladder=snaps:<n>kb,favicons:<n>kb,filters:<n>kb`
- ` overAfter=1 ` is GONE (converged) and ` skip=1` never appears
- the STALEST leg is deleted, the mid + NEWEST legs SURVIVE (partial
  oldest-first — never whole under pressure)
- the kept model file SURVIVES (a kept [U] class protects only itself)
- every IndexedDB store survives; the favicon class cleared (rung 2)

### budgetLadder_cExhausted_namesTheKeptRemainder_escalationStaysGated — PASS
At the 42 MB default with the model kept, the [C] classes exhaust and
the diag names the honest state: ` overAfter=1 ` + ` keep=voiceModels`
+ ` remainder=kept` + ` nonKept=<n>mb`; the escalation stays gated
(the non-kept data is under evictTo — thrashing the live session buys
nothing; the beta114 insight narrowed, not removed); the model + all
[U] data survive.

### atRestFiltersLaw_evictsOncePerWindow_atTheExitDoors — PASS
The downloaded leg dies at the exit door (`filters atrest evict
freedBytes=… nextLaunch=refetch`); the user's own custom list is NEVER
touched; the ~20h window holds on the second exit (the leg survives);
the elapsed window (pref rewound) evicts again.

## THE CLEAN DOOR (the owner's (g) acceptance)

Both "Clean now" doors now run `CacheGuard.convergeSync` (the FULL
budget pass — round-1 pressure + the ladder + the gated escalation —
inline on the door's worker thread, no 5-minute throttle) BEFORE
`CacheGuard.exit("user")` (the order matters: the sweep must not find
`running` held). With the model kept + evictTo=64, the door converges
Data (overAfter=0); the sweep then takes the cache axis; the sheet
refreshes from StorageTruth.report.

The device checklist carries the live-log acceptance (checklist item 1).
