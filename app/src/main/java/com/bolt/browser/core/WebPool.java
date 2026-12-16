package com.bolt.browser.core;

import android.content.Context;
import android.content.MutableContextWrapper;
import android.webkit.WebView;

/**
 * v1.4.13 — THE WEBVIEW PRE-WARM POOL (the report: "creating a new WebView
 * from scratch blocks the CPU for ~300 ms, causing a micro-stutter when
 * opening new tabs").
 *
 * THE MECHANIC: BoltApp.onCreate POSTS a spare WebView construction 250 ms
 * out (main thread — WebViews demand a Looper thread, and a background-
 * constructed one could never be attached from main). By then the first
 * activity has painted and the ~300 ms of provider load + AwContents
 * construction overlaps the user's eye settling on the omnibox instead of
 * stalling a tab switch. Tab.buildWeb TAKES the spare when it needs a
 * WebView and falls back to plain construction when the pool is empty —
 * the take is always non-blocking and never waits.
 *
 * THE CONTEXT LAW (why MutableContextWrapper): the spare must outlive the
 * activity it is built for (it is built before ANY activity exists), but a
 * WebView constructed on the APPLICATION context shows app-themed dialogs
 * and — the real corpse — an HTML <select multiple> AlertDialog cannot get
 * a window token from an application context (BadTokenException). So the
 * spare is constructed over a MutableContextWrapper carrying the app
 * context, and take() SWAPS the wrapper's base to the caller's real
 * context before handing it over: after the swap the WebView reads exactly
 * like one constructed with that context. (The phoenix path in
 * MediaControlService already builds WebViews on the application context
 * — the swap is a no-op shape there.)
 *
 * THE RULES that keep this safe:
 *  - main thread only (prewarm, take and refill); the pool is one slot,
 *    process-local, and synchronized anyway for belt and braces;
 *  - the spare is NEVER attached to any view hierarchy while it waits;
 *  - ONE spare at a time — the pool is a stutter damper, not a tab cache
 *    (an idle, never-loaded WebView holds no renderer; its cost is the
 *    one-time provider warm, which is exactly the cost we want prepaid);
 *
 * v1.4.37-beta2 (P2) — THE REFILL LAW (the field: "the new-tab stutter
 * RETURNS after the first tab"). The v1.4.13 pool pre-warmed ONCE per
 * process: take() DRAINED the slot forever (the old rule text said it
 * plainly), so tab #2+ paid the ~300 ms main-thread construction stutter
 * again — the exact corpse the pool existed to dam. Now EVERY take()
 * re-arms a refill ~1.5 s later (idle — the new tab's own construction
 * finished, the user is settling on the page, the main thread has
 * nothing else pending):
 *  - main thread, one slot, idempotent (a pending refill re-arms; a
 *    spare already present is a no-op);
 *  - the refill is SKIPPED while a memory trim >= MODERATE is live or
 *    the device is low-RAM (a trim storm must never GROW the pool —
 *    the trim law's shape, applied to the damper);
 *  - diag: "web pool take=hit|miss prewarmMs=/refillMs=" — hit names
 *    whether the take won the spare; prewarmMs/refillMs carry the last
 *    recorded construction costs (the stutter's evidence channel).
 */
public final class WebPool {

    /** package-visible for the beta41 Robolectric context-law probe
     *  (SchemeContextTest reads whether a spare ever armed — an
     *  unsupported-WebView environment skips the pool leg honestly). */
    static WebView spare;
    /** v1.4.37-beta35 (P4/P8) — the spare's construction scheme (THE
     *  SCHEME-TRUTH LAW: the AwContents reads uiMode at construction —
     *  a spare born night reports prefers-color-scheme dark; a take
     *  wanting the OTHER scheme honestly declines it). */
    private static boolean spareNight = false;
    /** the application context the spare builds on (set by prewarm). */
    private static Context appCtx;
    /** the refill clock (main thread — the same thread prewarm/take run). */
    private static final android.os.Handler refillH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    /** v1.4.37-beta2 — the refill arm delay (idle after a take). */
    private static final long REFILL_DELAY_MS = 1500L;
    /** the last recorded construction costs (the diag's evidence). */
    public static volatile long lastPrewarmMs = -1;
    private static long lastRefillMs = -1;
    /** the live trim level (>= MODERATE suspends the refill). */
    private static volatile int lastTrimLevel = 0;
    private static volatile boolean lowRam = false;

    private WebPool() {}

