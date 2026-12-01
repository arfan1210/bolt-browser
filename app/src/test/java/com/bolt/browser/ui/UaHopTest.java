package com.bolt.browser.ui;

import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.annotation.Config;
import com.bolt.browser.core.Tab;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.assertFalse;

/**
 * v1.4.36 — THE DESKTOP-MODE HOP PROBES (V4 law: behavior, not source
 * pins). The field corpse: Google search in desktop mode -> tap a result
 * hosted on another domain -> the CURRENT page reloads and the target never
 * opens. The corpse's mechanism: shouldOverrideUrlLoading wrote the UA at
 * CLICK time (applyUa) — a desktop->mobile domain hop changed the UA string
 * mid-click, and Chromium reloads the CURRENT page on a mid-click UA change
 * (SetUserAgentOverride -> reload), cancelling the pending navigation.
 *
 * Drives the REAL BrowserActivity with a REAL (Robolectric) WebView and the
 * REAL BoltClient callbacks. Fixtures are example hosts only (the privacy
 * law): example.edu is the desktop-pref'd site, example.net is the hop
 * target (no desktop pref — the desktop->mobile hop of the field report).
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class UaHopTest {

    private BrowserActivity a;
    private Tab t;
    private WebViewClient client;

    private void setup() {
        a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        assertNotNull(a);
        Tab tab = new Tab();
        tab.url = "https://www.example.edu/search?q=result";
        tab.isHome = false;
        a.tm.addTab(tab);
        a.showTab(a.tm.tabs.indexOf(tab));
        t = a.activeTab();
        assertNotNull("the web tab attached with a real WebView", t.web);
        client = t.web.getWebViewClient();
        // the desktop pref on the CURRENT site (the base-domain key the
        // shipped toggles write) and the desktop UA the heal would have
        // applied — the tab sits in desktop mode on example.edu
        a.prefs.setSite("example.edu", "desktop", true);
        t.applyUa(a, t.web);
    }

    private String ua() {
        return t.web.getSettings().getUserAgentString();
    }

    @Test
    public void hop_survivesTheClick_noUaWriteInsideTheOverride() {
        setup();
        String before = ua();
        assertTrue("the tab sits in desktop mode (the desktop UA is live)",
                before.contains("Windows NT"));
        // the click: a desktop->mobile domain hop (example.edu desktop ->
        // example.net, no desktop pref). The override must NOT write the UA
        // (Chromium reloads the CURRENT page on a mid-click UA change) and
        // must return false so the pending navigation proceeds.
        boolean overridden = client.shouldOverrideUrlLoading(t.web,
                "https://www.example.net/watch?v=result");
        assertFalse("the navigation is NOT cancelled (the override returns "
                + "false)", overridden);
        assertEquals("the UA string is UNTOUCHED across the click (no "
                + "setUserAgentString inside the override — a write here is "
                + "the reload corpse)", before, ua());
    }

    @Test
    public void heal_ownsTheUaChange_atStartTime() {
        setup();
        String desktop = ua();
        assertTrue(desktop.contains("Windows NT"));
        // the heal path (onPageStarted) is what OWNS per-site UA changes:
        // the mobile UA lands at START time — allowed and required (the
        // v1.3.98 reading: a start-time write reloads the IN-FLIGHT load,
        // exactly the intended heal; an idle-time write preempts nothing).
        client.onPageStarted(t.web, "https://www.example.net/watch?v=result",
                null);
        assertFalse("the heal flipped the desktop UA back to mobile at "
                + "start time (the per-site UA law still works)",
                ua().equals(desktop));
        assertFalse("the healed UA is the mobile shape",
                ua().contains("Windows NT"));
    }
}
