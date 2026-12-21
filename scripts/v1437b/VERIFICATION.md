# v1.4.37-beta2 — the independent verification record (wip2)

Every root cause below was re-verified against the wip1 tree (`wip/v1437`
@ 1053d4d) — file:line — and against the field read-back, BEFORE any
probe was written. The verdicts name where this session AGREES or
DISAGREES with the task's analysis (right symptom, possibly wrong
mechanism). The RED probes in `scripts/v1437b/` pin each verdict.

## P1 — gallery large-image decode. VERDICT: AGREE (mechanism confirmed)

- `util/Qr.java:86-121` `decodeUri`: (1) full-res first — but the rung is
  GATED on `sample > 1` (line 105), so a ~2.6 MP screenshot (1080x2400)
  NEVER rides the full-res rung as a separate pass — it rides the ≤8 MP
  `decodeLadder` (line 113-115) at FULL pixel count first, then 1600/1200/800.
- `util/QrCore.java:959-1019` `decodeRobust`: `decodeMulti` whole frame
  (962), then THREE full-frame luma rotations (968-986), then TEN crop
  windows (996-1016) — EACH crop rides `decodeMulti` AGAIN (1014).
- `util/QrCore.java:640-713` `decodeMulti`: plain+invert ARGB (641), the
  luma ladder (645-649), the chroma leg (656-662), the half+quarter
  closing legs (672-695), GREENNESS LAST (705-711).
- The colored-jump (`spread>=8 -> LEG_GREEN_HALF then LEG_GREEN`) exists
  ONLY in `decodeLiveFrame` (QrCore.java:1147-1204) — the gallery path
  never sees it.
- Cost driver = pixel count, not JPEG bytes: every leg above pays
  ~2.6 MP before a colored code reaches its winning plane. Field: the
  ~2 MB chess.com screenshot slow, the few-hundred-KB WhatsApp screenshot
  fast — consistent (the WhatsApp shot is smaller in PIXELS, so fewer
  legs at lower cost). AGREE with the task's mechanism.

## P2 — new-tab stutter returns after the first tab. VERDICT: AGREE

- `core/WebPool.java:40-42` — the pool's own law: "a take() DRAINS the
  slot: the next WebView builds the normal way until BoltApp pre-warms
  again (it pre-warms once per process)".
- `BoltApp.java:225` is the ONLY `prewarm` caller in the tree (grep over
  java/: one hit) — posted once, 250 ms after Application.onCreate.
- No refill path exists anywhere (`WebPool.java` has exactly `prewarm`
  and `take`). Tab #2+ pays the ~300 ms main-thread construction.
  AGREE with the task's mechanism.

## P3 — the surface law (instant switch + the home->new ghost). VERDICT: PARTIAL AGREEMENT (right symptom; the task's door-bypass theory is incomplete)

Confirmed pieces of the task's analysis:
- `BrowserActivity.java:6362-6413` `loadInTab`: the fromHome destroy +
  `t.snap = null` (6374-6382) and the v1.4.24 `t.clearHist()` (6396)
  ARE the same-tab path — present on wip1.
- `BrowserActivity.java:6306-6312` `goHome()`: captures the snapshot,
  sets `isHome=true`, `url=""` — and LEAVES `t.web` alive holding the
  old page's last raster (never blanked, never destroyed on home entry).
- `BrowserActivity.java:5219-5223` `detachTabsForSwitch`: the media-carry
  law keeps the going-home tab's OWN web ATTACHED-INVISIBLE while the
  home view shows — the stale raster survives attached when the tab
  holds media (the exact youtube shape of the field report).
- The attach-before-first-paint window: `showTab` attaches the freshly
  built WebView (4701) and loads (4775) with NO destination-correct
  overlay — today's `addSwitchVeil` (4796, solid color) covers cross-tab
  switches only, and only with a flat color, never a snapshot.
- Door census (every door that puts a URL in front of the user):
  omnibox GO (3958), suggestion rows (4424/4429), link-preview Open
  (3363), error-retry (1992), speed-dial cell (10865, 12354, 12497),
  open-in-this-tab chip (10541), visual search (15433), omnibox engine
  switch (15358), voice (16764), settings shortcuts (15821/15836) — ALL
  funnel through `loadInTab`. The NEW-TAB doors bypass the funnel BY
  DESIGN (no same-tab ghost possible): handleIntent VIEW (752-759),
  openUrlNewTab (3856-3864), openNewTab (6415-6441), openQueryInNewTab
  (6457-6467). The workspace-swap door (14818-14828) rebuilds tabs
  wholesale.
  DISAGREEMENT with the task's wording: the ghost is NOT primarily a
  missed funnel door — every same-tab door funnels. The surviving stale
  raster is (a) `goHome`'s never-blanked web (detached, or WORSE
  attached-invisible under the media-carry law) and (b) the attach
  window on the rebuilt WebView. The fix therefore blanks at the source
  (park blank on home entry) and paints a destination snapshot on
  switch/attach, and the funnel keeps its one destroy path.

