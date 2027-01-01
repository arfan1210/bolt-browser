package com.bolt.browser.util;

import org.json.JSONObject;

import java.util.LinkedHashMap;

/**
 * v1.4.37-beta106 (P2) — THE ADJUSTABLE SPLIT RATIO (pure logic, probe-
 * runnable under Robolectric without a BrowserActivity).
 *
 * Laws (the owner's):
 *  - MIN PANE: each pane keeps at least 120 dp of height; the clamp turns
 *    that into a weight window for the pair's measured height. A pair too
 *    short for two minimum panes falls back to 50/50.
 *  - ABSOLUTE CLAMP 0.15..0.85 (no pane ever dies).
 *  - PRESETS 30 / 50 / 70 (the top's share) via a long-press on the handle.
 *  - PERSISTENCE: one GLOBAL default (the last ratio used — Prefs
 *    "splitRatio") and a PER-PAIR memory (the two tabs' "tid" ids, an
 *    order-independent key) that survives a workspace switch and a process
 *    death (Prefs "splitPairs", a bounded JSON map, oldest entry evicted).
 */
public final class SplitRatio {

    private SplitRatio() {}

    public static final float MIN_W = 0.15f;
    public static final float MAX_W = 0.85f;
    /** the biggest per-pair memory (entries) */
    static final int PAIR_CAP = 16;

    /** the top's weight for a finger at [w] (0..1 of the pair's height)
     *  when the pair is [hPx] tall and each pane needs [minPanePx]. */
    public static float clamp(float w, int hPx, int minPanePx) {
        float minW = MIN_W, maxW = MAX_W;
        if (hPx > 0 && minPanePx > 0) {
            minW = Math.max(MIN_W, (float) minPanePx / (float) hPx);
            maxW = Math.min(MAX_W, 1f - (float) minPanePx / (float) hPx);
        }
        if (maxW < minW) return 0.5f;
        if (w < minW) return minW;
        if (w > maxW) return maxW;
        return w;
    }

    /** a preset's weight: the top's share in percent (30, 50, 70). */
    public static float preset(int topPct) {
        return clamp(topPct / 100f, 0, 0);
    }

    /** percent for the diag line (rounded; the pair always sums to 100). */
    public static int pct(float w) {
        return Math.round(w * 100f);
    }

    /** the order-independent pair key of two tab ids ("a x b", smaller first). */
    public static String key(long a, long b) {
        return Math.min(a, b) + "x" + Math.max(a, b);
    }

    // ------------------------------------------------------------ per-pair memory

    private static final LinkedHashMap<String, Float> PAIRS =
            new LinkedHashMap<String, Float>(16, 0.75f, true) {
                @Override protected boolean removeEldestEntry(Entry<String, Float> e) {
                    return size() > PAIR_CAP;
                }
            };

    /** load the persisted map (called once per process by the first
     *  restore; a bad/empty string leaves the memory empty). */
    public static void load(String json) {
        synchronized (PAIRS) {
            PAIRS.clear();
            if (json == null || json.isEmpty() || json.length() > 4096) return;
            try {
                JSONObject o = new JSONObject(json);
                java.util.Iterator<String> it = o.keys();
                while (it.hasNext()) {
                    String k = it.next();
                    float v = (float) o.optDouble(k, -1d);
                    if (k != null && k.length() <= 64 && v >= MIN_W && v <= MAX_W) PAIRS.put(k, v);
                }
            } catch (Throwable ignored) {}
        }
    }

    /** the persisted form of the per-pair memory. */
    public static String toJson() {
        synchronized (PAIRS) {
            try {
                JSONObject o = new JSONObject();
                for (java.util.Map.Entry<String, Float> e : PAIRS.entrySet())
                    o.put(e.getKey(), (double) e.getValue());
                return o.toString();
            } catch (Throwable t) { return ""; }
        }
    }

    public static void remember(String pairKey, float w) {
        if (pairKey == null || pairKey.isEmpty()) return;
        synchronized (PAIRS) { PAIRS.put(pairKey, clamp(w, 0, 0)); }
    }

    /** the pair's own ratio, else [dflt]. */
    public static float recall(String pairKey, float dflt) {
        if (pairKey == null) return dflt;
        synchronized (PAIRS) {
            Float v = PAIRS.get(pairKey);
            return v == null ? dflt : v;
        }
    }

    static int pairs() { synchronized (PAIRS) { return PAIRS.size(); } }
}
