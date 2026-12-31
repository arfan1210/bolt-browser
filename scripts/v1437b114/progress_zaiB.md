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
