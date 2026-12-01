package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P4) — THE SWIPE-NAV DECISION CLASS (PURE, gate-compiled).
 *
 * The toolbar swipe-to-switch-tabs EXISTED since v1.3.37 (pref
 * toolbarSwipe, default on) but the page layer never MOVED: a floating
 * "3/7 - title" pill previewed the target and the switch happened at
 * release. The field ask (Via/Firefox parity): the PAGE slides with the
 * finger, settles with a spring, commits on threshold + velocity, with a
 * haptic tick.
 *
 * THE STATE MACHINE (dispatchTouchEvent drives it):
 *   DOWN on the chrome bar (barsShown, 2+ tabs) -> armed;
 *   MOVE with |dx| past the horizontal lock (and NOT vertical slop)
 *       -> TRACKING: the content layer translates by dx, the target's
 *          snapshot peeks from the opposite edge;
 *   vertical slop (the page's own scroll wins) -> CANCEL (spring back);
 *   UP past threshold OR a decisive fling -> commit NEXT/PREV in the
 *       tabSwipeOrder arrangement (ViewPager semantics: finger LEFT =
 *       the tile AFTER; finger RIGHT = the tile BEFORE; no wrap).
 *
 * The commit rides the P3 surface law (showTab paints the destination's
 * snapshot the same frame — the peek IS the landing state), the existing
 * prefetch, and the switcher's per-tab swipe actions stay separate.
 */
public final class SwipeNav {

    /** no gesture (slop / spring back / the arm never fired). */
    public static final int NONE = 0;
    /** commit to the NEXT tab in the arrangement (finger LEFT). */
    public static final int NEXT = 1;
    /** commit to the PREVIOUS tab in the arrangement (finger RIGHT). */
    public static final int PREV = 2;
    /** a vertical gesture won — cancel, spring back. */
    public static final int CANCEL = 3;

    /** decisive fling velocity (px/s) — commits even under the px threshold. */
    public static final float FLING_PX_S = 2000f;

    private SwipeNav() {}

    /** the vertical-slop law: the finger's dy wins 1.2:1 past minVertical —
     *  a page scroll (or a pull-to-refresh) never commits a tab switch. */
    public static boolean isVertical(float dx, float dy, float minVertical) {
        return Math.abs(dy) > Math.abs(dx) * 1.2f && Math.abs(dy) > minVertical;
    }

    /** the slide fraction the content layer rides (0..1 over widthPx). */
    public static float fraction(float dx, float widthPx) {
        if (widthPx <= 0) return 0f;
        float f = Math.abs(dx) / widthPx;
        return f > 1f ? 1f : f;
    }

    /**
     * PURE release decision.
     *
     * @param dx            the horizontal travel (px, signed)
     * @param dy            the vertical travel (px)
     * @param vx            the release velocity (px/s, signed)
     * @param commitPx      the px threshold (the arm distance)
     * @param minVertical   the vertical slop floor (px)
     */
    public static int decide(float dx, float dy, float vx, float commitPx,
            float minVertical) {
        if (isVertical(dx, dy, minVertical)) return CANCEL;
        boolean far = Math.abs(dx) >= commitPx;
        boolean fling = Math.abs(vx) >= FLING_PX_S && Math.signum(vx) == -Math.signum(dx)
                && Math.abs(dx) > commitPx / 3f;
        if (!far && !fling) return NONE;
        // ViewPager semantics (the v1.3.47 pill law): finger LEFT (dx<0)
        // -> the tile AFTER; finger RIGHT (dx>0) -> the tile BEFORE.
        return dx < 0 ? NEXT : PREV;
    }
}
