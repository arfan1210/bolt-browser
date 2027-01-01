# v1.4.37-beta4 — the independent verification record (wip4)

Every root cause below was re-verified against the beta3 tree (`wip/v1437`
@ 5eaaed5) — file:line — and against the field read-back (RMX2020,
Android 10, v1.4.37-beta3, diag 12-01 22:40-23:00), BEFORE any probe was
written. The verdicts name where this session AGREES or DISAGREES with
the task's analysis (right symptom, possibly wrong mechanism). The RED
probes in `scripts/v1437d/` pin each verdict.

## Field-evidence triage first

- ACCEPTED rows (edge-swipe back door=bolt, the external-link
  duplication, diag privacy, the youtube SPA climb) touch NOTHING that
  fixed them — the page marker is not reverted, the exclusion rects are
  not reverted, the cold-replay veto is not reverted.
- TWO law breaches carry the two-strikes rule (one failed read-back
  each): the LAUNCH LAW (perf launch ms=1930 > 1200) and the FPS LAW
  (qr fps=15/14 < 24). Their fixes MUST be new mechanisms, not tuned
  constants: P7 = the metadata/blobs split + the idle-riding prewarm;
  P8 = the per-frame time budget + the miss cadence.
- The QoL ask (cards) and the diagnostics ask (richer) shape P6/P10.

## P1 — the switch overlay shows a ZOOMED-IN glitch. VERDICT: AGREE (mechanism sharpened)

- `BrowserActivity.java:6106` (`addSnapOverlay`): the overlay ImageView
  sets `ImageView.ScaleType.FIT_XY` — STRETCH to fill, aspect ignored.
- `util/Fx.java:393-404` (`screenshot(View)`): the full snap is
  `w × h/2` — the canvas translates up h/4 and draws, capturing the
  MIDDLE HALF of the page. A 1080×2400 view yields a 1080×1200 snap
  (aspect 0.9) into a 0.45-aspect view: FIT_XY = a 2× vertical stretch
  of the destination's middle half — the field's "ZOOMED-IN glitch of
  the destination tab for a moment".
- The retained snap (src=mem) inherits the SAME 1:1 aspect
  (`retainedSwitchSnap` downscales `t.snap` — `:6033-6041`), and its
  ≤360 px dims stretch even harder (4-8×) through FIT_XY.
- The fade trigger (`:6126-6136`): an OnPreDrawListener on the CONTENT
  starts the fade on the first pre-draw + an UNCONDITIONAL 500 ms
  `postDelayed` fallback — two honest gaps: the first pre-draw of a
  freshly rebuilt WebView can be a blank compositor frame (the crossfade
  starts revealing blank), and the diag never names WHICH trigger fired.
- AGREE with the task's mechanism (fill/crop scaleType). FIX:
  scaleType=FIT_CENTER over the theme web background (letterbox, never
  crop/zoom), the pre-draw trigger kept + named
  (`fadeStart=first-draw|clock`), the fallback capped 200 ms, and the
  diag carries the snap dims vs the view dims.

## P2 — PTR steals inner-scroller drags (AI chats) and flings. VERDICT: AGREE

- `util/PtrTouchGate.java:36-52` (`arm`): gates on `scrollY > 0f` — the
  WEBVIEW's own scroll. `MediaAwareContent.webScrollY()` (`:164-174`)
  reads `BoltWeb.getScrollY()` — the DOCUMENT scroll only.
- An AI chat (Gemini/ChatGPT-style) scrolls an INNER DIV: the document
  never scrolls, `getScrollY()` is 0 FOREVER — the gate believes "page
  at top" on EVERY drag inside the chat, arms at dy ≥ 20 px
  (`MediaAwareContent.java:199-217`), intercepts, and the child gets
  ACTION_CANCEL (`:216`) — the scroller stalls (drag stolen); a
  long-enough drag commits a false refresh. The field's
  `ptr arm=1 scrollY=0 then commit=0 pull=0` is exactly this row.
- The fling steal: the same intercept fires on the drag phase of a fast
  fling — the fling never starts in the child.
- AGREE with the mechanism. FIX: at DOWN the pane probes the scrollable
  chain under the finger via JS (elementFromPoint → nearest scrollable
  ancestors; any inner scroller that can still scroll up vetoes the
  gesture), a velocity gate (a fast vertical fling is a scroll, not a
  pull), a short dwell before intercept, the nested-scroll belt kept,
  per-site PTR opt-out + a global pull-distance row, and the diag names
  the veto: `ptr veto=inner|velocity|pref|home|sel scrollY= chain=N`.

