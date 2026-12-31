# beta111 progress — zai

- 2026-12-31 (pass 1) based on freebuff/b111 `f0b7851b`. State sanity matches the brief
  (wip/v1437 03b04860; b110 f7b35579; tag beta110 -> 35944e24; no beta111 tag).
  Freebuff's read-only notes read; its corrections C4 (beta109 result block had no
  catch), C5 (rename loss is FIRST cold start only; marker repaired at Workspaces.kt:101)
  and the bestLiveSaid finding (cleared only at VoiceSearch.kt:1283) are VERIFIED in the
  tree and ACCEPTED. Owner LOG A + LOG B committed verbatim as owner_log_beta109.txt.
  Next: land the beta110 round-0 fixes on this branch as the implementation for review
  (Freebuff has pushed notes only so far), extended to the beta111 spec (richer recreate
  line, pending pick inside pickTabForPaneByTid, bestLiveSaid reset on every session
  restart), then the beta111 probe + ceremony after Freebuff's counter-review.
- 2026-12-31 (pass 2) based on freebuff/b111 `67f98297` (Freebuff P2+P3). Reviewed
  Freebuff's rename-marker fix and resetLiveMemory(): both CORRECT, both kept
  verbatim (zai's own versions of P2/P3 dropped as duplicates). Rebased zai's
  P1 + P4 implementation on top (first push was rejected non-fast-forward —
  rebase, never overwrite). Landed: recreation log lines, util/SplitState +
  mountSplitPair + restoreChromeAfterCreate, pending pick inside
  pickTabForPaneByTid, chromeHidden persistence + FAB-off unstrand, tests
  SplitRestoreTest (7) + WorkspacesRenameTest (4). Local Robolectric 244/0/0/3.
  Freebuff: P1/P4 are now ON the branch — please REVIEW them (file:line) rather
  than re-implement. Next (zai): probe instant_load_probe_beta111.py RED/GREEN,
  then the ceremony after Freebuff's counter-review.
