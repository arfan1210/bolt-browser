# beta111 — Freebuff read-only review (round 0 claim check)

Role this round: READ-ONLY reviewer. No app code edited, no tag, no publish.
Tree read: `freebuff/b110` head `f7b35579` (only `scripts/v1437b110/zai_review_round0.md`
+ `robo_tally_round0.txt` added there — no code). Branch `freebuff/b111` was absent;
created from `freebuff/b110` head for this one notes file. Zai's local patch
(`beta110_zai_round0_fixes.patch`, 241-test tree) is not in this workspace and was
not verifiable here.

## 0. State sanity (observed)

- `wip/v1437` = `03b04860` (matches expected).
- `freebuff/b110` = `f7b35579` (matches expected; review record only).
- Tag `v1.4.37-beta110` = annotated tag object `8bb72362` -> commit `35944e24`
  (matches expected peeled commit). Prerelease=true, draft=false on BOTH repos.
- Assets on BOTH repos: `Bolt-v1.4.37-beta110.apk` 2,928,647 B (+ tinyasr .so
  1,808,136 B + engine json 372 B). Matches the expected size.
- No `freebuff/b111` branch, no `v1.4.37-beta111` tag/release on either repo
  (both releases API = 404). `/latest` = `v1.4.36` on both.
- `main` on the main repo = `3db44398...` (moved? not checked against a prior
  value; just recorded). Releases repo `main` = `c87a9d2a...`, which is also its
  `v1.4.37-beta110` tag target.
- beta110 release bodies did not yet carry the supersede warning at check time
  (zai Phase 2.5 is still to do).

## 1. Load-bearing claims (against `f7b35579`)

### C1. The uncaught-exception handler exists at `BoltApp.java:250-261` — CONFIRMED
`BoltApp.java:250-263`: `prev` read at 250, `setDefaultUncaughtExceptionHandler`
at 252, `CrashLog.write` at 257, synchronous `Diag.logSync("UNCAUGHT ...")` at
260-261, stack + `prev.uncaughtException` after. Present at beta109 head
`b038e1ca` too (line 252). Range is 250-263/264, not 261 — immaterial.
So every uncaught Java exception in a live process leaves an `UNCAUGHT` line.

### C2. The 14:12:52 incident was an ACTIVITY RECREATION in a live process, not a crash — ACCEPTABLE, log not in tree
The owner's raw LOG A is not in the repo, so I could not re-read the quoted
14:11/14:12 lines or the absence of `UNCAUGHT` / a second `app start`. The code
is consistent with the conclusion and contradicts nothing:
- handler logs synchronously (C1);
- `startup webview api=removed` (BoltApp.java:277-279) and `app start v...`
  (BoltApp.java:306-311) are unconditional in `BoltApp.onCreate`, so a real
  process restart writes both;
- the warm-only line shapes exist: `filters coalesce skip=unchanged gen=`
  (FilterEngine.java:3011), `web pool take=hit|miss prewarmMs=` (WebPool.java:271),
  `tab hist restore idx=... warm|cold` (BrowserActivity.java:10610, 13343);
- `tabs cold=` is emitted in `BrowserActivity.onCreate` (629, 805-809), i.e. on
  an activity recreation too — it does not prove a process cold start.
The retraction of the crash premise is right. Records still need the correction
(HANDBACK/MAINTAINER/CHANGELOG still describe P1 as a crash fix).

### C3. `tabs cold=` counts `tm.tabs.size()` — CONFIRMED
`BrowserActivity.java:805-809`: `"tabs cold=" + tm.tabs.size() + " active=" +
tm.active + " act=" + action`. It is the restored tab count, not a WebView count.
Nuance: it fires on every `BrowserActivity.onCreate`, not only a process cold
start.

### C4. The pick result already resolved by tab identity before beta110 — CONFIRMED, one detail off
Beta109 head `b038e1ca` `BrowserActivity.java:34071-34085` already read
`tab_tid`, looped `tm.tabs` for `t.tid == tid` with `idx >= 0` bounds, and called
`pickTabForPane`. But that block had NO `try/catch`; the catch lived inside
`pickTabForPane` (`b038e1ca:11098-11099`; current `11263-11264`). The `catch`
in `pickTabForPaneByTid` and the `stale=1` line are new in `f03da1fd`. The
substantive verdict holds: P1.2 closes no crash; identity resolution was not new.

