#!/usr/bin/env python3
"""beta70_edits.py — v1.4.37-beta70 THE INSTANT-LOAD ROUND (T1 + T2 + T3).

T1  THE INSTANT-LOAD LAW: the loading indicator (vProgress / the Volt
    sparkline) completes at the USABLE point (onPageCommitVisible + dark
    settled + ~400 ms stability), NOT at onPageFinished (all resources);
    the frozen full-width strip between progress-100 and usable is the
    subtle 'still loading' cue; background resources keep loading (the
    finish callbacks are untouched — only the VISUAL completion moves).
T2  THE AD-PROBE: a live in-app proof that the engine blocks the classic
    ad hosts — doubleclick.net + googlesyndication.com probed through
    the LIVE engine at every filters-ready (the beta69 consult fix made
    the verdicts REACH the tally; this line proves the parse itself
    blocks ads whatever the page-side Service-Worker shapes do).
T3  THE E2 DEVICE-LEG TOGGLE: a debug pref (darkEngineE2, default OFF,
    the Appearance row) routes the dark paint through Chromium's NATIVE
    darkener — allowed(true) for resolved-dark hosts whose learned
    verdict is not native-dark (a native-dark verdict keeps allowed(false):
    its own dark paints, no double-dark); the whole E1 filter cascade
    stands down for the toggle's duration (zero JS, zero settle tail —
    the per-page overhead the bake-off named). The desktop lab cannot
    engage WebContentsForceDark (Android-WebView-only — the beta67 lab's
    structural negative), so the owner's ten-minute device read is the
    only honest proof. OFF returns the byte-identical E1 filter law.

Exact-anchor edits (the standing anti-recycle pattern)."""
import sys

ROOT = "/home/z/my-project/bolt-browser/"
edits_applied = 0


def edit(path, old, new, count=1, name=""):
    global edits_applied
    p = ROOT + path
    src = open(p, encoding="utf8").read()
    n = src.count(old)
    if n == 0:
        print(f"ANCHOR MISSING [{name}] in {path}")
        sys.exit(1)
    if n != count:
        print(f"ANCHOR COUNT {n} != {count} [{name}] in {path}")
        sys.exit(1)
    if old == new:
        return
    open(p, "w", encoding="utf8").write(src.replace(old, new, count))
    edits_applied += 1
    print(f"ok  [{name}] {path}")


# ============================================================ Tab.java
# T1: the per-document bar-completion field
edit("app/src/main/java/com/bolt/browser/core/Tab.java",
     """    public int uxFlashes = 0;
    public int uxEmitted = 0;""",
     """    public int uxFlashes = 0;
    public int uxEmitted = 0;
    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR: the instant the
     *  loading indicator COMPLETED for this document (0 = pending);
     *  the usable-point poll (uxPollBar) writes it once per document
     *  and the progress-100 / finish paths defer their visual hide
     *  while it is pending (the Via-instant lever: the bar is done at
     *  usable, the background-resource tail rides on unloaded). */
    public long uxBarAt = 0L;""", 1, "tab-uxBarAt-field")

# T3: applyWebDark's E2 allowed-bit law (the native darkener's opt-in)
edit("app/src/main/java/com/bolt/browser/core/Tab.java",
     """        try {
            if (algDarkeningSupported()) {
                androidx.webkit.WebSettingsCompat
                        .setAlgorithmicDarkeningAllowed(w.getSettings(), false);
            } else if (android.os.Build.VERSION.SDK_INT >= 29) {
                w.getSettings().setForceDark(WebSettings.FORCE_DARK_OFF);
            }
        } catch (Throwable ignored) {}""",
     """        try {
            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG (the dark-engine
            // bake-off's device half; the desktop lab CANNOT engage
            // WebContentsForceDark — Android-WebView-only in the modern
            // tree, the beta67 lab's structural negative — so the
            // owner's device is the only honest proof). When the debug
            // pref darkEngineE2 is ON and THIS url resolves site-dark,
            // the NATIVE darkener owns the paint: allowed(true) for a
            // light/unknown-verdict host (Chromium's auto-dark applies
            // its own dark); a LEARNED native-dark verdict keeps
            // allowed(false) — the site's own dark paints, no
            // double-dark (the v1.3.90 corpse class, gated by the
            // verdict the E1 machinery learned; the disk store
            // survives processes). OFF (the default) keeps the
            // byte-identical E1 opt-OUT (the v1.3.91 law stands).
            boolean e2Allowed = false;
            try {
                Prefs pe = Prefs.get(c);
                e2Allowed = pe.darkEngineE2()
                        && pe.siteBool(Fx.hostOf(url == null ? "" : url),
                                "dark", pe.webDark())
                        && !nativeDarkVerdict(c, url);
            } catch (Throwable t) {}
            if (algDarkeningSupported()) {
                androidx.webkit.WebSettingsCompat
                        .setAlgorithmicDarkeningAllowed(w.getSettings(),
                                e2Allowed);
            } else if (android.os.Build.VERSION.SDK_INT >= 29) {
                w.getSettings().setForceDark(WebSettings.FORCE_DARK_OFF);
            }
        } catch (Throwable ignored) {}""",
     1, "tab-applyWebDark-e2")

