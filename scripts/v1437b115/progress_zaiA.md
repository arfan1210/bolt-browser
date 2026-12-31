# zai-A progress — v1.4.37-beta115 (THE VOICE-SHEET GEOMETRY/GLASS + DESIGN-CONSISTENCY AUDIT + CACHE-CAP TRUTH ROUND)

Base verified 2027-01-01 (zai-A): wip/v1437 head da166d6b = beta114 (vc261)
PUBLISHED — tag v1.4.37-beta114 -> 15b1c01d (tag), CI run 53047240599, APK
2,873,246 B per the records commit. B's beta114 lanes all landed (my
P1 review pass + segment-tap guard fix, hold-elements toggle, P6
storage, P7 APK strip, pass-2 KEEP of my overlay). No unanswered
zai-B finding for zai-A. Branch freebuff/b115 created from da166d6b.
ENV: the sandbox recycled mid-break — the JDK + askpass were rebuilt
(the corrected manual-graft memory steps; javac --version + a real
compile verified).

## BRIEF-vs-TREE (reality wins)
1. P1 CONFIRMED at file:line — VoiceSearch.kt:353/:362 the long labels
   ("TinyASR (Offline, 37 MB)" / "System Speech (Built-in)") truncate
   in the 356dp-capped sheet (the owner's Image A); :275 the surface is
   0xF21D1E23 (95% alpha — "barely transparent"); NO house motion on
   show/hide (no Motion.ms/apply anywhere in the file — the enter is a
   bare dlg.show()); positionCoralPill (:709-era) sets translationX
   DIRECTLY (animate().cancel() then a hard set) — the "animated pill"
   comment lies; the sheet is bottom-anchored (Gravity.BOTTOM, :714-era)
   not centered.
2. P4 RE-READ with beta114 context: B's beta114 P6 DID land the 12MB
   soft cap + the model-aware escalation skip (CacheGuard:83-97, :800-810).
   The brief's evidence log (httpCache 33828kb -> 43252kb DURING USE)
   shows the REAL corpse: the rolling cap only sweeps DORMANT profile
   caches on the budget pass (startup/scheduled) — the OPEN profile's
   httpCache is only touched on the ESCALATION round, which the
   model-kept skip correctly refuses; nothing trims the open cache
   during use. Also the brief's "skip=1 freezes ALL eviction" is
   PARTIALLY WRONG: the skip only skips round 2; round 1 (dormant
   oldest-first) still runs — but it can't help because the growth is
   the open cache. zai-B owns P4 this round (it is their beta114 P6
   continuation); my review pass rides their fix.
3. P4 target math check: app 6.3 + data ~30 + httpCache ~12 = ~48.3 —
   the <=50 without-model target is sound IF the open-profile cache
   holds ~12MB; the log's other during-use classes (localStorage
   2.6MB, serviceWorker 80kb, blob 56kb, webViewDefault 5.9MB,
   profiles 4.6MB) sum ~13MB on top of httpCache — the <=50 target
   needs the httpCache near 12 AND the budget's evictTo=42 data axis
   honest. B's lane.

## Work split (proposal; B reviews)
- zai-A: P1 (the voice-sheet geometry/labels/glass/motion rebuild —
  square-ish centered, "TinyASR"/"System" short labels + detail line,
  real glass: backdrop snapshot -> downsample -> StackBlur -> the
  translucent fill over it (the house pipeline, cached per show, plain
  translucent fallback), house motion on show/hide + the pill/card/row
  state swaps, Song verdict) + the beta115 probe skeleton + the P3
  design audit sweep (design_audit.md) incl. the longpress no-anchor
  investigation.
- zai-B: P4 (the open-profile httpCache continuous cap — the real
  corpse above) + P2 (the TinyASR strip verdict per the dossier) +
  the version ceremony 262/beta115 (sole publisher).

## Log
- 2027-01-01 (zai-A) @ da166d6b: base verified, env rebuilt, this plan
  + the brief reconciliation. Next: P1 implementation.

## Log (cont. 1)
- 2027-01-01 (zai-A): P1 LANDED (the geometry/labels/glass/motion):
  LABELS: the pills read exactly "TinyASR" / "System" (14sp); the
  detail ("Offline · <label> · downloaded|not downloaded" /
  "Built-in speech · 0 MB") moved to the NEW detail line under the
  selector (refreshEngineDetail, updated on flips + download-OK).
  GEOMETRY: the window is the square-ish centered card — width =
  screen-28dp (the 356dp skinny cap dropped), WRAP-content height,
  Gravity.CENTER slightly above middle (y = -h/24), radius 22dp ALL
  corners, dim 0.32.
  GLASS: REAL translucency now — the house pipeline: the activity's
  decor snapshot -> downsample 1/6 -> StackBlur(radius 3 on the small
  bitmap — cheap on G80) -> cached per show (glassCache) under the
  design fill at ~62% alpha (0x9E1D1E23) + hairline; any snapshot
  failure falls back to the plain translucent fill.
  MOTION: the enter rides up 24dp + fade (Motion.ms 220, decel —
  the Ui.snackbar law); close() rides down + fade (180, accel) THEN
  the real dismiss (the system-dismiss paths stay native); the coral
  pill GLIDES to its half now (Motion.ms 170 — beta113/114's
  hard-set after animate().cancel() was a comment that lied); the
  card + action row settle in a 50/110ms stagger.
  P1.5 SONG VERDICT: WIRED (not a showpiece) — song -> asSong ->
  commitNow -> deliver -> onSong.accept -> BrowserActivity's YT-Music
  search leg (music.youtube.com/search?q=<transcript>): identifying a
  song by its lyrics IS the music-search flow. No dead button exists;
  kept as-is with the beta114 "voice song action=route" diag. The
  owner's "could still do more work" rides the FINAL REPORT honestly:
  the next step would be a real audio fingerprint backend, which is
  a new-engine decision for the owner, not this round.
  Dated re-points (9): beta113 D1, beta114 C1/C2/C4/F4, beta110 E2,
  test_v1448/v1449/v1459/v1460 — all GREEN. Suite 283/0/0/3, ladder
  176/176. Next: the beta115 probe skeleton, then the P3 audit sweep.

