package com.bolt.browser.util;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta2 (P10) — THE CONSUMED-ONCE INTENT LAW's decision probes.
 *
 * The corpse: handleIntent ran on every onCreate with no consumed-once
 * guard and no setIntent erasure; launchMode singleTask re-delivers the
 * task's base VIEW intent on relaunch from Recents while tabs.json had
 * already restored that link tab — +1 duplicate tab per launch.
 *
 * The decision table (IntentGate.shouldHandle — the law the activity
 * rides):
 *   fresh VIEW link, no history flag      -> handle (a genuinely new link)
 *   VIEW link + FLAG_LAUNCHED_FROM_HISTORY -> VETO (the relaunch re-delivery;
 *        tabs.json is the single tab memory)
 *   onNewIntent delivery                  -> ALWAYS handle (never history)
 *   MAIN / null data                      -> nothing to handle
 *   SEARCH/SEND/PROCESS_TEXT              -> handle (their query doors)
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class IntentGateTest {

    private static final int HISTORY = IntentGate.FLAG_LAUNCHED_FROM_HISTORY;

    @Test
    public void freshViewLink_handles() {
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "https://example.edu/page", 0, false));
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "https://example.edu/page",
                android.content.Intent.FLAG_ACTIVITY_NEW_TASK, false));
    }

    @Test
    public void historyRedelivery_vetoes() {
        // THE CORPSE ROW: the Recents relaunch re-delivers the base intent
        // flagged FROM_HISTORY — replaying it duplicated the link tab on
        // every later launch
        assertFalse(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "https://example.edu/page", HISTORY, false));
        assertFalse(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "https://example.edu/page",
                HISTORY | android.content.Intent.FLAG_ACTIVITY_NEW_TASK, false));
    }

    @Test
    public void onNewIntent_alwaysHandles() {
        // a genuinely NEW delivery through onNewIntent (the system never
        // rides the history flag there) — a second, different link opens
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "https://example.edu/other", HISTORY, true));
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "https://example.edu/other", 0, true));
    }

    @Test
    public void nonLinkIntent_ignored() {
        assertFalse(IntentGate.shouldHandle(
                android.content.Intent.ACTION_MAIN, null, 0, false));
        assertFalse(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                null, 0, false));
        // a VIEW with data the app does not load
        assertFalse(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,
                "tel:+15550100", 0, false));
    }

    @Test
    public void searchDoors_handle() {
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_WEB_SEARCH,
                null, 0, false));
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_SEND,
                null, 0, false));
        assertTrue(IntentGate.shouldHandle(IntentGate.ACTION_PROCESS_TEXT,
                null, 0, false));
        // but the same doors ride the history veto (a recents replay of a
        // search task never re-opens its query)
        assertFalse(IntentGate.shouldHandle(IntentGate.ACTION_WEB_SEARCH,
                null, HISTORY, false));
    }

    @Test
    public void archiveShapes_areLinkData() {
        assertTrue(IntentGate.isLinkData("https://example.edu/a.mht"));
        assertTrue(IntentGate.isLinkData("file:///sd/a.mht"));
        assertTrue(IntentGate.isLinkData("content://media/a.mht"));
        assertFalse(IntentGate.isLinkData("about:blank"));
        assertFalse(IntentGate.isLinkData(null));
    }
}