## P3 — gesture toggles need an app restart. VERDICT: AGREE (2 read sites cached/structural, 2 already live)

- edgeNav: `setupEdgeSwipe()` (`BrowserActivity.java:2618-2620`) returns
  early when `!prefs.edgeNav()` — the overlay view is created ONCE at
  `:614` (onCreate path). Toggle OFF → the view STAYS (gestures still
  arm through the anonymous onTouchEvent); toggle ON after an OFF start
  → setup never re-runs (no view exists). `applySystemGestureExclusion`
  (`:2750-2752`) early-returns on OFF too — rects applied while ON are
  never CLEARED on OFF (a dead overlay keeps owning the system edge).
- pullToRefresh: `mac.setPullEnabled(prefs.pullToRefresh())` at `:2238`
  (setup) and `:5225` (skin rebuild) — `MediaAwareContent` caches
  `pullEnabled` and the arm consults the CACHED flag
  (`MediaAwareContent.java:199-201`). A flip is stale until a recreate.
- toolbarSwipe: `:2956` reads `prefs.toolbarSwipe()` per gesture DOWN —
  ALREADY LIVE (no change).
- hideBarsScroll: `:7080` reads the pref LIVE per scroll event — ALREADY
  LIVE (no change).
- dock flip (urlBarBottom): intentionally recreates (the pinned
  test_reloadgate law — a layout-level change). UNCHANGED.
- AGREE with the mechanism. FIX: the Prefs wrapper grows a same-process
  change listener registry (`Prefs.OnPrefChange`); BrowserActivity
  registers for the gesture keys — edgeNav flips apply/unapply the
  overlay + the exclusion rects immediately (and re-apply on dock
  flips through the existing layout listener), pullToRefresh flips
  re-arm the pane (setPullEnabled) — never an activity recreate; the
  arm decisions consult the LIVE pref per event (a live supplier for
  the pane); diag `gesture prefs apply=live key= value=`.

## P4 — long-press prioritizes an image NEAR the finger over the link UNDER it. VERDICT: AGREE with the symptom; the TASK'S MECHANISM REFUTED

- The task's hypothesis ("probeJs tests the img at/near the point before
  walking the anchor chain") is REFUTED: `util/AnchorResolve.probeJs`
  (`:39-44`) resolves `e.closest('a')` FIRST — the img is a secondary
  field of the same probe, evaluated after the anchor.
