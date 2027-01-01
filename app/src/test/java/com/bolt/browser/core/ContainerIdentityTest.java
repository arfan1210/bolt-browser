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
 * v1.4.37-beta105 (P2) — THE CLOSE LAW's two probes that need the round's
 * own APIs (TabManager.close(idx, keepIdentity) and the sweep's byte tally);
 * they live apart from ContainerReclaimTest so THAT class runs unchanged on a
 * pristine beta104 worktree as the behavioural RED instrument. Green here:
 *  - a SAVED-SPACE close (the workspace switch: the record is written FIRST)
 *    keeps the identity — dir, mapping, no undo across the switch — and the
 *    identity survives a sweep;
 *  - the sweep tallies the bytes it frees (the Close Bolt line).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ContainerIdentityTest {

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

    // ---------------------------------------------------------------- the keep-identity close

    /** THE ONE EXCEPTION: a saved-space close (the workspace switch) keeps
     *  the identity — dir, mapping, and nothing to undo. */
    @Test
    public void aSavedSpaceClose_keepsTheIdentity_andNothingIsUndoable() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "4-rc-keep-1";
        writeRegistry(name, "Profile 4");
        makeProfile("Profile 4", 1024L);
        prefs().edit().putString("p4", name).commit();
        Tab t = containerTab(4, name);
        synchronized (tm.tabs) { tm.tabs.add(t); }
        tm.active = 0;
        // the REAL switch: Workspaces.switchTo writes the outgoing space's
        // record (every tab's cpn) BEFORE the live list is emptied
        writeText(new File(ctx.getFilesDir(), "workspaces.json"),
                "[{\"name\":\"Work\",\"t\":1,\"profile\":\"\",\"tabs\":[{\"url\":\"x\","
                        + "\"pid\":4,\"cpn\":\"" + name + "\"}]}]");

        tm.close(0, true);
        joinThread("bolt-profile-reclaim");
        joinThread("bolt-storage-truth");   // beta106: the delayed close breakdown must not rebind Diag.APPCTX into the next test

        assertTrue("the profile dir stays", new File(webviewRoot, "Profile 4").exists());
        assertTrue("the mapping stays", name.equals(prefs().getString("p4", null)));
        assertTrue("the slot still holds its identity", Tab.hasContainerProfile(ctx, 4));
        assertFalse("no undo across a space switch", tm.undoAvailable());
        assertTrue(tail().contains("container close n=4 profile=" + name
                + " delete=0 freedBytes=0 kept=1"));
        // and the saved identity survives a sweep (the reference law)
        assertEquals("a sweep keeps the saved space's container", 0,
                Tab.pruneContainerProfiles(ctx));
        assertTrue(new File(webviewRoot, "Profile 4").exists());
    }

    /** the sweep's freed-bytes tally (Close Bolt's `exit clear containers`
     *  line reads it). */
    @Test
    public void sweep_talliesTheBytesItFrees() throws Exception {
        String[] reg = new String[6];
        for (int i = 0; i < 3; i++) {
            String name = Tab.CONTAINER_PROFILE_PREFIX + (21 + i) + "-id-bytes-1";
            reg[2 * i] = name;
            reg[2 * i + 1] = "Profile " + (21 + i);
            makeProfile("Profile " + (21 + i), 2L * 1024 * 1024);
            prefs().edit().putString("p" + (21 + i), name).commit();
        }
        writeRegistry(reg);
        long[] bytes = {0L};
        assertEquals("all three dormant jars", 3, Tab.pruneContainerProfiles(ctx, bytes));
        // v1.4.37-beta106 re-point: the tally counts BLOCKS now (Android's
        // unit — every file rounds to its allocation units, dirs count), so
        // the logical size is the FLOOR of the freed bytes, never the figure
        assertTrue("the freed bytes are tallied (blocks >= logical): " + bytes[0],
                bytes[0] >= 3 * (2L * 1024 * 1024 + 16L));
        long[] r = Tab.reclaimOrphanContainerProfiles(ctx);
        assertEquals("nothing left", 0L, r[0]);
        assertEquals("nothing more freed", 0L, r[1]);
    }
}
