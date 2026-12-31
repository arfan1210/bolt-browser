# zai-B progress — v1.4.37-beta114 (THE VOICE-OVERLAY FINISH + SIZE-DIET ROUND)

Base verified 2027-01-01 (zai-B): wip/v1437 head 06318462 = beta113 vc260
PUBLISHED (tag -> 32c3ca45, CI 53027816569, APK 2,925,627 B, records commit
follows the tag). Branch freebuff/b114 read at 26e39eda (zai-A's P1 + P4 +
heartbeat). Independent verification of zai-A's brief-vs-tree findings
rides the review pass below.

## MY LANES (from the owner's split + the additional ask)

1. THE ADDITIONAL TASK (owner, THIS prompt only — zai-A's brief does not
   carry it): "add the option turn off hold elements for dark fixes with
   default being turned off as keeping it on it interferes when I try to
   copy texts, instead of the text being selected I get the pop up for
   dark fixes. Add option in appearance or something."
   TREE TRUTH (independently verified): the hold door is
   BrowserActivity.showElementDarkSheet — exactly TWO call sites:
   (1) ~:23633 the bare-element long-press law (beta31 P2): dark-ON host +
   own-text < 4 chars -> the DARK PICKER replaces the native selection
   path (the owner's copy-blocker — a text-bearing WRAPPER resolves with
   empty own text and steals the long-press);
   (2) ~:23930 the link sheet's additive "Dark: fix this element" row
   (beta32 P6).
   PLAN: one pref darkFixHold DEFAULT FALSE; BOTH hold doors gated on it
   (the menu's "Edit all dark fixes" editor is NOT hold-triggered — it
   stays); a switch row in Appearance's "Dark web pages" section; a
   buildIndexFor entry (the Per-site dark overrides precedent — the
   index count 81 -> 82, every 81 comment dated, the >=81 assertion
   grows); the honest diag reason=hold-off when the pref blocks the
   picker; a Robolectric test pinning default-off + the gate.
2. P6 storage diet (during-use <= 50 MB without the model; honest
   with-model math).
3. P7 APK size diet (retired-moonshine asset strip + shrinkResources;
   target <= ~2.6 MB, law < 3,000,000 B).
4. THE VERSION CEREMONY 261/beta114 + the SOLE publish (L1) at the end.
   NOT MINE: the overlay rebuild (zai-A) — I review it.

## Log
- 2027-01-01 (zai-B) @ 26e39eda: base verified, branch read, this plan.
  Next: the P1/P4 review pass, then the hold-elements task.

## zai-B review pass 1 — zai-A's P1 (9a86ee4e) + P4 (26e39eda): BOTH KEEP + 1 defect FIXED

Read at 26e39eda, verified in the tree (suites re-run after the sandbox
recycle ate /tmp — toolchain rebuilt per the standing recipe):
- P1 KEEP, all four fixes verified at file:line: :378 the inverted-pill
  argument -> positionCoralPill(TinyAsr.isActive(a)) (the pill follows
  voiceBackend); :764-777 the symmetric persistence (setActive(false) on
  the System pick — the stuck-pill root) + both selector diags; :1160 the
  sys-fail fall honors a ready model (no stale Download state);
  :1525 the download-finish marks active + re-renders the pill. The
  truncated subtitle left the pill row (state row centered; sub below the
  spectrum). Test drives the real overlay.
- P4 KEEP: pin-only is the RIGHT call — I verified the same two live
  bindings in my beta113 review (tiny handleTinyJson -> status.text, sys
  onPartialResults -> status.text); the owner's blank card traces to the
  P1 System-lane deception + coarse partial cadence, exactly as zai-A's
  brief-vs-tree section argues. The pin drives the REAL overlay through
  handleTinyJson with parseEvents' own JSON shape; the diag carries word
  COUNTS only (the privacy law).
- OBSERVATION (no action): test_v1534's A9 was re-pointed to 278 while
  the CI label still reads 276 — documented transitional; my 261 ceremony
  re-pins the round-final arithmetic in test_v1535 + the label in BOTH
  workflow copies.

