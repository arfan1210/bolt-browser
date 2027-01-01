#!/usr/bin/env python3
"""beta72_edits.py — v1.4.37-beta72 THE NATIVE-DARK PROMOTION + THE
TOUCH-DROP DIAGNOSTIC ROUND's exact-anchor edits (the brain's beta72
brief @ b2d13b9, applied verbatim; the anti-recycle evidence — every
anchor asserts itself once against the live file before the edit lands).

T1 THE MAJOR LEVER — the E2 native darkener promoted to DEFAULT,
VERDICT-GATED (the owner's E2 device read validated the paint: Bolt
33.13 s vs Via 29.87 s, cricinfo FASTER; the E1 filter engine was the
~15 s culprit):
 (a) Prefs.darkEngineE2 default ON (the promotion).
 (b) runWebDarkPass's E2 branch gains THE VERDICT-LEARNING LEG: the
     probe runs ONLY for a still-unlearned host, the born verdict rides
     BOTH stores (session + disk), and the allowed-bit re-asserts
     against the fresh verdict in-document (the first-visit heal). The
     E1 paint legs stay stood down (the paint is native).
 (c) Tab.applyWebDark's gate comment re-points to the promotion (the
     allowed-bit law itself is byte-identical).
 (d) Appearance: the E2 device-test switch becomes THE ENGINE CHOICE
     row (Native default / Classic E1 fallback — the 2-tap law); the
     toggle diag + the webGen live sweep keep riding.
T2 THE RESPONSIVENESS PINPOINT — the touch-drop diagnostic
(measurement-only; NO blind touch fix):
 (e) the tdrop fields + the touchDrop* methods (the tap-shape gate,
     the ~800 ms window, the -1 line + the late-nav delayed-click line,
     the kb/load/renderer context at the DOWN);
 (f) dispatchTouchEvent's DOWN + UP legs + onPageStarted's NAV leg;
 (g) THE VIEWPORT-META RECORD per nav (the double-tap-zoom correlation).
+ versionCode 219 / versionName 1.4.37-beta72 + the About [0] slide."""
import sys

BA_P = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
TB_P = "app/src/main/java/com/bolt/browser/core/Tab.java"
PR_P = "app/src/main/java/com/bolt/browser/util/Prefs.java"
AP_P = "app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java"
GR_P = "app/build.gradle"
ST_P = "app/src/main/res/values/strings.xml"


def edit(path, old, new, name):
    src = open(path, encoding="utf8").read()
    if old not in src:
        if new in src:
            print(f"skip [{name}] (already applied)")
            return
        print(f"ANCHOR MISSING [{name}] in {path}")
        sys.exit(1)
    if src.count(old) != 1:
        print(f"ANCHOR NOT UNIQUE ({src.count(old)}x) [{name}] in {path}")
        sys.exit(1)
    open(path, "w", encoding="utf8").write(src.replace(old, new, 1))
    print(f"ok  [{name}] {path}")


