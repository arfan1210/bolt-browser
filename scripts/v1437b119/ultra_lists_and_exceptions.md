# Ultra under the hood — the lists, the in-house rules, the exceptions, the scriptlets

v1.4.37-beta119 (zai-A, the brief's P1.5: "documentation of ultra's lists + exceptions").
Written for the owner and the next maintainer; every claim names where it lives.
Measured on the beta119 tree with the list snapshots of 2027-01-02
(`app/src/test/resources/filters/`, the same files the Robolectric gates seed).

## 1. What the Ultra preset is

Ultra is the FULL set (beta116 merged the old "ublock" and "ultra" levels; beta117 unified the
four presets to off / low / strong / ultra). `FilterEngine.presetListOn()` returns `true` for
every list under `ultra`; low and strong carry subsets (`FAST_SET`, `STRONG_SET`).
On the snapshots above the Ultra build measured **701,554 network rules** (the instrument's
`DIAG preset=ultra ready=true rules=701554`), 650K–700K depending on list drift.

| tier | lists |
|---|---|
| low (was "fast") | antiafk, peterlowe, agurltrack, agmobile, easylist |
| strong | low + agcookie |
| **ultra** | **every list below** |

## 2. The lists of Ultra

Built-in (`FilterEngine.BUILTIN_KEYS`): easylist, easyprivacy, peterlowe, agmobile, agurltrack,
agcookie, hzpro, antiafk.
Download catalogue (`FilterEngine.DOWNLOAD_CATALOG`, Ultra-only): uBlock filters (main), uBlock
filters – Quick fixes, uBlock filters – Mobile, uBlock filters – Privacy, AdGuard Base filter,
HaGezi Pro (the "hageziult" list). The Quick Fixes list is the one that changes daily — it is
also where YouTube's anti-adblock rules live (see §5).

## 3. In-house rules that ride Ultra

- **`UBLOCK_HOST_COVER`** (Ultra-only): Bolt's own `||host^$third-party` lines for hosts the
  lists did not cover at the time. **beta118 removed the two lines that broke YouTube**
  (`||redirector.googlevideo.com^$third-party`, `||s.youtube.com^$third-party`): they blocked
  YouTube's own video resolver. The standing lesson is in MAINTAINER.md: an in-house host rule
  must be checked against the sites' own essential hosts (`SiteBreakageGateTest`).
- **`BOLT_PLAYER_GUARD`** (beta88): a six-line ALLOW set for YouTube — the player script, the
  `player` / `get_watch` / `next` API calls and the `videoplayback` media on
  `redirector.googlevideo.com` / `googlevideo.com`. This is the "YouTube whitelist" the owner's
  checklist means by *whitelisted domain*.
- **The `@@` exception rules of the lists** (about 2 % of the rule count) and the cosmetic
  opt-outs (`$elemhide`, `$generichide`, `$specifichide`): honoured under every tier.

## 4. Exceptions and how they are diagnosed

- An `@@` exception wins over any block rule of the same request, unless the block rule is
  `$important` (the uBO precedence law, `blockedInner()`).
- **P2.2 line** (beta119): `filter blocked whitelisted host=<h> rule=<r> preset=<p>` is written
  when a request is BLOCKED although its host is named by a whitelist entry (an `@@` rule or
  the user's own site rule) — once per host per build. On a healthy YouTube session there is
  **no** such line for youtube.com (the owner's checklist step 6).
- **P2.1 line** (beta119): `filter preset switch old=<x> new=<y> rules=<n> ms=<t> via=<door>`
  on every preset change, from both apply doors (the parse and the instant cached swap).
- A second beta119 line, `filter blocked essential host=<h> …`, fires if one of the major
  sites' essential hosts is ever blocked (a safety net; it changes no verdict).

## 5. The scriptlet layer (the beta119 fix)

Besides network rules, lists carry `##+js(...)` scriptlets. Bolt's engine runs its own runtime
for them (`FilterEngine.SCRIPTLET_JS_TEMPLATE`, delivered at document start together with the
cosmetic CSS — on Android WebView that is after the document element exists and before any
page script). Under Ultra the runtime delivered **40 scriptlet rules to www.youtube.com**
(21 to m.youtube.com, 8 to youtube.com) — the decoded table is
`ultra_youtube_scriptlet_rules_base.txt` in this folder.

Two runtime arms turned three of those rules into page killers — either one alone left YouTube
with 0 feed items, 0 search results and no player (`youtube_bisect_zaiA.md`):

| rule (list:line in the 2027-01-02 snapshots) | what uBO does with it | what Bolt's runtime did before beta119 | since beta119 |
|---|---|---|---|
| `www.youtube.com##+js(trusted-prevent-dom-bypass, Node.prototype.appendChild, fetch)` and `…, Request)` (uBlock filters – Quick fixes:98–99) | wraps `appendChild` so a fresh iframe cannot fetch through an un-hooked `fetch` | **shared the abort-on-property-read arm**: `appendChild` threw `[Bolt]` on every read — no node could be added | its own arm: a Proxy over the native method (the call always goes through; an inserted iframe's `fetch` / `Request` are delegated to the page's); the wrapper reads native (uBO's `proxyToStringFn` cloak) |
| `www.youtube.com#%#//scriptlet('set-constant', 'ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch', 'false')` (AdGuard Base:12049) | pins the final key of the chain, through assignment traps | **the late-assignment trap stored the wrong object**: the page's `ytcfg` was replaced by an empty `{}` ("ytcfg.set is not a function") | uBO's trapChain: the page keeps the object it assigned; a link not built yet gets its own trap; only the final key is pinned |

Nothing was removed from Ultra: the same 40 rules are delivered, the network verdicts for a real
214-request YouTube session are byte-identical before and after the fix
(`ultra_replay_214_requests.tsv`), and the cosmetic sheet is unchanged.

**What the runtime does not implement (inert names — recorded, not changed in this hotfix):**
`trusted-edit-inbound-object`, `trusted-rpfr`, `trusted-replace-xhr-response`,
`trusted-suppress-native-method`, `trusted-override-element-method`, `proxy-apply-config`
(21 of the 40 YouTube rules) are parsed and delivered but have no arm in the runtime, so they
do nothing. `nano-stb` is a no-op and `rmnt` only wipes matching text nodes. The `json-prune`
family patches `JSON.parse` with a matcher that never matches. These are weaker than uBO — they
never blocked a page, and strengthening them is its own round, not a compatibility hotfix.

## 6. How this was proven

- `sj_runtime_gate.js` — the runtime's behaviour on a stub DOM (17 laws; run by `test_v1540.py`).
- `youtube_payload_sim.js` — the engine's real payload injected at the device's moment into real
  YouTube in headless Chromium, with exactly the engine-blocked requests aborted.
- `yt_urls.tsv` / `ultra_replay_214_requests.tsv` — the captured request stream and the engine's
  verdict for every URL of it. `ZzUltraExtractTest.java.txt` is the instrument that produced
  the payload parts and the replay report (kept out of the test tree on purpose).
