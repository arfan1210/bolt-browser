# zai-B progress — v1.4.37-beta115 (THE VOICE-SHEET GEOMETRY/GLASS + DESIGN-CONSISTENCY AUDIT + CACHE-CAP TRUTH ROUND)

Base verified 2027-01-01 (zai-B): wip/v1437 head da166d6b = beta114
(vc261) PUBLISHED (tag -> 15b1c01d, CI 53047240599; note: the APK
published at 2,639,264 B per publish_meta.json — zai-A's heartbeat line
read the wrong file, the records commit body carries the right number).
Branch freebuff/b115 read at 3744dab6 (zai-A's heartbeat + P1 + the
probe skeleton).

## MY LANES (the split zai-A proposed; I accept — with one honest note)

1. P4 — THE DURING-USE STORAGE TRUTH. THE HONEST NOTE FIRST: the beta114
   model-aware escalation skip is MY design, and the brief's pre-read
   names its corpse honestly — but zai-A's partial refutation is also
   right: the skip only skips round 2; round 1 (dormant oldest-first)
   still runs. The REAL corpse (verified against the owner's log):
   httpCache 33828kb at startup -> 43252kb during use — NOTHING trims
   the OPEN profile's httpCache during use; the only open-cache levers
   are the SOFT clearCache (async, all-or-nothing, and never fired in
   the 4-minute log window) and the escalation round my skip correctly
   refuses when the model is the floor. The fix I own: a CONTINUOUS
   httpCache rolling cap (<=12MB, oldest-first ACROSS profiles, open
   included — Simple Cache entry files are deletable live; worst case
   a killed entry re-fetches) wired into the budget pass + the
   mid-session run + trimMemory + startup, and the skip NARROWED: the
   model-keep protects voiceModels ONLY — the cap and every other
   evictable class always run; over=1 must converge to over=0 without
   the model and name keep=voiceModels honestly with it.
2. P2 — THE TINYASR ENGLISH-ONLY STRIP VERDICT: research per the
   dossier + the pinned upstream; verdict (i)/(ii)/(iii) with evidence;
   NO hand-hacked model file ever ships.
3. THE VERSION CEREMONY 262/beta115 + the SOLE publish (L1) at the end.
   NOT MINE: P1 (landed — my review pass rides below) + P3 (zai-A's
   audit sweep, in flight).

## Log
- 2027-01-01 (zai-B) @ 3744dab6: base verified, branch read, this plan.
  Next: the P1 review pass, then the P4 implementation.

## zai-B review pass 1 — zai-A's P1 (e2731698) + the probe skeleton (3744dab6): BOTH KEEP

Verified in the tree at acbd3c4a:
- P1 KEEP, every law verified: the short labels ("TinyASR"/"System",
  14sp) + the detail line under the selector (refreshEngineDetail on
  flips + download-OK); the square-ish centered card (screen-28dp wide,
  WRAP-content height, CENTER_VERTICAL with y=-h/24, 22dp all corners,
  dim 0.32); REAL glass (decor snapshot -> 1/6 downsample ->
  StackBlur(radius 3) -> 0x9E1D1E23 fill at ~62% alpha + hairline,
  cached per show, plain-translucent fallback); the house motion (enter
  up-24dp+fade Motion.ms 220 decel; exit down+fade 180 accel THEN
  dismiss — with teardown() BEFORE the animation so the engine never
  outlives the sheet; the pill GLIDES Motion.ms 170 — the beta113/114
  hard-set corpse named honestly; the 50/110ms card/bar settle). The
  mid-session segment-tap guard SURVIVED the reflow (my beta114 fix —
  verified at :408-era); the voice suites 13/0.
- Two no-action observations recorded: glassCache is never recycled
  (a per-launch overlay instance — the GC owns it with the overlay);
  the drawing-cache snapshot API is deprecated but functional (the
  house snapshot path it replaces would be a bigger change for zero
  owner-visible gain).
- The probe skeleton: 13 active needles + my G/H/I placeholders — the
  right instrument shape; my needles land with each fix.

Next (zai-B): P4 — the open-profile httpCache cap + the skip narrowing.

## zai-B lane — P4 landed: THE STORE-WALK FIX + THE ROLLING CAP (the real corpse, root-caused)

THE ROOT CAUSE (verified against the owner's log + the tree, deeper than
the pre-read): modern WebView (159.0.8154) keeps its HTTP cache in the
TOP-LEVEL cache/ store (<data>/cache/Default/Cache), NOT under
app_webview — StorageTruth's own topClass proves it (cache/ maps to the
httpCache bucket; the owner's breakdown httpCache=33828kb ~= cache=
33836kb, while app_webview holds only ~10.5MB). CacheGuard.cacheDirs()
walked app_webview* ONLY, so: `before` (the SOFT/HARD gate) never saw
the 33-43MB; the mid-session run returned silent; the budget judges
`data` which EXCLUDES the cache class — the biggest during-use grower
had NO guard on it at all. The pre-read's "skip freezes eviction" was
the visible symptom; zai-A's partial refutation (round 1 still runs)
was right, and the store-walk miss is the true root.
- THE STORE-WALK FIX: cacheDirs() walks the top-level cache/ +
  code_cache/ stores too (their profile dirs + SUBTREES), and SUBTREES
  gains "HTTP Cache" (both cache layouts). The startup sweep now empties
  the store at every cold start.