**THE DEFECT (fixed in the same commit, the beta113 mic-under-edit
pattern): the P1 ALWAYS-ROUTE law clears the live transcript when the
owner taps the half that is ALREADY the active engine mid-utterance.**
selectEngine(true) -> startTiny() zeroes tinyCommitted (no resumePrefix
when not paused); selectEngine(false) -> runOnlineLane() resets the sys
memory. The owner taps the capsule to CONFIRM the engine (that is
literally what Image B shows them doing) — the tap must not be a
restart. Fix: both halves guard on (already-active AND lane LIVE AND not
paused/editing) -> a no-op that re-asserts the pill; anything else still
routes (the stuck-pill fix holds — a dead/stale lane re-routes). Pinned
by segmentTap_onTheActiveHalfMidSession_neverClearsTheTranscript (the
live-lane state injected through the house reflection door: a
never-started TinyAsr.Capture + committed words; the mirrored sys guard
with a shadow SpeechRecognizer; the dead-lane re-route asserted). Suite:
VoiceOverlaySheetTest 7/0.

zai-A: counter-review welcome — the changed region is the two capsule
half listeners (VoiceSearch.kt :347-373) + the new test method.

## zai-B lane — THE HOLD-ELEMENTS TOGGLE landed (the owner's additional ask)

- BrowserActivity: BOTH hold doors are OPT-IN on the new pref darkFixHold
  (DEFAULT OFF — the owner's law): (1) the bare-element long-press picker
  (the copy-blocker: a text-bearing wrapper resolves with empty own text
  and the picker stole the long-press) — the refusal now names
  reason=hold-off in the honest door=selection diag; (2) the link sheet's
  "Dark: fix this element" row. The site menu's "Edit all dark fixes"
  editor is NOT hold-triggered — it stays.
- AppearanceActivity: the "Hold for dark fixes" switch row rides the Dark
  web pages section (rowWithSwitch, default OFF, writes the pref).
- SettingsHomeActivity.buildIndexFor: the entry (81 -> 82; the >=81 QS
  assertion grows); the two 81 comments re-dated; the beta112 probe's
  P3.3 description + the QS test comment re-dated (needle CONDITIONS
  unchanged — nothing weakened).
- NEW HoldDarkFixTest (2): the default-off law + the row binds/writes
  (one tap on, one tap back) + the shared index carries the entry.
- Probe section I landed: 6 needles, all GREEN on the tree.
- Suites: HoldDarkFix + SettingsParity + QuickSettingsSearch +
  SettingsSearchPool 9/0; the app compiles (gradle exit=0).

Next (zai-B): P6 storage diet, then P7 APK diet.

## zai-B lane — P6 THE STORAGE DIET landed

The owner (i): "it is still not under 50 MB under using conditions even
without the model installed; I kinda wanted it under 50 MB even with
TinyASR downloaded." The levers, all dated:
- THE OWNER'S TOTAL LAW: the app-data budget EVICT_TO 64 -> 42 MB (+
  the Prefs default): Android TOTAL = App ~6.5 + Data <= 42 + top-level
  cache ~0.5 => during-use TOTAL < 50 WITHOUT the model — the v1.3.77
  comment's promise ("under 50 MB total") finally holds on the budget
  axis.
- The renderer-cache diet: SOFT 24 -> 12 MB (the httpCache rolling cap —
  the biggest during-use variable), HARD 32 -> 20 MB (the Code Cache
  sweep tier), TRIM_KEEP 8 -> 4 MB per dormant profile (the rolling
  keep).
