package com.bolt.browser.util;

import org.json.JSONObject;

/**
 * v1.4.37-beta4 (P2) — THE PTR SCROLL-CHAIN GATE (PURE, gate-compiled).
 *
 * The field corpse: "PTR refreshes while scrolling UP an AI chat
 * (inner-div scroller: WebView scrollY==0 forever) and steals flings
 * (ptr arm=1 scrollY=0 then commit=0 pull=0)". The beta3 touch-arm
 * gated on the WEBVIEW's scrollY alone — an AI chat scrolls an INNER
 * DIV, the document never scrolls, so scrollY reads 0 on EVERY drag
 * inside the chat: the pane armed, intercepted, and the child got
 * ACTION_CANCEL (the scroller stalled; a long drag committed a false
 * refresh). The gate now consults the scrollable CHAIN under the finger
 * (a JS probe answers at DOWN: elementFromPoint -> the nearest
 * scrollable ancestors — any inner scroller that can still scroll up
 * owns the drag), a VELOCITY gate (a fast vertical fling is a scroll,
 * not a pull — the drag phase of a fling never arms), and a short
 * DWELL before the intercept (the probe's answer has time to arrive;
 * a still-pending answer vetoes conservatively — the pull never steals
 * what it cannot see).
 */
public final class ScrollChainGate {

    /** no veto — the pull may arm. */
    public static final int VETO_NONE = 0;
    /** an inner scroller under the finger can still scroll up. */
    public static final int VETO_INNER = 1;
    /** a fast vertical fling (a scroll intent, not a pull). */
    public static final int VETO_VELOCITY = 2;
    /** the pref is off (the global toggle or the per-site opt-out). */
    public static final int VETO_PREF = 3;
    /** the start screen is shown (never refreshes). */
    public static final int VETO_HOME = 4;
    /** a text-selection ActionMode owns the gesture. */
    public static final int VETO_SELECTION = 5;
    /** a refresh is already running. */
    public static final int VETO_REFRESHING = 6;

    /** the vertical travel that arms the pull (px — the slop floor). */
    public static final float ARM_PX = 20f;
    /** the velocity veto: a faster vertical drag is a fling (px/s). */
    public static final float VETO_VELOCITY_PX_S = 2000f;
    /** the dwell before the intercept (ms — the probe's answer window). */
    public static final long DWELL_MS = 80L;

    private ScrollChainGate() {}

    /**
     * PURE veto decision. Returns VETO_NONE (0) when the pull may arm,
     * else the veto reason (the diag's ptr veto= value).
     *
     * @param pullEnabled      the LIVE pref (the global toggle)
     * @param homeShown        the start screen is shown
     * @param innerScrollableUp the chain probe's answer: an inner
     *                         scroller under the finger can still scroll up
     * @param dy               the drag's vertical travel (px, down > 0)
     * @param velocityY        the tracked vertical velocity (px/s)
     * @param selectionActive  a text-selection ActionMode owns it
     * @param refreshing       a refresh is already running
     * @param chainPending     the chain probe has not answered yet (the
     *                         conservative veto — never steal what we
     *                         cannot see)
     */
    public static int veto(boolean pullEnabled, boolean homeShown,
            boolean innerScrollableUp, float dy, float velocityY,
            boolean selectionActive, boolean refreshing,
            boolean chainPending) {
        if (!pullEnabled) return VETO_PREF;
        if (homeShown) return VETO_HOME;
        if (refreshing) return VETO_REFRESHING;
        if (selectionActive) return VETO_SELECTION;
        if (innerScrollableUp) return VETO_INNER;
        if (chainPending) return VETO_INNER;
        if (Math.abs(velocityY) >= VETO_VELOCITY_PX_S) return VETO_VELOCITY;
        if (dy < ARM_PX) return VETO_NONE;
        return VETO_NONE;
    }

    /** the veto reason's diag word ("" = none). */
    public static String reason(int v) {
        switch (v) {
            case VETO_INNER: return "inner";
            case VETO_VELOCITY: return "velocity";
            case VETO_PREF: return "pref";
            case VETO_HOME: return "home";
            case VETO_SELECTION: return "sel";
            case VETO_REFRESHING: return "refreshing";
            default: return "";
        }
    }

    /** the horizontal veto: a sideways drag (the toolbar swipe's own
     *  shape) never arms the pull. */
    public static boolean isHorizontal(float dx, float dy) {
        return Math.abs(dx) > Math.abs(dy) * 1.2f;
    }

    /**
     * the in-page chain probe: resolves the element under the finger and
     * walks its ancestors looking for a scrollable container that can
     * still scroll UP (scrollTop > 0). Coordinates are VIEW px — the
     * probe divides by the page's own visual scale in-page (the
     * deprecated WebView.getScale() never enters the page layer).
     * Never throws; {up:false,n:-1} is the unknown answer.
     */
    public static String probeJs(float xView, float yView) {
        return "(function(){try{var s=(window.visualViewport&&visualViewport.scale)||1;"
                + "var x=" + trim(xView) + "/s,y=" + trim(yView) + "/s;"
                + "var e=document.elementFromPoint(x,y);var n=0;"
                + "while(e&&n<12){"
                + "if(e===document.body||e===document.documentElement)break;"
                + "if(e.scrollTop>0&&e.scrollHeight>e.clientHeight+1){"
                + "var st=getComputedStyle(e);"
                + "if(st&&(st.overflowY==='auto'||st.overflowY==='scroll'"
                + "||st.overflow==='auto'||st.overflow==='scroll')){"
                + "return JSON.stringify({up:true,n:n});}}"
                + "n++;e=e.parentElement;}"
                + "return JSON.stringify({up:false,n:n});"
                + "}catch(err){return JSON.stringify({up:false,n:-1})}})();";
    }

    private static String trim(float v) {
        return Float.toString(v);
    }

    /** the probe reply's parse: {up:boolean, n:int} — an unknown/blank
     *  reply answers up=true (the conservative veto: the chain is
     *  unknown, the pull must not steal). */
    public static boolean replySaysInner(String reply) {
        try {
            if (reply == null || reply.trim().isEmpty()
                    || "null".equals(reply.trim())) return true;
            String s = reply.trim();
            if (s.startsWith("\"")) s = s.substring(1, s.length() - 1);
            JSONObject o = new JSONObject(s);
            return o.optBoolean("up", true);
        } catch (Throwable t) {
            return true;
        }
    }

    /** the probe reply's chain depth (the diag's chain= value). */
    public static int replyChainDepth(String reply) {
        try {
            if (reply == null || reply.trim().isEmpty()
                    || "null".equals(reply.trim())) return -1;
            String s = reply.trim();
            if (s.startsWith("\"")) s = s.substring(1, s.length() - 1);
            JSONObject o = new JSONObject(s);
            return o.optInt("n", -1);
        } catch (Throwable t) {
            return -1;
        }
    }
}
