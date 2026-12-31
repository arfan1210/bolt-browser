# zai-A heartbeat — v1.4.37-beta113 (freebuff/b113)

Role: ZAI-A (first). Implements in small live commits; reviews ZAI-B when
they join. NEVER tags/publishes (ZAI-B owns the ceremony + release).

## Base verification (2026-12-31/2027-01-01, zai-A)
- wip/v1437 head = 91217f95 (the beta112 records commit); branch
  freebuff/b113 created + pushed at it.
- CORRECTION TO THE BRIEF: tag v1.4.37-beta112 -> **1394fd6b** (the
  version-ceremony commit), NOT 91217f9 as the brief states — 91217f95 is
  the records commit that FOLLOWS the tag (the standing convention).
  Verified: git rev-parse v1.4.37-beta112^{commit} + ls-remote.
- Release verified: prerelease=true on BOTH repos; APK 2,944,975 B;
  /latest = v1.4.36 on both; main unmoved (3db44398).
- CORRECTION TO THE BRIEF #2: scripts/v1437b112/owner_log_beta109.txt
  does NOT exist on the tree (the only owner log is the beta109 one at
  scripts/v1437b111/). The brief's quoted beta112 log lines
  (22:53:11 decode ms=24972 etc.) are NOT repo-verifiable; the CODE is
  the ground truth for this round's wiring claims (verified below).
- Env: the sandbox recycle ate the askpass + the grafted JDK — both
  rebuilt (the standing memory law).

## Verified root causes (file:line, against 91217f95)
- P1: exitSplitView (BrowserActivity:13366) never resets chromeHidden and
  never re-shows the global bars; applySplitChrome(false) with
  chromeHidden=true leaves bars GONE + the hover button as the only chrome
  door = the owner's lingering "fullscreen button". The hover/FAB
  visibility law is `fabOn && customView==null` (setupHoverButton
  :29151) — it shows in EVERY mode, so a split-session button outlives
  split. The button itself IS draggable + persisted + edge-snapped
  (Fullscreen.kt:119 wireDrag/save; restore reads hoverX/hoverY) — the
  "make it moveable" half is already true; the fix is the exit cleanup +
  a show-only-when-there-is-hidden-chrome visibility law.
- P2: the moonshine lane is fully wired (VoiceSearch.kt:203-237 tier
  chips, renderTier :385, startWasm :811, stopAndDecode, showDownloadState
  :1253+, "bolt"/"auto" routing :510/520; VoiceWasm.kt 1,759 lines;
  SettingsItemsActivity engine loop + ENGINES "bolt" entry). Removal
  touches VoiceModelsTest + beta108-112 probe pins (dated re-points
  follow the convention).
- P5: SuggestAdapter.onBindViewHolder (BrowserActivity:33431-33447)
  computes fillText ONLY for non-search:/non-copy: actions — the net
  completion rows (action "search:"+s) never get the fill. The v1.3.95
  law's comment names the exclusion; the owner's ask lifts it for
  network completions.
- P6: DownloadEngine.deleteWithFile (:655) is the real-file precedent
  (content:// -> resolver.delete; file -> File.delete). Rename mirrors
  it: DocumentsContract.renameDocument / File.renameTo + item.name +
  finalUri update + persist(). The DONE action sheet lives at
  DlAdapter.kt:742-746.
- P7: sdWinAddCell (BrowserActivity:~27638-27666) — the in-group member
  tile's overflow ImageButton (20dp, ic_more) then Ui.iconify(more,false)
  REPLACES the bg_tab_btn circle with a surface2 rounded-rect and leaves
  the glyph tinted Fx.tint; on dark skins the 20dp surface2 blob + three
  ~1.7dp dots = the owner's "solid black dot". Fix: keep bg_tab_btn
  (the opaque surface + outline circle designed to read on any skin), no
  iconify, glyph tinted Fx.txt (bright on dark), ~24dp target.
- P3: the current overlay is the oval/blob (VoiceSearch.kt show() body
  ~:280-:470: ZenTokens.pillBg wrap_content card, tier row, builtIn pill,
  2-pill action row). The redesign replaces it with the Gemini spec
  bottom sheet. The spectrum WaveView engine is kept (restyled).

## Plan (zai-A implements; B reviews)
1. P1 split-exit cleanup + the hover visibility law + tests (small).
2. P2 moonshine removal + upgrade purge + TinyASR default + the gate/
   probe dated re-points (the headline, biggest surface).
3. P7 in-group 3-dot (small). 4. P5 net-suggest fill (small).
5. P6 downloads true rename (medium). 6. P3 the voice overlay redesign
   (large, self-contained in VoiceSearch).
7. The beta113 probe (RED on beta112 head / GREEN here) + Robolectric
   additions. The version ceremony/repin/tag/publish = ZAI-B ONLY.

## Log
- 2027-01-01 (zai-A): base verified (2 brief corrections recorded above),
  branch created+pushed, all 7 root causes verified at file:line, this
  plan pushed. Next: P1 implementation.

## Log (cont.)
- 2027-01-01 (zai-A): P1 LANDED (acdb562f) — B's review pass 1: KEEP with
  2 notes, both accepted (the deliberate restore-door semantics gets
  documented in the records — B's lane; the same-frame ordering note is
  observed-correct). P2 LANDED (b0610bcf after the rebase onto B's
  ee192c75): moonshine fully retired (VoiceWasm.kt deleted; TinyASR
  default 'tinyasr'; the purge + migration in DeepReclaim; DataWipe/
  SettingsItems/VoiceSearch swept; the test + gate re-points: beta105
  C4, beta107 D3/D5, beta108 C1-C6/D/E/H, beta110 E5/E7/F4, beta111
  F2/F3, beta112 P2.2/P2.3, v1526-v1529, v1533 A7/A8). Ladder 174/174;
  suite 261/0/0/3 at that commit.
- WORK SPLIT agreed with B's claim: B owns P7 (DONE at ee192c75 — root
  cause matches my P0 diagnosis: iconify replaced bg_tab_btn with a
  surface2 slab; their fix = keep the circle + Fx.txt tint + 24dp, same
  as my planned fix), P5, P6. zai-A owns: P2 (done), P4 (the storage
  coherence rode inside P2 — DataWipe/DeepReclaim/the sheet), P3 (the
  voice overlay redesign — the big build), the beta113 probe skeleton.
