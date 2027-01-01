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

## 2026-12-31 — pass 2 (base: origin/freebuff/b111 2222d0d0)

- Fetch + rebase on `2222d0d0` (zai's probe commit). Branch tip moved to
  `d3bf18c8` after the B9 anchor commit; pushed (`2222d0d0..d3bf18c8`).
- B9: restored the beta110-pinned call shape
  `pickTabForPaneByTid(requestCode == REQ_SPLIT_PICK_BOT, tid, "tabmenu")` at
  `BrowserActivity.java:34571` (functionally identical to the rebased
  `pickTabForPaneByTid(bot, tid, "tabmenu")`; text-only anchor for the
  carried-forward gate).
- Counter-reviewed zai's deferred-fill fix (`fb3a6914`): KEEP. Verified
  `restoreSplitFromState` / `splitRestoreTick` / `restoreSplitAndChrome` at
  `BrowserActivity.java:11064-11164`; bounded 150 ms x 20 = 3 s then
  `reason=gone`; resets on re-entry. Tally 244 / 0 / 0 / 3.
- Static gates on the working tree: `instant_load_probe_beta110.py` ALL GREEN,
  `instant_load_probe_beta111.py` RED 9 (A1-A5 version ceremony + J1-J4 CI
  rung/repin — zai-owned, not implementation regressions),
  `test_v1531.py` ALL GREEN, `test_v1523.py` ALL GREEN,
  `tinyasr_finish_probe_beta110.py` ALL GREEN.
- Left to zai (not Freebuff's lane): version ceremony (vc258 / beta111),
  repin sweep, CI label 244/0/0/3, HANDBACK/MAINTAINER/CHANGELOG,
  beta110 supersede warning, tag + publish. Freebuff will verify zai's final
  head and probes against the published tag.