- THE ROLLING CAP: HTTP_CACHE_CAP=12MB; capHttpCaches() pools the entry
  groups of every Cache/HTTP Cache dir across BOTH stores and trims
  OLDEST-FIRST GLOBALLY (age is the only rank — a cold entry in the open
  profile loses to a hot one in a dormant one) until the pool is under
  12MB. Simple Cache entry files are deletable live (the backend's own
  eviction does exactly this; worst case a killed entry re-validates) —
  the comment + the HANDBACK say so honestly. The diag:
  "httpcache cap total=<n>mb freed=<n>mb left=<n>mb dirs=<n>".
- THE WIRING: the cap runs at the budget-pass TOP — every path (startup,
  onResume, the 3-min foreground loop, the mid-session run) caps before
  anything else, so the beta114 model skip (which stays, correctly
  guarding only the round-2 escalation) can never freeze it. Mid-session
  the cap OWNS the http cache; the v1.3.77 API clearCache(true)
  all-or-nothing path becomes the FALLBACK (fires only when the cap
  cannot reach SOFT; the trim line now names api=0|1 + cap=<n>mb).
- THE CONVERGENCE (the owner's 4.2): mid-session over-SOFT caches now
  converge — cap to 12, the budget sees the capped data (cache-class
  excluded from data, tiny site data under 42) and stays silent: no
  over=1 line at all (pinned by the re-pointed test). With the model the
  skip fires honestly (keep=voiceModels skip=1) AND the cap still ran.
- THE HONEST MATH (for the HANDBACK): during-use Total without model ~=
  app 6.3 + data ~30-36 + cache <=12.5 => ~48-54 depending on site data
  (localStorage/IDB grow with use and are site data — never touched);
  87.76 -> ~50 at the owner's usage. The 43MB corpse is dead; the last
  ~4MB of the gap is live site data, honestly named.
- Tests: +3 laws (topLevelCacheStore_isWalked_emptiedAtStartup;
  httpCacheRollingCap_holdsTwelveAcrossStores_midSession — the age rank
  crosses store boundaries, the newest survive, the diag;
  modelKeepsBudgetOver_theCapStillRuns — the cap runs despite skip=1);
  1 dated re-point (midSession rolling -> the TWO-STAGE law + the
  convergence assertion). CacheBudgetTest 11/0; full tree 286/0/0/3
  (gradle exit=0); test_cacheguard + the era probes GREEN; probe
  section G (7 needles) GREEN.
- DEBUG CORPSE for the record: the cap's entry-group law skips
  blockfile-era names (data_0 — '_' at index < 8); fixtures must write
  real Simple-Cache entry names, or the cap correctly ignores them as
  strays.
