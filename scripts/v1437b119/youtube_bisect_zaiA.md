# THE BISECT — which part of Ultra's payload kills YouTube, and the proof of the fix

v1.4.37-beta119 (zai-A). The owner's report survived the beta118 network fix: "the ultra adblock
does not let YouTube load". This is the record of the second cause — the SCRIPTLET layer — found,
isolated, fixed and replayed. Numbers below are from the runs of 2027-01-02 (UTC+8 clock).

## 1. The instrument (the real engine, the real lists, the real payload)

`ZzUltraExtractTest.java.txt` (in this folder) is a Robolectric instrument: it seeds the
engine with the 14 real list snapshots, sets the preset, loads, and writes for
`www.youtube.com` / `m.youtube.com` / `youtube.com` the three parts the device builds for a page
(`cssFor`, `proceduralJs`, `scriptletJs`) plus the exact document-start string
(`CosmeticDocStart.buildPayload`) and a replay report: the engine's verdict for every request of
a captured real YouTube session (`yt_urls.tsv`, 214 unique URLs, `ultra_replay_214_requests.tsv`).

Run: `BOLT_LISTS=<lists> BOLT_OUT=<out> BOLT_PRESET=ultra BOLT_URLS=yt_urls.tsv gradle … --tests
'com.bolt.browser.adblock.ZzUltraExtractTest'` (the file is copied into `app/src/test/…/adblock/`
for the run and removed again — it is an instrument, not a gate).

**Network layer, base tree (f49c978b, i.e. with the beta118 fix):** 205 allow / 9 block for the
214 captured URLs — the blocks are `googleads.g.doubleclick.net/pagead/id` ×2,
`/api/stats/qoe` ×3, `/generate_204` ×3, `/youtubei/v1/log_event`. Nothing of YouTube's own
bootstrap, player or media is refused. The network layer is NOT what still breaks the page.

## 2. The scriptlet table (decoded from the base engine's payload)

`ultra_youtube_scriptlet_rules_base.txt`: 40 rules for www.youtube.com, 21 for m.youtube.com,
8 for youtube.com. In Bolt's runtime only these names have an arm: `set-constant`/`set`,
`abort-on-*`, `json-prune*` (a `JSON.parse` patch), `no-xhr-if`, `nano-stb` (no-op), `rmnt`
(text-node wipe), `trusted-prevent-dom-bypass` (before beta119: the abort-on-property-read arm).
All `trusted-*` names except that one are inert in the runtime.

## 3. The bisect (real payload variants, real YouTube, headless Chromium)

`bisect_mkvariant.js` rebuilds the engine's payload with a subset of the rule table (everything
else byte-identical: the same runtime, the same CSS, the same procedural pass, the same network
replay). `youtube_payload_sim.js` injects it at the device's moment.

| payload variant (base engine, www.youtube.com) | feed items | search results | `<video>` on the watch page | page errors |
|---|---|---|---|---|
| all 40 rules (what beta118 ships under Ultra) | 0 | 0 | no | `window.ytcfg.set is not a function`, `[Bolt]`, … |
| only the 2 `trusted-prevent-dom-bypass` rules | 0 | 0 | no | `[Bolt]`, `[Bolt]` |
| only the 1 `ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch` rule | 0 | 0 | no | `window.ytcfg.set is not a function`, `ytcfg.set is not a function` |
| all 40 minus those 3 | 1* | 19 | yes — readyState 4, 213.1 s, plays | none |
| all 40 minus `trusted-prevent-dom-bypass` (the ytcfg rule still in) | 0 | 0 | no | the ytcfg errors |
| all 40 minus the ytcfg rule (`trusted-prevent-dom-bypass` still in) | 0 | 0 | no | `[Bolt]`, `[Bolt]` |

\* the signed-out home page of this datacenter session renders no feed cards for the no-adblock
baseline either ("Try searching to get started"); the count matches the baseline.

**Either defect alone kills the page; with both removed the other 37 rules are harmless.**

## 4. The two defects (base SHA f49c978b, `app/src/main/java/com/bolt/browser/adblock/FilterEngine.java`)

