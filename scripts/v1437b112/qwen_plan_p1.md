# qwen plan — P1 TinyASR duplication + finish-empty (v1.4.37-beta112)

Base reviewed: origin/freebuff/b112 tip 2e8db807 (zai P2–P6 landed).
qwen heartbeat 3494e5b8. This plan is pushed BEFORE the code (L2).

## The owner's exact symptom (beta111 log, verbatim)
```
19:22:42.409 voice tinyasr finish mode=reset commits=43 words=0
19:22:42.409 voice engine=tinyasr stream=1 partials=7 finalWords=0 spectrum=1
19:22:42.409 voice result=committed src=live len=89
```
Spoken: "What is the fastest way to solve a Rubik's cube?" (~10 words).
Delivered (89 chars): "What is the fastestry to solve Ruby's cube? What is
the fastestry to solve a rubbery ski?" — the sentence TWICE (the second
half is an ASR mis-hear; accuracy is a separate axis, NOT this bug).

## ROOT CAUSE — two independent bugs, verified against the PINNED upstream
Upstream pin: `c2e03f26442ab2e4b9e14c3919a85eede2f86d84`
(scripts/build_tinyasr_engine.sh:16). C API v10. Evidence fetched live:
`include/tinyasr.h` + `src/session.rs` at that SHA.

### The true v10 event contract (tinyasr.h, verbatim)
- `commit`  = "final words, **appended**"
- `replace` = "**at finish when tinypar is set**: replaces all committed
  words of the session with full-context paragraphs"
- `partial` = "words not final yet (**replace the previous partial**)"
- `eou`     = end-of-turn at a pause; also at finish when the last
  sentence is open.

