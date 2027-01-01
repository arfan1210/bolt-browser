package com.bolt.browser.util;

import android.content.Context;
import android.os.SystemClock;

import java.io.File;

/**
 * v1.4.37-beta106 (P1.4) — THE ONE-TIME DEEP RECLAIM ON UPGRADE.
 *
 * The owner's complaint: a 181-185 MB Android "Data" floor on a long-used
 * install. The close law (beta105) never fired on device (the registry
 * shape — see Tab.readProfileList), so every closed container's profile
 * dir is still on disk; the snapshot budget was 40 files; the history
 * blobs 128 KB per tab. This pass runs ONCE per version — the first launch
 * after the update — and evicts, with a before/after breakdown:
 *  - cache-class (the exit sweep: HTTP cache, code cache, GPU/shader,
 *    media, blob_storage, Crashpad-adjacent temp trees);
 *  - orphan, legacy AND UNTRACKED container profiles (the reference
 *    sweep: nothing a live or saved tab names);
 *  - snapshots over the 20-file / 8 MB cap (oldest first);
 *  - derived filter data over 16 MB (the downloaded lists — re-fetchable;
 *    oldest first, never the user's custom lists);
 *  - Chromium crash dumps (diagnostic data with no user value).
 *
 * NEVER touched — the owner's list: the password vault, bookmarks, the
 * history db, tabs.json / workspaces.json, live profile cookies (logins),
 * user downloads. The new history-blob caps apply at the NEXT session
 * write (the files themselves are not rewritten here).
 *
 * Lines: `storage breakdown phase=deepReclaim-before …`, then
 * `storage deepReclaim freedMB=<n> items=… before=<mb> after=<mb> ms=<n>`,
 * then `storage breakdown phase=deepReclaim-after …`.
 */
public final class DeepReclaim {

    private DeepReclaim() {}

    static final String PREFS = "bolt_deep_reclaim";
    /** the derived filter data cap (beta107: 16 -> 8 MB — the owner's law;
     *  the lists re-download from the net, which is what cache-class means) */
    static final long FILTERS_CAP = 8L * 1024 * 1024;