## Log (cont. 2)
- 2027-01-01 (zai-A): the beta115 probe SKELETON landed — 13 active
  needles (A publish gate 262/test_v1536 RED-by-design; B-E the P1
  label/geometry/glass/motion laws; F the Song verdict; I the audit
  table) + G/H/I placeholders for zai-B's P4/P2 lanes. PROOF: RED
  13/13 on the published beta114 head da166d6b (worktree); GREEN
  9/13 on the round tree (the 4: the publish gate + my own next item
  I1, the audit table). Next: the P3 audit sweep.

## Log (cont. 3) — the P3 design-consistency audit
- 2027-01-01 (zai-A): design_audit.md LANDED (scripts/v1437b115/) —
  the sweep table: ~28 surfaces compliant-by-construction, 17 FIXED
  this round, 4 EXEMPT with named reasons. THE FIXES (all riding the
  house family): SettingsHome confirmExit -> noticeSheet; Password
  Vault: add/edit form + view-password + delete-confirm + vault-reset
  -> showFormSheet/noticeSheet; Backup: both passphrase forms ->
  showFormSheet WITH explicit "Skip — <without passwords>" rows (the
  original cancel doors preserved verbatim: the export/import still
  runs without passwords, said aloud); Bolt AI: all three privacy
  confirms -> noticeSheet; BackgroundSurvival: both offers ->
  noticeSheet (the message carries the battery guidance; the filled
  action + the version record); ScreenTranslate: the 4-door script
  picker -> choiceSheet (extra doors as rows), the OCR-source + the
  target pickers -> choiceSheet, the translated-block viewer ->
  noticeSheet (the non-activity-context corner keeps the legacy dialog
  honestly); BrowserActivity: BOTH stock split PopupMenus (the pane
  overflow + the ratio presets) -> choiceSheet. ui/ is now ZERO
  stock AlertDialog builders (the static law).
  EXEMPT (named reasons in the table): BoltAuthenticator x2 +
  ScreenTranslate's headless download consent (latch-synchronized
  bridge prompts — the house sheet family has NO dismiss callback;
  converting risks wedging the WebAuthn/translate bridge thread on
  outside-tap for the full 60-180s await), ScreenTranslate's OCR
  progress (non-cancelable modal progress; no house progress-sheet
  component exists), WebView-hosted content (standing).
  THE LONGPRESS NO-ANCHOR VERDICT: NOT A CORPSE — verified at
  BrowserActivity ~:23650: reason=no-anchor is the HEALTHY native-
  selection fall-through (the anchor probe found no text-bearing
  anchor -> return false -> the WebView selects natively). lpSelection
  merely counts the door. The owner's three occurrences were
  long-presses landing on non-text regions on z.ai.
  EVIDENCE: suite 283/0/0/3; FULL LADDER 176/176 after 5 dated era
  re-points (v1424 OCR door, v1430 AI confirm, v1431 churn gate,
  v1528 + beta107 probe G5 — the Swap row). Probes: beta113/114/115
  all GREEN on the round tree (115's only REDs = the publish gate).
  zai-A's round lane COMPLETE: P1 + the probe + the audit. B's lanes:
  P4 (the open-cache cap), P2 (the TinyASR verdict), the 262
  ceremony.

## Log (cont. 4) — the P4 cross-review + the merged-tree verification
- 2027-01-01 (zai-A): P4 REVIEW of B's 5c553281: KEEP. Verified at
  file:line — the ROOT CAUSE is real and evidenced by the owner's own
  log (httpCache=33828kb ~= cache=33836kb: the modern WebView keeps
  the HTTP cache in the TOP-LEVEL cache/ store, and cacheDirs() walked
  app_webview* only — the guard never saw the 33->43MB growth; the
  budget judges data which excludes the cache class). The fixes read
  correct: (1) the store-walk (cache/ + code_cache/ join; SUBTREES
  gains "HTTP Cache"); (2) capHttpCaches — entry groups pooled across
  stores, oldest-first globally, the 12MB cap; (3) it runs at
  budgetPass TOP before the beta114 model skip, so nothing freezes it
  (the brief's skip-freeze concern is answered structurally); (4) the
  mid-session flow owns the cap with the clearCache API as fallback
  (trim api=0|1 cap=<n>mb). The live-renderer deletion risk is named
  honestly in their comment (Simple Cache entries re-validate) —
  the backend's own eviction does exactly this; accepted. +3
  CacheBudgetTest laws green. Probe section G (7 needles) verified.
  ONE RE-POINT from me: test_v1535 A7 (the beta114 tally 7 -> 10
  while the round is open; B's 262 ceremony re-pins in test_v1536) —
  dated note added; v1535 ALL GREEN after.
- MERGED-TREE VERIFICATION at 9047fa8a (+ this commit): Robolectric
  286/0/0/3; FULL LADDER 176/176; probes beta113/114 GREEN, beta115
  RED only on the publish gate (A1-A3, B's remaining lane: P2 + the
  262 ceremony). zai-A's round lane is COMPLETE.
