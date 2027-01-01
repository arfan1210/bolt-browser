package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P9) — THE SPAWNED-CHILD BACK LAW (PURE, gate-compiled).
 *
 * The field corpse: a tab spawned directly with a link or download holds
 * its own home/blank or the dead download entry in its WebView history,
 * so Back walks THERE ("Back lands on that tab's HOME") instead of
 * closing the child and returning to the page that spawned it.
 *
 * THE MAINTAINER'S SCOPE (locked): the Back-closes-tab law applies ONLY
 * to tabs spawned directly with a link or download — the external VIEW
 * door, the long-press "open in new tab" sheet, the popup new-tab child,
 * a download-spawned tab. NEVER to tabs the user created blank
 * themselves (they keep today's semantics: Back from a blank tab closes
 * it to the previous tab / offers exit, exactly as before).
 *
 * Decision table (the gate probe pins every row):
 *   spawned=false                          -> 0 (the classic path)
 *   spawned=true, no real page behind      -> 2 (close-to-parent; the
 *        birth entries behind the current item are the child's own
 *        home/blank or the dead download entry — walking there is the
 *        corpse)
 *   spawned=true, a real page behind       -> 1 (an ordinary history step
 *        — the child genuinely navigated; Back walks the real history)
 *   openerTid=0 (external VIEW door)       -> still 2/1 by the same rows;
 *        the ACTIVATION fallback (the most recent non-child tab) lives in
 *        the caller, not here.
 */
public final class TabBackGate {

    /** leave to the caller's classic path (history step / close / exit). */
    public static final int CLASSIC = 0;
    /** an ordinary back-history step. */
    public static final int HISTORY_STEP = 1;
    /** close the child and activate its opener. */
    public static final int CLOSE_TO_PARENT = 2;

    private TabBackGate() {}

    /** is [u] one of the child's own birth/dead entries? */
    public static boolean isBirthEntry(String u, String birthUrl, String dlUrl) {
        if (u == null) return true;                    // a null entry is dead
        if (u.equals("about:blank")) return true;
        if (u.startsWith("data:")) return true;        // a loadData artifact
        if (birthUrl != null && !birthUrl.isEmpty() && u.equals(birthUrl))
            return true;
        if (dlUrl != null && !dlUrl.isEmpty() && u.equals(dlUrl)) return true;
        return false;
    }

    /**
     * PURE decision.
     *
     * @param spawned   the tab carries spawnedWithUrl (born with a link)
     * @param backUrls  the WebView's back entries BEHIND the current item,
     *                  oldest first (empty when canGoBack() is false)
     * @param birthUrl  the url the tab was spawned with ("" unknown)
     * @param dlUrl     the tab's armed download url ("" none)
     */
    public static int decide(boolean spawned, String[] backUrls,
            String birthUrl, String dlUrl) {
        if (!spawned) return CLASSIC;
        if (backUrls == null || backUrls.length == 0) return CLOSE_TO_PARENT;
        for (String u : backUrls) {
            if (!isBirthEntry(u, birthUrl, dlUrl)) return HISTORY_STEP;
        }
        return CLOSE_TO_PARENT;
    }
}
