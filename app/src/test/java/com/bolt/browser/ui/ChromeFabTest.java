package com.bolt.browser.ui;

import android.view.View;
import android.view.ViewGroup;

import com.bolt.browser.R;
import com.bolt.browser.core.Tab;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta110 (P2) — THE FLOATING CHROME BUTTON + single chrome owner:
 * one tap hides/shows ALL chrome at will (normal = global bars; split = both
 * pane bars + grip), split fullscreen hides/restores consistently, and no
 * resume/IME path ever brings the global bars back over the panes.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ChromeFabTest {

    /** zai review round 0: the FAB's hidden-chrome state persists now (it
     *  survives a restart by design) — each probe starts from a clean record. */
    @Before
    public void clearSavedChromeState() {
        com.bolt.browser.util.Prefs.get(org.robolectric.RuntimeEnvironment.getApplication())
                .remove("splitState");
        com.bolt.browser.util.Prefs.get(org.robolectric.RuntimeEnvironment.getApplication()).set("chromeHidden", false);
    }

    private static ActivityController<BrowserActivity> controller() {
        ActivityController<BrowserActivity> c =
                Robolectric.buildActivity(BrowserActivity.class).setup();
        BrowserActivity a = c.get();
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return c;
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

    private static View byDesc(View v, String want) {
        if (v == null) return null;
        CharSequence cd = v.getContentDescription();
        if (cd != null && want.contentEquals(cd)) return v;
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = byDesc(g.getChildAt(i), want);
                if (r != null) return r;
            }
        }
        return null;
    }

    private static View fab(BrowserActivity a) {
        return byDesc(a.findViewById(R.id.fl_root), "Hide or show bars");
    }

    @Test
    public void fabExists_togglesNormalChrome() {
        BrowserActivity a = controller().get();
        View f = fab(a);
        assertNotNull("the floating chrome button is installed", f);
        // v1.4.37-beta113 re-point (P1, dated): THE RESTORE-DOOR LAW — the
        // button shows only when there IS hidden chrome to restore (the
        // owner: "I don't want the fullscreen button due to split screen
        // to remain after I exit split screen"). A fresh fully-restored
        // normal-mode screen carries NO button; the tap-to-hide door that
        // reveals it runs through the chrome-fab toggle below.
        assertEquals("restored normal chrome: the door is GONE",
                View.GONE, f.getVisibility());
        View tg = a.findViewById(R.id.top_group);
        View bb = a.findViewById(R.id.bottombar);
        assertEquals(View.VISIBLE, tg.getVisibility());
        assertEquals(View.VISIBLE, bb.getVisibility());
        a.toggleChromeByFab();
        assertTrue("tap hides chrome", a.chromeHidden);
        assertEquals("top chrome hidden", View.GONE, tg.getVisibility());
        assertEquals("bottom chrome hidden", View.GONE, bb.getVisibility());
        assertEquals("hidden chrome: the restore door SHOWS",
                View.VISIBLE, f.getVisibility());
        a.toggleChromeByFab();
        assertFalse("second tap brings chrome back", a.chromeHidden);
        assertEquals("top chrome back", View.VISIBLE, tg.getVisibility());
        assertEquals("bottom chrome back", View.VISIBLE, bb.getVisibility());
        assertEquals("restored chrome hides the door again",
                View.GONE, f.getVisibility());
    }

    @Test
    public void fabTogglesSplitPaneBarsOnly() {
        BrowserActivity a = controller().get();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        View tg = a.findViewById(R.id.top_group);
        View bb = a.findViewById(R.id.bottombar);
        assertEquals("global top is gone in split", View.GONE, tg.getVisibility());
        assertEquals("global bottom is gone in split", View.GONE, bb.getVisibility());
        View f = fab(a);
        assertNotNull(f);
        f.performClick();
        assertEquals("top pane bar hides", View.GONE, a.splitTopBar.getVisibility());
        assertEquals("bottom pane bar hides", View.GONE, a.splitBotBar.getVisibility());
        assertEquals("global bottom stays gone", View.GONE, bb.getVisibility());
        f.performClick();
        assertEquals("top pane bar returns", View.VISIBLE, a.splitTopBar.getVisibility());
        assertEquals("bottom pane bar returns", View.VISIBLE, a.splitBotBar.getVisibility());
        assertEquals("global bottom STILL gone in split", View.GONE, bb.getVisibility());
    }

    @Test
    public void splitFullscreen_hidesAndRestoresAllChrome() {
        BrowserActivity a = controller().get();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        a.setSplitFullscreen(true, "pane");
        assertEquals(View.GONE, a.splitTopBar.getVisibility());
        assertEquals(View.GONE, a.splitBotBar.getVisibility());
        if (a.splitGripView != null)
            assertEquals("divider grip visual hidden", 0f, a.splitGripView.getAlpha(), 0.001f);
        assertEquals("global bottom stays gone", View.GONE,
                a.findViewById(R.id.bottombar).getVisibility());
        a.setSplitFullscreen(false, "pane");
        assertEquals(View.VISIBLE, a.splitTopBar.getVisibility());
        assertEquals(View.VISIBLE, a.splitBotBar.getVisibility());
        if (a.splitGripView != null)
            assertEquals("divider grip visual restored", 1f, a.splitGripView.getAlpha(), 0.001f);
    }

    @Test
    public void splitSurvivesResume_withoutGhostGlobalBar() {
        ActivityController<BrowserActivity> c = controller();
        BrowserActivity a = c.get();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        c.pause().resume();
        assertTrue("split still mounted after resume", a.splitOn());
        assertEquals("no global bottom ghost on resume", View.GONE,
                a.findViewById(R.id.bottombar).getVisibility());
        assertEquals("no global top ghost on resume", View.GONE,
                a.findViewById(R.id.top_group).getVisibility());
    }

    @Test
    public void imeReassert_doesNotResurrectGlobalBarInSplit() {
        BrowserActivity a = controller().get();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        a.reassertKbBarState(true);
        a.reassertKbBarState(false);
        assertEquals("IME reassert keeps the global bottom gone", View.GONE,
                a.findViewById(R.id.bottombar).getVisibility());
        assertEquals("IME reassert keeps the global top gone", View.GONE,
                a.findViewById(R.id.top_group).getVisibility());
    }
}