    /** runs once per versionCode; the flag is written FIRST (a crash
     *  mid-pass leaves the rest to the standing sweeps — never a loop). */
    public static void runOnce(final Context c) {
        try {
            if (c == null) return;
            final Context app = c.getApplicationContext() == null ? c : c.getApplicationContext();
            final int vc;
            try {
                vc = app.getPackageManager().getPackageInfo(app.getPackageName(), 0).versionCode;
            } catch (Throwable t) { return; }
            final android.content.SharedPreferences sp =
                    app.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            if (sp.getInt("done_vc", 0) >= vc) return;
            sp.edit().putInt("done_vc", vc).commit();
            Thread th = new Thread(() -> run(app), "bolt-deep-reclaim");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** the pass itself (a worker thread). Returns {freed bytes}. */
    public static long[] run(final Context app) {
        final long t0 = SystemClock.elapsedRealtime();
        long freed = 0L;
        try {
            // v1.4.37-beta110 (P6.1) — every breakdown pass walks with the
            // 300 ms bound and RESUMES from its checkpoint (the old 1500 ms
            // budget read ms=1588/2374 on the owner's device and sat on the
            // update launch's critical path).
            StorageTruth.Snap before = StorageTruth.measure(app, 300L);
            Diag.log(app, StorageTruth.line("deepReclaim-before", before));

            // (1) cache-class: the exit sweep, joined (bounded)
            long cache = 0L;
            try {
                Thread[] ex = {null};
                CacheGuard.exit(app, "update");
                long deadline = SystemClock.elapsedRealtime() + 4000L;
                while (SystemClock.elapsedRealtime() < deadline) {
                    Thread live = null;
                    for (Thread t : Thread.getAllStackTraces().keySet()) {
                        if ("bolt-cache-exit".equals(t.getName()) && t.isAlive()) { live = t; break; }
                    }
                    if (live == null) break;
                    try { live.join(100L); } catch (InterruptedException ignored) {}
                }
                StorageTruth.Snap mid = StorageTruth.measure(app, 300L);
                cache = Math.max(0L, before.getCache() - mid.getCache());
                freed += cache;
            } catch (Throwable ignored) {}

            // v1.4.37-beta107 (P1.3) — the dangling per-profile prefs files
            // (Chromium keeps one per profile; the beta92-105 deletes never
            // removed them) and the re-derivable filter lists over the 8 MB
            // cap, oldest first
            long prefsSwept = 0L;
            try { prefsSwept = Tab_sweepDanglingProfilePrefs(app); freed += prefsSwept; }
            catch (Throwable ignored) {}
            long listsOver = 0L;
            try {
                if (com.bolt.browser.adblock.FilterEngine.downloadedListsBytes(app) > FILTERS_CAP)
                    listsOver = com.bolt.browser.adblock.FilterEngine.evictDownloadedLists(app);
            } catch (Throwable ignored) {}
            freed += listsOver;
            // v1.4.37-beta108 (P1.3) — the NON-ACTIVE voice tier is re-downloadable
            // cache-class: evict it in the upgrade pass (the active tier stays).
            // v1.4.37-beta113 (P2) — THE MOONSHINE PURGE replaces that pass: the
            // owner retired BOTH moonshine tiers (base: "too unusably slow";
            // one model corrupted) — every moonshine file (corrupted or not)
            // leaves once, and the legacy voice prefs migrate to the new
            // default (TinyASR + the System alternative).
            long voicePurge = 0L;
            int migrated = 0;
            try {
                voicePurge = com.bolt.browser.util.TinyAsr.purgeMoonshine(app);
            } catch (Throwable ignored) {}
            try {
                migrated = com.bolt.browser.util.TinyAsr.migrateLegacyVoicePrefs(app);
            } catch (Throwable ignored) {}
            freed += voicePurge;
            try {
                com.bolt.browser.util.Diag.log(app, "voice moonshine purge freedBytes="
                        + (voicePurge / 1024) + "kb prefs=" + migrated);
            } catch (Throwable ignored) {}
            // v1.4.37-beta116 (P3) — THE COMPRESSION-CYCLE MIGRATION: old
            // installs hold the gunzipped 40 MB pack in files/ — gzip it
            // into the at-rest archive, move the originals into the working
            // (cache) dir. Data drops ~7 MB at rest; crash-safe (.part +
            // verify before the rename). Its own diag line names the result;
            // the bytes are RELOCATED (not freed — freed stays honest, the
            // before/after breakdown carries the Data drop).
            try {
                com.bolt.browser.util.TinyAsr.migrateToCycle(app);
            } catch (Throwable ignored) {}
            // v1.4.37-beta117 (P3, zai-2) — THE VOICE ARCHIVE'S PUBLIC
            // HOME: (1) the adoption door FIRST — a Clear-data wiped the
            // keep pref while the BoltVoice archives survived; the orphan
            // is re-adopted (never re-download 33 MB that is already
            // local); (2) the relocation — beta116 installs hold the gz
            // archives in files/voice/tinyasr (35.3 MB of app Data); they
            // move OUT to Download/BoltVoice (write-verified
            // byte+sha, only then the source dies — never a zero-copy
            // state; a failed write keeps the legacy home readable).
            try {
                com.bolt.browser.util.TinyAsr.adoptOrphanArchive(app);
            } catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.TinyAsr.relocateArchiveHome(app);
            } catch (Throwable ignored) {}
            // v1.4.37-beta116 (P2, zai-B) — THE OFFLINE-PAGES RELOCATION
            // MIGRATION: old installs hold the saved .mht bodies inside
            // app data (files/offline, ~2.2 MB on the owner's device) —
            // they move OUT to the public Download/BoltOffline collection
            // (MediaStore.Downloads, 29+; saveBody verifies every byte
            // twice before the internal copy dies; a failed body stays
            // in-app — nothing is ever lost). Clear-data can no longer
            // take the saved pages; the stateless list re-walks the
            // folder whatever happens to app storage.
            try {
                com.bolt.browser.util.OfflineStore.migrateInApp(app);
            } catch (Throwable ignored) {}
            // v1.4.37-beta107 (P3) — the inactive-container diet
            long diet = 0L, dietN = 0L;
            try {
                long[] r = com.bolt.browser.core.Tab.trimSavedContainerCaches(app);
                dietN = r[0]; diet = r[1];
            } catch (Throwable ignored) {}
            freed += diet;

            // (2) orphan + legacy + untracked container profiles (the sweep sees them now)
            long[] p = {0L, 0L};
            try {
                p[0] = com.bolt.browser.core.Tab.pruneContainerProfiles(app, p);
            } catch (Throwable ignored) {}
            freed += p[1];

            // (3) snapshots over the cap (oldest first)
            int snaps = 0;
            try {
                File dir = new File(Prefs.get(app).filesDir(), "switch_snaps");
                long b0 = StorageTruth.nodeBytes(dir);
                snaps = SwitchSnapDisk.pruneDisk(dir);
                freed += Math.max(0L, b0 - StorageTruth.nodeBytes(dir));
            } catch (Throwable ignored) {}

            // (4) derived filter data over the cap — the downloaded built-in
            // lists only (builtin_<key>.txt), oldest first; the user's own
            // lists and the catalog are never touched
            long filters = 0L;
            try {
                File fd = Prefs.get(app).filtersDir();
                File[] fs = fd.listFiles();
                if (fs != null) {
                    long total = 0L;
                    java.util.ArrayList<File> lists = new java.util.ArrayList<>();
                    for (File f : fs) {
                        long b = StorageTruth.nodeBytes(f);
                        total += b;
                        if (f.isFile() && f.getName().startsWith("builtin_")) lists.add(f);
                    }
                    if (total > FILTERS_CAP) {
                        java.util.Collections.sort(lists, (a, b) ->
                                Long.compare(a.lastModified(), b.lastModified()));
                        for (File f : lists) {
                            if (total <= FILTERS_CAP) break;
                            long b = StorageTruth.nodeBytes(f);
                            if (f.delete()) { filters += b; total -= b; }
                        }
                    }
                }
            } catch (Throwable ignored) {}
            freed += filters;

            // (5) Chromium crash dumps (diagnostic data; re-created on demand)
            long crash = 0L;
            try {
                File dataRoot = app.getFilesDir().getParentFile();
                File[] kids = dataRoot == null ? null : dataRoot.listFiles();
                if (kids != null) for (File root : kids) {
                    String n = root.getName();
                    if (!root.isDirectory() || !(n.equals("app_webview") || n.startsWith("app_webview_"))) continue;
                    File cp = new File(root, "Crashpad");
                    if (!cp.isDirectory()) continue;
                    long b = StorageTruth.nodeBytes(cp);
                    if (deleteTree(cp)) crash += b;
                }
            } catch (Throwable ignored) {}
            freed += crash;

            StorageTruth.Snap after = StorageTruth.measure(app, 300L);
            long measured = Math.max(0L, before.total() - after.total());
            Diag.log(app, "storage deepReclaim freedMB=" + (measured / StorageTruth.MB)
                    + " items=cache=" + (cache / StorageTruth.MB)
                    + "mb profiles=" + p[0] + "/" + (p[1] / StorageTruth.MB) + "mb"
                    + " snaps=" + snaps
                    + " filters=" + ((filters + listsOver) / StorageTruth.MB) + "mb"
                    + " prefsSwept=" + (prefsSwept / StorageTruth.KB) + "kb"
                    + " diet=" + dietN + "/" + (diet / StorageTruth.KB) + "kb"
                    + " crash=" + (crash / StorageTruth.MB) + "mb"
                    + " before=" + (before.total() / StorageTruth.MB)
                    + " after=" + (after.total() / StorageTruth.MB)
                    + " dataBefore=" + (before.getData() / StorageTruth.MB)
                    + " dataAfter=" + (after.getData() / StorageTruth.MB)
                    + " ms=" + (SystemClock.elapsedRealtime() - t0));
            Diag.log(app, StorageTruth.line("deepReclaim-after", after));
            return new long[]{measured};
        } catch (Throwable t) {
            return new long[]{0L};
        }
    }

    /** recursive delete that reports whether the tree is gone */
    private static long Tab_sweepDanglingProfilePrefs(Context app) {
        try { return com.bolt.browser.core.Tab.sweepDanglingProfilePrefs(app); }
        catch (Throwable ignored) { return 0L; }
    }

    static boolean deleteTree(File f) {
        try {
            if (f == null || !f.exists()) return true;
            File[] kids = f.listFiles();
            if (kids != null) for (File k : kids) deleteTree(k);
            f.delete();
            return !f.exists();
        } catch (Throwable ignored) { return false; }
    }
}
