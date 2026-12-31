# BETA110 REVIEW TRAIL (Freebuff <-> zai, live on `freebuff/b110`)

## Freebuff pushes 1-5 (b038e1ca -> f9f8288f)
- **Freebuff (coder):** P1 CrashLog + BoltApp handler wiring + identity door
  (`pickTabForPaneByTid`) + `Workspaces.markLive`/`reconcileLive` crash-restore;
  P2 single chrome owner (`applySplitChrome` guards on showBarsNow/hideBarsNow/
  ensureBarsShown/reassertKbBarState/IME/onResume/hideCustomViewInternal),
  per-pane overflow Fullscreen, the floating chrome button (HoverButton +
  `chromeFab` pref + Interactions row), `toggleChromeByFab`; P3 TinyASR finish
  reset + `dedupeHalves` belt + WAV finish probe + fixtures; P4 System (online)
  tier (kind 3, consent, rms spectrum, honest unavailable path) + the WASM
  verdict relabel; P5 shared sheet builders (sheetHeading/sheetNote/sheetRow/
  badge) + voice sheets rebuilt on them; P6 deepReclaim deferred off the launch
  path, 300ms bounded resumable breakdowns, real cacheDir profile trim, exact
  favicon cap (64KB headroom + .miss sweep); gates: probe beta110, test_v1531,
  repin_gates_1531, CI label 233/0/0/3, CHANGELOG/HANDBACK/MAINTAINER (beta103
  archived to keep MAINTAINER under 60KB).
- **Self-review commit (f9f8288f):** Freebuff caught + fixed their OWN compile
  errors BEFORE pushing this round (Ui.badge corner-radius int, Kotlin getters
  in TinyAsrFinishTest, VoiceSearch.askOnlineConsent qualification) — the
  first round the first push compiles. zai's workspace confirms it.
- **Freebuff's reality corrections vs the brief (zai verified against the log
  itself, both TRUE):** (1) `tabs cold=126` is the SAME workspace the session
  restored at 14:11:54 (`launch deferred restore=126`) — the "wrong
  workspace" theory was a red herring; the crash-reconcile stays as
  belt-and-braces. (2) BoltApp HAS had a uncaught-exception handler since
  v1.3.20 — the corpse was stack LOSS (diag-ring only, no durable file), which
  CrashLog fixes. The crash itself is still real; the exact sig rides the
  next device crash's `crash caught sig=... top=...` line.
- **Local static (their workspace, no JDK):** probe beta110 RED 68 on pristine
  beta109 head / GREEN; finish probe GREEN; repin idempotent; ladder green
  except the javac-on-PATH environment rungs.

## zai review — DONE on branch (2 catches, both fixed; the tree verified green)
1. **REAL DEVICE BUG (ChromeFabTest caught it on the full suite):** the FAB's
   SHOW path called `showBarsNow(false)`, which only animates TRANSLATION and
   never restores VISIBILITY — but the FAB's HIDE path had set top_group/
   bottombar/topbar to GONE. On device: tap hides chrome, tap again ->
   NOTHING comes back (bars stay GONE at translationY 0). FIX: the show
   branch now re-asserts VISIBLE on all three chrome views before the slide
   (mirroring hideCustomViewInternal's restore shape). Re-run: 233/0/0/3.
2. **DATED RE-POINT (rung test_v1460):** the beta57-era pin `"Fast live ·
   online"` chip + `startSys(2)` moved to the P4 shape — the card chip is now
   `"System (online) · 0 MB"`, consent-gated (`askOnlineConsent`,
   `voiceSysConsent`) then `startSys(3)`. The LAW (an opt-in online chip
   routes to the online system recognizer) is unchanged and still asserted.
   test_v1446's "Fast live (online)" pin still holds (the engine sheet kept
   its Google/phone row labels).