## P4 — swipe the address bar to switch tabs. VERDICT: THE TASK'S "VERIFY ABSENCE" FAILS — the gesture EXISTS

- `BrowserActivity.java:2553-2660` v1.3.37-47: `dispatchTouchEvent` arms
  a horizontal drag on the chrome bars (2603-2612, pref `toolbarSwipe`
  DEFAULT TRUE — `Prefs.java:277`), a synthetic CANCEL, the floating
  "3/7 · title" pill (2824-2896), `tabSwipeTarget` (2793-2822, ViewPager
  semantics, NO WRAP, groups/workspaces order via `tabSwipeOrder`),
  commit threshold 56dp on UP (2647-2651) through `showTab(idx, true)`.
- What is MISSING vs the task's spec: the page layer does not MOVE
  (pill-only feedback), no haptic, no velocity settle, no P3-snapshot
  peek. P4 becomes an UPGRADE of the existing gesture, not a new one —
  the switcher per-tab swipe actions stay separate (untouched).

## P5 — edge-swipe back/forward with page peek. VERDICT: THE TASK'S "VERIFY ABSENCE" FAILS — the gesture EXISTS

- `BrowserActivity.java:2443-2506` v1.3.36 `setupEdgeSwipe` (pref
  `edgeNav` DEFAULT TRUE — `Prefs.java:271`): a ≤22dp edge band, left =
  BACK (`goBack()` 2482), right = FORWARD (`HistoryNav.step` 2486),
  horizontal slop check (2471-2474), 48dp commit threshold (2481), an
  arrow indicator (2512-2540).
- What is MISSING vs the task's spec: no PAGE PEEK (no destination
  snapshot sliding with parallax — today a growing arrow), no hit-test
  guard (text selection / in-page horizontal scrollers can lose the
  race to the overlay), no PURE decision class, no probe. P5 becomes an
  UPGRADE: peek + guards + the decision class, commit through the P9
  law (spawned-child close-to-parent).

## P6 — pull-to-refresh. VERDICT: THE TASK'S "VERIFY ABSENCE" FAILS — PTR EXISTS AND SHIPS (v1.3.35)

- `ui/MediaAwareContent.java:144-349`: hand-rolled on NestedScrolling
  Parent3 (no dependency), theme-accent spinner in dispatchDraw,
  top-gated pull (313-318), 76dp trigger, refresh = the active web's
  `reload()` (BrowserActivity.java:2071-2081), spinner retires on page
  finish (7114). Gate: `prefs.pullToRefresh()` DEFAULT TRUE
  (`Prefs.java:265`); per-tab `setPullEnabled(pullToRefresh && !isHome)`
  at every `showTab` (BrowserActivity.java:4599-4604).
- What the task's spec adds that is genuinely missing: the
  ActionMode-active gate (a selection must never turn into a refresh),
  the OVER_SCROLL_NEVER / edge-band coexistence guards, a PURE
  arm/commit decision class + probe, and the honest statement that the
  feature is NOT new. The maintainer's locked decision ("PTR ships")
  is satisfied by the existing feature + the hardening.

## P7 — Bolt missing from the "open link with" chooser. VERDICT: AGREE with the manifest restructure; the on-device adb legs stay the maintainer's read-back

- `AndroidManifest.xml:59-65`: BrowserActivity is `exported="true"` and
  carries NO intent-filter. ALL VIEW-capable faces are the five
  activity-ALIASES (IconDefault 85-150 enabled-by-manifest; IconPika
  151-204, IconWizard 205-258, IconVolt 259-312, IconNeon ~313-422 —
  all `enabled="false"` in the manifest), each carrying the COMPLETE
  filter set (VIEW + DEFAULT + BROWSABLE + http/https + WEB_SEARCH +
  SEND + PROCESS_TEXT) in ONE filter per action.
- `AppIconSwitch.apply` (AppIconSwitch.kt:130-153) flips exactly one
  face ENABLED at runtime; `LauncherGuard.heal` (LauncherGuard.kt:57-140)
  repairs drift. So at any instant ONE alias carries VIEW — but the
  resolver's answer depends on WHICH face that is at that moment, on
  the runtime component-state table surviving reinstall/update moments
  (a wip1 `adb install -r` RESETS non-manifest states), and on OEM
  resolver handling of alias-carried filters (the ColorOS 7 class of
  the RMX2020). The "often" in the field report matches the state-
  dependent shape; a VIEW filter on the ALWAYS-ENABLED real activity
  removes the dependence entirely.
