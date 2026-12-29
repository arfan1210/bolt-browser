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
 * v1.4.37-beta94 (P1) — THE ONE-TIME REFRESH of a stale dest (once per
 * container per version; never while a sibling tab holds a live
 * WebView), + the carried-clone flag the lossy call site reads. The
 * beta93 recovery clear + Google predicates are RETIRED (pinned gone).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerCloneTest {

    private Context ctx;
    private File root;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.util.Prefs.get(ctx).set(Tab.DB_REFRESH_MARKER, "");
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

    // ------------------------------------------------ v1.4.37-beta94 (P1)
    // THE ONE-TIME REFRESH: a STALE dest refreshes ONCE per container
    // (marker ctrDbRefresh241) and only when no sibling tab of this
    // container holds a live WebView. NEVER a live DB.

    private java.io.File staleDest() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        defaultJar();
        registry("{\"profile.list\":[{\"name\":\"bolt-container-1\",\"path\":\"Profile 2\"}]}");
        return makeJar(new File(new File(root, "Profile 2"), "Cookies"), 7);
    }

    private String marker() {
        return com.bolt.browser.util.Prefs.get(ctx).s(Tab.DB_REFRESH_MARKER, "");
    }

    @Test
    public void leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive() throws Exception {
        File live = staleDest();
        byte[] stale = bytes(live);
        File src = new File(new File(root, "Default"), "Cookies");
        Tab.allowDbClone(1);
        String[] m = meta();
        int files = clone("bolt-container-1", 0L, m);
        assertEquals("main's jar replaced the stale one", 1, files);
        assertEquals("refresh", m[1]);
        assertArrayEquals("the dest is now main's jar, byte-exact", bytes(src), bytes(live));
        assertEquals("main's 3 rows, not the stale 7", 3, rows(live, "1=1"));
        assertTrue("the marker names the container", marker().contains("|1|"));
        // the SECOND copy-open: handled once — the dest is left alone
        byte[] fresh = bytes(live);
        Tab.allowDbClone(1);
        String[] m2 = meta();
        assertEquals(0, clone("bolt-container-1", 0L, m2));
        assertEquals("exists", m2[1]);
        assertArrayEquals(fresh, bytes(live));
        assertEquals("the stale 7-row jar was replaced", 3, rows(live, "1=1"));
    }

    @Test
    public void leg1_aSiblingWithALiveWebView_neverOverwrites() throws Exception {
        File live = staleDest();
        byte[] before = bytes(live);
        Tab t = new Tab();
        t.profileId = 1;
        t.web = new android.webkit.WebView(ctx);
        TabManager.get(ctx).tabs.add(t);
        try {
            assertTrue(Tab.containerSiblingLive(ctx, 1));
            Tab.allowDbClone(1);
            String[] m = meta();
            assertEquals(0, clone("bolt-container-1", 0L, m));
            assertEquals("exists-live", m[1]);
            assertArrayEquals("a LIVE Chromium's DB is never overwritten", before, bytes(live));
            assertEquals("never marked — it retries when the sibling is gone", "", marker());
            // the sibling dies: the refresh may run
            TabManager.get(ctx).tabs.remove(t);
            assertFalse(Tab.containerSiblingLive(ctx, 1));
            Tab.allowDbClone(1);
            assertEquals(1, clone("bolt-container-1", 0L, meta()));
            assertTrue(marker().contains("|1|"));
        } finally {
            TabManager.get(ctx).tabs.remove(t);
        }
    }

    @Test
    public void leg1_refresh_needsTheWant_aRestoreNeverTouchesTheJar() throws Exception {
        File live = staleDest();
        byte[] before = bytes(live);
        String[] m = meta();
        assertEquals(0, clone("bolt-container-1", 0L, m));
        assertEquals("nowant", m[1]);
        assertArrayEquals(before, bytes(live));
        assertEquals("", marker());
    }

    @Test
    public void leg1_refresh_deletesTheOldWalJournalShmSiblings() throws Exception {
        File live = staleDest();
        File dir = live.getParentFile();
        for (String s : new String[]{"-wal", "-journal", "-shm"}) write(new File(dir, "Cookies" + s), "junk");
        Tab.allowDbClone(1);
        String[] m = meta();
        assertEquals(1, clone("bolt-container-1", 0L, m));
        assertEquals("refresh", m[1]);
        for (String s : new String[]{"-wal", "-journal", "-shm"}) {
            assertFalse("the old " + s + " is gone (the source carries none)",
                    new File(dir, "Cookies" + s).exists());
        }
        assertEquals(3, rows(live, "1=1"));
    }

    @Test
    public void theCarriedFlag_markedByTheConstruction_withdrawnByAFreshOpen() {
        assertFalse(Tab.dbCloneCarried(5));
        Tab.markDbCloneCarried(5);
        assertTrue("the lossy call site sees the faithful clone carried", Tab.dbCloneCarried(5));
        Tab.withdrawDbClone(5);
        assertFalse("a Fresh open forgets it (a Fresh starts clean)", Tab.dbCloneCarried(5));
    }

    @Test
    public void theRetiredBeta93MachineryIsGone() {
        java.lang.reflect.Method[] ms = Tab.class.getDeclaredMethods();
        for (java.lang.reflect.Method m : ms) {
            String n = m.getName();
            assertFalse("retired: " + n, n.startsWith("googleRecovery") || n.equals("deleteGoogleRows")
                    || n.startsWith("clearGoogleFamily") || n.equals("googleRows")
                    || n.startsWith("isGoogleAuth"));
        }
    }
}
