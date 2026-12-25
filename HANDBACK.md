# HANDBACK.md — v1.4.37-beta75 (the brain's review channel)

THE EDGE-NAV TAP FIX + THE REDIRECT-BAR CONSOLIDATION + THE PRECONNECT
PROBE ROUND (the brain's beta75 brief, MAINTAINER b6abf28; the owner's
beta73/74 field log: the touch dispatch drop ANCHORED — 'touch drop
host=qwen.ai kb=0 load=done renderer=idle clickable=1 fling=0 pon=0
downToClick=-1' x3 + 'edgeNav down=1 side=left x=33 band=37' = the
edgeNav OnTouchListener RETURNED TRUE on DOWN within the 22dp band,
consuming edge taps so the WebView never saw the DOWN; the DOUBLE-LOAD:
"a lot of sites' loading bar occurs twice; I count after the 2nd" — the
qwen auth chain (4.65 s between the hops) + the youtube www->m swap, NOT
a Bolt reload; the perf tail: the page's OWN CDN resources
(hscicdn/alicdn/gstatic) + the main HTML server response — network-bound,
NOT ads). THE LOOP LAW governed the whole round: plan -> produce from
the live tree + MAINTAINER + HANDBACK + the field log + the prompt ->
review -> re-review -> 3 consecutive clean reviews before every push and
the publish; the round's catches ride section 6.

## (1) VERSION / IDs

- versionCode 222 / "1.4.37-beta75", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='222' versionName='1.4.37-beta75').
- APK 2,695,428 B (the 3,000,000 B law), md5
  40ab38bab5421826ac3dff9e2d0cc69b — matched across the built APK, the
  staged download/ copy, BOTH repos' published assets AND the anonymous
  live download (the pipeline's own download-back verify + the anonymous
  re-download).
- SOURCE release id 496983739, RELEASES release id 496983934 —
  prerelease=true on BOTH (the pipeline's own PATCH leg; re-verified
  authenticated after the publish), the asset name
  Bolt-v1.4.37-beta75.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (verified authenticated post-publish);
  main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta75 at the wip P2 head b0de4af1 exactly
  (code-tree-identical — no doc riders after P2), pushed BEFORE the
  release creation (the stage stamps: gates smoke build tag stage pubsrc
  pubrel — the tag leg precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the TWENTY-FIRST straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant; apksigner-verified on
  the built APK before the publish).
- The chain: f0a8fe0d (CHANGELOG FIRST) + 63448cdf (P1 the code, the
  compile leg GREEN before the push) + b0de4af1 (P2 the infra: rung
  #167 + the probe + the sweep + the dated re-points + the wiring + the
  transcripts) + this handback commit.
- The FULL 167-rung ladder ALL GREEN (rung #167 = test_v1496, counted
  from the run_gates extraction — 166 live before; the transcript
  scripts/v1437b34/ladder_167.txt, the sliced three-chunk run) + the
  Robolectric suite 98/0/3 (scripts/v1437b34/robolectric.txt WITH the
  test-results XML counts line — the beta74 baseline held; the round
  added NO Robolectric test: the fixes are probe-instrumented) +
  release.sh exit 0 through one propagation-lag resume (the /latest
  verification assert fired minutes after the prerelease PATCH — the
  live state was already correct; the stage-stamp resume re-verified ->
  exit 0; named in section 6f).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (verified BEFORE any edit): the owner's log pair —
'touch drop ... pon=0' (the input NEVER dispatched to the page — the
TRUE dispatch drop, distinct from beta73's keyboard-open pon=1 synth
class beta74 fixed) + 'edgeNav down=1 side=left x=33 band=37' — decodes
exactly as the brief read it: the overlay's anonymous OnTouchListener
(BrowserActivity L3248-3278) computed `tracking = downX <= edge ||
downX >= width - edge` and `return tracking` — TRUE for every in-band
DOWN, consuming the whole 22dp band; the WebView never received the
DOWN, no click, the owner retried. The fix is the brief's own law
verbatim (the toolbar-swipe's ACTIVITY-LEVEL observe pattern, L3568+) —
plus the z-faithful arm gate the brief's one-liner did not name
(section 6.1: an unguarded activity-level arm would steal horizontal
drags from the chrome bars + every in-window sheet).

T2's ground truth: the double-load is per-hop bar re-show — the
qwen chain reads '10:00:32 src=link start=196, then 10:00:37 src=link
start=661' (BOTH hops src=link — the src alone cannot discriminate a
redirect from a user tap; the NO-USER-DOWN gate is the discriminator,
section 6.2). The bar's show sites: onPageStarted's width+VISIBLE+spark
stub + onProgressChanged's VISIBLE re-assert — both gated.