# T3: the verdict read helper (the E1 disk store — pure local prefs read)
edit("app/src/main/java/com/bolt/browser/core/Tab.java",
     """    public void capture() {""",
     """    /** v1.4.37-beta70 (T3) — the E2 gate's verdict read: the E1
     *  machinery's disk store (bolt_dark_verdicts — the beta48 disk
     *  layer, written by every verdict write, survives processes)
     *  answers whether this host's LEARNED verdict is native-dark (its
     *  own dark paints — allowed(false), no double-dark); a
     *  light-verdict or unknown host opts IN to the native darkener.
     *  Pure local prefs read — no engine, no JS, never throws. */
    private static boolean nativeDarkVerdict(Context c, String url) {
        try {
            Prefs p = Prefs.get(c);
            String host = Fx.hostOf(url == null ? "" : url);
            boolean siteDark = p.siteBool(host, "dark", p.webDark());
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_dark_verdicts", android.content.Context.MODE_PRIVATE);
            if (sp == null) return false;
            String v = sp.getString(
                    "v:" + host + "|" + p.webDark() + "|" + siteDark, null);
            return "1".equals(v);
        } catch (Throwable t) {
            return false;
        }
    }

    public void capture() {""", 1, "tab-nativeDarkVerdict-helper")

# ============================================================ Prefs.java
# T3: the debug pref
edit("app/src/main/java/com/bolt/browser/util/Prefs.java",
     """    public boolean webDark() { return has("webDark") ? b("webDark", false) : false; }""",
     """    public boolean webDark() { return has("webDark") ? b("webDark", false) : false; }

    /** v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
     *  bake-off's device half): a DEBUG pref, default OFF. ON: the
     *  native Chromium darkener (setAlgorithmicDarkeningAllowed) owns
     *  the web paint for every resolved-dark host whose learned verdict
     *  is not native-dark, and the E1 filter cascade (the doc-start
     *  seed, the commit doors, the settle/watch/dedup probes) stands
     *  down — zero JS, zero settle tail (the per-page overhead the
     *  bake-off named: z.ai usable 5.4 s under engine=filter). The
     *  owner flips it for a ten-minute device read (images intact, no
     *  double-dark, no flash, fps>=55); the desktop lab cannot engage
     *  WebContentsForceDark (Android-WebView-only), so the device is
     *  the only honest proof. OFF returns the byte-identical E1 filter
     *  law; a flip bumps the webGen live-sweep channel. */
    public boolean darkEngineE2() { return b("darkEngineE2", false); }""",
     1, "prefs-darkEngineE2")

# ============================================================ BrowserActivity.java
# ---- T1: the onPageStarted per-document reset
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """                        rst.uxFlashes = 0;
                        rst.uxSrc = 0;""",
     """                        rst.uxFlashes = 0;
                        rst.uxSrc = 0;
                        // v1.4.37-beta70 (T1): the bar-completion guard
                        // resets with the document (a superseded pending
                        // bar simply dies uncompleted — the new document's
                        // own bar cycle starts at its own commit).
                        rst.uxBarAt = 0L;""", 1, "ba-uxBarAt-reset")

