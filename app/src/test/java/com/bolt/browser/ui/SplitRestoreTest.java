package com.bolt.browser.ui;

import android.app.Activity;
import android.content.Intent;
import android.view.View;

import com.bolt.browser.R;
import com.bolt.browser.core.Tab;
import com.bolt.browser.util.SplitState;

import com.bolt.browser.util.Prefs;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.shadows.ShadowLooper;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta110 (zai review round 0 — THE REAL P1). The owner's 14:12:52
 * "crash" was an in-process activity recreation: the process stayed alive
 * (filters gen=2, warm pool hit, no UNCAUGHT, no second app start) and the
 * recreated BrowserActivity simply never re-entered split. These probes pin
 * the laws that were missing: the pair, its ratio, the focused pane and the
 * FAB's chrome-hidden bit survive a recreation; a pick result that arrives
 * while the pair is not mounted is stashed, not eaten.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitRestoreTest {

    private static final int REQ_SPLIT_PICK_BOT = 1042;

    /** the saved pair is MEANT to persist (process death) — so each probe
     *  starts from a clean record instead of the previous probe's. */
    @Before
    public void clearSavedState() {
        Prefs.get(RuntimeEnvironment.getApplication()).remove("splitState");
        Prefs.get(RuntimeEnvironment.getApplication()).set("chromeHidden", false);
    }

    @After
    public void leaveNoSavedState() {
        Prefs.get(RuntimeEnvironment.getApplication()).remove("splitState");
        Prefs.get(RuntimeEnvironment.getApplication()).set("chromeHidden", false);
    }

    private static ActivityController<BrowserActivity> launched() {
        ActivityController<BrowserActivity> c =
                Robolectric.buildActivity(BrowserActivity.class).setup();
        BrowserActivity a = c.get();
        // TabManager is a process singleton: start every probe on one fresh
        // home tab (the shared prefs carry no pair from an earlier probe).
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return c;
    }

    private static BrowserActivity recreated() {
        // the system's recreation order: create -> start -> resume
        return Robolectric.buildActivity(BrowserActivity.class)
                .create().start().resume().get();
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

    /** the codec round-trips and refuses garbage. */
    @Test
    public void splitStateCodec_roundTrips_andRejectsGarbage() {
        android.content.Context c = RuntimeEnvironment.getApplication();
        SplitState.save(c, 1700000000001L, 1700000000002L, 0.48f, true, true);
        SplitState back = SplitState.load(c);
        assertNotNull(back);
        assertEquals(1700000000001L, back.topTid);
        assertEquals(1700000000002L, back.botTid);
        assertEquals(0.48f, back.ratio, 0.001f);
        assertTrue(back.focusBot);
        assertTrue(back.chromeHidden);
        SplitState.clear(c);
        assertNull("cleared state", SplitState.load(c));
        com.bolt.browser.util.Prefs.get(c).set(SplitState.KEY, "not json");
        assertNull("garbage state", SplitState.load(c));
        com.bolt.browser.util.Prefs.get(c).set(SplitState.KEY, "{\"top\":5}");
        assertNull("a half record is not a pair", SplitState.load(c));
        SplitState.clear(c);
    }

    /** THE HEADLINE: a recreation no longer drops split on the floor. */
    @Test
    public void split_survivesRecreation_pairFocusAndHiddenChrome() {
        ActivityController<BrowserActivity> c = launched();
        BrowserActivity a = c.get();
        Tab top = addWebTab(a, "https://example.com/");
        Tab bot = addWebTab(a, "https://example.org/");
        // enter with the page as the active tab (it becomes the top pane)
        a.tm.active = a.tm.tabs.indexOf(top);
        a.enterSplitView();
        assertTrue("split mounted", a.splitOn());
        // the owner's shape: a web page picked into the bottom pane
        a.pickTabForPane(true, a.tm.tabs.indexOf(bot), "tabmenu");
        assertEquals("the bottom pane holds the picked page", bot, a.splitBotTab);
        assertEquals("the top pane keeps its page", top, a.splitTopTab);
        a.setSplitFocus(true);
        a.toggleChromeByFab();                       // hide ALL chrome
        assertTrue(a.chromeHidden);
        assertEquals(View.GONE, a.splitTopBar.getVisibility());
        float ratio = a.splitWeight;
        int tabs = a.tm.tabs.size();

        c.pause().stop().destroy();                  // the recreation
        BrowserActivity b = recreated();

        assertTrue("the pair is re-mounted after the recreation", b.splitOn());
        assertEquals("same top member (by identity)", top, b.splitTopTab);
        assertEquals("same bottom member (by identity)", bot, b.splitBotTab);
        assertEquals("no tab leaked or vanished", tabs, b.tm.tabs.size());
        assertEquals("the ratio survives", ratio, b.splitWeight, 0.001f);
        assertEquals("the focused pane survives", b.splitBotIdx, b.tm.active);
        assertTrue("the chrome-hidden bit survives", b.chromeHidden);
        assertEquals("pane bars stay hidden", View.GONE, b.splitTopBar.getVisibility());
        assertEquals(View.GONE, b.splitBotBar.getVisibility());
        assertEquals("the global bars stay out of split", View.GONE,
                b.findViewById(R.id.bottombar).getVisibility());
        // one FAB tap brings the chrome back on the restored pair
        b.toggleChromeByFab();
        assertFalse(b.chromeHidden);
        assertEquals(View.VISIBLE, b.splitTopBar.getVisibility());
    }

    /** the default enter shape (page on top, the fresh home tab below) too. */
    @Test
    public void split_withHomeBottom_survivesRecreation() {
        ActivityController<BrowserActivity> c = launched();
        BrowserActivity a = c.get();
        Tab top = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        long botTid = a.splitBotTab.tid;
        c.pause().stop().destroy();
        BrowserActivity b = recreated();
        assertTrue("the web+home pair is restored", b.splitOn());
        assertEquals(top, b.splitTopTab);
        assertEquals(botTid, b.splitBotTab.tid);
        assertTrue("the bottom member is still the home tab", b.splitBotTab.isHome);
    }

    /** leaving split is final: the next launch is a single pane. */
    @Test
    public void exitSplit_thenRecreate_staysSinglePane() {
        ActivityController<BrowserActivity> c = launched();
        BrowserActivity a = c.get();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        a.exitSplitView(false);
        c.pause().stop().destroy();
        BrowserActivity b = recreated();
        assertFalse("an exited pair is never resurrected", b.splitOn());
    }

    /** THE PICK LAW: a result that arrives while the pair is not mounted is
     *  stashed and applied once the restore brings the pair back (the old
     *  `splitOn()` guard at the result site ate it). Also covers the cold
     *  start, where only the active tab's metadata is restored at onCreate
     *  and the other member resolves a few ticks later. */
    @Test
    public void pickResultBeforeRestore_isStashed_thenAppliedOnRestore() {
        ActivityController<BrowserActivity> c = launched();
        BrowserActivity a = c.get();
        addWebTab(a, "https://example.com/");
        Tab bot = addWebTab(a, "https://example.org/");
        Tab picked = addWebTab(a, "https://example.net/");
        a.tm.active = 1;                      // the first page is the active tab
        a.enterSplitView();
        a.pickTabForPane(true, a.tm.tabs.indexOf(bot), "tabmenu");
        assertEquals(bot, a.splitBotTab);
        long topTid = a.splitTopTab.tid;
        c.pause().stop().destroy();

        // the deferred fill has not landed yet: the bottom member is absent
        int botIdx = -1;
        synchronized (a.tm.tabs) {
            botIdx = a.tm.tabs.indexOf(bot);
            a.tm.tabs.remove(botIdx);
        }
        BrowserActivity b = recreated();
        assertFalse("pair not mounted while a member is missing", b.splitOn());

        Intent data = new Intent();
        data.putExtra("tab_tid", picked.tid);
        b.onActivityResult(REQ_SPLIT_PICK_BOT, Activity.RESULT_OK, data);
        assertEquals("the result is stashed, not dropped", picked.tid, b.pendingSplitPickTid);

        synchronized (a.tm.tabs) { a.tm.tabs.add(botIdx, bot); }
        ShadowLooper.idleMainLooper(400L, java.util.concurrent.TimeUnit.MILLISECONDS);

        assertTrue("the pair is restored once the member resolves", b.splitOn());
        assertEquals("the stashed pick landed in the bottom pane", picked, b.splitBotTab);
        assertEquals("the stash is consumed", Long.MIN_VALUE, b.pendingSplitPickTid);
        assertEquals("the top member is untouched", topTid, b.splitTopTab.tid);
    }

    /** hidden chrome must never outlive the only control that brings it
     *  back: switching the floating button off restores the chrome. */
    @Test
    public void hiddenChrome_withFabSwitchedOff_comesBackOnRecreate() {
        ActivityController<BrowserActivity> c = launched();
        BrowserActivity a = c.get();
        a.toggleChromeByFab();
        assertEquals(View.GONE, a.findViewById(R.id.bottombar).getVisibility());
        a.prefs.set("chromeFab", false);
        c.pause().stop().destroy();
        BrowserActivity b = recreated();
        assertFalse(b.chromeHidden);
        assertEquals("no floating button, no hidden chrome", View.VISIBLE,
                b.findViewById(R.id.bottombar).getVisibility());
        a.prefs.set("chromeFab", true);
    }

    /** the FAB's chrome-hidden bit survives a recreation in single-pane too. */
    @Test
    public void hiddenChromeInNormalMode_survivesRecreation() {
        ActivityController<BrowserActivity> c = launched();
        BrowserActivity a = c.get();
        View bar = a.findViewById(R.id.bottombar);
        assertEquals(View.VISIBLE, bar.getVisibility());
        a.toggleChromeByFab();
        assertEquals(View.GONE, a.findViewById(R.id.bottombar).getVisibility());
        c.pause().stop().destroy();
        BrowserActivity b = recreated();
        assertTrue(b.chromeHidden);
        assertEquals("the bars come back hidden", View.GONE,
                b.findViewById(R.id.bottombar).getVisibility());
        b.toggleChromeByFab();
        assertEquals("one tap shows them", View.VISIBLE,
                b.findViewById(R.id.bottombar).getVisibility());
    }
}
