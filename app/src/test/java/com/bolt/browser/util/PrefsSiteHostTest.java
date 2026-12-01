package com.bolt.browser.util;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.36 — THE PER-HOST SITE-SETTINGS PROBES (V4 law: behavior, not
 * source pins). The field corpse: site prefs resolved by BASE domain (the
 * callers passed Fx.baseDomain(host)), so one subdomain's JavaScript
 * toggle hit every sibling. The fix: resolution is EXACT HOST first with
 * the base-domain fallback, and the toggles write the exact host.
 *
 * Fixtures are example hosts only (the privacy law): example.edu is the
 * shared base, sub.example.edu / portal.example.edu are the siblings,
 * other.example.edu is the untouched sibling, unrelated.com is outside.
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class PrefsSiteHostTest {

    private Prefs p;

    @Before
    public void setup() {
        p = Prefs.get(RuntimeEnvironment.application);
    }

    @Test
    public void hostOverride_beatsTheBaseEntry() {
        // the base blocks JavaScript; the exact host opts back in —
        // the HOST entry wins
        p.setSite("example.edu", "noJs", true);
        p.setSite("sub.example.edu", "noJs", false);
        assertFalse("the exact-host override beats the base entry",
                p.siteBool("sub.example.edu", "noJs", false));
        // and a sibling WITHOUT its own entry still inherits the base
        assertTrue("the base entry applies where the host carries none",
                p.siteBool("other.example.edu", "noJs", false));
    }

    @Test
    public void baseApplies_whereNoHostEntryExists() {
        p.setSite("example.edu", "desktop", true);
        assertTrue("the base desktop entry serves the sibling subdomain",
                p.siteBool("sub.example.edu", "desktop", false));
        assertTrue("the base desktop entry serves the apex host too "
                + "(a caller may pass the base itself)",
                p.siteBool("example.edu", "desktop", false));
        assertFalse("an unrelated domain is untouched",
                p.siteBool("unrelated.com", "desktop", false));
    }

    @Test
    public void siblingToggle_staysIndependent() {
        // THE CORPSE: one subdomain's JavaScript toggle hit every sibling.
        // The fix: the toggle lands on the exact host; the sibling keeps
        // its own answer (and re-toggling the sibling creates its own
        // host override that beats the base entry — no migration).
        p.setSite("portal.example.edu", "noJs", true);
        assertTrue(p.siteBool("portal.example.edu", "noJs", false));
        assertFalse("the sibling subdomain is untouched by the portal "
                + "toggle (subdomain independence)",
                p.siteBool("sub.example.edu", "noJs", false));
        p.setSite("sub.example.edu", "noJs", false);   // the sibling opts out
        assertFalse(p.siteBool("sub.example.edu", "noJs", false));
        assertTrue("the portal's own entry still wins for the portal",
                p.siteBool("portal.example.edu", "noJs", false));
    }

    @Test
    public void siteInt_exactHostFallback() {
        p.setSite("example.edu", "ua", 2);
        assertEquals("the base ua entry serves the sibling",
                2, p.siteInt("sub.example.edu", "ua", -1));
        p.setSite("sub.example.edu", "ua", 3);
        assertEquals("the host ua entry beats the base",
                3, p.siteInt("sub.example.edu", "ua", -1));
        assertEquals(-1, p.siteInt("unrelated.com", "ua", -1));
    }

    @Test
    public void siteAdblock_exactHostFallback() {
        p.setSite("example.edu", "adblock", false);
        assertEquals("the base adblock-off entry serves the sibling",
                0, p.siteAdblock("sub.example.edu"));
        p.setSite("sub.example.edu", "adblock", true);
        assertEquals("the host adblock-on entry beats the base",
                1, p.siteAdblock("sub.example.edu"));
        assertEquals("no entry anywhere -> follow global (-1)",
                -1, p.siteAdblock("unrelated.com"));
    }
}
