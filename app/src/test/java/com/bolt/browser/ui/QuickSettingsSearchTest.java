package com.bolt.browser.ui;

import android.app.Dialog;
import android.text.Editable;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.TextView;

import com.bolt.browser.core.Tab;

import org.junit.After;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowDialog;

import java.util.ArrayList;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta112 (P3) — THE REAL QUICK-SETTINGS SEARCH.
 *
 * The beta111 corpse: the QS sheet's search field was a FAKE TextView —
 * a tap closed the sheet and opened SettingsHomeActivity (the owner: "takes
 * me to deep settings after clicking to search"). The fix: the field is an
 * EditText wired to the SAME shared index the settings home searches
 * (SettingsHomeActivity.buildIndexFor — ONE index, TWO consumers; 81
 * entries at beta112, 82 since the beta114 hold-for-dark-fixes entry —
 * the >=81 assertion grows with it), results render INSIDE the sheet,
 * and a tap deep-links the real row.
 *
 * This test pins: (1) the shared index builds the IDENTICAL list through the
 * home sink and the QS sink (count + titles + phantoms), (2) the QS sheet
 * carries a REAL EditText, (3) typing renders matched rows inside the sheet
 * while the tile matrix steps aside.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class QuickSettingsSearchTest {

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return a;
    }

    private static void collect(View v, String cls, List<View> out) {
        if (v.getClass().getSimpleName().equals(cls)) out.add(v);
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) collect(g.getChildAt(i), cls, out);
        }
    }

    private static boolean hasText(View v, String want) {
        if (v instanceof TextView
                && String.valueOf(((TextView) v).getText()).toLowerCase().contains(want))
            return true;
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) if (hasText(g.getChildAt(i), want)) return true;
        }
        return false;
    }

    @After
    public void tearDown() {
        // release the activity-level statics the browser builds (PREFS
        // singletons etc.) so later suites rebuild cleanly
        try {
            java.lang.reflect.Field f = com.bolt.browser.util.Prefs.class.getDeclaredField("instance");
            f.setAccessible(true);
            f.set(null, null);
        } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = com.bolt.browser.util.Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
        } catch (Throwable ignored) {}
    }

    @Test
    public void sharedIndex_oneIndexTwoConsumers_sameCountAndTitles() {
        // the HOME build (the screen's own buildIndex, unchanged behavior)
        SettingsHomeActivity home = Robolectric.buildActivity(SettingsHomeActivity.class)
                .setup().get();
        java.lang.reflect.Method m;
        try { m = SettingsHomeActivity.class.getDeclaredMethod("buildIndex"); }
        catch (Throwable t) { throw new RuntimeException(t); }
        m.setAccessible(true);
        List<?> homeIdx;
        try { homeIdx = (List<?>) m.invoke(home); }
        catch (Throwable t) { throw new RuntimeException(t); }
        assertTrue("the home index still carries every setting (>=81)", homeIdx.size() >= 81);

        // the QS build: the SAME shared builder through the browser's sink
        BrowserActivity a = fresh();
        List<SettingsHomeActivity.Entry> qsIdx =
                SettingsHomeActivity.buildIndexFor(a, a.qsSettingsSink());
        assertEquals("ONE index, TWO consumers — the same count",
                homeIdx.size(), qsIdx.size());
        for (int i = 0; i < qsIdx.size(); i++) {
            assertEquals("entry " + i + " carries the same title in both builds",
                    titleOf(homeIdx.get(i)), qsIdx.get(i).title);
        }
        try { home.finish(); } catch (Throwable ignored) {}
    }

    private static String titleOf(Object entry) {
        try {
            java.lang.reflect.Field f = entry.getClass().getDeclaredField("title");
            f.setAccessible(true);
            return (String) f.get(entry);
        } catch (Throwable t) { return "?"; }
    }

    @Test
    public void quickSettingsSheet_hasARealSearchField_typingRendersResults() {
        BrowserActivity a = fresh();
        a.showQuickSettings();
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the quick settings sheet shows", d);
        List<View> fields = new ArrayList<>();
        collect(d.getWindow().getDecorView(), "EditText", fields);
        assertEquals("the QS sheet carries ONE real search EditText "
                + "(the beta111 fake TextView is gone)", 1, fields.size());
        EditText et = (EditText) fields.get(0);
        assertTrue("the field is live (the fake corpse only took taps)", et.isEnabled());

        // TYPE a query: "voice" must match entries (Voice search, Voice
        // models, ...) — run the debounced render
        et.setText("voice");
        org.robolectric.shadows.ShadowLooper.idleMainLooper(400L, java.util.concurrent.TimeUnit.MILLISECONDS);
        assertTrue("results render inside the sheet",
                hasText(d.getWindow().getDecorView(), "voice search"));
        try { com.bolt.browser.util.Diag.flush(a); } catch (Throwable ignored) {}
    }

    @Test
    public void quickSearchDiag_countsNeverCarryTheQuery() {
        BrowserActivity a = fresh();
        a.showQuickSettings();
        Dialog d = ShadowDialog.getLatestDialog();
        List<View> fields = new ArrayList<>();
        collect(d.getWindow().getDecorView(), "EditText", fields);
        EditText et = (EditText) fields.get(0);
        et.setText("mypasswordishunter2");
        // v1.4.37-beta113 (zai-A hardening): the diag line rides a background
        // writer — a single fixed-idle read lost the race under full-suite
        // load (the run-1 false RED). Poll a bounded 2 s window instead; the
        // two assertions themselves are unchanged (nothing weakened).
        // v1.4.37-beta115 (zai-B hardening): the run-2 false RED on CI
        // (53062121274) named the REAL racer — the poll READ the file but
        // never FLUSHED the writer, so a slow runner's writer thread could
        // hold the line past any read window. The poll now flushes inside
        // the loop (flush + read until the line lands, bounded 5 s — the
        // CI runner is slower than any local box); the assertions are
        // unchanged.
        // v1.4.37-beta116 (zai-B hardening): the beta116 full-suite load
        // (298 tests, the new PFD classes) starved VIRTUAL time — each
        // iteration advanced the main looper only 50 ms of virtual time,
        // so a wall-clock-saturated box could exhaust the 5 s WALL
        // deadline before the debounce's virtual schedule ever arrived.
        // The bounded window widens 5 s -> 12 s WALL and each idle step
        // 50 -> 200 ms VIRTUAL; flush-inside-the-loop and both assertions
        // unchanged (nothing weakened).
        String tail = "";
        long deadline = System.currentTimeMillis() + 12000L;
        while (System.currentTimeMillis() < deadline) {
            org.robolectric.shadows.ShadowLooper.idleMainLooper(
                    200L, java.util.concurrent.TimeUnit.MILLISECONDS);
            try { com.bolt.browser.util.Diag.flush(a); } catch (Throwable ignored) {}
            try { tail = com.bolt.browser.util.Diag.tail(a, 5000); } catch (Throwable ignored) {}
            if (tail.contains("quick search len=")) break;
        }
        assertTrue("the diag names the search: len/results/shown",
                tail.contains("quick search len="));
        assertTrue("the query TEXT never rides the DevLog (the DIAG SECRET LAW)",
                !tail.contains("mypasswordishunter2"));
    }
}