# ---- T1 (a): Prefs.darkEngineE2 — the promotion (default ON) ----
edit(PR_P,
     """    /** v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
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
     """    /** v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
     *  bake-off's device half). v1.4.37-beta72 (T1) — THE PROMOTION:
     *  the owner's E2 device read validated the native paint (Bolt
     *  33.13 s vs Via 29.87 s — cricinfo FASTER than Via; the E1
     *  filter engine was the ~15 s culprit), so the NATIVE Chromium
     *  darkener (setAlgorithmicDarkeningAllowed) is the DEFAULT —
     *  VERDICT-GATED, never blind: it owns the web paint for every
     *  resolved-dark host whose learned verdict is not native-dark
     *  while the verdict probe KEEPS LEARNING under the native paint
     *  (session + disk) — a NEW native-dark host heals after its
     *  first visit (the named trade: one brief first-visit
     *  double-dark). The E1 filter cascade (the doc-start seed, the
     *  commit-door paint chain, the settle/watch/dedup probes, the
     *  late re-probe, the lightresidue walks) stands DOWN — zero JS,
     *  zero settle tail (the per-page overhead the bake-off named:
     *  z.ai usable 5.4 s under engine=filter). Classic (the E1 filter
     *  engine, the beta71 default) stays reachable in Appearance's
     *  engine-choice row (the 2-tap law); a flip bumps the webGen
     *  live-sweep channel. */
    public boolean darkEngineE2() { return b("darkEngineE2", true); }""",
     "T1(a) Prefs: the E2 default flips ON (the promotion, verdict-gated)")

# ---- T1 (b): runWebDarkPass's E2 branch — THE VERDICT-LEARNING LEG ----
edit(BA_P,
     """            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG'S COMMIT DOOR (the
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
     """            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG'S COMMIT DOOR (the
            // bake-off's device half — the honest question the desktop
            // lab could never answer: WebContentsForceDark is
            // Android-WebView-only, the beta67 lab's structural
            // negative). v1.4.37-beta72 (T1) — THE PROMOTION'S LEARNING
            // LAW: when the engine is Native (the default now) the
            // NATIVE darkener owns the PAINT and the E1 paint cascade
            // behind this door — the settle, the watch, the dedup —
            // STANDS DOWN, but the VERDICT PROBE STILL LEARNS (the
            // E2-trap guard): darkIsNowJs reads the page's OWN computed
            // paint (the native darkener's filter rides the compositor —
            // getComputedStyle never sees it), so the E2-era verdict is
            // the site's own native-dark-vs-light truth, never poisoned,
            // and the allowed-bit re-reads it at the re-assert below: a
            // NEW native-dark host's first visit paints double-dark
            // briefly (the named trade) then heals when the born verdict
            // flips allowed(false); a light host's verdict keeps
            // allowed(true) — the native paint stands. The allowed-bit
            // re-assert rides applyWebDark (allowed(true) for a
            // resolved-dark host whose learned verdict is not
            // native-dark; a native-dark verdict keeps allowed(false) —
            // the site's own dark, no double-dark). The e2 line names
            // the state once per host per session.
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
                // v1.4.37-beta72 (T1) — THE VERDICT-LEARNING LEG (the
                // E2-trap guard the promotion rides): the probe runs
                // ONLY for a still-unlearned host (no session verdict,
                // no disk verdict — the first-visit chain stays, the
                // verdict must be born); the born verdict rides BOTH
                // stores and the allowed-bit re-asserts against it right
                // here (the in-document heal). The E1 paint legs (the
                // inversion sheet, the settle, the watch, the walks)
                // never run under the native engine.
                try {
                    if (siteDarkNow(host)) {
                        final String ck = darkCacheKey(host, base);
                        Boolean e2vc;
                        synchronized (darkVerdictCache) {
                            e2vc = darkVerdictCache.get(ck);
                        }
                        if (e2vc == null) e2vc = darkVerdictDiskGet(ck);
                        if (e2vc == null) {
                            view.evaluateJavascript(
                                    MediaHook.darkIsNowJs(), ev -> {
                                try {
                                    boolean nativeDark = "1".equals(
                                            ev == null ? "0" : ev.replace("\\"", ""));
                                    // the pin law rides the E2 probe too
                                    // (a pinned host's verdict writes LIGHT —
                                    // the darkener stays forced on it)
                                    if (nativeDark && darkPinnedForce(host)) {
                                        nativeDark = false;
                                    }
                                    synchronized (darkVerdictCache) {
                                        darkVerdictCache.put(ck, nativeDark);
                                    }
                                    darkVerdictDiskPut(ck, nativeDark);
                                    // the allowed-bit re-reads the BORN
                                    // verdict: a native-dark host's own
                                    // paint takes over (the first-visit
                                    // heal, in-document)
                                    try {
                                        Tab vt = tabOf(view);
                                        if (vt != null) {
                                            vt.applyWebDark(
                                                    BrowserActivity.this, view);
                                        }
                                    } catch (Throwable ignored) {}
                                } catch (Throwable ignored) {}
                            });
                        }
                    }
                } catch (Throwable ignored) {}
                return;
            }""",
     "T1(b) BA: the E2 branch gains the verdict-learning leg")

