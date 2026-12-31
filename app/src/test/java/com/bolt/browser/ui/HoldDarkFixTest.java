package com.bolt.browser.ui;

import android.view.View;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.bolt.browser.util.Prefs;
import com.bolt.browser.util.Ui;

import org.junit.After;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta114 (zai-B, the owner's additional ask) — THE
 * HOLD-ELEMENTS TOGGLE. The owner: "add the option turn off hold
 * elements for dark fixes with default being turned off as keeping it
 * on it interferes when I try to copy texts, instead of the text being
 * selected I get the pop up for dark fixes. Add option in appearance or
 * something." The laws pinned here: the pref DEFAULTS OFF; the
 * Appearance "Dark web pages" section carries the row and its switch
 * binds + writes the pref; the shared settings index carries the entry
 * (the QS-search surface). The two BrowserActivity hold-door gates are
 * pinned source-level by the beta114 probe's section I.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class HoldDarkFixTest {

    private android.app.Activity a;

    @After
    public void tearDown() {
        try { if (a != null) a.finish(); } catch (Throwable ignored) {}
        try {
            Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true);
            f.set(null, null);
        } catch (Throwable ignored) {}
    }

    private static View byTitle(View root, String want) {
        if (root instanceof TextView
                && want.contentEquals(((TextView) root).getText())) return root;
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = byTitle(g.getChildAt(i), want);
                if (r != null) return r;
            }
        }
        return null;
    }

    private static Ui.ModernSwitch switchOfRow(View titleView) {
        View col = (View) titleView.getParent();
        View row = (View) col.getParent();
        assertTrue("the row is the switch's container", row instanceof LinearLayout);
        ViewGroup g = (ViewGroup) row;
        for (int i = 0; i < g.getChildCount(); i++) {
            if (g.getChildAt(i) instanceof Ui.ModernSwitch)
                return (Ui.ModernSwitch) g.getChildAt(i);
        }
        return null;
    }

    /** THE HEADLINE: the pref defaults OFF and the Appearance row binds +
     *  writes it — default off, one tap on, one tap back. */
    @Test
    public void holdForDarkFixes_defaultOff_theAppearanceRowBindsAndWrites() {
        a = Robolectric.buildActivity(AppearanceActivity.class).setup().get();
        Prefs p = Prefs.get(a);
        assertFalse("THE OWNER'S LAW: the hold-elements door defaults OFF",
                p.b("darkFixHold", false));

        View title = byTitle(a.getWindow().getDecorView(), "Hold for dark fixes");
        assertNotNull("the Appearance screen carries the row", title);
        View sub = byTitle(a.getWindow().getDecorView(),
                "Long-press a page element to pick its dark verdict — off keeps "
                        + "long-press free for text selection");
        assertNotNull("the row says what it does", sub);

        Ui.ModernSwitch sw = switchOfRow(title);
        assertNotNull("the row carries its switch", sw);
        assertFalse("the switch binds the OFF default", sw.isChecked());

        // one tap ON: the switch flips AND the pref is written
        sw.performClick();
        assertTrue("the switch flipped on", sw.isChecked());
        assertTrue("the pref followed the tap",
                p.b("darkFixHold", false));

        // and back OFF
        sw.performClick();
        assertFalse("the switch flipped back", sw.isChecked());
        assertFalse("the pref followed back", p.b("darkFixHold", false));
    }

    /** the shared settings index carries the entry — the quick-settings
     *  search finds it (81 entries at beta112 -> 82 at beta114). */
    @Test
    public void theSharedIndexCarriesTheHoldEntry() throws Exception {
        a = Robolectric.buildActivity(SettingsHomeActivity.class).setup().get();
        Method m = SettingsHomeActivity.class.getDeclaredMethod("buildIndex");
        m.setAccessible(true);
        @SuppressWarnings("unchecked")
        List<Object> idx = (List<Object>) m.invoke(a);
        assertTrue("the index grew past the beta112 81 (got " + idx.size() + ")",
                idx.size() >= 82);
        boolean found = false;
        for (Object e : idx) {
            Field tf = e.getClass().getDeclaredField("title");
            tf.setAccessible(true);
            if ("Hold for dark fixes".contentEquals((CharSequence) tf.get(e))) {
                found = true;
                break;
            }
        }
        assertTrue("the QS-search surface finds the hold-elements toggle", found);
    }
}
