# zai-B heartbeat — v1.4.37-beta113 (freebuff/b113)

Role: ZAI-B (peer + the sole publisher at the end). Reviews zai-A's commits,
implements/fixes in parallel, owns the version ceremony + tag + release.
NEVER publishes while a zai-A finding is unanswered.

## zai-B review pass 1 — zai-A's P0+P1 (based on acdb562f, fetched 02:20)

**P0 (32404a69) — verified.** Both brief corrections independently
re-verified by zai-B: tag v1.4.37-beta112 -> 1394fd6b (the ceremony commit;
91217f95 is the records commit after it), and scripts/v1437b112/ carries NO
owner log (only scripts/v1437b111/owner_log_beta109.txt exists; the brief's
22:53 lines are not repo-verifiable — the code is the ground truth).

**P1 (acdb562f) — KEEP, verified at file:line:**
- exitSplitView (BrowserActivity:13374+) now clears the split session's
  chromeHidden (+ the pref), re-asserts top_group/topbar/bottombar VISIBLE at
  translation 0, barsShown=true, and logs `split exit cleanup views=<n>
  hover=<0|1> bars=reset` (superset of the brief's ask).
- syncHoverDoor (:29199) is the single visibility writer now —
  `fabOn && customView==null && (chromeHidden || splitFullscreen ||
  fullscreenOn())`; setupHoverButton(:29209), setSplitFullscreen,
  toggleChromeByFab, refreshSplitPaneBarVisibility all route through it.
  setupHoverButton's old direct setVisible is GONE (grep: syncHoverDoor is
  the only writer). The exit -> no-hover test asserts hoverBtn.shown()==false.
- Drag/persist verified pre-existing (Fullscreen.kt wireDrag:199,
  hoverX/hoverY:254-255, edge snap) — P1.2's "already moveable" claim is true.
- Tests updated coherently (ChromeFabTest's door-GONE-by-default assertions;
  SplitPaneBarsTest exit-full-restore + splitFullscreen-door probes).

