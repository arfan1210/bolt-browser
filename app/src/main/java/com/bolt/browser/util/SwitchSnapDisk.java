package com.bolt.browser.util;

/**
 * v1.4.37-beta4 (P9) — THE DISK-SNAP LAW (PURE, gate-compiled).
 *
 * The field corpse: cold-restored tabs switched with snap=miss — the
 * retained switch-snaps (the beta3 P6 store) are MEMORY-ONLY; a tab
 * restored after process death never captured one this process and the
 * overlay fell to the flat veil. The spill: every retained snap ALSO
 * lands on disk (a small JPEG per tab — filesDir/switch_snaps/<tid>.jpg),
 * LRU-capped at ~40 files and pinned to a <= ~8 MB budget; the overlay
 * falls back mem -> disk -> veil; sleeping/saved tabs capture BEFORE the
 * web parks so the pixels survive the process. Decode stays tiny (the
 * <=360 px JPEG) — the 8 ms main-thread decode law reads the measured
 * ms.
 */
public final class SwitchSnapDisk {

    /** the disk-snap scale ceiling (the same dims law as the store). */
    public static final float MAX_SCALE = 0.25f;
    /** the longest-side ceiling (the same 360 px). */
    public static final int MAX_SIDE = 360;
    /** the LRU cap (files). */
    // v1.4.37-beta106 (P1.5): the owner's cap — snapshots on disk <= 20
    // files AND <= 8 MB (was 40 files)
    public static final int MAX_FILES = 20;
    /** the total disk budget (~8 MB). */
    public static final long MAX_BYTES = 8_000_000L;
    /** the JPEG quality (a small snap needs no more). */
    public static final int JPEG_QUALITY = 70;

    private SwitchSnapDisk() {}

    /** the disk-snap dims for a source bitmap (1/4 scale, the longest
     *  side clamped to MAX_SIDE — never an upscale). */
    public static int[] diskPx(int w, int h) {
        if (w <= 0 || h <= 0) return new int[]{0, 0};
        float s = MAX_SCALE;
        int rw = (int) (w * s), rh = (int) (h * s);
        int longest = Math.max(rw, rh);
        if (longest > MAX_SIDE && longest > 0) {
            float s2 = MAX_SIDE / (float) longest;
            rw = (int) (rw * s2);
            rh = (int) (rh * s2);
        }
        if (rw > w) rw = w;
        if (rh > h) rh = h;
        if (rw < 1) rw = 1;
        if (rh < 1) rh = 1;
        return new int[]{rw, rh};
    }

    /** the disk budget decision: the store accepts a new snap file only
     *  while the total stays inside the bytes budget AND the file cap. */
    public static boolean withinDiskBudget(long totalBytes, int files) {
        if (files > MAX_FILES) return false;
        return totalBytes <= MAX_BYTES;
    }

    /** v1.4.37-beta106 (P1.4) — the disk LRU prune as a static any caller
     *  can run (the deep reclaim): oldest first until the budget holds.
     *  Returns the files removed. */
    public static int pruneDisk(java.io.File dir) {
        int removed = 0;
        try {
            java.io.File[] fs = dir.listFiles();
            if (fs == null) return 0;
            java.util.Arrays.sort(fs, (a, b) -> Long.compare(a.lastModified(), b.lastModified()));
            long total = 0;
            for (java.io.File f : fs) total += f.length();
            int files = fs.length, i = 0;
            while (i < files && !withinDiskBudget(total, files)) {
                long len = fs[i].length();
                if (fs[i].delete()) { total -= len; files--; removed++; }
                i++;
            }
        } catch (Throwable ignored) {}
        return removed;
    }

    /** v1.4.37-beta116 (P1, zai-B) — THE BUDGET LADDER'S SNAPSHOT RUNG:
     *  clear every disk snap in the dir (block-measured). Pure cache —
     *  the overlay falls back mem -> disk -> veil and tabs re-capture
     *  their snaps as they are used. Runs ONLY under data-axis budget
     *  pressure (the 20-file/8 MB LRU owns the steady state). Returns
     *  the freed bytes. */
    public static long clearAll(java.io.File dir) {
        long freed = 0L;
        try {
            java.io.File[] fs = dir.listFiles();
            if (fs == null) return 0L;
            for (java.io.File f : fs) {
                if (!f.isFile()) continue;
                // v1.4.37-beta116 (P1, zai-A review fix): the plain length —
                // NOT StorageTruth.nodeBytes (a Kotlin object, which breaks
                // the v1437d standalone javac harness that compiles the pure
                // Java decision classes alone). Same accounting as
                // pruneDisk's own per-file sum for the harness's purposes.
                long b = f.length();
                if (f.delete()) freed += b;
            }
        } catch (Throwable ignored) {}
        return freed;
    }
}
