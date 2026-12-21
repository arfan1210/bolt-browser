# v1.4.37-beta3 — the independent verification record (wip3)

Every root cause below was re-verified against the beta2 tree (`wip/v1437`
@ 65f090c) — file:line — and against the field read-back (RMX2020,
Android 10, diag 12-01 20:32-20:46), BEFORE any probe was written. The
verdicts name where this session AGREES or DISAGREES with the task's
analysis (right symptom, possibly wrong mechanism). The RED probes in
`scripts/v1437c/` pin each verdict.

## Field-evidence triage first

- ACCEPTED rows (qr live+gallery, external-link duplication, launch
  <=1179 ms, warm pool hits, dark cache) touch NOTHING this round — the
  live scanner is not reworked (the wip2 law holds), the consumed-once
  law is not reverted, the launch law is re-measured (<=1200 ms).
- (e) the youtube climb FAILED its field read-back ONCE — the law
  applies: the next fix is a NEW MECHANISM (the page marker), not tuned
  constants.
- The instrumentation gap (zero gesture/PTR/long-press diag lines in
  15 min) is itself evidence: P2's arm diag rode a signal the device
  never delivered, P3's edge never armed, P4's sheet never opened.

## P1 — swipe commit leaves the page layer translated. VERDICT: AGREE

- `BrowserActivity.java:3196-3203` `endTabSlide(boolean commit)`: on a
  commit it sets `tswipeLayer = null` and removes the peek — it NEVER
  resets `translationX`. Its comment asserts "the peek + translations
  die with the detached tree".
- `Tab.java:331` `buildWeb`: `if (web != null) return web;` — the SAME
  WebView instance is returned on the tab's next show.
- `BrowserActivity.java:5029-5033` showTab attach (web) and
  `:4996` (homeView re-attach): addView + VISIBLE + bringChildToFront —
  NO translation reset anywhere on the attach paths.
- THE CORPSE: swipe A->B commits; A.web detaches carrying
  translationX = -0.4w; the user later swipes/taps back to A — showTab
  re-attaches the SAME A.web verbatim -> the page renders shifted with
  the theme background showing ("black remainder"). Same corpse for the
  homeView singleton (`slideLayer()` 3126-3134 returns it; it survives
  every detach).
- The "SOMETIMES": `springBackTabLayer` (3177-3194) animates the CACHED
  view; a mid-settle showTab detaches it (an animation on a detached
  view), and a NEW drag's direct `layer.setTranslationX` (3152) fights a
  live ViewPropertyAnimator — the animator's own value mirror overrides
  the finger's value at its next frame.
- A SECOND unowned writer: the edge peek `edgeSlide` sets
  `layer.setTranslationX` at `:2661` on the same flContent children.
  Two writers, zero resetters. AGREE with the task's mechanism.

## P2 — pull-to-refresh never fires. VERDICT: AGREE (2 of 3 hypotheses refuted)

- Hypothesis (c) shipped default OFF: REFUTED — `Prefs.java:265`
  `b("pullToRefresh", true)`; the toggle exists (AppearanceActivity:168).
- Hypothesis (b) MediaAwareContent intercepts first: REFUTED — the pane
  has NO touch interception at all (no onInterceptTouchEvent anywhere in
  the file); it cannot intercept anything.
- THE MECHANISM (hypothesis (a), confirmed): the ENTIRE gesture rides
  the nested-scroll contract — `MediaAwareContent.onStartNestedScroll`
  (269-279) + `handlePullScroll` (353-368) which grows the pull ONLY
  from `dyConsumed == 0 && dyUnconsumed < 0` delivered through
  onNestedScroll (Parent3, 341-346). `Tab.java:389` sets
  OVER_SCROLL_NEVER (the v1.4.33 bottom-flash kill) and the field's
  Android 10 OEM WebView never dispatches the unconsumed negative dy to
  the pane — the pull accumulator never runs, the `ptr arm=1` diag
  (359-363) never prints. The field's "NEVER fires" + zero ptr lines in
  15 min of use are the same fact.
- FIX: arm from TOUCH DELTA in the pane (onInterceptTouchEvent: the
  child is at scrollY==0 and the drag is vertical-down BEFORE the child
  consumes it) as the PRIMARY arm; the nested-scroll leg stays as belt;
  pref stays default ON with its toggle; home/ActionMode vetoes ride the
  existing PtrGate.

## P3 — edge-swipe back is the system's, not Bolt's. VERDICT: AGREE

- `BrowserActivity.java:2500-2592` setupEdgeSwipe: edgeNavView is an
  ordinary overlay View in flRoot; onTouchEvent arms on a DOWN in the
  <=22 dp band (2509-2530).
