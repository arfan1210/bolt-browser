package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P5) — THE COSMETIC PAGE-MARKER GUARD (PURE,
 * gate-compiled). THE NEW MECHANISM (the law's second failed read-back
 * on the youtube inj climb forbids tuned constants).
 *
 * The beta2 corpse: the once-per-document guard was a JAVA token keyed
 * on a mutable generation counter — onPageStarted bumps the gen on
 * EVERY m.youtube.com same-document (pushState) hop, so each hop
 * re-armed the guard and the 32 KB cosmetic payload re-sent (the
 * field's inj=3/4/5, bytes +32,016 per hop). The honest once-per-
 * DOCUMENT guard cannot live in Java: Java cannot see document
 * identity. It lives IN THE PAGE: window.__boltCosmeticArmed is set by
 * the injected payload itself, survives same-document hops, and dies
 * with the document (a real navigation gets a fresh global scope and a
 * fresh payload — the law holds).
 *
 * THE CONSULT: before any cosmetic payload, Java sends a tiny counted
 * eval that reads the page marker; the answer gates the 32 KB payload.
 * The finished-document backstop consults the marker FIRST. Java-side
 * tokens keep no cosmetic authority at all.
 */
public final class CosmeticGuard {

    /** send the tiny consult (the answer injects when the page is
     *  unarmed). */
    public static final int CONSULT = 1;
    /** skip: a consult is already in flight (its answer owns the
     *  inject), or the page marker says armed (the payload rides). */
    public static final int SKIP = 0;

    private CosmeticGuard() {}

    /**
     * PURE door decision.
     *
     * @param consultInFlight a consult was sent and its answer has not
     *                        landed yet (belt: the commit and finish
     *                        doors never double-consult)
     * @param pageArmedKnown  the page marker's last known value said
     *                        ARMED for this view's current document
     */
    public static int door(boolean consultInFlight, boolean pageArmedKnown) {
        if (consultInFlight) return SKIP;
        if (pageArmedKnown) return SKIP;
        return CONSULT;
    }

    /** the tiny consult: reads the page marker, costs ~45 B (the armed
     *  document's whole per-hop injection budget, the field's acceptance
     *  row inj<=2 / bytes<=~2 KB per hop). */
    public static String consultJs() {
        return "(function(){try{return window.__boltCosmeticArmed===1?1:0}"
                + "}catch(e){return 0}})();";
    }
}