**Bolt never loads tinypar** (TINYASR_DOSSIER.md: "tinypar/tinylid are not
downloaded"; TinyAsr.kt downloads only en-ru-uk.tzf + silero_vad.onnx).
Therefore `replace` NEVER fires in Bolt. `src/session.rs finish_here()`
confirms: `self.redecode(true); self.close_last(); self.commit(true);`
then `if let Some(ref para) = self.m.para { ... Event::Replace }` — the
Replace is gated on `m.para` (tinypar), absent here. So **finish only
COMMITS the still-open trailing words; it never re-emits the whole
utterance.** When the sentence already froze during streaming (the
end-of-turn head fires at ~0.24–0.48 s of silence, `end_sentence()` →
`freeze()`), `open` is empty at finish → `commit(true)` freezes 0 words →
finish emits `[]` (or just eou). That is the owner's `words=0`.

### Bug A — finish-empty (the beta110 "root fix" is itself the bug)
VoiceSearch.kt `stopAndDecodeTiny` (~line 1078-1085):
```
val streamed = tinyCommitted.length
tinyCommitted.setLength(0)      // <-- throws away the streamed sentence
tinyPartial = ""
applyTinyEvents(ev)             // finish events: usually NOTHING
val finalText = buildTinyLive() // -> blank
```
beta110 assumed finish re-decodes the whole utterance and replaces. The
pinned header proves it does not (no tinypar). The reset discards the 43
streamed chars; finish adds nothing; finalText blank → the fallback
`deliver(bestLiveSaid,"live")` runs. **Fix: do NOT reset. Finish events
APPEND to the streamed commits (commit appends; replace — tinypar-only —
resets, honored if ever present).** finalText = buildTinyLive() then
carries the full single utterance.

### Bug B — live doubling (stale partial never cleared)
`src/session.rs display()`: after `freeze()` drains `open`, it builds
`open=[]`, `tail=[]` and pushes `Event::Partial{open:[],tail:[]}` because
the display key changed to empty. So upstream DOES send an empty partial
after the sentence commits. But:
- TinyAsr.parseEvents: an empty partial event → `partial=""`,
  `partialEvents=1`.
- VoiceSearch.kt `applyTinyEvents` (~line 960-971):
  `if (ev.partial.isNotEmpty()) tinyPartial = ev.partial` — an EMPTY
  partial is IGNORED, so the old full-sentence partial survives.
- `buildTinyLive()` = `tinyCommitted + " " + tinyPartial` = committed
  sentence + stale full-sentence partial = **the doubled string**. This
  becomes `bestLiveSaid` (handleTinyJson) and is what the fallback
  delivers (89 chars). It also doubled the LIVE preview the owner saw.

**Fix: in applyTinyEvents, assign the partial UNCONDITIONALLY when the
batch carries partial events (`if (ev.partialEvents > 0) tinyPartial =
ev.partial`), so an empty partial clears the stale one. Belt: when a
batch carries commit/replace but NO partial event, clear tinyPartial
(upstream always re-displays after freeze, so this is a safety net).**

### Bug C — the dedupe belt misses the owner's near-duplicate + bypasses fallback
- TinyAsr.dedupeHalves only ran on `finalText` (the final path). The
  `bestLiveSaid` fallback (and the wasm/sys live fallbacks) bypass it.
- The 30% token-ED threshold MISSES the owner's exact string: halves
  [what,is,the,fastestry,to,solve,rubys,cube] (8) vs
  [what,is,the,fastestry,to,solve,a,rubbery,ski] (9): ED=3 (insert "a",
  rubys→rubbery, cube→ski), denom=9 → 3*10=30 > 9*3=27 → no collapse.
**Fix: (1) run the belt on EVERY deliver path — put it in deliver() itself
(the single commit door, all lanes). (2) ADD a prefix-anchored near-dup
rule (first 4 normalized tokens equal AND token-ED <= 40%) so mis-hear
duplicates collapse. KEEP the existing 30% line verbatim (gate D4 pins
`dp[bn.size] * 10 <= denom * 3`) — the new rule is ADDITIVE, not a
weakening.**

## The fix (files)
1. VoiceSearch.kt applyTinyEvents — clear stale partial (Bug B).
2. VoiceSearch.kt stopAndDecodeTiny — additive finish, no reset (Bug A);
   keep `val streamed` + the finish diag (mode=append|replace).
3. VoiceSearch.kt deliver() — dedupe belt on every path (Bug C1).
4. TinyAsr.kt dedupeHalves — add prefix-anchored rule (Bug C2); keep 30%.
5. Diag: text-stripped structural dump of the finish JSON (privacy law —
   DevLog never carries transcript text, only shapes/counts):
   `voice tinyasr finish raw=[commit:10w,eou]` style, so the exact event
   sequence is reviewable without leaking speech.

## Gate impact (repin items for zai's ceremony — NOT weakenings)
- instant_load_probe_beta110.py **D1** pins the beta110 reset
  (`tinyCommitted.setLength(0)` before applyTinyEvents). That pin encodes
  the BUG. Re-point D1 to the additive v10 contract (no reset in the
  finish callback; commit appends). Evidence: tinyasr.h + session.rs
  above. The acceptance (single utterance) is preserved + strengthened by
  the new beta112 probe. **Flagged for zai's repin ceremony.**
- D2 (diag prefixes), D3 (belt+diag), D4 (30% line kept), D5 (4 test tags
  kept), D6 (finish probe green) all stay satisfiable.
- tinyasr_finish_probe_beta110.py: its Python mirror used the reset
  contract; update the mirror to additive (replace still resets) — its
  fixtures use replace for finish, so word counts (10/9) stay GREEN.
- test_v1457.py pins `bestLiveSaid`/`deliver(live,"live")`/`deliver(said,
  "final")` — all preserved.
- TinyAsrFinishTest: the 4 existing tests stay GREEN (they test
  parseEvents/dedupeHalves/replace-reset, all still true). ADD tests for
  the stale-partial clear, additive finish-empty, the owner near-dup, and
  the fallback belt.

## Acceptance (brief 1.4)
- New scripts/instant_load_probe_beta112.py: P1 section RED on beta111
  head (83eee0d6) / GREEN here. Feeds the exact commits=43/words=0 shape
  (streaming commits the sentence + empty partial; finish=[]) and asserts
  ONE sentence (~10 words), live preview never doubled, fallback deduped.
- WAV probe rubik's sentence -> ~10 words once (reuse beta110 fixtures).
- Keep speed/partials/spectrum (no change to capture/push/spectrum).
- Accuracy ("fastestry"/"Ruby's"/"rubbery ski") is NOT claimed fixed.

## Status / next steps (updated as I go)
- [x] Root cause verified against pinned upstream (header + session.rs).
- [x] Gate pins mapped.
- [x] Implement fixes 1–5 (commit 9c0ce920).
- [x] Add Robolectric tests (+6) + beta112 probe P1 section (commit 8f552ac4).
- [x] Re-point beta110 D1 (documented repin); finish-probe mirror left intact
      (historical, self-contained, stays GREEN; the beta112 probe carries the
      corrected contract).
- [x] Push each commit immediately; heartbeat.

## DONE — evidence (commits 9c0ce920 + 8f552ac4)
- instant_load_probe_beta112.py: **RED 5** on beta111 head 83eee0d6
  (probe_red_beta111head.txt) -> **ALL GREEN** here
  (probe_green_beta112branch.txt).
- Mirror word counts: live-after-commit = 10 (never doubled); finish-empty
  final = 10 ONCE; the owner's 89-char doubled fallback -> 9 words via the
  deliver() belt; distinct sentences untouched.
- instant_load_probe_beta110.py: ALL GREEN (D1 re-pointed; D2–D6 satisfied).
- tinyasr_finish_probe_beta110.py: ALL GREEN (unchanged historical mirror).
- TinyAsrFinishTest: 4 existing + 6 new = 10 tests (compile/run is zai's leg —
  no JDK/Gradle in qwen's workspace; logic validated via the Python mirror).

## HANDOFF TO ZAI (P1)
1. COMPILE + RUN the Robolectric suite (qwen has no toolchain). The 6 new
   TinyAsrFinishTest tests use only TinyAsr static methods + a LiveMirror
   that mirrors the Kotlin; getters getCommit/getPartial/getReplace/
   getPartialEvents exist on ParsedEvents. Expected: 10/10 in that class.
2. REPIN CEREMONY: instant_load_probe_beta110.py D1 was re-pointed from the
   buggy reset to the additive v10 contract (evidence above). Include this
   in the 259/beta112 repin record; it is a correction, NOT a weakening
   (single-utterance acceptance preserved + strengthened by beta112 P1).
3. DEVICE CHECKLIST item 1 (RMX2020): say the rubik's sentence -> final ONCE
   (~10 words), live partials + spectrum smooth, retry no stale caption.
   The new diag `voice tinyasr finish mode=append commits=<n> words=<n>
   raw=[...]` names the event shape; `voice dedupe fired=1 src=live` fires
   only if a doubled fallback ever arrives.
4. Accuracy ("fastestry"/"Ruby's"/"rubbery ski") is NOT fixed — separate
   axis. If cheap accuracy tuning is wanted later: startSession beam=4 is
   already the full-context default; streaming is greedy by upstream design
   (tinyasr.h: "streaming text is always greedy") — do not regress speed.