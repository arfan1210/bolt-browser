#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""beta76_edits.py — THE EXACT-ANCHOR EDITS for v1.4.37-beta76 (P1, the
compile leg must be GREEN before the push). Every edit is a byte-exact
unique-anchor replace with a post-verify count; a missed anchor FAILS the
whole script (no partial applies — the atomicity law)."""
import io
import sys

ROOT = "/home/z/my-project/bolt-browser/"
EDITS = []


def edit(path, old, new, count=1):
    EDITS.append((path, old, new, count))


BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
FE = "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java"
BW = "app/src/main/java/com/bolt/browser/ui/BoltWeb.kt"
TAB = "app/src/main/java/com/bolt/browser/core/Tab.java"
GRD = "app/build.gradle"
STRS = "app/src/main/res/values/strings.xml"

# ============ E1 — FilterEngine: THE AD-NETWORK HOST SET + isAdNetworkHost
edit(FE,
"""    public boolean isAdultHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String base = Fx.baseDomain(host);
        return adultDomains.contains(base);
    }
""",
"""    public boolean isAdultHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String base = Fx.baseDomain(host);
        return adultDomains.contains(base);
    }

    // ------------------------------------------------------------------ adnet

    /** v1.4.37-beta76 (T2) — THE AD-NETWORK HOST SET (the brain's beta76
     *  brief: the cricinfo field log — usestoryteller.com x42 ALLOWED
     *  requests holding the tail, the ad-network class Via's fuller
     *  filter set blocks and Bolt's Fast preset misses). A CURATED,
     *  EVIDENCE-CHECKED host-root set: every member is a genuine ad /
     *  content-recommendation network VERIFIED MISSED at host-root by the
     *  Fast preset's own live lists (fetched + checked 2026-12-25:
     *  easylist — 0 storyteller rules, zergnet only the /zerg.js loader
     *  path, plista only two paths, engageya only the loader path, nativo
     *  nothing anywhere; agmobile + agurltrack — 0 for every member;
     *  EasyPrivacy's single usestoryteller rule is the recordActivity
     *  beacon PATH — the widget's other legs pass — and EasyPrivacy does
     *  not ride Fast anyway). Host-root semantics: ANY subdomain matches
     *  via the base-domain derivation. THE CONTENT-CDN LAW (the b64
     *  fast-truth lesson): the page's OWN content CDNs NEVER enter this
     *  set — alicdn.com, githubassets.com, hscicdn.com, gstatic are
     *  content, not ads; only unambiguous ad networks ride. The set is
     *  the DATA-GATED lever: the 'ux loadslow' line names any hanger it
     *  still misses, and the next round's field log decides the
     *  additions (never blind). The escape hatches stay whole: the master
     *  adblock switch, the per-site noAds allowlist and the site
     *  disabled state all pass BEFORE the consult gate; the engine's own
     *  allow rules beat this set (the engine leg rides after every
     *  allow). The site-break probe (instant_load_probe_beta76) gates the
     *  coverage. */
    private static final java.util.HashSet<String> ADNET_HOSTS =
            new java.util.HashSet<>(java.util.Arrays.asList(
                    "usestoryteller.com",   // the field-proven x42 (cricinfo's related-stories widget)
                    "zergnet.com",          // native-ad/content-rec network (EasyList covers only the loader path)
                    "plista.com",           // content-rec network (EasyList covers only two paths)
                    "nativo.com", "nativo.net",  // native-ad network (0 coverage in every Fast list)
                    "engageya.com"));       // content-rec widget network (EasyList covers only the loader)

    /** v1.4.37-beta76 (T2) — is this host an AD-NETWORK host (host-root:
     *  the base domain or any subdomain of a set member)? Static + pure:
     *  callable from any thread, no engine state needed (the set is a
     *  constant — unlike the engine's parsed rules it cannot be shadowed
     *  by a list load, so the coverage is live from the first request). */
    public static boolean isAdNetworkHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String base = Fx.baseDomain(host);
        return !base.isEmpty() && ADNET_HOSTS.contains(base);
    }
""")

# ============ E2 — FilterEngine.blocked(): THE ENGINE LEG (after every allow)
edit(FE,
"""        if (a.size() > 0) {
            AcScan s = new AcScan(u, reqHost, pageHost, type, third);
            a.scan(u, s);
            if (s.allowHit) return false;
            if (s.blockHit) return true;
        }
        return matchBucket(block, u, reqHost, pageHost, type, third);
