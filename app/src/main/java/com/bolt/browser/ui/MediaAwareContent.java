package com.bolt.browser.ui;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.util.AttributeSet;
import android.view.View;
import android.widget.FrameLayout;

import androidx.core.view.ViewCompat;

/**
 * v1.3.17 — the content pane that hosts the attached tab's WebView.
 *
 * Background playback up to v1.3.16 was REACTIVE: leaving the app hides the
 * activity's window, Chromium flips the renderer to hidden, document.hidden
 * becomes true, the page (YouTube et al.) pauses itself — and our media
 * service then resurrected it hundreds of milliseconds to seconds later.
 * That resurrection delay is the audible rhythm-breaking gap when the app
 * goes to the background, and when the resurrection missed (bounded guard),
 * playback simply never started. Worse, while the page sits in the hidden
 * state a later notification PLAY is a programmatic play() that hidden-state
 * players ignore — the "tap play in the notification, nothing happens, even
 * repeatedly" bug. Both bugs are one root cause: the page learning it is
 * hidden at all.
 *
 * This pane makes the fix PREVENTIVE. While the spoof is engaged (set by
 * BrowserActivity.onPause() when background play is on and any tab holds
 * loaded media), window-visibility changes are re-dispatched to this subtree
 * as VISIBLE: Chromium never learns the window went away, document stays
 * 'visible', the page never pauses — the in-app → background handoff is
 * seamless (no gap at all, nothing to resurrect), and a later notification
 * PLAY lands on a fully-live, fully-"visible" page that accepts it.
 *
 * Technique proven by alexsch01/YTWebView (r/androiddev "SOLVED" thread):
 * intercept dispatchWindowVisibilityChanged() on the WebView's PARENT —
 * overriding onWindowVisibilityChanged() on the WebView itself does not
 * reliably reach the renderer, intercepting the parent's dispatch does.
 *
 * Scope notes:
 *  - engaged ONLY while leaving the foreground with loaded media + bgPlay on;
 *    released at onResume(). A no-media backgrounding reports GONE normally
 *    (renderer throttles, battery saved).
 *  - views OUTSIDE this pane (toolbars etc.) still get the real visibility —
 *    nothing else in the UI is lied to.
 *  - the in-page MediaHook spoof keys off the REAL document.hidden, which now
 *    stays false — the JS layer sleeps as a pure backstop. No conflict.
 *  - zombie playback (app closed, WebViews detached) is a different path and
 *    is untouched.
 *
 * v1.3.29 — CONCEALMENT. The always-lie above is the reason background
 * playback cost so much: a renderer Chromium believes is visible gets NONE
 * of Chromium's background machinery — video decode runs at full rate for an
 * invisible surface, page JS timers never throttle, the renderer's caches
 * never purge (the exact RAM that keeps a 3 GB device thrashing and lmkd
 * shooting perceptible apps). 15 s after the app backgrounded (or the screen
 * went off) with media playing, MediaControlService calls concealNow(): the
 * pane stops lying for ONE dispatch and tells the subtree the truth (GONE)
 * exactly once. Chromium re-engages decode suspension / timer throttling /
 * cache purge, while the in-page JS spoof (the v1.3.17 "backstop") takes
 * over the page-level lie so the player never pauses. A bounded JS sentinel
 * auto-resumes any non-user pause the flip provokes; if it loses, the page
 * posts 'concealfail' and the service un-conceals + latches concealment off
 * for the session (exactly the v1.3.28 always-lie behavior restored).
 * unconcealNow() also runs on a user pause while backgrounded (the
 * notification PLAY must land on a live "visible" page — v1.3.17 Bug B) and
 * on foreground return (where the system's own VISIBLE dispatch takes over
 * anyway; the extra dispatch is idempotent).
 */
