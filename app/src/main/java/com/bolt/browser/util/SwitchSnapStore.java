package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P6) — THE SWITCH-SNAP STORE LAW (PURE, gate-compiled).
 *
 * The field corpse: 8x "tab switch snap=miss fadeMs=200", each after
 * "trimMemory … thumbnailsDropped=N" — the trim law drops thumbnails
 * FIRST (the v1.3.25 diet), which is exactly the bitmap the P3 switch
 * overlay paints. The law: every tab also holds a DOWNSCALED switch-snap
 * (<=1/4 scale, longest side <=360 px, RGB_565) captured BEFORE any
 * drop, exempt from the thumbnail diet, LRU-capped at 20 tabs and
 * pinned to a <= ~4 MB budget. The overlay prefers the full snap, falls
 * to the retained one (src=mem), and only then to the flat veil.
 */
public final class SwitchSnapStore {

    /** the retained-snap scale ceiling (the task's <=1/4). */
    public static final float MAX_SCALE = 0.25f;
    /** the longest-side ceiling (keeps 1080x2400 phones at ~162x360). */
    public static final int MAX_SIDE = 360;
    /** the LRU cap (tabs). */
    public static final int MAX_TABS = 20;
    /** the total retained-bytes budget (~4 MB). */
    public static final long MAX_BYTES = 4_000_000L;

    private SwitchSnapStore() {}

    /**
     * the retained dims for a source bitmap: 1/4 scale, then the longest
     * side clamped to MAX_SIDE (whichever binds first; never an upscale).
     */
    public static int[] retainedPx(int w, int h) {
        if (w <= 0 || h <= 0) return new int[]{0, 0};
        float s = MAX_SCALE;
        int rw = (int) (w * s), rh = (int) (h * s);
        int longest = Math.max(rw, rh);
        if (longest > MAX_SIDE && longest > 0) {
            float s2 = MAX_SIDE / (float) longest;
            rw = (int) (rw * s2);
            rh = (int) (rh * s2);
        }
        if (rw > w) rw = w;
        if (rh > h) rh = h;
        if (rw < 1) rw = 1;
        if (rh < 1) rh = 1;
        return new int[]{rw, rh};
    }

    /** the budget decision: the store accepts a new snap only while the
     *  total stays inside the bytes budget AND the tab cap. */
    public static boolean withinBudget(long totalBytes, int tabs) {
        if (tabs > MAX_TABS) return false;
        return totalBytes <= MAX_BYTES;
    }
}
