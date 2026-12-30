package com.bolt.browser.core;

import android.content.Context;
import android.database.sqlite.SQLiteDatabase;

import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileInputStream;
import java.util.HashMap;
import java.util.HashSet;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta100 (P2) — THE FILE-CLONE SEED probes (the V4 law: the REAL
 * statics of Tab under Robolectric against REAL Chromium-shaped SQLite jars
 * — the same fixture law as CookieDbTest: the meta table carries
 * sql::MetaTable's OWN schema, the cookies table the real column set). The
 * seed's every law is pinned: the deterministic DIR-DIFF resolution (exactly
 * ONE new "Profile &lt;n&gt;" dir → via=new-dir), the registry leg for a
 * pre-existing profile (via=registry), the GATE (a populated dest is NEVER
 * overwritten — the container's own session is sacred; only OUR OWN
 * zero-row jar in a profile created THIS session is replaced), the
 * read-only-cursor snapshot copy, the one-shot want (never armed → null),
 * and the honest skips (no-source, ambiguous). Every test uses its OWN
 * profile number + dir names — the static session state of one probe never
 * leaks into another.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerSeedTest {

    private Context ctx;
    private File dataRoot;
    private File webviewRoot;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        dataRoot = ctx.getFilesDir().getParentFile();
        webviewRoot = new File(dataRoot, "app_webview");
        // a clean app_webview root per test (Robolectric gives each test
        // its own data dir; this is the belt under that brace)
        deleteRecursively(webviewRoot);
        deleteRecursively(new File(dataRoot, "app_webview_spare"));
        // v1.4.37-beta106: BoltApp.onCreate launches the one-time deep reclaim
        // on a daemon thread. Let that empty-dir startup pass finish before a
        // probe builds its fixture, so the worker never races the fixture.
        long settle = System.currentTimeMillis() + 2000L;
        while (System.currentTimeMillis() < settle
                && !com.bolt.browser.util.StorageTruth.deepReclaimDone(ctx)) {
            Thread.sleep(20L);
        }
    }

    private static void deleteRecursively(File f) {
        if (f == null || !f.exists()) return;
        File[] kids = f.listFiles();
        if (kids != null) {
            for (File k : kids) deleteRecursively(k);
        }
        if (!f.delete() && f.exists()) {
            throw new IllegalStateException("fixture could not clean " + f);
        }
    }

    /** a Chromium-shaped Cookies store with [rows] google rows — main's
     *  own jar (the meta table carries Chromium's sql::MetaTable schema). */
    private File makeMainJar(int rows) throws Exception {
        File f = new File(new File(webviewRoot, "Default"), "Cookies");
        f.getParentFile().mkdirs();
        makeChromiumJar(f, rows);
        return f;
    }

    private void makeChromiumJar(File f, int rows) {
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(f, null);
        db.execSQL("CREATE TABLE meta (key LONGVARCHAR NOT NULL UNIQUE PRIMARY KEY, value LONGVARCHAR)");
        db.execSQL("INSERT INTO meta VALUES ('version', '24')");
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
        for (int i = 0; i < rows; i++) {
            db.execSQL("INSERT INTO cookies (host_key, top_frame_site_key, name, value,"
                    + " encrypted_value, path, expires_utc, is_secure, is_httponly, has_expires,"
                    + " samesite) VALUES (?, '', ?, '', ?, '/', 0, 1, 1, 1, 0)",
                    new Object[]{".google.com", "cookie" + i,
                            new byte[]{9, 9, 9, 9, 9, 9, 9, 9}});
        }
        db.close();
    }

    private static long rowCount(File jar) {
        SQLiteDatabase db = SQLiteDatabase.openDatabase(jar.getAbsolutePath(), null,
                SQLiteDatabase.OPEN_READONLY);
        try (android.database.Cursor c = db.rawQuery("SELECT COUNT(*) FROM cookies", null)) {
            return c.moveToFirst() ? c.getLong(0) : -1L;
        } finally {
            db.close();
        }
    }

    private static byte[] bytes(File f) throws Exception {
        byte[] out = new byte[(int) f.length()];
        try (FileInputStream in = new FileInputStream(f)) {
            int off = 0;
            while (off < out.length) {
                int r = in.read(out, off, out.length - off);
                if (r < 0) break;
                off += r;
            }
        }
        return out;
    }

    /** pref_store's profile.list: name → "Profile K" (the registry leg). */
    private void writeRegistry(String name, String rel) throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 99, \"profile.list\":"
                + " [{\"name\": \"Default\", \"path\": \"Default\"},"
                + " {\"name\": \"" + name + "\", \"path\": \"" + rel + "\"}]}");
        w.close();
    }

    private static HashMap<String, HashSet<String>> before(String rootName,
            String... dirs) {
        HashMap<String, HashSet<String>> out = new HashMap<>();
        HashSet<String> set = new HashSet<>();
        for (String d : dirs) set.add(d);
        out.put(rootName, set);
        return out;
    }

    private static HashMap<String, HashSet<String>> emptyBefore() {
        return new HashMap<>();
    }

    /** ONE new dir between before and now → via=new-dir; the jar lands
     *  BYTE-EXACT and the outcome names it. */
    @Test
    public void aNewProfileDir_resolvesByDirDiff_andClonesMainJar() throws Exception {
        makeMainJar(4);
        new File(webviewRoot, "Profile 31").mkdirs();   // the registration just made it
        Tab.armSeedClone(31);
        String[] out = Tab.seedContainerFromMain(ctx, 31, emptyBefore());
        assertNotNull(out);
        assertNull("the clone succeeded (no skip reason): " + out[4], out[4]);
        assertEquals("files copied", "1", out[0]);
        assertEquals("Profile 31", out[1]);
        assertEquals("new-dir", out[2]);
        assertEquals("the read-only cursor held the source", "1", out[3]);
        File dest = new File(new File(webviewRoot, "Profile 31"), "Cookies");
        assertTrue(dest.isFile());
        assertEquals("byte-exact copy", 4, rowCount(dest));
        assertArrayEquals(bytes(new File(new File(webviewRoot, "Default"), "Cookies")),
                bytes(dest));
    }

    /** a POPULATED dest jar is NEVER overwritten (the container's own
     *  session is sacred) — even when the dir-diff would call it new. */
    @Test
    public void aPopulatedDest_isNeverOverwritten() throws Exception {
        makeMainJar(4);
        File destDir = new File(webviewRoot, "Profile 32");
        destDir.mkdirs();
        makeChromiumJar(new File(destDir, "Cookies"), 2);   // the container's OWN session
        Tab.armSeedClone(32);
        String[] out = Tab.seedContainerFromMain(ctx, 32, emptyBefore());
        assertNotNull(out);
        assertEquals("the skip reason", "exists", out[4]);
        assertEquals("the own jar is untouched", 2L, rowCount(new File(destDir, "Cookies")));
    }

    /** a ZERO-ROW jar in a profile created THIS session is our own empty
     *  jar — it is replaced by main's. */
    @Test
    public void aZeroRowSessionDest_isReplaced() throws Exception {
        makeMainJar(4);
        File destDir = new File(webviewRoot, "Profile 33");
        destDir.mkdirs();
        makeChromiumJar(new File(destDir, "Cookies"), 0);   // Chromium's empty at-registration jar
        Tab.armSeedClone(33);
        String[] out = Tab.seedContainerFromMain(ctx, 33, emptyBefore());
        assertNotNull(out);
        assertNull("replaced, not skipped: " + out[4], out[4]);
        assertEquals("main's rows landed", 4L, rowCount(new File(destDir, "Cookies")));
    }

    /** a ZERO-ROW jar in a profile that existed BEFORE this session is
     *  FOREIGN — never replaced (the gate never guesses ownership). */
    @Test
    public void aZeroRowForeignDest_isNeverTouched() throws Exception {
        makeMainJar(4);
        File destDir = new File(webviewRoot, "Profile 34");
        destDir.mkdirs();
        makeChromiumJar(new File(destDir, "Cookies"), 0);
        String name34 = Tab.CONTAINER_PROFILE_PREFIX + "34-foreign-0";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p34", name34).commit();
        writeRegistry(name34, "Profile 34");
        Tab.armSeedClone(34);
        String[] out = Tab.seedContainerFromMain(ctx, 34,
                before("app_webview", "Profile 34"));   // existed before
        assertNotNull(out);
        assertEquals("the skip reason", "exists", out[4]);
        assertEquals("registry", out[2]);
        assertEquals("the foreign jar is untouched", 0L,
                rowCount(new File(destDir, "Cookies")));
    }

    /** the registry leg clones into a pre-existing profile whose jar is
     *  ABSENT (a container whose earlier seed failed — the re-seed path). */
    @Test
    public void theRegistryLeg_clonesWhenDestAbsent() throws Exception {
        makeMainJar(3);
        File destDir = new File(webviewRoot, "Profile 35");
        destDir.mkdirs();   // no Cookies file at all
        String name35 = Tab.CONTAINER_PROFILE_PREFIX + "35-reseed-1";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p35", name35).commit();
        writeRegistry(name35, "Profile 35");
        Tab.armSeedClone(35);
        String[] out = Tab.seedContainerFromMain(ctx, 35,
                before("app_webview", "Profile 35"));
        assertNotNull(out);
        assertNull("cloned via registry: " + out[4], out[4]);
        assertEquals("Profile 35", out[1]);
        assertEquals("registry", out[2]);
        assertEquals("main's rows landed", 3L, rowCount(new File(destDir, "Cookies")));
    }

    /** TWO new dirs at once → ambiguous → an honest skip, never a guess. */
    @Test
    public void twoNewDirs_isAmbiguous() throws Exception {
        makeMainJar(2);
        new File(webviewRoot, "Profile 36").mkdirs();
        new File(webviewRoot, "Profile 37").mkdirs();
        Tab.armSeedClone(36);
        String[] out = Tab.seedContainerFromMain(ctx, 36, emptyBefore());
        assertNotNull(out);
        assertEquals("the skip reason", "ambiguous", out[4]);
        assertTrue("nothing landed",
                !new File(new File(webviewRoot, "Profile 36"), "Cookies").exists()
                        && !new File(new File(webviewRoot, "Profile 37"), "Cookies").exists());
    }

    /** never armed (a Fresh open, a restore, a rebuild) → null: this
     *  construction is not a seeded open. */
    @Test
    public void notArmed_returnsNull() throws Exception {
        makeMainJar(2);
        new File(webviewRoot, "Profile 38").mkdirs();
        String[] out = Tab.seedContainerFromMain(ctx, 38, emptyBefore());
        assertNull(out);
        assertTrue("nothing landed",
                !new File(new File(webviewRoot, "Profile 38"), "Cookies").exists());
    }

    /** main has no jar at all → an honest skip with a reason. */
    @Test
    public void noMainJar_skips() throws Exception {
        new File(webviewRoot, "Profile 39").mkdirs();
        Tab.armSeedClone(39);
        String[] out = Tab.seedContainerFromMain(ctx, 39, emptyBefore());
        assertNotNull(out);
        assertEquals("the skip reason", "no-source", out[4]);
    }

    /** the arm is one-shot: a second construction of the same container
     *  never re-seeds (the outcome was consumed with the first). */
    @Test
    public void theWantIsOneShot() throws Exception {
        makeMainJar(2);
        new File(webviewRoot, "Profile 40").mkdirs();
        Tab.armSeedClone(40);
        assertNotNull(Tab.seedContainerFromMain(ctx, 40, emptyBefore()));
        // the second construction: nothing armed anymore
        assertNull(Tab.seedContainerFromMain(ctx, 40, emptyBefore()));
        assertEquals("the first clone's rows are still there (never re-seeded)", 2L,
                rowCount(new File(new File(webviewRoot, "Profile 40"), "Cookies")));
    }

    /** v1.4.37-beta101 (P2) — the WHOLE-PROFILE seed: main's DOM/storage
     *  trees (Local Storage, IndexedDB, Service Worker...) land beside the
     *  Cookies DB in the dest profile dir; LOCK files are not copied; main's
     *  own tree is untouched. Cookies alone left Google at "problem with
     *  your cookies" and chess.com at "you're logged out". */
    @Test
    public void wholeProfileSeed_copiesStorageDirsBesideCookies() throws Exception {
        makeMainJar(2);
        File srcProfile = new File(webviewRoot, "Default");
        File local = new File(new File(srcProfile, "Local Storage"), "leveldb");
        local.mkdirs();
        writeText(new File(local, "CURRENT"), "MANIFEST-000001\n");
        writeText(new File(local, "000003.log"), "zai=account-A");
        writeText(new File(local, "LOCK"), "");
        File idb = new File(new File(srcProfile, "IndexedDB"),
                "https_chess.com_0.indexeddb.leveldb");
        idb.mkdirs();
        writeText(new File(idb, "CURRENT"), "MANIFEST-000001\n");
        new File(webviewRoot, "Profile 41").mkdirs();
        Tab.armSeedClone(41);
        String[] out = Tab.seedContainerFromMain(ctx, 41, emptyBefore());
        assertNotNull(out);
        assertNull("seed succeeded: " + out[4], out[4]);
        assertEquals("cookies + 3 storage files", "4", out[0]);
        assertEquals("3 storage files", "3", out[5]);
        File dest = new File(webviewRoot, "Profile 41");
        File destLocal = new File(new File(dest, "Local Storage"), "leveldb");
        assertTrue("Local Storage CURRENT copied", new File(destLocal, "CURRENT").isFile());
        assertEquals("the log bytes are copied verbatim", "zai=account-A",
                readText(new File(destLocal, "000003.log")));
        assertTrue("LOCK files are never copied", !new File(destLocal, "LOCK").exists());
        assertTrue("IndexedDB copied", new File(new File(dest,
                "IndexedDB/https_chess.com_0.indexeddb.leveldb"), "CURRENT").isFile());
        assertEquals("the jar copied too", 2L, rowCount(new File(dest, "Cookies")));
        assertTrue("main's Local Storage is untouched", new File(local, "LOCK").isFile());
    }

    /** v1.4.37-beta101 (P1) — EVERY open allocates a BRAND-NEW profile name
     *  in the beta101 namespace ("bolt-cv2-<slot>-<gen>"), persisted per slot
     *  (commit) and unique per open — a legacy "bolt-container-<n>" jar is
     *  never selected for a new open. */
    @Test
    public void containerProfileNames_areNewNamespace_uniqueAndPersisted() throws Exception {
        String a = Tab.allocContainerProfileName(ctx, 51);
        assertNotNull(a);
        assertTrue("new namespace: " + a,
                a.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "51-"));
        assertTrue("never the legacy name", !a.equals("bolt-container-51"));
        String b = Tab.allocContainerProfileName(ctx, 51);
        assertTrue("a second open allocates a NEW name: " + b, !a.equals(b));
        assertTrue(b.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "51-"));
        assertEquals("the slot resolves the latest allocated name", b,
                Tab.containerProfileName(ctx, 51));
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        assertEquals("persisted synchronously", b, sp.getString("p51", null));
        String c = Tab.allocContainerProfileName(ctx, 52);
        assertTrue(c.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "52-"));
        assertTrue("different slots carry different names", !c.equals(b));
    }

    /** v1.4.37-beta101 (P1) — a slot restored with NO beta101 mapping (a
     *  legacy "bolt-container-<n>" tab) lazily allocates a NEW-namespace
     *  empty profile instead of re-attaching the poisoned legacy jar. */
    @Test
    public void unmappedSlot_allocatesANewNamespaceProfile() throws Exception {
        String n = Tab.containerProfileName(ctx, 53);
        assertNotNull(n);
        assertTrue("a restored legacy slot never resolves to the old jar: " + n,
                n.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "53-"));
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        assertEquals(n, sp.getString("p53", null));
    }

    /** v1.4.37-beta102 (P1) / beta104 (A3) — THE ORPHAN SWEEP: a registered
     *  bolt-cv2-* profile that is NOT any slot's current mapping is deleted;
     *  the mapped name and foreign/unregistered dirs stay. beta104 also
     *  reclaims registered legacy bolt-container-* dirs. */
    @Test
    public void orphanedContainerProfiles_arePruned_mappedOnesKept() throws Exception {
        // the slot's current mapping, persisted straight (no alloc → no
        // background sweep racing this fixture)
        String kept = Tab.CONTAINER_PROFILE_PREFIX + "61-kept-0";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p61", kept).commit();
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 99, \"profile.list\":["
                + "{\"name\": \"Default\", \"path\": \"Default\"},"
                + "{\"name\": \"" + kept + "\", \"path\": \"Profile 60\"},"
                + "{\"name\": \"bolt-cv2-60-old-1\", \"path\": \"Profile 61\"},"
                + "{\"name\": \"bolt-container-60\", \"path\": \"Profile 62\"},"
                + "{\"name\": \"some-other-profile\", \"path\": \"Profile 63\"}]}");
        w.close();
        for (int k = 60; k <= 63; k++) {
            writeText(new File(new File(webviewRoot, "Profile " + k), "Cookies"), "x");
        }
        new File(webviewRoot, "Profile 64").mkdirs();   // unregistered stray
        int removed = Tab.pruneContainerProfiles(ctx);
        assertEquals("the orphan + the legacy corpse were pruned", 2, removed);
        assertTrue("the orphan dir is gone",
                !new File(webviewRoot, "Profile 61").exists());
        assertTrue("the mapped profile stays",
                new File(new File(webviewRoot, "Profile 60"), "Cookies").isFile());
        assertTrue("the legacy bolt-container-* profile is reclaimed",
                !new File(webviewRoot, "Profile 62").exists());
        assertTrue("a foreign namespace profile stays",
                new File(new File(webviewRoot, "Profile 63"), "Cookies").isFile());
        assertTrue("an unregistered stray dir stays",
                new File(webviewRoot, "Profile 64").isDirectory());
    }

    /** v1.4.37-beta102 (P1) — an unreadable registry skips that root: the
     *  sweep never guesses and never deletes on a bad read. */
    @Test
    public void prune_skipsUnreadableRegistry_neverDeletes() throws Exception {
        writeText(new File(webviewRoot, "pref_store"), "not json at all");
        writeText(new File(new File(webviewRoot, "Profile 71"), "Cookies"), "x");
        assertEquals("nothing pruned from an unreadable registry", 0,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("the dir stays", new File(webviewRoot, "Profile 71").isDirectory());
    }

    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable
     *  across reopens: hasContainerProfile true + containerProfileName
     *  returns the SAME name instead of allocating a new one. */
    @Test
    public void hasContainerProfile_tracksPersistedIdentity() throws Exception {
        assertTrue("no identity yet", !Tab.hasContainerProfile(ctx, 81));
        String a = Tab.containerProfileName(ctx, 81);
        assertNotNull(a);
        assertTrue("a persisted identity exists after the first open",
                Tab.hasContainerProfile(ctx, 81));
        assertEquals("reopen reattaches the SAME profile", a,
                Tab.containerProfileName(ctx, 81));
        // v1.4.37-beta104 (A1 fix) — Fresh never lands on a persisted slot
        // and never clears its saved identity: reserve every slot 1..20
        // except 7, persist 7, and check the Fresh chooser skips it.
        String saved = Tab.containerProfileName(ctx, 7);
        assertTrue("slot 7 has a persisted identity",
                Tab.hasContainerProfile(ctx, 7));
        boolean[] allBut7 = new boolean[21];
        for (int i = 1; i <= 20; i++) if (i != 7) allBut7[i] = true;
        assertEquals("Fresh refuses a slot with a saved identity", 21,
                Tab.freshContainerSlot(ctx, allBut7));
        boolean[] none = new boolean[21];
        assertTrue("Fresh picks a free slot without an identity",
                Tab.freshContainerSlot(ctx, none) != 7);
        assertEquals("the saved identity is still intact", saved,
                Tab.containerProfileName(ctx, 7));
    }

    /** v1.4.37-beta104 (A2) — the container profile name rides Tab.toJson
     *  ("cpn") so workspace snapshots never swap two containers' jars. */
    @Test
    public void tabJson_carriesContainerProfileName() throws Exception {
        Tab t = new Tab();
        t.profileId = 82;
        t.containerProfile = Tab.CONTAINER_PROFILE_PREFIX + "82-tab-1";
        org.json.JSONObject o = t.toJson();
        assertEquals("the tab carries its persistent profile name",
                t.containerProfile, o.optString("cpn", ""));
    }

    /** v1.4.37-beta104 (A3) — registered legacy bolt-container-* dirs are
     *  reclaimed by the sweep (the 43 MB of abandoned beta92-100 jars). */
    @Test
    public void legacyContainerProfiles_areReclaimedOnSweep() throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"bolt-container-91\", \"path\": \"Profile 91\"},"
                + "{\"name\": \"some-other\", \"path\": \"Profile 92\"}]}");
        w.close();
        writeText(new File(new File(webviewRoot, "Profile 91"), "Cookies"), "x");
        writeText(new File(new File(webviewRoot, "Profile 92"), "Cookies"), "x");
        assertEquals("the legacy dir was reclaimed", 1,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("legacy dir gone",
                !new File(webviewRoot, "Profile 91").exists());
        assertTrue("foreign profile stays",
                new File(new File(webviewRoot, "Profile 92"), "Cookies").isFile());
    }

    /** v1.4.37-beta102 (P2) — seedCopyArmed reflects the one-shot copy want
     *  (the no-wait door reads it): false -> armed true -> consumed false;
     *  a withdrawn (Fresh) arm reads false too. */
    @Test
    public void seedCopyArmed_tracksTheOneShotWant() throws Exception {
        int n = 72;
        assertTrue("nothing armed yet", !Tab.seedCopyArmed(n));
        Tab.armSeedClone(n);
        assertTrue("armed", Tab.seedCopyArmed(n));
        assertTrue("the one-shot take consumes it", Tab.takeSeedWant(n));
        assertTrue("consumed -> not armed", !Tab.seedCopyArmed(n));
        Tab.armSeedClone(n);
        Tab.withdrawSeedClone(n);
        assertTrue("withdrawn (Fresh) -> not armed", !Tab.seedCopyArmed(n));
    }

    /** v1.4.37-beta106 (P1) — THE STORAGE RECLAMATION PROBE: closing a
     *  container tab deletes its WebView profile directory immediately and
     *  drops its slot identity. The dir must be gone within the 5 s target. */
    @Test
    public void closeContainerTab_deletesProfileDir_immediately() throws Exception {
        final int slot = 90;
        final String name = Tab.CONTAINER_PROFILE_PREFIX + "90-close-1";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p" + slot, name).commit();
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"" + name + "\", \"path\": \"Profile 90\"}]}");
        w.close();
        File dir = new File(webviewRoot, "Profile 90");
        writeText(new File(dir, "Cookies"), "cookies");
        writeText(new File(new File(dir, "Cache"), "blob.bin"), "cache-data");
        assertTrue("fixture profile dir exists", dir.isDirectory());

        TabManager tm = TabManager.get(ctx);
        synchronized (tm.tabs) { tm.tabs.clear(); }
        Tab t = new Tab();
        t.profileId = slot;
        t.containerProfile = name;
        t.isHome = true;
        tm.addTab(t);
        tm.close(0);

        long deadline = System.currentTimeMillis() + 5000L;
        while (dir.exists() && System.currentTimeMillis() < deadline) {
            Thread.sleep(50L);
        }
        assertTrue("profile dir deleted within 5 s of close", !dir.exists());
        assertTrue("closed container's identity is gone forever",
                !Tab.hasContainerProfile(ctx, slot));
    }

    /** v1.4.37-beta106 (P3) — THE PER-PROFILE CACHE CAP: a profile whose
     *  cache subtrees exceed 50 MB is evicted (images/fonts re-download). */
    @Test
    public void cacheBudget_evictsProfileOver50MB() throws Exception {
        File cache = new File(new File(webviewRoot, "Profile 91"), "Cache");
        cache.mkdirs();
        java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                new File(cache, "big.bin"), "rw");
        try { raf.setLength(51L * 1024 * 1024); } finally { raf.close(); }
        long freed = com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        assertTrue("the 50 MB profile cap fired: freed=" + freed,
                freed >= 50L * 1024 * 1024);
        assertTrue("the over-cap cache entry was evicted",
                !new File(cache, "big.bin").exists());
        assertTrue("the profile dir itself stays", cache.getParentFile().isDirectory());
    }

    /** v1.4.37-beta106 (P3) — THE 200 MB DATA BUDGET PROBE: ten container
     *  profiles with 25 MB caches each (250 MB total) are trimmed under the
     *  total data-dir budget, and the profiles stay registered. */
    @Test
    public void cacheBudget_tenContainers_stayUnder200MB() throws Exception {
        // a previous test's async close-time budget pass may still be running;
        // let it settle before building this fixture (no assertion weakened).
        long settle = System.currentTimeMillis() + 3000L;
        while (System.currentTimeMillis() < settle && dirBytes(dataRoot) > 4L * 1024 * 1024) {
            Thread.sleep(50L);
        }
        for (int i = 0; i < 10; i++) {
            File cache = new File(new File(webviewRoot, "Profile " + (92 + i)), "Cache");
            cache.mkdirs();
            java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                    new File(cache, "video.bin"), "rw");
            try { raf.setLength(25L * 1024 * 1024); } finally { raf.close(); }
        }
        assertTrue("fixture starts over the 200 MB budget",
                dirBytes(dataRoot) > 200L * 1024 * 1024);
        com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        assertTrue("total app data dir is under 200 MB after the budget pass: "
                + dirBytes(dataRoot), dirBytes(dataRoot) < 200L * 1024 * 1024);
        assertTrue("all ten profile dirs still exist",
                new File(webviewRoot, "Profile 92").isDirectory()
                        && new File(webviewRoot, "Profile 101").isDirectory());
    }

    /** v1.4.37-beta106 (P1.1) — the storage breakdown names every class and
     *  totalMB matches the data-dir walk (Android Settings Data excludes the
     *  top-level cache/code_cache dirs) within +/-5%. */
    @Test
    public void storageBreakdown_reportsEveryClassAndTrueTotal() throws Exception {
        writeText(new File(new File(webviewRoot, "Default"), "Cookies"), "cookie");
        writeText(new File(new File(new File(webviewRoot, "Default"), "Cache"), "c.bin"), "cache");
        writeText(new File(new File(webviewRoot, "Profile 80"), "Cookies"), "p-cookie");
        writeText(new File(new File(new File(webviewRoot, "Profile 80"), "Cache"), "p.bin"), "p-cache");
        writeText(new File(new File(ctx.getFilesDir(), "switch_snaps"), "1.jpg"), "snap");
        writeText(new File(new File(ctx.getFilesDir(), "filters"), "builtin_hzpro.txt"), "filters");
        writeText(new File(ctx.getFilesDir(), "passwords.dat"), "vault");
        writeText(new File(ctx.getFilesDir(), "bookmarks.json"), "[]");
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://a\",\"hist\":\"" + repeat('A', 600) + "\"}]");
        writeText(new File(new File(dataRoot, "databases"), "app.db"), "db");
        writeText(new File(new File(dataRoot, "shared_prefs"), "x.xml"), "pref");
        writeText(new File(new File(ctx.getFilesDir(), "dlparts"), "a.part"), "part");
        writeText(new File(new File(dataRoot, "cache"), "tmp.bin"), "top-cache");

        com.bolt.browser.util.StorageTruth.Breakdown b =
                com.bolt.browser.util.StorageTruth.measure(ctx);
        String line = b.line("test");
        for (String k : new String[]{"webViewDefaultMB=", "webViewProfilesMB=",
                "httpCacheMB=", "snapsMB=", "histBlobsMB=", "filtersDerivedMB=",
                "dbsMB=", "prefsMB=", "vaultMB=", "downloadsMB=", "otherMB=",
                "totalMB=", "cacheClassMB="}) {
            assertTrue("breakdown names " + k, line.contains(k));
        }
        assertTrue("default profile measured", b.getWebViewDefault() > 0);
        assertTrue("named profile measured", b.getWebViewProfiles() > 0);
        assertTrue("http cache measured", b.getHttpCache() > 0);
        assertTrue("snapshots measured", b.getSnaps() > 0);
        assertTrue("filter derived measured", b.getFiltersDerived() > 0);
        assertTrue("vault measured", b.getVault() > 0);
        assertTrue("downloads parts measured", b.getDownloads() > 0);
        assertTrue("dbs measured", b.getDbs() > 0);
        assertTrue("prefs measured", b.getPrefs() > 0);
        assertTrue("hist blobs measured", b.getHistBlobs() > 0);
        long walk = 0;
        for (File top : dataRoot.listFiles()) {
            String n = top.getName();
            if ("cache".equals(n) || "code_cache".equals(n)) continue;
            walk += dirBytes(top);
        }
        double delta = Math.abs(b.getTotalBytes() - walk) / (double) Math.max(1L, walk);
        assertTrue("totalMB within +/-5% of the walk: " + b.getTotalBytes() + " vs " + walk,
                delta <= 0.05);
    }

    /** v1.4.37-beta106 (P1.4/P1.5) — deep reclaim drops cache-class, over-cap
     *  derived data and orphan/legacy profiles, while vault/bookmarks/history/
     *  live profile cookies/tabs/workspaces survive. Idempotent. */
    @Test
    public void storageDeepReclaim_freesGarbageAndPreservesUserData() throws Exception {
        String keep = Tab.CONTAINER_PROFILE_PREFIX + "70-keep";
        String gone = Tab.CONTAINER_PROFILE_PREFIX + "71-gone";
        String legacy = Tab.LEGACY_CONTAINER_PROFILE_PREFIX + "72";
        File prefStore = new File(webviewRoot, "pref_store");
        writeText(prefStore, "{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\":\"" + keep + "\",\"path\":\"Profile 70\"},"
                + "{\"name\":\"" + gone + "\",\"path\":\"Profile 71\"},"
                + "{\"name\":\"" + legacy + "\",\"path\":\"Profile 72\"}]}");
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p70", keep).putString("p71", gone).putString("p72", legacy).commit();
        File keepDir = new File(webviewRoot, "Profile 70");
        writeText(new File(keepDir, "Cookies"), "LIVE-COOKIE");
        writeText(new File(new File(keepDir, "Local Storage"), "ls"), "LOGIN-STATE");
        File goneDir = new File(webviewRoot, "Profile 71");
        writeText(new File(goneDir, "Cookies"), "dead");
        writeText(new File(new File(new File(webviewRoot, "Profile 71"), "Cache"), "c.bin"), "dead-cache");
        File legacyDir = new File(webviewRoot, "Profile 72");
        writeText(new File(legacyDir, "Cookies"), "old");
        File orphanDir = new File(webviewRoot, "Profile 73");
        writeText(new File(orphanDir, "Cookies"), "orphan");
        writeText(new File(new File(new File(webviewRoot, "Default"), "Cache"), "http.bin"),
                repeat('C', 200000));
        writeText(new File(new File(webviewRoot, "Default"), "Cookies"), "MAIN-COOKIE");
        File vault = new File(ctx.getFilesDir(), "passwords.dat");
        File bm = new File(ctx.getFilesDir(), "bookmarks.json");
        File hist = new File(ctx.getFilesDir(), "history.json");
        writeText(vault, "VAULT-SECRET");
        writeText(bm, "[{\"url\":\"https://bm\",\"title\":\"BM\"}]");
        writeText(hist, "[{\"url\":\"https://hist\",\"title\":\"H\"}]");
        File tabs = new File(ctx.getFilesDir(), "tabs.json");
        writeText(tabs, "[{\"url\":\"https://keep\",\"cpn\":\"" + keep + "\",\"hist\":\""
                + repeat('H', 70000) + "\"},{\"url\":\"https://plain\",\"hist\":\"SHORT\"}]");
        File ws = new File(ctx.getFilesDir(), "workspaces.json");
        writeText(ws, "[{\"name\":\"Personal\",\"tabs\":[{\"url\":\"https://ws\",\"cpn\":\""
                + keep + "\"}]}]");
        File snaps = new File(new File(ctx.getFilesDir(), "switch_snaps"), "s");
        snaps.mkdirs();
        long base = 1700000000000L;
        for (int i = 0; i < 25; i++) {
            File f = new File(snaps, i + ".jpg");
            writeText(f, repeat('S', 4096));
            f.setLastModified(base + i * 1000L);
        }
        File filters = new File(ctx.getFilesDir(), "filters");
        File hz = new File(filters, "builtin_hzpro.txt");
        writeText(hz, repeat('F', 20 * 1024 * 1024));
        hz.setLastModified(base - 5000L);
        File el = new File(filters, "builtin_easylist.txt");
        writeText(el, repeat('E', 1024 * 1024));
        el.setLastModified(base);
        writeText(new File(new File(dataRoot, "cache"), "trash.bin"), repeat('T', 100000));

        long before = com.bolt.browser.util.StorageTruth.measure(ctx).getTotalBytes();
        long[] r = com.bolt.browser.util.StorageTruth.deepReclaim(ctx, true);
        assertTrue("deep reclaim freed real bytes: " + r[0], r[0] > 200000L);
        assertTrue("deep reclaim items counted: " + r[1], r[1] >= 6L);
        assertTrue("live container profile kept", keepDir.isDirectory());
        assertEquals("live profile cookie untouched", "LIVE-COOKIE", readText(new File(keepDir, "Cookies")));
        assertTrue("live profile login state untouched", new File(keepDir, "Local Storage").isDirectory());
        assertTrue("closed container profile reclaimed", !goneDir.exists());
        assertTrue("legacy container profile reclaimed", !legacyDir.exists());
        assertTrue("orphan profile dir reclaimed", !orphanDir.exists());
        assertTrue("main profile cookies untouched", new File(new File(webviewRoot, "Default"), "Cookies").isFile());
        assertEquals("vault untouched", "VAULT-SECRET", readText(vault));
        assertEquals("bookmarks untouched", "[{\"url\":\"https://bm\",\"title\":\"BM\"}]", readText(bm));
        assertEquals("history untouched", "[{\"url\":\"https://hist\",\"title\":\"H\"}]", readText(hist));
        String tabsTxt = readText(tabs);
        assertTrue("tabs kept: " + tabsTxt, tabsTxt.contains("keep") && tabsTxt.contains("plain"));
        assertTrue("oversized hist blob trimmed", !tabsTxt.contains("HHHHHHHHHH"));
        assertTrue("small hist blob kept", tabsTxt.contains("SHORT"));
        assertTrue("workspace kept container tab", readText(ws).contains("ws") && readText(ws).contains(keep));
        int snapCount = snaps.listFiles() == null ? 0 : snaps.listFiles().length;
        assertTrue("snapshots capped at 20 files: " + snapCount, snapCount <= 20);
        assertTrue("newest snapshot survives", new File(snaps, "24.jpg").exists());
        long filterBytes = dirBytes(filters);
        assertTrue("filter derived capped at 16 MB: " + filterBytes,
                filterBytes <= com.bolt.browser.util.StorageTruth.FILTER_DERIVED_CAP);
        assertTrue("http cache cleared", !new File(new File(new File(webviewRoot, "Default"), "Cache"), "http.bin").exists());
        assertTrue("app cache dir cleared", dirBytes(new File(dataRoot, "cache")) == 0L);
        long after = com.bolt.browser.util.StorageTruth.measure(ctx).getTotalBytes();
        assertTrue("measured total dropped: " + before + " -> " + after, after < before);
        assertTrue("deep reclaim marker written", com.bolt.browser.util.StorageTruth.deepReclaimDone(ctx));
        long[] second = com.bolt.browser.util.StorageTruth.deepReclaim(ctx, false);
        assertEquals("deep reclaim runs once", 0L, second[0]);
    }

    /** v1.4.37-beta106 (P1.2) — enforceBudget uses the true cache-class
     *  measurement and evicts oldest-first down to the 64 MB default. */
    @Test
    public void storageBudget_evictsCacheClassTo64MB() throws Exception {
        for (int i = 0; i < 3; i++) {
            File cache = new File(new File(webviewRoot, "Profile " + (301 + i)), "Cache");
            cache.mkdirs();
            java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                    new File(cache, "video.bin"), "rw");
            try { raf.setLength(30L * 1024 * 1024); } finally { raf.close(); }
            new File(cache, "video.bin").setLastModified(1700000000000L + i * 1000L);
        }
        assertTrue("fixture starts over the 64 MB cache-class evict-to",
                com.bolt.browser.util.StorageTruth.measure(ctx).getCacheClassBytes()
                        > 64L * 1024 * 1024);
        com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        long cc = com.bolt.browser.util.StorageTruth.measure(ctx).getCacheClassBytes();
        assertTrue("cache-class evicted to <= 64 MB: " + cc, cc <= 64L * 1024 * 1024);
    }

    private static String repeat(char ch, int n) {
        char[] a = new char[n];
        java.util.Arrays.fill(a, ch);
        return new String(a);
    }

    private static long dirBytes(File f) {
        if (f == null || !f.exists()) return 0L;
        if (f.isFile()) return f.length();
        long total = 0L;
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) total += dirBytes(k);
        return total;
    }

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(f);
        try { w.write(s); } finally { w.close(); }
    }

    private static String readText(File f) throws Exception {
        byte[] b = bytes(f);
        return new String(b, "UTF-8");
    }
}
