package com.bolt.browser.util;

/**
 * v1.4.37-beta4 (P5) — THE BACKGROUND-PLAYBACK GATE (PURE,
 * gate-compiled).
 *
 * The maintainer's decision (the verified corpse: a YouTube video kept
 * playing after navigating to Facebook until a Facebook video started —
 * media ownership hands over only when a NEW video plays; nothing
 * stopped the old tab on navigation, switch, or home): background
 * playback is OFF FOR ALL SITES by default; the per-site whitelist
 * (siteBool exact-host "bgPlay", default false) is the only ON, managed
 * by the maintainer himself. The departing tab's media STOPS on every
 * departure door (a main-frame navigation to a different base domain, a
 * tab switch, the home screen) unless its site is whitelisted; the
 * keepalive/watchdog/spoof machinery runs only for whitelisted playing
 * sites.
 */
public final class BgPlayGate {

    private BgPlayGate() {}

    /**
     * the effective background-playback permission for a site: the
     * per-site whitelist ONLY (the global default is OFF; the whitelist
     * rides the exact-host-first siteBool). An unknown/empty host never
     * plays in the background.
     */
    public static boolean allowed(boolean siteWhitelisted, boolean incognito) {
        return !incognito && siteWhitelisted;
    }

    /**
     * the DEPARTURE decision: does the departing tab's media stop? Any
     * true departure door stops the media unless the site is
     * whitelisted (then it carries — the field's
     * "media carry allowed=true site=" row); a dead tab needs nothing.
     *
     * @param siteWhitelisted the departing tab's site carries the
     *                        bgPlay whitelist
     * @param toDifferentBase the main frame navigated to a different
     *                        base domain
     * @param switchingTab    the user switched to another tab
     * @param goingHome       the user went to the start screen
     * @param tabDead         the departing tab has no live WebView
     * @return 1 = stop the media, 0 = carry (the diag's allowed= value)
     */
    public static int stop(boolean siteWhitelisted, boolean toDifferentBase,
            boolean switchingTab, boolean goingHome, boolean tabDead) {
        if (tabDead) return 0;
        if (siteWhitelisted) return 0;
        return 1;
    }
}
