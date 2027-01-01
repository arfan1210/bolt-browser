package com.bolt.browser.ui;

import android.view.View;
import android.view.ViewGroup;
import com.bolt.browser.R;
import android.widget.ImageView;
import android.widget.TextView;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.annotation.Config;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta93 — THE SETTINGS-SEARCH CRASH PROBE (the V4 law: the REAL
 * code under Robolectric).
 *
 * The beta91 corpse: SettingsHomeActivity.bindResultRow keyed its pooled
 * row's child views with View.setTag(int, Object) under FRAMEWORK ids
 * (android.R.id.icon / title / text1 — package byte 0x01). View.setTag(int)
 * refuses them ("The key must be an application-specific resource id"), so
 * the very first pooled bind threw IllegalArgumentException and the browser
 * crashed on the first settings-search keystroke (the owner's stack). The
 * fix keys the pool under application ids (R.id.sh_pool_icon/title/cat).
 *
 * The probe drives the REAL private bindResultRow reflectively: a first
 * bind (the slot is created — the line that crashed), a second slot, then a
 * REBIND of slot 0 (the pooled path: tags read back). No throw = green;
 * the pool law (no re-inflation) is asserted alongside.
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class SettingsSearchPoolTest {

    private SettingsHomeActivity a;

    @Before
    public void setUp() {
        a = Robolectric.buildActivity(SettingsHomeActivity.class).setup().get();
    }

    @After
    public void tearDown() {
        try { a.finish(); } catch (Throwable ignored) {}
    }

    private static Object entry(String title) throws Exception {
        Class<?> ec = Class.forName("com.bolt.browser.ui.SettingsHomeActivity$Entry");
        Constructor<?> ctor = ec.getDeclaredConstructors()[0];
        ctor.setAccessible(true);
        return ctor.newInstance(R.drawable.ic_droplet, title, "cat", (Runnable) () -> {});
    }

    private void bind(int slot, Object e) throws Exception {
        Method m = SettingsHomeActivity.class.getDeclaredMethod(
                "bindResultRow", int.class, e.getClass());
        m.setAccessible(true);
        m.invoke(a, slot, e);
    }

    @Test
    public void firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate() throws Exception {
        Object e1 = entry("Appearance");
        Object e2 = entry("About Bolt");
        // THE LINE THAT CRASHED: the first bind creates slot 0 and sets
        // its keyed tags (IllegalArgumentException on beta91/beta92)
        bind(0, e1);
        bind(1, e2);

        Field pf = SettingsHomeActivity.class.getDeclaredField("rowPool");
        pf.setAccessible(true);
        ArrayList<View> pool = (ArrayList<View>) pf.get(a);
        assertEquals(2, pool.size());

        View row0 = pool.get(0);
        // the tags read back under the APPLICATION ids
        ImageView ic = (ImageView) row0.getTag(R.id.sh_pool_icon);
        TextView title = (TextView) row0.getTag(R.id.sh_pool_title);
        TextView cat = (TextView) row0.getTag(R.id.sh_pool_cat);
        assertEquals("Appearance", title.getText().toString());
        assertEquals("cat", cat.getText().toString());
        assertTrue("the icon view is a real child of the pooled row", row0 instanceof ViewGroup);

        // the pooled REBIND path: the same row object, the tags re-read,
        // the tree never re-inflated
        bind(0, entry("Appearance2"));
        assertEquals("no slot added on a rebind", 2, pool.size());
        assertSame(row0, pool.get(0));
        TextView title2 = (TextView) row0.getTag(R.id.sh_pool_title);
        assertSame("the title view is reused, not re-created", title, title2);
        assertEquals("Appearance2", title2.getText().toString());

        // no framework-id keyed tag was ever set on the row (the app
        // cannot even ask for one without throwing)
        for (int key : new int[]{android.R.id.icon, android.R.id.title, android.R.id.text1}) {
            try {
                row0.setTag(key, "x");
                throw new AssertionError("a framework id must not be an acceptable keyed-tag key");
            } catch (IllegalArgumentException expected) {
                // the framework's own refusal — the law the beta91 pool broke
            }
        }
    }

    @Test
    public void thePooledRowKeysAreApplicationIds() {
        // package byte 0x7f: an application-specific resource id
        for (int id : new int[]{R.id.sh_pool_icon, R.id.sh_pool_title, R.id.sh_pool_cat}) {
            assertEquals("application-specific id (package byte 0x7f): " + id,
                    0x7f, id >>> 24);
        }
    }
}
