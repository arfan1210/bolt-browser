# zai heartbeat — v1.4.37-beta112 (freebuff/b112)

Base: origin/wip/v1437 head ebd35b23 (beta111 vc258 PUBLISHED, tag
v1.4.37-beta111 -> 83eee0d6, APK 2,928,643 B verified on the releases repo;
/latest = v1.4.36). Branch freebuff/b112 pushed at creation.

## The plan (zai tractable items; qwen takes P1 TinyASR + P7 online voice)

**P2 voice sheet + settings-row audit (owner e).** Root cause verified at
SettingsItemsActivity.java:665-729 — each engine row = Ui.sheetRow
(horizontal) with label(weight=1) + Local badge + Download + Use + Delete
(3 wide `Ui.quiet` buttons, 22dp paddings ≈ 300+dp on a ~324dp sheet field):
the label measures to ~0 width and wraps VERTICALLY (owner screenshot: 1ch
vertical text). The System (online) row survives only because it has one
button. FIX: every engine row becomes a vertical BLOCK — line1
[ name+size+active label (weight 1, ellipsize) | Local/Online badge ],
line2 [ Download | Use | Delete ] each with layout_weight=1 (equal thirds,
>=48dp targets). Probe contract kept: >=3 Ui.sheetRow calls + >=2 Local
badges + >=1 Online badge inside showVoiceModels (beta110 F3/F4); beta108
C-pins (diag lines, Delete all) stay in the method head. Then audit every
other multi-button horizontal row for the same starvation.

**P3 quick-settings search (owner f).** Root cause verified at
BrowserActivity.java:29958-29979 — the QS sheet's search field is a fake
TextView: tap just closes the sheet and launches SettingsHomeActivity
("takes me to deep settings"). FIX: the field becomes a real EditText;
typing renders results from the SAME index SettingsHomeActivity builds
(81 entries, phantoms=0) inside the QS sheet (matrix+card step aside while
a query is live); tapping a result deep-links the real row. The index
builder moves to a shared static form in SettingsHomeActivity
(buildIndexFor(ctx, sink)) with a tiny Sink interface so the home screen
keeps byte-identical behavior; the QS sheet implements its own sink
(deep links + satellites). Diag `quick search len=<n> results=<m>` —
privacy law wins over the brief's `query=` shape: the query text is
keystrokes, the DevLog never carries keystrokes.

**P4 split entry picks (owner d).** enterSplitView
(BrowserActivity.java:11634) auto-creates a fresh home tab for the bottom
pane. FIX: entry opens the grouped tabs menu in ENTRY pick mode (new
requestCode REQ_SPLIT_ENTER=1043, extra pick_enter=true) to choose the
second pane's tab; TabsActivity's dock "+ New tab" button becomes the
"New blank tab" answer in that mode (result extra new_blank=true); the
picker retitle says "Pick the 2nd split tab". First pane = current tab.
Diag `split enter pick=menu second=<tid|new>`.

**P5 split chrome (owner a,b,c,g).**
- (a) black bar on hide: mountPane (BrowserActivity.java:11302-11322)
  pins the pane web at topMargin=44dp below its bar; hiding the bar
  leaves a 44dp UNPAINTED strip (window background) = the black bar.
  FIX: bar-inset law — when bars hide, the web's bar-side margin
  collapses to 0 (page fills the pane); when shown, back to 44.
- (c) black bar after EXIT: showTab re-attaches the web with
  `flContent.addView(w)` (10509, no LayoutParams) so the view KEEPS its
  44dp topMargin from the pane -> single-pane shows the leftover black
  top bar. FIX: unmountSplit resets both pane views' margins (0) before
  detach + diag `split exit cleanup views=<n>`.
- (b) bottom tab bar: the bottom pane's bar moves from the pane's TOP to
  BOTTOM gravity (screen-bottom anchored); its web inset flips to
  bottomMargin. Overflow gains Settings + Dark/Light entries (owner g,
  <=2 taps). Top pane keeps its top bar.
- (c2) FAB scope: the FAB is a GLOBAL feature (normal-mode hide/show is
  an owner-confirmed win; Interactions row turns it off); it stays in
  both modes — split-only leftovers (pane bars/grip) die with the panes.

**P6 recreation trigger (owner log `theme recreate door=resume
hash=48561035->48561035 skin=5 gen=0->2`).** Two QS doors bump Fx.skinGen
with NO change the recreate can show: (1) the QS theme tile
(BrowserActivity.java:29439) bumps skinGen even when the user re-picks the
SAME mode (a value-equal pick); (2) toggleFullscreenMode (28960) bumps
skinGen unconditionally while Fullscreen.apply already applies the window
live in the SAME call — the next-resume recreate re-does it, destroying
every tab's WebView for zero visual delta (hash unchanged proves no
change). No test_v gate pins either bump (verified by grep). FIX: guard
the theme tile's bump (value change only); remove the fullscreen bump
(the live apply owns the window; other screens never consume it —
fullscreen is a per-window flag, and themeStamp ignores it). Genuine
layout channels (skin switch, urlBarBottom, notch, mode flip) keep their
bumps.

Order: P2 -> P3 -> P4 -> P5 -> P6, each a commit pushed the same step.
Then qwen's P1/P7 review, the beta112 probe RED/GREEN, repin ladder,
version ceremony 259/beta112, CI publish, records.

