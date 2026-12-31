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
        // the web sits BESIDE it, so the page's own edges stay visible and
        // clickable (github's header corpse).
        // v1.4.37-beta112 (P5.2) re-point: the BOTTOM pane's bar now anchors
        // at the pane's BOTTOM edge (owner b/g — the bottom tab bar), so the
        // bottom pane's view carries its 44dp inset on the BOTTOM margin
        // (was: topMargin with a top-anchored bar).
        assertTrue("the web sits below the pane bar (no cover)",
                ((android.widget.FrameLayout.LayoutParams) web.web.getLayoutParams()).topMargin
                        == com.bolt.browser.util.Fx.dp(a, 44));
        assertTrue("the bottom pane's view sits ABOVE its bottom bar",
                ((android.widget.FrameLayout.LayoutParams) a.homeView.getLayoutParams()).bottomMargin
                        == com.bolt.browser.util.Fx.dp(a, 44));
        // P5.2: the bar-gravity law — top pane's bar at TOP, bottom pane's
        // bar at the pane's BOTTOM (the screen bottom).
        assertTrue("the top bar anchors at the pane top",
                ((android.widget.FrameLayout.LayoutParams) a.splitTopBar.getLayoutParams()).gravity
                        == android.view.Gravity.TOP);
        assertTrue("the bottom bar anchors at the screen bottom",
                ((android.widget.FrameLayout.LayoutParams) a.splitBotBar.getLayoutParams()).gravity
                        == android.view.Gravity.BOTTOM);
        assertTrue("swap button lives on the divider", hasText(a.splitLL, "\u21c5"));
        assertTrue("the thick pick chip is retired", !hasText(a.splitLL, "pick tab"));
    }

    @Test
    public void splitFullscreen_collapsesBarInsets_thePageFillsThePane() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        // P5.1 — THE BAR-INSET LAW: hiding the pane bars (split fullscreen)
        // collapses BOTH panes' web insets to 0 so the page FILLS the pane —
        // the beta111 corpse was the unpainted 44dp strip behind a gone bar
        // (the owner's black bar).
        a.setSplitFullscreen(true, "test");
        assertTrue(((android.widget.FrameLayout.LayoutParams) web.web.getLayoutParams()).topMargin == 0);
        assertTrue(((android.widget.FrameLayout.LayoutParams) a.homeView.getLayoutParams()).bottomMargin == 0);
        assertTrue("the bars are gone",
                a.splitTopBar.getVisibility() == android.view.View.GONE
                        && a.splitBotBar.getVisibility() == android.view.View.GONE);
        a.setSplitFullscreen(false, "test");
        assertTrue("showing restores the insets",
                ((android.widget.FrameLayout.LayoutParams) web.web.getLayoutParams()).topMargin
                        == com.bolt.browser.util.Fx.dp(a, 44));
        assertTrue(((android.widget.FrameLayout.LayoutParams) a.homeView.getLayoutParams()).bottomMargin
                        == com.bolt.browser.util.Fx.dp(a, 44));
    }

    @Test
    public void exitSplit_resetsPaneInsets_noBlackBarLeftover() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        android.view.View botHome = a.homeView;
        a.exitSplitView(false);
        assertTrue(!a.splitOn());
        // P5.3 — EXIT CLEANUP: the pane views' bar insets reset to 0 so the
        // single-pane re-attach never carries the 44dp leftover (the
        // owner's black top bar after exiting split).
        assertTrue("the top pane's view lost its inset",
                ((android.widget.FrameLayout.LayoutParams) web.web.getLayoutParams()).topMargin == 0);
        assertTrue("the bottom pane's view lost its inset",
                ((android.widget.FrameLayout.LayoutParams) botHome.getLayoutParams()).bottomMargin == 0);
    }

    @Test
    public void exitSplit_fullRestore_noHoverButtonNoHiddenChrome() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        // the split-induced hidden chrome (the FAB tap or split fullscreen)
        a.toggleChromeByFab();
        assertTrue("chrome hidden inside split", a.chromeHidden);
        a.exitSplitView(false);
        assertTrue(!a.splitOn());
        // P113 (P1) — THE EXIT FULL-RESTORE: the split session's hidden-
        // chrome state dies with the split; the global bars re-assert
        // VISIBLE; the hover/FAB button (the restore door) leaves with
        // nothing left to restore (the owner: "I don't want the fullscreen
        // button due to split screen to remain after I exit split screen").
        assertFalse("the split session's hidden chrome cleared", a.chromeHidden);
        android.view.View tg = a.findViewById(com.bolt.browser.R.id.top_group);
        android.view.View bb = a.findViewById(com.bolt.browser.R.id.bottombar);
        assertTrue("the top bar container is back",
                tg == null || tg.getVisibility() == android.view.View.VISIBLE);
        assertTrue("the bottom bar is back",
                bb == null || bb.getVisibility() == android.view.View.VISIBLE);
        assertTrue("the hover button left with the split",
                a.hoverBtn == null || !a.hoverBtn.shown());
    }

    @Test
    public void splitFullscreen_showsTheRestoreDoor_restoredChromeHidesIt() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        a.setSplitFullscreen(true, "test");
        assertTrue("the restore door shows while split fullscreen hides chrome",
                a.hoverBtn != null && a.hoverBtn.shown());
        a.setSplitFullscreen(false, "test");
        assertTrue("restored pane chrome hides the door",
                a.hoverBtn != null && !a.hoverBtn.shown());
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