# ---- T1 (c): Tab.applyWebDark's gate comment — the promotion ----
edit(TB_P,
     """            // owner's device is the only honest proof). When the debug
            // pref darkEngineE2 is ON and THIS url resolves site-dark,""",
     """            // owner's device is the only honest proof). v1.4.37-beta72
            // (T1) — THE PROMOTION: Native is the DEFAULT engine now
            // (the owner's device read validated the paint). When
            // darkEngineE2 is ON and THIS url resolves site-dark,""",
     "T1(c) Tab: the gate comment re-points to the promotion")

edit(TB_P,
     """            // survives processes). OFF (the default) keeps the
            // byte-identical E1 opt-OUT (the v1.3.91 law stands).""",
     """            // survives processes). Classic (E1, the beta71 default)
            // keeps the byte-identical E1 opt-OUT (the v1.3.91 law
            // stands).""",
     "T1(c) Tab: the OFF-default line re-points to Classic")

# ---- T1 (d): Appearance — THE ENGINE CHOICE row (the 2-tap law) ----
edit(AP_P,
     """        // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
        // bake-off's device half; a DEBUG row, default OFF): when ON, the
        // native Chromium darkener owns the web paint for every
        // resolved-dark site whose learned verdict is not native-dark
        // (the E1 filter cascade stands down — zero JS, zero settle
        // tail — the per-page overhead the bake-off named). The owner
        // flips it for a ten-minute read: images intact, no double-dark,
        // no flash, fps>=55 — the desktop lab cannot engage
        // WebContentsForceDark (Android-WebView-only), so the device is
        // the only honest proof. OFF keeps the filter engine
        // (byte-identical E1); a flip live-sweeps the tabs (webGen).
        LinearLayout e2Row = rowWithSwitch("Native dark engine (device test)",
                "A ten-minute device test of the native darkening engine. "
                + "Off (default): the current filter engine. On: Chromium "
                + "darkens pages itself — testing whether it is faster and "
                + "smoother. Watch images, double-darkening and flashes, "
                + "then report",
                prefs.darkEngineE2(),
                on -> {
                    prefs.set("darkEngineE2", on);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "dark e2 toggle on=" + (on ? 1 : 0));
                    } catch (Throwable ignored) {}
                    // the LIVE channel: the resume sweep strips E1's paint
                    // + re-asserts the allowed bit + re-arms the payloads
                    Fx.webGen++;
                });
        list.addView(e2Row);""",
     """        // v1.4.37-beta72 (T1) — THE ENGINE CHOICE (the promotion): the
        // owner's E2 device read validated the native paint (Bolt
        // 33.13 s vs Via 29.87 s — near parity, cricinfo FASTER; the
        // E1 filter engine was the ~15 s culprit), so NATIVE is the
        // DEFAULT. The row rides the 2-tap law: ONE tap here cycles the
        // engine — Native (Chromium darkens pages itself, verdict-gated:
        // a new native-dark site briefly double-darkens once then heals
        // — the verdict keeps learning; zero JS, zero settle tail) /
        // Classic (the E1 filter engine, the beta71 default — the
        // fallback the owner reaches in one tap). The flip live-sweeps
        // the tabs (webGen); the toggle diag + the per-host 'dark e2'
        // line keep riding.
        final TextView e2Val = new TextView(this);
        e2Val.setTextColor(Fx.accentText(this));
        e2Val.setTextSize(13);
        e2Val.setTypeface(com.bolt.browser.util.Ui.medium());
        e2Val.setMaxLines(1);
        e2Val.setText(prefs.darkEngineE2() ? "Native" : "Classic");
        LinearLayout e2Row = new LinearLayout(this);
        e2Row.setOrientation(LinearLayout.HORIZONTAL);
        e2Row.setGravity(Gravity.CENTER_VERTICAL);
        e2Row.setBackground(Fx.cardBg(this, 0));
        e2Row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14));
        LinearLayout.LayoutParams e2lp = new LinearLayout.LayoutParams(-1, -2);
        e2lp.topMargin = Fx.dp(this, 4);
        e2Row.setLayoutParams(e2lp);
        LinearLayout e2col = new LinearLayout(this);
        e2col.setOrientation(LinearLayout.VERTICAL);
        TextView e2t = new TextView(this);
        e2t.setText("Dark engine");
        e2t.setTextSize(16);
        e2t.setTextColor(Fx.txt(this));
        e2col.addView(e2t, new LinearLayout.LayoutParams(-1, -2));
        TextView e2s = new TextView(this);
        e2s.setText("Native (default): the browser engine darkens pages "
                + "itself — the ~15 s load win. A new dark site briefly "
                + "double-darkens once, then heals (the verdict learns). "
                + "Classic: the filter engine (the beta71 default). Tap "
                + "to switch");
        e2s.setTextSize(13);
        e2s.setTextColor(Fx.dim(this));
        e2col.addView(e2s, new LinearLayout.LayoutParams(-1, -2));
        e2Row.addView(e2col, new LinearLayout.LayoutParams(0, -2, 1f));
        e2Row.addView(e2Val, new LinearLayout.LayoutParams(-2, -2));
        e2Row.setOnClickListener(v -> {
            try {
                boolean on = !prefs.darkEngineE2();
                prefs.set("darkEngineE2", on);
                e2Val.setText(on ? "Native" : "Classic");
                try {
                    com.bolt.browser.util.Diag.log(this,
                            "dark e2 toggle on=" + (on ? 1 : 0));
                } catch (Throwable ignored) {}
                // the LIVE channel: the resume sweep strips E1's paint
                // + re-asserts the allowed bit + re-arms the payloads
                Fx.webGen++;
            } catch (Throwable ignored) {}
        });
        list.addView(e2Row);""",
     "T1(d) Appearance: the engine-choice row (Native default / Classic E1)")

