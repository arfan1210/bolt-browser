package com.bolt.browser.util;

import android.content.res.Configuration;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta45 (FIX 1) — THE FOLLOW-SYSTEM BEHAVIORAL PROBE (the
 * round's RED->GREEN instrument).
 *
 * THE ROOT (verified against the live tree before any edit): Prefs.isDark()
 * in follow-system mode (theme==2) compares the stored night bit with ==1,
 * but BrowserActivity.onCreate fed setUiMode the RAW masked value
 * (uiMode & UI_MODE_NIGHT_MASK = 0x20 night / 0x10 day) — never 1 — so
 * "Follow system" resolved LIGHT for every system state on every device
 * (the field report: the appearance setting does not follow the system
 * theme for dark/light mode).
 *
 * These probes assert the LAW after the fix: setUiMode NORMALIZES at the
 * boundary — the raw night mask (0x20), the raw day mask (0x10) and an
 * already-normalized 1/0 all land as 0/1, so isDark() reads what the
 * caller meant. On the beta44 tree the mask legs fail (the raw 0x20 reads
 * back light); on this tree they pass.
 */
@RunWith(org.robolectric.RobolectricTestRunner.class)
@Config(sdk = 34)
public class PrefsFollowSystemTest {

    private Prefs p;

    @Before
    public void setup() {
        p = Prefs.get(RuntimeEnvironment.application);
    }

    /** theme==2 = Follow system; the raw values the caller passes after
     *  masking a Configuration (the exact shapes onCreate feeds). */
    private void followSystem() {
        p.set("theme", 2);
    }

    @Test
    public void rawNightMask_readsDark() {
        followSystem();
        p.setUiMode(Configuration.UI_MODE_NIGHT_YES);   // 0x20
        assertTrue("the raw night mask (0x20) must read DARK in "
                + "follow-system mode", p.isDark());
    }

    @Test
    public void rawDayMask_readsLight() {
        followSystem();
        p.setUiMode(Configuration.UI_MODE_NIGHT_NO);     // 0x10
        assertFalse("the raw day mask (0x10) must read LIGHT in "
                + "follow-system mode", p.isDark());
    }

    @Test
    public void normalizedBits_passThrough() {
        followSystem();
        p.setUiMode(1);
        assertTrue(p.isDark());
        p.setUiMode(0);
        assertFalse(p.isDark());
    }

    @Test
    public void explicitModes_stayUnaffected() {
        // theme==1 (dark) / theme==0 (light) never consult the bit —
        // the regression guard for the untouched half of the pref.
        p.set("theme", 1);
        p.setUiMode(Configuration.UI_MODE_NIGHT_NO);
        assertTrue(p.isDark());
        p.set("theme", 0);
        p.setUiMode(Configuration.UI_MODE_NIGHT_YES);
        assertFalse(p.isDark());
    }
}