    /** build the spare (main thread, once per process; idempotent).
     *  v1.4.37-beta4 (P7) — THE CONTENTION GUARD: a trim >= MODERATE
     *  inside the last 2 s SKIPS the prewarm (the field's prewarmMs=2223
     *  main-thread block was this same construction fighting a trim
     *  storm); the worst case is logged and the pool stays empty (the
     *  take's plain construction is the honest fallback; the refill
     *  re-arms later). */
    public static synchronized void prewarm(Context app) {
        if (spare != null) return;
        if (com.bolt.browser.BoltApp.lastTrimAtMs > 0
                && android.os.SystemClock.elapsedRealtime()
                        - com.bolt.browser.BoltApp.lastTrimAtMs < 2000L) {
            try {
                com.bolt.browser.util.Diag.log(app,
                        "web pool prewarm skip trim contention");
            } catch (Throwable ignored) {}
            return;
        }
        long t0 = android.os.SystemClock.elapsedRealtime();
        try {
            appCtx = app.getApplicationContext();
            try {
                lowRam = ((android.app.ActivityManager) appCtx
                        .getSystemService(Context.ACTIVITY_SERVICE))
                        .isLowRamDevice();
            } catch (Throwable ignored) {}
            // v1.4.37-beta35 (P4/P8) — the spare is born with the app's
            // CURRENT webDark scheme (the default resolution for hosts
            // without per-site overrides — a dark-browser session's takes
            // mostly match; a mismatched take declines and the caller's
            // plain construction carries its own scheme).
            boolean night = false;
            try { night = com.bolt.browser.util.Prefs.get(appCtx).webDark(); }
            catch (Throwable ignored) {}
            spareNight = night;
            spare = new com.bolt.browser.ui.BoltWeb(
                    new MutableContextWrapper(
                            com.bolt.browser.core.Tab.nightCfgContext(appCtx, night)));
            // v1.4.37-beta40 (P1) — the spare's construction joins the
            // webview= scheme-line shape (the brief: webview= on scheme
            // lines; the born renderer bit rides it).
            try {
                com.bolt.browser.util.Diag.log(appCtx, "webview= door=spare scheme="
                        + (night ? "night" : "day")
                        + " renderer=" + (night ? 1 : 0)
                        + " algdark_supported="
                        + (com.bolt.browser.core.Tab.algDarkeningSupported() ? 1 : 0));
            } catch (Throwable ignored) {}
            lastPrewarmMs = android.os.SystemClock.elapsedRealtime() - t0;
        } catch (Throwable t) {
            spare = null;   // a WebView that fails to construct must not poison the slot
        }
    }

    /**
     * Take the spare for a real owner (main thread). Returns null when the
     * pool is empty — the caller falls back to plain construction; NEVER
     * waits, NEVER constructs on behalf of the caller.
     * v1.4.37-beta35 (P4/P8) — THE SCHEME-MATCH GATE: a take wanting the
     * other scheme (a per-site light override under a dark browser, or the
     * reverse) declines the spare honestly (the caller's plain
     * construction carries its own night-config context) — the spare stays
     * for the next matching take.
     */
    public static synchronized WebView take(Context real, boolean wantNight) {
        boolean hit = spare != null && spareNight == wantNight;
        WebView w = hit ? spare : null;
        if (hit) spare = null;
        if (w != null && real != null) {
            try {
                android.content.Context cur = w.getContext();
                if (cur instanceof MutableContextWrapper) {
                    // v1.4.37-beta40 (P1) — THE RAW-SWAP REFUTED ON 158/159:
                    // the base must swap to a context carrying the WANTED
                    // scheme's night bit, NOT the raw caller — a night-
                    // skinned caller swapped in raw re-flipped the renderer
                    // config on WebView 158/159 and the light-resolved
                    // sites' own prefers-color-scheme:dark CSS painted
                    // dark-on-dark (lightresidue sch=1 stub=0, the field's
                    // renderer-scheme leak). The take's scheme-match gate
                    // (beta35) was being ERASED by the swap below it.
                    ((MutableContextWrapper) cur).setBaseContext(
                            com.bolt.browser.core.Tab.nightCfgContext(
                                    real, wantNight));
                }
            } catch (Throwable ignored) {}
        }
        if (real != null && appCtx == null) {
            try { appCtx = real.getApplicationContext(); } catch (Throwable ignored) {}
        }
        // v1.4.37-beta2 (P2) — THE REFILL: every take re-arms the idle
        // refill (the stutter damper never goes empty for long again)
        try { refillSoon(); } catch (Throwable ignored) {}
        // v1.4.37-beta37 (P2) — the take line carries BOTH schemes now
        // (want= the tab's RESOLVED site-dark, spare= the born scheme):
        // the brief's own verify ask — "a light site NEVER takes a
        // NIGHT_YES pool spare" — is readable straight off the next field
        // log (want=light + spare=night answers scheme-miss, never hit;
        // take=hit with want=light means the spare itself was born light).
        try {
            com.bolt.browser.util.Diag.log(appCtx != null ? appCtx : real,
                    "web pool take=" + (hit ? "hit" : (spare != null ? "scheme-miss" : "miss"))
                            + " want=" + (wantNight ? "night" : "light")
                            + " spare=" + (spare != null
                                    ? (spareNight ? "night" : "light") : "-")
                            + " prewarmMs=" + lastPrewarmMs
                            + " refillMs=" + lastRefillMs);
        } catch (Throwable ignored) {}
        return w;
    }