# ---- T1: onProgressChanged — the progress-100 hide defers to usable
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            if (newProgress >= 100) {
                vProgress.setVisibility(View.GONE);
                // v1.4.35 — progress 100 means the load is done even when
                // onPageFinished races late: the X retires, the watchdog
                // disarms (same law as onPageFinished).
                Tab pt = tabOf(view);
                if (pt != null) pt.loadingNow = false;
                cancelStallWatchdog("progress");
                if (pt != null && pt == activeTab()) updateBars();""",
     """            if (newProgress >= 100) {
                // v1.4.37-beta70 (T1) — THE INSTANT-LOAD LAW: the
                // indicator's VISUAL completion moved to the USABLE
                // point (onPageCommitVisible + dark settled + ~400 ms
                // stability — the same instant the ux-nav usable= field
                // names). progress-100 is the all-resources instant, NOT
                // the usable one — the page is USABLE at ~1-3 s while
                // finish rides the unblocked ad tail to 2-7.5 s; the bar
                // no longer waits for it (Via's own indicator completes
                // at first paint; ours completes at usable, the honest
                // first-usable point). The frozen full-width strip
                // between progress-100 and usable IS the subtle 'still
                // loading' cue; the X/stop button + loadingNow keep the
                // all-resources state. Only the ACTIVE tab's own load
                // defers (a background tab's 100 hides exactly as
                // before); a page that never committed hides as always.
                Tab pt = tabOf(view);
                if (deferLoadBar(pt, view)) {
                    uxPollBar(pt, view);
                    // the frozen full-width strip (the subtle cue)
                    int w100 = flRoot.getWidth();
                    int want100 = Math.max(Fx.dp(BrowserActivity.this, 6), w100);
                    if (vProgress.getLayoutParams().width != want100) {
                        vProgress.getLayoutParams().width = want100;
                        vProgress.requestLayout();
                    }
                } else {
                    vProgress.setVisibility(View.GONE);
                }
                // v1.4.35 — progress 100 means the load is done even when
                // onPageFinished races late: the X retires, the watchdog
                // disarms (same law as onPageFinished).
                if (pt != null) pt.loadingNow = false;
                cancelStallWatchdog("progress");
                if (pt != null && pt == activeTab()) updateBars();""",
     1, "ba-onProgressChanged-100")

# ---- T1: onPageFinished — the hide (and the Volt retirement) defers
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """        public void onPageFinished(WebView view, String url) {
            super.onPageFinished(view, url);
            vProgress.setVisibility(View.GONE);""",
     """        public void onPageFinished(WebView view, String url) {
            super.onPageFinished(view, url);
            // v1.4.37-beta70 (T1) — THE INSTANT-LOAD LAW at the finish
            // boundary: the visual indicator completed at the USABLE
            // point already (commit + dark + ~400 ms — see uxPollBar);
            // finish is the all-resources boundary the indicator no
            // longer waits for. The deferral holds ONLY for the active
            // tab's own load with a committed baseline still inside its
            // settle window — everything else (background tabs, error
            // pages, the exotic no-commit shapes) hides exactly as
            // before. The finish callbacks themselves are untouched:
            // background resources keep loading, every finish law rides.
            if (deferLoadBar(tabOf(view), view)) {
                uxPollBar(tabOf(view), view);
            } else {
                vProgress.setVisibility(View.GONE);
            }""",
     1, "ba-onPageFinished-bar")

edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            // WIP 6 P2: the Volt sparkline retires with the same moment
            setCapsuleProgress(100);""",
     """            // WIP 6 P2: the Volt sparkline retires with the same moment
            // v1.4.37-beta70 (T1): the sparkline retires at the USABLE
            // point too — its frozen last tick is the subtle 'still
            // loading' cue between progress-100 and usable;
            // completeLoadBar retires it at the usable instant.
            if (!deferLoadBar(tabOf(view), view)) setCapsuleProgress(100);""",
     1, "ba-onPageFinished-spark")

# ---- T1: onPageCommitVisible — the commit stamp arms the bar poll
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            try {
                Tab uxc = tabOf(view);
                if (uxc != null) synchronized (uxc.netTallyMon) {
                    uxc.uxCommitAt = android.os.SystemClock.uptimeMillis();
                }
            } catch (Throwable ignored) {}""",
     """            try {
                Tab uxc = tabOf(view);
                if (uxc != null) synchronized (uxc.netTallyMon) {
                    uxc.uxCommitAt = android.os.SystemClock.uptimeMillis();
                }
                // v1.4.37-beta70 (T1) — THE USABLE CLOCK STARTS: the bar
                // poll arms at the commit stamp (the usable point is
                // max(commit, last-dark) + ~400 ms; the dark mutations
                // re-arm it, the finish backstop hides as before).
                uxPollBar(uxc, view);
            } catch (Throwable ignored) {}""",
     1, "ba-commit-visible-poll")

# ---- T1: noteUxDark + uxDarkTouch re-arm the bar poll (dark settled)
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            if (t.uxFinishAt > 0L && t.uxEmitted == 0) uxPollReady(t, w);
        } catch (Throwable ignored) {}
    }

    /** the CONFIRM touch""",
     """            if (t.uxFinishAt > 0L && t.uxEmitted == 0) uxPollReady(t, w);
            // v1.4.37-beta70 (T1): the dark mutation re-arms the BAR
            // poll (the usable point rides max(commit, dark) — the bar
            // waits out the settle tail with the page).
            if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);
        } catch (Throwable ignored) {}
    }

    /** the CONFIRM touch""",
     1, "ba-noteUxDark-rearm")

edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            if (t.uxFinishAt > 0L && t.uxEmitted == 0) uxPollReady(t, w);
        } catch (Throwable ignored) {}
    }

    /** the ready poll""",
     """            if (t.uxFinishAt > 0L && t.uxEmitted == 0) uxPollReady(t, w);
            // v1.4.37-beta70 (T1): the confirm touch re-arms the BAR
            // poll too (the settle tail the timeline must cover).
            if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);
        } catch (Throwable ignored) {}
    }

    /** the ready poll""",
     1, "ba-uxDarkTouch-rearm")

# ---- T1: the finish stamp arms the bar poll (the finish backstop)
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """                            synchronized (rt.netTallyMon) {
                                rt.uxFinishAt = android.os.SystemClock.uptimeMillis();
                            }
                            uxPollReady(rt, view);""",
     """                            synchronized (rt.netTallyMon) {
                                rt.uxFinishAt = android.os.SystemClock.uptimeMillis();
                            }
                            uxPollReady(rt, view);
                            // v1.4.37-beta70 (T1): the finish boundary
                            // re-arms the bar poll's deadline (a pending
                            // usable completes at finish+2.5 s worst case).
                            if (rt.uxBarAt == 0L) uxPollBar(rt, view);""",
     1, "ba-finish-rearm")

# ---- T1: the poll + the completion + the deferral decision (new methods
#      after uxDarkTouch, before the ready poll)
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """    /** the ready poll: the visually-usable point is max(finish,""",
     """    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR POLL: the loading
     *  indicator completes at the USABLE point — max(commit,
     *  last-dark) + ~400 ms stability — the same clock the ux-nav
     *  usable= field names, NEVER at onPageFinished: between usable
     *  and finish the background resources keep loading while the page
     *  is already usable (the z.ai class: usable ~1-3 s, finish 6.2 s;
     *  accounts.google 7.5 s — the tail the indicator no longer waits
     *  for). Every dark mutation re-arms from its own instant (the
     *  settle tail); the hard deadline (finish+2.5 s / start+12 s,
     *  whichever first — the uxPollReady deadline family) guarantees
     *  the poll terminates and the bar never strands (bar=timeout
     *  names the fallback class in the diag). Self-reposting on the ui
     *  handler, one pending poll per document at most (the uxBarAt
     *  guard). */
    private void uxPollBar(final Tab t, final WebView w) {
        try {
            if (t == null || w == null) return;
            if (t.uxBarAt != 0L) return;           // completed for this doc
            if (t.uxCommitAt <= 0L) return;        // never committed — armed at commit
            final long now = android.os.SystemClock.uptimeMillis();
            final long base = Math.max(t.uxCommitAt, t.uxDarkAt);
            final long deadline = Math.max(
                    (t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L,
                    t.uxStartAt + 12000L);
            if (now >= base + 400L) {
                completeLoadBar(t, w, "usable");
            } else if (now >= deadline) {
                completeLoadBar(t, w, "timeout");
            } else {
                final long wait = Math.min(base + 400L, deadline) - now;
                ui.postDelayed(() -> uxPollBar(t, w), Math.max(20L, wait));
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta70 (T1) — the completion: retire the bar (and the Volt
     *  sparkline) when THIS tab still owns the shared strip, and emit
     *  the proving line — bar=usable|timeout usable=<the indicator's
     *  instant from the nav's own reference> finish=<ms|-1> (finish=-1
     *  names the honest state at completion: the background-resource
     *  tail still loading — the dhakatribune class: bar done ~1.7 s
     *  while finish rides 15.5 s of unblocked ads; the next field log
     *  reads the win directly on this line). */
    private void completeLoadBar(final Tab t, final WebView w, String kind) {
        try {
            if (t == null || w == null) return;
            synchronized (t.netTallyMon) {
                if (t.uxBarAt != 0L) return;
                t.uxBarAt = android.os.SystemClock.uptimeMillis();
            }
            Tab at = activeTab();
            if (at != null && at == t && at.web == w) {
                vProgress.setVisibility(View.GONE);
                setCapsuleProgress(100);
            }
            long ref = 0L, fin = 0L;
            synchronized (t.netTallyMon) {
                ref = t.uxTapAt > 0L ? t.uxTapAt : t.uxStartAt;
                fin = t.uxFinishAt;
            }
            long barMs = Math.max(0L, t.uxBarAt - ref);
            Diag.log(BrowserActivity.this, "load bar host="
                    + com.bolt.browser.util.Fx.baseDomain(
                            com.bolt.browser.util.Fx.hostOf(
                                    t.url == null ? "" : t.url))
                    + " bar=" + kind
                    + " usable=" + barMs
                    + " finish=" + (fin > 0L ? Math.max(0L, fin - ref) : -1));
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta70 (T1) — THE BAR DEFERRAL decision for the
     *  progress-100 / finish paths: defer the visual hide ONLY while
     *  the ACTIVE tab's own load has a committed baseline and its
     *  usable point (max(commit, dark) + ~400 ms) is still in the
     *  future. Everything else — a background tab's callbacks, a page
     *  that never committed, an already-completed bar — hides
     *  immediately (the old law, byte-identical). */
    private boolean deferLoadBar(Tab t, WebView w) {
        try {
            if (t == null || w == null) return false;
            if (t.uxBarAt != 0L) return false;         // already completed
            if (t.uxCommitAt <= 0L) return false;     // nothing usable to wait for
            if (t != activeTab()) return false;        // only the active tab's own bar
            final long now = android.os.SystemClock.uptimeMillis();
            final long base = Math.max(t.uxCommitAt, t.uxDarkAt);
            return now < base + 400L;                  // usable still in the future
        } catch (Throwable ignored) {
            return false;
        }
    }

    /** the ready poll: the visually-usable point is max(finish,""",
     1, "ba-bar-poll-methods")

# ---- T3: runWebDarkPass — the E2 commit-door stand-down
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            try { assertWebScheme(view, url, "commit"); }
            catch (Throwable ignored) {}""",
     """            try { assertWebScheme(view, url, "commit"); }
            catch (Throwable ignored) {}
            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG'S COMMIT DOOR (the
            // bake-off's device half — the honest question the desktop
            // lab could never answer: WebContentsForceDark is
            // Android-WebView-only, the beta67 lab's structural
            // negative). When the debug pref is ON, the NATIVE darkener
            // owns the paint and this door — the whole E1 cascade behind
            // it: the off-clear, the probes, the settle, the watch, the
            // dedup, the verdict writes — STANDS DOWN. The allowed-bit
            // re-assert rides applyWebDark (allowed(true) for a
            // resolved-dark host whose learned verdict is not
            // native-dark; a native-dark verdict keeps allowed(false) —
            // the site's own dark, no double-dark); the verdict cache
            // never learns under the native paint (an E2-era verdict
            // would poison E1 when the owner flips back — every cache
            // write lives behind this return). The e2 line names the
            // state once per host per session; OFF (the default) never
            // reaches this gate.
            if (prefs.darkEngineE2()) {
                try {
                    Tab et = tabOf(view);
                    if (et != null) et.applyWebDark(BrowserActivity.this, view);
                } catch (Throwable ignored) {}
                try {
                    if (darkE2Logged.add(host)) {
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark e2 host=" + host + " engine=algdark");
                    }
                } catch (Throwable ignored) {}
                return;
            }""",
     1, "ba-runWebDarkPass-e2")

# ---- T3: buildCosmeticPayload — the dark riders stand down under E2
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            if (siteDarkNow(host)) {
                String dj = MediaHook.darkSchemeJs();""",
     """            // v1.4.37-beta70 (T3) — the E2 stand-down at the payload's
            // dark half: the scheme ask + the doc-start seed are E1
            // machinery (Chromium's native darkener owns the paint —
            // its own scheme handling, no injection, no first-paint
            // sheet); the cosmetic/scriptlet/boost riders below are
            // dark-independent and keep riding (byte-identical payload
            // minus the dark riders — the signature re-registers on the
            // flip through the arm doors).
            if (siteDarkNow(host) && !prefs.darkEngineE2()) {
                String dj = MediaHook.darkSchemeJs();""",
     1, "ba-buildCosmeticPayload-e2")

# ---- T3: darkInvertNow — the force-apply guards itself
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """            noteUxDark(w, true);   // v1.4.37-beta68 (T1): the FORCE APPLY (darkInvertNow's own)
            w.evaluateJavascript(MediaHook.cssInjectOnce(""",
     """            // v1.4.37-beta70 (T3) — THE E2 STAND-DOWN (belt-and-braces:
            // every caller is gated at its own door — the runWebDarkPass
            // e2 gate, the sweep's e2 branch, applySiteDarkNow's — but
            // the engine's one and only FORCE-APPLY method guards
            // ITSELF: under the device-leg toggle the native darkener
            // owns the paint and NOTHING of E1 lands).
            if (prefs.darkEngineE2()) return;
            noteUxDark(w, true);   // v1.4.37-beta68 (T1): the FORCE APPLY (darkInvertNow's own)
            w.evaluateJavascript(MediaHook.cssInjectOnce(""",
     1, "ba-darkInvertNow-e2")

# ---- T3: darkApplyOrHold — the probe/apply door guards itself
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """    protected void darkApplyOrHold(final WebView w, final String host, final String src) {
        try {
            w.evaluateJavascript(MediaHook.darkIsNowJs(), res -> {""",
     """    protected void darkApplyOrHold(final WebView w, final String host, final String src) {
        // v1.4.37-beta70 (T3) — THE E2 STAND-DOWN: the native-dark-aware
        // apply door is E1 machinery — under the device-leg toggle the
        // native darkener owns the paint (no probe, no sheet, no walk;
        // the allowed-bit re-assert rides applyWebDark at the doors).
        if (prefs.darkEngineE2()) return;
        try {
            w.evaluateJavascript(MediaHook.darkIsNowJs(), res -> {""",
     1, "ba-darkApplyOrHold-e2")

# ---- T3: the sweep's e2 branch (a mid-session flip strips E1 live)
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """                        if (siteDarkNow(host)) {
                            darkApplyOrHold(t.web, host, "sweep");
                        } else {""",
     """                        if (prefs.darkEngineE2()) {
                            // v1.4.37-beta70 (T3) — THE SWEEP'S E2 HALF: the
                            // debug pref is ON — strip whatever E1 paint the
                            // live documents carry (a mid-session flip never
                            // leaves the filter sheet standing under the
                            // native darkener), re-assert the allowed-bit
                            // law (applyWebDark), re-arm the doc-start
                            // registration (the e2-gated payload drops the
                            // dark riders), and move on — no probe, no
                            // sheet, no walk, no verdict writes.
                            try {
                                t.applyWebDark(this, t.web);
                            } catch (Throwable ignored) {}
                            t.web.evaluateJavascript(
                                    MediaHook.darkClearJs(), null);
                            try {
                                armCosmeticDocStart(t.web, t.url);
                            } catch (Throwable ignored) {}
                        } else if (siteDarkNow(host)) {
                            darkApplyOrHold(t.web, host, "sweep");
                        } else {""",
     1, "ba-sweep-e2")

# ---- T3: the site-toggle door's e2 branch
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """                        if (on) darkApplyOrHold(t.web, th, "site-toggle");
                        else {""",
     """                        if (prefs.darkEngineE2()) {
                            // v1.4.37-beta70 (T3) — the toggle door under
                            // the device leg: the site's resolution moved —
                            // applyWebDark re-asserts the allowed bit from
                            // the FRESH resolution; any E1 paint the live
                            // document carried rides out; the re-armed
                            // doc-start carries no dark riders.
                            try {
                                t.applyWebDark(this, t.web);
                            } catch (Throwable ignored) {}
                            t.web.evaluateJavascript(
                                    MediaHook.darkClearJs(), null);
                            try {
                                armCosmeticDocStart(t.web, t.url);
                            } catch (Throwable ignored) {}
                        } else if (on) darkApplyOrHold(t.web, th, "site-toggle");
                        else {""",
     1, "ba-applySiteDarkNow-e2")

# ---- T3: the e2 diag dedupe set
edit("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
     """    // uxReadyVals carries the session's emitted ready deltas for the
    // summary's uxReadyMed (capped 256, oldest dropped).""",
     """    // uxReadyVals carries the session's emitted ready deltas for the
    // summary's uxReadyMed (capped 256, oldest dropped).
    // v1.4.37-beta70 (T3) — the e2 diag's per-host dedupe (once per host
    // per session, the darkInstantLogged family).
    private final java.util.HashSet<String> darkE2Logged = new java.util.HashSet<>();""",
     1, "ba-darkE2Logged")

# ============================================================ FilterEngine.java
# T2: the ad-probe (the live-blocking proof at every filters-ready)
edit("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java",
     """            try {
                Diag.log(c, "filters ready rules=" + ruleCount
                        + " ms=" + (System.currentTimeMillis() - t0)
                        + " gen=" + generation + pssMb()
                        + " preset=" + sPreset
                        + (lightStage ? " stage=light" : ""));
            } catch (Throwable ignored) {}""",
     """            try {
                Diag.log(c, "filters ready rules=" + ruleCount
                        + " ms=" + (System.currentTimeMillis() - t0)
                        + " gen=" + generation + pssMb()
                        + " preset=" + sPreset
                        + (lightStage ? " stage=light" : ""));
            } catch (Throwable ignored) {}
            // v1.4.37-beta70 (T2) — THE AD-PROBE (the live-blocking
            // proof the field log never had): the beta69 consult fix
            // made the engine's verdicts REACH the tally — the owner's
            // adblock-ON re-test now needs the honest in-app read:
            // doubleclick.net + googlesyndication.com probed through
            // the LIVE engine at every filters-ready (blocked>0 proves
            // the parse blocks ads whatever the page-side Service-
            // Worker shapes do; 0/2 names a list-state corpse on the
            // spot — a missing/stale list, an over-thin preset). Pure
            // local verdicts, no network, no page context — the
            // classic ||host^ rules are party-agnostic. The light-stage
            // ready honestly reads its subset (peterlowe's doubleclick
            // class) and the full parse's line completes the pair.
            try {
                int adp = 0;
                if (this.blocked("https://doubleclick.net/",
                        "", Type.OTHER, null)) adp++;
                if (this.blocked("https://www.googlesyndication.com/",
                        "", Type.OTHER, null)) adp++;
                Diag.log(c, "adprobe blocked=" + adp + "/2"
                        + " preset=" + sPreset
                        + (lightStage ? " stage=light" : ""));
            } catch (Throwable ignored) {}""",
     1, "fe-adprobe")

# ============================================================ build.gradle
edit("app/build.gradle",
     """        versionCode 216
        versionName "1.4.37-beta69\"""",
     """        versionCode 217
        versionName "1.4.37-beta70\"""",
     1, "gradle-version")

print(f"\n{edits_applied} edits applied cleanly")