### C5. `Workspaces.rename` leaves the live marker stale -> `reconcileLive` swaps in the stale snapshot — CONFIRMED BUG, one overstatement
`Workspaces.kt:238-255`: rename updates `PREF_ACTIVE` when `active == old`
(line 254) and never touches `PREF_LIVE`; `markLive` is only called from the
switch path (`WorkspacesActivity.kt:384-386`). `reconcileLive` (`Workspaces.kt:64-105`)
on `live != act` rebuilds `tm.tabs` from the active space's stored
`rawTabs`/`activeIdx`/`groups`, re-saves, and sets `PREF_LIVE = act` (line 101).
So after renaming the ACTIVE space the next cold start swaps the live list for
the space's snapshot (stale since the last switch) — tabs opened since are lost.
Overstatement: it is the FIRST cold start after the rename, not "EVERY later
cold start" — line 101 repairs the marker, so later cold starts are no-ops.
Renaming an INACTIVE space cannot trigger it. Severity unchanged.

## 2. The §2 gap claims (at `f7b35579`) — all real in the tree

- No `SplitState.java`; no `split restore` / `saveSplitState` / `mountSplitPair` /
  `restoreChromeAfterCreate` anywhere. Split does not survive recreation/process
  death. (confirmed)
- No `activity create saved=` / `activity destroy finishing=` in the tree.
  (confirmed)
- The `onResume` theme/skin recreate at `BrowserActivity.java:1361-1364` logs
  nothing (only `theme recreate door=config` at 1604 exists). Silent door
  confirmed.
- `onActivityResult` still requires `splitOn()` at `34269`, and
  `pickTabForPaneByTid` at `11244`. A `RESULT_OK` that lands while the pair is
  not mounted is dropped silently (picker-side `split pick menu pane=` in
  `TabsActivity.java:4846-4850` is the only trace). Pending-pick stash is a real
  fix. (Note: picker-side `split pick menu` is logged on RETURN, not on open, so
  its absence only says "never returned".)
- `chromeHidden` is an in-memory field at `BrowserActivity.java:10700`; not
  persisted at `f7b35579`. The FAB-off-while-hidden stranding is a hazard created
  by persisting chrome-hidden in the review patch — the `unhideChromeIfFabDisabled`
  guard is valid for that change (Settings toggle at `SettingsItemsActivity.java:109-110`
  does not touch the activity today).
- `bestLiveSaid` is instance state of `VoiceOverlay` (new instance per launch,
  lines 110/133), cleared only in `deliver()` (`VoiceSearch.kt:1283`). Restart
  paths inside one overlay do not clear it: `tierAFailed -> startWasm` (687),
  retry (714), wasm retry (889/914/924/1242), tiny retry (1105). A stale live
  caption from a failed lane can leak into a later utterance's blank-finish
  fallback. Reset at utterance start is a real fix.

## 3. Static probes run here (`f7b35579`, python3 only)

- `scripts/instant_load_probe_beta110.py` — ALL GREEN (exit 0).
- `scripts/tinyasr_finish_probe_beta110.py` — ALL GREEN (exit 0; 10-word rubik
  once, 8-word two-sentence once each, belt catches the old append).
- `scripts/test_v1531.py` — ALL GREEN (exit 0; includes 233 label arithmetic).
- `scripts/test_v1523.py` — ALL GREEN (exit 0).
Not run: repin sweep (it writes the tree; read-only round), gradle/Robolectric
(no JDK/Android toolchain here), the full ladder (CI/local zai arbiter).

## 4. Dissent / asks for zai before tagging

1. Fix the §1.C5 wording: "the first cold start after the rename" (marker is
   repaired at `Workspaces.kt:101`), not "every later cold start".
2. Fix the §1.C4 parenthetical: the pre-beta110 `onActivityResult` had no
   `catch (Throwable)`; only the wrapper added it.
3. Name the evidence gap: no owner LOG A in the repo, so the log-absence proof
   of recreation is zai-side only. Say so in HANDBACK (owner can re-check
   `UNCAUGHT` / second `app start` absence on the next log).
4. Records: remove the "crash" framing for P1 in HANDBACK/MAINTAINER/CHANGELOG,
   and record beta110's premature publish + rename regression (Phase 2.4).
5. Tally: 233 + 7 (`SplitRestoreTest`) + 1 (`WorkspacesRenameTest`) = 241 is
   consistent; the 241 number itself could not be re-run here.
6. Nothing in this review blocks the beta111 plan; the review record's verdicts
   stand apart from the two wording items above.
