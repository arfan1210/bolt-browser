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

## zai-B lane — P2 landed: THE TINYASR STRIP VERDICT (iii, the honest one)

- THE RESEARCH (against the pinned upstream, repo sha 0b8ad96c, last
  modified 2026-12-29 — active, still no en-only pack): models/ holds 44
  packs; every English-containing one is multilingual — en-ru-uk
  (33,400,935 B, current), en-es-it-pt (32,201,841), en-fa (30,111,631),
  en-km (30,127,841). NO en-only pack exists.
- THE DESIGN TRUTH: one shared INT4 Zipformer AM + per-language
  tokenizers — the four en-* packs all weigh 30-33MB (the AM is the
  floor; the languages ride nearly free). The smallest swap (en-fa)
  saves 3.3MB (~8%) while changing the language set and risking the
  owner-praised accuracy — REJECTED per the brief's own priority.
  Re-quantization cannot shrink INT4; a genuinely smaller en-only pack
  means retraining (the export scripts export FROM a trained
  checkpoint) — the hand-hacked-model hard rule forbids the shortcut.
- THE SPEED HALF OF THE ASK IS ALREADY TRUE: the decoder is
  English-locked (LANG="en"); ru/uk cost nothing at run time.
- WHAT SHIPS: the honest sentence in the Settings > Voice models note
  ("The ~37 MB pack is the English pack... no smaller English-only
  download exists"), the dossier
  scripts/v1437b115/tinyasr_strip_verdict.md, and the HANDBACK section.
  The pinned pack sha 5215d4e6...2f53 is UNCHANGED — no model file
  touched.
- Probe section H landed (5 needles, GREEN); VoiceModelsTest +
  VoiceOverlaySheetTest 13/0.

## zai-B review pass 2 — zai-A's P3 audit (9047fa8a): KEEP

- The sweep table read in full: 13 compliant families + 17 FIXED (both
  stock split PopupMenus -> the choice sheet; the settings exit, 4
  password-vault dialogs, 2 backup passphrase forms, 3 Bolt-AI confirms,
  2 background-playback offers, 4 screen-translate surfaces ->
  noticeSheet/formSheet/choiceSheet) + 4 EXEMPT with named reasons (the
  latch-synchronized WebAuthn bridge prompts, the non-cancelable OCR
  progress, the headless download consent, WebView content — all
  legitimate).
- The longpress no-anchor verdict verified at the code level:
  reason=no-anchor IS the healthy fall-through (the probe found no
  text-bearing anchor; the native selection proceeds) — the owner's
  three lpSelection lines were long-presses on non-text regions. NOT a
  corpse; recorded.
- The static zero-law independently re-verified: `new AlertDialog.Builder`
  has ZERO hits in ui/ (the one remaining stock builder is the EXEMPT
  BoltAuthenticator bridge prompt in util/); no PopupMenu remains in ui/.
- Merged-tree verification after my rebase: full suite 286/0/0/3
  (gradle exit=0); the probe RED only on the publish gate A1-A3.

## zai-B lane — THE VERSION CEREMONY (committing; the tag follows)

- RED proof: probe RED **24** on the published beta114 head da166d6b
  (detached worktree) — evidence scripts/v1437b115/probe_red_beta114_head.txt.
- repin_gates_1536.py: 200 files re-pointed 261/beta114 -> 262/beta115,
  idempotent (0 on rerun); BOTH byte-identical workflow copies relabeled
  283/0/0/3 -> 286/0/0/3; the tally/versionCode divergence audited by
  hand (the standing law).
- rung #209 test_v1536 wired after test_v1535; ALL GREEN (15 checks)
  first try. The v1527/v1528/v1529 CHANGELOG windows recalibrated with
  dated notes (the beta115 entry 4,567 chars; the mentions at
  26,568/19,678/26,620).
- ONE late era re-point: the beta112 probe's P5.4 (the split overflow's
  Settings/Dark-Light door) — the LAW survived zai-A's P3 retirement of
  the stock PopupMenu onto the house choice sheet; the needle follows
  the new opts.add/Ui.choiceSheet shape, dated.
- Records: MAINTAINER beta115 record; TWO archive moves (beta112 + the
  beta113 records — the live file 64,591 -> 54,540 B; the beta91/114
  two-moves precedents). HANDBACK rebuilt as the ONE beta115 edition
  (the cross-review trail + the field reconciliation + the device
  checklist + the stable-ready note).
- Suite 286/0/0/3 (gradle exit=0); full ladder 157/157 unique rungs;
  every era probe GREEN (105/106/107/112/113/114/115); SECRET GATE
  CLEAN over 211 changed files.

## zai-B — THE FIRST TAG RUN FAILED at the gate ladder (the honest record)

Run 53059262600: FAILED at [24/214] scripts/test_screen.py — "the
overlay lacks setSingleChoiceItems": zai-A's P3 retired the
screen-translate stock single-choice picker onto Ui.choiceSheet (the
same LAW, the house rows) and the era gate still pinned the stock call.
NO APK was built, NO release exists — the workflow died at the gates.

