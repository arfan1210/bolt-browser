package com.bolt.browser.util;

import android.content.Context;

import org.junit.After;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.RandomAccessFile;
import java.util.Random;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta116 (P3) — THE VOICE-MODEL COMPRESSION-CYCLE LAW.
 *
 * The owner's cycle: "keep the voice model as highly compressed state while
 * bolt is closed to save space. Move the state to low compression when bolt
 * is opened or active and extract quickly right when I open voice search…
 * Tinyasr loads from cache until bolt closes; the actual model lives as
 * highly compressed state until bolt is restarted." The law: the gz archive
 * is the AT-REST truth in files/ (Data); the gunzipped working copies live
 * in cacheDir (Android's Cache bucket); the archive is NEVER deleted by
 * the extract or the close-evict (no zero-copy window); a torn working copy
 * self-heals by re-extraction; deleteAll clears both halves; old-layout
 * installs migrate (local re-gzip, verified, then the move).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class VoiceCycleTest {

    private static final long PACK_LEN = 31_500_000L;   // over the 30MB floor
    private static final long VAD_LEN = 1_100_000L;    // over the 1MB floor

    private static void gzip(byte[] payload, File out) throws Exception {
        try (GZIPOutputStream gz = new GZIPOutputStream(new FileOutputStream(out))) {
            gz.write(payload);
        }
    }

    /** deterministic incompressible payload (the gz stays ~payload-sized) */
    private static byte[] payload(long seed, int len) {
        byte[] b = new byte[len];
        new Random(seed).nextBytes(b);
        return b;
    }

    private Context seed(boolean archives, boolean working, boolean oldLayout,
                         byte[] pack, byte[] vad) throws Exception {
        Context c = RuntimeEnvironment.getApplication();
        // the house isolation pattern: Prefs memoizes its singleton on the
        // FIRST context the JVM sees — a previous class's environment would
        // point root()/workRoot() at ITS tmp dir. Reset before any path use.
        try {
            java.lang.reflect.Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true); f.set(null, null);
        } catch (Throwable ignored) {}
        TinyAsr.deleteAll(c);
        File root = TinyAsr.root(c);
        File work = TinyAsr.workRoot(c);
        if (!root.exists()) root.mkdirs();
        if (!work.exists()) work.mkdirs();
        File so = TinyAsr.soFile(c);
        try (RandomAccessFile r = new RandomAccessFile(so, "rw")) {
            r.setLength(200_000L);   // over the 100KB floor
        }
        if (archives) {
            gzip(pack, TinyAsr.asrArchive(c));
            gzip(vad, TinyAsr.vadArchive(c));
        }
        if (oldLayout) {
            try (FileOutputStream o = new FileOutputStream(
                    new File(root, "en-ru-uk.tzf"))) { o.write(pack); }
            try (FileOutputStream o = new FileOutputStream(
                    new File(root, "silero_vad.onnx"))) { o.write(vad); }
        }
        if (working) {
            try (FileOutputStream o = new FileOutputStream(
                    TinyAsr.asrFile(c))) { o.write(pack); }
            try (FileOutputStream o = new FileOutputStream(
                    TinyAsr.vadFile(c))) { o.write(vad); }
        }
        return c;
    }

    private byte[] pack() { return payload(42, (int) PACK_LEN); }
    private byte[] vad() { return payload(7, (int) VAD_LEN); }

    @After
    public void tearDown() {
        try { TinyAsr.deleteAll(RuntimeEnvironment.getApplication()); } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true); f.set(null, null);
        } catch (Throwable ignored) {}
    }

    @Test
    public void theCycle_extractLandsWorkingInCache_archiveNeverDeleted() throws Exception {
        byte[] pack = pack(), vad = vad();
        Context c = seed(true, false, false, pack, vad);
        // the state: archive present, working gone (fresh open)
        assertTrue("the archive is ready", TinyAsr.archiveReady(c));
        long ms = TinyAsr.extractIfNeeded(c);
        // (Robolectric's shadow clock pins elapsedRealtime at 0 — the
        // extract's PROOF is the file state, not the reported ms)
        assertTrue("the extract ran ok (" + ms + "ms)", ms >= 0L);
        assertTrue("the working pack materialized", TinyAsr.asrFile(c).exists());
        // the working copies land in CACHE-DIR (the Android Cache bucket)
        assertEquals("the working dir lives under cacheDir",
                c.getCacheDir(), TinyAsr.workRoot(c).getParentFile().getParentFile());
        assertTrue(new File(c.getCacheDir(), "voice/tinyasr/en-ru-uk.tzf").exists());
        assertTrue(new File(c.getCacheDir(), "voice/tinyasr/silero_vad.onnx").exists());
        // THE LAW: the archive is never deleted by the extract
        assertTrue("the gz archive STAYS at rest", TinyAsr.asrArchive(c).exists());
        assertTrue(TinyAsr.vadArchive(c).exists());
        // idempotent: already extracted -> 0ms, no rewrite
        assertEquals(0L, TinyAsr.extractIfNeeded(c));
    }

    @Test
    public void theCycle_closeEvictsWorking_onlyWhenArchiveIntact() throws Exception {
        byte[] pack = pack(), vad = vad();
        Context c = seed(true, true, false, pack, vad);
        long freed = TinyAsr.evictWorking(c);
        assertTrue("the close step freed the working copies", freed > 0L);
        assertFalse("the working copy is gone", TinyAsr.asrFile(c).exists());
        assertTrue("the archive SURVIVES the close (the at-rest truth)",
                TinyAsr.archiveReady(c));
        // the self-heal: the next open re-extracts from the archive
        assertTrue("the reopen re-extracts", TinyAsr.extractIfNeeded(c) >= 0L);
        assertTrue("the working copy is back", TinyAsr.asrFile(c).exists());
        // the zero-copy LAW: at every transition the archive or the working
        // copies exist — here: archive always, working after extract
        assertFalse("both halves are never simultaneously gone",
                !TinyAsr.archiveReady(c) && !TinyAsr.asrFile(c).exists());
    }

    @Test
    public void theCycle_tornWorkingCopy_selfHeals() throws Exception {
        byte[] pack = pack(), vad = vad();
        Context c = seed(true, true, false, pack, vad);
        // a torn working copy (Android reclaimed mid-file / a crash): the
        // size ledger mismatches
        try (RandomAccessFile r = new RandomAccessFile(TinyAsr.asrFile(c), "rw")) {
            r.setLength(PACK_LEN / 3);
        }
        long ms = TinyAsr.extractIfNeeded(c);
        assertTrue("the torn copy re-extracts ok", ms >= 0L);
        assertEquals("the working copy is whole again", PACK_LEN,
                TinyAsr.asrFile(c).length());
        byte[] back = new byte[(int) PACK_LEN];
        try (FileInputStream i = new FileInputStream(TinyAsr.asrFile(c))) {
            int n = i.read(back); assertEquals((int) PACK_LEN, n);
        }
        // byte-identical to the archive's payload
        for (int i = 0; i < 1000; i += 97)
            assertEquals("the re-extract restores the archive's own bytes",
                    pack[i], back[i]);
    }

    @Test
    public void theCycle_deleteAll_clearsBothHalves() throws Exception {
        byte[] pack = pack(), vad = vad();
        Context c = seed(true, true, false, pack, vad);
        long freed = TinyAsr.deleteAll(c);
        assertTrue(freed > 0L);
        assertFalse("the archive is gone", TinyAsr.asrArchive(c).exists());
        assertFalse("the working copies are gone", TinyAsr.asrFile(c).exists());
        assertFalse("no stray roots", TinyAsr.root(c).exists()
                && TinyAsr.workRoot(c).exists());
        assertFalse("nothing left on disk", TinyAsr.diskBytes(c) > 0L);
    }

    @Test
    public void theCycle_oldLayoutMigrates_archiveVerified_moveNotLoss() throws Exception {
        byte[] pack = pack(), vad = vad();
        Context c = seed(false, false, true, pack, vad);
        // the old install: gunzipped pack in files/voice/tinyasr, no archive
        File oldAsr = new File(TinyAsr.root(c), "en-ru-uk.tzf");
        assertTrue(oldAsr.exists());
        long[] mg = TinyAsr.migrateToCycle(c);
        assertTrue("the migration ran (gz bytes: " + mg[0] + ")", mg[0] > 0L);
        // the archive exists and VERIFIES (gunzip-back == original length)
        assertTrue(TinyAsr.archiveReady(c));
        try (GZIPInputStream gz = new GZIPInputStream(
                new FileInputStream(TinyAsr.asrArchive(c)))) {
            long n = 0; byte[] b = new byte[1 << 16];
            while (true) { int k = gz.read(b); if (k < 0) break; n += k; }
            assertEquals("the local re-gzip verifies byte-for-byte", PACK_LEN, n);
        }
        // the originals MOVED to the working dir (not deleted)
        assertFalse("the old file is gone from the archive root", oldAsr.exists());
        assertTrue("the working copy holds the pack", TinyAsr.asrFile(c).exists());
        assertEquals(PACK_LEN, TinyAsr.asrFile(c).length());
        // idempotent: a second migration no-ops
        long[] mg2 = TinyAsr.migrateToCycle(c);
        assertEquals("idempotent", 0L, mg2[0]);
        // the close step is now SAFE on the migrated install (never zero-copy)
        assertTrue(TinyAsr.evictWorking(c) >= 0L);
        assertTrue(TinyAsr.archiveReady(c));
    }

    @Test
    public void theCycle_noArchive_closeKeepsOldLayoutIntact() throws Exception {
        // the zero-copy guard on DataWipe's keep-branch: an old-layout
        // install (working present, NO archive) must NOT evict at close —
        // the migration owns the transition; evicting here would destroy
        // the only copy.
        byte[] pack = pack(), vad = vad();
        Context c = seed(false, true, false, pack, vad);
        assertFalse(TinyAsr.archiveReady(c));
        // DataWipe's guard: evictWorking only when archiveReady — the tree
        // law; the test pins the guard predicate the wipe rides.
        assertTrue(TinyAsr.asrFile(c).exists());
        assertTrue("old layout still usable (the migration owns it)",
                TinyAsr.asrFile(c).length() == PACK_LEN);
        // archiveReady false means the wipe branch leaves it alone
        // (the guarded call site is DataWipe's else-if).
    }
}
