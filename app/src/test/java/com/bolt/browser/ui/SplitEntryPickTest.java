package com.bolt.browser.ui;

import android.content.Intent;

import com.bolt.browser.core.Tab;
import com.bolt.browser.R;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.Shadows;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta112 (P4) — THE SPLIT ENTRY PICKER.
 *
 * The beta111 corpse: entering split ALWAYS created a fresh home tab for
 * the bottom pane (the owner: "Split view by default opens a new tab every
 * time instead of letting me choose the second tab"). The fix: the menu
 * door opens the grouped tabs menu in ENTRY pick mode (pick_pane=bot +
 * pick_enter, REQ_SPLIT_ENTER); the dock's + New tab answers the explicit
 * New blank tab marker (the legacy fresh-tab enter); a picked EXISTING tab
 * mounts below the current one and is never closed by a failed mount.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitEntryPickTest {

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return a;
    }

    private static Tab addWebTab(BrowserActivity a, String url) {
        Tab t = new Tab();
        t.isHome = false;
        t.url = url;
        t.title = "Page";
        a.tm.addTab(t);
        a.showTab(a.tm.active);
        return t;
    }

    @Test
    public void enteringSplit_launchesTheTabsMenuInEntryPickMode() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitViaPicker();
        assertTrue("no pair mounted before the pick", !a.splitOn());
        Intent i = Shadows.shadowOf(a).getNextStartedActivity();
        assertNotNull("the grouped tabs menu opened", i);
        assertEquals("pick-for-the-bottom-pane",
                "bot", i.getStringExtra("pick_pane"));
        assertTrue("the ENTRY flag rides the intent",
                i.getBooleanExtra("pick_enter", false));
    }

    @Test
    public void enteringSplit_onAHomeTab_isRefusedBeforeTheMenu() {
        BrowserActivity a = fresh();   // the single tab is the home tab
        a.enterSplitViaPicker();
        assertTrue("split still off", !a.splitOn());
        // no menu launch: the home guard answered first (nothing was started)
        Intent i = Shadows.shadowOf(a).getNextStartedActivity();
        assertTrue("no tabs menu (the home guard refused)",
                i == null || !"bot".equals(i.getStringExtra("pick_pane")));
    }

    @Test
    public void thePickedTab_mountsBelowCurrent_andIsNeverClosed() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        Tab second = addWebTab(a, "https://second.example.com/");
        int sizeBefore = a.tm.tabs.size();
        // the CURRENT tab (the one the user is on when entering split) is the
        // FIRST web tab — the second was just opened in the background
        synchronized (a.tm.tabs) { a.tm.active = a.tm.tabs.indexOf(web); }
        a.showTab(a.tm.active);
        a.enterSplitWithTab(second);
        assertTrue("the pair mounted", a.splitOn());
        assertSame("the current tab stays the top pane", web, a.splitTopTab);
        assertSame("the picked tab takes the bottom pane", second, a.splitBotTab);
        assertEquals("the picked (pre-existing) tab is never closed",
                sizeBefore, a.tm.tabs.size());
    }

    @Test
    public void theTabsMenuDock_answersNewBlankTab_inEntryPickMode() {
        android.content.Context app = org.robolectric.RuntimeEnvironment.getApplication();
        Intent i = new Intent(app, TabsActivity.class)
                .putExtra("pick_pane", "bot")
                .putExtra("pick_enter", true);
        TabsActivity t = Robolectric.buildActivity(TabsActivity.class, i).setup().get();
        t.findViewById(R.id.btn_new_tab).performClick();
        Intent result = Shadows.shadowOf(t).getResultIntent();
        assertNotNull("the dock answered the entry pick", result);
        assertTrue("the answer is the explicit New blank tab marker",
                result.getBooleanExtra("new_blank", false));
    }
}
