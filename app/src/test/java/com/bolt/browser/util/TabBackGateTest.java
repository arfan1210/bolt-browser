package com.bolt.browser.util;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta2 (P9) — THE SPAWNED-CHILD BACK LAW's decision probes.
 *
 * The field corpse: a download/child tab's history holds its own
 * home/blank or the dead download entry, so Back walked THERE ("Back
 * lands on that tab's HOME"). The maintainer's scope (locked): the law
 * applies ONLY to tabs spawned directly with a link/download — NEVER to
 * tabs the user created blank.
 *
 * The decision table (TabBackGate.decide):
 *   manual tab, anything          -> CLASSIC (today's semantics)
 *   child + no back entries       -> CLOSE_TO_PARENT
 *   child + only birth entries    -> CLOSE_TO_PARENT (blank / the spawn
 *                                    url / the dead download entry / a
 *                                    loadData artifact)
 *   child + a real page behind    -> HISTORY_STEP (an ordinary step)
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TabBackGateTest {

    @Test
    public void manualTab_staysClassic() {
        assertEquals(TabBackGate.CLASSIC, TabBackGate.decide(false,
                new String[]{"about:blank"}, "", ""));
        assertEquals(TabBackGate.CLASSIC, TabBackGate.decide(false,
                new String[]{"https://example.edu/page"}, "", ""));
        assertEquals(TabBackGate.CLASSIC, TabBackGate.decide(false,
                new String[0], "", ""));
    }

    @Test
    public void childNoHistory_closesToParent() {
        assertEquals(TabBackGate.CLOSE_TO_PARENT, TabBackGate.decide(true,
                new String[0], "https://example.edu/land", ""));
    }

    @Test
    public void childBirthEntriesOnly_closesToParent() {
        // the dead download entry (the field's exact shape)
        assertEquals(TabBackGate.CLOSE_TO_PARENT, TabBackGate.decide(true,
                new String[]{"https://example.edu/files/app.apk"},
                "https://example.edu/land", "https://example.edu/files/app.apk"));
        // the child's own blank
        assertEquals(TabBackGate.CLOSE_TO_PARENT, TabBackGate.decide(true,
                new String[]{"about:blank"}, "https://example.edu/land", ""));
        // a loadData artifact
        assertEquals(TabBackGate.CLOSE_TO_PARENT, TabBackGate.decide(true,
                new String[]{"data:text/html,blank"}, "https://example.edu/land", ""));
        // the birth url itself behind (a redirect bounce back onto it)
        assertEquals(TabBackGate.CLOSE_TO_PARENT, TabBackGate.decide(true,
                new String[]{"https://example.edu/land"},
                "https://example.edu/land", ""));
    }

    @Test
    public void childRealPageBehind_ordinaryStep() {
        assertEquals(TabBackGate.HISTORY_STEP, TabBackGate.decide(true,
                new String[]{"https://example.edu/origin"},
                "https://example.edu/land", ""));
        // a real origin BEHIND the dead download entry (the heal walked
        // past it — the child genuinely navigated first)
        assertEquals(TabBackGate.HISTORY_STEP, TabBackGate.decide(true,
                new String[]{"https://example.edu/origin",
                        "https://example.edu/files/app.apk"},
                "https://example.edu/land", "https://example.edu/files/app.apk"));
    }

    @Test
    public void birthEntryShapes() {
        assertTrue(TabBackGate.isBirthEntry(null, "", ""));
        assertTrue(TabBackGate.isBirthEntry("about:blank", "", ""));
        assertTrue(TabBackGate.isBirthEntry("data:text/html,x", "", ""));
        assertTrue(TabBackGate.isBirthEntry("https://example.edu/land",
                "https://example.edu/land", ""));
        assertFalse(TabBackGate.isBirthEntry("https://example.edu/origin",
                "https://example.edu/land", ""));
    }
}
