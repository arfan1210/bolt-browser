package com.bolt.browser.util;

import java.util.ArrayList;
import java.util.List;

/**
 * v1.4.37-beta3 (P3) — THE EDGE EXCLUSION LAW (PURE, gate-compiled).
 *
 * The field corpse: "edge-swipe back indistinguishable from Realme
 * system back (suspect system owns the edge)". Bolt's edge band is an
 * ordinary overlay View — on API 29+ gesture navigation the SYSTEM owns
 * the edge zones before the activity's dispatch, so the overlay never
 * sees a DOWN and the gesture never arms. The law: the two edge bands
 * request setSystemGestureExclusionRects (each within the OS's 200 dp
 * per-edge cap), re-applied on every layout/orientation/dock change;
 * where the OS still wins the diag says so, and the field can tell.
 *
 * PURE like QrCore: zero Android imports — the rects ride as {l,t,r,b}
 * int[4] arrays and the caller maps them onto android.graphics.Rect.
 */
public final class EdgeExclusion {

    /** the shipped edge-band width (dp) — the v1.3.36 gesture's band. */
    public static final float BAND_DP = 22f;
    /** the OS cap on a system-gesture exclusion (dp per edge). */
    public static final float OS_CAP_DP = 200f;

    private EdgeExclusion() {}

    /**
     * the band width in px: the shipped 22 dp request, clamped to the OS
     * cap (converted to px by the caller) and never beyond the view.
     *
     * @param density the display density (dp -> px)
     * @param osCapPx the OS's exclusion cap in px (200dp * density)
     */
    public static int bandPx(float density, int osCapPx) {
        int band = (int) (BAND_DP * density + 0.5f);
        if (osCapPx > 0 && band > osCapPx) band = osCapPx;
        return band;
    }

    /**
     * how many exclusion rects this view requests: the two edge bands on
     * a laid-out view; none on an un-laid-out one (the request is honest
     * — a zero-size view has no bands to protect).
     */
    public static int rectCount(int width, int height, int band) {
        if (width <= 0 || height <= 0 || band <= 0) return 0;
        return 2;
    }

    /**
     * the rects themselves, in VIEW-LOCAL coordinates (the
     * setSystemGestureExclusionRects contract): the left band and the
     * right band, full height, as {l,t,r,b} arrays (PURE — the caller
     * maps them onto android.graphics.Rect).
     */
    public static List<int[]> rects(int width, int height, int band) {
        List<int[]> out = new ArrayList<>();
        if (rectCount(width, height, band) == 0) return out;
        out.add(new int[]{0, 0, band, height});
        out.add(new int[]{width - band, 0, width, height});
        return out;
    }
}
