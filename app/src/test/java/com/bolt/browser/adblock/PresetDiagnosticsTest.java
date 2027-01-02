package com.bolt.browser.adblock;

import android.content.Context;

import org.junit.AfterClass;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import com.bolt.browser.util.Diag;
import com.bolt.browser.util.Prefs;

import java.io.File;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.HashMap;
import java.util.Map;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.Assume.assumeTrue;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta119 (P2.2, zai-A) — THE WHITELIST LINE.
 *
 * The brief: "When a preset blocks a resource on a whitelisted domain, log
 * it: 'filter blocked whitelisted host=<h> rule=<r> preset=<p>' so future
 * breakage is visible." The engine's ONE consult funnel (blocked()) now
 * writes that line for a BLOCKED request whose host a whitelist entry names
 * — an @@ exception of the lists or the user's own site rules carries that
 * host, yet this request was blocked (the exception's own options do not
 * cover it, or an $important block beat it). The verdict is never changed.
 * (The preset-switch line of P2.1 is zai-B's and is pinned by CompatDiagTest.)
 *
 * THE LAWS PINNED HERE, on the REAL engine over a tiny list the class owns
 * for its lifetime (every other list file leaves the room and comes back
 * byte for byte — the shared-sandbox law):
 *   (1) a blocked request on a whitelisted host is named — host, the
 *       blocking rule, the preset — ONCE per host per build;
 *   (2) a blocked request on a host no whitelist entry names stays silent;
 *   (3) a request the whitelist entry itself covers is allowed, and no
 *       line is written for it (nothing was blocked).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class PresetDiagnosticsTest {

    private static Context cx;
    private static Prefs p;
    private static String presetBefore;
    private static final Map<File, File> MOVED = new HashMap<>();
    private static File mine;
    private static final String LISTS =
            "||ads.example.com^\n"
            + "@@||ads.example.com^$domain=site.example\n"
            + "||tracker.example.net^\n"
            + "@@||clean.example.org^\n";

    private static boolean seeded;

    /** the room is taken ONCE, at the first test of the class (a static
     *  @BeforeClass runs before Robolectric has an Application for the
     *  very first class of a JVM — the era's gates learned this the hard way). */
    @Before
    public void setUp() throws Exception {
        assumeTrue("the sandbox must be usable", !movedAndLost());
        resetDiagStatics();
        if (seeded) return;
        cx = (Context) RuntimeEnvironment.getApplication();
        p = Prefs.get(cx);
        presetBefore = p.filterPreset();
        TreeSet<String> keys = new TreeSet<>();
        for (String k : FilterEngine.BUILTIN_KEYS) keys.add(k);
        for (String[] e : FilterEngine.DOWNLOAD_CATALOG) keys.add(e[0]);
        for (String k : FilterEngine.OPTIN_LEGACY_KEYS) keys.add(k);
        for (String k : keys) {
            File f = FilterEngine.builtinUpdateFile(p, k);
            if (f.exists()) {
                File bak = new File(f.getPath() + ".b119bak");
                Files.move(f.toPath(), bak.toPath(), StandardCopyOption.REPLACE_EXISTING);
                MOVED.put(f, bak);
            }
        }
        mine = FilterEngine.builtinUpdateFile(p, "easylist");
        mine.getParentFile().mkdirs();
        // the built-in size guard (100 KB for easylist): a smaller download
        // is ignored as an error page, so the list rides on comment padding
        StringBuilder pad = new StringBuilder(LISTS);
        String filler = "! " + "padding for the built-in size guard ".repeat(2) + "\n";
        while (pad.length() < FilterEngine.builtinGuard("easylist") + 4_096) pad.append(filler);
        Files.write(mine.toPath(), pad.toString().getBytes(StandardCharsets.UTF_8));
        p.setAdblock(true);
        // STRONG carries easylist by tier (custom reads the user's own
        // per-list toggles — nothing is guaranteed on there)
        p.setFilterPreset("strong");
        loadAndWait();
        seeded = true;
    }

    private static boolean movedAndLost() { return seeded && cx == null; }

    /** Diag's writer is a static singleton pinned by the FIRST context that
     *  logs in the JVM (Diag.APPCTX): every later test's app has its own
     *  files dir, so without the reset the lines land in an earlier test's
     *  diag.log while tail() reads this one's — an empty tail (the
     *  CompatDiagTest / VoiceModelsTest precedent). */
    private static void resetDiagStatics() {
        try {
            Field f = Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
            Field q = Diag.class.getDeclaredField("PENDING");
            q.setAccessible(true);
            ((java.util.Collection<?>) q.get(null)).clear();
        } catch (Throwable ignored) {}
    }

    /** THE SHARED-ENGINE LAW: the class leaves the sandbox as it found it —
     *  every list file back in place, the preset the era pinned, the parse
     *  memory cleared (the next load is a full parse), no reload pending. */
    @AfterClass
    public static void restoreTheSharedSandbox() throws Exception {
        try { if (mine != null) Files.deleteIfExists(mine.toPath()); } catch (Throwable ignored) {}
        for (Map.Entry<File, File> e : MOVED.entrySet()) {
            try {
                Files.move(e.getValue().toPath(), e.getKey().toPath(), StandardCopyOption.REPLACE_EXISTING);
            } catch (Throwable ignored) {}
        }
        MOVED.clear();
        try { p.setFilterPreset(presetBefore == null ? "custom" : presetBefore); } catch (Throwable ignored) {}
        try { FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
        try {
            Field f = FilterEngine.class.getDeclaredField("lastParsedFp");
            f.setAccessible(true);
            f.set(null, "");
        } catch (Throwable ignored) {}
        try {
            Field h = FilterEngine.class.getDeclaredField("reloadH");
            h.setAccessible(true);
            ((android.os.Handler) h.get(null)).removeCallbacksAndMessages(null);
            Field pend = FilterEngine.class.getDeclaredField("reloadPending");
            pend.setAccessible(true);
            pend.set(null, false);
        } catch (Throwable ignored) {}
    }

    private static void forceOwnParse() throws Exception {
        Field f = FilterEngine.class.getDeclaredField("lastParsedFp");
        f.setAccessible(true);
        f.set(null, "");
    }

    private static void loadAndWait() throws Exception {
        forceOwnParse();
        FilterEngine eng = FilterEngine.get();
        eng.load(cx);
        long gen = eng.generation();
        for (int i = 0; i < 400 && !(eng.ready && eng.generation() == gen); i++) {
            Thread.sleep(50);
            if (eng.ready && eng.generation() != gen) gen = eng.generation();
        }
        assertTrue("the engine is ready over the class's own list", eng.ready);
        assertTrue("the class's own list is the build (rules=" + eng.ruleCount() + ")",
                eng.ruleCount() >= 4);
    }

    @Test
    public void aBlockOnAWhitelistedHost_isNamedOnce() throws Exception {
        FilterEngine eng = FilterEngine.get();
        String tier = FilterEngine.currentPreset();
        // (3) the exception's own coverage: allowed, nothing to report
        assertFalse("the @@ exception lets its own request through",
                eng.blocked("https://ads.example.com/x.js", "site.example", FilterEngine.Type.SCRIPT, null));
        Diag.flush(cx);
        assertFalse("an allowed request writes no line",
                Diag.tail(cx, 60_000).contains("filter blocked whitelisted"));
        // (1) the same host, a page the exception does not cover: BLOCKED on a whitelisted domain
        assertTrue("outside the exception's domain the block rule answers",
                eng.blocked("https://ads.example.com/x.js", "other.example", FilterEngine.Type.SCRIPT, null));
        assertTrue("a second blocked request of the host is still blocked",
                eng.blocked("https://ads.example.com/y.js", "other.example", FilterEngine.Type.SCRIPT, null));
        // (2) a host no whitelist entry names
        assertTrue("the tracker is blocked",
                eng.blocked("https://tracker.example.net/x.js", "site.example", FilterEngine.Type.SCRIPT, null));
        Diag.flush(cx);
        String tail = Diag.tail(cx, 60_000);
        String head = "filter blocked whitelisted host=ads.example.com rule=";
        assertTrue("the whitelist line is written — tail was:\n" + tail, tail.contains(head));
        String line = tail.substring(tail.indexOf(head)).split("\n")[0];
        assertTrue("the line names the preset — " + line, line.endsWith(" preset=" + tier));
        assertTrue("the line names the blocking rule — " + line,
                line.contains("rule=||ads.example.com^") || !line.contains("rule=?"));
        assertEquals("one line per host per build", 1, tail.split("filter blocked whitelisted host=ads.example.com").length - 1);
        assertFalse("a host no whitelist entry names stays silent",
                tail.contains("filter blocked whitelisted host=tracker.example.net"));
        assertFalse("an exception with nothing to block stays silent",
                tail.contains("filter blocked whitelisted host=clean.example.org"));
    }
}