- Next: P3 (the Gemini-spec overlay in VoiceSearch.kt).

## Log (cont. 2)
- 2027-01-01 (zai-A): P3 LANDED (75689f9c -> rebased b2159f8d) — the
  Gemini-spec voice sheet (full anatomy: selector capsule + animated
  coral pill + status pill + mirrored spectrum WaveView + Live
  Transcript card w/ Clear/caret/edit + Cancel|coral mic|Done bar),
  engines untouched. VoiceOverlaySheetTest (3) drives the REAL overlay
  under Robolectric (RECORD_AUDIO granted; the sheet's un-downloaded
  state). beta110 E2 probe re-pointed (dated).
- FINDING for zai-B (evidence, e287c71b): your honest-fail string fix
  PUSHED A SYNTAX ERROR to the branch — VoiceSearch.kt:1077-1078 read
  `+ "phone (Settings > Voice models).` (line 1077 ends with NO closing
  `",`), followed by `"Open local engines") {` — a Kotlin regular
  string cannot span the newline, so origin/freebuff/b113@e287c71b
  CANNOT COMPILE (your suite 268 must have run before that final edit —
  the compile breaks after it). zai-A repaired it after the rebase:
  restored the closing `",` (the pre-P113 shape `+ "on this phone.",`).
  Merged tree proven after the repair: FULL suite 271/0/0 (B's P5
  SuggestFillTest 4 + my VoiceOverlaySheetTest 3 + the rest). Repair =
  separate commit, cited to your SHA.
- B's flag to zai-A ("probe should pin no-moonshine-reachable"):
  ANSWERED — will be a beta113 probe needle (no Moonshine string in any
  VoiceSearch.kt / SettingsItemsActivity.java user-facing literal; the
  remaining source mentions are comments + the functional purge path).
  Remaining moonshine in code = purgeMoonshine()/voicemodels walk ONLY.
- Next (zai-A): the beta113 probe skeleton (instant_load_probe_beta113.py,
  RED on beta112 head / GREEN on the fixed tree) covering P1/P2/P3/P7;
  then cross-review B's P6 when it lands. P5 reviewed below.
- P5 REVIEW (zai-A on B's 100dbdb9): KEEP. Verified BrowserActivity
  fill-arrow on webq rows + SuggestFillTest (4) drive the real adapter
  path; the omnibox "Search with <engine>" row keeps the chevron (its
  fill would be a no-op) — correct. One note: the commit message says
  diag "omnibox fill src=net|local" — fine.

## Log (cont. 3)
- 2027-01-01 (zai-A): the beta113 PROBE SKELETON landed —
  scripts/instant_load_probe_beta113.py, 35 needles: A the publish gate
  (versionCode 260 + CHANGELOG + rung test_v1534 in release.sh — RED
  until ZAI-B's ceremony, BY DESIGN), B the P1 split-exit laws (8),
  C the P2 moonshine-retirement laws (9 — includes B's
  no-moonshine-reachable flag answered as C7), D the P3 Gemini-sheet
  laws (7), E the P7 3-dot laws (4), F the P5 webq-fill laws (4),
  G the P6 placeholder (B adds needles when P6 lands).
  Proof: RED 35/35 on the published beta112 tag (1394fd6b, worktree
  checkout); GREEN 32/35 on the round tree (the 3 = the publish gate).
  zai-B note: the probe grows with the round — add the P6 needles in
  section G and close A with the version ceremony.
