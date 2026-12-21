# VERIFICATION.md — v1.4.37 wip5 (the release-prep round)

Every problem independently verified against the beta4 tree (`c67bdb0`)
BEFORE any fix, cross-read against the maintainer's field diag
(RMX2020, Android 10, beta4, 12-02 16:37-16:50). The maintainer's
analysis is restated and AGREED/DISAGREED row by row; the RED probes
(scripts/v1437e/probe_v1437e.py) reproduce every symptom on the
pristine beta4 tree first.

## The GREEN rows (must not regress)

- install, live pref flips (prefLive=3, exclusion release/re-apply),
  media default-off + whitelist carry (media stop door=switch
  allowed=false / media carry allowed=true / keepalive bo=whitelisted),
  launch ms=182 + prewarmMs=4 (the lazy-blob + idle-prewarm laws hold),
  long-press resolves links. NOTHING that fixed these is touched.

## P1 — PTR never commits anywhere (C1)

FIELD: every drag logs `ptr veto=inner scrollY=0 chain=-1`; zero
commits. `chain=-1` = the probe NEVER ANSWERED (replyChainDepth's
null/blank row), and beta4 vetoes on unknown.

AGREED — verified in file:line:
- util/ScrollChainGate.java:75 `if (chainPending) return VETO_INNER;`
  — the still-pending answer vetoes; the probe's answer window is
  150 ms (MediaAwareContent.java:196 PROBE_DEADLINE_MS) and a natural
  pull-down crosses the 20 px arm slop (ScrollChainGate.ARM_PX, :42)
  well inside it, so virtually EVERY drag vetoes before the arm.
- util/ScrollChainGate.java:131-142 replySaysInner: a null/blank/
  unparseable reply answers TRUE (the conservative veto) — :138
  `o.optBoolean("up", true)`.
- util/ScrollChainGate.java:145-156 replyChainDepth: null/blank → -1
  (the field's chain=-1 exactly).
- MediaAwareContent.java:293 the probe fires at DOWN; :314-316
  `pending = ptrChainInner == null && elapsed <= 150`.
- WHY the probe is silent on the device: the evaluateJavascript reply
  never lands inside the gesture (the renderer is busy scrolling; the
  reply arrives too late or never). The mechanism must not depend on
  it.
- THE NESTED DOOR: MediaAwareContent.java:665-682 handlePullScroll —
  the pane's nested contract leg (dyConsumed==0 && dyUnconsumed<0 =
  the overscroll remainder) IS the correct authority and already
  exists; the beta3 corpse was the TOUCH door (intercept) arming on
  scrollY==0. Beta4 patched the touch door with the veto stack whose
  pending leg kills everything. The nested door reads the CACHED
  pullEnabled (:667) — the P3 live-pref law never reached it — and
  carries no dwell / velocity / probe guard.

DISAGREEMENT (analysis refinement, same fix): the maintainer's
"onNestedPreScroll ... consumes NOTHING" names the contract; the
observable consumption split arrives in onNestedScroll (the pane is
the PARENT — the preScroll callback only shows what the PARENT pre-
consumed). The mechanism is the same: the nested dispatch is the
primary arm authority; the implementation accumulates the child's
consumption across the gesture (any dyConsumed != 0 frame = an inner
scroller owns the drag) and arms only on the unconsumed-at-top
remainder, gated by velocity + dwell + a POSITIVE probe answer only.

## P2 — left-edge back never arms (C2)

FIELD: 16 edge arms, ALL side=right commit=forward, zero left DOWNs.

PARTIAL AGREEMENT — the maintainer's suspects (view-local vs window-
local, dock flip, z-order, left rect never applied) were all verified
and none is the corpse:
- the band math is view-local and width-independent
  (BrowserActivity.java:2796) — a width bug cannot kill left-only;
- the rects are view-local per the contract
  (EdgeExclusion.java:59-65) on a full-window view — correct;
- the dock flip re-applies via the layout listener
  (BrowserActivity.java:2908-2909);
- z-order unchanged since beta3 (:2897-2898) and the beta3 field
  read-back HAD the left edge working (edge-swipe back door=bolt).