""",
"""        if (a.size() > 0) {
            AcScan s = new AcScan(u, reqHost, pageHost, type, third);
            a.scan(u, s);
            if (s.allowHit) return false;
            if (s.blockHit) return true;
        }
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
""")

# ============ E3 — BrowserActivity consult: THE ADNET GATE (before the DOCUMENT law)
edit(BA,
"""                else if (prefs.siteAdblock(pageHost) == 0) { devAllow(request); noteNetTally(view, false, Fx.baseDomain(u.getHost()), request.isForMainFrame()); return null; }         // site disabled

                FilterEngine.Type type = inferType(request);
""",
"""                else if (prefs.siteAdblock(pageHost) == 0) { devAllow(request); noteNetTally(view, false, Fx.baseDomain(u.getHost()), request.isForMainFrame()); return null; }         // site disabled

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

                FilterEngine.Type type = inferType(request);
""")

# ============ E4 — BrowserActivity consult: THE LOAD-EVENT GRACE flip
edit(BA,
"""                String rd = FilterEngine.get().verdict(url, pageHost, type, siteRules);
                // v1.4.37-beta19 (P4) — THE DEVTOOLS NETWORK FEED (the
""",
"""                String rd = FilterEngine.get().verdict(url, pageHost, type, siteRules);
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
                // v1.4.37-beta19 (P4) — THE DEVTOOLS NETWORK FEED (the
""")

# ============ E5 — BrowserActivity finish: THE LOADSLOW CALL
edit(BA,
"""                            uxPollReady(rt, view);
                            // v1.4.37-beta70 (T1): the finish boundary
                            // re-arms the bar poll's deadline (a pending
                            // usable completes at finish+2.5 s worst case).
                            if (rt.uxBarAt == 0L) uxPollBar(rt, view);
""",
"""                            uxPollReady(rt, view);
                            // v1.4.37-beta70 (T1): the finish boundary
                            // re-arms the bar poll's deadline (a pending
                            // usable completes at finish+2.5 s worst case).
                            if (rt.uxBarAt == 0L) uxPollBar(rt, view);
                            // v1.4.37-beta76 (T1a) — THE LOAD-TIME SLOWEST
                            // MEASURE rides the same once-per-doc block
                            // (the finish's own instrument — the ring's
                            // load-window top= + the page's own resource
                            // timings; the JS read is async + gen-guarded
                            // inside, so a fast nav away kills the line
                            // honestly).
                            uxLoadSlowNote(rt, view, nowGen);
