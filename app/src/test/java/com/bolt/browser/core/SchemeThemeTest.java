package com.bolt.browser.core;

import android.content.Context;
import android.content.MutableContextWrapper;
import android.content.res.Configuration;
import android.content.res.TypedArray;
import android.webkit.WebView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta43 (P1) — THE THEME-FLAG BEHAVIORAL PROBE (the dark-mode
 * revert corpse's in-sandbox RED->GREEN instrument).
 *
 * THE ROOT this round proved against the beta42 field log: the RENDERER'S
 * prefers-color-scheme follows the THEME'S android:isLightTheme attribute
 * (the Android docs' own law: unspecified => light), NOT the
 * configuration's night bit — the beta35-42 nightCfgContext armed a night
 * uiMode the renderer never read (theme commit read renderer=0 for a
 * NIGHT-BORN construct), and the dark revert corpse rode the compensating
 * darkSchemeJs stub being cleared under that light renderer.
 *
 * These probes assert the LAW the renderer actually reads: the scheme
 * context's THEME resolves the flag for the RESOLVED scheme (dark-flagged
 * for night, light-flagged for day), the constructed WebView's wrapper
 * base carries it, and the live assert door (Tab.assertScheme — the
 * per-site toggle / global flip / doc-start / commit doors' core) flips
 * the base's theme flag on a drift and is idempotent when it already
 * agrees. On the beta42 tree the flag legs fail (the derived context
 * resolves the APP theme: isLightTheme=true — the corpse's own state);
 * on the beta43 tree they pass.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SchemeThemeTest {

    /** the theme's isLightTheme flag — the exact attribute the renderer's
     *  prefers-color-scheme reads (true or unspecified => light). */
    private static boolean lightFlag(Context c) {
        TypedArray ta = c.getTheme()
                .obtainStyledAttributes(new int[]{android.R.attr.isLightTheme});
        boolean v = ta.getBoolean(0, true);
        ta.recycle();
        return v;
    }

    private static int nightBit(Context c) {
        return c.getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK;
    }

    @Test
    public void schemeContext_themeFlagTracksTheScheme() {
        Context app = RuntimeEnvironment.getApplication();
        // RED on the beta42 tree: the night context resolved the APP theme
        // (isLightTheme true) — the renderer read light for a dark-resolved
        // site. GREEN: the dark scheme-flag overlay rides the context.
        assertFalse(lightFlag(Tab.nightCfgContext(app, true)));
        assertTrue(lightFlag(Tab.nightCfgContext(app, false)));
        // the uiMode half still agrees (the honest read-back the assert
        // door reads) — both halves of the context carry one truth.
        assertEquals(Configuration.UI_MODE_NIGHT_YES, nightBit(Tab.nightCfgContext(app, true)));
        assertEquals(Configuration.UI_MODE_NIGHT_NO, nightBit(Tab.nightCfgContext(app, false)));
    }

    @Test
    public void bornWebView_carriesTheSchemeThemeFlag() {
        Context app = RuntimeEnvironment.getApplication();
        // the dark-resolved construct: the wrapper base's THEME reads
        // dark-flagged (the renderer's own source — this is what makes a
        // github/cricinfo load activate its own dark CSS/JS natively).
        WebView d = Tab.newSchemeWeb(app, true);
        Context bd = ((MutableContextWrapper) d.getContext()).getBaseContext();
        assertFalse(lightFlag(bd));
        // the light-resolved construct: light-flagged (TDS stays light
        // under any skin — the beta41/42 no-regression legs).
        WebView l = Tab.newSchemeWeb(app, false);
        Context bl = ((MutableContextWrapper) l.getContext()).getBaseContext();
        assertTrue(lightFlag(bl));
    }

    @Test
    public void assertScheme_liveFlipsTheThemeFlag_idempotent() {
        Context app = RuntimeEnvironment.getApplication();
        // THE TOGGLE SHAPE: a DAY-born view (the pool spare born under a
        // light global, or a tab created before the per-site toggle) now
        // resolves DARK — the live assert re-swaps the base and the theme
        // flag flips with it (the "no manual refresh" corpse's own move).
        WebView w = Tab.newSchemeWeb(app, false);
        assertTrue(Tab.assertScheme(app, w, true, "example.com", "probe"));
        Context b1 = ((MutableContextWrapper) w.getContext()).getBaseContext();
        assertFalse(lightFlag(b1));
        assertEquals(Configuration.UI_MODE_NIGHT_YES, nightBit(b1));
        // idempotence: an agreeing base is never re-swapped (the second
        // call corrects nothing — the stable state stays silent).
        assertFalse(Tab.assertScheme(app, w, true, "example.com", "probe"));
        // the reverse drift (a global flip to light): flips back.
        assertTrue(Tab.assertScheme(app, w, false, "example.com", "probe"));
        Context b2 = ((MutableContextWrapper) w.getContext()).getBaseContext();
        assertTrue(lightFlag(b2));
        assertEquals(Configuration.UI_MODE_NIGHT_NO, nightBit(b2));
    }
}
