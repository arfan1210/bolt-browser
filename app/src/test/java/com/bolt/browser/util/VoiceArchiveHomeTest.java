package com.bolt.browser.util;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.os.CancellationSignal;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowContentResolver;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.security.MessageDigest;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Random;
import java.util.zip.GZIPOutputStream;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta117 (P3, zai-2) — THE VOICE ARCHIVE'S PUBLIC HOME LAW.
 *
 * The owner (d): the archive (the gz's) must stop costing app data —
 * "compress to sub 5mb and keep that only in app data… otherwise
 * doubling app size with cache is useless just to save 4mb in app data".
 * The measured verdict (voice_compress_evidence.md, twice, independent):
 * sub-5MB is impossible without re-quantizing (forbidden) — so the honest
 * superior variant ships: the gz archives live in public Download/BoltVoice
 * (MediaStore.Downloads — survives Clear data; ~0 MB of app Data at
 * rest), the working copies stay cache-only-while-running. This test
 * drives the REAL MediaStore door through the house FakeMediaProvider
 * (the beta116 OfflineStoreMigrationTest pattern — attachInfo with a real
 * ProviderInfo so openInputStream/openOutputStream exercise real
 * ContentResolver routing + real streams):
 *   1. the RELOCATION: legacy files/ gz's move out — write-verified
 *      (byte + read-back + sha) and only then the source dies
 *      (move-verify-drop; a failed verify keeps the legacy home working —
 *      never a zero-copy state);
 *   2. the ADOPTION DOOR: Clear data wiped the keep pref while the
 *      BoltVoice pair survived — the orphan is adopted (keep ON), never
 *      re-downloaded; a pref that EXISTS is the user's choice, never
 *      overwritten; a mismatched pair is not adopted;
 *   3. the TWO-HOME read: a BoltVoice-only install extracts the working
 *      copies with no legacy files at all;
 *   4. deleteAll clears ALL homes (the BoltVoice rows + legacy + working).
 * The synthetic "pinned" identities here are the GZ bodies' own bytes
 * (the real PACK_SHA/VAD_SHA ride the no-arg production doors — the law
 * is identical, only the identity constants differ).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class VoiceArchiveHomeTest {

    // the synthetic payloads (incompressible random — the gz ~= payload)
    private static final long SYN_PACK = 31_500_000L;   // over the 30MB floor
    private static final long SYN_VAD = 1_100_000L;      // over the 1MB floor

    /** the in-test media provider (the beta116 house pattern). */
    public static class FakeMediaProvider extends ContentProvider {
        long nextId = 1;
        final Context ctx;
        final Map<Long, ContentValues> rows = new LinkedHashMap<>();
        final Map<Long, File> blobs = new LinkedHashMap<>();

        FakeMediaProvider(Context c) { ctx = c; }

        @Override public boolean onCreate() { return true; }

        @Override public Cursor query(Uri uri, String[] projection, String selection,
                String[] selectionArgs, String sortOrder) {
            String[] proj = projection != null ? projection : new String[]{"_id"};
            android.database.MatrixCursor c = new android.database.MatrixCursor(proj);
            for (Map.Entry<Long, ContentValues> en : rows.entrySet()) {
                Object[] vals = new Object[proj.length];
                for (int i = 0; i < proj.length; i++) {
                    String k = proj[i];
                    if ("_id".equals(k)) vals[i] = en.getKey();
                    else if ("_display_name".equals(k)) vals[i] = en.getValue().getAsString("_display_name");
                    else if ("_size".equals(k)) vals[i] = blobOf(en.getKey()).length();
                    else if ("relative_path".equals(k)) vals[i] = en.getValue().getAsString("relative_path");
                    else if ("is_pending".equals(k)) vals[i] = en.getValue().getAsInteger("is_pending");
                }
                c.addRow(vals);
            }
            return c;
        }

        @Override public Uri insert(Uri uri, ContentValues values) {
            long id = nextId++;
            ContentValues row = new ContentValues(values);
            rows.put(id, row);
            try {
                File f = new File(ctx.getCacheDir(), "fake-media-" + id);
                blobs.put(id, f);
            } catch (Throwable ignored) {}
            return Uri.withAppendedPath(uri, String.valueOf(id));
        }

        @Override public int update(Uri uri, ContentValues values, String selection,
                String[] selectionArgs) {
            try {
                long id = Long.parseLong(uri.getLastPathSegment());
                ContentValues row = rows.get(id);
                if (row == null) return 0;
                row.putAll(values);
                return 1;
            } catch (Throwable t) { return 0; }
        }

        @Override public int delete(Uri uri, String selection, String[] selectionArgs) {
            try {
                long id = Long.parseLong(uri.getLastPathSegment());
                rows.remove(id);
                File b = blobs.remove(id);
                if (b != null) try { //noinspection ResultOfMethodCallIgnored
                    b.delete(); } catch (Throwable ignored) {}
                return 1;
            } catch (Throwable t) { return 0; }
        }

        @Override public String getType(Uri uri) { return VoiceArchiveStore.MIME; }

        @Override public ParcelFileDescriptor openFile(Uri uri, String mode) {
            try {
                long id = Long.parseLong(uri.getLastPathSegment());
                File f = blobOf(id);
                if (!f.exists()) try { //noinspection ResultOfMethodCallIgnored
                        f.createNewFile(); } catch (Throwable ignored) {}
                int m = "r".equals(mode) ? ParcelFileDescriptor.MODE_READ_ONLY
                        : ParcelFileDescriptor.MODE_READ_WRITE
                                | ParcelFileDescriptor.MODE_CREATE
                                | ParcelFileDescriptor.MODE_TRUNCATE;
                return ParcelFileDescriptor.open(f, m);
            } catch (Throwable t) { return null; }
        }

        @Override public ParcelFileDescriptor openFile(Uri uri, String mode,
                CancellationSignal signal) { return openFile(uri, mode); }

        @Override public android.content.res.AssetFileDescriptor openAssetFile(Uri uri, String mode) {
            ParcelFileDescriptor pfd = openFile(uri, mode);
            try {
                return pfd != null
                        ? new android.content.res.AssetFileDescriptor(pfd, 0, -1) : null;
            } catch (Throwable t) { return null; }
        }

        @Override public android.content.res.AssetFileDescriptor openAssetFile(Uri uri, String mode,
                CancellationSignal signal) { return openAssetFile(uri, mode); }

        private File blobOf(long id) {
            File f = blobs.get(id);
            return f != null ? f : new File(ctx.getCacheDir(), "fake-media-" + id);
        }
    }

    private Context ctx;
    private FakeMediaProvider media;

    private static byte[] payload(long seed, int len) {
        byte[] b = new byte[len];
        new Random(seed).nextBytes(b);
        return b;
    }

    private static void gzipBytes(byte[] p, File out) throws Exception {
        try (GZIPOutputStream gz = new GZIPOutputStream(new FileOutputStream(out))) {
            gz.write(p);
        }
    }

    private static String sha256(File f) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        try (InputStream i = new FileInputStream(f)) {
            byte[] buf = new byte[1 << 16];
            while (true) {
                int n = i.read(buf);
                if (n < 0) break;
                if (n > 0) md.update(buf, 0, n);
            }
        }
        StringBuilder sb = new StringBuilder();
        for (byte b : md.digest()) sb.append(String.format("%02x", b & 0xff));
        return sb.toString();
    }

    private static void resetPrefs() {
        try {
            java.lang.reflect.Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true); f.set(null, null);
        } catch (Throwable ignored) {}
    }

    @Before
    public void setUp() throws Exception {
        ctx = RuntimeEnvironment.getApplication();
        resetPrefs();
        TinyAsr.deleteAll(ctx);
        media = new FakeMediaProvider(ctx);
        try {
            android.content.pm.ProviderInfo pi = new android.content.pm.ProviderInfo();
            pi.authority = "media";
            pi.exported = true;
            pi.grantUriPermissions = true;
            media.attachInfo(ctx, pi);
        } catch (Throwable ignored) {}
        ShadowContentResolver.registerProviderInternal("media", media);
        // the engine .so floor (archiveReady's third leg)
        File root = TinyAsr.root(ctx);
        if (!root.exists()) root.mkdirs();
        try (java.io.RandomAccessFile r = new java.io.RandomAccessFile(
                TinyAsr.soFile(ctx), "rw")) { r.setLength(200_000L); }
    }

    @After
    public void tearDown() {
        try { TinyAsr.deleteAll(RuntimeEnvironment.getApplication()); } catch (Throwable ignored) {}
        resetPrefs();
    }

    /** LAW 1: the relocation moves the legacy gz's OUT to BoltVoice,
     *  write-verified (byte + read-back + sha) — and ONLY THEN the legacy
     *  file dies (move-verify-drop; never a zero-copy state). */
    @Test
    public void relocation_movesLegacyOut_verifiedThenDropped_isIdempotent() throws Exception {
        gzipBytes(payload(42, (int) SYN_PACK), TinyAsr.asrArchive(ctx));
        gzipBytes(payload(7, (int) SYN_VAD), TinyAsr.vadArchive(ctx));
        long pGzLen = TinyAsr.asrArchive(ctx).length();
        long vGzLen = TinyAsr.vadArchive(ctx).length();
        String pGzSha = sha256(TinyAsr.asrArchive(ctx));
        String vGzSha = sha256(TinyAsr.vadArchive(ctx));
        assertTrue("the legacy install is ready", TinyAsr.archiveReady(ctx));

        long moved = TinyAsr.relocateArchiveHome(ctx, pGzLen, pGzSha, vGzLen, vGzSha);
        assertTrue("bytes moved out (" + moved + ")", moved > 0L);
        assertEquals("the full pair moved", pGzLen + vGzLen, moved);
        assertFalse("the legacy pack gz is GONE", TinyAsr.asrArchive(ctx).exists());
        assertFalse("the legacy vad gz is GONE", TinyAsr.vadArchive(ctx).exists());

        // the home holds BOTH committed rows carrying the pinned bytes
        VoiceArchiveStore.Row asr = VoiceArchiveStore.find(ctx, VoiceArchiveStore.ASR_NAME);
        VoiceArchiveStore.Row vadRow = VoiceArchiveStore.find(ctx, VoiceArchiveStore.VAD_NAME);
        assertNotNull("the BoltVoice pack row exists", asr);
        assertNotNull("the BoltVoice vad row exists", vadRow);
        assertEquals("the row carries the pinned size", pGzLen, asr.size);
        assertEquals(vGzLen, vadRow.size);

        // the two-home read still answers (archiveReady through BoltVoice)
        assertTrue("the archive is ready through the home", TinyAsr.archiveReady(ctx));
        // idempotent: nothing left to move
        assertEquals(0L, TinyAsr.relocateArchiveHome(ctx, pGzLen, pGzSha, vGzLen, vGzSha));
    }

    /** LAW 1b: a FAILED sha verify never drops the legacy file, never
     *  leaves a pending corpse — the legacy home keeps working (never a
     *  zero-copy state). */
    @Test
    public void relocation_failedVerify_keepsLegacy_noCorpse() throws Exception {
        gzipBytes(payload(42, (int) SYN_PACK), TinyAsr.asrArchive(ctx));
        gzipBytes(payload(7, (int) SYN_VAD), TinyAsr.vadArchive(ctx));
        long pGzLen = TinyAsr.asrArchive(ctx).length();
        long vGzLen = TinyAsr.vadArchive(ctx).length();
        String wrongSha = new String(new char[64]).replace('\0', '0'); // 64 chars, not the body's
        long moved = TinyAsr.relocateArchiveHome(ctx, pGzLen, wrongSha, vGzLen, wrongSha);
        assertEquals("nothing moved (the sha verify failed)", 0L, moved);
        assertTrue("the legacy pack gz SURVIVES the failed write", TinyAsr.asrArchive(ctx).exists());
        assertTrue("the legacy vad gz SURVIVES the failed write", TinyAsr.vadArchive(ctx).exists());
        assertNull("no committed row leaked", VoiceArchiveStore.find(ctx,
                VoiceArchiveStore.ASR_NAME));
        assertEquals("no pending corpse row stays", 0, media.rows.size());
        // the legacy home still serves the archive read
        assertTrue(TinyAsr.archiveReady(ctx));
    }

    /** LAW 2: THE ADOPTION DOOR — Clear data wipes the keep pref while the
     *  BoltVoice pair survives; the next start adopts the orphan (keep
     *  ON); an existing pref is never overwritten; a mismatched pair is
     *  not adopted. */
    @Test
    public void adoption_clearDataOrphanIsAdopted_existingPrefNeverOverwritten() throws Exception {
        gzipBytes(payload(42, (int) SYN_PACK), TinyAsr.asrArchive(ctx));
        gzipBytes(payload(7, (int) SYN_VAD), TinyAsr.vadArchive(ctx));
        long pGzLen = TinyAsr.asrArchive(ctx).length();
        long vGzLen = TinyAsr.vadArchive(ctx).length();
        File gz = TinyAsr.asrArchive(ctx);
        File vgz = TinyAsr.vadArchive(ctx);
        assertNotNull(VoiceArchiveStore.writeVerified(ctx, VoiceArchiveStore.ASR_NAME,
                sha256(gz), pGzLen, gz));
        assertNotNull(VoiceArchiveStore.writeVerified(ctx, VoiceArchiveStore.VAD_NAME,
                sha256(vgz), vGzLen, vgz));
        gz.delete();
        vgz.delete();

        // the pref was never written (the clear-data orphan state)
        try { Prefs.get(ctx).remove("keepVoiceModels"); } catch (Throwable ignored) {}
        assertFalse(TinyAsr.keepModels(ctx));
        assertTrue("the orphan is adopted", TinyAsr.adoptOrphanArchive(ctx, pGzLen, vGzLen));
        assertTrue("keep is ON after adoption", TinyAsr.keepModels(ctx));
        // a second run no-ops (the pref exists now — the user's own state)
        assertFalse(TinyAsr.adoptOrphanArchive(ctx, pGzLen, vGzLen));

        // the user's explicit OFF is never overwritten by a stray pair
        TinyAsr.setKeepModels(ctx, false);
        assertFalse(TinyAsr.adoptOrphanArchive(ctx, pGzLen, vGzLen));
        assertFalse(TinyAsr.keepModels(ctx));

        // a mismatched pair is not adopted
        resetPrefs();
        try { Prefs.get(ctx).remove("keepVoiceModels"); } catch (Throwable ignored) {}
        assertFalse(TinyAsr.adoptOrphanArchive(ctx, pGzLen + 1, vGzLen));
        assertFalse(TinyAsr.keepModels(ctx));
    }

    /** LAW 3: THE TWO-HOME READ — a BoltVoice-only install (no legacy
     *  files at all) extracts the working copies from the home. */
    @Test
    public void twoHomeExtract_boltVoiceOnly_noLegacyFiles() throws Exception {
        gzipBytes(payload(42, (int) SYN_PACK), TinyAsr.asrArchive(ctx));
        gzipBytes(payload(7, (int) SYN_VAD), TinyAsr.vadArchive(ctx));
        long pGzLen = TinyAsr.asrArchive(ctx).length();
        long vGzLen = TinyAsr.vadArchive(ctx).length();
        File gz = TinyAsr.asrArchive(ctx);
        File vgz = TinyAsr.vadArchive(ctx);
        assertNotNull(VoiceArchiveStore.writeVerified(ctx, VoiceArchiveStore.ASR_NAME,
                sha256(gz), pGzLen, gz));
        assertNotNull(VoiceArchiveStore.writeVerified(ctx, VoiceArchiveStore.VAD_NAME,
                sha256(vgz), vGzLen, vgz));
        gz.delete();
        vgz.delete();
        assertFalse("no legacy files remain", TinyAsr.asrArchive(ctx).exists());

        assertTrue(TinyAsr.archiveReady(ctx));
        long ms = TinyAsr.extractIfNeeded(ctx);
        assertTrue("the extract ran through the home (" + ms + "ms)", ms >= 0L);
        assertTrue("the working pack materialized", TinyAsr.asrFile(ctx).exists());
        assertEquals("the gunzipped payload is whole", SYN_PACK, TinyAsr.asrFile(ctx).length());
        assertEquals(SYN_VAD, TinyAsr.vadFile(ctx).length());
        // the working copies land in the CACHE bucket
        assertTrue(new File(ctx.getCacheDir(), "voice/tinyasr/en-ru-uk.tzf").exists());
    }

    /** LAW 4: deleteAll clears ALL homes — the BoltVoice rows, the legacy
     *  files, the working copies ("nothing persists" is total). */
    @Test
    public void deleteAll_clearsBoltVoiceRows_legacyAndWorking() throws Exception {
        gzipBytes(payload(42, (int) SYN_PACK), TinyAsr.asrArchive(ctx));
        gzipBytes(payload(7, (int) SYN_VAD), TinyAsr.vadArchive(ctx));
        long pGzLen = TinyAsr.asrArchive(ctx).length();
        long vGzLen = TinyAsr.vadArchive(ctx).length();
        File gz = TinyAsr.asrArchive(ctx);
        File vgz = TinyAsr.vadArchive(ctx);
        assertNotNull(VoiceArchiveStore.writeVerified(ctx, VoiceArchiveStore.ASR_NAME,
                sha256(gz), pGzLen, gz));
        assertNotNull(VoiceArchiveStore.writeVerified(ctx, VoiceArchiveStore.VAD_NAME,
                sha256(vgz), vGzLen, vgz));
        assertTrue(TinyAsr.extractIfNeeded(ctx) >= 0L);

        long freed = TinyAsr.deleteAll(ctx);
        assertTrue("the app-owned halves freed bytes (" + freed + ")", freed > 0L);
        assertNull("the BoltVoice pack row is GONE", VoiceArchiveStore.find(ctx,
                VoiceArchiveStore.ASR_NAME));
        assertNull("the BoltVoice vad row is GONE", VoiceArchiveStore.find(ctx,
                VoiceArchiveStore.VAD_NAME));
        assertFalse(TinyAsr.asrArchive(ctx).exists());
        assertFalse(TinyAsr.asrFile(ctx).exists());
        assertEquals("the home's bytes are 0 after delete", 0L,
                VoiceArchiveStore.archiveBytes(ctx));
    }

    /** the fake provider's openFile hands real descriptors both ways (the
     *  write-verified law exercises real streams) — the sanity law the
     *  other five ride on. */
    @Test
    public void fakeProvider_streamsBothWays() throws Exception {
        byte[] p = payload(99, 4096);
        File f = new File(ctx.getCacheDir(), "fake-probe-src");
        try (OutputStream o = new FileOutputStream(f)) { o.write(p); }
        Uri u = VoiceArchiveStore.writeVerified(ctx, "probe.tzf.gz",
                sha256(f), 4096L, f);
        assertNotNull(u);
        VoiceArchiveStore.Row row = VoiceArchiveStore.find(ctx, "probe.tzf.gz");
        assertNotNull(row);
        assertEquals(4096L, row.size);
        byte[] back = new byte[4096];
        try (InputStream i = ctx.getContentResolver().openInputStream(row.uri)) {
            int n = i.read(back);
            assertEquals(4096, n);
        }
        for (int i = 0; i < 4096; i += 97) assertEquals(p[i], back[i]);
        f.delete();
    }
}
