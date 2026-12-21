package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P1) — THE SLIDE-RESET LAW (PURE, gate-compiled).
 *
 * The field corpse: "toolbar swipe-to-switch SOMETIMES leaves the page
 * layer part-translated with black remainder until manually dragged
 * back". The commit path nulls its layer reference and relies on
 * detachment — but Tab.buildWeb returns the SAME WebView instance on the
 * tab's next show, so the re-attached view reappears with the last drag
 * offset still applied (the theme background shows through the gap).
 *
 * THE LAW: ONE owner resets the page-layer transform idempotently on
 * every attach/park/trim path; a settle animator resets on BOTH end and
 * cancel; and a watchdog snaps any stale offset home when no gesture has
 * been live for >=300 ms (the field's "manually dragged back" becomes a
 * guarantee).
 */
public final class SlideReset {

    /** no active gesture for this long + a stale offset => snap home. */
    public static final long WATCHDOG_MS = 300L;
    /** a sub-half-pixel offset is a settle in progress, not a corpse. */
    public static final float STALE_PX = 0.5f;

    private SlideReset() {}

    /** the watchdog decision: |translationX| beyond half a pixel with no
     *  live gesture for WATCHDOG_MS => the owner snaps the layer home. */
    public static boolean watchdogSnap(float translationX,
            boolean gestureActive, long idleMs) {
        if (gestureActive) return false;
        if (idleMs < WATCHDOG_MS) return false;
        return Math.abs(translationX) > STALE_PX;
    }

    /** the settle decision for the spring-back: an attached view animates
     *  (end+cancel both reset); a detached view resets directly — an
     *  animation on a detached tree is the corpse's second face. */
    public static boolean animateAllowed(boolean attached) {
        return attached;
    }
}
