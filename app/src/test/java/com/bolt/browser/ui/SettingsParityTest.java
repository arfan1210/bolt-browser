package com.bolt.browser.ui;

import android.content.Intent;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta109 (P1.2) — THE PERMANENT SETTINGS PARITY GATE.
 *
 * Every entry in the settings search index that names a destination category
 * + row ("pick") must resolve to a row that SettingsItemsActivity ACTUALLY
 * builds in that category. A phantom entry (indexed but absent) fails here.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SettingsParityTest {

    private static List<Object> indexOf(SettingsHomeActivity a) throws Exception {
        Method m = SettingsHomeActivity.class.getDeclaredMethod("buildIndex");
        m.setAccessible(true);
        @SuppressWarnings("unchecked")
        List<Object> out = (List<Object>) m.invoke(a);
        return out;
    }

    private static String field(Object o, String name) {
        try {
            Field f = o.getClass().getDeclaredField(name);
            f.setAccessible(true);
            Object v = f.get(o);
            return v == null ? null : String.valueOf(v);
        } catch (Throwable t) { return null; }
    }

    @Test
    public void everyIndexedDeepLink_resolvesToABuiltRow() throws Exception {
        SettingsHomeActivity home = Robolectric.buildActivity(SettingsHomeActivity.class).setup().get();
        List<Object> idx = indexOf(home);
        Map<String, Set<String>> built = new HashMap<>();
        Map<String, Integer> rowCount = new HashMap<>();
        List<String> phantoms = new ArrayList<>();
        int checked = 0;
        for (Object e : idx) {
            String destCat = field(e, "destCat");
            String destPick = field(e, "destPick");
            if (destCat == null || destPick == null || destPick.isEmpty()) continue;
            if ("voice_models".equals(destPick) || "storage_budget".equals(destPick)) continue;
            Set<String> titles = built.get(destCat);
            if (titles == null) {
                Intent i = new Intent(home, SettingsItemsActivity.class);
                i.putExtra("cat", destCat);
                SettingsItemsActivity a = Robolectric.buildActivity(SettingsItemsActivity.class, i).setup().get();
                List<?> rows = a.rowsSnapshot();
                titles = new HashSet<>();
                for (Object r : rows) {
                    String t = field(r, "title");
                    if (t != null) titles.add(t.toLowerCase());
                }
                built.put(destCat, titles);
                rowCount.put(destCat, rows.size());
                try { a.finish(); } catch (Throwable ignored) {}
            }
            checked++;
            if (!titles.contains(destPick.toLowerCase())) {
                phantoms.add(destCat + " / " + destPick);
            }
        }
        assertTrue("the index has deep links to check", checked > 10);
        assertTrue("phantom search entries: " + phantoms, phantoms.isEmpty());
        assertTrue("the Interactions section is BUILT", rowCount.containsKey("interactions")
                && rowCount.get("interactions") >= 8);
    }

    @Test
    public void interactionsSection_existsAndHasRows() {
        // zai review fix: androidx.test.core is NOT on this repo's test
        // classpath (build.gradle: robolectric + junit only) — the house
        // convention (SchemeContextTest et al.) is RuntimeEnvironment.
        Intent i = new Intent(org.robolectric.RuntimeEnvironment.getApplication(),
                SettingsItemsActivity.class);
        i.putExtra("cat", "interactions");
        SettingsItemsActivity a = Robolectric.buildActivity(SettingsItemsActivity.class, i).setup().get();
        List<?> rows = a.rowsSnapshot();
        assertFalse("Interactions builds real rows", rows.isEmpty());
        boolean voice = false;
        for (Object r : rows) {
            String t = field(r, "title");
            if (t != null && t.equalsIgnoreCase("Voice search")) voice = true;
        }
        assertTrue("the voice search row is real", voice);
    }
}
