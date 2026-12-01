package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P4) — THE ANCHOR RESOLVE DOOR (PURE, gate-compiled).
 *
 * The field corpse: "long-press on links (Google results) opens
 * NOTHING; only the legacy image menu works for images". The beta2 gate
 * decided on the SYNCHRONOUS getHitTestResult alone and its NONE exit
 * sat BEFORE the async requestFocusNodeHref resolver was built — a
 * wrapped/redirect anchor (Google's /url?q=… hops, js-click anchors)
 * never reached any resolver. The fix: the primary door resolves the
 * anchor by TOUCH COORDINATES in the page itself
 * (elementFromPoint(x,y).closest('a') — works on wrapped, redirect and
 * js-click anchors), requestFocusNodeHref stays the secondary; the
 * themed sheet opens for ANY resolved http(s) href; the image rows keep
 * their own door; text selection is never stolen (no anchor resolved =>
 * the plain return-false path).
 */
public final class AnchorResolve {

    /** no menu (plain text — the selection path stays). */
    public static final int DOOR_NONE = 0;
    /** the themed link sheet (any resolved http(s) href). */
    public static final int DOOR_SHEET = 1;
    /** the image menu (the sync image hit — the legacy rows). */
    public static final int DOOR_IMAGE = 2;

    private AnchorResolve() {}

    /**
     * the in-page probe: resolves the element under the finger to its
     * nearest anchor href (plus an image src when the element is one).
     * Coordinates are CSS px (the view px divided by the page scale).
     * Never throws; a null/undefined reply is the no-anchor answer.
     */
    public static String probeJs(float xCss, float yCss, float scale) {
        float x = scale > 0 ? xCss / scale : xCss;
        float y = scale > 0 ? yCss / scale : yCss;
        return "(function(){try{var x=" + trim(x) + ",y=" + trim(y) + ";"
                + "var e=document.elementFromPoint(x,y);"
                + "var a=e&&e.closest?e.closest('a'):null;"
                + "var img=(e&&e.tagName==='IMG')?e:(a?a.querySelector('img'):null);"
                + "return JSON.stringify({h:a?(a.href||''):'',"
                + "i:img?(img.src||''):''});}catch(e){return ''}})();";
    }

    private static String trim(float v) {
        return Float.toString(v);   // "120.0" — the digits the probe needs
    }

    /**
     * the door decision for a long-press answer.
     *
     * @param hitType    the SYNC HitTestResult type (0 = unknown — the
     *                   wrapped-anchor class the coordinates door owns)
     * @param href       the RESOLVED anchor href (any door's answer)
     * @param imageExtra the sync image extra (an image hit's src)
     */
    public static int door(int hitType, String href, String imageExtra) {
        if (HitTestGate.isResolvable(href)) return DOOR_SHEET;
        if (imageExtra != null && !imageExtra.trim().isEmpty()
                && (hitType == HitTestGate.HT_IMAGE_TYPE
                    || hitType == HitTestGate.HT_SRC_IMAGE_ANCHOR_TYPE)) {
            return DOOR_IMAGE;
        }
        return DOOR_NONE;
    }
}