T3's ground truth: no SERP preconnect existed (the beta65 engine leg
warms only the engine origin); the preconnect API machinery
(WebViewFeature.PRECONNECT + ProfileStore + Profile.preconnect) was
already proven on this tree by the beta65 leg — reused untouched.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1a — THE PLAIN OVERLAY (the touch consumption RETIRED)

```java
            edgeNavView = new View(this);
            // v1.4.37-beta75 (T1) — THE OBSERVE-ON-DOWN LAW: the overlay is
            // now the EXCLUSION-RECTS HOST ONLY (the system-gesture
            // exclusion machinery rides it, byte-untouched); its touch
            // consumption is RETIRED — the anonymous OnTouchListener that
            // returned TRACKING (true) on every in-band ACTION_DOWN consumed
            // the whole 22dp edge band, so the WebView never saw the DOWN and
            // an edge-band TAP on a clickable element never clicked (the
            // owner's beta74 log: 'touch drop ... clickable=1 pon=0
            // downToClick=-1' x3 + 'edgeNav down=1 side=left x=33 band=37'
            // — the input never dispatched to the page). The gesture now
            // lives at the ACTIVITY level (dispatchTouchEvent observes the
            // DOWN, lets the touch FALL THROUGH — the tap clicks first try —
            // and only a horizontal MOVE past slop pushes a synthetic
            // ACTION_CANCEL and owns the swipe to the UP, the toolbar-swipe
            // law). A plain View never consumes; the WebView beneath
            // receives every touch the overlay used to eat.
            // sits directly above the CONTENT and below everything else
            // (chrome, FAB, and the blur layers the glass pass adds later) —
            // toolbar buttons and the media FAB keep their touches, and the
            // page keeps every non-edge touch
            int idx = flRoot.indexOfChild(flContent) + 1;
```

### T1b — THE OBSERVER FIELDS

```java
    // v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVER's own gesture state (the
    // activity-level observe-on-DOWN / intercept-on-MOVE law; edgeNavTracking
    // stays the armed flag the frame sampler's live guard reads).
    private float enDownX = 0f, enDownY = 0f;
    private boolean enHorizontal = false, enLeftEdge = false;
```

### T1c — THE OBSERVER + THE Z-FAITHFUL HIT TEST (edgeNavObserveDown / edgeNavOwnsPoint)

```java
    /** v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVE-ON-DOWN leg: the
     *  activity-level DOWN observer. Arms ONLY where the old overlay was
     *  the hit target (edgeNavOwnsPoint — the z-faithful test: no view
     *  above it in flRoot contains the point; chrome bars, the FAB and
     *  every in-window sheet sit above it and keep their touches exactly
     *  as before), keeps the selection-actionMode arm veto (the beta2 P5
     *  law), stamps the gesture state, and FALLS THROUGH — the return
     *  feeds edgeNavTracking (the armed flag), the DOWN itself is never
     *  consumed: the WebView receives it and a TAP CLICKS (the pon=0
     *  dispatch-drop class dies here). The down=/arm= diag lines keep
     *  their exact shapes (the only-in-band DOWN-line-diet law, beta30
     *  P10b). */
    private boolean edgeNavObserveDown(android.view.MotionEvent e) {
        try {
            if (flRoot == null || prefs == null || !prefs.edgeNav()) return false;
            int edgeD = Fx.dp(this, 22);
            int w = flRoot.getWidth();
            if (w <= 0) return false;
            float downX = e.getX(), downY = e.getY();
            String side = downX <= edgeD ? "left"
                    : downX >= w - edgeD ? "right" : null;
            if (side == null) return false;
            if (!edgeNavOwnsPoint(e)) return false;
            try {
                com.bolt.browser.util.Diag.log(this,
                        "edgeNav down=1 side=" + side
                                + " x=" + (int) downX
                                + " band=" + edgeD
                                + " w=" + w
                                + " h=" + flRoot.getHeight());
            } catch (Throwable ignored) {}
            // v1.4.37-beta2 (P5) — THE HIT-TEST-BEFORE-ARMING LAW: a text
            // selection's ActionMode owns the long-press — the band never
            // steals it.
            Tab ct = activeTab();
            if (ct != null && ct.web instanceof BoltWeb
                    && ((BoltWeb) ct.web).actionModeActive) {
                return false;
            }
            enDownX = downX;
            enDownY = downY;
            enLeftEdge = "left".equals(side);
            frameSamplerArm();   // v1.4.37-beta4 (P10) — per-gesture sampler
            statAdd("edgeArms", 1);   // v1.4.37-beta4 (P10)
            try {
                com.bolt.browser.util.Diag.log(this,
                        "edgeNav arm=1 door=bolt side="
                                + (enLeftEdge ? "left" : "right"));
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta75 (T1) — the z-faithful hit test: no view ABOVE the
     *  edgeNav overlay in flRoot contains the point (translation-aware,
     *  the inChromeBarRect convention) — the exact set of points the old
     *  consuming overlay was hit-tested on. A conservative approximation:
     *  a non-consuming full-screen layer above would not have taken the
     *  touch in the old world either, but this test skips arming there —
     *  the only cost is the swipe not arming in that corner (the tap
     *  always falls through either way, the fix's own guarantee). */
    private boolean edgeNavOwnsPoint(android.view.MotionEvent e) {
        try {
            if (flRoot == null || edgeNavView == null) return false;
            int ovIdx = flRoot.indexOfChild(edgeNavView);
            if (ovIdx < 0) return false;
            int[] rl = new int[2];
            flRoot.getLocationInWindow(rl);
            float px = e.getX() - rl[0], py = e.getY() - rl[1];
            for (int i = flRoot.getChildCount() - 1; i > ovIdx; i--) {
                View c = flRoot.getChildAt(i);
                if (c == null || c.getVisibility() != View.VISIBLE) continue;
                int[] cl = new int[2];
                c.getLocationInWindow(cl);
                float l = cl[0] + c.getTranslationX();
                float t = cl[1] + c.getTranslationY();
                if (px >= l && px <= l + c.getWidth()
                        && py >= t && py <= t + c.getHeight()) {
                    return false;   // an overlay above owns this point
                }
            }
            return true;
        } catch (Throwable t) {
            return false;
        }
    }



```