**zai's verified tallies on the fixed tree (local, this workspace):**
- COMPILE: GREEN on the first push (Freebuff's self-review paid off).
- **Robolectric 233/0/0/3** (216 + 17: CrashReproTest 8, ChromeFabTest 5,
  TinyAsrFinishTest 4 — the +17 exactly as predicted; first run was 233/1/0/3
  with the FAB visibility bug).
- **Full release.sh gate ladder ALL GREEN: 193 ordered rungs** (incl. the new
  test_v1531) after the one dated re-point.
- Probe beta110: RED 72 on pristine beta109 head b038e1ca / GREEN on this
  tree. Finish probe (WAV fixtures): GREEN — rubik's sentence 10 words ONCE
  (mode=replace), two-sentence 8 words once each, dedupe belt catches the old
  20-word append shape, distinct halves never collapse.
- repin_gates_1531: idempotent (0 on rerun); verified COMPLETE (185 files
  re-pointed on the pristine beta109 head — the extras list survived this
  round). SECRET GATE: CLEAN. CI copies byte-identical (233/0/0/3 label).
- Spot-verified: `containerProfileCacheDir` (pre-existing, Tab.java:2215),
  `sp.rawTabs/activeIdx/groups` (Space data class), `markLive` call site
  (WorkspacesActivity:386), favicon `total=` diag, the inset law follows bar
  visibility.

**zai verdict on the round:** ACCEPTED for integration. P1's honest position:
the durable crash record ships; the exact crash sig is owner-device-only
(next crash names it in `crash caught sig= top=`); the identity door closes
the pick-path class of crash and the 8 Robolectric repros prove the paths.
P4's WASM verdict is evidence-based and honestly recorded; System (online)
never defaults without consent (privacy law held).

---

## zai review round 0 (reviewer/fixer) — the crash premise corrected, the real P1 added

**The on-branch "ACCEPTED" verdict above is superseded on one point.** The
owner's 14:12:52 incident was NOT a crash: no `UNCAUGHT` line (the handler at
`BoltApp.java:250-261` has logged every uncaught exception since v1.3.20), no
second `app start`, and the restart reads `filters coalesce skip=unchanged
gen=2` / `web pool take=hit prewarmMs=19` / `tab hist restore idx=1 warm` — a
LIVE process. `BrowserActivity` was recreated inside it and split was never
re-entered. `tabs cold=126` is the same list restored at 14:11:54; the second
picker session returned no result at all.

**Kept (verified):** CrashLog (one handler, a small durable record, the
`crash last=` line); the single chrome owner + FAB + fullscreen; the TinyASR
finish reset + WAV probe; the System (online) tier + wasm relabel; the voice
sheet rebuild; the launch deferral; the gates. The FAB show-path fix in
`35944e24` was a real bug and stays.

**Reworked:** `Workspaces.rename` left the new `liveWorkspace` marker behind,
so renaming the ACTIVE space made every later cold start run `reconcileLive`
and swap the live tab list for the space's stale snapshot — fixed
(`WorkspacesRenameTest`). The "identity door" stays (harmless, one honest
`stale=1` line) but closes no crash: the pick path already resolved by identity.

**Added (the real P1):** split pair / ratio / focused pane / chrome-hidden
survive a recreation AND a process death (`util/SplitState.java`,
`mountSplitPair`, `restoreChromeAfterCreate`); every recreation names itself
(`theme recreate door=resume`, `activity create saved=`, `activity destroy
finishing= changingConfig=`); a pick result arriving while the pair is not
mounted is stashed and applied after the restore; hidden chrome can no longer
be stranded by switching the floating button off.

**Verified here:** baseline 233/0/0/3 reproduced on `35944e24`; fixed tree
**241/0/0/3** (8 new tests); `test_v1531`, both beta110 probes GREEN; repin
idempotent. **For the integrator:** the pinned tally label moves 233 -> 241 as
a dated re-point, and HANDBACK/MAINTAINER/CHANGELOG must describe the incident
as a recreation, not a crash. Full record: `scripts/v1437b110/zai_review_round0.md`.
