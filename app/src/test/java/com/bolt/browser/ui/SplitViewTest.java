package com.bolt.browser.ui;

import com.bolt.browser.core.Tab;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta105 (P1) — THE SPLIT VIEW BEHAVIORAL PROBES. The beta34 split
 * read Tab.homeView for the fresh bottom home tab; that field is never
 * populated (the start page is the activity's shared homeView singleton), so
 * split always answered "Can't split this tab" after leaking a tab. These
 * probes drive the REAL enter/exit paths under Robolectric.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitViewTest {

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        // TabManager is a process singleton: clear the previous test's tabs so
        // every probe starts on one fresh home tab.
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

    /** THE HOME GUARD: split refuses BEFORE creating a tab on the home page. */
    @Test
    public void enterSplit_fromHome_refusesWithoutLeakingATab() {
        BrowserActivity a = fresh();
        int before = a.tm.tabs.size();
        a.enterSplitView();
        assertFalse("split never mounts on the shared home view", a.splitOn());
        assertEquals("no fresh tab leaked on the refusal", before, a.tm.tabs.size());
    }

    /** THE MAIN PATH: a web tab on top + the fresh home tab below mount, the
     *  panes hold real views, and exit restores the top tab without a crash. */
    @Test
    public void enterSplit_webTop_mountsBothPanes_andExitRestoresTop() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        int before = a.tm.tabs.size();
        a.enterSplitView();
        assertTrue("split mounted", a.splitOn());
        assertEquals("one fresh bottom tab added", before + 1, a.tm.tabs.size());
        assertNotNull("top pane exists", a.splitTopPane);
        assertNotNull("bottom pane exists", a.splitBotPane);
        assertEquals("top pane holds the web view", web.web, a.splitTopPane.getChildAt(0));
        assertEquals("bottom pane holds the shared home view (not Tab.homeView)",
                a.homeView, a.splitBotPane.getChildAt(0));
        assertEquals("the fresh bottom tab is a home tab",
                true, a.tm.tabs.get(a.splitBotIdx).isHome);
        // exit: the top tab retakes the pane, both tabs stay alive
        int tabsNow = a.tm.tabs.size();
        a.exitSplitView(false);
        assertFalse("split closed", a.splitOn());
        assertEquals("both tabs stay alive on exit", tabsNow, a.tm.tabs.size());
        assertEquals("the top web retakes flContent", web.web,
                a.flContent.getChildAt(a.flContent.getChildCount() - 1));
        assertEquals("the top tab is active again", web, a.tm.current());
    }

    /** THE PANE-NAVIGATION LAW: the bottom home pane leaves home through the
     *  ordinary omnibox funnel — the built web replaces the home view INSIDE
     *  the bottom pane (the beta34 showTab early-return left the home view
     *  stuck in the pane and the new page attached to the single pane). */
    @Test
    public void navigateBottomHomePane_swapsInBuiltWebInsideThePane() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        a.setSplitFocus(true);
        a.loadInTab("example.org");
        Tab bot = a.tm.tabs.get(a.splitBotIdx);
        assertFalse("the bottom tab left home", bot.isHome);
        assertNotNull("the bottom tab built its web", bot.web);
        assertEquals("the bottom pane holds the new web", bot.web,
                a.splitBotPane.getChildAt(0));
        assertTrue("the pair stays mounted", a.splitOn());
        assertNotNull("the top pane still holds its web",
                a.splitTopPane.getChildAt(0));
    }

    /** THE MEMBER-CLOSE LAW: closing the bottom member tears the pair down
     *  cleanly (no stale index/pane, no crash) and shows the surviving tab. */
    @Test
    public void closeBottomMember_exitsSplitCleanly() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        int botIdx = a.splitBotIdx;
        a.tm.close(botIdx);
        a.showTab(Math.max(0, a.tm.active));
        assertFalse("a vanished member unmounts the pair", a.splitOn());
        assertTrue("the surviving web tab stays in the list", a.tm.tabs.contains(web));
    }
}