public class MediaAwareContent extends FrameLayout
        implements androidx.core.view.NestedScrollingParent3 {
    private static volatile boolean spoof = false;
    /** v1.3.29: while true, GONE dispatches pass through to the subtree. */
    private static volatile boolean concealed = false;
    /** the most recently attached pane — concealment targets it. */
    private static volatile MediaAwareContent livePane = null;

    /** BrowserActivity.onPause(): call BEFORE super — the window can be
     *  reported hidden as soon as pausing completes. */
    public static void engageSpoof() { spoof = true; }

    /** BrowserActivity.onResume(): a real VISIBLE dispatch passes through the
     *  filter unchanged, so releasing before/after super is equally safe. */
    public static void releaseSpoof() { spoof = false; }

    public static boolean spoofEngaged() { return spoof; }

    public static boolean concealed() { return concealed; }

    /** v1.3.29 — stop lying, once: the next visibility dispatch reaches the
     *  renderer with the truth, so Chromium's background optimizations
     *  (video-decode suspension, timer throttling, memory purge) engage
     *  while the JS spoof keeps the page itself believing it is visible.
     *  Must be called on the UI thread (it dispatches into the view tree).
     *  Returns false when no live pane exists (zombie playback / activity
     *  destroyed) — the caller treats that as "nothing to conceal". */
    public static boolean concealNow() {
        MediaAwareContent p = livePane;
        if (p == null) return false;
        concealed = true;
        try { p.dispatchWindowVisibilityChanged(View.GONE); } catch (Throwable ignored) { }
        return true;
    }

    /** v1.3.29 — restore the lie (or let the real VISIBLE through). Called on
     *  rollback ('concealfail'), user pause while backgrounded, foreground
     *  return and playback retirement. Idempotent; safe without a pane. */
    public static void unconcealNow() {
        if (!concealed) return;
        concealed = false;
        MediaAwareContent p = livePane;
        if (p == null) return;
        try { p.dispatchWindowVisibilityChanged(View.VISIBLE); } catch (Throwable ignored) { }
    }

    public MediaAwareContent(Context c) { super(c); initPull(); reserveSelf(); }
    public MediaAwareContent(Context c, AttributeSet a) { super(c, a); initPull(); reserveSelf(); }
    public MediaAwareContent(Context c, AttributeSet a, int defStyle) { super(c, a, defStyle); initPull(); reserveSelf(); }

    /** v1.4.37-beta85 (P1) — RESERVE-BEFORE-ATTACHTREE: this pane IS
     *  fl_content — the direct child of fl_root, which wireViews walks
     *  with PressFx.attachTree on every cold start. The pane owns its
     *  pull-to-refresh gesture machine (onTouchEvent below); it is not
     *  clickable today so the observer skipped it, but the reserve makes
     *  the law explicit instead of leaving the pane's touch integrity to
     *  a setClickable nobody remembers (a future clickable pane would
     *  otherwise gain a press-scale on every page touch). */
    private void reserveSelf() {
        try { com.bolt.browser.util.PressFx.reserve(this); } catch (Throwable ignored) {}
    }

    @Override
    protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        livePane = this;
    }

    @Override
    protected void onDetachedFromWindow() {
        if (livePane == this) livePane = null;
        super.onDetachedFromWindow();
    }

    @Override
    public void dispatchWindowVisibilityChanged(int visibility) {
        if (spoof && !concealed && visibility != View.VISIBLE) {
            // lie to this subtree only: the WebView (and thus Chromium) keeps
            // reporting "visible"; the page never sees a visibilitychange
            super.dispatchWindowVisibilityChanged(View.VISIBLE);
        } else {
            super.dispatchWindowVisibilityChanged(visibility);
        }
    }

    // ---------------- v1.4.37-beta3 (P2) THE TOUCH-ARM (the PRIMARY door) ----------------
    //
    // The field corpse: pull-to-refresh NEVER fired (RMX2020, Android 10)
    // and the arm diag never printed — the whole gesture rode the nested-
    // scroll contract, and with OVER_SCROLL_NEVER (the v1.4.33 bottom-
    // flash kill) on this OEM WebView the unconsumed negative dy never
    // reaches the pane. The touch-delta arm is now the PRIMARY door: the
    // pane intercepts a vertical-down drag while the page sits at its top
    // (BEFORE the child consumes the gesture), tracks the pull itself and
    // commits through the same refresh law. The nested-scroll leg stays
    // as belt ( PtrTouchGate's rows gate both; the diag names the door).

    /** the touch-arm state (one gesture at a time). */
    private float ptrDownX, ptrDownY, ptrLastY;
    private boolean ptrTouchArmed, ptrTracking, ptrTouchActive;
    private long ptrRefreshStartMs;

    // ---------------- v1.4.37-beta4 (P2) THE SCROLL-CHAIN VETO ----------------
    //
    // The field corpse: "PTR refreshes while scrolling UP an AI chat
    // (inner-div scroller: WebView scrollY==0 forever) and steals flings
    // (ptr arm=1 scrollY=0 then commit=0 pull=0)". The beta3 arm gated on
    // the WEBVIEW's scrollY alone — an AI chat scrolls an inner div, the
    // document never scrolls, so scrollY reads 0 on EVERY drag inside the
    // chat and the pane stole the gesture. The veto stack now rides
    // ScrollChainGate: the scrollable chain under the finger answers at
    // DOWN (a JS probe), a fast vertical drag is a velocity veto, the
    // pull arms only after a short dwell (the probe's answer window).

    /** v1.4.37-beta4 (P10) — the session counters (the onStop summary
     *  reads them; volatile statics — the pane outlives no activity
     *  contract, the counts are process-lifetime diagnostics). */
    public static volatile int cPtrArm = 0, cPtrCommit = 0,
            cPtrVetoInner = 0, cPtrVetoVelocity = 0, cPtrVetoPref = 0,
            cPtrVetoHome = 0, cPtrVetoSel = 0, cPtrVetoRefreshing = 0;

    /** the pane's live tracking state (the frame sampler reads it). */
    private volatile boolean ptrTrackingLive = false;

    public boolean isPtrTracking() { return ptrTrackingLive; }

    /** the chain probe's answer for the LIVE gesture (null = pending).
     *  Volatile: the evaluateJavascript callback lands on the UI thread
     *  between intercept calls. v1.4.37 wip5 (P1): a NULL answer is the
     *  UNKNOWN answer — it NEVER vetoes (the beta4 corpse); only a
     *  well-formed TRUE vetoes (the secondary veto). */
    private volatile Boolean ptrChainInner = null;
    private volatile int ptrChainN = -1;
    /** v1.4.37 wip5 (P1) — the probe's diag word: did it answer at all?
     *  (chain=answer|timeout — the field's chain=-1 was unreadable.) */
    private volatile boolean ptrChainAnswered = false;
    /** v1.4.37-beta61 — the probe's ARMED flag: chainDiagWord says "skip"
     *  when the probe never fired (the beta16 pref gate made the probe
     *  conditional — the word "timeout" lied about a skip ever since; the
     *  field's own diag reads ptrChainArmed). */
    private volatile boolean ptrChainArmed = false;
    private long ptrDownAtMs;
    private boolean ptrVetoLogged;
    private android.view.VelocityTracker ptrVelocity;
    /** the last tracked vertical velocity (px/s — the nested arm reads
     *  it; the MOVE handler recomputes per frame). */
    private volatile float ptrLastVelY = 0f;

    // v1.4.37 wip5 (P1) — THE NESTED-AUTHORITY EVIDENCE (per gesture):
    // nestedEngaged = the WebView started nested scrolling (the nested
    // dispatch owns the drag — the touch door stands down);
    // nestedConsumedAny = the content consumed ANY dy this gesture (an
    // inner scroller was scrolling — the task's law: the pull arms only
    // when the content consumes NOTHING for the WHOLE drag).
    private volatile boolean nestedEngaged = false;
    private volatile boolean nestedConsumedAny = false;
    /** the probe's answer window (the dwell covers it; a silent probe
     *  beyond the deadline falls back to the old scrollY behavior so a
     *  broken page can never kill the pull).
     *  v1.4.37 wip5 (P1): the deadline no longer gates any veto — kept
     *  as documentation; the diag word answer|timeout reads it. */
    private static final long PROBE_DEADLINE_MS = 150L;

    /** v1.4.37-beta4 (P2) — the LIVE pull pref (the global toggle AND
     *  the per-site opt-out consult the CURRENT values per event — the
     *  P3 law: a flip must obey on the very next gesture, no restart).
     *  The cached pullEnabled stays as the fallback for callers that
     *  never wired the supplier. */
    private java.util.concurrent.atomic.AtomicReference<
            java.util.function.BooleanSupplier> pullPrefSupplier =
            new java.util.concurrent.atomic.AtomicReference<>(null);

    /** v1.4.37-beta4 (P10) — the frame sampler's arm hook: the activity
     *  installs a Runnable the pane calls at the PTR touch-arm moment
     *  (the sampler arms PER GESTURE — the standing while-resumed
     *  callback was the Robolectric frame-storm corpse). */
    private volatile Runnable ptrSamplerArm;
    public void setPullSampler(Runnable r) { ptrSamplerArm = r; }
    private void armFrameSampler() {
        try { Runnable r = ptrSamplerArm; if (r != null) r.run(); }
        catch (Throwable ignored) {}
    }

    public void setPullPrefSupplier(java.util.function.BooleanSupplier s) {
        pullPrefSupplier.set(s);
    }

    private boolean livePullPref() {
        java.util.function.BooleanSupplier s = pullPrefSupplier.get();
        return s != null ? s.getAsBoolean() : pullEnabled;
    }

    /** the pull distance (the sensitivity row) — the default stays 76 dp. */
    public void setPullTriggerPx(float px) {
        if (px > 0) pullTrigger = px;
    }

    /** fire the chain probe at DOWN: which inner scroller sits under the
     *  finger and can it still scroll up? v1.4.37 wip5 (P1): the answer
     *  is the SECONDARY veto only (a positive up:true vetoes; a silent
     *  probe never vetoes — it only skips the secondary). */
    private void probeChainAt(float x, float y) {
        ptrChainInner = null;
        ptrChainN = -1;
        ptrChainAnswered = false;
        ptrChainArmed = true;   // v1.4.37-beta61 — the skip word's truth
        try {
            for (int i = 0; i < getChildCount(); i++) {
                View c = getChildAt(i);
                if (c instanceof com.bolt.browser.ui.BoltWeb) {
                    final com.bolt.browser.ui.BoltWeb w =
                            (com.bolt.browser.ui.BoltWeb) c;
                    String js = com.bolt.browser.util.ScrollChainGate.probeJs(x, y);
                    w.evaluateJavascript(js, value -> {
                        ptrChainAnswered = true;
                        ptrChainInner = com.bolt.browser.util.ScrollChainGate
                                .replySaysInner(value);
                        ptrChainN = com.bolt.browser.util.ScrollChainGate
                                .replyChainDepth(value);
                    });
                    return;
                }
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37 wip5 (P1) — the probe's diag word (answer|timeout).
     *  v1.4.37-beta61 — +skip: the probe NEVER FIRED (the beta16 pref
     *  gate stood it down at DOWN) — the field log's 26x 'ptr veto=pref
     *  chain=timeout' was a lie about a skip; the word now tells the
     *  truth so the evidence channel stays self-describing. */
    private String chainDiagWord() {
        if (ptrChainAnswered) return "answer";
        return ptrChainArmed ? "timeout" : "skip";
    }

    /** the shown web page's scroll offset (0 = at the top). The WebView
     *  syncs its content scroll into the view (getScrollY) — the pane
     *  reads the first live BoltWeb child. */
    private float webScrollY() {
        try {
            for (int i = 0; i < getChildCount(); i++) {
                View c = getChildAt(i);
                if (c instanceof com.bolt.browser.ui.BoltWeb) {
                    return Math.max(0f, c.getScrollY());
                }
            }
        } catch (Throwable ignored) {}
        return 0f;
    }

    @Override
    public boolean onInterceptTouchEvent(android.view.MotionEvent ev) {
        try {
            int act = ev.getActionMasked();
            if (act == android.view.MotionEvent.ACTION_DOWN) {
                ptrDownX = ev.getX();
                ptrDownY = ev.getY();
                ptrLastY = ev.getY();
                ptrTouchArmed = false;
                ptrTracking = false;
                ptrTouchActive = true;
                ptrVetoLogged = false;
                ptrTrackingLive = false;
                ptrDownAtMs = android.os.SystemClock.uptimeMillis();
                // v1.4.37 wip5 (P1) — the nested authority's per-gesture
                // evidence resets (the child's own dispatch re-arms it)
                nestedEngaged = false;
                nestedConsumedAny = false;
                ptrLastVelY = 0f;
                // v1.4.37-beta61 — the probe's armed flag resets with the
                // gesture (the skip word is per-gesture truth)
                ptrChainArmed = false;
                // v1.4.37-beta61 — THE TOUCH-DOOR STAND-DOWN (the addendum's
                // root 3): when the pref is already a decisive veto (or the
                // home surface owns the gesture), the touch door stands down
                // AT DOWN — the per-MOVE VelocityTracker work + the veto
                // consults below never run (zero per-move PTR work on
                // ptr-off surfaces during the scroll; the pref decides
                // VETO_PREF before any of it could matter). The nested
                // authority keeps its own pref-gated arm — untouched.
                if (!livePullPref() || homeShown) {
                    ptrTouchActive = false;
                }
                if (ptrVelocity == null) ptrVelocity = android.view.VelocityTracker.obtain();
                ptrVelocity.clear();
                ptrVelocity.addMovement(ev);
                // the chain probe fires AT DOWN — its POSITIVE answer is
                // the secondary veto; a silent probe NEVER vetoes (the
                // beta4 corpse: the pending row killed every pull).
                // v1.4.37-beta16 (P5) — THE PROBE PREF GATE: the probe is
                // SKIPPED entirely when the pref is already a decisive
                // veto (the field read "ptr veto=pref chain=timeout" —
                // an evaluateJavascript round-trip dispatched on every
                // DOWN of a ptr-off site, never answered (the renderer
                // is busy scrolling) and worthless (VETO_PREF decided
                // the gesture before the probe could matter). One fewer
                // JS IPC per gesture on every ptr-disabled surface, and
                // the timeout noise is gone from the evidence channel.
                if (!homeShown && livePullPref()) probeChainAt(ptrDownX, ptrDownY);
                return false;
            }
            if (act == android.view.MotionEvent.ACTION_MOVE) {
                // v1.4.37 wip5 (P1) — the tracker feeds on EVERY move
                // (the nested authority's velocity gate reads it even
                // when the touch door stands down)
                // v1.4.37-beta61 — the stand-down guard: on a ptr-off/home
                // surface the door stood down at DOWN, so the per-move
                // tracker + velocity work never runs (the addendum's root
                // 3 corpse: pure UI-thread work during the scroll); on a
                // ptr-on surface ptrTouchActive is live until a decision
                // retires it — the nested authority's reads stay fed.
                if (ptrTouchActive && ptrVelocity != null && !ptrTracking) {
                    ptrVelocity.addMovement(ev);
                    try {
                        ptrVelocity.computeCurrentVelocity(1000);
                        ptrLastVelY = ptrVelocity.getYVelocity();
                    } catch (Throwable ignored) {}
                }
            }
            if (act == android.view.MotionEvent.ACTION_MOVE && ptrTouchActive
                    && !ptrTracking) {
                float dx = ev.getX() - ptrDownX;
                float dy = ev.getY() - ptrDownY;
                // the toolbar swipe's own shape (a sideways drag) never
                // arms the pull — the page's horizontal gestures win first
                if (com.bolt.browser.util.ScrollChainGate.isHorizontal(dx, dy)) {
                    ptrTouchActive = false;
                    return false;
                }
                float velY = ptrLastVelY;
                // v1.4.37 wip5 (P1): the pending leg is GONE — the veto
                // consults the probe's ANSWER only (unknown never vetoes)
                int v = com.bolt.browser.util.ScrollChainGate.veto(
                        livePullPref(), homeShown,
                        ptrChainInner != null && ptrChainInner, dy, velY,
                        selectionActionModeActive(), refreshing);
                if (v != com.bolt.browser.util.ScrollChainGate.VETO_NONE) {
                    // the P10 veto counters (the session summary reads
                    // them; veto=inner is the POSITIVE-answer row only
                    // since wip5)
                    switch (v) {
                        case com.bolt.browser.util.ScrollChainGate.VETO_INNER: cPtrVetoInner++; break;
                        case com.bolt.browser.util.ScrollChainGate.VETO_VELOCITY: cPtrVetoVelocity++; break;
                        case com.bolt.browser.util.ScrollChainGate.VETO_PREF: cPtrVetoPref++; break;
                        case com.bolt.browser.util.ScrollChainGate.VETO_HOME: cPtrVetoHome++; break;
                        case com.bolt.browser.util.ScrollChainGate.VETO_SELECTION: cPtrVetoSel++; break;
                        case com.bolt.browser.util.ScrollChainGate.VETO_REFRESHING: cPtrVetoRefreshing++; break;
                    }
                    // a decided veto — the child owns the drag; the diag
                    // names the reason + the probe's word (answer|timeout)
                    if (dy >= com.bolt.browser.util.ScrollChainGate.ARM_PX) {
                        ptrTouchActive = false;
                        if (!ptrVetoLogged) {
                            ptrVetoLogged = true;
                            try {
                                com.bolt.browser.util.Diag.log(getContext(),
                                        "ptr veto="
                                                + com.bolt.browser.util.ScrollChainGate
                                                        .reason(v)
                                                + " scrollY=" + (int) webScrollY()
                                                + " chain=" + chainDiagWord()
                                                + " door=touch");
                            } catch (Throwable ignored) {}
                        }
                    }
                    return false;
                }
                boolean dwell = android.os.SystemClock.uptimeMillis()
                        - ptrDownAtMs >= com.bolt.browser.util.ScrollChainGate.DWELL_MS;
                // v1.4.37 wip5 (P1) — THE TOUCH DOOR IS THE FALLBACK: it
                // arms ONLY when the nested dispatch never engaged (the
                // child never started nesting) AND the pane sits at the
                // top AND the content consumed nothing — the nested
                // contract owns every engaged gesture (the AI chat's
                // inner scroller included: no steal, no stall)
                boolean nestedOwns = nestedEngaged || nestedConsumedAny
                        || webScrollY() > 0f;
                if (!nestedOwns
                        && dy >= com.bolt.browser.util.ScrollChainGate.ARM_PX
                        && dwell) {
                    ptrTracking = true;
                    ptrTouchArmed = true;
                    ptrTrackingLive = true;
                    armFrameSampler();   // v1.4.37-beta4 (P10)
                    cPtrArm++;
                    if (!ptrArmedLogged) {
                        ptrArmedLogged = true;
                        try {
                            com.bolt.browser.util.Diag.log(getContext(),
                                    "ptr arm=1 scrollY=" + (int) webScrollY()
                                            + " sel=false door=touch chain="
                                            + chainDiagWord());
                        } catch (Throwable ignored) {}
                    }
                    // the pull starts from where the finger decided
                    pull = 0f;
                    invalidate();
                    return true;   // the child gets ACTION_CANCEL — the pull owns the gesture
                }
                if (dy < 0 || Math.abs(dy) > com.bolt.browser.util.ScrollChainGate.ARM_PX * 3) {
                    // a decided non-pull gesture (upward or well past the
                    // slop without arming) — stop deciding, let the child
                    // scroll
                    ptrTouchActive = false;
                }
                return false;
            }
            if (act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL) {
                ptrTouchActive = false;
                ptrTrackingLive = false;
                if (ptrVelocity != null) {
                    try { ptrVelocity.recycle(); } catch (Throwable ignored) {}
                    ptrVelocity = null;
                }
            }
        } catch (Throwable ignored) {
            if (ptrVelocity != null) {
                try { ptrVelocity.recycle(); } catch (Throwable ignored2) {}
                ptrVelocity = null;
            }
        }
        return false;
    }

    /** the intercepted drag: the pane tracks the pull directly. */
    @Override
    public boolean onTouchEvent(android.view.MotionEvent ev) {
        try {
            if (!ptrTracking) return super.onTouchEvent(ev);
            int act = ev.getActionMasked();
            if (act == android.view.MotionEvent.ACTION_MOVE) {
                float dy = ev.getY() - ptrLastY;
                ptrLastY = ev.getY();
                if (dy > 0 || pull > 0) {
                    pull = Math.min(pullTrigger * 2f,
                            Math.max(0f, pull + dy * 0.85f));
                    invalidate();
                }
                return true;
            }
            if (act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL) {
                ptrTracking = false;
                ptrTouchArmed = false;
                ptrTrackingLive = false;
                boolean commit = pull >= pullTrigger;
                cPtrCommit++;   // v1.4.37-beta4 (P10) the session counter
                try {
                    com.bolt.browser.util.Diag.log(getContext(),
                            "ptr commit=" + (commit ? "1" : "0")
                                    + " pull=" + (int) pull);
                } catch (Throwable ignored) {}
                if (commit) {
                    setRefreshing(true);
                    pull = pullTrigger;
                    invalidate();
                    ptrRefreshStartMs = android.os.SystemClock.uptimeMillis();
                    if (onRefresh != null) onRefresh.run();
                } else if (pull > 0) {
                    animatePullTo(0f);
                }
                return true;
            }
        } catch (Throwable ignored) {}
        return super.onTouchEvent(ev);
    }

    // ================================================================ v1.3.35 PULL-TO-REFRESH
    //
    // Hand-rolled on the NestedScrollingParent API (the way SwipeRefreshLayout
    // does it) so it stays correct next to inner scrollers: the WebView
    // dispatches nested scroll events while its Chromium-side scrolling runs;
    // when it is ALREADY AT THE TOP and the finger keeps pulling down, the
    // unconsumed negative dy lands here and becomes the pull. No dependency,
    // no touch-event guessing, no interference with page gestures (horizontal
    // swipes, pinch zoom, inner lists — they consume first and never reach
    // the pull accumulator).
    //
    // The spinner is drawn in dispatchDraw (an arc that fills with the pull
    // and spins while refreshing) — no extra child views to manage.

    /** pull distance at which releasing triggers a refresh */
    private float pullTrigger;
    /** current pull distance in px (>= 0) */
    private float pull;
    /** a refresh is running (spinner spins; setRefreshing(false) ends it) */
    private boolean refreshing;
    /** gate (Settings → Appearance → Interaction) */
    private boolean pullEnabled = true;
    /** v1.4.37-beta2 (P6) — the once-per-gesture arm diag latch. */
    private boolean ptrArmedLogged = false;
    private Runnable onRefresh;
    /** continuous spin animator while refreshing */
    private ValueAnimator spin;
    /** spinner rotation in degrees */
    private float spinAngle;
    private final Paint spinPaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    private void initPull() {
        pullTrigger = dp(76);
        spinPaint.setStyle(Paint.Style.STROKE);
        spinPaint.setStrokeWidth(dp(3));
        spinPaint.setStrokeCap(Paint.Cap.ROUND);
    }

    private float dp(int v) {
        return v * getResources().getDisplayMetrics().density + 0.5f;
    }

    public void setPullEnabled(boolean on) { pullEnabled = on; }

    public void setOnRefreshListener(Runnable r) { onRefresh = r; }

    /** call when the refresh completes (typically onPageFinished). */
    public void setRefreshing(boolean on) {
        if (refreshing == on) return;
        refreshing = on;
        if (on) {
            if (spin != null) spin.cancel();
            spin = ValueAnimator.ofFloat(0f, 360f);
            spin.setDuration(900);
            spin.setRepeatCount(ValueAnimator.INFINITE);
            spin.setRepeatMode(ValueAnimator.RESTART);
            spin.setInterpolator(new android.view.animation.LinearInterpolator());
            spin.addUpdateListener(a -> {
                spinAngle = (float) a.getAnimatedValue();
                invalidate();
            });
            spin.start();
        } else {
            if (spin != null) { spin.cancel(); spin = null; }
            // v1.4.37-beta3 (P2) — the refreshMs row: the commit-to-finish
            // latency the field reads back
            if (ptrRefreshStartMs > 0) {
                try {
                    com.bolt.browser.util.Diag.log(getContext(),
                            "ptr refreshMs="
                                    + (android.os.SystemClock.uptimeMillis()
                                            - ptrRefreshStartMs));
                } catch (Throwable ignored) {}
                ptrRefreshStartMs = 0;
            }
            animatePullTo(0f);
        }
    }

    private void animatePullTo(float target) {
        ValueAnimator a = ValueAnimator.ofFloat(pull, target);
        a.setDuration(180);
        a.setInterpolator(new android.view.animation.DecelerateInterpolator(1.4f));
        a.addUpdateListener(an -> {
            pull = (float) an.getAnimatedValue();
            invalidate();
        });
        a.start();
    }

    // ---------------- nested scrolling contract ----------------
    // (NestedScrollingParent3 requires the full Parent1 family too — the
    // legacy entry points just delegate to the typed ones / no-op.)

    /** legacy Parent1: dispatch through the typed variant. */
    @Override
    public boolean onStartNestedScroll(View child, View target, int axes) {
        return onStartNestedScroll(child, target, axes, ViewCompat.TYPE_TOUCH);
    }

    @Override
    public void onNestedScrollAccepted(View child, View target, int axes) {}

    @Override
    public void onStopNestedScroll(View target) {
        onStopNestedScroll(target, ViewCompat.TYPE_TOUCH);
    }

    /** legacy Parent1 scroll dispatch (touch only). */
    @Override
    public void onNestedScroll(View target, int dxConsumed, int dyConsumed,
            int dxUnconsumed, int dyUnconsumed) {
        handlePullScroll(dyConsumed, dyUnconsumed);
    }

    @Override
    public void onNestedPreScroll(View target, int dx, int dy, int[] consumed) {
        onNestedPreScroll(target, dx, dy, consumed, ViewCompat.TYPE_TOUCH);
    }

    @Override
    public boolean onNestedFling(View target, float velocityX, float velocityY, boolean consumed) {
        return false;
    }

    @Override
    public boolean onNestedPreFling(View target, float velocityX, float velocityY) {
        return false;
    }

    @Override
    public int getNestedScrollAxes() { return 0; }

    // ---- Parent2/3 typed variants (what a modern WebView dispatches) ----

    @Override
    public boolean onStartNestedScroll(View child, View target, int axes, int type) {
        // v1.4.37-beta2 (P6) — THE ACTIONMODE GATE (the law PtrGate pins):
        // a text-selection ActionMode owns the long-press — the pull
        // accumulator must never arm while it lives (the selection drag's
        // handle travel once registered as a pull and refreshed mid-edit).
        // The VERTICAL axis law stays first (a horizontal scroller never
        // arms the pull).
        if ((axes & ViewCompat.SCROLL_AXIS_VERTICAL) == 0) return false;
        // v1.4.37 wip5 (P1) — THE NESTED-AUTHORITY EVIDENCE: the child
        // STARTED nested scrolling — the nested dispatch owns this drag
        // (the touch door stands down; the consumption evidence resets —
        // the "consumes NOTHING for the whole drag" law reads from the
        // dispatch start)
        if (type == ViewCompat.TYPE_TOUCH) {
            nestedEngaged = true;
            nestedConsumedAny = false;
        }
        // v1.4.37-beta4 (P2/P3) — the nested leg consults the LIVE pref
        // (the supplier) like the touch arm — a flip obeys on the next
        // gesture, no restart
        return com.bolt.browser.util.PtrGate.arm(livePullPref(), homeShown,
                refreshing, selectionActionModeActive(), false);
    }

    /** v1.4.37-beta2 (P6) — the pane's home-tab marker (BrowserActivity
     *  sets it at every showTab alongside setPullEnabled). */
    private volatile boolean homeShown = false;

    public void setHomeShown(boolean home) { homeShown = home; }

    /** v1.4.37-beta2 (P6) — does any live BoltWeb child hold a selection
     *  ActionMode? (the flag BoltWeb sets at startActionMode /
     *  SelectionActions clears at onDestroyActionMode). */
    private boolean selectionActionModeActive() {
        for (int i = 0; i < getChildCount(); i++) {
            View c = getChildAt(i);
            if (c instanceof com.bolt.browser.ui.BoltWeb
                    && ((com.bolt.browser.ui.BoltWeb) c).actionModeActive) {
                return true;
            }
        }
        return false;
    }

    /** the nested-scroll contract leg: the pane only ever arms when the
     *  content did NOT consume the dy — that guarantee lives in the
     *  dispatch contract (handlePullScroll's dyConsumed == 0 row), the
     *  arm call carries it as its contentConsumed leg. */

    @Override
    public void onNestedScrollAccepted(View child, View target, int axes, int type) {}

    @Override
    public void onStopNestedScroll(View target, int type) {
        ptrArmedLogged = false;   // v1.4.37-beta2 (P6): the arm diag re-arms per gesture
        // v1.4.37 wip5 (P1) — the gesture ended: the touch door's fallback
        // becomes eligible again on the next gesture only
        nestedEngaged = false;
        if (refreshing) return;
        if (pull >= pullTrigger) {
            setRefreshing(true);
            pull = pullTrigger;
            invalidate();
            if (onRefresh != null) onRefresh.run();
        } else if (pull > 0) {
            animatePullTo(0f);
        }
    }

    @Override
    public void onNestedPreScroll(View target, int dx, int dy, int[] consumed, int type) {
        // scrolling back UP shrinks a visible pull first
        if (dy > 0 && pull > 0 && !refreshing) {
            float eat = Math.min(pull, dy);
            pull -= eat;
            consumed[1] = (int) eat;
            invalidate();
        }
    }

    /** Parent2's 6-arg onNestedScroll. */
    @Override
    public void onNestedScroll(View target, int dxConsumed, int dyConsumed,
            int dxUnconsumed, int dyUnconsumed, int type) {
        noteNestedConsumption(dyConsumed, type);
        handlePullScroll(dyConsumed, dyUnconsumed);
    }

    /** Parent3's 7-arg onNestedScroll — what Chromium WebView dispatches. */
    @Override
    public void onNestedScroll(View target, int dxConsumed, int dyConsumed,
            int dxUnconsumed, int dyUnconsumed, int type, int[] consumed) {
        noteNestedConsumption(dyConsumed, type);
        handlePullScroll(dyConsumed, dyUnconsumed);
    }

    /** v1.4.37 wip5 (P1) — the nested authority's CONSUMPTION evidence:
     *  the content consumed any dy this touch gesture (an inner scroller
     *  owns the drag — the pull must not arm: the "consumes NOTHING for
     *  the whole drag" law). Non-touch (fling) dispatch never counts. */
    private void noteNestedConsumption(int dyConsumed, int type) {
        if (type == ViewCompat.TYPE_TOUCH && dyConsumed != 0) {
            nestedConsumedAny = true;
        }
    }

    /** the pull signal: at the top, pulling DOWN = unconsumed negative dy.
     *  v1.4.37-beta2 (P6): the arm law rides PtrGate — the ActionMode leg
     *  lives in onStartNestedScroll; this accumulator additionally refuses
     *  anything that arrives while a selection lives (belt + braces) and
     *  names the arm in the diag once per gesture.
     *  v1.4.37 wip5 (P1) — THE NESTED-SCROLL AUTHORITY: the accumulation
     *  rides ScrollChainGate.nestedArm — the LIVE pref, the dwell, the
     *  velocity gate, the positive-probe secondary veto, and the
     *  content-consumed law (the whole drag consumed nothing). */
    private void handlePullScroll(int dyConsumed, int dyUnconsumed) {
        if (!refreshing && dyConsumed == 0 && dyUnconsumed < 0) {
            boolean dwellOk = ptrDownAtMs > 0 && android.os.SystemClock
                    .uptimeMillis() - ptrDownAtMs
                    >= com.bolt.browser.util.ScrollChainGate.DWELL_MS;
            if (!com.bolt.browser.util.ScrollChainGate.nestedArm(
                    livePullPref(), homeShown, selectionActionModeActive(),
                    refreshing, ptrChainInner != null && ptrChainInner,
                    nestedConsumedAny || dyConsumed != 0,
                    ptrLastVelY, dwellOk)) {
                return;
            }
            if (pull == 0 && !ptrArmedLogged) {
                ptrArmedLogged = true;
                try { com.bolt.browser.util.Diag.log(getContext(),
                        "ptr arm=1 scrollY=" + (int) webScrollY()
                                + " sel=" + selectionActionModeActive()
                                + " door=nested chain=" + chainDiagWord()); }
                catch (Throwable ignored) {}
            }
            pull = Math.min(pullTrigger * 2f, pull - dyUnconsumed);
            invalidate();
        }
    }

    // ---------------- spinner drawing ----------------

    @Override
    protected void dispatchDraw(Canvas canvas) {
        super.dispatchDraw(canvas);
        if (pull <= 0 && !refreshing) return;
        try {
            float w = getWidth();
            int accent = com.bolt.browser.util.Fx.accent(getContext());
            spinPaint.setColor(accent);
            float r = dp(11);
            // reveal: the spinner slides out from UNDER the floating top bar
            // (the bar overlays this pane — a spinner at y<58dp would be hidden)
            float ratio = Math.min(1f, pull / pullTrigger);
            float cy = refreshing ? dp(92) : dp(58) + ratio * dp(36);
            float cx = w / 2f;
            android.graphics.RectF oval = new android.graphics.RectF(cx - r, cy - r, cx + r, cy + r);
            // track
            spinPaint.setAlpha(48);
            canvas.drawArc(oval, 0, 360, false, spinPaint);
            // progress arc: sweep grows with the pull; full + rotating while refreshing
            spinPaint.setAlpha(255);
            if (refreshing) {
                canvas.drawArc(oval, spinAngle, 300, false, spinPaint);
            } else {
                float sweep = 30 + 300 * ratio;
                canvas.drawArc(oval, -90 + 360 * ratio, sweep, false, spinPaint);
            }
        } catch (Throwable ignored) {}
    }
}
