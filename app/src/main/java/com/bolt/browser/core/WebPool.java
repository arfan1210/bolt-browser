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
    /** v1.4.37-beta65 (leg C) — THE TWO-SCHEME POOL: the SECOND idle
     *  spare, born the OPPOSITE scheme of the primary (a day spare under
     *  a dark-browser session). A light-site take (chat.qwen.ai class)
     *  HITS this spare instead of paying the ~300 ms main-thread cold
     *  construct the beta64-era 'take=scheme-miss want=light' line named.
     *  THE GUARDS: the second arm only ever builds while not low-RAM and
     *  no trim >= MODERATE is live (the existing refill guards — under
     *  pressure the pool SHRINKS BACK TO ONE: onTrim >= MODERATE drops
     *  this spare outright and cancels the pending arm); the scheme-truth
     *  law is byte-identical per spare (a take wanting light NEVER takes
     *  the night primary — the alt is declined by the same matching gate
     *  the primary uses). */
    private static WebView spareAlt;
    private static boolean spareAltNight = false;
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
    /** v1.4.37-beta66 — THE TOUCH LATCH (the dropped-touch fix's own
     *  gate): BrowserActivity.dispatchTouchEvent sets it on DOWN /
     *  clears it on UP+CANCEL, and the refill's entry re-arms while it
     *  is set — a ~300 ms WebView construction NEVER lands mid-gesture
     *  (a touch landing inside one was the field's dropped-touch corpse).
     *  Volatile + never synchronized: the setter runs on the UI thread,
     *  the reader on the main looper too, but the flag is written from
     *  any dispatch path, so plain visibility is all that is asked. */
    private static volatile boolean touchLive = false;
    /** v1.4.37-beta67 (T2) — THE LAST-TOUCH INSTANT (the real-idle window's
     *  own clock): stamped on DOWN and UP/CANCEL alike — the lift moment
     *  counts, a tap's end is the next tap's beginning. The refill reads
     *  it: a ~300 ms construction never STARTS within ~1200 ms of the last
     *  touch, so a rapid-switch burst (tap-tap-tap) never gets a refill
     *  landing inside its interactive gaps — the beta66 gate deferred only
     *  WHILE a finger was down (touchLive), and the field log's `take=hit`
     *  then `webview= door=spare` pairs with no `deferred=touch` lines
     *  named the gap: the 1.5 s arm landed inside the burst, between
     *  taps. */
    private static volatile long lastTouchAtMs = 0L;
    /** the real-idle window's width (no construction within this of a
     *  touch — the brief's ~1200 ms; the take's own construction is the
     *  honest navigation cost and is never deferred). */
    private static final long IDLE_WINDOW_MS = 1200L;
    /** the deferral line's once-per-burst latch (reset when a pass runs). */
    private static boolean refillDeferredLogged = false;

    /** the pane's touch-active state (the idle window's own input; a
     *  starved pool is harmless — the take's plain construction is the
     *  honest fallback — a dropped touch is not). */
    public static void noteTouchActive(boolean active) {
        try {
            touchLive = active;
            // v1.4.37-beta67 (T2) — the last-touch stamp rides both edges
            // (DOWN arms it, UP/CANCEL re-arms it at the lift instant).
            lastTouchAtMs = android.os.SystemClock.uptimeMillis();
        } catch (Throwable ignored) {}
    }

    /** the latch's read (the restore's posted merge gates on the same
     *  idle window the pool's refill does — one shared pane-touch truth). */
    public static boolean isTouchActive() {
        try { return touchLive; } catch (Throwable t) { return false; }
    }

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
            // v1.4.37-beta65 (leg C) — THE SECOND ARM (the two-scheme pool's
            // own stagger): the opposite-scheme spare builds ~1.5 s LATER,
            // through the same refill pass (never back-to-back with the
            // primary — two ~300 ms main-thread constructions in ONE idle
            // window is the stutter the pool exists to dam). The refill's
            // own guards (trim/low-RAM/background) own the second arm's
            // eligibility exactly as they own the primary's.
            try { refillH.postDelayed(refillRun, REFILL_DELAY_MS); }
            catch (Throwable ignored) {}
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
        // v1.4.37-beta65 (leg C) — the two-slot take: the PRIMARY (the
        // app-scheme spare) first, then the ALT (the opposite-scheme
        // spare). A take=hit on the alt is the two-scheme proof the
        // beta64-era scheme-miss line could never print — a light-site
        // take under a dark browser now READS take=hit want=light (the
        // ~300 ms cold construct it used to pay is gone).
        boolean hit = spare != null && spareNight == wantNight;
        boolean altHit = !hit && spareAlt != null && spareAltNight == wantNight;
        WebView w = hit ? spare : (altHit ? spareAlt : null);
        if (hit) spare = null;
        else if (altHit) spareAlt = null;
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
        // v1.4.37-beta65 (leg C) — the spare= leg now names the REMAINING
        // STOCK of the two-scheme pool (night / day / night+day / -), so
        // the line reads the pool's shape at a glance; take=hit want=light
        // is itself the two-scheme proof (the beta64-era read was
        // take=scheme-miss want=light spare=night).
        try {
            StringBuilder stock = new StringBuilder();
            if (spare != null) stock.append(spareNight ? "night" : "day");
            if (spareAlt != null) stock.append(stock.length() > 0 ? "+" : "")
                    .append(spareAltNight ? "night" : "day");
            if (stock.length() == 0) stock.append('-');
            com.bolt.browser.util.Diag.log(appCtx != null ? appCtx : real,
                    "web pool take=" + (hit || altHit ? "hit" : (spare != null || spareAlt != null ? "scheme-miss" : "miss"))
                            + " want=" + (wantNight ? "night" : "light")
                            + " spare=" + stock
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

    /** the refill body (main thread, one slot, never attached).
     *  v1.4.37-beta65 (leg C) — TWO SLOTS, ONE PASS-EACH: a refill pass
     *  fills AT MOST ONE empty slot (the primary first, the alt second) —
     *  never both back-to-back (one ~300 ms main-thread construction per
     *  idle window is the pool's own cost law). The next take's re-arm
     *  fills the other. The alt's guards are the brief's own: not low-RAM
     *  and no trim >= MODERATE — the primary keeps its original guards
     *  byte-identical. */
    private static synchronized void refillNow() {
        if (lastTrimLevel >= 60) return;                // TRIM_MEMORY_MODERATE+: a trim storm never grows the pool
        if (lowRam) return;                             // the low-RAM floor
        if (appCtx == null) return;
        // v1.4.37-beta66 — THE TOUCH GATE (the dropped-touch fix): while
        // the pane reports an ACTIVE gesture (BrowserActivity's dispatch
        // latch), the construction re-arms +500 ms instead of running —
        // the ~300 ms main-thread WebView build never lands mid-gesture
        // (the field's dropped touches). A starved refill is harmless
        // (the take's plain construction is the honest fallback); the
        // deferral is logged once per burst so the next field log reads
        // the gate working (or names its absence).
        // v1.4.37-beta67 (T2) — THE REAL-IDLE WINDOW: touchLive=false at
        // the instant is NOT idle — a tap that ended 300 ms ago is still
        // an interactive gap (the next tap is coming). The construction
        // additionally requires ~1200 ms since the LAST touch; the gate
        // re-arms at EXACTLY the remaining window so the damper fills the
        // instant true idle arrives (never inside a burst, never late).
        if (touchLive) {
            try {
                refillH.removeCallbacks(refillRun);
                refillH.postDelayed(refillRun, 500L);
                if (!refillDeferredLogged) {
                    refillDeferredLogged = true;
                    com.bolt.browser.util.Diag.log(appCtx,
                            "web pool refill deferred=touch rearm=500ms");
                }
            } catch (Throwable ignored) {}
            return;
        }
        long sinceTouch = android.os.SystemClock.uptimeMillis() - lastTouchAtMs;
        if (lastTouchAtMs > 0L && sinceTouch < IDLE_WINDOW_MS) {
            try {
                long rearm = IDLE_WINDOW_MS - sinceTouch + 50L;   // the boundary + a beat
                refillH.removeCallbacks(refillRun);
                refillH.postDelayed(refillRun, rearm);
                if (!refillDeferredLogged) {
                    refillDeferredLogged = true;
                    com.bolt.browser.util.Diag.log(appCtx,
                            "web pool refill deferred=idle window="
                            + (IDLE_WINDOW_MS - sinceTouch) + "ms");
                }
            } catch (Throwable ignored) {}
            return;
        }
        refillDeferredLogged = false;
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
        // ---- the PRIMARY slot (the original body, byte-identical shape)
        if (spare == null) {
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
                spikeLine(lastRefillMs, "pool");
            } catch (Throwable t) {
                spare = null;
            }
            return;   // one construction per idle window — the cost law
        }
        // ---- v1.4.37-beta65 (leg C) — THE SECOND SCHEME SLOT (the alt):
        // armed only while the guards hold and the primary already lives
        // (the alt is the SECOND spare, never the first construction a
        // process pays). Born the OPPOSITE scheme of the app's webDark —
        // the day spare a light-site take hits under a dark browser.
        if (spareAlt == null) {
            long t1 = android.os.SystemClock.elapsedRealtime();
            try {
                boolean night = false;
                try { night = com.bolt.browser.util.Prefs.get(appCtx).webDark(); }
                catch (Throwable ignored) {}
                boolean altNight = !night;
                spareAltNight = altNight;
                spareAlt = new com.bolt.browser.ui.BoltWeb(
                        new MutableContextWrapper(
                                com.bolt.browser.core.Tab.nightCfgContext(appCtx, altNight)));
                try {
                    com.bolt.browser.util.Diag.log(appCtx, "webview= door=spare2 scheme="
                            + (altNight ? "night" : "day")
                            + " renderer=" + (altNight ? 1 : 0)
                            + " algdark_supported="
                            + (com.bolt.browser.core.Tab.algDarkeningSupported() ? 1 : 0));
                } catch (Throwable ignored) {}
                lastRefillMs = android.os.SystemClock.elapsedRealtime() - t1;
                spikeLine(lastRefillMs, "pool");
            } catch (Throwable t) {
                spareAlt = null;
            }
        }
    }

    /** v1.4.37-beta66 — THE SPIKE LINE (the dropped-touch diagnosis):
     *  a main-thread block at a NAMED suspect site longer than two
     *  frames (>32 ms) logs 'main spike=<ms> src=<site>' — the next
     *  field log names the dropper if touches still drop (the touch
     *  latency line pairs with it: the same event names both the
     *  spike and the touch it ate). */
    private static void spikeLine(long ms, String src) {
        try {
            if (ms > 32L && appCtx != null) {
                com.bolt.browser.util.Diag.log(appCtx,
                        "main spike=" + ms + " src=" + src);
            }
        } catch (Throwable ignored) {}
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
            // v1.4.37-beta65 (leg C) — THE SHRINK-BACK LAW: under MODERATE+
            // pressure the pool returns to ONE spare — the second-scheme
            // spare dies outright (its ~300 ms construct cost came back,
            // the light takes pay the cold construct again until the
            // pressure passes and the refill re-arms the alt) and the
            // primary keeps its original trim semantics untouched.
            try {
                if (spareAlt != null) {
                    synchronized (WebPool.class) {
                        spareAlt = null;
                    }
                    try {
                        com.bolt.browser.util.Diag.log(appCtx,
                                "web pool shrink alt=dropped trim=" + level);
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
        } else if (level > 0) {
            try { refillSoon(); } catch (Throwable ignored) {}
        }
    }
}