THE ROOT OF THE MISS (my lane, recorded plainly): my local pre-tag
ladder ran ONLY the test_v* family (`grep test_v[0-9]*`) — 157 unique
rungs — while release.sh wires 210 commands including the non-test_v
family (test_screen/test_boxes/test_fs/... + the node gates). The
beta113/114 rounds passed CI despite the same local gap only because
nothing they touched moved a non-test_v needle. The P3 dialog
retirements did. LESSON (standing for every later round): the local
pre-tag ladder runs the FULL `grep -oE "(python3|node) scripts/..."`
command list, never a family subset.

THE FIX: the S5 needle re-pointed to the choiceSheet law (dated) — the
same single-choice LAW on the house surface. The FULL 210-command
ladder then ran locally: ALL GREEN (evidence below). The tag moves to
the fixed commit per the beta111 precedent (run 52963043672 FAILED at
the gates, no release existed, tag moved to 83eee0d6, run 52965465413
SUCCESS — the recorded practice for un-released tags; a PUBLISHED tag
—one with a live release— is never touched).

## zai-B — THE SECOND TAG RUN FAILED at the Robolectric smoke (2 racy tests, hardened)

Run 53062121274: gate ladder PASSED (the test_screen fix held), the
Robolectric smoke failed 2/286 — both PASSED locally and are the known
under-load race class on the slower CI runner (the beta115 suite got
IO-heavier: the P4 laws' sparse fixtures):
- QuickSettingsSearchTest.quickSearchDiag (the beta113/114 flaky): the
  beta114 hardening polled the READ but never FLUSHED the async writer —
  a slow runner's writer thread could hold the line past any read
  window. Hardened: flush INSIDE the poll loop, the window 2s -> 5s;
  both assertions unchanged.
- TunnelBlockGateTest.popup_laws (got 0/9 with ready=true): the ready
  flag is global while the freshly-seeded popup bucket settles behind
  the suite's heavier IO. Hardened: a BOUNDED 6s probe-wait for the
  popup gate itself (the same never-weaken doctrine as the ready-poll);
  the assertion unchanged.
No product code changed; 286/0/0/3 locally after the hardenings (both
tests green in isolation and in the full suite). The tag moves again to
the fixed head — no release has ever existed on it (verified both
times; the beta111 precedent).

## zai-B — THE THIRD TAG RUN FAILED at the MAVEN FETCH (infrastructure flake, not code)

Run 53064269051: gate ladder PASSED again, the Robolectric smoke
failed 64/286 — EVERY failure line is "Failed to fetch maven artifact
org.robolectric:android-a..." (the android-all jar fetch). No code
failure: runs 1-2 fetched the same artifact fine from the same tree,
and the local suite is 286/0/0/3 on this exact head.

Attempted the cleanest route first: rerun-failed-jobs via the API ->
403 "Resource not accessible by personal access token" (the PAT lacks
that permission). So: verified NO release exists on the tag (both
repos), deleted the un-released tag, re-created the IDENTICAL annotated
tag on the SAME commit 6b750d0c (tag object 81a4aed5) noting the flake,
pushed -> a fresh run. The beta111 precedent again: a tag with no
release and a failed run MAY be moved; a published tag never is.

Run 4 = 53066262636 (same commit 6b750d0c, fresh fetch). This is the
infrastructure-flake failure class from the beta114 taxonomy: re-run,
never touch code for it.

## zai-B — PUBLISHED. RUN 4 GREEN (53066262636), dual release live, 16-check battery ALL GREEN

Run 4 (53066262636) on the same commit 6b750d0c: SUCCESS — gate
ladder + 286/0/0/3 Robolectric smoke + signed APK + dual publish all
green. The Maven flake class was right: infrastructure, not code.

THE PUBLISH (2027-01-01, all verified by
scripts/v1437b115/publish_verify_beta115.sh, 16 checks ALL GREEN):
- SOURCE release first: bolt-browser id 506004028, published
  01:15:47Z, prerelease=true; then RELEASES mirror:
  bolt-browser-releases id 506004058, published 01:15:50Z,
  prerelease=true. The workflow drives both in order.
- /latest stays v1.4.36 on BOTH repos (verified post-publish).
- APK Bolt-v1.4.37-beta115.apk: 2,639,268 B (< 3,000,000),
  sha256 af04a017495a8dc46cb2f09660859eaa8c53ac00d500362a4be142acaf7c0e9a,
  md5 6d06f4c6a2084ea1c04a59a735c28e4e; ANONYMOUS download-back from
  BOTH repos byte-identical (sha256+md5+size).
- Engine assets byte-identical across both repos: the .so
  (1,808,136 B, sha256 40776ca2...5315 — matches its own manifest
  declaration) + the manifest json (372 B).
- aapt2 badging: versionCode 262, versionName 1.4.37-beta115.
- apksigner cert pin EXACT:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4.
- main UNMOVED at 3db44398 (verified post-publish).

Evidence: publish_meta.json (the four-run history recorded honestly),
apk_sha256.txt, apk_md5.txt, cert_pin.txt, release_run.txt,
publish_verify_out.txt. The records commit follows the tag, pushed to
freebuff/b115 + wip/v1437 per L2.

THE ROUND IS CLOSED. beta115 is live; the owner's device checklist is
the acceptance bar, as ever.
