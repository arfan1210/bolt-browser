package com.bolt.browser.core;

import android.content.Context;
import android.database.sqlite.SQLiteDatabase;
import android.webkit.CookieManager;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta93 — THE GOOGLE CONTAINER FIX PROBES (the V4 law: the REAL
 * statics of Tab under Robolectric — a REAL SQLite cookie jar, a
 * Chromium-shaped pref_store registry, the app's own temp data dir).
 *
 * LEG 1 — THE REGISTRY-AWARE DB CLONE. beta92's clone wrote dirs no
 * Chromium ever reads (Profiles/<name>, <name>), so it was inert. The
 * clone resolves the profile's REAL dir ("Profile <n>": the registry for
 * an existing profile; exactly one FRESH dir numbered counter+1 for a
 * brand-new one), copies under a read lock, never overwrites a live DB,
 * and runs ONLY for a Copy-of-main open (a Fresh never clones).
 * LEG 3 — THE RECOVERY CLEAR: once per container per version, Google
 * family cookies only; never on a container whose clone ran now.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerCloneTest {

    private Context ctx;
    private File root;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.util.Prefs.get(ctx).set(Tab.GOOGLE_RECOVERY_MARKER, "");
    }

    /** a Chromium-shaped Cookies store with [rows] example/google rows. */
    private File makeJar(File f, int rows) throws Exception {
        f.getParentFile().mkdirs();
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(f, null);
        db.execSQL("CREATE TABLE cookies (creation_utc INTEGER NOT NULL, host_key TEXT NOT NULL,"
                + " name TEXT NOT NULL, value TEXT NOT NULL, path TEXT NOT NULL, expires_utc INTEGER"
                + " NOT NULL, is_secure INTEGER NOT NULL, is_httponly INTEGER NOT NULL,"
                + " last_access_utc INTEGER NOT NULL)");
        for (int i = 0; i < rows; i++) {
            db.execSQL("INSERT INTO cookies VALUES (1, '.example.com', 'k" + i + "', 'v', '/', 0, 1, 1, 1)");
        }
        db.close();
        return f;
    }

    private File defaultJar() throws Exception {
        return makeJar(new File(new File(root, "Default"), "Cookies"), 3);
    }

    private void registry(String json) throws Exception {
        write(new File(root, "pref_store"), json);
    }

    private static void write(File f, String body) throws Exception {
        f.getParentFile().mkdirs();
        FileOutputStream o = new FileOutputStream(f);
        try { o.write(body.getBytes(StandardCharsets.UTF_8)); } finally { o.close(); }
    }

    private static byte[] bytes(File f) throws Exception {
        return Files.readAllBytes(f.toPath());
    }

    private String[] meta() { return new String[]{"-", "unset", "-"}; }

    private int clone(String name, long t0, String[] meta) {
        return Tab.cloneDefaultCookieDb(ctx, name, t0, meta);
    }

    private long freshDir(String name, long ageMs) {
        File d = new File(root, name);
        d.mkdirs();
        d.setLastModified(System.currentTimeMillis() - ageMs);
        return d.lastModified();
    }

    private static final String REG_OTHER = "{\"profile.counter\": 3, \"profile.list\":"
            + "[{\"name\":\"bolt-container-9\",\"path\":\"Profile 3\"}]}";

    @Test
    public void leg1_freshProfileDir_clonesTheDefaultJar_there() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        File src = defaultJar();
        registry(REG_OTHER);
        long t0 = freshDir("Profile 4", 0);          // counter 3 -> the next number is 4
        Tab.allowDbClone(1);
        String[] m = meta();
        int files = clone("bolt-container-1", t0, m);
        File dest = new File(new File(root, "Profile 4"), "Cookies");
        assertTrue("the default jar lands in the REAL profile dir", dest.isFile());
        assertArrayEquals("a byte-exact copy of the default jar", bytes(src), bytes(dest));
        assertEquals(1, files);
        assertEquals("Profile 4", m[0]);
        assertEquals("fresh", m[1]);
        assertEquals("1", m[2]);                       // the snapshot held a read lock
        // the legacy wrong-layout dirs no Chromium reads stay ABSENT
        assertFalse(new File(new File(root, "Profiles"), "bolt-container-1").exists());
        assertFalse(new File(root, "bolt-container-1").exists());
    }

    @Test
    public void leg1_registryResolvedExistingDirWithoutAJar_clones() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();
        registry("{\"profile.list\":[{\"name\":\"bolt-container-1\",\"path\":\"Profile 2\"}]}");
        new File(root, "Profile 2").mkdirs();
        Tab.allowDbClone(1);
        String[] m = meta();
        assertEquals(1, clone("bolt-container-1", 0L, m));
        assertTrue(new File(new File(root, "Profile 2"), "Cookies").isFile());
        assertEquals("registry", m[1]);
    }

    @Test
    public void leg1_neverOverwritesALiveDb() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();
        registry("{\"profile.list\":[{\"name\":\"bolt-container-1\",\"path\":\"Profile 2\"}]}");
        File live = makeJar(new File(new File(root, "Profile 2"), "Cookies"), 7);
        byte[] before = bytes(live);
        Tab.allowDbClone(1);
        String[] m = meta();
        assertEquals(0, clone("bolt-container-1", 0L, m));
        assertArrayEquals("a live Chromium DB is never overwritten", before, bytes(live));
        assertEquals("exists", m[1]);
    }

    @Test
    public void leg1_numberNotTheNextCounter_skips() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();
        registry(REG_OTHER);                          // counter 3 -> expects Profile 4
        long t0 = freshDir("Profile 9", 0);
        Tab.allowDbClone(1);
        String[] m = meta();
        assertEquals(0, clone("bolt-container-1", t0, m));
        assertFalse(new File(new File(root, "Profile 9"), "Cookies").exists());
        assertEquals("unresolved", m[1]);
    }

    @Test
    public void leg1_twoFreshDirs_areAmbiguous_skip() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();
        registry(REG_OTHER);
        freshDir("Profile 4", 0);
        long t0 = freshDir("Profile 5", 0);
        Tab.allowDbClone(1);
        assertEquals(0, clone("bolt-container-1", t0, meta()));
        assertFalse(new File(new File(root, "Profile 4"), "Cookies").exists());
        assertFalse(new File(new File(root, "Profile 5"), "Cookies").exists());
    }

    @Test
    public void leg1_aStaleUnregisteredDir_isNeverTaken() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();
        registry(REG_OTHER);
        long old = freshDir("Profile 4", 10 * 60 * 1000L);   // ten minutes old
        Tab.allowDbClone(1);
        assertEquals(0, clone("bolt-container-1", System.currentTimeMillis(), meta()));
        assertFalse(new File(new File(root, "Profile 4"), "Cookies").exists());
        assertTrue(old < System.currentTimeMillis());
    }

    @Test
    public void leg1_noRegistryYet_theFirstProfileEver() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();                                 // no pref_store at all yet
        long t0 = freshDir("Profile 1", 0);
        Tab.allowDbClone(1);
        assertEquals(1, clone("bolt-container-1", t0, meta()));
        assertTrue(new File(new File(root, "Profile 1"), "Cookies").isFile());
    }

    @Test
    public void leg1_theWantIsOneShot_andAFreshOpenNeverClones() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        defaultJar();
        registry(REG_OTHER);
        freshDir("Profile 4", 0);
        // no want armed (a restore, or a Fresh open): nothing is cloned
        String[] m = meta();
        assertEquals(0, clone("bolt-container-1", System.currentTimeMillis(), m));
        assertEquals("nowant", m[1]);
        // armed then WITHDRAWN by a Fresh open: still nothing
        Tab.allowDbClone(1);
        Tab.withdrawDbClone(1);
        assertEquals(0, clone("bolt-container-1", System.currentTimeMillis(), m));
        // armed by a Copy-of-main: clones ONCE; the want is consumed
        Tab.allowDbClone(1);
        assertEquals(1, clone("bolt-container-1", freshDir("Profile 4", 0), m));
        String[] m2 = meta();
        assertEquals(0, clone("bolt-container-1", System.currentTimeMillis(), m2));
        assertEquals("nowant", m2[1]);
    }

    @Test
    public void leg1_suffixedWebViewRoot_resolvesItsOwnRegistry() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview_boltinc");
        root.mkdirs();
        defaultJar();
        registry("{\"profile.list\":[{\"name\":\"bolt-container-1\",\"path\":\"Profile 6\"}]}");
        new File(root, "Profile 6").mkdirs();
        Tab.allowDbClone(1);
        assertEquals(1, clone("bolt-container-1", 0L, meta()));
        assertTrue(new File(new File(root, "Profile 6"), "Cookies").isFile());
    }

    // ------------------------------------------------------------ leg 3 ---

    /** a registry-resolved container jar carrying Google rows + other rows. */
    private File poisonedJar() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        registry("{\"profile.list\":[{\"name\":\"bolt-container-1\",\"path\":\"Profile 2\"}]}");
        File jar = makeJar(new File(new File(root, "Profile 2"), "Cookies"), 2);
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(jar, null);
        db.execSQL("INSERT INTO cookies VALUES (1, '.google.com', 'SID', 'v', '/', 0, 1, 1, 1)");
        db.execSQL("INSERT INTO cookies VALUES (1, 'accounts.google.co.uk', '__Host-3PLSID', 'v', '/', 0, 1, 1, 1)");
        db.execSQL("INSERT INTO cookies VALUES (1, '.youtube.com', 'LOGIN_INFO', 'v', '/', 0, 1, 1, 1)");
        db.execSQL("INSERT INTO cookies VALUES (1, 'www.google.com.bd', 'NID', 'v', '/', 0, 1, 1, 1)");
        db.execSQL("INSERT INTO cookies VALUES (1, '.notgoogle.com', 'k', 'v', '/', 0, 1, 1, 1)");
        db.execSQL("INSERT INTO cookies VALUES (1, '.mygoogle.fr', 'k', 'v', '/', 0, 1, 1, 1)");
        db.close();
        return jar;
    }

    private static int rows(File jar, String where) {
        SQLiteDatabase db = SQLiteDatabase.openDatabase(jar.getAbsolutePath(), null,
                SQLiteDatabase.OPEN_READONLY);
        android.database.Cursor c = db.rawQuery("SELECT host_key, name FROM cookies WHERE " + where, null);
        int n = c.getCount();
        c.close();
        db.close();
        return n;
    }

    private static final String OTHERS = "host_key LIKE '%example.com%' OR host_key LIKE '%notgoogle.com'"
            + " OR host_key LIKE '%mygoogle.fr'";

    private void seedJar(boolean httpOnly) {
        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setCookie("https://accounts.google.com/", "__Secure-1PSID=g; Secure"
                + (httpOnly ? "; HttpOnly" : ""));
        cm.setCookie("https://www.example.com/", "SID=e; Secure; HttpOnly");
        cm.flush();
    }

    private String at(String url) {
        String v = CookieManager.getInstance().getCookie(url);
        return v == null ? "" : v;
    }

    /** a recorder manager (the Robolectric cookie shadow does NOT delete on
     *  an expire line, so the sweep is proven by the lines it EMITS). */
    static class Rec extends CookieManager {
        final java.util.List<String> lines = new java.util.ArrayList<>();
        final java.util.Map<String, String> jar = new java.util.HashMap<>();
        @Override public void setAcceptCookie(boolean a) {}
        @Override public boolean acceptCookie() { return true; }
        @Override public void setAcceptThirdPartyCookies(android.webkit.WebView w, boolean a) {}
        @Override public boolean acceptThirdPartyCookies(android.webkit.WebView w) { return false; }
        @Override public void setCookie(String url, String value) { lines.add(url + " :: " + value); }
        @Override public void setCookie(String url, String value, android.webkit.ValueCallback<Boolean> cb) {
            setCookie(url, value);
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public String getCookie(String url) { return jar.get(url); }
        @Override public void removeSessionCookie() {}
        @Override public void removeSessionCookies(android.webkit.ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public void removeAllCookie() {}
        @Override public void removeAllCookies(android.webkit.ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public boolean hasCookies() { return !jar.isEmpty(); }
        @Override public void removeExpiredCookie() {}
        @Override public void flush() {}
    }

    @Test
    public void leg3_theDbClear_deletesOnlyTheGoogleRows() throws Exception {
        File jar = poisonedJar();
        int gone = Tab.deleteGoogleRows(ctx, "bolt-container-1");
        assertEquals("every Google-family row (4 hosts)", 4, gone);
        assertEquals("every OTHER site's row survives", 4, rows(jar, OTHERS));
        assertEquals("no Google-family row is left", 0, rows(jar, Tab.GOOGLE_ROW_WHERE));
    }

    @Test
    public void leg3_phaseA_thenPhaseB_thePoisonedJarIsCleanAndMarked() throws Exception {
        File jar = poisonedJar();
        int a = Tab.googleRecoveryDb(ctx, 1, "bolt-container-1", false);
        assertTrue(a >= 0);
        assertEquals(0, rows(jar, Tab.GOOGLE_ROW_WHERE));
        Tab.googleRecoverySweep(ctx, 1, "bolt-container-1", false, a);
        assertTrue(com.bolt.browser.util.Prefs.get(ctx).s(Tab.GOOGLE_RECOVERY_MARKER, "").contains("|1|"));
        assertEquals("handled once: not due any more", -2, Tab.googleRecoveryDb(ctx, 1, "bolt-container-1", false));
    }

    @Test
    public void leg3_theSweep_emitsAnExpireLinePerGoogleCookie_withTheSecurePrefixRule() {
        Rec rec = new Rec();
        rec.jar.put("https://accounts.google.com/", "__Secure-1PSID=g; SID=g");
        rec.jar.put("https://www.example.com/", "SID=e");
        int hit = Tab.clearGoogleFamily(rec, new java.util.HashSet<String>());
        assertTrue(hit > 0);
        boolean secureLine = false, plainLine = false, domainLine = false, partitionedLine = false;
        for (String l : rec.lines) {
            assertFalse("every OTHER site stays untouched", l.contains("example.com"));
            assertTrue(l.contains("Max-Age=0") && l.contains("Expires=Thu, 01 Jan 1970"));
            if (l.contains("__Secure-1PSID=") && l.contains("; Secure")) secureLine = true;
            if (l.contains("SID=") && l.contains("Domain=google.com")) domainLine = true;
            if (l.contains("SID=") && l.contains("Partitioned")) partitionedLine = true;
        }
        assertTrue("a __Secure- name expires WITH Secure (Chromium refuses it otherwise)",
                secureLine);
        assertTrue("the Domain=<base> + Domain=.<base> twins ride the known-host sweep", domainLine);
        assertTrue("the CHIPS twin rides the https pass", partitionedLine);
        java.util.HashSet<String> rows = new java.util.HashSet<>();
        rows.add(".youtube.com|/|LOGIN_INFO|1|d");
        Rec rec2 = new Rec();
        Tab.clearGoogleFamily(rec2, rows);
        boolean exact = false;
        for (String l : rec2.lines) {
            if (l.equals("https://youtube.com/ :: LOGIN_INFO=; Expires=Thu, 01 Jan 1970 00:00:00 GMT"
                    + "; Max-Age=0; Path=/; Secure; Domain=youtube.com")) exact = true;
        }
        assertTrue("the exact row pass emits host+path+name+domain line", exact);
    }

    @Test
    public void leg3_aFreshClone_isMarkedNeverWiped() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        seedJar(true);
        assertEquals(-2, Tab.googleRecoveryDb(ctx, 7, "bolt-container-7", true));
        Tab.googleRecoverySweep(ctx, 7, "bolt-container-7", true, -2);
        assertNotEquals("the faithful clone's Google set survives", "", at("https://accounts.google.com/"));
        assertTrue(com.bolt.browser.util.Prefs.get(ctx).s(Tab.GOOGLE_RECOVERY_MARKER, "").contains("|7|"));
        assertEquals(-2, Tab.googleRecoveryDb(ctx, 7, "bolt-container-7", false));
    }

    @Test
    public void leg3_aLockedJar_isNeverMarked() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        poisonedJar();
        SQLiteDatabase live = SQLiteDatabase.openOrCreateDatabase(
                new File(new File(root, "Profile 2"), "Cookies"), null);   // Chromium's live handle
        live.execSQL("BEGIN EXCLUSIVE");
        int a = Tab.googleRecoveryDb(ctx, 1, "bolt-container-1", false);
        assertEquals("the clear FAILED, so it is not claimed", -1, a);
        Tab.googleRecoverySweep(ctx, 1, "bolt-container-1", false, a);
        assertEquals("not marked -> retried on the next construction", "",
                com.bolt.browser.util.Prefs.get(ctx).s(Tab.GOOGLE_RECOVERY_MARKER, ""));
        live.execSQL("COMMIT");
        live.close();
    }

    @Test
    public void leg3_noJarYet_nothingToClear_marked() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        seedJar(false);
        int a = Tab.googleRecoveryDb(ctx, 3, "bolt-container-3", false);
        assertEquals(0, a);
        Tab.googleRecoverySweep(ctx, 3, "bolt-container-3", false, a);
        assertTrue(com.bolt.browser.util.Prefs.get(ctx).s(Tab.GOOGLE_RECOVERY_MARKER, "").contains("|3|"));
    }

    @Test
    public void theGoogleFamilyPredicate_alsoMatchesTheHost_ccTldsTheBaseRuleMisses() {
        // (the loop review) Fx.baseDomain keeps a two-part suffix only when
        // its list knows it (google.com.bd is listed; google.com.pe is not)
        for (String h : new String[]{"accounts.google.com", "www.google.co.in",
                "accounts.google.com.bd", "google.co.uk", "m.google.de",
                "www.youtube.com", "m.youtube.com", "youtu.be"}) {
            assertTrue("a Google-family host: " + h, Tab.isGoogleAuthHost(h));
        }
        for (String h : new String[]{"example.com", "mygoogle.com", "google.", "google",
                "xgoogle.co.in", "www.example.com", "youtube.org"}) {
            assertFalse("NOT a Google-family host: " + h, Tab.isGoogleAuthHost(h));
        }
        // com.pe is NOT in Fx's two-part list -> the base rule reduces it
        // to "com.pe"; the HOST rule still names it
        assertEquals("com.pe", com.bolt.browser.util.Fx.baseDomain("accounts.google.com.pe"));
        assertFalse(Tab.isGoogleAuthBase(com.bolt.browser.util.Fx.baseDomain("accounts.google.com.pe")));
        assertTrue(Tab.isGoogleAuthHost("accounts.google.com.pe"));
    }

    @Test
    public void leg3_theDeletedRows_rideTheSweep_asExactLines() throws Exception {
        poisonedJar();
        int a = Tab.googleRecoveryDb(ctx, 1, "bolt-container-1", false);
        assertEquals(4, a);
        assertTrue("the deleted rows (host|path|name|secure) are kept for the sweep",
                Tab.sDeletedGoogleRows.contains(".google.com|/|SID|1|d")
                && Tab.sDeletedGoogleRows.contains("www.google.com.bd|/|NID|1|d"));
        Rec rec = new Rec();
        Tab.clearGoogleFamily(rec, new java.util.HashSet<>(Tab.sDeletedGoogleRows));
        boolean bd = false;
        for (String l : rec.lines) {
            // a host-only row: the expire line lands on ITS host, no Domain
            if (l.startsWith("https://www.google.com.bd/ :: NID=; Expires=Thu, 01 Jan 1970")
                    && l.contains("Secure") && !l.contains("Domain=")) bd = true;
        }
        assertTrue("the sweep emits the ccTLD row's own expire line (host-only, +Secure)", bd);
    }

    @Test
    public void theGoogleFamilyPredicate() {
        assertTrue(Tab.isGoogleAuthBase("google.com"));
        assertTrue(Tab.isGoogleAuthBase("google.co.uk"));
        assertTrue(Tab.isGoogleAuthBase("google.com.bd"));
        assertTrue(Tab.isGoogleAuthBase("youtube.com"));
        assertFalse(Tab.isGoogleAuthBase("example.com"));
        assertFalse(Tab.isGoogleAuthBase("goog.le"));      // no TLD dot after the label
        assertFalse(Tab.isGoogleAuthBase(""));
        assertFalse(Tab.isGoogleAuthBase(null));
    }
}