1. **`trusted-prevent-dom-bypass` rode the abort arm** — line 6078:
   `case 'aopr':case 'abort-on-property-read':case 'aost':case 'abort-on-stack-trace':case 'trusted-prevent-dom-bypass':{`
   → `Object.defineProperty(owner, prop, {get(){ throw new Error('[Bolt]') }, …})` on
   `Node.prototype.appendChild`. uBlock's scriptlet never aborts: it WRAPS the method and hands
   an inserted iframe the parent's `fetch`/`Request` (uBlock `src/js/resources/scriptlets.js`,
   `trustedPreventDomBypass`). The same defect hit web.facebook.com (seventeen rules).
2. **The late-assignment `set-constant` trap stored the wrong object** — lines 6036–6060
   (`patch(o,rest)`): for a chain deeper than one link below the trapped one it pinned the
   next-to-last key and returned the deepest object it had walked into, so the page's own
   `ytcfg` object (set / get / d) was replaced by an empty `{}`. uBlock's `trapChain` keeps the
   page's object and pins only the final key.

Why the device sees it: Android WebView runs `addDocumentStartJavaScript` scripts from
`RenderFrameImpl::RunScriptsAtDocumentElementAvailable` (the document element exists, no page
script has run yet) — the whole payload, scriptlets included, runs on YouTube.

## 5. The proof of the fix

- **Behaviour gate** `sj_runtime_gate.js` (the runtime on a stub DOM): **RED on the base engine
  source** (12 of 15 laws broken before the cloak law existed; the 3 that held are the preserved
  behaviours) → **GREEN on the fixed runtime (17/17)**. The rung `test_v1540.py` runs it.
- **The exact device-shaped payload, at the device's moment, in real YouTube:**
  - base tree payload (`payload_base_sj_www.youtube.com.js`): 0 feed items, 0 search results, no
    `<video>`; `ytcfg.set` is `undefined`; page errors `window.ytcfg.set is not a function`,
    `[Bolt]`, `window.ytcfg.get is not a function`.
  - fixed payload (`payload_fixed_sj_www.youtube.com.js`): the home page text is the baseline's,
    19 search results, `ytcfg.set` is a function, and the player renders and plays
    (readyState 4, duration 213.1 s, 16.7 s of playback after `play()`).
- **Interleaved trials** (same harness, same session, no-adblock baseline vs the fixed Ultra
  payload; the rows are `youtube_trials_zaiA.tsv`):

  | | runs | player rendered and played (213.1 s) | YouTube's bot-challenge variant | search results |
  |---|---|---|---|---|
  | no adblock at all (baseline) | 7 | 3 | 4 | 19 in every run |
  | the fixed Ultra payload (+ the engine's blocked requests aborted) | 6 | 4 | 2 | 19 in every run |

  Every trial of the fixed payload that was not a challenge variant played; no trial failed for a
  payload reason (the base payload: 0 results and no player in 3 of 3). The challenge variant is
  YouTube's answer to this datacenter session and hits the baseline more often than the payload.

## 6. What the fix does not touch

- The network verdicts for the 214 captured requests are identical before and after (the fix
  changes no rule, no list, no verdict path).
- The cosmetic sheet and the procedural pass for every YouTube host are byte-identical.
- low / strong / off: the runtime is shared, so both repairs apply to them too; under those
  tiers YouTube receives 0 of the two rule families (they live in the Ultra-only lists), and
  `youtube_essential*` / `youtube_ads_areStillBlocked` laws of `SiteBreakageGateTest` stay green.

## 7. Limits (honest)

- The replay runs in headless desktop Chromium (Playwright 1200) on a datacenter address: the
  home feed shows no cards for a signed-out session, and YouTube intermittently serves a bot
  challenge variant of the watch page (`solveSimpleChallenge is not defined`) — to the no-adblock
  baseline as often as to the fixed payload. A trial that hit the challenge is counted as
  "challenge", not as a pass or a fail of the payload.
- Comments could not be exercised: a signed-out headless session renders 0 comment threads on
  the baseline too.
- No Android device was available to zai-A; the owner's device checklist (HANDBACK) is the
  acceptance.
