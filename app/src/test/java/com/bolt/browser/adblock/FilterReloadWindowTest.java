package com.bolt.browser.adblock;

import android.content.Context;
import android.content.ContextWrapper;
import android.os.Handler;
import android.os.SystemClock;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowLooper;

import java.lang.reflect.Field;
import java.util.concurrent.TimeUnit;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta117 (P1.2, zai-1) — THE ANCHORED FIRST-RUN WINDOW.
 *
 * The owner's beta116 field log: twelve first-run landings over ~4 minutes
 * each re-posted the 8 s reload debounce ("filters coalesce reason=first-run"
 * seven times, 16:18:35-48) and then re-parsed the engine three times
 * (gen3 1.35 s, gen4 13.7 s, gen5 8.5 s) in front of the first navigation.
 *
 * THE LAW PINNED HERE: a first-run request inside a PENDING first-run run
 * keeps the anchor of the run's FIRST request — the run fires 8 s after
 * that anchor no matter how many landings follow. Every other reason keeps
 * the beta37 settle law byte-identical: each request re-posts a full 8 s.
 *
 * Observed BEHAVIOURALLY (the paused looper's clock is advanced; a run
 * that fires flips reloadPending to false). The reload context is a
 * wrapper whose application context is null, so the fired run returns
 * before any parse thread starts — the engine is never loaded here.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class FilterReloadWindowTest {

    private static Object stat(String name) throws Exception {
        Field f = FilterEngine.class.getDeclaredField(name);
        f.setAccessible(true);
        return f.get(null);
    }

    private static void setStat(String name, Object v) throws Exception {
        Field f = FilterEngine.class.getDeclaredField(name);
        f.setAccessible(true);
        f.set(null, v);
    }

    private static boolean pending() throws Exception {
        return (Boolean) stat("reloadPending");
    }

    private static int requests() throws Exception {
        return ((Number) stat("reloadRequests")).intValue();
    }

    private static void idleFor(long ms) {
        ShadowLooper.shadowMainLooper().idleFor(ms, TimeUnit.MILLISECONDS);
    }

    /** a context whose getApplicationContext() is null: the fired reload
     *  run reads a null context and returns (no parse thread). */
    private static Context nullAppContext() {
        return new ContextWrapper(RuntimeEnvironment.getApplication()) {
            @Override public Context getApplicationContext() { return null; }
        };
    }

    private void resetEngineReloadState() throws Exception {
        Field f = FilterEngine.class.getDeclaredField("reloadH");
        f.setAccessible(true);
        ((Handler) f.get(null)).removeCallbacksAndMessages(null);
        setStat("reloadPending", false);
        setStat("reloadReason", "");
        setStat("reloadRequests", 0);
        setStat("reloadFirstAt", 0L);
    }

    @Before
    public void setUp() throws Exception {
        resetEngineReloadState();
        SystemClock.setCurrentTimeMillis(100_000L);
    }

    @After
    public void tearDown() throws Exception {
        resetEngineReloadState();
    }

    @Test
    public void firstRunLandings_keepTheFirstAnchor_theRunFiresEightSecondsAfterIt() throws Exception {
        Context c = nullAppContext();

        FilterEngine.requestReload(c, "first-run");
        assertTrue(pending());

        // +5 s: a second landing (beta116 re-posted to +13 s here)
        idleFor(5_000L);
        FilterEngine.requestReload(c, "first-run");
        assertTrue(pending());

        // +7.9 s: still waiting on the FIRST request's anchor
        idleFor(2_900L);
        assertTrue("the anchored window is not due before 8 s", pending());

        // +8.0 s: the run fires — two landings, ONE run
        idleFor(100L);
        assertFalse("the anchored run fired 8 s after the FIRST request", pending());
        assertEquals("the fired run resets the request tally", 0, requests());
    }

    @Test
    public void theSettleRequest_ridesTheSameAnchor() throws Exception {
        Context c = nullAppContext();

        FilterEngine.requestReload(c, "first-run");
        idleFor(4_000L);
        FilterEngine.requestReload(c, "first-run");
        idleFor(2_000L);
        FilterEngine.requestReload(c, "first-run-settle");
        idleFor(1_900L);
        assertTrue(pending());
        idleFor(100L);
        assertFalse("the settle request does not re-open the window", pending());
    }

    @Test
    public void otherReasons_keepTheSettleLaw_everyRequestRepostsTheFullWindow() throws Exception {
        Context c = nullAppContext();

        FilterEngine.requestReload(c, "lists");
        // +5 s: a second request re-posts — the run is now due at +13 s
        idleFor(5_000L);
        FilterEngine.requestReload(c, "lists");
        idleFor(7_900L);            // +12.9 s: past the FIRST request's window
        assertTrue("the beta37 settle law still slides for ordinary reasons", pending());
        idleFor(100L);              // +13.0 s
        assertFalse(pending());
    }

    @Test
    public void aFamilyChange_reAnchors() throws Exception {
        Context c = nullAppContext();

        FilterEngine.requestReload(c, "lists");
        idleFor(4_000L);
        FilterEngine.requestReload(c, "first-run");     // a fresh first-run anchor at +4 s
        idleFor(7_900L);                                 // +11.9 s: not due before +12 s
        assertTrue(pending());
        idleFor(100L);
        assertFalse("a first-run request over another reason's run opens its own anchor", pending());

        // and back again: the ordinary law answers after the change
        FilterEngine.requestReload(c, "first-run");
        idleFor(1_000L);
        FilterEngine.requestReload(c, "lists");          // ordinary window from +13 s
        idleFor(7_900L);
        assertTrue(pending());
        idleFor(100L);
        assertFalse(pending());
    }

    @Test
    public void firstRunReasons_areTheLandingFamilyOnly() throws Exception {
        java.lang.reflect.Method m = FilterEngine.class.getDeclaredMethod("isFirstRunReason", String.class);
        m.setAccessible(true);
        assertTrue((Boolean) m.invoke(null, "first-run"));
        assertTrue((Boolean) m.invoke(null, "first-run-settle"));
        assertFalse((Boolean) m.invoke(null, "lists"));
        assertFalse((Boolean) m.invoke(null, "preset"));
        assertFalse((Boolean) m.invoke(null, (Object) null));
    }
}
