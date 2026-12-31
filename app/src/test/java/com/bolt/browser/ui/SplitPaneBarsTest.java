package com.bolt.browser.ui;

import com.bolt.browser.core.Tab;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

/** v1.4.37-beta109 (P2) — per-pane bars, same-tab no-op, auto-swap, swap. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitPaneBarsTest {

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

    private static boolean hasText(android.view.View v, String want) {
        if (v instanceof android.widget.TextView
                && String.valueOf(((android.widget.TextView) v).getText()).contains(want)) return true;
        if (v instanceof android.view.ViewGroup) {
            android.view.ViewGroup g = (android.view.ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++)
                if (hasText(g.getChildAt(i), want)) return true;
        }
        return false;
    }

    @Test
    public void split_hasPerPaneBarsSwapButton_andNoThickChips() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        assertNotNull("top bar exists", a.splitTopBar);
        assertNotNull("bottom bar exists", a.splitBotBar);
        assertEquals("top web stays child 0", web.web, a.splitTopPane.getChildAt(0));
        assertEquals("bottom home stays child 0", a.homeView, a.splitBotPane.getChildAt(0));
        // zai review fix pin: the pane bar is a toolbar, never an overlay —
        // the web sits BELOW it (44 dp top margin), so the page's top strip
        // stays visible and clickable (github's header corpse).
        assertTrue("the web sits below the pane bar (no cover)",
                ((android.widget.FrameLayout.LayoutParams) web.web.getLayoutParams()).topMargin
                        == com.bolt.browser.util.Fx.dp(a, 44));
        assertTrue("the bottom pane's view sits below its bar too",
                ((android.widget.FrameLayout.LayoutParams) a.homeView.getLayoutParams()).topMargin
                        == com.bolt.browser.util.Fx.dp(a, 44));
        assertTrue("swap button lives on the divider", hasText(a.splitLL, "\u21c5"));
        assertTrue("the thick pick chip is retired", !hasText(a.splitLL, "pick tab"));
    }

    @Test
    public void rePickSameTab_isNoop_pickOtherPaneTab_autoSwaps() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        int topIdx = a.splitTopIdx, botIdx = a.splitBotIdx;
        Tab topBefore = a.splitTopTab;
        // re-pick the pane's own tab: no remount, same object, same child
        a.pickTabForPane(false, topIdx, "tabmenu");
        assertSame("same tab stays mounted", topBefore, a.splitTopTab);
        assertEquals("index unchanged", topIdx, a.splitTopIdx);
        // pick the OTHER pane's tab into bottom => auto-swap
        a.pickTabForPane(true, topIdx, "tabmenu");
        assertEquals("top took the old bottom", botIdx, a.splitTopIdx);
        assertEquals("bottom took the old top", topIdx, a.splitBotIdx);
        assertTrue(a.splitOn());
    }

    @Test
    public void swapButton_swapsTabsAndComplementsRatio() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        int topIdx = a.splitTopIdx, botIdx = a.splitBotIdx;
        float before = a.splitWeight;
        a.swapSplitPanes();
        assertEquals("top/bottom swapped", botIdx, a.splitTopIdx);
        assertEquals("top/bottom swapped", topIdx, a.splitBotIdx);
        if (a.splitLL.getHeight() > 0)
            assertEquals("ratio complemented", 1f - before, a.splitWeight, 0.0001f);
        assertTrue(a.splitOn());
    }
}