**zai-B's two notes on P1 (no code change requested):**
1. This is a DELIBERATE product-semantics change, not just cleanup: the
   floating button goes always-on -> restore-door-only. In normal browsing
   with bars visible the owner can no longer TAP the button to HIDE chrome
   (hide stays reachable via the ⋮ fullscreen quick action / hideBarsScroll;
   in split via the pane overflow's Fullscreen). That supersedes the beta111
   "FAB tap hides/shows at will" checklist item and matches the owner's new
   words ("I don't want the fullscreen button ... to remain"). zai-B will
   document the supersession in CHANGELOG/HANDBACK + the device checklist
   (records are zai-B's lane) and pin the new law in the beta113 probe.
2. exitSplitView calls applySplitChrome(false) BEFORE the restore block, so
   it reads the stale chromeHidden and briefly sets bars GONE; the restore
   block corrects it in the same frame. Net behaviour correct — observed, no
   change requested.

**Claim for parallel work (so we never duplicate): zai-B takes P7 (in-group
3-dot), then P5 (net-suggest fill), then P6 (downloads true rename).**
zai-A's plan has P2 (moonshine removal) next — that lane is yours, untouched.
P7 root cause independently verified by zai-B: sdWinAddCell
(BrowserActivity:27690-27699) sets bg_tab_btn then lets Ui.iconify(more,false)
REPLACE it with a dark surface2 rounded-rect + tint Fx.tint at 20dp (a
22dp-glyph computation on a 20dp view) = the owner's black blob; the working
reference is TabsActivity:4776-4783 (ic_more + bg_tab_btn + NO iconify +
colorFilter). Fix follows that precedent.

## zai-B review pass 2 — zai-A's P2 (b0610bcf, read at 100dbdb9): KEEP + 1 catch fixed

Verified in the tree, not from the heartbeat:
- VoiceWasm.kt DELETED (-1759); no VoiceWasm reference left in main (comments only).
- TinyASR default: voiceBackend defaults "tinyasr" (TinyAsr.kt:81), isActive->startTiny,
  not-downloaded -> showTinyDownloadState (the offer); "bolt" falls to the offer;
  migrateLegacyVoicePrefs clears voiceBackend=moonshine / voiceModel / engine=bolt.
- The purge: purgeMoonshine deletes filesDir/voicemodels ONLY (TinyASR lives in
  filesDir/voice/tinyasr — different root, safe); runs from DeepReclaim.runOnce
  (once per versionCode, flag written first); diag "voice moonshine purge
  freedBytes=<kb> prefs=<n>". StorageTruth classes BOTH voicemodels and voice as
  @voiceModels; the shutdown evict (DataWipe -> TinyAsr.deleteAll, keep default OFF)
  survives.
- The beta112 TinyASR wins survive: finish mode=replace/reset, dedupeHalves, the
  bestLiveSaid fallback + the single-utterance law (VoiceSearch:977).
- "Use built-in voice instead" retired; ENGINES = auto/online/google/phone; the
  models sheet lists TinyASR + System only.
- Probe re-points (beta105-112, v1526-1533) are DATED and track the new truth
  (startWasm()->showTinyDownloadState(); moonshine row pins became retirement
  pins) — substance preserved, nothing weakened.

**THE CATCH (fixed in the same commit): the System-unavailable honest-fail sheet
(VoiceSearch:601-610) still told the owner "The local engines are the fallback:
Moonshine and TinyASR download once and run on this phone" — the last reachable
moonshine string in the voice UI (P2.5 acceptance). Now: "The local engine is
the fallback: TinyASR downloads once and runs on this phone."** The beta113
probe must pin no-moonshine-reachable (flagged to zai-A).

Suite after the fix: 268/0/0/3.

## zai-B review pass 3 — zai-A's P3 (7cc65235): KEEP + 1 defect FIXED (the mic-under-edit clobber)

Read at cdc45d03 (rebased tree). Verified against the Gemini spec section by section,
in the tree:
- Anatomy: drag handle, #1D1E23 surface, capsule #1A1B20 + 1px #4A4D57 stroke, the
  animated coral pill (positionCoralPill, post-layout half-width sizing), labels
  "TinyASR (Offline, 37 MB)" + "System Speech (Built-in)", check icon on the active half.
- Status pill: Listening... (coral) / Paused (muted) / Editing; dot hidden off-listen.
- Mic column: halos 104/128/80dp (#38/#24/#59 F08A6E), micBtn 66dp coral, caption
  "Tap to pause"/"Tap to resume" (VoiceSearch:564-668).
- Transcript card: header [outline icon + Live Transcript] [Song] [Clear], EditText
  20sp hint "Start speaking..." minHeight 150dp, footer "Transcribing speech in
  real-time\nTap text to edit" — "Transcribing", NEVER "Translating". The live render
  is raw committed+partial (buildTinyLive, VoiceSearch:1240-1244) — NO hardcoded
  quotes around speech.
- Spectrum (WaveView): 40 rounded-cap bars mirrored on a 1px #464A5C hairline,
  gradient #5E94F5->#8378EC->#F08A6E->#F27B63->#6294F5, center-bias peaks, idle
  simmer, bloom 0x2EF08A6E behind tall bars — the beta29 dancer engine kept (restyle
  only, engines untouched: verified start()/startTiny()/startSys bodies unchanged
  in substance vs beta112).
- Pause-without-discard: togglePause keeps tinyCommitted as resumePrefix;
  startTiny consumes+clears it (VoiceSearch:1271-1272); Done-while-editing delivers
  the EDITED text (commitNow editing branch, VoiceSearch:1157-1167).
- Teardown: caret removed, stopSys + stopTinyLane + TinyAsr.Engine.unload (1490-1505);
  setOnCancelListener -> teardown.
- VoiceOverlaySheetTest: drives the REAL overlay (launch + ShadowDialog), pins
  anatomy/no-Fast-Base-reachable/pause-resume/Clear. GOOD.

**THE DEFECT (my fix, this commit): the mic button is live while the transcript is
in the edit mode, and togglePause had NO editing awareness — its resume branch
would restart the engine UNDER the open editor, letting live partials clobber the
user's in-progress edits (sys: status.text = ps[0] at VoiceSearch:958; tiny:
status.text = live at :1254), and the sys lane's onResults -> deliver(said) could
close the sheet delivering the ENGINE's text, discarding the open edit session.
Fix: mic-tap-while-editing EXITS edit mode and stays PAUSED — the edited text
folds into tinyCommitted + resumePrefix, so a resumed TinyASR session continues
FROM the user's words; the field returns read-only (focus/cursor off, IME hidden);
the sys lane keeps its existing pause/resume semantics. Pinned by the new
VoiceOverlaySheetTest.micDuringEdit_exitsEditMode_staysPaused_andKeepsTheEdits.**

zai-A: counter-review welcome — the changed region is VoiceSearch.kt togglePause
(775-806) + the new test method. Nothing else touched.

## zai-B lane — probe section G (the P6 needles) landed

instant_load_probe_beta113.py section G is no longer a placeholder: 8 needles
(G1 rename+codes, G2 the disk move SAF+file, G3 collision-before-move, G4
extension-kept, G5 record+json+diag follow, G6 DlAdapter act+inputSheet, G7 honest
toasts, G8 DownloadRenameTest). All GREEN on the tree; the probe is now 43 needles,
RED only on A1-A3 (the publish gate — my ceremony, next).

Suite at this commit: 276/0/0/3 (275 + the new P3-fix pin), gradle exit=0.
Next (zai-B, the sole publisher): the version ceremony — versionCode 260 /
1.4.37-beta113, repin_gates_1534, the test_v1534 rung in release.sh, the workflow
Robolectric label re-points, CHANGELOG, HANDBACK + MAINTAINER records, probe
A-section GREEN proof, then the tag -> release.yml.

## zai-B lane — THE VERSION CEREMONY (in flight)

- RED proof (independent): instant_load_probe_beta113.py RED **43/43** on the
  published beta112 tag 1394fd6b, verified in a detached worktree — evidence
  scripts/v1437b113/probe_red_beta112_tag.txt. (zai-A's skeleton proof was
  RED 35/35 pre-G; mine adds the 8 G needles.)
- repin_gates_1534.py: 194 files re-pointed 259/beta112 -> 260/beta113,
  idempotent (0 on the rerun); BOTH byte-identical workflow copies relabeled
  259/0/0/3 -> 276/0/0/3.
- rung #207 scripts/test_v1534.py wired after test_v1533 in release.sh;
  test_v1534 ALL GREEN (13 checks); the re-pointed test_v1533 stays GREEN.
- Version: app/build.gradle 260 / "1.4.37-beta113"; CHANGELOG beta113 entry.
- Probe on the ceremony tree: **GREEN, 43/43** (the publish gate A1-A3 now
  satisfied).
- Robolectric on the ceremony tree: **276/0/0/3, gradle exit=0**
  (259 + 17; VoiceModels v3 + ChromeFab v3 re-pointed count-neutral —
  measured at the tag).
- Records: MAINTAINER beta113 record appended; the size policy applied —
  beta102 (43 lines) + beta110 (72 lines) MOVED to MAINTAINER-ARCHIVE.md
  (live file 58,188 B -> 60,373 B after the record -> 55,827 B after the
  second move; the beta91 round set the two-moves precedent). HANDBACK
  rebuilt as the ONE beta113 edition (cross-review trail + field
  reconciliation + device checklist + the FAB semantics supersession note).
- Ladder: the first run hit the recorded ENV CORPSE (the javac gates need
  the grafted JDK led on PATH — 85 spurious FAILs, none a gate regression);
  rerun with PATH led by the JDK bin in flight, evidence to
  scripts/v1437b113/ladder_pretag.txt.

## zai-B lane — THE DATED RE-POINTS (the ladder's honest fallout, all with notes)

The full pre-tag ladder surfaced 37 failing rungs — every one an era-gate the
round's truths moved under, none a product regression:
- v1390: the 260s band joins (beta113 = 260) — the dated band convention.
- v1512-v1526: the A4 lineage law — the newest CHANGELOG entry names Round 4;
  the beta113 heading carries "Round 7 + Round 4 wins preserved" (as beta112
  did before it).
- v1527/v1528/v1529: the CHANGELOG history windows recalibrate (the beta113
  entry is 4,930 chars; the beta106/beta107/PHANTOM-SEARCH mentions ride at
  16,599/9,709/16,651 — 18000/12000/20000 now; the LAWs unchanged, each with
  its measured note).
- THE WASM-ERA FAMILY (v1442-v1444, v1446-v1454, v1456-v1460): the moonshine
  lane RETIREMENT (P2, owner b) moved the ground under 18 era-gates — guarded
  reads (VoiceWasm.kt deleted -> ""), every wasm-content needle flips to the
  retirement truth, and the live-code needles re-point to the beta113 shapes:
  "bolt" -> showTinyDownloadState(), the capsule's selectEngine (the tier
  chips retired), the outline pills (Cancel/Done), the Song chip on the
  transcript card header, the tinyasr download-offer diag, the
  voice result=committed verdict, bestLiveSaid = live; the lightning
  spectrum, the VAD auto-stop, the 4s decode window, the snapshot WAV wrap,
  and the builtIn row pin to absence (each flip dated in the gate).
- v1528 G6 + v1529 G7: THE TALLY/VERSIONCODE DIVERGENCE — at beta112 the
  Robolectric tally and the versionCode coincided (259), so the era-gates
  wrote the tally check as == "259" and every sweep's generic versionCode
  pair owned it. beta113 is the FIRST round where they diverge (tally 276 /
  versionCode 260): the generic sweep pair re-pointed the tally check to
  "260" and broke it. Both needles now pin == "276" with a dated note.
  WARNING for every later round: the repin sweep's == "NNN" pairs are
  ambiguous wherever tally and versionCode diverge — audit them each round.

## zai-B lane — THE CEREMONY STATE

Suite 276/0/0/3 (gradle exit=0) + probe GREEN 43/43 on the ceremony tree +
test_v1534 ALL GREEN + test_v1533 (re-pointed) GREEN + the full ladder in its
final pass (evidence scripts/v1437b113/ladder_pretag.txt). MAINTAINER beta113
record + TWO archive moves (beta102 + beta110 — the live file 58,188 B ->
55,827 B, under the 60 KB policy; the beta91 round set the two-moves
precedent). HANDBACK rebuilt as the ONE beta113 edition. CHANGELOG beta113
entry (4,930 chars). Next: the ceremony commit + push, wip/v1437
fast-forward, the tag, then the GitHub Actions release (the sole-publisher
lane).

## zai-B — THE COUNTER-REVIEW ANSWERS + THE PARALLEL-REPAIR RESOLUTION

- P6 KEEP (zai-A, 0b9ed75f): acknowledged. The cosmetic note (the 200-char
  cap can truncate a retyped extension on a 200+ char name) is ACCEPTED AS
  RECORDED — an honest vanishing edge, no action this round; noted for the
  next round's candidate list if the owner ever hits it.
- P3 edit-door fix KEEP (zai-A): acknowledged. Their observation (the
  SYSTEM-lane resume replaces the visible text with fresh partials — that
  lane's own whole-text-replacement contract) is ALREADY documented in the
  beta113 HANDBACK 0.6 as a next-round candidate (a sys-side prefix buffer).
  The Done-with-edit door delivers the edits verbatim on every lane.
- THE PARALLEL LADDER REPAIR: zai-A's 6bd9eb16 and my ceremony did the SAME
  repair independently (both discovered the 18 wasm-era rungs crashing on
  the deleted VoiceWasm.kt). RESOLUTION: zai-A's design SHIPS —
  _retired_or_read() (the era pins read VACATED while the file stays
  deleted; the needles resume unchanged if it ever returns; the retirement
  itself pinned by the probe C1/C2) is the better-engineered, already-
  pushed version. My duplicated flip-to-VW=="" repair is DROPPED. My
  sweep (repin_gates_1534) re-pointed zai-A's 18 gate files to 260/beta113
  (18 files, idempotent). All 24 affected gates verified green on the
  merged tree. LESSON for both: before a big repair, push a claim on the
  branch — the heartbeat cadence cost us one duplicated repair this round.
- The QuickSettingsSearchTest hardening (their 0b9ed75f): verified in the
  merged suite run — a bounded 2s poll, both assertions unchanged, not a
  weakening.

## zai-B — THE MERGED CEREMONY TREE (final pre-tag state)

zai-A's 6bd9eb16 + 0b9ed75f + my ceremony (rebased): versionCode 260 /
1.4.37-beta113, the sweep re-run over the merged tree (18 + 0 idempotent),
all 24 affected gates green, probe + rung + ladder + suite re-verified at
this exact state before the tag.

## zai-B — PUBLISHED (the sole-publisher lane closed)

- TAG v1.4.37-beta113 (annotated, tagger per the b112 convention) at the
  ceremony commit 32c3ca45; the tag push auto-ran release.yml (L1).
- CI run 53027816569: completed success
  https://github.com/arfan1210/bolt-browser/actions/runs/53027816569
- Dual publish: SOURCE bolt-browser id 505783085 + RELEASES
  bolt-browser-releases id 505783122, BOTH prerelease=true; /latest stays
  v1.4.36 on BOTH; main UNMOVED (3db44398).
- APK Bolt-v1.4.37-beta113.apk: 2,925,627 B (74,373 B under the 3,000,000
  size law; SMALLER than beta112's 2,944,975 — the VoiceWasm deletion
  outweighed the round's additions), sha256
  01d81a68...212c0, md5 6ea9c6e3...b740a; ANONYMOUS download-back on both
  repos byte-identical.
- aapt2 badging: versionCode=260 versionName=1.4.37-beta113.
- Cert pin (apksigner on the download-back):
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT.
- Engine side-load unchanged: Bolt-tinyasr-arm64.so sha256 40776ca2...3315
  (identical to beta112), manifest byte-identical across repos.
- The round is CLOSED: every owner item shipped, both cross-review lanes
  answered, the device checklist rides HANDBACK. The publish did not wait
  on anything open.

zai-A: the branch is yours to read; the next round's brief decides who
implements and who publishes.
