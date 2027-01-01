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
 * v1.4.37-beta26 (P1) — THE NEGATIVE-SPACE BAR joins (the third test
 * below): the all-thirteen catalog seed + the everyday-web pipe law,
 * the beta25 web-killer corpse's forever-gate.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TunnelBlockGateTest {

    /**
     * v1.4.37-beta118 hardening (the CI run-2 corpse, 53174193419): this
     * gate measures ITS OWN parse. FilterEngine.load() skips a re-parse
     * when the seeded list files' fingerprint is unchanged — the skip
     * does not look at the preset — so in the shared JVM another gate's
     * build (a different tier, or a fraction of the set) could be handed
     * to this gate's own load() unchanged; the popup bar then read 0/9
     * over a 117,137-rule build. Clearing the parse memory first makes
     * every load here a FULL parse of this gate's seeded set. No assertion
     * changes.
     */
    private static void forceOwnFullParse() throws Exception {
        java.lang.reflect.Field f = com.bolt.browser.adblock.FilterEngine.class
                .getDeclaredField("lastParsedFp");
        f.setAccessible(true);
        f.set(null, "");
    }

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
        forceOwnFullParse();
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

    /**
     * v1.4.37-beta26 (P1) — THE NEGATIVE-SPACE BAR (the web-killer
     * corpse's forever-gate). THE CORPSE (the beta25 field report: "the
     * new adblock now stops any search result from loading"): the user
     * ran EVERY catalog list enabled ("all the filters"); uBO's live
     * privacy list carried "*$strict3p,ipaddress=0.0.0.0,domain=~local-
     * host|~127.0.0.1|…" (the 0-0-0-0-day localhost protection — block
     * third-party requests RESOLVING to 0.0.0.0, except on localhost
     * pages); Bolt's parser ignored the two unknown options and kept the
     * bare "*" pattern — a catch-all .* regex with a deny-only domain
     * list — and the engine BLOCKED EVERY REQUEST on every non-localhost
     * page. The tunnel refused every CONNECT the moment the engine
     * finished parsing (the first seconds were fail-open; everything
     * after died with offline fail code=-1 — google.com, github.com,
     * facebook.com, superadblocktest.com itself, the works). THE BAR:
     * over the ALL-THIRTEEN set (defaults + every catalog list — the
     * field's maximum state, seeded by TestFilterSeed.seedCatalog), with
     * a real page host foregrounded AND with none, the everyday web must
     * NEVER get a host-root refusal: the search engines, the socials,
     * the code hosts, the test site itself. The positive bars above
     * guard the blocking strength; THIS one guards the web.
     */
    @Test
    public void the_everyday_web_never_tunnel_dies() throws Exception {
        Context cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.adblock.TestFilterSeed.seed(cx);
        com.bolt.browser.adblock.TestFilterSeed.seedOptIns(cx);
        com.bolt.browser.adblock.TestFilterSeed.seedCatalog(cx);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        forceOwnFullParse();
        eng.load(cx);
        long gen = eng.generation();
        for (int i = 0; i < 100 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(60);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
        assertTrue("the engine is ready over the all-thirteen set", eng.ready);
        Prefs p = Prefs.get(cx);

        String[] EVERYDAY = {
                "google.com", "www.google.com", "superadblocktest.com",
                "facebook.com", "github.com", "githubusercontent.com",
                "googleapis.com", "z.ai", "chat.z.ai", "youtube.com",
                "wikipedia.org", "thedailystar.net", "prothomalo.com",
                "yahoo.com", "bing.com", "duckduckgo.com", "x.com",
                "example.org", "www.wikipedia.org", "cdn.jsdelivr.net",
        };
        String[] FGS = { "superadblocktest.com", "facebook.com",
                "github.com", "www.google.com", "z.ai", null, "" };
        StringBuilder dead = new StringBuilder();
        for (String host : EVERYDAY) {
            for (String fg : FGS) {
                if (TunnelBlock.refuseFor(cx, p, eng, host, fg)) {
                    dead.append(host).append('/').append(fg).append(' ');
                }
            }
        }
        assertTrue("the everyday web NEVER dies at the tunnel over the "
                        + "all-thirteen field set (refused: " + dead + ")",
                dead.length() == 0);
    }

    /**
     * v1.4.37-beta27 (P4) — THE POPUP-LAW BARS (the Daily-Star popup-ads
     * round: "still it could not block pop up ads in the daily star
     * website"). THE CORPSE: the parser skipRule'd every $popup option
     * wholesale — uBO's own popup-blocker family (a thousand+ rules in
     * EasyList) never parsed, so an ad popup's only defense was the
     * OAuth-vs-ordinary classification that SHOWED the same-base shape
     * and prompted for the rest. THE LAW: $popup rules live in their own
     * bucket consulted ONLY by popupBlocked() — a popup whose target URL
     * matches dies BEFORE it opens (scoped by the OPENER host). Bars:
     * (a) the popup-network hosts in the probe corpus (popads.net,
     * popcash.net, propellerads.com, …) BLOCK at the popup gate from
     * the daily-star opener; (b) the everyday web NEVER popup-blocks
     * (google.com, the news sites themselves); (c) the popup rules stay
     * OFF the network path — a $popup-only host still pipes at the
     * tunnel (the net buckets never see it).
     */
    /**
     * v1.4.37-beta117 (run-5) — THE NAMED-CORPSE DUMP (the round's own
     * diagnostics-first law: every fix ships with the diagnostics that
     * PROVE it worked or NAME the next corpse): if the popup gate ever
     * fails again, the failure line itself carries the engine state that
     * decides between the competing causes — a parse-lane death (the
     * named-lane law now aborts the publish: fp NOT recorded, the old
     * build serving), the crash floor (ruleCount = the Peter-Lowe-only
     * count, fp empty), or the unchanged-skip inheriting a crippled
     * build (fp RECORDED and equal, ruleCount over the full set). The
     * file lengths name the truncated-file class outright.
     */
    private static String engineState(com.bolt.browser.adblock.FilterEngine eng,
            Context cx) {
        try {
            StringBuilder sb = new StringBuilder();
            java.lang.reflect.Field f;
            f = com.bolt.browser.adblock.FilterEngine.class.getDeclaredField("ruleCount");
            f.setAccessible(true);
            sb.append("rules=").append(f.getInt(eng));
            f = com.bolt.browser.adblock.FilterEngine.class.getDeclaredField("sPreset");
            f.setAccessible(true);
            sb.append(" sPreset=").append(f.get(null));
            sb.append(" gen=").append(eng.generation());
            sb.append(" ready=").append(eng.ready);
            f = com.bolt.browser.adblock.FilterEngine.class.getDeclaredField("parseInFlight");
            f.setAccessible(true);
            sb.append(" inFlight=").append(f.get(null));
            f = com.bolt.browser.adblock.FilterEngine.class.getDeclaredField("lastParsedFp");
            f.setAccessible(true);
            Object fp = f.get(null);
            sb.append(" fpRecorded=").append(fp != null && !fp.toString().isEmpty());
            try {
                sb.append(" preset=").append(Prefs.get(cx).filterPreset());
            } catch (Throwable ignored) {}
            try {
                java.io.File dir = Prefs.get(cx).filtersDir();
                java.io.File[] fs = dir == null ? null : dir.listFiles();
                if (fs != null) {
                    sb.append(" files[");
                    for (java.io.File x : fs) sb.append(x.getName()).append('=')
                            .append(x.length()).append(' ');
                    sb.append(']');
                }
            } catch (Throwable ignored) {}
            return sb.toString();
        } catch (Throwable t) {
            return "state-dump-failed:" + t.getClass().getSimpleName();
        }
    }

    @Test
    public void popup_laws_block_ad_popups_only() throws Exception {
        Context cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.adblock.TestFilterSeed.seed(cx);
        com.bolt.browser.adblock.TestFilterSeed.seedOptIns(cx);
        com.bolt.browser.adblock.TestFilterSeed.seedCatalog(cx);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        forceOwnFullParse();
        eng.load(cx);
        long gen = eng.generation();
        for (int i = 0; i < 100 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(60);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
        assertTrue("the engine is ready over the all-thirteen set", eng.ready);

        // (a) the popup networks die at the popup gate
        // v1.4.37-beta115 (zai-B hardening): the run-2 CI false RED
        // (53062121274 — got 0/9 with ready=true) is the under-load engine
        // state: the ready flag is global while this test's freshly-seeded
        // popup bucket settles behind the suite's heavier IO on a slow
        // runner (the beta115 round's storage laws tripled the
        // CacheBudgetTest fixtures directly above this class in the run
        // order). A BOUNDED probe-wait for the popup gate itself (the same
        // never-weaken doctrine as the ready-poll above — the assertion is
        // unchanged; only the wait is honest about engine settling).
        String[] POPUPNET = {
                "popads.net", "popcash.net", "popmyads.com",
                "clickadu.com", "exoclick.com", "juicyads.com",
                "propellerads.com", "propellerclick.com", "onclickads.net",
        };
        int blocked = 0;
        // v1.4.37-beta117 hardening (zai-2, the CI run-3 corpse): the popup
        // rules land through the ANCHORED first-run window (the beta117
        // P1.2 law: the settle reload fires 8 s after a run's first request)
        // — the old 6 s gate raced it on the CI's slower box under the full
        // 320-test load (got 0/9 there, 9/9 at rest). The poll widens to
        // 20 s WALL; the assertions are unchanged (nothing weakened — the
        // same doctrine as the thrice-hardened QuickSettings poll).
        long gateDeadline = System.currentTimeMillis() + 20000L;
        do {
            blocked = 0;
            for (String host : POPUPNET) {
                if (eng.popupBlocked("https://" + host + "/ad.html",
                        "thedailystar.net", null)) blocked++;
            }
            if (blocked >= POPUPNET.length - 2) break;
            Thread.sleep(120);
        } while (System.currentTimeMillis() < gateDeadline);
        assertTrue("the popup-network family blocks at the popup gate (got "
                        + blocked + "/" + POPUPNET.length + " — the $popup "
                        + "rules must parse and fire; engine state: "
                        + engineState(eng, cx) + ")",
                blocked >= POPUPNET.length - 2);

        // (b) the everyday web NEVER popup-blocks
        String[] EVERYDAY = {
                "google.com", "www.google.com", "github.com", "facebook.com",
                "z.ai", "superadblocktest.com", "tbsnews.net",
                "www.thedailystar.net", "example.org", "www.wikipedia.org",
        };
        for (String host : EVERYDAY) {
            assertFalse("the everyday web never dies at the popup gate ("
                    + host + ")", eng.popupBlocked("https://" + host + "/",
                    "thedailystar.net", null));
        }

        // (c) THE SEPARATION WITNESS: getgx.net carries ONLY a $popup rule
        // in the fixtures (no net rule anywhere) — the popup gate BLOCKS
        // it while the NET path PIPES it: a $popup rule never fires on a
        // request scan; the window dies, the page never does.
        assertTrue("the separation witness popup-blocks (getgx.net's $popup "
                + "rule fires at the popup gate)",
                eng.popupBlocked("https://getgx.net/offer",
                        "thedailystar.net", null));
        assertFalse("a $popup rule never fires on the NET path (getgx.net "
                + "carries no net rule — the request must pipe)",
                eng.blocked("https://getgx.net/script.js", "example.org",
                        com.bolt.browser.adblock.FilterEngine.Type.OTHER,
                        null));
    }
}