- THE REAL CORPSE: `BrowserActivity.java:10255-10262` — the sync gate's
  IMAGE branch runs BEFORE the coordinates probe:
  `if (hit == HitTestGate.IMAGE) { showLinkSheet(... image rows ...);
  return true; }` — the probe (`:10279-10322`) never runs for an image
  hit. On Google results the OEM sync hit-test reports an IMAGE (the
  field's `longpress type=8 door=image`) while the LINK sits under the
  finger — the image menu wins and the link sheet never opens.
- Secondary findings fixed in the same pass: `closest('a')` does not
  cross shadow-DOM boundaries (the composed ancestor chain walk is
  added), and the coordinate scale rides the deprecated
  `WebView.getScale()` (`:10282`) — modern WebViews return 1.0; the
  probe now computes the scale in-page (`visualViewport.scale`).
- AGREE with the symptom. FIX: the anchor resolves FIRST for EVERY
  long-press (the probe fires before any door; shadow-DOM aware;
  `a[href]` up the composed chain); the image door fires ONLY when no
  anchor exists at the point (the sync IMAGE leg moves behind the
  probe's answer); the small image radius for pure images stays (the
  sync hit + the probe's img field); selection never stolen (no anchor
  + no image = the plain return-false path); diag
  `longpress type= resolved= door=sheet|image|selection src=coords
  prio=anchor|image hrefhost=`.

## P5 — a YouTube video keeps playing after navigating away. VERDICT: AGREE

- `util/Prefs.java:297`: `bgPlay() = b("bgPlay", true)` — GLOBAL ON is
  the default; the only per-site leg is an opt-OUT
  (`BrowserActivity.java:1901` `siteBool(host, "noBg", false)`).
- The verified corpse stands: media ownership hands over only when a
  NEW video plays — nothing stops the departing page:
  (a) a main-frame navigation to a different base domain fires no stop
  (the old document's media rides the WebView's audio session until the
  new page claims it);
  (b) a tab switch KEEPS the playing tab attached by law
  (`:5277-5281` — the cross-tab media carry-over, bgPlay on, no per-site
  opt-out) — the audio keeps playing while the user is on another tab;
  (c) the home park explicitly spares media (`:7272-7277` ParkGate's
  media exception; `:7188`).
- The STOP CHANNEL already exists: `window.__boltCmd('stop')` via
  evaluateJavascript (`MediaControlService.sendCmd:1080-1099` — the
  MediaHook machinery; `resolveMediaTab()` resolves the tab). Nothing
  calls it on departure.
- The keepalive arms under the global flag only
  (`MediaControlService.java:864` `if (!prefs.bgPlay()) return;`).
- AGREE with the maintainer's decision. FIX: global default OFF; the
  per-site whitelist is the siteBool key `bgPlay` (default false,
  exact-host-first since v1.4.36) managed in Site settings + a row in
  the media settings; on a main-frame commit to a DIFFERENT base
  domain, on tab switch, and on home the departing tab's media is
  stopped (`__boltCmd('stop')` — at the navigation door the eval runs
  BEFORE the old document dies; at switch/home the departing WebView is
  alive by the carry law) unless its site is whitelisted
  (`media stop door=nav|switch|home site= allowed=false` /
  `media carry allowed=true site=`); the dated migration resets the old
  global bgPlay=true to the new per-site-empty/OFF shape (one toast,
  neutral words); the keepalive/watchdog + the visibility spoof ride the
  effective per-site value.

## P6 — settings must be CARDS (the maintainer's QoL ask). VERDICT: AGREE

- The hub rows are FULL-WIDTH one-per-line (`hubRow`/`hubToggle`,
  `SettingsHomeActivity.java:172-248`); the deep screens render a
  single-column row list (`BaseListActivity` + `item_list_row`).
- `MenuCards.explain` (`util/MenuCards.kt:138-151`) ALREADY provides the
  hold-for-description dialog (the v1.3.39 field ask) — the hub rows
  already call it (`:203`, `:244`); what is missing is the CARD GRID
  (2-column compact cards; ~2× the rows per screen).
- AGREE. FIX: the hub AND the section screens render compact cards in a
  2-column grid (icon + title + one-line state); each card long-press
  opens the themed description dialog (what it does, default, scope);
  toggles live on the card where the row is a switch; search + the nine
  sections + the three named fixtures unchanged; pref-key census
  unchanged; every card carries a description string (the gate pins: no
  card without one).

## P7 — the launch law breach (1930 ms) + the 2.2 s prewarm block. VERDICT: AGREE

- `core/TabManager.java:70-125` (the constructor): reads
  `filesDir/tabs.json` WHOLE (`Fx.readJsonArray`) and JSON-parses it on
  the MAIN thread at the first `TabManager.get()` — called at
  `BrowserActivity.java:583`, inside onCreate. Every restored tab
  materializes its history blob (`:107` `o.optString("hist")` — up to
  131,072 chars each, `:106`); 73 tabs = up to ~9 MB of string
  allocation + parse on the critical path. The blob DECODE is already
  lazy (`Tab.restoreHist:244-263`, at the first rebuild) — the corpse
  is the main-thread READ + PARSE + COPY.
- `BoltApp.java:224-227`: the pool prewarm posts at a FIXED +250 ms —
  the WebView constructor runs ON THE MAIN THREAD inside the launch
  window; under trim/CPU contention the same construction measured
  2223 ms (the field's `prewarmMs=2223`). `WebPool` SKIPS the refill
  under trim ≥ MODERATE (the v1.4.37-beta2 law) but the PREWARM has no
  trim guard and no idle discipline.
- AGREE with both mechanisms. FIX: the restore parses METADATA on main
  (a streaming pass that skips every hist value except the ACTIVE
  tab's — the active tab keeps its synchronous blob so the first
  restore never degrades) while the blob strings ride a background
  pass that fills each tab lazily (the blob stays a string until
  `restoreHist` needs it — unchanged decode timing); the read itself
  is staged from BoltApp.onCreate on a worker so the main pass
  overlaps; a synchronous metadata fallback covers a staging miss.
  The prewarm rides an IdleHandler (the main queue's idle moment —
  after the first frame) and SKIPS when a trim ≥ MODERATE landed <2 s
  ago (worst case logged, skipped under contention). Diag
  `perf launch ms= total restore= n= blobs= prewarm= firstPaint=`.

## P8 — the live fps law breach (14-15 fps). VERDICT: AGREE

- `util/QrCore.java:1205-1222` (the gray-scene order): EVERY miss walks
  `{STRETCH, HALF, CLOSE_FULL, QUARTER, CHROMA, HALF_DILATE,
  GREEN_HALF, GREEN}` — the expensive legs (close-full = close3x3 at
  the full crop res + a full decodeClosed; quarter = two half-res
  downsamples + close3x3 + a decode) run on EVERY miss frame. The
  field's numbers: close-full=563 ms alone, miss-walk total=1005/455 ms.
- The colored branch (`:1169-1204`) skips close-full/quarter by the
  spread jump (the v1.4.37 law) but still walks CHROMA + HALF_DILATE
  every miss.
- The decode rides a single-thread `decodeExec`
  (`QrScanActivity.java:142,498,695-700`); the fps metric counts
  ANALYZER deliveries (`:650-664`) — the decode thread's sustained
  full-res morphology + allocation churn starves the camera pipeline on
  this SoC → fps 14-15 < 24 during aiming.
- No per-frame budget exists; no walk cadence; the only memory is the
  session winning leg.
- AGREE. FIX (a NEW MECHANISM — the two-strikes law): a per-frame TIME
  BUDGET (~120 ms) — the cheap legs every frame (memory, plain,
  stretch, half, green-half), the expensive walk
  (close-full/quarter/chroma/half-dilate/green-full) only on a CADENCE
  (every 4th miss) or when the cheap plan's scene signature changes;
  the miss-memory remembers the last walked winner (it rides the next
  frame's memory leg); the crop + half-res laws untouched; diag
  `qr legs plan=… budget= skip=walk-cadence` + fps.

## P9 — cold-restored tabs switch with snap=miss. VERDICT: AGREE

- `BrowserActivity.switchSnaps` (`:6008-6010`) is a memory-only
  LinkedHashMap (the beta3 P6 store); `retainSwitchSnap` captures from
  `t.snap` at detach/switch/home/trim moments IN-PROCESS (`:5269`,
  `:5610`). A cold-restored tab never captured one THIS process →
  `retainedSwitchSnap` returns null → the flat veil + `snap=miss`.
  The field (f) reads exactly this.
- The capture moments also require `t.snap` ALIVE: a sleeping/saved tab
  whose snapshot the diet already dropped carries no retained pixels
  either (no capture at sleep/save).
- AGREE. FIX: spill retained snaps to DISK at capture time (small JPEG
  per tab, LRU ~40, total ≤ ~8 MB — `SwitchSnapStore`'s law extended);
  the overlay falls back mem → disk → veil; capture also at sleep/save
  so sleeping tabs carry pixels; decode off-main (no main-thread
  decode > 8 ms); diag `snap=hit src=disk` + `snap retain n= disk=n`.

## P10 — the diagnostics upgrade (the future-round instrument). VERDICT: AGREE (additive)

- The perf nav line (`:8405-8406`) carries commit/finish/inj/bytes with
  NO document classification — the maintainer's exact ask on the
  ACCEPTED youtube row: first-load bytes and SPA-hop bytes must be
  separable. The honest classifier: a commit-visible between
  onPageStarted and onPageFinished marks a NEW document; a finish
  without one is a same-document hop (`doc=new|spa`).
- No session summary exists (the 15-minute field dump should be
  self-describing); the gesture gates carry partial veto reasons; no
  frame-time percentiles; no launch breakdown; no live-plan budget
  fields; no pref live-apply events.
- AGREE. FIX: the SESSION SUMMARY at onStop (counts of switches/misses/
  src mix, ptr arms/commits/vetoes by reason, swipe commits/watchdog,
  edge arms/commits/cancels, longpress doors, media stops/carries,
  launch ms, fps min/avg); veto reasons on every gesture gate; the fade
  trigger + dims (P1); the media stop doors (P5); the launch breakdown
  (P7); the live-plan budget/cadence skips (P8); doc=new|spa (g);
  gesture frame-time p50/p95 (Choreographer-sampled, off-main
  aggregate); pref live-apply events (P3). Privacy-safe: hosts/base
  domains only, NO full URLs, NO query text — the NO-SECRET-DIAG gate
  sweep pins the whole set.
