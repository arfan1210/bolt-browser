package com.bolt.browser.core;

import android.content.Context;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileWriter;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta107 (P1.3/P3) — THE RECLAIM-V2 probes:
 *  - THE INACTIVE-CONTAINER DIET: a profile a SAVED tab references but no
 *    LIVE tab rides (kept=1 — saved in another workspace) loses its
 *    cache-class subtrees (Cache, Code Cache, GPU/shader, media) and KEEPS
 *    its jar + site data (Cookies, Local Storage, IndexedDB, Service
 *    Worker) — the container must still be logged in when the workspace
 *    comes back. A LIVE profile is untouched.
 *  - THE DANGLING PROFILE PREFS: Chromium keeps a prefs file per profile;
 *    one whose profile dir is gone and no registry/record names is dead
 *    weight and goes; a live profile's prefs file stays.
 *  - THE FILTER-LIST EVICTION: the downloaded builtin_*.txt lists go whole
 *    (the engine falls back to the bundled assets and re-downloads); the
 *    user's own lists NEVER go.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ReclaimV2Test {

    private Context ctx;
    private File dataRoot;
    private File webviewRoot;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        dataRoot = ctx.getFilesDir().getParentFile();
        webviewRoot = new File(dataRoot, "app_webview");
        deleteRecursively(webviewRoot);
        deleteRecursively(new File(dataRoot, "shared_prefs"));
        deleteRecursively(new File(ctx.getFilesDir(), "tabs.json"));
        deleteRecursively(new File(ctx.getFilesDir(), "workspaces.json"));
        deleteRecursively(new File(ctx.getFilesDir(), "filters"));
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE).edit().clear().commit();
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE).edit().clear().commit();
        resetSingletons();
    }

    @After
    public void tearDown() throws Exception {
        resetSingletons();
    }

    private static void resetSingletons() {
        for (String cls : new String[]{"com.bolt.browser.core.TabManager"}) {
            try {
                Class<?> c = Class.forName(cls);
                java.lang.reflect.Field f = c.getDeclaredField("instance");
                f.setAccessible(true);
                f.set(null, null);
            } catch (Throwable ignored) {}
        }
        try {
            java.lang.reflect.Field f = Tab.class.getDeclaredField("CONTAINER_PROFILE_NAMES");
            f.setAccessible(true);
            ((java.util.Map<?, ?>) f.get(null)).clear();
        } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = com.bolt.browser.util.Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
            java.lang.reflect.Field q = com.bolt.browser.util.Diag.class.getDeclaredField("PENDING");
            q.setAccessible(true);
            ((java.util.Collection<?>) q.get(null)).clear();
        } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field pf = com.bolt.browser.util.Prefs.class.getDeclaredField("instance");
            pf.setAccessible(true);
            pf.set(null, null);
        } catch (Throwable ignored) {}
    }

    private static void deleteRecursively(File f) {
        if (f == null || !f.exists()) return;
        if (f.isDirectory()) {
            File[] kids = f.listFiles();
            if (kids != null) for (File k : kids) deleteRecursively(k);
        }
        f.delete();
    }

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        FileWriter w = new FileWriter(f);
        w.write(s);
        w.close();
    }

    private static void writeBytes(File f, int n) throws Exception {
        f.getParentFile().mkdirs();
        byte[] chunk = new byte[8192];
        java.io.FileOutputStream o = new java.io.FileOutputStream(f);
        int left = n;
        while (left > 0) {
            int k = Math.min(left, chunk.length);
            o.write(chunk, 0, k);
            left -= k;
        }
        o.close();
    }

    private String tail() {
        com.bolt.browser.util.Diag.flush(ctx);
        return com.bolt.browser.util.Diag.tail(ctx, 200000);
    }

    @Test
    public void inactiveContainerDiet_cachesGo_loginStateStays() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "5-diet-1";
        File dir = new File(webviewRoot, "Profile 5");
        writeText(new File(dir, "Cookies"), "jar");
        writeBytes(new File(dir, "Cache/data_0"), 300_000);
        writeBytes(new File(dir, "Code Cache/js/x"), 200_000);
        writeBytes(new File(dir, "GPUCache/g"), 100_000);
        writeText(new File(dir, "Local Storage/leveldb/keep"), "site-data");
        writeText(new File(dir, "IndexedDB/keep"), "site-data");
        writeText(new File(dir, "Service Worker/keep"), "site-data");
        // the saved tab references it (kept=1); no live tab rides it
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://example.com/\",\"cpn\":\"" + name + "\",\"pid\":5}]");
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p5", name).commit();
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE)
                .edit().putString(name, "app_webview/Profile 5").commit();
        // a LIVE profile next to it: untouched by the diet
        String liveName = Tab.CONTAINER_PROFILE_PREFIX + "6-diet-1";
        File live = new File(webviewRoot, "Profile 6");
        writeText(new File(live, "Cookies"), "jar");
        writeBytes(new File(live, "Cache/data_0"), 300_000);
        writeText(new File(ctx.getFilesDir(), "workspaces.json"), "[]");

        long[] r = Tab.trimSavedContainerCaches(ctx);

        assertEquals("one profile trimmed", 1L, r[0]);
        assertTrue("the caches went", r[1] >= 600_000L);
        assertFalse("Cache gone", new File(dir, "Cache").exists());
        assertFalse("Code Cache gone", new File(dir, "Code Cache").exists());
        assertFalse("GPUCache gone", new File(dir, "GPUCache").exists());
        assertTrue("the jar stays", new File(dir, "Cookies").isFile());
        assertTrue("Local Storage stays", new File(dir, "Local Storage/leveldb/keep").isFile());
        assertTrue("IndexedDB stays", new File(dir, "IndexedDB/keep").isFile());
        assertTrue("Service Worker stays", new File(dir, "Service Worker/keep").isFile());
        assertTrue("the LIVE profile is untouched", new File(live, "Cache/data_0").isFile());
        String t = tail();
        assertTrue(t, t.contains("profile trim n=5 kept=1 freedBytes="));
    }

    @Test
    public void danglingProfilePrefs_go_liveOnesStay() throws Exception {
        writeText(new File(webviewRoot, "pref_store"),
                "{\"profile\":{\"list\":[{\"name\":\"" + Tab.CONTAINER_PROFILE_PREFIX
                        + "5-diet-1\",\"path\":\"Profile 5\"}],\"counter\":5}}");
        new File(webviewRoot, "Profile 5").mkdirs();
        writeText(new File(dataRoot, "shared_prefs/Profile 5.xml"), "<map/>");     // named: stays
        writeText(new File(dataRoot, "shared_prefs/Profile 99.xml"), "<map/>");    // dangling: goes
        writeText(new File(dataRoot, "shared_prefs/bolt_ai.xml"), "<map/>");       // not a profile: stays

        long freed = Tab.sweepDanglingProfilePrefs(ctx);

        assertTrue(freed >= 4096L);
        assertTrue("the named profile's prefs stay", new File(dataRoot, "shared_prefs/Profile 5.xml").isFile());
        assertFalse("the dangling prefs go", new File(dataRoot, "shared_prefs/Profile 99.xml").exists());
        assertTrue("a non-profile pref file stays", new File(dataRoot, "shared_prefs/bolt_ai.xml").isFile());
        String t = tail();
        assertTrue(t, t.contains("profile prefs sweep removed=1"));
    }

    @Test
    public void filterEviction_builtinListsGo_userListsStay() throws Exception {
        File filters = new File(ctx.getFilesDir(), "filters");
        writeText(new File(filters, "builtin_easylist.txt"), "a".repeat(50_000));
        writeText(new File(filters, "builtin_easyprivacy.txt"), "b".repeat(50_000));
        writeText(new File(filters, "custom_user_list.txt"), "! mine");
        writeText(new File(filters, "sitefix.txt"), "! site fix");

        long bytes = com.bolt.browser.adblock.FilterEngine.downloadedListsBytes(ctx);
        assertTrue(bytes >= 100_000L);

        long freed = com.bolt.browser.adblock.FilterEngine.evictDownloadedLists(ctx);

        assertTrue(freed >= 100_000L);
        assertFalse(new File(filters, "builtin_easylist.txt").exists());
        assertFalse(new File(filters, "builtin_easyprivacy.txt").exists());
        assertTrue("the user's own list NEVER goes", new File(filters, "custom_user_list.txt").isFile());
        assertTrue("the site fix NEVER goes", new File(filters, "sitefix.txt").isFile());
        assertEquals(0L, com.bolt.browser.adblock.FilterEngine.downloadedListsBytes(ctx));
        String t = tail();
        assertTrue(t, t.contains("filters evict files=2 freedBytes="));
    }
}
