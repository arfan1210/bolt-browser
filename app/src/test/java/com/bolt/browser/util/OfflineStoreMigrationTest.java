package com.bolt.browser.util;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;

import org.junit.Before;
import org.junit.FixMethodOrder;
import org.junit.runners.MethodSorters;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowContentResolver;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.LinkedHashMap;
import java.util.Map;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta116 (P2, zai-B) — THE OFFLINE-PAGES RELOCATION LAWS.
 *
 * The owner (c): "I want it treated like downloaded files: record stays in
 * the browser (saved offline list), the files live outside app size so
 * clearing app data does not make me lose them."
 *
 * The bodies move OUT of app data into the public Download/BoltOffline
 * collection (MediaStore.Downloads, 29+). The test drives the REAL
 * OfflineStore code end-to-end through a controlled fake media provider
 * registered on the "media" authority (ShadowContentResolver's door) —
 * the provider honors the insert/query/update/delete/openFile contract,
 * so the pending -> copy -> byte-verify -> READ-BACK verify -> finalize
 * chain runs for real, as does the migration's move-verify-then-drop.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
// v1.4.37-beta116 (zai-B): JUnit's DEFAULT order is JVM-hash-based — the
// refusing-provider test ran first on CI's JDK and last on the local one.
// NAME_ASCENDING makes the order deterministic everywhere (verified GREEN
// both ways locally — setUp re-registers a fresh provider per test, so no
// state crosses methods; this just removes the variance).
@FixMethodOrder(MethodSorters.NAME_ASCENDING)
public class OfflineStoreMigrationTest {

    /** the in-test media provider: rows keyed by id, each with a backing
     *  file (openFile hands out a real ParcelFileDescriptor over it, so
     *  the copy + the read-back verify exercise real streams). */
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
            MatrixCursor c = new MatrixCursor(proj);
            for (Map.Entry<Long, ContentValues> en : rows.entrySet()) {
                Object[] vals = new Object[proj.length];
                for (int i = 0; i < proj.length; i++) {
                    String k = proj[i];
                    if ("_id".equals(k)) vals[i] = en.getKey();
                    else if ("_display_name".equals(k)) vals[i] = en.getValue().getAsString("_display_name");
                    else if ("_size".equals(k)) vals[i] = blobOf(en.getKey()).length();
                    else if ("last_modified".equals(k)) vals[i] = blobOf(en.getKey()).lastModified();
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

        @Override public String getType(Uri uri) { return OfflineStore.MIME; }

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

        // every routing shape funnels to the same real descriptor: the
        // shadow's openOutputStream calls the 3-arg openFile, the real
        // ContentResolver.openInputStream path lands in openAssetFile —
        // the base-class defaults of both would throw, so both are ours.
        @Override public ParcelFileDescriptor openFile(Uri uri, String mode,
                android.os.CancellationSignal signal) {
            return openFile(uri, mode);
        }

        @Override public android.content.res.AssetFileDescriptor openAssetFile(Uri uri, String mode) {
            ParcelFileDescriptor pfd = openFile(uri, mode);
            try {
                return pfd != null
                        ? new android.content.res.AssetFileDescriptor(pfd, 0, -1) : null;
            } catch (Throwable t) { return null; }
        }

        @Override public android.content.res.AssetFileDescriptor openAssetFile(Uri uri, String mode,
                android.os.CancellationSignal signal) {
            return openAssetFile(uri, mode);
        }

        private File blobOf(long id) {
            File f = blobs.get(id);
            return f != null ? f : new File(ctx.getCacheDir(), "fake-media-" + id);
        }

        int finalizedCount() {
            int n = 0;
            for (ContentValues v : rows.values())
                if (v.containsKey("is_pending") && v.getAsInteger("is_pending") == 0) n++;
            return n;
        }

        long bytesOf(long id) { return blobOf(id).length(); }
    }

    private Context ctx;
    private FakeMediaProvider media;

    private static void deleteRecursively(File f) {
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) deleteRecursively(k);
        try { //noinspection ResultOfMethodCallIgnored
            f.delete(); } catch (Throwable ignored) {}
    }

    private static void writeBytes(File f, byte[] b) throws Exception {
        f.getParentFile().mkdirs();
        try (FileOutputStream o = new FileOutputStream(f)) { o.write(b); }
    }

    private static byte[] bytes(String s) throws Exception { return s.getBytes("UTF-8"); }

    private String tail() throws Exception {
        Diag.flush(ctx);
        return Diag.tail(ctx, 200000);
    }

    @Before
    public void setUp() throws Exception {
        ctx = RuntimeEnvironment.getApplication();
        // Prefs binds the first app it sees (the CacheBudgetTest discipline)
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
        File offline = Prefs.get(ctx).offlineDir();
        deleteRecursively(offline);
        media = new FakeMediaProvider(ctx);
        // attachInfo with a REAL ProviderInfo carrying the authority: the
        // real ContentResolver.openInputStream path (which the read-back
        // verify rides) validates the incoming uri's authority against the
        // provider's own attached one — an unattached provider throws
        // SecurityException inside its Transport.
        try {
            android.content.pm.ProviderInfo pi = new android.content.pm.ProviderInfo();
            pi.authority = "media";
            pi.exported = true;
            pi.grantUriPermissions = true;
            media.attachInfo(ctx, pi);
        } catch (Throwable ignored) {}
        ShadowContentResolver.registerProviderInternal("media", media);
    }

    /** THE MIGRATION: every files/offline/*.mht moves OUT to
     *  Download/BoltOffline — saveBody (pending -> copy -> byte-verify ->
     *  read-back -> finalize) and only THEN the internal copy dies; the
     *  non-mht strays stay; the pass is idempotent; the diag names it. */
    @Test
    public void migrate_movesBodiesVerifiesThenDropsInternal_isIdempotent() throws Exception {
        File dir = Prefs.get(ctx).offlineDir();
        byte[] a = new byte[220_000]; a[0] = 1; a[1] = 2;
        writeBytes(new File(dir, "page-a.mht"), a);
        byte[] b = bytes("PAGE-B body");
        writeBytes(new File(dir, "page-b.mht"), b);
        writeBytes(new File(dir, "stray.txt"), bytes("not a page"));

        long[] r = OfflineStore.migrateInApp(ctx);

        assertEquals("both bodies moved", 2L, r[0]);
        assertTrue("the freed bytes are named: " + r[1], r[1] > 0L);
        File[] left = dir.listFiles();
        int mhtLeft = 0;
        if (left != null) for (File f : left)
            if (f.getName().toLowerCase().endsWith(".mht")) mhtLeft++;
        assertEquals("the internal .mht copies are GONE (move-verify-then-drop)", 0, mhtLeft);
        assertTrue("the non-mht stray stays (never the migration's business)",
                new File(dir, "stray.txt").exists());
        assertEquals("both rows finalized (IS_PENDING=0)", 2, media.finalizedCount());
        // the read-back proof, independently: the store's bytes equal the bodies
        for (Map.Entry<Long, ContentValues> en : media.rows.entrySet()) {
            String nm = en.getValue().getAsString("_display_name");
            if ("page-a.mht".equals(nm)) assertEquals(a.length, media.bytesOf(en.getKey()));
            if ("page-b.mht".equals(nm)) assertEquals(b.length, media.bytesOf(en.getKey()));
        }
        String t = tail();
        assertTrue(t, t.contains("offline migrate moved=2 freedBytes=")
                && t.contains("to=" + OfflineStore.DIR_NOTE));

        // idempotent: an emptied dir answers nothing
        long[] again = OfflineStore.migrateInApp(ctx);
        assertEquals(0L, again[0]);
        assertEquals(0L, again[1]);
    }

    /** THE SAVE CHAIN: pending -> copy -> byte-verify -> read-back ->
     *  finalize; a bare title gains the .mht suffix; the stateless list
     *  walks the store; delete removes the row. */
    @Test
    public void saveBody_pendsVerifiesFinalizes_andTheListWalksIt() throws Exception {
        File body = new File(ctx.getCacheDir(), "tmp-body");
        writeBytes(body, bytes("THE PAGE BYTES"));

        Uri u = OfflineStore.saveBody(ctx, body, "My page");
        assertNotNull("the save finalized", u);
        assertEquals("the bare title gained the .mht suffix", "My page.mht",
                media.rows.get(Long.parseLong(u.getLastPathSegment()))
                        .getAsString("_display_name"));
        assertEquals("the bytes survived the copy + read-back verify",
                "THE PAGE BYTES".length(), media.bytesOf(Long.parseLong(u.getLastPathSegment())));
        assertEquals(1, media.finalizedCount());

        java.util.List<OfflineStore.Body> one = OfflineStore.list(ctx);
        assertEquals(1, one.size());
        assertEquals("My page.mht", one.get(0).name);
        assertEquals("the SIZE column answers the real byte count",
                "THE PAGE BYTES".getBytes("UTF-8").length, one.get(0).size);

        assertTrue(OfflineStore.deleteBody(ctx, u));
        assertTrue("the list is stateless — the deleted row is gone",
                OfflineStore.list(ctx).isEmpty());
        assertNull("a null uri never reached the store", OfflineStore.saveBody(ctx, body, ""));
        body.delete();
    }

    /** A FAILED BODY STAYS IN-APP — the honest fallback law: a provider
     *  that refuses inserts must never lose the saved page (the owner's
     *  clear-data acceptance can never turn into a migration loss). */
    @Test
    public void migrate_failureLeavesTheInternalCopyAlone() throws Exception {
        File dir = Prefs.get(ctx).offlineDir();
        writeBytes(new File(dir, "keeper.mht"), bytes("KEEP ME"));

        // a provider that answers every insert with null
        ShadowContentResolver.registerProviderInternal("media", new FakeMediaProvider(ctx) {
            @Override public Uri insert(Uri uri, ContentValues values) { return null; }
        });

        long[] r = OfflineStore.migrateInApp(ctx);
        assertEquals("nothing moved", 0L, r[0]);
        assertTrue("the internal copy SURVIVES the refused store",
                new File(dir, "keeper.mht").exists());
        // no crash, no loss — the list's in-app source still shows it
        assertTrue(new File(dir, "keeper.mht").length() > 0);
    }
}