### T1d — THE DISPATCH OBSERVER (observe-on-DOWN / intercept-on-MOVE)

```java
            // v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVE-ON-DOWN /
            // INTERCEPT-ON-MOVE LAW (the anchored pon=0 dispatch-drop fix;
            // the toolbar-swipe's own pattern above): the DOWN arms the
            // gesture state but FALLS THROUGH (the WebView receives it — an
            // edge-band TAP on a clickable element CLICKS FIRST TRY, the
            // 'touch drop ... pon=0 downToClick=-1' class dies); only when
            // the MOVE is unmistakably horizontal (dx>14dp and dx>dy*1.5 —
            // the old overlay's own slop) does the observer push a synthetic
            // ACTION_CANCEL through super.dispatchTouchEvent (aborting the
            // WebView's pending click/scroll — the same interception the
            // toolbar-swipe performs) and own the swipe to the UP
            // (EdgeNav.decide commits back/forward). The arm veto + the
            // down/arm/commit diag lines + the sampler/stat counters keep
            // their exact shapes.
            if (act == android.view.MotionEvent.ACTION_DOWN) {
                enHorizontal = false;
                edgeNavTracking = edgeNavObserveDown(e);
            } else if (enHorizontal) {
                // the gesture is ours until the finger lifts
                if (act == android.view.MotionEvent.ACTION_MOVE) {
                    float dx = e.getX() - enDownX;
                    edgeSlide(dx);
                    showEdgeIndicator(enLeftEdge, dx);
                    return true;
                } else {
                    // the release decision (the old UP body, byte-identical
                    // in every law: decide + haptic + spring + the counters
                    // + the commit navigation)
                    float dx2 = e.getX() - enDownX;
                    int d = com.bolt.browser.util.EdgeNav.decide(
                            enLeftEdge, dx2, e.getY() - enDownY, 0f,
                            Fx.dp(this, 48), Fx.dp(this, 40));
                    boolean go = d == com.bolt.browser.util.EdgeNav.BACK
                            || d == com.bolt.browser.util.EdgeNav.FORWARD;
                    if (go) {
                        try { flRoot.performHapticFeedback(
                                android.view.HapticFeedbackConstants.KEYBOARD_TAP); }
                        catch (Throwable ignored) {}
                    }
                    edgeSpringBack(go);
                    statAdd(go ? (d == com.bolt.browser.util.EdgeNav.BACK
                            ? "edgeCommitBack" : "edgeCommitForward")
                            : "edgeCancel", 1);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "edgeNav commit=" + (go ? (d ==
                                        com.bolt.browser.util.EdgeNav.BACK
                                        ? "back" : "forward") : "cancel"));
                    } catch (Throwable ignored) {}
                    if (go) {
                        Tab et = activeTab();
                        if (enLeftEdge && dx2 > 0) {
                            goBack();   // the P9 spawned-child law rides inside
                        } else if (!enLeftEdge && dx2 < 0) {
                            if (et != null && et.web != null
                                    && et.web.canGoForward()) {
                                com.bolt.browser.util.HistoryNav.step(
                                        BrowserActivity.this, et.web, 1);
                            }
                        }
                    }
                    edgeNavTracking = false;
                    enHorizontal = false;
                    hideEdgeIndicator();
                    return true;
                }
            } else if (edgeNavTracking && act == android.view.MotionEvent.ACTION_MOVE) {
                // the confirming MOVE: declare ownership + cancel the child's
                // pending click/scroll — then this activity owns the gesture
                float dx = e.getX() - enDownX, dy = e.getY() - enDownY;
                if (Math.abs(dx) > Fx.dp(this, 14)
                        && Math.abs(dx) > Math.abs(dy) * 1.5f) {
                    enHorizontal = true;
                    try {
                        android.view.MotionEvent c = android.view.MotionEvent.obtain(
                                e.getDownTime(), e.getEventTime(),
                                android.view.MotionEvent.ACTION_CANCEL,
                                e.getX(), e.getY(), e.getMetaState());
                        super.dispatchTouchEvent(c);
                        c.recycle();
                    } catch (Throwable ignored) {}
                    edgeSlide(dx);
                    showEdgeIndicator(enLeftEdge, dx);
                    return true;
                }
            } else if ((act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL)
                    && edgeNavTracking) {
                // the plain in-band tap: disarm and fall through — the UP
                // dispatches to the child that took the DOWN, the click fires
                edgeNavTracking = false;
                hideEdgeIndicator();
            }
        } catch (Throwable ignored) {}
        return super.dispatchTouchEvent(e);
```

