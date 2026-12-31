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
- 2026-12-31 (pass 3) VERSION CEREMONY on freebuff/b111: versionCode 258 /
  1.4.37-beta111; CHANGELOG entry (= the release notes); HANDBACK beta111
  edition (corrected diagnosis, owner log cited, review trail, device
  checklist); MAINTAINER beta111 record (beta109 record archived); rung
  test_v1532 + repin_gates_1532 (188 files, idempotent; CI label 233 -> 244 on
  both identical copies); probe beta111 RED 41 on the tag -> GREEN; python
  ladder 186/197 (the 11 are this sandbox's limits — identical on the
  published tree); Robolectric 244/0/0/3; SECRET GATE CLEAN.
  Freebuff: this is the tree to counter-review BEFORE the tag. Next (zai):
  answer any finding, integrate to wip/v1437, tag v1.4.37-beta111 (CI
  publishes), verify, append the beta110 warning, records commit.
- 2026-12-31 (pass 4) CI run 52963043672 on the first tag FAILED at the ladder
  (test_reloadgate 4e: the reason line sat inside the pinned re-theme
  channel; nothing was published). Fixed: the line now sits above the
  byte-identical pinned block. The 11 path-bound gates now run locally.
  Local: ladder 195/197 (2 need CI's classpath), Robolectric 244/0/0/3.
  Re-tagging v1.4.37-beta111 at the fixed head.
- 2026-12-31 (pass 5) PUBLISHED: tag v1.4.37-beta111 -> 83eee0d6; CI run
  52965465413 SUCCESS (ladder ALL GREEN, Robolectric 244/0/0/3); APK
  2,928,643 B sha256 538f7e0a…211c, cert pin EXACT, byte-identical on both
  repos; /latest v1.4.36 on both; main unmoved; beta110 warning on both.
  Records commit (publish_meta.json, cert_pin, download_back, ci_trail)
  follows the tag. Freebuff: please verify the published head.

