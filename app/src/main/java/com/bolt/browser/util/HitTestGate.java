package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P8) — THE LONG-PRESS HIT-TEST GATE (PURE, gate-compiled).
 *
 * The field corpse: "no long-press-link 'open in new tab'". A menu EXISTED
 * (handleLongPress since v1.3.39) but it rode the SYNCHRONOUS
 * WebView.getHitTestResult() alone — which returns only the WebView's
 * LAST pre-computed hit test: a long-press the WebView spent on text
 * selection, or an OEM WebView that never pre-computed the anchor, lands
 * extra == null / UNKNOWN type and the menu never opened. The menu also
 * never asked for the RESOLVED url (requestFocusNodeHref), so a
 * javascript: wrapper or a stale extra could be copied/shared.
 *
 * THE LAW: the sheet opens for every anchor/image hit the WebView's OWN
 * decision points at, and every action carries the RESOLVED url — the
 * async requestFocusNodeHref answer (bundle keys url/title/src) overrides
 * the synchronous extra when it lands.
 */
public final class HitTestGate {

    /** no menu (plain text / unknown — the selection path stays). */
    public static final int NONE = 0;
    /** a link hit: SRC_ANCHOR_TYPE (extra = the target url). */
    public static final int LINK = 1;
    /** an image hit: IMAGE_TYPE or SRC_IMAGE_ANCHOR_TYPE. */
    public static final int IMAGE = 2;

    private HitTestGate() {}

    /** the WebView hit-test types this gate maps (the AOSP constants). */
    public static final int HT_UNKNOWN = 0;
    public static final int HT_SRC_ANCHOR_TYPE = 4;
    public static final int HT_IMAGE_TYPE = 5;
    public static final int HT_SRC_IMAGE_ANCHOR_TYPE = 8;

    /**
     * PURE decision.
     *
     * @param type  HitTestResult.getType()
     * @param extra HitTestResult.getExtra() (null-safe)
     */
    public static int decide(int type, String extra) {
        if (extra == null || extra.trim().isEmpty()) return NONE;
        boolean image = type == HT_IMAGE_TYPE || type == HT_SRC_IMAGE_ANCHOR_TYPE;
        if (image) {
            if (extra.startsWith("http") || extra.startsWith("data:")
                    || extra.startsWith("blob:")) return IMAGE;
            return NONE;
        }
        if (type == HT_SRC_ANCHOR_TYPE) {
            return extra.startsWith("http") ? LINK : NONE;
        }
        return NONE;
    }

    /** the url an action may ride: only a real http(s) target — a
     *  javascript: wrapper or a stale extra never reaches copy/share
     *  (the async requestFocusNodeHref answer is the resolver). */
    public static boolean isResolvable(String u) {
        return u != null && u.startsWith("http");
    }
}
