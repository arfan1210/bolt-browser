package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P10) — THE CONSUMED-ONCE INTENT LAW (PURE, gate-compiled).
 *
 * The corpse: a link opened from an external app DUPLICATED as a new tab
 * on every later Bolt launch. Mechanism (verified on wip1,
 * BrowserActivity.java:635 + 752-759): handleIntent(getIntent()) ran on
 * EVERY onCreate with no consumed-once guard and no setIntent erasure;
 * launchMode is singleTask (AndroidManifest.xml:63), so relaunching the
 * task — the Recents card, the OEM "recent tasks" surface, activity
 * recreation after process death — RE-DELIVERS the task's base intent,
 * the original ACTION_VIEW, while TabManager's constructor had already
 * restored that link tab from tabs.json. Two tab memories, one link,
 * +1 tab per launch.
 *
 * THE LAW: each VIEW/SEND/WEB_SEARCH/PROCESS_TEXT intent instance is
 * handled EXACTLY ONCE. A history re-delivery (the Recents/relaunch
 * shape — the system marks it FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) is
 * NEVER a fresh link: tabs.json is the single tab memory. A genuinely
 * NEW external link (no history flag, or delivered through onNewIntent)
 * still opens its new tab (the P7 law).
 *
 * Belt + braces in BrowserActivity: the gate below decides, and after
 * handling the caller ERASES the activity's intent
 * (setIntent(ACTION_MAIN)) so any later getIntent() is inert.
 */
public final class IntentGate {

    /** Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY — the relaunch marker
     *  (kept as a literal so this class compiles with zero Android
     *  imports, exactly like QrCore). */
    public static final int FLAG_LAUNCHED_FROM_HISTORY = 0x00100000;

    /** the actions the consumed-once law covers (the link + search doors). */
    public static final String ACTION_VIEW = "android.intent.action.VIEW";
    public static final String ACTION_SEND = "android.intent.action.SEND";
    public static final String ACTION_WEB_SEARCH =
            "android.intent.action.WEB_SEARCH";
    public static final String ACTION_PROCESS_TEXT =
            "android.intent.action.PROCESS_TEXT";

    private IntentGate() {}

    /** a link or search intent this app resolves into a tab. */
    public static boolean isHandlingAction(String action) {
        return ACTION_VIEW.equals(action) || ACTION_SEND.equals(action)
                || ACTION_WEB_SEARCH.equals(action)
                || ACTION_PROCESS_TEXT.equals(action);
    }

    /** the data shapes handleIntent loads (the VIEW branch's own list). */
    public static boolean isLinkData(String data) {
        if (data == null) return false;
        return data.startsWith("http") || data.startsWith("file://")
                || data.startsWith("content://");
    }

    /**
     * PURE decision: should THIS delivery be handled?
     *
     * @param action   the intent's action (null-safe)
     * @param data     the intent's data string (null-safe)
     * @param flags    the intent's flags
     * @param fromNewIntent  true when the delivery arrived through
     *                       onNewIntent (a genuinely new delivery — the
     *                       system never rides the history flag there)
     */
    public static boolean shouldHandle(String action, String data,
            int flags, boolean fromNewIntent) {
        if (fromNewIntent) return true;
        if (!isHandlingAction(action)) return false;
        boolean hasQuery = ACTION_WEB_SEARCH.equals(action)
                || ACTION_SEND.equals(action)
                || ACTION_PROCESS_TEXT.equals(action);
        if (!isLinkData(data) && !hasQuery) return false;
        // THE HISTORY VETO: a relaunch from Recents/OEM recents re-delivers
        // the task's base intent flagged FROM_HISTORY — tabs.json already
        // holds that link tab; replaying it is the duplication corpse.
        if ((flags & FLAG_LAUNCHED_FROM_HISTORY) != 0) return false;
        return true;
    }
}
