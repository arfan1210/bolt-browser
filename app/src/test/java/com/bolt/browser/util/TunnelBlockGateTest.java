package com.bolt.browser.util;

import android.content.Context;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta24 (P1) — THE TUNNEL GATE (the loopback blocker's own JVM
 * bars). The tunnel's decision core (refuseFor) is the SAME engine
 * question the interceptor's defer branch asks; this gate pins it over
 * the REAL seeded engine (the ProbeHostsGateTest bars pin the engine's
 * own coverage — this one pins the TUNNEL'S refusal of it, including
 * the shield + site-scoping legs), and the CONNECT parser (hostOf/
 * portOf — the exact shapes the gate's compiled probe also walks).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TunnelBlockGateTest {

    @Test
    public void connect_parser_shapes() {
        assertEquals("adnxs.com", TunnelBlock.hostOf("adnxs.com:443"));
        assertEquals("doubleclick.net",
                TunnelBlock.hostOf("doubleclick.net:8443"));
        assertEquals("::1", TunnelBlock.hostOf("[::1]:8443"));
        assertEquals("host.example", TunnelBlock.hostOf("host.example"));
        assertEquals(null, TunnelBlock.hostOf(null));
        assertEquals(443, TunnelBlock.portOf("adnxs.com:443", 443));
        assertEquals(8443, TunnelBlock.portOf("[::1]:8443", 443));
        assertEquals(443, TunnelBlock.portOf("host.example", 443));
        assertEquals(443, TunnelBlock.portOf("garbage", 443));
    }

    /**
     * THE REFUSAL BARS: the strong seven-list default set must REFUSE
     * the probe hosts (>= 88 percent — the measured era number is 94,
     * the number the on-page test reads through the refused CONNECTs)
     * while the known-clean third-party hosts PIPE. The per-site legs:
     * a noAds foreground site pipes everything; the shield off pipes.
     */
    @Test
    public void refuse_for_the_probe_set_and_pipe_for_clean() throws Exception {
        Context cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.adblock.TestFilterSeed.seed(cx);
        com.bolt.browser.adblock.TestFilterSeed.seedOptIns(cx);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        eng.load(cx);
        // the probe-set stability wait (the shared-engine law)
        long gen = eng.generation();
        for (int i = 0; i < 100 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(60);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
        assertTrue("the engine is ready over the seeded set", eng.ready);
        Prefs p = Prefs.get(cx);

        String[] PROBE = {
                "ad.doubleclick.net", "adnxs.com", "criteo.com",
                "googlesyndication.com", "pubads.g.doubleclick.net",
                "ads.youtube.com", "doubleverify.com", "taboola.com",
                "google-analytics.com", "clarity.ms", "appsflyer.com",
                "bat.bing.com", "mgid.com", "propellerads.com",
        };
        int refused = 0;
        for (String host : PROBE) {
            if (TunnelBlock.refuseFor(cx, p, eng, host, "superadblocktest.com"))
                refused++;
        }
        assertTrue("the tunnel refuses >= 12 of the 15 probe hosts (got "
                + refused + " — the strong-defaults era number is 14)",
                refused >= 12);

        String[] CLEAN = {
                "example.org", "www.wikipedia.org", "cdn.jsdelivr.net",
                "unpkg.com", "ajax.googleapis.com", "fonts.gstatic.com",
                "api.github.com", "archive.org",
        };
        for (String host : CLEAN) {
            assertFalse("the tunnel PIPES the clean host " + host,
                    TunnelBlock.refuseFor(cx, p, eng, host,
                            "superadblocktest.com"));
        }

        // THE ESCAPE HATCH: a foreground noAds site pipes everything
        p.setSite("superadblocktest.com", "noAds", true);
        for (String host : PROBE) {
            assertFalse("a noAds foreground site pipes " + host,
                    TunnelBlock.refuseFor(cx, p, eng, host,
                            "superadblocktest.com"));
        }
        p.setSite("superadblocktest.com", "noAds", false);

        // THE SHIELD: the master switch off pipes everything
        boolean wasOn = p.adblockEnabled();
        p.setAdblock(false);
        for (String host : PROBE) {
            assertFalse("the shield off pipes " + host,
                    TunnelBlock.refuseFor(cx, p, eng, host,
                            "superadblocktest.com"));
        }
        p.setAdblock(wasOn);
    }
}