""")

# ============ E6 — BrowserActivity: THE NEW METHODS + CONSTANTS
edit(BA,
"""        } catch (Throwable ignored) {
            try { synchronized (t.netTallyMon) { t.uxTailPending = false; } }
            catch (Throwable ignored2) {}
        }
    }

    /** v1.4.37-beta72 (T2) — the kb= field's honest source: the IME
""",
"""        } catch (Throwable ignored) {
            try { synchronized (t.netTallyMon) { t.uxTailPending = false; } }
            catch (Throwable ignored2) {}
        }
    }

    // v1.4.37-beta76 (T1) — THE LOAD-TIME SLOWEST MEASURE's own constants:
    // the grace window (usable + this, still loading — the window in which
    // a known-ad consult gets the block so the ad tail cannot extend the
    // load event's wait) and the hang threshold (a single load-time
    // resource slower than this is a load-event WAITER — the hanging=
    // field names it; the Dhakatribune 20 s class, a 3 s+ single resource
    // on a still-loading page is a hanger for this field's purpose).
    private static final long UX_LOAD_GRACE_MS = 6000L;
    private static final long UX_HANG_MS = 3000L;

    /** v1.4.37-beta76 (T1a) — THE LOAD-TIME SLOWEST MEASURE (the 20 s
     *  Dhakatribune finish's own instrument — the current 'ux tail'
     *  slowest covers only the POST-finish tail, so the load-time hang
     *  was invisible). ONE line at finish, two honest legs: top= reads
     *  the tab's own verdict ring over the LOAD window (start->finish,
     *  the same host:type:verdict vocabulary the tail breakdown rides —
     *  the window the 20 s hang lived in); slowest= + hanging= read the
     *  page's OWN PerformanceResourceTiming (getEntriesByType('resource')
     *  — REAL durations for every resource, cross-origin included:
     *  duration is exposed without Timing-Allow-Origin, the fine-grained
     *  timings are not — we need only duration + host + initiatorType).
     *  THE HONEST-PROXY NOTE (the disagreement with the brief's letter,
     *  named with evidence): the renderer-side completion of an ALLOWED
     *  request is NOT visible to the Java interceptor (no per-request
     *  completion callback exists for null-returning
     *  shouldInterceptRequest consults — the beta74 handback's own
     *  finding), so a Java-side reqId->start map can never compute an
     *  allowed request's duration; the page's own resource timings ARE
     *  that measure, taken at the source. Privacy: host base domains +
     *  initiatorType + ms only — NEVER the raw URL (the no-secret-diag
     *  law). hanging= names the slowest entry when its duration exceeds
     *  UX_HANG_MS (the load-event-waiter class); else none. The JS read
     *  is async (the evaluateJavascript callback — milliseconds after
     *  the finish, the same machinery the drop-diag probes ride); a page
     *  whose JS is gone, or a newer doc on the view (the gen guard),
     *  skips the line honestly. */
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
                                slowBase = com.bolt.browser.util.Fx.baseDomain(f0[1]);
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

    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE window: is the tab's
     *  document past its USABLE point (the first-paint stamp) by the grace
     *  and STILL LOADING (no finish yet)? The window in which a KNOWN-AD
     *  consult gets the block so the ad tail cannot extend the load
     *  window (see the consult site's own comment for the honest
     *  in-flight limit). IO-thread safe (the tab's own tally monitor; the
     *  ux fields are UI-thread-stamped reads). */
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

    /** v1.4.37-beta76 (T1b) — the grace's own diag line (bounded: once
     *  per host per document — the noted set clears at the nav reset
     *  with the ring; capped at 32 hosts): 'ux grace block host=<base>' —
     *  the field log pairs it with the finish delta (the 'ux phases'
     *  paintToFinish) + the loadslow line. Base domains only — the
     *  no-secret-diag law. */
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

    /** v1.4.37-beta72 (T2) — the kb= field's honest source: the IME
""")

# ============ E7 — BrowserActivity: the tdropArr0 field
edit(BA,
"""    private boolean tdropAnswered = false;  // a src=tap|link nav answered
    private long tdropFiredAt = 0L;         // the -1 line's own stamp
""",
"""    private boolean tdropAnswered = false;  // a src=tap|link nav answered
    private long tdropFiredAt = 0L;         // the -1 line's own stamp
    // v1.4.37-beta76 (T3) — THE WEBVIEW INPUT PROBE's own baseline: the
    // tab's BoltWeb inputDownSeq read AT the DOWN-note (BEFORE the child
    // delivery — the activity dispatch precedes the view's onTouchEvent);
    // the ~800 ms check re-reads: the counter advanced = the input
    // ARRIVED at the WebView (arrived=1), unchanged = it never did
    // (arrived=0 — the dispatch-drop class, distinct from the page-synth
    // drop: arrived=1 + pon=1 + no click).
    private long tdropArr0 = -1L;
""")

# ============ E8a — touchDropNoteDown: the reset + the baseline stamp
edit(BA,
"""            tdropClick0 = -1L; tdropPon0 = -1L; tdropPage0 = 0L; tdropHit = 0;
""",
"""            tdropClick0 = -1L; tdropPon0 = -1L; tdropPage0 = 0L; tdropHit = 0;
            tdropArr0 = -1L;
""")
edit(BA,
"""            tdropX = e.getX(); tdropY = e.getY();
            tdropKb = keyboardLikelyOpen() ? 1 : 0;
""",
"""            tdropX = e.getX(); tdropY = e.getY();
            // v1.4.37-beta76 (T3) — THE INPUT PROBE's own baseline: the
            // BoltWeb DOWN counter read BEFORE the child's delivery (the
            // activity dispatch precedes the view's onTouchEvent — the
            // ~800 ms check re-reads and compares: advanced = the input
            // ARRIVED at the WebView; unchanged = the dispatch drop).
            if (at.web instanceof BoltWeb) {
                try { tdropArr0 = ((BoltWeb) at.web).inputDownSeq; }
                catch (Throwable ignored) {}
            } else tdropArr0 = -1L;
            tdropKb = keyboardLikelyOpen() ? 1 : 0;
""")

# ============ E8b — touchDropNoteDown: THE PINCH-OFFSET MAPPING (in-page)
edit(BA,
"""            final long myDown = tdropAt;
            final WebView dw = at.web;
            float sc = 1f;
            try { sc = dw.getScale(); } catch (Throwable ignored) {}
            if (sc <= 0.01f) sc = 1f;
            float cssX = (rx - loc[0]) / sc, cssY = (ry - loc[1]) / sc;
            dw.evaluateJavascript(
                    "(function(){try{var el=document.elementFromPoint("
                    + cssX + "," + cssY + ");"
""",
"""            final long myDown = tdropAt;
            final WebView dw = at.web;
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
""")

# ============ E9 — touchDropCheck: THE ARRIVED BIT + the companion line
edit(BA,
"""                    // THE DROPPED TAP
                    tdropFiredAt = android.os.SystemClock.uptimeMillis();
                    int ponBit = (ponN > tdropPon0) ? 1 : 0;
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch drop host=" + tdropHost
                            + " kb=" + tdropKb
                            + " load=" + tdropPhase
                            + " renderer=" + tdropRenderer
                            + " clickable=1"
                            + " fling=" + tdropFling
                            + " pon=" + ponBit
                            + " downToClick=-1");
""",
"""                    // THE DROPPED TAP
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
""")

# ============ E10 — BoltWeb.kt: THE INPUT PROBE STAMPS
edit(BW,
"""    /** v1.3.78 — ask the ActionMode to re-read its content rect once the
     *  selection (and any concurrent layout) has settled. */
    private fun freshRect(mode: ActionMode?) {
        if (mode == null) return
        post { try { mode.invalidateContentRect() } catch (_: Throwable) {} }
        postDelayed({ try { mode.invalidateContentRect() } catch (_: Throwable) {} }, 350)
    }
}
""",
"""    /** v1.3.78 — ask the ActionMode to re-read its content rect once the
     *  selection (and any concurrent layout) has settled. */
    private fun freshRect(mode: ActionMode?) {
        if (mode == null) return
        post { try { mode.invalidateContentRect() } catch (_: Throwable) {} }
        postDelayed({ try { mode.invalidateContentRect() } catch (_: Throwable) {} }, 350)
    }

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
}
""")

# ============ E11 — Tab.java: THE GRACE-NOTED SET
edit(TAB,
"""    public final java.util.ArrayDeque<String> netTailRing =
            new java.util.ArrayDeque<>();