# ---- T2 (e): the tdrop fields (beside the touch-latency probe's own) ----
edit(BA_P,
     """    private volatile long touchProbeDownAt = 0L;

    /** arm the one-shot DOWN->first-frame measurement (Robolectric-safe:
     *  a single post, never a standing loop). */""",
     """    private volatile long touchProbeDownAt = 0L;

    // v1.4.37-beta72 (T2) — THE TOUCH-DROP DIAGNOSTIC (measurement-only;
    // no behavior change rides this round): a TAP-shape DOWN on the
    // ACTIVE tab's own WebView snapshots the context (the keyboard
    // state, the tab's load phase, the renderer-busy proxy = the
    // document load window in flight — Java cannot read the renderer's
    // own queue, the named-suspect window is the honest proxy; the next
    // field log decides) and watches ~800 ms for a click/navigation to
    // answer it. A tap that yields NO nav in the window logs
    // 'touch drop host=<base> kb=<0|1> load=<phase>
    // renderer=<busy|idle> downToNav=-1' (the dropped-touch class the
    // owner named: "I had to click multiple times and retries to
    // ensure the touch was registered"); a nav arriving LATE (the
    // window .. ~4 s) logs the same line with its ms (the
    // renderer-busy / delayed-click class — the tap reached the page,
    // the page answered late). The tap-shape gate (UP within ~250 ms +
    // little travel) keeps scrolls/flings/long-presses silent; the
    // pending state dies at the next DOWN and never outlives ~4 s (a
    // later unrelated nav can never misattribute). Paired with the
    // touch-latency probe (the main-thread leg) + the per-nav
    // viewport-meta record (the double-tap-zoom correlation) the next
    // field log names the cause; the FIX rides beta73 — no blind touch
    // fix this round.
    private WebView tdropView = null;      // the pending tap's view (the active tab's own)
    private long tdropAt = 0L;             // the tap's DOWN instant
    private float tdropX = 0f, tdropY = 0f;
    private int tdropKb = 0;               // the keyboard state at the DOWN
    private String tdropHost = "", tdropPhase = "none", tdropRenderer = "idle";
    private long tdropNavAt = 0L;          // a nav on the pending view within the window
    private long tdropFiredAt = 0L;         // the -1 line's own stamp

    /** arm the one-shot DOWN->first-frame measurement (Robolectric-safe:
     *  a single post, never a standing loop). */""",
     "T2(e) BA: the tdrop fields (beside the touch-latency probe)")

