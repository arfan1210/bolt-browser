package com.bolt.browser.util;

import android.content.Context;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.junit.Assume;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta42 — THE CANVAS-PAIR BEHAVIORAL PROBE (the dark-canvas
 * round's in-sandbox instrument).
 *
 * The corpse the beta41 field log proved: "flash canvas=dark page=light
 * door=switch snap=1" on a light-resolved site (thedailystar.net) under a
 * DARK Bolt UI — the WebView canvas is the PAGE'S stand-in, but the light
 * arm of its paint was [webBg], the SKIN's own theme-aware value: under a
 * dark skin every light-resolved page sat on the skin's dark canvas (the
 * black rectangle mid-scroll, the dark letterbox under the switch
 * snapshot, the dark skeleton).
 *
 * THE ALWAYS-ON LEGS (this sandbox's truth): the pair TABLE (the exact
 * values every canvas paint site reads — webBgLight/webBgDark per skin,
 * and webBg's own dark-skin value IS the dark arm: the corpse's value
 * shape itself), the TEXT pair (the skeleton's readable title arms), and
 * the RESOLVER legs (the paint's site-dark input: a light-resolved host
 * under a dark skin, the per-site-dark override under either skin).
 *
 * THE READBACK LEGS (Assume-gated — the full-environment instrument): a
 * DARK skin + a light-resolved host constructs a WebView whose canvas IS
 * webBgLight (the beta41 tree painted webBg's dark arm — RED there); a
 * per-site-dark host keeps the dark arm under both skins. THIS sandbox's
 * Robolectric never materializes View backgrounds (verified with a plain
 * `new WebView` + setBackgroundColor -> getBackground()==null on both
 * trees and two SDKs — a ShadowView quirk of the local android-all, not
 * app code: no test in the suite ever read a background before), so the
 * legs SKIP here (Assume) and run only where backgrounds materialize —
 * the device's field flash lines are the readback's own ground truth.
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class CanvasPairTest {

    /** the skin pref under its DARK state (theme=1 — the skin showing its
     *  dark variant; the field corpse's exact posture). */
    private static void darkSkin(Context app, int skin) {
        Prefs p = Prefs.get(app);
        p.set("skin", skin);
        p.set("theme", 1);
    }

    /** the per-skin pair table (the arms [webBgDark]/[webBgLight] paint —
     *  every skin's light and dark canvas values, pinned against the
     *  colors.xml mirrors webBg's comment already documents). */
    @Test
    public void pairTable_perSkin() {
        Context app = RuntimeEnvironment.getApplication();
        int[][] arms = {      // {skin, light arm, dark arm}
                {0, 0xFFFAFAFD, 0xFF0E0E13},   // Classic
                {1, 0xFFF4F1FD, 0xFF0C0A1E},   // Aura
                {2, 0xFFFFFFFF, 0xFF000000},   // Mono
                {3, 0xFFF0E9DB, 0xFF1B150E},    // Origins
                {4, 0xFFF1EFFE, 0xFF131033},    // Pulse
                {5, 0xFFF6F5F2, 0xFF131315},    // Zen (voltage)
        };
        for (int[] a : arms) {
            darkSkin(app, a[0]);
            assertEquals("skin " + a[0] + " light arm", a[1], Fx.webBgLight(app));
            assertEquals("skin " + a[0] + " dark arm", a[2], Fx.webBgDark(app));
            // THE CORPSE'S OWN VALUE SHAPE: [webBg] follows the SKIN — under
            // its dark state it hands the dark arm, so the beta41-era light
            // arm (webBg) WAS the dark canvas itself.
            assertEquals("skin " + a[0] + " webBg follows the skin",
                    a[2], Fx.webBg(app));
        }
    }

    /** THE TEXT PAIR (the skeleton's own colors): the title arm matches the
     *  canvas arm per skin — light-variant text on the light canvas arm,
     *  dark-variant text on the dark arm (the readability leg: a dark
     *  skin's light text on the light canvas would be invisible). */
    @Test
    public void textPair_perSkin() {
        Context app = RuntimeEnvironment.getApplication();
        int[][] arms = {      // {skin, txtLight, txtDark}
                {0, 0xFF1B1B20, 0xFFEDEDF2},   // Classic (light_text / dark_text)
                {1, 0xFF221A3E, 0xFFF2EFFF},   // Aura
                {2, 0xFF0A0A0A, 0xFFFFFFFF},   // Mono
                {3, 0xFF3D3223, 0xFFF2E8D6},   // Origins
                {4, 0xFF221B47, 0xFFF0EDFF},   // Pulse
                {5, 0xFF1A1A1C, 0xFFF2F1EE},    // Zen (voltage)
        };
        for (int[] a : arms) {
            darkSkin(app, a[0]);
            assertEquals("skin " + a[0] + " light text arm", a[1], Fx.webTxtLight(app));
            assertEquals("skin " + a[0] + " dark text arm", a[2], Fx.webTxtDark(app));
        }
    }

    /** THE RESOLVER LEG (the paint's site-dark input — the half of the law
     *  this sandbox CAN see end-to-end): under a DARK skin a host with no
     *  override resolves LIGHT (the decoupled resolver's default — the
     *  exact TDS posture), and the per-site dark override resolves DARK
     *  under either skin. */
    @Test
    public void resolver_darkSkin_lightHost_resolvesLight() {
        Context app = RuntimeEnvironment.getApplication();
        darkSkin(app, 0);
        assertFalse("a light-resolved host under a dark skin (TDS posture)",
                com.bolt.browser.core.Tab.resolvedSiteDark(app,
                        "https://www.thedailystar.net/"));
        Prefs p = Prefs.get(app);
        p.setSite("siteresolver.example", "dark", true);
        assertTrue("the per-site dark override resolves dark",
                com.bolt.browser.core.Tab.resolvedSiteDark(app,
                        "https://siteresolver.example/"));
    }

    /** THE READBACK LEGS' GUARD: this sandbox's Robolectric never
     *  materializes View backgrounds (the ShadowView quirk — see the class
     *  doc); where they DO materialize, the readback legs run and are the
     *  round's own RED->GREEN. */
    private static boolean backgroundsMaterialize(Context app) {
        // the guard probes the WEBVIEW itself (the quirk is WebView-
        // specific: a plain View materializes; this sandbox's WebView
        // never does)
        try {
            android.webkit.WebView probe = new android.webkit.WebView(app);
            probe.setBackgroundColor(0xFF123456);
            return probe.getBackground() instanceof ColorDrawable;
        } catch (Throwable t) {
            return false;
        }
    }

    /** THE ROUND'S OWN RED->GREEN (readback leg): a DARK skin + a
     *  LIGHT-resolved host — the constructed WebView's canvas is the
     *  LIGHT arm, and the readback compare (the expression
     *  repaintCanvasNow/canvasIsDark run) does not read it as dark. */
    @Test
    public void darkSkin_lightHost_bornLightCanvas() {
        Context app = RuntimeEnvironment.getApplication();
        Assume.assumeTrue("backgrounds materialize in this environment",
                backgroundsMaterialize(app));
        darkSkin(app, 0);
        com.bolt.browser.core.Tab t = new com.bolt.browser.core.Tab();
        t.url = "https://www.thedailystar.net/";
        WebView w = t.buildWeb(app, new WebViewClient(), new WebChromeClient(),
                null, false);
        assertNotNull(w);
        Drawable d = w.getBackground();
        assertTrue(d instanceof ColorDrawable);
        int col = ((ColorDrawable) d).getColor();
        // GREEN: the page-resolved light arm (beta41 painted webBg's dark
        // arm here — the corpse this round kills)
        assertEquals(Fx.webBgLight(app), col);
        // the readback compare the flash line runs (canvasIsDark's own
        // expression): a light-arm canvas must NOT equal the dark arm
        assertTrue(col != Fx.webBgDark(app));
    }

    /** THE NO-REGRESSION LEG (readback): a host carrying the per-site
     *  dark override paints the DARK arm under a dark skin. */
    @Test
    public void darkSkin_siteDarkOverride_bornDarkCanvas() {
        Context app = RuntimeEnvironment.getApplication();
        Assume.assumeTrue("backgrounds materialize in this environment",
                backgroundsMaterialize(app));
        darkSkin(app, 0);
        Prefs p = Prefs.get(app);
        p.setSite("sitedark.example", "dark", true);
        com.bolt.browser.core.Tab t = new com.bolt.browser.core.Tab();
        t.url = "https://sitedark.example/";
        WebView w = t.buildWeb(app, new WebViewClient(), new WebChromeClient(),
                null, false);
        assertNotNull(w);
        Drawable d = w.getBackground();
        assertTrue(d instanceof ColorDrawable);
        assertEquals(Fx.webBgDark(app), ((ColorDrawable) d).getColor());
    }

    /** THE REVERSE NO-REGRESSION LEG (readback; the v1.4.17 white-flash
     *  law): a per-site dark host under a LIGHT skin still paints the
     *  dark arm — the light-arm fix must never bleach a dark-resolved
     *  site. */
    @Test
    public void lightSkin_siteDarkOverride_bornDarkCanvas() {
        Context app = RuntimeEnvironment.getApplication();
        Assume.assumeTrue("backgrounds materialize in this environment",
                backgroundsMaterialize(app));
        Prefs p = Prefs.get(app);
        p.set("skin", 0);
        p.set("theme", 0);   // the skin's LIGHT state
        p.setSite("sitedark2.example", "dark", true);
        com.bolt.browser.core.Tab t = new com.bolt.browser.core.Tab();
        t.url = "https://sitedark2.example/";
        WebView w = t.buildWeb(app, new WebViewClient(), new WebChromeClient(),
                null, false);
        assertNotNull(w);
        Drawable d = w.getBackground();
        assertTrue(d instanceof ColorDrawable);
        assertEquals(Fx.webBgDark(app), ((ColorDrawable) d).getColor());
    }
}
