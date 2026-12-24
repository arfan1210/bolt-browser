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

    /** v1.4.37-beta61 — the browsing-session fps from the SAME frame-time
     *  series the percentiles read (the addendum's root 2b: the summary
     *  printed fpsMin/fpsAvg = n/a for every session that never opened the
     *  QR scanner — a smoothness win we cannot prove is a win we cannot
     *  see). PURE math on the deltas: fpsAvg = round(1000/mean(delta)),
     *  fpsMin = round(1000/max(delta)) (the SLOWEST frame caps the
     *  achievable rate), ftJank = the count of deltas > 32 ms (a missed
     *  vsync at 60 Hz), ftN = the sample count. Returns int[4] =
     *  {fpsAvg, fpsMin, ftJank, ftN}; null when there are no samples. */
    public static int[] fpsFromSamples(int[] samples) {
        try {
            if (samples == null || samples.length == 0) return null;
            long sum = 0;
            int max = 0, jank = 0, n = samples.length;
            for (int s : samples) {
                if (s <= 0) continue;
                sum += s;
                if (s > max) max = s;
                if (s > 32) jank++;
            }
            if (sum <= 0 || max <= 0) return null;
            int fpsAvg = (int) Math.round(1000.0 * n / sum);
            int fpsMin = (int) Math.round(1000.0 / max);
            return new int[]{fpsAvg, fpsMin, jank, n};
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta68 (T1) — the MEDIAN of the session's ux-nav ready
     *  deltas (the number the owner's stopwatch actually feels — the
     *  summary's uxReadyMed key). PURE math on a sorted copy; null when
     *  there are no samples. The even-length middle averages the two
     *  center values (rounded), the odd length reads the center itself. */
    public static Integer median(int[] samples) {
        try {
            if (samples == null || samples.length == 0) return null;
            java.util.Arrays.sort(samples);
            int n = samples.length;
            if (n % 2 == 1) return samples[n / 2];
            return (int) Math.round((samples[n / 2 - 1] + samples[n / 2]) / 2.0);
        } catch (Throwable t) {
            return null;
        }
    }

    /** the percentile of a sample array (sorted copy; linear scan —
     * 512 samples max, trivial). Returns int[2] = {p50, p95}; null
     * when there are no samples. */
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
