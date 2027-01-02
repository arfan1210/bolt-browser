package com.bolt.browser.util;

import android.content.Context;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import com.bolt.browser.adblock.FilterEngine;
import com.bolt.browser.adblock.TestFilterSeed;

import java.util.Arrays;
import java.util.List;
import java.util.regex.Pattern;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta119 (zai-B, P2) — THE PRESET-SWITCH LINE + THE ESSENTIAL-BLOCK
 * SAFETY NET, pinned as behaviour (the brief's P2.1 / P2.2).
 *
 * THE SWITCH LINE (`filter preset switch old=<x> new=<y> rules=<n> ms=<t>
 * via=parse|swap`) must ride BOTH apply doors: a load-side line alone would
 * never fire on a second visit to a cached tier, because the instant swap
 * (tryPresetSwap) applies a compiled build with no parse at all.
 *
 * THE SAFETY NET (`filter blocked essential host=<h> rule=<r> preset=<p>
 * page=<base> leg=<leg> src=<webview|tunnel>`) is the "name the next
 * corpse" line: a compat-essential host (YouTube's and the major sites'
 * own hosts) must never be blocked under any preset; when something does
 * block one, the ONE funnel every consult path shares reports it once per
 * host per published build, naming the leg and the rule. It allows
 * nothing — the verdict stands.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class CompatDiagTest {

    private Context cx;
    private Prefs p;
    private FilterEngine eng;

    private static String tierState() {
        StringBuilder sb = new StringBuilder();
        try {
            java.lang.reflect.Field f = FilterEngine.class.getDeclaredField("TIER_BUILDS");
            f.setAccessible(true);
            for (Object k : ((java.util.Map<?, ?>) f.get(null)).keySet()) sb.append("\n  key=").append(k);
            f = FilterEngine.class.getDeclaredField("activeTierKey");
            f.setAccessible(true);
            sb.append("\n  active=").append(f.get(null));
            f = FilterEngine.class.getDeclaredField("parseInFlight");
            f.setAccessible(true);
            sb.append(" parseInFlight=").append(f.get(null));
        } catch (Throwable t) { sb.append(" state failed: ").append(t); }
        return sb.toString();
    }

    private static void forceOwnFullParse() throws Exception {
        java.lang.reflect.Field f = FilterEngine.class.getDeclaredField("lastParsedFp");
        f.setAccessible(true);
        f.set(null, "");
    }

    private static void clearTierCache() throws Exception {
        java.lang.reflect.Field f = FilterEngine.class.getDeclaredField("TIER_BUILDS");
        f.setAccessible(true);
        ((java.util.Map<?, ?>) f.get(null)).clear();
        f = FilterEngine.class.getDeclaredField("activeTierKey");
        f.setAccessible(true);
        f.set(null, null);
    }

    /** Diag's writer is a static singleton pinned by the FIRST context
     *  that logs in the JVM (Diag.APPCTX): every later test method's app
     *  has its own files dir, so without the reset the lines land in the
     *  first method's diag.log while tail() reads the current one's —
     *  an empty tail (the VoiceModelsTest precedent). */
    private static void resetDiagStatics() {
        try {
            java.lang.reflect.Field f = Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
            java.lang.reflect.Field q = Diag.class.getDeclaredField("PENDING");
            q.setAccessible(true);
            ((java.util.Collection<?>) q.get(null)).clear();
        } catch (Throwable ignored) {}
    }

    private static void resetStatics() {
        try {
            java.lang.reflect.Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true);
            f.set(null, null);
        } catch (Throwable ignored) {}
        resetDiagStatics();
    }

    /** the shared-engine law (the beta118 CI run-2 corpse): this class
     *  changes presets, loads tiers and fills the instant-swap cache — it
     *  restores the world it found before it leaves. */
    @After
    public void restoreTheSharedEngine() throws Exception {
        try { p.setFilterPreset("custom"); } catch (Throwable ignored) {}
        try { FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
        forceOwnFullParse();
        clearTierCache();
        resetStatics();
    }

    @Before
    public void setUp() throws Exception {
        cx = (Context) org.robolectric.RuntimeEnvironment.getApplication();
        resetDiagStatics();                // this method's dir owns this method's lines
        clearTierCache();
        TestFilterSeed.seed(cx);          // the bundled set + the era pin ("custom")
        p = Prefs.get(cx);
        p.setAdblock(true);
        forceOwnFullParse();             // this class measures its own parses
        eng = FilterEngine.get();
        eng.load(cx);
        assertTrue("the engine is ready over the seeded set", eng.ready);
    }

    private String tail() {
        Diag.flush(cx);
        return Diag.tail(cx, 400000);
    }

    private static int count(String hay, String needle) {
        int n = 0, i = 0;
        while ((i = hay.indexOf(needle, i)) >= 0) { n++; i += needle.length(); }
        return n;
    }

    private static boolean hasLine(String tail, String regex) {
        Pattern re = Pattern.compile(regex);
        for (String line : tail.split("\n")) {
            if (re.matcher(line).find()) return true;
        }
        return false;
    }

    @Test
    public void compatSet_namesTheEssentialHosts_andNeverAnAdHost() {
        for (String h : new String[] {"www.youtube.com", "m.youtube.com",
                "youtubei.googleapis.com", "redirector.googlevideo.com",
                "manifest.googlevideo.com", "i.ytimg.com", "www.google.com",
                "github.com", "api.github.com", "x.com", "api.x.com"}) {
            assertTrue("essential: " + h, FilterEngine.isCompatEssential(h));
        }
        // the media edges are YouTube's own CDN, any subdomain
        assertTrue(FilterEngine.isCompatEssential("rr1---sn-abc.googlevideo.com"));
        assertTrue(FilterEngine.isCompatEssential("RR9---sn-xyz.googlevideo.com".toLowerCase()));
        for (String h : new String[] {"ads.youtube.com", "doubleclick.net",
                "googleads.g.doubleclick.net", "www.googletagmanager.com",
                "www.google-analytics.com", "pagead2.googlesyndication.com",
                "adnxs.com", "youtube.com.evil.example"}) {
            assertFalse("never essential: " + h, FilterEngine.isCompatEssential(h));
        }
        assertFalse(FilterEngine.isCompatEssential(null));
        assertFalse(FilterEngine.isCompatEssential(""));
        // an ad host is never in the declared list (the law the array's own doc states)
        for (String h : FilterEngine.COMPAT_ESSENTIAL_HOSTS) {
            assertFalse("ad host inside the compat list: " + h,
                    h.contains("doubleclick") || h.contains("googlesyndication")
                            || h.startsWith("ads."));
        }
    }

    /** THE DORMANT-SWAP FACT (zai-B, found by this test's first run): the
     *  tier cache's key (tierStateKey) is null whenever a list the tier
     *  derives has no update file — and the bundled Peter Lowe list never
     *  has one until "Update built-ins" lands (the engine reads its
     *  asset). On a device in that default state the instant swap and the
     *  idle precompile have been silent misses since beta88. This test
     *  writes the update file the way the update path does, so the swap
     *  door is exercised on the REAL reachable path; the miss itself is
     *  pinned by presetSwap_door_missesByName_whileABundledListHasNoFile. */
    private void landPeterLoweUpdateFile() throws Exception {
        java.io.File f = FilterEngine.builtinUpdateFile(p, "peterlowe");
        // the APK's own asset (main/assets/filters — the one the engine reads
        // when no update file exists: builtinList's fallback)
        java.io.InputStream in = cx.getAssets().open("filters/peterlowe.txt");
        assertNotNull("the bundled Peter Lowe asset", in);
        java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
        byte[] b = new byte[65536];
        int n;
        while ((n = in.read(b)) > 0) bo.write(b, 0, n);
        try { in.close(); } catch (Throwable ignored) {}
        f.getParentFile().mkdirs();
        java.io.FileOutputStream o = new java.io.FileOutputStream(f);
        o.write(bo.toByteArray());
        o.close();
        assertTrue("the update file clears the size guard",
                f.length() > FilterEngine.builtinGuard("peterlowe"));
    }

    @Test
    public void presetSwap_door_missesByName_whileABundledListHasNoFile() throws Exception {
        p.setFilterPreset("strong");
        FilterEngine.bumpPresetGen();
        forceOwnFullParse();
        // delete the update file if a neighbouring test landed it
        FilterEngine.builtinUpdateFile(p, "peterlowe").delete();
        forceOwnFullParse();
        clearTierCache();
        eng.load(cx);           // a REAL strong parse: nothing records (the key is null)
        assertFalse("the swap is a miss while a derived list has no update file",
                FilterEngine.tryPresetSwap(cx));
        assertTrue("the miss is NAMED (the dormant-swap corpse is visible in the field log):\n"
                + tail(), hasLine(tail(), "preset swap miss tier=strong why=state-key-null"));
    }

    @Test
    public void presetSwitch_lineRidesBothApplyDoors_parseAndInstantSwap() throws Exception {
        landPeterLoweUpdateFile();
        // door 1: a REAL parse under low records the low build in the swap cache
        p.setFilterPreset("low");
        FilterEngine.bumpPresetGen();
        forceOwnFullParse();
        eng.load(cx);
        assertTrue(eng.ready);
        final int lowRules = eng.ruleCount();
        // door 2: the parse under strong IS the switch (old=low new=strong via=parse)
        p.setFilterPreset("strong");
        FilterEngine.bumpPresetGen();
        forceOwnFullParse();
        eng.load(cx);
        String t1 = tail();
        assertTrue("the parse door logs the switch:\n" + t1,
                hasLine(t1, "filter preset switch old=low new=strong rules=\\d+ ms=\\d+ via=parse"));
        // door 3: back to low with NO parse — the instant cached swap
        p.setFilterPreset("low");
        FilterEngine.bumpPresetGen();
        String cache = tierState();
        boolean swapped = FilterEngine.tryPresetSwap(cx);
        assertTrue("the low build was cached — the instant swap applies (cache before: "
                + cache + ")\n" + t1, swapped);
        String t2 = tail();
        assertTrue("the swap door logs the switch:\n" + t2,
                hasLine(t2, "filter preset switch old=strong new=low rules=\\d+ ms=\\d+ via=swap"));
        // the switch line is ONE per switch — no duplicate from either door
        assertEquals("exactly one parse-door switch for this test's tier pair", 1,
                count(t2, "filter preset switch old=low new=strong"));
        assertEquals("exactly one swap-door switch", 1,
                count(t2, "filter preset switch old=strong new=low"));
        // the swapped build IS the low build (the first test of the swap door
        // end to end: rule count + tier + ready)
        assertEquals("the swapped build IS the low build the parse door measured",
                lowRules, eng.ruleCount());
        assertEquals("low", FilterEngine.publishedPresetWord());
        assertTrue(eng.ready);
        // the same tier re-applied is NOT a switch (the engine's own law: old == new)
        p.setFilterPreset("low");
        FilterEngine.bumpPresetGen();
        assertTrue(FilterEngine.tryPresetSwap(cx));
        String t3 = tail();
        assertEquals("low -> low is not a switch", count(t2, "filter preset switch old="),
                count(t3, "filter preset switch old="));
    }

    @Test
    public void essentialBlock_safetyNet_namesTheRule_oncePerHost_perBuild() {
        List<String> site = Arrays.asList("||www.youtube.com^");
        // a per-site rule is the leg with the highest precedence — a
        // deterministic block of a compat-essential host for the proof
        assertTrue(eng.blocked("https://www.youtube.com/", "www.youtube.com",
                FilterEngine.Type.SCRIPT, site));
        assertTrue("still blocked the second time (the net allows nothing)",
                eng.blocked("https://www.youtube.com/x.js", "www.youtube.com",
                        FilterEngine.Type.SCRIPT, site));
        assertTrue(eng.blocked("https://redirector.googlevideo.com/?tunnel=1",
                "www.youtube.com", FilterEngine.Type.OTHER,
                Arrays.asList("||redirector.googlevideo.com^")));
        // an ordinary ad host blocked the same way never fires the net
        assertTrue(eng.blocked("https://doubleclick.net/x", "www.youtube.com",
                FilterEngine.Type.SCRIPT, Arrays.asList("||doubleclick.net^")));
        String t = tail();
        assertEquals("once per host per build (two blocks of www.youtube.com)", 1,
                count(t, "filter blocked essential host=www.youtube.com "));
        assertTrue("the line names rule / preset / page / leg / src:\n" + t
                + "\nESSENTIAL LINES: " + count(t, "filter blocked essential") + "\n",
                hasLine(t, "filter blocked essential host=www\\.youtube\\.com "
                        + "rule=\\|\\|www\\.youtube\\.com\\^ preset=custom page=youtube\\.com "
                        + "leg=site src=webview"));
        assertTrue("the tunnel's own question is tagged src=tunnel:\n" + t,
                hasLine(t, "filter blocked essential host=redirector\\.googlevideo\\.com "
                        + "rule=\\|\\|redirector\\.googlevideo\\.com\\^ preset=custom "
                        + "page=youtube\\.com leg=site src=tunnel"));
        assertFalse("an ad host is never named essential:\n" + t,
                t.contains("filter blocked essential host=doubleclick.net"));
    }

    @Test
    public void explainBlock_namesTheLegForARealListRule_andNullWhenAllowed() {
        // a real easylist rule (the seeded set) — the provenance is not the
        // site leg and names the rule's anchor
        String ex = eng.explainBlock("https://www.google-analytics.com/analytics.js",
                "www.youtube.com", FilterEngine.Type.SCRIPT, null);
        assertNotNull("a real ad request is blocked by the seeded lists", ex);
        assertTrue("the leg is a list leg, not the site leg: " + ex,
                ex.startsWith("ac ") || ex.startsWith("block ") || ex.startsWith("important "));
        assertTrue("the rule's identity rides the leg: " + ex, ex.length() > 6);
        // an allowed request explains nothing
        assertEquals(null, eng.explainBlock("https://www.youtube.com/", "www.youtube.com",
                FilterEngine.Type.SCRIPT, null));
        // a never-blocked type explains nothing
        assertEquals(null, eng.explainBlock("https://doubleclick.net/x", "www.youtube.com",
                FilterEngine.Type.DOCUMENT, null));
    }
}
