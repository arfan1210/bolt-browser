package com.bolt.browser.ui;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

/**
 * v1.4.37-beta21 (P2b) — THE NET-GUARD GATE (the JS half of the probe
 * round).
 * v1.4.37-beta23 (P1) — THE RETIREMENT EDITION (the field corpse:
 * "since beta22 zai web chat does not load and shows unavailable in
 * bolt; it works fine in Via in the same account" + the maintainer's
 * verdict on the score the wrapper produced: "bypassing the test for a
 * high score is meaningless for me"). The page-side wrapper that
 * patched window.fetch / navigator.sendBeacon / window.WebSocket on
 * EVERY page is RETIRED: a hypersensitive SPA's own wrappers (z.ai's
 * session-refresh gate, its global error handler) and its anti-bot
 * verification stack read three core web APIs replaced by non-native
 * functions as TAMPERING — exactly what a stock browser (Via) never
 * shows; and the 90%+ probe score rode the wrapper's JS-level
 * rejections, the probe-methodology bypass the class existed to build.
 * THIS rung now pins the RETIREMENT:
 *   - the net-guard class is GONE from the build (a payload can never
 *     silently come back);
 *   - the ENGINE's verdict channel (JsBridge.netAsk — the same
 *     judgment the network layer calls) STAYS: it answers "1" for a
 *     known ad host and "0" for a clean one under the REAL engine over
 *     the REAL essential-trio lists (beta23's honest defaults) — the
 *     bridge is a diagnostic channel, nothing patches the page with it.
 * The static half (no NetGuard.arm/injectFallback call sites anywhere
 * in the tree) rides scripts/test_v1443.py.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class NetGuardGateTest {

    @Test
    public void the_net_guard_class_is_retired() {
        try {
            Class.forName("com.bolt.browser.adblock.NetGuard");
            fail("NetGuard must be GONE (beta23): a page-side web-API "
                    + "wrapper is the z.ai tamper corpse and the probe "
                    + "bypass the maintainer retired");
        } catch (ClassNotFoundException expected) {
            // the retirement itself — the ONLY passing shape
        }
    }

    @Test
    public void netAsk_bridge_judges_with_the_real_engine() throws Exception {
        BrowserActivity a = Robolectric.buildActivity(
                BrowserActivity.class).setup().get();
        // the real engine over the real lists (beta23's essential trio:
        // easylist + easyprivacy + peterlowe — the honest defaults; the
        // four DNS-grade legs are opt-ins now)
        com.bolt.browser.adblock.TestFilterSeed.seed(a);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        eng.load(a);
        settleEngine(eng);
        // the poll-tolerant window (the beta20 law): onCreate fires a
        // warm and another class's activity can re-warm at any moment —
        // the assertions retry through the window, a real regression
        // (an engine that blocks nothing) never passes it
        long deadline = System.currentTimeMillis() + 15_000L;
        String ad = "";
        while (System.currentTimeMillis() < deadline) {
            BrowserActivity.JsBridge b = a.new JsBridge();
            ad = b.netAsk("https://securepubads.g.doubleclick.net/tag/js/gpt.js",
                    "example.org");
            if (!ad.isEmpty() && eng.ready && eng.ruleCount() > 50_000) break;
            Thread.sleep(200);
        }
        assertTrue("engine has rules", eng.ruleCount() > 50_000);
        assertEquals("a known ad host answers 1 (block)", "1", ad);

        BrowserActivity.JsBridge b = a.new JsBridge();
        assertEquals("a clean third-party host answers 0",
                "0", b.netAsk("https://example.org/", "superadblocktest.com"));
        assertEquals("about: answers 0",
                "0", b.netAsk("about:blank", "example.org"));
        assertEquals("a null url answers 0", "0", b.netAsk(null, "example.org"));
        assertEquals("an empty page host answers 0",
                "0", b.netAsk("https://example.org/", ""));
    }

    /** wait for the engine generation to settle (ready AND unchanged
     *  across a beat) — see the poll note above. */
    private static void settleEngine(
            com.bolt.browser.adblock.FilterEngine eng) throws InterruptedException {
        long gen = eng.generation();
        for (int i = 0; i < 100 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(60);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
    }
}