### T2a — THE TAB FIELD (uxBarHop)

```java
    /** v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION's own flag:
     *  this document is a REDIRECT HOP of the previous one on this tab
     *  (the www->m / auth chain — the same logical navigation: no user
     *  DOWN between the hops, the same base domain or an auth-shaped URL,
     *  within the chain window of the previous hop's start-or-commit).
     *  The visual loading bar does not RE-show for the hop (ONE bar per
     *  user tap — the owner's "a lot of sites' loading bar occurs twice;
     *  I count after the 2nd"); the per-hop measurement lines (ux nav /
     *  load bar) stay honest — only the visual consolidates. */
    public boolean uxBarHop = false;
```

### T2b — THE REDIRECT-HOP DETECTOR (inside the nav reset, after the attribution ladder)

```java
                        // v1.4.37-beta75 (T2) — THE REDIRECT-HOP DETECTOR
                        // (one bar per user tap): this new nav is a REDIRECT
                        // CONTINUATION of the previous doc on this tab when
                        // (a) its own src is none (a JS/meta/30x redirect) or
                        // link (the auth chain's return hop), (b) it began
                        // within ~6 s of the previous hop's start-or-commit,
                        // (c) NO user DOWN landed between the hops (a fresh
                        // tap is a NEW logical load, never consolidated), and
                        // (d) the host family matches — the same base domain
                        // (www->m, the auth return) or an auth-shaped URL on
                        // either side (the AUTH-HOLD law's own classifiers).
                        // The flagged hop does not RE-show the bar (the show
                        // sites read the flag); the ux-nav/load-bar
                        // MEASUREMENT lines stay per hop (honest) — only the
                        // visual consolidates.
                        rst.uxBarHop = false;
                        try {
                            long nowH = android.os.SystemClock.uptimeMillis();
                            String prevU = rst.url == null ? "" : rst.url;
                            String newU = url == null ? "" : url;
                            boolean srcOk = rst.uxSrc == 0 || rst.uxSrc == 2;
                            boolean windowOk = oStart > 0L
                                    && (nowH - Math.max(oStart,
                                    oCommit > 0L ? oCommit : oStart)) <= 6000L;
                            boolean noUserDown = uxLastDownAt <= 0L
                                    || uxLastDownAt <= oStart;
                            boolean family = false;
                            try {
                                String pb = com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(prevU));
                                String nb = com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(newU));
                                family = pb != null && nb != null
                                        && !pb.isEmpty() && pb.equals(nb);
                            } catch (Throwable ignored2) {}
                            boolean auth = Tab.isAuthRequestUrl(newU)
                                    || Tab.isAuthResponseUrl(newU)
                                    || Tab.isAuthRequestUrl(prevU)
                                    || Tab.isAuthResponseUrl(prevU);
                            rst.uxBarHop = srcOk && windowOk && noUserDown
                                    && (family || auth);
                        } catch (Throwable ignored) {}
```

### T2c — THE onPageStarted SHOW-SITE GATE (the GONE->VISIBLE rule)

```java
            // v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION: a
            // redirect hop of the current logical nav does not RE-show
            // the bar (the qwen auth chain / the youtube www->m class —
            // the owner's "the loading bar occurs twice; I count after
            // the 2nd"). The gate is the GONE->VISIBLE transition only:
            // a hop whose bar is STILL SHOWING (the chain outlived the
            // first hop's usable) keeps updating it — ONE continuous
            // bar; a hop after the first bar completed stays hidden —
            // ONE flash per user tap. The per-hop measurement lines
            // stay honest (completeLoadBar still emits per doc; only
            // the visual consolidates).
            if (!(t != null && t.uxBarHop && barVisualHidden())) {
            vProgress.getLayoutParams().width = Fx.dp(BrowserActivity.this, 20);
            vProgress.requestLayout();
            vProgress.setVisibility(View.VISIBLE);
            // WIP 6 P2: the load-start stub — Volt hides the classic strip
            // and lights the sparkline at its 6dp floor instead
            if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {
                vProgress.setVisibility(View.GONE);
                setCapsuleProgress(8);
            }
            }

```

