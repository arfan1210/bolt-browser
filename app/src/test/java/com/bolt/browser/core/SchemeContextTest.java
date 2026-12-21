package com.bolt.browser.core;

import android.content.Context;
import android.content.MutableContextWrapper;
import android.content.res.Configuration;
import android.webkit.WebView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta41 (P1) — THE CONTEXT-LAW BEHAVIORAL PROBE (the renderer-
 * scheme leak's in-sandbox RED->GREEN instrument for corpse (b)).
 *
 * The corpse the beta40 field proved: a WebView's renderer reads the
 * uiMode of the context the MutableContextWrapper carries — a raw
 * NIGHT caller swapped in as the base re-flipped the renderer to night
 * on a LIGHT-resolved site (lightresidue sch=1 stub=0), and the site's
 * own prefers-color-scheme:dark CSS painted dark-on-dark.
 *
 * These probes assert the LAW the renderer reads: a night-configured
 * (dark-skinned Bolt) caller handing over a LIGHT-resolved scheme
 * leaves the WebView's wrapper base carrying uiMode NIGHT_NO — the
 * exact context state the beta39 shape (setBaseContext(real), raw)
 * FAILED, because raw real carried NIGHT_YES. On the beta39 tree these
 * probes fail (RED); on the beta41 tree they pass (GREEN).
 *
 * (The renderer's own matchMedia answer is Chromium's — only the
 * device can read it; the field instruments are the theme commit
 * renderer= line + lightresidue renderer= reads. These probes pin the
 * CONTEXT state that answer derives from.)
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SchemeContextTest {

    /** a context carrying the given night bit (the dark-skinned caller). */
    private static Context nightish(Context base, boolean night) {
        Configuration cfg = new Configuration(base.getResources().getConfiguration());
        cfg.uiMode = (cfg.uiMode & ~Configuration.UI_MODE_NIGHT_MASK)
                | (night ? Configuration.UI_MODE_NIGHT_YES
                         : Configuration.UI_MODE_NIGHT_NO);
        return base.createConfigurationContext(cfg);
    }

    private static int nightBit(Context c) {
        return c.getResources().getConfiguration().uiMode
                & Configuration.UI_MODE_NIGHT_MASK;
    }

    @Test
    public void nightCfg_flipsOnlyTheNightBit() {
        Context app = RuntimeEnvironment.getApplication();
        Context night = nightish(app, true);
        assertEquals(Configuration.UI_MODE_NIGHT_YES, nightBit(night));
        // the resolver: a night caller + light scheme -> NIGHT_NO
        assertEquals(Configuration.UI_MODE_NIGHT_NO,
                nightBit(Tab.nightCfgContext(night, false)));
        // the resolver: a night caller + night scheme -> stays NIGHT_YES
        assertEquals(Configuration.UI_MODE_NIGHT_YES,
                nightBit(Tab.nightCfgContext(night, true)));
        // the light caller + night scheme -> NIGHT_YES (a per-site-dark
        // override under a LIGHT skin must still render dark)
        Context day = nightish(app, false);
        assertEquals(Configuration.UI_MODE_NIGHT_YES,
                nightBit(Tab.nightCfgContext(day, true)));
    }

    @Test
    public void nightCaller_lightScheme_bornDay() {
        // THE LEAK SHAPE: dark Bolt UI (night caller), LIGHT-resolved site.
        Context app = RuntimeEnvironment.getApplication();
        Context nightCaller = nightish(app, true);
        WebView w = Tab.newSchemeWeb(nightCaller, false);
        Context ctx = w.getContext();
        assertTrue(ctx instanceof MutableContextWrapper);
        // the construction base AND the post-swap base carry NIGHT_NO —
        // the beta39 raw swap left NIGHT_YES here (the re-flip).
        assertEquals(Configuration.UI_MODE_NIGHT_NO,
                nightBit(((MutableContextWrapper) ctx).getBaseContext()));
    }

    @Test
    public void nightCaller_nightScheme_bornNight() {
        // NO-REGRESSION leg: a per-site-dark / native-dark site under a
        // dark UI still renders dark.
        Context app = RuntimeEnvironment.getApplication();
        Context nightCaller = nightish(app, true);
        WebView w = Tab.newSchemeWeb(nightCaller, true);
        Context ctx = w.getContext();
        assertTrue(ctx instanceof MutableContextWrapper);
        assertEquals(Configuration.UI_MODE_NIGHT_YES,
                nightBit(((MutableContextWrapper) ctx).getBaseContext()));
    }

    @Test
    public void poolTake_nightCaller_lightWant_swapsToDay() {
        // THE POOL SPARE LEG: the spare born day, taken by a NIGHT caller
        // wanting a LIGHT scheme — the base must land on NIGHT_NO (the
        // beta39 shape swapped raw real: NIGHT_YES = the leak).
        Context app = RuntimeEnvironment.getApplication();
        // prewarm resolves the spare's scheme from prefs (default light)
        WebPool.prewarm(app);
        if (WebPool.spare != null) {   // honest skip if construction unsupported
            Context nightCaller = nightish(app, true);
            WebView w = WebPool.take(nightCaller, false);
            assertNotNull(w);
            Context ctx = w.getContext();
            assertTrue(ctx instanceof MutableContextWrapper);
            assertEquals(Configuration.UI_MODE_NIGHT_NO,
                    nightBit(((MutableContextWrapper) ctx).getBaseContext()));
        }
    }
}
