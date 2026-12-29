package com.bolt.browser.core;

import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta99 — THE COPY-CONTAINER FLAG probes (the V4 law: the REAL
 * Tab.toJson + the REAL TabManager restore). A COPY-OF-MAIN container
 * keeps profileId > 0 (the dot + grouping key) but its WebView is built
 * on the DEFAULT profile — it shares main's LIVE cookie jar (a snapshot
 * copy of a rotating session can never stay valid — the beta91-98
 * corpse). The flag persists ("cic") so the share survives restart +
 * workspace switch; a Fresh container saves NO flag and restores
 * isolated.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TabCopyFlagTest {

    @Test
    public void aCopyContainerFlag_roundTripsThroughJson() throws Exception {
        Tab t = new Tab();
        t.profileId = 5;
        t.containerIsCopy = true;
        t.url = "https://example.org/";
        JSONObject o = t.toJson();
        assertTrue("the copy flag persists beside the id",
                o.has("cic") && o.getBoolean("cic"));
        assertEquals("the container id still persists (the dot keys off it)",
                5, o.getInt("pid"));
        java.lang.reflect.Method m = TabManager.class.getDeclaredMethod(
                "tabFromJson", JSONObject.class, boolean.class);
        m.setAccessible(true);
        Tab r = (Tab) m.invoke(null, o, true);
        assertEquals("the id restores", 5, r.profileId);
        assertTrue("the copy flag restores — a restored copy container "
                + "shares main's live jar again", r.containerIsCopy);
    }

    @Test
    public void aFreshContainer_savesNoFlag_andRestoresIsolated() throws Exception {
        Tab f = new Tab();
        f.profileId = 6;
        f.url = "https://example.org/";
        JSONObject fo = f.toJson();
        assertFalse("a Fresh container saves no copy flag", fo.has("cic"));
        java.lang.reflect.Method m = TabManager.class.getDeclaredMethod(
                "tabFromJson", JSONObject.class, boolean.class);
        m.setAccessible(true);
        Tab rf = (Tab) m.invoke(null, fo, true);
        assertEquals(6, rf.profileId);
        assertFalse("a Fresh container restores isolated (its own profile)",
                rf.containerIsCopy);
        // an ordinary tab (no container id at all) never reads as a copy
        Tab plain = new Tab();
        plain.url = "https://example.org/";
        assertFalse(plain.toJson().has("cic"));
        assertFalse("an ordinary tab restores as an ordinary tab",
                ((Tab) m.invoke(null, plain.toJson(), true)).containerIsCopy);
    }
}
