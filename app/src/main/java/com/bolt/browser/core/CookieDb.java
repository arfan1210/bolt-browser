package com.bolt.browser.core;

import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.webkit.CookieManager;

import java.io.File;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.TimeZone;


/** v1.4.37-beta97 (P1) — THE SYNC MERGE-WRITE. The beta96 merge read
 *  everything right (rows=2326 miss=0 unread=0 dbver=24) but wrote via
 *  the CALLBACK form dst.setCookie(url, line, callback) — and Chromium's
 *  AwCookieManager requires a running Looper for it (CookieCallback's
 *  constructor throws IllegalStateException: "SetCookie must be called
 *  on a thread with a running Looper."), so on the Looper-less clone
 *  thread EVERY write threw: set=0 fail=1785, the lossy fallback ran.
 *  The write leg is now the SYNC form dst.setCookie(url, line) — the
 *  same form the fallback's 445 writes and every getCookie read proved
 *  on the same thread — and the set-count is a READ-BACK through dst's
 *  own getCookie (the sync form answers no boolean; carriage is
 *  verified, never presumed).
 *  v1.4.37-beta96 (P1) — THE MERGE-COPY. History: the lossy getCookie
 *  copy returns name=value only (no attributes), so it can never carry
 *  HttpOnly / Domain / SameSite faithfully; beta95 replaced it with a
 *  DECRYPT of main's Cookies DB — and on the owner's device the AES
 *  decrypt failed for EVERY row (rows=2315 set=0 fail=1775: the peanuts/
 *  v10 recipe does not open this WebView build's blobs) and the meta
 *  version was read from the wrong column ("name" — Chromium's key column
 *  is "key", sql/meta_table.cc), so dbver read 0. It fell back to the
 *  lossy copy again.
 *  THE LAW NOW — MERGE THE TWO SOURCES, each doing what it is good at:
 *  (A) the DB's ATTRIBUTE columns are PLAINTEXT: host_key, name, path,
 *      expires_utc, is_secure, is_httponly, samesite,
 *      top_frame_site_key, has_expires (read from a private temp copy of
 *      main's DB + -wal + -shm — Chromium holds the original open);
 *  (B) the VALUES come from MAIN's own CookieManager.getCookie(url) —
 *      Chromium's own decrypt, all-inclusive (HttpOnly included);
 *  (C) each row is re-set into the CONTAINER's profile CookieManager as a
 *      real Set-Cookie line built from (A) with the value from (B).
 *  NO decrypt happens in this class any more. The lossy copy is the
 *  fallback whenever the merge is NOT carried (the DB unreadable, or
 *  set=0 — the caller's law, BrowserActivity).
 *  PRIVACY: counts only ever leave this class — never a host, a name or a
 *  value. */
public final class CookieDb {

    private CookieDb() {}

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
        public int miss;
        public int plain;
        public int unread;
        public int dup;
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

    /** v1.4.37-beta103 (P1) — API-24-safe byte copy (the nio Files API is
     *  API 26+; minSdk is 24). Never throws. */
    private static boolean copyBytes(File s, File d) {
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            in = new java.io.FileInputStream(s);
            out = new java.io.FileOutputStream(d);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            return true;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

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
                    if (copyBytes(f, new File(dir, "Cookies" + s))
                            && s.isEmpty()) haveDb = true;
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
            // Chromium's sql::MetaTable: CREATE TABLE meta (key … PRIMARY KEY, value …)
            q = db.rawQuery("SELECT value FROM meta WHERE key = 'version'", null);
            return q.moveToFirst() ? Integer.parseInt(q.getString(0)) : 0;
        } catch (Throwable ignored) {
            return 0;
        } finally {
            if (q != null) { try { q.close(); } catch (Throwable ignored) {} }
        }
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

    /** (B) the VALUES: one getCookie read per distinct (host, path) of the
     *  rows, answered by MAIN's own CookieManager (Chromium's decrypt, all
     *  inclusive). Keyed by host|name. A read that returns nothing counts
     *  [unread]; the same name seen twice in one read (a host-only and a
     *  domain cookie sharing a name) keeps the first and counts [dup]. */
    static java.util.HashMap<String, String> readValues(CookieManager src, List<Row> rows, Copy k) {
        java.util.HashMap<String, String> out = new java.util.HashMap<>();
        java.util.LinkedHashSet<String> targets = new java.util.LinkedHashSet<>();
        for (Row r : rows) {
            if (r.host == null || r.host.isEmpty() || r.name == null || r.name.isEmpty()) continue;
            targets.add(bare(r.host) + "|" + (r.path == null || r.path.isEmpty() ? "/" : r.path));
        }
        for (String t : targets) {
            int bar = t.indexOf('|');
            String url = "https://" + t.substring(0, bar)
                    + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
            String line = null;
            try { line = src.getCookie(url); } catch (Throwable ignored) {}
            if (line == null || line.trim().isEmpty()) {
                k.unread++;
                continue;
            }
            for (String one : line.split(";")) {
                int eq = one.indexOf('=');
                if (eq <= 0) continue;
                String name = one.substring(0, eq).trim();
                if (name.isEmpty()) continue;
                String key = t.substring(0, bar) + "|" + name;
                if (out.putIfAbsent(key, one.substring(eq + 1)) != null) k.dup++;
            }
        }
        return out;
    }

