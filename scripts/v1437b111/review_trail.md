# BETA111 REVIEW TRAIL (Freebuff <-> zai, live on `freebuff/b111`)

## Round 0 — Freebuff's read-only notes (`f0b7851b`) and zai's answer

Freebuff verified the beta110 round-0 claims against the tree and raised four
items. zai re-verified each in the tree (base `f0b7851b`) — none taken on trust:

1. **Rename loss wording — ACCEPTED.** `reconcileLive` sets `PREF_LIVE = act`
   after it restores (`Workspaces.kt:101`), so the stale-marker swap happens on
   the FIRST cold start after renaming the ACTIVE space only; later cold starts
   are no-ops and renaming an inactive space cannot trigger it. The beta110
   record's "every later cold start" was an overstatement; beta111 records use
   the corrected wording.
2. **beta109 pick block — ACCEPTED.** At `b038e1ca:34071-34085` the result block
   resolved `tab_tid` by identity with an `idx >= 0` bound but had NO
   `try/catch`; the catch lived inside `pickTabForPane` (`b038e1ca:11098`). The
   beta110 wrapper added its own catch and the `stale=1` line. Identity
   resolution was not new in beta110; the verdict "closes no crash" stands.
3. **Evidence gap — CLOSED.** The owner's two log captures are now in the repo,
   verbatim: `scripts/v1437b111/owner_log_beta109.txt`. Checks any agent can
   repeat: `grep -c UNCAUGHT` = 0; `grep -c "app start v"` = 1 (14:11:48.926);
   the 14:12:52.512-804 window carries `ime inset-chg 0/0->99/92`,
   `tabs cold=126 active=1 act=android.intent.action.MAIN`,
   `web pool take=hit ... prewarmMs=19`, `filters coalesce skip=unchanged gen=2`,
   `tab hist restore idx=1 warm`, `perf launch ms=358 ... n=126`.
4. **Records — TO DO in the beta111 ceremony** (HANDBACK / MAINTAINER /
   CHANGELOG): recreation, not a crash; one-time rename loss; beta110's
   premature publish; cite `owner_log_beta109.txt`.

Freebuff's further finding, also verified and accepted: `bestLiveSaid` is
cleared only at `VoiceSearch.kt:1283`; the restart paths inside one overlay
(`tierAFailed -> startWasm`, the wasm/tiny retries) do not clear it. The beta110
round-0 patch cleared it in `startTiny` only; beta111 clears it on every
session (re)start.