    /** the scheme-less legacy take (any spare, either scheme). */
    public static synchronized WebView take(Context real) {
        if (spare == null) return null;
        return take(real, spareNight);
    }

    /**
     * v1.4.37-beta2 — arm the idle refill ~1.5 s from now (main thread,
     * idempotent: a pending arm is replaced). Safe from any thread — the
     * post lands on the main looper.
     */
    public static void refillSoon() {
        refillH.removeCallbacks(refillRun);
        refillH.postDelayed(refillRun, REFILL_DELAY_MS);
    }

    private static final Runnable refillRun = new Runnable() {
        @Override public void run() {
            refillNow();
        }
    };

    /** the refill body (main thread, one slot, never attached). */
    private static synchronized void refillNow() {
        if (spare != null) return;                      // idempotent
        if (lastTrimLevel >= 60) return;                // TRIM_MEMORY_MODERATE+: a trim storm never grows the pool
        if (lowRam) return;                             // the low-RAM floor
        if (appCtx == null) return;
        // v1.4.37-beta17 (P5) — THE BACKGROUND REFILL GUARD: opening a
        // tab then immediately leaving the app left the armed 1.5 s
        // refill building a ~300 ms WebView on an idle main thread — the
        // wake cost came out of the user's battery for nobody. The
        // foreground return re-arms it (BoltApp's lifecycle callback →
        // WebPool.onForeground).
        try {
            if (!com.bolt.browser.BoltApp.isAppForeground()) {
                com.bolt.browser.util.Diag.log(appCtx, "web pool refill skipped=background");
                return;
            }
        } catch (Throwable ignored) {}
        long t0 = android.os.SystemClock.elapsedRealtime();
        try {
            boolean night = false;
            try { night = com.bolt.browser.util.Prefs.get(appCtx).webDark(); }
            catch (Throwable ignored) {}
            spareNight = night;
            spare = new com.bolt.browser.ui.BoltWeb(
                    new MutableContextWrapper(
                            com.bolt.browser.core.Tab.nightCfgContext(appCtx, night)));
            // v1.4.37-beta40 (P1) — the refill's spare joins the webview=
            // scheme-line shape too (the born renderer bit rides it).
            try {
                com.bolt.browser.util.Diag.log(appCtx, "webview= door=spare scheme="
                        + (night ? "night" : "day")
                        + " renderer=" + (night ? 1 : 0)
                        + " algdark_supported="
                        + (com.bolt.browser.core.Tab.algDarkeningSupported() ? 1 : 0));
            } catch (Throwable ignored) {}
            lastRefillMs = android.os.SystemClock.elapsedRealtime() - t0;
        } catch (Throwable t) {
            spare = null;
        }
    }

    /** v1.4.37-beta17 (P5) — the foreground return re-arms the refill a
     *  skipped background arm never ran. */
    public static void onForeground() {
        try { refillSoon(); } catch (Throwable ignored) {}
    }

    /**
     * v1.4.37-beta2 — the trim hook (BoltApp.onTrimMemory forwards):
     * a MODERATE+ trim cancels the pending refill; a RUNNING level
     * below MODERATE re-arms it (the pressure passed).
     * v1.4.37-beta21 (P4, serial audit) — THE RE-ARM finally exists:
     * the old body only wrote lastTrimLevel, so the documented re-arm
     * never fired — after the FIRST MODERATE+ trim the refill guard
     * stayed engaged until some later sub-60 trim happened to lower
     * it (and Android sends those only on pressure changes), leaving
     * the pool permanently dry on devices that trim once and settle.
     * A below-MODERATE trim now actively re-arms the refill.
     */
    public static void onTrim(int level) {
        lastTrimLevel = level;
        if (level >= 60) {
            refillH.removeCallbacks(refillRun);
        } else if (level > 0) {
            try { refillSoon(); } catch (Throwable ignored) {}
        }
    }
}
