# HANDBACK.md — v1.4.37-beta76 (the brain's review channel)

THE HANGING-RESOURCE LOAD-EVENT FIX + THE AD-NETWORK COVERAGE + THE
WEBVIEW INPUT PROBE ROUND (the brain's beta76 brief, MAINTAINER 7c537c5;
the owner's beta75 field log: scores 18.30 / 15.79 / 14.32 — the
preconnect WORKS ('spec preconnect serp' + the youtube HIT); THE
HEADLINE: the 20 s DHAKATRIBUNE finish — commitToPaint=15 (FIRST PAINT
Via-fast) but paintToFinish=20432 with tailReq=2 fast and the
post-finish tail slowest only 114 ms: the LOAD EVENT waited ~20 s on a
HANGING ALLOWED resource the 'ux tail' line could never see; cricinfo
usestoryteller.com x42 ALLOWED (slowest 3356) = the ad-network class
Via blocks; the missing touches: a CENTER tap pon=0 drop — the edge fix
addressed the band, the center class needs the WebView-level witness).
THE LOOP LAW governed the whole round: plan -> produce from the live
tree + MAINTAINER + HANDBACK + the field log + the prompt -> review ->
re-review -> 3 consecutive clean reviews before every push and the
publish; the round's catches ride section 6.

## (1) VERSION / IDs

- versionCode 223 / "1.4.37-beta76", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='223' versionName='1.4.37-beta76').
- APK 2,696,180 B (the 3,000,000 B law), md5
  224f88a9aa8bfdfd3af0f288a22ceaa6 — matched across the built APK,
  the staged download/ copy, BOTH repos' published assets AND the
  anonymous live download (the pipeline's own download-back verify +
  the anonymous re-download).
- SOURCE release id 497151822, RELEASES release id 497151925 —
  prerelease=true on BOTH (the pipeline's own PATCH leg; re-verified
  authenticated after the publish), the asset name
  Bolt-v1.4.37-beta76.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (verified authenticated post-publish);
  main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta76 at the wip P2 head 8fc0e9f2 exactly
  (code-tree-identical — the doc riders ride after the tag), pushed
  BEFORE the release creation (the stage stamps: gates smoke build tag
  stage pubsrc pubrel — the tag leg precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST from the offline upload copy — the LEGACY
  store password opened the store the TWENTY-SECOND straight round; the
  rotated offline file value stays STALE; the CERT fingerprint is the
  invariant; apksigner-verified on the built APK AND the anonymous
  download-back).
- The chain: 4b96b767 (CHANGELOG FIRST) + 2bc36a52 (P1 the code, the
  compile leg GREEN before the push) + 8fc0e9f2 (P2 the infra: rung
  #168 + the probe + the sweep + the dated re-points + the wiring + the
  transcripts) + this handback commit.
- The FULL 168-rung ladder ALL GREEN (rung #168 = test_v1497, counted
  from the run_gates extraction — 167 live before; the sliced
  three-chunk run + the latest-per-gate tally; the transcript
  scripts/v1437b35/ladder_168.txt) + the Robolectric suite 98/0/3
  (scripts/v1437b35/robolectric.txt WITH the test-results XML counts
  line — the beta74/75 baseline held, the round added NO Robolectric
  test: the fixes are probe-instrumented) + release.sh exit 0 through
  one local-main-ref resume (the tag stage's `git push main` died in a
  single-branch clone with no local main — the standing recycle-set
  corpse; fetched main at 3db4439 + the stage-stamp resume -> exit 0;
  named in section 6f).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (verified BEFORE any edit, from the owner's own
13:27-13:30 log): 'ux phases commitToPaint=15 paintToFinish=20432
adTailSettle=1401 tailReq=2' + 'ux tail slowest=dhakatribune.com 114' —
the page PAINTED in 15 ms, the post-finish tail was FAST, and
onPageFinished still took 20.4 s: the load event waited on a LOAD-TIME
resource. THE MEASUREMENT GAP verified in the live code: the settle
watcher's 'ux tail' breakdown reads the ring with `at >= finishAt`
(the TAIL window only) — no instrument covers [start, finish). The
Android WebView API surface (verified against the beta74 handback's
own finding): there is NO per-request completion callback for
null-returning shouldInterceptRequest consults, so a Java-side
reqId->start map can never compute an ALLOWED request's duration —
the honest measure is the page's OWN PerformanceResourceTiming
(duration IS exposed cross-origin without Timing-Allow-Origin; the
fine-grained timings are not — we need only duration + host +
initiatorType).

