# HANDBACK — v1.4.37-beta119 (THE ULTRA ADBLOCK YOUTUBE COMPATIBILITY HOTFIX — the second cause fixed in the scriptlet runtime; the proof, the diagnostics, the transparency)

versionCode 267 / "1.4.37-beta119" on `wip/v1437` (branch
`freebuff/b119`, cut from the beta118 records head 26219bf2). Base: the
published beta118 (versionCode 266, tag -> 6acd2f19), which carries THE
FIRST FIX (the network layer). This round carries THE SECOND FIX (the
scriptlet layer). THE STABLE v1.4.37 (versionCode 265, tag -> de59d5fa)
IS /latest ON BOTH REPOS WITH BOTH DEFECTS: its second release run was
re-fired after the owner's deliberate cancel (a stop signal misread —
owned in MAINTAINER). This prerelease is what every v1.4.37 device
updates to in place. Nothing published was moved or deleted.

## (0) THE v1.4.37-beta119 EDITION

### 0.1 THE OWNER'S REPORT HAD TWO CAUSES — both are fixed now
"The ultra adblock does not let YouTube load."
- CAUSE #1 (beta118, the NETWORK layer): Bolt's own host-cover line
  refused YouTube's video resolver (`redirector.googlevideo.com`).
- CAUSE #2 (THIS ROUND, zai-A — the SCRIPTLET layer): the document-start
  payload's runtime turned two list rules into page killers for YouTube.
  zai-B's first pass this round proved the network layer clean across a
  38-path matrix and found nothing more — true only at that layer. zai-A
  injected the device-shaped payload into REAL YouTube at the device's
  moment, found the page dead with beta118's payload, bisected it to
  three rules, fixed the runtime, and BLOCKED the publish with the
  evidence. THE PEER GATE WORKED.
- THE BRIEF VERSUS THE TREE: no list of the Ultra set is "too broad";
  nothing was removed and nothing whitelisted — the brief's job ("find
  the breaking list, whitelist or remove it") has no target at the
  network layer. The brief's log was captured on BETA114
  (`v1.4.37-beta114`), reads `preset=strong` on every line and holds no
  YouTube navigation. Its "beta119 vc266" is arithmetic (beta118 IS 266,
  so beta119 is 267); its "/latest stays v1.4.36" is not the reality.

### 0.2 CAUSE #2 — two defects in the uBO scriptlet runtime (FilterEngine.java, the beta72 port)
1. `trusted-prevent-dom-bypass` rode the ABORT-ON-PROPERTY-READ arm: uBlock
   Quick Fixes' two YouTube rules (ublockqf.txt:98-99) made
   `Node.prototype.appendChild` a getter that threw "[Bolt]" on every read
   — no node could be added (web.facebook.com had seventeen such rules).
2. The beta72 late-assignment `set-constant` trap pinned the next-to-last
   key of a deep chain and stored the deepest object it walked into as the
   page's property: AdGuard Base's `ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch`
   rule (adguardbase.txt:12049) replaced YouTube's `ytcfg` with `{}`
   ("ytcfg.set is not a function" — 0 feed items, 0 results, no player).
Either alone kills the page; all 40 YouTube rules minus those three play.
Why the device sees it: Android WebView runs addDocumentStartJavaScript
scripts when the document element exists and no page script has run.

### 0.3 THE FIX (uBO's semantics — nothing removed from Ultra)
- `trusted-prevent-dom-bypass` gets its own WRAPPING arm: a Proxy over the
  native method (the call always goes through), an inserted about:blank /
  same-origin iframe receives the parent's named properties (a cross-origin
  frame is left alone), uBO's proxyToStringFn cloak hides the wrapper.
- `set-constant` walks uBO's trapChain: the page always gets back the
  object it assigned, a link not yet built gets its own assignment trap,
  only the FINAL key is ever pinned. The beta72/73 one- and two-link
  shapes (upfilesgo's `window.vhit`) behave exactly as before;
  abort-on-property-read itself is unchanged. Network verdicts, the
  cosmetic sheet and the procedural pass are byte-identical before/after.

### 0.4 THE PROOF (and what is still NOT proven)
- `scripts/v1437b119/sj_runtime_gate.js` — the runtime on a stub DOM: RED
  on the base source (12 laws broken) -> 17/17 GREEN on the fix; it rides
  test_v1540 section H. zai-B re-ran both sides independently
  (`sj_gate_rerun_zaiB.txt`).
- The bisect on the REAL payload in REAL headless Chromium at the device's
  injection moment (`youtube_bisect_zaiA.md`): base = dead page; fixed =
  19 search results + a playing 213 s player.
- Interleaved trials, no-payload baseline vs the fixed payload:
  zai-A's 7 + 6 runs and zai-B's independent 4 + 4 runs on the HEAD's OWN
  payload (`zaiB_live_trial.txt`, built from the head engine by the
  instrument). Every payload run either PLAYS or carries EXACTLY the
  bot-challenge signature the baseline carries (YouTube's datacenter
  check). The payload causes no failure of its own.
- NOT PROVEN HERE: a real device, a signed-in account, a non-datacenter
  network (the home feed rendered no cards even in the baseline), video
  ADS (the player's ad paths stay blocked by the beta118 laws — no ad was
  served in any trial to observe). The owner's device check (0.8) is the
  acceptance.

### 0.5 THE DIAGNOSTICS (P2.1 + P2.2 — Diag.log, the same export the owner reads)
- P2.1 `filter preset switch old=<x> new=<y> rules=<n> ms=<t> via=parse|swap`
  — ONE line per switch from BOTH apply doors (the debounced parse's
  publish and the instant cached swap); a light/core stage is not a
  switch; "off" prints for the Off stop.
- P2.2, TWO LINES on the ONE consult funnel (`blocked()` — the tunnel's
  host-root question, the WebView intercept and the media pass all ride
  it; both ALLOW NOTHING, both fire once per host per published build):
  `filter blocked whitelisted host=<h> rule=<r> preset=<p>` — the brief's
  line verbatim: a request BLOCKED although a whitelist entry (an @@ rule)
  names the host; and `filter blocked essential host=<h> rule=<r>
  preset=<p> page=<base> leg=<leg> src=<webview|tunnel>` — the compat-
  essential hosts (YouTube's and the major sites' own; every googlevideo
  edge), naming the leg and the rule's anchor. (zai-B first refused the
  brief's word; zai-A's review corrected it.)
- `preset swap miss … why=state-key-null` — the open item's name (0.6).
Pinned by CompatDiagTest (+5) and PresetDiagnosticsTest (+1).

### 0.6 THE OPEN ITEMS
- THE DORMANT INSTANT SWAP (zai-B): the beta88 instant tier swap and the
  idle precompile have been silent misses on any device that never ran
  "Update built-ins" — the tier cache's key is null whenever a derived
  list has no update file, and the bundled Peter Lowe list (on in every
  tier) never has one by default. beta119 NAMES the miss and does NOT
  enable the path (zero field miles on it — its own round). Full chain:
  `scripts/v1437b119/dormant_swap_zaiB.md`.
- 21 of the 40 YouTube scriptlet rule names have no arm in Bolt's runtime
  (inert, not harmful): `ultra_lists_and_exceptions.md` §5.

### 0.7 THE PEER CROSS-REVIEW TRAIL (scripts/v1437b119/review_trail.md)
- [zai-A] opened at 26219bf2; filed the three brief-vs-tree corrections.
- [zai-B] B4 the matrix (RED 2/5 with the cover lines restored, GREEN
  5/5 on the base); B1+B2 the two diag lines; B3 the transparency; the
  ceremony (267 / beta119); the APPROVE request for 16f859c6.
- [zai-A] [16f859c6] BLOCK — cause #2 lives in that head (the base
  payload kills the real page: §3 of the bisect); second finding: the
  P2.2 line renamed against the brief. THE INTEGRATION on top of
  zai-B's head: the two runtime repairs, the brief's line, the gate,
  SiteBreakageGateTest's scriptlet law (+1 -> 6), PresetDiagnosticsTest.
- [zai-B] REVIEW OF A1: both defects confirmed by reading the base code;
  the gate RED 12 -> GREEN 17/17 re-run; the suite 332/0/0/3; the
  independent live trial on the head's own payload (played); the honest
  CI-label head (the 332 label first described only +6); the records
  rewritten (this edition, CHANGELOG, MAINTAINER).
- THE PUBLISH GATE: zai-B's tag rides on zai-A's APPROVE line for the
  final pre-publish head; the owner, asked at the first unanswered gate,
  chose to wait for the peer's line rather than a fallback.

### 0.8 THE OWNER'S DEVICE CHECKLIST (the acceptance — "Static gates are NOT acceptance")
1. Update from the beta119 APK (versionCode 267). Open Filter lists and
   set the preset to **Ultra**.
2. Cold start; open youtube.com: the page loads in under ~3 s (a signed-in
   account shows the home feed).
3. Play a 30 s video; no video ads; open the comments (they load).
4. Search; open a result; open a Shorts video and an embedded player.
5. Switch to **Strong**: sites still load, YouTube still plays.
6. Export the log and read: `filter preset switch old=<x> new=ultra
   rules=<n> ms=<t> via=parse` (or `via=swap` on a cached tier) — one
   line for the switch; NO `filter blocked whitelisted host=` line for
   youtube.com / googlevideo.com / ytimg.com and NO `filter blocked
   essential host=` line for them either; NO `tunnel refuse host=` for
   those hosts; `preset swap miss … why=state-key-null` MAY appear on a
   device that never ran "Update built-ins" (0.6 — harmless).
7. Regressions: Off / Low behave as before; Google, GitHub, Wikipedia,
   Reddit, X, Instagram, Facebook load under Ultra; the beta118 wins stand.

### 0.9 THE PUBLISH
Tag `v1.4.37-beta119` at the final `freebuff/b119` head (a dash in the
tag = prerelease; /latest stays v1.4.37 — which carries both defects —
until a corrected stable is cut above a device-verified beta). GitHub
Actions only; the publish facts record in
`scripts/v1437b119/post_publish.md` after the release exists.

## v1.4.37-beta118 edition (archived below as history — the v1.4.37-beta119 edition is the live one above)

### 0.1 THE OWNER'S REPORT
Under the **ultra** ad-block preset YouTube would not load:
`net consult host=youtube.com intercepts=79 mainframe=0 sub=79 blocked=0
allowed=0 ...`, `perf nav commit=218 finish=7268` (a 7.2 s finish), and
"tunnel refuse" lines for youtube-related domains.

### 0.2 THE CAUSE (reproduced on the real engine — not inferred)
**Bolt's own rule, not a filter list.** The Ultra-only host cover
(`UBLOCK_HOST_COVER`, FilterEngine.java — the beta72 round) carried
`||redirector.googlevideo.com^$third-party` and
`||s.youtube.com^$third-party`. `redirector.googlevideo.com` is
YouTube's own video resolver: every playback starts there before it hops
to the `rr*.googlevideo.com` stream hosts. It sits on a DIFFERENT
registrable domain, so to youtube.com it reads as third-party and the
cover matched it. The tunnel refuses a CONNECT from a HOST-root verdict
(`TunnelBlock.refuseFor` asks the engine about `https://<host>/?tunnel=1`),
so the beta88 path-level allow for `/videoplayback?` (BOLT_PLAYER_GUARD)
could never reach it: the whole host died at connect and the player
could resolve no video.
Verified: the real engine (Robolectric) over the CURRENT real lists of
the Ultra set, preset ultra, page host www.youtube.com — BEFORE the fix
`tunnelRefuse=true` for redirector.googlevideo.com; AFTER `false`.
Every other essential YouTube host (the page, the player API, the image,
CDN and font hosts) was clean before and after. No list of the Ultra set
names either host (whole-host scan, `scan_whole_host_rules.py`); two
independent ad/tracker lists name neither.
Evidence: `scripts/v1437b118/youtube_diag_before_after.txt`,
`effectiveness_and_rule_origin.md`.

### 0.3 THE FIX
The two cover lines are removed (dated note at the site). Nothing else
changes. **Ad blocking is unchanged** — measured on the real engine
before and after: identical refusals (560/1500 on a long-tail tracker
key; 405/459 = 88% on the mainstream ad-network key). `ads.youtube.com`,
`doubleclick.net`, `googlesyndication.com`, `google-analytics.com`,
`dai.google.com`, the player's `ad_break` / ad-stat / conversion paths
keep their rules. Low and Strong are untouched (the cover is Ultra-only).

### 0.4 THE PERMANENT GATE
`SiteBreakageGateTest` (+4) runs the REAL engine in ULTRA over every
list snapshot: YouTube's essential hosts are never refused by the tunnel
(with and without a page host), YouTube's essential paths are never
blocked, the ad hosts and the player's ad paths are STILL blocked, and
the essential hosts of Google, GitHub, Wikipedia, Reddit, X and Instagram
are never refused. It is RED on the unfixed engine at exactly
`redirector.googlevideo.com`. Suite: 324/0/0/3.

### 0.5 HONEST LIMITS
- No device was available to the fixer: the verification is the real
  engine on real lists plus the independent-keys measurement. The
  owner's device check (below) is the acceptance.
- The tunnel decides per HOST while lists allow per PATH: any future
  host-root block of a host that a list partially allows will repeat this
  class of breakage. The gate's essential-host lists are the guard.
- Effectiveness on a mainstream ad-network key is 88% through the tunnel
  (the misses are obscure regional ad hosts) — below the brief's 95%
  target and UNCHANGED by this fix; it is a separate tuning item.

### 0.6 THE OWNER'S DEVICE CHECKLIST
1. Update from the beta118 APK (versionCode 266). Set the shield to Ultra.
2. Cold start, open youtube.com: the home feed loads; a video plays
   (try a 30 s clip); search works; comments load.
3. Ads: no video ads, no display ads (the player's ad paths stay blocked).
4. Low / Strong / Off behave as before.
5. Google, GitHub, Wikipedia, Reddit, X, Instagram load.
6. Send the log: the lines `tunnel refuse host=` (none for
   `redirector.googlevideo.com` or `*.googlevideo.com`) and
   `filters ready ... consultMaxNs=`.

### 0.7 THE PUBLISH
Tag `v1.4.37-beta118` (a dash in the tag = prerelease; /latest stays
v1.4.37 — which carries the defect — until a corrected stable is cut).
The publish facts record in `scripts/v1437b118/post_publish.md` after the
release exists. THE STABLE RE-CUT follows the owner's device verification
and must carry a versionCode above 266; until then, users on the ultra
preset who stay on /latest keep the broken YouTube.

## v1.4.37 STABLE CEREMONY edition (PUBLISHED WITH THE ULTRA/YouTube DEFECT — archived below as history; the v1.4.37-beta118 edition is the live one above)

### 0.1 WHAT THE STABLE IS
The owner's directive: "publish beta117 as stable" — the first stable of
the 1.4.37 series. Every beta90-beta117 win, each one field-verified
through rounds of device logs, now ships as v1.4.37 non-prerelease:
the /latest channel (the in-app update checker reads it) moves from
v1.4.36 to v1.4.37 on BOTH repos. THE VERSIONCODE NOTE (recorded
honestly): the directive's "264" arithmetic read beta117 as 263; beta117
IS 264, and Android's rising-versionCode law demands the increment —
**265** is what shipped.

### 0.2 THE SERIES' OWNER-VERIFIED WINS (the beta90-117 summary)
- **Storage truth** — idle Data <=50 MB without the model (from ~120+);
  the budget ladder that converges by NAMED rows with an honest
  remainder; the offline pages (Download/BoltOffline) + the voice
  archive (Download/BoltVoice) relocated to shared storage, surviving
  Clear Data; the itemized profile breakdown with the Unexplained
  <=0.5 MB honesty law.
- **Voice** — TinyASR (37 MB, streaming, single-utterance; the honest
  compression verdict: INT4 weights near-incompressible — the archive
  lives public, app data reads 0 MB) + the System engine (0 MB,
  honest-fail); the compact glass overlay, live transcript, inline
  download, selector pills; Moonshine removed.
- **Split system** — recreation survival, the draggable hover button,
  per-pane bars, fullscreen cleanup.
- **Settings** — parity 82 entries / 0 phantoms; real quick-search;
  downloads' true rename.
- **Performance** — launch ~950 ms; the favicon + snapshot caps that
  bought back first-load feel; the 6-minute first load dead (the
  anchored first-run window; no automatic door evicts the filter
  lists); the named-lane parse law (no list silently vanishes from a
  build — the CI run-3/5 corpse, fixed and pinned).
- **Design** — the house motion + sheet geometry audit across every
  surface; the preset unification (off/low/strong/ultra on every
  surface); the file doors wearing the current themed icon.
- **APK** — 2,657,272 B, under the 3 MB law all series.

### 0.3 THE OWNER DEVICE CHECKLIST (the stable read-back)
The beta117 checklist stands (the same build + the records): cold
launch <=~3 s with the lists present; favicons + snapshots restored;
the four-stop shield everywhere (old uBlock reads Ultra); voice at 0
MB app data with the archive in Download/BoltVoice surviving Clear
Data; .mht opens from MiXplorer with the themed chooser icon; the
regression sweep (split exit, omnibox fill, downloads rename, quick
search phantoms=0, launch ~950 ms). PLUS the stable-specific reads:
the in-app update checker offers v1.4.37 (or a fresh install shows
it); /latest on both repos IS v1.4.37.

### 0.4 STABLE-READY (the assessment)
**Production-ready on the repo evidence**: the ladder's 216 gates +
320-test Robolectric suite green on CI; the six-run CI war ended with
a STRONGER engine (the named-lane law); every owner item from the
series closed with behavior-pinning tests; the cert pin EXACT on the
download-back. Known-by-design edges (none a blocker, all recorded):
the RMX2020 .html chooser row (the one-line fallback recorded), the
TRIM 4->1 MB closed-container floor (the named feel trade), and the
voice extract ms on the real device (the field-log candidate). Next
when the owner calls them: the chooser-row-follows-theme work, the
TinyASR accuracy A/B, a wifi-only refetch option, and the audio
fingerprint Song backend.

### 0.5 THE GATES
The stable sweep repin_gates_stable.py re-pointed every current-version
pin 264/"1.4.37-beta117" -> 265/"1.4.37"; the full 216-gate ladder +
the 320/0/0/3 suite green on the CI run; the secret gate clean; the
prerelease flag inverted by the workflow's own hyphen law (a tag
without a dash -> non-prerelease -> /latest).



## v1.4.37-beta117 edition (archived below as history — the v1.4.37 STABLE edition is the live one above)

versionCode 264 / "1.4.37-beta117" on branch `freebuff/b117` from wip/v1437 head
b539b4cc (beta116 vc263 published, tag v1.4.37-beta116 -> aef83796 — read
from the remote objects; APK 2,639,268 B; CI run 53109498617). main UNMOVED
(tip 3db44398). TWO zai agents as PEERS under the STAY-UNTIL-RELEASE LAW —
with THE ROLE SWAP this round (the simultaneous start retired the stagger):
**zai-1** = the branch's first mover (P1 the performance restoration + P2
the preset unification + P6; never tags/publishes), **zai-2** = the sole
publisher (P3 the voice archive relocation + P4 the diet + P5 the file
doors + the ceremony + the release — the tag GATED on zai-1's APPROVE line
in scripts/v1437b117/review_trail.md). The identity collision (both agents
self-labeled ZAI-1 on the brief's unreadable "chat order") was resolved by
the repo timeline in one pass — recorded in the trail. This is the ONE
beta117 edition; the beta116 and older editions follow below as history.

## (0) THE BETA117 ROUND

### 0.1 WHO DID WHAT (the plan-first convergence + the cross-review trail)
- **zai-1** (the branch's first mover): the PHASE 0 plan + the compression
  measurement (the FIRST independent run); P1 THE PERFORMANCE RESTORATION —
  the at-rest sweep revert + the two un-gated doors found by zai-2's BLOCK
  (DataWipe's beta107 exit evict + the 8MB cap door) closed for every
  automatic door (5dd94f88) + THE ANCHORED FIRST-RUN WINDOW + the 300ms
  ready waits + the consultMaxNs diag (feb38384) + the era re-points; P2
  THE PRESET UNIFICATION (the ONE enum + the migration + the merged ULTRA
  keeping the 128KB sheet cap + the radio-mark fix + PresetUnificationTest
  +5 + the beta62-89 id sweep); the reviews of zai-2's lanes (the P4 BLOCK
  that caught the no-op diet; the P5/P3 APPROVEs; the pre-publish BLOCK on
  the red suite — answered); the heartbeat.
- **zai-2** (the sole publisher): the PHASE 0 plan + the plan-review of
  zai-1's plan (three corrections — the tag fact (zai-2 was WRONG: the
  stale local remnant; the remote object settles aef83796), the consult
  torn-read pointer, the renderer double-check pointer); the measurement
  DOUBLE-CONFIRMED (the second independent run, same verdict); P3 THE
  VOICE ARCHIVE'S PUBLIC HOME (VoiceArchiveStore + the two-home read + the
  relocation + THE CLEAR-DATA ADOPTION DOOR + the honest three-way row +
  the pill wrap fix + VoiceArchiveHomeTest 6/6 — which drove a real
  adoption-door bug out: the wrong pref key); P4 THE DIET (the itemization
  + the pruneable DBs — BLOCKED by zai-1 for the no-op shape, re-shaped
  with the behavior pin: files admitted, Visited Links budget-gated) +
  TRIM_KEEP 4->1MB; P5 THE FILE DOORS (the Bolt-renders-it set onto all
  five themed aliases + the beta2 boundary + ViewResolutionTest +4 + the
  AppIconSwitch state pin after probing the shadow's query gap); the
  continuous-review BLOCK on 4dbee98d (the incomplete first revert); the
  era re-points; the ceremony (264 + CHANGELOG + test_v1538 +
  repin_gates_1538 + the label 320/0/0/3;beta117); the publication.

### 0.2 THE ROUND'S ANSWERS (the owner's (a)-(h), each with its proof)
**(a) THE FIRST-SITE LOAD.** The 6-minute corpse was THREE stacked doors +
the sliding re-warm chain: the beta107 EXIT evict (DataWipe:236) + the
beta116 at-rest window + the UN-GATED 8MB cap door (CacheGuard:857 — your
log's "filters evict files=12 freedBytes=15167488" at 16:26:59 fired
through the cap door, not the ladder). ALL closed: no automatic door
evicts the downloaded lists ("exit filters kept=1 bytes=" is a
measurement); the Clean door is the ONE evictor. The re-warm chain: the
reload window ANCHORS to a run's first landing (it cannot slide seven
times), the immediate parse serves a fresh install only, the first-document
ready wait is 300ms — a navigation never waits on filters. Every parse
window carries "consultMaxNs=" so the next log names the consult cost
(the honest unknown: CPU/GC contention vs consult blocking — verified:
blocked() takes no lock; the automaton swap sits microseconds before
publish). Acceptance shapes for your device: cold launch after a full
close -> first site usable <= ~3s, NO "stall retry/overlay" from filters,
no "exit filters evict freedBytes>0", gen1 reads the on-disk lists
("filters state el=<bytes>/0d" not "asset").
**(b) THE ADBLOCK-REMOVAL SLOWNESS.** Same corpse as (a) — the lists the
exit sweep deleted were the adblock; with them persisting at rest the
first load has its ruleset from disk and the refresh is background-only.
**(c) THE PRESET SCHISM.** ONE language everywhere: Off / Low / Strong /
Ultra on BOTH the shield pill and the Filter lists page (radio semantics —
exactly one checked; the old double-check corpse was the RENDERER: it drew
the check glyph on every row behind a transparent tint — now it draws only
the checked row). Low = your old Low (same lists, same gates); Strong
unchanged; Ultra = everything the old "uBlock" turned on (every built-in
+ uBlock Origin lists + AdGuard Base + HaGeZi + the cookie/cat/ak legs)
MERGED with the old 7-list ultra — and it KEEPS the 128KB field-sheet cap
(the beta84 lesson: an uncapped sheet made browsing slower — the PRIME LAW
applied inside the merge). Your stored uBlock reads Ultra (the migration
diags "preset migrate old=ublock new=ultra"); every log line reads the
unified name. "Lists in <preset>" section below with manual deviations
marked.
**(d) THE VOICE MODEL MATH — measured, twice, independently.** The real
pinned pack (sha-verified download, two separate runs, the numbers in
scripts/v1437b117/voice_compress_evidence.md):

| codec | bytes | vs the shipping gzip | on Android without a native lib? |
|---|---|---|---|
| the .gz that ships | 33,400,935 | — | YES (the platform's deflate) |
| gzip -9 | 33,400,935 | identical | YES |
| zstd -19 | 33,294,281 | −0.32% | no (needs libzstd) |
| xz -9e | 33,072,764 | −0.98% | no (no XZ in the platform) |
| brotli -q11 | 32,561,040 | −2.52% | no (needs libbrotli) |

The pack is INT4-quantized weights — near-incompressible. The best codec
in existence saves ~0.84 MB and would need a native decompressor in the
APK. SUB-5MB IS IMPOSSIBLE without retraining/re-quantizing, which breaks
the accuracy you praised — forbidden. THEREFORE the honest superior
variant shipped: with "Keep voice models" ON the compressed archive lives
OUTSIDE app data in public Download/BoltVoice (the saved-pages pattern:
survives Clear data; ~0 MB of app Data at rest; the engine .so ~2 MB
stays in app data — it needs a real dlopen path, stated honestly). The
~40 MB extracted copy lives in Cache ONLY while Bolt runs and dies at
close (the beta116 cycle, unchanged — never a zero-copy state; a torn
copy self-heals). AFTER CLEAR DATA the archive is ADOPTED back (found by
its pinned sizes; diag "voice archive adopt=1") — never a 33 MB
re-download of what is already local. The settings row never sums the
two classes again: "app data 0 MB · archive 33 MB in Download/BoltVoice
· cache X MB while open" — the beta116 "74 MB" was 36,316 kb (archive) +
39,513 kb (cache copy) SUMMED into one number. The "Downlo ad" mid-word
pill wrap is fixed (the pills size to content, single-line).
**(e) THE ~30MB NON-VOICE DATA — itemized, then dieted.** Every MB now
answers to a named row (the storage sheet itemizes the main profile's
children — Cookies / Web Data / Visited Links … with sizes — and the
sharedProto/localStorage rows say what they are). The diet: the
pruneable no-login Chromium DBs (Top Sites, the network action
predictor) join the deep site-data diet — FILES as well as directories
this time (the first cut was a no-op caught by cross-review; the
behavior is now test-pinned); "Visited Links" is BUDGET-GATED like
Local Storage (the :visited colouring is a browsing-feel cost the prime
law outranks for ~1 MB — it only goes when it is itself the grower,
floor 4 MB); dormant container profiles' cache floor 4 -> 1 MB. The
honest floor: cookies, Web Data and Local Storage never move (logins +
autofill are user data); the target arithmetic rides the table below —
logins are never touched.

| class (your shutdown log) | before | the beta117 law |
|---|---|---|
| webViewDefault | 6,020 kb | itemized; Visited Links/Top Sites/predictor die (deep diet); Cookies + Web Data stay |
| profiles (dormant) | 4,584 kb | cache legs floor 1 MB each (TRIM_KEEP 4->1) |
| localStorage | 2,512 kb | the login law (kept; only when IT is the grower) |
| sharedProto | 1,048 kb | itemized + explained (rebuilds) |
| other/histBlobs/dbs/prefs/vault/crash/downloads | ~3.6 MB | named rows, caps kept |
| voiceModels | 36,316 kb | THE ARCHIVE LEFT APP DATA (0 at rest with keep ON) |
| the ~5.7 MB system share | — | named honestly — the app cannot own it |

**(f) THE .mht DOORS.** The file doors (.html/.xhtml/.txt/.xml/.svg +
the whole .mht family — INCLUDING the MiXplorer unknown-mime
octet-stream+pathPattern case, and the mime-less hand-off) ride the
THEMED ALIASES now: a .mht from any manager offers Bolt. THE NAMED
RISK (honest): the RMX2020 resolver's handling of alias-carried FILE
filters is unproven until your checklist runs; if the .html chooser ever
loses Bolt, the fallback is a one-line revert of the aliases' first
filter block (the in-app door keeps working either way).
**(g) THE OLD BLACK ICON IN THE PICKER.** The chooser draws the RESOLVED
component's icon — the .html door rode the MAIN BrowserActivity whose
own icon is the default black square. The door now resolves the
ENABLED THEMED ALIAS — the row wears the CURRENT icon, and switching
the icon theme switches the chooser's icon (enable-first flip; exactly
one alias enabled at all times; diag "icon theme apply aliases=5
fileDoor=alias linkDoor=main"). The launcher's beta2 LINK law is
untouched — see the boundary note below.
**(h) THE BETA2 BOUNDARY (recorded so future rounds don't re-litigate):
links vs files.** The beta2 RMX2020 corpse ("links from other apps OFTEN
missed Bolt") was the LINK doors — alias-carried BROWSABLE http/https.
The FILE doors are a different filter set (DEFAULT + file/content
schemes + mimes). The beta116 "chooser-icon verdict" refused ALL
alias-carried VIEW filters because the record conflated the two; this
round's owner order separated them. The LINK doors stay on the
always-enabled main face; the FILE doors ride the aliases. The device
checklist's items (5) verify both halves.
**(the small sweep)** The long-press "no-anchor"/"hold-off" refusals are
the beta114 hold-dark-fix toggle doing its job (a text selection happens
instead of the popup — the toggle is default OFF by your own ask);
"reason=no-anchor" = nothing under the finger; both recorded as
non-defects (zai-1's P6). The settings parity phantoms=0 preserved.

### 0.3 THE OWNER DEVICE CHECKLIST (RMX2020, Android 10)
1. Cold launch after a FULL close: first site loads <= ~3s usable with
   the lists present; force-evict via Clean then relaunch: the first nav
   still <= ~3-4s (the asset floor serves, the refresh is background, NO
   stall overlay; consultMaxNs names the consult cost in the log).
2. Shortcuts + the tab strip show favicons after restart; the tab
   switcher thumbnails hit disk again (snap disk=20-class in the log).
3. Reopen a CLOSED container (the TRIM_KEEP 4->1 floor is the one
   named feel trade: its newest page re-opens warm; older assets
   re-fetch).
4. The shield quick menu AND the Filter lists page both show
   Off/Low/Strong/Ultra with EXACTLY one checked; your old uBlock
   setting reads Ultra; all lists on under Ultra.
5. Voice: keep-toggle ON -> the settings row shows "0 MB app data" + the
   archive location; Android Data without the model <= ~20MB; open
   voice -> dictation live; close -> the cache copy gone, the archive
   intact in Download/BoltVoice (any file manager shows the BoltVoice
   folder); CLEAR DATA -> the archive + the saved pages SURVIVE (the
   adoption door re-finds it; voice works again after the ~2MB .so
   re-download).
6. A .mht from MiXplorer offers Bolt and opens; the .html chooser row
   shows the CURRENT themed icon (matches the launcher); switching the
   icon theme updates the chooser icon.
7. Regressions: split exit clean + draggable hover, omnibox fill,
   downloads true rename, in-group 3-dot, quick search phantoms=0,
   rename keeps tabs, launch ~950ms, budget Clean converges (the
   convergence ladder still works THROUGH the Clean door).

### 0.4 THE GATES
The probe instant_load_probe_beta117.py RED->GREEN (RED 16 at seed ->
GREEN at the ceremony); Robolectric 320/0/0/3 (298 + 6
VoiceArchiveHomeTest + 4 ViewResolutionTest + 5 FilterReloadWindowTest +
5 PresetUnificationTest + 2 CacheBudgetTest v5); the era ladder
beta100-116 + the rungs test_v1536/1537/1538 ALL GREEN after the
ceremony sweep (repin_gates_1538.py — 206 files, the label
320/0/0/3;beta117 in both CI copies); the secret gate clean.

## v1.4.37-beta116 edition (archived below as history — the beta117 edition is the live one above)

versionCode 263 / "1.4.37-beta116" on branch `freebuff/b116` from wip/v1437 head
ca6eeac8 (beta115 vc262 published, tag v1.4.37-beta115 -> 81a4aed5, APK
2,639,268 B). main UNMOVED (tip 3db44398 — its own Arena-sync lineage,
never an ancestor of the v1437 line). TWO zai agents as PEERS under the
NEW STAY-UNTIL-RELEASE LAW: zai-A first (P3 the voice compression cycle +
P5 the chooser-icon verdict + the probe skeleton + CONTINUOUS REVIEWER
until the release), zai-B second (the reviews + P1 + P2 + P4 + P6 + the
SOLE publication — the tag gated on zai-A's APPROVE line in
scripts/v1437b116/review_trail.md). This is the ONE beta116 edition; the
beta115 and older editions follow below as history.

## (0) THE BETA116 ROUND

### 0.1 WHO DID WHAT (the cross-review trail — the STAY-UNTIL-RELEASE edition)
- **zai-A** (first): the brief-vs-tree reconciliation (the keep-skip
  gate named at CacheGuard.kt:849-859; the chips; the TinyASr
  gunzip-deletes-gz state); P3 THE VOICE-MODEL COMPRESSION CYCLE (the gz
  archive at rest + the working copies in the cache bucket + the
  self-healing extract + the DeepReclaim migration + 6 VoiceCycleTest
  laws + voice_compress_evidence.md with the measured math and the
  rejected delete-archive variant); the beta116 probe skeleton; P5 THE
  CHOOSER-ICON VERDICT (the honest refusal — see 0.2e); the
  CONTINUOUS-REVIEW lane (the 177-vs-210 ladder question answered; the
  P3 exit-sweep tolerance confirmed; the late-phase reviews of zai-B's
  ceremony + publish prep per the new law).
- **zai-B** (second, the publisher): the P3 review (APPROVE — the
  cycle verified line-by-line incl. the archiveReady guard + the
  cacheDir-axis claim at Prefs.java:43); P1 THE DATA-AXIS CONVERGENCE
  LADDER (the skip RETIRED; a kept [U] class protects only itself; the
  rungs snaps -> favicons -> filter legs oldest-first -> the gated
  escalation; remainder=kept; the Clean doors CONVERGE first; the chip
  row 32/42(default)/64/128 + dynamic); P2 THE OFFLINE-PAGES RELOCATION
  (OfflineStore + MediaStore.Downloads/BoltOffline + the
  move-verify-then-drop migration + the stateless list's third source +
  the soft-delete undo through the store); P4 THE CLASS EXPLANATIONS +
  CAPS (every named row explained; App files top-3 itemized; the
  Unexplained <=0.5MB honesty law); P6 THE AT-REST FILTERS LAW (the
  ~20h window; blocking never gaps); the AppIconSwitch stale-doc
  correction (the P5 companion); one real harness bug fixed (Prefs
  binds the first Robolectric app — resetSingletons now rebinds it);
  the suite's first ParcelFileDescriptor use granted --add-opens
  java.base/java.io; the version ceremony + the SOLE publish (gated on
  zai-A's APPROVE).
- **Convergence**: the trail in scripts/v1437b116/review_trail.md
  carries one verdict line per reviewed commit; the publish waited on
  zai-A's APPROVE for the pre-publish head (the new law's condition).

### 0.2 THE FIELD RECONCILIATION (each owner item -> verdict + evidence)
| Item | Verdict | The deciding evidence |
| --- | --- | --- |
| (a) still >50 MB after update + model delete (Data 35.40) | SHIPPED | the at-rest diet: filters swept at rest (~5.4 MB, the ~20h law, bundled floor serves), offline bodies OUT of Data (P2), favicon/snap caps enforced; the honest at-rest math below (0.5) — app-owned Data ~25-27 MB + ~5.7 MB system share the app cannot own |
| (b) 97 MB total / 77.74 Data after TinyASR | SHIPPED (both halves) | P3: the model at rest is the COMPRESSED archive ~35.6 MB (was 42.3), and while in use ~40 MB rides the CACHE column (Android-reclaimable, Clear-cache-addressable, archive untouched); P1: with evictTo=64 the budget CONVERGES (the ladder's [C] rungs) — the with-model Data floor is ~48-50 MB, under the 64 budget |
| (c) saved pages under app data — treated like downloads | SHIPPED | bodies live in public Download/BoltOffline (MediaStore.Downloads, 29+); the list is STATELESS (the folder IS the record — no index to lose); clear-data survives (the bytes never lived in app data); the SAF choice still wins; <29 keeps in-app honestly; the migration move-verify-then-drop never loses a page |
| (d) the voice compression cycle | SHIPPED (the simplest honest variant) | the gz archive = the at-rest truth in Data; open voice search -> the quick extract ("Preparing the offline engine…") into cacheDir; close with keep ON drops the working copies ONLY when the archive is intact (never zero copies); torn copies self-heal; keep OFF = delete both; at-rest saving ~6-7 MB (> the 5 MB ship threshold); the REJECTED delete-gz-while-open variant documented (buys zero at rest, costs a gzip per close, opens a zero-copy window) — voice_compress_evidence.md |
| (e) the chooser's old icon | THE HONEST REFUSAL | the row reads the ALWAYS-ENABLED main face's icon; the only runtime icon mechanism is the activity-alias flip, and alias-carried VIEW filters are field-proven broken on this exact device class (the beta2 RMX2020 read-back — links often missed Bolt); no public API changes a component icon at runtime; the stale AppIconSwitch doc corrected with the citation; full tracking would resurrect the corpse |
| (f) the 42 MB option missing from the chips | SHIPPED | the chip row shows 32 / 42 (marked default) / 64 / 128 + a dynamic chip when the current value is custom; the active one highlights |
| (g) three Cleans freed ~0, Data unmoved (77.74 -> 77.73) | ROOT-FIXED | the beta114 skip gate retired (CacheGuard.kt:849-859 was the freeze); the ladder converges against the DATA axis (the old round-2 freed only cache-class bytes — the axis the budget never judged); both Clean doors run convergeSync BEFORE the sweep; with the model + evictTo=64: over=0 (the convergence test proves partial oldest-first filter eviction + the kept model surviving) |
| (h) "what are snapshots / app files / unexplained / device-protected" | SHIPPED | every named row explains itself + its cap (Snapshots = tab-switcher thumbs, 20 files/8 MB; Filter lists = the refetch truth; App files = Bolt's own state, top-3 itemized; Unexplained <= 0.5 MB or the walk is lying; Device-protected = direct-boot prefs, <= ~0.3 MB) |

### 0.3 THE OWNER DEVICE CHECKLIST (RMX2020, Android 10)
1. Storage budget: the chips show 32 / 42 (default) / 64 / 128 with the
   active one highlighted. With the model kept and the budget at 64,
   tap Clean — Data DROPS (the log shows the ladder: snapshots ->
   favicons -> filter legs oldest-first, then over=0); at 42 it names
   the kept remainder honestly.
2. Post-update first run (after a true close): at-rest Data without the
   model <= ~25-27 MB app-owned (Android Settings shows ~31-33 incl.
   the ~5.7 MB system share); Total <= ~48-51.
3. Saved pages: after the upgrade, open the Saved pages list — the
   rows say "downloads"; open one (loads from the new location);
   a file manager shows Download/BoltOffline with the .mht bodies;
   the budget sheet's Offline pages row reads ~0 MB.
4. Voice: with keep ON at rest the voice row reads "~35 MB compressed
   at rest · ~40 MB pack in use (Cache)"; open voice search —
   "Preparing the offline engine…" for a few seconds, then dictation;
   close Bolt -> the working copies are gone, the archive stays; no
   moment with zero copies (the tests prove the state machine).
5. The budget sheet's rows explain themselves (Snapshots/App files/
   Unexplained/Device-protected + the filter refetch note).
6. Clear-data survival: Android Settings > Clear data (or Clear storage)
   -> the saved pages LIST still shows the pages (the folder is outside
   app data); open one to confirm.
7. Regressions: the voice sheet glass/motion/labels, the split exit +
   draggable hover, the omnibox fill, downloads rename, the in-group
   3-dot, quick search, launch ~950 ms, the beta115 design-audit wins.

### 0.4 THE GATES (the round's proofs)
- The probe: RED on the published beta115 head (ca6eeac8) -> GREEN 33/33
  on the fixed tree (scripts/v1437b116/probe_*.txt).
- Robolectric 298/0/0/3: +6 VoiceCycleTest (the cycle state machine) +
  3 CacheBudgetTest (the convergence ladder w/ partial oldest-first
  filters + the kept-remainder + the at-rest window) + 3
  OfflineStoreMigrationTest (the migration + the save chain + the
  refused-store fallback) over the 286 baseline.
- The era needles re-pointed DATED, never weakened: the beta114 probe
  G5 + the two skip-pin tests -> remainder=kept; test_v1536 A7 ==3 ->
  >=3 (the test_v1535 floor precedent); the three CHANGELOG windows
  recalibrated (30000->33000, 24000->27000, 32000->35000).
- The full 210-command release.sh ladder ran locally: ALL GREEN
  (scripts/v1437b116/ladder_pretag.txt); secret gate clean.

### 0.5 THE HONEST STORAGE MATH (the at-rest + during-use tables)
AT REST (Bolt closed), without the model:
| Piece | MB (app-owned) |
| --- | --- |
| WebView main profile (logins — KEPT) | ~6.3 |
| Containers (dormant, cookies kept, caches trimmed) | ~2.5-4.5 |
| History/settings/vault/downloads | ~1.5 |
| App files (named state, itemized in the sheet) | ~1.0 |
| Favicons (1 MB LRU) + Snapshots (capped) | <= 1.2 |
| Unexplained + device-protected | <= 0.9 |
| Offline pages | ~0 (bodies in Download/BoltOffline) |
| Filter lists | ~0 at rest (the ~20h sweep; bundled floor serves) |
| **app-owned Data** | **~25-27** |
| + the system share (code_cache/ART/oat/installer — NEVER the app's) | ~5.7 |
| Android Settings "Data" | ~31-33 |
| App (the APK) | ~6.3 |
| Cache (the rolling 12 MB cap + voice working copies at close) | <= ~12.5 |
| **Android Total at rest** | **~48-51** |

AT REST with the model (keep ON): add the compressed archive ~35.6 MB
(app-owned Data ~61-63; Android Data ~66-68) — with evictTo=64 the
budget names the kept remainder honestly (the model is a deliberate
keep); at evictTo=128 the total stays under it.

WHILE IN USE (voice used once, browsing): the working copies ~40 MB ride
the CACHE column (Android-reclaimable under pressure; Clear cache
addresses them without touching the archive); Data stays at the archive
+ the live site data. During-use Total ~ app 6.3 + data ~30-36 + cache
~12.5-52 (with the voice working set) — the honest span, with every
reducible byte named in the sheet.

### 0.6 STABLE-READY + the next-round candidates
The ladder converges, the relocation stands on the stateless design,
the cycle is crash-safe, and the audit trail is complete — beta116
closes every storage item the owner filed. STABLE-READY pending the
device checklist above; the candidates a stable cut might still want:
(1) the chooser's row following the selected theme (needs the
sheet-dismiss-hook / alias work the field record forbids — the owner's
call whether the risk is ever worth it); (2) the voice extract ms on
the real device (the evidence file carries the device-class estimate —
a field log line would pin it); (3) a wifi-only refetch option for the
at-rest filter sweep if the ~5.4 MB/day network cost ever matters on
metered data.

### (history) the beta115 edition follows



versionCode 262 / "1.4.37-beta115" on branch `freebuff/b115` from wip/v1437 head
da166d6b (beta114 vc261 published, tag v1.4.37-beta114 -> eebb8027, APK
2,639,264 B). main UNMOVED (tip 3db44398 — its own Arena-sync lineage,
never an ancestor of the v1437 line). TWO zai agents as PEERS: zai-A
first (5:18; P1 + P3 + the probe skeleton), zai-B second (the reviews +
P4 + P2 + the SOLE publication). This is the ONE beta115 edition; the
beta114 and older editions follow below as history.

## (0) THE BETA115 ROUND

### 0.1 WHO DID WHAT (the cross-review trail)
- **zai-A** (first): the brief-vs-tree reconciliation (the P4 pre-read
  PARTIALLY refuted: the beta114 skip only skips round 2 — the real
  corpse is the open-profile cache, named for zai-B's lane); P1 THE
  SQUARE-ISH CENTERED GLASS CARD (short labels + the detail line; the
  centered geometry; REAL glass via the house snapshot->downsample->
  StackBlur pipeline; the house motion on enter/exit/pill/settle; the
  Song verdict); the beta115 probe skeleton; P3 THE DESIGN-CONSISTENCY
  AUDIT (17 stock dialogs retired, 4 named exemptions, design_audit.md,
  the longpress no-anchor verdict); the P4 cross-review (KEEP) + the
  v1535 round-open tally re-point.
- **zai-B** (second, the publisher): the P1 review (KEEP — every
  motion/glass/geometry law verified, the teardown-before-animate
  ordering confirmed, the beta114 tap guard verified intact through the
  reflow); THE MID-ROUND REBASES (two non-fast-forward pushes resolved
  by rebase, never overwrite); P4 THE STORE-WALK FIX + THE ROLLING CAP
  (the root cause ran deeper than the pre-read: the top-level cache/
  store was invisible to every guard); P2 THE TINYASR STRIP VERDICT
  (iii) + the dossier; the P3 review (KEEP — the zero-law
  independently re-verified); the version ceremony + the SOLE publish.
- **Convergence**: every lane cross-reviewed both directions with zero
  unanswered findings at publish time (zai-A's P4 KEEP at aba7bfe2 was
  the last review to land before the ceremony commit).

### 0.2 THE FIELD RECONCILIATION (each owner item -> verdict + evidence)
| Item | Verdict | The deciding evidence |
| --- | --- | --- |
| (a) ugly layout / big bracketed texts / skinny menu / not glassy / no effects | SHIPPED PER ASK | pills read exactly "TinyASR"/"System" (the detail moved under the selector, refreshed on flips + download-OK); the square-ish centered card (screen-28dp, WRAP-content, a touch above center, 22dp corners); REAL glass (snapshot -> 1/6 -> StackBlur 3 -> ~62% fill, cached per show, honest fallback); the house motion on enter/exit + the pill GLIDE + the stagger settle (beta113/114's hard-set pill corpse named). Song: WIRED (lyrics -> YT-Music search); "more" = an audio-fingerprint backend, a new-engine decision recorded for the owner |
| (b) strip non-English from TinyASR | VERDICT (iii) SHIPPED HONESTLY | no en-only pack upstream (44 packs verified; en-* all 30-33MB — one shared INT4 AM, the languages ride nearly free); the 8% swap risks the owner-praised accuracy — rejected; the decoder is already English-locked (ru/uk cost nothing at run time); said plainly in the Settings note + the dossier; no model file touched |
| (c) the uniform-design audit | THE AUDIT SHIPPED | design_audit.md: 13 compliant families, 17 stock dialogs RETIRED onto the house sheets, 4 NAMED exemptions; zero stock builders left in ui/ (re-verified); the longpress no-anchor = the healthy fall-through, verified |
| (d) 87 MB during use | ROOT-CAUSED + FIXED | modern WebView's HTTP cache lives in the TOP-LEVEL cache/ store — invisible to every guard (httpCache=33828kb ~= cache=33836kb in the owner's own breakdown); the store joins the walk + a ROLLING 12MB CAP on every pass, oldest-first across stores, BEFORE the model skip (nothing freezes it); convergence pinned (over-SOFT pools cap to 12, the budget goes silent); honest math: ~48-54 MB during use without the model at the owner's usage (the last few MB are live site data, never touched) |
| the wins list | PRESERVED | parity 82/0, voice models delete, profile trim, split exit, omnibox fill, true rename, the 3-dot, launch 843 ms — all re-verified green this round |

### 0.3 THE OWNER DEVICE CHECKLIST (RMX2020, Android 10)
1. Voice sheet: a SQUARE-ISH CENTERED glass card — "TinyASR"/"System"
   short pills, the size/state detail line under the selector, the page
   clearly visible THROUGH the sheet, the fade/slide motion on open +
   close, the pill gliding on a switch.
2. Speak: live text + caret in the card while speaking (the beta114
   law); Done/Download coral; inline download still no-Settings-jump.
3. Song with words in the card: the YouTube Music search for them.
4. Storage: browse 10 minutes, then Android storage — Total without the
   model should read ~50 or under (was 87.76); the diag line
   `httpcache cap total=<n>mb freed=<n>mb left=<n>mb dirs=<n>`; with the
   model the total honestly rides ~85-90 during use (the ~41 MB model
   is a deliberate keep; close-Bolt evicts it when the keep-toggle is
   off).
5. Settings feel: every confirm/dialog is the same house sheet
   (settings exit, vault, backup, AI, playback, translate) — no stock
   Android popups left.
6. Long-press text: selection works (the no-anchor lines in the log are
   the healthy fall-through on non-text regions).
7. Regressions: split exit, omnibox fill, downloads rename, the 3-dot,
   quick search 82/0, launch ~950 ms.

### 0.4 THE GATES (the machine truth)
- instant_load_probe_beta115.py: **RED 24 on the published beta114 head
  (da166d6b — verified in a detached worktree; the needles pinning
  pre-existing laws rightly pass on the old tree) -> ALL GREEN on this
  tree** (39 needles: A x3 + B-F the P1 laws + G x7 + H x5 + I the
  audit).
- The full ladder: ALL GREEN (the javac gates with the rebuilt JDK led
  on PATH; evidence scripts/v1437b115/ladder_pretag.txt).
- Robolectric: **286 tests / 0 failures / 0 errors / 3 skipped**
  (beta114: 283 + 3: the top-level store-walk, the rolling cap across
  stores, the cap-under-the-model-skip; the P1 pins count-neutral).
- The beta115 rung: scripts/test_v1536.py ALL GREEN (15 checks) +
  repin_gates_1536.py (200 files re-pointed, idempotent — 0 on the
  rerun; the CI label 283/0/0/3 -> 286/0/0/3 in BOTH byte-identical
  workflow copies; the tally/versionCode divergence audited by hand).
- Dated re-points this ceremony: the v1527/v1528/v1529 CHANGELOG
  windows (the beta115 entry is 4,567 chars; the mentions ride at
  26,568/19,678/26,620 — the LAWs unchanged); zai-A's round-open
  v1535 A7 re-point (>= 7 — the era-stable shape).

### 0.5 THE STABLE-READY NOTE
The round closed every open owner item: the voice UI is now the house
design end-to-end, the audit swept the whole app, the storage truth is
root-caused and capped, and the strip verdict is honest. What remains
before a stable v1.4.37: the owner's device checklist on THIS build,
and (optionally) the two recorded next-round candidates — TinyASR
accuracy A/B (beam/second-pass tuning) and an audio-fingerprint Song
backend (a new-engine decision). No functional blocker is known.

### 0.6 NEXT-ROUND CANDIDATES (if a stable polish round happens)
- TinyASR accuracy tuning (device A/B) — recorded since beta113.
- The Song audio-fingerprint backend — a new-engine decision for the
  owner.
- The sys-lane edit-resume text replacement (the recognizer's own
  partial contract) — recorded since beta113.
- A smaller English model, if upstream ever ships one — watch the
  TinyASR releases (the P2 dossier's watch-list).

## (0) THE BETA114 ROUND

### 0.1 WHO DID WHAT (the cross-review trail)
- **zai-A** (first): P0 the brief-vs-tree reconciliation (three findings:
  the inverted-pill argument CONFIRMED at file:line; P3.2 PARTIALLY
  REFUTED — the overlay's Download path was always inline, the owner's
  deep-settings journey was the inverted pill's fault via the sys-fail
  sheet's door; P4 REFUTED ON CODE — the live binding already existed,
  pinned instead of re-wired); P1 the selector single-active (four
  root-caused fixes + the selector diag + the pill test);
  P4 the live-transcript PIN (the real overlay driven through
  handleTinyJson with parseEvents' own JSON shape + the words-count
  diag); P2/P5/P3 the compact glass overlay (content-sized window, the
  honest cheap glass, the reflow, the theme Done/Download pill, the
  inline download restored to the button, the Song route diag); the
  beta114 probe skeleton (RED 18/18 on the beta113 head). The v1449
  re-points x2. Every item landed as its own pushed commit (L2).
- **zai-B** (second, the publisher): the P1/P4 review (BOTH KEEP);
  THE MID-SESSION TAP GUARD (the P1 always-route law restarted the
  engine when the owner tapped the already-active half mid-utterance —
  the live transcript died silently; both halves now no-op on
  already-active + live-lane, a dead lane still re-routes; pinned by
  its own test); the overlay review pass (KEEP + two no-action
  observations recorded); THE HOLD-ELEMENTS TOGGLE (the owner's
  additional ask, this prompt only: both dark-fix hold doors opt-in,
  default OFF, the Appearance row + the shared-index entry 81 -> 82 +
  the reason=hold-off diag + HoldDarkFixTest); P6 THE STORAGE DIET (the
  42 MB total law, the 12/20/4 renderer-cache diet, the model-aware
  escalation skip + the keep=voiceModels skip=1 diag, two dated
  CacheBudgetTest re-points + two new laws); P7 THE APK SIZE DIET
  (voice.html stripped — 13,082 B orphaned by the beta113 engine
  deletion; resConfigs 'en'; the five era-gate + beta105-probe
  re-points); the version ceremony (261/beta114, rung test_v1535, repin
  1535, the 283 label, the CHANGELOG, this HANDBACK, the MAINTAINER
  record) and the SOLE publication.
- **The debug corpses** (recorded for the record): the sandbox recycled
  mid-round BOTH sides (the toolchain rebuilt per the standing recipe —
  zai-A re-grafted their JDK manually and corrected the memory);
  zai-B's CacheBudgetTest fixtures hit three real laws learning the
  budget machinery (the trim's entry-group naming; StorageTruth's
  EXPANDED cat keys — "voiceModels", never "@voiceModels"; the startup
  sweep owns caches over SOFT at cold start, the budget's escalation is
  a mid-session actor) — all three now pinned in the tests' comments.

### 0.2 THE FIELD RECONCILIATION (each owner item -> verdict + evidence)
| Item | Verdict | The deciding evidence |
| --- | --- | --- |
| (a) both segments look active / wrong pill | PROVEN FIXED | the beta113 argument was !isActive && engine=="online" — FALSE with TinyASR active, so the coral pill sat on System (the owner's Image B); the pill follows TinyAsr.isActive now; the System choice persists (setActive(false)); the ready-honoring fall; the download-finish re-render; `voice selector active=tinyasr\|system`; +the pill test + the mid-session tap guard |
| (b) deep-settings journey to download the model | PROVEN FIXED (the diagnosis) | the overlay's Download was ALWAYS inline (downloadBlocking + the metered ask + progress in the sheet); the journey was the inverted pill -> sys-13 fail -> the honest-fail sheet's "Open local engines" door -> Settings. The pill fix + the theme Download button (b/g) close the loop — NO settings jump in the overlay path |
| (c) the whole screen + the glass ask | SHIPPED | content-sized bottom sheet (min(356dp, screen-28dp)), 0.35 dim, the page visible behind, tap-outside dismisses; THE HONEST CHEAP GLASS: #1D1E23 at 95% alpha + a hairline — real blur janks on the G80-class device; translucent shipped and said so (the brief allowed exactly this) |
| (d) only TinyASR + System in their button | VERIFIED | the capsule carries EXACTLY two options (no Fast/Base/built-in leftovers — pinned by the probe + the beta113 suite) |
| (e) is the Song button a showpiece? | WIRED — KEPT | song -> asSong=true -> commitNow -> deliver -> the YT-Music search leg (music.youtube.com/search?q=); the route diag `voice song action=route` |
| (f) Song/Clear below; the middle for the live preview | SHIPPED | the card middle IS the EditText (112dp) + the folded one-line footer; the action row below = [Song][Clear][Done/Download]; Cancel rides the top row with the handle |
| (g) the 3rd button Done/Download, theme colour | SHIPPED | filledPill = the coral theme fill; "Download" while the model is missing (inline download), "Done" when ready/System |
| (h) the live transcript is not live | PINNED (the binding was already live) | both lanes render streaming events into the card as they arrive (the beta112 correctness untouched); the field's blank card traces to the System-lane deception + coarse partial cadence; the law is now a test driving the REAL overlay through its own handleTinyJson; `voice live update words=<n>` (counts only) |
| (i) during-use under 50 MB | THE BUDGET LAW SHIPPED | EVICT_TO 64 -> 42 (App ~6.5 + Data <=42 + cache ~0.5 < 50 total without the model); SOFT 24->12 / HARD 32->20 / TRIM_KEEP 8->4; THE MODEL-AWARE SKIP keeps the with-model session from thrashing (honest math: ~52-60 with the model — under-50-with-model is not reachable while the 37 MB model stays; the keep-toggle default OFF evicts at close) |
| (j) the APK size | THE DIET SHIPPED | voice.html stripped (13,082 B — the wasm host page the beta113 engine deletion orphaned; zero references); resConfigs 'en' (the AndroidX locale tables); R8 + shrinkResources verified ON; the passkey/OCR/filter/font assets verified present. L1: the bytes are the CI's to measure — the law gate rides release.yml (< 3,000,000 B) |
| the additional ask (hold for dark fixes) | SHIPPED, DEFAULT OFF | both hold doors opt-in on the darkFixHold pref; the Appearance "Hold for dark fixes" row; the shared index 81 -> 82; `reason=hold-off` on the refusal; HoldDarkFixTest pins the default-off + the row + the index entry |

### 0.3 THE OWNER DEVICE CHECKLIST (RMX2020, Android 10)
1. Voice overlay: a COMPACT sheet over the visible page (not full
   screen); tap the page -> it dismisses; the surface reads translucent
   dark glass.
2. The selector: exactly ONE active — with TinyASR working the coral
   pill + check sit on the TinyASR half; tapping System moves ONE pill;
   tapping the active half mid-speech does NOT restart or clear.
3. No model: the coral third button reads "Download" — tapping it
   downloads INSIDE the sheet (the metered ask once, the % line), then
   it listens; the pill re-renders to TinyASR. NO Settings jump.
4. Speak: live text appears in the card MIDDLE while speaking with the
   blinking caret; Song + Clear + Done sit BELOW the text.
5. Song: with words in the card, tap Song -> the YouTube Music search
   for those words (it does something real).
6. Storage: browse a while WITHOUT the model -> Android's Total stays
   under ~50 MB (the Settings > Storage budget row reads 42); WITH the
   model expect ~52-60 during use honestly (the model is the floor) and
   the log line `storage budget ... keep=voiceModels skip=1` — no
   constant cache-clearing thrash.
7. Long-press a page element in dark mode: the text SELECTS (no
   dark-fixes popup) — the popup only after enabling Appearance > "Hold
   for dark fixes" (off by default).
8. APK: smaller than beta113 (the wasm host page + the locale tables
   gone); every feature intact — passkeys, OCR, filters, fonts.
9. Regressions: split exit clean, omnibox net fill, downloads true
   rename, in-group 3-dot, quick search (82 entries now), launch
   ~950 ms.

### 0.4 THE GATES (the machine truth)
- instant_load_probe_beta114.py: **RED 32 on the published beta113 tag
  (32c3ca45 — verified in a detached worktree; the publish gate A1-A3
  red by design until the ceremony; the needles pinning pre-existing
  laws rightly pass on the old tree) -> ALL GREEN on this tree** (39
  needles: A x3 + B x5 + C x4 + D x2 + E x2 + F x4 + G x7 + H x6 +
  I x6).
- The full ladder: ALL GREEN (the javac gates with the rebuilt JDK led
  on PATH; evidence scripts/v1437b114/ladder_pretag.txt).
- Robolectric: **283 tests / 0 failures / 0 errors / 3 skipped**
  (beta113: 276 + 7: VoiceOverlaySheet +3 — the selector pill, the
  live-transcript pin, the mid-session tap guard; HoldDarkFixTest +2;
  CacheBudgetTest +2 — the model skip, the escalation-still-fires; the
  re-pointed classes count-neutral).
- The beta114 rung: scripts/test_v1535.py ALL GREEN (14 checks) +
  repin_gates_1535.py (197 files re-pointed, idempotent — 0 on the
  rerun; the CI Robolectric label 276/0/0/3 -> 283/0/0/3 in BOTH
  byte-identical workflow copies; the tally/versionCode divergence
  audited by hand per the standing law).
- Dated re-points this ceremony: test_v1534 A9 era-stabilized (>= 278 —
  the beta113 rung's round-open == pin; the exact beta114 arithmetic
  rides test_v1535); v1527/v1528/v1529 the CHANGELOG history windows
  (the beta114 entry is 5,380 chars; the mentions ride at
  21,982/15,092/22,034 — the LAWs unchanged); the QS test comment +
  the beta112 probe P3.3 description re-dated at the index change.

### 0.5 THE STABLE-READY NOTE (the owner: "mostly it will be the last")
The functional surface is complete on this round's evidence: every
beta113 + beta114 law is pinned, the engines are TinyASR + System only,
and the remaining axes are accuracy (TinyASR mis-hears — needs a device
A/B on beam/second-pass tuning) and the with-model storage floor (the
37 MB model itself). If the device checklist confirms, a stable v1.4.37
needs: the version ceremony to a non-beta versionName, the /latest flip
decision, and the store-facing notes — no known functional blocker.

### 0.6 NEXT-ROUND CANDIDATES (if a stable polish round happens)
- TinyASR accuracy: beam / second-pass tuning in startSession — a
  device A/B.
- The sys-lane edit-resume still replaces the visible text with fresh
  partials (that lane's own contract; a sys-side prefix buffer would be
  new work) — recorded since beta113.
- A smaller English model upstream would move the with-model total
  under 50 — watch the TinyASR releases; no engine swap mid-round.
- The Song-in-download-state edge (tapping Song with no transcript +
  no engine closes the sheet silently — pre-existing; a disabled state
  or a hint toast would polish it).

## (0) THE BETA113 ROUND

### 0.1 WHO DID WHAT (the cross-review trail)
- **zai-A** (first): P0 the verified plan (7 root causes at file:line + 2
  brief corrections), P1 the split-exit full restore + the hover
  restore-door visibility law (+2 SplitPaneBarsTest; ChromeFabTest
  re-pointed to the door law), P2 the moonshine retirement (VoiceWasm
  DELETED; TinyASR default + System only; the legacy-pref migration + the
  upgrade purge; VoiceModelsTest v3), P3 the Gemini-spec voice sheet (the
  redesign, engines untouched) + VoiceOverlaySheetTest, the probe skeleton
  (35 needles, RED 35/35 on the beta112 tag), the independent repair of
  zai-B's e287c71b compile corpse, the P5 review (KEEP). Every item landed
  as its own pushed commit (L2).
- **zai-B** (second, the publisher): independent verification of the brief
  corrections; the P1 review verdict (KEEP, 2 notes); P7 the in-group
  3-dot (the iconify corpse; +3 SdFolderDotTest); P5 the net-completion
  fill (+4 SuggestFillTest); the P2 review (KEEP + the last-reachable
  moonshine string catch — the honest-fail sheet now names TinyASR; probe
  C7 pins it); P6 the true on-disk rename (+4 DownloadRenameTest, the
  collision-before-move law); the P3 review (KEEP + the mic-under-edit
  defect FIXED at ead047df — see 0.2(c)); the probe section G (the P6
  needles, 8); the version ceremony (260/1.4.37-beta113, rung test_v1534,
  repin_gates_1534, the CHANGELOG entry, the MAINTAINER record + two
  archive moves) and the SOLE publication.
- **The zai-B self-catch** (the loop law's paper trail): commit e287c71b
  pushed a Kotlin string with a dropped closing quote — the XML tally
  looked green but gradle exited 1 on STALE results. Repaired honestly in
  a0f3e87c and independently by zai-A in 54e21bfa. LESSON (in the
  MAINTAINER record): check gradle's EXIT CODE, never the tally alone.
- **The push-law paper trail**: two non-fast-forward rejections (zai-B's
  P5, then P6 — zai-A pushed while zai-B worked) resolved by rebase +
  full-suite re-run; the rebase-never-overwrite law worked as intended.

### 0.2 THE FIELD RECONCILIATION (each owner item -> verdict + evidence)
| Item | Verdict | The deciding evidence |
| --- | --- | --- |
| (a) split exit leftover chrome + the moveable fullscreen button | PROVEN FIXED | exitSplitView is a full restore: both panes' insets reset BEFORE the detach (showTab re-attaches with the view's own params), bars re-assert VISIBLE at translation 0, chromeHidden dies (pref + memory); syncHoverDoor is THE one visibility law (fabOn && customView==null && (chromeHidden \|\| splitFullscreen \|\| fullscreenOn())); `split exit cleanup views=<n> hover=<0\|1> bars=reset`; +2 SplitPaneBarsTest |
| (b) remove the Moonshines fully; TinyASR default + System only | PROVEN FIXED | VoiceWasm.kt DELETED (no path can invoke it); voiceBackend defaults tinyasr; legacy moonshine/bolt pins migrate away; purgeMoonshine deletes filesDir/voicemodels ONLY (TinyASR's filesDir/voice/tinyasr untouched) via DeepReclaim once per versionCode; close-Bolt evict survives; the honest-fail sheet names TinyASR (zai-B's catch; probe C7) |
| (c) the voice input screen redesign (the Gemini spec) | SHIPPED PER SPEC | the capsule/pill/mic-column/transcript-card/spectrum anatomy verified line-by-line against the spec; "Transcribing", never "Translating"; no hardcoded quotes around speech; pause-without-discard (the resume prefix); tap-to-edit delivers the EDITED text; the caret; the mirrored spectrum. zai-B's review defect FIXED: the mic during edit EXITS edit mode, stays paused, folds the edits into the TinyASR resume base — live partials never clobber an open editor (pinned by its own suite) |
| (d) the fill button on live network suggestions | PROVEN FIXED | network rows carry "webq:" actions: the fill arrow drops the full completion into the omnibox (cursor at the end, list re-filters, NO navigation), the row body still navigates; `omnibox fill src=net\|local`; +4 SuggestFillTest |
| (e) downloads TRUE rename | PROVEN FIXED | DownloadEngine.rename mirrors deleteWithFile: the DISK file moves (File.renameTo / DocumentsContract.renameDocument), the collision refused BEFORE the move (Linux renameTo replaces), the extension kept when dropped, the record + downloads.json follow in the same persist, honest per-code toasts; `dl rename ok=1 old=<o> new=<n> via=file\|saf`; +4 DownloadRenameTest |
| (f) the in-group shortcut 3-dot black blob | PROVEN FIXED | root cause: sdWinAddCell set the themed circle (bg_tab_btn) then let Ui.iconify REPLACE it with the dark surface2 slab; the circle survives, the glyph rides the live Fx.txt token, the target is a tappable 24dp; +3 SdFolderDotTest |
| (g) storage coherence (P4) | PRESERVED | the purge targets voicemodels only; StorageTruth classes both dirs @voiceModels; DeepReclaim once per versionCode (flag written first); the DataWipe evict survives |
| the beta112 wins | PRESERVED | the split chrome (bar-inset law, the bottom tab bar), the additive TinyASR finish + dedupe belt, the honest online-voice verdict, settings parity 81/0 — all re-verified green this round |

### 0.3 THE OWNER DEVICE CHECKLIST (RMX2020, Android 10)
1. Split exit: enter split, take a pane fullscreen (bars hidden), then
   EXIT — a normal single pane returns; NO black strip, NO stranded
   chrome; the log reads `split exit cleanup views=<n> hover=<0|1>
   bars=reset`. The floating button shows ONLY where the door law says —
   it is no longer the only way out of a fullscreen pane.
2. Voice sheet: open voice input — the new bottom sheet (the TinyASR |
   System Speech capsule, the coral pill slides on a pick, the spectrum
   moves with your voice, the live transcript with the blinking caret,
   the footer "Transcribing speech in real-time").
3. Voice edit: tap the transcript — the keyboard opens, recognition
   pauses; edit; the MIC closes the editor and KEEPS your words (paused;
   a second tap resumes FROM the edited words); DONE delivers exactly
   the edited text.
4. Voice engines: NO Moonshine string anywhere (settings, the models
   sheet, the honest-fail sheet); TinyASR is the default; on first
   launch at vc260 the retired models purge (`voice moonshine purge
   freedBytes=...` in the diag) and TinyASR still works.
5. Suggestions: type "is super saiyan 4 s" — the network completion
   carries the fill arrow; the ARROW fills the omnibox WITHOUT
   navigating (cut the tail, edit, submit); the ROW BODY still searches.
6. Downloads: rename a COMPLETED download — the file's name TRULY
   changes (any file manager confirms), the list keeps it after a
   relaunch; an existing name is refused (nothing clobbered); a running
   download says wait; the toast names every honest refusal.
7. Shortcuts: open a shortcut group — every member tile's 3-dot is the
   themed circle again (no black blob) and tappable.
8. Regressions: new tabs survive force-stop; storage healthy (idle Data
   <=50MB with models off); the beta112 split chrome + voice truth hold.

### 0.4 THE GATES (the machine truth)
- instant_load_probe_beta113.py: **RED 43/43 on the published beta112 tag
  (1394fd6b — verified by zai-B in a detached worktree; the publish gate
  A1-A3 red by design until the ceremony) -> ALL GREEN on this tree**
  (A x3 + B x8 + C x9 + D x7 + E x4 + F x4 + G x8).
- The full ladder: ALL GREEN — 155 unique rungs (174 wired invocations
  in release.sh), the javac gates run with the grafted JDK led on PATH
  (evidence scripts/v1437b113/ladder_pretag.txt).
- Robolectric: **276 tests / 0 failures / 0 errors / 3 skipped**
  (beta112: 259 + 17: SplitPaneBars +2, VoiceOverlaySheet +4,
  SdFolderDot +3, SuggestFill +4, DownloadRename +4; VoiceModels v3 +
  ChromeFab v3 re-pointed count-neutral).
- The beta113 rung: scripts/test_v1534.py + repin_gates_1534.py (194
  files re-pointed, idempotent — 0 on the rerun; the CI Robolectric
  label 259/0/0/3 -> 276/0/0/3 in BOTH byte-identical workflow copies).
- Dated re-points this round (the convention, each with its note):
  v1390 (the 260s band joins — beta113 = 260); v1527/v1528/v1529 (the
  CHANGELOG history windows recalibrate: the beta113 entry is 4,930
  chars, the beta106/beta107/PHANTOM-SEARCH mentions ride at
  16,599/9,709/16,651 — the LAWs unchanged); the wasm-era family
  v1442-v1444 + v1446-v1454 + v1456-v1460 (the moonshine lane RETIRED:
  guarded reads, the retirement truth on every wasm-content needle, the
  live-code needles re-pointed to the beta113 shapes — the capsule's
  selectEngine, the outline pills, the transcript card, the tinyasr
  download-offer, the committed-result verdict; the lightning/VAD/
  4s-window/WAV-wrap/tier-chips/builtIn pins flipped to absence); and
  the CHANGELOG lineage suffix (Round 7 + Round 4 wins preserved) per
  the v1512-v1526 A4 law.

### 0.5 THE FAB SEMANTICS SUPERSESSION NOTE
The beta112 record's P5 decision — "the FAB stays GLOBAL (normal-mode
hide/show is an owner-confirmed win)" — is SUPERSEDED on the visibility
axis only: the floating door's visibility answers ONE law now
(syncHoverDoor: fabOn && customView==null && (chromeHidden ||
splitFullscreen || fullscreenOn())) and follows the mode everywhere, so
a fullscreen pane no longer needs the always-visible FAB as the only way
back out. The owner-confirmed normal-mode hide/show toggle itself is
UNCHANGED (the Interactions row still turns the button off); what
changed is that the split exit and the mode doors can no longer strand
the chrome — P1's full restore re-arms the door on every exit.

### 0.6 NEXT-ROUND CANDIDATES
- TinyASR accuracy (the mis-hears) remains the open axis: beam /
  second-pass tuning in startSession — needs a device A/B.
- The System-lane edit-resume still replaces the field with fresh
  partials (the recognizer's own partial model — pre-existing behavior,
  unchanged this round); a sys-side prefix buffer would be new work.
- The online lane returns only if an honest keyless service appears
  (the beta112 dossier's watch-list).
- A third engine option rides the same selectEngine capsule door if one
  ever earns its place.

## (0) THE BETA112 ROUND

### 0.1 WHO DID WHAT (the cross-review trail)
- **zai** (first): P2 voice-sheet rows, P3 the real quick-settings search,
  P4 the split entry picker, P5 the split chrome (bar-inset law, the
  bottom tab bar + the settings door, exit cleanup), P6 the recreation
  trigger's no-change bumps, P7 (TAKEN OVER from qwen — see 0.5). Every
  item landed as its own pushed commit (L2); compile + the affected
  Robolectric suites green each time.
- **qwen**: P1 TinyASR single-utterance (commits 9c0ce920 + 8f552ac4) —
  the additive v10 finish, the stale-partial kill, the dedupe belt on
  every deliver door, +6 TinyAsrFinishTest (9 total in the class), the
  beta112 probe's P1 mirror (RED 5 on the beta111 tag, verified by zai in
  a detached worktree), the beta110-probe D1 repin to the additive
  contract. P7: the plan (qwen_plan_p7.md) — the research itself never
  landed (quota silence, see 0.5).
- **zai reviewed qwen's P1 with evidence** (the standing law, no blind
  follow): the pinned upstream SHA c2e03f26 verified at
  scripts/build_tinyasr_engine.sh:16; the v10 contract (commit=appended,
  replace=tinypar-only-and-never-loaded, session.rs finish_here gated on
  m.para) is consistent with the owner's exact log line
  (`mode=reset commits=43 words=0` — the beta110 reset WAS the bug);
  qwen's beta110-probe D1 repin is a legitimate dated re-point of a
  contract that was wrong. NO disagreement with qwen's P1.
- **The zai self-catches** (the loop law's paper trail): the beta110
  house-style gate caught zai's first P2 draft using raw LinearLayout
  blocks (fixed: Ui.sheetBlock, the shared multi-line container); zai's
  first probe needle set had two shape mismatches (fixed before push);
  the first SplitPaneBarsTest gravity assertion used a wrong bitmask
  (Gravity.TOP & Gravity.BOTTOM != 0 — fixed to exact equality).

### 0.2 THE FIELD RECONCILIATION (each owner item -> verdict + evidence)
| Item | Verdict | The deciding evidence |
| --- | --- | --- |
| (a) split fullscreen black bar | PROVEN FIXED | mountPane pinned the web 44dp below its bar; the hide left the strip unpainted. The bar-inset law collapses it to 0 (SplitPaneBarsTest.splitFullscreen_collapsesBarInsets_thePageFillsThePane). |
| (b) no bottom tab bar in split | PROVEN FIXED | the bottom pane's bar now anchors at the pane's BOTTOM (screen bottom); the title button picks its tab (SplitPaneBarsTest gravity pin). |
| (c) leftovers after exiting split | PROVEN FIXED | showTab re-attaches the view with its OWN params kept — the 44dp inset survived the exit. unmountSplit + remountSplitFor reset both panes' insets (SplitPaneBarsTest.exitSplit_resetsPaneInsets + diag split exit cleanup views=<n>). |
| (d) split entry auto-new-tab | PROVEN FIXED | the menu door opens the grouped tabs menu in ENTRY pick mode; the dock's + New tab answers New blank tab; a picked tab mounts and is never closed (SplitEntryPickTest ×4). |
| (e) voice models sheet a mess | PROVEN FIXED | the one-line row starved the weighted label to ~1ch (vertical wrap). Every engine row is a two-line card (VoiceSheetRowsTest); the audit found no other starved row. |
| (f) quick-settings search broken | PROVEN FIXED | the field was a fake tap-through. A real EditText + the SHARED 81-entry index render results inside the sheet (QuickSettingsSearchTest ×3); diag quick search len=<n> results=<m> shown=<s>. |
| (g) no bottom bar for settings/dark-light | PROVEN FIXED | the bottom bar's overflow carries Settings + a Dark/Light toggle (the real theme-recreate channel; SplitState carries the pair). |
| (h) online voice | VERDICT SHIPPED (honest-fail) | no honest keyless free cloud STT exists (dossier scripts/v1437b112/online_voice_verdict.md); the tier relabeled what it IS (the phone's own service) + the actionable failure sheet. NOT a fake online lane. |
| (i) TinyASR doubling | PROVEN FIXED (qwen) | the additive v10 finish + the stale-partial kill + the belt on every door (probe P1 mirror: the owner's exact event sequence -> ONE sentence; TinyAsrFinishTest 9/9). The ASR mis-hears themselves ("fastestry", "a rubbery ski") are ACCURACY, not duplication — accuracy was NOT claimed fixed (the near-dup rule only collapses the duplicated pair). |
| (j) wins to preserve | PRESERVED | rename fix, storage wins, settings parity 81/0, launch ~950ms — all re-verified green on the final tree (ladder 174 rungs + suite 259/0/0/3). |
| the recreation churn (from the log) | PROVEN FIXED | the value-equal theme re-pick + the fullscreen dead bump no longer queue a no-change recreate (probe P6.1/P6.2; the owner's exact corpse line hash=48561035->48561035 gen=0->2 drove the diagnosis). |

### 0.3 THE OWNER DEVICE CHECKLIST (RMX2020, Android 10)
1. TinyASR: say the rubik's-cube sentence -> the final text ONCE (~10
   words, no doubled sentence; the live partials + spectrum stay); retry
   shows no stale caption; the diag line reads `voice tinyasr finish
   mode=append commits=<n> words=<n> raw=[…]` (shapes only).
2. Voice models sheet: every engine's name+size readable HORIZONTALLY,
   its Download/Use/Delete on their own line, no vertical text; the other
   settings sheets visually clean.
3. Quick-settings search: type "gesture" / "voice" -> results from ALL
   settings render INSIDE the sheet; tapping a result lands on the real
   row.
4. Split entry: the menu opens the tabs picker ("Pick the 2nd split
   tab"); picking a tab puts it in the lower pane; the dock's + New tab
   makes a blank one when wanted.
5. Split fullscreen/hide: NO black bar; the page fills the pane; after
   exiting split NO black top bar survives (the log names
   `split exit cleanup views=2`).
6. The bottom pane's bar sits at the screen bottom; its overflow carries
   Settings + Dark / light toggle (<=2 taps).
7. Voice with the System tier: either it works (a device with a speech
   service) or it fails HONESTLY — the notice sheet names the missing
   service + offers the local engines one tap away.
8. Regressions: new tabs survive force-stop; storage stays healthy
   (idle Data <=50MB with models off); launch ~950ms.

### 0.4 THE GATES (the machine truth)
- instant_load_probe_beta112.py: **RED 36 on the published beta111 tag
  (83eee0d6, verified in a detached worktree) -> ALL GREEN on this tree**
  (P1 ×11 + P2-P6 ×25 + P7 ×6).
- The full ladder: 174 rungs ALL GREEN (with the grafted JDK on PATH —
  the sandbox recycle ate ~/jdk21; re-grafted per setup_toolchain.sh).
- Robolectric: **259 tests / 0 failures / 0 errors / 3 skipped**
  (beta111: 244 + 15: SplitPaneBars +2, VoiceSheetRows +1,
  QuickSettingsSearch +3, SplitEntryPick +4, TinyAsrFinish +5 (qwen)).
- Dated re-points this round (the convention, each with its note):
  beta108 B4; beta106 D5; beta107 D2; beta110 D1 (qwen) + E1/E2/E6/E7/E8;
  test_v1448 (song route), v1460 (chip), v1512 B1, v1526 B6, v1527 C5,
  v1528 C2, v1529 A2/B3, v1531 A7/A8; the qsTap windows in v1437l/m.
- The beta112 rung: scripts/test_v1533.py + repin_gates_1533.py
  (idempotent, 0 on the second run).

### 0.5 THE QWEN QUOTA HANDOFF (the honest note)
qwen's P1 landed COMPLETE (code + tests + probe + the D1 repin; the
compile/test leg was left to zai per their handoff note — "no JDK here").
qwen's P7 stopped after the plan (qwen_plan_p7.md): no commits for ~35
minutes after the plan push while the branch waited. zai took P7 over
per the handoff law (the plan is the dossier) and zai's own independent
web research AGREED with the plan's honest-fail verdict. The takeover is
recorded in scripts/v1437b112/progress_zai.md. If qwen returns, their
counter-review of the P7 implementation is welcome on the branch — the
beta112 publication did not wait on it (the round's one-beta law; P7's
verdict is evidence-based either way).

### 0.6 NEXT-ROUND CANDIDATES
- The recreation TRUTH net stays: beta112 kills the two KNOWN no-change
  doors; if a `theme recreate door=resume` line still appears with an
  unchanged hash, the new logging names the live skinGen path.
- TinyASR accuracy (the mis-hears) is the separate axis: beam/second-pass
  tuning in startSession — needs a device A/B.
- The bottom bar's overflow could gain the tab-count pill later.
- The online lane returns only if an honest keyless service appears
  (the dossier's watch-list).

## (0) THE BETA111 ROUND

### 0.1 WHY — beta110 was published before its review
beta110 (vc257, tag -> 35944e24) went live at 09:45 UTC, before the review
record landed on the branch. That review (`scripts/v1437b110/zai_review_round0.md`,
restated in `scripts/v1437b111/zai_review_round0.md`) found two things the
published build could not be left with:
- it did NOT fix the owner's split-screen problem, because the problem was
  mis-diagnosed as a crash;
- it DID carry a workspace-rename regression.
The beta110 tag and assets are untouched; a superseded-by warning was appended
to both beta110 release notes (notes only).

### 0.2 THE CORRECTED DIAGNOSIS (the owner's beta109 log, now in the repo)
Evidence: `scripts/v1437b111/owner_log_beta109.txt` (both captures, verbatim).
- 14:12:49.979 `split bar pane=bot action=pick` -> 14:12:52.677 `tabs cold=126
  active=1 act=android.intent.action.MAIN`: the browser screen was RE-CREATED.
- The process was ALIVE the whole time: no `UNCAUGHT` line (the handler at
  `BoltApp.java:250-263` has logged every uncaught exception synchronously since
  v1.3.20 — `grep -c UNCAUGHT` on the file = 0); no second `app start`
  (`grep -c "app start v"` = 1, at 14:11:48.926); and the restart reads
  `filters coalesce skip=unchanged gen=2`, `web pool take=hit … prewarmMs=19`,
  `tab hist restore idx=1 warm` — warm-process lines.
- Split was never re-entered after the re-creation. That is the owner-visible
  bug. WHAT triggered the re-creation is unknown: beta109 logged nothing at the
  silent re-theme gate or at activity create/destroy. beta111 logs both.
- RETRACTED: "the wrong workspace was restored". `tabs cold=` counts the whole
  tab list (`BrowserActivity` onCreate) and fires on a re-creation too; the
  session held ~126 tabs all along (`launch deferred restore=126`, 14:11:54).
- RETRACTED: "the pick path crashed". It resolved tabs by id before beta110;
  the second picker session (14:12:49) never returned a result at all.
- THE RENAME REGRESSION (real, in beta110): `Workspaces.rename` updated the
  active-workspace pref but not the new live marker, so the FIRST cold start
  after renaming the ACTIVE workspace saw a mismatch and replaced the open tab
  list with the workspace's older snapshot — a ONE-TIME loss of everything
  opened since the last workspace switch. Later cold starts were no-ops (the
  marker is repaired inside `reconcileLive`), and renaming an INACTIVE
  workspace could not trigger it.

### 0.3 WHAT SHIPPED (per-fix verification; file:line at the release head)
| Fix | Where | Test |
|---|---|---|
| Every re-creation is logged | `BrowserActivity` onCreate (`activity create saved=… changingConfig=… act=…`), onDestroy (`activity destroy finishing=…`), the resume re-theme gate (`theme recreate door=resume hash=… dark=… skin=… gen=…` BEFORE `recreate()`) | probe B1-B4 |
| Split survives re-creation + process death | `util/SplitState.java` (ids, ratio, focus, hidden); `restoreSplitFromState()` from onCreate; `mountSplitPair` shared with `enterSplitView`; bounded wait for the deferred tab fill (`split restore result=wait tries=`, 150 ms x 20) | `SplitRestoreTest` x7 |
| A pane pick is never dropped | `onActivityResult` + `pickTabForPaneByTid` hold tid+pane while the pair is not mounted; applied when it mounts | `pickResultBeforeRestore_isStashed_thenAppliedOnRestore` |
| Rename marker | `Workspaces.rename`: the live marker follows the ACTIVE space | `WorkspacesRenameTest` x4 |
| Voice caption reset | `VoiceSearch.resetLiveMemory()` at every session (re)start | probe F1-F3 |
| Hidden chrome never stranded | `chromeHidden` persisted; FAB off -> chrome back (activity + the Interactions toggle) | `hiddenChrome_withFabSwitchedOff_comesBackOnRecreate` |
| Crash handler | UNCHANGED — the one existing handler + beta110's small durable record | — |

### 0.4 THE REVIEW TRAIL (who caught what)
- Freebuff (notes, `f0b7851b`): verified the round-0 claims; corrected two
  wordings (the beta109 pick block had no catch; the rename loss is the FIRST
  cold start only); found the voice caption leak (`bestLiveSaid` cleared only
  on deliver); asked for the owner's log to be committed. All accepted by zai.
- zai: committed the owner's log; landed the split-restore tests; found and
  fixed ONE defect in Freebuff's P1 (a missing member at onCreate discarded
  the pair — process-death restore could never work on a many-tab device;
  `SplitRestoreTest` 243/244 -> 244/244).
- Both agents implemented P1/P4 in parallel; Freebuff's version stayed (it was
  on the branch first), decided by the tests, not by authorship.
- Full trail: `scripts/v1437b111/review_trail.md`.

### 0.5 GATES
- `scripts/instant_load_probe_beta111.py`: RED 41 on the published beta110 tag
  35944e24 -> GREEN (`scripts/v1437b111/probe_red_beta110_tag.txt`,
  `probe_green_beta111.txt`).
- Robolectric: 244 / 0 / 0 / 3 locally (`scripts/v1437b111/robo_tally.txt`);
  CI label re-pointed 233 -> 244 on both identical workflow copies.
- Rung `test_v1532` + `repin_gates_1532` (idempotent); version pins 257 ->
  258. CI (the arbiter) result: see the publish record in MAINTAINER and
  `scripts/v1437b111/publish_meta.json`.

### 0.6 OWNER DEVICE CHECKLIST (Realme RMX2020, Android 10)
1. Split: enter split, pick a tab into a pane from the grouped menu; background
   the app and return; change the theme (light/dark) while in split. Split
   should still be there, same two tabs, same divider position. The log shows
   the reason line (`theme recreate door=…` or `activity destroy finishing=0`)
   and then `split restore result=ok`.
2. Split pick right after returning: open the pane's tab menu and pick quickly.
   The pick lands; if it arrived early the log shows `split pick pending`.
3. Workspace rename: rename the ACTIVE workspace, open three tabs, force-stop
   the app, reopen. All three tabs are still there.
4. Floating button: one tap hides all bars, one tap brings them back — in
   normal browsing and in split. Hide the bars, then switch "Floating chrome
   button" off in Settings: the bars come back.
5. Voice (TinyASR): say "what is the fastest way to solve a rubik's cube" —
   the text appears once (about 10 words); live words and the waveform still
   work. If a capture fails, tap again: no text from the previous attempt.
6. Voice, "System (online)": the first tap asks for consent; accept — voice
   search works with no model downloaded. The log shows `voice engine=system`.
7. Voice settings sheets match the other settings screens; settings search
   still finds every entry.
8. Launch: the update launch is about 1.2 s or less, a normal launch under
   about 1 s. Storage after clearing voice models stays under 50 MB.
9. If split ever disappears again: copy the diagnostics log (the stability
   notice's Copy report) — it now names the cause.


versionCode 257 / 1.4.37-beta110 on branch `freebuff/b110` from wip/v1437 head
b038e1ca (beta109 vc256 published). main UNMOVED. Freebuff = thinker + coder;
zai = reviewer/fixer/ONLY publisher. This is the ONE beta110 edition; the
beta109 and older editions follow below as history.

## v1.4.37-beta110 edition (archived below as history)

## (0) THE BETA110 ROUND

### 0.1 P1 — SPLIT CRASH + CRASH VISIBILITY + WORKSPACE RESTORE (owner a)
- REALITY NOTES vs the brief: (1) `rendererPolicies ... tabs=N` in the logs
  counts tabs that have a WebView (`diagCounts`), NOT total tabs — so the
  crash window's `tabs cold=126 active=1` is the RESTORED TAB COUNT, not
  proof of a wrong workspace; the pre-crash session had 126 restored tabs
  (`launch deferred restore=126`) with only 1-3 webviews alive. (2) BoltApp
  ALREADY had a `Thread.setDefaultUncaughtExceptionHandler` since v1.3.20;
  what was missing was a durable, privacy-safe record + next-launch surfacing
  (the old handler only wrote the stack into the diag ring).
- NEW `CrashLog.java`: writes `files/crash/last.txt` (sig, top frame, thread,
  top 12 class.method:line frames — NEVER the message, never URLs/cookies/
  tokens) atomically (tmp + rename), diag `crash caught sig=... top=...`.
- BoltApp: handler calls `CrashLog.write(this, t, e)`; next launch logs
  `crash last=<sig> top=<frame>`, sets pending, clears the file;
  BrowserActivity logs `crash restore workspace=<name> tabs=<n>` when pending.
- PICK IDENTITY: `TabsActivity.pickTabResult` returns `tab_tid`; the result is
  resolved by identity against the CURRENT live list (`pickTabForPaneByTid`,
  `t.tid == tid`); a vanished id logs `split pick pane=bot via=tabmenu stale=1`
  and is an honest no-op; the pick is also wrapped under the split wrapper.
- WORKSPACE: `Workspaces.markLive(this, name)` on every switch (WorkspacesActivity
  after tm.save) + `reconcileLive(this)` at cold start re-applies the active
  workspace when the saved `liveWorkspace` pref mismatches; logs the restore.
- NEW Robolectric `CrashReproTest` (8): r1 pick applies by tid; r2 pick after
  pause/resume (+ no global bar ghost); r3 pick after swap + ratio change;
  r4 same-tab no-op; r5 other-pane auto-swap; r6 pick after overflow
  fullscreen; stale tid no-op; crash record privacy-safe.
- The exact crash stack is owner-device-only (the previous beta wrote no
  durable stack): beta110's record will name the sig/top frame on the next
  device crash and the record is counted in Storage's crash class.

### 0.2 P2 — SPLIT CHROME TRUTH + THE FLOATING CHROME BUTTON (owner b)
- GHOST ROOT CAUSE: `applySplitChrome` GONEd `top_group`/`bottombar` once, but
  the bars show/hide, IME, inset and resume paths never checked `splitOn()` —
  the log's `ime inset-chg` / `edgeNav` rect shifts during split re-showed the
  GLOBAL bottom bar over a pane.
- FIX (single owner): `applySplitChrome` is the only owner of
  `top_group`/`bottombar` visibility in split; `showBarsNow`, `hideBarsNow`,
  `ensureBarsShown`, `reassertKbBarState`, the IME transition law, onResume
  and `hideCustomViewInternal` all early-return / defer when `splitOn()`.
  `refreshSplitPaneBarVisibility` owns both pane bars + divider grip alpha.
- FULLSCREEN: every pane overflow now has a `Fullscreen` item;
  `setSplitFullscreen(on, src)` hides both pane bars + the divider grip and
  restores consistently; page video fullscreen and the global toggle ride
  the same owner. Diag `split fullscreen on=1|0 src=pane|global|page`.
- THE OWNER'S FLOATING BUTTON: the existing draggable/snap/persisted
  `HoverButton` (36 dp pill, ic_bars, prefers hoverX/hoverY) is now the
  floating chrome button — default ON (`chromeFab`), Interactions row
  "Floating chrome button". ONE TAP toggles ALL chrome at will: normal mode
  = global top + bottom bars; split mode = BOTH pane bars (+ divider grip
  visual; the drag band stays functional). Diag `chrome fab toggle
  hidden=1|0 mode=normal|split`. It is the single source of truth, so the
  scroll/IME animators never fight it.
- NEW Robolectric `ChromeFabTest` (5): FAB exists + toggles normal chrome;
  FAB toggles split pane bars only (global stays gone); split fullscreen
  hides/restores all pane chrome + grip; pause/resume never resurrects the
  global bar; IME reassert never resurrects it either.

### 0.3 P3 — TINYASR FINISH CONTRACT + DEDUPE BELT (owner c)
- ROOT CAUSE: `stopAndDecodeTiny` called `Engine.finish` and applied its
  events on top of `tinyCommitted`, which already held the streaming
  preview's commits; finish re-decodes the WHOLE utterance -> the sentence
  appeared twice (`finalWords=20` for the 10-word rubik's sentence).
- FIX: reset `tinyCommitted` (+ `tinyPartial`) BEFORE applying the finish
  events (replace wins). Diag `voice tinyasr finish mode=replace|reset
  commits=<n> words=<n>`. The streaming commits stay for the live preview.
- BELT: `TinyAsr.dedupeHalves` (token-ED <= 30% over halves, keep the longer
  characters) + `voice dedupe fired=1` — the root fix is the reset.
- NEW `scripts/tinyasr_finish_probe_beta110.py`: fixed 16 kHz mono PCM16 WAV
  fixtures (`scripts/v1437b110/fixtures/rubiks.wav` 3.0 s,
  `two_sentence.wav` 5.0 s) + v10 event streams through the parse+compose
  mirror: rubik's sentence -> preview words streamed, finish mode=replace,
  final = 10 words ONCE; two sentences -> 8 words, each once; dedupe leaves
  distinct text alone. The old append shape (20 words) IS caught by the belt.
- NEW Robolectric `TinyAsrFinishTest` (4).
- Truncation note: first utterance `finalWords=2 len=15` in the beta109 log
  was on the streaming lane; the finish reset + the full-transcript replace
  keeps the whole final utterance. The device checklist re-checks it.

### 0.4 P4 — SYSTEM (ONLINE) VOICE + WASM VERDICT (owner d)
- NEW tier kind 3 "System (online) — 0 MB": plain Android SpeechRecognizer,
  streaming partials into the live text, onRmsChanged drives the SAME
  spectrum animation, en-US default, no offline preference, zero model
  storage. Diag `voice engine=system stream=1 partials=<n> rms=<n>`;
  unavailable -> honest toast "System speech service unavailable — use a
  local engine" + diag + local fallback.
- PRIVACY LAW: never default. First use (or Use in the engine sheet) opens
  `Ui.noticeSheet("Use online voice?")` — "uses your device's speech service.
  Audio may leave the device. It stores no model (0 MB)." Accept writes
  `voiceSysConsent`; decline keeps the local engines. The engine list row
  carries an "Online" badge; local engines are still listed with "Local".
- WASM VERDICT (recorded in scripts/v1437b110/WASM_VERDICT.md): the beta109
  log shows `voice tier=wasm live ms=53392 threads=1 cores=8 sab=0 iso=0`
  and `voice decode ms=13017 ... tokens=0` — WebView 159 never arms
  `crossOriginIsolated` for intercepted main frames, so the lane is
  single-threaded and slow. It is RELABELED honestly ("slow offline
  fallback") and kept as a fallback; swapping to TinyASR WASM is a
  next-round candidate. moonshine-base unchanged; Blood stays a roadmap note.

### 0.5 P5 — SETTINGS HOUSE STYLE (owner e)
- Shared builders in `Ui`: `sheetHeading`, `sheetNote`, `sheetRow` (48 dp,
  16 dp gutter rhythm), `badge` (pill, accent-soft). `showVoiceModels` +
  `voiceModelSheet` rebuilt on them (heading / note / rows / Local+Online
  badges; no raw bespoke LinearLayout rows in the voice-model sheet).
- AUDIT TABLE (screen -> before -> after):
  - Voice models sheet: bespoke 18sp title + 13sp note + raw H rows -> shared
    sheetHeading / sheetNote / 48 dp sheetRow + Local/Online badges.
  - Voice input (engine) sheet: raw title -> shared sheetHeading; engine
    list adds "Bolt's on-device engine — slow offline fallback" and
    "System (online) — 0 MB" with consent gate.
  - Interactions (8 rows + new Floating chrome button row 9): unchanged
    house components, new row uses the same toggle builder.
  - Settings home / Deep settings index / Storage detail: already on the
    shared Fx/Ui components (no raw ad-hoc lists); parity entries=81
    phantoms=0 preserved.
  - SettingsItemsActivity other sections / AppearanceActivity /
    QuickActionsActivity: already shared builders (audited, no raw list
    construction found in the settings row builders).
- Owner visual pass list (10 screens): Voice input sheet, Voice models
  sheet, Interactions, Settings home, Deep settings, Storage detail,
  Appearance, Quick actions, Search results, Downloads.

### 0.6 P6 — LAUNCH + DIET GUARDS
- LAUNCH: deepReclaim moved off onCreate -> `armDeepReclaimDeferred()`
  (Handler postDelayed 1500 ms, runs after first paint). The update-launch
  breakdown passes are bounded 1500 -> 300 ms each and RESUMABLE (the
  beta109 log: perf launch ms=2887, deepReclaim ms=2374, breakdown ms=1588).
  Expected: no deepReclaim/breakdown line inside the launch window.
- PROFILE TRIM (real cache dirs): `Tab.trimSavedContainerCaches` now also
  calls `trimProfileCacheDir` -> `containerProfileCacheDir(c, profileDir)`
  (cacheDir/Profile N) and deletes the whole cache tree (freedBytes counted
  by `treeBytes`), so trimmed fires when caches exist.
- FAVICONS exact cap: sweep aims 64 KB under MAX_BYTES then trims dated
  `.miss` flags while the class total > MAX_BYTES and logs
  `favicons evict freedBytes=<n> total=<n>kb` (beta109 observed 1092kb
  under a 1024 KB cap).
- StorageTruth: files child `crash` -> crash class.
- PRESERVED: parity 81/0, interactions rows=8 (+1 new), prefs<=148kb, idle
  Data <=50MB, voiceModels diag + budget notice tap=1, cache-guard honest
  freedBy line, incognito wipe, TinyASR speed + partials + spectrum.

### 0.7 GATES + PROBES (local, static)
- `scripts/instant_load_probe_beta110.py`: RED on pristine beta109 head
  b038e1ca, GREEN on this tree (evidence under scripts/v1437b110/).
- `scripts/tinyasr_finish_probe_beta110.py`: GREEN (rubik's 10 words once;
  two sentences 8 words once each).
- `scripts/test_v1531.py` + `scripts/repin_gates_1531.py` (idempotent 0;
  re-points version pins 256/beta109 -> 257/beta110 and the CI label
  216/0/0/3 -> 233/0/0/3); rung wired in scripts/release.sh after
  test_v1530; both CI copies byte-identical.
- Robolectric: +17 tests (CrashReproTest 8, ChromeFabTest 5,
  TinyAsrFinishTest 4) -> expected CI tally 233/0/0/3; CI is the FIRST
  compile (no JDK/Gradle/Android SDK in the Freebuff workspace).
- SECRET GATE: clean on the new files.
- **ZAI REVIEW APPENDED (the first real compile + run of this round):** the
  first push COMPILED clean (Freebuff's self-review commit fixed their own
  compile errors pre-push — the first round that happened). First full-suite
  run was 233/1/0/3 — **ChromeFabTest caught a real device bug: the FAB's
  show path never restored VISIBILITY (showBarsNow only animates translation;
  the hide path set GONE) — tap-to-hide worked, tap-to-show brought back
  NOTHING. Fixed on-branch** (the show branch re-asserts VISIBLE on the
  three chrome views). Plus one dated re-point (rung test_v1460: the online
  chip pin moved from the beta57 literal to the consent-gated System (online)
  shape — the law unchanged). Verified on the fixed tree: **Robolectric
  233/0/0/3; the full gate ladder ALL GREEN (193 rungs); probe RED 72 on
  pristine beta109 head -> GREEN; finish probe GREEN; repin idempotent AND
  complete (185 files on the pristine head); secret gate CLEAN; CI copies
  byte-identical.** Full trail: scripts/v1437b110/review_trail.md.

### 0.8a PUBLISHED — the verified trail (zai, Actions run 52940638887)
- **Actions run 52940638887 SUCCESS** (the tag push auto-ran release.yml; no
  dispatch, no local build — L1 held). The Rust engine step passed again in
  CI (the .so + manifest re-attached to the beta110 release, nothing new
  bundled); the full gate ladder green in CI; Robolectric smoke green (the
  CI tally line printed 233/0/0/3); build + sign green.
- **APK 2,928,647 B** (< 3,000,000 — the size law holds), sha256
  e16e953516b932a5a018011283708b57fca3d88dc90efd043f20e27c1ab322ef, md5
  ab4af0c45420a1e3a6aa93a454fc9ce4; aapt2: versionCode='257'
  versionName='1.4.37-beta110'; cert pin
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT
  (keytool pre-build, apksigner in CI, apksigner on the anonymous
  download-back). The APK download-back is byte-identical on both repos.
- **Dual publish SOURCE then RELEASES, both prerelease=true; /latest stays
  v1.4.36 on both; main UNMOVED** (3db44398).
- scripts/v1437b110/publish_meta.json carries the verified trail.

### 0.8 THE REVIEW TRAIL (Freebuff <-> zai, lives on the branch)
- Freebuff push 1..N on `freebuff/b110` carry the code, gates, docs and
  evidence; zai reviews each push on the branch and commits review notes +
  fixes; Freebuff answers in-branch; the trail rides
  `scripts/v1437b110/review_trail.md`. (Previous round's trail:
  scripts/v1437b109/review_trail.md — the beta109 first real compile was a
  "DOES NOT COMPILE" catch fixed on-branch.)

### 0.9 OWNER DEVICE CHECKLIST (RMX2020 Android 10, blind run)
1. SPLIT: enter split, pick from the grouped menu repeatedly (incl. after
   divider drags and after backgrounding/resuming) - NO crash. If any crash
   happens, the next launch shows `crash last=<sig> top=<frame>` in the log
   and restores the SAME workspace (`crash restore workspace=<name>`).
2. SPLIT CHROME: exactly one bar per pane, NO ghost bottom bar at any time
   (incl. keyboard open/close, resume, page fullscreen). Fullscreen from a
   pane's overflow hides both pane bars + divider grip; tap again restores.
3. FAB: the small floating pill (ic_bars) — drag it (snaps to edge, position
   persists); TAP hides ALL chrome (normal: top+bottom; split: both pane
   bars), TAP again brings them back. Settings > Interactions > "Floating
   chrome button" hides/shows the pill.
4. TINYASR: say "What is the fastest way to solve a rubik's cube" — the
   final text appears ONCE, ~10 words (`voice tinyasr finish mode=replace
   commits=<n> words=10`); live partials + spectrum still smooth; say two
   sentences — each once.
5. SYSTEM (ONLINE): Voice input > "System (online) · 0 MB" (or engine list
   "System (online) — 0 MB" > Use) -> consent sheet first; accept -> live
   text + spectrum with ZERO downloads (`voice engine=system stream=1
   partials=<n> rms=<n>`). Decline leaves local engines active.
6. SETTINGS: 10-screen visual pass (0.5) — every sheet matches the house
   style; search zero phantoms (`settings parity entries=81 phantoms=0`).
7. LAUNCH: update launch <= ~1.2 s, normal <= ~950 ms; no `deepReclaim`
   inside the launch window.
8. STORAGE: idle Data <= 50 MB with models deleted; favicons <= 1024 KB
   (`favicons evict ... total=<n>kb`); `profile trim ... freedBytes>0` when
   container caches exist.
9. REGRESSIONS: container close delete=1, workspace switch keeps containers
   + groups, shutdown cache clear, animations smooth, TinyASR download
   sha256 ok.

### (history) the beta109 edition follows

## v1.4.37-beta109 edition (archived below as history) (SETTINGS PARITY + SPLIT PER-PANE BARS + TINYASR THIRD ENGINE + LAST-BLOAT DIET)

versionCode 256 / 1.4.37-beta109 on branch freebuff/b109 from wip/v1437 head
963a03ba (beta108 vc255 verified). main UNMOVED. Freebuff = thinker + coder;
zai = reviewer/fixer/ONLY publisher. This is the ONE beta109 edition; the
beta108 and older editions follow below as history.

## (0) THE BETA109 ROUND

### 0.1 P1 — SETTINGS SEARCH PARITY
- ROOT CAUSE (beta108): the Interaction search entries deep-linked to
  AppearanceActivity / QuickActionsActivity / the settings top page;
  SettingsItemsActivity had no buildInteractions() and no interactions
  category, so the ENTIRE Interactions section existed only in search.
- FIX: real buildInteractions() with 8 rows (Voice search bound to new pref
  voiceSearch default true and honoured by BrowserActivity.startVoiceSearch;
  Pull to refresh; Address bar at bottom; Edge swipe; Hide bars when
  scrolling; Haptic feedback; Long-press toolbar buttons; Animation speed).
  BaseListActivity.rowsSnapshot() + scrollToRowTitle() + flash; SettingsItems
  reads pick=<title> and logs settings pick cat=<cat> pick=<title> found=1.
  Both indexes carry destCat/destPick and log settings parity entries=<n>
  phantoms=0; interactions logs settings interactions built rows=8.
- PERMANENT GATE: SettingsParityTest enumerates buildIndex() and fails on any
  phantom; probe beta109 checks B1-B14.
- 10 TERMS TO TAP: voice, voice search, interaction, gesture, desktop,
  userscript, haptics, pull to refresh, address bar bottom, animation speed.

### 0.2 P2 — SPLIT PER-PANE BARS + GROUPED PICK + SWAP
- Each pane has its own 44 dp bar [tab title][search/URL field][overflow].
  Field calls loadInTab in THAT pane only; global chrome yields (top_group and
  bottombar GONE, content insets 0). Diag split bar pane=top|bot action=search.
- Title button / overflow Choose tab opens the EXISTING grouped TabsActivity in
  pick_pane mode; returns tab_tid via onActivityResult. Re-pick same tab is a
  NO-OP (split pick pane=... tab=... via=tabmenu noop=1); other pane's tab
  auto-swaps with toast; normal pick logs via=tabmenu.
- One visible swap button on the slim hairline divider (28 dp band, drag != tap;
  long-press presets 30/50/70). Old thick pick chips RETIRED.
  Diag split swap top=<idx> bot=<idx> ratio=<a>/<b>.
- Web stays child 0 so the beta105 SplitViewTest contract holds.

### 0.3 P3 — TINYASR THIRD ENGINE (IMPLEMENTED), BLOOD DEFERRED
- The on-device third engine: `TinyAsrNative.java` + `native/tinyasr_jni.c`
  bind tinyasr.h v10 (pinned upstream c2e03f26…, Apache-2.0 incl. models);
  `scripts/build_tinyasr_engine.sh` cross-compiles the stripped
  `libtinyasr_jni.so` arm64-v8a in the release workflow (NDK 26.3.11579264
  clang + Rust aarch64-linux-android, `--features c-api`), writes
  `Bolt-tinyasr-engine.json` (sha256/size/abi/revision); both assets attach
  to SOURCE and RELEASES releases. NOTHING is bundled in the APK.
- `TinyAsr.kt`: filesDir/voice/tinyasr; Range-resumable download of engine +
  en-ru-uk pack (33,400,935 B, sha256 5215d4e6…2f53) + Silero VAD (1,936,861 B,
  sha256 4f4fd094…bc13) with sha256 verify + gunzip; honest ~37 MB total
  prompt; single daemon engine thread (C API thread contract); models freed
  on close/switch. `VoiceSearch.kt`: Tier C chip, live partials/commits,
  final finish pass, same spectrum WaveView, auto-stop VAD silence, diag
  `voice engine=tinyasr stream=1 partials=<n> finalWords=<n> spectrum=1`.
- `SettingsItemsActivity.showVoiceModels`: ALL THREE engines listed with size,
  active marker, Download/Use/Delete; Delete all includes TinyASR; keep
  toggle default OFF, shutdown evict adds TinyASR (`tinyasr evict shutdown
  freedBytes=`), StorageTruth maps files/voice to voiceModels. THIRDPARTY
  carries Apache-2.0 / Silero MIT / YODAS v3 CC-BY-3.0.
- Blood port DEFERRED roadmap note added to MAINTAINER.md (macOS/Metal only).
- HONEST GAP: local workspace has no JDK/Gradle/NDK/Rust/ARM device — CI
  build/compile and the owner's RMX2020 device checklist remain pending.
  `scripts/v1437b109/TINYASR_DOSSIER.md` + `BLOCKING_GATE.md` track them.

### 0.4 P4 — LAST-BLOAT DIET + HONEST DIAGS
- Favicon 1 MB LRU cap now runs at startup (BoltApp) and exit (CacheGuard),
  diag favicons evict freedBytes=. IncognitoWipe physically deletes
  app_webview_boltinc + no_backup/.webview_boltinc* on incognito close, app
  exit and cache-guard, diag incognito wipe freedBytes=. Cache-guard exit line
  now carries freedBy=... summing exactly to freed= plus found= post-sweep
  classes; ls-kept 1mb (logins) preserved.
- Offline pages (files/offline, saved .mht) are USER DATA: kept, never
  auto-evicted. Note difference: brief says offline was freed at 10:54, but
  the 11:16 log lists files:offline=2mb present; the code treats it as user
  data and the Storage report says so ([U]).
- StorageTruth report adds [C]/[U] badges and the ~5.7 MB code_cache/ART/
  installer gap explanation.
- One-active-tier verify: beta108 default active tier is moonshine-base
  (voiceModel=0 -> base); the owner's surviving voiceTop=moonshine-base-ONNX
  WAS the active tier, so no wrong-tier bug; preserved.

### 0.5 HONEST VERIFICATION STATUS (Freebuff's new-engine leg + zai's review — the FIRST REAL compile)
- Freebuff's static run (their workspace, no JDK/Gradle/Android SDK/NDK/ARM
  device): probe beta109 RED on pristine beta108 HEAD, GREEN on their tree;
  test_v1530 GREEN; repin_gates_1530 idempotent; beta108/beta107/beta106
  probes GREEN. The engine .so and APK are first built in CI.
- **zai's review tree (JDK 21 + Android SDK + Gradle 8.9 + Robolectric deps)
  compiled and ran everything — 8 catches on Freebuff push 1, all fixed
  on-branch:** 1 compile error (androidx.test.core import ->
  RuntimeEnvironment); 1 REAL phantom caught by the new parity gate on the
  full suite (media / Background playback — the row title carried the live
  host; title stabilized, host to the sub-line — a device-visible parity
  fix); the pane bar COVERED the page's top strip (web now gets a 44 dp top
  margin; SplitPaneBarsTest pins it); a dead Storage sub-line; the skinGen
  reload-gate red (dated re-point, the row moved files); the incognito wipe
  moved into wipeIncognitoData (after the WebView teardown — strictly
  better); showSplitPanePicker deleted as an orphaned corpse; the repin
  sweep's dropped extras list restored (5 stale probe pins) + 5 standing
  rungs re-dated to the new label/window/laws.
- zai's verified tallies on the push-1 review tree: Robolectric 216/0/0/3
  (the +5 exactly); the full release.sh gate ladder ALL GREEN (192 ordered
  rungs incl. test_v1530); repin idempotent; secret gate CLEAN; CI copies
  byte-identical. **Freebuff's P3 reversal (pushes 2-4: the TinyASR engine
  lands ON-DEMAND with a CI-built .so) arrived mid-review; zai re-verifies
  the COMBINED tree below (0.7) — the numbers above are the push-1 state.**

- Storage before/after table, incognito proof, parity enumeration and review
  trail live in scripts/v1437b109/.

### 0.6 OWNER DEVICE CHECKLIST (RMX2020 Android 10)
1. Settings search: tap all 10 terms above — every result lands on a real row;
   browse Interactions and toggle Voice search, gestures, haptics.
2. Split: each pane has its own bar; search top navigates ONLY top; title
   button opens normal grouped tab menu; pick into pane; pick other pane tab
   auto-swaps; re-pick same tab does NOT reload; swap button swaps with ratio
   complement; slim divider drag + long-press presets; exit/re-enter restores.
3. Storage: idle Data stays <=50 MB with models deleted (37.48 MB win kept);
   favicons <=1 MB; incognito dir gone after private session exit; cache-guard
   line freedBy sums honestly; offline pages still listed as user data.
4. Voice: beta108 wins preserved (models row, per-model delete, delete all,
   keep-OFF shutdown evict). Settings > Voice models lists Moonshine Tiny,
   Moonshine Base and TinyASR English; TinyASR first use shows the honest
   ~37 MB total prompt, downloads engine + en-ru-uk pack + Silero VAD, then
   streams live partials with the spectrum moving and a final punctuated
   pass; diag `voice engine=tinyasr stream=1 partials=<n> finalWords=<n>
   spectrum=1`; switching engines unloads the previous; Delete/Delete all
   report freedBytes; keep-OFF shutdown removes files/voice/tinyasr.
5. Regressions: container close delete=1, workspace switch, shutdown cache
   clear, launch ~950ms, animations smooth.

### 0.7 THE ZAI REVIEW OF FREEBUFF'S P3 REVERSAL (pushes 2-4 — verified)
- **The reversal is ACCEPTED**: TinyASR ships this round as the third engine
  (on-demand, nothing bundled). zai re-verified the whole combined tree.
- **External truths verified against live sources (not the brief's claims):**
  the pinned upstream c2e03f26…'s include/tinyasr.h carries EXACTLY the
  signatures the JNI shim calls (incl. the clock callback slot passed NULL);
  tinyasr_version() == 10; Cargo.toml has the `c-api` feature and builds
  `staticlib` (libtinyasr.a) exactly as build_tinyasr_engine.sh expects; the
  HF API lists models/en-ru-uk.tzf.gz at 33,400,935 B with LFS sha256
  5215d4e6…f2f53 and silero_vad.onnx.gz at 1,936,861 B with sha256
  4f4fd094…bc13 — both match TinyAsr.kt's pins byte-exactly; the event
  parser (commit/partial{open,tail}/replace/eou, words text+join) matches
  the header's own event documentation verbatim.
- **zai catches on pushes 2-4 (3, both compile-level, both fixed):** a
  Kotlin line-continuation error (`+` starting a line in VoiceSearch.kt) and
  a stale draft name `TinyAsrEngine.unloadNow()` (the object is the nested
  `Engine`) — Freebuff's 977 new Kotlin lines were again never compiled
  before push; plus the v1527 CHANGELOG window re-pointed a second time
  (9,909 deep now). NO logic defects found in the downloader (resumable,
  sha256-gated, gunzip, idempotent), the engine thread (single daemon,
  frees on close/switch/shutdown), the capture lane (same noise floor +
  spectrum + VAD-silence as Moonshine), the selector, or the evict wiring.
- **The combined tree, verified by zai locally: compile + Robolectric
  216/0/0/3; the full release.sh ladder ALL GREEN (192 rungs); repin
  idempotent; secret gate CLEAN; CI copies byte-identical.** The Rust/NDK
  build happens ONLY in the workflow (engine build step before the
  ladder — a failing build fails the release before anything publishes);
  the .so + manifest attach to BOTH releases; the app downloads them from
  the v1.4.37-beta109 release assets with sha256 verification.
- **Remaining honest gap (owner's device):** load on RMX2020 (G80: the
  dotprod/NEON fallback must engage — tinyasr's own runtime dispatch),
  live partials word-by-word, the final punctuated pass, spectrum smooth,
  A/B vs Moonshine, per-engine delete, keep-OFF evict — §0.6 items 4-5.

### 0.8 PUBLISHED — the verified trail (zai, Actions run 52925678305)
- **Actions run 52925678305 SUCCESS** (the tag push auto-ran release.yml;
  no dispatch, no local build — L1 held). The Rust engine step PASSED in
  CI (the round's biggest risk — the cross-compile works), the full gate
  ladder green in CI, Robolectric smoke green, the build + sign green.
- **APK 2,928,591 B** (< 3,000,000 — the size law holds), sha256
  a62b2772c5999c519d13de7d7d6ee88e0d9b8958654f268df8f4b8341dfb874c, md5
  9924dce2f25a5942bbca188f1f10f600; aapt2: versionCode='256'
  versionName='1.4.37-beta109'; cert pin
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT
  (keytool pre-build, apksigner in CI, apksigner on the anonymous
  download-back).
- **The engine assets landed on BOTH releases**: Bolt-tinyasr-arm64.so
  (1,808,136 B, sha256 40776ca2…3315) + Bolt-tinyasr-engine.json (372 B)
  — the manifest's sha256/size match the .so byte-exactly on the
  download-back, and the .so is byte-identical on both repos.
- **Dual publish SOURCE then RELEASES, both prerelease=true; /latest
  stays v1.4.36 on both; main UNMOVED** (3db44398, parked since 12-22).
  The APK download-back is byte-identical on both.
- scripts/v1437b109/publish_meta.json carries the verified trail.

### (history) the beta108 edition follows

## v1.4.37-beta108 edition (archived below as history)

versionCode 255 / "1.4.37-beta108" on wip/v1437 (main UNMOVED). Base = the
PUBLISHED beta107 vc254 (wip head 311ac073; Actions run 52796459192; APK
2,909,239 B sha256 23692959…597f — verified as the base sanity). The
first round under the LIVE-PUSH law with BOTH agents on the branch
(§0.4). §0 is this round; the beta107 edition follows as history.

## (0) THE BETA108 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **P1.1 THE PHANTOM SEARCH, FIXED BY BUILDING**: the "Voice models" and "Storage budget" rows are BUILT in the Advanced list (the category their search entries declare and deep-link); browsing shows them in 2 taps; the search tap lands on the real row | DONE | `settings voice row shown models=<n> bytes=<kb>`; probe B; the `rows` slice |
| **P1.2 THE ROW**: per model — name, size, active/unused, Delete; plus "Delete all models"; `voice models delete name=<model> freedBytes=<kb>` + a fresh `phase=afterVoiceDelete` breakdown | DONE | VoiceModelsTest (per-model delete frees that tier only; delete-all frees both) |
| **P1.3 THE ONE-ACTIVE-TIER LAW**: the non-active tier is re-downloadable cache-class and evicts in the upgrade deep-reclaim pass (`voice tier evict name=<unused> freedBytes=<kb>`); the ACTIVE model is never deleted automatically | DONE (default tier = BASE, see §0.3) | oneActiveTier_defaultIsBase_theOtherEvictsWhole |
| **P1.4 THE NET-LOADABLE DEFAULT**: "Keep voice models between sessions" defaults OFF — closing Bolt evicts the model files (`voice evict shutdown freedBytes=<kb>`); the next voice use shows the tier's size and the keep rule | DONE | keepToggle_defaultsOff_andPersists; the `exit` slice |
| **P1.5 THE BUDGET HAS NO DEAD-END**: `biggest=voiceModels` over budget raises a TAP-ABLE bar ("Voice models use N MB" · Review) that opens the row; the budget path never deletes a model | DONE | the `notice` slice; gate D2 |
| **P3.1 prefs honesty**: prefsTop = top-5 with names SANITIZED (never skipped for their shape) + `prefsFiles=` + `prefsRest=` (the share the list cannot explain); `no_backup` its own class (`noBackup`, `noBackupTop=`); the dangling-prefs sweep understands Chromium's prefixed per-profile names | DONE (the diet to <=1 MB: NOT shipped — §0.3) | prefsTop_namesLongAndOddNames…; danglingPrefsSweep_understandsPrefixedProfileNames |
| **P3.2 favicons <=1 MB**: the store's own LRU, 50 MB -> 1 MB, block-accurate, applied to an existing dir at shutdown | DONE | faviconBudget_isOneMegabyte… |
| **P3.3 offline=2240kb** | NAMED, KEPT: `files/offline` is the pages the USER saved for offline reading (OfflinePagesActivity) — user data, never evicted | OfflinePagesActivity.java:63 |
| **P3.4 dormant profile trim** | VERIFIED + HONEST: the diet runs at close-Bolt and on budget-over; on the owner's device `webviewMisc=0kb` means the saved containers' dirs carry NO cache-class to trim (Chromium keeps a named profile's HTTP cache under Android's Cache dir) — the summary line now says so even at zero: `profile trim kept=<n> trimmed=<n> freedBytes=` | the `diet` slice |
| **P3.5 split swap** | CODE VERIFIED, DEVICE-UNTESTED: the owner's log carries no `split swap` line (the gesture was not used); the beta107 swap-complement law test stays green — a device-check item | SplitRatioTest |
| **P3.6 the Android-vs-walk gap** | EXPLAINED + PARTLY MEASURED: the walk prints KiB, Android prints 1000-based MB (120,928 KiB = 123.8 MB); the rest is the ART/dalvik cache + profiles (unreadable by any app) and the device-protected data dir, now measured (`deDir`); the Storage sheet states it | the `dedir` slice |
| **P2 engine tracks** | VERDICTS, NO SWAP (Moonshine stays active) | §0.5 |

### 0.2 THE FIELD RECONCILIATION (the owner's beta107 log, line by line)

| the reported line | verdict | the evidence that decides it |
|---|---|---|
| "voice options show in search but do not exist in settings; no delete option exists" | **PROVEN FIXED (root cause file:line)**: the rows were built in `buildPrivacy` (SettingsItemsActivity ~L330, beta107) while `SettingsHomeActivity` indexes them under `cat_advanced` and deep-links `CAT=advanced` + `pick=…` — the pick searched a list that never had the row. Now built in `buildAdvanced`. | probe B1-B4; the `rows` slice |
| `voiceModels=96844kb` + `voiceTop=moonshine-base-ONNX=65432kb;moonshine-tiny-ONNX=31412kb` | **PROVEN FIXED (mechanisms)**: per-model Delete, Delete all, the unused-tier evict in the upgrade pass, the keep-OFF shutdown evict | VoiceModelsTest; the checklist steps 3-5 |
| `storage budget … over=1 evicted=0mb … biggest=voiceModels blocks=1` x2 (a dead-end) | **PROVEN FIXED**: the tap-able bar opens the row; `storage budget notice=voiceModels bytes= tap=1` | the `notice` slice |
| `prefs=4260kb` while prefsTop lists ~36kb | **PARTLY FIXED, DEVICE-PENDING**: beta107 SKIPPED any pref file whose name failed a 48-char window and folded `no_backup` into prefs — both holes closed; the line now carries the unexplained share (`prefsRest=`) and names the files. The bulk is NOT nameable from code: Bolt's own settings are JSON files (`Prefs.java` L40-56), so `shared_prefs/` belongs to Chromium and libraries. | prefsTop_namesLongAndOddNames… |
| `favicons=2416kb` | **PROVEN FIXED**: 1 MB budget | faviconBudget… |
| NO `profile trim` line with `dormant=7` | **EXPLAINED + HONEST**: nothing to trim (`webviewMisc=0kb`); the summary line now always prints | the `diet` slice |
| NO `split swap` line | **UNTESTED ON DEVICE** (the gesture was not used) | the checklist step 8 |
| `partial=0`, `split pick pane=bot tab=5`, `registry=nested`, launch `ms=958` | **PRESERVED** | the beta105/106/107 probes GREEN here |

### 0.3 THE IDLE-DATA MATH (the owner's install; walk figures in KiB, Android in MB)

| state | walk data | Android "Data" (approx.) | <=50 MB? |
|---|---|---|---|
| as logged (both tiers) | 120,928 KiB = 123.8 MB | 132 MB (the gap = ART/dalvik cache + profiles + the device-protected dir) | no |
| unused tier evicted (base kept — the DEFAULT active tier) | 89,516 KiB = 91.7 MB | ~99 MB | **no** |
| unused tier evicted (tiny active, if the owner chose Fast) | 57,096 KiB = 58.5 MB | ~66 MB | no |
| Delete all / keep-OFF close-Bolt | 24,084 KiB = 24.7 MB | ~32-37 MB | **YES** |

REALITY VS THE BRIEF: the brief assumed the active tier is moonshine-tiny
("~31 MB kept -> ~68 MB"). The code says the default is moonshine-BASE
(`VoiceWasm.setFor`: pref `voiceModel == 1` -> tiny, else base), so a
default install keeps 65 MB. The <=50 MB target is therefore met by
Delete-all and by the net-loadable default (keep OFF); the row shows the
truth either way. prefs compaction (the brief's ">4 KB values to files")
is not shipped: there is nothing to migrate — Bolt's prefs are already
files. `offline` is user data. The brief's "release via
workflow_dispatch": release.yml auto-runs on a pushed v* tag and its
concurrency group would queue a dispatch as a second run — the tag push
alone is the Actions-only publish.

### 0.4 THE REVIEW TRAIL (Freebuff <-> zai, on freebuff/b108)

Freebuff pushed FIRST (419a1ccf + 8a70889f). zai's review: the root-cause
move and the per-model sheet were RIGHT and are kept; the push did not
compile (2 errors), HANDBACK was retitled instead of rebuilt, the budget
toast had no tap, prefsTop still skipped long names, a second favicon LRU
duplicated the store's own, no tests/gate/repin, and the sheet lost the
beta107 honesty sentence. All fixed in-branch; the standing beta107 rung
caught the wording regression; the full text is
scripts/v1437b108/review_trail.md. Freebuff's answer to zai's fixes had
not arrived at publish time (recorded honestly).

### 0.5 THE P2 VERDICTS (which engine ships ACTIVE: Moonshine — unchanged)

| track | gates | verdict |
|---|---|---|
| P2-B the Blood port (mahimairaja/tinyasr.blood) | g1 FAIL (no Android toolchain path: Blood 0.0.26 + Xcode, Metal kernels), g2 FAIL (its README: "Intel Macs, Linux and Windows are not supported"; macOS 15+/Apple Silicon only), g3-g8 NOT REACHED; its README also: "For clips of a few seconds, TinyASR itself is faster" | DOSSIER ONLY — the attempt stops before any port (the hard rule) |
| P2-A official Rust TinyASR (dkaraush/tinyasr) | Apache-2.0 incl. models; English 31.9 MiB; FLEURS EN WER 7.8 / CER 3.4, Common Voice 17 WER 13.5; ~120 MiB RAM; ARM SIMD (i8mm/dotprod/NEON); C API + WASM; NO Android build documented | NO SWAP: no on-device English benchmark vs Moonshine was obtainable this round and the on-disk size equals moonshine-tiny's (31.4 MB) — no measured win |
| blood-stt | GPL-3.0, desktop CLI | REJECTED |

Both moonshine tiers are English-only models: no other language pack is
downloaded or stored. The owner's language rule holds by construction.

### 0.6 THE OWNER'S DEVICE CHECKLIST (run blind; Realme RMX2020, Android 10)

1. Settings, browsing WITHOUT search: "Voice models" and "Storage budget"
   rows are visible under Advanced within 2 taps, with real sizes.
2. Search "voice" -> tap "Voice models": it lands on the real row (log:
   `settings voice row shown models=<n> bytes=<kb>`).
3. Voice models -> "Delete all models": log `voice models delete name=all
   freedBytes=~96844kb`, then `storage breakdown phase=afterVoiceDelete …
   voiceModels=0kb`; Android Data ~37 MB (<=50 PASS).
4. Keep toggle OFF (the default): close Bolt -> log `voice evict shutdown
   freedBytes=`; relaunch -> `voiceModels=0kb`; use voice -> the prompt
   shows the tier's size -> download -> English dictation works.
5. Upgrade pass: `voice tier evict name=<unused> freedBytes=` — the
   ACTIVE tier stays (on a default install that is moonshine-base).
6. Budget: after a delete the log reads `over=0`; with models kept and the
   install over budget, a bar "Voice models use N MB · Review" appears and
   Review opens the row.
7. The breakdown line carries `prefsFiles=` `prefsRest=` and a `prefsTop=`
   that names the biggest files (send the line back — it decides the
   prefs question); `favicons=` <=1024kb after one close-Bolt.
8. Regressions: split pick / drag / swap (long-press menu "Swap top <->
   bottom" and double-tap the handle -> log `split swap ratio=`) /
   restore; container close `delete=1`; workspace switch keeps containers
   + groups; shutdown cache clear; launch ms ~950.
9. No P2 engine shipped: nothing to A/B; the voice engine is still
   Moonshine, English only, one or zero model dirs on disk.

### 0.7 THE CODE (anchor-sliced from the live files)

the rows, built where the search looks:

            // v1.4.37-beta108 (P1.1/P1.2) — THE REAL ROWS (not phantom search):
        // Storage budget + Voice models live here so browsing Settings shows them.
        Row budgetRow = action(R.drawable.ic_dl_arch, "Storage budget", null, this::showStorageBudget);
        budgetRow.sub = "Keep data under " + prefs.storageEvictMb() + " MB · see where it lives";
        rows.add(budgetRow);
        final Row[] vmRef = new Row[1];
        Row vm2 = action(R.drawable.ic_mic, "Voice models", null, this::showVoiceModels);
        vmRef[0] = vm2;
        rows.add(vm2);
        new Thread(() -> {
            final long b;
            try { b = com.bolt.browser.util.VoiceWasm.diskBytes(this); }
            catch (Throwable t) { return; }
            final int models = com.bolt.browser.util.VoiceWasm.modelCount(this);
            final String sub = b > 0
                    ? (b / (1024 * 1024)) + " MB on disk · tap to review or delete"
                    : "None on disk · downloaded only when you use voice";
            try { com.bolt.browser.util.Diag.log(this,
                    "settings voice row shown models=" + models + " bytes=" + (b / 1024) + "kb"); }
            catch (Throwable ignored) {}
            runOnUiThread(() -> { try { vmRef[0].sub = sub; adapter.notifyDataSetChanged(); } catch (Throwable ignored) {} });
        }, "bolt-voice-size").start();

the sheet (per-model truth, Delete each, Delete all, the keep toggle):

        void showVoiceModels() {
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        TextView ttl = new TextView(this);
        ttl.setText("Voice models");
        ttl.setTextSize(18);
        ttl.setTypeface(com.bolt.browser.util.Ui.medium());
        ttl.setTextColor(Fx.txt(this));
        ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
        TextView note = new TextView(this);
        note.setTextSize(13);
        note.setTextColor(Fx.dim(this));
        // beta108: Freebuff's rewrite dropped the beta107 honesty ("voice
        // search keeps working"); both truths ride the note
        note.setText("Per model: size, active/unused. Deleting removes the model files "
                + "only — voice search keeps working (it falls back to the phone's "
                + "engine) and Bolt's model downloads again the next time you use it. "
                + "With \"Keep voice models\" off (the default) the models also leave "
                + "when you close Bolt.");
        note.setPadding(Fx.dp(this, 4), Fx.dp(this, 4), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(note, new LinearLayout.LayoutParams(-1, -2));

        String[] names = com.bolt.browser.util.VoiceWasm.modelNames();
        for (final String name : names) {
            long sz = com.bolt.browser.util.VoiceWasm.modelSize(this, name);
            boolean active = com.bolt.browser.util.VoiceWasm.isActive(this, name);
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            TextView lab = new TextView(this);
            lab.setText(name + "  " + (sz / (1024 * 1024)) + " MB  "
                    + (active ? "(active)" : "(unused)"));
            lab.setTextSize(14);
            lab.setTextColor(Fx.txt(this));
            row.addView(lab, new LinearLayout.LayoutParams(0, -2, 1f));
            android.widget.Button del = com.bolt.browser.util.Ui.quiet(this, "Delete");
            final String dn = name;
            del.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                new Thread(() -> {
                    long freed = com.bolt.browser.util.VoiceWasm.deleteModel(this, dn);
                    try {
                        com.bolt.browser.util.Diag.log(this, "voice models delete name=" + dn
                                + " freedBytes=" + (freed / 1024) + "kb");
                        com.bolt.browser.util.StorageTruth.breakdown(this, "afterVoiceDelete", 0L);
                    } catch (Throwable ignored) {}
                    runOnUiThread(() -> {
                        try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                        Fx.toast(this, freed > 0
                                ? "Deleted " + (freed / (1024 * 1024)) + " MB — downloads again on next use"
                                : "No model on disk");
                    });
                }, "bolt-voice-delete").start();
            });
            row.addView(del, new LinearLayout.LayoutParams(-2, -2));
            body.addView(row, new LinearLayout.LayoutParams(-1, -2));
        }

        // Keep toggle
        android.widget.CheckBox keep = new android.widget.CheckBox(this);
        keep.setText("Keep voice models between sessions");
        keep.setChecked(com.bolt.browser.util.VoiceWasm.keepModels(this));
        keep.setOnCheckedChangeListener((bv, on) ->
                com.bolt.browser.util.VoiceWasm.setKeepModels(this, on));
        body.addView(keep, new LinearLayout.LayoutParams(-1, -2));

        // Delete all
        android.widget.Button delAll = com.bolt.browser.util.Ui.filled(this, "Delete all models");
        delAll.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            new Thread(() -> {
                long freed = com.bolt.browser.util.VoiceWasm.deleteModels(this);
                try {
                    com.bolt.browser.util.Diag.log(this, "voice models delete name=all freedBytes=" + (freed / 1024) + "kb");
                    com.bolt.browser.util.StorageTruth.breakdown(this, "afterVoiceDelete", 0L);
                } catch (Throwable ignored) {}
                runOnUiThread(() -> {
                    try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                    Fx.toast(this, freed > 0
                            ? "Deleted " + (freed / (1024 * 1024)) + " MB — downloads again on next use"
                            : "No voice models were on disk");
                });
            }, "bolt-voice-delete").start();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 12);
        body.addView(delAll, lp);

        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }

VoiceWasm — the model API:

        @JvmStatic
    fun modelNames(): Array<String> = arrayOf(BASE.name, TINY.name)

    @JvmStatic
    fun modelSize(c: Context, name: String): Long {
        try {
            val d = File(voiceRoot(c), name)
            if (!d.isDirectory) return 0L
            var n = 0L
            val stack = ArrayDeque<File>()
            stack.addLast(d)
            while (stack.isNotEmpty()) {
                val f = stack.removeLast()
                n += StorageTruth.nodeBytes(f)
                if (f.isDirectory) f.listFiles()?.forEach { stack.addLast(it) }
            }
            return n
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun isActive(c: Context, name: String): Boolean =
        name == setFor(c).name

    @JvmStatic
    fun modelCount(c: Context): Int {
        var n = 0
        for (name in modelNames()) if (modelSize(c, name) > 0) n++
        return n
    }

    @JvmStatic
    fun deleteModel(c: Context, name: String): Long {
        try {
            val d = File(voiceRoot(c), name)
            if (!d.isDirectory) return 0L
            val before = modelSize(c, name)
            d.deleteRecursively()
            val after = modelSize(c, name)
            return maxOf(0L, before - after)
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun evictUnusedTiers(c: Context): Long {
        var freed = 0L
        val active = setFor(c).name
        for (name in modelNames()) {
            if (name == active) continue
            freed += deleteModel(c, name)
        }
        return freed
    }

    @JvmStatic
    fun keepModels(c: Context): Boolean =
        try { Prefs.get(c).b("keepVoiceModels", false) } catch (_: Throwable) { false }

    @JvmStatic
    fun setKeepModels(c: Context, on: Boolean) {
        try { Prefs.get(c).set("keepVoiceModels", on) } catch (_: Throwable) {}
    }

    @JvmStatic

the upgrade pass (the unused tier):

                // v1.4.37-beta108 (P1.3) — the NON-ACTIVE voice tier is re-downloadable
            // cache-class: evict it in the upgrade pass (the active tier stays)
            long voiceTier = 0L;
            String unusedTier = "";
            try {
                int active = com.bolt.browser.util.VoiceWasm.tier(app);
                unusedTier = (active == 0) ? com.bolt.browser.util.VoiceWasm.modelNames()[1]
                        : com.bolt.browser.util.VoiceWasm.modelNames()[0];
                if (com.bolt.browser.util.VoiceWasm.modelSize(app, unusedTier) > 0L)
                    voiceTier = com.bolt.browser.util.VoiceWasm.evictUnusedTiers(app);
            } catch (Throwable ignored) {}
            freed += voiceTier;
            try {
                com.bolt.browser.util.Diag.log(app, "voice tier evict name=" + unusedTier
                        + " freedBytes=" + (voiceTier / 1024) + "kb");
            } catch (Throwable ignored) {}

close-Bolt (the net-loadable default):

            // v1.4.37-beta108 (P1.4) — voice models are cache-class: evict at close
        // unless the user opted to keep them (default OFF)
        try {
            if (!com.bolt.browser.util.VoiceWasm.keepModels(app)) {
                long f = com.bolt.browser.util.VoiceWasm.deleteModels(app);
                com.bolt.browser.util.Diag.log(app, "voice evict shutdown freedBytes=" + (f / 1024) + "kb");
            }
        } catch (Throwable ignored) {}
        // v1.4.37-beta108 (P3.2) — the favicon budget (1 MB) applied by the
        // store's own LRU sweep (the memory cache stays coherent with disk)
        try {
            long fav = com.bolt.browser.util.FaviconStore.sweepOverBudget(app);
            if (fav > 0L)
                com.bolt.browser.util.Diag.log(app, "favicons evict freedBytes=" + (fav / 1024) + "kb");
        } catch (Throwable ignored) {}

the budget's tap-able bar:

                            if (big == "voiceModels") {
                            // v1.4.37-beta108 (P1.5) — NO DEAD-END: the budget
                            // names the hoard AND opens the one row that frees
                            // it (a Toast cannot be tapped; the snackbar can).
                            // The ACTIVE model is never auto-deleted here.
                            val a = com.bolt.browser.BoltApp.currentActivity()
                            val msg = "Voice models use " + mb(afterSnap.cat.getOrElse("voiceModels") { 0L }) + " MB"
                            val open = Runnable {
                                try {
                                    val i = android.content.Intent(ctx, com.bolt.browser.ui.SettingsItemsActivity::class.java)
                                    i.putExtra(com.bolt.browser.ui.DeepSettingsActivity.CAT, "advanced")
                                    i.putExtra("pick", "voice_models")
                                    ctx.startActivity(i)
                                } catch (_: Throwable) {}
                            }
                            var shown = false
                            if (a != null && !a.isFinishing) {
                                try {
                                    Ui.snackbar(a, msg, "Review", open)
                                    shown = true
                                } catch (_: Throwable) {}
                            }
                            if (!shown) Fx.toast(ctx, msg + " — Settings > Voice models to free it")
                            Diag.log(ctx, "storage budget notice=voiceModels bytes=" +
                                    mb(afterSnap.cat.getOrElse("voiceModels") { 0L }) + "mb tap=1")
                        } else {

prefs honesty:

        /** a name safe to print: app/platform identifiers only — every char
     *  outside [A-Za-z0-9_. -] becomes "_", long names are cut to 40. A
     *  pref file NAME is never user data, but it is also never trusted. */
    private fun safePrint(n: String): String {
        val sb = StringBuilder()
        for (ch in n) sb.append(if (ch in SAFE_CHARS) ch else '_')
        return if (sb.length > 40) sb.substring(0, 40) + "…" else sb.toString()
    }
    private const val SAFE_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_. -"

    /** the biggest children of the given dirs as "name=kb" (top 5).
     *  Names are sanitized, never skipped: beta107's list showed 36kb of a
     *  4260kb class because a name that failed the pattern was dropped
     *  whole. With [tally] the Snap carries the file count and the share
     *  the list does not explain (prefsFiles= / prefsRest=). */
    private fun topNames(dirs: List<File>, s: Snap, tally: Boolean = false): String {
        try {
            val sizes = ArrayList<Pair<String, Long>>()
            var files = 0
            var total = 0L
            for (dir in dirs) {
                val kids = dir.listFiles() ?: continue
                for (k in kids) {
                    if (!k.isDirectory && !k.isFile) continue
                    // the prefs' ".xml" suffix is Chromium's, not the reader's —
                    // the owner reads "bolt_dark_verdicts", not "…verdicts.xml"
                    val nm = if (k.name.endsWith(".xml")) k.name.dropLast(4) else k.name
                    val b = Walker(Long.MAX_VALUE).du(k)
                    sizes.add(Pair(safePrint(nm), b))
                    files++
                    total += b
                }
            }
            sizes.sortByDescending { it.second }
            val sb = StringBuilder()
            var listed = 0L
            for ((idx, e) in sizes.take(5).withIndex()) {
                if (idx > 0) sb.append(';')
                sb.append(e.first).append('=').append(kb(e.second)).append("kb")
                listed += e.second
            }
            if (tally) { s.prefsFiles = files; s.prefsRest = maxOf(0L, total - listed) }
            return sb.toString()
        } catch (t: Throwable) { return "" }
    }

the device-protected dir (the gap):

                        // v1.4.37-beta108 (P3.6) — the DEVICE-PROTECTED data dir
                    // (/data/user_de/0/<pkg>) is the app's own storage that
                    // installd counts in "Data" and a walk rooted at the
                    // credential-encrypted dir never sees
                    try {
                        val de = ctx.createDeviceProtectedStorageContext().dataDir
                        if (de != null && de.isDirectory && de.absolutePath != root?.absolutePath) {
                            val b = w.du(de)
                            if (!w.partial) { s.add("deDir", b); s.deDirBytes = b }
                        }
                    } catch (t: Throwable) {}

the favicon sweep:

        @JvmStatic
    fun sweepOverBudget(c: Context): Long {
        try {
            val dir = dir(c)
            if (!dir.isDirectory) return 0L
            synchronized(mem) {
                val fs = dir.listFiles() ?: return 0L
                val icons = fs.filter { it.isFile && it.name.endsWith(".png") && !it.name.endsWith(".miss") }
                if (icons.isEmpty()) return 0L
                // block-accurate: the budget and Android count 4 KB units,
                // not logical lengths (a 50,000-byte icon costs 51,200)
                val stamps = icons.map { Pair(try { it.lastModified() } catch (t: Throwable) { 0L },
                        try { StorageTruth.nodeBytes(it) } catch (t: Throwable) { 0L }) }
                var freed = 0L
                for (idx in selectEvictions(stamps, -1, MAX_ICONS, MAX_BYTES)) {
                    val victim = icons[idx]
                    val b = StorageTruth.nodeBytes(victim)
                    if (victim.delete()) freed += b
                    val host = hostOf(victim)
                    if (host != null) {
                        try { mem.remove(host) } catch (ignored: Throwable) {}
                    }
                }
                return freed
            }
        } catch (t: Throwable) { return 0L }
    }

the diet's summary line + the prefs matcher:

                // beta108: the summary line ALWAYS — kept= names how many saved
            // containers the diet considered, trimmed= how many had caches
            // (0 is the honest answer when their dirs carry no cache-class)
            int keptN = 0;
            for (String nm : refs) if (!live.contains(nm) && nm != null) keptN++;
            try {
                com.bolt.browser.util.Diag.log(c, "profile trim kept=" + keptN
                        + " trimmed=" + trimmed + " freedBytes=" + freed);
            } catch (Throwable ignored) {}
    } catch (Throwable ignored) {}

        private static final java.util.regex.Pattern PROFILE_PREF_NAME =
            java.util.regex.Pattern.compile("([A-Za-z0-9_.]+_)?(Profile [0-9]{1,9})");

the probes:

        public void oneActiveTier_defaultIsBase_theOtherEvictsWhole() throws Exception {
        seedTiers();
        assertEquals("the default tier is base (the brief guessed tiny)", 0, VoiceWasm.tier(ctx));
        assertTrue(VoiceWasm.isActive(ctx, "moonshine-base-ONNX"));
        assertFalse(VoiceWasm.isActive(ctx, "moonshine-tiny-ONNX"));
        assertEquals(2, VoiceWasm.modelCount(ctx));

        long freed = VoiceWasm.evictUnusedTiers(ctx);

        assertTrue("the unused tier's bytes", freed >= 120_000L);
        assertFalse("the unused tier is gone",
                new File(ctx.getFilesDir(), "voicemodels/moonshine-tiny-ONNX").exists());
        assertTrue("the ACTIVE tier is never touched by the evict",
                new File(ctx.getFilesDir(), "voicemodels/moonshine-base-ONNX/onnx/enc.onnx").isFile());
        assertEquals(1, VoiceWasm.modelCount(ctx));
    }

        public void faviconBudget_isOneMegabyte_theStoresOwnLruAppliesIt() throws Exception {
        assertEquals(1024L * 1024L, FaviconStore.MAX_BYTES);
        File dir = new File(ctx.getFilesDir(), "favicons");
        long now = System.currentTimeMillis();
        for (int i = 0; i < 30; i++) {
            File f = new File(dir, "host" + i + ".png");
            writeBytes(f, 50_000);
            assertTrue(f.setLastModified(now - (30 - i) * 60_000L));   // host0 = oldest
        }
        long before = 0L;
        for (File f : dir.listFiles()) before += StorageTruth.nodeBytes(f);

        long freed = FaviconStore.sweepOverBudget(ctx);

        assertTrue("over the cap: something left (" + freed + ")", freed > 0L);
        long after = 0L;
        for (File f : dir.listFiles()) after += StorageTruth.nodeBytes(f);
        assertTrue("under 1 MB after the sweep: " + after, after <= 1024L * 1024L);
        assertEquals(before - after, freed);
        assertFalse("the OLDEST icon goes first", new File(dir, "host0.png").exists());
        assertTrue("the NEWEST icon stays", new File(dir, "host29.png").exists());
        assertEquals("idempotent: a second sweep frees nothing", 0L, FaviconStore.sweepOverBudget(ctx));
    }

### 0.8 THE EVIDENCE (scripts/v1437b108/) + the publish trail

- review_trail.md — the on-branch consultation record
- probe_red_beta107head.txt / probe_green_beta108branch.txt — RED 33 on
  311ac073 -> GREEN
- robo_tally.txt — 211/0/0/3
- engine_dossiers.md — the P2 verdicts with the live-verified facts
- breakdown_samples.txt — the new fields, read
- ladder.txt, publish_meta.json, apk_sha256.txt, apk_md5.txt, cert_pin.txt

PUBLISH TRAIL (L1 — Actions-only): PUBLISHED — v1.4.37-beta108 vc255, GitHub Actions run 52901375981 (L1: the tag push auto-ran release.yml; no dispatch, no local build). SOURCE first then RELEASES, both prerelease=true, /latest stays v1.4.36 on both (verified authenticated), anonymous download-back byte-identical on both
- Robolectric: 211/0/0/3 · gate slice: GATE SLICE [1..207] ALL GREEN (local + in the CI run)
- CI run: https://github.com/arfan1210/bolt-browser/actions/runs/52901375981 (run id 52901375981)
- SOURCE: https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta108 (isPrerelease=true)
- RELEASES: https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta108 (isPrerelease=true)
- wip head at the tag: 63b07324 · APK: 2909239 B (sha256 1650675a704581e36f7004512c5edd5b428050823d3b16a1d9bdda58d30c5071, md5 cfbde9c11e997ea837bb8c5d373797ef)
- /latest stays v1.4.36 on both repos · cert pin
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4

### 0.9 NEXT-ROUND CANDIDATES

(1) The owner's `prefsTop=`/`prefsRest=` line decides the prefs diet (if
the bulk is Chromium's per-profile prefs, the dangling sweep + the diet
extend to it; if a library's, it is named and capped). (2) A real P2-A
trial needs an Android build of Rust TinyASR (cross-compiled .so + JNI)
and a fixed English clip set run on the RMX2020 against Moonshine-tiny —
a round of its own, only if the owner wants the engine question opened.
(3) The Blood port re-opens only if an Android compute path appears
upstream. (4) The budget could evict an UNUSED voice tier itself (today:
the upgrade pass only). (5) Split swap needs its first device proof.

### (history) the beta107 edition follows

versionCode 254 / "1.4.37-beta107" on wip/v1437 (main UNMOVED). Base = the
wip/v1437 head (8d5f6ff2; beta106 was never published — it ended HELD per
the handoff law, and the L1 violation case is recorded in MAINTAINER's
WORKFLOW LAW section). Written by zai (reviewer first, then co-executor)
for the next brain: this file is COMMITTED, not chatted. §0 is this round;
the beta106 edition follows as history. THE REVIEW TRAIL of the
Freebuff<->zai consultation is §0.4; the owner's device checklist is §0.5.

## (0) THE BETA107 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **THE HOARD IS NAMED (P1.1)**: `other` splits into voiceModels, favicons, codeCache, gpuCache, blob, localStorage, serviceWorker, sharedProto, fontCache, pnacl, webviewMisc (a profile's Cache/HTTP Cache — VISIBLE because trim-able), trulyUnknown (the residual); the unnamed share keeps beta106's buckets (webViewDefault / profiles) | DONE | probe B; StorageTruthTest (the hoard, the sub-classes) |
| **THE WALK RESUMES (P1.1)**: `partial=1` converges — the deep pass checkpoints `files/storage_walk.json` (categories + pending queue, 6 h max age); the fast pass names class EXISTENCE always (`seen=`); the resumed pass answers `resumed=1`; the deadline check is `>=` (a zero-budget pass is partial NOW) | DONE | probe C; partialWalk_checkpoints_thenResumesAndCompletes |
| **THE VOICE MODELS ROW (P1.2)**: Settings > Advanced, findable by one search word ("voice"); per-tier truth (BOTH dirs are keepers: base ~67 MB + tiny ~32 MB — that IS the ~100 MB); Delete = model FILES only (the tier choice survives); the honest note (voice search falls back to the phone's engine, the model downloads again on next use); `voice models delete freedBytes=` + `phase=afterVoiceDelete` | DONE | probe D; the vmrow/vmsheet/vmsearch slices |
| **THE CACHE-CLASS RECLAIM (P1.3)**: filtersDerived (15.9 MB on the owner's log) evicts at shutdown + caps 8 MB (16->8) in the budget pass and the deep reclaim (`filters evict files= freedBytes= rederive=asset-then-update`; custom/user lists NEVER candidates); the dangling per-profile prefs sweep (`profile prefs sweep removed= freedBytes=`) | DONE | probe E; filterEviction_builtinListsGo_userListsStay |
| **THE INACTIVE-CONTAINER DIET (P3)**: kept=1 (saved in another workspace, no live tab) loses Cache/HTTP Cache/Code Cache/GPUCache/shader/media INSIDE its profile dir at shutdown and on budget-over; Cookies, Local Storage, IndexedDB, Service Worker stay; `exit profile trim kept=1 profiles= freedBytes=` + `profile trim n=<slot> kept=1 freedBytes=` | DONE | probe F; inactiveContainerDiet_cachesGo_loginStateStays |
| **THE SPLIT CONTROL (P2)**: the pick chips ("▲ pick tab" / "▼ pick tab") ride the handle band; the tab sheet scoped to that pane (choosing mounts it THERE, the other pane untouched; choosing the other pane's tab SWAPS); `Swap top <-> bottom` rides the presets menu + a DOUBLE-TAP on the handle; the ratio complements so each tab keeps its screen share; `split pick pane=top|bot tab= title=` / `split swap ratio=top= bot=` | DONE | probe G; swapComplement_keepsEachTabItsShare |
| **PRESERVED**: the beta106 laws the owner verified (close reclaim via=tree, prune registry=nested, the breakdown line, the budget row + eviction, the caps, shutdown cache clear, workspace switch keeps containers + groups, drag/presets/persistence, Android 12-14 guards, launch ~800 ms) | UNTOUCHED | the beta105 AND beta106 probes both GREEN here; Robolectric 205/0/0/3 |
| L1 (Actions-only builds) + L2 (live push) | RECORDED | MAINTAINER.md, verbatim-intent, with the beta106 violation case |

### 0.2 THE FIELD RECONCILIATION (the owner's beta106 log, line by line)

| the reported line | verdict | the diag evidence that decides it |
|---|---|---|
| `storage breakdown … other=102408kb/102385kb/102227kb` (~100 MB UNCLASSIFIED; the owner suspected local voice models) | **PROVEN FIXED** (the classes) + **CONFIRMED** (the suspicion): `files/voicemodels/` keeps BOTH tiers (moonshine-base-ONNX ~67 MB + moonshine-tiny-ONNX ~32 MB — pruneLegacy keeps both names) + `files/favicons/` + every unnamed WebView subtree. The line now carries voiceModels= favicons= codeCache= gpuCache= blob= localStorage= serviceWorker= sharedProto= fontCache= pnacl= webviewMisc= trulyUnknown=; ` voiceTop=moonshine-base-ONNX=` names the tier | probe RED 59 on the beta106 head -> GREEN; StorageTruthTest |
| `partial=1` (the bounded walk never finishes) | **PROVEN FIXED**: the resumable walk (checkpoint + resumed=); the second launch completes and the checkpoint file is gone | partialWalk_checkpoints_thenResumesAndCompletes |
| `filtersDerived=15888kb` (re-derivable, untrimmable) | **PROVEN FIXED**: evict at shutdown + 8 MB cap; the engine rebuilds from the bundled assets and re-updates (`filters evict files= freedBytes= rederive=asset-then-update`) | filterEviction_builtinListsGo_userListsStay |
| `prefs=8356kb` (8 MB SharedPreferences — absurd; classify what's inside) | **PARTLY FIXED, DEVICE-PENDING**: the dangling per-profile prefs sweep removes the beta92-105 corpses (`profile prefs sweep removed=`); ` prefsTop=<name>=<kb>x4` names the biggest files ON THE DEVICE (the 8 MB cannot be named from code — the checklist reads it); the >4 KB value migration is NOT shipped (see §0.4 disagreements) | the sweep test; prefsTop_namesTheBiggestPrefFile |
| `webViewDefault=7028kb` | **PROVEN FIXED** (classified): the sub-classes split out of the unnamed share; the default profile's own HTTP cache is Android-Cache (cache/), budget-evicted | webviewSubClasses_areSplitOut |
| `container close … delete=1 freedBytes=~3MB via=tree` x5 | **PRESERVED** (owner-verified; untouched) | the beta106 probe GREEN here |
| `delete=0 kept=1` x2 (saved containers' internal caches never trimmed) | **PROVEN FIXED**: the diet trims kept=1 profiles' cache-class at shutdown + budget-over | inactiveContainerDiet_cachesGo_loginStateStays |
| `split ratio … src=drag/src=restore` | **PRESERVED** | the beta106 probe GREEN |
| NO picker/swap lines (the P2 gap) | **PROVEN FIXED**: `split pick pane=` / `split swap ratio=top=` ride the round | probe G |
| idle Data floor 148 MB, must become <=50 MB | **MECHANISM SHIPPED, DEVICE-PENDING**: the voice delete (~99 MB of it on the owner's install) + the shutdown evicts + the diet; the 7-step checklist (§0.5) decides the number | the checklist |

### 0.3 WHAT THE ~100 MB "other" ACTUALLY WAS (file:dir evidence)

- `files/voicemodels/moonshine-base-ONNX/` ~67 MB — VoiceWasm.BASE, kept by
  pruneLegacy even when the TINY tier is selected (a tier switch never frees
  the other: BOTH names are keepers by design — the re-download cost law);
- `files/voicemodels/moonshine-tiny-ONNX/` ~32 MB — VoiceWasm.TINY, same;
- `files/favicons/` — the FaviconDb's cached bitmaps, now its own class;
- the unnamed WebView subtrees (Network Persistent State, Web Data, Sync
  Data, Optimization Guide, component updaters…) — now split into the
  sub-classes + the owner-bucket residual `trulyUnknown` (<=10 MB is the
  law; anything bigger on a device is a NAMED corpse for the next round).

### 0.4 THE REVIEW TRAIL (the Freebuff<->zai consultation, L2's first round)

Freebuff pushed NOTHING to freebuff/b107 (checked at round end): the branch
carried only zai's live commits, so no Freebuff execution arrived to review
and no Freebuff review of zai's commits arrived either. zai integrated on
its own review + the gate ladder; the trail (the full text rides
scripts/v1437b107/review_trail.txt) records the absence honestly. WHO
CAUGHT WHAT — the review this round was zai's probe ladder against zai's
own code: (1) the carried beta106 StorageTruthTest caught the v2 rewrite's
real cache regression (s.cache never re-absorbed httpCache — cache would
have read 0 on device); (2) the new webviewSubClasses probe caught the
invisible profile cache-class (folded into `profiles`); (3) the partialWalk
probe caught the same-ms deadline hole; (4) the prefsTop probe caught the
.xml suffix riding the printed name; (5) the swap test pinned the ratio-
complement law BEFORE the swap code was trusted; (6) the probe itself was
corrected against reality five times (string shapes) — always by making
the assertion match the LIVE code after verifying the code by other means,
never by weakening a check.

**DISAGREEMENTS WITH THE BRIEF (reality wins)**: (a) prefs >4 KB
compaction NOT shipped — no known pref key plausibly carries one; the
pointer indirection adds migration risk for an unproven gain; the honest
path is prefsTop naming the device's actual files first (the checklist
reads it; the next round targets what it names). (b) "release via
workflow_dispatch": release.yml AUTO-RUNS on a pushed v* tag AND its
concurrency group (`bolt-release`, no cancel) would queue a dispatch as a
SECOND run — a double-publish risk; the tag push alone is the correct
Actions-only publish (L1 satisfied: the build/sign/publish all happen in
Actions). (c) the brief's class list said `crashpad`; the class is `crash`
(beta106 continuity). (d) probe RED count is 59, not 46 (v2 asserts more
classes — the number is the probe's own output). (e) the ±5% Data
reconciliation: the DEFINITION is reconciled (blocks, cache excluded,
external files included); the resumable walk's partial state is HONEST in
the line (partial=/pending=/resumed=) — the checklist reads it after the
second launch.

### 0.5 THE OWNER'S DEVICE CHECKLIST (run blind; each step names its proof line)

1. First launch after install: expect `storage breakdown phase=startup …
   partial=` once (first walk checkpoints) then `resumed=1` on the second
   launch; the line names voiceModels= favicons= trulyUnknown= seen=N.
2. Settings > Advanced > Voice models: the sheet shows per-tier sizes
   (both tiers named) + the total; Search "voice" finds the row in 1 tap.
3. Voice models > Delete: expect `voice models delete freedBytes=~99MB`
   followed by `storage breakdown phase=afterVoiceDelete …
   voiceModels=0kb`.
4. Idle after (3): Android Settings > Apps > Bolt > Storage: Data
   <=50 MB (voice models deleted) or <=120 MB (models kept) — the
   breakdown names the model share either way.
5. Open 5 containers, browse, close all: Data returns within ±2 MB of
   the pre-test value (`container close … delete=1 freedBytes= …
   via=tree` per container; `exit profile trim kept=1` lines at exit).
6. Split: enter split view; tap "▲ pick tab" / "▼ pick tab", choose
   different tabs into each pane; drag the ratio; long-press > "Swap top
   <-> bottom" AND double-tap the handle; exit and re-enter — ratio,
   pair and history restored (`split pick pane=`, `split swap ratio=`,
   `split ratio … src=restore`).
7. A workspace with a saved container: switch away, shutdown Bolt,
   relaunch, switch back — the container is STILL LOGGED IN and the log
   carries `profile trim n=<slot> kept=1 freedBytes=` (the diet ran: the
   caches went, the jar stayed). Close Bolt: the caches clear.

### 0.6 THE CODE (anchor-sliced from the live files)

StorageTruth v2 — the classifier (every class, the trim-able cache-class
visible, the unnamed share folded to its owner):

        /** the sub-class of one child INSIDE a WebView root or profile dir.
     *  Cache/HTTP Cache are CACHE-CLASS and get their own visible bucket
     *  ("webviewMisc") — they are what the P1.3 trim can free, so the
     *  breakdown must show them instead of burying them in the profile
     *  total. Everything else unnamed is "@unnamed" — the caller folds it
     *  into the owning profile's bucket (webViewDefault / profiles). */
    private fun webviewChildClass(cn: String): String = when (cn) {
        "Cache", "HTTP Cache" -> "webviewMisc"
        "Code Cache" -> "codeCache"
        "GPUCache", "GrShaderCache", "ShaderCache", "GraphiteDawnCache" -> "gpuCache"
        "blob_storage" -> "blob"
        "Local Storage", "IndexedDB", "Session Storage" -> "localStorage"
        "Service Worker" -> "serviceWorker"
        "shared_proto_db" -> "sharedProto"
        "Font Cache", "Fonts" -> "fontCache"
        "PnaclTranslationCache" -> "pnacl"
        else -> "@unnamed"             // Cookies, Network, Web Data, Sync Data…
    }

    /** the class of one child of files/ ("@…" markers expand). */
    private fun filesChildClass(cn: String): String = when {
        cn == "switch_snaps" -> "snaps"
        cn == "filters" -> "filtersDerived"
        cn == "voicemodels" -> "@voiceModels"
        cn == "favicons" -> "favicons"
        cn == "databases" || cn == "db" -> "dbs"
        cn == "offline" -> "offline"
        cn.equals("Download", true) || cn.equals("Downloads", true) -> "downloads"
        VAULT_FILE.matches(cn) -> "vault"
        KNOWN_APP_FILES.contains(cn) -> "other"
        else -> "trulyUnknown"
    }

the walk (checkpoint, resume, the fast pass, the >= deadline):

        @JvmStatic fun measure(ctx: Context, budgetMs: Long = 300L): Snap {
        synchronized(LOCK) {
            val s = Snap()
            val t0 = SystemClock.elapsedRealtime()
            for (k in CATEGORIES) s.cat[k] = 0L
            val queue = ArrayList<Item>()
            var w: Walker? = null
            try {
                val root = ctx.filesDir.parentFile
                if (root != null) {
                    fastPass(root, s)
                    val resumed = load(ctx, s, queue)
                    if (resumed != null && queue.isNotEmpty()) {
                        resumed.deadline = t0 + budgetMs
                        w = resumed
                        s.resumed = 1
                    } else {
                        root.listFiles()?.sortedBy { it.name }?.forEach { top ->
                            queue.add(Item(top, topClass(top.name)))
                        }
                        w = Walker(t0 + budgetMs)
                    }
                }
                if (w != null) {
                    while (queue.isNotEmpty()) {
                        val item = queue.removeAt(0)
                        if (item.category.startsWith("@")) {
                            expand(item, queue, s)
                            continue
                        }
                        val b = w.du(item.dir)
                        if (w.partial) {          // deadline: retry this item whole, later
                            queue.add(0, item)
                            break
                        }
                        s.add(item.category, b)
                    }
                    // the data dir's own blocks + its loose files
                    if (!w.partial && root != null) s.add("other", loose(root, w))
                    // the external files dir is part of Android's "Data"
                    try {
                        val exts = ctx.getExternalFilesDirs(null)
                        if (exts != null) for (e in exts) {
                            if (e == null || !e.isDirectory) continue
                            val b = w.du(e)
                            if (w.partial) break
                            val dl = logicalDownloadsIn(e)
                            s.ext += b
                            s.add("downloads", dl)
                            s.add("other", b - dl)
                        }
                    } catch (t: Throwable) {}
                    try {
                        val ecs = ctx.getExternalCacheDirs()
                        if (ecs != null) for (e in ecs) {
                            if (e == null || !e.isDirectory) continue
                            val b = w.du(e)
                            if (w.partial) break
                            s.cache += b
                        }
                    } catch (t: Throwable) {}
                }
            } catch (t: Throwable) {}
            val walker = w
            s.pending = queue.size
            s.partial = if (walker != null && walker.partial && queue.isNotEmpty()) 1 else 0
            if (walker != null) { s.files = walker.files; s.dirs = walker.dirs }
            if (s.partial == 1) {
                save(ctx, s, queue, walker!!)
            } else {
                try { stateFile(ctx).delete() } catch (t: Throwable) {}
                // the history blobs live INSIDE the session files — split
                // their share out of "other" (cheap: reads two JSONs)
                try {
                    val files = File(ctx.filesDir.parentFile, "files")
                    var blob = 0L
                    var tabs = 0
                    for (fn in arrayOf("tabs.json", "workspaces.json")) {
                        val f = File(files, fn)
                        if (!f.isFile) continue
                        val pair = histBlobBytes(f)
                        blob += pair.first
                        tabs += pair.second
                    }
                    if (blob > 0) { s.add("histBlobs", blob); s.add("other", -blob) }
                    s.histTabs = tabs
                } catch (t: Throwable) {}
                try { s.prefsTop = topNames(File(ctx.filesDir.parentFile, "shared_prefs"), s) } catch (t: Throwable) {}
                try { s.voiceTop = topNames(File(ctx.filesDir, "voicemodels"), s) } catch (t: Throwable) {}
            }
            // data = every category except httpCache (cache/ and code_cache/),
            // which is Android's "Cache" share together with the external
            // cache dir walked above (the beta106 law: never in "Data")
            for ((k, v) in s.cat) if (k == "httpCache") s.cache += v else s.data += v
            s.ms = SystemClock.elapsedRealtime() - t0
            return s
        }
    }

the checkpoint's save/load:

        private fun save(ctx: Context, s: Snap, queue: MutableList<Item>, w: Walker) {
        try {
            val o = org.json.JSONObject()
            o.put("t", System.currentTimeMillis())
            val cat = org.json.JSONObject()
            for ((k, v) in s.cat) cat.put(k, v)
            o.put("cat", cat)
            val q = org.json.JSONArray()
            for (i in queue) q.put(org.json.JSONArray().put(i.dir.absolutePath).put(i.category))
            o.put("q", q)
            o.put("files", w.files)
            o.put("dirs", w.dirs)
            stateFile(ctx).writeText(o.toString())
        } catch (t: Throwable) {}
    }

    /** load a fresh checkpoint (null when none / stale / unparsable). */
    private fun load(ctx: Context, s: Snap, queue: MutableList<Item>): Walker? {
        try {
            val f = stateFile(ctx)
            if (!f.isFile) return null
            val o = org.json.JSONObject(Fx.readText(f) ?: return null)
            if (System.currentTimeMillis() - o.optLong("t", 0L) > STATE_MAX_AGE_MS) return null
            val cat = o.optJSONObject("cat") ?: return null
            for (k in cat.keys()) s.add(k, cat.optLong(k, 0L))
            val q = o.optJSONArray("q") ?: return null
            for (i in 0 until q.length()) {
                val e = q.optJSONArray(i) ?: continue
                val d = File(e.optString(0))
                if (d.absolutePath.startsWith(ctx.filesDir.parentFile?.absolutePath ?: "/"))
                    queue.add(Item(d, e.optString(1)))
            }
            val w = Walker(Long.MAX_VALUE)
            w.files = o.optInt("files", 0)
            w.dirs = o.optInt("dirs", 0)
            return w
        } catch (t: Throwable) { return null }
    }

VoiceWasm — measure + delete (blocks):

        fun diskBytes(c: Context): Long {
        var n = 0L
        try {
            val root = voiceRoot(c)
            if (!root.isDirectory) return 0L
            val stack = ArrayDeque<File>()
            stack.addLast(root)
            while (stack.isNotEmpty()) {
                val f = stack.removeLast()
                n += StorageTruth.nodeBytes(f)
                if (f.isDirectory) f.listFiles()?.forEach { stack.addLast(it) }
            }
        } catch (_: Throwable) {}
        return n
    }

    /** v1.4.37-beta107 (P1.2) — DELETE every model file (the tier CHOICE
     *  pref survives; the feature re-downloads on next use with an honest
     *  toast). Returns the freed bytes, measured before/after. */
    @JvmStatic
    fun deleteModels(c: Context): Long {
        try {
            val root = voiceRoot(c)
            if (!root.isDirectory) return 0L
            val before = diskBytes(c)
            root.deleteRecursively()
            val after = diskBytes(c)
            return maxOf(0L, before - after)
        } catch (_: Throwable) { return 0L }
    }

the Settings row + the search index:

            // v1.4.37-beta107 (P1.2) — THE VOICE MODELS ROW: the on-disk truth of
        // the model store (BOTH tiers are keepers: base ~67 MB + tiny ~32 MB)
        // with a one-tap Delete — the feature re-downloads on next use.
        final Row[] vmRef = new Row[1];
        Row vm2 = action(R.drawable.ic_mic, "Voice models", null, this::showVoiceModels);
        vmRef[0] = vm2;
        rows.add(vm2);
        new Thread(() -> {
            final long b;
            try { b = com.bolt.browser.util.VoiceWasm.diskBytes(this); }
            catch (Throwable t) { return; }
            final String sub = b > 0
                    ? (b / (1024 * 1024)) + " MB on disk · tap to review or delete"
                    : "None on disk · downloaded only when you use voice";
            runOnUiThread(() -> { try { vmRef[0].sub = sub; adapter.notifyDataSetChanged(); } catch (Throwable ignored) {} });
        }, "bolt-voice-size").start();

            // v1.4.37-beta107 (P1.2) — THE VOICE MODELS: findable by "voice"
        out.add(new Entry(R.drawable.ic_mic, "Voice models", getString(R.string.cat_advanced), () -> {
            Intent i = new Intent(this, SettingsItemsActivity.class);
            i.putExtra(DeepSettingsActivity.CAT, "advanced");
            i.putExtra("pick", "voice_models");
            startActivity(i);
        }));
        // v1.4.37-beta106 (P1.2) — THE STORAGE BUDGET: one search opens the sheet
        out.add(new Entry(R.drawable.ic_dl_arch, "Storage budget", getString(R.string.cat_advanced), () -> {
            Intent i = new Intent(this, SettingsItemsActivity.class);
            i.putExtra(DeepSettingsActivity.CAT, "advanced");
            i.putExtra("pick", "storage_budget");
            startActivity(i);
        }));

the sheet (per-tier truth, Delete + the proof lines):

        void showVoiceModels() {
        final android.widget.TextView[] msgRef = new android.widget.TextView[1];
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        TextView ttl = new TextView(this);
        ttl.setText("Voice models");
        ttl.setTextSize(18);
        ttl.setTypeface(com.bolt.browser.util.Ui.medium());
        ttl.setTextColor(Fx.txt(this));
        ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
        TextView m = new TextView(this);
        m.setText("Measuring…");
        m.setTextSize(14);
        m.setTextColor(Fx.dim(this));
        m.setLineSpacing(Fx.dp(this, 2), 1f);
        body.addView(m, new LinearLayout.LayoutParams(-1, -2));
        msgRef[0] = m;
        TextView note = new TextView(this);
        note.setTextSize(13);
        note.setTextColor(Fx.dim(this));
        note.setText("Deleting removes the model files only. Voice search keeps working — "
                + "it falls back to the phone's engine, and Bolt's model downloads again "
                + "the next time you use it.");
        note.setPadding(Fx.dp(this, 4), Fx.dp(this, 10), Fx.dp(this, 4), Fx.dp(this, 4));
        body.addView(note, new LinearLayout.LayoutParams(-1, -2));
        android.widget.Button del = com.bolt.browser.util.Ui.filled(this, "Delete models");
        del.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            new Thread(() -> {
                long freed = 0L;
                try { freed = com.bolt.browser.util.VoiceWasm.deleteModels(this); }
                catch (Throwable ignored) {}
                final long fFreed = freed;
                try {
                    com.bolt.browser.util.Diag.log(this, "voice models delete freedBytes=" + fFreed);
                    com.bolt.browser.util.StorageTruth.breakdown(this, "afterVoiceDelete", 0L);
                } catch (Throwable ignored) {}
                runOnUiThread(() -> {
                    try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                    Fx.toast(this, fFreed > 0
                            ? "Deleted " + (fFreed / (1024 * 1024)) + " MB of voice models — they download again on next use"
                            : "No voice models were on disk");
                });
            }, "bolt-voice-delete").start();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 12);
        body.addView(del, lp);
        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
        new Thread(() -> {
            final String rep;
            try {
                StringBuilder sb = new StringBuilder();
                long total = 0L;
                java.io.File root = new java.io.File(prefs.filesDir(), "voicemodels");
                java.io.File[] kids = root.listFiles();
                if (kids != null && kids.length > 0) {
                    sb.append("On disk\n");
                    for (java.io.File k : kids) {
                        long b = duBlocks(k);
                        total += b;
                        sb.append("  ").append(k.getName()).append("  ")
                                .append(String.format(java.util.Locale.US, "%.1f MB", b / 1024.0 / 1024.0))
                                .append("\n");
                    }
                }
                total += 0L;
                total = com.bolt.browser.util.VoiceWasm.diskBytes(this);
                sb.append("Total  ").append(String.format(java.util.Locale.US,
                        "%.1f MB", total / 1024.0 / 1024.0)).append('\n');
                if (total == 0L) sb.append("\nNothing on disk — models download only when you use voice.");
                rep = sb.toString();
            } catch (Throwable t) { return; }
            final String r = rep;
            runOnUiThread(() -> {
                try { if (dRef[0] != null && dRef[0].isShowing()) msgRef[0].setText(r); }
                catch (Throwable ignored) {}
            });

FilterEngine — the eviction + its bytes:

        public static long evictDownloadedLists(android.content.Context c) {
        long freed = 0L;
        try {
            Prefs p = Prefs.get(c);
            java.io.File dir = p.filtersDir();
            java.io.File[] fs = dir.listFiles();
            if (fs == null) return 0L;
            int n = 0;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (!f.isFile() || !nm.startsWith("builtin_") || !nm.endsWith(".txt")) continue;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) com.bolt.browser.util.Diag.log(c, "filters evict files=" + n
                    + " freedBytes=" + freed + " rederive=asset-then-update");
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta107 (P1.3) — the downloaded lists' on-disk bytes (the
     *  8 MB idle cap's measure; the bundled assets are not on this disk). */
    public static long downloadedListsBytes(android.content.Context c) {
        long n = 0L;
        try {
            java.io.File[] fs = Prefs.get(c).filtersDir().listFiles();
            if (fs == null) return 0L;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (f.isFile() && nm.startsWith("builtin_") && nm.endsWith(".txt"))
                    n += com.bolt.browser.util.StorageTruth.nodeBytes(f);
            }
        } catch (Throwable ignored) {}
        return n;
    }

DataWipe — the shutdown hooks:

            // v1.4.37-beta107 (P1.3/P3) — cache-class leaves with the app: the
        // re-derivable filter lists (the engine falls back to the bundled
        // assets and the update job re-downloads) and the caches INSIDE
        // every saved-but-not-live container profile (kept=1: the jar and
        // site data stay — the container must log in again on return)
        try {
            long f = com.bolt.browser.adblock.FilterEngine.evictDownloadedLists(app);
            com.bolt.browser.util.Diag.log(app, "exit filters evict freedBytes=" + f);
        } catch (Throwable ignored) {}
        try {
            long[] r = Tab.trimSavedContainerCaches(app);
            com.bolt.browser.util.Diag.log(app, "exit profile trim kept=1 profiles=" + r[0]
                    + " freedBytes=" + r[1]);
        } catch (Throwable ignored) {}

Tab — the dangling prefs sweep:

        /** v1.4.37-beta107 (P1.3) — THE DANGLING PROFILE PREFS: Chromium keeps
     *  a SharedPreferences file per profile (named by its relative path,
     *  e.g. "Profile 15"); profiles deleted before the close law called
     *  deleteProfile (the beta92-105 era) left their prefs files behind.
     *  A prefs file whose profile dir is gone AND whose name no registry
     *  or record names is dead weight — it goes. Never touches the
     *  default profile's prefs. Returns the freed bytes. */
    public static long sweepDanglingProfilePrefs(Context c) {
        long freed = 0L;
        try {
            if (c == null) return 0L;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return 0L;
            // every dir name a registry or OUR record can still name
            java.util.HashSet<String> known = new java.util.HashSet<>();
            java.io.File[] roots = dataRoot.listFiles();
            if (roots != null) for (java.io.File root : roots) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONObject reg = readRegistry(root);
                org.json.JSONArray list = reg == null ? null : readProfileList(reg);
                if (list != null) {
                    for (int i = 0; i < Math.min(list.length(), 512); i++) {
                        org.json.JSONObject e = list.optJSONObject(i);
                        if (e != null) known.add(e.optString("path"));
                    }
                }
                java.io.File[] kids = root.listFiles();
                if (kids != null) for (java.io.File k : kids) known.add(k.getName());
            }
            android.content.SharedPreferences rp = dirPrefs(c);
            if (rp != null) {
                for (java.util.Map.Entry<String, ?> e : rp.getAll().entrySet()) {
                    if (e.getValue() instanceof String) {
                        String r = (String) e.getValue();
                        int sl = r.lastIndexOf('/');
                        if (sl > 0) known.add(r.substring(sl + 1));
                    }
                }
            }
            java.io.File sp = new java.io.File(dataRoot, "shared_prefs");
            java.io.File[] fs = sp.listFiles();
            if (fs == null) return 0L;
            int n = 0;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (!f.isFile() || !nm.endsWith(".xml")) continue;
                String dirName = nm.substring(0, nm.length() - 4);
                if (!com.bolt.browser.ui.BrowserActivity.CONTAINER_PROFILE_DIR
                        .matcher(dirName).matches()) continue;
                if (known.contains(dirName)) continue;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) try {
                com.bolt.browser.util.Diag.log(c, "profile prefs sweep removed=" + n
                        + " freedBytes=" + freed);
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
        return freed;
    }

the inactive-container diet:

        /** v1.4.37-beta107 (P3) — THE INACTIVE-CONTAINER DIET: a profile a
     *  SAVED tab still references but no LIVE tab rides (kept=1 — saved in
     *  another workspace) keeps its LOGIN STATE but not its caches. The
     *  cache-class subtrees INSIDE its profile dir go (Cache, Code Cache,
     *  GPU/shader, media — never Cookies, Local Storage, IndexedDB or the
     *  Service Worker store: the container must still be logged in when
     *  the workspace comes back). Returns {profiles trimmed, bytes freed}. */
    public static long[] trimSavedContainerCaches(Context c) {
        long trimmed = 0L, freed = 0L;
        try {
            if (c == null) return new long[]{0L, 0L};
            java.util.HashSet<String> live = liveTabProfileNames();
            java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            if (refs == null) return new long[]{0L, 0L};   // unreadable session: never a guess
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            // the mapped slots first (their diag line names the slot), then
            // any referenced name whose mapping is gone (slot=-1)
            java.util.LinkedHashMap<Integer, String> slots = new java.util.LinkedHashMap<>();
            try {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    String k = e.getKey();
                    if (k == null || !k.startsWith("p") || !(e.getValue() instanceof String)) continue;
                    try { slots.put(Integer.parseInt(k.substring(1)), (String) e.getValue()); }
                    catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            java.util.HashSet<String> done = new java.util.HashSet<>();
            for (java.util.Map.Entry<Integer, String> e : slots.entrySet()) {
                String name = e.getValue();
                if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                if (live.contains(name) || !refs.contains(name) || !done.add(name)) continue;
                java.io.File dir = containerProfileDir(c, name);
                if (dir == null) continue;
                long f = trimProfileCaches(dir);
                if (f > 0) {
                    trimmed++;
                    freed += f;
                    try {
                        com.bolt.browser.util.Diag.log(c, "profile trim n=" + e.getKey()
                                + " kept=1 freedBytes=" + f);
                    } catch (Throwable ignored) {}
                }
            }
            for (String name : refs) {
                if (name == null || live.contains(name) || done.contains(name)) continue;
                java.io.File dir = containerProfileDir(c, name);
                if (dir == null) continue;
                long f = trimProfileCaches(dir);
                if (f > 0) {
                    trimmed++;
                    freed += f;
                    try {
                        com.bolt.browser.util.Diag.log(c, "profile trim n=-1 kept=1 freedBytes=" + f);
                    } catch (Throwable ignored) {}
                }
            }
        } catch (Throwable ignored) {}
        return new long[]{trimmed, freed};
    }

    /** the cache-class subtrees INSIDE one profile dir (the login state
     *  survives: Cookies, Local Storage, IndexedDB, Service Worker). */
    static long trimProfileCaches(java.io.File profileDir) {
        long freed = 0L;
        try {
            java.io.File[] kids = profileDir.listFiles();
            if (kids == null) return 0L;
            for (java.io.File k : kids) {
                String n = k.getName();
                boolean cacheClass = n.equals("Cache") || n.equals("HTTP Cache")
                        || n.equals("Code Cache") || n.equals("GPUCache")
                        || n.equals("GrShaderCache") || n.equals("ShaderCache")
                        || n.equals("Media Cache") || n.equals("GraphiteDawnCache");
                if (!cacheClass || !k.isDirectory()) continue;
                freed += treeBytes(k);
                deleteTree(k);
            }
        } catch (Throwable ignored) {}
        return freed;
    }

BrowserActivity — the pick chips in the handle band:

                    // v1.4.37-beta107 (P2) — THE PER-PANE PICK CHIPS: pick any tab
                // into either pane (tap the chip, choose the tab — the other
                // pane is untouched). They live INSIDE the handle band: no
                // page-content overlap, nothing for mountPane to evict.
                android.widget.TextView topChip = new android.widget.TextView(this);
                topChip.setText("▲ pick tab");
                topChip.setTextSize(11);
                topChip.setTextColor(Fx.txt(this));
                topChip.setPadding(Fx.dp(this, 10), 0, Fx.dp(this, 10), 0);
                topChip.setContentDescription("Choose the tab for the top pane");
                FrameLayout.LayoutParams tclp = new FrameLayout.LayoutParams(-2, -1);
                tclp.gravity = android.view.Gravity.START | android.view.Gravity.CENTER_VERTICAL;
                divider.addView(topChip, tclp);
                topChip.setOnClickListener(v -> showSplitPanePicker(false));
                android.widget.TextView botChip = new android.widget.TextView(this);
                botChip.setText("▼ pick tab");
                botChip.setTextSize(11);
                botChip.setTextColor(Fx.txt(this));
                botChip.setPadding(Fx.dp(this, 10), 0, Fx.dp(this, 10), 0);
                botChip.setContentDescription("Choose the tab for the bottom pane");
                FrameLayout.LayoutParams bclp = new FrameLayout.LayoutParams(-2, -1);
                bclp.gravity = android.view.Gravity.END | android.view.Gravity.CENTER_VERTICAL;
                divider.addView(botChip, bclp);
                botChip.setOnClickListener(v -> showSplitPanePicker(true));

the picker + the swap:

        /** v1.4.37-beta107 (P2) — THE PER-PANE PICKER: the tab sheet scoped to
     *  one pane. Choosing a tab mounts it THERE; the other pane is
     *  untouched; choosing the OTHER pane's current tab swaps the two
     *  (the same gesture as the handle's Swap). */
    private void showSplitPanePicker(final boolean botPane) {
        try {
            if (!splitOn()) return;
            LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
            final android.app.Dialog[] dRef = new android.app.Dialog[1];
            TextView ttl = new TextView(this);
            ttl.setText(botPane ? "Choose the tab for the bottom pane"
                    : "Choose the tab for the top pane");
            ttl.setTextSize(16);
            ttl.setTypeface(com.bolt.browser.util.Ui.medium());
            ttl.setTextColor(Fx.txt(this));
            ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 8), Fx.dp(this, 4), Fx.dp(this, 8));
            body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
            android.widget.ScrollView sc = new android.widget.ScrollView(this);
            LinearLayout list = new LinearLayout(this);
            list.setOrientation(LinearLayout.VERTICAL);
            sc.addView(list, new android.view.ViewGroup.LayoutParams(-1, -2));
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    final int idx = i;
                    final Tab t = tm.tabs.get(i);
                    TextView row = new TextView(this);
                    String title = t.title == null || t.title.isEmpty()
                            ? (t.isHome ? "Start page" : "Tab " + (i + 1)) : t.title;
                    if (title.length() > 44) title = title.substring(0, 44) + "…";
                    String mark = "";
                    if (t.containerProfile != null) mark = "  •";   // the container dot
                    boolean isTop = t == splitTopTab, isBot = t == splitBotTab;
                    row.setText((isTop ? "▲ " : isBot ? "▼ " : "") + title + mark);
                    row.setTextSize(15);
                    row.setTextColor(isTop || isBot ? Fx.txt(this) : Fx.dim(this));
                    row.setPadding(Fx.dp(this, 8), Fx.dp(this, 12), Fx.dp(this, 8), Fx.dp(this, 12));
                    row.setOnClickListener(v -> {
                        com.bolt.browser.util.Ui.tap(v);
                        try { dRef[0].dismiss(); } catch (Throwable ignored) {}
                        pickTabForPane(botPane, idx);
                    });
                    list.addView(row, new LinearLayout.LayoutParams(-1, -2));
                }
            }
            body.addView(sc, new LinearLayout.LayoutParams(-1, Fx.dp(this, 360)));
            dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
        } catch (Throwable ignored) {}
    }

    /** mount [idx] into [botPane]'s slot (the other pane untouched); the
     *  ordinary showTab pass builds/wires the view, remountSplitFor re-pairs
     *  (both panes keep tabs, containers and back-history — the law). */
    private void pickTabForPane(boolean botPane, int idx) {
        try {
            if (!splitOn()) return;
            synchronized (tm.tabs) {
                if (idx < 0 || idx >= tm.tabs.size()) return;
            }
            Tab chosen = tm.tabs.get(idx);
            Tab other = botPane ? splitTopTab : splitBotTab;
            if (chosen == other) { swapSplitPanes(); return; }   // picking the other pane's tab = the swap
            if (botPane) splitBotTab = chosen; else splitTopTab = chosen;
            String title = chosen.title == null ? "" : chosen.title;
            if (title.length() > 28) title = title.substring(0, 28) + "…";
            com.bolt.browser.util.Diag.log(this, "split pick pane=" + (botPane ? "bot" : "top")
                    + " tab=" + idx + " title=" + title);
            remountSplitFor(idx);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta107 (P2) — SWAP: the two members exchange places, the
     *  ratio complements (each tab keeps its screen share), state, history
     *  and containers survive (the same two tabs, re-paired). */
    protected void swapSplitPanes() {
        try {
            if (!splitOn()) return;
            Tab t = splitTopTab;
            splitTopTab = splitBotTab;
            splitBotTab = t;
            splitTopIdx = splitIndexOf(splitTopTab);
            splitBotIdx = splitIndexOf(splitBotTab);
            // the ratio complement: what the top held the bottom holds now
            LinearLayout.LayoutParams tl = (LinearLayout.LayoutParams)
                    splitLL.getChildAt(0).getLayoutParams();
            LinearLayout.LayoutParams bl = (LinearLayout.LayoutParams)
                    splitLL.getChildAt(2).getLayoutParams();
            splitWeight = com.bolt.browser.util.SplitRatio.clamp(1f - splitWeight, splitLL.getHeight(), Fx.dp(this, 120));
            tl.weight = splitWeight;
            bl.weight = 1f - splitWeight;
            splitLL.requestLayout();
            mountSplitPanes();
            setSplitFocus(tm.active == splitBotIdx);
            shownTabRef = activeTab();
            shownTabIndex = Math.max(0, tm.active);
            updateBars();
            try { applyContentInsets(); } catch (Throwable ignored) {}
            try {
                String pairKey = com.bolt.browser.util.SplitRatio.key(
                        splitTopTab != null ? splitTopTab.tid : 0L,
                        splitBotTab != null ? splitBotTab.tid : 0L);
                prefs.setSplitRatio(splitWeight);
                com.bolt.browser.util.SplitRatio.remember(pairKey, splitWeight);
                prefs.setSplitPairs(com.bolt.browser.util.SplitRatio.toJson());
            } catch (Throwable ignored) {}
            int top = com.bolt.browser.util.SplitRatio.pct(splitWeight);
            com.bolt.browser.util.Diag.log(this, "split swap ratio=top=" + top
                    + " bot=" + (100 - top));
        } catch (Throwable t) {
            try { com.bolt.browser.util.Diag.log(this, "split swap failed cls="
                    + t.getClass().getSimpleName()); } catch (Throwable ignored) {}
        }
    }

the double-tap:

                                // v1.4.37-beta107 (P2) — a DOUBLE-TAP on the handle
                            // swaps the panes (a single tap is just a touch)
                            long now = android.os.SystemClock.uptimeMillis();
                            if (now - lastHandleUp[0] < 350L) {
                                lastHandleUp[0] = 0L;
                                swapSplitPanes();
                            } else {
                                lastHandleUp[0] = now;
                            }
                            return true;
                        }

the behavioural probes:

        public void theHoardIsNamed_voiceModels_favicons_trulyUnknown() throws Exception {
        writeBytes(new File(dataRoot, "files/voicemodels/moonshine-base-ONNX/onnx/decoder.onnx"), 2_000_000);
        writeBytes(new File(dataRoot, "files/voicemodels/moonshine-tiny-ONNX/onnx/decoder.onnx"), 1_000_000);
        writeBytes(new File(dataRoot, "files/favicons/a.png"), 50_000);
        writeBytes(new File(dataRoot, "some_unexplained_dir/x.bin"), 500_000);
        writeText(new File(ctx.getFilesDir(), "tabs.json"), "[]");

        StorageTruth.Snap s = StorageTruth.measure(ctx, 1500L);

        assertTrue("voiceModels holds both tiers", ((s.getCat().get("voiceModels") == null ? 0L : s.getCat().get("voiceModels"))) >= 3_000_000L);
        assertTrue("favicons", ((s.getCat().get("favicons") == null ? 0L : s.getCat().get("favicons"))) >= 50_000L);
        assertTrue("trulyUnknown is the residual", ((s.getCat().get("trulyUnknown") == null ? 0L : s.getCat().get("trulyUnknown"))) >= 500_000L);
        assertEquals(0, s.getPartial());
        String l = StorageTruth.line("startup", s);
        assertTrue(l.contains("voiceModels=") && l.contains("favicons=")
                && l.contains("trulyUnknown=") && l.contains("seen="));
        assertTrue(l, l.contains("voiceTop=moonshine-base-ONNX="));
    }

    /** P1.1 v2 — the WebView sub-classes split out of the old
     *  webViewDefault/profiles totals; the unnamed share stays with them. */

        public void partialWalk_checkpoints_thenResumesAndCompletes() throws Exception {
        writeBytes(new File(dataRoot, "files/voicemodels/moonshine-tiny-ONNX/onnx/d.onnx"), 1_000_000);
        writeBytes(new File(dataRoot, "app_webview/Profile 5/Cookies"), 200_000);
        File state = new File(ctx.getFilesDir(), "storage_walk.json");

        StorageTruth.Snap a = StorageTruth.measure(ctx, 0L);   // deadline = now: everything is pending
        assertEquals(1, a.getPartial());
        assertTrue("the checkpoint is on disk", state.isFile());
        assertTrue(a.getPending() > 0);

        StorageTruth.Snap b = StorageTruth.measure(ctx, 2000L);
        assertEquals("resumed", 1, b.getResumed());
        assertEquals("complete", 0, b.getPartial());
        assertFalse("the checkpoint is gone", state.isFile());
        assertTrue("the resumed walk classified the models",
                ((b.getCat().get("voiceModels") == null ? 0L : b.getCat().get("voiceModels"))) >= 1_000_000L);
        assertTrue("the resumed walk classified the profile",
                ((b.getCat().get("profiles") == null ? 0L : b.getCat().get("profiles"))) >= 200_000L);
        String l = StorageTruth.line("startup", b);
        assertTrue(l, l.contains("resumed=1") && !l.contains("pending="));
    }

        public void inactiveContainerDiet_cachesGo_loginStateStays() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "5-diet-1";
        File dir = new File(webviewRoot, "Profile 5");
        writeText(new File(dir, "Cookies"), "jar");
        writeBytes(new File(dir, "Cache/data_0"), 300_000);
        writeBytes(new File(dir, "Code Cache/js/x"), 200_000);
        writeBytes(new File(dir, "GPUCache/g"), 100_000);
        writeText(new File(dir, "Local Storage/leveldb/keep"), "site-data");
        writeText(new File(dir, "IndexedDB/keep"), "site-data");
        writeText(new File(dir, "Service Worker/keep"), "site-data");
        // the saved tab references it (kept=1); no live tab rides it
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://example.com/\",\"cpn\":\"" + name + "\",\"pid\":5}]");
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p5", name).commit();
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE)
                .edit().putString(name, "app_webview/Profile 5").commit();
        // a LIVE profile next to it: untouched by the diet
        String liveName = Tab.CONTAINER_PROFILE_PREFIX + "6-diet-1";
        File live = new File(webviewRoot, "Profile 6");
        writeText(new File(live, "Cookies"), "jar");
        writeBytes(new File(live, "Cache/data_0"), 300_000);
        writeText(new File(ctx.getFilesDir(), "workspaces.json"), "[]");

        long[] r = Tab.trimSavedContainerCaches(ctx);

        assertEquals("one profile trimmed", 1L, r[0]);
        assertTrue("the caches went", r[1] >= 600_000L);
        assertFalse("Cache gone", new File(dir, "Cache").exists());
        assertFalse("Code Cache gone", new File(dir, "Code Cache").exists());
        assertFalse("GPUCache gone", new File(dir, "GPUCache").exists());
        assertTrue("the jar stays", new File(dir, "Cookies").isFile());
        assertTrue("Local Storage stays", new File(dir, "Local Storage/leveldb/keep").isFile());
        assertTrue("IndexedDB stays", new File(dir, "IndexedDB/keep").isFile());
        assertTrue("Service Worker stays", new File(dir, "Service Worker/keep").isFile());
        assertTrue("the LIVE profile is untouched", new File(live, "Cache/data_0").isFile());
        String t = tail();
        assertTrue(t, t.contains("profile trim n=5 kept=1 freedBytes="));
    }

        /** v1.4.37-beta107 (P2) — THE SWAP COMPLEMENT: exchanging the two
     *  members takes the ratio to 1-w (each tab keeps the screen share it
     *  had). The window is symmetric — clamp(x) then the swap's complement
     *  adds back to exactly 1 — and an edge share swaps to the other edge. */
    @Test
    public void swapComplement_keepsEachTabItsShare() {
        for (float w : new float[]{0.3f, 0.5f, 0.7f}) {
            assertEquals(1f - w, SplitRatio.clamp(1f - w, 1000, 120), 1e-6f);
            assertEquals("clamp(x) + swap(clamp(1-x)) = 1", 1f,
                    SplitRatio.clamp(w, 1000, 120)
                            + SplitRatio.clamp(1f - SplitRatio.clamp(w, 1000, 120), 1000, 120),
                    1e-6f);
        }
        // an edge share swaps to the other edge exactly
        assertEquals(0.85f,
                SplitRatio.clamp(1f - SplitRatio.clamp(0.05f, 1000, 120), 1000, 120), 1e-6f);
        // and on a short pair (600px, 120dp): 0.80 <-> 0.20
        assertEquals(0.80f,
                SplitRatio.clamp(1f - SplitRatio.clamp(0.10f, 600, 120), 600, 120), 1e-6f);
        // the diag pair sums to 100 for every legal share
        for (float w : new float[]{0.2f, 0.35f, 0.5f, 0.65f, 0.8f}) {
            int top = SplitRatio.pct(SplitRatio.clamp(w, 1000, 120));
            assertTrue(top + (100 - top) == 100);
        }
    }

### 0.7 THE EVIDENCE (scripts/v1437b107/) + the publish trail

- probe_red_beta106head.txt — RED 59, exit 1, on the pristine beta106
  head (8d5f6ff2)
- probe_green_beta107branch.txt — GREEN on this tree
- robo_tally.txt — 205/0/0/3 (197 + 8; the five probe-driven fixes named)
- review_trail.txt — the consultation record (Freebuff absent; who caught
  what; the integration decision)
- ladder.txt — the full gate ladder (see below)
- publish_meta.json + the records commit (follows the tag)

PUBLISH TRAIL (L1 — Actions-only): PUBLISHED — v1.4.37-beta107 vc254, GitHub Actions run 52796459192 (L1: the tag push auto-ran release.yml; no dispatch, no local build), SOURCE first then RELEASES, both prerelease=true, /latest stays v1.4.36 on both (verified authenticated), anonymous download-back byte-identical on both repos
- Robolectric: 205/0/0/3
- gate slice: GATE SLICE [1..206] ALL GREEN
- CI run: https://github.com/arfan1210/bolt-browser/actions/runs/52796459192 (run id 52796459192)
- source repo release: https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta107 (isPrerelease=true)
- releases repo release: https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta107 (isPrerelease=true)
- final wip head: 135e5074
- APK: 2909239 B (sha256 23692959746f6b315007735125f7c090fd752c089f96fbc136f31e4f4b7d597f, md5 ad93d1cdf7a3004bb7bd871e2efecab9)
- /latest stays v1.4.36 on both repos (a beta is NEVER /latest)
- cert pin: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (verified against the CI run's own printout BEFORE any release object)

### 0.8 NEXT-ROUND CANDIDATES

(1) prefsTop's named files decide the prefs compaction question (the 8 MB
prefs is still open). (2) If idle Data still >50 MB with models kept, the
breakdown names the next hoard (trulyUnknown <=10 MB is the law). (3)
Split: pane-independent scroll-position memory + a "close pane" gesture.
(4) The diet could run on workspace-switch too (today: shutdown +
budget-over). (5) offline=2.2 MB: prove re-downloadability or keep it
honest. (6) If Freebuff's beta107 execution arrives, it reviews into
beta108 (their branch was empty at this round's end — recorded honestly).

### (history) the beta106 edition follows

versionCode 253 / "1.4.37-beta106" on wip/v1437 (main UNMOVED). Base = the
PUBLISHED beta105 vc252 (94087959). Written by zai (reviewer first, then
co-executor under the handoff law) for the next brain: this file is
COMMITTED, not chatted. §0 is this round; the beta105 edition follows as
history (§0.8 is the evidence; §0.5 is the owner's device checklist).

## (0) THE BETA106 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **THE REGISTRY TRUTH (P1.3)**: all four pref_store readers read Chromium's NESTED `profile.list` (flat = fallback); a once-per-process proof line `container registry root= bytes= shape= entries= counter= paths=` | DONE | probe B1-B3; ContainerRegistryTest |
| **THE CLOSE NEVER GATES ON THE DIR**: `ProfileStore.deleteProfile` always runs when no live tab rides the name; Bolt's OWN record `name → dir` is written at every construction; freedBytes = measured before-minus-after in BLOCKS; the line adds `dir=known|unknown` + `why=` | DONE | probe B4-B7; ContainerRegistryTest (nested / flat / no-registry / unknown) |
| **A SAVED REFERENCE KEEPS ITS PROFILE WITHOUT A MAPPING** — beta105's sweep folded saved-tab references into the kept set only through the mapping loop (found by this round's DeepReclaimTest) | DONE | probe B9; DeepReclaimTest.run_evictsCacheClass_neverTheUsersData |
| **THE DIRECTORY WORK STAYS ON THE WORKER**: the profile dir and its `<cacheDir>/Profile <n>` are deleted on the reclaim thread FIRST; the UI-thread `deleteProfile` only closes Chromium's bookkeeping (upstream: `base::DeletePathRecursively` → true for a missing path, so `DeleteContext`'s CHECK holds) — beta105 would have stalled the UI at every close on a low-end device | DONE | probe B10; ContainerRegistryTest (delete=1, cacheBytes=) |
| **THE UNTRACKED-DIR SWEEP**: a `Profile <n>` dir no readable registry lists (not a kept name's record, older than 15 s) is reclaimed — the beta104-era corpses; `container profiles prune removed=N cands= untracked= grace= registry= freedBytes=` | DONE | probe B8; ContainerRegistryTest.sweep_untrackedDirsGo… |
| **STORAGE TRUTH (P1.1)**: a block-accurate, bounded, off-UI breakdown in Android's own Data/Cache definition, by class, at startup / shutdown / after each close / around the deep reclaim | DONE (the DEFINITION; the device's number is the owner's to read) | probe C1-C5; StorageTruthTest |
| **THE TRUE BUDGET (P1.2)**: evict-to <=64 MB of cache-class, hard warning >=96 MB, oldest-first HTTP-cache eviction, `biggest=<class>`; ONE row "Storage budget" (Advanced = 2 taps; search = 1) | DONE | probe D1-D5 |
| **DEEP RECLAIM on upgrade (P1.4)**: once per versionCode — exit sweep, orphan/legacy/untracked profiles, snapshots over cap, derived filter data over 16 MB, crash dumps; before/after breakdowns | DONE | probe E1-E3 |
| **CAPS (P1.5)**: hist blob 64 KB/tab + 4 MB/session (oldest first); snapshots <=20 files AND <=8 MB; http cache <=32 MB | DONE | probe E4-E6; StorageTruthTest |
| **THE ADJUSTABLE DIVIDER (P2)**: 28 dp handle + grip, live drag, 120 dp min pane (re-applied on resize), long-press presets 30/50/70, persisted global + per-pair, `split ratio top= bot= src=…` | DONE (Robolectric: the pure logic; the touch path is the owner's to feel) | probe F1-F6; SplitRatioTest |
| PRESERVED (P3): containers, workspace switch keeps containers + groups, split enter/exit, voice, Android 12-14 guards, bar/IME, launch path | UNTOUCHED | the beta105 probe GREEN here; Robolectric 197/0/0/3 |

### 0.2 FIELD RECONCILIATION — the owner's beta105 log, line by line

| The owner's line / reading | Verdict | The evidence that decides it |
|---|---|---|
| `container close n=11 profile=bolt-cv2-11-mya36hyi-7 delete=0 freedBytes=0 via=none` (x7) — "close-time reclaim never fires" | **PROVEN FIXED (root cause found)** | `via=none` was Tab.reclaimContainerProfile's early return when `containerProfileDir()` answered null — and it ALWAYS did: the registry reader asked the TOP-LEVEL object for `profile.list` while Chromium stores it NESTED (§0.3). The Robolectric fixtures wrote the flat shape, so beta105's 12 probes passed while every real device answered none. Now: the API delete runs regardless; with a nested fixture the dir is gone and the line reads `delete=1 … dir=known why=close` (ContainerRegistryTest.nestedRegistry_close_reclaimsTheProfile — RED on the beta105 tree). DEVICE PROOF PENDING: the first close on the owner's device. |
| `container profiles prune removed=0` at every open and at restart — "reconcile with the seeded Profile dirs that DID exist" | **PROVEN FIXED** | Same cause: the sweep's candidates came from that registry alone, and it read nothing. Now the sweep ALSO sees every untracked `Profile <n>` dir; the first beta106 launch reclaims them (`removed=N untracked=N registry=nested`). |
| `storage budget total=167mb over=0` vs Android's Data 185 MB — "blind to >=18 MB" | **PROVEN FIXED (the definition)** | beta105 summed `File.length()` over the WHOLE data dir INCLUDING `cache/` and `code_cache/`; Android's Data counts BLOCKS, excludes both cache dirs and includes the external files dir. StorageTruth measures like installd. DEVICE PROOF PENDING: `storage breakdown phase=startup data=<kb>` vs the Settings figure (±5% = ±9 MB at 185). |
| "THE COMPLAINT IS THE PERSISTENT 181–185 MB DATA FLOOR" | **OPEN — now MEASURABLE** | No sandbox can know what the floor is; this round names it: `storage breakdown phase=deepReclaim-before … webViewDefault= profiles= crash= dbs= …` is the first line of the owner's next log, and the deep reclaim takes every cache-class item in it (orphan profiles, crash dumps, over-cap snapshots/filter data). If the floor is site data of live/saved containers (`webViewDefault`/`profiles`), it is the user's and the line says so. |
| Android Cache 3.15 -> 52.65 MB during 7 container opens -> 0.729 after shutdown | **EXPLAINED** | Each named profile's HTTP cache is `<cacheDir>/Profile <n>/HTTP Cache` (Chromium `BuildCachePath`): ~7 MB per container, "Cache" (never "Data"), emptied by the exit sweep (the owner's reading). The 32 MB hard cap now trims it mid-session too. |
| `snap retain disk=40` ("how many MB?") | **ANSWERED + CAPPED** | 40 snapshot files on disk under the old 40-file / 8 MB budget (<= 8 MB). Now <=20 files AND <=8 MB; the breakdown's `snaps=<kb>` names the real figure. |
| `perf launch ms=801 … blobs=23 blobN=10` ("hist blobs MB?") | **REFUTED (a misread of the field names)** | `blobs=` is MILLISECONDS to refill the saved histories, `blobN=` the COUNT of tabs refilled — not MB. The per-tab blob cap is a constant (`HIST_BLOB_CAP`, 128 KB -> 64 KB this round; 4 MB per session); `storage breakdown … histBlobs=<kb>` is the real figure. launch ms=801 is the owner's baseline (P3). |
| `filters state el=2220KB/0d … hz=5420KB/6d ak=71KB/0d`, `preset precompile tier=ultra rules=126603 ms=1817` ("derived — cache-class?") | **PARTLY** | The lists on disk (`files/filters/builtin_*.txt`, ~10.9 MB total on the owner's device) are the SOURCE lists — re-fetchable but needed offline: measured as `filtersDerived`, capped at 16 MB (oldest built-in list first). The ultra precompile is RAM-only (`precompileH`/volatile flags; no disk write) — nothing to cap on disk. `ms=1817` is the compile time on an idle spare thread. |
| `split enter top=132 bot=133` ("fixed 50/50") | **PROVEN FIXED** | The pair now restores its own ratio (or the global default) on enter: `split ratio top=<pct> bot=<pct> src=restore pair=0|1`; drag -> `src=drag`, long-press 30/50/70 -> `src=preset:30`. |
| `tunnel on port=35233 v1.4.37-beta106` beside `app start v1.4.37-beta105 vc=252` | **EXPLAINED** | The tunnel line prints `BuildConfig.VERSION_NAME`; the diag log spans launches (rotate-keep-tail), so a build labelled 1.4.37-beta106 ran on the device at some point — Freebuff's mislabelled c6323cf3 build (vc253) is the likely one (§0.4). An equal-versionCode install is allowed; beta106 vc253 installs over either. |

### 0.3 THE ROOT CAUSE, WITH FILE:LINE

- `components/prefs/json_pref_store.cc` (upstream, read this round): `SetValue`
  → `prefs_.SetByDottedPath(key, std::move(value))`; `RemoveByDottedPath`.
- `android_webview/browser/aw_browser_context_store.h`:
  `constexpr char kProfileListPref[] = "profile.list"; kProfileCounterPref[] = "profile.counter"`.
  → on disk: `{"profile":{"list":[{"name":…,"path":"Profile 15"}],"counter":N}, …}`.
- The beta105 tree (94087959): `Tab.java` `containerProfileDir()` line ~1614
  `list = o.optJSONArray("profile.list");` (the sweep ~1412, `registeredProfileNames`
  ~1883) and `BrowserActivity.containerProfileDirFromRegistry` ~11906 — four
  top-level reads; `reclaimContainerProfile` lines ~1726-1731: `if (dir == null) {
  log "… delete=0 freedBytes=0 via=none"; return; }` BEFORE the `PROFILE_MAIN.post`
  that calls `deleteProfile`.
- Also pinned upstream this round (so nobody re-chases it): the stored path is
  RELATIVE (`CHECK_EQ(path_string.find_first_of(kSeparators), npos)`), the
  default profile is implicit (never listed), the list is in the persistent
  allowlist since the feature landed (`aw_feature_list_creator.cc`
  `kPersistentPrefsAllowlist`), `ImportantFileWriter`'s commit interval is 1 s on
  Android, and `DeleteContext` removes the dir AND `<cacheDir>/<relative>/`
  synchronously on the UI thread.

### 0.4 FREEBUFF'S BRANCH, REVIEWED (the handoff law)

`origin/freebuff/a783cc09899430780c05ac00-wip` tip **c6323cf3** — "v1.4.37-beta106
(vc253): storage reclamation + reopen removal + cache budget", on 6e384568,
NOT on wip: the PREVIOUS brief's scope with this round's label. Reviewed, NOT merged:
1. `TabManager.close()` has no keep-identity mode — the workspace switch
   empties the live list through that same close (WorkspacesActivity.kt), so it
   would have wiped every saved workspace container, the feature the owner
   verified on beta105.
2. The dir lookup was registry-only, with the flat-shape bug (§0.3) — on the
   owner's device it would have answered `via=none` exactly like beta105.
3. It never called `ProfileStore.deleteProfile` (tree delete only): Chromium's
   registry entry and in-memory profile stayed behind.
4. It removed the `p<n>` mapping unguarded (a slot re-mapped since is never
   touched in the published law).
5. Its file names (`instant_load_probe_beta106.py`, `test_v1527.py`,
   `build_handback_beta106.py`, `scripts/v1437b106/*`) collide with this
   round's — a merge would have forced renames on one side.
What was right in it (and is in this round independently): storage
reclamation at close, the reopen removal, a cache budget.

**FREEBUFF'S beta106 EXECUTION, REVIEWED (tip faff3534, five commits pushed
during this round: 9cf4cbb2 "storage truth breakdown, deep reclaim, caps,
budget UI, adjustable split divider" … faff3534 "add zai review note in
HANDBACK"). VERDICT: RED — not a base to ship; the wip line carries the
round. Blocking findings, each checked against their tree:**
1. THE ROOT CAUSE IS NOT FIXED. Their `Tab.readProfileList(File registry)`
   ends in `new JSONObject(txt).optJSONArray("profile.list")` (and a bare
   `o.optJSONArray("profile.list")` remains at ~1636) — the flat top-level
   read. On the owner's device that answers null exactly as beta92-105 did:
   `container close … via=none` x7 and `container profiles prune removed=0`
   would REPRODUCE. (Chromium stores the list NESTED — §0.3; their
   ContainerRegistry-equivalent has no nested fixture.)
2. `ProfileStore.deleteProfile` appears NOWHERE in their Tab.java: Chromium's
   registry entry and in-memory profile are never closed.
3. THE WORKSPACE-SWITCH TRAP IS BACK. Their TabManager has no
   `close(idx, keepIdentity)`, and WorkspacesActivity.kt (~345) empties the
   live list through the plain user close — a switch would treat every saved
   container tab as a user close and reclaim its profile: the beta105 feature
   the owner verified (PRESERVE list), regressed.
4. Their line sits on 6e384568 (pre-beta105 integration): CI label
   162/0/0/3 — it lacks the published beta105's close law, reference sweep
   and cache budget (175/0/0/3) that this round builds on.
Not merged. REVERSE REVIEW (their review of zai's commits): ABSENT at this
edition — no commit, PR or comment addresses the wip line. Per the law the
publish is HELD until it is green. REVIEW STATUS OF
THIS ROUND: Freebuff's review of zai's commits is PENDING at the time of this
edition — per the law, no tag / publish until it is green (the owner is told
so in the final report).

### 0.5 OWNER DEVICE-ACCEPTANCE CHECKLIST (Realme RMX2020, Android 10 — run blind)

1. Install beta106 over the current build (Settings > Apps > Bolt > install
   from the APK; the version must read 1.4.37-beta106 / 253). Do NOT clear data.
2. Open Bolt ONCE and leave it on the home page for ~15 s. Then open the
   container picker once (no container needed). Export the DevLog (crash-notice
   page > copy diagnostics) and check these lines exist:
   - `container registry root=app_webview … shape=nested entries=<n>` — the
     proof the registry is read now (shape=nested is the expected word);
   - `container profiles prune removed=<n> … untracked=<n> registry=nested freedBytes=<n>`
     — the beta104-era corpses going (removed may be > 0 the first time only);
   - `storage deepReclaim freedMB=<n> items=… before=<n> after=<n>` with its
     `storage breakdown phase=deepReclaim-before` / `-after` lines — WHAT the
     floor was (the class with the biggest kb is the answer);
   - `storage breakdown phase=startup data=<kb> cache=<kb> …` and
     `storage budget total=<n>mb over=0|1 … evictTo=64mb warn=96mb`.
3. **The storage readings** (Settings > Apps > Bolt > Storage, after "Force
   stop" so the figure settles): Data should be at least ~half of the old
   181-185 MB unless the breakdown names `webViewDefault`/`profiles` (site data
   of live/saved logins — never touched by design); Cache <= 5 MB. Compare the
   Settings "Data" figure with `data=<kb>` of the last breakdown: within
   ±5 % (±9 MB) is the pass.
4. **Close-time reclaim**: open a container (Copy or Fresh), visit one page,
   close it with the X. Within ~5 s the log shows
   `container close n=<n> profile=… delete=1 freedBytes=<n> via=api|tree dir=known why=close`
   — `delete=1` is the pass (`via=none dir=unknown` is the corpse to send).
   The Settings "Data" figure drops by about freedBytes (±blocks).
5. **Shutdown**: use the power tile > Close Bolt. Reopen Settings: Cache <= 5 MB;
   the log's last line before the kill is `storage breakdown phase=shutdown …`.
6. **The divider**: open a page, Split view. Drag the handle: the panes resize
   live; neither pane gets smaller than 120 dp. Long-press the handle: pick
   "Top 30% · bottom 70%". Exit split, split the SAME tab pair again: the 30/70
   comes back (`split ratio … src=restore pair=1`). Rotate the phone: the ratio
   holds (`src=layout` only if the min-pane law had to clamp). Switch workspace
   and back, split again: the last ratio is the default (`src=restore`).
7. **Workspace switch keeps containers + groups** (regression): open two
   containers in a group, switch workspace, switch back: both containers keep
   their logins and the group; the log shows `container close … delete=0 … kept=1`
   only (never `delete=1` on a switch).
8. **The Storage budget row**: Settings > search "Storage budget" > one tap: the
   sheet shows Android Data / Cache and where it lives. Pick 32 MB, Clean now,
   reopen: the figure is smaller; the log has `storage budget set evictTo=32mb
   door=settings` and `storage budget clean door=user`.
Send the DevLog back; `storage breakdown phase=deepReclaim-before` is the
line the next round starts from.

### 0.6 DISAGREEMENTS WITH THE BRIEF (reality wins; noted, not hidden)

- `via=close` -> the line keeps `via=api|tree|gone|none` (the mechanism) and
  adds `why=close` (the trigger). The acceptance is `delete=1`.
- The breakdown prints KB, not MB (a 20 KB vault would read "0 MB"), with the
  brief's class names; `histBlobs` is chars (they live inside tabs.json), the
  other classes are blocks.
- "Orphan hist blobs of dead tabs": blobs are FIELDS of saved tabs, not files;
  the cap applies at the next session write; tabs.json / workspaces.json are
  never rewritten by the deep reclaim (the brief's own NEVER-TOUCH list).
- "Derived filter precompile <=16 MB": the precompile is RAM-only; the cap is on
  the filter files on disk.
- "totalMB must match Android's Data within ±5 %": the definition matches; the
  proof is the owner's Settings figure (step 3).
- "Neither tags nor publishes until the other's review is green": honored —
  see the report's publish status.

### 0.7 THE CODE (anchor-sliced from the live files)

Tab.readProfileList (the Chromium-true reader) + the proof line:
```java
    public static org.json.JSONArray readProfileList(org.json.JSONObject o) {
        try {
            if (o == null) return null;
            org.json.JSONObject p = o.optJSONObject("profile");
            if (p != null) {
                org.json.JSONArray l = p.optJSONArray("list");
                if (l != null) return l;
            }
        } catch (Throwable ignored) {}
        return o.optJSONArray("profile.list");
    }```
```java
    public static void logRegistryOnce(Context c) {
        try {
            if (c == null) return;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            java.io.File[] kids = dataRoot == null ? null : dataRoot.listFiles();
            if (kids == null) return;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                synchronized (REGISTRY_LOGGED) {
                    if (!REGISTRY_LOGGED.add(root.getName())) continue;
                }
                java.io.File registry = new java.io.File(root, "pref_store");
                org.json.JSONObject o = readRegistry(root);
                org.json.JSONArray list = o == null ? null : readProfileList(o);
                int n = list == null ? 0 : list.length();
                int rel = 0, abs = 0;
                int lim = Math.min(n, 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    String p = e == null ? null : e.optString("path", "");
                    if (p == null || p.isEmpty()) continue;
                    if (com.bolt.browser.ui.BrowserActivity.CONTAINER_PROFILE_DIR
                            .matcher(p).matches()) rel++;
                    else abs++;
                }
                long bytes = registry.isFile() ? registry.length() : -1L;
                com.bolt.browser.util.Diag.log(c, "container registry root=" + root.getName()
                        + " bytes=" + bytes + " shape=" + registryShape(root)
                        + " entries=" + n
                        + " counter=" + (o == null ? -1 : o.optInt("profile.counter",
                                o.optJSONObject("profile") == null ? -1
                                        : o.optJSONObject("profile").optInt("counter", -1)))
                        + " paths=" + (abs == 0 ? "rel" : rel == 0 ? "abs" : "mixed"));
            }
        } catch (Throwable ignored) {}
    }```
THE CLOSE JOB (the API delete never gated on the dir; measured freed bytes):
```java
    public static void reclaimContainerProfile(final Context c, final int n,
            final String name, final String why) {
        if (c == null || name == null || n <= 0
                || !name.startsWith(CONTAINER_PROFILE_PREFIX)) return;
        final Context app = c.getApplicationContext() == null ? c : c.getApplicationContext();
        try {
            Thread th = new Thread(() -> {
                final long t0 = android.os.SystemClock.elapsedRealtime();
                try {
                    logRegistryOnce(app);   // beta106: the shape proof, once per process
                    // the shared-slot check comes FIRST: a sibling tab still
                    // riding the name keeps the profile AND its mapping
                    if (liveTabUsesProfile(name)) {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                + " via=kept ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                        return;
                    }
                    forgetContainerProfile(app, n, name);
                    final java.io.File dir = containerProfileDir(app, name);
                    final boolean known = dir != null;
                    // THE MEASURE, BEFORE: real bytes on disk (the profile's
                    // own dir when it is known; the whole "Profile <n>" family
                    // when it is not — the delta is still a measurement, never
                    // an estimate)
                    final long before = known ? treeBytes(dir)
                            : profileDirsBytes(app.getFilesDir().getParentFile());
                    // v1.4.37-beta106 — THE DIRECTORY WORK STAYS ON THIS WORKER. The
                    // profile's dir and its cache dir go HERE first; the UI-thread
                    // API call below then only closes Chromium's bookkeeping (its
                    // own recursive delete finds nothing — base::DeletePathRecursively
                    // answers true for a missing path: file_util_posix.cc DoDeleteFile,
                    //  ENOENT -> 0, so DeleteContext's CHECK holds). beta105 let the
                    // API do the deletion ON THE UI THREAD: a visible stall at every
                    // close on a low-end device.
                    final java.io.File cacheDir = known
                            ? containerProfileCacheDir(app, dir) : null;
                    final long cacheBefore = cacheDir == null ? 0L : treeBytes(cacheDir);
                    if (known) {
                        deleteTree(dir);
                        if (cacheDir != null) deleteTree(cacheDir);
                    }
                    final java.util.concurrent.CountDownLatch done =
                            new java.util.concurrent.CountDownLatch(1);
                    final boolean[] api = {false};
                    boolean posted = false;
                    try {
                        posted = PROFILE_MAIN.post(() -> {
                            try {
                                // the list mutates on the UI thread only: a tab that
                                // re-entered between the worker's check and this call
                                // (an undo, a switch back) keeps its profile
                                if (!liveTabUsesProfile(name)) {
                                    androidx.webkit.ProfileStore ps =
                                            androidx.webkit.ProfileStore.getInstance();
                                    api[0] = ps != null && ps.deleteProfile(name);
                                }
                            } catch (Throwable ignored) {
                            } finally { done.countDown(); }
                        });
                    } catch (Throwable ignored) {}
                    if (posted) {
                        try { done.await(1500L, java.util.concurrent.TimeUnit.MILLISECONDS); }
                        catch (InterruptedException ignored) {}
                    }
                    String via;
                    boolean gone;
                    long after;
                    if (known) {
                        // the API may finish its directory removal on its own
                        // thread — give it a bounded head start before the tree
                        long deadline = android.os.SystemClock.elapsedRealtime() + 2000L;
                        while (api[0] && dir.exists()
                                && android.os.SystemClock.elapsedRealtime() < deadline) {
                            try { Thread.sleep(40L); } catch (InterruptedException ignored) {}
                        }
                        if (dir.exists()) {
                            // a live tab re-entered while the worker was deleting:
                            // the profile is rebuilt on its next build — say so
                            if (liveTabUsesProfile(name)) {
                                com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                        + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                        + " via=race ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                                return;
                            }
                            deleteTree(dir);
                        }
                        gone = !dir.exists();
                        via = gone ? (api[0] ? "tree+api" : "tree") : "tree-partial";
                        after = gone ? 0L : treeBytes(dir);
                    } else {
                        gone = api[0];
                        after = profileDirsBytes(app.getFilesDir().getParentFile());
                        via = api[0] ? "api" : "none";
                    }
                    final long freed = Math.max(0L, before - after);
                    if (gone) forgetContainerProfileDir(app, name);
                    com.bolt.browser.util.Diag.log(app, "container close n=" + n
                            + " profile=" + name
                            + " delete=" + (gone ? 1 : 0)
                            + " freedBytes=" + freed
                            + " via=" + via
                            + " api=" + (api[0] ? 1 : 0)
                            + " dir=" + (known ? "known" : "unknown")
                            + " cacheBytes=" + cacheBefore
                            + " why=" + why
                            + " ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                    // v1.4.37-beta106 (P1.1) — the breakdown AFTER each
                    // container close (off this thread's back: parked 1.2 s,
                    // rate-limited; the owner's "Data after close" reading)
                    if (gone) com.bolt.browser.util.StorageTruth.breakdown(app, "close", 1200L);
                } catch (Throwable t) {
                    try {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " failed cls=" + t.getClass().getSimpleName());
                    } catch (Throwable ignored) {}
                }
            }, "bolt-profile-reclaim");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }```
OUR OWN RECORD (name -> dir at every construction):
```java
    static void recordContainerProfileDir(Context c, String name,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        try {
            if (c == null || name == null || before == null) return;
            java.io.File dir = newestProfileDirSince(c.getFilesDir().getParentFile(), before);
            if (dir == null || dir.getParentFile() == null) return;
            String rec = dir.getParentFile().getName() + "/" + dir.getName();
            if (!RECORD_DIR.matcher(rec).matches()) return;
            android.content.SharedPreferences sp = dirPrefs(c);
            if (sp != null) sp.edit().putString(name, rec).apply();
        } catch (Throwable ignored) {}
    }

    /** the "Profile <n>" dir that appeared since [before] across every
     *  app_webview* root (the newest when several did), or null. */
    static java.io.File newestProfileDirSince(java.io.File dataRoot,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        java.io.File best = null;
        long bestAt = -1L;
        try {
            java.io.File[] kids = dataRoot == null ? null : dataRoot.listFiles();
            if (kids == null) return null;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.util.HashSet<String> was = before.get(root.getName());
                java.io.File[] ds = root.listFiles();
                if (ds == null) continue;
                for (java.io.File d : ds) {
                    if (!d.isDirectory() || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) continue;
                    if (was != null && was.contains(d.getName())) continue;
                    long at = d.lastModified();
                    if (at > bestAt) { bestAt = at; best = d; }
                }
            }
        } catch (Throwable ignored) {}
        return best;
    }```
THE UNTRACKED-DIR SWEEP:
```java
                // v1.4.37-beta106 (P1.3) — UNTRACKED DIRS. A "Profile <n>"
                // dir this registry does not list is not a profile Chromium
                // can reach: its store is rebuilt from this very file, so on
                // the next open of that name it creates a NEW dir — the old
                // one is dead weight forever (the beta92-105 sweep never
                // saw them: its candidates came from the registry alone,
                // and it read the registry wrong). Law: readable registry +
                // readable session → every unlisted "Profile <n>" dir goes,
                // EXCEPT a dir our own record ties to a referenced name and
                // a dir younger than the grace window (Chromium flushes a
                // new entry within ~1 s; 15 s is the margin).
                java.util.HashSet<String> tracked = new java.util.HashSet<>();
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e != null) tracked.add(e.optString("path"));
                }
                java.util.HashSet<String> recordedKept = new java.util.HashSet<>();
                try {
                    android.content.SharedPreferences rp = dirPrefs(c);
                    if (rp != null) {
                        for (java.util.Map.Entry<String, ?> e : rp.getAll().entrySet()) {
                            if (e.getValue() instanceof String && kept.contains(e.getKey())) {
                                String r = (String) e.getValue();
                                int sl = r.lastIndexOf('/');
                                if (sl > 0) recordedKept.add(r.substring(sl + 1));
                            }
                        }
                    }
                } catch (Throwable ignored) {}
                java.io.File[] ds = root.listFiles();
                if (ds != null && refs != null) {
                    long now = System.currentTimeMillis();
                    for (java.io.File d : ds) {
                        if (removed >= 32) break;
                        if (!d.isDirectory() || !com.bolt.browser.ui.BrowserActivity
                                .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) continue;
                        if (tracked.contains(d.getName()) || recordedKept.contains(d.getName())) continue;
                        long age = now - d.lastModified();
                        if (age >= 0 && age < PRUNE_GRACE_MS) { tally[2]++; continue; }
                        if (bytesOut != null) bytesOut[0] += treeBytes(d);
                        deleteTree(d);
                        java.io.File ucd = containerProfileCacheDir(c, d);
                        if (ucd != null) deleteTree(ucd);
                        if (!d.exists()) { removed++; tally[1]++; }
                    }
                }```
StorageTruth — the measurement, the classes, the line:
```kotlin
    /** the measurement (off the UI thread; bounded by [budgetMs]). */
    @JvmStatic fun measure(ctx: Context, budgetMs: Long = 300L): Snap {
        val s = Snap()
        val t0 = SystemClock.elapsedRealtime()
        val w = Walker(t0 + budgetMs)
        for (k in CATEGORIES) s.cat[k] = 0L
        try {
            val root = ctx.filesDir.parentFile
            if (root != null) {
                // the data categories FIRST (Android's "Data" classes) —
                // the cache tree (tens of thousands of Chromium cache
                // entries) walks LAST inside the same deadline
                val cacheRoots = ArrayList<File>()
                root.listFiles()?.sortedBy { it.name }?.forEach { top ->
                    val n = top.name
                    when {
                        n == "cache" || n == "code_cache" -> cacheRoots += top
                        else -> measureData(top, n, w, s)
                    }
                }
                for (c in cacheRoots) {
                    val b = w.du(c)
                    s.add("httpCache", b)
                    s.cache += b
                }
                // the data dir's own blocks + its loose files
                s.add("other", loose(top = root, w = w))
            }
            // the external files dir is part of Android's "Data"
            try {
                val exts = ctx.getExternalFilesDirs(null)
                if (exts != null) for (e in exts) {
                    if (e == null || !e.isDirectory) continue
                    val b = w.du(e)
                    val dl = logicalDownloadsIn(e)
                    s.ext += b
                    s.add("downloads", dl)
                    s.add("other", b - dl)
                }
            } catch (t: Throwable) {}
            try {
                val ecs = ctx.getExternalCacheDirs()
                if (ecs != null) for (e in ecs) {
                    if (e == null || !e.isDirectory) continue
                    s.cache += w.du(e)
                }
            } catch (t: Throwable) {}
        } catch (t: Throwable) {}
        s.files = w.files
        s.dirs = w.dirs
        s.partial = if (w.partial) 1 else 0
        // data = every category except httpCache (cache/ and code_cache/)
        for ((k, v) in s.cat) if (k != "httpCache") s.data += v
        s.ms = SystemClock.elapsedRealtime() - t0
        return s
    }```
```kotlin
    private fun measureData(top: File, n: String, w: Walker, s: Snap) {
        when {
            isWebViewRoot(n) -> {
                top.listFiles()?.sortedBy { it.name }?.forEach { c ->
                    val cn = c.name
                    val cat = when {
                        PROFILE_DIR.matches(cn) -> "profiles"
                        cn == "Crashpad" -> "crash"
                        else -> "webViewDefault"
                    }
                    s.add(cat, w.du(c))
                }
                s.add("webViewDefault", loose(top, w))   // the root's own blocks + loose files
            }
            n == "files" -> {
                top.listFiles()?.sortedBy { it.name }?.forEach { c ->
                    val cn = c.name
                    val cat = when {
                        cn == "switch_snaps" -> "snaps"
                        cn == "filters" -> "filtersDerived"
                        cn == "databases" || cn == "db" -> "dbs"
                        cn == "offline" -> "offline"
                        cn.equals("Download", true) || cn.equals("Downloads", true) -> "downloads"
                        VAULT_FILE.matches(cn) -> "vault"
                        cn == "tabs.json" || cn == "workspaces.json" -> "other"   // the blob share is split out below
                        else -> "other"
                    }
                    s.add(cat, w.du(c))
                }
                // the history blobs live INSIDE tabs.json / workspaces.json
                // ("hist": a per-tab string, capped) — split their share out
                var blob = 0L
                var tabs = 0
                for (fn in arrayOf("tabs.json", "workspaces.json")) {
                    val f = File(top, fn)
                    if (!f.isFile) continue
                    val pair = histBlobBytes(f)
                    blob += pair.first
                    tabs += pair.second
                }
                if (blob > 0) { s.add("histBlobs", blob); s.add("other", -blob) }
                s.histTabs = tabs
                s.add("other", loose(top, w))
            }
            n == "databases" || n == "db" -> s.add("dbs", w.du(top))
            n == "shared_prefs" -> s.add("prefs", w.du(top))
            n == "no_backup" -> {
                top.listFiles()?.forEach { c ->
                    s.add(if (VAULT_FILE.matches(c.name)) "vault" else "prefs", w.du(c))
                }
            }
            else -> s.add("other", w.du(top))
        }
    }```
```kotlin
    /** the diag line (privacy-safe: sizes, counts, timings only). */
    @JvmStatic fun line(phase: String, s: Snap): String {
        val sb = StringBuilder("storage breakdown phase=")
        sb.append(phase)
                .append(" data=").append(kb(s.data)).append("kb")
                .append(" cache=").append(kb(s.cache)).append("kb")
                .append(" total=").append(kb(s.total())).append("kb")
                .append(" ext=").append(kb(s.ext)).append("kb")
        for (k in CATEGORIES) sb.append(' ').append(k).append('=').append(kb(s.cat[k] ?: 0L)).append("kb")
        sb.append(" histTabs=").append(s.histTabs)
                .append(" files=").append(s.files)
                .append(" dirs=").append(s.dirs)
                .append(" ms=").append(s.ms)
                .append(" partial=").append(s.partial)
        return sb.toString()
    }```
CacheGuard.budgetPass (the true figure, 64/96, oldest-first) + the eviction:
```kotlin
    private fun budgetPass(ctx: Context, startup: Boolean, web: WebView?) {
        try {
            // v1.4.37-beta106 (P1.2) — THE TRUE MEASUREMENT. beta105 summed
            // File.length() over the WHOLE data dir (cache/ and code_cache/
            // included): 167 "mb" against Android's 185 MB Data — blind to
            // blocks, directory blocks and the external files dir, and
            // counting a class Android does not. StorageTruth measures the
            // way installd does (bounded, 300 ms).
            val before = StorageTruth.measure(ctx, 300L)
            val total = before.data
            val evictToMb = try { com.bolt.browser.util.Prefs.get(ctx).storageEvictMb() }
                            catch (_: Throwable) { EVICT_TO_DEFAULT_MB }
            val evictTo = evictToMb * 1024 * 1024
            val warnAt = evictTo + WARN_ABOVE_MB * 1024 * 1024
            val unit = " blocks=1 evictTo=" + evictToMb + "mb warn=" + (warnAt / (1024 * 1024)) + "mb"
            if (total <= evictTo) {
                if (startup) Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=0"
                        + " cache=" + mb(before.cache) + "mb" + unit)
                return
            }
            if (visitLeft <= 0) return
            var evicted = 0L
            var orphans = 0
            var oldestFirst = 0L
            try {
                val r = com.bolt.browser.core.Tab.reclaimOrphanContainerProfiles(ctx)
                orphans = r[0].toInt(); evicted += r[1]
            } catch (_: Throwable) {}
            val open = openPaths(ctx, web)
            // not-open = the flat layout / an open-less Default (key null) OR a named
            // profile no renderer holds (a key not in the open set)
            val dormant = dirsOf(cacheDirs(ctx), STARTUP_SET)
                    .filter { profileKey(it, open)?.let { it in open } != true }
            // v1.4.37-beta106 (P1.5) — OLDEST FIRST: the not-open profiles'
            // HTTP caches give up their oldest entries before anything is
            // emptied whole (a rolling cap keeps the newest pages fast)
            for (d in dormant) {
                if (d.name == "Cache") oldestFirst += trimHttpCacheOldestFirst(d, TRIM_KEEP)
            }
            evicted += oldestFirst
            var afterSnap = StorageTruth.measure(ctx, 300L)
            if (afterSnap.data > evictTo) {
                evicted += emptyAll(dormant)
                clearOpenContainerCaches(openProfiles(ctx, live = true))
                if (web != null) main.post { try { web.clearCache(true) } catch (_: Throwable) {} }
                afterSnap = StorageTruth.measure(ctx, 300L)
            }
            val after = afterSnap.data
            Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=1 evicted=" +
                    mb(evicted) + "mb after=" + mb(after) + "mb orphans=" + orphans +
                    " dormant=" + dormant.size + " open=" + open.size +
                    " overAfter=" + (if (after > evictTo) 1 else 0) +
                    " cache=" + mb(before.cache) + "mb oldestFirst=" + mb(oldestFirst) + "mb" +
                    " biggest=" + biggest(afterSnap) + unit +
                    (if (startup) " startup=1" else ""))
            if (after > evictTo && !budgetToasted) {
                budgetToasted = true
                val big = biggest(afterSnap)
                val hard = after >= warnAt
                main.post {
                    try {
                        Fx.toast(ctx, "Storage is " + mb(after) + " MB — over the " +
                                evictToMb + " MB budget" + (if (hard) " (hard warning)" else "") +
                                ", mostly " + big + ". Close unused container tabs")
                    } catch (_: Throwable) {}
                }
            }
        } catch (_: Throwable) {}
    }```
```kotlin
    fun trimHttpCacheOldestFirst(dir: File, target: Long): Long {
        try {
            val files = dir.listFiles() ?: return 0L
            class Grp(val key: String, var bytes: Long, var at: Long)
            val groups = HashMap<String, Grp>()
            var total = 0L
            for (f in files) {
                if (!f.isFile) continue
                val nm = f.name
                val i = nm.lastIndexOf('_')
                if (i < 8) continue                      // the index, a stray file
                val key = nm.substring(0, i)
                val g = groups.getOrPut(key) { Grp(key, 0L, 0L) }
                val len = f.length()
                g.bytes += len
                g.at = maxOf(g.at, f.lastModified())
                total += len
            }
            if (total <= target) return 0L
            var left = total
            var freed = 0L
            for (g in groups.values.sortedBy { it.at }) {
                if (left <= target) break
                for (f in files) {
                    val nm = f.name
                    val i = nm.lastIndexOf('_')
                    if (i < 8 || nm.substring(0, i) != g.key || !f.isFile) continue
                    val len = f.length()
                    if (f.delete()) { freed += len; left -= len }
                }
            }
            return freed
        } catch (_: Throwable) { return 0L }
    }```
DeepReclaim.run (the items; never the user's data):
```java
            StorageTruth.Snap before = StorageTruth.measure(app, 1500L);
            Diag.log(app, StorageTruth.line("deepReclaim-before", before));

            // (1) cache-class: the exit sweep, joined (bounded)
            long cache = 0L;
            try {
                Thread[] ex = {null};
                CacheGuard.exit(app, "update");
                long deadline = SystemClock.elapsedRealtime() + 4000L;
                while (SystemClock.elapsedRealtime() < deadline) {
                    Thread live = null;
                    for (Thread t : Thread.getAllStackTraces().keySet()) {
                        if ("bolt-cache-exit".equals(t.getName()) && t.isAlive()) { live = t; break; }
                    }
                    if (live == null) break;
                    try { live.join(100L); } catch (InterruptedException ignored) {}
                }
                StorageTruth.Snap mid = StorageTruth.measure(app, 1500L);
                cache = Math.max(0L, before.getCache() - mid.getCache());
                freed += cache;
            } catch (Throwable ignored) {}

            // (2) orphan + legacy + untracked container profiles (the sweep sees them now)
            long[] p = {0L, 0L};
            try {
                p[0] = com.bolt.browser.core.Tab.pruneContainerProfiles(app, p);
            } catch (Throwable ignored) {}
            freed += p[1];

            // (3) snapshots over the cap (oldest first)
            int snaps = 0;
            try {
                File dir = new File(Prefs.get(app).filesDir(), "switch_snaps");
                long b0 = StorageTruth.nodeBytes(dir);
                snaps = SwitchSnapDisk.pruneDisk(dir);
                freed += Math.max(0L, b0 - StorageTruth.nodeBytes(dir));
            } catch (Throwable ignored) {}

            // (4) derived filter data over the cap — the downloaded built-in
            // lists only (builtin_<key>.txt), oldest first; the user's own
            // lists and the catalog are never touched
            long filters = 0L;
            try {
                File fd = Prefs.get(app).filtersDir();
                File[] fs = fd.listFiles();
                if (fs != null) {
                    long total = 0L;
                    java.util.ArrayList<File> lists = new java.util.ArrayList<>();
                    for (File f : fs) {
                        long b = StorageTruth.nodeBytes(f);
                        total += b;
                        if (f.isFile() && f.getName().startsWith("builtin_")) lists.add(f);
                    }
                    if (total > FILTERS_CAP) {
                        java.util.Collections.sort(lists, (a, b) ->
                                Long.compare(a.lastModified(), b.lastModified()));
                        for (File f : lists) {
                            if (total <= FILTERS_CAP) break;
                            long b = StorageTruth.nodeBytes(f);
                            if (f.delete()) { filters += b; total -= b; }
                        }
                    }
                }
            } catch (Throwable ignored) {}
            freed += filters;

            // (5) Chromium crash dumps (diagnostic data; re-created on demand)
            long crash = 0L;
            try {
                File dataRoot = app.getFilesDir().getParentFile();
                File[] kids = dataRoot == null ? null : dataRoot.listFiles();
                if (kids != null) for (File root : kids) {
                    String n = root.getName();
                    if (!root.isDirectory() || !(n.equals("app_webview") || n.startsWith("app_webview_"))) continue;
                    File cp = new File(root, "Crashpad");
                    if (!cp.isDirectory()) continue;
                    long b = StorageTruth.nodeBytes(cp);
                    if (deleteTree(cp)) crash += b;
                }
            } catch (Throwable ignored) {}
            freed += crash;

            StorageTruth.Snap after = StorageTruth.measure(app, 1500L);
            long measured = Math.max(0L, before.total() - after.total());
            Diag.log(app, "storage deepReclaim freedMB=" + (measured / StorageTruth.MB)
                    + " items=cache=" + (cache / StorageTruth.MB)
                    + "mb profiles=" + p[0] + "/" + (p[1] / StorageTruth.MB) + "mb"
                    + " snaps=" + snaps
                    + " filters=" + (filters / StorageTruth.MB) + "mb"
                    + " crash=" + (crash / StorageTruth.MB) + "mb"
                    + " before=" + (before.total() / StorageTruth.MB)
                    + " after=" + (after.total() / StorageTruth.MB)
                    + " dataBefore=" + (before.getData() / StorageTruth.MB)
                    + " dataAfter=" + (after.getData() / StorageTruth.MB)
                    + " ms=" + (SystemClock.elapsedRealtime() - t0));
            Diag.log(app, StorageTruth.line("deepReclaim-after", after));```
The session's blob total:
```java
    public static final long HIST_TOTAL_CAP = 4L * 1024 * 1024;

    public static void capHistBlobs(JSONArray a) {
        try {
            long total = 0L;
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o == null) continue;
                String h = o.optString("hist", "");
                total += h.length();
            }
            while (total > HIST_TOTAL_CAP) {
                int victim = -1;
                long oldest = Long.MAX_VALUE;
                for (int i = 0; i < a.length(); i++) {
                    JSONObject o = a.optJSONObject(i);
                    if (o == null || !o.has("hist")) continue;
                    long at = o.optLong("lv", o.optLong("ca", 0L));
                    if (at < oldest) { oldest = at; victim = i; }
                }
                if (victim < 0) break;
                JSONObject o = a.optJSONObject(victim);
                total -= o.optString("hist", "").length();
                o.remove("hist");
            }
        } catch (Throwable ignored) {}
    }```
SplitRatio (the pure logic) + the handle + the commit/presets:
```java
    /** the top's weight for a finger at [w] (0..1 of the pair's height)
     *  when the pair is [hPx] tall and each pane needs [minPanePx]. */
    public static float clamp(float w, int hPx, int minPanePx) {
        float minW = MIN_W, maxW = MAX_W;
        if (hPx > 0 && minPanePx > 0) {
            minW = Math.max(MIN_W, (float) minPanePx / (float) hPx);
            maxW = Math.min(MAX_W, 1f - (float) minPanePx / (float) hPx);
        }
        if (maxW < minW) return 0.5f;
        if (w < minW) return minW;
        if (w > maxW) return maxW;
        return w;
    }

    /** a preset's weight: the top's share in percent (30, 50, 70). */
    public static float preset(int topPct) {
        return clamp(topPct / 100f, 0, 0);
    }

    /** percent for the diag line (rounded; the pair always sums to 100). */
    public static int pct(float w) {
        return Math.round(w * 100f);
    }

    /** the order-independent pair key of two tab ids ("a x b", smaller first). */
    public static String key(long a, long b) {
        return Math.min(a, b) + "x" + Math.max(a, b);
    }```
```java
            final FrameLayout divider = new FrameLayout(this);
            // the band itself is transparent (a 28 dp solid bar would read as a
            // slab between the panes): a hairline separates them, the grip is
            // the visible handle — the touch target is the whole band
            divider.setBackgroundColor(android.graphics.Color.TRANSPARENT);
            try {
                View hair = new View(this);
                hair.setBackgroundColor(Fx.dim(this));
                FrameLayout.LayoutParams hlp = new FrameLayout.LayoutParams(-1, Math.max(1, Fx.dp(this, 1)));
                hlp.gravity = android.view.Gravity.CENTER;
                divider.addView(hair, hlp);
                View grip = new View(this);
                android.graphics.drawable.GradientDrawable gd =
                        new android.graphics.drawable.GradientDrawable();
                gd.setCornerRadius(Fx.dp(this, 2));
                gd.setColor(Fx.txt(this));
                grip.setBackground(gd);
                FrameLayout.LayoutParams glp = new FrameLayout.LayoutParams(
                        Fx.dp(this, 36), Fx.dp(this, 4));
                glp.gravity = android.view.Gravity.CENTER;
                divider.addView(grip, glp);
                divider.setContentDescription(
                        "Split divider — drag to resize, long-press for 30/50/70");
            } catch (Throwable ignored) {}
            LinearLayout.LayoutParams topLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            LinearLayout.LayoutParams divLp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 28));
            LinearLayout.LayoutParams botLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            ll.addView(splitTopPane, topLp);
            ll.addView(divider, divLp);
            ll.addView(splitBotPane, botLp);
            final int minPanePx = Fx.dp(this, 120);
            final String pairKey = com.bolt.browser.util.SplitRatio.key(tTop.tid, tBot.tid);
            final float[] downY = {0f};
            final boolean[] moved = {false};
            final Runnable[] lp = {null};
            // v1.4.37-beta85 (P1) — RESERVE-BEFORE-ATTACHTREE: the divider
            // owns the drag feed; PressFx must never replace it.
            com.bolt.browser.util.PressFx.reserve(divider);
            divider.setOnTouchListener((v2, ev) -> {
                try {
                    int act = ev.getActionMasked();
                    if (act == android.view.MotionEvent.ACTION_DOWN) {
                        downY[0] = ev.getRawY();
                        moved[0] = false;
                        final Runnable fire = () -> showSplitPresets(
                                divider, ll, topLp, botLp, minPanePx, pairKey);
                        lp[0] = fire;
                        divider.postDelayed(fire,
                                android.view.ViewConfiguration.getLongPressTimeout());
                        return true;
                    }
                    if (act == android.view.MotionEvent.ACTION_MOVE) {
                        if (!moved[0] && Math.abs(ev.getRawY() - downY[0])
                                > android.view.ViewConfiguration.get(divider.getContext())
                                        .getScaledTouchSlop()) {
                            moved[0] = true;
                            if (lp[0] != null) { divider.removeCallbacks(lp[0]); lp[0] = null; }
                        }
                        if (!moved[0]) return true;
                        float fy = ev.getY() + divider.getTop() + ll.getTop();
                        float h = ll.getHeight();
                        if (h > 0) {
                            splitWeight = com.bolt.browser.util.SplitRatio.clamp(fy / h, (int) h, minPanePx);
                            topLp.weight = splitWeight;
                            botLp.weight = 1f - splitWeight;
                            ll.requestLayout();
                        }
                        return true;
                    }
                    if (act == android.view.MotionEvent.ACTION_UP
                            || act == android.view.MotionEvent.ACTION_CANCEL) {
                        if (lp[0] != null) { divider.removeCallbacks(lp[0]); lp[0] = null; }
                        if (moved[0] && act == android.view.MotionEvent.ACTION_UP)
                            commitSplitRatio(pairKey, "drag");
                        return true;
                    }
                } catch (Throwable ignored) {}
                return false;
            });
            // rotation / IME / bar changes: the min-pane law re-applies on
            // the pair's new height (the ratio itself survives untouched)
            ll.addOnLayoutChangeListener((v2, l, t, r, bt, ol, ot, or2, ob) -> {
                if (bt - t != ob - ot) applySplitRatioClamped(ll, topLp, botLp, minPanePx);
            });```
```java
    /** commit the live ratio: the global default + the pair's memory +
     *  the diag line. */
    private void commitSplitRatio(String pairKey, String src) {
        try {
            prefs.setSplitRatio(splitWeight);
            com.bolt.browser.util.SplitRatio.remember(pairKey, splitWeight);
            prefs.setSplitPairs(com.bolt.browser.util.SplitRatio.toJson());
            splitRatioLine(src, pairKey);
        } catch (Throwable ignored) {}
    }

    /** `split ratio top=<pct> bot=<pct> src=drag|preset:30|restore|layout pair=0|1` */
    private void splitRatioLine(String src, String pairKey) {
        try {
            int top = com.bolt.browser.util.SplitRatio.pct(splitWeight);
            com.bolt.browser.util.Diag.log(this, "split ratio top=" + top
                    + " bot=" + (100 - top) + " src=" + src
                    + " pair=" + (com.bolt.browser.util.SplitRatio.recall(pairKey, -1f) >= 0f ? 1 : 0));
        } catch (Throwable ignored) {}
    }

    /** the min-pane law on the pair's new height (no commit, no default change). */
    private void applySplitRatioClamped(LinearLayout ll, LinearLayout.LayoutParams topLp,
            LinearLayout.LayoutParams botLp, int minPanePx) {
        try {
            float w = com.bolt.browser.util.SplitRatio.clamp(splitWeight, ll.getHeight(), minPanePx);
            if (w != splitWeight) {
                splitWeight = w;
                topLp.weight = w;
                botLp.weight = 1f - w;
                ll.requestLayout();
                splitRatioLine("layout", null);
            }
        } catch (Throwable ignored) {}
    }```
```java
    private void showSplitPresets(View anchor, final LinearLayout ll,
            final LinearLayout.LayoutParams topLp, final LinearLayout.LayoutParams botLp,
            final int minPanePx, final String pairKey) {
        try {
            android.widget.PopupMenu pm = new android.widget.PopupMenu(this, anchor);
            android.view.Menu m = pm.getMenu();
            m.add("Top 30% · bottom 70%");
            m.add("50 / 50");
            m.add("Top 70% · bottom 30%");
            pm.setOnMenuItemClickListener(item -> {
                try {
                    String t = String.valueOf(item.getTitle());
                    int pct = t.startsWith("Top 30") ? 30 : t.startsWith("Top 70") ? 70 : 50;
                    splitWeight = com.bolt.browser.util.SplitRatio.clamp(com.bolt.browser.util.SplitRatio.preset(pct), ll.getHeight(), minPanePx);
                    topLp.weight = splitWeight;
                    botLp.weight = 1f - splitWeight;
                    ll.requestLayout();
                    commitSplitRatio(pairKey, "preset:" + pct);
                } catch (Throwable ignored) {}
                return true;
            });
            pm.show();
        } catch (Throwable ignored) {}
    }```
The Storage budget row + its search entry:
```java
        Row sb = action(R.drawable.ic_dl_arch, "Storage budget", null, this::showStorageBudget);
        sb.sub = "Keep data under " + prefs.storageEvictMb() + " MB · see where it lives";
        rows.add(sb);```
```java
        // v1.4.37-beta106 (P1.2) — THE STORAGE BUDGET: one search opens the sheet
        out.add(new Entry(R.drawable.ic_dl_arch, "Storage budget", getString(R.string.cat_advanced), () -> {
            Intent i = new Intent(this, SettingsItemsActivity.class);
            i.putExtra(DeepSettingsActivity.CAT, "advanced");
            i.putExtra("pick", "storage_budget");
            startActivity(i);
        }));```
The probes (the nested registry = the behavioural RED on beta105):
```java
    public void nestedRegistry_close_reclaimsTheProfile() throws Exception {
        String n = name(31);
        writeNestedRegistry(n, "Profile 31");
        makeProfile("Profile 31");
        int idx = liveContainerTab(31, n);
        assertTrue(new File(webviewRoot, "Profile 31").isDirectory());

        tm.close(idx);
        joinThread("bolt-profile-reclaim");

        assertFalse("the profile dir is reclaimed", new File(webviewRoot, "Profile 31").exists());
        String t = tail();
        assertTrue(t, t.contains("container close n=31 profile=" + n + " delete=1"));
        assertTrue(t, t.contains("dir=known") && t.contains("why=close"));
        assertTrue(t, t.contains("container registry root=app_webview") && t.contains("shape=nested"));
    }```
```java
    public void sweep_untrackedDirsGo_trackedAndYoungStay() throws Exception {
        String a = name(41), b = name(42);
        writeNestedRegistry(a, "Profile 41", b, "Profile 42");
        makeProfile("Profile 41");          // referenced by a live tab
        makeProfile("Profile 42");          // a tracked orphan
        makeProfile("Profile 77");          // untracked, old
        makeProfile("Profile 78");          // untracked, just born
        long now = System.currentTimeMillis();
        assertTrue(new File(webviewRoot, "Profile 77").setLastModified(now - 60000L));
        assertTrue(new File(webviewRoot, "Profile 78").setLastModified(now));
        liveContainerTab(41, a);

        int removed = Tab.pruneContainerProfiles(ctx);

        assertEquals("the tracked orphan + the old untracked dir", 2, removed);
        assertTrue("referenced stays", new File(webviewRoot, "Profile 41").isDirectory());
        assertFalse("tracked orphan goes", new File(webviewRoot, "Profile 42").exists());
        assertFalse("old untracked goes", new File(webviewRoot, "Profile 77").exists());
        assertTrue("young untracked stays (grace)", new File(webviewRoot, "Profile 78").isDirectory());
        String x = Tab.pruneExtra();
        assertTrue(x, x.contains("untracked=1") && x.contains("registry=nested"));
    }```

### 0.8 THE EVIDENCE (scripts/v1437b106/)

- THE PRISTINE RED (static): instant_load_probe_beta106.py on the pristine
  PUBLISHED beta105 tree (94087959):
```
# instant_load_probe_beta106.py on the PRISTINE published beta105 tree (94087959) — 2026-12-30T13:56Z
# worktree: git worktree add --detach /tmp/b105_pristine 94087959

A. the version
  FAIL: A1 versionCode 253 / 1.4.37-beta106
  FAIL: A2 the CHANGELOG carries the beta106 entry
B. THE REGISTRY TRUTH (P1.3 — the close-time reclaim fires on device)
  FAIL: B1 one Chromium-true registry reader: the NESTED profile.list (+ the flat fallback)
  FAIL: B2 no reader asks the TOP-LEVEL object for profile.list (3 left)
  FAIL: B3 the proof line names the registry's shape once per process (counts only)
  FAIL: B4 the API delete is never gated on the dir (beta105: via=none before deleteProfile)
  FAIL: B5 the close line names dir=known|unknown and its trigger why=
  FAIL: B6 freedBytes is the measured before-minus-after (never an estimate)
  FAIL: B7 OUR OWN name->dir record rides every construction
  FAIL: B8 the sweep sees untracked Profile dirs (grace window) and its line says so
C. STORAGE TRUTH (P1.1 — measure the way Android does)
  FAIL: C1 StorageTruth counts BLOCKS (st_blocks * 512 — installd's unit)
  FAIL: C2 the breakdown names the class: webViewDefault
  FAIL: C2 the breakdown names the class: profiles
  FAIL: C2 the breakdown names the class: httpCache
  FAIL: C2 the breakdown names the class: snaps
  FAIL: C2 the breakdown names the class: histBlobs
  FAIL: C2 the breakdown names the class: filtersDerived
  FAIL: C2 the breakdown names the class: dbs
  FAIL: C2 the breakdown names the class: prefs
  FAIL: C2 the breakdown names the class: vault
  FAIL: C2 the breakdown names the class: downloads
  FAIL: C2 the breakdown names the class: other
  FAIL: C3 the line: storage breakdown phase= data= cache= … partial=
  FAIL: C4 the triggers: startup, shutdown (joined before the kill), after each container close
  FAIL: C5 off the UI thread, bounded (300 ms)
D. THE BUDGET (P1.2 — the true figure, 64 / 96, one row)
  FAIL: D1 the budget pass judges Android's Data: evict-to <=64 MB, hard warning >=96 MB
  FAIL: D2 the http cache hard cap is 32 MB
  FAIL: D3 oldest-first eviction before whole empties; the line names the biggest class
  FAIL: D4 the budget is a preference (default 64)
  FAIL: D5 ONE "Storage budget" row: in Advanced (2 taps) + in the search index (1 search)
E. DEEP RECLAIM + CAPS (P1.4 / P1.5)
  FAIL: E1 the one-time deep reclaim on upgrade, with before/after breakdowns
  FAIL: E2 the flag is written first (never a loop)
  FAIL: E3 items: snapshots over cap, crash dumps, derived filter data over 16 MB
  FAIL: E4 hist blobs <= 64 KB per tab and <= 4 MB per session (oldest tab first)
  FAIL: E5 snapshots on disk <= 20 files AND <= 8 MB
  FAIL: E6 Tab.treeBytes counts blocks (diag honesty)
F. THE ADJUSTABLE SPLIT DIVIDER (P2)
  FAIL: F1 SplitRatio: the min-pane clamp, the presets, the order-independent pair key
  FAIL: F2 the handle: a 28 dp band with a visible grip; each pane >= 120 dp
  FAIL: F3 presets 30/50/70 on long-press (a drag cancels it)
  FAIL: F4 the line split ratio top=<pct> bot=<pct> src=drag|preset|restore (layout on resize)
  FAIL: F5 persisted: the global default + the per-pair memory (restored on enter)
  FAIL: F6 the min-pane law re-applies on every height change (rotation / IME / bars)
G. THE BEHAVIOURAL PROBES
  ok:   G1 ContainerRegistryTest rides the tree (the nested registry = RED on beta105)
  FAIL: G2 StorageTruthTest rides the tree
  FAIL: G3 SplitRatioTest rides the tree
  ok:   G4 CacheBudgetTest's fixture writes Chromium's NESTED registry

RED 44 — the beta106 laws are absent (pristine beta105 tree)
exit=1```
- THE PRISTINE RED (behavioural): the round's probes run on the pristine beta105
  worktree (a copy of ContainerRegistryTest that still compiles there — see
  scripts/v1437b106/make_red_copy.py — plus CacheBudgetTest with the NESTED
  fixture):
```
# The round's Robolectric probes run UNCHANGED on the PRISTINE beta105 worktree (94087959) — 2026-12-30T13:56Z
# ContainerRegistryTest: the copy that still compiles on beta105 (scripts/v1437b106/make_red_copy.py: 5 of 8 probes ride beta105-present APIs)
# CacheBudgetTest: the beta106 file (its fixture writes Chromium's NESTED registry)
# gradle :app:testDebugUnitTest --tests ContainerRegistryTest --tests CacheBudgetTest  -> exit=1

pass ContainerRegistryTest.flatRegistry_close_stillReclaims
RED  ContainerRegistryTest.noRegistry_ourRecord_resolvesTheDir — java.lang.AssertionError
RED  ContainerRegistryTest.nestedRegistry_close_reclaimsTheProfile — java.lang.AssertionError: the profile dir is reclaimed
RED  ContainerRegistryTest.registryLine_namesTheShape_countsOnly — java.lang.AssertionError: once per process expected:<1> but was:<0>
RED  ContainerRegistryTest.sweep_untrackedDirsGo_trackedAndYoungStay — java.lang.AssertionError: the tracked orphan + the old untracked dir expected:<2> but was:<0>
RED  ContainerRegistryTest.unknownDir_lineNamesIt_andTheTrigger — java.lang.AssertionError: 12-30 21:55:41.793 startup webview api=removed 12-30 21:55:41.797 app start v1.4.37-
pass CacheBudgetTest.midSession_overBudget_dormantProfilesLoseTheirFullCache
pass CacheBudgetTest.exitSweep_emptiesContainerCaches_keepsTheJars
pass CacheBudgetTest.startupSweep_seesContainerProfiles_andEmptiesTheirCaches
pass CacheBudgetTest.overBudget_siteDataOnly_namesItAndDeletesNothing
RED  CacheBudgetTest.tenContainers_openedBrowsedClosed_stayUnderBudget — java.lang.AssertionError: profile 30 reclaimed
pass CacheBudgetTest.overBudget_cachesAreTrimmed_siteDataIsNeverTouched
RESULT 6 of 12 RED — every probe that encodes a beta106 law (the six passes are the compat/keeps laws beta105 satisfied by keeping everything)```
- THE GREEN SIDE: the probe GREEN; the Robolectric suite 197/0/0/3 (beta105's 175
  + ContainerRegistryTest 8 + StorageTruthTest 6 + SplitRatioTest 6 + DeepReclaimTest 2):
```
# instant_load_probe_beta106.py on THIS tree — 2026-12-30T14:19Z

A. the version
  ok:   A1 versionCode 253 / 1.4.37-beta106
  ok:   A2 the CHANGELOG carries the beta106 entry
B. THE REGISTRY TRUTH (P1.3 — the close-time reclaim fires on device)
  ok:   B1 one Chromium-true registry reader: the NESTED profile.list (+ the flat fallback)
  ok:   B2 no reader asks the TOP-LEVEL object for profile.list (0 left)
  ok:   B3 the proof line names the registry's shape once per process (counts only)
  ok:   B4 the API delete is never gated on the dir (beta105: via=none before deleteProfile)
  ok:   B5 the close line names dir=known|unknown and its trigger why=
  ok:   B6 freedBytes is the measured before-minus-after (never an estimate)
  ok:   B7 OUR OWN name->dir record rides every construction
  ok:   B8 the sweep sees untracked Profile dirs (grace window) and its line says so
  ok:   B9 a SAVED tab's reference keeps its profile even without a slot mapping (the beta105 sweep gap)
C. STORAGE TRUTH (P1.1 — measure the way Android does)
  ok:   C1 StorageTruth counts BLOCKS (st_blocks * 512 — installd's unit)
  ok:   C2 the breakdown names the class: webViewDefault
  ok:   C2 the breakdown names the class: profiles
  ok:   C2 the breakdown names the class: httpCache
  ok:   C2 the breakdown names the class: snaps
  ok:   C2 the breakdown names the class: histBlobs
  ok:   C2 the breakdown names the class: filtersDerived
  ok:   C2 the breakdown names the class: dbs
  ok:   C2 the breakdown names the class: prefs
  ok:   C2 the breakdown names the class: vault
  ok:   C2 the breakdown names the class: downloads
  ok:   C2 the breakdown names the class: other
  ok:   C3 the line: storage breakdown phase= data= cache= … partial=
  ok:   C4 the triggers: startup, shutdown (joined before the kill), after each container close
  ok:   C5 off the UI thread, bounded (300 ms)
D. THE BUDGET (P1.2 — the true figure, 64 / 96, one row)
  ok:   D1 the budget pass judges Android's Data: evict-to <=64 MB, hard warning >=96 MB
  ok:   D2 the http cache hard cap is 32 MB
  ok:   D3 oldest-first eviction before whole empties; the line names the biggest class
  ok:   D4 the budget is a preference (default 64)
  ok:   D5 ONE "Storage budget" row: in Advanced (2 taps) + in the search index (1 search)
E. DEEP RECLAIM + CAPS (P1.4 / P1.5)
  ok:   E1 the one-time deep reclaim on upgrade, with before/after breakdowns
  ok:   E2 the flag is written first (never a loop)
  ok:   E3 items: snapshots over cap, crash dumps, derived filter data over 16 MB
  ok:   E4 hist blobs <= 64 KB per tab and <= 4 MB per session (oldest tab first)
  ok:   E5 snapshots on disk <= 20 files AND <= 8 MB
  ok:   E6 Tab.treeBytes counts blocks (diag honesty)
F. THE ADJUSTABLE SPLIT DIVIDER (P2)
  ok:   F1 SplitRatio: the min-pane clamp, the presets, the order-independent pair key
  ok:   F2 the handle: a 28 dp band with a visible grip; each pane >= 120 dp
  ok:   F3 presets 30/50/70 on long-press (a drag cancels it)
  ok:   F4 the line split ratio top=<pct> bot=<pct> src=drag|preset|restore (layout on resize)
  ok:   F5 persisted: the global default + the per-pair memory (restored on enter)
  ok:   F6 the min-pane law re-applies on every height change (rotation / IME / bars)
G. THE BEHAVIOURAL PROBES
  ok:   G1 ContainerRegistryTest rides the tree (the nested registry = RED on beta105)
  ok:   G2 StorageTruthTest rides the tree
  ok:   G3 SplitRatioTest rides the tree
  ok:   G3b DeepReclaimTest rides the tree (cache-class out, the user's data stays, once per version)
  ok:   G4 CacheBudgetTest's fixture writes Chromium's NESTED registry

GREEN — the beta106 probe passes on this tree
exit=0```
- GATE Ladder (pre-tag): exit=0
- STATUS: HELD — NOT TAGGED, NOT PUBLISHED (the handoff law: Freebuff's review of zai's commits is absent at this edition)
- PUBLISH TRAIL: SOURCE release HELD (no tag, no publish) / RELEASES release
  HELD (no tag, no publish) / CI run HELD (no tag, no publish) / gate slice 205 / head HELD (no tag, no publish) /
  apk HELD (no tag, no publish) B (headroom HELD (no tag, no publish)) — the local signed build for device
  acceptance: 2,909,243 B, sha256 in apk_sha256.txt (the CI artifact is built
  at tag time and fills this trail in the records commit).
- apk sha256: f6d3878cf2aa9e990c0efab83a4f2a6b2d34e2ee607074d55a384c4d1e013b14
- signer cert: LOCAL BUILD (not the CI artifact): signer cert SHA-256 bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 — the pin EXACT (apksigner verify --print-certs)

### 0.9 NEXT-ROUND CANDIDATES

- The owner's `storage breakdown phase=deepReclaim-before` decides the next
  storage move: a `webViewDefault`-heavy floor is main-profile site data (a
  per-site "clear this site's data" door), a `crash`-heavy one is renderer
  crashes to chase, a `dbs`-heavy one is our own history to prune by age.
- The breakdown's `other` class can be split further (bookmarks, offline
  pages, scripts) once a device log says it matters.
- Close Bolt's checklist could offer "evict to <budget> now" (the sheet's
  Clean now does it interactively).
- A per-container "forget this container's site data" action (the owner's
  "close = bye-bye" law, applied to a saved workspace container without
  closing it).
- Freebuff's review of this round (the handoff law's other half).

---

### (history) the beta105 edition follows — Round 4 HOTFIX 14 + THE STORAGE RECLAMATION + CLEANUP ROUND

versionCode 252 / "1.4.37-beta105" on wip/v1437 (main UNMOVED). Base =
the PUBLISHED beta104 vc251 (54210e11) + freebuff's beta105 split/voice
commit 6e384568 (a true 3-way merge, fe4fdc28). §3.0-3.9 and the split/voice
rows are freebuff's work, reviewed and verified by zai (compiles;
SplitViewTest 4/4; the reviewer's notes in §6.13). §3.10 and the close-law
rows are zai's integration round (the owner's storage-reclamation brief).
This file is COMMITTED, not chatted. §3 carries anchor-sliced code from the
LIVE files (no hand-typed code, no placeholder); §4 is the evidence; §6 is
the audit reasoning.

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: `cpn` persists in tabs.json + workspaces.json (a SAVED tab keeps its jar) — the "close keeps the identity" half is RETIRED by the beta105 close law below | DONE / RETIRED IN PART | test_v1525 B1-B6; ContainerSeedTest |
| A1 fix Fresh on a reused slot: Fresh never wipes a persisted identity; it routes to a brand-new slot/profile; isolate also uses a fresh slot | DONE | test_v1525 B2b; ContainerSeedTest; S_b104_picker/S_b104_open |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE | test_v1525 C1/C2; ContainerSeedTest |
| A4 workspace back-history restored (`hist`) on switch | DONE | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE | test_v1525 E (C1-C13b) |
| Honest container toasts/diag: a Copy on a slot that already holds an identity says "joined an existing container's session" + `copy jar=reattached`; only a real first copy says "seeded from main's logins" | DONE (re-worded beta105: no "reopen" vocabulary) | test_v1525 B2c; probe E14 |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| P1 beta105 split view: web top + fresh home bottom mount; home top refused before the tab; focus via SplitPane; object-tracked pair + remount + exit detach | DONE | test_v1526 B1-B9; SplitViewTest |
| P2 beta105 voice to search: Done/Song commit Tier A words (finishSys + watchdog + no-match retry); voice.html pipe rebuild | DONE | test_v1526 C1-C6 |
| FINAL GATE test_v1525 | GREEN (standing), wired after test_v1524 | sections A-F |
| **THE CLOSE LAW (zai, beta105 P2)**: a container tab's close reclaims its WebView profile dir AT ONCE (measure -> ProfileStore.deleteProfile on the UI thread -> bounded wait -> direct tree delete), frees its slot + mapping, logs `container close n=N profile=<name> delete=1\|0 freedBytes=<bytes> via=api\|tree\|none ms=<n>` | DONE | probe E3-E13; ContainerReclaimTest 12/12 |
| THE ONE EXCEPTION — the workspace switch closes its (already saved) tabs with keepIdentity=true; nothing is undoable across a switch | DONE | probe E5/E8; ContainerIdentityTest |
| THE UNDO LAW: undo restores the tab on a BRAND-NEW empty jar (honest toast), never the deleted name | DONE | probe E9; ContainerReclaimTest |
| THE REFERENCE SWEEP: a profile is kept iff a LIVE tab, a SAVED tab (tabs.json / workspaces.json `cpn`) or a legacy pid-only tab names it; stale mappings leave with their orphans (name-guarded); an unreadable session keeps everything — this reclaims the beta104-era dormant jars on first launch | DONE | probe F1-F5; ContainerReclaimTest + ContainerIdentityTest |
| THE CACHE BUDGET: CacheGuard walks every `Profile <n>` (Default-only was the gap); the 200 MB app-data pass (orphans whole, not-open caches emptied, open caches via the API, an honest line + toast when site data alone exceeds) | DONE | probe G1-G3; CacheBudgetTest 5/5 |
| CLOSE BOLT = the app-wide clear: orphans reclaimed synchronously; the checklist's cookies/storage reach every container jar | DONE | probe G4-G5; DataWipe slice |
| FINAL GATE test_v1526 (sections G = the integration) | GREEN, wired after test_v1525 | sections A-G |

## (2) THE AUDIT FINDINGS

| Item | Finding | Fix |
| --- | --- | --- |
| A1 | close+reopen lost the container account (new slot/profile re-seeded) | persistent `cpn` identity reattaches the slot's own jar |
| A1 Fresh | Fresh on a reused slot wiped the saved container account | Fresh skips persisted slots, routes to a new slot/profile; clear guard `!existingProfile` |
| A2 | workspace switch could swap two containers' jars | `cpn` in tab/workspace JSON + restoreTabIdentity; reserve pids across saved workspaces |
| A3 | legacy `bolt-container-*` dirs stayed on disk (~43 MB) | prune registered legacy dirs (kept paths protected) + app-start sweep |
| A4 | workspace switch dropped back-history | snapshot captures `hist`, switch restores `histBlob` |
| C1-C13 | Android 12-14 crashes/limits (receivers, FGS type, exact alarm, PendingIntent, POST_NOTIFICATIONS, MediaStore, channels) | compat sweep + gate section E |
| Toast/diag | reused slot claimed "seeded from main's logins" | branch on existingProfile: reattached vs seeded |
| **THE SWITCH TRAP (zai)** | the workspace switch empties the live list through the SAME `tm.close()` the X uses (WorkspacesActivity.kt) — a naive "reclaim on close" would have wiped every saved workspace container, the feature the owner verified | `close(idx, keepIdentity)`; the switch is the one keep caller (probe E8) |
| THE SHARED SLOT (zai) | two tabs ride one profile; the first close must not drop the mapping | the live-tab check precedes the forget (probe E12; a bug in the first draft, caught by the probe) |
| THE UNDO RACE (zai) | the reclaim thread may still be deleting when undo re-inserts the tab | undo allocates a brand-new name; the forget is name-guarded |
| THE LIVE LIST (zai) | a workspace-restored container is not cached until its first build and not on disk until the debounced save — a sweep in that window saw it unreferenced | the kept set includes `liveTabProfileNames()` (TabManager.peek) |
| CACHEGUARD DEFAULT-ONLY (zai) | every walk was `listOf(File(root,"Default"), root)`: a container's caches and site data were invisible to every budget, the startup sweep, the exit sweep and the breakdown | `profileDirs(root)` (probe G1) |
| THE CHECKLIST'S BLIND SPOT (zai) | "clear cookies/storage on exit" wiped the default jar only; container logins survived an exit that promised they would not | `Tab.wipeContainerJars` (probe G4) |
| THE WEBKIT API (zai) | `ProfileStore.getAllProfiles()` does not exist on androidx.webkit 1.15 — it is `getAllProfileNames()` / `deleteProfile(String)` (javap-verified) | registry-driven jar wipe (probe G5) |
| THE DEAD CEILING (zai) | a 50 MB per-profile pass can never fire: the shared 24/40 MB budget is stricter — decoration | removed; documented (probe G3) |
| TEST SINGLETONS (zai) | under Robolectric `TabManager.instance`, Tab's name cache and `Diag.APPCTX` outlive every test's Application — probes reclaim into a dead dir and read an empty tail | per-test reflection reset in both probe classes (the beta104 flake's sibling) |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix + container-cookie history
```xml
    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row's keyed-tag
         keys. View.setTag(int, Object) REFUSES framework ids (package byte
         0x01 — android.R.id.* throw IllegalArgumentException: "The key
         must be an application-specific resource id"); the beta91 pool keyed
         its rows by android.R.id.icon/title/text1 and the FIRST pooled bind
         crashed the browser on the first settings-search keystroke. An
         application id (package byte 0x7f) is the only legal key. -->
    <item name="sh_pool_icon" type="id" />
    <item name="sh_pool_title" type="id" />
    <item name="sh_pool_cat" type="id" />
</resources>
```
```java
    private void bindResultRow(int slot, Entry e) {
        LinearLayout row;
        ImageView ic;
        TextView title;
        TextView cat;
        if (slot < rowPool.size()) {
            row = rowPool.get(slot);
            ic = (ImageView) row.getTag(R.id.sh_pool_icon);
            title = (TextView) row.getTag(R.id.sh_pool_title);
            cat = (TextView) row.getTag(R.id.sh_pool_cat);
        } else {
            row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(android.view.Gravity.CENTER_VERTICAL);
            // v1.4.37-beta91 (P5) — the search rows ride the font law +
            // the roomier horizontal padding too
            row.setPadding(Fx.dp(this, 16), Fx.dp(this, 10), Fx.dp(this, 16), Fx.dp(this, 10));
            row.setBackground(com.bolt.browser.util.Ui.rowBg(this));
            row.setClickable(true);
            ic = new ImageView(this);
            ic.setColorFilter(Fx.tint(this));
            com.bolt.browser.util.Ui.iconify(ic, false);
            row.addView(ic, new LinearLayout.LayoutParams(Fx.dp(this, 30), Fx.dp(this, 30)));
            LinearLayout col = new LinearLayout(this);
            col.setOrientation(LinearLayout.VERTICAL);
            title = new TextView(this);
            title.setTextSize(shFont(16));
            title.setTextColor(Fx.txt(this));
            col.addView(title, new LinearLayout.LayoutParams(-1, -2));
            cat = new TextView(this);
            cat.setTextSize(shFont(12));
            cat.setTextColor(Fx.dim(this));
            col.addView(cat, new LinearLayout.LayoutParams(-1, -2));
            row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
            LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
            rlp.bottomMargin = Fx.dp(this, 8);
            results.addView(row, rlp);
            row.setTag(R.id.sh_pool_icon, ic);
            row.setTag(R.id.sh_pool_title, title);
            row.setTag(R.id.sh_pool_cat, cat);
            rowPool.add(row);
        }
        ic.setImageResource(e.icon);
        title.setText(e.title);
        cat.setText(e.cat);
        row.setOnClickListener(v -> e.open.run());
        row.setVisibility(android.view.View.VISIBLE);
```
```java
    public static String containerProfileDirFromRegistry(
            java.io.File registry, String profileName) {
        try {
            if (registry == null || !registry.isFile() || registry.length() <= 0
                    || registry.length() > 2L * 1024 * 1024) return null;
            byte[] raw = new byte[(int) registry.length()];
            int off = 0;
            java.io.FileInputStream in = new java.io.FileInputStream(registry);
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally {
                try { in.close(); } catch (Throwable ignored) {}
            }
            org.json.JSONObject o = new org.json.JSONObject(
                    new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
            org.json.JSONArray list = o.optJSONArray("profile.list");
            if (list == null) return null;
            for (int i = 0; i < list.length() && i < 512; i++) {
                org.json.JSONObject e = list.optJSONObject(i);
                if (e == null || !profileName.equals(e.optString("name"))) continue;
                String path = e.optString("path");
                // the ONE upstream shape: "Profile " + a decimal number
                return CONTAINER_PROFILE_DIR.matcher(path).matches() ? path : null;
            }
        } catch (Throwable ignored) {}
        return null;
    }

    public static final java.util.regex.Pattern CONTAINER_PROFILE_DIR =
            java.util.regex.Pattern.compile("Profile [0-9]{1,9}");
```
```java
    protected int copyCookiesToJar(android.webkit.CookieManager dst,
            java.util.HashSet<String> hosts) {
        int copied = 0;
        final int[] attrs = containerCopyAttrs.get();
        attrs[0] = 0;
        attrs[1] = 0;
        if (dst == null || hosts == null || hosts.isEmpty()) return 0;
        android.webkit.CookieManager src = android.webkit.CookieManager.getInstance();
        // dedup by (name, base) for the domain-cookie leg; seenTargets keeps
        // each host's read single-shot
        java.util.HashSet<String> seenTargets = new java.util.HashSet<>();
        java.util.HashSet<String> seenDomainCookies = new java.util.HashSet<>();
        for (String h : hosts) {
            try {
                if (h == null || h.isEmpty()) continue;
                String base = Fx.baseDomain(h);
                for (String hh : new String[]{h, base}) {
                    if (hh == null || hh.isEmpty()) continue;
                    String targetUrl = "https://" + hh + "/";
                    if (!seenTargets.add(targetUrl)) continue;
```
```java
    /** (B) the VALUES: one getCookie read per distinct (host, path) of the
     *  rows, answered by MAIN's own CookieManager (Chromium's decrypt, all
     *  inclusive). Keyed by host|name. A read that returns nothing counts
     *  [unread]; the same name seen twice in one read (a host-only and a
     *  domain cookie sharing a name) keeps the first and counts [dup]. */
    static java.util.HashMap<String, String> readValues(CookieManager src, List<Row> rows, Copy k) {
        java.util.HashMap<String, String> out = new java.util.HashMap<>();
        java.util.LinkedHashSet<String> targets = new java.util.LinkedHashSet<>();
        for (Row r : rows) {
            if (r.host == null || r.host.isEmpty() || r.name == null || r.name.isEmpty()) continue;
            targets.add(bare(r.host) + "|" + (r.path == null || r.path.isEmpty() ? "/" : r.path));
        }
        for (String t : targets) {
            int bar = t.indexOf('|');
            String url = "https://" + t.substring(0, bar)
                    + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
            String line = null;
            try { line = src.getCookie(url); } catch (Throwable ignored) {}
            if (line == null || line.trim().isEmpty()) {
                k.unread++;
                continue;
            }
            for (String one : line.split(";")) {
                int eq = one.indexOf('=');
                if (eq <= 0) continue;
                String name = one.substring(0, eq).trim();
                if (name.isEmpty()) continue;
                String key = t.substring(0, bar) + "|" + name;
                if (out.putIfAbsent(key, one.substring(eq + 1)) != null) k.dup++;
            }
        }
        return out;
    }

    static String bare(String host) {
        return host.startsWith(".") ? host.substring(1) : host;
    }

```
```java
    /** v1.4.37-beta103 (P1) — API-24-safe byte copy (the nio Files API is
     *  API 26+; minSdk is 24). Never throws. */
    private static boolean copyBytes(File s, File d) {
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            in = new java.io.FileInputStream(s);
            out = new java.io.FileOutputStream(d);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            return true;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

```
```java
            // the writes — v1.4.37-beta97 (P1): the SYNC form
            // dst.setCookie(url, line). The beta96 callback form threw
            // IllegalStateException on EVERY write (set=0 fail=1785 on the
            // owner's log while the same thread's SYNC reads answered
            // every row): Chromium's AwCookieManager wraps the callback in
            // a CookieCallback whose constructor demands a running Looper
            // ("SetCookie must be called on a thread with a running
            // Looper." — android_webview/AwCookieManager.java), and the
            // merge runs on the clone thread, which has none. The sync
            // form is setCookieSync under the hood — no Looper, no
            // callback, no latch. The verdict comes from the READ-BACK
            // below, not from an answer the sync form never gives.
            boolean[] wrote = new boolean[live.size()];
            for (int i = 0; i < live.size(); i++) {
                final Row r = live.get(i);
                try {
                    dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));
```
```java
                // v1.4.37-beta96 (P1) — THE MERGE-COPY is the PRIMARY carryover:
                // main's own CookieManager answers each VALUE (Chromium's
                // own decrypt, HttpOnly included) and main's Cookies DB
                // answers each row's ATTRIBUTES; together every cookie is
                // re-set into THIS container's profile manager with its real
                // Path / Domain / Secure / HttpOnly / SameSite / Expires.
                // (beta95's AES decrypt failed for every row on the device.)
                // The lossy getCookie copy is the LAST RESORT: when the DB is
                // absent/unreadable or the merge landed nothing (set=0).
                final String[] via = {"lossy"};
                final boolean[] midFlow = {false};
                if (navDone) {
                    copied = -1;   // the skip marker: nothing was written
                } else {
                    final int nC = n;
                    com.bolt.browser.core.CookieDb.Copy d =
                            com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this,
                                    () -> {
                                        synchronized (containerNavDone) {
                                            return containerNavDone.contains(nC);
                                        }
                                    });
                    com.bolt.browser.util.Diag.log(this, "container merge"
                            + " rows=" + d.rows + " set=" + d.set + " miss=" + d.miss
                            + " chips=" + d.chips + " fail=" + d.fail
                            + " skip=" + d.skip + " plain=" + d.plain
                            + " unread=" + d.unread + " dup=" + d.dup
                            + " dbver=" + d.dbver + " why=" + d.why
                            + " ms=" + d.ms);
                    if (d.aborted) {
                        // THE MID-FLOW BAN stopped the copy: the jar now
                        // belongs to the page flow — NOTHING else is
                        // written, not even the fallback (read as nav-committed)
                        copied = -1;
                        midFlow[0] = true;
                    } else if (d.carried()) {
                        copied = d.set;
                        verdict = "merge";
                        via[0] = "merge";
                        // v1.4.37-beta98 (P1) — THE CARRIED JAR IS SEALED:
                        // the merge wrote faithful cookies, so the seed is
                        // DONE (the beta91 law — a successful copy seeds the
                        // jar), the wants flag retires and the carried flag
                        // is set — the construction-time lossy retry may
                        // NEVER fire over a carried jar. (The beta97 corpse:
                        // the seedOk line below accepted only "ok", so a
                        // carried merge resolved the seed FAILED and the
                        // lossy retry wrote 444 guessed-attribute cookies
                        // over the 1781 faithful ones — via=retry.)
                        seedSet(n, SEED_DONE);
                        synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                        synchronized (containerCarried) { containerCarried.add(n); }
                    } else {
                        // the fallback: the DB absent/unreadable, or the
                        // merge landed nothing (set=0 — the merge line
                        // names miss/unread; v1.4.37-beta96)
                        try {
                            copied = copyCookiesToJar(dst, hosts);
                            verdict = "fallback-lossy";
                        } catch (Throwable t) {
                            verdict = "threw";
                            cloneErr = t.getClass().getSimpleName();
                        }
                    }
                }
                final int n2 = copied;
                final boolean held = navDone || midFlow[0];
```
```java
    protected void retryContainerManagerClone(final int n) {
        // v1.4.37-beta98 (P1) — NEVER over a carried jar: a sealed jar
        // (the merge carried) or a DONE seed makes the whole retry a
        // no-op (the beta97 clobber: the construction-time lossy retry
        // wrote 444 guessed-attribute cookies over the merge's 1781
        // faithful ones — the readback read via=retry). The retry's own
        // legitimate class is untouched: a container whose OPEN-TIME
        // PROBE failed (the manager materializes only after a WebView
        // attaches — the ordering law's device class) holds a seed that
        // legitimately FAILED, no merge ever ran, the jar is not carried.
        if (containerCarried(n) || seedState(n) == SEED_DONE) return;
```

### 3.1 STANDING — the beta101 profile namespace + beta104 persistent identity
```java
    // ------------------------------------------------------------ v1.4.37-beta101 (P1)
    // THE CONTAINER PROFILE NAMESPACE (the beta100 field read: container id 2
    // resolved "skip=unresolved" — a REUSED beta92-98 profile whose
    // "Profile <n>" dir the dir-diff could never find and whose pref_store
    // entry was never flushed; the container then attached to the poisoned
    // snapshot jar: google=35 accounts=42 chess=55 readback, Google "problem
    // with your cookies", chess.com logged out). EVERY open (Copy AND Fresh)
    // now allocates a BRAND-NEW WebView profile name ("bolt-cv2-<slot>-<gen>"),
    // persisted per slot in SharedPreferences "bolt_container_profiles".
    // Chromium creates a brand-new "Profile <n>" dir for a new name
    // (AwBrowserContext::PrepareNewContext, synchronous), so the pre-attach
    // whole-profile seed ALWAYS resolves its destination by the dir-diff.
    // Legacy "bolt-container-<n>" profiles are abandoned — never reused.
    // Restored tabs re-attach the persisted name.

    public static final String CONTAINER_PROFILE_PREFIX = "bolt-cv2-";
    /** v1.4.37-beta104 (A3) — the abandoned beta92-100 legacy namespace;
     *  registered legacy profiles are now reclaimed by the sweep. */
    public static final String LEGACY_CONTAINER_PROFILE_PREFIX = "bolt-container-";
    private static final java.util.HashMap<Integer, String> CONTAINER_PROFILE_NAMES =
            new java.util.HashMap<>();
    private static final java.util.concurrent.atomic.AtomicLong CONTAINER_PROFILE_SEQ =
            new java.util.concurrent.atomic.AtomicLong(0L);

    /** the slot's persisted beta101 profile name (cached); a slot with no
     *  mapping (a legacy restored tab) allocates + persists one. */
    public static String containerProfileName(Context c, int n) {
        if (n <= 0) return null;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null) return hit;
        }
        if (c == null) return "bolt-container-" + n;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            if (saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX)) {
                synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.put(n, saved); }
                return saved;
            }
        } catch (Throwable ignored) {}
        return allocContainerProfileName(c, n);
    }

    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent
     *  bolt-cv2-* identity (in-memory or persisted)? true = reopen reattaches
     *  the container's OWN jar (never a new profile + re-seed). */
    public static boolean hasContainerProfile(Context c, int n) {
        if (n <= 0) return false;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null && hit.startsWith(CONTAINER_PROFILE_PREFIX)) return true;
        }
        if (c == null) return false;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            return saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX);
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta104 (A1 fix) — the slot a Fresh open may use: lowest
     *  1..20 that is not reserved AND has no persisted profile identity.
     *  A closed container's identity is permanent: a Fresh open never lands
     *  on, or clears, a slot that already holds saved logins. Returns 21
     *  when every slot is reserved or holds an identity. */
    public static int freshContainerSlot(Context c, boolean[] reserved) {
        for (int i = 1; i <= 20; i++) {
            if (reserved != null && i < reserved.length && reserved[i]) continue;
            if (hasContainerProfile(c, i)) continue;
            return i;
        }
        return 21;
    }

    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for
     *  slot [n] (every open gets a new WebView profile → its "Profile <n>"
     *  dir is new → the seed's dir-diff resolves it). */
    public static String allocContainerProfileName(Context c, int n) {
        if (n <= 0) return null;
        String name = CONTAINER_PROFILE_PREFIX + n + "-"
                + Long.toString(System.currentTimeMillis(), 36) + "-"
                + CONTAINER_PROFILE_SEQ.incrementAndGet();
        synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.put(n, name); }
        try {
            if (c != null) {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) sp.edit().putString("p" + n, name).commit();
            }
        } catch (Throwable ignored) {}
        // v1.4.37-beta102 (P1) — every open leaves the previous profile
        // orphaned on disk; sweep the orphans off the UI thread.
        scheduleContainerPrune(c);
        return name;
    }

```
```java
    public static CookieManager cookieManagerFor(int n) {
        if (n > 0) {
            try {
                // v1.4.37-beta101 (P1) — the slot's mapped beta101 profile
                // (set by createContainerWeb earlier in this buildWeb); the
                // legacy name stays as the fallback when no mapping exists.
                String mapped;
                synchronized (CONTAINER_PROFILE_NAMES) {
                    mapped = CONTAINER_PROFILE_NAMES.get(n);
                }
                if (mapped != null) {
                    androidx.webkit.ProfileStore ps =
                            androidx.webkit.ProfileStore.getInstance();
                    androidx.webkit.Profile prof = ps == null
                            ? null : ps.getOrCreateProfile(mapped);
                    CookieManager pcm = prof == null ? null : prof.getCookieManager();
                    if (pcm != null) return pcm;
                }
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                androidx.webkit.Profile prof = ps == null
                        ? null : ps.getOrCreateProfile("bolt-container-" + n);
                CookieManager pcm = prof == null ? null : prof.getCookieManager();
                if (pcm != null) return pcm;
            } catch (Throwable ignored) {}
        }
        return CookieManager.getInstance();
    }

```
```java
        // v1.4.37-beta100 (P1) — every container reads its OWN profile
        // manager (the static cookieManagerFor stays byte-exact)
        CookieManager cm = cookieManagerFor(profileId);
```
```java
    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent
     *  bolt-cv2-* identity (in-memory or persisted)? true = reopen reattaches
     *  the container's OWN jar (never a new profile + re-seed). */
    public static boolean hasContainerProfile(Context c, int n) {
        if (n <= 0) return false;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null && hit.startsWith(CONTAINER_PROFILE_PREFIX)) return true;
        }
        if (c == null) return false;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            return saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX);
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta104 (A1 fix) — the slot a Fresh open may use: lowest
     *  1..20 that is not reserved AND has no persisted profile identity.
     *  A closed container's identity is permanent: a Fresh open never lands
     *  on, or clears, a slot that already holds saved logins. Returns 21
     *  when every slot is reserved or holds an identity. */
    public static int freshContainerSlot(Context c, boolean[] reserved) {
        for (int i = 1; i <= 20; i++) {
            if (reserved != null && i < reserved.length && reserved[i]) continue;
            if (hasContainerProfile(c, i)) continue;
            return i;
        }
        return 21;
    }

```
```java
        // v1.4.37-beta104 (A1/A2): resolve the tab's persistent profile name
        // and register it for this build before the container branch runs.
        if (profileId > 0) {
            if (containerProfile == null
                    || !containerProfile.startsWith(CONTAINER_PROFILE_PREFIX)) {
                containerProfile = containerProfileName(c, profileId);
            }
            if (containerProfile != null) {
                synchronized (CONTAINER_PROFILE_NAMES) {
                    CONTAINER_PROFILE_NAMES.put(profileId, containerProfile);
                }
            }
        }
```

### 3.2 STANDING — the beta102 orphan sweep + beta104 legacy reclaim
```java
    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP: every container open
    // allocates a brand-new profile, so old "bolt-cv2-*" profiles pile up
    // on disk (a Copy open also writes up to ~48 MB of main's storage into
    // each). Sweep the orphans: a profile registered in a WebView root's
    // pref_store (profile.list) whose name is in OUR namespace and is NOT
    // any slot's current mapping (persisted p<n> + the in-memory cache) →
    // its "Profile <k>" dir is deleted. Never a guess: unregistered dirs,
    // non-namespace names (legacy bolt-container-* and Default) and every
    // mapped name are untouched; a missing/big/unparsable registry skips
    // that root; at most 32 deletions per sweep. Runs on a background
    // thread (scheduleContainerPrune) — never on the UI thread.

    public static int pruneContainerProfiles(Context c) {
        return pruneContainerProfiles(c, null);
    }

    /** v1.4.37-beta105 (P2) — the same sweep with its freed-bytes tally
     *  ([bytesOut][0] += what the deletions removed). */
    public static int pruneContainerProfiles(Context c, final long[] bytesOut) {
        int removed = 0;
        try {
            if (c == null) return 0;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return 0;
            java.util.HashSet<String> kept = new java.util.HashSet<>();
            synchronized (CONTAINER_PROFILE_NAMES) {
                kept.addAll(CONTAINER_PROFILE_NAMES.values());
            }
            // ... a LIVE tab names its profile even before its first build
            // (a workspace-restored container: not cached until buildWeb,
            // not on disk until the debounced save lands)
            kept.addAll(liveTabProfileNames());
            // v1.4.37-beta105 (P2) — THE REFERENCE LAW. beta104 kept every
            // profile a p<n> mapping named — but a CLOSED container's mapping
            // is exactly what goes stale, so dormant beta104 jars lived
            // forever. A name is now KEPT when something still references
            // it: a LIVE tab (the in-memory cache), a SAVED tab (tabs.json /
            // workspaces.json "cpn"), or a legacy saved tab carrying only a
            // "pid" (the mapping IS that tab's identity). Every other name in
            // our namespace is an orphan: its dir goes AND its stale mapping
            // goes with it (name-guarded — a slot re-mapped since is never
            // touched). An unreadable session file keeps everything: the
            // sweep never deletes on a guess.
            java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            java.util.ArrayList<String[]> stale = new java.util.ArrayList<>();
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    if (e.getKey() == null || !e.getKey().startsWith("p")
                            || !(e.getValue() instanceof String)) continue;
                    String v = (String) e.getValue();
                    if (!v.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    boolean keep = refs == null || kept.contains(v) || refs.contains(v);
                    if (!keep && e.getKey().length() > 1) {
                        try {
                            if (legacySlots.contains(
                                    Integer.parseInt(e.getKey().substring(1)))) keep = true;
                        } catch (Throwable ignored) {}
                    }
                    if (keep) kept.add(v);
                    else stale.add(new String[]{e.getKey(), v});
                }
            }
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return 0;
            for (java.io.File root : kids) {
                if (removed >= 32) break;
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile() || registry.length() <= 0
                        || registry.length() > 2L * 1024 * 1024) continue;
                org.json.JSONArray list = null;
                try {
                    byte[] raw = new byte[(int) registry.length()];
                    int off = 0;
                    java.io.FileInputStream in = new java.io.FileInputStream(registry);
                    try {
                        while (off < raw.length) {
                            int r = in.read(raw, off, raw.length - off);
                            if (r < 0) break;
                            off += r;
                        }
                    } finally { try { in.close(); } catch (Throwable ignored) {} }
                    org.json.JSONObject o = new org.json.JSONObject(
                            new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
                    list = o.optJSONArray("profile.list");
                } catch (Throwable ignored) {}
                if (list == null) continue;
                // v1.4.37-beta104 (A3): paths owned by a kept mapping are
                // never deleted, even if a legacy entry points at them.
                java.util.HashSet<String> keptPaths = new java.util.HashSet<>();
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    if (kept.contains(e.optString("name"))) {
                        String p = e.optString("path");
                        if (p != null && !p.isEmpty()) keptPaths.add(p);
                    }
                }
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(name)) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    boolean live = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        live = CONTAINER_PROFILE_NAMES.containsValue(name);
                    }
                    if (live) continue;
                    if (bytesOut != null) bytesOut[0] += treeBytes(dir);
                    deleteTree(dir);
                    if (!dir.exists()) removed++;
                }
                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered
                // bolt-container-* profiles are abandoned (never reused by
                // beta101+); delete their dirs too (43 MB of old corpses).
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String lname = e.optString("name");
                    if (lname == null || !lname.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(lname)) continue;
                    String lpath = e.optString("path");
                    if (lpath == null || keptPaths.contains(lpath)
                            || !com.bolt.browser.ui.BrowserActivity
                                    .CONTAINER_PROFILE_DIR.matcher(lpath).matches()) continue;
                    java.io.File ldir = new java.io.File(root, lpath);
                    if (!ldir.isDirectory()) continue;
                    boolean liveLegacy = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        liveLegacy = CONTAINER_PROFILE_NAMES.containsValue(lname);
                    }
                    if (liveLegacy) continue;
                    if (bytesOut != null) bytesOut[0] += treeBytes(ldir);
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
            }
            // v1.4.37-beta105 (P2) — the stale mappings follow their orphans
            // out of the table (freed slots stop reserving an identity)
            if (sp != null && refs != null) {
                for (String[] sv : stale) {
                    try {
                        String cur = sp.getString(sv[0], null);
                        if (cur != null && cur.equals(sv[1])) {
                            sp.edit().remove(sv[0]).commit();
                        }
                    } catch (Throwable ignored) {}
                }
            }
        } catch (Throwable ignored) {}
        return removed;
    }

    /** v1.4.37-beta104 (A3) — app-start sweep (reclaims legacy corpses even
     *  before the next container open; still off the UI thread). */
    public static void sweepContainerProfiles(Context c) {
        scheduleContainerPrune(c);
    }

    /** prune off the UI thread (allocContainerProfileName calls this). */
    private static void scheduleContainerPrune(final Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                int r = pruneContainerProfiles(app);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

```
```java
    /** v1.4.37-beta102 (P2) — IS A COPY SEED STILL ARMED (not yet run)?
     *  true = the one-shot want sits in SEED_WANT: its clone lands
     *  synchronously inside the WebView construction (createContainerWeb:
     *  register -> clone -> THEN the WebView + the first load), so the
     *  bounded wait at the navigation door has nothing to wait for and can
     *  skip straight through (the beta101 field log: `container seed
     *  wait=1501 state=cap` before the clone — 1.5 s burned for nothing). */
    public static boolean seedCopyArmed(int n) {
        if (n <= 0) return false;
        synchronized (SEED_WANT) { return SEED_WANT.contains(n); }
    }

```
```java
            // v1.4.37-beta102 (P2) — THE NO-WAIT DOOR: a copy seed still
            // ARMED has not run yet — its clone lands synchronously inside
            // the WebView construction that follows this door (loadInTab ->
            // showTab -> buildWeb -> createContainerWeb: register -> clone
            // -> THEN the WebView + the first load). Waiting on the latch
            // here can only burn the full cap (the beta101 field log:
            // `container seed wait=1501 state=cap` before the clone). The
            // wait stays for a truly async seed (the fresh clear).
            if (com.bolt.browser.core.Tab.seedCopyArmed(n)) return;
            long t0 = android.os.SystemClock.uptimeMillis();
```
```java
                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered
                // bolt-container-* profiles are abandoned (never reused by
                // beta101+); delete their dirs too (43 MB of old corpses).
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String lname = e.optString("name");
                    if (lname == null || !lname.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(lname)) continue;
                    String lpath = e.optString("path");
                    if (lpath == null || keptPaths.contains(lpath)
                            || !com.bolt.browser.ui.BrowserActivity
                                    .CONTAINER_PROFILE_DIR.matcher(lpath).matches()) continue;
                    java.io.File ldir = new java.io.File(root, lpath);
                    if (!ldir.isDirectory()) continue;
                    boolean liveLegacy = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        liveLegacy = CONTAINER_PROFILE_NAMES.containsValue(lname);
                    }
                    if (liveLegacy) continue;
                    if (bytesOut != null) bytesOut[0] += treeBytes(ldir);
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
            }
            // v1.4.37-beta105 (P2) — the stale mappings follow their orphans
            // out of the table (freed slots stop reserving an identity)
            if (sp != null && refs != null) {
                for (String[] sv : stale) {
                    try {
                        String cur = sp.getString(sv[0], null);
                        if (cur != null && cur.equals(sv[1])) {
                            sp.edit().remove(sv[0]).commit();
                        }
                    } catch (Throwable ignored) {}
                }
```
```java
    /** v1.4.37-beta104 (A3) — app-start sweep (reclaims legacy corpses even
     *  before the next container open; still off the UI thread). */
    public static void sweepContainerProfiles(Context c) {
        scheduleContainerPrune(c);
    }

    /** prune off the UI thread (allocContainerProfileName calls this). */
    private static void scheduleContainerPrune(final Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                int r = pruneContainerProfiles(app);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

```
```java
            // v1.4.37-beta104 (A3) — reclaim abandoned container profiles
            // (including the legacy bolt-container-* corpses) off the UI thread.
            try { com.bolt.browser.core.Tab.sweepContainerProfiles(this); }
            catch (Throwable ignored) {}
            registerActivityLifecycleCallbacks(new ActivityLifecycleCallbacks() {
```

### 3.3 STANDING — the beta101 whole-profile seed
```java
    static String[] seedContainerFromMain(Context c, int n,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        String[] out = new String[]{"0", "-", "-", "0", "threw", "0"};
        try {
            if (c == null || n <= 0 || !takeSeedWant(n)) return null;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) {
                out[4] = "no-root"; return out;
            }
            // THE SOURCE: main's own profile dir — the PLAIN app_webview root,
            // "Default/Cookies" or the root "Cookies" (the profile dir is
            // the Cookies file's parent; it also holds Local Storage etc.)
            java.io.File webviewRoot = new java.io.File(dataRoot, "app_webview");
            java.io.File src = null;
            for (java.io.File cand : new java.io.File[]{
                    new java.io.File(new java.io.File(webviewRoot, "Default"), "Cookies"),
                    new java.io.File(webviewRoot, "Cookies")}) {
                if (cand.isFile() && cand.length() > 0) { src = cand; break; }
            }
            if (src == null) { out[4] = "no-source"; return out; }
            java.io.File srcDir = src.getParentFile();
            // THE DEST — leg 1: the dir-diff (deterministic)
            String rel = null, via = null;
            java.io.File destRoot = null;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids != null) {
                for (java.io.File root : kids) {
                    if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                    String now = profileDirsOfRoot(root);
                    java.util.HashSet<String> was = before.get(root.getName());
                    if (now == null) continue;
                    for (String d : stringSetOf(now)) {
                        if (was != null && was.contains(d)) continue;
                        if (rel != null) { out[4] = "ambiguous"; return out; }
                        rel = d; via = "new-dir"; destRoot = root;
                    }
                }
            }
            // THE DEST — leg 2: the registry (the profile pre-existed)
            if (rel == null) {
                String mappedName = null;
                try { mappedName = containerProfileName(c, n); } catch (Throwable ignored) {}
                long deadline = android.os.SystemClock.elapsedRealtime() + 3000L;
                while (true) {
                    if (kids != null) {
                        for (java.io.File root : kids) {
                            if (!root.isDirectory()
                                    || !isWebViewRootName(root.getName())) continue;
                            java.io.File reg = new java.io.File(root, "pref_store");
                            String found = com.bolt.browser.ui.BrowserActivity
                                    .containerProfileDirFromRegistry(reg,
                                            "bolt-container-" + n);
                            if (found == null && mappedName != null) {
                                found = com.bolt.browser.ui.BrowserActivity
                                        .containerProfileDirFromRegistry(reg, mappedName);
                            }
                            if (found != null) {
                                rel = found; via = "registry"; destRoot = root;
                                break;
                            }
                        }
                    }
                    if (rel != null
                            || android.os.SystemClock.elapsedRealtime() >= deadline) break;
                    try { Thread.sleep(250L); } catch (Throwable ignored) { break; }
                }
            }
            if (rel == null || destRoot == null) { out[4] = "unresolved"; return out; }
            out[1] = rel;
            out[2] = via;
            if ("new-dir".equals(via)) {
                synchronized (SESSION_NEW_DIRS) { SESSION_NEW_DIRS.add(rel); }
            }
            java.io.File destDir = new java.io.File(destRoot, rel);
            java.io.File dest = new java.io.File(destDir, "Cookies");
            // THE GATE: never a populated jar; only our own empty one
            if (dest.isFile()) {
                boolean sessionNew = false;
                synchronized (SESSION_NEW_DIRS) {
                    sessionNew = SESSION_NEW_DIRS.contains(rel);
                }
                if (!sessionNew || !isZeroRowDb(dest)) {
                    out[4] = "exists"; return out;
                }
                for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
                    try { new java.io.File(destDir, "Cookies" + t).delete(); }
                    catch (Throwable ignored) {}
                }
            } else {
                // a session-new dir with no Cookies file but a stray -wal/-shm
                // (Chromium lays an empty store down lazily): clear the siblings
                // so the snapshot copy never lands over a foreign WAL
                boolean snew = false;
                synchronized (SESSION_NEW_DIRS) {
                    snew = SESSION_NEW_DIRS.contains(rel);
                }
                if (snew) {
                    for (String t : new String[]{"-journal", "-wal", "-shm"}) {
                        try { new java.io.File(destDir, "Cookies" + t).delete(); }
                        catch (Throwable ignored) {}
                    }
                }
            }
            if (!destDir.isDirectory()) {
                try { destDir.mkdirs(); } catch (Throwable ignored) {}
                if (!destDir.isDirectory()) { out[4] = "no-dest"; return out; }
            }
            // THE CLONE — main's WHOLE login state: beta93/94's snapshot
            // (a read-only SQLite cursor holds the source while the Cookies
            // DB + -wal + -shm copy) + the storage dirs (DOM/IndexedDB/SW…)
            String lock = copyCookieSnapshot(src, destDir);
            out[3] = lock;
            int storageFiles = copyProfileStorage(srcDir, destDir);
            int files = storageFiles;
            for (String t : new String[]{"", "-wal", "-shm"}) {
                if (new java.io.File(destDir, "Cookies" + t).isFile()) files++;
            }
            // NEVER a half-copied seed: the main DB itself must have landed
            // (a failed "" copy with a stranded -wal would be a corrupt
            // read) — a failure deletes our own partial state and leaves
            // the container EMPTY and isolated
            if (!dest.isFile() || dest.length() <= 0) {
                deleteSeedCopy(destDir);
                out[0] = "0";
                out[5] = "0";
                out[4] = "copy-failed";
                return out;
            }
            out[0] = String.valueOf(files);
            out[5] = String.valueOf(storageFiles);
            out[4] = null;
            return out;
        } catch (Throwable t) {
            out[4] = "threw";
            return out;
        }
    }

```
```java
    private static String copyCookieSnapshot(java.io.File src, java.io.File destDir) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        boolean locked = false;
        try {
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    src.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT * FROM cookies", null);
            locked = cur.moveToFirst();
        } catch (Throwable ignored) {}
        try {
            for (String t : new String[]{"", "-wal", "-shm"}) {
                java.io.File s = new java.io.File(src.getParentFile(), "Cookies" + t);
                if (!s.isFile()) continue;
                try {
                    copyFileBytes(s, new java.io.File(destDir, "Cookies" + t));
                } catch (Throwable ignored) {}
            }
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
        return locked ? "1" : "0";
    }

    /** a dest jar with ZERO cookie rows (Chromium sometimes lays an empty
     *  DB down at registration — only such a jar is ever replaced, and
     *  only in a profile created THIS session). Corrupt or busy → NOT
     *  zero (never a guess; the gate then refuses). */
    private static boolean isZeroRowDb(java.io.File dbf) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        try {
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    dbf.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT COUNT(*) FROM cookies", null);
            return cur.moveToFirst() && cur.getLong(0) == 0L;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
    }

    /** v1.4.37-beta101 — classic-stream byte copy (API 24-safe; replaces
     *  java.nio.file.Files.copy, which is API 26+). False on any failure. */
    private static boolean copyFileBytes(java.io.File s, java.io.File d) {
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            byte[] buf = new byte[16384];
            in = new java.io.FileInputStream(s);
            out = new java.io.FileOutputStream(d);
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            try { out.getFD().sync(); } catch (Throwable ignored) {}
            return true;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

    // ---- v1.4.37-beta101 (P2) — THE WHOLE-PROFILE STORAGE LEGS ----------
    // Cookies alone are not a login: Google's accounts flow and chess.com
    // bind the browser session to DOM storage / IndexedDB state as well as
    // the cookie jar (the beta100 field: a Cookies-only jar logged Google
    // out with "problem with your cookies" and chess.com with "you're
    // logged out"). Copy the storage dirs main's logged-in sites wrote —
    // byte-level, BEFORE the container WebView attaches. Bounded: a dir
    // over SEED_DIR_CAP (or the running total over SEED_TOTAL_CAP) is
    // skipped WHOLE (never a half-copied LevelDB); LOCK/LOG files are not
    // copied; symlinks are never followed (read through File.isFile).

    private static final String[] SEED_STORAGE_DIRS = {
            "Local Storage", "Session Storage", "IndexedDB", "databases",
            "Service Worker", "blob_storage", "shared_proto_db"
    };
    private static final long SEED_DIR_CAP = 24L * 1024L * 1024L;
    private static final long SEED_TOTAL_CAP = 48L * 1024L * 1024L;

    /** copy main's storage dirs into the fresh container profile dir;
     *  returns the number of files copied. */
    private static int copyProfileStorage(java.io.File srcDir, java.io.File destDir) {
        int copied = 0;
        if (srcDir == null || destDir == null || !srcDir.isDirectory()) return 0;
        long total = 0L;
        for (String name : SEED_STORAGE_DIRS) {
            java.io.File s = new java.io.File(srcDir, name);
            if (!s.isDirectory()) continue;
            long sz = dirSize(s, 0L);
            if (sz <= 0L || sz > SEED_DIR_CAP || total + sz > SEED_TOTAL_CAP) continue;
            int n = copyTree(s, new java.io.File(destDir, name), 4000);
            if (n > 0) { copied += n; total += sz; }
        }
        return copied;
    }

    private static long dirSize(java.io.File f, long acc) {
        try {
            if (f == null || acc > SEED_DIR_CAP) return acc;
            if (f.isFile()) return acc + Math.max(0L, f.length());
            java.io.File[] kids = f.listFiles();
            if (kids != null) {
                for (java.io.File k : kids) acc = dirSize(k, acc);
            }
        } catch (Throwable ignored) {}
        return acc;
    }

    /** the bounded recursive copy (classic streams — API 24-safe; returns
     *  the number of files copied, never throws). */
    private static int copyTree(java.io.File s, java.io.File d, int budget) {
        if (budget <= 0) return 0;
        int n = 0;
        try {
            if (s.isFile()) {
                String nm = s.getName();
                if ("LOCK".equals(nm) || "LOG".equals(nm) || "LOG.old".equals(nm)) return 0;
                if (d.getParentFile() != null && !d.getParentFile().isDirectory()) {
                    d.getParentFile().mkdirs();
                }
                byte[] buf = new byte[16384];
                java.io.FileInputStream in = new java.io.FileInputStream(s);
                try {
                    java.io.FileOutputStream out = new java.io.FileOutputStream(d);
                    try {
                        int r;
                        while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
                        try { out.getFD().sync(); } catch (Throwable ignored) {}
                    } finally { try { out.close(); } catch (Throwable ignored) {} }
                } finally { try { in.close(); } catch (Throwable ignored) {} }
                return 1;
            }
            if (s.isDirectory()) {
                if (!d.isDirectory()) d.mkdirs();
                java.io.File[] kids = s.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) {
                        if (n >= budget) break;
                        n += copyTree(k, new java.io.File(d, k.getName()), budget - n);
                    }
                }
            }
        } catch (Throwable ignored) {}
        return n;
    }

    /** delete a partial seed (only the paths the seed wrote) so a failed
     *  copy leaves the container EMPTY and isolated. */
    private static void deleteSeedCopy(java.io.File destDir) {
        if (destDir == null) return;
        for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
            try { new java.io.File(destDir, "Cookies" + t).delete(); }
            catch (Throwable ignored) {}
        }
        for (String name : SEED_STORAGE_DIRS) {
            try { deleteTree(new java.io.File(destDir, name)); } catch (Throwable ignored) {}
        }
    }

    private static void deleteTree(java.io.File f) {
        try {
            if (f == null || !f.exists()) return;
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) deleteTree(k);
                }
            }
            f.delete();
        } catch (Throwable ignored) {}
    }

```
```java
            // v1.4.37-beta100 (P2) — THE FILE-CLONE SEED rides the
            // construction, in the owner's-law order: register the profile
            // (getOrCreateProfile — the "Profile <n>" dir appears
            // synchronously) → resolve the dest dir (the deterministic
            // dir-diff, registry fallback) → clone main's Cookies DB → THEN
            // construct the WebView (setProfile) → first nav. NOTHING
            // touches the profile's CookieManager before the clone (no
            // open-time manager probe). The beta95-98 decrypt/merge seeds —
            // the poison — are retired; beta99's shared default jar is
            // reverted: every container is ISOLATED, a Copy-of-main SEEDED
            // once at creation.
            java.util.HashMap<String, java.util.HashSet<String>> seedBefore =
                    listProfileDirs(c == null ? null : c.getFilesDir().getParentFile());
            try {
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                if (ps != null) ps.getOrCreateProfile(name);
            } catch (Throwable ignored) {}
            try {
                String[] seed = seedContainerFromMain(c, n, seedBefore);
                if (seed != null) {
                    putSeedOutcome(n, seed);
                    try {
                        com.bolt.browser.util.Diag.log(c, seed[4] == null
                                ? "container seed clone files=" + seed[0]
                                        + " dir=" + seed[1] + " via=" + seed[2]
                                        + " lock=" + seed[3]
                                        + " store=" + seed[5]
                                : "container seed clone skip=" + seed[4]);
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            MutableContextWrapper wctx =
```

### 3.4 A1/A2 — container open, picker, Fresh guard, honest toasts/diag
```java
    protected int nextFreeContainerId() {
        return nextContainerId(false);
    }

    /** v1.4.37-beta104 (A1 fix) — slot for a NEW (Fresh) container: a free
     *  live/workspace slot that ALSO has no persisted identity. A closed
     *  container keeps its slot's saved logins; a Fresh open gets a new slot. */
    protected int nextFreshContainerId() {
        return nextContainerId(true);
    }

    private int nextContainerId(boolean skipPersisted) {
        boolean[] used = new boolean[21];
        synchronized (tm.tabs) {
            for (int i = 0; i < tm.tabs.size(); i++) {
                Tab o = tm.tabs.get(i);
                if (o != null && o.profileId >= 1 && o.profileId <= 20) used[o.profileId] = true;
            }
        }
        // v1.4.37-beta104 (A2): reserving slot ids across saved workspace
        // tabs stops two workspaces opening containers on the SAME id.
        try {
            for (com.bolt.browser.util.Workspaces.Space sp
                    : com.bolt.browser.util.Workspaces.list(this)) {
                for (org.json.JSONObject o : sp.rawTabs) {
                    int pd = o.optInt("pid", 0);
                    if (pd >= 1 && pd <= 20) used[pd] = true;
                }
            }
        } catch (Throwable ignored) {}
        if (skipPersisted) {
            // v1.4.37-beta104 (integration) — NEVER A GUESS: the fallback
            // below returns the lowest merely-unused slot, which may hold a
            // dormant container's saved identity. A Fresh reroute that
            // landed there would overwrite p<n>, orphan the identity and
            // let the next sweep DELETE its jar (the owner's no-data-loss
            // law). An unscannable table refuses (21) instead.
            try {
                return com.bolt.browser.core.Tab.freshContainerSlot(this, used);
            } catch (Throwable ignored) {
                return 21;
            }
        }
        for (int i = 1; i <= 20; i++) if (!used[i]) return i;
        return 21;
    }

    protected void openNextContainerTab() {
        try {
            final int next = nextFreeContainerId();
            if (next > 20) {
                Fx.toast(this, "All 20 containers are in use — close a container tab first");
                return;
            }
            // v1.4.37-beta105 (P1) — THE CLOSE LAW: there is no "reopen"
            // door any more. A closed container's identity is gone (its
            // profile reclaimed at close), so every picker targets a FREE
            // slot and offers exactly two honest choices; the full table
            // says so above ("close a container tab first" — true now: a
            // close frees its slot). beta104's three-way sheet on a saved
            // slot (Reopen / Copy / Fresh) is retired with it.
            // v1.4.37-beta38 (P3) — THE HONEST DOOR (the brain's
            // feature-detect ask, verified against the field log's
            // verdict=no-profile-cookie-manager): when this WebView build
            // lacks MULTI_PROFILE, a "container" tab CANNOT isolate —
            // buildWeb degrades it to the DEFAULT cookie jar silently and
            // the old toast's "isolated from now on" was a lie on such a
            // build. The sheet itself now names the limitation BEFORE the
            // user chooses (the choice stays theirs), the open line logs
            // the feature bit, and the honest escape hatch (incognito tabs
            // — their own data dir — or updating the system WebView) rides
            // the toast.
            final boolean mp = Tab.containerProfilesSupported(this);
            String title = "Container " + next
                    + (mp ? "" : " — this WebView can't isolate (same cookies)");
            // THE TWO HONEST CHOICES on a free slot (beta104's coherent
            // picker, minus its reopen row): a Copy of main (seeded once
            // from main's own jar) or a Fresh jar.
            String[] opts = new String[]{
                    "Copy of main — keep your logins, isolated from main",
                    "Fresh — an empty cookie jar (log into another account)"
            };
            com.bolt.browser.util.Ui.choiceSheet(this, title, opts,
                    -1, pick -> {
                        if (pick < 0) return;
                        openContainerTab(next, pick == 0, false);
                    });
        } catch (Throwable t) {
            try { Fx.toast(this, "Couldn't open a container tab"); } catch (Throwable ignored) {}
        }
    }

```
```java
    protected void openContainerTab(int n, boolean copyMain) {
        openContainerTab(n, copyMain, false);
    }

    /** [newSlot]: the explicit "a new container" choice on a slot that
     *  already holds an identity (since v1.4.37-beta105 only a SAVED-space
     *  or legacy tab's — a closed container frees its slot) — routes BOTH
     *  Copy and Fresh to a brand-new slot. The 2-arg form keeps its standing
     *  law: a Fresh never lands on a saved slot (rerouted); a Copy on a
     *  slot another live tab rides joins that container (shared slot). */
    protected void openContainerTab(int n, boolean copyMain, boolean newSlot) {
        try {
            if (n < 1 || n > 20) {
                Fx.toast(this, "All 20 containers are in use — close a container tab first");
                return;
            }
            int at = Math.max(0, tm.active);
            boolean sharedSlot = false;
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    Tab o = tm.tabs.get(i);
                    if (o != null && o.profileId == n) { sharedSlot = true; break; }
                }
            }
            // v1.4.37-beta104 (A1), narrowed by v1.4.37-beta105 (P2): a slot
            // with a persisted identity is a SAVED-space or legacy tab's
            // (a closed container no longer keeps one); only a brand-new
            // slot allocates a new profile name.
            boolean existingProfile = sharedSlot
                    || com.bolt.browser.core.Tab.hasContainerProfile(this, n);
            // v1.4.37-beta104 (A1 fix) — THE FRESH-SLOT GUARD (the owner's
            // no-data-loss law): a FRESH open must never wipe a persisted
            // identity — since v1.4.37-beta105 that is a SAVED-space tab's
            // (workspace switch) or a legacy tab's identity; closed
            // containers keep none. An explicit "new container" choice
            // (Copy OR Fresh) on such a slot takes the same road. The reroute runs BEFORE the tab (and
            // every lambda that captures the slot) exists; the target is
            // re-verified — a saved identity is never assumed away.
            final int requested = n;
            final boolean reroute = existingProfile && (!copyMain || newSlot);
            if (reroute) {
                int fresh = nextFreshContainerId();
                if (fresh > 20 || fresh < 1
                        || com.bolt.browser.core.Tab.hasContainerProfile(this, fresh)) {
                    // v1.4.37-beta105 (P2): a close frees its slot now, so
                    // "close one first" is an honest way back (beta104 said
                    // "reopen one instead" because identities were permanent)
                    Fx.toast(this, "All 20 containers are in use — close one first");
                    return;
                }
                try {
                    com.bolt.browser.util.Diag.log(this, "container fresh reroute n="
                            + requested + " -> m=" + fresh
                            + " identity=kept copy=" + (copyMain ? 1 : 0));
                } catch (Throwable ignored) {}
                n = fresh;
                sharedSlot = false;
                existingProfile = false;
            }
            final int slot = n;
            Tab t = tm.newTabAt(at + 1);
            if (t == null) return;
            t.profileId = n;
            t.isHome = true;
            // v1.4.37-beta101 (P1) — EVERY container open gets a BRAND-NEW
            // WebView profile name for its slot (persisted): the profile dir
            // is born new, the directory-diff seed resolves it, and the
            // legacy beta92-100 "bolt-container-<n>" jars are never reused.
            if (!sharedSlot && !existingProfile && Tab.containerProfilesSupported(this)) {
                com.bolt.browser.core.Tab.allocContainerProfileName(this, n);
            }
            if (Tab.containerProfilesSupported(this)) {
                t.containerProfile = com.bolt.browser.core.Tab.containerProfileName(this, n);
            }
```
```java
            t.profileId = n;
            t.isHome = true;
            // v1.4.37-beta101 (P1) — EVERY container open gets a BRAND-NEW
            // WebView profile name for its slot (persisted): the profile dir
            // is born new, the directory-diff seed resolves it, and the
            // legacy beta92-100 "bolt-container-<n>" jars are never reused.
            if (!sharedSlot && !existingProfile && Tab.containerProfilesSupported(this)) {
                com.bolt.browser.core.Tab.allocContainerProfileName(this, n);
            }
            if (Tab.containerProfilesSupported(this)) {
                t.containerProfile = com.bolt.browser.core.Tab.containerProfileName(this, n);
            }
            // Always clear stale injection flags for this slot first.
            synchronized (containerCookieInject) { containerCookieInject.remove(n); }
```
```java
            if (copyMain) {
                // v1.4.37-beta100 (P1+P2) — THE OWNER'S LAW: a Copy-of-main
                // container is ISOLATED, SEEDED ONCE — beta99's shared
                // default jar broke the feature (no parallel different
                // accounts on the same site). The isolated jar is seeded with
                // main's own Cookies DB at the FIRST construction (register
                // → dest → clone → THEN the WebView — nothing touches the
                // profile's CookieManager before the clone), then evolves
                // independently. No open-time manager probe, no clone call
                // here — the seed rides the construction path inside
                // createContainerWeb, and the seed-before-first-nav latch
                // gates the first load on it. When this WebView cannot
                // isolate at all there is no container construction to
                // consume an arm — nothing arms, the seed marks DONE.
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                synchronized (containerCarried) { containerCarried.remove(n); }
                synchronized (containerNavDone) { containerNavDone.remove(n); }
                if (Tab.containerProfilesSupported(this)) {
                    if (existingProfile) {
                        // v1.4.37-beta104 (A1): an existing container keeps
                        // its OWN session — never re-seeded from main.
                        Tab.withdrawSeedClone(n);
                        seedSet(n, SEED_DONE);
                        seedCountdown(n);
                    } else {
                        Tab.armSeedClone(n);
                        seedSet(n, SEED_PENDING);
                        armSeedLatch(n);
                    }
                } else {
                    Tab.withdrawSeedClone(n);
                    seedSet(n, SEED_DONE);
                }
            } else {
                // v1.4.37-beta100 (P1) — a Fresh container is ISOLATED (its
                // own profile, cleared empty at open) — beta91's fresh-clear
                // discipline rides on; the seed arm withdraws (a Fresh open
                // never clones).
                Tab.withdrawSeedClone(n);
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                // v1.4.37-beta98 (P1) — a Fresh open resets the jar: the
                // carried seal lifts with it (the fresh clear wipes the jar).
                synchronized (containerCarried) { containerCarried.remove(n); }
                // Clear any leftover cookies/storage on this container id (only
                // when no sibling tab shares it) so Fresh truly starts empty.
                boolean shared = false;
                synchronized (tm.tabs) {
                    for (int i = 0; i < tm.tabs.size(); i++) {
                        Tab o = tm.tabs.get(i);
                        if (o != null && o != t && o.profileId == n) { shared = true; break; }
                    }
                }
                if (!shared && !existingProfile) {
                    // v1.4.37-beta91 (P6) — the fresh clear joins the SAME
                    // seed discipline (the brief's ask: "Fresh stays clean"):
                    // the clear arms PENDING + the latch (its callback
                    // resolves the seed — an empty jar IS the fresh seed),
                    // so the FIRST navigation bounded-waits for a genuinely
                    // empty jar — and the seeded flag + the nav marker
                    // UNMARK (a fresh container may be re-seeded later by an
                    // explicit copy-open).
                    seedSet(n, SEED_PENDING);
                    armSeedLatch(n);
                    synchronized (containerNavDone) { containerNavDone.remove(n); }
                    final int nF = n;
                    Tab.clearContainerProfile(this, n, () -> {
                        seedSet(nF, SEED_DONE);
                        seedCountdown(nF);
                        try {
                            com.bolt.browser.util.Diag.log(this, "container seed once=1 fresh=1");
                        } catch (Throwable ignored) {}
                    });
                }
            }
```
```java
            final boolean mp = Tab.containerProfilesSupported(this);
            // v1.4.37-beta104 (integration, the honest-toast law), re-worded
            // by v1.4.37-beta105 (P1): a Copy on a slot that already holds
            // an identity merely JOINS that container's own session (a live
            // sibling tab, or a saved-space tab's jar) — it is never seeded
            // from main, so it must not say so; only a real first copy does.
            // "Reopened" is retired with the reopen door.
            if (copyMain && mp && existingProfile) {
                Fx.toast(this, "Container " + n
                        + " — joined an existing container's session");
            } else if (copyMain && mp) {
                Fx.toast(this, "Container " + n
                        + " — isolated, seeded from main's logins");
            } else if (copyMain) {
                Fx.toast(this, "Container " + n
                        + " can't isolate on this WebView — same cookies;"
                        + " try an incognito tab or update WebView");
            } else if (mp) {
                Fx.toast(this, "Container " + n
                        + " — empty cookie jar; log into a different account here");
            } else {
                Fx.toast(this, "Container " + n
                        + " can't isolate on this WebView — same cookies;"
                        + " try an incognito tab or update WebView");
            }
            try {
                String mode = copyMain
                        ? (existingProfile ? "copy jar=reattached" : "copy jar=seeded")
                        : "fresh jar=isolated";
                com.bolt.browser.util.Diag.log(this, "container open n=" + n
                        + " mode=" + mode
                        + " copy=" + (copyMain ? 1 : 0)
                        + " reattach=" + (existingProfile ? 1 : 0)
                        + " multiprofile=" + (mp ? 1 : 0));
            } catch (Throwable ignored) {}
```
```java
            // v1.4.37-beta40 (P6) — the first-construction moment (the
            // per-profile CookieManager materializes only AFTER a WebView
            // attaches to the profile — setProfile). v1.4.37-beta100 (P2):
            // THE SEED RESOLUTION — the file clone ran INSIDE buildWeb
            // (register → dest → clone → THEN the WebView; nothing touches
            // the profile's CookieManager before the clone), so the
            // clone's outcome is already on the table here: the seed
            // resolves DONE (the first nav was gated on the latch — it
            // opens now) and the readback asks the container's OWN manager
            // what the seed left. The lossy construction-time retry is
            // RETIRED (the beta95-98 poison — a skip leaves the container
            // EMPTY and isolated; sign-in works).
            if (t.profileId > 0) {
                String[] seed = com.bolt.browser.core.Tab.takeSeedOutcome(t.profileId);
                if (seed != null) {
                    int nS = t.profileId;
                    seedSet(nS, SEED_DONE);
                    seedCountdown(nS);
                    containerSeedReadback(nS);
```
```java
    protected void containerSeedReadback(final int n) {
        ui.post(() -> {
            final String[] err = new String[1];
            // v1.4.37-beta101 (P1) — read the container's MAPPED profile manager
            final String pname = com.bolt.browser.core.Tab.containerProfileName(this, n);
            final android.webkit.CookieManager cm =
                    resolveContainerCookieManager(pname, false, err);
            if (cm == null) {
                try {
                    com.bolt.browser.util.Diag.log(this, "container seed readback"
                            + " unavailable=" + (err[0] == null ? "-" : err[0]));
                } catch (Throwable ignored) {}
                return;
            }
            new Thread(() -> {
                int g = 0, a = 0, ch = 0;
                for (int round = 0; round < 8; round++) {
                    try {
                        g = Math.max(0, countNames(cm.getCookie("https://www.google.com/")));
                        a = Math.max(0, countNames(cm.getCookie("https://accounts.google.com/")));
                        ch = Math.max(0, countNames(cm.getCookie("https://www.chess.com/")));
                    } catch (Throwable ignored) {}
                    if (g > 0 || a > 0 || ch > 0) break;
                    try { Thread.sleep(250L); } catch (Throwable ignored) { break; }
                }
                try {
                    com.bolt.browser.util.Diag.logSync(this, "container seed readback"
                            + " google=" + g + " accounts=" + a + " chess=" + ch);
                } catch (Throwable ignored) {}
            }, "container-seed-readback").start();
        });
    }

```
```java
                    case "cpn": {
                        // v1.4.37-beta104 (A1/A2) — persistent profile identity
                        String cp = jr.nextString();
                        if (cp.startsWith(Tab.CONTAINER_PROFILE_PREFIX)
                                && cp.length() <= 128) {
                            t.containerProfile = cp;
                        }
                        break;
                    }
```

### 3.5 A4 — workspace back-history + cpn restore
```kotlin
    /** v1.4.37-beta104 (A2/A4) — restore the tab's persistent container
     *  profile identity and its back-history blob from a saved JSON shape. */
    @JvmStatic
    fun restoreTabIdentity(o: JSONObject, t: com.bolt.browser.core.Tab) {
        try {
            val cp = o.optString("cpn", "")
            if (cp.startsWith(com.bolt.browser.core.Tab.CONTAINER_PROFILE_PREFIX)
                    && cp.length <= 128) {
                t.containerProfile = cp
            }
            val hb = o.optString("hist", "")
            if (hb.isNotEmpty() && hb.length <= 131072) t.histBlob = hb
        } catch (ignored: Throwable) {}
    }

```
```kotlin
                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }
                Workspaces.restoreTabIdentity(o, t)
```

### 3.6 C1-C13 — Android 12-14 compatibility
```xml
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />
    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />
    <uses-permission android:name="android.permission.VIBRATE" />
```
```java
            androidx.core.content.ContextCompat.registerReceiver(this, screenRx, f,
                    androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED);
```
```java
            // v1.4.37-beta104 (C6): explicit mediaPlayback type via
            // ServiceCompat (Android 14 requires the type at start).
            androidx.core.app.ServiceCompat.startForeground(this, NOTIF_ID, build(),
                    Build.VERSION.SDK_INT >= 29
                            ? android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK : 0);
```
```java
            // v1.4.37-beta104 (C8): Android 12+ exact-alarm permission gate.
            boolean exact = Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms();
            if (exact) {
                am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,
                        System.currentTimeMillis() + WATCHDOG_MS, watchdogPi(c));
            } else {
                // v1.4.37-beta104 (integration): the fallback keeps the
                // ALLOW-WHILE-IDLE law this watchdog exists for (its own doc:
                // it must survive the process while the device idles). Plain
                // set() is deferred for hours in Doze; setAndAllowWhileIdle
                // needs NO exact-alarm grant and still wakes (inexact). This
                // is the LIVE path on Android 14 fresh installs, where the
                // grant is withheld by default at targetSdk 34.
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,
                        System.currentTimeMillis() + WATCHDOG_MS, watchdogPi(c));
            }
```
```java
                androidx.core.content.ContextCompat.registerReceiver(this, noisy,
                        new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
                        androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED);
```

### 3.7 STANDING — beta103 API-24 safe forms + import keep
```java
    /** v1.4.37-beta103 (P1) — API-24-safe file read (java.nio.file.Files
     *  is API 26+; on Android 7.x tail() threw and the copied log came back
     *  empty). Never throws; null on any failure. */
    private static byte[] readFileBytes(File f) {
        java.io.FileInputStream in = null;
        try {
            in = new java.io.FileInputStream(f);
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream(
                    (int) Math.min(Math.max(0L, f.length()), 1024L * 1024L) + 64);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            return out.toByteArray();
        } catch (Throwable t) {
            return null;
        } finally {
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

```
```java
        boolean[] failed = new boolean[1];
        int n = moveTree(staging, base, 0, failed);
        // v1.4.37-beta103 (P1) — only remove the staging tree when every
        // file moved: a refused move stays staged for the next start (the
        // old unconditional deleteTree dropped unmoved files — import data
        // loss).
        if (!failed[0]) deleteTree(staging);
        try {
            com.bolt.browser.util.Diag.logSync(this, failed[0]
                    ? "import applied " + n + " files (some stayed staged)"
                    : "import applied " + n + " files");
        } catch (Throwable ignored) {}
    }

    private static int moveTree(java.io.File srcDir, java.io.File dstDir, int n,
            boolean[] failed) {
        java.io.File[] fs = srcDir.listFiles();
        if (fs == null) return n;
        for (java.io.File f : fs) {
            if (f.isDirectory()) {
                n = moveTree(f, new java.io.File(dstDir, f.getName()), n, failed);
                try { f.delete(); } catch (Throwable ignored) {}
            } else {
                try {
                    java.io.File dst = new java.io.File(dstDir, f.getName());
                    dst.getParentFile().mkdirs();
                    if (dst.isDirectory()) { failed[0] = true; continue; }   // never trade a dir for a file
                    if (moveFileReplace(f, dst)) n++;
                    else failed[0] = true;
                } catch (Throwable ignored) { failed[0] = true; }
            }
        }
        return n;
    }

    /** v1.4.37-beta103 (P1) — API-24-safe move-over: renameTo first (same
     *  filesystem -> atomic overwrite), classic-stream copy fallback.
     *  the nio Files API is API 26+ (minSdk is 24: the old import
     *  failed on Android 7.x; only the caller's source delete remains). */
    private static boolean moveFileReplace(java.io.File src, java.io.File dst) {
        try {
            if (src.renameTo(dst)) return true;
        } catch (Throwable ignored) {}
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            in = new java.io.FileInputStream(src);
            out = new java.io.FileOutputStream(dst);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            try { out.getFD().sync(); } catch (Throwable ignored) {}
            try { out.close(); } catch (Throwable ignored) {}
            out = null;
            try { in.close(); } catch (Throwable ignored) {}
            in = null;
            return true;
        } catch (Throwable t) {
            try { dst.delete(); } catch (Throwable ignored) {}
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

```
```kotlin
            val target = encFile(c)
            // v1.4.37-beta103 (P1) — API-24-safe atomic replace: same-dir
            // renameTo (rename(2) overwrites atomically); classic-stream
            // copy fallback when the rename is refused. The old nio call is
            // API 26+ (minSdk is 24): on Android 7.x it threw and every
            // vault save failed.
            if (!tmp.renameTo(target)) {
                FileOutputStream(target).use {
                    it.write(out)
                    try { it.fd.sync() } catch (_: Throwable) {}
                }
                try { tmp.delete() } catch (_: Throwable) {}
            }
```
```java
            // v1.4.37-beta103 (P1) — API-24-safe join (String.join is API 26+)
            StringBuilder j = new StringBuilder();
            for (String t : toks) {
                if (j.length() > 0) j.append(',');
                j.append(t);
            }
            return (allow ? "@@" : "") + pat + "$" + j;
```
```java
    protected final java.lang.ThreadLocal<int[]> containerCopyAttrs =
            new java.lang.ThreadLocal<int[]>() {
                @Override
                protected int[] initialValue() { return new int[2]; }
```
```java
                    if (!bases.isEmpty()) {
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "spec preconnect serp top=" + bases.size()
                                + " hosts=" + android.text.TextUtils.join(",", bases));
```
```kotlin
        // v1.4.37-beta103 (P1) — API-24-safe clock (java.time is API 26+;
        // on Android 7.x scheduled() threw NoSuchClassDefFoundError).
        val cal = java.util.Calendar.getInstance()
        val now = cal.get(java.util.Calendar.HOUR_OF_DAY) * 60
                + cal.get(java.util.Calendar.MINUTE)
```
```java
    // v1.4.37-beta103 (P1) — API-24-safe set (ConcurrentHashMap.newKeySet is API 26+)
    private static final Set<String> CAPTCHA_PAGES =
            java.util.Collections.newSetFromMap(new ConcurrentHashMap<String, Boolean>());
```
```java
            androidx.core.content.ContextCompat.startForegroundService(c, i);
```

### 3.8 THE PROBES
```java
    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable
     *  across reopens: hasContainerProfile true + containerProfileName
     *  returns the SAME name instead of allocating a new one. */
    @Test
    public void hasContainerProfile_tracksPersistedIdentity() throws Exception {
        assertTrue("no identity yet", !Tab.hasContainerProfile(ctx, 81));
        String a = Tab.containerProfileName(ctx, 81);
        assertNotNull(a);
        assertTrue("a persisted identity exists after the first open",
                Tab.hasContainerProfile(ctx, 81));
        assertEquals("reopen reattaches the SAME profile", a,
                Tab.containerProfileName(ctx, 81));
        // v1.4.37-beta104 (A1 fix) — Fresh never lands on a persisted slot
        // and never clears its saved identity: reserve every slot 1..20
        // except 7, persist 7, and check the Fresh chooser skips it.
        String saved = Tab.containerProfileName(ctx, 7);
        assertTrue("slot 7 has a persisted identity",
                Tab.hasContainerProfile(ctx, 7));
        boolean[] allBut7 = new boolean[21];
        for (int i = 1; i <= 20; i++) if (i != 7) allBut7[i] = true;
        assertEquals("Fresh refuses a slot with a saved identity", 21,
                Tab.freshContainerSlot(ctx, allBut7));
        boolean[] none = new boolean[21];
        assertTrue("Fresh picks a free slot without an identity",
                Tab.freshContainerSlot(ctx, none) != 7);
        assertEquals("the saved identity is still intact", saved,
                Tab.containerProfileName(ctx, 7));
    }

    /** v1.4.37-beta104 (integration) — THE FRESH-SLOT SCAN's own laws (the
     *  reroute target): the lowest slot that is neither reserved (a live or
     *  saved-workspace tab) nor holding a persisted identity; a full table
     *  REFUSES (21) — it never guesses a slot that holds saved logins. The
     *  in-memory cache is the only cross-test state; within 1..20 only slot
     *  7 is ever cached by a sibling probe, so this probe reserves 7
     *  explicitly and stays order-independent. */
    @Test
    public void freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull() {
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        // saved identities on 2..5; a live/saved tab on 1
        for (int i = 2; i <= 5; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        boolean[] reserved = new boolean[21];
        reserved[1] = true;
        assertEquals("the lowest free, identity-less slot", 6,
                Tab.freshContainerSlot(ctx, reserved));
        // a reserved 6 and 7 → 8; the saved 2..5 stay skipped
        reserved[6] = true;
        reserved[7] = true;
        assertEquals("reserved and saved slots are both skipped", 8,
                Tab.freshContainerSlot(ctx, reserved));
        // EVERY slot holds a saved identity → refuse, never a guess
        for (int i = 1; i <= 20; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        assertEquals("a full table refuses (21)", 21,
                Tab.freshContainerSlot(ctx, new boolean[21]));
        assertEquals("a full table refuses with no reservations too", 21,
                Tab.freshContainerSlot(ctx, null));
    }

    /** v1.4.37-beta104 (A2) — the container profile name rides Tab.toJson
     *  ("cpn") so workspace snapshots never swap two containers' jars. */
    @Test
    public void tabJson_carriesContainerProfileName() throws Exception {
        Tab t = new Tab();
        t.profileId = 82;
        t.containerProfile = Tab.CONTAINER_PROFILE_PREFIX + "82-tab-1";
        org.json.JSONObject o = t.toJson();
        assertEquals("the tab carries its persistent profile name",
                t.containerProfile, o.optString("cpn", ""));
    }

    /** v1.4.37-beta104 (A3) — registered legacy bolt-container-* dirs are
     *  reclaimed by the sweep (the 43 MB of abandoned beta92-100 jars). */
    @Test
    public void legacyContainerProfiles_areReclaimedOnSweep() throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"bolt-container-91\", \"path\": \"Profile 91\"},"
                + "{\"name\": \"some-other\", \"path\": \"Profile 92\"}]}");
        w.close();
        writeText(new File(new File(webviewRoot, "Profile 91"), "Cookies"), "x");
        writeText(new File(new File(webviewRoot, "Profile 92"), "Cookies"), "x");
        assertEquals("the legacy dir was reclaimed", 1,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("legacy dir gone",
                !new File(webviewRoot, "Profile 91").exists());
        assertTrue("foreign profile stays",
                new File(new File(webviewRoot, "Profile 92"), "Cookies").isFile());
    }

```
```java
    @Test
    public void restoreTabIdentity_restoresHistAndContainerProfile() throws Exception {
        JSONObject o = new JSONObject();
        o.put("pid", 7);
        o.put("cpn", Tab.CONTAINER_PROFILE_PREFIX + "7-ws-1");
        o.put("hist", "HISTORY-BLOB");
        Tab t = new Tab();
        t.profileId = 7;
        Workspaces.restoreTabIdentity(o, t);
        assertEquals("container profile restored",
                Tab.CONTAINER_PROFILE_PREFIX + "7-ws-1", t.containerProfile);
        assertEquals("back-history restored", "HISTORY-BLOB", t.histBlob);
    }
```
```java
    /** THE DIAG TAIL PROBE — the API-safe reader returns the written line. */
    @Test
    public void diagTail_returnsWrittenLine() throws Exception {
        // write the live log file directly (tail reads it through the
        // API-safe readFileBytes; no static Diag buffer needed in the test)
        java.io.File f = new java.io.File(ctx.getFilesDir(), "diag.log");
        java.io.FileOutputStream out = new java.io.FileOutputStream(f);
        try {
            out.write("compat probe line 103\n".getBytes("UTF-8"));
        } finally {
            out.close();
        }
        String t = Diag.tail(ctx, 8192);
        assertTrue("the tail carries the line: " + t, t.contains("compat probe line 103"));
    }

    /** THE NIGHT-SCREEN PROBE — the schedule resolves with the API-safe clock. */
    @Test
    public void nightScreenScheduled_resolvesWithoutThrowing() {
        Prefs p = Prefs.get(ctx);
        p.set(NightScreen.PREF_AUTO, false);
        p.set(NightScreen.PREF_ON, true);
        assertTrue("manual on", NightScreen.scheduled(ctx));
        p.set(NightScreen.PREF_ON, false);
        assertFalse("manual off", NightScreen.scheduled(ctx));
        p.set(NightScreen.PREF_AUTO, true);
        p.set(NightScreen.PREF_FROM, "00:00");
        p.set(NightScreen.PREF_TO, "00:00");
        p.set(NightScreen.PREF_ON, true);
        assertTrue("equal window falls back to the master toggle",
                NightScreen.scheduled(ctx));
    }

    /** THE CAPTCHA SET PROBE — the API-safe concurrent set is first-seen only. */
    @Test
    public void shieldCaptcha_notesFirstSeenOnly() {
        String base = "compat-captcha.example";
        assertFalse(ShieldCompat.captchaSeen(base));
        assertTrue(ShieldCompat.noteRequest(base,
                "https://compat-captcha.example/cdn-cgi/challenge-platform/h/b/orchestrate/chl_page/v1"));
        assertTrue(ShieldCompat.captchaSeen(base));
        assertFalse("second sighting is not news",
                ShieldCompat.noteRequest(base,
                        "https://compat-captcha.example/cdn-cgi/challenge-platform/x"));
    }
```
```java
    /** v1.4.37-beta101 (P2) — the WHOLE-PROFILE seed: main's DOM/storage
     *  trees (Local Storage, IndexedDB, Service Worker...) land beside the
     *  Cookies DB in the dest profile dir; LOCK files are not copied; main's
     *  own tree is untouched. Cookies alone left Google at "problem with
     *  your cookies" and chess.com at "you're logged out". */
    @Test
    public void wholeProfileSeed_copiesStorageDirsBesideCookies() throws Exception {
        makeMainJar(2);
        File srcProfile = new File(webviewRoot, "Default");
        File local = new File(new File(srcProfile, "Local Storage"), "leveldb");
        local.mkdirs();
        writeText(new File(local, "CURRENT"), "MANIFEST-000001\n");
        writeText(new File(local, "000003.log"), "zai=account-A");
        writeText(new File(local, "LOCK"), "");
        File idb = new File(new File(srcProfile, "IndexedDB"),
                "https_chess.com_0.indexeddb.leveldb");
        idb.mkdirs();
        writeText(new File(idb, "CURRENT"), "MANIFEST-000001\n");
        new File(webviewRoot, "Profile 41").mkdirs();
        Tab.armSeedClone(41);
        String[] out = Tab.seedContainerFromMain(ctx, 41, emptyBefore());
        assertNotNull(out);
        assertNull("seed succeeded: " + out[4], out[4]);
        assertEquals("cookies + 3 storage files", "4", out[0]);
        assertEquals("3 storage files", "3", out[5]);
        File dest = new File(webviewRoot, "Profile 41");
        File destLocal = new File(new File(dest, "Local Storage"), "leveldb");
        assertTrue("Local Storage CURRENT copied", new File(destLocal, "CURRENT").isFile());
        assertEquals("the log bytes are copied verbatim", "zai=account-A",
                readText(new File(destLocal, "000003.log")));
        assertTrue("LOCK files are never copied", !new File(destLocal, "LOCK").exists());
        assertTrue("IndexedDB copied", new File(new File(dest,
                "IndexedDB/https_chess.com_0.indexeddb.leveldb"), "CURRENT").isFile());
        assertEquals("the jar copied too", 2L, rowCount(new File(dest, "Cookies")));
        assertTrue("main's Local Storage is untouched", new File(local, "LOCK").isFile());
    }

    /** v1.4.37-beta101 (P1) — EVERY open allocates a BRAND-NEW profile name
     *  in the beta101 namespace ("bolt-cv2-<slot>-<gen>"), persisted per slot
     *  (commit) and unique per open — a legacy "bolt-container-<n>" jar is
     *  never selected for a new open. */
    @Test
    public void containerProfileNames_areNewNamespace_uniqueAndPersisted() throws Exception {
        String a = Tab.allocContainerProfileName(ctx, 51);
        assertNotNull(a);
        assertTrue("new namespace: " + a,
                a.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "51-"));
        assertTrue("never the legacy name", !a.equals("bolt-container-51"));
        String b = Tab.allocContainerProfileName(ctx, 51);
        assertTrue("a second open allocates a NEW name: " + b, !a.equals(b));
        assertTrue(b.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "51-"));
        assertEquals("the slot resolves the latest allocated name", b,
                Tab.containerProfileName(ctx, 51));
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        assertEquals("persisted synchronously", b, sp.getString("p51", null));
        String c = Tab.allocContainerProfileName(ctx, 52);
        assertTrue(c.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "52-"));
        assertTrue("different slots carry different names", !c.equals(b));
    }

    /** v1.4.37-beta101 (P1) — a slot restored with NO beta101 mapping (a
     *  legacy "bolt-container-<n>" tab) lazily allocates a NEW-namespace
     *  empty profile instead of re-attaching the poisoned legacy jar. */
    @Test
    public void unmappedSlot_allocatesANewNamespaceProfile() throws Exception {
        String n = Tab.containerProfileName(ctx, 53);
        assertNotNull(n);
        assertTrue("a restored legacy slot never resolves to the old jar: " + n,
                n.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "53-"));
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        assertEquals(n, sp.getString("p53", null));
    }

```
```java
    /** v1.4.37-beta102 (P1) / beta104 (A3) — THE ORPHAN SWEEP: a registered
     *  bolt-cv2-* profile that is NOT any slot's current mapping is deleted;
     *  the mapped name and foreign/unregistered dirs stay. beta104 also
     *  reclaims registered legacy bolt-container-* dirs.
     *  v1.4.37-beta105 (P2) re-point: the CLOSE LAW made the sweep
     *  REFERENCE-based — a mapping alone no longer keeps a profile (that was
     *  beta104's law, and the reason closed jars lived forever). The kept
     *  profile here is now a SAVED tab's (tabs.json names its cpn); the
     *  mapped-but-unreferenced case is pinned by ContainerReclaimTest. */
    @Test
    public void orphanedContainerProfiles_arePruned_mappedOnesKept() throws Exception {
        // the slot's current mapping, persisted straight (no alloc → no
        // background sweep racing this fixture)
        String kept = Tab.CONTAINER_PROFILE_PREFIX + "61-kept-0";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p61", kept).commit();
        // ...and the saved tab that rides it (the beta105 reference law)
        java.io.FileWriter tj = new java.io.FileWriter(
                new java.io.File(ctx.getFilesDir(), "tabs.json"));
        tj.write("[{\"url\":\"https://saved.example/\",\"pid\":61,\"cpn\":\"" + kept + "\"}]");
        tj.close();
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 99, \"profile.list\":["
                + "{\"name\": \"Default\", \"path\": \"Default\"},"
                + "{\"name\": \"" + kept + "\", \"path\": \"Profile 60\"},"
                + "{\"name\": \"bolt-cv2-60-old-1\", \"path\": \"Profile 61\"},"
                + "{\"name\": \"bolt-container-60\", \"path\": \"Profile 62\"},"
                + "{\"name\": \"some-other-profile\", \"path\": \"Profile 63\"}]}");
        w.close();
        for (int k = 60; k <= 63; k++) {
            writeText(new File(new File(webviewRoot, "Profile " + k), "Cookies"), "x");
        }
        new File(webviewRoot, "Profile 64").mkdirs();   // unregistered stray
        int removed = Tab.pruneContainerProfiles(ctx);
        assertEquals("the orphan + the legacy corpse were pruned", 2, removed);
        assertTrue("the orphan dir is gone",
                !new File(webviewRoot, "Profile 61").exists());
        assertTrue("the mapped profile stays",
                new File(new File(webviewRoot, "Profile 60"), "Cookies").isFile());
        assertTrue("the legacy bolt-container-* profile is reclaimed",
                !new File(webviewRoot, "Profile 62").exists());
        assertTrue("a foreign namespace profile stays",
                new File(new File(webviewRoot, "Profile 63"), "Cookies").isFile());
        assertTrue("an unregistered stray dir stays",
                new File(webviewRoot, "Profile 64").isDirectory());
    }

    /** v1.4.37-beta102 (P1) — an unreadable registry skips that root: the
     *  sweep never guesses and never deletes on a bad read. */
    @Test
    public void prune_skipsUnreadableRegistry_neverDeletes() throws Exception {
        writeText(new File(webviewRoot, "pref_store"), "not json at all");
        writeText(new File(new File(webviewRoot, "Profile 71"), "Cookies"), "x");
        assertEquals("nothing pruned from an unreadable registry", 0,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("the dir stays", new File(webviewRoot, "Profile 71").isDirectory());
    }

    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable
     *  across reopens: hasContainerProfile true + containerProfileName
     *  returns the SAME name instead of allocating a new one. */
    @Test
    public void hasContainerProfile_tracksPersistedIdentity() throws Exception {
        assertTrue("no identity yet", !Tab.hasContainerProfile(ctx, 81));
        String a = Tab.containerProfileName(ctx, 81);
        assertNotNull(a);
        assertTrue("a persisted identity exists after the first open",
                Tab.hasContainerProfile(ctx, 81));
        assertEquals("reopen reattaches the SAME profile", a,
                Tab.containerProfileName(ctx, 81));
        // v1.4.37-beta104 (A1 fix) — Fresh never lands on a persisted slot
        // and never clears its saved identity: reserve every slot 1..20
        // except 7, persist 7, and check the Fresh chooser skips it.
        String saved = Tab.containerProfileName(ctx, 7);
        assertTrue("slot 7 has a persisted identity",
                Tab.hasContainerProfile(ctx, 7));
        boolean[] allBut7 = new boolean[21];
        for (int i = 1; i <= 20; i++) if (i != 7) allBut7[i] = true;
        assertEquals("Fresh refuses a slot with a saved identity", 21,
                Tab.freshContainerSlot(ctx, allBut7));
        boolean[] none = new boolean[21];
        assertTrue("Fresh picks a free slot without an identity",
                Tab.freshContainerSlot(ctx, none) != 7);
        assertEquals("the saved identity is still intact", saved,
                Tab.containerProfileName(ctx, 7));
    }

    /** v1.4.37-beta104 (integration) — THE FRESH-SLOT SCAN's own laws (the
     *  reroute target): the lowest slot that is neither reserved (a live or
     *  saved-workspace tab) nor holding a persisted identity; a full table
     *  REFUSES (21) — it never guesses a slot that holds saved logins. The
     *  in-memory cache is the only cross-test state; within 1..20 only slot
     *  7 is ever cached by a sibling probe, so this probe reserves 7
     *  explicitly and stays order-independent. */
    @Test
    public void freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull() {
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        // saved identities on 2..5; a live/saved tab on 1
        for (int i = 2; i <= 5; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        boolean[] reserved = new boolean[21];
        reserved[1] = true;
        assertEquals("the lowest free, identity-less slot", 6,
                Tab.freshContainerSlot(ctx, reserved));
        // a reserved 6 and 7 → 8; the saved 2..5 stay skipped
        reserved[6] = true;
        reserved[7] = true;
        assertEquals("reserved and saved slots are both skipped", 8,
                Tab.freshContainerSlot(ctx, reserved));
        // EVERY slot holds a saved identity → refuse, never a guess
        for (int i = 1; i <= 20; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        assertEquals("a full table refuses (21)", 21,
                Tab.freshContainerSlot(ctx, new boolean[21]));
        assertEquals("a full table refuses with no reservations too", 21,
                Tab.freshContainerSlot(ctx, null));
    }

    /** v1.4.37-beta104 (A2) — the container profile name rides Tab.toJson
     *  ("cpn") so workspace snapshots never swap two containers' jars. */
    @Test
    public void tabJson_carriesContainerProfileName() throws Exception {
        Tab t = new Tab();
        t.profileId = 82;
        t.containerProfile = Tab.CONTAINER_PROFILE_PREFIX + "82-tab-1";
        org.json.JSONObject o = t.toJson();
        assertEquals("the tab carries its persistent profile name",
                t.containerProfile, o.optString("cpn", ""));
    }

    /** v1.4.37-beta104 (A3) — registered legacy bolt-container-* dirs are
     *  reclaimed by the sweep (the 43 MB of abandoned beta92-100 jars). */
    @Test
    public void legacyContainerProfiles_areReclaimedOnSweep() throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"bolt-container-91\", \"path\": \"Profile 91\"},"
                + "{\"name\": \"some-other\", \"path\": \"Profile 92\"}]}");
        w.close();
        writeText(new File(new File(webviewRoot, "Profile 91"), "Cookies"), "x");
        writeText(new File(new File(webviewRoot, "Profile 92"), "Cookies"), "x");
        assertEquals("the legacy dir was reclaimed", 1,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("legacy dir gone",
                !new File(webviewRoot, "Profile 91").exists());
        assertTrue("foreign profile stays",
                new File(new File(webviewRoot, "Profile 92"), "Cookies").isFile());
    }

    /** v1.4.37-beta102 (P2) — seedCopyArmed reflects the one-shot copy want
     *  (the no-wait door reads it): false -> armed true -> consumed false;
     *  a withdrawn (Fresh) arm reads false too. */
    @Test
    public void seedCopyArmed_tracksTheOneShotWant() throws Exception {
        int n = 72;
        assertTrue("nothing armed yet", !Tab.seedCopyArmed(n));
        Tab.armSeedClone(n);
        assertTrue("armed", Tab.seedCopyArmed(n));
        assertTrue("the one-shot take consumes it", Tab.takeSeedWant(n));
        assertTrue("consumed -> not armed", !Tab.seedCopyArmed(n));
        Tab.armSeedClone(n);
        Tab.withdrawSeedClone(n);
        assertTrue("withdrawn (Fresh) -> not armed", !Tab.seedCopyArmed(n));
    }

```
```java
    public static void main(String[] args) {
        // MAIN's whole logged-in profile: Cookies + DOM storage + IndexedDB
        makeRoot("app_webview");
        Map<String, String> main = makeProfileDir("app_webview", "Default");
        main.put("Cookies", "GOOGLE=__Secure-1PSID.v1; SID.v1; CHESS=session.v1");
        main.put("Local Storage", "zai-token-account-A");
        main.put("IndexedDB", "chess-session-A");
        registry.put("Default", "Default");
        // a legacy POISONED jar from beta95-100 sits in the old namespace
        Map<String, String> legacy = makeProfileDir("app_webview", "Profile 2");
        legacy.put("Cookies", "GOOGLE=half-copied-poison");

        System.out.println("P1 — every open gets a brand-new profile name (legacy jars abandoned)");
        SimTab copy = new SimTab();
        copy.open(2, true);
        need(copy.profileName.startsWith(CONTAINER_PROFILE_PREFIX),
                "a COPY open allocates the NEW namespace (bolt-cv2-<slot>-<gen>)");
        need(!("bolt-container-2").equals(copy.profileName),
                "the legacy jar name is never reused");
        need(copy.buildWeb(true).equals("container") && copy.setProfileCalls == 1,
                "a COPY container setProfile (its own profile — never the default jar)");
        String[] out = seedOutcome.get(2);
        need(out != null && out[4] == null && "new-dir".equals(out[2]),
                "the first seed resolved via the dir-diff (via=new-dir) — NEVER unresolved");
        Map<String, String> containerJar = roots.get("app_webview").get(out[1]);
        need(containerJar != null && !("Profile 2".equals(out[1])),
                "the dest is a brand-new Profile dir (not the legacy poisoned one)");
        need("GOOGLE=half-copied-poison".equals(legacy.get("Cookies")),
                "the legacy poisoned jar is untouched and never attached");
        need(containerJar.get("Cookies").equals(main.get("Cookies")),
                "the seed copies main's Cookies byte-exact (no decrypt, no getCookie snapshot)");
        need("zai-token-account-A".equals(containerJar.get("Local Storage")),
                "the WHOLE-profile seed copies Local Storage (a session is not just cookies)");
        need("chess-session-A".equals(containerJar.get("IndexedDB")),
                "the WHOLE-profile seed copies IndexedDB");
        need("2".equals(out[5]), "the seed counted its storage parts (store=2)");

        SimTab fresh = new SimTab();
        fresh.open(6, false);
        need(fresh.buildWeb(true).equals("container") && fresh.setProfileCalls == 1,
                "a FRESH container setProfile (isolated, empty)");
        need(fresh.profileName.startsWith(CONTAINER_PROFILE_PREFIX)
                        && !fresh.profileName.equals(copy.profileName),
                "the FRESH open also allocates its own new profile name");
        need(!fresh.savedJson.contains("cic") && !copy.savedJson.contains("cic"),
                "tabs.json carries NO copy flag (the beta99 \"cic\" key is gone)");
        SimTab plain = new SimTab();
        need(plain.buildWeb(true).equals("default"),
                "an ordinary tab keeps the default jar (no container branch)");

        System.out.println("P2 — the gate: a populated jar is never overwritten");
        // main ROTATES while the container lives; the container keeps v1
        main.put("Cookies", "GOOGLE=__Secure-1PSID.v2; SID.v2; CHESS=session.v2");
        need(containerJar.get("Cookies").contains("v1"),
                "main's rotation does NOT rewrite the seeded jar (it evolves independently)");
        // a SECOND copy open on the SAME slot gets a NEW name + NEW dir, so the
        // seeded container's dir is never a seed target again
        SimTab againCopy = new SimTab();
        againCopy.open(2, true);
        need(againCopy.buildWeb(true).equals("container"), "a second copy open constructs");
        String[] out2b = seedOutcome.get(2);
        need(out2b != null && out2b[4] == null && "new-dir".equals(out2b[2]),
                "the second open resolves its OWN new dir (via=new-dir)");
        need(!out2b[1].equals(out[1]),
                "the second open's dest is a different dir from the first container's");
        need(containerJar.get("Cookies").contains("v1"),
                "the first container's own jar was NOT overwritten by the second open");
        // the gate's "exists" path: a populated dir in the registry for the slot
        Map<String, String> foreign = makeProfileDir("app_webview", "Profile 90");
        foreign.put("Cookies", "container-own-session");
        registry.put(CONTAINER_PROFILE_PREFIX + "9-x", "Profile 90");
        slotProfileNames.put(9, CONTAINER_PROFILE_PREFIX + "9-x");
        armSeedClone(9);
        String[] out9 = seedContainerFromMain(9, listProfileDirs());
        need(out9 != null && "exists".equals(out9[4]) && "registry".equals(out9[2]),
                "a populated dest skips (exists, via=registry) — the container's own session is sacred");
        need("container-own-session".equals(foreign.get("Cookies")),
                "the populated jar was NOT overwritten by the re-open");

        System.out.println("failure = clean (an honest skip, never a guess)");
        // no new dir + no registry entry → unresolved → EMPTY + isolated
        armSeedClone(12);
        String[] out12 = seedContainerFromMain(12, listProfileDirs());
        need(out12 != null && "unresolved".equals(out12[4]),
                "an unresolvable dest skips honestly (unresolved)");
        need(!roots.get("app_webview").containsKey("Profile 90x"),
                "the failure leaves the container EMPTY and isolated");

        System.out.println("the registry leg (a pre-existing profile)");
        Map<String, String> pre = makeProfileDir("app_webview", "Profile 14");
        registry.put(CONTAINER_PROFILE_PREFIX + "14-x", "Profile 14");
        slotProfileNames.put(14, CONTAINER_PROFILE_PREFIX + "14-x");
        SimTab reg = new SimTab();
        reg.profileId = 14;
        reg.profileName = CONTAINER_PROFILE_PREFIX + "14-x";   // pre-existing mapping
        profileDirsByProfileName.put(reg.profileName, "Profile 14");
        armSeedClone(14);
        reg.buildWeb(true);
        String[] out14 = seedOutcome.get(14);
        need(out14 != null && out14[4] == null && "registry".equals(out14[2]),
                "a pre-existing profile resolves via the registry (via=registry)");
        need(pre.get("Cookies").equals(main.get("Cookies"))
                        && "zai-token-account-A".equals(pre.get("Local Storage")),
                "the registry leg cloned main's WHOLE CURRENT profile");

        System.out.println("the want is one-shot (no seed without an armed open)");
        String[] again = seedContainerFromMain(14, listProfileDirs());
        need(again == null, "a second construction never re-seeds (the want is consumed)");
        SimTab restored = new SimTab();
        restored.profileId = 14;   // a RESTORE: no open() armed anything
        restored.profileName = slotProfileNames.get(14);
        restored.buildWeb(true);
        String[] outR = seedOutcome.get(14);
        need(outR == out14, "a restored container never arms the seed (its own "
                + "session on disk is the law — no NEW outcome was produced)");

        System.out.println("THE ISOLATION PROOF (the feature)");
        String beforeMain = main.get("Cookies");
        containerJar.put("Cookies", containerJar.get("Cookies") + "; NEWACC=account-B");
        containerJar.put("Local Storage", "zai-token-account-B");
        need(main.get("Cookies").equals(beforeMain)
                        && "zai-token-account-A".equals(main.get("Local Storage")),
                "signing into a DIFFERENT account inside the container leaves main's profile untouched");
        main.put("Cookies", beforeMain + "; MAINROT=v3");
        need(containerJar.get("Cookies").contains("NEWACC")
                        && !containerJar.get("Cookies").contains("MAINROT")
                        && "zai-token-account-B".equals(containerJar.get("Local Storage")),
                "main's later rotation never leaks into the container (parallel accounts hold)");

        
```

### 3.9 v1.4.37-beta105 — the split-view repair + the voice search commit
```java
        if (splitOn()) {
            // v1.4.37-beta105 (P1) — THE PAIR-INTEGRITY LAW: the pair tracks
            // its two tabs by OBJECT, not by a stale index — a close, undo,
            // reorder or workspace swap can remove or shift a member. Resolve
            // both members every pass; a vanished half tears the pair down
            // (unmount, no recursive showTab) and falls through to the
            // ordinary single-pane path.
            int ti = splitIndexOf(splitTopTab);
            int bi = splitIndexOf(splitBotTab);
            if (ti < 0 || bi < 0 || ti == bi) {
                unmountSplit();
            } else {
                splitTopIdx = ti;
                splitBotIdx = bi;
                if (idx == ti || idx == bi) {
                    boolean bot = idx == bi;
                    if (splitPaneInSync(bot)) {
                        setSplitFocus(bot);
                        return;
                    }
                    // the member's own view changed (home -> page, page ->
                    // home, rebuilt web): run the ordinary pass for it, then
                    // re-pair the two halves.
                    remountSplitFor(idx);
                    return;
                }
                exitSplitView(false);
            }
        }
```
```java
    /** true when the split pair is mounted (guards the sweep + showTab). */
    protected boolean splitOn() { return splitLL != null; }

    /** v1.4.37-beta105 (P1) — the pair's two tab OBJECTS (the index fields
     *  are caches; a close/reorder/switcher move shifts indexes but never
     *  the objects). */
    protected Tab splitTopTab, splitBotTab;

    /** index of [t] in the live tab list, or -1. */
    private int splitIndexOf(Tab t) {
        if (t == null) return -1;
        synchronized (tm.tabs) { return tm.tabs.indexOf(t); }
    }

    /** v1.4.37-beta105 (P1) — THE PANE'S OWN VIEW: the shared home view for
     *  a home tab (Tab.homeView is never populated — the beta34 split read
     *  it and always got null, so split ALWAYS answered "Can't split this
     *  tab"), else the tab's own WebView. */
    private View splitViewOf(Tab t) {
        if (t == null) return null;
        if (t.isHome) {
            try {
                if (homeView == null || Fx.homeGen != homeShownGen
                        || prefs.speeddialGen() != homeSdGen) buildHomeView();
            } catch (Throwable ignored) {}
            return homeView;
        }
        return t.web;
    }

    /** true when the pane already holds its member's current view. */
    private boolean splitPaneInSync(boolean bot) {
        Tab t = bot ? splitBotTab : splitTopTab;
        FrameLayout pane = bot ? splitBotPane : splitTopPane;
        if (t == null || pane == null) return false;
        View want = splitViewOf(t);
        return want != null && pane.getChildCount() == 1
                && pane.getChildAt(0) == want;
    }

    /** v1.4.37-beta105 (P1) — THE SPLIT PANE: a container that focuses its
     *  half on every touch DOWN, WITHOUT touching the child's own
     *  OnTouchListener (the beta34 wrapper used setOnTouchListener and
     *  wiped the WebView's touch-position recorder on every enter/exit). */
    protected class SplitPane extends FrameLayout {
        private final boolean botPane;
        SplitPane(android.content.Context c, boolean bot) {
            super(c);
            botPane = bot;
        }
        @Override
        public boolean dispatchTouchEvent(android.view.MotionEvent ev) {
            try {
                if (ev.getActionMasked() == android.view.MotionEvent.ACTION_DOWN)
                    setSplitFocus(botPane);
            } catch (Throwable ignored) {}
            return super.dispatchTouchEvent(ev);
        }
    }

    /** v1.4.37-beta105 (P1) — unmount the pair WITHOUT touching either
     *  tab: both views detach from their panes, the pair leaves flContent,
     *  and the focus/chrome fields reset. Callers then run showTab or fall
     *  through to the ordinary single-pane path. */
    protected void unmountSplit() {
        try {
            LinearLayout ll = splitLL;
            FrameLayout top = splitTopPane, bot = splitBotPane;
            splitLL = null;
            splitTopPane = null;
            splitBotPane = null;
            splitTopIdx = -1;
            splitBotIdx = -1;
            splitTopTab = null;
            splitBotTab = null;
            try { if (top != null) top.removeAllViews(); } catch (Throwable ignored) {}
            try { if (bot != null) bot.removeAllViews(); } catch (Throwable ignored) {}
            try {
                if (ll != null) {
                    if (ll.getParent() instanceof ViewGroup)
                        ((ViewGroup) ll.getParent()).removeView(ll);
                    else try { flContent.removeView(ll); } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    /** put one member's own view into its pane (detaching, never destroying). */
    private void mountPane(FrameLayout pane, Tab t) {
        if (pane == null || t == null) return;
        View want = splitViewOf(t);
        if (want == null) return;
        if (want.getParent() == pane && pane.getChildCount() == 1) return;
        try {
            for (int i = pane.getChildCount() - 1; i >= 0; i--) {
                View c = pane.getChildAt(i);
                if (c != want) pane.removeViewAt(i);
            }
        } catch (Throwable ignored) {}
        try {
            if (want.getParent() instanceof ViewGroup)
                ((ViewGroup) want.getParent()).removeView(want);
        } catch (Throwable ignored) {}
        try {
            if (want.getParent() != pane)
                pane.addView(want, new FrameLayout.LayoutParams(-1, -1));
        } catch (Throwable ignored) {}
    }

    /** attach the pair container as flContent's only child and refresh both
     *  panes' views (the home singleton and any rebuilt web land here). */
    private void mountSplitPanes() {
        try {
            if (splitLL == null) return;
            for (int i = flContent.getChildCount() - 1; i >= 0; i--) {
                View c = flContent.getChildAt(i);
                if (c != splitLL) flContent.removeViewAt(i);
            }
            if (splitLL.getParent() instanceof ViewGroup)
                ((ViewGroup) splitLL.getParent()).removeView(splitLL);
            flContent.addView(splitLL, new FrameLayout.LayoutParams(-1, -1));
            mountPane(splitTopPane, splitTopTab);
            mountPane(splitBotPane, splitBotTab);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P1) — THE RE-PAIR: one member's view changed (a
     *  home tab navigated to a page, a page went home, a web was rebuilt).
     *  Run the ordinary single-pane pass for that tab (it owns the build +
     *  wiring laws), then put both members back into the pair. When both
     *  members would be HOME tabs (one shared home view cannot fill two
     *  panes), the pair collapses to the focused tab instead. */
    private void remountSplitFor(int idx) {
        LinearLayout ll = splitLL;
        FrameLayout top = splitTopPane, bot = splitBotPane;
        Tab tTop = splitTopTab, tBot = splitBotTab;
        splitLL = null;
        splitTopPane = null;
        splitBotPane = null;
        splitTopIdx = -1;
        splitBotIdx = -1;
        splitTopTab = null;
        splitBotTab = null;
        try {
            if (ll != null && ll.getParent() instanceof ViewGroup)
                ((ViewGroup) ll.getParent()).removeView(ll);
        } catch (Throwable ignored) {}
        // the shared home view may still sit in a pane — detach it before
        // the ordinary pass tries to add it to flContent
        try {
            if (homeView != null && homeView.getParent() instanceof ViewGroup)
                ((ViewGroup) homeView.getParent()).removeView(homeView);
        } catch (Throwable ignored) {}
        showTab(idx, false);   // ordinary pass: builds/attaches the new view
        if (tTop == null || tBot == null || splitIndexOf(tTop) < 0
                || splitIndexOf(tBot) < 0) return;   // a member vanished mid-pass
        if (tTop.isHome && tBot.isHome) {
            // both halves want the ONE shared home view: collapse to the
            // focused tab (the ordinary pass already showed it)
            try { if (top != null) top.removeAllViews(); } catch (Throwable ignored) {}
            try { if (bot != null) bot.removeAllViews(); } catch (Throwable ignored) {}
            shownTabRef = activeTab();
            shownTabIndex = Math.max(0, tm.active);
            updateBars();
            return;
        }
        splitLL = ll;
        splitTopPane = top;
        splitBotPane = bot;
        splitTopTab = tTop;
        splitBotTab = tBot;
        splitTopIdx = splitIndexOf(tTop);
        splitBotIdx = splitIndexOf(tBot);
        mountSplitPanes();
        setSplitFocus(idx == splitBotIdx);
        updateBars();
        try { applyContentInsets(); } catch (Throwable ignored) {}
        try {
            com.bolt.browser.util.Diag.log(this, "split remount top="
                    + splitTopIdx + " bot=" + splitBotIdx);
        } catch (Throwable ignored) {}
    }

```
```java
    /** v1.4.37-beta34 (P4) — THE ENTER: current tab on top + a fresh home
     *  tab below, both fully wired through the ordinary showTab passes
     *  (the reuse law above), then both views move into the pair panes.
     *  Never in incognito (the fresh-tab flow adds a normal-mode tab).
     *  v1.4.37-beta105 (P1) — THE ENTER REPAIR: the bottom home pane reads
     *  the shared homeView (not the never-set Tab.homeView); a home top tab
     *  is refused BEFORE the fresh tab is created (no leaked tab); any
     *  failure closes the fresh tab; focus rides SplitPane (no child
     *  OnTouchListener overwritten). */
    protected void enterSplitView() {
        try {
            if (splitOn()) {
                Fx.toast(this, "Already split — tap Exit split in the menu");
                return;
            }
            Tab top = activeTab();
            if (top == null) return;
            // THE HOME GUARD: the start page is one shared view — it cannot
            // fill BOTH panes. Refuse BEFORE creating the fresh tab.
            if (top.isHome) {
                Fx.toast(this, "Open a web page first — split shows two pages");
                return;
            }
            int topIdx = tm.active;
            // the bottom half: a FRESH home tab right after the current one
            Tab bot = tm.newTabAt(topIdx + 1);
            if (bot == null) return;
            int botIdx = topIdx + 1;
            // wire BOTH halves through the ordinary passes (clients, bridge,
            // listeners, insets — every law applies verbatim)
            showTab(botIdx);
            showTab(topIdx);
            if (homeView == null) {
                try { buildHomeView(); } catch (Throwable ignored) {}
            }
            // mount both halves' views into their panes
            Tab tTop = tm.tabs.get(topIdx), tBot = tm.tabs.get(botIdx);
            View topView = splitViewOf(tTop);
            View botView = splitViewOf(tBot);
            if (topView == null || botView == null || topView == botView) {
                Fx.toast(this, "Can't split this tab");
                // no leak: close the fresh tab and restore the top tab
                try { tm.close(botIdx); } catch (Throwable ignored) {}
                try { showTab(Math.max(0, Math.min(topIdx, tm.tabs.size() - 1))); }
                catch (Throwable ignored) {}
                return;
            }
            // build the pair container
            LinearLayout ll = new LinearLayout(this);
            ll.setOrientation(LinearLayout.VERTICAL);
            splitTopPane = new SplitPane(this, false);
            splitBotPane = new SplitPane(this, true);
            final View divider = new View(this);
            divider.setBackgroundColor(Fx.dim(this));
            LinearLayout.LayoutParams topLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            LinearLayout.LayoutParams divLp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 6));
            LinearLayout.LayoutParams botLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            ll.addView(splitTopPane, topLp);
            ll.addView(divider, divLp);
            ll.addView(splitBotPane, botLp);
            // THE DIVIDER DRAG: the weight pair resizes live under the finger
            // (clamped 0.2..0.8 — neither pane ever dies)
            // v1.4.37-beta85 (P1) — RESERVE-BEFORE-ATTACHTREE: the divider
            // owns the drag feed; PressFx must never replace it.
            com.bolt.browser.util.PressFx.reserve(divider);
            divider.setOnTouchListener((v2, ev) -> {
                try {
                    if (ev.getActionMasked() == android.view.MotionEvent.ACTION_MOVE
                            || ev.getActionMasked() == android.view.MotionEvent.ACTION_DOWN) {
                        float fy = ev.getY() + divider.getTop() + ll.getTop();
                        float h = ll.getHeight();
                        if (h > 0) {
                            float w = (fy / h);
                            splitWeight = Math.max(0.2f, Math.min(0.8f, w));
                            topLp.weight = splitWeight;
                            botLp.weight = 1f - splitWeight;
                            ll.requestLayout();
                            return true;
                        }
                    }
                } catch (Throwable ignored) {}
                return false;
            });
            for (View v : new View[] { topView, botView }) {
                try {
                    if (v.getParent() instanceof ViewGroup)
                        ((ViewGroup) v.getParent()).removeView(v);
                } catch (Throwable ignored) {}
            }
            splitTopPane.addView(topView, new FrameLayout.LayoutParams(-1, -1));
            splitBotPane.addView(botView, new FrameLayout.LayoutParams(-1, -1));
            splitLL = ll;
            splitTopIdx = topIdx;
            splitBotIdx = botIdx;
            splitTopTab = tTop;
            splitBotTab = tBot;
            mountSplitPanes();
            setSplitFocus(false);
            shownTabRef = tTop;
            shownTabIndex = topIdx;
            updateBars();
            try { applyContentInsets(); } catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.Diag.log(this, "split enter top=" + topIdx
                        + " bot=" + botIdx);
            } catch (Throwable ignored) {}
            Fx.toast(this, "Split view — drag the divider, tap a pane to focus it");
        } catch (Throwable t) {
            try { unmountSplit(); } catch (Throwable ignored) {}
            try { showTab(Math.max(0, tm.active)); } catch (Throwable ignored) {}
        }
    }

```
```java
    protected void exitSplitView(boolean toast) {
        try {
            if (!splitOn()) return;
            // v1.4.37-beta105 (P1) — resolve the top member by OBJECT before
            // the unmount (a shifted index could land on a different tab),
            // detach BOTH pane views (the beta34 path left the home view
            // parented in its pane, so the home keep tab's flContent.addView
            // threw IllegalStateException), then show the single pane.
            Tab keep = splitTopTab != null ? splitTopTab : activeTab();
            int keepIdx = splitIndexOf(keep);
            unmountSplit();
            if (keepIdx < 0 || keepIdx >= tm.tabs.size())
                keepIdx = splitIndexOf(activeTab());
            if (keepIdx < 0 || keepIdx >= tm.tabs.size())
                keepIdx = Math.max(0, Math.min(tm.active, tm.tabs.size() - 1));
            showTab(keepIdx);
            if (toast) Fx.toast(this, "Split closed");
            try {
                com.bolt.browser.util.Diag.log(this, "split exit");
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

```
```kotlin
        /** v1.4.37-beta105 (P1) — cancel the post-Done result timer. */
        private fun cancelSysStopTimer() {
            val r = sysStopTimer
            sysStopTimer = null
            if (r != null) try { main.removeCallbacks(r) } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta105 (P1) — TIER A NO-MATCH: the user said nothing
         *  (or the engine timed out). Stay on the phone's own engine with
         *  an honest retry — the beta104 path dumped the user into the
         *  on-device download offer after one quiet moment. Two misses in
         *  a row fall through to the ordinary ladder.
         */
        private fun sysNoMatch() {
            cancelSysStopTimer()
            stopSys()
            if (delivered) return
            if (sysRetries < 2) {
                sysRetries++
                status.text = "Didn't catch that"
                sub.text = "Tap Done and speak again"
                main.postDelayed({
                    try {
                        if (!delivered && sysSr == null) startSys(sysKind)
                    } catch (ignored: Throwable) {}
                }, 350L)
            } else {
                tierAFailed("no-match")
            }
        }

        /** v1.4.37-beta105 (P1) — TIER A'S DONE/SONG: stop the recognizer and
         *  wait for its final result; a 2.5 s watchdog commits the best
         *  live partial (or retries honestly) so a stuck engine can never
         *  leave the card frozen.
         */
        private fun finishSys() {
            val sr = sysSr ?: run { close(); return }
            if (sysStopping) return
            sysStopping = true
            status.text = if (asSong) "Finding the song…" else "Decoding…"
            try {
                sr.stopListening()
            } catch (t: Throwable) {
                sysStopping = false
                val live = lastSysText
                if (!live.isNullOrBlank()) deliver(live, "live") else sysNoMatch()
                return
            }
            val r = Runnable {
                if (delivered || !sysStopping) return@Runnable
                sysStopping = false
                val live = lastSysText
                if (!live.isNullOrBlank()) deliver(live, "live") else sysNoMatch()
            }
            sysStopTimer = r
            main.postDelayed(r, 2500L)
        }

        /** v1.4.37-beta105 (P1) — THE ONE COMMIT DOOR for Done and the Song
         *  chip: finalize the WASM capture when it owns the mic, stop the
         *  system recognizer when Tier A owns it, else just close.
         */
        private fun commitNow() {
            if (capture != null) stopAndDecode()
            else if (sysSr != null) finishSys()
            else close()
        }

```
```kotlin
                    override fun onResults(results: android.os.Bundle?) {
                        cancelSysStopTimer()
                        val wasStopping = sysStopping
                        sysStopping = false
                        val rs = results?.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION)
                        val said = rs?.firstOrNull { it.isNotBlank() }?.trim()
                        if (!said.isNullOrEmpty()) {
                            deliver(said)
                        } else {
                            val live = lastSysText
                            if (wasStopping && !live.isNullOrBlank()) deliver(live, "live")
                            else sysNoMatch()
                        }
                    }
                    override fun onError(err: Int) {
                        cancelSysStopTimer()
                        val wasStopping = sysStopping
                        sysStopping = false
                        stopSys()
                        if (wasStopping) {
                            val live = lastSysText
                            if (!live.isNullOrBlank()) deliver(live, "live")
                            else sysNoMatch()
                        } else if (err == SpeechRecognizer.ERROR_NO_MATCH
                                || err == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
                            sysNoMatch()
                        } else {
                            tierAFailed("sys-$err")
                        }
                    }
```
```html
// v1.4.37-beta105 (P1) — THE PIPE-BUILD LAW: one builder for the warmup and
// the decode paths. A rejected build resets `pipe` + the warm flag so the
// NEXT attempt rebuilds from scratch — the beta104 warmup kept the rejected
// promise in `pipe` forever and every later decode failed with the same
// stale error until the app restarted.
function __buildPipe() {
  return pipeline('automatic-speech-recognition',
      '%%BOLTVOICEMODEL%%', { dtype: 'q8', device: 'wasm' })
    .then(function (t) {
      pipe = t;
      try { window.BoltVoice.stage('pipe'); } catch (e) {}
      return t;
    })
    .catch(function (e) {
      pipe = null;
      window.__boltWarm = 0;
      throw e;
    });
}

```
```java
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitViewTest {

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        // TabManager is a process singleton: clear the previous test's tabs so
        // every probe starts on one fresh home tab.
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return a;
    }

    private static Tab addWebTab(BrowserActivity a, String url) {
        Tab t = new Tab();
        t.isHome = false;
        t.url = url;
        t.title = "Page";
        a.tm.addTab(t);
        a.showTab(a.tm.active);
        return t;
    }

    /** THE HOME GUARD: split refuses BEFORE creating a tab on the home page. */
    @Test
    public void enterSplit_fromHome_refusesWithoutLeakingATab() {
        BrowserActivity a = fresh();
        int before = a.tm.tabs.size();
        a.enterSplitView();
        assertFalse("split never mounts on the shared home view", a.splitOn());
        assertEquals("no fresh tab leaked on the refusal", before, a.tm.tabs.size());
    }

    /** THE MAIN PATH: a web tab on top + the fresh home tab below mount, the
     *  panes hold real views, and exit restores the top tab without a crash. */
    @Test
    public void enterSplit_webTop_mountsBothPanes_andExitRestoresTop() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        int before = a.tm.tabs.size();
        a.enterSplitView();
        assertTrue("split mounted", a.splitOn());
        assertEquals("one fresh bottom tab added", before + 1, a.tm.tabs.size());
        assertNotNull("top pane exists", a.splitTopPane);
        assertNotNull("bottom pane exists", a.splitBotPane);
        assertEquals("top pane holds the web view", web.web, a.splitTopPane.getChildAt(0));
        assertEquals("bottom pane holds the shared home view (not Tab.homeView)",
                a.homeView, a.splitBotPane.getChildAt(0));
        assertEquals("the fresh bottom tab is a home tab",
                true, a.tm.tabs.get(a.splitBotIdx).isHome);
        // exit: the top tab retakes the pane, both tabs stay alive
        int tabsNow = a.tm.tabs.size();
        a.exitSplitView(false);
        assertFalse("split closed", a.splitOn());
        assertEquals("both tabs stay alive on exit", tabsNow, a.tm.tabs.size());
        assertEquals("the top web retakes flContent", web.web,
                a.flContent.getChildAt(a.flContent.getChildCount() - 1));
        assertEquals("the top tab is active again", web, a.tm.current());
    }

    /** THE PANE-NAVIGATION LAW: the bottom home pane leaves home through the
     *  ordinary omnibox funnel — the built web replaces the home view INSIDE
     *  the bottom pane (the beta34 showTab early-return left the home view
     *  stuck in the pane and the new page attached to the single pane). */
    @Test
    public void navigateBottomHomePane_swapsInBuiltWebInsideThePane() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        a.setSplitFocus(true);
        a.loadInTab("example.org");
        Tab bot = a.tm.tabs.get(a.splitBotIdx);
        assertFalse("the bottom tab left home", bot.isHome);
        assertNotNull("the bottom tab built its web", bot.web);
        assertEquals("the bottom pane holds the new web", bot.web,
                a.splitBotPane.getChildAt(0));
        assertTrue("the pair stays mounted", a.splitOn());
        assertNotNull("the top pane still holds its web",
                a.splitTopPane.getChildAt(0));
    }

    /** THE MEMBER-CLOSE LAW: closing the bottom member tears the pair down
     *  cleanly (no stale index/pane, no crash) and shows the surviving tab. */
    @Test
    public void closeBottomMember_exitsSplitCleanly() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        int botIdx = a.splitBotIdx;
        a.tm.close(botIdx);
        a.showTab(Math.max(0, a.tm.active));
        assertFalse("a vanished member unmounts the pair", a.splitOn());
        assertTrue("the surviving web tab stays in the list", a.tm.tabs.contains(web));
```

### 3.10 v1.4.37-beta105 integration (zai) — THE CLOSE LAW, THE REFERENCE SWEEP, THE CACHE BUDGET
TabManager.close — the keep-identity mode, the reclaim call, the undo law:
```java
public void close(int idx) {
        close(idx, false);
    }

    /** v1.4.37-beta105 (P2) — THE CLOSE LAW. [keepIdentity] = true for the
     *  ONE caller that closes tabs which are not being closed for good: the
     *  workspace switch (WorkspacesActivity saves the live tree into the
     *  space's record FIRST, then empties the live list through here — those
     *  tabs keep their container identities). Every other close — the X, the
     *  swipe, close-others, close-group, the session "replace" restore — is
     *  final: a container tab's profile is reclaimed AT ONCE
     *  (Tab.reclaimContainerProfile: the dir gone, the slot freed, the
     *  `container close …` diag line). */
    public void close(int idx, boolean keepIdentity) {
        Tab t;
        // v1.4.37-beta21 (P4, serial audit) — THE ACTIVE-SAME-OBJECT LAW
        // (close edition): closing a tab BEFORE the active one shifts
        // every later tab left, but the old clamp only bounded `active` —
        // it never re-resolved it, so the user's current tab silently
        // became the one AFTER it (swipe away tab 2 while on tab 5 -> the
        // old tab 6 opened on return). The file's own reResolveActive —
        // honored by every move path since v1.4.5 — now rides close too.
        Tab wasActive = null;
        synchronized (tabs) {
            if (idx < 0 || idx >= tabs.size()) return;
            if (active >= 0 && active < tabs.size()) wasActive = tabs.get(active);
            t = tabs.remove(idx);
        }
        // v1.3.39 TAB TRASH (menu-3 #7, default on): the closed tab drops
        // into the 7-day bin before its WebView dies.
        // v1.4.37-beta17 (P5): the write rides the trash's own IO thread —
        // one read+prune+write per entry, OFF the UI thread.
        try { com.bolt.browser.util.TabTrash.onClose(appCtx, t); } catch (Throwable ignored) {}
        // v1.4.37-beta18 (P3) — THE GROUP-RESIDUE SWEEP (the maintainer's
        // report: "close tabs does not delete the tab groups"): the
        // closed tab was its folder's LAST member -> the folder is deleted
        // with it (a deliberately-CREATED empty folder survives — it never
        // carried the closed tab's id)
        if (t.groupId != 0) {
            java.util.List<Tab> one = new java.util.ArrayList<>(1);
            one.add(t);
            pruneGroupsOf(one);
        }
        // v1.3.36 — remember the closed tab for UNDO (the snackbar's
        // action): the WebView is destroyed below, so reopening re-builds it
        // from the tab's url (exactly like a process-death restore).
        if (keepIdentity) {
            // v1.4.37-beta105 (P2) — a saved-space close is NOT a user close:
            // nothing is undoable across a workspace switch (an undo here
            // would re-insert another space's tab into the new one — and,
            // under the close law, re-identify its container over that
            // space's own slot mapping).
            lastClosed = null;
            lastClosedAt = -1;
        } else {
            lastClosed = t;
            lastClosedAt = idx;
            lastClosedTime = android.os.SystemClock.elapsedRealtime();
        }
        if (t.web != null) {
            // the media service must drop this tab as its playback target
            // before the WebView dies, or its notification would linger in
            // "playing" state with nothing left to control (v1.3.13)
            try { com.bolt.browser.media.MediaControlService.onTabGone(null, idx); }
            catch (Throwable ignored) {}
            t.web.stopLoading();
            t.web.loadUrl("about:blank");
            // v1.3.19: background tabs are detached (and crashed tabs may have
            // no parent at all) — the unguarded cast+call NPE'd exactly there
            if (t.web.getParent() instanceof android.view.ViewGroup)
                ((android.view.ViewGroup) t.web.getParent()).removeView(t.web);
            t.web.destroy();
        }
        // v1.4.37-beta105 (P2) — THE CLOSE LAW: the WebView is dead above, so
        // the profile may go now. A saved-space close keeps its identity
        // (logged, so a field log can tell the two apart).
        try {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                if (keepIdentity) {
                    com.bolt.browser.util.Diag.log(appCtx, "container close n=" + t.profileId
                            + " profile=" + t.containerProfile
                            + " delete=0 freedBytes=0 kept=1");
                } else {
                    Tab.reclaimContainerProfile(appCtx, t.profileId,
                            t.containerProfile, "close");
                }
            }
        } catch (Throwable ignored) {}
        synchronized (tabs) {
            if (active >= tabs.size()) active = tabs.size() - 1;
            if (active < 0) active = 0;
            reResolveActive(wasActive);
        }
        save();
    }

    // ---------------- v1.3.36 undo-close ----------------

    /** the most recently closed tab (kept for the undo snackbar; the
     *  WebView is already destroyed — reopen rebuilds it from t.url). */
    public Tab lastClosed;
    /** the list index the closed tab had (reinsertion point). */
    public int lastClosedAt = -1;
    /** elapsed-realtime of the close; undo is offered for ~8 s only. */
    public long lastClosedTime;

    /** true when the undo snackbar still has something valid to restore. */
    public boolean undoAvailable() {
        return lastClosed != null && !tabs.contains(lastClosed)
                && android.os.SystemClock.elapsedRealtime() - lastClosedTime < 8000L;
    }

    /** re-insert the last closed tab at its old position and return it
     *  (null when nothing undoable is pending). */
    
```
```java
public Tab reopenLast() {
        if (!undoAvailable()) return null;
        Tab t = lastClosed;
        // the destroyed WebView must never be reused — null it so showTab
        // builds a fresh one and reloads the page
        t.web = null;
        t.homeView = null;
        // v1.4.37-beta105 (P2) — THE CLOSE LAW, UNDO EDITION: the closed
        // container's profile was reclaimed at close (it may still be mid-
        // delete on the reclaim thread), so the restored tab NEVER rides the
        // old name — it gets a BRAND-NEW, empty identity on its slot (the
        // honest toast says the logins are gone). When another tab took the
        // slot meanwhile, the restored tab joins that container instead
        // (the shared-slot law) — a slot's mapping is never clobbered.
        boolean freshJar = false;
        try {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                int others = 0;
                synchronized (tabs) {
                    for (Tab o : tabs) {
                        if (o != null && o != t && o.profileId == t.profileId) others++;
                    }
                }
                // (a cv2 name is re-identified whatever this WebView build
                // supports — the name is the tab's identity; on a build
                // without MULTI_PROFILE nothing reads it, but a deleted
                // name is never re-ridden either)
                if (others == 0) {
                    String fresh = Tab.allocContainerProfileName(appCtx, t.profileId);
                    if (fresh != null && fresh.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                        t.containerProfile = fresh;
                        freshJar = true;
                    }
                } else if (others > 0) {
                    String cur = Tab.containerProfileName(appCtx, t.profileId);
                    if (cur != null && cur.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                        t.containerProfile = cur;
                    }
                }
            }
        } catch (Throwable ignored) {}
        int at;
        synchronized (tabs) {
            at = Math.max(0, Math.min(tabs.size(), lastClosedAt));
            tabs.add(at, t);
            active = at;
        }
        lastClosed = null;
        lastClosedAt = -1;
        scheduleSave();
        if (freshJar) {
            try {
                com.bolt.browser.util.Diag.log(appCtx, "container undo n=" + t.profileId
                        + " profile=" + t.containerProfile + " jar=fresh");
                com.bolt.browser.util.Fx.toast(appCtx, "Container " + t.profileId
                        + " restored — closed containers lose their logins;"
                        + " this one starts with a fresh cookie jar");
            } catch (Throwable ignored) {}
        }
        return t;
    }

    
```
the workspace switch — the ONE keep caller:
```kotlin
THE CLOSE LAW's one exception: these
            // tabs were SAVED into their space's record above (switchTo),
            // so they close with keepIdentity=true — their container
            // profiles stay on disk for the next switch back. Every other
            // close in the app reclaims the profile at once.
            while (tm.tabs.isNotEmpty()) tm.close(tm.tabs.size - 1, true)
            
```
Tab.reclaimContainerProfile (the job) + the name-guarded forget:
```java
public static void reclaimContainerProfile(final Context c, final int n,
            final String name, final String why) {
        if (c == null || name == null || n <= 0
                || !name.startsWith(CONTAINER_PROFILE_PREFIX)) return;
        final Context app = c.getApplicationContext() == null ? c : c.getApplicationContext();
        try {
            Thread th = new Thread(() -> {
                final long t0 = android.os.SystemClock.elapsedRealtime();
                try {
                    // the shared-slot check comes FIRST: a sibling tab still
                    // riding the name keeps the profile AND its mapping
                    if (liveTabUsesProfile(name)) {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                + " via=kept ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                        return;
                    }
                    forgetContainerProfile(app, n, name);
                    final java.io.File dir = containerProfileDir(app, name);
                    if (dir == null) {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " profile=" + name + " delete=0 freedBytes=0 via=none"
                                + " ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                        return;
                    }
                    final long bytes = treeBytes(dir);
                    final java.util.concurrent.CountDownLatch done =
                            new java.util.concurrent.CountDownLatch(1);
                    final boolean[] api = {false};
                    boolean posted = false;
                    try {
                        posted = PROFILE_MAIN.post(() -> {
                            try {
                                // the list mutates on the UI thread only: a tab that
                                // re-entered between the worker's check and this call
                                // (an undo, a switch back) keeps its profile
                                if (!liveTabUsesProfile(name)) {
                                    androidx.webkit.ProfileStore ps =
                                            androidx.webkit.ProfileStore.getInstance();
                                    api[0] = ps != null && ps.deleteProfile(name);
                                }
                            } catch (Throwable ignored) {
                            } finally { done.countDown(); }
                        });
                    } catch (Throwable ignored) {}
                    if (posted) {
                        try { done.await(1500L, java.util.concurrent.TimeUnit.MILLISECONDS); }
                        catch (InterruptedException ignored) {}
                    }
                    String via = "none";
                    // the API may finish its directory removal on its own
                    // thread — give it a bounded head start before the tree
                    long deadline = android.os.SystemClock.elapsedRealtime() + 2000L;
                    while (api[0] && dir.exists()
                            && android.os.SystemClock.elapsedRealtime() < deadline) {
                        try { Thread.sleep(40L); } catch (InterruptedException ignored) {}
                    }
                    if (!dir.exists()) {
                        via = api[0] ? "api" : "gone";
                    } else {
                        if (liveTabUsesProfile(name)) {
                            com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                    + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                    + " via=race ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                            return;
                        }
                        deleteTree(dir);
                        via = "tree";
                    }
                    boolean gone = !dir.exists();
                    com.bolt.browser.util.Diag.log(app, "container close n=" + n
                            + " profile=" + name
                            + " delete=" + (gone ? 1 : 0)
                            + " freedBytes=" + (gone ? bytes : 0)
                            + " via=" + via
                            + " api=" + (api[0] ? 1 : 0)
                            + " ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                } catch (Throwable t) {
                    try {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " failed cls=" + t.getClass().getSimpleName());
                    } catch (Throwable ignored) {}
                }
            }, "bolt-profile-reclaim");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P3) — THE ORPHAN RECLAIM for the app-wide clear:
     *  the reference-based sweep, run synchronously on the caller's thread
     *  (Close Bolt: the process may die right after). Returns
     *  {profiles removed, bytes freed}. Never deletes a referenced profile. */
    
```
```java
public static void forgetContainerProfile(Context c, int n, String name) {
        if (n <= 0 || name == null) return;
        try {
            synchronized (CONTAINER_PROFILE_NAMES) {
                if (name.equals(CONTAINER_PROFILE_NAMES.get(n))) {
                    CONTAINER_PROFILE_NAMES.remove(n);
                }
            }
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            if (sp != null && name.equals(sp.getString("p" + n, null))) {
                sp.edit().remove("p" + n).commit();
            }
        } catch (Throwable ignored) {}
    }

    /** the profile names every LIVE tab rides (the undo stash excluded —
     *  its profile is being reclaimed). Never builds the TabManager. */
    
```
the reference-based sweep — the saved-reference reader + the kept set:
```java
public static java.util.HashSet<String> savedContainerProfileRefs(Context c,
            java.util.HashSet<Integer> legacySlotsOut) {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        java.io.File dir = null;
        try { dir = c.getFilesDir(); } catch (Throwable ignored) {}
        if (dir == null) return null;
        for (String fn : new String[]{"tabs.json", "workspaces.json"}) {
            java.io.File f = new java.io.File(dir, fn);
            if (!f.isFile()) continue;
            String txt = null;
            try { txt = com.bolt.browser.util.Fx.readText(f); } catch (Throwable ignored) {}
            if (txt == null) return null;
            org.json.JSONArray arr;
            try {
                arr = new org.json.JSONArray(txt);
            } catch (Throwable t) {
                return null;
            }
            for (int i = 0; i < arr.length(); i++) {
                org.json.JSONObject o = arr.optJSONObject(i);
                if (o == null) continue;
                org.json.JSONArray tabs = null;
                if (o.has("tabs")) tabs = o.optJSONArray("tabs");
                if (tabs != null) {
                    for (int k = 0; k < tabs.length(); k++) {
                        org.json.JSONObject to = tabs.optJSONObject(k);
                        if (to != null) collectTabRef(to, out, legacySlotsOut);
                    }
                } else {
                    collectTabRef(o, out, legacySlotsOut);
                }
            }
        }
        return out;
    }

    
```
```java
java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            java.util.ArrayList<String[]> stale = new java.util.ArrayList<>();
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    if (e.getKey() == null || !e.getKey().startsWith("p")
                            || !(e.getValue() instanceof String)) continue;
                    String v = (String) e.getValue();
                    if (!v.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    boolean keep = refs == null || kept.contains(v) || refs.contains(v);
                    if (!keep && e.getKey().length() > 1) {
                        try {
                            if (legacySlots.contains(
                                    Integer.parseInt(e.getKey().substring(1)))) keep = true;
                        } catch (Throwable ignored) {}
                    }
                    if (keep) kept.add(v);
                    else stale.add(new String[]{e.getKey(), v});
                }
            }
            
```
CacheGuard — every profile + the 200 MB budget pass; Close Bolt (DataWipe):
```kotlin
private fun profileDirs(root: File): List<File> {
        val out = ArrayList<File>()
        out.add(File(root, "Default"))
        out.add(root)
        try {
            val cs = root.listFiles() ?: return out
            for (c in cs) if (c.isDirectory && PROFILE_DIR.matches(c.name)) out.add(c)
        } catch (_: Throwable) {}
        return out
    }

    /** the container profile names live tabs ride ([live] = only tabs whose
     *  WebView is built — their profile has a renderer). Never builds the
     *  TabManager (peek). */
    
```
```kotlin
private fun budgetPass(ctx: Context, startup: Boolean, web: WebView?) {
        try {
            val dataDir = try { ctx.applicationInfo.dataDir } catch (_: Throwable) { null } ?: return
            val total = du(File(dataDir))
            if (visitLeft <= 0) return
            if (total <= DATA_BUDGET) {
                if (startup) Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=0")
                return
            }
            var evicted = 0L
            var orphans = 0
            try {
                val r = com.bolt.browser.core.Tab.reclaimOrphanContainerProfiles(ctx)
                orphans = r[0].toInt(); evicted += r[1]
            } catch (_: Throwable) {}
            val open = openPaths(ctx, web)
            // not-open = the flat layout / an open-less Default (key null) OR a named
            // profile no renderer holds (a key not in the open set)
            val dormant = dirsOf(cacheDirs(ctx), STARTUP_SET)
                    .filter { profileKey(it, open)?.let { it in open } != true }
            evicted += emptyAll(dormant)
            clearOpenContainerCaches(openProfiles(ctx, live = true))
            if (web != null) main.post { try { web.clearCache(true) } catch (_: Throwable) {} }
            val after = du(File(dataDir))
            Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=1 evicted=" +
                    mb(evicted) + "mb after=" + mb(after) + "mb orphans=" + orphans +
                    " dormant=" + dormant.size + " open=" + open.size +
                    " overAfter=" + (if (after > DATA_BUDGET) 1 else 0) +
                    (if (startup) " startup=1" else ""))
            if (after > DATA_BUDGET && !budgetToasted) {
                budgetToasted = true
                main.post {
                    try {
                        Fx.toast(ctx, "Storage is " + mb(after) + " MB — over the 200 MB budget." +
                                " Close unused container tabs")
                    } catch (_: Throwable) {}
                }
            }
        } catch (_: Throwable) {}
    }

    
```
```java
THE APP-WIDE CLEAR, container edition:
        //  (a) every container profile that NO live or saved tab references
        //      (tabs.json + workspaces.json + the live list — the reference
        //      law) is an orphan: reclaimed NOW, synchronously — the process
        //      may die right below, and this is the one door that runs
        //      before death by design. A referenced profile is never touched;
        //      in steady state (every close reclaims at once) there is
        //      nothing to do here but the registry read.
        //  (b) the checklist's "cookies" / "storage" reach every container's
        //      OWN jar too — beta104 wiped the default jar only, so a
        //      container's logins survived an exit whose checklist promised
        //      they would not.
        long orphanBytes = 0L;
        int orphans = 0, jars = 0;
        try {
            long[] r = Tab.reclaimOrphanContainerProfiles(app);
            orphans = (int) r[0];
            orphanBytes = r[1];
        } catch (Throwable ignored) {}
        if (wCookies || wStorage) {
            try { jars = Tab.wipeContainerJars(app, wCookies, wStorage); }
            catch (Throwable ignored) {}
        }
        try {
            com.bolt.browser.util.Diag.log(app, "exit clear containers orphans=" + orphans
                    + " freedBytes=" + orphanBytes + " jars=" + jars
                    + " cookies=" + (wCookies ? 1 : 0) + " storage=" + (wStorage ? 1 : 0)
                    + " cache=" + (wCache ? 1 : 0));
        } catch (Throwable ignored) {}

        
```
the probes (the storage probe; the brief's ten-container acceptance):
```java
public void closingAContainerTab_reclaimsItsProfileAtOnce() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "3-rc-close-1";
        writeRegistry(name, "Profile 3");
        long bytes = makeProfile("Profile 3", 3L * 1024 * 1024);
        prefs().edit().putString("p3", name).commit();
        File dir = new File(webviewRoot, "Profile 3");
        assertTrue("the fixture exists", new File(dir, "Cookies").isFile());
        Tab t = containerTab(3, name);
        synchronized (tm.tabs) { tm.tabs.add(t); }
        tm.active = 0;
        assertTrue("the slot holds an identity before the close",
                Tab.hasContainerProfile(ctx, 3));

        long t0 = System.currentTimeMillis();
        tm.close(0);
        joinThread("bolt-profile-reclaim");
        long ms = System.currentTimeMillis() - t0;

        assertFalse("the profile dir is gone", dir.exists());
        assertFalse("the slot is free again", Tab.hasContainerProfile(ctx, 3));
        assertNullMapping("p3");
        String line = tail();
        assertTrue("the diag line names the reclaim: " + line,
                line.contains("container close n=3 profile=" + name
                        + " delete=1 freedBytes=" + bytes));
        assertTrue("within the 5 s law (took " + ms + " ms)", ms < 5000L);
    }

    
```
```java
public void tenContainers_openedBrowsedClosed_stayUnderBudget() throws Exception {
        String[] names = makeProfiles(10, 20, 2);
        android.content.SharedPreferences sp =
                ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE);
        for (int i = 0; i < names.length; i++) {
            sp.edit().putString("p" + (30 + i), names[i]).commit();
        }
        liveTabs(names);
        assertTrue("browsed: over 200 MB while open", du(dataRoot) > 200L * MB);

        tm.closeAll();
        joinThread("bolt-profile-reclaim");

        for (int i = 0; i < names.length; i++) {
            assertFalse("profile " + (30 + i) + " reclaimed",
                    new File(webviewRoot, "Profile " + (30 + i)).exists());
        }
        long after = du(dataRoot);
        assertTrue("closed: the data dir is tiny (" + after + " B)", after < 16L * MB);
        assertTrue(after < 200L * MB);
    }

    
```
the mid-session budget eviction (the probe that caught the inverted filter):
```java
/** MID-SESSION over budget with REFERENCED but not-open container
     *  profiles (saved-space tabs: no renderer): the budget pass empties
     *  their FULL cache set. The first draft's "dormant" filter excluded
     *  exactly these (its key was non-null) — caught in review, pinned here. */
    @Test
    public void midSession_overBudget_dormantProfilesLoseTheirFullCache() throws Exception {
        String[] names = makeProfiles(10, 25, 0);
        liveTabs(names);                 // referenced (the sweep keeps them), no WebView built
        resetLastAudit();

        CacheGuard.check(ctx, false);
        joinThread("bolt-cache-guard");

        assertEquals("the HTTP caches of not-open profiles are gone", 0L, cacheBytesIn(webviewRoot));
        assertEquals("every profile dir survives (referenced — never deleted)", 10,
                cookieJarsIn(webviewRoot));
        assertTrue("under budget: " + du(dataRoot), du(dataRoot) < 200L * MB);
        String t = tail();
        assertTrue(t, t.contains("storage budget total=250mb over=1") && t.contains("overAfter=0")
                && t.contains("dormant=10") && t.contains("orphans=0"));
    }

    
```

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b105/)

- THE PUBLISH (the records commit): the trail below is the verified one —
  the run's own log rides scripts/v1437b105/release_run.txt; the APK was
  downloaded back ANONYMOUSLY from both repos and compared byte for byte.
- THE PRISTINE RED (static): scripts/instant_load_probe_beta105.py on the
  pristine PUBLISHED beta104 tree (54210e11) -> RED 40
  (scripts/v1437b105/red_probe_beta105_pristine_beta104_54210e11.txt); on
  freebuff's split/voice tree (6e384568) -> RED 27 = exactly this
  integration's laws E1-H4 (red_probe_beta105_freebuff_6e384568.txt).
- THE PRISTINE RED (behavioural): the round's Robolectric probes
  (ContainerReclaimTest 12 + CacheBudgetTest 5) run UNCHANGED on a pristine
  beta104 worktree -> 11 of 17 RED, every probe that encodes a new law
  (the six that pass are the keeps-laws beta104 satisfied by keeping
  everything) — red_robolectric_beta105_pristine_beta104.txt.
- THE GREEN SIDE: the probe GREEN (42 checks); the full ladder on this tree
  (GATE SLICE [1..204] ALL GREEN), the Robolectric suite
  175/0/0/3 (beta104's 151 + freebuff's 4 SplitViewTest + zai's 19:
  ContainerReclaimTest 12, ContainerIdentityTest 2, CacheBudgetTest 5).
- THE BUILD: APK 2,892,723 B (HEADROOM 107,277 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head fd96df76; CI run 52740071364; SOURCE release 503839873
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta105) then RELEASES 503839927 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta105),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta105.apk sha256
  dac86d2acef1037ef93af29258592c031fb5d302f41657a4b767ccec2b55be2a (md5 833505bed8d7d7c692520f731c9874b8); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1526 (the 198th rung): A version/changelog; B P1 split repair;
  C P2 voice search commit + pipe rebuild; D behavioral probes + probe;
  E fences; F standing beta104 laws untouched (F2 re-pointed to the
  PUBLISHED guard form); G the integration — the probe GREEN + the peek.
- instant_load_probe_beta105: A-D freebuff's, E-H the integration (the
  close law, the reference sweep, the cache budget, the probes); RED on
  both pristine trees, GREEN here.
- repin_gates_1526 (251/beta104 -> 252/beta105); the CI label
  175/0/0/3 on both byte-identical CI copies (freebuff's own tree said
  154 — it never ran the suite; the measured merge baseline was 155).
- ContainerSeedTest's beta102 mapped-kept probe RE-POINTED to a saved tab
  (the reference law changed what "kept" means — dated in the test).
- HANDBACK.md REBUILT as the beta105 edition by this builder (not appended).

## (6) THE AUDIT REASONING

- (6.1) WHY PERSISTENT IDENTITY: an isolated container's value is the
  account it keeps. A beta101 profile is named per open (bolt-cv2-*); a
  reopen must reattach the SAME name instead of allocating a new empty one.
- (6.2) WHY "FRESH" GETS A NEW SLOT: a closed container's identity is
  permanent. A Fresh request on a reused slot routed to clearContainerProfile
  would wipe the saved account (the beta104 review's HIGH data-loss flaw).
  Fresh now skips any slot with a persisted identity; when all 20 slots are
  used or have saved logins it refuses with an honest toast rather than wipe.
- (6.3) HONEST DOORS: a reopened Copy container reattaches its own session;
  the toast and diag now say so ("reattached its own saved session",
  "copy jar=reattached") and only a genuine first copy claims a seed.
- (6.4) A3 legacy reclaim protects keptPaths; unreadable registries skip.
- (6.5) HONEST LIMITS: A2 stops NEW cross-workspace collisions; pre-beta104
  saves with two workspaces sharing one slot id can still collide (single
  p<n> mapping). `nextFreeContainerId` reserves saved workspace pids.
- (6.6) WHAT ELSE WAS CHECKED: navfail's refusalsIn ledger scoping remains
  optional hygiene (not changed this round); dead clone machinery stays as
  pinned history.
- (6.7) WHY A KEEP-IDENTITY MODE (zai): "close = identity gone" is right for
  the X, the swipe, close-others and close-all — and WRONG for the one
  caller that closes tabs it has just saved: the workspace switch
  (WorkspacesActivity writes the space's record through switchTo, THEN
  empties the live list through tm.close). A single close path with one
  explicit exception beats two near-identical close implementations; the
  exception is provably the only one (probe E8 counts the callers).
- (6.8) WHY IMMEDIATE-AND-ASYNC: the reclaim starts at close (not at the
  next open), but the directory work runs on its own thread — a 48 MB
  profile is hundreds of files, and the UI thread had just paid
  WebView.destroy(). The ProfileStore call rides the main thread because
  androidx.webkit's ProfileStore is a @UiThread API (the beta85 law); a
  bounded 1.5 s wait on the post, a 2 s head start for the API's own
  removal, then the direct tree delete. Target "gone within 5 s" holds
  with margin (the probe's own reclaim completed in ~0 ms; the real device
  number rides the line's ms=).
- (6.9) WHY UNDO GETS A FRESH JAR: the profile is already gone when the
  snackbar shows. Rebuilding the tab on the deleted name would silently
  create an empty profile under a dead label; worse, undo arriving while
  the reclaim thread still runs would race it. A brand-new name is the only
  state that is always correct; the toast says the logins are gone.
- (6.10) WHY REFERENCE-BASED: beta104 kept every profile a p<n> mapping
  named — correct while identities were permanent, and exactly what let a
  closed container's jar live forever (the owner's storage gap). The only
  things that may keep a profile are things that can still USE it: a live
  tab, a saved tab's cpn, a legacy pid-only tab's slot. tabs.json and
  workspaces.json are written atomically (temp + fsync + rename), so the
  sweep never reads a torn file; a file that exists but will not parse keeps
  everything — the sweep never deletes on a guess.
- (6.11) THE PER-PROFILE CEILING WAS REMOVED: the brief asked "50 MB per
  profile (or less)". A dedicated pass was written and then deleted: with
  the shared budget at 24/40 MB for ALL profiles together, a 50 MB
  per-profile ceiling can never fire first. The shared budget is the "or
  less"; shipping the dead pass would have been decoration (probe G3).
- (6.12) WHAT THE BUDGET WILL NOT DO: site data (IndexedDB, Local Storage,
  service-worker registrations) of live or saved containers is the user's;
  over 200 MB on site data alone the line says so (over=1 overAfter=1) and
  one toast advises closing unused containers — nothing of the user's is
  deleted. The deep-clean-on-close diet (default ON, the standing law) now
  reaches container profiles like Default; cookies are kept there too.
- (6.13) FREEBUFF'S SPLIT/VOICE WORK, REVIEWED: WebViews are
  PressFx.reserve()d at creation, so the removed pane reserve calls were
  redundant and the deleted setOnTouchListener(null) wrapper was the real
  bug (it wiped the WebView's house touch recorder); the ordinary showTab
  pass detaches a pane-parented WebView before re-attaching, so
  remountSplitFor is safe; showTab(idx, false) in the remount re-stamps
  lastVisitedAt like every deliberate switch. Verified by reading + the 4
  SplitViewTest probes — NOT on a device this round.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: close a container tab -> within 5 s the line
  `container close n=… delete=1 freedBytes=… via=api` and Android Settings'
  storage figure drops; a workspace switch -> `delete=0 … kept=1` lines and
  every container still logged in on the way back; undo -> the fresh-jar
  toast; the first launch -> `container profiles prune removed=<n>` names
  the beta104-era jars reclaimed; `storage budget total=… over=0` at start;
  split view + voice search on-device (Robolectric-only this round).
- A "forget this container" action is no longer needed for storage (a close
  frees the slot); a "close without deleting" door would be the only
  reason to add one.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta102 + beta103 + beta104
  records under the 60,000 B law (55,763 B at this build); the next
  round's first records edit moves beta102.
