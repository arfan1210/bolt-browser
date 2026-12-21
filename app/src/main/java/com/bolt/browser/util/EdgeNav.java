package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P5) — THE EDGE-NAV DECISION CLASS (PURE, gate-compiled).
 *
 * The edge-swipe back/forward EXISTED since v1.3.36 (pref edgeNav, default
 * on) — a <=22dp edge band, an arrow indicator that grew with the drag,
 * commit at 48dp. The field ask (Safari/Brave/Via parity): the PAGE moves
 * too — the current page translates while the destination edge reveals
 * beneath it (parallax), release past threshold commits, else springs
 * back; text selection wins inside its bounds (the arm veto).
 *
 * THE DESTINATION-SNAPSHOT LEG (dated 2026-12-01, honest): a history
 * step's destination page has NO cheap snapshot — the previous/next page
 * lives inside the WebView's back-forward list and cannot be rendered
 * without navigating. The peek is therefore the TRANSLATE-AND-REVEAL
 * shape (the current page slides with the finger over a dimmed backdrop
 * + the growing arrow — the destination is named, never faked); the
 * commit lands through the audited history step and the P9 spawned-child
 * law (goBack), the spring-back restores the page in place.
 */
public final class EdgeNav {

    /** no gesture (under threshold / the arm never fired). */
    public static final int NONE = 0;
    /** commit the back step (left edge, drag right). */
    public static final int BACK = 1;
    /** commit the forward step (right edge, drag left). */
    public static final int FORWARD = 2;
    /** a vertical gesture or an in-page consumer won — cancel. */
    public static final int CANCEL = 3;

    /** decisive fling velocity (px/s). */
    public static final float FLING_PX_S = 2200f;

    private EdgeNav() {}

    /** the arm veto: a text selection's ActionMode owns the long-press —
     *  the edge band never steals it (the hit-test-before-arming law). */
    public static boolean selectionActive(boolean webHasSelection,
            boolean actionModeActive) {
        return webHasSelection || actionModeActive;
    }

    /** the vertical-slop law (the page's own scroll wins). */
    public static boolean isVertical(float dx, float dy, float minVertical) {
        return Math.abs(dy) > Math.abs(dx) * 1.5f && Math.abs(dy) > minVertical;
    }

    /** the translate fraction (0..1 over widthPx) — the current page's
     *  slide rides 0.6x of this (the parallax law: the page moves slower
     *  than the finger, the backdrop reveals behind it). */
    public static float fraction(float dx, float widthPx) {
        if (widthPx <= 0) return 0f;
        float f = Math.abs(dx) / widthPx;
        return f > 1f ? 1f : f;
    }

    /** the parallax factor the CONTENT layer rides (the backdrop is the
     *  reveal beneath — the page never fully leaves its place). */
    public static float contentFactor(float dx, float widthPx) {
        return 0.6f * fraction(dx, widthPx) * widthPx;
    }

    /**
     * PURE release decision.
     *
     * @param leftEdge     the drag began at the LEFT screen edge
     * @param dx           the horizontal travel (px, signed: rightward > 0)
     * @param dy           the vertical travel (px)
     * @param vx           the release velocity (px/s, signed)
     * @param commitPx     the px threshold
     * @param minVertical  the vertical slop floor (px)
     */
    public static int decide(boolean leftEdge, float dx, float dy, float vx,
            float commitPx, float minVertical) {
        if (isVertical(dx, dy, minVertical)) return CANCEL;
        boolean rightward = dx > 0;
        boolean correctSide = leftEdge == rightward;
        boolean far = Math.abs(dx) >= commitPx;
        boolean fling = Math.abs(vx) >= FLING_PX_S && correctSide
                && Math.abs(dx) > commitPx / 3f;
        if (!correctSide || (!far && !fling)) return NONE;
        return leftEdge ? BACK : FORWARD;
    }
}