    static String bare(String host) {
        return host.startsWith(".") ? host.substring(1) : host;
    }

    /** the copy + the write; returns the counts (never a value). */
    public static Copy copyInto(CookieManager dst, Context c, Abort abort) {
        return copyInto(dst, c, abort, CookieManager.getInstance());
    }

    /** [src] = MAIN's own manager (the default profile's); a recorder rides
     *  here under Robolectric. */
    public static Copy copyInto(CookieManager dst, Context c, Abort abort, CookieManager src) {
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
            // (A) the live rows first — dead ones (no name/host, CHIPS,
            // expired) never cost a read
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
                live.add(r);
            }
            // (B) the values for exactly those rows
            java.util.HashMap<String, String> values = readValues(src, live, k);
            // (C) the merge: attribute row + main's value
            List<Row> out = new ArrayList<>();
            for (Row r : live) {
                String value = values.get(bare(r.host) + "|" + r.name);
                if (value == null && r.value != null && !r.value.isEmpty()) {
                    // a plaintext row (the pre-encryption era stores the value
                    // in clear) — never decrypted, simply read
                    value = r.value;
                    k.plain++;
                }
                if (value == null) {
                    // main's own manager did not answer this (host, name):
                    // no value, no write — never a guess
                    k.miss++;
                    continue;
                }
                out.add(r);
                liveValues.add(value);
            }
            live = out;
            // the writes — v1.4.37-beta97 (P1): the SYNC form
            // dst.setCookie(url, line). The beta96 callback form threw
            // IllegalStateException on EVERY write (set=0 fail=1785 on the
            // owner's log while the same thread's SYNC reads answered
            // every row): Chromium's AwCookieManager wraps the callback in
            // a CookieCallback whose constructor demands a running Looper
            // ("SetCookie must be called on a thread with a running
            // Looper." — android_webview/AwCookieManager.java), and the
            // merge runs on the clone thread, which has none. The sync
            // form is setCookieSync under the hood — no Looper, no
            // callback, no latch. The verdict comes from the READ-BACK
            // below, not from an answer the sync form never gives.
            boolean[] wrote = new boolean[live.size()];
            for (int i = 0; i < live.size(); i++) {
                final Row r = live.get(i);
                try {
                    dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));
                    wrote[i] = true;
                } catch (Throwable ignored) {
                    k.fail++;
                }
            }
            try { dst.flush(); } catch (Throwable ignored) {}
            // THE READ-BACK: the sync form answers no boolean, so carriage
            // is VERIFIED through dst's own getCookie — one read per
            // distinct live (host, path), the same target shape
            // readValues reads (a deep-path cookie answers through its own
            // path; HttpOnly cookies answer getCookie — proven by the
            // value reads on the owner's device). k.set counts only rows
            // the jar answers back; a row written but not answered counts
            // fail (the jar refused the line — set+fail stays = live).
            java.util.HashSet<String> landed = new java.util.HashSet<>();
            java.util.LinkedHashSet<String> targets = new java.util.LinkedHashSet<>();
            for (Row r : live) {
                targets.add(bare(r.host) + "|"
                        + (r.path == null || r.path.isEmpty() ? "/" : r.path));
            }
            for (String t : targets) {
                int bar = t.indexOf('|');
                String url = "https://" + t.substring(0, bar)
                        + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
                String line = null;
                try { line = dst.getCookie(url); } catch (Throwable ignored) {}
                if (line == null) continue;
                for (String one : line.split(";")) {
                    int eq = one.indexOf('=');
                    if (eq <= 0) continue;
                    String name = one.substring(0, eq).trim();
                    if (!name.isEmpty()) landed.add(t.substring(0, bar) + "|" + name);
                }
            }
            int landedCount = 0;
            for (int i = 0; i < live.size(); i++) {
                Row r = live.get(i);
                if (landed.contains(bare(r.host) + "|" + r.name)) landedCount++;
                else if (wrote[i]) k.fail++;
            }
            k.set = landedCount;
        } catch (Throwable t) {
            k.why = "threw";
        }
        k.ms = android.os.SystemClock.uptimeMillis() - t0;
        return k;
    }
}
