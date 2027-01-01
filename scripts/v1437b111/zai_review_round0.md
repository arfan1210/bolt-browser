# beta110 — zai review round 0 (reviewer/fixer): verdicts, fixes, hand-off

> beta111 copy of `scripts/v1437b110/zai_review_round0.md` with the two
> corrections Freebuff's review established (accepted by zai, verified in the
> tree): the rename loss is the FIRST cold start after the rename only, and the
> beta109 pick block had no catch. The fixes this record describes are now on
> `freebuff/b111`; Freebuff's P2/P3/P1/P4 implementations were kept and zai's
> duplicates dropped — see `scripts/v1437b111/review_trail.md`.

Branch: `freebuff/b110`. Reviewed: `b038e1ca..35944e24` (Freebuff pushes 1-5 +
Freebuff's self-review + the earlier on-branch zai review commit).
Role this round: reviewer/fixer. Integration, the ladder re-point, the tag and
the publish stay with the integrating zai (L1: nothing here was built, signed
or published).

**STATUS (important):** while this review was running, `v1.4.37-beta110` was
tagged at `35944e24` — the exact commit reviewed here — and published
(Actions run 52940638887, APK 2,928,647 B). The published build therefore
(a) does NOT contain the fix for the owner's actual split problem (§2.1-2.3
were not in it) and (b) DOES contain the workspace-rename regression (§1 row
3). The release notes also describe P1 as a crash fix. These fixes target the
next build; the owner should not rename a workspace on beta110.

## 0. What the earlier review got wrong (corrected here)

The on-branch trail (the "zai review — DONE on branch" section below) accepts
the round on the premise that the owner's 14:12:52 incident was a real crash
whose signature "rides the next device crash". It was not. Read against the
owner's LOG A:

- **No `UNCAUGHT` line** — and the handler at `BoltApp.java:250-261` has logged
  every uncaught exception synchronously since v1.3.20.
- **No second `app start` / `startup webview api=removed`** — both unconditional
  in `BoltApp.onCreate`; both present at the real process start at 14:11:47.
- **`filters coalesce skip=unchanged gen=2`, `web pool take=hit … prewarmMs=19`,
  `tab hist restore idx=1 warm`** at 14:12:52.6-7 — only a live process with
  warm state reads like this (the cold start at 14:11:50 reads `take=miss
  prewarmMs=-1`, `idx=… cold`).

So the process stayed alive and `BrowserActivity` was recreated inside it; split
was never re-entered, and that is what the owner saw. `tabs cold=126` is the
same ~126-tab list the session restored at 14:11:54
(`launch deferred restore=126`) — there was no wrong-workspace restore. The
second picker session (14:12:49.979) never returned a result at all: no
`split pick menu` line, and every outcome of the pick path logs one.

## 1. Per-commit verdicts

| Commit | What it is | Verdict | Evidence |
|---|---|---|---|
| `f03da1fd` P1.1 crash record (`CrashLog.java`, `BoltApp.java` +21) | a small privacy-safe `files/crash/last.txt` written from INSIDE the existing handler + a next-launch `crash last=` line | **KEEP** (not a duplicate) | one handler only (`BoltApp.java:250-261`); `CrashLog.write` stores class/thread/12 frames, no message/URL; the `crash last=` line is the only thing that puts the signature into the log. Its premise comment ("the crash") is retracted in §0 — a Java crash record cannot capture the owner's incident. |
| `f03da1fd` P1.2 "identity door" (`pickTabForPaneByTid`) | a wrapper that resolves `tab_tid` then calls the unchanged `pickTabForPane` | **KEEP AS IS, claim retracted** | the result path already resolved by identity before this round (`onActivityResult` tid loop + bounds; that block itself had NO catch — the catch lived inside `pickTabForPane`). The wrapper adds only an honest `stale=1` line and `CrashReproTest` depends on it. It closes no crash: there was no pick-path crash. |
| `f03da1fd` P1.3 `Workspaces.markLive` / `reconcileLive` (+64) | a `liveWorkspace` marker; on a cold start `live != active` replaces the live tab list with the active space's snapshot | **REWORKED (bug fixed), premise retracted** | built on the retracted wrong-workspace theory. It also carried a real regression: `Workspaces.rename` updated `activeWorkspace` but not `liveWorkspace`, so the FIRST cold start after renaming the active space saw a "mismatch" and swapped the live tab list for the space's stale snapshot (a ONE-TIME loss of everything opened since the last switch; the marker is repaired inside `reconcileLive`, so later cold starts were no-ops, and renaming an INACTIVE workspace could not trigger it). Fixed: the marker follows a rename (`Workspaces.kt`, `WorkspacesRenameTest`). |
| `f03da1fd` P2.1 single chrome owner + P2.2 fullscreen + P2.3 FAB | `applySplitChrome` guards on resume / IME / PiP / page-video / `remountSplitFor`; pane-overflow Fullscreen; the floating button | **KEEP** (verified) | every writer of the global bars that the round-0 audit listed is now guarded by `splitOn()` (resume `:1438`, PiP `:2167-2174`, page-video `:28332-28343`, IME `:15465-15560`). `ChromeFabTest` covers it. One gap closed by this review — see §2.5. |
| `f03da1fd` P3 TinyASR finish reset + dedupe belt + WAV probe | clears the streamed text before applying the finish events; falls back to the live text when finish is empty | **KEEP** | `VoiceSearch.kt` `stopAndDecodeTiny`; the streaming lane records `bestLiveSaid` (`handleTinyJson`), so an empty finish no longer truncates. One guard added — §2.6. |
| `f03da1fd` P4 System (online) tier + consent + wasm relabel | `startSys(3)`, `askOnlineConsent`, `voiceSysConsent`, "slow offline fallback" label | **KEEP** | never default (consent pref gate); the relabel matches the owner's log (`sab=0 iso=0`, first caption at 53 s). Not exercised on a device in either owner log — device check (5) is still open. |
| `f03da1fd` P5 voice sheets on shared builders | `Ui.sheetHeading/sheetNote/sheetRow/badge` | **KEEP** | matches the round-0 audit scope (the two bespoke voice sheets). Visual pass is the owner's (10-screen checklist). |
| `f03da1fd` P6.1 launch deferral + P6.2/P6.3 | `DeepReclaim` moved off `onCreate` (1.5 s post), bounded breakdowns, cacheDir profile trim, favicon cap | **KEEP** | `DeepReclaim.runOnce` no longer sits at the old `onCreate` site; the owner's log is the before (`perf launch ms=2887`, `deepReclaim ms=2374`). |
| `4b5b27dd` gates (probe, finish probe, `test_v1531`, repin, CI label, vc257) | this round's rungs | **KEEP, one item for the integrator** | all GREEN on the fixed tree (§3). The pinned label `233/0/0/3` is now stale — local tally is 241 — see §4. |
| `b762a212` records (HANDBACK, MAINTAINER, evidence) | round records | **KEEP, needs the §0 correction** | HANDBACK/MAINTAINER still describe the incident as a crash with a pending signature. |
| `bd430f95` repin of the beta9x-era rungs | 257/beta110 pins | **KEEP** | idempotent on the fixed tree (0 files re-pointed). |
| `f9f8288f` self-review | compile fixes | **KEEP** | compiles; baseline reproduced 233/0/0/3 locally. |
| `35944e24` earlier on-branch zai review | FAB show-path visibility fix + one dated re-point | **KEEP** (the fix is real); its "ACCEPTED" verdict is superseded by this round | the FAB bug was genuine and `ChromeFabTest` covers it; the acceptance rested on the crash premise (§0). |

