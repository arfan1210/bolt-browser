package com.bolt.browser.util;

import android.content.Context;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileWriter;
import java.io.RandomAccessFile;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta106 (P1.1/P1.5) — THE STORAGE TRUTH probes. Against REAL dirs:
 *  - the categories sum to Android's "Data"; cache/ and code_cache/ are
 *    "Cache" (never Data) — the brief's definition, the owner's readings;
 *  - BLOCK accounting: a one-byte file costs one allocation unit, an empty
 *    file nothing (the >=18 MB gap between beta105's 167 and Android's 185);
 *  - the history blobs are split out of the session file;
 *  - the line names every category;
 *  - the caps: the session's blob total (4 MB, oldest tab first) and the
 *    oldest-first HTTP-cache eviction (whole entry groups, newest kept).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class StorageTruthTest {

    private Context ctx;
    private File dataRoot;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        dataRoot = ctx.getFilesDir().getParentFile();
        for (String d : new String[]{"app_webview", "cache", "code_cache", "files/switch_snaps",
                "files/filters", "shared_prefs", "databases"}) {
            deleteRecursively(new File(dataRoot, d));
        }
        deleteRecursively(new File(ctx.getFilesDir(), "tabs.json"));
        deleteRecursively(new File(ctx.getFilesDir(), "workspaces.json"));
    }

    @After
    public void tearDown() throws Exception {
        for (String d : new String[]{"app_webview", "cache", "code_cache", "files/switch_snaps",
                "files/filters", "shared_prefs", "databases"}) {
            deleteRecursively(new File(dataRoot, d));
        }
        deleteRecursively(new File(ctx.getFilesDir(), "tabs.json"));
        deleteRecursively(new File(ctx.getFilesDir(), "workspaces.json"));
    }

    private static void deleteRecursively(File f) {
        if (f == null || !f.exists()) return;
        if (f.isDirectory()) {
            File[] kids = f.listFiles();
            if (kids != null) for (File k : kids) deleteRecursively(k);
        }
        f.delete();
    }

    private static void writeBytes(File f, int n) throws Exception {
        f.getParentFile().mkdirs();
        RandomAccessFile r = new RandomAccessFile(f, "rw");
        r.setLength(n);
        r.close();
    }

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        FileWriter w = new FileWriter(f);
        w.write(s);
        w.close();
    }

    /** THE BRIEF'S 1.1: every category, Android's Data/Cache split, the
     *  sums that must hold for the owner's +/-5% comparison. */
    @Test
    public void categoriesSumToAndroidData_cacheIsNeverData() throws Exception {
        writeBytes(new File(dataRoot, "app_webview/Cookies"), 100_000);
        writeBytes(new File(dataRoot, "app_webview/Profile 5/Cookies"), 200_000);
        writeBytes(new File(dataRoot, "app_webview/Crashpad/attachments/a.dmp"), 300_000);
        writeBytes(new File(dataRoot, "cache/app_webview/Cache/data_0"), 100_000);
        writeBytes(new File(dataRoot, "code_cache/js/x"), 50_000);
        writeBytes(new File(dataRoot, "files/switch_snaps/1.jpg"), 10_000);
        writeBytes(new File(dataRoot, "files/filters/builtin_easylist.txt"), 20_000);
        writeBytes(new File(dataRoot, "files/passwords.dat"), 2_000);
        writeBytes(new File(dataRoot, "shared_prefs/bolt.xml"), 1_000);
        writeBytes(new File(dataRoot, "databases/history.db"), 40_000);
        writeText(new File(ctx.getFilesDir(), "tabs.json"), "[{\"url\":\"https://example.com/\"}]");

        StorageTruth.Snap s = StorageTruth.measure(ctx, 1500L);

        long sum = 0L;
        for (String k : StorageTruth.CATEGORIES) if (k != "httpCache") sum += s.getCat().get(k);
        assertEquals("Data = the categories without the cache class", sum, s.getData());
        assertEquals("total = Data + Cache", s.getData() + s.getCache(), s.total());
        // Android's "Cache" = cache/ + code_cache/ + the external cache dir(s)
        assertTrue((long) s.getCat().get("httpCache") >= 150_000L);
        assertTrue("cache >= the httpCache class (the external cache dir rides it)",
                s.getCache() >= (long) s.getCat().get("httpCache"));
        assertTrue("webViewDefault >= the main jar", (s.getCat().get("webViewDefault")) >= 100_000L);
        assertTrue("profiles >= the container jar", (s.getCat().get("profiles")) >= 200_000L);
        assertTrue("crash", (s.getCat().get("crash")) >= 300_000L);
        assertTrue("httpCache holds cache/ + code_cache/", s.getCache() >= 150_000L);
        assertTrue("snaps", (s.getCat().get("snaps")) >= 10_000L);
        assertTrue("filtersDerived", (s.getCat().get("filtersDerived")) >= 20_000L);
        assertTrue("vault", (s.getCat().get("vault")) >= 2_000L);
        assertTrue("prefs", (s.getCat().get("prefs")) >= 1_000L);
        assertTrue("dbs", (s.getCat().get("dbs")) >= 40_000L);
        assertEquals(0, s.getPartial());
    }

    /** BLOCKS: the unit Android counts. A one-byte file costs one 4 KB unit;
     *  an empty file costs nothing (a sparse 25 MB file is NOT 25 MB on disk). */
    @Test
    public void blockAccounting_oneByteIsOneUnit_emptyIsZero() throws Exception {
        File one = new File(ctx.getFilesDir(), "one.byte");
        writeText(one, "x");
        File empty = new File(ctx.getFilesDir(), "empty");
        writeBytes(empty, 0);
        assertTrue(StorageTruth.nodeBytes(one) >= 4096L);
        assertEquals(0L, StorageTruth.nodeBytes(empty));
    }

    /** the history blobs live INSIDE the session file: their share is its
     *  own class, the rest of the file stays "other". */
    @Test
    public void histBlobs_areSplitOutOfTheSessionFile() throws Exception {
        StringBuilder h = new StringBuilder();
        for (int i = 0; i < 5000; i++) h.append('a');
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://a.example/\",\"hist\":\"" + h + "\"},"
                        + "{\"url\":\"https://b.example/\",\"hist\":\"" + h + "\"},"
                        + "{\"url\":\"https://c.example/\"}]");

        StorageTruth.Snap s = StorageTruth.measure(ctx, 1500L);

        assertEquals(10_000L, (long) s.getCat().get("histBlobs"));
        assertEquals(2, s.getHistTabs());
    }

    @Test
    public void line_namesEveryCategory_andThePhase() throws Exception {
        writeBytes(new File(dataRoot, "app_webview/Cookies"), 10_000);
        StorageTruth.Snap s = StorageTruth.measure(ctx, 1500L);
        String l = StorageTruth.line("startup", s);
        assertTrue(l.startsWith("storage breakdown phase=startup data="));
        for (String k : StorageTruth.CATEGORIES) assertTrue(k, l.contains(" " + k + "="));
        assertTrue(l.contains(" total=") && l.contains(" cache=") && l.contains(" ms=")
                && l.contains(" partial=") && l.contains(" files="));
        assertEquals(0, s.getPartial());
    }

    /** P1.5 — the session's blob total: <= 4 MB, the LEAST recently visited
     *  tab's blob leaves the file first (the live tab keeps its history). */
    @Test
    public void histBlobs_totalCap_dropsTheOldestTabsFirst() throws Exception {
        StringBuilder h = new StringBuilder();
        for (int i = 0; i < 100_000; i++) h.append('b');
        org.json.JSONArray a = new org.json.JSONArray();
        for (int i = 0; i < 60; i++) {
            org.json.JSONObject o = new org.json.JSONObject();
            o.put("url", "https://example.com/" + i);
            o.put("hist", h.toString());
            o.put("lv", 1000L + i);
            a.put(o);
        }
        com.bolt.browser.core.TabManager.capHistBlobs(a);
        long total = 0L;
        for (int i = 0; i < a.length(); i++) {
            String x = a.optJSONObject(i).optString("hist", "");
            total += x.length();
        }
        assertTrue("under the 4 MB session cap: " + total, total <= com.bolt.browser.core.TabManager.HIST_TOTAL_CAP);
        assertEquals("the oldest tab lost its blob", false, a.optJSONObject(0).has("hist"));
        assertEquals("the newest tab keeps it", true, a.optJSONObject(59).has("hist"));
        for (int i = 0; i < 59; i++) {
            boolean hasI = a.optJSONObject(i).has("hist"), hasNext = a.optJSONObject(i + 1).has("hist");
            assertTrue("a dropped tab is never newer than a kept one", !hasI || hasNext);
        }
    }

    /** P1.5 — OLDEST-FIRST eviction of a Simple Cache dir: whole entry
     *  groups (<hash>_0/_1/_s), oldest first, until under the target; the
     *  newest group and the index stay. */
    @Test
    public void httpCache_oldestEntryGroupsGoFirst() throws Exception {
        File dir = new File(ctx.getCacheDir(), "app_webview/Profile 7/HTTP Cache");
        long now = System.currentTimeMillis();
        writeBytes(new File(dir, "aaaabbbbccccdddd_0"), 1_000_000);
        writeBytes(new File(dir, "aaaabbbbccccdddd_1"), 1_000_000);
        writeBytes(new File(dir, "1111222233334444_0"), 1_000_000);
        writeBytes(new File(dir, "9999888877776666_0"), 1_000_000);
        writeText(new File(dir, "index"), "the-index");
        assertTrue(new File(dir, "aaaabbbbccccdddd_0").setLastModified(now - 3_600_000L));
        assertTrue(new File(dir, "aaaabbbbccccdddd_1").setLastModified(now - 3_600_000L));
        assertTrue(new File(dir, "1111222233334444_0").setLastModified(now - 60_000L));
        assertTrue(new File(dir, "9999888877776666_0").setLastModified(now));

        long freed = CacheGuard.INSTANCE.trimHttpCacheOldestFirst(dir, 1_500_000L);

        assertTrue("two oldest groups went: " + freed, freed >= 3_000_000L);
        assertFalse(new File(dir, "aaaabbbbccccdddd_0").exists());
        assertFalse(new File(dir, "1111222233334444_0").exists());
        assertTrue("the newest entry stays", new File(dir, "9999888877776666_0").exists());
        assertTrue("the index is never touched", new File(dir, "index").exists());
        assertEquals(0L, CacheGuard.INSTANCE.trimHttpCacheOldestFirst(dir, 1_500_000L));   // idempotent
    }

    private static void assertFalse(boolean b) { assertTrue(!b); }
}
