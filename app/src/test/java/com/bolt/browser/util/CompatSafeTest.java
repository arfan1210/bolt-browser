package com.bolt.browser.util;

import android.content.Context;

import com.bolt.browser.adblock.ShieldCompat;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta103 (P1/P2) — THE API-24-SAFE COMPAT PROBES. The round
 * replaced every API-26+ library call the source still carried (java.nio.file
 * Files, String.join, java.time.LocalTime, ThreadLocal.withInitial,
 * ConcurrentHashMap.newKeySet, bare startForegroundService) with an
 * API-24-safe form. These probes run the REAL statics under Robolectric:
 * the diagnostics tail reads the log, the night-screen schedule resolves,
 * and the CAPTCHA first-seen set works.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class CompatSafeTest {

    private Context ctx;

    @Before
    public void setUp() {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
    }

    /** THE DIAG TAIL PROBE — the API-safe reader returns the written line. */
    @Test
    public void diagTail_returnsWrittenLine() throws Exception {
        // write the live log file directly (tail reads it through the
        // API-safe readFileBytes; no static Diag buffer needed in the test)
        java.io.File f = new java.io.File(ctx.getFilesDir(), "diag.log");
        java.io.FileOutputStream out = new java.io.FileOutputStream(f);
        try {
            out.write("compat probe line 103\n".getBytes("UTF-8"));
        } finally {
            out.close();
        }
        String t = Diag.tail(ctx, 8192);
        assertTrue("the tail carries the line: " + t, t.contains("compat probe line 103"));
    }

    /** THE NIGHT-SCREEN PROBE — the schedule resolves with the API-safe clock. */
    @Test
    public void nightScreenScheduled_resolvesWithoutThrowing() {
        Prefs p = Prefs.get(ctx);
        p.set(NightScreen.PREF_AUTO, false);
        p.set(NightScreen.PREF_ON, true);
        assertTrue("manual on", NightScreen.scheduled(ctx));
        p.set(NightScreen.PREF_ON, false);
        assertFalse("manual off", NightScreen.scheduled(ctx));
        p.set(NightScreen.PREF_AUTO, true);
        p.set(NightScreen.PREF_FROM, "00:00");
        p.set(NightScreen.PREF_TO, "00:00");
        p.set(NightScreen.PREF_ON, true);
        assertTrue("equal window falls back to the master toggle",
                NightScreen.scheduled(ctx));
    }

    /** THE CAPTCHA SET PROBE — the API-safe concurrent set is first-seen only. */
    @Test
    public void shieldCaptcha_notesFirstSeenOnly() {
        String base = "compat-captcha.example";
        assertFalse(ShieldCompat.captchaSeen(base));
        assertTrue(ShieldCompat.noteRequest(base,
                "https://compat-captcha.example/cdn-cgi/challenge-platform/h/b/orchestrate/chl_page/v1"));
        assertTrue(ShieldCompat.captchaSeen(base));
        assertFalse("second sighting is not news",
                ShieldCompat.noteRequest(base,
                        "https://compat-captcha.example/cdn-cgi/challenge-platform/x"));
    }
    // end compat probes
}
