# zai-A progress — v1.4.37-beta114 (THE VOICE-OVERLAY FINISH + SIZE-DIET ROUND)

Base verified 2027-01-01 (zai-A): wip/v1437 head 06318462 = beta113
(vc260) PUBLISHED — tag v1.4.37-beta113 -> 32c3ca45, CI run 53027816569,
APK 2,925,627 B, records commit follows the tag. No unanswered zai-B
finding for zai-A (B's last note — the togglePause counter-review
invitation — was answered at 0b9ed75f before the ceremony). Branch
freebuff/b114 created from 06318462. Local checkout was stale at
0b9ed75f (vc259) — moved to the published head before ANY work.

## BRIEF-vs-TREE (reality wins; three findings)
1. P1.1 CONFIRMED with evidence — VoiceSearch.kt:365 passes
   `positionCoralPill(!TinyAsr.isActive(a) && engine=="online")`:
   positionCoralPill(tinySide=true means TinyASR side), so with TinyASR
   ACTIVE (the default) the argument is FALSE -> the coral pill lands on
   the SYSTEM side. Exactly the owner's Image B. Fix: the argument is
   TinyAsr.isActive(a) (the pill follows the voiceBackend engine state,
   not the legacy voiceEngine routing pref).
2. P3.2 PARTIALLY REFUTED — the beta113 overlay's Done->Download path IS
   inline (showTinyDownloadState -> TinyAsr.downloadBlocking with
   progress in the sheet, metered ask included); the tree never routes
   the overlay's Download to Settings. The owner's deep-settings journey
   in the log: the inverted pill made System look active -> the owner
   tapped it -> sys-13 fail -> the honest-fail sheet's "Open local
   engines" -> Settings -> downloaded there. ALSO found at :1117: the
   sys-fail fall calls showTinyDownloadState() UNCONDITIONALLY — even
   when TinyAsr.ready it shows a stale Download state. Fixes ride P1+P3.
3. P4 REFUTED ON CODE — both lanes DO bind streaming text into the
   transcript EditText (tiny: handleTinyJson -> buildTinyLive ->
   status.text = live at :1280; sys: onPartialResults -> status.text =
   ps[0] at :984) and the log's own "voice tier=tinyasr live ms=" stamps
   prove live text landed mid-utterance. The owner's blank-card
   experience traces to (a) the System-lane deception (P1 — sys-13
   produces no audio on the RMX2020, a standing corpse) and (b) coarse
   partial cadence on some sessions (log: partials=1 words=0 raw=[]).
   Action: PIN the binding with a Robolectric test that drives real
   partial/commit events through the sheet + the "voice live update
   words=" diag; the wiring itself needs no change.

P5.3 VERDICT (Song): WIRED, not a showpiece — song -> asSong=true ->
commitNow -> deliver(out) -> onSong.accept -> BrowserActivity's YT-Music
search leg (music.youtube.com/search?q=). Keep; add the
"voice song action=route" diag.

## Work split (proposal; B reviews + takes the rest)
- zai-A: P1 (selector single-active + honoring) + P4 pin (live-text
  test + diag) + P2/P5/P3 (the compact glass overlay rebuild: 2-option
  selector, pill-only state row, live middle, Song/Clear/Done row below,
  theme-coloured Done/Download 3rd button, transparent backdrop, glass
  fill) + the beta114 probe skeleton (RED on 32c3ca45 / GREEN here).
- zai-B: P6 (storage diet: cache-class caps for the <=50 MB
  during-use target) + P7 (APK size diet: retired-moonshine assets
  strip, shrinkResources) + the version ceremony 261/beta114 (sole
  publisher). B: the heartbeat files changed on disk mid-flight are
  read fresh each pass (L2).

## Log
- 2027-01-01 (zai-A) @ 06318462: base verified, branch created, this
  plan + the brief reconciliation above. Next: P1 implementation.

## Log (cont. 1)
- 2027-01-01 (zai-A): P1 LANDED — four fixes, all root-caused:
  (1) VoiceSearch.kt:365 the INVERTED PILL argument -> positionCoralPill(
  TinyAsr.isActive(a)) (the pill follows voiceBackend, never the legacy
  voiceEngine pref); (2) the pill stuck on System after a System tap —
  selectEngine(false) never wrote voiceBackend AND the tinyHalf tap
  no-oped while isActive (setActive(false) added symmetrically +
  tinyHalf ALWAYS routes selectEngine(true)); (3) the sys-fail fall at
  :1117 honored: ready -> startTiny() (no stale Download state over a
  ready engine); (4) the truncated subtitle left the pill's side — the
  state row is the pill alone (centered), sub rides below the spectrum.
  P1.3: the download-OK branch marks active + re-renders the pill.
  Diag "voice selector active=tinyasr|system" at show() + both flips.
  NEW TEST selectorPill_singleActive_followsTheActualEngine (drove the
  build: it caught bug (2) — the pill never returned). Voice suites
  5/9/6/1 green; beta113 probe GREEN; test_v1534 dated re-point
  (17->18, 276->277 while the round is open; B's ceremony re-pins the
  final tally in test_v1535). Next: P4 pin (live-text test + diag).