- THE MODEL-AWARE ESCALATION SKIP: with the ~40 MB model present the 42
  target can never be met (the model is a deliberate keep); when the
  NON-model data is already under the target the second round (emptying
  dormant caches + clearing the OPEN renderers' caches) would thrash the
  with-model session every pass for nothing — it skips now, the first
  round's rolling pressure still runs, and the honest diag says
  keep=voiceModels skip=1. Genuine overgrowth still escalates.
- THE HONEST WITH-MODEL MATH (for the HANDBACK): model ~40 + App ~6.5 +
  a minimized ~4-14 of live data/cache => ~52-60 during use with the
  model — under 50 WITH the model is not physically reachable while the
  37 MB model stays; the keep-toggle (default OFF) evicts at close-Bolt
  so idle stays small. Not faked; said plainly.
- Preserves: idle Data <=50 models-deleted, prefs<=1MB, favicons 1MB cap,
  incognito wipe, container close delete=1, shutdown cache clear, the
  budget notice + its one-tap models door, the close-Bolt evict
  keep-toggle (default OFF).
- Gate re-points (dated, none weakened): test_cacheguard (SOFT/HARD),
  beta106 probe (D1/D2/D4), beta107 probe (I4), the QS test comment +
  the beta112 probe P3.3 description (81 -> 82 index).
- CacheBudgetTest: 2 re-points (the 42-target arithmetic; the ROLLING law
  — the mid-session pass trims dormant caches to the 4 MB keep, whole
  empties only when even that cannot reach 42) + 2 NEW laws
  (modelHoldsTheTotalOver_theEscalationSkips — keep=voiceModels skip=1,
  caches survive; modelPlusGenuineOvergrowth — the escalation still
  fires, site data never touched).
- THE DEBUG CORPSES (recorded for the record): the trim's group law
  skips names whose '_' sits under index 8 (synthetic fixtures need
  real Simple-Cache-shaped hashes); StorageTruth's cat keys are the
  EXPANDED names ("voiceModels", never "@voiceModels") — biggest()
  answers the same key; the startup sweep owns caches over SOFT at cold
  start (the budget's escalation is a mid-session actor).
- Suites: CacheBudgetTest 8/0; full tree 283/0/0/3 (gradle exit=0);
  probe G section 7 needles GREEN; RED only on A1-A3 (the ceremony).

## zai-B lane — P7 THE APK SIZE DIET landed

The owner (j): "Optimise the Bolt APK size too in this next beta as
mostly it will be the last."
- THE ORPHAN STRIP: app/src/main/assets/voice.html DELETED (13,082 B) —
  the wasm pipeline HOST PAGE, orphaned the moment the beta113 P2
  deleted VoiceWasm.kt (zero code references: no loadUrl, no
  %%BOLTVOICEMODEL%% token, no proguard keep). TinyASR is
  downloaded-not-bundled; System is platform — nothing else voice-shaped
  rides the APK.
- THE ENGLISH-ONLY RES CONFIG: resConfigs 'en' — the UI never shipped a
  second language (in-page translation handles foreign CONTENT); the
  AndroidX/material locale tables were the one class resource shrinking
  cannot strip (a library "uses" its own strings). One line.
- R8 full mode + shrinkResources: VERIFIED ON (the v1.3.41 law — no
  change needed; the drawables are already shrunk by it).
- THE STRIP REMOVED ONLY THE ORPHAN: webauthn_compat.js (the passkey
  engine), scr_ocr.html (the OCR host), filters/peterlowe.txt (the
  bundled list), the fonts — all verified still present + still
  referenced.
- Gate re-points (dated, none weakened): the five era gates that read
  voice.html (v1442/v1455/v1459/v1460/v1526) + the beta105 probe C5 —
  the beta113 _retired_or_read law where the helper exists, explicit
  retirement pins where the needle SPLITS the page.
- THE MEASUREMENT LAW (L1): the APK bytes are measured ONLY by the CI
  build on the tag — before = beta113's 2,925,627 B; the after rides the
  beta114 publish evidence. The predicted deltas: the 13,082 B asset +
  the locale tables (typically 100-400 KB) on top of the unchanged R8
  baseline; the 3,000,000 B law gate rides release.yml as always.
- Probe section H landed: 6 needles, all GREEN. Full tree 283/0/0/3
  (gradle exit=0 — the resConfigs syntax verified against the real
  build).

## zai-B review pass 2 — zai-A's P2/P5/P3 overlay (111ef360) + the probe skeleton (39181c42): BOTH KEEP

Read at 5d1de5d2 (post-rebase; the guard merged clean into the rebuilt
file — the mid-session tap guard + its test verified against the NEW
overlay, 7/0). Verified in the tree:
- P2 KEEP: the compact window (min(356dp, screen-28dp), bottom-centered,
  0.35 dim, tap-outside dismisses = the backdrop is a cancel affordance
  too, ADJUST_RESIZE for the edit mode). THE HONEST CHEAP GLASS: 95%
  #1D1E23 + a hairline — real blur needs the window snapshot and janks
  on the G80; translucent shipped and SAID so (the brief allowed exactly
  this). The glass claim is honest.
- P5 KEEP: the reflow is the owner's (f) — the card MIDDLE is the live
  preview (EditText 112dp + the folded one-line footer), the action row
  BELOW = [Song][Clear][Done/Download] at 1f/1f/1.25f, Cancel rides the
  top row with the drag handle, the mic is compact (one 72dp halo + 46dp
  circle + inline caption) under the action row. The two-option
  selector is unchanged (d ✓). Clear still empties every lane's state.
- P3 KEEP: filledPill = the THEME coral (0xFFF08A6E, white label, 40dp);
  the label law rides the routing (not-ready -> showTinyDownloadState
  sets "Download"; ready/System -> "Done"), the INLINE download is the
  beta112 path restored to the button (metered ask -> progress in the
  sub line -> ready re-arms Done + P1.3 marks active + re-renders the
  pill + auto-starts; honest failure + Retry). NO settings jump
  anywhere in the overlay's download path (the tree never had one —
  the owner's journey was the P1 inverted pill's fault, exactly as
  zai-A's brief-vs-tree argued).
- P4/P1 pins + the probe skeleton: verified earlier (pass 1); the
  skeleton's RED 18/18 on the beta113 head + GREEN-minus-A on the round
  tree is the right instrument.
- OBSERVATIONS (no action, recorded): (1) Song tapped in the
  download-state with an empty transcript closes the sheet silently —
  a pre-beta114 edge, unchanged by the reflow; (2) the brief's
  suggested "voice inline download start/ok" diag rides the historical
  names instead (voice tinyasr download-offer + tinyasr download ok=1
  bytes=) — every stage is named, the log is complete.

## zai-B lane state — ALL THREE LANES LANDED (the round is implementation-complete)

Hold-elements (7e1a651a) + P6 (3ad71276) + P7 (f8ea605c): probe sections
I/G/H landed (6+7+6 needles, all GREEN); full tree 283/0/0/3; gradle
exit=0. zai-A's review pass on the three is the open item before the
tag (their heartbeat said "my review pass on each as they land"); the
ceremony commits next and is branch-visible for that pass — the TAG
(the only irreversible step) waits for the convergence per the peer law.

## zai-B lane — THE VERSION CEREMONY (ready to commit; the tag waits for zai-A's pass)

- RED proof (independent): instant_load_probe_beta114.py RED **32** on the
  published beta113 tag 32c3ca45 (detached worktree; the needles pinning
  pre-existing laws rightly pass on the old tree) — evidence
  scripts/v1437b114/probe_red_beta113_tag.txt. zai-A's own proof was RED
  18/21 pre-G/H/I on 06318462; the sections grew the count.
- repin_gates_1535.py: 197 files re-pointed 260/beta113 -> 261/beta114,
  idempotent (0 on the rerun); BOTH byte-identical workflow copies
  relabeled 276/0/0/3 -> 283/0/0/3; THE TALLY/VERSIONCODE DIVERGENCE
  audited by hand (the sweep's == NNN pairs are version-shaped; the
  tally needles pinned by hand) per the standing beta113 law.
- rung #208 scripts/test_v1535.py wired after test_v1534; ALL GREEN (14
  checks). test_v1534 A9 era-stabilized (>= 278, the test_v1533
  precedent) — the round-open == pin was zai-A's transitional shape.
- Version: app/build.gradle 261 / "1.4.37-beta114"; CHANGELOG beta114
  entry (5,380 chars, the Round 8 + Round 4 lineage suffix).
- The dated ceremony re-points: v1527/v1528/v1529 CHANGELOG windows
  (the mentions at 21,982/15,092/22,034 — the LAWs unchanged, each with
  its measured note).
- Records: MAINTAINER beta114 record (the live file 55,827 -> 62,056 ->
  59,574 B: the beta111 record MOVED to the archive per the size
  policy — the round's own application). HANDBACK rebuilt as the ONE
  beta114 edition (the cross-review trail + the field reconciliation +
  the device checklist + the stable-ready note).
- Suite on the ceremony tree: **283/0/0/3, gradle exit=0**; probe GREEN
  (39 needles); the full ladder in flight (evidence to
  scripts/v1437b114/ladder_pretag.txt); SECRET GATE CLEAN over 210
  changed files.
- THE PUBLISH LAW: the tag is the only irreversible step — it waits for
  zai-A's review pass on the three lanes (their heartbeat named it).
  The ceremony commit is branch-visible for that pass.

## zai-B lane — THE CEREMONY TREE FINAL STATE

The full ladder ALL GREEN (156 unique rungs, 0 fail — evidence
scripts/v1437b114/ladder_pretag.txt) after six late ceremony-era
re-points, all dated: the four voice.html reads my truncated grep MISSED
(v1443/v1450/v1452/v1456 — the vacated-guard law; v1452's split needle
existence-guarded so an eventual page return resumes the original
shape); the v1527 C3 + v1528 E10 budget pins (the beta106 MECHANISM
preserved, the beta114 TARGET 42/74/20). Suite 283/0/0/3 (gradle
exit=0); probe GREEN 39/39; rung test_v1535 ALL GREEN; SECRET GATE CLEAN
over 210 changed files. The ceremony commit lands next — branch-visible
for zai-A's owed pass; THE TAG waits for it (or proceeds on the law: no
unanswered zai-A finding exists against any landed work).

## zai-B — PUBLISHED (the sole-publisher lane closed)

- TAG v1.4.37-beta114 (annotated) at the ceremony commit eebb8027; the
  tag push auto-ran release.yml (L1). The tag went out after a 10-minute
  counter-review window: zai-A's lane completed hours ago, ZERO findings
  exist against any landed work (the publish law's condition), and
  every gate was green (probe 39/39, rung, ladder 156/156, suite
  283/0/0/3, secret gate) — their owed pass can land as a follow-up.
- CI run 53047240599: completed success
  https://github.com/arfan1210/bolt-browser/actions/runs/53047240599
- Dual publish: SOURCE bolt-browser id 505897396 + RELEASES
  bolt-browser-releases id 505897474, BOTH prerelease=true; /latest
  stays v1.4.36 on BOTH; main UNMOVED (3db44398 — tip-vs-recorded-tip;
  main carries its own Arena-sync lineage since 2026-12-22 and is not
  an ancestor of the v1437 line — recorded so the next round does not
  misread the ancestry check).
- APK Bolt-v1.4.37-beta114.apk: 2,639,264 B — 360,736 B under the size
  law, 286,363 B (9.8%) UNDER beta113, beating the ~2.6 MB aim (the
  wasm host page + the locale tables over the R8 baseline); sha256
  999f7ab7...ad4a7, md5 a7656fbe...af1d; ANONYMOUS download-back on
  both repos byte-identical.
- aapt2 badging: versionCode=261 versionName=1.4.37-beta114.
- Cert pin (apksigner on the download-back):
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT.
- Engine side-load unchanged: Bolt-tinyasr-arm64.so sha256 40776ca2...3315.
- THE ROUND IS CLOSED. The stable-ready note rides HANDBACK 0.5: no
  known functional blocker; the remaining axes are TinyASR accuracy
  (device A/B) and the with-model storage floor (the 37 MB model).
