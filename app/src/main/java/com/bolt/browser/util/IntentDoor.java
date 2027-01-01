package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P7) — THE INTENT DOOR LAW (PURE, gate-compiled).
 *
 * The field corpse: "intent view face=main act=android.intent.action.MAIN
 * tab=new host=" — the LAUNCHER intent printed a tab-spawn line it never
 * earned (the diag sat BEFORE any spawn decision and printed 'tab=new'
 * for every gate-passing delivery), and the tab count crept 71->72->74
 * across cold launches. Two laws:
 *
 *  1. THE DIAG TELLS THE TRUTH: the spawn diag fires ONLY for a door
 *     that actually spawns a tab — VIEW/SEND/WEB_SEARCH/PROCESS_TEXT
 *     carrying a real link/query. A MAIN/launcher delivery NEVER spawns
 *     a tab (restore only) and NEVER prints a spawn line.
 *  2. TABS.JSON IS THE ONLY TAB MEMORY: a COLD (onCreate) VIEW delivery
 *     whose URL already rides a restored tab is the task's base intent
 *     being re-delivered (the OEM drops the history flag) — a REPLAY,
 *     vetoed. A genuinely NEW external link (its URL rides no tab) still
 *     opens its tab. A warm onNewIntent delivery always handles (the
     * beta2 consumed-once law's shape).
 */
public final class IntentDoor {

    private IntentDoor() {}

    /**
     * does THIS action+data pair spawn a tab (and earn the spawn diag)?
     * A MAIN/launcher intent never does; a link door without data never
     * does; a link/search door with a real target does.
     *
     * @param action the intent action (null-safe)
     * @param data   the link target (VIEW/file/content) or the resolved
     *               query text (WEB_SEARCH/SEND/PROCESS_TEXT doors)
     */
    public static boolean spawnsTab(String action, String data) {
        if (!IntentGate.isHandlingAction(action)) return false;
        if (data == null || data.trim().isEmpty()) return false;
        return true;
    }

    /**
     * the cold-replay veto: a cold VIEW whose URL already rides a
     * restored tab is the base intent's re-delivery — tabs.json holds
     * that link already; replaying it is the creep corpse. Only an
     * http(s) target is compared (file/content doors stay one-shot).
     */
    public static boolean isReplay(String url, String[] heldUrls) {
        if (url == null || !url.startsWith("http")) return false;
        if (heldUrls == null) return false;
        for (String h : heldUrls) {
            if (url.equals(h)) return true;
        }
        return false;
    }
}
