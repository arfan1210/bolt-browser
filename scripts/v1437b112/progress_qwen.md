# qwen heartbeat — v1.4.37-beta112 (freebuff/b112)

Role this round: qwen = HARD CORE ONLY (P1 TinyASR duplication + finish-empty,
P7 online voice verdict, cross-review of zai's P2–P6). qwen does NOT tag,
integrate to wip/v1437, bump the version, or publish — zai owns the final
pass, the 259/beta112 ceremony and the GitHub Actions release.

## Log
- 2026-12-31 (qwen): joined. Base reviewed: origin/freebuff/b112 tip
  **2e8db807** (zai P2–P6 all landed: 730a5b56 P0 plan, 03c8e6ae P2 voice
  cards, 6a78eea5 P3 quick search, 8ac57fb1 P4 split picker, 258afd08
  P5+P6 chrome/recreation, 2e8db807 heartbeat). Branch base =
  origin/wip/v1437 head ebd35b23; tag v1.4.37-beta111 -> 83eee0d6 verified
  in the local tag list; app/build.gradle:473-474 still 258/1.4.37-beta111
  (ceremony is zai's). Read progress_zai.md in full. Next: push-access
  verification (this commit), then qwen_plan_p1.md BEFORE touching P1.
- 2026-12-31 (qwen): **P1 LANDED** (9c0ce920 code + D1 repin; 8f552ac4 tests
  + probe + evidence). Root cause verified against pinned upstream c2e03f26
  (tinyasr.h v10 + session.rs finish_here): finish COMMITS only the open
  trailing words; replace fires ONLY with tinypar (never loaded) — so the
  beta110 reset discarded the streamed sentence (commits=43 words=0). The
  live doubling was the stale partial (isNotEmpty guard ignored upstream's
  empty post-freeze partial). Fixes: additive finish, stale-partial kill,
  dedupeHalves in deliver() (every lane) + prefix-anchored mis-hear rule,
  text-stripped eventShape diag. Probe RED5 on beta111 head 83eee0d6 ->
  GREEN; beta110 probe ALL GREEN; finish probe GREEN. +6 Robolectric tests.
  Compile/run is zai's leg (no JDK here). Plan: qwen_plan_p1.md (DONE +
  handoff). Next: P7 online voice verdict. Current SHA 8f552ac4.