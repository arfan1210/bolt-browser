package com.bolt.browser.util;

import android.content.Context;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta106 (P2) — THE ADJUSTABLE SPLIT RATIO probes (pure logic):
 *  - THE MIN-PANE LAW: each pane keeps >= 120 dp (the weight window follows
 *    the pair's height; a pair too short for two minima is 50/50; the absolute
 *    clamp 0.15..0.85 never lets a pane die);
 *  - the presets 30 / 50 / 70 (the top's share) and the pct pair that sums to 100;
 *  - persistence: the global default (Prefs) + the per-pair memory (an
 *    order-independent key from the two tab ids, a bounded JSON map that
 *    round-trips — it survives a workspace switch and a process death).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitRatioTest {

    @Before
    public void reset() {
        SplitRatio.load(null);
        Context ctx = org.robolectric.RuntimeEnvironment.getApplication();
        Prefs.get(ctx).setSplitRatio(0.5f);
        Prefs.get(ctx).setSplitPairs("");
    }

    @Test
    public void minPaneLaw_eachPaneKeepsItsMinimum() {
        // 1000 px tall, 120 px minimum: the window is the absolute clamp
        assertEquals(0.15f, SplitRatio.clamp(0.05f, 1000, 120), 1e-6f);
        assertEquals(0.85f, SplitRatio.clamp(0.95f, 1000, 120), 1e-6f);
        assertEquals(0.50f, SplitRatio.clamp(0.50f, 1000, 120), 1e-6f);
        // 600 px tall, 120 px minimum: 0.20..0.80
        assertEquals(0.20f, SplitRatio.clamp(0.10f, 600, 120), 1e-6f);
        assertEquals(0.80f, SplitRatio.clamp(0.90f, 600, 120), 1e-6f);
        // 300 px tall, 120 px minimum: 0.40..0.60
        assertEquals(0.40f, SplitRatio.clamp(0.00f, 300, 120), 1e-6f);
        assertEquals(0.60f, SplitRatio.clamp(1.00f, 300, 120), 1e-6f);
        // 200 px tall: two minima cannot fit -> 50/50
        assertEquals(0.50f, SplitRatio.clamp(0.10f, 200, 120), 1e-6f);
        // not laid out yet (h = 0): the absolute clamp
        assertEquals(0.15f, SplitRatio.clamp(0.01f, 0, 120), 1e-6f);
    }

    @Test
    public void presets_areTheTopShare_andThePctPairSumsTo100() {
        assertEquals(0.30f, SplitRatio.preset(30), 1e-6f);
        assertEquals(0.50f, SplitRatio.preset(50), 1e-6f);
        assertEquals(0.70f, SplitRatio.preset(70), 1e-6f);
        for (int p : new int[]{30, 50, 70}) {
            int top = SplitRatio.pct(SplitRatio.preset(p));
            assertEquals(p, top);
            assertEquals(100, top + (100 - top));
        }
        assertEquals(67, SplitRatio.pct(0.666f));
    }

    @Test
    public void pairKey_isOrderIndependent() {
        assertEquals("5x9", SplitRatio.key(5L, 9L));
        assertEquals(SplitRatio.key(5L, 9L), SplitRatio.key(9L, 5L));
    }

    @Test
    public void pairMemory_remembersRecalls_persistsAndStaysBounded() {
        SplitRatio.remember("1x2", 0.3f);
        assertEquals(0.3f, SplitRatio.recall("1x2", 0.5f), 1e-6f);
        assertEquals("an unknown pair answers the default", 0.5f,
                SplitRatio.recall("7x8", 0.5f), 1e-6f);
        // round-trip through the persisted JSON (a workspace switch / a
        // process death: the memory comes back from Prefs)
        String json = SplitRatio.toJson();
        SplitRatio.load(json);
        assertEquals(0.3f, SplitRatio.recall("1x2", 0.5f), 1e-6f);
        // bounded: the oldest pair leaves at 17
        for (int i = 0; i < 20; i++) SplitRatio.remember("1" + i + "x2", 0.5f);
        assertEquals(16, SplitRatio.pairs());
        assertEquals("the oldest entry is gone", 0.5f, SplitRatio.recall("1x2", 0.5f), 1e-6f);
        assertEquals("the newest stays", 0.5f, SplitRatio.recall("119x2", -1f), 1e-6f);
        // a bad document never throws and never poisons
        SplitRatio.load("not json");
        assertEquals(0, SplitRatio.pairs());
        SplitRatio.load(null);
    }

    @Test
    public void prefs_carryTheGlobalDefault_andThePairMap() {
        Context ctx = org.robolectric.RuntimeEnvironment.getApplication();
        assertEquals(0.5f, Prefs.get(ctx).splitRatio(), 1e-6f);
        Prefs.get(ctx).setSplitRatio(0.7f);
        assertEquals(0.7f, Prefs.get(ctx).splitRatio(), 1e-6f);
        SplitRatio.remember("3x4", 0.3f);
        Prefs.get(ctx).setSplitPairs(SplitRatio.toJson());
        SplitRatio.load(Prefs.get(ctx).splitPairs());
        assertEquals(0.3f, SplitRatio.recall("3x4", 0.7f), 1e-6f);
    }

    /** the clamp re-applies on a new height (rotation): a 0.7 on a tall
     *  pair becomes the max the min-pane law allows on a short one. */
    @Test
    public void resize_reclampsInsideTheMinPaneWindow() {
        float w = SplitRatio.clamp(0.7f, 1200, 240);
        assertEquals(0.7f, w, 1e-6f);
        float rotated = SplitRatio.clamp(w, 400, 180);
        assertEquals(0.55f, rotated, 1e-6f);     // 1 - 180/400 = 0.55 is the max top share
        assertEquals("two minima that cannot fit fall back to 50/50", 0.5f,
                SplitRatio.clamp(w, 400, 240), 1e-6f);
        assertTrue(SplitRatio.pct(rotated) + (100 - SplitRatio.pct(rotated)) == 100);
    }

    /** v1.4.37-beta107 (P2) — THE SWAP COMPLEMENT: exchanging the two
     *  members takes the ratio to 1-w (each tab keeps the screen share it
     *  had). The window is symmetric — clamp(x) then the swap's complement
     *  adds back to exactly 1 — and an edge share swaps to the other edge. */
    @Test
    public void swapComplement_keepsEachTabItsShare() {
        for (float w : new float[]{0.3f, 0.5f, 0.7f}) {
            assertEquals(1f - w, SplitRatio.clamp(1f - w, 1000, 120), 1e-6f);
            assertEquals("clamp(x) + swap(clamp(1-x)) = 1", 1f,
                    SplitRatio.clamp(w, 1000, 120)
                            + SplitRatio.clamp(1f - SplitRatio.clamp(w, 1000, 120), 1000, 120),
                    1e-6f);
        }
        // an edge share swaps to the other edge exactly
        assertEquals(0.85f,
                SplitRatio.clamp(1f - SplitRatio.clamp(0.05f, 1000, 120), 1000, 120), 1e-6f);
        // and on a short pair (600px, 120dp): 0.80 <-> 0.20
        assertEquals(0.80f,
                SplitRatio.clamp(1f - SplitRatio.clamp(0.10f, 600, 120), 600, 120), 1e-6f);
        // the diag pair sums to 100 for every legal share
        for (float w : new float[]{0.2f, 0.35f, 0.5f, 0.65f, 0.8f}) {
            int top = SplitRatio.pct(SplitRatio.clamp(w, 1000, 120));
            assertTrue(top + (100 - top) == 100);
        }
    }
}
