package com.bolt.browser.util;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.provider.MediaStore;

import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.List;

/**
 * v1.4.37-beta116 (P2, zai-B) — THE OFFLINE-PAGES BODY STORE (the owner's
 * (c): "I want it treated like downloaded files: record stays in the
 * browser (saved offline list), the files live outside app size so
 * clearing app data does not make me lose them").
 *
 * The default save location for saved-page .mht BODIES moves OUT of app
 * data into the public Downloads collection under Download/BoltOffline
 * (MediaStore.Downloads, API 29+ — the RMX2020 target; &lt;29 keeps the
 * in-app dir honestly). The user's explicit SAF folder choice (v1.3.9)
 * still wins when set. The list itself stays STATELESS — it walks the
 * stores at build time, so there is no index to lose: the folder IS the
 * record, and a Clear-data cannot touch MediaStore bodies (they are the
 * app's contributed files under the SAME package, but they live in the
 * shared Downloads collection, outside the app's data dir — Android
 * Settings counts them under "Downloads", never under the app's Data).
 *
 * Crash-safety: every insert lands IS_PENDING=1, copies, verifies the
 * byte count, reads the copy back to confirm, and only then finalizes
 * (IS_PENDING=0). A torn save leaves a pending row the next saveBody
 * sweep can drop — never a half-written body in the visible folder.
 */
public final class OfflineStore {

    /** where the bodies live, user-visible in every file manager. */
    public static final String DIR_NOTE = "Download/BoltOffline";

    /** the mht mime (the SAF save door already used it — one shape). */
    public static final String MIME = "application/x-mht";

    private OfflineStore() {}

    /** MediaStore.Downloads exists 29+ (the in-app dir stays the &lt;29
     *  fallback — the honest limit, stated in the sheet + HANDBACK). */
    public static boolean available() {
        return Build.VERSION.SDK_INT >= 29;
    }

    /** one saved body: insert pending -> copy -> byte-verify -> read-back
     *  verify -> finalize. Returns the final uri, null on any failure (a
     *  failure leaves NO pending corpse — the caller falls back). */
    public static Uri saveBody(Context c, File body, String displayName) {
        if (!available() || body == null || !body.isFile()) return null;
        // the list + the file managers expect the .mht suffix (the save
        // form lets the user type a bare title)
        if (displayName == null || displayName.trim().isEmpty()) return null;
        if (!displayName.toLowerCase().endsWith(".mht")) displayName = displayName + ".mht";
        ContentResolver r = c.getContentResolver();
        Uri pending = null;
        try {
            ContentValues cv = new ContentValues();
            cv.put(MediaStore.MediaColumns.DISPLAY_NAME, displayName);
            cv.put(MediaStore.MediaColumns.MIME_TYPE, MIME);
            cv.put(MediaStore.MediaColumns.RELATIVE_PATH, DIR_NOTE);
            cv.put(MediaStore.MediaColumns.IS_PENDING, 1);
            pending = r.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv);
            if (pending == null) return null;
            long wrote = 0L;
            try (InputStream in = new FileInputStream(body);
                 OutputStream out = r.openOutputStream(pending)) {
                if (out == null) return null;
                byte[] buf = new byte[8192];
                int n;
                while ((n = in.read(buf)) > 0) { out.write(buf, 0, n); wrote += n; }
                out.flush();
            }
            // the verify: the copy must carry every byte (a torn copy
            // never finalizes — the owner's move-verify-then-drop law)
            if (wrote != body.length()) return null;
            long readBack = 0L;
            try (InputStream back = r.openInputStream(pending)) {
                if (back != null) {
                    byte[] vb = new byte[8192];
                    int m;
                    while ((m = back.read(vb)) > 0) readBack += m;
                }
            }
            if (readBack != body.length()) return null;
            ContentValues fin = new ContentValues();
            fin.put(MediaStore.MediaColumns.IS_PENDING, 0);
            if (r.update(pending, fin, null, null) < 1) return null;
            return pending;
        } catch (Throwable t) {
            if (pending != null) try { r.delete(pending, null, null); } catch (Throwable ignored) {}
            return null;
        }
    }

    /** one row of the stateless list's MediaStore source. */
    public static final class Body {
        public final Uri uri;
        public final String name;
        public final long size;
        public final long when;
        Body(Uri u, String n, long s, long w) { uri = u; name = n; size = s; when = w; }
    }

    /** every finalized *.mht body under Download/BoltOffline — the list's
     *  source 3 (after clear-data this still answers: ownership is the
     *  package, and the package survives clear-data). */
    public static List<Body> list(Context c) {
        List<Body> out = new ArrayList<>();
        if (!available()) return out;
        try {
            ContentResolver r = c.getContentResolver();
            try (Cursor k = r.query(MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                    new String[]{MediaStore.MediaColumns._ID,
                            MediaStore.MediaColumns.DISPLAY_NAME,
                            MediaStore.MediaColumns.SIZE,
                            MediaStore.MediaColumns.DATE_MODIFIED},
                    MediaStore.MediaColumns.RELATIVE_PATH + " LIKE ?",
                    new String[]{DIR_NOTE + "%"}, null)) {
                if (k != null) {
                    while (k.moveToNext()) {
                        String nm = k.getString(1);
                        if (nm == null || !nm.toLowerCase().endsWith(".mht")) continue;
                        out.add(new Body(Uri.withAppendedPath(
                                MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                                String.valueOf(k.getLong(0))), nm,
                                k.isNull(2) ? 0L : k.getLong(2),
                                k.isNull(3) ? 0L : k.getLong(3)));
                    }
                }
            }
        } catch (Throwable ignored) {}
        return out;
    }

    /** the hard delete behind the soft-delete's finalizer. */
    public static boolean deleteBody(Context c, Uri uri) {
        if (uri == null) return false;
        try {
            return c.getContentResolver().delete(uri, null, null) > 0;
        } catch (Throwable t) { return false; }
    }

    /** v1.4.37-beta116 (P2, zai-B) — THE UPGRADE MIGRATION (DeepReclaim's
     *  once-per-version worker): every files/offline/*.mht body moves OUT
     *  to Download/BoltOffline — saveBody (pending -> copy -> byte-verify
     *  -> read-back -> finalize) and only THEN the internal copy dies. A
     *  failed body STAYS in-app (the list still shows it; nothing is ever
     *  lost). Idempotent: the emptied dir answers nothing on re-runs.
     *  Returns {moved, freedBytes} and logs
     *  "offline migrate moved=&lt;n&gt; freedBytes=&lt;b&gt; to=Download/BoltOffline". */
    public static long[] migrateInApp(Context c) {
        if (!available()) return new long[]{0L, 0L};
        long moved = 0L, freed = 0L;
        try {
            File dir = Prefs.get(c).offlineDir();
            File[] fs = dir == null ? null : dir.listFiles();
            if (fs == null) return new long[]{0L, 0L};
            for (File f : fs) {
                if (!f.isFile() || !f.getName().toLowerCase().endsWith(".mht")) continue;
                Uri u = saveBody(c, f, f.getName());
                if (u == null) continue;
                long b = StorageTruth.nodeBytes(f);
                if (f.delete()) { moved++; freed += b; }
            }
            if (moved > 0) Diag.log(c, "offline migrate moved=" + moved
                    + " freedBytes=" + freed + " to=" + DIR_NOTE);
        } catch (Throwable ignored) {}
        return new long[]{moved, freed};
    }
}