THE PLATFORM TRUTH the audit missed: the OS honors system-gesture
exclusions only up to 200 dp PER EDGE, COUNTED FROM THE BOTTOM
(the Android Developers gesture-conflicts doc: "the system honors
requests totalling 200dp in height, counted from the bottom edge").
A full-height rect (EdgeExclusion.rects: {0,0,band,height}) is
truncated to its bottom 200 dp — every edge swipe ABOVE that zone is
system-owned BY DESIGN and the overlay never sees the DOWN (the beta3
"working" read-back rode swipes inside the bottom zone). ColorOS adds
its own reclaim quirk: exclusions released (the beta4 OFF-flip test —
the GREEN row's release/re-apply) may not re-honor until a fresh
layout/focus pass.
FIX: the exclusion request becomes bottom-anchored 200 dp exactly
(no truncation ambiguity on OEM builds), re-applied on window-focus
gains + showTab + insets changes (the OEM reclaim belt), and the
DOWN-LEVEL DIAG the task mandates names every DOWN the overlay
receives (`edgeNav down=1 side= x= band= w= h=`) + the excl line
gains the applied rect coords — the next read-back names the door
for any residual case.

## P3 — cosmetic injection, SECOND STRIKE (mechanism switch)

FIELD: youtube inj=4 → 6 → 9 climbing (doc=new), `cosmetic skip
door=finish pending=consult` then `cosmetic inject` at BOTH commit
and finish; google 575 B twice. The async consult races the commit
door.

AGREED — the mechanism switch is mandatory (two-strikes). Verified:
- BrowserActivity.java:8663-8723 cosmeticDoor — the commit AND finish
  doors ride one consult flow; :8680 the consult goes out async; the
  700 ms safety (:8683-8685) un-wedges the door. The commit door
  (:8652 via injectAdblockCosmetic:8647, called at onPageCommitVisible
  :8487) and the finish backstop (:8862) each consult — between a
  commit and its finish the SAME document consults twice; when the
  commit's consult answer lands AFTER the finish door checked
  in-flight, both inject (the field's double inject, google 575 B
  twice).
- The climb: the consult ITSELF rides evaluateJavascript per door per
  document (the inj= rows count evals: consult+payload = 2 evals per
  door; a consult racing a commit + a finish door = the field's
  4 → 6 → 9 with doc=new hops).
- THE FIX (the task's mechanism, agreed): DELETE the Java commit/finish
  doors + the async consult + CosmeticGuard entirely; the payload rides
  WebViewCompat.addDocumentStartJavaScript (the FrameHooks.arm path,
  FrameHooks.kt:454-471 — androidx.webkit DOCUMENT_START_SCRIPT is
  already a dependency) registered PER HOST family at the load doors
  (loadInTab:7902 before :7967's loadUrl; shouldOverrideUrlLoading for
  self-navigating link taps; the restore doors) — Chromium injects it
  at every NEW document start by contract; same-document hops inherit
  the DOM (the style persists — ZERO re-evals on SPA route changes,
  the ViewportGates acceptance); the in-page idempotent guard (style
  id replace + window marker, MediaHook.cosmeticInjectOnce:1447 shape)
  rides inside the script as belt; the per-host CSS cache
  (adblockCssFor:8611, the (host, list-generation) key) stays; Java
  never evaluates the payload again (no evaluateJavascript of css/proc
  anywhere); old WebViews without the feature degrade honestly (one
  diag names it, no fallback eval).
- Dated re-points: every gate that pinned the commit/finish doors
  (test_v1431 / test_v1433 / test_v1435b / test_v1437 / test_v1437c /
  test_adblock) — the doors' diag lines and the CosmeticGuard rows
  move to the doc-start law.

## P4 — switch fade letterboxes + cold/prefetch misses (B)

FIELD: dims=1080x961 vs view=1080x2208 (the "full" snap is the middle
half); snapMiss=5/12 on cold/prefetch tabs.

AGREED — verified: util/Fx.java:393-403 screenshot() builds
`w x h/2` with a `-h/4` translate (the middle half — the field dims
match the shape); Tab.capture (core/Tab.java:848-854) feeds it for
every retained snap; addSnapOverlay (BrowserActivity:6579-6651)
letterboxes it via FIT_CENTER over webBg (the beta4 P1 law — the
letterbox is the honest render of a half-height bitmap).
FIX: the capture becomes the FULL viewport at HALF scale (w/2 x h/2,
same aspect as the view — FIT_CENTER fills exactly, no bars);
capture also at the prefetch/restore commit (the tab's NEXT switch
has pixels) — the save capture already rides (BrowserActivity:1410-
1416, beta4 P9); a missing snap shows the THEMED SKELETON (favicon +
title + accent shimmer on webBg — never flat black, never counted
as snapMiss); the diag becomes snap=hit|skeleton.

## P5 — long-press sheet beauty (E)

FIELD: menu works, looks generic. AGREED (verified:
BrowserActivity.java:10967-11052 — a text header + text rows, no
icons, no favicon, no spring; the sheet container already has the
grab handle, Ui.sheetBody:665). The actions/laws stay identical.

## P6 — settings tiles, Opera-style (G)

FIELD: text too long/small, hides under controls. AGREED (verified:
SettingsHomeActivity.hubCard:190-231 — 13sp titles beside a 24dp icon
+ switch in a ~56dp horizontal card; item_card_row.xml — 12sp titles
beside the end slot). The fix: bigger button-like TILES (vertical,
min-height ~96dp, 28dp icon on top, title <=2 words via the pinned
shorter-alternatives table, state chip), title width measured against
the tile width minus the controls, 320/360/411 dp layout probe.

## P7 — diag hygiene

FIELD: session summary fires repeatedly while idle; fpsMin/fpsAvg=0
with the scanner never opened; `media stop door=switch site=` empty
twice. AGREED — verified:
- BrowserActivity.java:1379-1384 emitSessionSummary at onStop ONLY
  (the single call site) BUT the counters are never cleared
  (sessionStats :3580, frameSamples) — every later onStop re-emits the
  same totals (the field's repeats). FIX: clear after emit (one line
  per backgrounding, quiet when idle).
- :3674-3675 fpsMin/fpsAvg printed unconditionally (QrScanActivity's
  statics are 0 when the scanner never ran). FIX: n/a when cFpsN==0.
- stopTabMedia (BrowserActivity:6248-6288) logs `site=` from t.url —
  a blank/home-parked tab logs an empty site. FIX: site=blank.
- P2's down= + rect coords, P1's chain=answer|timeout, P3's retired
  cosmetic door lines ride their problems.

## The carried law-gaps

- green_v1437d_evidence.txt never committed — regenerated on the
  pristine beta4 tree (probe_v1437d.py --expect green) and committed
  in WIP 0 WITH the RED evidence.
- commit authorship: 43 branch commits ride three identities
  (18x "Z User <z@container>", 14x "bolt-dev <dev@bolt.browser>",
  11x arfan1210) — ALL aligned to arfan1210
  <arfan1210@users.noreply.github.com> in the release-prep commit
  (one filter pass over the branch, content untouched).
- README anti-recycle documents the setup_toolchain.sh SELF-CLONE
  trap (the script clones origin/main into $BASE/bolt-browser when
  absent — a restore that runs setup BEFORE fetching the bundle ends
  on main with a nested-clone trap).