- `grep setSystemGestureExclusionRects` over the whole tree: ZERO hits.
  On API 29+ gesture navigation the SYSTEM owns the edge zones before
  the activity's dispatch — ColorOS consumes the horizontal edge drag
  and the overlay never sees a DOWN (no arm, no peek, no diag — the
  field's zero edgeNav lines).
- AGREE with the task's hypothesis. FIX: setSystemGestureExclusionRects
  for both edge bands (each within the 200 dp/edge OS cap), re-applied
  on layout/orientation/dock changes; the diag names the door it can
  see (door=bolt on a received DOWN; the exclusion request + band named
  at apply time so the field can tell who owned the edge).

## P4 — long-press link menu dead on wrapped links. VERDICT: AGREE (mechanism sharpened)

- `BrowserActivity.java:9686-9730` handleLongPress: the SYNCHRONOUS
  `getHitTestResult()` (9688) feeds `HitTestGate.decide` (9697); NONE
  exits at 9698 with `return false`.
- THE SHARPER CORPSE: the async `requestFocusNodeHref` resolver
  (9706-9720) is built AFTER the gate. A wrapped/redirect anchor (Google
  results) whose sync hit-test is UNKNOWN/null-extra never reaches it —
  the beta2 "the async leg still resolves" leg is UNREACHABLE DEAD CODE
  for exactly the field's class. The sheet opens NOTHING (the field).
- The listener carries no touch position (`w.setOnLongClickListener(v ->
  handleLongPress(w))`, 5035/5506) — no coordinates exist for any
  coordinate-based resolver.
- AGREE with the task's hypothesis; the reachability finding is new.
  FIX: resolve by TOUCH COORDINATES via
  `elementFromPoint(x,y).closest('a')` as the PRIMARY door (works on
  wrapped/redirect/js-click anchors), requestFocusNodeHref as the
  secondary; the themed sheet opens for ANY resolved http(s) href; the
  image rows stay for image hits; text selection is never stolen (the
  gate's NONE still returns false when nothing resolves).

## P5 — the youtube SPA injection climb survives beta2. VERDICT: AGREE (new mechanism mandated)

- `BrowserActivity.java:7385-7389` onPageStarted:
  `docGen.put(view, ++docGenCounter)` — the per-document generation
  bumps on EVERY onPageStarted. Chromium fires onPageStarted for
  m.youtube.com's same-document (pushState) route hops.
- The field numbers: perf nav lines at 20:32:01/04/06, inj 3->4->5,
  bytes 25039->57055->89071 — +32,016 bytes per hop, EXACTLY the
  cosmetic CSS payload (`adblockCssFor(m.youtube.com)`).
- The once-per-document guard is a Java token keyed on that mutable
  counter: commit marks `cosmeticCommitGen` (7632); the finish backstop
  compares (7772 `docAlready`) — each hop bumped the gen between the
  commit-mark and the next door -> "unmarked" -> re-inject. The beta2
  backstop self-mark (7862: `if (!committed) markDoc(...)`) cannot help
  — the NEXT hop bumps the gen again. This is why the P7a corpse
  survived beta2: the mark is honest, the KEY is not.
- `MediaHook.java:1418-1426` cssInjectOnce: the payload carries NO
  in-page marker — it replaces the style element idempotently and Java
  keeps sending 32 KB per hop.
- AGREE with the task's prescription: the once-per-DOCUMENT guard must
  live IN THE PAGE, keyed to document lifetime (a window marker the
  payload itself sets — it dies with the document, survives same-
  document hops); every cosmetic door consults the page marker FIRST
  (a tiny counted eval; the answer gates the 32 KB payload); the
  payload also self-guards in-page (belt). The dark verdict cache is
  untouched (it reads green).

## P6 — switch overlay has no pixels (snap=miss epidemic). VERDICT: AGREE

- `BrowserActivity.java:5261-5289` onTrimMemory: a
  BACKGROUND/RUNNING_CRITICAL trim recycles+nulls `t.snap` for EVERY
  non-active tab (5276-5284) and logs `thumbnailsDropped=N` (5288).
- The P3 overlay consumes exactly that bitmap: showTab
  `:5133-5136` (`ds = t.snap; addSnapOverlay(shown, ds, ds != null)`);
  null falls to the flat veil and logs "tab switch snap=miss fadeMs=200"
  (5646).
- Field: 8 misses, EACH after a trim thumbnailsDropped line — the trim
  diet deletes the overlay's pixels. AGREE.
- FIX: a retained DOWNSCALED switch-snap per tab (<=1/4 scale, longest
  side <=360 px, RGB_565, LRU-capped ~20 tabs, total <= ~4 MB), captured
  on detach/home/trim BEFORE any drop and exempt from the thumbnail
  diet; the overlay prefers t.snap, else the retained snap (src=mem);
  diag "tab switch snap=hit|miss src=mem" + "snap retain n=".

## P7 — launcher intent spawns tabs + cold-tab creep. VERDICT: PARTIAL AGREEMENT (the named mechanism is refuted; the diag lie + a real hole found)

- The MAIN intent CANNOT spawn a tab:
  `IntentGate.java:69-82` — a cold MAIN is vetoed at
  `isHandlingAction` (72). Even where MAIN passes (a WARM launcher tap
  rides onNewIntent; `fromNewIntent=true => return true`, line 71), the
  body exits at `BrowserActivity.java:790` (`i.getData() == null ->
  return`) — no addTab anywhere in the MAIN path.
- THE DIAG LIES: `BrowserActivity.java:719-726` prints
  "intent view face=… act=… tab=new host=" for EVERY gate-passing
  delivery BEFORE anything is spawned — the field's
  `act=android.intent.action.MAIN tab=new host=` line is FALSE
  EVIDENCE. The maintainer's "the launcher intent spawns a tab" reading
  is the diag's claim, not the code's behavior.
- THE REAL CREEP (71->72->74): the OS re-delivering a task's base VIEW
  intent on a cold relaunch WITHOUT
  FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY (OEM-dependent — the history veto
  at IntentGate:80 then misses) passes the gate (VIEW + data + no
  history flag) -> +1 tab per relaunch while tabs.json already holds
  that link. The restore is synchronous (TabManager.java:66-125) and
  the save is atomic (Fx.writeText tmp+fsync+rename, Fx.java:443-464) —
  corruption is not the creep.
- FIX: the diag fires ONLY for VIEW/SEND/WEB_SEARCH/PROCESS_TEXT doors
  that ACTUALLY spawn a tab (moved to the spawn points, real action
  named); a cold-start line "tabs cold=N" gives the field the creep
  probe; a cold VIEW whose URL already rides a restored tab is a REPLAY
  and is vetoed (tabs.json is the single tab memory — the same link can
  never hold two tabs); a genuinely NEW external link (its URL rides no
  tab) still opens its tab (the beta2 law). MAIN/launcher NEVER creates
  a tab — pinned by the probe.

## P8 — cold external open misses the web pool. VERDICT: AGREE

- `BoltApp.java:225` is the only prewarm caller — posted +250 ms after
  Application.onCreate. A cold external VIEW builds its WebView INSIDE
  onCreate (handleIntent :635 -> the tab doors -> buildWeb ->
  WebPool.take) at ~+200 ms — BEFORE the posted prewarm -> the field's
  every-cold-VIEW "take=miss prewarmMs=-1".
- AGREE. FIX: onCreate seeing an external door (VIEW with data, or
  WEB_SEARCH/SEND/PROCESS_TEXT with a query) runs the prewarm
  SYNCHRONOUSLY before handleIntent — the construction cost MOVES, it
  never doubles (the same ~300 ms the build would pay anyway on this
  path, now prepaid into the pool); the +250 ms post stays for the
  plain launcher path; the launch law is re-measured (<=1200 ms).

## P9 — the diag privacy sweep. VERDICT: AGREE

- `BrowserActivity.java:9208`: "dl offer " + url.substring(0,100) — the
  full university LMS URL rode the line (the field leak, verbatim).
- `HistoryNav.kt:139-141`: "nav step off=… " + targetUrl.take(90) —
  full URL.
- `BrowserActivity.java:7918-7919`: "offline fail code=… orig=" + orig
  — full URL.
- The popup lines (8838, 9101-9127) name consent/chooser + base domains
  only; "ua heal" names the host; "dl anchor/via anchor" name filenames
  — these stay.
- AGREE. FIX: one helper (base domain + optional path hash) applied at
  every URL-carrying emitter; the whole tree swept for full-URL diag
  strings; the gate pins the sweep (regex over sources) + example.edu
  fixtures.

## P10 — settings regroup + findability. VERDICT: AGREE

- The gesture toggles live ONLY in AppearanceActivity's Interaction
  section (`:159-194`: the bottom bar/dock, edge-swipe, pull-to-refresh,
  haptics, toolbar swipe, hide-bars-on-scroll) — buried inside a THEME
  screen.
- Desktop mode has NO settings-hub presence at all (grep over the four
  settings screens: 0 hits); it lives ONLY in the page-menu per-site
  sheet (`BrowserActivity.java:15044-15163` showSiteSettings).
- Userscripts ride deepLink("scripts") (`SettingsHomeActivity:371-374`)
  — a satellite of a satellite.
- The search index (`SettingsHomeActivity.buildIndex`) matches substring
  on title+category only (423-424) — no synonyms.
- AGREE with the maintainer's finding. FIX: one hub, stable grouped
  sections (Appearance & themes; Tabs & gestures; Site settings;
  Privacy & security; Downloads & media; Userscripts; Network & data;
  Advanced; About); the THREE named fixtures are the acceptance rows:
  (1) all five gesture toggles TOGETHER in "Tabs & gestures", each with
  a one-line description, defaults untouched-but-ON; (2) "Site
  settings" with the current site pinned at top + a "Desktop site for
  this page" row opening the SAME per-site sheet (one owner, two doors
  — a static hook to the live activity); (3) "Userscripts" its own
  top-level section; search synonyms pinned (desktop/pc/computer/
  desktop site; scripts/userscript/tampermonkey/greasyfork/gm; gesture/
  swipe/pull/refresh); NO behavior changes, NO pref-key changes (the
  census gate pins it), every pref row reachable from exactly one hub
  section; the three fixtures reachable in <=2 taps from app-open or
  one search query (the Robolectric tap-path probe counts the taps).