## Log (cont. 2)
- 2027-01-01 (zai-A): P4 PINNED — the binding was already correct on the
  tree (both lanes: handleTinyJson -> status.text at :1280-era, sys
  onPartialResults -> :984-era); the proof is now a LAW:
  liveTranscript_rendersEveryStreamingEvent_asItArrives constructs the
  REAL overlay (reflection on the private nested class — the house
  pattern), shows it, drives REAL event batches through its own
  handleTinyJson (parseEvents' own JSON shape: partial open/tail,
  commit words), and reads the card it owns — partial renders while
  speaking, the growing partial replaces the stale one, committed words
  stay + the live tail follows, never blanks between events.
  NEW DIAG "voice live update words=<n>" (counts only — privacy law:
  never the utterance). test_v1534 tally re-point 277->278. The blank
  card on the owner's device traces to the P1 pill (System-lane
  deception: sys-13 produces no audio on the RMX2020) + coarse partial
  cadence — both named in the heartbeat's brief-vs-tree section.
  Next: the P2/P5/P3 compact glass overlay rebuild.

## Log (cont. 3) — the P2/P5/P3 compact glass reflow
- 2027-01-01 (zai-A): P2+P5+P3 LANDED — the overlay is the COMPACT GLASS
  SHEET now: window min(356dp, screen-28dp) bottom-centered, dim 0.35,
  tap-outside dismisses (setCanceledOnTouchOutside), the page visible
  behind; the surface is the design's #1D1E23 at 95% alpha + hairline
  (the honest CHEAP GLASS — real backdrop blur needs the window snapshot
  and janks on G80-class; SHIPPED: translucent glass, noted honestly).
  THE REFLOW (owner f): the card's MIDDLE is the live preview — the
  card is the EditText (112dp) + one folded footer line ("Transcribing
  speech in real-time · Tap text to edit"); the header row is GONE.
  THE ACTION ROW (owner f+g): [Song][Clear][Done/Download] BELOW the
  card — Done/Download is the THEME filled coral pill (filledPill,
  P3): "Download" while the active engine's model is missing (the
  existing INLINE downloadBlocking path rewrites it: Download -> "42 %" ->
  Done + startTiny — NO settings jump), "Done" otherwise (commitNow).
  Cancel = the top-row outline pill beside the drag handle. THE MIC
  (compact): one halo + 46dp coral circle + inline caption, below the
  action row. Spectrum 56dp. Glass card at 90% alpha.
  P5.3 SONG verdict: wired (asSong -> commitNow -> deliver ->
  onSong -> YT-Music search); diag "voice song action=route" added,
  logged AFTER commitNow so the era 120-char needle holds.
- ENV NOTE (recorded to memory too): the sandbox recycled mid-round
  (lost /home/z/jdk21's runtime bits + askpass) — the JDK was re-grafted
  MANUALLY (the full lib/ + conf/security sweep; setup_toolchain.sh
  does NOT exist — the prior memory was wrong; corrected). A half-graft
  passes javac --version then crashes like a code bug (tzdb.dat
  InternalError) — diagnosed before re-pointing anything.
- EVIDENCE at this tree: Robolectric 278/0/0; FULL LADDER 175/175
  (v1449 dated re-point x2: the header->action-row reflow + the theme
  Done pill); beta113 probe GREEN.

## Log (cont. 4) — the beta114 probe skeleton
- 2027-01-01 (zai-A): instant_load_probe_beta114.py LANDED — 21
  needles: A the publish gate (261/CHANGELOG/test_v1535 — RED until
  zai-B's ceremony, by design), B the P1 selector laws (5 — incl. the
  persisted System choice + the ready-honoring fall), C the P2
  compact-glass laws (4 — content-sized window, light dim,
  tap-outside, the glass fill), D the P3 theme-button laws (2 — the
  filledPill + the INLINE download), E the P4 laws (2 — the live diag
  + the pinned binding), F the P5 reflow laws (4 — the action row,
  the Song verdict diag, the folded footer, the two-option selector),
  G/H/I the P6/P7/hold-elements placeholders (zai-B's needles land
  with each fix — the probe grows with the round).
  PROOF: RED 18/18 on the published beta113 head 06318462 (worktree
  checkout); GREEN 18/21 on the round tree (the 3 = the publish gate).
  zai-A's round lane is COMPLETE: P1, P4, the P2/P5/P3 reflow, the
  probe. Remaining: B's hold-elements + P6 + P7 + ceremony; my review
  pass on each as they land.