## 2. Gaps this review added (all in the review commit)

1. **Split survives recreation and process death** — `util/SplitState.java`
   (pure-Java codec: top id | bottom id | ratio | focus | chrome-hidden) +
   `saveSplitState()` at every mount / ratio commit / swap / pick / focus change
   / FAB toggle, cleared on teardown. `mountSplitPair()` is now the ONE mount
   body shared by `enterSplitView` and the restore. Restore runs from `onCreate`
   (`restoreChromeAfterCreate`), rebuilding both members' views (teardown
   destroyed them and `onCreate` rebuilds only the active tab's) and retrying
   every 150 ms while a cold start's deferred tab fill has not landed.
   Diag: `split restore src=recreate top=<i> bot=<i>`.
2. **Every recreation names itself.** The silent `onResume` gate logs
   `theme recreate door=resume reason=hash|skinGen` (the config door already
   logged `door=config`); `activity create saved=<0|1>` and
   `activity destroy finishing=<0|1> changingConfig=<mask>` are new. The next
   occurrence of the owner's incident is decidable from the log alone.
3. **A pick result is never eaten.** `onActivityResult` no longer requires
   `splitOn()`: while the pair is not mounted the result is stashed
   (`split pick deferred=1 pane=`) and applied when the restore brings the pair
   back.
4. **Rename regression** in the workspace reconcile (§1, row 3).
5. **Hidden chrome never outlives its control.** Because the chrome-hidden bit
   now persists, switching the floating button off in Settings while chrome is
   hidden would have stranded the bars permanently (a restart used to recover
   it). `unhideChromeIfFabDisabled()` restores the chrome on that path and at
   the create door (`chrome unhidden reason=fab-off`).
6. **TinyASR:** `bestLiveSaid` is reset at the start of each utterance, so a
   blank finish can fall back only to THIS utterance's live text.

Tests: `ui/SplitRestoreTest` (7) + `util/WorkspacesRenameTest` (1).
`ChromeFabTest` gained a `@Before` that clears the saved state (the state is
meant to persist, so probes must start clean).

## 3. Verification on the fixed tree (this workspace)

- Robolectric (gradle `testDebugUnitTest`, JDK 21 / gradle 8.9 / android-34):
  baseline on `35944e24` = **233 tests / 0 failures / 3 skipped** (reproduces
  the branch claim); fixed tree = **241 / 0 / 0 / 3**.
- `scripts/test_v1531.py` GREEN; `instant_load_probe_beta110.py` GREEN;
  `tinyasr_finish_probe_beta110.py` GREEN; `repin_gates_1531.py` idempotent.
- No APK was built, signed or published here.

## 4. What the integrating zai must verify before integrating

1. The ladder re-point: the pinned tally label moves 233 -> 241 (both CI copies
   + the rungs that pin it) as a dated re-point; nothing weakened.
2. HANDBACK / MAINTAINER / CHANGELOG wording: the incident is an activity
   recreation that dropped split, not a crash with a pending signature; P1 is
   "split survives recreation/process death + recreation is logged".
3. Re-run the full ladder and the Robolectric suite on the integrated tree.
4. Device checklist additions: (a) enter split, pick into a pane, background and
   return — the pair stays; (b) force a recreation (e.g. toggle a display
   setting that recreates the activity) in split — the pair, ratio, focused
   pane and hidden-chrome state come back and the log shows
   `activity destroy finishing=0` + `split restore src=recreate`; (c) hide the
   chrome with the floating button, switch the button off in Settings — the
   bars come back.
