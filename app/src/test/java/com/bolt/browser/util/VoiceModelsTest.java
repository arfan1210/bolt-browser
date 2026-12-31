package com.bolt.browser.util;

import android.content.Context;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileWriter;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta108 — THE VOICE-MODEL SETTINGS TRUTH + STORAGE DIET probes.
 * v1.4.37-beta113 (P2) — the moonshine engines are RETIRED: the first three
 * probes became the MOONSHINE PURGE + the pref migration + the TinyASR
 * default (TinyAsr.purgeMoonshine / migrateLegacyVoicePrefs / keepModels).
 * Against REAL dirs:
 *  - THE ONE-ACTIVE-TIER LAW: the active tier (default: moonshine-base —
 *    the brief guessed tiny; the code says base) is never touched by the
 *    unused-tier evict; the other tier goes whole;
 *  - per-model delete frees that tier only; Delete-all frees both;
 *  - the keep toggle defaults OFF (the net-loadable default) and persists;
 *  - the favicon budget is 1 MB and the store's own LRU applies it to an
 *    existing over-budget dir;
 *  - prefsTop names long/odd names (sanitized, never skipped) and the line
 *    carries the share the list cannot explain; no_backup is its own class;
 *  - the dangling-prefs sweep understands Chromium's prefixed per-profile
 *    prefs file names.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class VoiceModelsTest {

    private Context ctx;
    private File dataRoot;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        dataRoot = ctx.getFilesDir().getParentFile();
        deleteRecursively(new File(ctx.getFilesDir(), "voicemodels"));
        deleteRecursively(new File(ctx.getFilesDir(), "favicons"));
        deleteRecursively(new File(dataRoot, "shared_prefs"));
        deleteRecursively(new File(dataRoot, "no_backup"));
        deleteRecursively(new File(dataRoot, "app_webview"));
        deleteRecursively(new File(ctx.getFilesDir(), "prefs.json"));
        resetStatics();
        Prefs.get(ctx).set("keepVoiceModels", false);
        Prefs.get(ctx).set("voiceModel", 0);
    }

    @After
    public void tearDown() throws Exception {
        resetStatics();
    }

    private static void resetStatics() {
        try {
            java.lang.reflect.Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true);
            f.set(null, null);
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
        byte[] chunk = new byte[8192];
        java.io.FileOutputStream o = new java.io.FileOutputStream(f);
        int left = n;
        while (left > 0) { int k = Math.min(left, chunk.length); o.write(chunk, 0, k); left -= k; }
        o.close();
    }

    private String tail() {
        Diag.flush(ctx);
        return Diag.tail(ctx, 200000);
    }

    private void seedTiers() throws Exception {
        writeBytes(new File(ctx.getFilesDir(), "voicemodels/moonshine-base-ONNX/onnx/enc.onnx"), 300_000);
        writeBytes(new File(ctx.getFilesDir(), "voicemodels/moonshine-tiny-ONNX/onnx/enc.onnx"), 120_000);
    }

    @Test
    public void moonshinePurge_deletesEveryMoonshineFile_includingCorrupted() throws Exception {
        seedTiers();
        // the owner's corrupted model: unreadable/partial files ride the
        // same recursive delete (the walk counts them, the delete removes
        // them — no readiness check can strand a retired engine's files).
        writeBytes(new File(ctx.getFilesDir(), "voicemodels/moonshine-base-ONNX/onnx/partial.bin"), 40_000);
        assertEquals("two tier dirs (the corrupted file nests inside base)",
                2, new java.io.File(ctx.getFilesDir(), "voicemodels").listFiles().length);

        long freed = TinyAsr.purgeMoonshine(ctx);

        assertTrue("both tiers + the corrupted file left (" + freed + ")", freed >= 460_000L);
        assertFalse("the whole moonshine tree is gone",
                new File(ctx.getFilesDir(), "voicemodels").exists());
        assertEquals("the purge is idempotent", 0L, TinyAsr.purgeMoonshine(ctx));
    }

    @Test
    public void legacyVoicePrefs_migrateToTheTinyAsrDefault() throws Exception {
        Prefs.get(ctx).set("voiceBackend", "moonshine");
        Prefs.get(ctx).set("voiceModel", 1);
        Prefs.get(ctx).set("voiceEngine", "bolt");

        int migrated = TinyAsr.migrateLegacyVoicePrefs(ctx);

        assertEquals("three legacy pins migrated", 3, migrated);
        assertTrue("the default backend is TinyASR (the owner: 'Make TinyASR the "
                + "recommended one')", TinyAsr.isActive(ctx));
        assertFalse("a stale 'moonshine' pin can never route the retired lane",
                Prefs.get(ctx).s("voiceBackend", "tinyasr") == "moonshine");
        assertEquals("the migration is idempotent", 0, TinyAsr.migrateLegacyVoicePrefs(ctx));
        assertTrue("a FRESH install reads the TinyASR default",
                TinyAsr.isActive(RuntimeEnvironment.getApplication()));
    }

    @Test
    public void keepToggle_defaultsOff_andPersists() throws Exception {
        assertFalse("the net-loadable default: models evict at close", TinyAsr.keepModels(ctx));
        TinyAsr.setKeepModels(ctx, true);
        assertTrue(TinyAsr.keepModels(ctx));
        TinyAsr.setKeepModels(ctx, false);
        assertFalse(TinyAsr.keepModels(ctx));
    }

    @Test
    public void faviconBudget_isOneMegabyte_theStoresOwnLruAppliesIt() throws Exception {
        assertEquals(1024L * 1024L, FaviconStore.MAX_BYTES);
        File dir = new File(ctx.getFilesDir(), "favicons");
        long now = System.currentTimeMillis();
        for (int i = 0; i < 30; i++) {
            File f = new File(dir, "host" + i + ".png");
            writeBytes(f, 50_000);
            assertTrue(f.setLastModified(now - (30 - i) * 60_000L));   // host0 = oldest
        }
        long before = 0L;
        for (File f : dir.listFiles()) before += StorageTruth.nodeBytes(f);

        long freed = FaviconStore.sweepOverBudget(ctx);

        assertTrue("over the cap: something left (" + freed + ")", freed > 0L);
        long after = 0L;
        for (File f : dir.listFiles()) after += StorageTruth.nodeBytes(f);
        assertTrue("under 1 MB after the sweep: " + after, after <= 1024L * 1024L);
        assertEquals(before - after, freed);
        assertFalse("the OLDEST icon goes first", new File(dir, "host0.png").exists());
        assertTrue("the NEWEST icon stays", new File(dir, "host29.png").exists());
        assertEquals("idempotent: a second sweep frees nothing", 0L, FaviconStore.sweepOverBudget(ctx));
    }

    @Test
    public void prefsTop_namesLongAndOddNames_andTheLineCarriesTheRest() throws Exception {
        // a name longer than the old 48-char window (beta107 skipped it whole)
        String longName = "com.bolt.browser_app_webview_boltinc_Profile_123_preferences_file";
        writeBytes(new File(dataRoot, "shared_prefs/" + longName + ".xml"), 300_000);
        writeBytes(new File(dataRoot, "shared_prefs/bolt_dark_verdicts.xml"), 12_000);
        writeBytes(new File(dataRoot, "no_backup/some.library/state.bin"), 400_000);
        writeText(new File(ctx.getFilesDir(), "tabs.json"), "[]");

        StorageTruth.Snap s = StorageTruth.measure(ctx, 2000L);
        String l = StorageTruth.line("startup", s);

        assertTrue(s.getPrefsTop(), s.getPrefsTop().startsWith("com.bolt.browser_app_webview_boltinc_P"));
        assertTrue("cut to 40 + …", s.getPrefsTop().contains("…"));
        assertEquals(2, s.getPrefsFiles());
        assertTrue("the unexplained share is small when the list names the bulk: " + s.getPrefsRest(),
                s.getPrefsRest() < 4096L);
        assertTrue(l, l.contains(" prefsFiles=2") && l.contains(" prefsRest=") && l.contains(" prefsTop="));
        assertTrue("no_backup is its own class, never folded into prefs",
                (long) s.getCat().get("noBackup") >= 400_000L && (long) s.getCat().get("prefs") < 330_000L);
        assertTrue(l, l.contains(" noBackup=") && l.contains(" noBackupTop=some.library="));
        assertFalse(l, l.contains("/"));          // privacy-safe: names, never paths
    }

    @Test
    public void danglingPrefsSweep_understandsPrefixedProfileNames() throws Exception {
        File root = new File(dataRoot, "app_webview");
        writeText(new File(root, "pref_store"),
                "{\"profile\":{\"list\":[{\"name\":\"bolt-cv2-5-x\",\"path\":\"Profile 5\"}],\"counter\":5}}");
        new File(root, "Profile 5").mkdirs();
        writeText(new File(dataRoot, "shared_prefs/com.bolt.browser_app_webview_Profile 5.xml"), "<map/>");
        writeText(new File(dataRoot, "shared_prefs/com.bolt.browser_app_webview_Profile 99.xml"), "<map/>");
        writeText(new File(dataRoot, "shared_prefs/bolt_ai.xml"), "<map/>");

        long freed = com.bolt.browser.core.Tab.sweepDanglingProfilePrefs(ctx);

        assertTrue(freed > 0L);
        assertTrue("a REGISTERED profile's prefs stay (any prefix)",
                new File(dataRoot, "shared_prefs/com.bolt.browser_app_webview_Profile 5.xml").isFile());
        assertFalse("the dangling one goes",
                new File(dataRoot, "shared_prefs/com.bolt.browser_app_webview_Profile 99.xml").exists());
        assertTrue(new File(dataRoot, "shared_prefs/bolt_ai.xml").isFile());
    }

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        FileWriter w = new FileWriter(f);
        w.write(s);
        w.close();
    }
}
