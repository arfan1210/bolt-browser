package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P2) — THE PTR TOUCH-ARM GATE (PURE, gate-compiled).
 *
 * The field corpse: pull-to-refresh NEVER fires (RMX2020, Android 10).
 * The shipped arm rode the NESTED-SCROLL contract alone — the pull grows
 * only from an unconsumed negative dy the WebView dispatches to the pane
 * — and with OVER_SCROLL_NEVER (the v1.4.33 bottom-flash kill) on this
 * OEM WebView the unconsumed delta never arrives: the accumulator never
 * runs, the arm diag never prints (zero ptr lines in 15 min of field
 * use). The touch-delta arm is now the PRIMARY door: the pane intercepts
 * a vertical-down drag while the page sits at its top, BEFORE the child
 * consumes the gesture. The nested-scroll leg stays as belt.
 *
 * THE LAW (every row gate-compiled): the pull arms only when the pref is
 * on, the pane is a web page (never the home), the page is at its top
 * (scrollY == 0), the drag is vertical-DOWNWARD, no selection ActionMode
 * lives, and no refresh is running.
 */
public final class PtrTouchGate {

    /** the vertical travel that arms the pull (px — the slop floor). */
    public static final float ARM_PX = 20f;

    private PtrTouchGate() {}

    /**
     * PURE arm decision.
     *
     * @param pullEnabled     the Settings toggle (default ON)
     * @param homeShown       the start screen is shown (never refreshes)
     * @param scrollY         the page's current scroll (0 = at top)
     * @param dy              the drag's vertical travel (px, down > 0)
     * @param selectionActive a text-selection ActionMode owns the gesture
     * @param refreshing      a refresh is already running
     */
    public static boolean arm(boolean pullEnabled, boolean homeShown,
            float scrollY, float dy, boolean selectionActive,
            boolean refreshing) {
        if (!pullEnabled) return false;
        if (homeShown) return false;
        if (refreshing) return false;
        if (selectionActive) return false;
        if (scrollY > 0f) return false;
        if (dy < ARM_PX) return false;
        return true;
    }

    /** the horizontal veto: a sideways drag (the toolbar swipe's own
     *  shape) never arms the pull. */
    public static boolean isHorizontal(float dx, float dy) {
        return Math.abs(dx) > Math.abs(dy) * 1.2f;
    }
}
