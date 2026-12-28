package com.bolt.browser.ui;

import android.view.View;
import android.view.ViewGroup;
import com.bolt.browser.R;
import android.view.View;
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
public class SettingsSearchPoolRedTest {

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

    /** THE RED PROBE (the beta93 round's own instrument, run on the
     *  pristine beta92 tree at a1575978): the FIRST settings-search bind
     *  sets keyed tags on its row — the beta92 pool keyed them by
     *  android.R.id.icon/title/text1, which View.setTag refuses. */
    @Test
    public void theFirstBind_mustNotThrow() throws Exception {
        bind(0, entry("Appearance"));
        bind(1, entry("About Bolt"));
        bind(0, entry("Appearance2"));   // the pooled rebind
        Field pf = SettingsHomeActivity.class.getDeclaredField("rowPool");
        pf.setAccessible(true);
        assertEquals("two slots, the rebind added none", 2,
                ((java.util.ArrayList<?>) pf.get(a)).size());
    }
}
