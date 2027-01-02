package com.bolt.browser.util;

import android.content.Context;

import org.junit.AfterClass;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import com.bolt.browser.adblock.FilterEngine;
import com.bolt.browser.adblock.TestFilterSeed;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta118 (P0) — THE SITE-BREAKAGE GATE (the owner's YouTube
 * corpse: "the ultra adblock preset does not let YouTube load").
 *
 * THE CORPSE: the Ultra-only host cover carried
 * "||redirector.googlevideo.com^$third-party" — YouTube's own video
 * resolver, on a different registrable domain, so it read as third-party
 * to youtube.com. The tunnel refuses a CONNECT from a HOST-root verdict,
 * so the whole redirector host died at connect and the player could
 * resolve no video (a 7.2 s finish, "tunnel refuse" for youtube-related
 * hosts). No list blocked the host; no ad was ever served from it.
 *
 * THE LAW PINNED HERE, on the REAL engine over the REAL list snapshots
 * through the REAL delivery path, in the ULTRA tier (the maximum set):
 *   (1) the essential hosts of the major sites are never refused by the
 *       tunnel (the host-root verdict is never a plain block) — with the
 *       page host set AND with no page host at all (a CONNECT may arrive
 *       before the foreground host is known);
 *   (2) their essential request paths are never blocked;
 *   (3) the ad/tracker hosts are STILL refused and the player's ad paths
 *       are STILL blocked — the fix removes no ad blocking;
 *   (4) v1.4.37-beta119 — the SCRIPTLET layer of the same page: the
 *       delivered +js() rules never abort YouTube's own DOM/bootstrap
 *       (the beta119 corpse: an appendChild that threw, a ytcfg object
 *       that was replaced) — youtube_scriptletPayload_neverAbortsThePage.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SiteBreakageGateTest {

    private static Context cx;
    private static Prefs p;
    private static FilterEngine eng;

    /** ONE load for the whole class (the beta118 CI run-3 corpse: a full-set
     *  parse per test method — four of them — exhausted the runner's heap
     *  and spilled into a neighbour gate; the four laws read one build).
     *  v1.4.37-beta119 (zai-B): the load is LAZY — the first test method
     *  pays it, a class flag keeps it to one. It used to ride @BeforeClass,
     *  where Robolectric's registry is not yet set on its "SDK Main Thread"
     *  in a SINGLE-CLASS run: TestFilterSeed's <clinit> pulled
     *  FilterEngine's <clinit>, whose Handler needs Looper.getMainLooper(),
     *  and Looper's shadow picker died with
     *  "ConfigurationRegistry.instance is null" (ExceptionInInitializerError;
     *  every later test then failed on "Could not initialize class
     *  android.os.Looper"). The class passed ONLY inside the full suite's
     *  order (an earlier class had warmed the main thread) — so an honest
     *  RED/GREEN proof on this class alone was impossible. A test method
     *  runs after the per-test environment setup, where the registry is
     *  set; the laws, the set, and the restore are byte-identical. */
    private static boolean loaded;

    private static void ensureEngine() {
        if (loaded) return;
        loaded = true;
        try {
            loadOnce();
        } catch (Exception e) {
            throw new IllegalStateException("the ultra gate could not load the engine", e);
        }
    }

    private static void loadOnce() throws Exception {
        cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        // the maximum set the field can run: every built-in + every catalog
        // list, under the ULTRA tier
        TestFilterSeed.seed(cx);
        TestFilterSeed.seedCatalog(cx);
        p = Prefs.get(cx);
        p.setAdblock(true);
        p.setFilterPreset("ultra");
        eng = FilterEngine.get();
        eng.load(cx);
        long gen = eng.generation();
        for (int i = 0; i < 400 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(50);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
        assertTrue("the engine is ready over the seeded ultra set", eng.ready);
        // THE FULL-SET FLOOR: the ultra tier is EVERY list. A build that is
        // only a fraction (a core-only or a lane-crippled merge — the CI
        // run-2 corpse handed a 117,137-rule build to a neighbour gate)
        // must never pass this gate as "ultra" (the local full set measures
        // ~656,000 rules; the floor leaves room for list drift).
        assertTrue("the ultra build is the FULL list set, not a fraction (rules="
                        + eng.ruleCount() + ")",
                eng.ruleCount() >= 300_000);
    }

    /**
     * THE SHARED-ENGINE LAW (the beta118 CI run-2 corpse): this suite runs
     * in one JVM with every other engine gate (TunnelBlockGateTest,
     * ProbeHostsGateTest, ...) over the SAME process singleton and the SAME
     * seeded list files. FilterEngine.load() skips a re-parse when the list
     * files' fingerprint is unchanged — the skip does not look at the
     * preset — so a gate that loads ULTRA here and leaves would hand every
     * later gate's own load() this ULTRA build unchanged (on the CI runner
     * the popup gate then read 0/9). This gate therefore RESTORES the world
     * it found: the era pin's "custom" preset, the parse memory cleared (the
     * next load is a full parse), and the preset generation bumped.
     */
    @AfterClass
    public static void restoreTheSharedEngine() throws Exception {
        if (!loaded) return;
        p.setFilterPreset("custom");
        try { FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
        java.lang.reflect.Field f = FilterEngine.class.getDeclaredField("lastParsedFp");
        f.setAccessible(true);
        f.set(null, "");
    }

    /** the tunnel's own question for a host: a PLAIN block on the host root. */
    private boolean tunnelRefuses(String host, String page) {
        String v = eng.verdict("https://" + host + "/?tunnel=1", page,
                FilterEngine.Type.OTHER, page == null ? null : p.siteFilters(page));
        return v != null && v.isEmpty();
    }

    @Test
    public void youtube_essentialHosts_areNeverRefused_byTheTunnel() {
        ensureEngine();
        String[] ESSENTIAL = {
                "www.youtube.com", "m.youtube.com", "youtubei.googleapis.com", "s.youtube.com",
                "redirector.googlevideo.com", "rr1---sn-abc.googlevideo.com",
                "manifest.googlevideo.com", "i.ytimg.com", "yt3.ggpht.com",
                "yt3.googleusercontent.com", "fonts.gstatic.com", "www.gstatic.com",
                "lh3.googleusercontent.com", "accounts.google.com", "www.googleapis.com",
        };
        for (String h : ESSENTIAL) {
            assertFalse("the tunnel must pipe " + h + " on a YouTube page",
                    tunnelRefuses(h, "www.youtube.com"));
            assertFalse("the tunnel must pipe " + h + " with no page host known",
                    tunnelRefuses(h, null));
        }
    }

    @Test
    public void youtube_essentialPaths_areNeverBlocked() {
        ensureEngine();
        String[][] REQ = {
                {"https://www.youtube.com/", "DOCUMENT"},
                {"https://www.youtube.com/s/player/abc/base.js", "SCRIPT"},
                {"https://www.youtube.com/youtubei/v1/player?key=1", "XHR"},
                {"https://www.youtube.com/youtubei/v1/next?key=1", "XHR"},
                {"https://youtubei.googleapis.com/youtubei/v1/player?key=1", "XHR"},
                {"https://redirector.googlevideo.com/videoplayback?id=o&mime=video%2Fmp4", "XHR"},
                {"https://redirector.googlevideo.com/videoplayback?id=o", "MEDIA"},
                {"https://rr1---sn-abc.googlevideo.com/videoplayback?id=o&mime=video%2Fmp4", "MEDIA"},
                {"https://manifest.googlevideo.com/api/manifest/hls_playlist/id/1", "XHR"},
                {"https://i.ytimg.com/vi/1/hqdefault.jpg", "IMAGE"},
                {"https://s.youtube.com/api/stats/playback?cpn=1", "XHR"},
                {"https://fonts.gstatic.com/s/roboto/v1.woff2", "FONT"},
        };
        for (String[] r : REQ) {
            FilterEngine.Type t = FilterEngine.Type.valueOf(r[1]);
            assertFalse("ultra must let " + r[0],
                    eng.blocked(r[0], "www.youtube.com", t, null));
        }
    }

    @Test
    public void youtube_ads_areStillBlocked_underUltra() {
        ensureEngine();
        String[] AD_HOSTS = {
                "ads.youtube.com", "googleads.g.doubleclick.net", "static.doubleclick.net",
                "pagead2.googlesyndication.com", "www.google-analytics.com",
                "www.googletagmanager.com", "ad.doubleclick.net", "adnxs.com",
        };
        int refused = 0;
        for (String h : AD_HOSTS) {
            if (tunnelRefuses(h, "www.youtube.com")) refused++;
        }
        assertTrue("the tunnel still refuses the ad hosts on a YouTube page (got "
                + refused + "/" + AD_HOSTS.length + ")", refused >= AD_HOSTS.length - 1);
        assertTrue("the player's ad_break call stays blocked",
                eng.blocked("https://www.youtube.com/youtubei/v1/player/ad_break",
                        "www.youtube.com", FilterEngine.Type.XHR, null));
        assertTrue("the ad conversion path stays blocked",
                eng.blocked("https://www.youtube.com/pagead/conversion/",
                        "www.youtube.com", FilterEngine.Type.XHR, null));
    }

    /**
     * v1.4.37-beta119 (zai-B) — THE TEST-MATRIX EXTENSION (the brief's
     * P1.3: homepage / playback / search / comments, plus the surfaces the
     * beta118 list did not name — live, shorts, embeds, transcripts,
     * captions — evaluated on the REAL ultra engine over the REAL lists:
     * (a) every essential request path of search / conversation / live /
     *     shorts / embeds is never blocked on a YouTube page;
     * (b) the essential hosts are never tunnel-refused from EVERY YouTube
     *     page host (www / m / music / tv / the nocookie embed host — the
     *     registrable domain the -party rules measure against changes with
     *     the page host, so a fix proven on www alone proves nothing for
     *     the others).
     * RED on the beta114-class engine (the redirector refusal); GREEN on
     * the beta118 fix; it stays here so a future list update that names one
     * of these paths dies in CI, not on the owner's phone.
     */
    @Test
    public void youtube_matrix_searchConversationLiveShortsEmbeds_areNeverBlocked() {
        ensureEngine();
        String[][] REQ = {
                // search (results page + the search API)
                {"https://www.youtube.com/results?search_query=bolt+browser", "DOCUMENT"},
                {"https://www.youtube.com/youtubei/v1/search?key=AIzaSyX&prettyPrint=false", "XHR"},
                {"https://youtubei.googleapis.com/youtubei/v1/search?key=AIzaSyX", "XHR"},
                // conversation (watch next, comments, replies)
                {"https://www.youtube.com/watch?v=dQw4w9WgXcQ", "DOCUMENT"},
                {"https://www.youtube.com/youtubei/v1/next?key=AIzaSyX&prettyPrint=false", "XHR"},
                {"https://www.youtube.com/youtubei/v1/comment_service/get_comments?key=AIzaSyX", "XHR"},
                {"https://www.youtube.com/youtubei/v1/comment_service/create_comment?key=AIzaSyX", "XHR"},
                // browse / home feed / subscriptions / metadata
                {"https://www.youtube.com/youtubei/v1/browse?key=AIzaSyX&prettyPrint=false", "XHR"},
                {"https://www.youtube.com/youtubei/v1/metadata?key=AIzaSyX", "XHR"},
                {"https://www.youtube.com/youtubei/v1/subscribe?key=AIzaSyX", "XHR"},
                {"https://www.youtube.com/youtubei/v1/like?key=AIzaSyX", "XHR"},
                {"https://www.youtube.com/youtubei/v1/get_transcript?key=AIzaSyX", "XHR"},
                // player variants (web, mobile, android innertube) + att
                {"https://www.youtube.com/youtubei/v1/player?key=AIzaSyX&prettyPrint=false", "XHR"},
                {"https://www.youtube.com/youtubei/v1/att/get_key?key=AIzaSyX", "XHR"},
                {"https://m.youtube.com/youtubei/v1/player?key=AIzaSyX&prettyPrint=false", "XHR"},
                // playback (video + audio + dvr manifests + the audio-only pair)
                {"https://rr3---sn-abc.googlevideo.com/videoplayback?id=o&mime=video%2Fmp4&itag=18", "MEDIA"},
                {"https://rr3---sn-abc.googlevideo.com/videoplayback?id=o&mime=audio%2Fmp4&itag=140", "MEDIA"},
                {"https://manifest.googlevideo.com/api/manifest/dash/id/o", "XHR"},
                {"https://manifest.googlevideo.com/api/manifest/hls_variant/id/o", "XHR"},
                // captions + the timedtext service
                {"https://www.youtube.com/api/timedtext?v=dQw4w9WgXcQ&lang=en", "XHR"},
                {"https://www.youtube.com/api/timedtext?lang=en&v=dQw4w9WgXcQ", "OTHER"},
                // live chat (the poll + the page)
                {"https://www.youtube.com/youtubei/v1/live_chat/get_live_chat?key=AIzaSyX", "XHR"},
                {"https://www.youtube.com/live_chat?v=dQw4w9WgXcQ", "DOCUMENT"},
                // shorts + embeds + thumbnails + statics
                {"https://www.youtube.com/shorts/dQw4w9WgXcQ", "DOCUMENT"},
                {"https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ", "DOCUMENT"},
                {"https://www.youtube.com/s/desktop/abc/desktop_polymer.js", "SCRIPT"},
                {"https://www.youtube.com/s/static/abc/www-main.css", "STYLESHEET"},
                {"https://i.ytimg.com/vi/dQw4w9WgXcQ/hq720.jpg", "IMAGE"},
                {"https://i9.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg", "IMAGE"},
                {"https://yt3.ggpht.com/ytc/abc/channels4_banner.jpg", "IMAGE"},
                {"https://www.youtube.com/generate_204", "OTHER"},
        };
        for (String[] r : REQ) {
            FilterEngine.Type t = FilterEngine.Type.valueOf(r[1]);
            assertFalse("ultra must let " + r[0],
                    eng.blocked(r[0], "www.youtube.com", t, null));
        }
        // (b) the page-host variants: the same essential hosts, each
        // measured against every YouTube page host
        String[] PAGES = {"www.youtube.com", "m.youtube.com", "music.youtube.com",
                "tv.youtube.com", "www.youtube-nocookie.com", "youtu.be"};
        String[] HOSTS = {"www.youtube.com", "m.youtube.com", "music.youtube.com",
                "www.youtube-nocookie.com", "youtubei.googleapis.com",
                "redirector.googlevideo.com", "rr1---sn-abc.googlevideo.com",
                "manifest.googlevideo.com", "i.ytimg.com", "yt3.ggpht.com"};
        for (String page : PAGES) {
            for (String h : HOSTS) {
                assertFalse("the tunnel must pipe " + h + " on a " + page + " page",
                        tunnelRefuses(h, page));
            }
        }
    }

    @Test
    public void majorSites_essentialHosts_areNeverRefused_byTheTunnel() {
        ensureEngine();
        String[][] SITES = {
                {"www.google.com", "www.google.com", "apis.google.com", "www.gstatic.com",
                        "fonts.gstatic.com", "accounts.google.com", "encrypted.google.com"},
                {"github.com", "github.com", "api.github.com", "avatars.githubusercontent.com",
                        "raw.githubusercontent.com", "github.githubassets.com", "objects.githubusercontent.com"},
                {"en.wikipedia.org", "en.wikipedia.org", "upload.wikimedia.org", "commons.wikimedia.org"},
                {"www.reddit.com", "www.reddit.com", "old.reddit.com",
                        "www.redditstatic.com", "preview.redd.it"},
                {"x.com", "x.com", "twitter.com", "abs.twimg.com", "pbs.twimg.com", "api.x.com"},
                {"www.instagram.com", "www.instagram.com", "static.cdninstagram.com",
                        "scontent.cdninstagram.com", "i.instagram.com"},
        };
        for (String[] site : SITES) {
            for (int i = 1; i < site.length; i++) {
                assertFalse("the tunnel must pipe " + site[i] + " on " + site[0],
                        tunnelRefuses(site[i], site[0]));
                assertFalse("the tunnel must pipe " + site[i] + " with no page host",
                        tunnelRefuses(site[i], null));
            }
        }
    }

    /**
     * v1.4.37-beta119 (zai-A) — THE SCRIPTLET LAYER OF THE SAME CORPSE (the
     * owner's report survived the beta118 network fix: "the ultra adblock
     * does not let YouTube load"). The REAL Ultra payload for
     * www.youtube.com carries 40 +js() rules; two runtime arms of the
     * engine turned three of them into page killers:
     *   (1) trusted-prevent-dom-bypass shared the abort-on-property-read
     *       arm, so uBlock Quick Fixes' two rules (Node.prototype.
     *       appendChild, fetch / Request) made the DOM's own appendChild
     *       a getter that threw "[Bolt]" on every read — no node could be
     *       added (0 feed items, 0 search results, no player);
     *   (2) the late-assignment set-constant trap stored the deepest object
     *       it walked into as the page's property, so AdGuard Base's
     *       "ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch" replaced the
     *       page's ytcfg object with an empty {} ("ytcfg.set is not a
     *       function").
     * Android WebView runs document-start scripts once the document element
     * exists and before any page script — the whole payload really runs.
     * THE LAWS PINNED HERE, on the REAL engine over the REAL lists: the
     * rules are still delivered (nothing is dropped from Ultra), the
     * bypass scriptlet has its OWN wrapping arm and no longer rides the
     * abort arm, its wrapper reads native (the cloak), and set-constant
     * walks uBO's trapChain. The runtime's BEHAVIOUR is pinned by
     * scripts/v1437b119/sj_runtime_gate.js (the ladder's test_v1540).
     */
    @Test
    public void youtube_scriptletPayload_neverAbortsThePage() {
        String sj = eng.scriptletJs("www.youtube.com", null, true);
        assertTrue("the ultra payload carries scriptlets for youtube (bytes=" + sj.length() + ")",
                sj.length() > 10_000);
        // (the rules stay: the fix is the runtime, not a dropped rule)
        assertTrue("Quick Fixes' bypass rule (fetch) is still delivered",
                sj.contains("['trusted-prevent-dom-bypass','Node.prototype.appendChild','fetch']"));
        assertTrue("Quick Fixes' bypass rule (Request) is still delivered",
                sj.contains("['trusted-prevent-dom-bypass','Node.prototype.appendChild','Request']"));
        assertTrue("AdGuard Base's ytcfg rule is still delivered",
                sj.contains("['set-constant','ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch','false']"));
        // (1) the bypass scriptlet has its own arm — never the abort arm
        int arm = sj.indexOf("case 'aopr':");
        assertTrue("the abort arm exists", arm > 0);
        String armLine = sj.substring(arm, sj.indexOf('{', arm));
        assertFalse("trusted-prevent-dom-bypass must not ride abort-on-property-read: " + armLine,
                armLine.contains("trusted-prevent-dom-bypass"));
        assertTrue("the bypass scriptlet has its own arm",
                sj.contains("case 'trusted-prevent-dom-bypass':{"));
        assertTrue("the arm WRAPS the method through a Proxy over the native function",
                sj.contains("var proxy=new Proxy(native,{apply:function(t,thisArg,args){"));
        assertTrue("the call always goes through (Reflect.apply on the native)",
                sj.contains("var r=Reflect.apply(native,thisArg,args);"));
        assertTrue("an embedded context receives the parent's named properties",
                sj.contains("it[c]=me[c];"));
        assertTrue("the native cloak (uBO's proxyToStringFn) is in the runtime",
                sj.contains("function cloak(proxy,native){")
                        && sj.contains("window.__boltFtCloak.set(proxy,native);"));
        // (2) set-constant: uBO's trapChain — the page keeps its object
        assertTrue("set-constant walks the chain with per-link assignment traps",
                sj.contains("function pin(o,links){") && sj.contains("function trap(o,key,rest){"));
        assertFalse("the beta72 deep-chain patcher is gone",
                sj.contains("function patch(o,rest){"));
        assertFalse("the trap no longer fabricates an object on first read",
                sj.contains("stored=fix({})"));
        assertTrue("the trap stores the page's object and pins only the final key",
                sj.contains("get:function(){return stored;}")
                        && sj.contains("set:function(x){stored=x;try{if(x!=null&&(typeof x==='object'||typeof x==='function'))pin(x,rest);}catch(e){}}")
                        && sj.contains("if(!links.length){def(o,last);return;}"));
    }
}