### T2d — barVisualHidden (Volt reads the sparkline)

```java
    /** v1.4.37-beta75 (T2) — is the loading indicator CURRENTLY hidden?
     *  (the redirect-bar consolidation's own gate: a suppressed hop only
     *  skips the RE-show — the GONE->VISIBLE transition; Volt reads the
     *  sparkline, the classic strip otherwise). */
    private boolean barVisualHidden() {
        try {
            if (vProgress == null) return true;
            if (com.bolt.browser.util.Volt.isVolt(this)) {
                return vSpark == null || vSpark.getVisibility() != View.VISIBLE;
            }
            return vProgress.getVisibility() != View.VISIBLE;
        } catch (Throwable th) {
            return false;
        }
    }
```

### T2e — THE onProgressChanged SHOW-SITE GATE

```java
                // v1.4.37-beta75 (T2) — the redirect-hop consolidation
                // at the progress door: the same GONE->VISIBLE gate (a
                // suppressed hop keeps a hidden bar hidden — no second
                // flash; a showing bar keeps updating — one continuous
                // indicator).
                Tab bt = tabOf(view);
                if (!(bt != null && bt.uxBarHop && barVisualHidden())) {
                vProgress.setVisibility(View.VISIBLE);
                // WIP 6 P2 — the Volt skin hides the classic strip; the
                // sparkline carries the load (spec §7.2: 0..100 -> 0f..1f)
                if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {
                    vProgress.setVisibility(View.GONE);
                    setCapsuleProgress(newProgress);
                }

```

### T3a — THE BASES SET

```java
    /** v1.4.37-beta75 (T3) — the bases of every origin preconnected this
     *  session (the SERP leg's own hit test: a tapped result whose base was
     *  warmed logs 'spec preconnect hit host=<base>' — the ux-nav line's
     *  tap->commit delta for hit vs non-hit taps is the field proof; the
     *  DNS+TLS setup rides inside tap->commit, unreachable from Java
     *  otherwise — the honest measurable proxy). */
    private final java.util.HashSet<String> specPreconnectedBases =
            new java.util.HashSet<String>();
```

### T3b — THE SERP PRECONNECT (specPreconnectSerp)

