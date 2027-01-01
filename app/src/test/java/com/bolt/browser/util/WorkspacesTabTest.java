package com.bolt.browser.util;

import com.bolt.browser.core.Tab;

import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;

/**
 * v1.4.37-beta104 (A2/A4) — workspace restore keeps a tab's persistent
 * container profile identity and its back-history blob.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class WorkspacesTabTest {

    @Test
    public void restoreTabIdentity_restoresHistAndContainerProfile() throws Exception {
        JSONObject o = new JSONObject();
        o.put("pid", 7);
        o.put("cpn", Tab.CONTAINER_PROFILE_PREFIX + "7-ws-1");
        o.put("hist", "HISTORY-BLOB");
        Tab t = new Tab();
        t.profileId = 7;
        Workspaces.restoreTabIdentity(o, t);
        assertEquals("container profile restored",
                Tab.CONTAINER_PROFILE_PREFIX + "7-ws-1", t.containerProfile);
        assertEquals("back-history restored", "HISTORY-BLOB", t.histBlob);
    }
    // end beta104 workspace probes
}
