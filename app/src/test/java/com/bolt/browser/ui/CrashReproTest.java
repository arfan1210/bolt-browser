package com.bolt.browser.ui;

import android.app.Activity;
import android.content.Intent;
import android.view.View;

import com.bolt.browser.R;
import com.bolt.browser.core.Tab;
import com.bolt.browser.util.CrashLog;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta110 (P1.2) — the split-pick crash repros r1-r6 + the crash
 * record. The picker returns a tab ID which resolves against the CURRENT
 * live tab list by identity; every pick path runs under the wrapper, and a
 * stale id is an honest no-op (never an index into a stale/other list).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class CrashReproTest {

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

    private static Intent result(long tid) {
        Intent i = new Intent();
        i.putExtra("tab_tid", tid);
        return i;
    }

    @Test
    public void r1_pickResult_appliesByTid() {
        BrowserActivity a = controller().get();
        Tab t1 = addWebTab(a, "https://example.com/a");
        addWebTab(a, "https://example.com/b");
        Tab t3 = addWebTab(a, "https://example.com/c");
        a.showTab(a.tm.tabs.indexOf(t1));
        a.enterSplitView();
        assertTrue("split mounted", a.splitOn());
        a.onActivityResult(BrowserActivity.REQ_SPLIT_PICK_BOT, Activity.RESULT_OK, result(t3.tid));
        assertSame("the picked tab is the bottom member (resolved by identity)", t3, a.splitBotTab);
        assertTrue("split stays mounted", a.splitOn());
    }

    @Test
    public void r2_pickAfterBackgroundResume_applies_andNoGhost() {
        ActivityController<BrowserActivity> c = controller();
        BrowserActivity a = c.get();
        Tab t1 = addWebTab(a, "https://example.com/a");
        Tab t2 = addWebTab(a, "https://example.com/b");
        a.showTab(a.tm.tabs.indexOf(t1));
        a.enterSplitView();
        c.pause().resume();
        a.onActivityResult(BrowserActivity.REQ_SPLIT_PICK_TOP, Activity.RESULT_OK, result(t2.tid));
        assertSame("the picked tab is the top member after resume", t2, a.splitTopTab);
        assertEquals("resume never resurrects the global bottom bar",
                View.GONE, a.findViewById(R.id.bottombar).getVisibility());
        assertEquals("resume never resurrects the global top group",
                View.GONE, a.findViewById(R.id.top_group).getVisibility());
    }

    @Test
    public void r3_pickAfterRatioDrags_applies() {
        BrowserActivity a = controller().get();
        Tab t1 = addWebTab(a, "https://example.com/a");
        addWebTab(a, "https://example.com/b");
        Tab t3 = addWebTab(a, "https://example.com/c");
        a.showTab(a.tm.tabs.indexOf(t1));
        a.enterSplitView();
        a.swapSplitPanes();
        a.splitWeight = 0.42f;
        a.onActivityResult(BrowserActivity.REQ_SPLIT_PICK_BOT, Activity.RESULT_OK, result(t3.tid));
        assertSame("the pick still resolves after a swap + ratio change", t3, a.splitBotTab);
        assertTrue(a.splitOn());
    }

    @Test
    public void r4_pickSameTab_isNoop() {
        BrowserActivity a = controller().get();
        addWebTab(a, "https://example.com/a");
        a.enterSplitView();
        Tab bot = a.splitBotTab;
        assertNotNull(bot);
        int activeBefore = a.tm.active;
        a.pickTabForPaneByTid(true, bot.tid, "tabmenu");
        assertSame("re-picking the pane's own tab changes nothing", bot, a.splitBotTab);
        assertEquals("the focused pane's tab stays active", activeBefore, a.tm.active);
        assertTrue(a.splitOn());
    }

    @Test
    public void r5_pickOtherPaneTab_autoSwaps() {
        BrowserActivity a = controller().get();
        addWebTab(a, "https://example.com/a");
        a.enterSplitView();
        Tab top = a.splitTopTab, bot = a.splitBotTab;
        a.pickTabForPaneByTid(true, top.tid, "tabmenu");
        assertSame("auto-swap moved the old top into the bottom", top, a.splitBotTab);
        assertSame("auto-swap moved the old bottom into the top", bot, a.splitTopTab);
        assertTrue(a.splitOn());
    }

    @Test
    public void r6_pickAfterOverflowFullscreen_applies() {
        BrowserActivity a = controller().get();
        Tab t1 = addWebTab(a, "https://example.com/a");
        Tab t2 = addWebTab(a, "https://example.com/b");
        Tab t3 = addWebTab(a, "https://example.com/c");
        a.showTab(a.tm.tabs.indexOf(t1));
        a.enterSplitView();
        a.swapSplitPanes();
        a.setSplitFullscreen(true, "pane");
        a.setSplitFullscreen(false, "pane");
        a.onActivityResult(BrowserActivity.REQ_SPLIT_PICK_BOT, Activity.RESULT_OK, result(t3.tid));
        assertSame("the pick lands after the overflow fullscreen round-trip", t3, a.splitBotTab);
        assertTrue(a.splitOn());
    }

    @Test
    public void staleTid_isAnHonestNoop() {
        BrowserActivity a = controller().get();
        addWebTab(a, "https://example.com/a");
        a.enterSplitView();
        Tab top = a.splitTopTab, bot = a.splitBotTab;
        a.onActivityResult(BrowserActivity.REQ_SPLIT_PICK_BOT, Activity.RESULT_OK,
                result(987654321L));
        assertTrue("a vanished id never crashes or tears the pair down", a.splitOn());
        assertSame(top, a.splitTopTab);
        assertSame(bot, a.splitBotTab);
    }

    @Test
    public void crashRecord_isWrittenAndPrivacySafe() {
        android.app.Application app = RuntimeEnvironment.getApplication();
        CrashLog.clearLast(app);
        CrashLog.write(app, Thread.currentThread(),
                new IllegalStateException("secret-message-value"));
        String[] p = CrashLog.peekLast(app);
        assertNotNull("the record is written", p);
        assertEquals("java.lang.IllegalStateException", p[0]);
        assertTrue("the top frame names the thrower's class",
                p[1].startsWith("com.bolt.browser.ui.CrashReproTest"));
        assertFalse("the exception message is never stored",
                String.valueOf(p[1]).contains("secret-message-value"));
        CrashLog.clearLast(app);
    }
}