```java
    /** v1.4.37-beta75 (T3) — THE SEARCH-RESULT PRECONNECT (Via parity): at
     *  the SEARCH-RESULTS commit, the page's OWN top anchors (the first
     *  five distinct external https hosts — the /url?q= redirect form
     *  decoded, the engine's own host skipped) warm through the same
     *  Profile.preconnect machinery the engine leg rides (DNS + TCP/TLS
     *  handshake, ZERO page bytes — the same feature gate, the same
     *  session dedupe, the same api=1/0 lines per origin). The diag:
     *  'spec preconnect serp top=<n> hosts=<bases>' (base domains only —
     *  the no-secret-diag law). The preconnect is the SAFE speculative leg
     *  — NO blocking change rides it (the tail is the page's own CDN
     *  resources, not ads). The hit line + the ux-nav tap->commit deltas
     *  carry the proof; claim the win only if the log proves the delta. */
    private void specPreconnectSerp(WebView view, String url) {
        try {
            if (view == null || url == null || !url.startsWith("http")) return;
            Tab at = activeTab();
            if (at == null || at.web != view) return;   // the active tab's own SERP
            if (!androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.PRECONNECT)) return;
            // the engine's own base domain (the SERP identity — the engine
            // template's host equals the committed page's host)
            String[] engines = getResources().getStringArray(
                    R.array.search_engine_urls);
            int ei = prefs.searchEngine();
            String fmt = engines[Math.max(0,
                    Math.min(engines.length - 1, ei))];
            String engBase = "";
            try {
                engBase = com.bolt.browser.util.Fx.baseDomain(
                        com.bolt.browser.util.Fx.hostOf(
                                new java.net.URL(fmt.replace("%s", "x")).toString()));
            } catch (Throwable ignored2) {}
            String pageBase = com.bolt.browser.util.Fx.baseDomain(
                    com.bolt.browser.util.Fx.hostOf(url));
            if (engBase == null || engBase.isEmpty()
                    || pageBase == null || !engBase.equals(pageBase)) return;
            // the page-side extraction: the first five DISTINCT external
            // https hosts among the SERP's own anchors (privacy: hosts only,
            // no URLs; the /url?q= form decoded; the engine host skipped)
            final String serpJs =
                    "(function(){try{var out=[],seen={};"
                    + "var as=document.querySelectorAll('a[href]');"
                    + "for(var i=0;i<as.length&&out.length<5;i++){"
                    + "var h=as[i].getAttribute('href')||'';"
                    + "if(h.indexOf('/url?')===0){var m2=h.match(/[?&]q=([^&]+)/);"
                    + "if(m2){var q=decodeURIComponent(m2[1]);"
                    + "if(q.indexOf('http')===0)h=q;}}"
                    + "if(h.indexOf('https://')!==0)continue;"
                    + "try{var u=new URL(h,location.href);"
                    + "var b=u.hostname;"
                    + "var bb=b.replace(/^www\\./,'');"
                    + "if(!bb||seen[bb])continue;"
                    + "if(bb===location.hostname.replace(/^www\\./,''))continue;"
                    + "seen[bb]=1;out.push(b);}catch(e){}}"
                    + "return out.join(',');}catch(e2){return ''}})()";
            view.evaluateJavascript(serpJs, v -> {
                try {
                    String s = v == null ? "" : v.replace("\"", "");
                    if (s.isEmpty()) return;
                    java.util.ArrayList<String> bases =
                            new java.util.ArrayList<>();
                    for (String h : s.split(",")) {
                        if (h == null || h.isEmpty()) continue;
                        try {
                            String origin = "https://" + h;
                            if (!specPreconnected.add(origin)) continue;
                            String base = com.bolt.browser.util.Fx.baseDomain(
                                    com.bolt.browser.util.Fx.hostOf(origin));
                            if (base != null && !base.isEmpty()) {
                                specPreconnectedBases.add(base);
                                if (!bases.contains(base)) bases.add(base);
                            }
                            // the same machinery the engine leg rides
                            androidx.webkit.ProfileStore ps =
                                    androidx.webkit.ProfileStore.getInstance();
                            androidx.webkit.Profile prof = ps == null
                                    ? null : ps.getOrCreateProfile("default");
                            if (prof == null) {
                                com.bolt.browser.util.Diag.log(
                                        BrowserActivity.this,
                                        "spec preconnect skip reason=no-profile");
                                return;
                            }
                            prof.preconnect(origin);
                            com.bolt.browser.util.Diag.log(
                                    BrowserActivity.this,
                                    "spec preconnect host=" + origin
                                            + " api=1");
                        } catch (Throwable th) {
                            com.bolt.browser.util.Diag.log(
                                    BrowserActivity.this,
                                    "spec preconnect host=https://" + h
                                    + " api=0 cls="
                                    + (th == null ? "?"
                                    : th.getClass().getSimpleName()));
                        }
                    }
                    if (!bases.isEmpty()) {
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "spec preconnect serp top=" + bases.size()
                                + " hosts=" + String.join(",", bases));
                    }
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }



```

### T3c — THE COMMIT HOOK (onPageCommitVisible)

```java
            // v1.4.37-beta75 (T3) — THE SEARCH-RESULT PRECONNECT: the SERP
            // commits -> the page's own top anchors warm (the Via-parity
            // speculative leg; zero page bytes; the hit line + the ux-nav
            // tap->commit deltas carry the proof — claim the win only if
            // the log proves the delta).
            try { specPreconnectSerp(view, url); } catch (Throwable ignored) {}
```

### T3d — THE HIT LINE (onPageStarted, after touchDropNoteNav)

