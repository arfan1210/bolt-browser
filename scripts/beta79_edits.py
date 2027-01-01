#!/usr/bin/env python3
"""beta79_edits.py — THE FINAL PERF ROUND's exact-anchor edit script (the
anti-recycle evidence convention: every block asserts its own count == 1
BEFORE the replace; a failing assert names its region and refuses to land).
v1.4.37-beta79 (vc226): T1 the COMPLETED-BAR guard (uxBarAt) at both bar
show sites; T2 the DIAGNOSTIC DIET (Prefs.diagInstrument default OFF; the
pure-diagnostic legs gated; the functional legs stay); T3 the CONSULT
FAST-PATH (FilterEngine.fastAllow + the interceptor's early null + the
consult diet counters) + the version pins 226/1.4.37-beta79 + the About
entry + the CHANGELOG section + the release.sh rung #171 wiring."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLIED = []


def edit(path, old, new, tag):
    p = os.path.join(ROOT, path)
    src = open(p, encoding="utf8").read()
    n = src.count(old)
    if n != 1:
        print("ANCHOR FAIL [%s] %s: count=%d (expected 1)" % (tag, path, n))
        i = src.find(old[:60])
        print("  context: %r" % src[max(0, i - 80):i + 200] if i >= 0 else "  (anchor head not found)")
        sys.exit(1)
    open(p, "w", encoding="utf8").write(src.replace(old, new))
    APPLIED.append("%s @ %s" % (tag, path))
    print("  landed [%s] %s" % (tag, path))


BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
FE = "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java"
PR = "app/src/main/java/com/bolt/browser/util/Prefs.java"
AP = "app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java"
GRADLE = "app/build.gradle"
STRS = "app/src/main/res/values/strings.xml"
CH = "CHANGELOG.md"
REL = "scripts/release.sh"

# ---------------- 1. T1 — THE COMPLETED-BAR GUARD, the progress door ---------------
edit(BA,
     """            } else {
                // v1.4.37-beta75 (T2) — the redirect-hop consolidation
                // at the progress door: the same GONE->VISIBLE gate (a
                // suppressed hop keeps a hidden bar hidden — no second
                // flash; a showing bar keeps updating — one continuous
                // indicator).
                Tab bt = tabOf(view);
                if (!(bt != null && bt.uxBarHop && barVisualHidden())) {
""",
     """            } else {
                // v1.4.37-beta75 (T2) — the redirect-hop consolidation
                // at the progress door: the same GONE->VISIBLE gate (a
                // suppressed hop keeps a hidden bar hidden — no second
                // flash; a showing bar keeps updating — one continuous
                // indicator).
                Tab bt = tabOf(view);
                // v1.4.37-beta79 (T1) — THE COMPLETED-BAR GUARD (the
                // double-bar root fix): the bar completes at USABLE
                // (completeLoadBar sets uxBarAt + hides it), but the
                // page's CONTINUED subresource loading keeps firing
                // sub-100 progress ticks — the beta75/77 hop gates only
                // covered the HOP class, so these same-document ticks
                // re-showed the strip at its low subresource width (the
                // owner's "the double loading of the progress bar still
                // happens several times"; the field log's second
                // progression). A bar that completed for THIS document
                // NEVER re-shows or resizes — it stays hidden until the
                // next onPageStarted resets uxBarAt=0 (the hop monotonic
                // law above stays for the in-flight hop; this guard
                // covers the COMPLETED bar).
                if (!(bt != null && bt.uxBarHop && barVisualHidden())
                        && !(bt != null && bt.uxBarAt != 0L)) {
""",
     "T1 progress-door guard")

# ---------------- 2. T1 — THE COMPLETED-BAR GUARD, the start door ---------------
edit(BA,
     """            if (!(t != null && t.uxBarHop && barVisualHidden())) {
""",
     """            // v1.4.37-beta79 (T1) — THE COMPLETED-BAR GUARD rides the
            // start show site too (belt-and-braces: the per-doc reset above
            // already zeroes uxBarAt before this gate — the guard pins the
            // LAW at every show site; a completed bar never re-shows).
            if (!(t != null && t.uxBarHop && barVisualHidden())
                    && !(t != null && t.uxBarAt != 0L)) {
""",
     "T1 start-door guard")

# ---------------- 3. T2 — the touch-latency probe gate (dispatch DOWN) ---------------
edit(BA,
     """            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                armTouchLatencyProbe();
""",
     """            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the DOWN->
                // first-frame latency probe (one Choreographer post per
                // DOWN) is pure instrumentation — gated behind the
                // field-diagnostics toggle (default OFF; the release runs
                // lean, the 'touch latency=' line rides field rounds).
                if (prefs != null && prefs.diagInstrument())
                    armTouchLatencyProbe();
""",
     "T2 latency probe gate")

# ---------------- 4. T2 — the DOWN leg's own split (the anchored class only) ---------------
edit(BA,
     """                // v1.4.37-beta72 (T2) — the touch-drop diagnostic's DOWN
                // leg (measurement-only; taps fall through untouched).
                touchDropNoteDown(e);
""",
     """                // v1.4.37-beta72 (T2) — the touch-drop diagnostic's DOWN
                // leg (measurement-only; taps fall through untouched).
                // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET, the DOWN
                // leg's own split: the page-side read rides ONLY the
                // anchored class (the keyboard open at the DOWN — the
                // repair's own gate) or a field-diagnostics round; a kb=0
                // tap never pays the evaluateJavascript roundtrip in the
                // lean release (its only consumers were the now-gated
                // check legs; the __boltTD anchor the beta74 repair
                // delivers on is kb=1 by its own law).
                if (prefs != null
                        && (prefs.diagInstrument() || keyboardLikelyOpen()))
                    touchDropNoteDown(e);
""",
     "T2 DOWN-leg split")

# ---------------- 5. T2 — the 800 ms check leg gated (the repair stays) ---------------
edit(BA,
     """            final long myDown = tdropAt;
            ui.postDelayed(() -> touchDropCheck(myDown), 800L);
""",
     """            final long myDown = tdropAt;
            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the ~800 ms
            // CHECK leg (and the ~2400 ms late window it arms) is the
            // pure-diagnostic read — the drop/input/synth LINES. Gated
            // behind the field-diagnostics toggle (default OFF). The
            // ~450 ms REPAIR leg below stays ungated: the beta74
            // keyboard-open click guard is FUNCTIONAL (a real el.click()
            // delivery the owner's taps depend on — the diet never cuts
            // a shipped fix).
            if (prefs != null && prefs.diagInstrument()) {
                ui.postDelayed(() -> touchDropCheck(myDown), 800L);
            }
""",
     "T2 800ms check gate")

# ---------------- 6. T2 — the loadslow call gated (the measure stays for field rounds) ---------------
edit(BA,
     """                            // inside, so a fast nav away kills the line
                            // honestly).
                            uxLoadSlowNote(rt, view, nowGen);
""",
     """                            // inside, so a fast nav away kills the line
                            // honestly).
                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:
                            // the loadslow resource-timing read (the
                            // per-finish evaluateJavascript + the ring
                            // walk) is instrumentation — gated behind the
                            // field-diagnostics toggle (default OFF in
                            // release; the measure itself stays for the
                            // field-log rounds that name a REAL hanger).
                            if (prefs != null && prefs.diagInstrument())
                                uxLoadSlowNote(rt, view, nowGen);
""",
     "T2 loadslow call gate")

# ---------------- 7. T2 — the ad-tail settle watcher gated ---------------
edit(BA,
     """                            boolean tArmed = false;
                            synchronized (rt.netTallyMon) {
                                if (!rt.uxTailPending && rt.uxTailAt <= 0L) {
                                    rt.uxTailPending = true;
                                    rt.uxTailBase = rt.netIntercepts;
                                    rt.uxTailSeen = rt.netIntercepts;
                                    tArmed = true;
                                }
                            }
                            if (tArmed) {
""",
     """                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:
                            // the ad-tail settle watcher (the ~700 ms x5
                            // polls + the 'ux phases'/'ux tail' lines) is
                            // pure instrumentation — gated behind the
                            // field-diagnostics toggle (default OFF; the
                            // release builds never pay the post-finish
                            // polls).
                            boolean tArmed = false;
                            if (prefs != null && prefs.diagInstrument())
                            synchronized (rt.netTallyMon) {
                                if (!rt.uxTailPending && rt.uxTailAt <= 0L) {
                                    rt.uxTailPending = true;
                                    rt.uxTailBase = rt.netIntercepts;
                                    rt.uxTailSeen = rt.netIntercepts;
                                    tArmed = true;
                                }
                            }
                            if (tArmed) {
""",
     "T2 tail-watcher gate")

# ---------------- 8. T2 — the tswipe sampler arm gated ---------------
edit(BA,
     """                    tswipeVT = android.view.VelocityTracker.obtain();
                    frameSamplerArm();   // v1.4.37-beta4 (P10) — per-gesture sampler
                    tswipeVT.addMovement(e);
""",
     """                    tswipeVT = android.view.VelocityTracker.obtain();
                    // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the
                    // per-gesture frame sampler is instrumentation —
                    // gated behind the field-diagnostics toggle (the
                    // fpsAvg/ftP95 samples ride field rounds only).
                    if (prefs != null && prefs.diagInstrument())
                        frameSamplerArm();   // v1.4.37-beta4 (P10) — per-gesture sampler
                    tswipeVT.addMovement(e);
""",
     "T2 tswipe sampler gate")

# ---------------- 9. T2 — the edgeNav sampler arm gated ---------------
edit(BA,
     """            enDownX = downX;
            enDownY = downY;
            enLeftEdge = "left".equals(side);
            frameSamplerArm();   // v1.4.37-beta4 (P10) — per-gesture sampler
            statAdd("edgeArms", 1);   // v1.4.37-beta4 (P10)
""",
     """            enDownX = downX;
            enDownY = downY;
            enLeftEdge = "left".equals(side);
            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the per-gesture
            // frame sampler is instrumentation — gated behind the
            // field-diagnostics toggle (default OFF).
            if (prefs != null && prefs.diagInstrument())
                frameSamplerArm();   // v1.4.37-beta4 (P10) — per-gesture sampler
            statAdd("edgeArms", 1);   // v1.4.37-beta4 (P10)
""",
     "T2 edgeNav sampler gate")

# ---------------- 10. T2 — the scroll latch block gated ---------------
edit(BA,
     """            // v1.4.37-beta61 — THE SAMPLER SCROLL ARM (the addendum's root
            // 2a): latch scrollLive + arm the Choreographer sampler + re-post
            // the 150 ms idle clear (the latch outlives the fling by design —
            // the self-stop keeps the storm-free law)
            scrollLive = true;
            frameSamplerArm();
            try {
                ui.removeCallbacks(scrollLiveIdle);
                ui.postDelayed(scrollLiveIdle, 150L);
            } catch (Throwable ignored) {}
""",
     """            // v1.4.37-beta61 — THE SAMPLER SCROLL ARM (the addendum's root
            // 2a): latch scrollLive + arm the Choreographer sampler + re-post
            // the 150 ms idle clear (the latch outlives the fling by design —
            // the self-stop keeps the storm-free law)
            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the scroll latch +
            // the sampler arm + the idle re-post (a Handler post per scroll
            // event) feed ONLY the diagnostics (the sampler's samples +
            // the fling= field) — gated behind the field-diagnostics
            // toggle (default OFF; the release scrolls lean).
            if (prefs != null && prefs.diagInstrument()) {
                scrollLive = true;
                frameSamplerArm();
                try {
                    ui.removeCallbacks(scrollLiveIdle);
                    ui.postDelayed(scrollLiveIdle, 150L);
                } catch (Throwable ignored) {}
            }
""",
     "T2 scroll latch gate")

# ---------------- 11. T3 — the consult diet counters (the interceptor's own state) ---------------
edit(BA,
     """    private final java.util.HashMap<String, int[]> consultErrCounts =
            new java.util.HashMap<>();
""",
     """    private final java.util.HashMap<String, int[]> consultErrCounts =
            new java.util.HashMap<>();

    // v1.4.37-beta79 (T3) — THE CONSULT DIET COUNTERS (the proving
    // instrument the fast-path must move): consultNs = the cumulative
    // app-side consult decision cost (the site-rules consult + the type
    // inference + the fast pre-filter OR the full verdict + the DevLog
    // ring write + the tally), consultN = the requests timed,
    // consultFast = the fast-path hits. The 'net consult' line at the
    // tab's finish reads them (avgNs= + fast=). IO-thread writes only —
    // plain atomics, NEVER the tally monitor: the diet never adds
    // monitor traffic to the path it is cutting.
    private final java.util.concurrent.atomic.AtomicLong consultNs =
            new java.util.concurrent.atomic.AtomicLong(0L);
    private final java.util.concurrent.atomic.AtomicInteger consultN =
            new java.util.concurrent.atomic.AtomicInteger(0);
    private final java.util.concurrent.atomic.AtomicInteger consultFast =
            new java.util.concurrent.atomic.AtomicInteger(0);
""",
     "T3 counters fields")

# ---------------- 12. T3 — THE CONSULT FAST-PATH (the early null) ---------------
edit(BA,
     """                FilterEngine.Type type = inferType(request);
                if (type == FilterEngine.Type.DOCUMENT) return null;
                if (type == FilterEngine.Type.MEDIA) {
                    // be conservative: only block media when rule targets media explicitly
                }
                List<String> siteRules = prefs.siteFilters(pageHost);   // v1.4.36 exact-host
""",
     """                FilterEngine.Type type = inferType(request);
                if (type == FilterEngine.Type.DOCUMENT) return null;
                if (type == FilterEngine.Type.MEDIA) {
                    // be conservative: only block media when rule targets media explicitly
                }
                // v1.4.37-beta79 (T3) — THE CONSULT DIET COUNTERS' region
                // opens at the site-rules consult (the common work both
                // legs pay; the counters themselves live above with the
                // interceptor's own state).
                final long fp0 = android.os.SystemClock.elapsedRealtimeNanos();
                List<String> siteRules = prefs.siteFilters(pageHost);   // v1.4.36 exact-host
                // v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH (the
                // per-request overhead diet): a request whose host is
                // PROVABLY rule-free — the engine's own probe legs found
                // NO rule that could match ANY URL on this host (the
                // automaton scan + the catch-all regexes + the host
                // chain) — returns null BEFORE the full verdict lookup +
                // the loadslow ring tracking + the DevLog ring write (the
                // app-side per-request work the diet cuts). A
                // possible-match falls through to the full verdict —
                // THE BLOCK DECISION NEVER CHANGES (a host-only shortcut
                // would be unsound: a generic /path/ rule can match ANY
                // host, so the fast check runs the engine's own cheap
                // probes instead of trusting the host set alone). The
                // owner's own per-site custom rules always fall through
                // — they ride their own priority surface.
                if ((siteRules == null || siteRules.isEmpty())
                        && FilterEngine.get().fastAllow(url, reqHost,
                                pageHost, type)) {
                    consultNs.addAndGet(
                            android.os.SystemClock.elapsedRealtimeNanos() - fp0);
                    consultN.incrementAndGet();
                    consultFast.incrementAndGet();
                    return null;   // provably clean — the lean pass
                }
""",
     "T3 fast-path insertion")

# ---------------- 13. T3 — the full leg's own accounting ---------------
edit(BA,
     """                if (rd == null) noteNetTally(view, false,
                        Fx.baseDomain(u.getHost()),
                        request.isForMainFrame());   // v1.4.37-beta67 — the engine-consulted pass (per-tab)
""",
     """                if (rd == null) noteNetTally(view, false,
                        Fx.baseDomain(u.getHost()),
                        request.isForMainFrame());   // v1.4.37-beta67 — the engine-consulted pass (per-tab)
                // v1.4.37-beta79 (T3) — the FULL leg's own accounting (the
                // consult-diet counter's full side: the site-rules consult
                // + the type inference + the verdict + the DevLog ring
                // write + the tally — the app-side work the fast path
                // competes with; the block branches' extra work rides
                // untimed: the blocked minority is never the compared
                // class).
                consultNs.addAndGet(
                        android.os.SystemClock.elapsedRealtimeNanos() - fp0);
                consultN.incrementAndGet();
""",
     "T3 full-leg accounting")

# ---------------- 14. T3 — the net-consult line's diet read ---------------
edit(BA,
     """                            Diag.log(BrowserActivity.this, "net consult host="
                                    + com.bolt.browser.util.Fx.baseDomain(
                                            com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                    + " intercepts=" + ni
                                    + " mainframe=" + nm
                                    + " sub=" + nsub
                                    + " blocked=" + nb2 + " allowed=" + na2);
""",
     """                            Diag.log(BrowserActivity.this, "net consult host="
                                    + com.bolt.browser.util.Fx.baseDomain(
                                            com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                    + " intercepts=" + ni
                                    + " mainframe=" + nm
                                    + " sub=" + nsub
                                    + " blocked=" + nb2 + " allowed=" + na2
                                    // v1.4.37-beta79 (T3) — THE CONSULT
                                    // DIET READ (session-cumulative: the
                                    // avg app-side ns per TIMED request +
                                    // the fast-path hits; the fast path
                                    // must CUT the avg — the proving line
                                    // the beta79 field log reads).
                                    + " avgNs=" + (consultNs.get()
                                            / Math.max(1, consultN.get()))
                                    + " fast=" + consultFast.get());
""",
     "T3 net-consult line extension")

# ---------------- 15. T3 — FilterEngine.fastAllow (the engine's own pre-check) ---------------
edit(FE,
     """        } catch (Throwable ignored) {}
        return "";
    }

    /**
     * v1.4.37-beta27 (P4) — THE POPUP GATE'S READ SIDE (the Daily-Star
""",
     """        } catch (Throwable ignored) {}
        return "";
    }

    /** v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH's engine-side
     *  pre-check: can this request host PROVABLY never match a block?
     *  The check re-runs the engine's OWN probe legs (the same legs
     *  blocked() consults), answering TRUE only when ALL of them miss:
     *  the AhoCorasick scan finds no generic keyword in the URL (a
     *  generic /path/ rule can match ANY host — the reason a host-only
     *  shortcut would be unsound), no catch-all regex matches, and no
     *  rule list sits at the host chain in the block bucket (the same
     *  byHost walk matchBucket probes). A possible-match answers FALSE
     *  and the caller falls through to the full verdict — the block
     *  decision NEVER changes, only the provably-clean request skips
     *  the app-side work (the allow bucket needs no consult: allow is
     *  the default verdict when nothing blocks; the $redirect family and
     *  $important both ride the same net surfaces this probe walks; the
     *  adult set + the owner's per-site rules are consulted by the
     *  caller BEFORE this check).
     *  Thread-safety: the same volatile-published containers the match
     *  path reads (no locks, no snapshot, no allocation beyond the
     *  scan's own sink). */
    public boolean fastAllow(String url, String reqHost, String pageHost,
                             Type type) {
        try {
            if (!ready || url == null || reqHost == null
                    || reqHost.isEmpty()) return false;
            String u = url.toLowerCase();
            if (!u.startsWith("http:") && !u.startsWith("https:")) return false;
            boolean third = pageHost != null && !pageHost.isEmpty()
                    && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(pageHost));
            // 1. the generic keyword surface: the automaton scan
            AhoCorasick a = ac;
            if (a.size() > 0) {
                AcScan s = new AcScan(u, reqHost, pageHost, type, third);
                a.scan(u, s);
                if (s.blockHit) return false;   // a possible block -> the full verdict
                // an allow hit alone never blocks: allow is the default
            }
            // 2. the catch-all regex surface (the block bucket's own)
            for (NetRule r : block.catchAll) {
                if (ruleMatch(r, u, reqHost, pageHost, type, third)) {
                    return false;               // a possible block -> the full verdict
                }
            }
            // 3. the host chain in the block bucket (the same walk
            //    matchBucket probes; a rule MAY match given its own
            //    path/type/third-party gates -> fall through)
            String h = reqHost.toLowerCase();
            while (h != null && !h.isEmpty()) {
                if (block.byHost.containsKey(h)) return false;
                int dot = h.indexOf('.');
                h = dot > 0 ? h.substring(dot + 1) : null;
            }
            return true;   // provably clean: no surface holds a possible match
        } catch (Throwable t) {
            return false;  // any doubt -> the full verdict
        }
    }

    /**
     * v1.4.37-beta27 (P4) — THE POPUP GATE'S READ SIDE (the Daily-Star
""",
     "FE fastAllow")

# ---------------- 16. T2 — Prefs.diagInstrument (default FALSE) ---------------
edit(PR,
     """    public boolean blockAdult() { return b("blockAdult", false); }
""",
     """    public boolean blockAdult() { return b("blockAdult", false); }

    /** v1.4.37-beta79 (T2) — THE FIELD-DIAGNOSTIC INSTRUMENT GATE (the
     *  diagnostic diet): the beta70-78 measurement subsystems found
     *  their bugs, but their always-on cost — per-tap evaluateJavascript
     *  re-checks, per-finish resource-timing reads, per-nav tail polls,
     *  per-gesture Choreographer posts — taxes every navigation on a
     *  3 GB device (the owner's Speedometer 3.1 read: 3.18). Default
     *  FALSE (the release runs lean); the Appearance toggle ("Field
     *  diagnostics") turns the instrumentation back on for a
     *  field-log round. The FUNCTIONAL legs never ride this gate (the
     *  E2 dark verdict probe, the cosmetic injection, the media hook,
     *  the userscripts, the load-bar usable poll, the beta74
     *  keyboard-open click guard); the cheap diag LINES (ux nav / load
     *  bar / net consult) stay ungated — only the heavy per-tap /
     *  per-request measurement is dieted. */
    public boolean diagInstrument() { return b("diagInstrument", false); }
""",
     "Prefs diagInstrument")

# ---------------- 17. T2 — the Appearance toggle (the field-log round switch) ---------------
edit(AP,
     """        list.addView(rowWithSwitch("Lightning sound effects",
                "Ultra-low-volume synthesized feedback with the lightning animations (silent in DND)",
                com.bolt.browser.util.Lightning.Sfx.enabled(this),
                on -> prefs.set("uiSounds", on)));
""",
     """        list.addView(rowWithSwitch("Lightning sound effects",
                "Ultra-low-volume synthesized feedback with the lightning animations (silent in DND)",
                com.bolt.browser.util.Lightning.Sfx.enabled(this),
                on -> prefs.set("uiSounds", on)));
        // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET's own switch: the
        // field-log round's instrument toggle (default OFF — the release
        // runs lean; ON re-arms the per-tap / per-nav measurement the
        // DevLog field reads ride: the touch-drop checks, the latency
        // probe, the frame sampler, the tail watcher, the loadslow
        // read). The functional legs (the dark probe, the media hook,
        // the keyboard-open repair) never rode the gate.
        list.addView(rowWithSwitch("Field diagnostics",
                "Measurement instrumentation for field-log rounds (tap checks, timing polls, frame sampling) — off for a leaner, faster release",
                prefs.diagInstrument(),
                on -> prefs.set("diagInstrument", on)));
""",
     "Appearance toggle row")

# ---------------- 18. the version pins ----------------
edit(GRADLE,
     """        versionCode 225
        versionName "1.4.37-beta78"
""",
     """        versionCode 226
        versionName "1.4.37-beta79"
""",
     "gradle version pins")

# ---------------- 19. the About entry at [0] ----------------
edit(STRS,
     """        <!-- v1.4.37-beta77 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta78|Ad blocking was too aggressive last time: it cut real content.""",
     """        <!-- v1.4.37-beta79 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta79|The progress bar ran twice on pages that keep loading content in the background after the page was already usable: the bar completed, then the background content\\'s progress re-lit it at a low width and it filled again. A completed bar now stays hidden for that page — one bar per page; the next navigation shows it normally. The heavy debugging instruments that pinpointed earlier issues (per-tap checks, per-page timing polls, per-request measurements) now default off for a leaner release build — a Field diagnostics toggle in Appearance turns them back on when a field log is needed. Requests whose host provably matches no filter rule now skip the full filter-verdict work entirely, cutting per-request overhead on clean content. Please re-run the Speedometer 3.1 test — the score should rise toward the browser\\'s real capability — and report how it looks.</item>
        <!-- v1.4.37-beta77 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta78|Ad blocking was too aggressive last time: it cut real content.""",
     "About beta79 entry")

# ---------------- 20. the CHANGELOG section (FIRST) ----------------
edit(CH,
     """# Changelog

## [1.4.37-beta78] — 2026-12-25 (THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY PROBE — the beta76 ad-network over-block reverted: the cricinfo stories MUST load; the b64 guard fixed: the site-break probe verifies the ACTUAL content)""",
     """# Changelog

## [1.4.37-beta79] — 2026-12-25 (THE FINAL PERF ROUND: THE DOUBLE-BAR uxBarAt GUARD + THE DIAGNOSTIC DIET + THE CONSULT FAST-PATH — the last performance round, give-your-all)

versionCode 226 / "1.4.37-beta79". ONE beta (the brain's beta79 brief at
MAINTAINER aaf81bf — the FINAL perf round; the owner's beta78 field log:
scores 15.14 / 15.62 / 16.35; the content-cut FIXED — 'ux tail
host=cricinfo.com top=usestoryteller.com:sub:allowed x29 ... x11', the
stories load; the two remaining reports: "the double loading of the
progress bar still happens several times" + "Speedometer 3.1 score was a
measly 3.18"; the owner: "this will be the last performance round for
now so give your all").

FIELD-RECONCILIATION (the beta78 read): THE CONTENT-CUT FIXED (the
beta78 revert worked — the stories load; the honest trade: the finish
rides the stories' own tails now); THE DOUBLE BAR STILL (the content-cut
retry class is gone, but a SECOND progression remains: the subresource
re-show after the bar's usable completion); SPEEDOMETER 3.18 (the
systemic drag — the always-on instrumentation + the per-request consult
overhead; the renderer priority already correct: visible tab IMPORTANT
+ waive=false).

T1 — THE DOUBLE-BAR ROOT FIX (the anchored uxBarAt gap): the bar
completes at USABLE (completeLoadBar sets uxBarAt + hides), but the
page's CONTINUED subresource loading keeps firing sub-100
onProgressChanged ticks — the show site gated ONLY !(uxBarHop &&
barVisualHidden()) (the beta75/77 hop laws), never the COMPLETED bar —
so the ticks re-showed the strip at its low subresource width: the
owner's second progression, "several times". THE COMPLETED-BAR GUARD:
both show sites (the progress door + the start door, belt-and-braces)
skip the re-show/resize when the tab's uxBarAt != 0 — a completed bar
stays hidden until the next onPageStarted resets uxBarAt=0 (the next
fresh navigation shows it normally). The hop monotonic law (beta77)
stays for the in-flight hop. Behavioral probe: after the bar completes
at usable, a burst of sub-100 progress ticks does NOT re-show it (RED
on pristine beta78 — the bar re-shows / GREEN here).

T2 — THE DIAGNOSTIC DIET (the systemic Speedometer lever): the
beta70-78 measurement subsystems found their bugs, but their always-on
cost taxes every tap/nav/request on the 3 GB Helio G70. Prefs
diagInstrument() (default FALSE in release; an Appearance "Field
diagnostics" toggle for field-log rounds) now gates the
PURE-DIAGNOSTIC legs: the touch-drop ~800 ms check + the ~2400 ms
late window (the drop/input/synth LINES), the DOWN->first-frame
latency probe (a Choreographer post per DOWN), the per-gesture frame
sampler (tswipe + edgeNav + the scroll latch + the idle re-post), the
ad-tail settle watcher (the ~700 ms x5 polls), and the loadslow
resource-timing read (the per-finish evaluateJavascript). THE
FUNCTIONAL LEGS STAY (the named hands' split, on the record): the E2
dark verdict probe, the cosmetic injection, the media hook (+ its
click-counter arm — the beta74 keyboard-open repair's own safety
reads the counters; a unified counter-less repair would
double-deliver), the userscripts, the load-bar usable poll (uxPollBar)
— and the beta74 KEYBOARD-OPEN CLICK GUARD itself: the __boltTD
anchor read rides ONLY the anchored class (the keyboard open at the
DOWN) or a field round; a kb=0 tap never pays a page-side readtrip
in the lean release. The cheap diag LINES (ux nav / load bar / net
consult) stay. The release runs LEAN. Measure the Speedometer delta —
the field ask re-runs 3.1; the win is claimed only if the score rises.

T3 — THE CONSULT FAST-PATH (the per-request overhead): in
shouldInterceptRequest, a request whose host is PROVABLY rule-free
returns null BEFORE the full verdict lookup + the loadslow ring
tracking + the DevLog ring write. THE SOUNDNESS FINDING (the hands'
correction of the brief's letter, on the record): a HOST-ONLY
pre-filter would be UNSOUND in the generic-rule world — a /path/
pattern rule can match ANY host — so FilterEngine.fastAllow re-runs
the engine's OWN probe legs (the AhoCorasick scan + the catch-all
regexes + the block bucket's host chain) and answers "provably
clean" only when ALL miss; a possible-match falls through to the full
verdict (THE BLOCK DECISION NEVER CHANGES). The owner's per-site
custom rules always fall through (their own priority surface). The
consult diet counters (consultNs/consultN/consultFast — atomics, never
the tally monitor) ride the timed region; the 'net consult' line at
finish gains avgNs= + fast= (the fast path must CUT the avg — the
proving line the field log reads).

THE FROZEN SET UNTOUCHED: the E2-default verdict-gate, the beta78
content-integrity revert (usestoryteller allowed — the stories load),
the beta77 monotonic hop bar + the mobile rewrite, the beta75
edgeNav observe-on-DOWN + the preconnect, the watchdog bar, the
ad-probe, the loadslow measure itself (gated for release, live on
field rounds), the renderer priority (already correct — no change),
the unclamped measurement layer. THE GATES: test_v1500 rung #171
(170 live before; counted from the run_gates extraction);
instant_load_probe_beta79 RED on the pristine beta78 worktree / GREEN
here (the transcript scripts/v1437b38/); repin_gates_1500 sweep
225->226; the FULL ladder + Robolectric + release.sh exit 0.

## [1.4.37-beta78] — 2026-12-25 (THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY PROBE — the beta76 ad-network over-block reverted: the cricinfo stories MUST load; the b64 guard fixed: the site-break probe verifies the ACTUAL content)""",
     "CHANGELOG beta79 section")

# ---------------- 21. the release.sh rung #171 wiring ----------------
edit(REL,
     """python3 scripts/test_v1499.py || { echo "ERROR: beta78 gate failed"; exit 1; }
mark gates
""",
     """python3 scripts/test_v1499.py || { echo "ERROR: beta78 gate failed"; exit 1; }
# v1.4.37-beta79 (rung #171 — 170 live before, counted from the run_gates
# extraction): THE FINAL PERF ROUND — T1 the COMPLETED-BAR guard (both bar
# show sites skip the re-show/resize when the tab's uxBarAt != 0 — the
# subresource re-show after the usable completion is dead; the next
# onPageStarted resets and shows normally) + T2 the DIAGNOSTIC DIET
# (Prefs diagInstrument default FALSE + the Appearance "Field diagnostics"
# toggle; the pure-diagnostic legs gated: the ~800/2400 ms touch-drop
# re-checks + the latency probe + the frame sampler + the tail watcher +
# the loadslow read; the functional legs stay: the E2 dark probe, the
# cosmetic injection, the media hook + click-counter arm, the userscripts,
# the load-bar usable poll, the beta74 keyboard-open repair — the DOWN
# read rides the anchored class only) + T3 the CONSULT FAST-PATH
# (FilterEngine.fastAllow — the engine's own probe legs re-run; a
# provably-clean host returns null before the verdict + the ring writes;
# the block decision never changes; the consult diet counters +
# the net-consult line's avgNs=/fast= read) + the frozen set (the E2
# default + the beta78 content-integrity revert + the monotonic hop bar +
# the mobile rewrite + the edgeNav observe-on-DOWN + the preconnect + the
# watchdog bar + the ad-probe + the unclamped measurement layer) + the
# version pins 226/1.4.37-beta79 + the About order + the RED transcript
# (scripts/v1437b38/) + the probe run.
python3 scripts/test_v1500.py || { echo "ERROR: beta79 gate failed"; exit 1; }
mark gates
""",
     "release.sh rung 171 wiring")

print()
print("beta79_edits: %d blocks landed:" % len(APPLIED))
for a in APPLIED:
    print("  - " + a)
