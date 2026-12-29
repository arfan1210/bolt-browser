package com.bolt.browser.core;

import android.content.Context;
import android.database.sqlite.SQLiteDatabase;
import android.webkit.CookieManager;
import android.webkit.ValueCallback;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.List;

import javax.crypto.Cipher;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta95 — THE FAITHFUL DECRYPT-COPY probes (the V4 law: the REAL
 * statics of CookieDb under Robolectric against a REAL SQLite jar the test
 * ENCRYPTS ITSELF with Chromium's own constants — tag "v10", the
 * PBKDF2("peanuts") key, the 16-space IV, PKCS padding and the v24
 * SHA256(host_key) prefix — then proves the copy reads, decrypts and
 * rebuilds every real attribute.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class CookieDbTest {

    private Context ctx;
    private File root;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
    }

    /** Chromium's own encryption, transcribed from upstream: [key] over
     *  PKCS-padded [plain] with the fixed IV, behind the "v10" tag. */
    private static byte[] seal(byte[] key, byte[] plain) throws Exception {
        int pad = 16 - plain.length % 16;
        byte[] padded = new byte[plain.length + pad];
        System.arraycopy(plain, 0, padded, 0, plain.length);
        for (int i = plain.length; i < padded.length; i++) padded[i] = (byte) pad;
        Cipher c = Cipher.getInstance("AES/CBC/NoPadding");
        c.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new IvParameterSpec(CookieDb.IV));
        byte[] enc = c.doFinal(padded);
        byte[] out = new byte[3 + enc.length];
        out[0] = 'v';
        out[1] = '1';
        out[2] = '0';
        System.arraycopy(enc, 0, out, 3, enc.length);
        return out;
    }

    private static byte[] sha256(String s) throws Exception {
        return MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8));
    }

    private static byte[] encrypt(String host, String value, boolean hashPrefix) throws Exception {
        return encryptWith(CookieDb.V10_KEY, host, value, hashPrefix);
    }

    private static byte[] encryptWith(byte[] key, String host, String value, boolean hashPrefix)
            throws Exception {
        byte[] v = value.getBytes(StandardCharsets.UTF_8);
        if (!hashPrefix) return seal(key, v);
        byte[] h = sha256(host);
        byte[] plain = new byte[h.length + v.length];
        System.arraycopy(h, 0, plain, 0, h.length);
        System.arraycopy(v, 0, plain, h.length, v.length);
        return seal(key, plain);
    }

    /** a Chromium-shaped Cookies store at version [ver]. */
    private File makeJar(int ver) throws Exception {
        File f = new File(new File(root, "Default"), "Cookies");
        f.getParentFile().mkdirs();
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(f, null);
        db.execSQL("CREATE TABLE meta (name TEXT, value TEXT)");
        db.execSQL("INSERT INTO meta VALUES ('version', '" + ver + "')");
        db.execSQL("CREATE TABLE cookies (creation_utc INTEGER NOT NULL DEFAULT 1,"
                + " host_key TEXT NOT NULL, top_frame_site_key TEXT NOT NULL DEFAULT '',"
                + " name TEXT NOT NULL, value TEXT NOT NULL DEFAULT '', encrypted_value BLOB,"
                + " path TEXT NOT NULL DEFAULT '/', expires_utc INTEGER NOT NULL DEFAULT 0,"
                + " is_secure INTEGER NOT NULL DEFAULT 0, is_httponly INTEGER NOT NULL DEFAULT 0,"
                + " last_access_utc INTEGER NOT NULL DEFAULT 1, has_expires INTEGER NOT NULL DEFAULT 0,"
                + " is_persistent INTEGER NOT NULL DEFAULT 1, priority INTEGER NOT NULL DEFAULT 1,"
                + " samesite INTEGER NOT NULL DEFAULT -1, source_scheme INTEGER NOT NULL DEFAULT 0,"
                + " source_port INTEGER NOT NULL DEFAULT -1, last_update_utc INTEGER NOT NULL DEFAULT 1,"
                + " source_type INTEGER NOT NULL DEFAULT 0, has_cross_site_ancestor INTEGER NOT NULL DEFAULT 0)");
        boolean p = ver >= 24;
        // the Google auth family: a domain cookie, HttpOnly, __Secure-, SameSite=None
        insert(db, ver, p, ".google.com", "__Secure-1PSID", "g1", "/", 1, 1, 0, "", 1);
        insert(db, ver, p, ".google.com", "SID", "g2", "/", 1, 1, -1, "", 1);
        // chess.com: a plain host-only session cookie (no Secure)
        insert(db, ver, p, "www.chess.com", "session", "c1", "/", 0, 0, -1, "", 0);
        // a CHIPS row (a partition key the app cannot set) — skipped, counted
        insert(db, ver, p, ".example.com", "chips", "x", "/", 1, 0, 0, "https://top.example", 0);
        // an expired row — skipped, counted
        insert(db, ver, p, ".old.example", "dead", "x", "/", 0, 0, -1, "", 1, DAY_US);
        // a row encrypted with a WRONG key — fail, counted (never a silent pass)
        insert(db, ver, p, ".bad.example", "wrong", "x", "/", 0, 0, -1, "", 0);
        db.close();
        return f;
    }

    private static final long DAY_US = 86400L * 1000000L;

    private void insert(SQLiteDatabase db, int ver, boolean p, String host, String name,
                        String value, String path, int secure, int httponly, int ss,
                        String top, int hasExp) throws Exception {
        // 30 days from now, in Chromium's own clock (µs since 1601)
        insert(db, ver, p, host, name, value, path, secure, httponly, ss, top, hasExp,
                (System.currentTimeMillis() + 30L * 86400000L
                        - CookieDb.CHROMIUM_EPOCH_MS) * 1000L);
    }

    private void insert(SQLiteDatabase db, int ver, boolean p, String host, String name,
                        String value, String path, int secure, int httponly, int ss,
                        String top, int hasExp, long expUs) throws Exception {
        boolean wrong = ".bad.example".equals(host);
        byte[] enc = wrong
                ? encryptWith(new byte[16], host, value, p) : encrypt(host, value, p);
        db.execSQL("INSERT INTO cookies (host_key, top_frame_site_key, name, value, encrypted_value,"
                + " path, expires_utc, is_secure, is_httponly, has_expires, samesite)"
                + " VALUES (?, ?, ?, '', ?, ?, ?, ?, ?, ?, ?)",
                new Object[]{host, top, name, enc, path, hasExp != 0 ? expUs : 0L, secure,
                        httponly, hasExp, ss});
    }

    /** a recorder manager answering every verdict synchronously. */
    static class Rec extends CookieManager {
        final List<String> lines = new ArrayList<>();
        int answered;
        @Override public void setAcceptCookie(boolean a) {}
        @Override public boolean acceptCookie() { return true; }
        @Override public void setAcceptThirdPartyCookies(android.webkit.WebView w, boolean a) {}
        @Override public boolean acceptThirdPartyCookies(android.webkit.WebView w) { return false; }
        @Override public void setCookie(String url, String value) { lines.add(url + " :: " + value); }
        @Override public void setCookie(String url, String value, ValueCallback<Boolean> cb) {
            lines.add(url + " :: " + value);
            answered++;
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public String getCookie(String url) { return null; }
        @Override public void removeSessionCookie() {}
        @Override public void removeSessionCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public void removeAllCookie() {}
        @Override public void removeAllCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public boolean hasCookies() { return !lines.isEmpty(); }
        @Override public void removeExpiredCookie() {}
        @Override public void flush() {}
    }

    @Test
    public void theKeyDerivation_matchesUpstreamsLiteralBytes() throws Exception {
        assertArrayEquals("PBKDF2-HMAC-SHA1(1, 'peanuts', 'saltysalt') = fd621fe5…2778",
                new byte[]{(byte) 0xfd, 0x62, 0x1f, (byte) 0xe5, (byte) 0xa2, (byte) 0xb4,
                        0x02, 0x53, (byte) 0x9d, (byte) 0xfa, 0x14, 0x7c, (byte) 0xa9,
                        0x27, 0x27, 0x78}, CookieDb.pbkdf2("peanuts"));
        assertArrayEquals(CookieDb.V10_KEY, CookieDb.pbkdf2("peanuts"));
        assertArrayEquals("upstream's decrypt fallback (the empty password)",
                new byte[]{(byte) 0xd0, (byte) 0xd0, (byte) 0xec, (byte) 0x9c, 0x7d, 0x77,
                        (byte) 0xd4, 0x3a, (byte) 0xc5, 0x41, (byte) 0x87, (byte) 0xfa,
                        0x48, 0x18, (byte) 0xd1, 0x7f}, CookieDb.pbkdf2(""));
        assertArrayEquals(CookieDb.EMPTY_KEY, CookieDb.pbkdf2(""));
    }

    @Test
    public void theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped() throws Exception {
        String v = "SID=s3cr3t-value-é";
        byte[] enc = encrypt(".google.com", v, true);
        assertEquals("v24+: the SHA256(host) prefix is verified then skipped", v,
                CookieDb.decryptValue(enc, ".google.com", 24));
        assertNull("a MISMATCHED host fails the key check", CookieDb.decryptValue(enc, ".evil.com", 24));
        byte[] v23 = encrypt(".google.com", v, false);
        assertEquals("a pre-24 DB: no prefix", v, CookieDb.decryptValue(v23, ".google.com", 23));
        assertNull("no v10 tag -> no decrypt", CookieDb.decryptValue(new byte[40], ".google.com", 24));
        assertNull("a non-block-multiple -> no decrypt",
                CookieDb.decryptValue(new byte[3 + 15], ".google.com", 24));
        // the EMPTY-key fallback: a blob encrypted with the fallback key, hash intact
        byte[] fb = encryptWith(CookieDb.EMPTY_KEY, ".google.com", "fb", true);
        assertEquals("the empty-key fallback decrypts too", "fb", CookieDb.decryptValue(fb, ".google.com", 24));
    }

    @Test
    public void theLine_carriesEveryRealAttribute() {
        CookieDb.Row r = new CookieDb.Row();
        r.host = ".google.com";
        r.name = "__Secure-1PSID";
        r.path = "/";
        r.secure = 1;
        r.httponly = 1;
        r.samesite = 0;
        r.hasExpires = 1;
        r.expiresUtc = DAY_US * 100;   // 100 days after 1601-01-01
        String line = CookieDb.setCookieLine(r, "v");
        assertEquals("__Secure-1PSID=v; Path=/; Domain=.google.com; Secure; HttpOnly;"
                + " SameSite=None; Expires=Wed, 11 Apr 1601 00:00:00 GMT", line);
        r.host = "www.chess.com";
        r.name = "session";
        r.secure = 0;
        r.httponly = 0;
        r.samesite = -1;
        r.hasExpires = 0;
        assertEquals("a host-only session cookie: no Domain, no Expires, no SameSite",
                "session=v; Path=/", CookieDb.setCookieLine(r, "v"));
        r.samesite = 0;
        assertEquals("SameSite=None never rides without Secure", "session=v; Path=/",
                CookieDb.setCookieLine(r, "v"));
        assertEquals("http://www.chess.com/", CookieDb.urlOf(r));
        r.secure = 1;
        assertEquals("https://www.chess.com/", CookieDb.urlOf(r));
        r.samesite = 1;
        assertTrue(CookieDb.setCookieLine(r, "v").endsWith("; SameSite=Lax"));
    }

    @Test
    public void aRealEncryptedJar_readsDecryptsAndCopies() throws Exception {
        makeJar(24);
        List<CookieDb.Row> rows = new ArrayList<>();
        CookieDb.Copy k = CookieDb.read(ctx, rows);
        assertEquals("ok", k.why);
        assertEquals(6, k.rows);
        assertEquals(24, k.dbver);
        assertEquals("SID", rows.get(1).name);
        Rec rec = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(rec, ctx, null);
        assertEquals("all rows read", 6, d.rows);
        assertEquals("the three live cookies landed", 3, d.set);
        assertEquals("one wrong-key row failed", 1, d.fail);
        assertEquals("the expired row skipped", 1, d.skip);
        assertEquals("the CHIPS row skipped (no partition key can be set)", 1, d.chips);
        assertEquals(24, d.dbver);
        assertTrue(d.carried());
        List<String> names = new ArrayList<>();
        for (String l : rec.lines) names.add(l.substring(l.indexOf(":: ") + 3, l.indexOf(":: ") + 3 + l.substring(l.indexOf(":: ") + 3).indexOf('=')));
        assertTrue(names.contains("__Secure-1PSID"));
        assertTrue("HttpOnly rides", rec.lines.get(0).contains("; HttpOnly"));
        assertTrue("SameSite=None rides with Secure",
                rec.lines.get(0).contains("; Secure; HttpOnly; SameSite=None"));
        assertTrue("the __Secure- copy lands on https",
                rec.lines.get(0).startsWith("https://google.com/ :: __Secure-1PSID=g1;"));
        String sid = rec.lines.get(1);
        assertTrue("the plain HttpOnly domain cookie: " + sid, sid.startsWith(
                "https://google.com/ :: SID=g2; Path=/; Domain=.google.com; Secure; HttpOnly;"
                + " Expires=") && sid.endsWith(" GMT"));
        assertTrue("the expiry is the row's own (an HTTP-date ~30 days out): " + sid,
                sid.contains("Expires=") && !sid.contains("SameSite"));
        assertTrue("a plain host-only session cookie lands on http",
                rec.lines.get(2).startsWith("http://www.chess.com/ :: session=c1; Path=/"));
        for (File f : ctx.getCacheDir().listFiles()) {
            assertFalse("no temp copy survives: " + f.getName(), f.getName().startsWith("bolt-jar-"));
        }
    }

    @Test
    public void aPre24Jar_readsAndCopiesToo() throws Exception {
        makeJar(23);
        Rec rec = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(rec, ctx, null);
        assertEquals(23, d.dbver);
        assertEquals(3, d.set);
        assertEquals(1, d.fail);
    }

    @Test
    public void noDb_nothingCarries_theLossyFallbackMustRun() {
        Rec rec = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(rec, ctx, null);
        assertEquals("no-source", d.why);
        assertEquals(0, d.set);
        assertFalse("nothing decrypted -> the fallback runs", d.carried());
    }

    @Test
    public void mainsPlainRoot_winsOverASuffixedSibling() throws Exception {
        makeJar(24);                       // app_webview/Default/Cookies (main's own)
        // a suffixed sibling root (the incognito root) with an EMPTY jar
        File inc = new File(new File(new File(ctx.getFilesDir().getParentFile(),
                "app_webview_boltinc"), "Default"), "Cookies");
        inc.getParentFile().mkdirs();
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(inc, null);
        db.execSQL("CREATE TABLE meta (name TEXT, value TEXT)");
        db.execSQL("CREATE TABLE cookies (creation_utc INTEGER NOT NULL, host_key TEXT NOT NULL,"
                + " top_frame_site_key TEXT NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,"
                + " encrypted_value BLOB, path TEXT NOT NULL, expires_utc INTEGER NOT NULL,"
                + " is_secure INTEGER NOT NULL, is_httponly INTEGER NOT NULL, last_access_utc INTEGER NOT NULL,"
                + " has_expires INTEGER NOT NULL, is_persistent INTEGER NOT NULL, priority INTEGER NOT NULL,"
                + " samesite INTEGER NOT NULL, source_scheme INTEGER NOT NULL, source_port INTEGER NOT NULL,"
                + " last_update_utc INTEGER NOT NULL, source_type INTEGER NOT NULL,"
                + " has_cross_site_ancestor INTEGER NOT NULL)");
        db.close();
        File found = CookieDb.locateMainDb(ctx);
        assertEquals("main's PLAIN root, never the suffixed sibling's",
                new File(new File(root, "Default"), "Cookies").getAbsolutePath(),
                found.getAbsolutePath());
        List<com.bolt.browser.core.CookieDb.Row> rows = new ArrayList<>();
        assertEquals("the row count is MAIN's jar (6), not the sibling's (0)", 6, CookieDb.read(ctx, rows).rows);
    }

    @Test
    public void theMidFlowBan_stopsTheCopy() throws Exception {
        makeJar(24);
        Rec rec = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(rec, ctx, () -> true);
        assertTrue("aborted by the first nav commit", d.aborted);
        assertFalse("never 'carried' when the page flow took the jar", d.carried());
        assertEquals(0, rec.lines.size());
    }

    @Test
    public void theWrongKeyRow_isNeverAPass() {
        // the row the test encrypted with another key answers null
        byte[] wrong = new byte[3 + 16];
        wrong[0] = 'v'; wrong[1] = '1'; wrong[2] = '0';
        CookieDb.Row r = new CookieDb.Row();
        assertNull(CookieDb.decryptValue(wrong, ".bad.example", 24));
    }

    @Test
    public void theFileLevelClone_isRetired() {
        java.lang.reflect.Method[] ms = Tab.class.getDeclaredMethods();
        for (java.lang.reflect.Method m : ms) {
            String n = m.getName();
            assertFalse("retired: " + n, n.startsWith("cloneDefaultCookieDb")
                    || n.equals("freshProfileDir") || n.startsWith("refreshRefusal")
                    || n.startsWith("copyCookieSnapshot") || n.equals("allowDbClone")
                    || n.equals("withdrawDbClone") || n.equals("dbCloneCarried"));
        }
    }
}
