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
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta97 — THE SYNC MERGE-WRITE probes (the V4 law: the REAL
 * statics of CookieDb under Robolectric against a REAL SQLite jar whose
 * meta table carries Chromium's OWN schema — sql::MetaTable: CREATE TABLE
 * meta (key … PRIMARY KEY, value …); beta95's fixture copied its wrong
 * "name" column and hid the bug — and whose VALUES come from a recorder
 * standing in for main's CookieManager (never from AES: the decrypt path
 * is deleted). beta97: the writes go through the SYNC setCookie form —
 * the callback form demanded a running Looper and threw for every write
 * on the clone thread — and the set-count is a READ-BACK through the
 * dst recorder's OWN jar (a mini cookie store honoring Domain / Path,
 * the RFC 6265 host + path-match laws).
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

    /** a recorder manager: [jar] answers main's stand-in reads; the mini
     *  STORE answers the container's own read-back (Domain / Path honored);
     *  [refuse] makes the sync write THROW; [droppedNames] are accepted
     *  but never stored — the jar silently refusing the line, exactly the
     *  case the read-back exists to name. */
    static class Rec extends CookieManager {
        final List<String> lines = new ArrayList<>();
        final Map<String, String> jar = new HashMap<>();
        final List<String> reads = new ArrayList<>();
        int syncForms, callbackForms;
        boolean refuse = false;
        final java.util.HashSet<String> droppedNames = new java.util.HashSet<>();

        static final class Stored {
            boolean domain;
            String host, path, name, value;
        }
        final List<Stored> store = new ArrayList<>();

        @Override public void setAcceptCookie(boolean a) {}
        @Override public boolean acceptCookie() { return true; }
        @Override public void setAcceptThirdPartyCookies(android.webkit.WebView w, boolean a) {}
        @Override public boolean acceptThirdPartyCookies(android.webkit.WebView w) { return false; }
        @Override public void setCookie(String url, String value) {
            syncForms++;
            lines.add(url + " :: " + value);
            if (refuse) throw new IllegalStateException("simulated refusal");
            Stored s = new Stored();
            String u = url.substring(url.indexOf("://") + 3);
            String hostPart = u.contains("/") ? u.substring(0, u.indexOf('/')) : u;
            String pathPart = u.contains("/") ? u.substring(u.indexOf('/')) : "/";
            s.host = hostPart;
            s.path = "/";
            s.domain = false;
            s.name = "?";
            s.value = "";
            for (String one : value.split(";")) {
                String p = one.trim();
                int eq = p.indexOf('=');
                String k = eq > 0 ? p.substring(0, eq) : p;
                String v = eq > 0 ? p.substring(eq + 1) : "";
                if (s.name.equals("?")) { s.name = k; s.value = v; continue; }
                if (k.equalsIgnoreCase("Domain")) { s.domain = true; s.host = v; }
                else if (k.equalsIgnoreCase("Path")) s.path = v;
            }
            if (!droppedNames.contains(s.name)) store.add(s);
        }
        @Override public void setCookie(String url, String value, ValueCallback<Boolean> cb) {
            // the LOOPER-DEMANDING form (AwCookieManager.CookieCallback) —
            // the merge must NEVER call it (the form counters pin that)
            callbackForms++;
            setCookie(url, value);
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public String getCookie(String url) {
            reads.add(url);
            if (jar.containsKey(url)) return jar.get(url);
            String u = url.substring(url.indexOf("://") + 3);
            String host = u.contains("/") ? u.substring(0, u.indexOf('/')) : u;
            String path = u.contains("/") ? u.substring(u.indexOf('/')) : "/";
            StringBuilder sb = new StringBuilder();
            for (Stored s : store) {
                String sh = s.host.startsWith(".") ? s.host.substring(1) : s.host;
                boolean hostOk = s.domain
                        ? (host.equals(sh) || host.endsWith("." + sh))
                        : host.equals(s.host);
                boolean pathOk = s.path.equals("/")
                        || path.equals(s.path)
                        || (path.startsWith(s.path) && (s.path.endsWith("/")
                            || path.charAt(s.path.length()) == '/'));
                if (hostOk && pathOk) {
                    if (sb.length() > 0) sb.append("; ");
                    sb.append(s.name).append('=').append(s.value);
                }
            }
            return sb.length() == 0 ? null : sb.toString();
        }
        @Override public void removeSessionCookie() {}
        @Override public void removeSessionCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public void removeAllCookie() {}
        @Override public void removeAllCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public boolean hasCookies() { return !store.isEmpty(); }
        @Override public void removeExpiredCookie() {}
        @Override public void flush() {}
    }

    private static final long DAY_US = 86400L * 1000000L;

    /** a Chromium-shaped Cookies store at version [ver]: the ATTRIBUTE
     *  columns are real, encrypted_value is junk (never read). */
    private File makeJar(int ver) throws Exception {
        File f = new File(new File(root, "Default"), "Cookies");
        f.getParentFile().mkdirs();
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(f, null);
        db.execSQL("CREATE TABLE meta (key LONGVARCHAR NOT NULL UNIQUE PRIMARY KEY, value LONGVARCHAR)");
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
        long live = (System.currentTimeMillis() + 30L * 86400000L - CookieDb.CHROMIUM_EPOCH_MS) * 1000L;
        byte[] junk = new byte[]{9, 9, 9, 9, 9, 9, 9, 9};
        // the Google auth family: a domain cookie, HttpOnly, __Secure-, SameSite=None
        insert(db, ".google.com", "__Secure-1PSID", "/", 1, 1, 0, "", 1, live, junk);
        insert(db, ".google.com", "SID", "/", 1, 1, -1, "", 1, live, junk);
        // chess.com: a plain host-only session cookie (no Secure)
        insert(db, "www.chess.com", "session", "/", 0, 0, -1, "", 0, 0, junk);
        // a cookie under a deeper path — read through its own path
        insert(db, ".example.org", "pref", "/account", 1, 0, 1, "", 0, 0, junk);
        // a row main's manager does NOT answer -> miss, never written
        insert(db, ".missing.example", "gone", "/", 0, 0, -1, "", 0, 0, junk);
        // a CHIPS row — skipped, counted
        insert(db, ".example.com", "chips", "/", 1, 0, 0, "https://top.example", 0, 0, junk);
        // an expired row — skipped, counted
        insert(db, ".old.example", "dead", "/", 0, 0, -1, "", 1, DAY_US, junk);
        // a plaintext row (pre-encryption era) main does not answer -> the clear value
        insert(db, ".plain.example", "clear", "/", 0, 0, -1, "", 0, 0, null);
        db.execSQL("UPDATE cookies SET value='in-the-clear' WHERE name='clear'");
        db.close();
        return f;
    }

    private void insert(SQLiteDatabase db, String host, String name, String path, int secure,
                        int httponly, int ss, String top, int hasExp, long expUs, byte[] enc) {
        db.execSQL("INSERT INTO cookies (host_key, top_frame_site_key, name, value, encrypted_value,"
                + " path, expires_utc, is_secure, is_httponly, has_expires, samesite)"
                + " VALUES (?, ?, ?, '', ?, ?, ?, ?, ?, ?, ?)",
                new Object[]{host, top, name, enc, path, hasExp != 0 ? expUs : 0L, secure,
                        httponly, hasExp, ss});
    }

    /** main's stand-in: one getCookie answer per (host, path) the rows name */
    private Rec main() {
        Rec m = new Rec();
        m.jar.put("https://google.com/", "__Secure-1PSID=g1; SID=g2; dupe=x");
        m.jar.put("https://www.chess.com/", "session=c1");
        m.jar.put("https://example.org/account", "pref=p; dupe=y");
        return m;
    }

    private static String lineName(String l) {
        String s = l.substring(l.indexOf(":: ") + 3);
        return s.substring(0, s.indexOf('='));
    }

    @Test
    public void theMetaVersion_readsChromiumsOwnKeyColumn() throws Exception {
        makeJar(24);
        List<CookieDb.Row> rows = new ArrayList<>();
        CookieDb.Copy k = CookieDb.read(ctx, rows);
        assertEquals("ok", k.why);
        assertEquals("sql::MetaTable's key column ('key') — beta95 asked for 'name' and read 0",
                24, k.dbver);
        assertEquals(8, k.rows);
    }

    @Test
    public void theLine_carriesHttpOnlyDomainSameSiteSecure_fromTheColumns() {
        CookieDb.Row r = new CookieDb.Row();
        r.host = ".google.com";
        r.name = "__Secure-1PSID";
        r.path = "/";
        r.secure = 1;
        r.httponly = 1;
        r.samesite = 0;
        r.hasExpires = 0;
        String line = CookieDb.setCookieLine(r, "v");
        for (String attr : new String[]{"; HttpOnly", "; Domain=.google.com", "; SameSite=None", "; Secure"}) {
            assertTrue("the line carries " + attr + ": " + line, line.contains(attr));
        }
        assertEquals("Path=/ rides from the column", "__Secure-1PSID=v; Path=/", line.substring(0, "__Secure-1PSID=v; Path=/".length()));
        r.host = "www.chess.com";
        r.name = "session";
        r.secure = 0;
        r.httponly = 0;
        r.samesite = 0;
        assertEquals("SameSite=None never rides without Secure", "session=v; Path=/",
                CookieDb.setCookieLine(r, "v"));
    }

    @Test
    public void aRealJar_mergesMainValuesWithDbAttributes() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        Rec main = main();
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main);
        assertEquals("ok", d.why);
        assertEquals("every row of main's jar", 8, d.rows);
        assertEquals(24, d.dbver);
        assertEquals("five live cookies landed (3 + the deep path + the plaintext row) — "
                + "counted by the READ-BACK through dst's own jar", 5, d.set);
        assertEquals("one row main's manager did not answer", 1, d.miss);
        assertEquals(1, d.chips);
        assertEquals("the expired row", 1, d.skip);
        assertEquals("the plaintext row used its clear value", 1, d.plain);
        assertEquals(0, d.fail);
        assertTrue(d.carried());
        List<String> names = new ArrayList<>();
        for (String l : dst.lines) names.add(lineName(l));
        assertEquals(names.toString(), "__Secure-1PSID", names.get(0));
        assertTrue("the domain + HttpOnly + SameSite=None cookie (value from main): " + dst.lines.get(0),
                dst.lines.get(0).startsWith("https://google.com/ :: __Secure-1PSID=g1; Path=/; Domain=.google.com; Secure; HttpOnly; SameSite=None; Expires="));
        assertTrue(dst.lines.get(1).contains(" :: SID=g2; Path=/; Domain=.google.com; Secure; HttpOnly; Expires="));
        assertTrue("a plain host-only session cookie lands on http with main's value: " + dst.lines.get(2),
                dst.lines.get(2).equals("http://www.chess.com/ :: session=c1; Path=/"));
        assertTrue("the deep-path cookie was READ through its own path and lands with it "
                + "(the Domain attribute is the stored host_key): " + dst.lines.get(3),
                dst.lines.get(3).startsWith("https://example.org/ :: pref=p; Path=/account; Domain=.example.org;"
                        + " Secure; SameSite=Lax"));
        assertEquals("the plaintext row", "http://plain.example/ :: clear=in-the-clear; Path=/; Domain=.plain.example",
                dst.lines.get(4));
        assertFalse("a cookie main does not answer is never written", names.contains("gone"));
        assertFalse("a CHIPS row is never written", names.contains("chips"));
        assertFalse("an expired row is never written", names.contains("dead"));
        assertTrue("one read per distinct LIVE (host, path) — the expired and CHIPS rows cost none: "
                + main.reads, main.reads.size() == 5 && main.reads.contains("https://example.org/account")
                && main.reads.contains("https://missing.example/")
                && !main.reads.contains("https://old.example/"));
        for (String l : dst.lines) {
            assertFalse("never a value the manager did not answer: " + l, l.contains("=x;") || l.contains("=y;"));
        }
    }

    @Test
    public void theWritesGoThroughTheSyncForm_theCallbackFormIsGone() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main());
        assertTrue(d.carried());
        assertEquals("every write rode the SYNC setCookie(url, line) — "
                + "the Looper-less clone thread's only legal form", 5, dst.syncForms);
        assertEquals("the callback form (AwCookieManager.CookieCallback — it demands a "
                + "running Looper and threw set=0 fail=1785 on the owner's beta96 log) "
                + "is NEVER called by the merge", 0, dst.callbackForms);
    }

    @Test
    public void aJarRefusedRow_isNotLanded_theReadbackCountsItFail() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        dst.droppedNames.add("SID");   // the jar accepts the line but silently drops it
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main());
        assertEquals("5 written, none threw", 5, dst.lines.size());
        assertEquals("the read-back names only the 4 that answered back", 4, d.set);
        assertEquals("the silently-refused SID row counts fail (set+fail = live)", 1, d.fail);
        assertTrue(d.carried());
    }

    @Test
    public void aRefusedWrite_countsAsFail_andAHostWithNoAnswerIsUnread() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        dst.refuse = true;
        Rec main = main();
        main.jar.remove("https://www.chess.com/");
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main);
        assertEquals("chess + missing + plain answer nothing", 3, d.unread);
        assertEquals("the chess row has no value -> miss", 2, d.miss);
        assertEquals(0, d.set);
        assertEquals("every write threw (the sync form raises) — counted fail", 4, d.fail);
        assertFalse(d.carried());
    }

    @Test
    public void anUnreadableDb_isNotCarried_theLossyFallbackMustRun() {
        Rec dst = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, new Rec());
        assertEquals("no-source", d.why);
        assertFalse(d.carried());
        assertEquals(0, dst.lines.size());
    }

    @Test
    public void theMidFlowBan_stopsTheCopy() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, () -> true, main());
        assertTrue("aborted by the first nav commit", d.aborted);
        assertFalse(d.carried());
        assertEquals(0, dst.lines.size());
    }

    @Test
    public void mainsPlainRoot_winsOverASuffixedSibling() throws Exception {
        makeJar(24);
        File inc = new File(new File(new File(ctx.getFilesDir().getParentFile(),
                "app_webview_boltinc"), "Default"), "Cookies");
        inc.getParentFile().mkdirs();
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(inc, null);
        db.execSQL("CREATE TABLE meta (key LONGVARCHAR NOT NULL UNIQUE PRIMARY KEY, value LONGVARCHAR)");
        db.close();
        assertEquals("main's PLAIN root, never the suffixed sibling's",
                new File(new File(root, "Default"), "Cookies").getAbsolutePath(),
                CookieDb.locateMainDb(ctx).getAbsolutePath());
        assertEquals(8, CookieDb.read(ctx, new ArrayList<CookieDb.Row>()).rows);
    }

    @Test
    public void theAesDecryptPath_isDeleted() {
        for (java.lang.reflect.Method m : CookieDb.class.getDeclaredMethods()) {
            String n = m.getName();
            assertFalse("retired: " + n, n.startsWith("decrypt") || n.equals("pbkdf2") || n.equals("verified"));
        }
        for (java.lang.reflect.Field f : CookieDb.class.getDeclaredFields()) {
            String n = f.getName();
            assertFalse("retired: " + n, n.equals("V10_KEY") || n.equals("EMPTY_KEY") || n.equals("CIPHER") || n.equals("TAG") || n.equals("IV"));
        }
        for (Class<?> exc : CookieDb.class.getDeclaredClasses()) {
            assertFalse("no crypto class rides CookieDb", exc.getName().contains("crypto"));
        }
    }
}
