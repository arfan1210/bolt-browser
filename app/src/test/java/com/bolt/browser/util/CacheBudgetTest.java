package com.bolt.browser.util;

import android.content.Context;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import com.bolt.browser.core.Tab;
import com.bolt.browser.core.TabManager;

import java.io.File;
import java.io.FileWriter;
import java.io.RandomAccessFile;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta105 (P3) — THE CACHE BUDGET probes (the owner's storage law:
 * the whole app data dir under 200 MB in normal use). beta104's CacheGuard
 * walked the DEFAULT profile only — every container profile ("Profile
 * &lt;n&gt;") was invisible to the cache budget, the startup sweep, the exit
 * sweep and the breakdown. Under Robolectric against REAL dirs (sparse
 * files: fast, no disk cost) every law is pinned:
 *  - the guard SEES container profiles: the startup sweep empties their
 *    caches (beta104: untouched — RED there);
 *  - over budget with caches everywhere: trimmed under 200 MB, site data
 *    (IndexedDB — user data, never cache) untouched;
 *  - over budget on site data alone: the line NAMES it (over=1 overAfter=1)
 *    and nothing of the user's is deleted;
 *  - THE ACCEPTANCE: ten containers opened, browsed (20 MB of cache each),
 *    closed → the data dir is far under 200 MB;
 *  - the exit sweep empties container caches and keeps the cookies.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class CacheBudgetTest {

    private Context ctx;
    private File dataRoot;
    private File webviewRoot;
    private TabManager tm;

    @Before
    public void setUp() throws Exception {
        ctx = org.robolectric.RuntimeEnvironment.getApplication();
        dataRoot = ctx.getFilesDir().getParentFile();
        webviewRoot = new File(dataRoot, "app_webview");
        deleteRecursively(webviewRoot);
        deleteRecursively(new File(dataRoot, "app_webview_spare"));
        deleteRecursively(new File(ctx.getFilesDir(), "tabs.json"));
        deleteRecursively(new File(ctx.getFilesDir(), "workspaces.json"));
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().clear().commit();
        // the app-start guard + sweep threads run in EVERY Robolectric app
        joinThread("bolt-cache-guard");
        joinThread("bolt-cache-exit");
        joinThread("bolt-profile-prune");
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        resetSingletons();
        tm = TabManager.get(ctx);
        synchronized (tm.tabs) { tm.tabs.clear(); }
    }

    @After
    public void tearDown() throws Exception {
        joinThread("bolt-cache-guard");
        joinThread("bolt-cache-exit");
        joinThread("bolt-profile-prune");
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        resetSingletons();
    }

    /** the TabManager singleton + Tab's profile-name cache are STATIC: reset
     *  them per test (a stale manager keeps the first test's data dir) */
    private static void resetSingletons() {
        try {
            java.lang.reflect.Field f = TabManager.class.getDeclaredField("instance");
            f.setAccessible(true);
            f.set(null, null);
        } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = Tab.class.getDeclaredField("CONTAINER_PROFILE_NAMES");
            f.setAccessible(true);
            ((java.util.Map<?, ?>) f.get(null)).clear();
        } catch (Throwable ignored) {}
        // Diag binds the FIRST application it sees (a static) — rebind it so
        // this test's lines land in THIS test's diag.log and tail() reads them
        try {
            java.lang.reflect.Field f = com.bolt.browser.util.Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
            java.lang.reflect.Field q = com.bolt.browser.util.Diag.class.getDeclaredField("PENDING");
            q.setAccessible(true);
            ((java.util.Collection<?>) q.get(null)).clear();
        } catch (Throwable ignored) {}
    }

    private static void joinThread(String name) throws InterruptedException {
        long deadline = System.currentTimeMillis() + 8000L;
        while (System.currentTimeMillis() < deadline) {
            Thread live = null;
            for (Thread t : Thread.getAllStackTraces().keySet()) {
                if (name.equals(t.getName()) && t.isAlive()) { live = t; break; }
            }
            if (live == null) return;
            org.robolectric.shadows.ShadowLooper.idleMainLooper();
            live.join(60L);
        }
    }

    private static void deleteRecursively(File f) {
        if (f == null || !f.exists()) return;
        if (f.isDirectory()) {
            File[] kids = f.listFiles();
            if (kids != null) for (File k : kids) deleteRecursively(k);
        }
        f.delete();
    }

    private static void writeSparse(File f, long bytes) throws Exception {
        f.getParentFile().mkdirs();
        RandomAccessFile raf = new RandomAccessFile(f, "rw");
        raf.setLength(bytes);
        raf.close();
    }

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        FileWriter w = new FileWriter(f);
        w.write(s);
        w.close();
    }

    private static final long MB = 1024L * 1024L;

    /** [n] registered container profiles, each with [cacheMb] of HTTP cache
     *  and [idbMb] of IndexedDB, named p<k> in the mapping too. */
    private String[] makeProfiles(int n, long cacheMb, long idbMb) throws Exception {
        String[] names = new String[n];
        // v1.4.37-beta106 re-point: Chromium's REAL pref_store shape — the
        // list pref "profile.list" is stored BY DOTTED PATH, i.e. NESTED
        // ({"profile":{"list":[…]}} — JsonPrefStore::SetByDottedPath). The
        // beta105 fixture wrote a flat top-level key: the shape that made
        // every real device answer via=none (ContainerRegistryTest).
        StringBuilder sb = new StringBuilder("{\"profile\": {\"list\":"
                + " [{\"name\": \"Default\", \"path\": \"Default\"}");
        for (int i = 0; i < n; i++) {
            names[i] = Tab.CONTAINER_PROFILE_PREFIX + (30 + i) + "-budget-1";
            String rel = "Profile " + (30 + i);
            sb.append(", {\"name\": \"").append(names[i]).append("\", \"path\": \"").append(rel).append("\"}");
            File dir = new File(webviewRoot, rel);
            writeText(new File(dir, "Cookies"), "cookie-jar-bytes");
            if (cacheMb > 0) writeSparse(new File(dir, "Cache/data_0"), cacheMb * MB);
            if (idbMb > 0) writeSparse(new File(dir, "IndexedDB/data_0"), idbMb * MB);
        }
        sb.append("], \"counter\": 99}}");
        writeText(new File(webviewRoot, "pref_store"), sb.toString());
        return names;
    }

    private void liveTabs(String[] names) {
        synchronized (tm.tabs) {
            for (int i = 0; i < names.length; i++) {
                Tab t = new Tab();
                t.profileId = 30 + i;
                t.containerProfile = names[i];
                t.url = "https://example.com/";
                tm.tabs.add(t);
            }
        }
    }

    /** bytes left under every "Cache" dir (Chromium's HTTP cache is a
     *  DIRECTORY; the fixture mirrors that shape). */
    private static long cacheBytesIn(File root) {
        long c = 0;
        File[] kids = root.listFiles();
        if (kids == null) return 0;
        for (File k : kids) {
            if (k.isDirectory()) {
                if ("Cache".equals(k.getName())) c += du(k);
                else c += cacheBytesIn(k);
            }
        }
        return c;
    }

    /** files left under every "IndexedDB" dir (site data — user data). */
    private static int idbFilesIn(File root) {
        int c = 0;
        File[] kids = root.listFiles();
        if (kids == null) return 0;
        for (File k : kids) {
            if (k.isDirectory()) {
                if ("IndexedDB".equals(k.getName())) c += du(k) > 0 ? 1 : 0;
                else c += idbFilesIn(k);
            }
        }
        return c;
    }

    private static int cacheDirsIn(File root) {
        int c = 0;
        File[] kids = root.listFiles();
        if (kids == null) return 0;
        for (File k : kids) {
            if (k.isDirectory()) {
                if ("Cache".equals(k.getName())) c++;
                else c += cacheDirsIn(k);
            }
        }
        return c;
    }

    /** the tree's byte size (self-contained: the class runs unchanged on a
     *  pristine beta104 worktree as the behavioural RED instrument). */
    private static long du(File f) {
        long total = 0L;
        File[] kids = f.isDirectory() ? f.listFiles() : null;
        if (kids != null) for (File k : kids) total += du(k);
        else if (f.isFile()) total = f.length();
        return total;
    }

    private String tail() {
        Diag.flush(ctx);
        return Diag.tail(ctx, 200000);
    }

    /** the guard SEES every container profile: the startup sweep empties
     *  ten profiles' caches (250 MB) — beta104 left all ten untouched. */
    @Test
    public void startupSweep_seesContainerProfiles_andEmptiesTheirCaches() throws Exception {
        makeProfiles(10, 25, 0);
        assertEquals("ten cache dirs before", 10, cacheDirsIn(webviewRoot));
        long before = du(dataRoot);
        assertTrue(before > 200L * MB);

        CacheGuard.check(ctx, true);
        joinThread("bolt-cache-guard");

        assertEquals("every container cache emptied", 0L, cacheBytesIn(webviewRoot));
        assertEquals("the cache dir SHELLS stay (Chromium expects its roots)", 10, cacheDirsIn(webviewRoot));
        assertTrue("the data dir is under the 200 MB budget: " + du(dataRoot),
                du(dataRoot) < 200L * MB);
        assertTrue(tail().contains("cache guard start "));
    }

    /** over budget with caches AND site data: caches trimmed (under 200
     *  MB), the user's IndexedDB untouched. */
    @Test
    public void overBudget_cachesAreTrimmed_siteDataIsNeverTouched() throws Exception {
        // v1.4.37-beta114 re-point (zai-B P6): the idb fixture 5 -> 2 MB per
        // profile — the budget target moved 64 -> 42 MB (the owner's
        // during-use <= 50 TOTAL law) and 50 MB of site data alone is
        // HONESTLY over it now (that shape keeps its own test below); the
        // LAW here is unchanged: caches trimmed, the user's stores survive,
        // under budget after.
        String[] names = makeProfiles(10, 25, 2);
        liveTabs(names);
        assertTrue(du(dataRoot) > 250L * MB);

        CacheGuard.check(ctx, true);
        joinThread("bolt-cache-guard");

        assertEquals("caches gone", 0L, cacheBytesIn(webviewRoot));
        assertEquals("every IndexedDB store survives", 10, idbFilesIn(webviewRoot));
        long after = du(dataRoot);
        assertTrue("under the beta114 budget (42 MB): " + after, after < 42L * MB);
        String t = tail();
        assertTrue(t, t.contains("storage budget total=") && t.contains("over=0"));
    }

    /** over budget on SITE DATA alone: nothing of the user's is deleted; the
     *  line names the grower honestly (over=1 overAfter=1). */
    @Test
    public void overBudget_siteDataOnly_namesItAndDeletesNothing() throws Exception {
        String[] names = makeProfiles(10, 0, 25);
        liveTabs(names);
        // the tabs are the saved session too (no renderer at startup)
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < names.length; i++) {
            sb.append(i > 0 ? "," : "").append("{\"url\":\"https://example.com/\",\"pid\":")
                    .append(30 + i).append(",\"cpn\":\"").append(names[i]).append("\"}");
        }
        writeText(new File(ctx.getFilesDir(), "tabs.json"), sb.append("]").toString());

        CacheGuard.check(ctx, true);
        joinThread("bolt-cache-guard");

        assertEquals("every IndexedDB store survives", 10, idbFilesIn(webviewRoot));
        assertEquals("every cookie jar survives", 10, cookieJarsIn(webviewRoot));
        String t = tail();
        assertTrue(t, t.contains("storage budget total=") && t.contains(" over=1 ")
                && t.contains("overAfter=1"));
    }

    private static int cookieJarsIn(File root) {
        int c = 0;
        File[] kids = root.listFiles();
        if (kids == null) return 0;
        for (File k : kids) {
            if (k.isDirectory()) c += cookieJarsIn(k);
            else if ("Cookies".equals(k.getName())) c++;
        }
        return c;
    }

    /** THE BRIEF'S ACCEPTANCE: ten containers opened, browsed (20 MB of
     *  cache each), closed → the data dir is far under 200 MB. */
    @Test
    public void tenContainers_openedBrowsedClosed_stayUnderBudget() throws Exception {
        String[] names = makeProfiles(10, 20, 2);
        android.content.SharedPreferences sp =
                ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE);
        for (int i = 0; i < names.length; i++) {
            sp.edit().putString("p" + (30 + i), names[i]).commit();
        }
        liveTabs(names);
        assertTrue("browsed: over 200 MB while open", du(dataRoot) > 200L * MB);

        tm.closeAll();
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test

        for (int i = 0; i < names.length; i++) {
            assertFalse("profile " + (30 + i) + " reclaimed",
                    new File(webviewRoot, "Profile " + (30 + i)).exists());
        }
        long after = du(dataRoot);
        assertTrue("closed: the data dir is tiny (" + after + " B)", after < 16L * MB);
        assertTrue(after < 200L * MB);
    }

    /** the mid-session pass is rate-limited (5 min) — a probe resets the
     *  clock so it can ask for the pass on demand. */
    private static void resetLastAudit() {
        try {
            java.lang.reflect.Field f = CacheGuard.class.getDeclaredField("lastAuditAt");
            f.setAccessible(true);
            f.setLong(CacheGuard.INSTANCE, 0L);
        } catch (Throwable ignored) {}
    }

    /** MID-SESSION over budget with REFERENCED but not-open container
     *  profiles (saved-space tabs: no renderer): the beta106 law — the
     *  budget pass takes their caches. The first draft's "dormant" filter
     *  excluded exactly these (its key was non-null) — caught in review,
     *  pinned here.
     *  v1.4.37-beta114 re-point (zai-B P6): the ROLLING law — with the
     *  42 MB target + the 4 MB per-profile keep, ten dormant profiles trim
     *  oldest-first to their newest 4 MB each (the whole-dir empty now
     *  fires only when even the rolling keep cannot reach the target —
     *  the model+overgrowth test below pins that escalation). */
    @Test
    public void midSession_overBudget_dormantCachesTrimToTheRollingKeep() throws Exception {
        // v1.4.37-beta114: the trim's granularity is the ENTRY group — a
        // one-big-file cache loses its whole entry (all-or-nothing), so the
        // rolling-keep fixture writes five 1 MB entries per profile with
        // staggered mtimes: the oldest goes, the newest 4 MB stay.
        String[] names = makeProfiles(10, 0, 0);
        for (int i = 0; i < names.length; i++) {
            File cache = new File(webviewRoot, "Profile " + (30 + i) + "/Cache");
            for (int e = 0; e < 5; e++) {
                // Simple-Cache entry-group shape: the trim groups by the
                // prefix before the LAST '_' and skips names whose '_'
                // sits under index 8 (the index + strays) — so the fixture
                // names carry a 16-hex-char "hash"
                File f = new File(cache, String.format("%016x", e) + "_0");
                writeSparse(f, 1L * MB);
                f.setLastModified(1_700_000_000_000L + e * 60_000L + i);
            }
        }
        liveTabs(names);                 // referenced (the sweep keeps them), no WebView built
        resetLastAudit();

        CacheGuard.check(ctx, false);
        joinThread("bolt-cache-guard");

        long caches = cacheBytesIn(webviewRoot);
        assertTrue("the rolling keep survives (the newest 4 MB per dormant profile): " + caches,
                caches > 0L && caches <= 10 * 4L * MB + 2L * MB);
        assertEquals("every profile dir survives (referenced — never deleted)", 10,
                cookieJarsIn(webviewRoot));
        assertTrue("under the beta114 budget (42 MB): " + du(dataRoot), du(dataRoot) < 42L * MB);
        String t = tail();
        assertTrue(t, t.contains("storage budget total=") && t.contains("over=1")
                && t.contains("overAfter=0")
                && t.contains("dormant=10") && t.contains("orphans=0"));
    }

    /** v1.4.37-beta114 (P6, zai-B) — THE MODEL-AWARE ESCALATION SKIP: with
     *  the ~40 MB TinyASR model present the 42 MB budget can never be met
     *  (the model is a deliberate keep). When the NON-model data is already
     *  under the target the second round — emptying dormant caches whole +
     *  clearing the OPEN renderers' caches — would thrash the with-model
     *  session every pass for nothing: it skips, the first round's rolling
     *  pressure still ran, and the honest diag says keep=voiceModels
     *  skip=1. */
    @Test
    public void modelHoldsTheTotalOver_theEscalationSkips() throws Exception {
        writeSparse(new File(ctx.getFilesDir(), "voice/tinyasr/model.bin"), 40L * MB);
        liveTabs(makeProfiles(4, 2, 1)); // referenced (never orphan-reclaimed), no renderer -> dormant

        CacheGuard.check(ctx, true);
        joinThread("bolt-cache-guard");

        long caches = cacheBytesIn(webviewRoot);
        assertTrue("the skip: the dormant caches survive whole (only the first round ran): "
                + caches + " TAIL=" + tail(),
                caches >= 4 * 2L * MB);
        assertEquals("every IndexedDB store survives", 4, idbFilesIn(webviewRoot));
        String t = tail();
        assertTrue(t, t.contains("storage budget total=") && t.contains(" over=1 ")
                && t.contains(" keep=voiceModels") && t.contains(" skip=1"));
    }

    /** v1.4.37-beta114 (P6, zai-B) — the model does NOT disarm the guard:
     *  when the non-model data genuinely balloons past the target the
     *  escalation still fires (the rolling keep cannot reach 42 MB), the
     *  caches go whole, the site data never touches. */
    @Test
    public void modelPlusGenuineOvergrowth_theEscalationStillFires() throws Exception {
        // MID-SESSION: the startup sweep would empty the caches on its own
        // (no renderer is alive at cold start); the budget pass's own
        // escalation is the actor here
        writeSparse(new File(ctx.getFilesDir(), "voice/tinyasr/model.bin"), 40L * MB);
        liveTabs(makeProfiles(10, 25, 1));   // 250 MB of referenced-but-not-open cache
        resetLastAudit();

        CacheGuard.check(ctx, false);
        joinThread("bolt-cache-guard");

        assertEquals("the escalation emptied the dormant caches whole", 0L, cacheBytesIn(webviewRoot));
        assertEquals("every IndexedDB store survives", 10, idbFilesIn(webviewRoot));
        String t = tail();
        assertTrue(t, t.contains("storage budget total=") && t.contains(" over=1 ")
                && !t.contains(" skip=1"));
    }

    /** the EXIT sweep (the true-close door) empties container caches and
     *  keeps their cookie jars. */
    @Test
    public void exitSweep_emptiesContainerCaches_keepsTheJars() throws Exception {
        makeProfiles(4, 6, 0);
        assertEquals(4, cacheDirsIn(webviewRoot));
        assertTrue(cacheBytesIn(webviewRoot) > 20L * MB);

        CacheGuard.exit(ctx, "user");
        joinThread("bolt-cache-exit");

        assertEquals("container caches emptied at close", 0L, cacheBytesIn(webviewRoot));
        assertEquals("the jars stay", 4, cookieJarsIn(webviewRoot));
    }
}