# ---- T2 (e cont): the touchDrop* methods (after the latency probe) ----
edit(BA_P,
     """    private void frameSamplerDisarm() {""",
     """    /** v1.4.37-beta72 (T2) — the touch-drop diagnostic's DOWN leg:
     *  the hit-rect test names the ACTIVE tab's own WebView (raw
     *  screen coordinates — container-agnostic); the context snapshot
     *  rides the tab's own ux-nav fields at the DOWN instant. */
    private void touchDropNoteDown(android.view.MotionEvent e) {
        try {
            tdropView = null; tdropAt = 0L; tdropNavAt = 0L; tdropFiredAt = 0L;
            Tab at = activeTab();
            if (at == null || at.web == null) return;
            int[] loc = new int[2];
            at.web.getLocationOnScreen(loc);
            float rx = e.getRawX(), ry = e.getRawY();
            if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()
                    || ry < loc[1] || ry >= loc[1] + at.web.getHeight()) return;
            tdropView = at.web;
            tdropAt = android.os.SystemClock.uptimeMillis();
            tdropX = e.getX(); tdropY = e.getY();
            tdropKb = keyboardLikelyOpen() ? 1 : 0;
            tdropHost = com.bolt.browser.util.Fx.baseDomain(
                    com.bolt.browser.util.Fx.hostOf(
                            at.url == null ? "" : at.url));
            tdropPhase = uxPhaseWord(at);
            tdropRenderer = (at.loadingNow
                    || (at.uxStartAt > 0L && at.uxFinishAt <= 0L))
                    ? "busy" : "idle";
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta72 (T2) — the tap-shape gate's UP leg: only a DOWN
     *  answered by an UP within ~250 ms with little travel (a TAP, not
     *  a scroll/fling/long-press) arms the drop check at ~800 ms. */
    private void touchDropNoteUp(android.view.MotionEvent e) {
        try {
            if (tdropAt <= 0L || tdropView == null) return;
            long upAt = android.os.SystemClock.uptimeMillis();
            float dx = Math.abs(e.getX() - tdropX), dy = Math.abs(e.getY() - tdropY);
            if (upAt - tdropAt > 250L || dx > 40f || dy > 40f) {
                tdropAt = 0L;          // a scroll/drag/long-press — not a tap
                return;
            }
            final long myDown = tdropAt;
            ui.postDelayed(() -> touchDropCheck(myDown), 800L);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta72 (T2) — the drop line itself: no click/nav within
     *  the ~800 ms window names the dropped-touch class; the ~3.2 s
     *  late window after it catches the DELAYED click (the
     *  renderer-busy suspect) as a nav with downToNav=<ms>, then the
     *  pending state dies for good (never a misattributed late nav). */
    private void touchDropCheck(long myDown) {
        try {
            if (tdropAt != myDown || tdropView == null) return;
            if (tdropNavAt > 0L) return;              // the nav answered in the window
            tdropFiredAt = android.os.SystemClock.uptimeMillis();
            com.bolt.browser.util.Diag.log(BrowserActivity.this,
                    "touch drop host=" + tdropHost
                    + " kb=" + tdropKb
                    + " load=" + tdropPhase
                    + " renderer=" + tdropRenderer
                    + " downToNav=-1");
            ui.postDelayed(() -> {
                if (tdropAt == myDown) tdropAt = 0L;  // the pending expires
            }, 3200L);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta72 (T2) — the NAV leg: a nav on the pending tap's
     *  own view answers it — inside the window silently (a clean
     *  gesture stays silent, the probe family's own law), in the late
     *  window with the delayed line's own ms. */
    private void touchDropNoteNav(WebView view) {
        try {
            if (tdropAt <= 0L || tdropView == null || view != tdropView) return;
            long now = android.os.SystemClock.uptimeMillis();
            if (now - tdropAt <= 800L) {
                tdropNavAt = now;                     // clean — no line
                return;
            }
            if (tdropFiredAt > 0L) {
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "touch drop host=" + tdropHost
                        + " kb=" + tdropKb
                        + " load=" + tdropPhase
                        + " renderer=" + tdropRenderer
                        + " downToNav=" + (now - tdropAt) + " (late)");
            }
            tdropAt = 0L;                              // answered either way
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta72 (T2) — the kb= field's honest source: the IME
     *  covering >~1/6 of the decor view's height (the visible-frame
     *  compare — no focus guesswork). */
    private boolean keyboardLikelyOpen() {
        try {
            android.graphics.Rect r = new android.graphics.Rect();
            getWindow().getDecorView().getWindowVisibleDisplayFrame(r);
            int vh = getWindow().getDecorView().getHeight();
            return vh > 0 && (vh - r.height()) * 6 > vh;
        } catch (Throwable t) { return false; }
    }

    /** v1.4.37-beta72 (T2) — the load= field's phase word (the tab's
     *  own ux-nav timeline at the DOWN instant; the measurement
     *  layer's own vocabulary). */
    private String uxPhaseWord(Tab t) {
        try {
            if (t.uxStartAt <= 0L) return "none";
            if (t.loadingNow) return "loading";
            if (t.uxCommitAt <= 0L) return "start";
            if (t.uxFinishAt <= 0L) return t.uxBarAt > 0L ? "settle" : "commit";
            return "done";
        } catch (Throwable x) { return "none"; }
    }

    private void frameSamplerDisarm() {""",
     "T2(e) BA: the touchDrop* methods")

