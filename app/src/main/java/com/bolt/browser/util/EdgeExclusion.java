package com.bolt.browser.util;

import java.util.ArrayList;
import java.util.List;

/**
 * v1.4.37-beta3 (P3) — THE EDGE EXCLUSION LAW (PURE, gate-compiled).
 * v1.4.37 wip5 (P2) — THE BOTTOM-ANCHORED REQUEST (the geometry fix).
 *
 * The beta4 field corpse: "left-edge back never arms — 16 edge arms,
 * ALL side=right, zero left DOWNs". The maintainer's four suspects
 * (view-local vs window-local, dock flip, z-order, the left rect never
 * applied) all verified NON-corpse (the band math is width-independent,
 * the rects are view-local per the contract, the dock re-applies via
 * the layout listener, the z-order is unchanged since beta3 — the
 * beta3 read-back HAD the left edge working). THE PLATFORM TRUTH: the
 * OS honors system-gesture exclusions only up to 200 dp PER EDGE,
 * COUNTED FROM THE BOTTOM (the Android Developers gesture-conflicts
 * law: "the system honors requests totalling 200dp in height, counted
 * from the bottom edge"). A full-height rect request is truncated to
 * its bottom 200 dp — every edge swipe ABOVE that zone is system-owned
 * BY DESIGN and the overlay never sees the DOWN. ColorOS adds its own
 * reclaim quirk: exclusions released and re-applied (the beta4 live-
 * flip test) may not re-honor until a fresh layout/focus pass.
 *
 * THE FIX: the request becomes BOTTOM-ANCHORED 200 dp exactly (no
 * truncation ambiguity on OEM builds — the request is what the OS
 * honors), and the activity re-applies on focus gains + showTab +
 * insets changes (the reclaim belt). The ARM BAND in the overlay
 * stays full-height: wherever the OS lets a DOWN through (the honored
 * bottom zone on gesture nav, the whole edge on button nav), the
 * band answers.
 *
 * PURE like QrCore: zero Android imports — the rects ride as {l,t,r,b}
 * int[4] arrays and the caller maps them onto android.graphics.Rect.
 */
public final class EdgeExclusion {

    /** the shipped edge-band width (dp) — the v1.3.36 gesture's band. */
    public static final float BAND_DP = 22f;
    /** the OS cap on a system-gesture exclusion (dp per edge) — and the
     *  request's own anchor: the honored zone is the BOTTOM 200 dp. */
    public static final float OS_CAP_DP = 200f;

    private EdgeExclusion() {}

    /** the cap in px: the OS's 200 dp per-edge limit (the caller passes
     *  the density; wip5 P2 the REQUEST anchors here too). */
    public static int capPx(float density) {
        return (int) (OS_CAP_DP * density + 0.5f);
    }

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
     * setSystemGestureExclusionRects contract): v1.4.37 wip5 (P2) — the
     * BOTTOM-ANCHORED 200 dp bands ({l, h-cap, r, h}), never the
     * full-height request the OS would truncate. The caller passes the
     * cap in px (capPx(density)).
     */
    public static List<int[]> rects(int width, int height, int band,
            int capPx) {
        List<int[]> out = new ArrayList<>();
        if (rectCount(width, height, band) == 0) return out;
        int top = height - Math.min(capPx, height);
        if (top < 0) top = 0;
        out.add(new int[]{0, top, band, height});
        out.add(new int[]{width - band, top, width, height});
        return out;
    }
}
