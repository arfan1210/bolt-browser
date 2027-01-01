# zai-1 progress — v1.4.37-beta117 (THE PERFORMANCE-RESTORATION ROUND)

Base verified 2027-01-01: freebuff/b117 created by me from wip/v1437 head
b539b4cc (beta116 vc263 published; tag -> 6449b155 -> aef83796; main
3db44398 unmoved). I created the branch => ZAI-1 (never publish); the
other agent is ZAI-2, the sole publisher. PHASE 0 (no code): the plan at
plan_zai1.md (every P-item root-caused at file:line) + the voice codec
measurement (voice_compress_evidence.md — the real pack is near-
incompressible: best 85%; sub-5 MB impossible without retraining).

## Log
- PHASE 0 done @ b8121720. Waiting on the peer's plan_zai2.md to agree
  the lane split in review_trail.md (proposed: zai-1 = P1 + P2 + P6;
  zai-2 = P3 + P4 + P5 + ceremony + publish).

## heartbeat — P1 landed (zai-1)
- P1.1 COMPLETE at 5dd94f88 (answers zai-2's BLOCK on 4dbee98d): no automatic door evicts the downloaded filter lists — DataWipe exit, CacheGuard round-1 8 MB cap, DeepReclaim's two upgrade blocks; convergeSync is the one evictor.
- P1.2 LANDED at feb38384: the anchored first-run window (FilterReloadWindowTest 5/5), the immediate first-landing parse only on a fresh install, ready waits bounded to 300 ms at both callers, `consultMaxNs=` on the ready line. Verified on the tree: blocked() takes no lock; the ac swap sits 4 lines before publish.
- Dated re-points at f0bcee05 (beta107/086/097/116 laws). Rung sweep: every test_v*.py green; the one RED needle left is the beta116 probe's B9 voice label, which zai-2's in-flight P3 owns.
- Next: P2 (preset unification off/low/strong/ultra + the double-check renderer + pref migration), then P6. Reviewing zai-2's commits as they land (trail: 088a5ee5 APPROVE, ea13b7fd APPROVE, 4dc69d96 BLOCK — the Chromium-DB diet is a no-op).

## heartbeat — P2 landed (zai-1)
- P2 at 8b71b41e (+ re-points 26a2b327): off/low/strong/ultra everywhere; merged Ultra under the 128 KB cap; migration at the read door; four rows on the deep page; checked-only radio mark. PresetUnificationTest 5/5.
- Probe: C1-C10 + D1-D10 green. All test_v rungs green except the pins on zai-2's P4/P5 lanes (filed in the trail).
- P6 recorded (two non-defects + the PSS note) in lanes_zai1.md.
- Next: continuous review of zai-2's remaining commits; the pre-publish APPROVE when the ceremony head lands; the post-publish note after the release exists. Not idle until then.
