package com.bolt.browser.adblock;

import android.content.Context;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta21 (P2) — THE PROBE-TRUTH GATE (the "90+ percent without
 * the DNS" law, made a forever-gate). The third straight round the field
 * read a low score while a JVM-harness read the engine high: a gate that
 * only reads the ENGINE was never going to catch the real corpse (the
 * bare-fetch-resolves-at-headers mechanism the beta21 net-guard fixes —
 * NetGuard.java's class doc). This rung pins the ENGINE half of the
 * promise: the REAL FilterEngine.load() over the REAL default-on list
 * set (the beta21 bundled snapshots — v1.4.37-beta22: downloaded
 * built-ins seeded through the real first-run-fetch path + the
 * bundled Peter Lowe floor), judged against superadblocktest.com's actual
 * live probe script (482 hosts, extracted 2026-12-11 from
 * superadblocktest.com/adblock.js?v=20260810-direct-run-1), every host
 * probed on ALL THREE of the site's own three path shapes ("/",
 * "/favicon.ico", "/robots.txt" with the adblock_test query) — a row
 * reads blocked only when EVERY path fails, so the gate demands ALL
 * THREE blocked for the host to count. THE BAR: >= 90 percent of the
 * 482 hosts fully blocked (with ONLY the two bundled lists — no
 * download needed; the catalog lists only add coverage). The net-guard
 * wrapper (fetch/sendBeacon/WebSocket) turns every one of these
 * verdicts into a dead-host reject — see NetGuardGateTest for that half.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ProbeHostsGateTest {

    private static final String[] PROBE_HOSTS = {
        // Ads
        "a.teads.tv", "aan.amazon.com", "aax.amazon-adsystem.com", "acdn.adnxs.com",
        "ad.doubleclick.net", "ad.gt", "adc3-launch.adcolony.com", "adclick.g.doubleclick.net",
        "adfox.yandex.ru", "adfstat.yandex.ru", "adnxs.com", "adroll.com",
        "ads.microsoft.com", "ads.pubmatic.com", "ads.stickyadstv.com", "ads.yahoo.com",
        "ads.youtube.com", "ads30.adcolony.com", "adserver.unityads.unity3d.com", "adservetx.media.net",
        "adservice.google.com", "adsrvr.org", "adtago.s3.amazonaws.com", "adtech.yahooinc.com",
        "advertising-api-eu.amazon.com", "advertising.yahoo.com", "advertising.yandex.ru", "advice-ads.s3.amazonaws.com",
        "afs.googlesyndication.com", "amazon-adsystem.com", "analytics.query.yahoo.com", "analytics.yahoo.com",
        "analyticsengine.s3.amazonaws.com", "apex.go.sonobi.com", "api.fyber.com", "api.taboola.com",
        "api.vungle.com", "applovin.com", "appmetrica.yandex.ru", "as.casalemedia.com",
        "auction.unityads.unity3d.com", "bat.bing.com", "bidder.criteo.com", "bingads.microsoft.com",
        "c.amazon-adsystem.com", "c.bing.com", "c.gumgum.com", "casalemedia.com",
        "cdn.doubleverify.com", "cdn.indexexchange.com", "cdn.kargo.com", "cdn.mgid.com",
        "cdn.taboola.com", "cdn.teads.tv", "cm.g.doubleclick.net", "config.unityads.unity3d.com",
        "contextual.media.net", "contextweb.com", "criteo.com", "d.adroll.com",
        "d.applovin.com", "dis.criteo.com", "doubleverify.com", "eb2.3lift.com",
        "events3alt.adcolony.com", "extmaps-api.yandex.net", "fastlane.rubiconproject.com", "fls-na.amazon.com",
        "fw.adsafeprotected.com", "gemini.yahoo.com", "geo.yahoo.com", "googleads.g.doubleclick.net",
        "googleads4.g.doubleclick.net", "googleadservices.com", "googletagservices.com", "gum.criteo.com",
        "hbopenbid.pubmatic.com", "htlb.casalemedia.com", "htlbid.com", "ib.adnxs.com",
        "image6.pubmatic.com", "images.taboola.com", "indexexchange.com", "init.supersonicads.com",
        "inmobi.com", "insightexpressai.com", "insights.adsrvr.org", "ir-na.amazon-adsystem.com",
        "ironsource.mobi", "liftoff.io", "live.chartboost.com", "log.fc.yahoo.com",
        "log.outbrain.com", "m.doubleclick.net", "match.adsrvr.org", "mc.yandex.ru",
        "media.net", "mediavisor.doubleclick.net", "metrika.yandex.ru", "mgid.com",
        "ms.applovin.com", "nr.taboola.com", "oas.openx.net", "odb.outbrain.com",
        "offerwall.yandex.net", "onclickads.net", "openx.net", "optimized-by.rubiconproject.com",
        "outcome-ssp.supersonicads.com", "pagead.l.doubleclick.net", "pagead2.googleadservices.com", "pagead2.googlesyndication.com",
        "pangleglobal.com", "partnerads.ysm.yahoo.com", "pixel.adsafeprotected.com", "pixel.rubiconproject.com",
        "prebid.adnxs.com", "propellerads.com", "propellerclick.com", "pubads.g.doubleclick.net",
        "pubmatic.com", "rcm-na.amazon-adsystem.com", "redirector.googlevideo.com", "rt.applovin.com",
        "rtb.openx.net", "rubiconproject.com", "s.adroll.com", "s.youtube.com",
        "search.spotxchange.com", "secure.adnxs.com", "securepubads.g.doubleclick.net", "servicer.mgid.com",
        "sharethrough.com", "simage2.pubmatic.com", "sin3-ib.adnxs.com", "smartyads.com",
        "spotxchange.com", "sslwidget.criteo.com", "stackadapt.com", "static.adsafeprotected.com",
        "static.criteo.net", "static.doubleclick.net", "static.media.net", "stats.g.doubleclick.net",
        "stickyadstv.com", "sync.kargo.com", "tlx.3lift.com", "tpc.googlesyndication.com",
        "tps.doubleverify.com", "trc.taboola.com", "u.openx.net", "udc.yahoo.com",
        "udcm.yahoo.com", "unityads.unity3d.com", "us-ads.openx.net", "vungle.com",
        "wd.adcolony.com", "webview.unityads.unity3d.com", "widgets.outbrain.com", "ws-na.amazon-adsystem.com",
        // Analytics
        "adm.hotjar.com", "analytics.adobe.io", "analytics.google.com", "api-js.mixpanel.com",
        "api.amplitude.com", "api.luckyorange.com", "api.mixpanel.com", "api.mouseflow.com",
        "api.segment.io", "api2.amplitude.com", "app.posthog.com", "b.scorecardresearch.com",
        "c.clarity.ms", "careers.hotjar.com", "cdn-test.mouseflow.com", "cdn.heapanalytics.com",
        "cdn.luckyorange.com", "cdn.mouseflow.com", "cdn.rudderlabs.com", "cdn.segment.com",
        "clarity.ms", "claritybt.freshmarketer.com", "click.googleanalytics.com", "cloudflareinsights.com",
        "cs.luckyorange.net", "decide.mixpanel.com", "edge.fullstory.com", "eu.posthog.com",
        "events.hotjar.io", "events.segment.io", "fwtracks.freshmarketer.com", "google-analytics.com",
        "googletagmanager.com", "gtm.mouseflow.com", "identify.hotjar.com", "in.hotjar.com",
        "insights.hotjar.com", "metrics.adobe.com", "o2.mouseflow.com", "omtrdc.net",
        "pixel.quantserve.com", "quantcast.com", "quantserve.com", "realtime.luckyorange.com",
        "region1.google-analytics.com", "rs.fullstory.com", "rudderstack.com", "s.clarity.ms",
        "sb.scorecardresearch.com", "script.hotjar.com", "settings.luckyorange.net", "snowplowanalytics.com",
        "ssl.google-analytics.com", "static.cloudflareinsights.com", "static.hotjar.com", "stats.wp.com",
        "surveys.hotjar.com", "tagmanager.google.com", "tools.mouseflow.com", "tracker.snowplowanalytics.com",
        "upload.luckyorange.net", "us.i.posthog.com", "vars.hotjar.com", "w1.luckyorange.com",
        "www.google-analytics.com", "www.google-analytics.com/g/collect", "www.googletagmanager.com",
        // Tracking & Fingerprinting
        "ad.crwdcntrl.net", "adjust.com", "api.rlcdn.com", "api2.branch.io",
        "app.adjust.com", "app.appsflyer.com", "appsflyer.com", "bcp.crwdcntrl.net",
        "bidswitch.net", "bluekai.com", "bnc.lt", "cdn.permutive.com",
        "cdn.siftscience.com", "control.kochava.com", "crwdcntrl.net", "fingerprintjs.com",
        "fpjs.io", "id5-sync.com", "idsync.rlcdn.com", "kochava.com",
        "onetag-sys.com", "pippio.com", "pixel.mathtag.com", "prod.uidapi.com",
        "sdk-api-v1.singular.net", "siftscience.com", "sync-tm.everesttech.net", "sync.crwdcntrl.net",
        "sync.mathtag.com", "tags.bluekai.com", "tags.crwdcntrl.net", "wzrkt.com",
        // Error Trackers
        "api.bugsnag.com", "app.bugsnag.com", "app.getsentry.com", "bam-cell.nr-data.net",
        "bam.nr-data.net", "browser-intake-datadoghq.com", "browser.sentry-cdn.com", "cdn.lr-ingest.com",
        "ingest.sentry.io", "js-agent.newrelic.com", "notify.bugsnag.com", "o0.ingest.sentry.io",
        "r.lr-ingest.com", "rum.browser-intake-datadoghq.com", "sessions.bugsnag.com",
        // Advanced / Risky Host Checks
        "clickadu.com", "coinimp.com", "exoclick.com", "juicyads.com",
        "mineralt.io", "minero.cc", "monerominer.rocks", "popads.net",
        "popcash.net", "popmyads.com", "statdynamic.com", "trafficjunky.net",
        "webminepool.com", "www.coinimp.com",
        // Social Trackers
        "ad.mail.ru", "ads-api.tiktok.com", "ads-api.twitter.com", "ads-api.x.com",
        "ads-sg.tiktok.com", "ads.linkedin.com", "ads.pinterest.com", "ads.snapchat.com",
        "ads.tiktok.com", "ads.vk.com", "ads.x.com", "an.facebook.com",
        "analytics-sg.tiktok.com", "analytics.pinterest.com", "analytics.pointdrive.linkedin.com", "analytics.tiktok.com",
        "analytics.twitter.com", "analytics.x.com", "business-api.tiktok.com", "connect.facebook.net",
        "ct.pinterest.com", "d.reddit.com", "dc.ads.linkedin.com", "events.reddit.com",
        "events.redditmedia.com", "graph.facebook.com", "graph.instagram.com", "i.instagram.com",
        "log.byteoversea.com", "log.pinterest.com", "mcs-va.tiktokv.com", "mon.byteoversea.com",
        "mon.tiktokv.com", "pixel.facebook.com", "pixel.quora.com", "pixel.redditmedia.com",
        "px.ads.linkedin.com", "px.srvcs.tumblr.com", "qevents.quora.com", "sc-analytics.appspot.com",
        "sc-static.net", "snap.licdn.com", "static.ads-twitter.com", "top-fwz1.mail.ru",
        "tr.facebook.com", "tr.snapchat.com", "trk.pinterest.com", "vk.com/rtrg",
        "widgets.pinterest.com",
        // OEM Vendors
        "a.lenovo.com", "ad.lgappstv.com", "adlog.vivo.com", "ads-api.vivo.com",
        "ads.huawei.com", "ads.roku.com", "ads.vizio.com", "adsfs.oppomobile.com",
        "advertising.apple.com", "adx.ads.oppomobile.com", "amoeba.web.roku.com", "analytics-api.samsunghealthcn.com",
        "api-adservices.apple.com", "api.ad.xiaomi.com", "bdapi-ads.realmemobile.com", "bdapi-in-ads.realmemobile.com",
        "books-analytics-events.apple.com", "browser.events.data.msn.com", "ck.ads.oppomobile.com", "click.oneplus.cn",
        "config.samsungads.com", "data.ads.oppomobile.com", "data.mistat.india.xiaomi.com", "data.mistat.rus.xiaomi.com",
        "data.mistat.xiaomi.com", "device-metrics-us-2.amazon.com", "device-metrics-us.amazon.com", "firebase-settings.crashlytics.com",
        "globalapi.ad.xiaomi.com", "grs.hicloud.com", "iadsdk.apple.com", "info.lgsmartad.com",
        "iot-eu-logser.realme.com", "iot-logser.realme.com", "logbak.hicloud.com", "logs.roku.com",
        "logservice.hicloud.com", "logservice1.hicloud.com", "mads-eu.amazon.com", "metrics.apple.com",
        "metrics.data.hicloud.com", "metrics.icloud.com", "metrics.mzstatic.com", "metrics2.data.hicloud.com",
        "ngfts.lge.com", "nmetrics.samsung.com", "notes-analytics-events.apple.com", "open.oneplus.net",
        "samsung-com.112.2o7.net", "samsungads.com", "sdkconfig.ad.intl.xiaomi.com", "sdkconfig.ad.xiaomi.com",
        "settings-win.data.microsoft.com", "smartclip.com", "smartclip.net", "smetrics.samsung.com",
        "telemetry.microsoft.com", "tr.iadsdk.apple.com", "tracking.miui.com", "tracking.rus.miui.com",
        "tvinteractive.tv", "tvpixel.com", "us.ibs.lgappstv.com", "us.info.lgsmartad.com",
        "vortex-win.data.microsoft.com", "vortex.data.microsoft.com", "watson.telemetry.microsoft.com", "xp.apple.com",
        "yumenetworks.com",
        // Consent Management
        "app.usercentrics.eu", "cdn.cookielaw.org", "cdn.privacy-mgmt.com", "cmp.inmobi.com",
        "cmp.osano.com", "cmp.usercentrics.eu", "consent.cookiebot.com", "consent.trustarc.com",
        "consentcdn.cookiebot.com", "cookiebot.com", "fundingchoicesmessages.google.com", "geolocation.onetrust.com",
        "privacyportal.onetrust.com", "sdk.privacy-center.org", "sourcepoint.mgr.consensu.org",
        // Affiliate Networks
        "ad.linksynergy.com", "api.partnerstack.com", "api.viglink.com", "cdn.viglink.com",
        "click.linksynergy.com", "d.impactradius-event.com", "go.redirectingat.com", "go.skimresources.com",
        "partnerstack.com", "prf.hn", "redirect.viglink.com", "redirector.skimresources.com",
        "refersion.com", "s.skimresources.com", "shareasale.com", "t.pepperjamnetwork.com",
        "t.skimresources.com", "track.linksynergy.com", "www.anrdoezrs.net", "www.awin1.com",
        "www.dpbolvw.net", "www.tkqlhce.com", "zenaps.com",
        // A/B Testing
        "api.optimizely.com", "cdn.dynamicyield.com", "cdn.optimizely.com", "clientstream.launchdarkly.com",
        "events.launchdarkly.com", "logx.optimizely.com", "st.dynamicyield.com",
        // Email Tracking & Live Chat
        "a.klaviyo.com", "api.onesignal.com", "cdn.onesignal.com", "click.mailchimp.com",
        "customer.io", "js.driftt.com", "list-manage.com", "munchkin.marketo.net",
        "sdk.iad-01.braze.com", "static.klaviyo.com", "track.customer.io", "track.customer.io/events",
        "track.hubspot.com", "widget.intercom.io",
        // Video Ads
        "2975c.v.fwmrm.net", "ads.tremorhub.com", "bea4.v.fwmrm.net", "capi.connatix.com",
        "cd.connatix.com", "dai.google.com", "g.jwpsrv.com", "googleads.g.doubleclick.net/pagead/ads",
        "metrics.brightcove.com", "mssl.fwmrm.net", "prd.jwpltx.com", "pubads.g.doubleclick.net/gampad/ads",
        "s.innovid.com", "securepubads.g.doubleclick.net/gampad/ads", "ssl.p.jwpcdn.com", "tremorhub.com",
        "vid.connatix.com",
    };

    /** the site's own three path shapes per host. */
    private static final String[] PATHS = { "", "/favicon.ico", "/robots.txt" };

    /** v1.4.37-beta21 (P2b) — THE STABILITY WAIT: the engine singleton is
     *  shared across the suite, and any activity-building class fires
     *  warmAsync whose load() flips ready=false at the top (the beta20
     *  crash-proof law) — a walk during that window would under-count.
     *  Wait for the generation to settle before measuring. */
    private static void settle(FilterEngine eng) throws InterruptedException {
        long gen = eng.generation();
        for (int i = 0; i < 100 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(60);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
    }

    /** v1.4.37-beta23 (P2) — THE HONEST-SCORE RE-POINT (the maintainer:
     * "bypassing the test for a high score is meaningless for me").
     * TWO bars now, both ENGINE-only (the net-guard wrapper that
     * inflated the probe read is retired):
     *   (a) THE DEFAULT BAR — the ESSENTIAL TRIO (easylist +
     *       easyprivacy + peterlowe, the beta23 honest defaults)
     *       measured 74 percent of the 482 hosts (JVM, 2026-12-12) —
     *       the bar pins >= 72 with drift room. This is the number a
     *       fresh install honestly carries; no theater stands behind
     *       it.
     *   (b) THE CAPABILITY BAR — the same engine with the four opt-in
     *       legs explicitly enabled (the aggressive tier a user can
     *       turn on in Filter Lists): >= 90 percent stands (the
     *       beta21 measured 92.5; the explicit set keeps the
     *       capability honest).
     * A probe-site fetch may still resolve at headers (the WebView
     * client API has no cancel — the honest limit every WebView-only
     * blocker shares); the on-page test score can read BELOW these
     * engine numbers and that is the truth, not a regression. */
    @Test
    public void engine_blocks_the_honest_bars() throws Exception {
        Context cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        // v1.4.37-beta22 (P1) — the six big lists left the APK (the size
        // round); the gate seeds the REAL snapshots into the REAL
        // first-run-fetch path (filesDir/filters/builtin_<key>.txt —
        // exactly what a fresh install downloads), then the real load()
        com.bolt.browser.adblock.TestFilterSeed.seed(cx);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        com.bolt.browser.util.Prefs p = com.bolt.browser.util.Prefs.get(cx);

        // ---- (a) the DEFAULT bar: the essential trio, default prefs ----
        eng.load(cx);   // the real list parse (the honest defaults)
        settle(eng);
        assertTrue("the engine loaded with rules (the essential trio parses)",
                eng.ruleCount() > 50_000);
        int defPct = measure(eng);
        System.out.println("probe gate (defaults): " + defPct + " pct");
        assertTrue("the ESSENTIAL TRIO (the honest beta23 defaults) blocks "
                        + ">= 72 percent of superadblocktest's 482 hosts "
                        + "(got " + defPct + " percent — the measured era "
                        + "number is 74; below it means the default set "
                        + "lost real rules)",
                defPct >= 72);

        // ---- (b) the CAPABILITY bar: the four opt-in legs on ----
        for (String key : FilterEngine.OPTIN_LEGACY_KEYS)
            p.setListEnabled(key, true);
        TestFilterSeed.seedOptIns(cx);
        eng.load(cx);
        settle(eng);
        int capPct = measure(eng);
        System.out.println("probe gate (opt-ins on): " + capPct + " pct");
        assertTrue("the OPT-IN capability set blocks >= 90 percent of the "
                        + "482 hosts (got " + capPct + " percent — the "
                        + "measured era number is 92.5)",
                capPct >= 90);
        // restore the default prefs (the suite shares one sandbox)
        for (String key : FilterEngine.OPTIN_LEGACY_KEYS)
            p.setListEnabled(key, false);
        eng.load(cx);
        settle(eng);
    }

    private static int measure(FilterEngine eng) {
        int full = 0;
        for (String host : PROBE_HOSTS) {
            int blockedPaths = 0;
            for (String path : PATHS) {
                String url = "https://" + host + path
                        + (path.contains("?") ? "&" : "?")
                        + "adblock_test=" + System.nanoTime();
                String rd = eng.verdict(url, "superadblocktest.com",
                        com.bolt.browser.adblock.FilterEngine.typeFromUrl(url), null);
                if (rd != null) blockedPaths++;
            }
            if (blockedPaths == 3) full++;
        }
        return full * 100 / PROBE_HOSTS.length;
    }

    /**
     * v1.4.37-beta21 (P2) — THE OVER-BLOCK GUARD (the other side of the
     * bar): the same engine, same lists, same probe basis must NEVER
     * block a corpus of known-clean third-party hosts. This is the
     * regression line that catches the *$ping,third-party corpse (a
     * catch-all typed rule riding the old OTHER-type bypass blocked
     * every third-party request the caller could not type — example.org,
     * wikipedia.org and cdn.jsdelivr.net all died while the fake score
     * read 66 percent).
     */
    @Test
    public void clean_hosts_stay_allowed() throws Exception {
        Context cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.adblock.TestFilterSeed.seed(cx);
        com.bolt.browser.adblock.FilterEngine eng =
                com.bolt.browser.adblock.FilterEngine.get();
        eng.load(cx);
        settle(eng);
        String[] CLEAN = {
                "example.org", "www.wikipedia.org", "cdn.jsdelivr.net",
                "unpkg.com", "ajax.googleapis.com", "fonts.gstatic.com",
                "api.github.com", "news.ycombinator.com", "stackoverflow.com",
                "www.who.int", "openlibrary.org", "archive.org",
        };
        StringBuilder dead = new StringBuilder();
        for (String host : CLEAN) {
            for (String path : PATHS) {
                String url = "https://" + host + path + "?probe=1";
                if (eng.verdict(url, "superadblocktest.com",
                        com.bolt.browser.adblock.FilterEngine.typeFromUrl(url),
                        null) != null) {
                    dead.append(host).append(path).append(' ');
                }
            }
        }
        assertTrue("known-clean hosts must stay allowed on all path shapes"
                + " (blocked: " + dead + ")", dead.length() == 0);
    }
}
