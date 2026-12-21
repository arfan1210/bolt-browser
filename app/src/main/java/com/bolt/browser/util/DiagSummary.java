package com.bolt.browser.util;

import java.util.Map;

/**
 * v1.4.37-beta4 (P10) — THE SESSION SUMMARY SHAPE (PURE, gate-compiled).
 *
 * The future-round instrument: a 15-minute field dump must be
 * SELF-DESCRIBING — every feel-bug diagnosable from the summary alone.
 * One line at onStop carrying the counts (switches/misses/src mix, ptr
 * arms/commits/vetoes by reason, swipe commits/watchdog, edge
 * arms/commits/cancels, longpress doors, media stops/carries, launch
 * ms, fps min/avg, the gesture frame-time percentiles). Privacy-safe by
 * construction: the keys are fixed, the values are counts — hosts ride
 * only in the per-event diag lines (base domains, the NO-SECRET-DIAG
 * law).
 */
public final class DiagSummary {

    private DiagSummary() {}

    /**
     * the one summary line: "session summary k1=v1 k2=v2 …" — the
     * insertion order preserved (LinkedHashMap; the field greps a
     * stable shape).
     */
    public static String sessionLine(Map<String, String> kv) {
        StringBuilder sb = new StringBuilder("session summary");
        try {
            for (Map.Entry<String, String> e : kv.entrySet()) {
                sb.append(' ').append(e.getKey()).append('=')
                        .append(e.getValue() == null ? "0" : e.getValue());
            }
        } catch (Throwable ignored) {}
        return sb.toString();
    }

    /** the percentile of a sample array (sorted copy; linear scan —
     *  512 samples max, trivial). Returns int[2] = {p50, p95}; null
     *  when there are no samples. */
    public static int[] percentiles(int[] samples) {
        try {
            if (samples == null || samples.length == 0) return null;
            java.util.Arrays.sort(samples);
            int p50 = samples[Math.min(samples.length - 1,
                    (int) Math.round(samples.length * 0.50))];
            int p95 = samples[Math.min(samples.length - 1,
                    (int) Math.round(samples.length * 0.95))];
            return new int[]{p50, p95};
        } catch (Throwable t) {
            return null;
        }
    }
}