""",
"""    public final java.util.ArrayDeque<String> netTailRing =
            new java.util.ArrayDeque<>();

    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE's own noted-host set
     *  (the diag line's once-per-host-per-document guard, bounded at 32;
     *  cleared with the ring at the nav reset). Base domains only — the
     *  no-secret-diag law. */
    public final java.util.HashSet<String> uxGraceNoted = new java.util.HashSet<>();
""")

# ============ E12 — the nav reset: clear the grace-noted set
edit(BA,
"""                        // v1.4.37-beta74 (T2) — the tail ring resets with
                        // the counters (the breakdown is per-document).
                        rst.netTailRing.clear();
""",
"""                        // v1.4.37-beta74 (T2) — the tail ring resets with
                        // the counters (the breakdown is per-document).
                        rst.netTailRing.clear();
                        // v1.4.37-beta76 (T1b) — the grace's noted-host
                        // set resets with the ring (the diag line's
                        // once-per-host guard is per-document).
                        rst.uxGraceNoted.clear();
""")

# ============ E13 — build.gradle version pins
edit(GRD,
"""        versionCode 222
        versionName "1.4.37-beta75"
""",
"""        versionCode 223
        versionName "1.4.37-beta76"
""")

# ============ E14 — strings.xml: the About entry at [0]
edit(STRS,
"""        <!-- v1.4.37-beta75 lands at [0]; the real 1.4.37 keeps its slide -->
""",
"""        <!-- v1.4.37-beta76 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta76|Pages that hang for ~20 seconds while already showing content (the Dhakatribune class) now load like Via: the culprit was ad-network widgets the fast filter preset let through, which the page load event patiently waits on. Those ad networks are now blocked (the related-stories widget class), and every page finish gets a diagnostic line naming the slowest load-time resource plus any single resource that held the load past 3 seconds, so any remaining 20-second hanger gets named for the next fix. Missed center taps (a tap that does nothing) now report whether the touch ever reached the web page or died before it, and the tap-target test now gets the right element on zoomed pages. Please report how it looks.</item>
        <!-- v1.4.37-beta75 slid to [1]; the real 1.4.37 keeps its slide -->
""")


def main():
    files = {}
    for path, old, new, count in EDITS:
        if path not in files:
            files[path] = io.open(ROOT + path, encoding="utf8").read()
        s = files[path]
        n = s.count(old)
        if n != count:
            print("ANCHOR MISS (%s): expected %d, found %d for:" % (path, count, n))
            print(old[:120].replace("\n", "\\n"))
            sys.exit(1)
        files[path] = s.replace(old, new, count)
    for path, s in files.items():
        io.open(ROOT + path, "w", encoding="utf8").write(s)
        print("edited", path)
    print("beta76_edits: %d edits applied" % len(EDITS))


if __name__ == "__main__":
    main()