## Log
- 2026-12-31 (zai): base verified (tag/APK//latest), branch created+pushed,
  sources read (Ui.java, SettingsItemsActivity voice sheet,
  SettingsHomeActivity index+search, BrowserActivity QS sheet + split
  + resume gate, TabsActivity pick mode, SplitState, mountPane/showTab
  attach paths). Plan written. Next: P2.

## Log (cont.)
- 2026-12-31 (zai): ALL FIVE TRACTABLE ITEMS LANDED on freebuff/b112
  (each commit pushed the same step; compile leg green each time):
  - 730a5b56 P0 plan (heartbeat)
  - 03c8e6ae P2 voice sheet two-line engine cards (SettingsItemsActivity;
    audit verdict: the other multi-button rows use narrow chips — not
    starved; the voice sheet was the only corpse)
  - 6a78eea5 P3 the REAL quick-settings search (shared 81-entry index via
    SettingsHomeActivity.buildIndexFor + Sink; EditText + in-sheet results;
    diag quick search len=<n> results=<m> shown=<s>)
  - 8ac57fb1 P4 split entry PICKER (REQ_SPLIT_ENTER=1043, pick_enter extra,
    new_blank marker; enterSplitWithTab never closes a pre-existing tab)
  - 258afd08 P5+P6 (bar-inset law + bottom-anchored bottom bar + Settings/
    Dark-Light overflow door + exit inset cleanup; P6 kills the two
    no-change skinGen bumps — value-equal theme re-pick + the dead
    fullscreen bump)
  Compile: compileDebugJavaWithJavac BUILD SUCCESSFUL after each item.
  Split Robolectric suites green: ChromeFabTest 5, CrashReproTest 8,
  SplitPaneBarsTest 5 (+2 new: fullscreen inset collapse, exit inset
  reset), SplitRestoreTest 7, SplitViewTest 4 — 29/29, 0 failures.
- Next: the beta112 probe (RED on beta111 tag/GREEN here), the voice-sheet +
  quick-search Robolectric tests, full suite + ladder locally, then qwen
  P1/P7 review + the version ceremony. qwen not yet on the branch
  (checked at 258afd08; will re-fetch before review).

## Log (cont. 2)
- 2026-12-31 (zai): REVIEWED qwen's P1 (commits 9c0ce920 + 8f552ac4) with
  evidence: the pinned upstream SHA c2e03f26 verified in
  scripts/build_tinyasr_engine.sh:16; the plan file's upstream contract
  (commit=appended, replace=tinypar-only-never-loaded, session.rs
  finish_here gated on m.para) is internally consistent with the owner's
  log (mode=reset commits=43 words=0 -> the beta110 reset WAS the bug).
  Qwen's beta110-probe D1 repin (reset->appenditive) is a legitimate
  dated re-point of a contract that was WRONG. Compile + FULL suite on
  the merged tree: 259 tests, 0 failures, 3 skipped (254 mine-era + 6
  qwen TinyAsrFinishTest... 9 total in the class). Ladder: 173/173 ALL
  GREEN with the grafted JDK (env note: the sandbox recycle ate
  ~/jdk21 — re-grafted from the deb per setup_toolchain.sh's recipe).
- The beta112 probe extended with zai's P2-P6 sections (25 checks):
  GREEN on branch; RED 30 on beta111 tag 83eee0d6 (verified myself in a
  detached worktree — qwen's RED-5 claim reproduced exactly).
- Next: qwen's P7 lands; then my final review + the version ceremony
  (259 vc / 1.4.37-beta112) + repin + records + CI publish.

## Log (cont. 3)
- 2026-12-31 (zai): **P7 TAKEN OVER from qwen** (silent ~35 min after their
  plan push; the handoff law: the plan is the dossier). Zai's own web
  research AGREES with qwen's honest-fail design: no honest keyless free
  cloud STT exists (all candidates keyed/account-metered; Web Speech API
  absent from Android WebView; Puter.js = user-pays account model). Shipped
  the honest-fail: the voice-sheet tier relabeled "System speech (the
  phone's own service)" + badge System (the dead Online badge retired);
  the sheet carries the online verdict note; a dead system lane now fails
  ACTIONABLY (notice sheet naming the service + one-tap "Open local
  engines" -> the voice models sheet; diag voice sys fail sheet=1
  reason=sys-<n>); the consent gate unchanged (opt-in, honest wording).
  Dossier: scripts/v1437b112/online_voice_verdict.md. The beta110 probe's
  E1/E2/E6/E7/E8 + my beta112 P2.3 re-pointed with dated notes (the
  relabel legitimately moved the pinned strings). beta112 probe: ALL
  GREEN here, RED 36 on the beta111 tag (30 + the 6 P7 checks).
  Robolectric: VoiceSheetRowsTest + VoiceModelsTest + TinyAsrFinishTest
  green.
- REMAINING: the version ceremony (259/1.4.37-beta112 + test_v1533 +
  repin_gates_1533 + the CI label 259/0/0/3), the full ladder + suite on
  the final tree, HANDBACK/CHANGELOG/MAINTAINER records, the tag push +
  CI publish, download-back verification.
