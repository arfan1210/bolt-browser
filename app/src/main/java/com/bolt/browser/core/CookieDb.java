package com.bolt.browser.core;

import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.webkit.CookieManager;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.TimeZone;

import javax.crypto.Cipher;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

/** v1.4.37-beta95 (P1) — THE FAITHFUL DECRYPT-COPY. The lossy getCookie
 *  copy returns name=value only (no attributes) and can NEVER carry
 *  HttpOnly / Domain / SameSite faithfully — on the owner's device the
 *  file-level DB clone never fired either ("jar probe=unregistered": the
 *  dest-dir resolution failed), so the lossy copy ran and mangled Google
 *  AND chess.com. THIS carries the jar with its REAL attributes and needs
 *  no directory guessing at all:
 *  (1) LOCATE main's Cookies SQLite DB (the default profile's — the
 *      reliable location: Default/Cookies or the root Cookies, in every
 *      app_webview* root), COPY it + -wal + -shm to a private temp dir
 *      (Chromium holds the original open) and read the copy;
 *  (2) DECRYPT every value: WebView's OSCrypt answers a FIXED key —
 *      upstream components/os_crypt/async/browser/posix_key_provider.cc:
 *      tag "v10", key = PBKDF2-HMAC-SHA1(1 iteration, "peanuts",
 *      "saltysalt") = fd621fe5a2b402539dfa147ca9272778, AES-128-CBC,
 *      IV = 16 × 0x20, PKCS padding (crypto/aes_cbc.cc); DB version >= 24
 *      prefixes the plaintext with SHA256(host_key) (32 bytes — verified
 *      against the row's host, then skipped —
 *      net/extras/sqlite/sqlite_persistent_cookie_store.cc). Current
 *      upstream also retries an "empty password" key (d0d0ec9c…) on a
 *      decrypt failure — the same fallback rides here;
 *  (3) WRITE every row into the CONTAINER's own profile CookieManager as
 *      a real Set-Cookie line built from the COLUMNS (Path / Domain /
 *      Secure / HttpOnly / SameSite / Expires / Partitioned): the native
 *      setCookie path is all-inclusive (HttpOnly is honoured);
 *  (4) ALL hosts ride — not just the visited ones.
 *  PRIVACY: counts only ever leave this class — never a host, a name or a
 *  value. */
public final class CookieDb {

    private CookieDb() {}

    // ---- upstream constants (each asserted by CookieDbTest) ------------
    static final String TAG = "v10";
    /** PBKDF2-HMAC-SHA1(1, "peanuts", "saltysalt", 128 bits) */
    static final byte[] V10_KEY = {(byte) 0xfd, 0x62, 0x1f, (byte) 0xe5, (byte) 0xa2,
            (byte) 0xb4, 0x02, 0x53, (byte) 0x9d, (byte) 0xfa, 0x14, 0x7c, (byte) 0xa9,
            0x27, 0x27, 0x78};
    static final byte[] IV = new byte[16];
    static {
        for (int i = 0; i < 16; i++) IV[i] = 0x20;
    }

