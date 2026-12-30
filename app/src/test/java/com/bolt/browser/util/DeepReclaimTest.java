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

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta106 (P1.4) — THE ONE-TIME DEEP RECLAIM probes. Against REAL
 * dirs: the pass evicts cache-class (an old UNTRACKED "Profile <n>" dir,
 * Chromium crash dumps, snapshots over the 20-file cap) and NEVER touches the
 * user's data (the password vault, the session files, a REFERENCED profile);
 * the line `storage deepReclaim freedMB=… items=…` lands with its
 * before/after breakdowns; runOnce is once per versionCode.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class DeepReclaimTest {

    private Context ctx;
    private File dataRoot;
    private File webviewRoot;
    private File files;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        dataRoot = ctx.getFilesDir().getParentFile();
        webviewRoot = new File(dataRoot, "app_webview");
        files = ctx.getFilesDir();
        for (String d : new String[]{"app_webview", "cache", "code_cache", "switch_snaps", "filters"}) {
            deleteRecursively(new File(dataRoot, d));
            deleteRecursively(new File(files, d));
        }
        deleteRecursively(new File(files, "tabs.json"));
        deleteRecursively(new File(files, "workspaces.json"));
        ctx.getSharedPreferences("bolt_deep_reclaim", Context.MODE_PRIVATE).edit().clear().commit();
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE).edit().clear().commit();
        // Prefs.instance is a static singleton: under Robolectric it outlives every
        // test's Application (the beta104 flake's sibling — the probe would have
        // pruned the FIRST test's data dir); rebind it to THIS test's app
        try {
            java.lang.reflect.Field pf = Prefs.class.getDeclaredField("instance");
            pf.setAccessible(true);
            pf.set(null, null);
        } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
            java.lang.reflect.Field q = Diag.class.getDeclaredField("PENDING");
            q.setAccessible(true);
            ((java.util.Collection<?>) q.get(null)).clear();
        } catch (Throwable ignored) {}
    }

    @After
    public void tearDown() throws Exception {
        try {
            java.lang.reflect.Field pf = Prefs.class.getDeclaredField("instance");
            pf.setAccessible(true);
            pf.set(null, null);
        } catch (Throwable ignored) {}
        joinThread("bolt-deep-reclaim");
        joinThread("bolt-cache-exit");
        joinThread("bolt-storage-truth");
    }

    private static void joinThread(String name) throws InterruptedException {
        long deadline = System.currentTimeMillis() + 10000L;
        while (System.currentTimeMillis() < deadline) {
            Thread live = null;
            for (Thread t : Thread.getAllStackTraces().keySet()) {
                if (name.equals(t.getName()) && t.isAlive()) { live = t; break; }
            }
            if (live == null) return;
            org.robolectric.shadows.ShadowLooper.idleMainLooper();
            live.join(80L);
        }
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

    private String tail() {
        Diag.flush(ctx);
        return Diag.tail(ctx, 200000);
    }

    @Test
    public void run_evictsCacheClass_neverTheUsersData() throws Exception {
        long now = System.currentTimeMillis();
        // the user's data — must survive untouched
        writeText(new File(files, "passwords.dat"), "the-vault");
        writeText(new File(files, "passwords.index.json"), "{}");
        writeText(new File(files, "tabs.json"),
                "[{\"url\":\"https://example.com/\",\"cpn\":\"bolt-cv2-5-deep-1\",\"pid\":5}]");
        writeText(new File(files, "filters/custom_user_list.txt"), "! a user's own list");
        // a REFERENCED container profile (the saved tab names it): stays
        writeText(new File(webviewRoot, "Profile 5/Cookies"), "jar");
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE)
                .edit().putString("bolt-cv2-5-deep-1", "app_webview/Profile 5").commit();
        // Chromium's registry (NESTED), listing the referenced profile — a
        // readable registry is the sweep's precondition for untracked dirs
        writeText(new File(webviewRoot, "pref_store"),
                "{\"profile\":{\"list\":[{\"name\":\"bolt-cv2-5-deep-1\",\"path\":\"Profile 5\"}],\"counter\":9}}");
        // an old UNTRACKED profile dir (the beta104-era corpse): goes
        File corpse = new File(webviewRoot, "Profile 9");
        writeText(new File(corpse, "Cookies"), "dead-jar");
        assertTrue(corpse.setLastModified(now - 3_600_000L));
        // crash dumps: go
        File dump = new File(webviewRoot, "Crashpad/attachments/a.dmp");
        writeText(dump, "minidump-bytes");
        // 25 snapshots: the oldest 5 go
        File snaps = new File(files, "switch_snaps");
        for (int i = 0; i < 25; i++) {
            File s = new File(snaps, "snap" + i + ".jpg");
            writeText(s, "jpeg");
            assertTrue(s.setLastModified(now - (30 - i) * 60_000L));
        }

        long[] r = DeepReclaim.run(ctx);

        String t = tail();
        assertTrue(t, t.contains("storage deepReclaim freedMB="));
        assertTrue(t, t.contains("storage breakdown phase=deepReclaim-before"));
        assertTrue(t, t.contains("storage breakdown phase=deepReclaim-after"));
        assertFalse("the untracked corpse goes", corpse.exists());
        assertFalse("crash dumps go", dump.exists());
        assertEquals("snapshots capped at 20", 20, snaps.listFiles().length);
        assertTrue("the user's vault stays", new File(files, "passwords.dat").exists());
        assertTrue(new File(files, "passwords.index.json").exists());
        assertTrue(new File(files, "tabs.json").exists());
        assertTrue("the user's own list stays", new File(files, "filters/custom_user_list.txt").exists());
        assertTrue("a referenced profile stays | children=" + java.util.Arrays.toString(webviewRoot.list())
                + " | " + tail().substring(Math.max(0, tail().length() - 900)),
                new File(webviewRoot, "Profile 5/Cookies").exists());
        assertTrue("the newest snapshot stays", new File(snaps, "snap24.jpg").exists());
        assertFalse("the oldest snapshot went", new File(snaps, "snap0.jpg").exists());
        assertTrue(r[0] >= 0L);
    }

    @Test
    public void runOnce_isOncePerVersionCode() throws Exception {
        DeepReclaim.runOnce(ctx);
        joinThread("bolt-deep-reclaim");
        int done = ctx.getSharedPreferences("bolt_deep_reclaim", Context.MODE_PRIVATE).getInt("done_vc", 0);
        assertTrue("the flag is written", done > 0);
        String t = tail();
        int n = count(t, "storage deepReclaim freedMB=");

        DeepReclaim.runOnce(ctx);           // the same version again: nothing runs
        joinThread("bolt-deep-reclaim");
        assertEquals("no second pass for the same versionCode", n, count(tail(), "storage deepReclaim freedMB="));
    }

    private static int count(String hay, String needle) {
        int n = 0, i = hay.indexOf(needle);
        while (i >= 0) { n++; i = hay.indexOf(needle, i + 1); }
        return n;
    }
}