```java
                    // v1.4.37-beta75 (T3) — THE PRECONNECT HIT LINE: a
                    // tap/link nav to a base warmed this session names the
                    // class (the ux-nav line's tap->commit delta for hit vs
                    // non-hit taps is the field proof of the preconnect's
                    // saved handshake — the connection setup rides inside
                    // tap->commit, the honest measurable proxy).
                    try {
                        if (rst.uxSrc == 1 || rst.uxSrc == 2) {
                            String hb = com.bolt.browser.util.Fx.baseDomain(
                                    com.bolt.browser.util.Fx.hostOf(
                                            url == null ? "" : url));
                            if (hb != null && !hb.isEmpty()
                                    && specPreconnectedBases.contains(hb)) {
                                com.bolt.browser.util.Diag.log(
                                        BrowserActivity.this,
                                        "spec preconnect hit host=" + hb);
                            }
                        }
                    } catch (Throwable ignored) {}
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta75.py — RED exit-1-by-design on the
pristine beta74 worktree (the tag v1.4.37-beta74 = 3b3e5d6b via
`git worktree add`): **28 failures** — the overlay still consumes
('return tracking;' present, no observer, no z-faithful test, no
intercept), no redirect-hop detector, no show-site gates, no SERP
preconnect, no hit line, the version pins 221/beta74, the wiring
absent. The transcript rides scripts/v1437b34/red_instant_load_probe.txt
(the tail: the version-pin failures + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins + THE DISPATCH-POLICY
SIM (node, both eras modeled from the live-Java markers — the beta74
world CONSUMES the edge-band tap: pon=0 clickN=0, the drop line's own
class; the beta75 world delivers it: pon=1 clickN=1 — clean SILENT, the
drop line STOPS for the class; the center tap byte-identical both eras;
the edge swipe COMMITS back both eras + the beta75 intercept pushed
exactly one synthetic CANCEL) + THE REDIRECT-HOP TRUTH TABLE (the
owner's own numbers: the qwen auth chain 4650 ms src=link same-base ->
HOP; the youtube www->m 400 ms src=none -> HOP; the idp auth hop ->
HOP; the freebuff restore->tap (minutes + a user DOWN) -> no-hop; the
rapid second tap (a DOWN between) -> no-hop; the omnibox typed nav ->
no-hop; the cross-base non-auth hop -> no-hop; the 30 s same-base
auto-nav -> no-hop; the show-site gate: a flagged hop with a hidden bar
does NOT re-show) + THE SERP EXTRACTION SIM (node, the REAL assembled
extraction JS over a mock SERP DOM: the /url?q= form decoded, the
engine's own host skipped, the insecure http form skipped, the
duplicate host deduped — exactly the five expected distinct external
hosts) + node --check on the REAL assembled extraction JS (the standing
beta48 syntax law).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE EDGE-TAP TEST (field ask #1): tap the qwen chat menu/input at the
  LEFT EDGE (the owner's own x=33 < band=37 case) — it CLICKS FIRST TRY
  now. The deciding lines: the 'touch drop ... clickable=1 pon=0
  downToClick=-1' line STOPS for edge-band taps (the dispatch-drop
  class dies); 'edgeNav down=1 side=left x= band=' + 'edgeNav arm=1
  door=bolt side=' still ride (the observer arms — the gesture still
  exists); an edge-band horizontal SWIPE still commits back
  ('edgeNav commit=back' — no regression); a center tap stays
  byte-identical.
- THE REDIRECT-BAR TEST (field ask #2): the qwen auth round trip + the
  youtube www->m load read as ONE bar (the GONE->VISIBLE re-show
  suppressed for the flagged hop; the per-hop 'load bar' + 'ux nav'
  measurement lines still emit — the diag stays honest). The freebuff
  restore->tap class keeps its two bars (a user DOWN between — two
  logical loads).
- THE PRECONNECT READ: on a Google search commit — 'spec preconnect
  serp top=<n> hosts=<bases>' + the per-origin 'spec preconnect
  host=<origin> api=1' lines; on tapping a warmed result — 'spec
  preconnect hit host=<base>' — the ux-nav line's tap->commit deltas
  for hit vs non-hit taps carry the win's proof (claim it only if the
  log proves the delta; the DNS+TLS setup rides inside tap->commit,
  the honest measurable proxy).
- The frozen set reads unchanged: 'dark e2 host= engine=algdark' per
  nav, the load-bar lines, the 'ux tail' breakdown, 'adprobe
  blocked=2/2', fpsAvg>=55.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE Z-FAITHFUL ARM GATE (the round's material extension beyond
   the brief's letter)**: the brief's "let the touch fall through" at
   the ACTIVITY level, ungated, would have armed on EVERY in-band DOWN
   in the window — including downs on the chrome bars, the FAB and
   every in-window sheet, where a horizontal MOVE past slop would then
   push ACTION_CANCEL and STEAL the gesture (the toolbar-swipe's own
   territory + the sheets). The old overlay never received those downs
   (views above it in z owned them); the fix arms ONLY where the old
   overlay was hit-tested (edgeNavOwnsPoint: no view above the overlay
   in flRoot contains the point, translation-aware, the
   inChromeBarRect convention). The named conservative corner: a
   non-consuming full-screen layer above the overlay would not have
   taken the touch in the old world either, but the z-scan skips arming
   there — the swipe does not arm in that corner (the tap falls through
   either way — the fix's own guarantee).
2. **THE DETECTOR'S TWO EXTRA GATES**: the brief named the window +
   the host family; the implementation required two more gates the
   owner's own log demanded — (a) NO USER DOWN between the hops (the
   qwen chain's BOTH hops read src=link — the src alone cannot tell a
   redirect from a rapid second tap; the fresh-DOWN discriminator keeps
   the second tap's bar) and (b) the src gate (none|link only — a
   typed/restore/tap nav NEVER consolidates). The window anchors on
   max(start, commit) — commit alone (the brief's phrase) misses the
   pure www->m redirect whose first hop never commits; 6 s covers the
   qwen chain's 4.65 s.
3. **THE "DNS+TLS ms" LOG — THE HONEST PROXY**: the renderer's own
   connection-setup timing is not visible from Java; the hit line +
   the ux-nav tap->commit deltas carry the measurable proof (the
   connection setup rides inside tap->commit) — the same honest-proxy
   class as the beta74 slowest= holder, named in the code's own
   comment and the CHANGELOG.
4. **THE RE-ENTRANCE SCARE, INVESTIGATED AND REFUTED (the loop's own
   self-refutation, on the record)**: the synthetic ACTION_CANCEL
   pushed through super.dispatchTouchEvent does NOT re-enter the
   activity's dispatchTouchEvent override — super dispatches to the
   VIEW TREE only (the toolbar-swipe's 30-beta precedent; the initial
   fear was a fresh re-entrance bug). Recorded so the next round does
   not re-investigate it.
5. **The bar width-reset residual (named, not fixed)**: a redirect hop
   whose bar is STILL SHOWING keeps updating — the width legitimately
   resets (the new hop's progress is honestly 0%) — one continuous
   bar; the suppression only kills the GONE->VISIBLE flash. Via's own
   indicator resets per hop too.
6. **The loop's catches (the paper trail)**:
   (a) beta75_edits.py's first run died at its own post-verify count
       ('edgeNav down=1 side=' counted 2 — the new overlay comment
       QUOTES the field-log line; the assertion tightened to the code
       literal; the files restored + the script re-run cleanly).
   (b) THE HEREDOC MANGELING CORPSE (new, named for the tool
       discipline): a bash heredoc corrupted the bracketed selector
       text in transit ('a[href]' landed as damaged text — the edit
       script wrote the broken form into the Java source; the compile
       probe + the extraction sim caught it; the fix rode the
       Edit/Write tools which proved reliable for bracketed text) +
       the python raw-string double-escape regex error + THE
       MULTIEDIT SEQUENTIAL-OVERLAP CORPSE (the beta41 class again —
       two truth-table edits overlapped into a joined statement line;
       repaired with single Edits).
   (c) the probe's own first GREEN was FALSE (the harness never
       printed the IIFE's return — console.log added) + the
       truth-table harness passed oStart=0 against a guard reading
       oStart > 0 (the absolute-uptime BASE re-cut) + the extraction
       regex truncated at the first ');' inside the JS body
       (re-anchored on the evaluateJavascript call) + the /url?q=
       parser bug (split('url=') never matches the '/url?q=' shape —
       re-cut to the regex match form; the mock-anchors sim caught
       it).
   (d) the dated re-points the ladder named in-round: test_v1398's
       three UA-heal seg windows widened (12600->17000, 4600->5400 x2
       — the detector + the hit line rode onPageStarted's head, the
       SERP hook rode the commit door's head; the UA heal unchanged)
       + test_v1450's DOWN-line pin re-pointed to the observer's
       shape (the overlay class retired; edgeNavObserveDown carries
       the same 'String side = downX <= edgeD ? "left"' local
       computation — the in-band-only law unchanged).
   (e) the android-all jar: the aliyun mirror 404'd the artifact;
       /tmp/my-project/robolectric-deps (the PolarFS mirror, the
       beta67 find) held the exact 150,646,262 B jar — restored into
       the workspace layout; the suite read 98/0/3.
   (f) the /latest PROPAGATION LAG at the release's final
       verification: the assert fired minutes after the prerelease
       PATCH (the endpoint served the stale answer); the live state
       was ALREADY correct (both repos prerelease=True, /latest
       v1.4.36 — re-verified authenticated); the stage-stamp resume
       re-ran the verification -> release.sh exit 0. The named
       candidate for the diagnostics round: the verification leg
       could retry once on a stale /latest answer before failing a
       clean publish.
   (g) the recycle set paid again: the stale .gradle-home transforms
       (rm + regen), the local main ref fetch, the LEGACY-password
       keytool FIRST verification (the 21st straight round), the
       .ghtoken BASE staging, local.properties with the REAL password
       BEFORE the first push (the beta50 law).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta76 (the brain's call, the field read decides): the network-tail
  lever FROM THE PRECONNECT DATA (the tap->commit deltas on hit vs
  non-hit taps; the honest win claim) + the network-bound tail's
  remaining levers; THE BATCH-SELECTION UX (the owner's standing ask:
  downloads multi-select, the settings darkening/desktop per-site
  batch); the element picker; the diagnostics round (version-stamp +
  the sweep-docstring chain + the chain-debt doubles + the
  dual-python deps + the /latest retry candidate).
- THE E2-era watch items (carried): the wrong-verdict heal on a fresh
  host; the beta74 repair's double-click residue class.