T2's ground truth (fetched + verified 2026-12-25 against the Fast
preset's OWN live list sources): EasyList (85,422 rules) has ZERO
storyteller rules; EasyPrivacy's ONLY usestoryteller rule is the
recordActivity beacon PATH (||api.usestoryteller.com/api/app/
activity/recordActivity?) — the widget's other legs pass; agmobile +
agurltrack (the other Fast lists) have 0 for every candidate; zergnet
rides EasyList only as the /zerg.js loader path; plista only two
paths; nativo nothing anywhere; engageya only the loader path. mgid/
revcontent/taboola/outbrain carry FULL host-root rules in EasyList
(and Peter Lowe) — they are COVERED under Fast and were excluded from
the set. hscicdn/alicdn/githubassets/gstatic are the page's OWN CDN
class — never enter the set (the b64 law).

T3's ground truth: the beta75 edge fix retired the edge-band consumer;
the owner's center-tap drop ('touch drop ... pon=0') has NO
WebView-level witness — the page-side counter alone cannot tell a
dispatch drop from a synth miss; the hit-test's CSS mapping divided
view px by the Java scale (a pinch-panned tap drifted — the wrong
element, a false hit=0 or a wrong __boltTD anchor).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1a — THE LOADSLOW EMIT (the finish's own once-per-doc block)

```java
                            // v1.4.37-beta76 (T1a) — THE LOAD-TIME SLOWEST
                            // MEASURE rides the same once-per-doc block
                            // (the finish's own instrument — the ring's
                            // load-window top= + the page's own resource
                            // timings; the JS read is async + gen-guarded
                            // inside, so a fast nav away kills the line
                            // honestly).
                            uxLoadSlowNote(rt, view, nowGen);
```

### T1a — THE LOADSLOW METHOD (the ring's load window + the page's own resource timings)

```java
    private void uxLoadSlowNote(Tab t, WebView w, long myGen) {
        try {
            if (t == null || w == null) return;
            final Tab ft = t;
            final WebView fw = w;
            final long gen = myGen;
            // the load window's top groups (the ring read — the 'ux tail'
            // vocabulary, the window start->finish instead of the tail)
            String ringTop = "";
            try {
                java.util.ArrayList<String> snap;
                long sAt = 0L, fAt = 0L;
                synchronized (ft.netTallyMon) {
                    snap = new java.util.ArrayList<>(ft.netTailRing);
                    sAt = ft.uxStartAt;
                    fAt = ft.uxFinishAt;
                }
                if (sAt > 0L && fAt > 0L && !snap.isEmpty()) {
                    java.util.HashMap<String, int[]> groups =
                            new java.util.HashMap<>();
                    for (String rec : snap) {
                        String[] f = rec.split("\\|");
                        if (f.length != 4) continue;
                        long at = 0L;
                        try { at = Long.parseLong(f[3]); }
                        catch (Throwable e) { continue; }
                        if (at < sAt || at >= fAt) continue;   // the LOAD window only
                        String key = f[0] + ":" + f[1] + ":" + f[2];
                        int[] c = groups.get(key);
                        if (c == null) { c = new int[1]; groups.put(key, c); }
                        c[0]++;
                    }
                    if (!groups.isEmpty()) {
                        java.util.ArrayList<String> keys =
                                new java.util.ArrayList<>(groups.keySet());
                        java.util.Collections.sort(keys,
                                (x, y) -> groups.get(y)[0] - groups.get(x)[0]);
                        StringBuilder top = new StringBuilder();
                        for (int k = 0; k < Math.min(2, keys.size()); k++) {
                            if (k > 0) top.append(";");
                            top.append(keys.get(k))
                                    .append(" x").append(groups.get(keys.get(k))[0]);
                        }
                        ringTop = top.toString();
                    }
                }
            } catch (Throwable ignored) {}
            final String fTop = ringTop;
            // THE RESOURCE-TIMING READ: the top-3 slowest resources'
            // host|initiatorType|ms (host names only; the base-domain
            // derivation lands in Java; the main doc rides the NAVIGATION
            // entries, not this list — the slowest here is a subresource,
            // exactly the hang class)
            final String js =
                    "(function(){try{var es=performance.getEntriesByType('resource');"
                    + "var arr=[];"
                    + "for(var i=0;i<es.length;i++){var e=es[i];try{"
                    + "var u=new URL(e.name);var h=u.hostname.replace(/^www\\./,'');"
                    + "if(!h)continue;"
                    + "arr.push([Math.round(e.duration),h,(e.initiatorType||'other')]);"
                    + "}catch(x){}}"
                    + "arr.sort(function(a,b){return b[0]-a[0];});"
                    + "var out=[];"
                    + "for(var i=0;i<Math.min(3,arr.length);i++){"
                    + "out.push(arr[i][1]+'|'+arr[i][2]+'|'+arr[i][0]);}"
                    + "return out.join(',');}catch(e){return ''}})()";
            fw.evaluateJavascript(js, v -> {
                try {
                    // the stale guard: a newer document on the view kills the line
                    Long g = docGen.get(fw);
                    if (g == null || g != gen) return;
                    String s = v == null ? "" : v.replace("\"", "");
                    String slowBase = "none"; long slowMs = 0L;
                    String hangBase = "none"; long hangMs = 0L;
                    if (!s.isEmpty()) {
                        String[] parts = s.split(",");
                        if (parts.length > 0) {
                            String[] f0 = parts[0].split("\\|");
                            if (f0.length == 3) {
                                slowBase = com.bolt.browser.util.Fx.baseDomain(f0[0]);
                                try { slowMs = Long.parseLong(f0[2]); }
                                catch (Throwable e2) { slowMs = 0L; }
                                if (slowMs >= UX_HANG_MS) {   // the load-event waiter
                                    hangBase = slowBase; hangMs = slowMs;
                                }
                            }
                        }
                    }
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "ux loadslow host=" + com.bolt.browser.util.Fx.baseDomain(
                                    com.bolt.browser.util.Fx.hostOf(
                                            ft.url == null ? "" : ft.url))
                            + " slowest=" + slowBase + " " + slowMs
                            + (fTop.isEmpty() ? "" : " top=" + fTop)
                            + " hanging=" + (hangMs > 0L
                                    ? hangBase + " " + hangMs : "none"));
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }
```

### T1b — THE GRACE WINDOW + THE NOTED-HOST LINE

```java
    private static final long UX_LOAD_GRACE_MS = 6000L;
    private static final long UX_HANG_MS = 3000L;
```

```java
    private boolean uxGraceOpen(Tab t) {
        try {
            if (t == null) return false;
            synchronized (t.netTallyMon) {
                return t.uxPaintAt > 0L && t.uxFinishAt <= 0L
                        && android.os.SystemClock.uptimeMillis()
                                - t.uxPaintAt >= UX_LOAD_GRACE_MS;
            }
        } catch (Throwable th) {
            return false;
        }
    }

    private void uxGraceNote(Tab t, String base) {
        try {
            if (t == null || base == null || base.isEmpty()) return;
            boolean fire = false;
            synchronized (t.netTallyMon) {
                if (!t.uxGraceNoted.contains(base)) {
                    if (t.uxGraceNoted.size() >= 32) return;   // the bounded law
                    t.uxGraceNoted.add(base);
                    fire = true;
                }
            }
            if (fire) {
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "ux grace block host=" + base);
            }
        } catch (Throwable ignored) {}
    }
```

### T1b — THE CONSULT-TIME GRACE FLIP (after the engine verdict)

```java
                // v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE (the bounded
                // hanging-resource candidate, data-gated): after the page
                // is USABLE (the first-paint stamp) + the grace window and
                // the document is STILL LOADING, a KNOWN-AD request (the
                // ADNET set — the ad-network hosts the Fast preset's own
                // lists miss; never the page's own CDN) that consults NOW
                // gets the block — the ad tail can no longer EXTEND the
                // load window (each blocked leg fails instantly and the
                // load event stops waiting on it). THE HONEST LIMIT (named
                // for the record): an IN-FLIGHT request cannot be failed
                // from Java — the Android WebView API has no per-request
                // cancellation for null-returning interceptor consults (the
                // beta74 handback's own visibility finding) — so a hang
                // already in flight rides its own timeout; the 'ux
                // loadslow' line NAMES it and the NEXT round's data
                // decides (the brief's own law: the fix rides from the
                // loadslow data). NO stopLoading() — the b65 lesson (it
                // cuts the page's own lazy content). The grace carries the
                // ADNET gate's own backstop shape: the always-on gate above
                // already blocks these hosts at consult time, so this leg
                // holds the classifier the next round's data widens —
                // never blind.
                if (rd == null && !request.isForMainFrame()
                        && uxGraceOpen(consultTab)) {
                    if (com.bolt.browser.adblock.FilterEngine
                            .isAdNetworkHost(reqHost)) {
                        rd = "";
                        try { uxGraceNote(consultTab,
                                Fx.baseDomain(u.getHost())); } catch (Throwable ignored) {}
                    }
                }
```

### T1b — THE TAB FIELD + THE NAV RESET

```java
    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE's own noted-host set
     *  (the diag line's once-per-host-per-document guard, bounded at 32;
     *  cleared with the ring at the nav reset). Base domains only — the
     *  no-secret-diag law. */
    public final java.util.HashSet<String> uxGraceNoted = new java.util.HashSet<>();
```

```java
                        // v1.4.37-beta76 (T1b) — the grace's noted-host
                        // set resets with the ring (the diag line's
                        // once-per-host guard is per-document).
                        rst.uxGraceNoted.clear();
```

### T2 — THE AD-NETWORK HOST SET + THE CLASSIFIER (FilterEngine)

```java
    private static final java.util.HashSet<String> ADNET_HOSTS =
            new java.util.HashSet<>(java.util.Arrays.asList(
                    "usestoryteller.com",   // the field-proven x42 (cricinfo's related-stories widget)
                    "zergnet.com",          // native-ad/content-rec network (EasyList covers only the loader path)
                    "plista.com",           // content-rec network (EasyList covers only two paths)
                    "nativo.com", "nativo.net",  // native-ad network (0 coverage in every Fast list)
                    "engageya.com"));       // content-rec widget network (EasyList covers only the loader)

    public static boolean isAdNetworkHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String base = Fx.baseDomain(host);
        return !base.isEmpty() && ADNET_HOSTS.contains(base);
    }
```

(the full evidence-checked comment — every member's coverage gap named
against the live lists fetched 2026-12-25 — rides the source at
FilterEngine's adnet section.)

### T2 — THE ENGINE LEG (blocked's last resort, after every allow)

```java
        // v1.4.37-beta76 (T2) — THE AD-NETWORK SET's engine leg (the
        // last-resort block, placed AFTER every allow — the conservative
        // order the b64 site-break lesson demands: the per-site custom
        // rules, the engine's own allow bucket and the AhoCorasick allow
        // hits ALL still beat this set). The interceptor's own consult
        // gate (the BrowserActivity site, non-main-frame only — it can see
        // isForMainFrame, this engine view cannot) carries the primary
        // block incl. the ad IFRAME documents; this leg keeps the
        // engine's own answer coherent for every other caller.
        if (isAdNetworkHost(reqHost)) return true;
        return matchBucket(block, u, reqHost, pageHost, type, third);
```

### T2 — THE CONSULT GATE (the interceptor's own block, before the DOCUMENT law)

```java
                // v1.4.37-beta76 (T2) — THE AD-NETWORK COVERAGE (the perf
                // lever the beta75 field log named: cricinfo's
                // usestoryteller.com x42 ALLOWED requests held the tail —
                // the ad-network class Via's fuller filter set blocks and
                // the Fast preset's lists miss at host-root; the curated
                // set is FilterEngine.ADNET_HOSTS, evidence-checked against
                // the live lists 2026-12-25). NON-MAIN-FRAME only — the
                // DOCUMENT law holds (a navigation TO an ad host is the
                // user's own, never blocked here; the ad IFRAME documents
                // and every subresource on these hosts DO get the poison —
                // the beta23 failed-request law: the resource FAILS
                // instantly, ERR_CONTENT_DECODING_FAILED, and the load
                // event does not WAIT on it — THE HANGING-RESOURCE FIX for
                // the known networks). The escapes above stay whole:
                // adblock off / per-site noAds / site disabled all pass
                // before this gate. THE CONTENT-CDN LAW: the set never
                // contains the page's own CDNs (alicdn/githubassets/
                // hscicdn) — the site-break probe gates the coverage.
                FilterEngine.Type adnetType = inferType(request);
                if (!request.isForMainFrame()
                        && com.bolt.browser.adblock.FilterEngine
                                .isAdNetworkHost(reqHost)) {
                    noteNetTally(view, true, Fx.baseDomain(u.getHost()), false);
                    com.bolt.browser.util.DevLog.net(url, adnetType.name(), "block");
                    com.bolt.browser.util.VoltStats.noteBlocked(BrowserActivity.this);
                    notePageBlock(reqHost, adnetType, "");
                    return FilterEngine.blockedResponse();
                }
```

### T3 — THE BOLTWEB ARRIVAL STAMPS (BoltWeb.kt)

```kotlin
    // ------------------------------------------------------------ v1.4.37-beta76 (T3)
    // THE WEBVIEW INPUT PROBE (the brain's beta76 brief: the center-tap
    // drop needed the WebView-level arrival witness — the page-side
    // pointerup counter alone cannot tell a dispatch drop from a synth
    // miss). The DOWN/UP arrival stamps: monotonic counters stamped in
    // onTouchEvent BEFORE the super call (observation only — the delivery
    // is never altered, the super's own answer returns untouched; a view
    // whose onTouchEvent runs AT ALL has received the input, whatever it
    // does next). The touch-drop diagnostic reads the DOWN counter around
    // a tap (the baseline before the child delivery at the DOWN-note, the
    // re-read at the ~800 ms check): advanced = the input ARRIVED at the
    // WebView (arrived=1); unchanged = it never did (the dispatch-drop
    // class). The UP counter rides beside it (the release witness — a
    // future round's read).

    @JvmField var inputDownSeq = 0L
    @JvmField var inputUpSeq = 0L

    override fun onTouchEvent(event: android.view.MotionEvent): Boolean {
        try {
            val a = event.actionMasked
            if (a == android.view.MotionEvent.ACTION_DOWN) inputDownSeq++
            else if (a == android.view.MotionEvent.ACTION_UP) inputUpSeq++
        } catch (_: Throwable) {}
        return super.onTouchEvent(event)
    }
```

### T3 — THE BASELINE STAMP (touchDropNoteDown, after the tdropX line)

```java
            // v1.4.37-beta76 (T3) — THE INPUT PROBE's own baseline: the
            // BoltWeb DOWN counter read BEFORE the child's delivery (the
            // activity dispatch precedes the view's onTouchEvent — the
            // ~800 ms check re-reads and compares: advanced = the input
            // ARRIVED at the WebView; unchanged = the dispatch drop).
            if (at.web instanceof BoltWeb) {
                try { tdropArr0 = ((BoltWeb) at.web).inputDownSeq; }
                catch (Throwable ignored) {}
            } else tdropArr0 = -1L;
```

### T3 — THE PINCH-OFFSET MAPPING REFINED (the DOWN read's head)

```java
            // v1.4.37-beta76 (T3) — THE PINCH-OFFSET MAPPING REFINED: the
            // CSS point now derives IN-PAGE against the visual viewport
            // (clientX = visualViewport.offsetLeft + viewX / scale — the
            // zoom-panned tap lands on the TRUE target; the old view-px/
            // scale approximation drifted on any pinched page and could
            // hit-test the wrong element — a false hit=0 or a wrong
            // __boltTD anchor for the repair). Unpinched the two mappings
            // are IDENTICAL (offsetLeft=0, scale=1 — zero regression); the
            // Java scale stays the fallback for pages without
            // visualViewport.
            float vx = rx - loc[0], vy = ry - loc[1];
            float sc = 1f;
            try { sc = dw.getScale(); } catch (Throwable ignored) {}
            if (sc <= 0.01f) sc = 1f;
            dw.evaluateJavascript(
                    "(function(){try{var vx=" + vx + ",vy=" + vy + ",sc=" + sc + ";"
                    + "var vv=window.visualViewport;"
                    + "var cx=vv?vv.offsetLeft+vx/vv.scale:vx/sc;"
                    + "var cy=vv?vv.offsetTop+vy/vv.scale:vy/sc;"
                    + "var el=document.elementFromPoint(cx,cy);"
```

(the JS body from elementFromPoint onward — the closest() family +
window.__boltTD + the counters return — is byte-identical to beta75's.)

### T3 — THE ARRIVED BIT + THE COMPANION LINE (touchDropCheck)

```java
                    // THE DROPPED TAP
                    tdropFiredAt = android.os.SystemClock.uptimeMillis();
                    int ponBit = (ponN > tdropPon0) ? 1 : 0;
                    // v1.4.37-beta76 (T3) — THE INPUT ARRIVAL BIT: the
                    // BoltWeb DOWN counter advanced past the DOWN-note's
                    // baseline = the input REACHED the WebView (arrived=1);
                    // unchanged = it never did (arrived=0 — the dispatch
                    // drop: the activity/parent consumed it, distinct from
                    // the page-synth drop: arrived=1 + pon=1 + no click —
                    // the 2x2 names the class the next field log reads).
                    long arr1 = -1L;
                    try { if (w instanceof BoltWeb) arr1 = ((BoltWeb) w).inputDownSeq; }
                    catch (Throwable ignored) {}
                    int arrivedBit = (tdropArr0 >= 0L && arr1 > tdropArr0) ? 1 : 0;
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch drop host=" + tdropHost
                            + " kb=" + tdropKb
                            + " load=" + tdropPhase
                            + " renderer=" + tdropRenderer
                            + " clickable=1"
                            + " fling=" + tdropFling
                            + " pon=" + ponBit
                            + " arrived=" + arrivedBit
                            + " downToClick=-1");
                    // v1.4.37-beta76 (T3) — the named companion line (the
                    // brief's own shape, firing only on the drop class —
                    // the line-diet law holds): 'touch input arrived=<0|1>
                    // pon=<0|1> host=<base>' — dispatch-drop (arrived=0)
                    // vs page-synth-drop (arrived=1, no click) is the read
                    // the owner's own log names.
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch input arrived=" + arrivedBit
                            + " pon=" + ponBit
                            + " host=" + tdropHost);
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta76.py — RED exit-1-by-design on the
pristine beta75 worktree (the tag v1.4.37-beta75 = b0de4af1 via
`git worktree add`): **13 failures** — no 'ux loadslow' line, no
ad-network set (usestoryteller passes), no WebView input probe (no
arrival stamps, the old view-px/scale pinch approximation), the
version pins 222/beta75, the wiring absent. The transcript rides
scripts/v1437b35/red_instant_load_probe.txt (the tail: the extraction
failures + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins + THE ADNET CLASSIFIER
TRUTH TABLE (the genuine ad/content-rec networks match at host-root;
the content CDNs — alicdn/githubassets/hscicdn — NEVER match; the
unrelated storyteller.com — not usestoryteller — does NOT match) + THE
CONSULT-POLICY SIM over the owner's own cricinfo numbers (the beta75
world: the x42 pass; the beta76 world: usestoryteller x42->0 ALLOWED /
42 blocked; hscicdn x12 untouched BOTH eras — the site-break guard; the
main-frame navigation passes — the DOCUMENT law) + THE LOADSLOW SIM
(node, the REAL assembled resource-timing JS over a mock performance:
the 20432 ms hanger FIRST in the duration-sorted top-3; the Java compose
mirrored with the base-domain derivation; the fast page reads
hanging=none) + THE GRACE TRUTH TABLE (inside/at/past the 6 s window;
finished/not-usable never open it) + THE INPUT-ARRIVAL 2x2 (the four
classes: dispatch-drop / mid-view death / page-synth-drop /
tap-hold-synth-delay) + THE PINCH-MAPPING SIM (node, the REAL
assembled DOWN-read JS over a mock pinched viewport: the client point
lands at (125,70) under the pan where the old approximation read
(25,20) — the wrong-element class; unpinched the two mappings are
IDENTICAL — the zero-regression guard) + node --check on BOTH
assembled JS payloads (the standing beta48 syntax law).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE HEAD-TO-HEAD + THE LOADSLOW READ (field ask #1): on Dhakatribune
  — 'ux loadslow host=dhakatribune.com slowest=<base> <ms> top=<...>
  hanging=<base> <ms>|none' rides every finish now. If the 20 s hanger
  is in the adnet set's class, T2 already killed it at consult (the
  finish delta rides 'ux phases paintToFinish' — the win); if it is NOT
  in the set, the loadslow line NAMES it (slowest=/hanging= carries the
  host + its true ms) — the next round's field log decides the set's
  additions (the data-gated law). The finish itself is the read.
- THE CRICINFO COUNT (field ask #2): usestoryteller x42 -> 0 — the
  'net tally blocked=' count absorbs all 42 (was allowed=), the 'ux
  tail'/'ux loadslow' top= lines read
  usestoryteller.com:sub:blocked x42 (was x42 ALLOWED), and the
  related-stories widget dies (the main content works — the site-break
  guard's own claim, tested by the probe's policy sim: hscicdn x12
  untouched).
- THE CENTER-TAP READ (field ask #3): on a missed center tap — 'touch
  drop ... pon=0 arrived=<0|1> downToClick=-1' + the companion
  'touch input arrived=<0|1> pon=<0|1> host=<base>'. arrived=0+pon=0 =
  the dispatch drop (the input never reached the WebView — the
  activity/parent class); arrived=1+pon=0 = the mid-view death;
  arrived=1+pon=1+no click = the page-synth class (the beta74 repair's
  territory). NO blind touch fix rode this round — the witness lines
  name the class; the fix rides beta77 from this data.
- The frozen set reads unchanged: 'dark e2 host= engine=algdark' per
  nav, the load-bar lines (ONE bar per tap — the beta75 consolidation),
  the 'ux tail' breakdown, 'adprobe blocked=2/2', fpsAvg>=55, the
  preconnect lines ('spec preconnect serp/hit').

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE HONEST PROXY (the round's central disagreement with the
   brief's letter, named with evidence)**: the brief asked for "a
   bounded map reqId->startMs; the response completion stamps the end"
   on the IO-thread consult. The evidence says the completion of an
   ALLOWED request is NOT visible to Java (no per-request callback
   exists for null-returning shouldInterceptRequest consults — the
   beta74 handback's own finding; the WebView API surface has no
   in-flight cancellation either) — a start-only map can never compute
   the ALLOWED request's duration, and the ALLOWED class is exactly the
   Dhakatribune hang. The honest measure shipped instead: the page's
   OWN PerformanceResourceTiming at finish (REAL durations, cross-origin
   included — duration is exposed without Timing-Allow-Origin) + the
   ring's consult times for the top= groups. The brief's LINE SHAPE
   ('ux loadslow ... slowest= top= hanging=') ships verbatim; only the
   data source is the honest one.
2. **THE GRACE'S HONEST LIMIT (the brief's "re-check pending known-ad
   requests and block so the load event fires" cannot mean in-flight
   kills)**: an in-flight renderer fetch cannot be failed from Java
   (verified — stopLoading is the only whole-page lever and the brief
   itself forbids it, the b65 lesson). The shipped grace: after
   usable+6 s, still loading, KNOWN-AD consults get the block (the ad
   tail cannot EXTEND the load window). The dormant-analysis finding,
   on the record: after T2's ALWAYS-ON consult gate, the grace's
   adnet-set classifier has no residual yield (the gate answers these
   hosts at ANY time) — the grace ships as the bounded candidate shape
   the next round's loadslow data widens; the loadslow line + T2 are
   the working legs. The line 'ux grace block host=' is dormant by
   design and named so in the code.
3. **THE AD-NETWORK SET is EVIDENCE-CHECKED, not imported**: the
   "full EasyPrivacy" option was rejected — Fast deliberately does not
   carry it (the lean-engine law; adding ~58 K rules to Fast would
   betray the beta66 rebalance). The curated 6-host set was verified
   member-by-member against the Fast preset's OWN live list sources
   (fetched 2026-12-25): each member is host-root-MISSED by EasyList +
   agmobile + agurltrack (the exact gap class); mgid/revcontent/taboola/
   outbrain were EXCLUDED (full host-root coverage already exists under
   Fast — verified). The content-CDN law holds by construction
   (alicdn/githubassets/hscicdn never enter; the probe's classifier
   truth table pins it).
4. **The loadslow's emit is ASYNC (the JS callback, ~ms after the
   finish)**: the gen guard kills the line on a fast nav-away; a page
   whose JS is gone skips it honestly. The once-per-doc law rides the
   same perfNavGen block the 'perf nav' line rides.
5. **The loop's catches (the paper trail)**:
   (a) THE PYTHON-ESCAPE COLLAPSE CORPSE (the beta75 heredoc-mangling
       class, THIRD occurrence): the exact-anchor edit script's
       triple-quoted Python strings collapsed the doubled backslashes
       in transit (\\| -> \| and \\. -> \. in the landed Java — illegal
       escapes that broke the Java parse and cascaded into the Kotlin
       cross-resolution errors) + one replace-quote mangling. Caught by
       the compile + the probe; repaired with the Edit tool (the
       reliable path for escaped text — the standing lesson). The
       script's own docstring carries the dated note.
   (b) THE f0[1]-vs-f0[0] HOST-INDEX BUG (the probe's compose sim
       caught it — the resource-timing output is host|type|ms and the
       Java parse read the type as the host): fixed in BOTH the Java
       and the probe's mirrored compose; the sim-vs-code mirroring is
       exactly what the probe is for.
   (c) The probe's own first-GREEN was FALSE twice: the www-strip
       expectation (the JS DOES strip www from hostnames — the expected
       string didn't) + the extraction's JAVA-UNESCAPE law (the
       assembled-JS joiner must unescape the doubled backslashes — the
       pieces are Java string-literal SOURCE bytes; the beta75 probe's
       expectations had silently adapted to the UN-unescaped form; this
       round's string_literals() now unescapes, so the assembled JS is
       the RUNTIME payload).
   (d) THE v1495 CALL-SITE COUNT re-point (the ladder's own catch,
       fixed in-round with the dated note): the adnet consult gate +
       the grace's noted-host line added two Fx.baseDomain(u.getHost())
       sites — the pin 6 -> 8 with the note at the rung.
   (e) The gate's own pin-byte mismatches (four pins crossed
       comment line-wrap boundaries — the pins re-anchored on the
       contiguous phrases; the code was already correct).
   (f) The local-main corpse at the tag stage (the recycle set paid
       again): the single-branch clone has NO local main, so the tag
       stage's `git push main` died mid-release (the beta75 round's own
       named corpse) — fetched main at the owner's 3db4439, the
       stage-stamp resume re-ran the tag leg -> the release completed +
       exit 0. The standing candidate for the diagnostics round: the
       release pre-flight could verify the local main ref exists (or
       push main conditionally) so a recycled sandbox resumes without
       a manual fetch.
   (g) The android-all jar re-fetch: the fresh sandbox's aliyun central
       mirror served the instrumented jar (151,142,227 B) directly into
       the machine-local layout — no PolarFS restore needed this round.
   (h) THE MULTIEDIT PARTIAL-APPLY CORPSE (the tool-behavior class):
       two MultiEdit batches reported "no replacement performed" while
       the FIRST edit of the batch HAD landed (the atomicity claim
       notwithstanding) — the state was verified after each failure and
       the remaining edits applied singly. The lesson: verify the file
       state after EVERY reported edit failure; never trust the
       reported atomicity.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta77 (the brain's call, the field read decides): the center-tap FIX
  from the input-probe data (the arrived=/pon= 2x2 names the class —
  the dispatch-drop class dies at its own site, the synth class rides
  the beta74 repair's extension); the hanging-resource fix FROM THE
  LOADSLOW DATA (the named hangers that the adnet set missed — the
  set's additions, never blind); THE BATCH-SELECTION UX (the owner's
  standing ask); the element picker; the diagnostics round (the
  local-main pre-flight candidate (6f) + the version-stamp +
  the sweep-docstring chain + the chain-debt doubles + the dual-python
  deps + the /latest-retry candidate).
- THE E2-era watch items (carried): the wrong-verdict heal on a fresh
  host; the beta74 repair's double-click residue class.
- The preconnect deltas: the beta75 hit-line data (hit vs non-hit
  tap->commit) rides the next field log — the win claim still needs
  the log's own proof.
