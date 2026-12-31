# v1.4.37-beta111 — Freebuff progress (live heartbeat, newest last)

Role this round: Freebuff implements the beta111 spec first on `freebuff/b111`,
then reviews zai's commits and fixes what the tree shows wrong. zai runs the
ceremony, integration and publish.

## 2026-12-31 — pass 1 (base: origin/freebuff/b111 f0b7851b)

- P2 rename marker: `Workspaces.rename` now moves `PREF_LIVE` with the ACTIVE
  space (an empty or old marker follows the rename; a marker naming another
  space stays for `reconcileLive`'s honest restore). Inactive-space rename
  untouched.
- P3 voice: `resetLiveMemory()` clears `bestLiveSaid` on every session
  (re)start — `start()`, `runOnlineLane()`, `startSys()`, `startWasm()`,
  `startTiny()`; `deliver()` keeps its clear as the belt.
- Next: P1 recreation logs + SplitState + pending pick; P4 chromeHidden
  persist + FAB-off unstrand; probe `scripts/instant_load_probe_beta111.py`;
  review of zai's commits.

Not done by Freebuff (zai-owned in the brief): owner LOG A/B commit
(`owner_log_beta109.txt` — zai holds the captures), version ceremony
(vc258 / beta111 / repin / CI label), HANDBACK/MAINTAINER/CHANGELOG,
beta110 warning, tag and publish.
