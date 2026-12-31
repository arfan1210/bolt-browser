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