# ---- T2 (f): dispatchTouchEvent's DOWN + UP legs ----
edit(BA_P,
     """            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                armTouchLatencyProbe();
                // v1.4.37-beta68 (T1) — the ux-nav attribution's DOWN
                // stamp (the user's clock; a fresh stamp on the ACTIVE
                // tab's own view reads src=tap at onPageStarted).
                uxLastDownAt = android.os.SystemClock.uptimeMillis();
            }""",
     """            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                armTouchLatencyProbe();
                // v1.4.37-beta68 (T1) — the ux-nav attribution's DOWN
                // stamp (the user's clock; a fresh stamp on the ACTIVE
                // tab's own view reads src=tap at onPageStarted).
                uxLastDownAt = android.os.SystemClock.uptimeMillis();
                // v1.4.37-beta72 (T2) — the touch-drop diagnostic's DOWN
                // leg (measurement-only; taps fall through untouched).
                touchDropNoteDown(e);
            }""",
     "T2(f) BA: the dispatchTouchEvent DOWN leg")

edit(BA_P,
     """            if (act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL) {
                com.bolt.browser.core.WebPool.noteTouchActive(false);
            }""",
     """            if (act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL) {
                com.bolt.browser.core.WebPool.noteTouchActive(false);
                // v1.4.37-beta72 (T2) — the tap-shape gate closes at the
                // UP (a CANCEL is not a tap's answer).
                if (act == android.view.MotionEvent.ACTION_UP) {
                    touchDropNoteUp(e);
                }
            }""",
     "T2(f) BA: the dispatchTouchEvent UP leg")

# ---- T2 (f cont): onPageStarted's NAV leg ----
edit(BA_P,
     """        @Override
        public void onPageStarted(WebView view, String url, Bitmap favicon) {
            super.onPageStarted(view, url, favicon);""",
     """        @Override
        public void onPageStarted(WebView view, String url, Bitmap favicon) {
            super.onPageStarted(view, url, favicon);
            // v1.4.37-beta72 (T2) — the touch-drop diagnostic's NAV leg:
            // a nav on the pending tap's own view answers it (the view
            // match filters background-tab loads).
            touchDropNoteNav(view);""",
     "T2(f) BA: onPageStarted's NAV leg")

