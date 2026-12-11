package com.bolt.browser.ui;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta21 (P2b) — THE NET-GUARD GATE (the JS half of the probe
 * round). The engine half lives in adblock/ProbeHostsGateTest (482
 * hosts, the site's own three path shapes, the 90-percent bar). THIS
 * rung pins the wrapper that carries those verdicts to the page:
 *   - the REAL bridge (JsBridge.netAsk, built inside the REAL activity)
 *     answers "1" (block) for a known ad host under the REAL engine
 *     (both bundled lists, default prefs) — the exact call the
 *     document-start wrapper makes for every page fetch;
 *   - "0" for a clean host, "0" for non-http URLs (the wrapper passes
 *     them untouched);
 *   - NetGuard.core()'s payload carries the law-pinned shapes: the
 *     fetch wrap with the GET/HEAD body-carrier door, the
 *     TypeError('Failed to fetch') dead-host reject, the sendBeacon
 *     false answer, the WebSocket dead-port swap, and the idempotent
 *     __boltNetGuard guard (the once-per-document law).
 * The full-path law (Tab.buildWeb arms it beside MediaHook, only where
 * the Bolt bridge exists; the onPageStarted fallback) is pinned in the
 * static rung scripts/test_v1441.py.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class NetGuardGateTest {

    @Test
    public void netAsk_bridge_judges_with_the_real_engine() throws Exception {
        BrowserActivity a = Robolectric.buildActivity(
                BrowserActivity.class).setup().get();
        // the real engine over the real lists (default prefs: all seven
        // on). v1.4.37-beta22: the six big lists left the APK (the size
        // round) — seeded through the real first-run-fetch path (see
        // TestFilterSeed).
        com.bolt.browser.adblock.TestFilterSeed.seed(a);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        eng.load(a);
        // v1.4.37-beta21 (P2b) — THE ENGINE-SETTLE POLL: BrowserActivity's
        // onCreate fires warmAsync, and the beta20 crash-proof law flips
        // ready=false at the TOP of every load — a background warm that
        // overlaps the assertions makes netAsk honestly answer "0" (the
        // brief-allow-window law, the DESIGNED behavior). The suite shares
        // one sandbox, so another class's activity can start a warm at ANY
        // moment — including after a settle wait completes. The block
        // assertions therefore RETRY through the window (up to 15 s): a
        // stable engine answers "1"; only a real regression reads "0"
        // forever.
        long deadline = System.currentTimeMillis() + 15_000L;
        String ad = "0";
        while (!"1".equals(ad) && System.currentTimeMillis() < deadline) {
            settleEngine(eng);
            ad = a.new JsBridge().netAsk(
                    "https://aax.amazon-adsystem.com/e/mms/getad?cb=1",
                    "superadblocktest.com");
        }
        assertTrue("engine has rules", eng.ruleCount() > 100_000);
        assertEquals("a known ad host answers 1 (block)", "1", ad);

        BrowserActivity.JsBridge b = a.new JsBridge();
        assertEquals("a tracker host answers 1 (block)",
                "1", b.netAsk("https://www.google-analytics.com/analytics.js",
                        "superadblocktest.com"));
        // a clean host — "0" (pass through, the network layer's own
        // allow would also answer nothing)
        assertEquals("a clean third-party host answers 0",
                "0", b.netAsk("https://example.org/", "superadblocktest.com"));
        // non-http and empty shapes — "0", never a crash
        assertEquals("about: answers 0",
                "0", b.netAsk("about:blank", "example.com"));
        assertEquals("null url answers 0", "0", b.netAsk(null, "example.com"));
        assertEquals("empty page host answers 0",
                "0", b.netAsk("https://aax.amazon-adsystem.com/", ""));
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

    @Test
    public void netGuard_payload_carries_the_dead_host_shapes() {
        String js = com.bolt.browser.adblock.NetGuard.core();
        // the once-per-document guard
        assertTrue("the __boltNetGuard guard is installed first",
                js.contains("if(window.__boltNetGuard)return;window.__boltNetGuard=1;"));
        // the bridge ask (never throws; missing bridge = allow)
        assertTrue("the ask consults Bolt.netAsk and never throws",
                js.contains("b.netAsk") && js.contains("catch(e){return '0'}"));
        // fetch: GET/HEAD only (the body-carrier law) then the reject
        assertTrue("the fetch wrap honors the GET/HEAD body-carrier law",
                js.contains("m==='GET'||m==='HEAD'"));
        assertTrue("a blocked fetch rejects with TypeError Failed to fetch",
                js.contains("Promise.reject(new TypeError('Failed to fetch'))"));
        // sendBeacon: false is the cancel signal
        assertTrue("sendBeacon answers false for blocked hosts",
                js.contains("navigator.sendBeacon") && js.contains("return false;"));
        // WebSocket: the blocked host never gets a handshake — the
        // dead-port swap (localhost:1, an instant refusal)
        assertTrue("WebSocket to a blocked host swaps to the dead port",
                js.contains("class extends OWS") && js.contains("ws://localhost:1/bolt"));
        // the ws/wss scheme swap so ||host^ rules judge it
        assertTrue("ws/wss urls are judged as http/https",
                js.contains("'http://'+u.slice(5)") && js.contains("'https://'+u.slice(6)"));
        // never installs twice; the whole payload is one guarded try
        assertTrue("the whole install is one guarded try",
                js.startsWith("(function(){try{"));
    }
}
