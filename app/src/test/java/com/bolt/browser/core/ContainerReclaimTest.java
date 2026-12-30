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
import java.io.RandomAccessFile;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta105 (P2) — THE CLOSE LAW probes (the owner's law: "undo tab is
 * enough for accidental closes"). Under Robolectric against REAL
 * Chromium-shaped dirs (a pref_store registry + "Profile &lt;n&gt;" dirs —
 * the ContainerSeedTest fixture law). Every law is pinned:
 *  - a container tab's close reclaims its profile dir AT ONCE (the dir gone,
 *    the slot freed, the `container close … delete=1 freedBytes=…` line);
 *  - the one exception — a SAVED-SPACE close (the workspace switch) keeps the
 *    identity, and nothing is undoable across it;
 *  - a shared slot keeps the profile until its LAST tab closes;
 *  - close-all reclaims every container profile;
 *  - undo restores the tab on a BRAND-NEW jar, never the deleted name;
 *  - the sweep is REFERENCE-based: a mapped-but-unreferenced profile is an
 *    orphan (mapping gone with it), a saved tab / a live tab / a legacy
 *    pid-only tab keeps its profile, an unreadable session file keeps all,
 *    and the beta104-upgrade case (dormant mapped jars, no tabs) reclaims.
 * RED on the pristine beta104 (vc251): none of these laws existed there.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerReclaimTest {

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
        // no session files, no mappings — every probe writes its own world
        deleteRecursively(new File(ctx.getFilesDir(), "tabs.json"));
        deleteRecursively(new File(ctx.getFilesDir(), "workspaces.json"));
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().clear().commit();
        joinThread("bolt-profile-prune");
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        resetSingletons();
        tm = TabManager.get(ctx);
        synchronized (tm.tabs) { tm.tabs.clear(); }
        tm.lastClosed = null;
        tm.lastClosedAt = -1;
    }

    @After
    public void tearDown() throws Exception {
        joinThread("bolt-profile-prune");
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        resetSingletons();
    }

    /** The TabManager singleton and Tab's profile-name cache are STATIC —
     *  under Robolectric they outlive every test's Application (a stale
     *  manager keeps the FIRST test's data dir). Reset both, before and
     *  after, so each probe owns its world and leaks nothing into a sibling
     *  class (ContainerSeedTest's order-independence relies on that). */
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

    /** wait for every thread named [name] to finish, driving the paused
     *  main looper so the job's posted (UI-thread) profile call can run. */
    private static void joinThread(String name) throws InterruptedException {
        long deadline = System.currentTimeMillis() + 6000L;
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

    /** pref_store's profile.list: Default + [name] -> [rel]. */
    private void writeRegistry(String... nameRel) throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        StringBuilder sb = new StringBuilder("{\"profile.counter\": 99, \"profile.list\":"
                + " [{\"name\": \"Default\", \"path\": \"Default\"}");
        for (int i = 0; i + 1 < nameRel.length; i += 2) {
            sb.append(", {\"name\": \"").append(nameRel[i]).append("\", \"path\": \"")
                    .append(nameRel[i + 1]).append("\"}");
        }
        sb.append("]}");
        FileWriter w = new FileWriter(prefStore);
        w.write(sb.toString());
        w.close();
    }

    private static void writeText(File f, String s) throws Exception {
        f.getParentFile().mkdirs();
        FileWriter w = new FileWriter(f);
        w.write(s);
        w.close();
    }

    /** the tree's byte size (self-contained: this class runs UNCHANGED on a
     *  pristine beta104 worktree as the behavioural RED instrument). */
    private static long du(File f) {
        long total = 0L;
        File[] kids = f.isDirectory() ? f.listFiles() : null;
        if (kids != null) for (File k : kids) total += du(k);
        else if (f.isFile()) total = f.length();
        return total;
    }

    /** a sparse file of [bytes] (fast, no disk cost). */
    private static void writeSparse(File f, long bytes) throws Exception {
        f.getParentFile().mkdirs();
        RandomAccessFile raf = new RandomAccessFile(f, "rw");
        raf.setLength(bytes);
        raf.close();
    }

    /** a profile dir with a Cookies jar + a cache file; returns its size. */
    private long makeProfile(String rel, long cacheBytes) throws Exception {
        File dir = new File(webviewRoot, rel);
        writeText(new File(dir, "Cookies"), "cookie-jar-bytes");
        writeSparse(new File(dir, "Cache"), cacheBytes);
        return du(dir);
    }

    private android.content.SharedPreferences prefs() {
        return ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE);
    }

    private Tab containerTab(int slot, String name) {
        Tab t = new Tab();
        t.profileId = slot;
        t.containerProfile = name;
        t.url = "https://example.com/";
        t.isHome = false;
        return t;
    }

    private String tail() {
        com.bolt.browser.util.Diag.flush(ctx);
        return com.bolt.browser.util.Diag.tail(ctx, 200000);
    }

    // ---------------------------------------------------------------- the close law

    /** THE STORAGE PROBE: open container → close → the profile dir is gone,
     *  the slot is free, the line names it. beta104: the dir stayed forever. */
    @Test
    public void closingAContainerTab_reclaimsItsProfileAtOnce() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "3-rc-close-1";
        writeRegistry(name, "Profile 3");
        long bytes = makeProfile("Profile 3", 3L * 1024 * 1024);
        prefs().edit().putString("p3", name).commit();
        File dir = new File(webviewRoot, "Profile 3");
        assertTrue("the fixture exists", new File(dir, "Cookies").isFile());
        Tab t = containerTab(3, name);
        synchronized (tm.tabs) { tm.tabs.add(t); }
        tm.active = 0;
        assertTrue("the slot holds an identity before the close",
                Tab.hasContainerProfile(ctx, 3));

        long t0 = System.currentTimeMillis();
        tm.close(0);
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        long ms = System.currentTimeMillis() - t0;

        assertFalse("the profile dir is gone", dir.exists());
        assertFalse("the slot is free again", Tab.hasContainerProfile(ctx, 3));
        assertNullMapping("p3");
        String line = tail();
        // v1.4.37-beta106 re-point: freedBytes is the measured BEFORE-minus-AFTER
        // in BLOCKS (Android's unit) — the logical size is its floor
        java.util.regex.Matcher fm = java.util.regex.Pattern
                .compile("container close n=3 profile=" + java.util.regex.Pattern.quote(name)
                        + " delete=1 freedBytes=(\\d+)").matcher(line);
        assertTrue("the diag line names the reclaim: " + line, fm.find());
        assertTrue("freed bytes are real (blocks >= logical): " + fm.group(1),
                Long.parseLong(fm.group(1)) >= bytes);
        assertTrue("within the 5 s law (took " + ms + " ms)", ms < 5000L);
    }

    private void assertNullMapping(String key) {
        assertFalse("mapping " + key + " removed",
                prefs().contains(key));
    }

    /** A SHARED SLOT (two tabs on one container): the first close keeps the
     *  profile (shared=1), the last one reclaims it. */
    @Test
    public void aSharedSlot_keepsTheProfileUntilTheLastTabCloses() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "5-rc-shared-1";
        writeRegistry(name, "Profile 5");
        makeProfile("Profile 5", 1024L);
        prefs().edit().putString("p5", name).commit();
        Tab a = containerTab(5, name), b = containerTab(5, name);
        synchronized (tm.tabs) { tm.tabs.add(a); tm.tabs.add(b); }
        tm.active = 0;
        File dir = new File(webviewRoot, "Profile 5");

        tm.close(0);
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        assertTrue("the sibling still rides it", dir.exists());
        assertTrue("still mapped", name.equals(prefs().getString("p5", null)));
        assertTrue(tail().contains("container close n=5 profile=" + name
                + " delete=0 freedBytes=0 shared=1"));

        tm.close(0);
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        assertFalse("the last close reclaims it", dir.exists());
        assertNullMapping("p5");
    }

    /** CLOSE-ALL: every container profile goes (the trash keeps URLs only). */
    @Test
    public void closeAll_reclaimsEveryContainerProfile() throws Exception {
        String[] names = new String[3];
        String[] reg = new String[6];
        for (int i = 0; i < 3; i++) {
            names[i] = Tab.CONTAINER_PROFILE_PREFIX + (10 + i) + "-rc-all-1";
            reg[2 * i] = names[i];
            reg[2 * i + 1] = "Profile " + (10 + i);
            makeProfile("Profile " + (10 + i), 1024L);
            prefs().edit().putString("p" + (10 + i), names[i]).commit();
        }
        writeRegistry(reg);
        synchronized (tm.tabs) {
            for (int i = 0; i < 3; i++) tm.tabs.add(containerTab(10 + i, names[i]));
            tm.tabs.add(new Tab());   // a plain tab rides along
        }
        tm.active = 0;

        tm.closeAll();
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test

        for (int i = 0; i < 3; i++) {
            assertFalse("profile " + (10 + i) + " gone",
                    new File(webviewRoot, "Profile " + (10 + i)).exists());
            assertNullMapping("p" + (10 + i));
        }
        assertTrue(tail().contains("container close n=10 profile=" + names[0]
                + " delete=1"));
    }

    /** UNDO: the restored tab NEVER rides the deleted name — a brand-new
     *  identity on its slot, the old dir gone for good. */
    @Test
    public void undoAfterClose_getsABrandNewJar_neverTheOldName() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "6-rc-undo-1";
        writeRegistry(name, "Profile 6");
        makeProfile("Profile 6", 1024L);
        prefs().edit().putString("p6", name).commit();
        Tab t = containerTab(6, name);
        synchronized (tm.tabs) { tm.tabs.add(t); }
        tm.active = 0;

        tm.close(0);
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test
        assertTrue("undo is offered", tm.undoAvailable());
        Tab back = tm.reopenLast();
        joinThread("bolt-profile-prune");

        assertNotNull("the tab is back", back);
        assertNotEquals("a brand-new name", name, back.containerProfile);
        assertTrue("in our namespace",
                back.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX));
        assertEquals("the new identity is the slot's mapping", back.containerProfile,
                prefs().getString("p6", null));
        assertFalse("the old dir stays gone", new File(webviewRoot, "Profile 6").exists());
        assertTrue(tail().contains("container undo n=6 profile=" + back.containerProfile
                + " jar=fresh"));
    }

    // ---------------------------------------------------------------- the reference sweep

    /** THE REFERENCE LAW: a mapped-but-unreferenced profile is an orphan —
     *  beta104's "mapped = kept" is exactly what let closed jars live forever. */
    @Test
    public void sweep_mappedButUnreferenced_isReclaimed_withItsMapping() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "20-rc-orphan-1";
        writeRegistry(name, "Profile 20");
        makeProfile("Profile 20", 1024L);
        prefs().edit().putString("p20", name).commit();

        int removed = Tab.pruneContainerProfiles(ctx);

        assertEquals("the orphan went", 1, removed);
        assertFalse(new File(webviewRoot, "Profile 20").exists());
        assertNullMapping("p20");
    }

    /** THE BETA104-UPGRADE CASE (the owner's device): dormant mapped jars
     *  with no tab naming them — every one reclaimed on the first sweep. */
    @Test
    public void sweep_reclaimsEveryBeta104EraDormantJar() throws Exception {
        String[] reg = new String[6];
        for (int i = 0; i < 3; i++) {
            String name = Tab.CONTAINER_PROFILE_PREFIX + (21 + i) + "-rc-upg-1";
            reg[2 * i] = name;
            reg[2 * i + 1] = "Profile " + (21 + i);
            makeProfile("Profile " + (21 + i), 2L * 1024 * 1024);
            prefs().edit().putString("p" + (21 + i), name).commit();
        }
        writeRegistry(reg);
        assertEquals("all three dormant jars", 3, Tab.pruneContainerProfiles(ctx));
        for (int i = 0; i < 3; i++) assertNullMapping("p" + (21 + i));
    }

    /** a SAVED tab (tabs.json cpn) keeps its profile and its mapping. */
    @Test
    public void sweep_aSavedTabKeepsItsProfile() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "22-rc-saved-1";
        writeRegistry(name, "Profile 22");
        makeProfile("Profile 22", 1024L);
        prefs().edit().putString("p22", name).commit();
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://a.example/\",\"pid\":22,\"cpn\":\"" + name + "\"},"
                        + "{\"url\":\"https://b.example/\",\"pid\":1}]");

        assertEquals("nothing pruned", 0, Tab.pruneContainerProfiles(ctx));
        assertTrue(new File(webviewRoot, "Profile 22").exists());
        assertEquals("mapping stays", name, prefs().getString("p22", null));
    }

    /** a WORKSPACE tab (workspaces.json tabs[].cpn) keeps its profile. */
    @Test
    public void sweep_aWorkspaceTabKeepsItsProfile() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "23-rc-ws-1";
        writeRegistry(name, "Profile 23");
        makeProfile("Profile 23", 1024L);
        prefs().edit().putString("p23", name).commit();
        writeText(new File(ctx.getFilesDir(), "workspaces.json"),
                "[{\"name\":\"Work\",\"t\":1,\"profile\":\"\",\"tabs\":[{\"url\":\"x\",\"pid\":23,"
                        + "\"cpn\":\"" + name + "\"}]}]");

        assertEquals("nothing pruned", 0, Tab.pruneContainerProfiles(ctx));
        assertTrue(new File(webviewRoot, "Profile 23").exists());
        assertEquals("mapping stays", name, prefs().getString("p23", null));
    }

    /** a LIVE tab (in the manager) keeps a profile even when no file names it
     *  yet (the debounced save window). */
    @Test
    public void sweep_aLiveTabKeepsItsProfile() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "24-rc-live-1";
        writeRegistry(name, "Profile 24");
        makeProfile("Profile 24", 1024L);
        prefs().edit().putString("p24", name).commit();
        Tab t = containerTab(24, name);   // not cached: restored tabs cache at build
        synchronized (tm.tabs) { tm.tabs.add(t); }

        assertEquals("nothing pruned", 0, Tab.pruneContainerProfiles(ctx));
        assertTrue(new File(webviewRoot, "Profile 24").exists());
    }

    /** a LEGACY saved tab (pid only, no cpn — a beta101-103 session): the
     *  slot's mapping IS its identity, so it stays. */
    @Test
    public void sweep_aLegacyPidOnlyTab_keepsItsSlotsMapping() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "16-rc-legacy-1";
        writeRegistry(name, "Profile 25");
        makeProfile("Profile 25", 1024L);
        prefs().edit().putString("p16", name).commit();
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://c.example/\",\"pid\":16}]");   // slots are 1..20

        assertEquals("nothing pruned", 0, Tab.pruneContainerProfiles(ctx));
        assertTrue(new File(webviewRoot, "Profile 25").exists());
        assertEquals("mapping stays", name, prefs().getString("p16", null));
    }

    /** NEVER A GUESS: an unreadable session file keeps everything. */
    @Test
    public void sweep_anUnreadableSessionFile_keepsEverything() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "26-rc-bad-1";
        writeRegistry(name, "Profile 26");
        makeProfile("Profile 26", 1024L);
        prefs().edit().putString("p26", name).commit();
        writeText(new File(ctx.getFilesDir(), "tabs.json"), "{not json at all");

        assertEquals("nothing pruned on a bad read", 0, Tab.pruneContainerProfiles(ctx));
        assertTrue(new File(webviewRoot, "Profile 26").exists());
        assertEquals("mapping stays", name, prefs().getString("p26", null));
    }

    /** a newer open on the same slot is never touched: the stale mapping
     *  the sweep saw is gone only while it still holds the stale VALUE. */
    @Test
    public void sweep_neverRemovesARemappedSlot() throws Exception {
        String stale = Tab.CONTAINER_PROFILE_PREFIX + "27-rc-stale-1";
        String fresh = Tab.CONTAINER_PROFILE_PREFIX + "27-rc-fresh-2";
        writeRegistry(stale, "Profile 27", fresh, "Profile 28");
        makeProfile("Profile 27", 1024L);
        makeProfile("Profile 28", 1024L);
        // the slot now maps the fresh name (cached = live); the stale dir is
        // an orphan nothing names
        prefs().edit().putString("p27", fresh).commit();
        String mapped = Tab.containerProfileName(ctx, 27);   // caches (27 -> fresh)
        assertEquals(fresh, mapped);

        assertEquals("the stale orphan went", 1, Tab.pruneContainerProfiles(ctx));
        assertFalse(new File(webviewRoot, "Profile 27").exists());
        assertTrue("the live profile stays", new File(webviewRoot, "Profile 28").exists());
        assertEquals("the slot's CURRENT mapping is untouched", fresh,
                prefs().getString("p27", null));
    }
}
