package com.bolt.browser.adblock;

import android.content.Context;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta31 (P5) — THE TESTER-COVERAGE GATE (the field report: "the
 * adblock engine scores 78 in adblock-tester.com"). THE FORENSIC: the
 * engine, loaded in a JVM harness over the CURRENT live lists, blocks
 * EVERY one of adblock-tester.com's own probe URLs — the field's 78 is
 * the DEVICE-side gap (a stale/missing list, a raced warm), not the
 * match engine. This rung pins the ENGINE half of the 90+ promise the
 * same way ProbeHostsGateTest pins the superadblocktest half: the REAL
 * FilterEngine.load() over the REAL default-on set (the seeded snapshots
 * — including beta31's anti-adblock leg), judged against the tester's
 * OWN probe inventory (captured live 2026-12-13 from
 * adblock-tester.com/src.cd761dad.js — the checkadblock 3.1.1 project —
 * plus the network log of the live run):
 *   - the 8 script-load probes (custom ymatuhin / AdSense / Yandex
 *     Direct / GA / Hotjar / Metrica / Sentry / Bugsnag),
 *   - the 3 first-party banner file probes (the .swf/.gif/.png under
 *     /banners/ — first-party URLs only a path rule can catch),
 *   - the cosmetic half: the ##embed[width="240"] / ##object[width="240"]
 *     flash-visibility rules the tester's own HTML (object + embed
 *     width=240) rides on.
 * The engine-side promise: over a fresh list set, EVERY check's blocking
 * half answers BLOCKED — the tester can only read the field's device
 * state from here (the list-state diag line names it in the field's own
 * reports).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class AdblockTesterGateTest {

    /** the tester's own probes: (label, url, type). */
    private static final Object[][] PROBES = {
        {"Custom", "https://ymatuhin.ru/ads/ads.js", FilterEngine.Type.SCRIPT},
        {"AdSense", "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js", FilterEngine.Type.SCRIPT},
        {"YandexDirect", "https://an.yandex.ru/system/context.js", FilterEngine.Type.SCRIPT},
        {"GoogleAnalytics", "https://www.googletagmanager.com/gtag/js?id=G-EPK7X69JWC", FilterEngine.Type.SCRIPT},
        {"Hotjar", "https://static.hotjar.com/c/hotjar-1639117.js?sv=6", FilterEngine.Type.SCRIPT},
        {"Metrica", "https://mc.yandex.ru/metrika/tag.js", FilterEngine.Type.SCRIPT},
        {"Sentry", "https://js.sentry-cdn.com/98eefed2636036c3bdb8377b11ff28fe.min.js", FilterEngine.Type.SCRIPT},
        {"Bugsnag", "https://d2wy8f7a9ursnm.cloudfront.net/v4/bugsnag.min.js", FilterEngine.Type.SCRIPT},
        {"FlashFile", "https://adblock-tester.com/banners/pr_advertising_ads_banner.swf", FilterEngine.Type.OTHER},
        {"GifFile", "https://adblock-tester.com/banners/pr_advertising_ads_banner.gif", FilterEngine.Type.IMAGE},
        {"StaticFile", "https://adblock-tester.com/banners/pr_advertising_ads_banner.png", FilterEngine.Type.IMAGE},
    };

    private static void settle(FilterEngine eng) throws InterruptedException {
        long gen = eng.generation();
        for (int i = 0; i < 150 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(60);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
    }

    @Test
    public void everyTesterProbeBlocks() throws Exception {
        Context c = org.robolectric.Robolectric.buildActivity(
                android.app.Activity.class).get().getApplicationContext();
        TestFilterSeed.seed(c);
        FilterEngine eng = FilterEngine.get();
        eng.load(c);
        settle(eng);
        assertTrue("engine ready over the seeded default set", eng.ready);
        for (Object[] p : PROBES) {
            String label = (String) p[0];
            String url = (String) p[1];
            FilterEngine.Type t = (FilterEngine.Type) p[2];
            assertTrue("the tester's own probe must block: " + label + " " + url,
                    eng.blocked(url, "adblock-tester.com", t, null));
        }
    }

    @Test
    public void flashVisibilityCosmeticsRide() throws Exception {
        Context c = org.robolectric.Robolectric.buildActivity(
                android.app.Activity.class).get().getApplicationContext();
        TestFilterSeed.seed(c);
        FilterEngine eng = FilterEngine.get();
        eng.load(c);
        settle(eng);
        String css = eng.cssFor("adblock-tester.com", null, null, true);
        assertTrue("the ##embed[width=240] flash-visibility rule rides for the host",
                css != null && css.contains("[width=\"240\"]"));
    }

    /**
     * v1.4.37-beta31 (P5) — THE ANTI-ADBLOCK LEG'S OWN PIN: the AAK list
     * rides the default set, and its generic nag-wall selectors reach
     * every host's cosmetic sheet (the "please disable your adblocker"
     * overlays are exactly the selectors this list carries).
     */
    @Test
    public void antiAdblockSelectorsRide() throws Exception {
        Context c = org.robolectric.Robolectric.buildActivity(
                android.app.Activity.class).get().getApplicationContext();
        TestFilterSeed.seed(c);
        FilterEngine eng = FilterEngine.get();
        eng.load(c);
        settle(eng);
        String css = eng.cssFor("example.edu", null, null, true);
        assertTrue("the AAK generic nag-wall selectors ride the sheet",
                css != null && css.contains(".ad-blocker-warning")
                        && css.contains("#adblock_message"));
    }
}
