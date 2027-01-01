# lanes_zai1.md — v1.4.37-beta117 — ZAI-1's lanes for the records (HANDBACK / CHANGELOG / MAINTAINER)

ZAI-1 = P1 (the performance restoration) + P2 (the preset unification) + P6.
ZAI-2 is the SOLE publisher; this file is lane text for the one beta117 HANDBACK edition.

## P1 — THE PERFORMANCE RESTORATION (the prime law: "Performance is not worth sacrificing")

The owner's beta116 field log: a 373,614 ms first commit, "stall retry 25000ms",
"stall overlay", favicons held at 8 KB, snapshots at 1 file. Two causes, both
beta116 storage laws of mine:

1. **THE LISTS DIED AT EVERY AUTOMATIC DOOR.** DataWipe's exit evict (beta107),
   CacheGuard's round-1 8 MB cap door and DeepReclaim's two upgrade blocks all
   deleted the downloaded lists (~15 MB) — so every cold start began on the
   4,174-rule asset floor and re-downloaded everything in front of the first
   navigation. **REVERTED (5dd94f88):** no automatic door evicts filter lists.
   The exit line now measures: `exit filters kept=1 bytes=<n>`; the budget line
   carries `filters=<mb> filtersCap=auto-off`. The explicit Clean door
   (`convergeSync`) is the ONE evictor — the owner's convergence (64 MB ->
   over=0) still works there.

2. **THE FIRST-RUN RE-WARM CHAIN RAN IN FRONT OF THE NAV.** Twelve legs landing
   over ~4 minutes each re-posted the 8 s reload debounce and re-parsed the
   engine three times (1.35 s / 13.7 s / 8.5 s). **FIXED (feb38384):**
   - THE ANCHORED FIRST-RUN WINDOW: a first-run landing never re-posts — the
     run fires 8 s after the FIRST request of the pending run (a family change
     re-anchors; every other reason keeps the beta37 settle law byte-identical).
     `FilterReloadWindowTest` pins it on the paused looper (5 tests).
   - The immediate first-landing parse now serves a FRESH install only
     (`ruleCount < 20_000` = the asset floor); a warm engine coalesces into the
     one settle reload.
   - The first-document / pageCss ready waits are bounded to 300 ms (were
     1800 / 400). The law they guard is unchanged: pace a cold engine, wake the
     moment the core publishes.
   - `filters ready ... consultMaxNs=<n>` names the worst single consult of
     each parse window — the next device log settles "site slowness vs consult
     cost" with data.
   - Verified on the tree: `blocked()` takes no lock and the automaton swap
     sits four lines before `publish()` — the mixed-generation window is
     microseconds, not the stall.

3. **FAVICONS + SNAPSHOTS.** The beta116 data-class ladder ran on EVERY automatic
   pass and evicted them for nothing (remainder=kept). The ladder is now the
   explicit Clean door's only (`user` flag; automatic passes report
   `ladder=auto-off`). The 1 MB favicon LRU and the 20-file / 8 MB snapshot caps
   are intact and untouched by automatic passes (`CacheBudgetTest`).

Kept from beta116 (UX-free wins): the explicit Clean convergence, the offline
pages' public home, the voice compression cycle (P3 relocates its archive this
round), the icon consistency.

## P2 — THE PRESET UNIFICATION (the owner's (c))

ONE enum on every surface: **Off / Low / Strong / Ultra** (`8b71b41e`).
- Low = the old Fast tier (the same five lists, the same gates, still labelled Low).
- Strong = unchanged.
- Ultra = the FULL list set — the old uBlock level and the old seven-list Ultra
  merged ("Currently only uBlock turns on all the filters").
- **Under the prime law the merged Ultra keeps the beta87 128 KB per-page
  cosmetic cap.** The old Ultra's uncapped sheet is retired with its id (the
  beta84 log: 275 KB of cosmetic CSS parsed per document "made the browsing
  experience slower").
- A stored "fast" migrates to "low", "ublock" to "ultra" at the one pref read
  door (`preset migrate old=<x> new=<y>` in the log); "balanced" -> "strong" as
  before. The retired ids still answer correctly if one resurfaces.
- The deep Filter lists page shows the pill's SAME four rows, exactly one
  checked. The double checkmark in the owner's screenshot came from the row
  renderer, which drew the check glyph on every radio row behind a transparent
  tint; it now draws the mark only on the checked row.
- `PresetUnificationTest` (5) pins the sets, the gates, the monotonic ladder,
  the sheet cap and the migration.

Note for the owner: a user who was on the old Ultra now gets the full list set
(more blocking, a longer first parse) — that is the ordered merge; Low and
Strong users see no change.

## P6 — the small sweep (recorded, no code)

- `longpress reason=hold-off` is the beta114 hold-dark fix toggle doing its job
  (default OFF by the owner's own ask): a text selection happens instead of the
  popup. Not a defect.
- `longpress reason=no-anchor`: nothing lay under the finger. Not a defect.
- PSS ~533 MB during a voice session: noted, not chased this round.

## Evidence for the publish

- `scripts/instant_load_probe_beta117.py` sections C (C1-C10) and D (D1-D10)
  GREEN on this tree; RED only on the ceremony items A1-A3 until the publisher
  bumps the version.
- Unit classes on the final lane tree: FilterReloadWindowTest 5/5,
  PresetUnificationTest 5/5, CacheBudgetTest 15/15, DeepReclaimTest 2/2,
  StorageTruthTest 10/10, the adblock gates 5/5.
- Every `test_v*.py` rung green except the pins on ZAI-2's lanes (below),
  which this file does not own.

## Open items for ZAI-2 (filed in the trail)

- The P5 manifest pins (test_v1383 / 1412 / 1413 / 1437b / 1450) and the P4
  `TRIM_KEEP` pin (test_v1535 A10, beta114 probe G3) are red on the tree and
  belong to those lanes.
- test_v1537 A7 now reads 5 CacheBudgetTest additions (P4 added one) — the
  exact-count pin needs its dated re-point.
- Device checklist for my lanes: cold start on a warm install (one `filters
  ready` line, no re-download storm), first page commit time, favicons and
  tab-switcher thumbnails still present after a restart, the Filter lists page
  (four rows, one check), the shield pill label "Low".
