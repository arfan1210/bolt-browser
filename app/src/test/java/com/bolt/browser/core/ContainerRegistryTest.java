package com.bolt.browser.core;

import android.content.Context;

import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileWriter;
import java.util.HashSet;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta106 (P1.3) — THE REGISTRY-TRUTH probes.
 *
 * The owner's beta105 log: `container close … delete=0 freedBytes=0 via=none` x7
 * and `container profiles prune removed=0` at every open. The cause: WebView's
 * pref_store stores "profile.list" NESTED ({"profile":{"list":[…]}} —
 * JsonPrefStore::SetByDottedPath) and beta92-105 read a flat top-level key, so
 * the dir lookup was null on every real device and the close job returned
 * BEFORE ProfileStore.deleteProfile. beta105's fixtures wrote the flat shape —
 * they confirmed the app, not Chromium. These probes write Chromium's shape:
 *  - a close with a NESTED registry reclaims the profile (RED on beta105);
 *  - the flat shape still works (compat);
 *  - no registry at all: OUR record (name → dir, written at construction) resolves it;
 *  - no record, no registry: the line says dir=unknown and why=close — honest;
 *  - the sweep sees UNTRACKED "Profile <n>" dirs (never listed) — the beta104-era
 *    corpses — and keeps the tracked referenced + the young (grace);
 *  - the proof line names the registry's shape (counts only);
 *  - the record is written at construction from the dir-diff.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerRegistryTest {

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
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE)
                .edit().clear().commit();
        joinThread("bolt-profile-prune");
        joinThread("bolt-profile-reclaim");
        resetSingletons();
        clearRegistryLog();
        tm = TabManager.get(ctx);
        synchronized (tm.tabs) { tm.tabs.clear(); }
        tm.lastClosed = null;
        tm.lastClosedAt = -1;
    }

    @After
    public void tearDown() throws Exception {
        joinThread("bolt-profile-prune");
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");
        resetSingletons();
    }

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
        try {
            java.lang.reflect.Field f = com.bolt.browser.util.Diag.class.getDeclaredField("APPCTX");
            f.setAccessible(true);
            f.set(null, null);
            java.lang.reflect.Field q = com.bolt.browser.util.Diag.class.getDeclaredField("PENDING");
            q.setAccessible(true);
            ((java.util.Collection<?>) q.get(null)).clear();
        } catch (Throwable ignored) {}
    }

    /** the once-per-process proof flag is static — each probe owns its line */
    private static void clearRegistryLog() {
        try {
            java.lang.reflect.Field f = Tab.class.getDeclaredField("REGISTRY_LOGGED");
            f.setAccessible(true);
            ((java.util.HashSet<?>) f.get(null)).clear();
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

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        FileWriter w = new FileWriter(f);
        w.write(s);
        w.close();
    }

    /** Chromium's REAL shape: {"profile":{"list":[{"name","path"}],"counter":N}} */
    private void writeNestedRegistry(String... nameRel) throws Exception {
        // Chromium never lists the default profile (aw_browser_context_store.cc:
        // "Do not store the default profile in prefs - it is implicit")
        StringBuilder sb = new StringBuilder("{\"android_webview\":{\"safe_browsing_user_opt_in\":true},"
                + " \"profile\": {\"list\": [");
        for (int i = 0; i + 1 < nameRel.length; i += 2) {
            if (i > 0) sb.append(", ");
            sb.append("{\"name\": \"").append(nameRel[i]).append("\", \"path\": \"")
                    .append(nameRel[i + 1]).append("\"}");
        }
        sb.append("], \"counter\": 99}}");
        writeText(new File(webviewRoot, "pref_store"), sb.toString());
    }

    /** beta92-105's belief: a flat top-level "profile.list" (compat only). */
    private void writeFlatRegistry(String... nameRel) throws Exception {
        StringBuilder sb = new StringBuilder("{\"profile.counter\": 99, \"profile.list\":"
                + " [{\"name\": \"Default\", \"path\": \"Default\"}");
        for (int i = 0; i + 1 < nameRel.length; i += 2) {
            sb.append(", {\"name\": \"").append(nameRel[i]).append("\", \"path\": \"")
                    .append(nameRel[i + 1]).append("\"}");
        }
        sb.append("]}");
        writeText(new File(webviewRoot, "pref_store"), sb.toString());
    }

    private void makeProfile(String rel) throws Exception {
        File dir = new File(webviewRoot, rel);
        writeText(new File(dir, "Cookies"), "cookie-jar-bytes-for-the-reclaim-probe");
    }

    private int liveContainerTab(int slot, String name) {
        Tab t = new Tab();
        t.profileId = slot;
        t.containerProfile = name;
        t.url = "https://example.com/";
        t.tid = 1000L + slot;
        synchronized (tm.tabs) { tm.tabs.add(t); }
        return tm.tabs.size() - 1;
    }

    private String tail() {
        com.bolt.browser.util.Diag.flush(ctx);
        return com.bolt.browser.util.Diag.tail(ctx, 200000);
    }

    private static String name(int slot) {
        return Tab.CONTAINER_PROFILE_PREFIX + slot + "-reg-1";
    }

    /** THE ROOT CAUSE, PINNED: Chromium's nested registry + a close → the
     *  profile dir is gone and the line says delete=1 (beta105: via=none). */
    @Test
    public void nestedRegistry_close_reclaimsTheProfile() throws Exception {
        String n = name(31);
        writeNestedRegistry(n, "Profile 31");
        makeProfile("Profile 31");
        int idx = liveContainerTab(31, n);
        assertTrue(new File(webviewRoot, "Profile 31").isDirectory());

        tm.close(idx);
        joinThread("bolt-profile-reclaim");

        assertFalse("the profile dir is reclaimed", new File(webviewRoot, "Profile 31").exists());
        String t = tail();
        assertTrue(t, t.contains("container close n=31 profile=" + n + " delete=1"));
        assertTrue(t, t.contains("dir=known") && t.contains("why=close"));
        assertTrue(t, t.contains("container registry root=app_webview") && t.contains("shape=nested"));
    }

    @Test
    public void flatRegistry_close_stillReclaims() throws Exception {
        String n = name(32);
        writeFlatRegistry(n, "Profile 32");
        makeProfile("Profile 32");
        int idx = liveContainerTab(32, n);

        tm.close(idx);
        joinThread("bolt-profile-reclaim");

        assertFalse(new File(webviewRoot, "Profile 32").exists());
        assertTrue(tail().contains("delete=1"));
    }

    /** no registry at all: the record beta106 writes at construction resolves
     *  the dir — the close is independent of Chromium's file format. */
    @Test
    public void noRegistry_ourRecord_resolvesTheDir() throws Exception {
        String n = name(33);
        makeProfile("Profile 33");
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE)
                .edit().putString(n, "app_webview/Profile 33").commit();
        int idx = liveContainerTab(33, n);

        tm.close(idx);
        joinThread("bolt-profile-reclaim");

        assertFalse(new File(webviewRoot, "Profile 33").exists());
        String t = tail();
        assertTrue(t, t.contains("delete=1") && t.contains("dir=known"));
        // the record leaves with the profile
        assertEquals(null, ctx.getSharedPreferences("bolt_container_profile_dirs",
                Context.MODE_PRIVATE).getString(n, null));
    }

    /** nothing maps the name to a dir and the profile API answers no: the
     *  line is HONEST about it (dir=unknown, the trigger named) — beta105's
     *  line carried neither field. */
    @Test
    public void unknownDir_lineNamesIt_andTheTrigger() throws Exception {
        String n = name(34);
        makeProfile("Profile 34");      // exists, but nothing maps the name to it
        int idx = liveContainerTab(34, n);

        tm.close(idx);
        joinThread("bolt-profile-reclaim");

        assertTrue(new File(webviewRoot, "Profile 34").isDirectory());
        String t = tail();
        assertTrue(t, t.contains("container close n=34 profile=" + n)
                && t.contains(" dir=unknown") && t.contains(" why=close"));
    }

    /** UNTRACKED DIRS: not listed by a readable registry → not a profile
     *  Chromium can reach → reclaimed, except inside the grace window. The
     *  tracked referenced profile and the tracked orphan follow the
     *  reference law as before. */
    @Test
    public void sweep_untrackedDirsGo_trackedAndYoungStay() throws Exception {
        String a = name(41), b = name(42);
        writeNestedRegistry(a, "Profile 41", b, "Profile 42");
        makeProfile("Profile 41");          // referenced by a live tab
        makeProfile("Profile 42");          // a tracked orphan
        makeProfile("Profile 77");          // untracked, old
        makeProfile("Profile 78");          // untracked, just born
        long now = System.currentTimeMillis();
        assertTrue(new File(webviewRoot, "Profile 77").setLastModified(now - 60000L));
        assertTrue(new File(webviewRoot, "Profile 78").setLastModified(now));
        liveContainerTab(41, a);

        int removed = Tab.pruneContainerProfiles(ctx);

        assertEquals("the tracked orphan + the old untracked dir", 2, removed);
        assertTrue("referenced stays", new File(webviewRoot, "Profile 41").isDirectory());
        assertFalse("tracked orphan goes", new File(webviewRoot, "Profile 42").exists());
        assertFalse("old untracked goes", new File(webviewRoot, "Profile 77").exists());
        assertTrue("young untracked stays (grace)", new File(webviewRoot, "Profile 78").isDirectory());
        String x = Tab.pruneExtra();
        assertTrue(x, x.contains("untracked=1") && x.contains("registry=nested"));
    }

    /** the proof line: counts only, the shape named, once per process. */
    @Test
    public void registryLine_namesTheShape_countsOnly() throws Exception {
        writeNestedRegistry(name(51), "Profile 51", name(52), "Profile 52", name(53), "Profile 53");
        makeProfile("Profile 51");
        makeProfile("Profile 52");
        makeProfile("Profile 53");
        Tab.pruneContainerProfiles(ctx);
        Tab.pruneContainerProfiles(ctx);
        String t = tail();
        int n = 0, i = t.indexOf("container registry root=");
        while (i >= 0) { n++; i = t.indexOf("container registry root=", i + 1); }
        assertEquals("once per process", 1, n);
        String line = t.substring(t.indexOf("container registry root="));
        line = line.substring(0, Math.min(line.length(), 200));
        assertTrue(line, line.contains("root=app_webview") && line.contains("shape=nested")
                && line.contains("entries=3") && line.contains("counter=99") && line.contains("paths=rel"));
        assertFalse("never a profile name in the line", line.contains("bolt-cv2"));
    }

    /** the record is written from the dir-diff (the one "Profile <n>" dir
     *  that appeared), in the root-local form the resolver reads. */
    @Test
    public void record_writtenFromTheDirDiff() throws Exception {
        makeProfile("Profile 60");
        java.util.HashMap<String, java.util.HashSet<String>> before = new java.util.HashMap<>();
        HashSet<String> had = new HashSet<>();
        had.add("Profile 60");
        before.put("app_webview", had);
        makeProfile("Profile 61");          // "created" after the listing

        Tab.recordContainerProfileDir(ctx, name(61), before);

        assertEquals("app_webview/Profile 61", ctx.getSharedPreferences(
                "bolt_container_profile_dirs", Context.MODE_PRIVATE).getString(name(61), null));
        assertEquals(new File(webviewRoot, "Profile 61"), Tab.containerProfileDir(ctx, name(61)));
    }

    /** the read helpers accept both shapes. */
    @Test
    public void readProfileList_acceptsBothShapes() throws Exception {
        org.json.JSONObject nested = new org.json.JSONObject(
                "{\"profile\":{\"list\":[{\"name\":\"a\",\"path\":\"Profile 1\"}],\"counter\":1}}");
        org.json.JSONObject flat = new org.json.JSONObject(
                "{\"profile.list\":[{\"name\":\"b\",\"path\":\"Profile 2\"}]}");
        org.json.JSONObject none = new org.json.JSONObject("{\"x\":1}");
        assertEquals("a", Tab.readProfileList(nested).optJSONObject(0).optString("name"));
        assertEquals("b", Tab.readProfileList(flat).optJSONObject(0).optString("name"));
        assertEquals(null, Tab.readProfileList(none));
    }
}
