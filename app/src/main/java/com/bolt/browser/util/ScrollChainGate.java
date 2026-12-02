package com.bolt.browser.util;

import org.json.JSONObject;

/**
 * v1.4.37-beta4 (P2) — THE PTR SCROLL-CHAIN GATE (PURE, gate-compiled).
 * v1.4.37 wip5 (P1) — THE NESTED-SCROLL AUTHORITY (the mechanism switch;
 * two-strikes: beta4's read-back "PTR never commits anywhere, every drag
 * logs ptr veto=inner scrollY=0 chain=-1" forbids tuning the old gates).
 *
 * The beta4 corpse: the JS chain probe NEVER ANSWERED on the field
 * device (the renderer is busy scrolling — the evaluateJavascript reply
 * never lands inside the gesture), and the beta4 gate VETOED ON
 * UNKNOWN: chainPending -> VETO_INNER (ScrollChainGate:75 of beta4) and
 * replySaysInner's conservative TRUE for a null/blank reply — so every
 * natural pull crossed the 20 px arm slop inside the 150 ms pending
 * window and died. THE NEW MECHANISM:
 *
 *   1. THE PRIMARY ARM AUTHORITY IS THE NESTED-SCROLL CONTRACT. The
 *      pane is the nested-scroll parent; Chromium's AwContents CONSUMES
 *      the drag for an inner scroller (an AI chat's inner div) and
 *      dispatches the UNCONSUMED remainder only when nothing anywhere
 *      can scroll up — the overscroll intent. The pane's arm decision
 *      rides that dispatch (nestedArm): the content consumed anything
 *      this gesture -> an inner scroller owns the drag, never arm;
 *      the unconsumed-at-top remainder after the dwell -> pull.
 *   2. THE JS CHAIN PROBE IS A SECONDARY VETO ONLY ON A POSITIVE
 *      ANSWER (an inner scroller under the finger can still scroll
 *      up). A timeout/unknown NEVER vetoes — it only skips the
 *      secondary veto (a silent probe can never kill a pull again).
 *   3. THE VELOCITY GATE + THE DWELL STAY (a fast vertical fling is a
 *      scroll, not a pull; the arm waits out the probe's answer
 *      window). The per-site opt-out + the sensitivity row stay.
 */
public final class ScrollChainGate {

    /** no veto — the pull may arm. */
    public static final int VETO_NONE = 0;
    /** a POSITIVE probe answer: an inner scroller under the finger can
     *  still scroll up (veto=inner is THIS row only — never the
     *  unknown/pending row beta4 had). */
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
     * PURE veto decision for the TOUCH DOOR (the pane's intercept
     * fallback — it arms only when the nested dispatch never engaged;
     * wip5 P1). Returns VETO_NONE (0) when the pull may arm, else the
     * veto reason (the diag's ptr veto= value).
     *
     * v1.4.37 wip5: THE PENDING LEG IS GONE — an unknown chain NEVER
     * vetoes (the beta4 corpse); the caller passes the probe's ANSWER
     * only (false = not-inner or unknown).
     *
     * @param pullEnabled      the LIVE pref (the global toggle)
     * @param homeShown        the start screen is shown
     * @param innerScrollableUp a POSITIVE probe answer: an inner
     *                         scroller under the finger can still scroll up
     * @param dy               the drag's vertical travel (px, down > 0)
     * @param velocityY        the tracked vertical velocity (px/s)
     * @param selectionActive  a text-selection ActionMode owns it
     * @param refreshing       a refresh is already running
     */
    public static int veto(boolean pullEnabled, boolean homeShown,
            boolean innerScrollableUp, float dy, float velocityY,
            boolean selectionActive, boolean refreshing) {
        if (!pullEnabled) return VETO_PREF;
        if (homeShown) return VETO_HOME;
        if (refreshing) return VETO_REFRESHING;
        if (selectionActive) return VETO_SELECTION;
        if (innerScrollableUp) return VETO_INNER;
        if (Math.abs(velocityY) >= VETO_VELOCITY_PX_S) return VETO_VELOCITY;
        if (dy < ARM_PX) return VETO_NONE;
        return VETO_NONE;
    }

    /**
     * v1.4.37 wip5 (P1) — THE NESTED-SCROLL AUTHORITY (the PRIMARY arm
     * decision, PURE). The pane's nested dispatch IS the truth: an
     * unconsumed downward remainder at the WebView's top after the
     * dwell, with nothing consumed by the content across the gesture
     * and no positive probe answer, IS the overscroll intent = pull.
     *
     * @param pullEnabled     the LIVE pref
     * @param homeShown       the start screen is shown
     * @param selectionActive a text-selection ActionMode owns it
     * @param refreshing      a refresh is already running
     * @param probeInner      a POSITIVE probe answer (the secondary
     *                        veto — an inner scroller can still scroll
     *                        up under the finger)
     * @param contentConsumed the content consumed any dy this gesture
     *                        (an inner scroller owns the drag)
     * @param velocityY       the tracked vertical velocity (px/s)
     * @param dwellOk         the dwell elapsed (the probe's window)
     */
    public static boolean nestedArm(boolean pullEnabled, boolean homeShown,
            boolean selectionActive, boolean refreshing, boolean probeInner,
            boolean contentConsumed, float velocityY, boolean dwellOk) {
        if (!pullEnabled) return false;
        if (homeShown) return false;
        if (refreshing) return false;
        if (selectionActive) return false;
        if (probeInner) return false;
        if (contentConsumed) return false;
        if (Math.abs(velocityY) >= VETO_VELOCITY_PX_S) return false;
        if (!dwellOk) return false;
        return true;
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

    /**
     * the probe reply's parse: {up:boolean, n:int} — v1.4.37 wip5 (P1):
     * an unknown/blank/unparseable reply answers FALSE (NO VETO — the
     * beta4 conservative TRUE was the corpse: a silent probe killed
     * every pull). Only a WELL-FORMED up:true answer vetoes (the
     * secondary veto).
     */
    public static boolean replySaysInner(String reply) {
        try {
            if (reply == null || reply.trim().isEmpty()
                    || "null".equals(reply.trim())) return false;
            String s = reply.trim();
            if (s.startsWith("\"")) s = s.substring(1, s.length() - 1);
            JSONObject o = new JSONObject(s);
            return o.optBoolean("up", false);
        } catch (Throwable t) {
            return false;
        }
    }

    /** the probe reply's chain depth (the diag's chain= value; -1 =
     *  unknown — the diag word for it is timeout, never a veto). */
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
