package com.bolt.browser.util;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import android.content.Context;

import com.bolt.browser.core.Tab;
import com.bolt.browser.core.TabManager;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import java.util.ArrayList;

/**
 * v1.4.37-beta111 — the rename regression (shipped in beta110): the live
 * workspace marker must follow a RENAME of the active space. Left behind, the
 * FIRST cold start after the rename read live != active as "died mid-switch"
 * and reconcileLive replaced the live tab list with the space's stale
 * snapshot — a one-time loss of everything opened since the last switch
 * (the marker is repaired inside reconcileLive, so later cold starts were
 * no-ops, and renaming an inactive space could never trigger it).
 * The probes share one data dir, so every space name is unique per probe.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class WorkspacesRenameTest {

    private static Context ctx() { return RuntimeEnvironment.getApplication(); }

    /** rename the ACTIVE space: the live marker follows, so the cold-start
     *  reconcile is a no-op and the live list is untouched. */
    @Test
    public void renameActiveSpace_keepsLiveMarkerInStep_soNoBogusReconcile() {
        Context c = ctx();
        Prefs.get(c).set(Workspaces.PREF_ENABLED, true);
        Prefs.get(c).set(Workspaces.PREF_ACTIVE, "WorkA");
        Prefs.get(c).set(Workspaces.PREF_LIVE, "WorkA");

        assertTrue("the rename applies", Workspaces.rename(c, "WorkA", "RenamedA"));
        assertEquals("RenamedA", Workspaces.active(c));
        assertEquals("the live marker follows the rename", "RenamedA",
                Prefs.get(c).s(Workspaces.PREF_LIVE, ""));

        TabManager tm = TabManager.get(c);
        int before;
        synchronized (tm.tabs) { before = tm.tabs.size(); }
        assertEquals("no mismatch, no restore", 0, Workspaces.reconcileLive(c));
        synchronized (tm.tabs) {
            assertEquals("the live tab list is untouched", before, tm.tabs.size());
        }
    }

    /** the owner-visible law: rename the ACTIVE space, open tabs, cold-start
     *  (reconcileLive runs from onCreate) — every tab survives. */
    @Test
    public void renameActiveSpace_thenOpenTabs_coldStartKeepsAllTabs() {
        Context c = ctx();
        Prefs.get(c).set(Workspaces.PREF_ENABLED, true);
        Prefs.get(c).set(Workspaces.PREF_ACTIVE, "WorkB");
        Prefs.get(c).set(Workspaces.PREF_LIVE, "WorkB");
        TabManager tm = TabManager.get(c);
        synchronized (tm.tabs) { tm.tabs.clear(); }

        assertTrue(Workspaces.rename(c, "WorkB", "RenamedB"));
        assertEquals("the live marker follows the rename", "RenamedB",
                Prefs.get(c).s(Workspaces.PREF_LIVE, ""));

        long[] ids = new long[3];
        for (int i = 0; i < 3; i++) {
            Tab t = new Tab();
            t.isHome = false;
            t.url = "https://example.com/" + i;
            tm.addTab(t);
            ids[i] = t.tid;
        }
        int before;
        synchronized (tm.tabs) { before = tm.tabs.size(); }

        assertEquals("the cold start finds no mismatch and restores nothing",
                0, Workspaces.reconcileLive(c));

        synchronized (tm.tabs) {
            assertEquals("all 3 tabs survive the first cold start", before, tm.tabs.size());
            for (long id : ids) {
                boolean found = false;
                for (Tab t : tm.tabs) if (t.tid == id) found = true;
                assertTrue("tab " + id + " still live", found);
            }
        }
    }

    /** the regression itself, pinned: WITHOUT the marker following a rename
     *  the first cold start swaps the list — so the fix is load-bearing. */
    @Test
    public void staleMarker_isWhatTriggersTheSwap_soTheRenameFixMatters() {
        Context c = ctx();
        Prefs.get(c).set(Workspaces.PREF_ENABLED, true);
        Prefs.get(c).set(Workspaces.PREF_ACTIVE, "WorkC");
        // a record with ONE tab is stored for WorkC
        Workspaces.switchTo(c, "WorkC", new ArrayList<>(), null, 0);
        TabManager tm = TabManager.get(c);
        synchronized (tm.tabs) {
            tm.tabs.clear();
            tm.tabs.add(new Tab());
        }
        Prefs.get(c).set(Workspaces.PREF_LIVE, "OldNameC");   // the stale marker
        int ran = Workspaces.reconcileLive(c);
        assertEquals("a stale marker DOES trigger the reconcile", 1, ran);
        assertEquals("and the marker is repaired (later cold starts are no-ops)",
                "WorkC", Prefs.get(c).s(Workspaces.PREF_LIVE, ""));
        assertEquals("second cold start: no-op", 0, Workspaces.reconcileLive(c));
    }

    /** renaming an INACTIVE space never touches the live marker. */
    @Test
    public void renameInactiveSpace_leavesLiveMarkerAlone() {
        Context c = ctx();
        Prefs.get(c).set(Workspaces.PREF_ENABLED, true);
        Prefs.get(c).set(Workspaces.PREF_ACTIVE, "PersonalD");
        Prefs.get(c).set(Workspaces.PREF_LIVE, "PersonalD");
        Workspaces.switchTo(c, "OtherD", new ArrayList<>(), null, 0);
        Workspaces.switchTo(c, "PersonalD", new ArrayList<>(), null, 0);
        Prefs.get(c).set(Workspaces.PREF_LIVE, "PersonalD");

        assertTrue(Workspaces.rename(c, "OtherD", "RenamedD"));
        assertEquals("PersonalD", Prefs.get(c).s(Workspaces.PREF_LIVE, ""));
        assertEquals(0, Workspaces.reconcileLive(c));
    }
}
