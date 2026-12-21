package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P3) — THE BLANK-PARK GATE (PURE, gate-compiled).
 *
 * The home->new ghost corpse (verified, VERIFICATION.md P3): goHome()
 * captured the snapshot and switched to the home view, but the tab's
 * WebView stayed ALIVE holding the old page's last raster — detached for
 * plain tabs, ATTACHED-INVISIBLE for media tabs under the v1.3.19
 * media-carry law (detachTabsForSwitch's keepHidden). The stale raster is
 * what a bypassing door can resurrect.
 *
 * THE LAW: on home entry the WebView parks BLANK (about:blank + detach +
 * GONE) after the hist capture — the stale raster dies at the source.
 * THE ONE EXCEPTION is the media-carry itself: a tab holding live media
 * with background-play ON (and not per-site blocked) keeps its attached-
 * invisible WebView, because blanking it would kill the playback the
 * bgPlay law exists to protect. That tab's raster can never re-surface:
 * every same-tab door funnels through loadInTab's fromHome destroy, and
 * the P3 snapshot overlay paints the destination-correct surface on every
 * attach.
 */
public final class ParkGate {

    /** park the WebView blank (the law's common case). */
    public static final String BLANK = "blank";
    /** keep the media-carry (attached-invisible; playback lives). */
    public static final String MEDIA_CARRY = "media-carry";

    private ParkGate() {}

    /**
     * PURE decision.
     *
     * @param bgPlay      the background-play pref (default on)
     * @param holdsMedia  the tab reported loaded media (playing or paused)
     * @param mediaPlaying the tab's page reported media PLAYING right now
     * @param siteBlocked the per-site background-play block
     */
    public static String decide(boolean bgPlay, boolean holdsMedia,
            boolean mediaPlaying, boolean siteBlocked) {
        if (siteBlocked) return BLANK;
        if (bgPlay && (holdsMedia || mediaPlaying)) return MEDIA_CARRY;
        return BLANK;
    }
}