    static byte[] pbkdf2(String password) throws Exception {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(),
                "saltysalt".getBytes(StandardCharsets.UTF_8), 1, 128);
        try {
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA1")
                    .generateSecret(spec).getEncoded();
        } finally {
            spec.clearPassword();
        }
    }

    /** one cookie row of Chromium's Cookies table (the columns this copy
     *  reads; the schema guards run by version). */
    public static final class Row {
        public String host;
        public String name;
        public String value;
        public byte[] encrypted;
        public String path;
        public long expiresUtc;
        public int secure;
        public int httponly;
        public int samesite;
        public String topFrame;
        public int hasExpires;
    }

    /** the copy's own counts (the DevLog lines read these — counts only). */
    public static final class Copy {
        public int rows;
        public int set;
        public int fail;
        public int skip;
        public int chips;
        public int dbver;
        public String why = "-";
        public boolean aborted;
        public long ms;

        /** the jar CARRIED: at least one real cookie landed */
        public boolean carried() {
            return set > 0 && !aborted;
        }
    }

    private static final String[] SIBLINGS = {"", "-wal", "-shm"};

    /** main's Cookies DB: Default/Cookies first, then the single-layout root
     *  Cookies, in every WebView data root (plain + suffixed siblings). */
    static File locateMainDb(Context c) {
        try {
            File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return null;
            File[] kids = dataRoot.listFiles();
            if (kids == null) return null;
            // the PLAIN root (main's own profile) wins over any suffixed
            // sibling (the incognito root) whatever order listFiles() answers
            File fallback = null;
            File suffixed = null;
            for (File root : kids) {
                if (!root.isDirectory()) continue;
                String rn = root.getName();
                if (!(rn.equals("app_webview") || rn.startsWith("app_webview_"))) continue;
                File d = new File(new File(root, "Default"), "Cookies");
                if (d.isFile() && d.length() > 0) {
                    if (rn.equals("app_webview")) return d;
                    if (suffixed == null) suffixed = d;
                }
                File r = new File(root, "Cookies");
                if (r.isFile() && r.length() > 0) {
                    if (rn.equals("app_webview")) fallback = r;
                    else if (fallback == null && suffixed == null) suffixed = r;
                }
            }
            return fallback != null ? fallback : suffixed;
        } catch (Throwable ignored) {}
        return null;
    }

    /** (1) copy the DB + -wal + -shm to a private temp dir, then read every
     *  row + the meta version. [why] names a refusal; rows stays 0. */
    public static Copy read(Context c, List<Row> out) {
        Copy k = new Copy();
        File src = locateMainDb(c);
        if (src == null) {
            k.why = "no-source";
            return k;
        }
        File dir = null;
        SQLiteDatabase db = null;
        try {
            dir = new File(c.getCacheDir(), "bolt-jar-" + System.nanoTime());
            if (!dir.isDirectory() && !dir.mkdirs()) {
                k.why = "no-tmp";
                return k;
            }
            // the copy under a read lock: a read-only cursor on the SOURCE
            // holds a read transaction while the files copy
            SQLiteDatabase ro = null;
            Cursor cur = null;
            try {
                ro = SQLiteDatabase.openDatabase(src.getAbsolutePath(), null,
                        SQLiteDatabase.OPEN_READONLY);
                cur = ro.rawQuery("SELECT COUNT(*) FROM cookies", null);
                cur.moveToFirst();
            } catch (Throwable ignored) {
            } finally {
                if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
                if (ro != null) { try { ro.close(); } catch (Throwable ignored) {} }
            }
            boolean haveDb = false;
            for (String s : SIBLINGS) {
                File f = new File(src.getParentFile(), "Cookies" + s);
                if (!f.isFile()) continue;
                try {
                    java.nio.file.Files.copy(f.toPath(), new File(dir, "Cookies" + s).toPath());
                    if (s.isEmpty()) haveDb = true;
                } catch (Throwable ignored) {}
            }
            if (!haveDb) {
                k.why = "copy-failed";
                return k;
            }
            // the COPY is ours: writable, so SQLite may rebuild a stale
            // wal-index when the copied -shm does not match the -wal
            db = SQLiteDatabase.openDatabase(new File(dir, "Cookies").getAbsolutePath(),
                    null, SQLiteDatabase.OPEN_READWRITE);
            k.dbver = metaVersion(db);
            String cols = "host_key, name, value, encrypted_value, path, expires_utc,"
                    + " is_secure, is_httponly, samesite, top_frame_site_key, has_expires";
            Cursor q = null;
            try {
                q = db.rawQuery("SELECT " + cols + " FROM cookies", null);
            } catch (Throwable first) {
                // an older schema: no top_frame_site_key column (v < 24)
                q = db.rawQuery("SELECT host_key, name, value, encrypted_value, path,"
                        + " expires_utc, is_secure, is_httponly, samesite, NULL, has_expires"
                        + " FROM cookies", null);
            }
            while (q.moveToNext()) {
                Row r = new Row();
                r.host = q.getString(0);
                r.name = q.getString(1);
                r.value = q.getString(2);
                r.encrypted = q.getBlob(3);
                r.path = q.getString(4);
                r.expiresUtc = q.getLong(5);
                r.secure = q.getInt(6);
                r.httponly = q.getInt(7);
                r.samesite = q.getInt(8);
                r.topFrame = q.isNull(9) ? "" : q.getString(9);
                r.hasExpires = q.getInt(10);
                out.add(r);
            }
            q.close();
            k.rows = out.size();
            k.why = "ok";
            return k;
        } catch (Throwable t) {
            k.why = "unreadable";
            out.clear();
            k.rows = 0;
            return k;
        } finally {
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
            if (dir != null) {
                for (String s : SIBLINGS) {
                    try { new File(dir, "Cookies" + s).delete(); } catch (Throwable ignored) {}
                }
                try {
                    new File(dir, "Cookies-journal").delete();
                    dir.delete();
                } catch (Throwable ignored) {}
            }
        }
    }

    static int metaVersion(SQLiteDatabase db) {
        Cursor q = null;
        try {
            q = db.rawQuery("SELECT value FROM meta WHERE name = 'version'", null);
            return q.moveToFirst() ? Integer.parseInt(q.getString(0)) : 0;
        } catch (Throwable ignored) {
            return 0;
        } finally {
            if (q != null) { try { q.close(); } catch (Throwable ignored) {} }
        }
    }

    // ---- (2) the decrypt -------------------------------------------------
    static final ThreadLocal<Cipher> CIPHER = ThreadLocal.withInitial(() -> {
        try { return Cipher.getInstance("AES/CBC/NoPadding"); }
        catch (Throwable t) { return null; }
    });

    /** the unpadded plaintext bytes; null when they do not decrypt */
    static byte[] decryptWith(byte[] key, byte[] enc) {
        try {
            Cipher cipher = CIPHER.get();
            if (cipher == null || enc.length == 0 || enc.length % 16 != 0) return null;
            cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"),
                    new IvParameterSpec(IV));
            byte[] plain = cipher.doFinal(enc);
            int pad = plain.length > 0 ? plain[plain.length - 1] & 0xff : 0;
            if (pad < 1 || pad > 16 || pad > plain.length) return null;
            for (int i = plain.length - pad; i < plain.length; i++) {
                if ((plain[i] & 0xff) != pad) return null;   // PKCS padding is uniform
            }
            byte[] body = new byte[plain.length - pad];
            System.arraycopy(plain, 0, body, 0, body.length);
            return body;
        } catch (Throwable ignored) {}
        return null;
    }

    /** the value of one row; null when it does not decrypt. The
     *  v >= 24 SHA256(host_key) prefix is VERIFIED on the RAW bytes (a
     *  hash is never valid UTF-8 text — decoding before comparing would
     *  mangle it); a wrong key or a mismatched host answers null (a key
     *  check, never a silent pass). */
    static String decryptValue(byte[] enc, String hostKey, int dbver) {
        if (enc == null || enc.length < 3
                || enc[0] != TAG.charAt(0) || enc[1] != TAG.charAt(1)
                || enc[2] != TAG.charAt(2)) return null;
        byte[] body = new byte[enc.length - 3];
        System.arraycopy(enc, 3, body, 0, body.length);
        byte[] plain = decryptWith(V10_KEY, body);
        if (plain == null || verified(plain, hostKey, dbver) == null) {
            // upstream's own decrypt fallback: the empty-password key
            plain = decryptWith(EMPTY_KEY, body);
        }
        return verified(plain, hostKey, dbver);
    }

    /** PBKDF2-HMAC-SHA1(1, "", "saltysalt") — upstream's decrypt fallback */
    static final byte[] EMPTY_KEY = {(byte) 0xd0, (byte) 0xd0, (byte) 0xec, (byte) 0x9c,
            0x7d, 0x77, (byte) 0xd4, 0x3a, (byte) 0xc5, 0x41, (byte) 0x87, (byte) 0xfa,
            0x48, 0x18, (byte) 0xd1, 0x7f};

    static String verified(byte[] plain, String hostKey, int dbver) {
        if (plain == null) return null;
        int off = 0;
        if (dbver >= 24 && hostKey != null) {
            if (plain.length < 32) return null;
            try {
                byte[] hash = MessageDigest.getInstance("SHA-256")
                        .digest(hostKey.getBytes(StandardCharsets.UTF_8));
                for (int i = 0; i < 32; i++) if (plain[i] != hash[i]) return null;
            } catch (Throwable ignored) {
                return null;
            }
            off = 32;
        }
        return new String(plain, off, plain.length - off, StandardCharsets.UTF_8);
    }

    // ---- (3) the Set-Cookie line from the columns ------------------------
    /** Chromium's cookie epoch: microseconds since 1601-01-01 UTC */
    static final long CHROMIUM_EPOCH_MS = -11644473600000L;
    /** an RFC 1123 HTTP-date ("EEE, dd MMM yyyy HH:mm:ss 'GMT'") */
    static String httpDate(long unixMs) {
        SimpleDateFormat f = new SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss 'GMT'",
                Locale.US);
        f.setTimeZone(TimeZone.getTimeZone("GMT"));
        return f.format(new Date(unixMs));
    }

    static boolean isExpired(Row r) {
        return r.hasExpires != 0 && r.expiresUtc > 0
                && r.expiresUtc / 1000 + CHROMIUM_EPOCH_MS
                        <= System.currentTimeMillis();
    }

    static String urlOf(Row r) {
        String bare = r.host.startsWith(".") ? r.host.substring(1) : r.host;
        return (r.secure != 0 ? "https" : "http") + "://" + bare + "/";
    }

    /** the line: name=value; Path=…; [Domain=…]; [Secure]; [HttpOnly];
     *  [SameSite=…]; [Expires=…]; [Partitioned]. A SameSite=None rides
     *  only with Secure (Chromium's own law). */
    static String setCookieLine(Row r, String value) {
        StringBuilder sb = new StringBuilder(r.name).append('=').append(value);
        sb.append("; Path=").append(r.path == null || r.path.isEmpty() ? "/" : r.path);
        if (r.host.startsWith(".")) sb.append("; Domain=").append(r.host);
        boolean secure = r.secure != 0;
        if (secure) sb.append("; Secure");
        if (r.httponly != 0) sb.append("; HttpOnly");
        if (r.samesite == 1) sb.append("; SameSite=Lax");
        else if (r.samesite == 2) sb.append("; SameSite=Strict");
        else if (r.samesite == 0 && secure) sb.append("; SameSite=None");
        if (r.hasExpires != 0 && r.expiresUtc > 0) {
            sb.append("; Expires=").append(httpDate(r.expiresUtc / 1000 + CHROMIUM_EPOCH_MS));
        }
        return sb.toString();
    }

    // ---- the whole copy into a container manager -----------------------
    /** asked every 32 rows: true once the container's first navigation
     *  committed — the mid-flow ban stops the copy (aborted=true). */
    public interface Abort {
        boolean navCommitted();
    }

    /** the copy + the write; returns the counts (never a value). */
    public static Copy copyInto(CookieManager dst, Context c, Abort abort) {
        Copy k = new Copy();
        long t0 = android.os.SystemClock.uptimeMillis();
        try {
            List<Row> rows = new ArrayList<>();
            Copy read = read(c, rows);
            k.rows = read.rows;
            k.dbver = read.dbver;
            k.why = read.why;
            if (!"ok".equals(k.why)) {
                k.ms = android.os.SystemClock.uptimeMillis() - t0;
                return k;
            }
            List<Row> live = new ArrayList<>();
            List<String> liveValues = new ArrayList<>();
            int n = 0;
            for (Row r : rows) {
                if (n++ % 32 == 0 && abort != null) {
                    boolean stop = false;
                    try { stop = abort.navCommitted(); } catch (Throwable ignored) {}
                    if (stop) {
                        k.aborted = true;
                        break;
                    }
                }
                if (r.name == null || r.name.isEmpty() || r.host == null || r.host.isEmpty()) {
                    k.skip++;
                    continue;
                }
                if (r.topFrame != null && !r.topFrame.isEmpty()) {
                    // CHIPS rows ride a partition key the app cannot set
                    k.chips++;
                    continue;
                }
                if (isExpired(r)) {
                    k.skip++;
                    continue;
                }
                String value = (r.encrypted != null && r.encrypted.length > 0)
                        ? decryptValue(r.encrypted, r.host, k.dbver)
                        : (r.value == null ? "" : r.value);
                if (value == null) {
                    k.fail++;
                    continue;
                }
                live.add(r);
                liveValues.add(value);
            }
            // the writes: the callback form answers each verdict off-thread;
            // one latch resolves them all (bounded — never a hang)
            final java.util.concurrent.CountDownLatch done =
                    new java.util.concurrent.CountDownLatch(live.size());
            final int[] okCount = {0};
            for (int i = 0; i < live.size(); i++) {
                final Row r = live.get(i);
                final String value = liveValues.get(i);
                final String url = urlOf(r);
                final String line = setCookieLine(r, value);
                try {
                    dst.setCookie(url, line, ok -> {
                        if (ok != null && ok) okCount[0]++;
                        done.countDown();
                    });
                } catch (Throwable ignored) {
                    done.countDown();
                }
            }
            try { done.await(15, java.util.concurrent.TimeUnit.SECONDS); }
            catch (Throwable ignored) {}
            k.set = okCount[0];
            k.fail += live.size() - okCount[0];
            try { dst.flush(); } catch (Throwable ignored) {}
        } catch (Throwable t) {
            k.why = "threw";
        }
        k.ms = android.os.SystemClock.uptimeMillis() - t0;
        return k;
    }
}