- The about:/javascript: leg: the VIEW filters carry http/https only —
  correct and unchanged; ACTION_SEND text/plain is covered and moves
  with the filters. BrowserActivity already opens VIEW data in a NEW
  tab (BrowserActivity.java:752-759) — the maintainer's "ALWAYS new
  tab" decision needs the spawned-child recording + diag, not a new
  door.

## P8 — long-press a link -> open in new tab. VERDICT: DISAGREES WITH THE TASK'S "no menu exists" — a menu exists but is UNRELIABLE and incomplete

- `BrowserActivity.java:9120-9189` `handleLongPress` EXISTS (wired at
  4705 via `setOnLongClickListener`): image hits (IMAGE_TYPE /
  SRC_IMAGE_ANCHOR_TYPE) get Download/Open/Copy/Share in an
  AlertDialog; SRC_ANCHOR_TYPE rides `LinkPreview.show` (9176) —
  which DOES offer Open / New tab / Later / Copy / QR
  (`util/LinkPreview.kt:73-96`, a themed sheet via `Ui.showSheet`).
- The field report's mechanism ("no long-press-link 'open in new
  tab'"): the synchronous `w.getHitTestResult()` (9122) returns only
  the WebView's LAST hit test; a long-press that the WebView spent on
  text selection, or an OEM WebView that never pre-computed the anchor,
  lands `extra == null` (9126) or UNKNOWN type (9137) -> `return false`
  -> NO menu. The menu also never fires `requestFocusNodeHref`, so a
  `javascript:` wrapper or a stale extra can be copied/shared as-is.
  AGREE with the SYMPTOM and the FIX (a reliable resolved-url sheet
  with the full row set + opener recording); DISAGREE with "no
  HitTestResult path exists".

## P9 — spawned child tabs: Back closes them and returns to the parent. VERDICT: AGREE (mechanism confirmed; opener recording absent)

- `BrowserActivity.java:6261-6287` `goBack`: a history step whenever
  `t.web.canGoBack()` — a download/child tab's history holds its own
  home/blank or the dead download entry, so Back walks THERE ("home of
  the new tab"); the v1.3.87/88 `repairDownloadPage` heal (8717-8793)
  covers the strand on the DOWNLOAD tab itself (restore + dlUrl
  step-back), not the child-close law.
- `core/TabManager.java:141-148` `addTab` records NO opener;
  the restore path (66-118) persists tid/home/url/title/group/sorts/
  dlu/dlf/histBlob — no openerTid, no spawnedWithUrl.
- `onBackPressed` (16607-16649): popup child first (16628-16637), then
  the audited history step (16639-16643), then goHome (16644-16647),
  then `goBack()`. The maintainer's scope (close-to-parent ONLY for
  tabs spawned with a link/download) needs the persisted opener +
  spawn markers on every spawning door: handleIntent VIEW (752-759),
  openNewTab (6415), openUrlNewTab (3856), openQueryInNewTab (6457 —
  a query, NOT a link: stays a normal tab per the scope), the popup
  new-tab child path, and the download-spawned tab.

## P10 — the external-link tab duplicates on every launch. VERDICT: AGREE (mechanism confirmed exactly as hypothesized)

- `BrowserActivity.java:635` `handleIntent(getIntent())` runs on EVERY
  onCreate; `onNewIntent` (683-686) handles the new intent but NEVER
  calls `setIntent` — so `getIntent()` stays the ORIGINAL VIEW intent.
- The VIEW branch (752-759) adds a tab UNCONDITIONALLY — no consumed
  marker, no token/timestamp extra, no already-open dedup. `launchMode`
  is `singleTask` (AndroidManifest.xml:63): relaunching from Recents
  after process death RE-DELIVERS the task's base intent — the original
  VIEW — into onCreate, while `TabManager`'s constructor (66-118)
  already restored that link tab from tabs.json: two tab memories, one
  link, +1 tab per launch. The duplicate-on-every-launch field report
  is exactly this shape.
- FIX = the consumed-once intent law: one consume marker per intent
  instance + `setIntent(new Intent(ACTION_MAIN))` after handling
  (onCreate AND onNewIntent); tabs.json is the single memory on
  restore; a genuinely NEW link still opens (P7).

## The wip1 carry-over (the outstanding read-backs)

The live scanner is GREEN in the field ("the qr is good now") — the
CameraX path is NOT reworked. The outstanding diag asks (qr fps= held
30 s; qr legs plan=/winner=/ms= on a live chess.com scan; the green
stats line; perf nav inj=/bytes= across 5 youtube SPA hops; perf launch
ms=; tab prefetch idx=) ride beta2's pre-release note unchanged.