# ---- T2 (g): THE VIEWPORT-META RECORD per nav (at the commit door) ----
edit(BA_P,
     """            // The chain body + the run-token guard law: runWebDarkPass.
            runWebDarkPass(view, url);""",
     """            // The chain body + the run-token guard law: runWebDarkPass.
            runWebDarkPass(view, url);
            // v1.4.37-beta72 (T2) — THE VIEWPORT-META RECORD (per nav —
            // the double-tap-zoom correlation leg of the touch-drop
            // diagnostic): a page WITHOUT a strict width=device-width
            // viewport keeps the WebView's double-tap-zoom detection
            // armed — its ~300 ms hold on a single tap is a named
            // touch-drop suspect; the per-nav strictness line rides
            // beside the touch-drop lines so the next field log
            // correlates them directly (strict = device-width, loose =
            // a viewport meta without it, none = no meta).
            try {
                view.evaluateJavascript(
                        "(function(){try{var m=document.querySelector("
                        + "'meta[name=viewport]');if(!m)return 'none';"
                        + "var c=(m.getAttribute('content')||'');"
                        + "return /width\\\\s*=\\\\s*device-width/i.test(c)"
                        + "?'strict':'loose';}catch(e){return 'none'}})()",
                        vr -> {
                    try {
                        com.bolt.browser.util.Diag.log(
                                getApplicationContext(), "viewport host="
                                + com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(
                                                url == null ? "" : url))
                                + " meta=" + (vr == null ? "none"
                                : vr.replace("\\"", "")));
                    } catch (Throwable ignored) {}
                });
            } catch (Throwable ignored) {}""",
     "T2(g) BA: the viewport-meta record per nav")

# ---- the version pins ----
edit(GR_P,
     """        versionCode 218
        versionName "1.4.37-beta71\"""",
     """        versionCode 219
        versionName "1.4.37-beta72\"""",
     "versionCode 219 / versionName 1.4.37-beta72")

# ---- the About [0] slide ----
edit(ST_P,
     """        <!-- v1.4.37-beta71 lands at [0]; the real 1.4.37 keeps its slide -->""",
     """        <!-- v1.4.37-beta72 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta72|Dark pages now use the browser core\\'s own darkening instead of our CSS-filter engine — the biggest speed win yet: dark-mode browsing is now near parity with Via (one heavy site even loads faster than Via). Sites that already have their own dark mode are detected and left alone (a brand-new dark site may look doubly dark for one first visit, then heals). The old filter engine remains a one-tap fallback in Appearance. Also added: a touch diagnostic that logs when a tap does not register (page state, keyboard, load phase) to pinpoint the \\\"had to tap multiple times\\\" issue — the fix rides the next beta. Please report how it looks.</item>
        <!-- v1.4.37-beta71 slid to [1]; the real 1.4.37 keeps its slide -->""",
     "the About entry: beta72 at [0], beta71 slid to [1]")

print("beta72_edits: ALL EDITS LANDED")

# ---- the About comment slot bumps (the displaced-comment convention) ----
edit(ST_P,
     """        <!-- v1.4.37-beta70 lands at [1]; the real 1.4.37 keeps its slide -->""",
     """        <!-- v1.4.37-beta70 slid to [2]; the real 1.4.37 keeps its slide -->""",
     "the About comment: beta70 [1] -> [2]")

edit(ST_P,
     """        <!-- v1.4.37-beta69 lands at [2]; the real 1.4.37 keeps its slide -->""",
     """        <!-- v1.4.37-beta69 slid to [3]; the real 1.4.37 keeps its slide -->""",
     "the About comment: beta69 [2] -> [3]")

print("beta72_edits: ALL EDITS LANDED (incl. the comment slot bumps)")
