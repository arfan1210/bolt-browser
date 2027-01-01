package com.bolt.browser.util;

/**
 * v1.4.37-beta4 (P8) — THE LIVE MISS-PLAN BUDGET (PURE, gate-compiled).
 *
 * The two-strikes law applies: the fps law failed its field read-back
 * once (qr fps=15/14 < 24 during live aiming; the miss walk totals
 * 1005/455 ms, close-full alone 563 ms on the decode thread — CameraX
 * delivery starved on this SoC). The NEW MECHANISM (never constants):
 * a per-frame TIME BUDGET (~120 ms) — the cheap legs (memory, plain,
 * stretch, half, green-half) run EVERY frame; the expensive walk
 * (close-full/quarter/chroma/half-dilate/green-full) runs only on a
 * CADENCE (every 4th miss) or when the cheap plan's scene signature
 * changes, and only while the cheap plan stayed inside the budget (a
 * frame that already spent it defers the walk — the next cadence frame
 * owns it). The crop + half-res laws are untouched.
 */
public final class MissPlanBudget {

    /** the per-frame decode budget (ms) for the CHEAP plan. */
    public static final long BUDGET_MS = 120L;
    /** the expensive walk's cadence (every Nth miss frame). */
    public static final int WALK_CADENCE = 4;
    /** the walk's sanity cap (ms) — a walk frame may exceed the budget
     *  (that is the cadence's amortization) but never this. */
    public static final long WALK_CAP_MS = 900L;

    private MissPlanBudget() {}

    /**
     * the walk decision for ONE miss frame.
     *
     * @param usedMs        the frame's spent decode time (the cheap plan)
     * @param cadenceMisses the walk cadence (WALK_CADENCE)
     * @param missStreak    misses since the last walked frame
     * @param sceneChanged  the cheap plan's scene signature moved
     * @return true when the expensive walk may run THIS frame
     */
    public static boolean walkDue(long usedMs, long cadenceMisses,
            int missStreak, boolean sceneChanged) {
        if (usedMs >= BUDGET_MS) return false;   // the frame spent its budget — defer
        if (sceneChanged) return true;           // the scene moved — walk now
        return missStreak >= cadenceMisses - 1;  // the cadence miss
    }

    /** the cheap legs run EVERY frame: plain(0), stretch(1), half(2),
     *  green-half(8) — the QrCore leg numbering. */
    public static boolean isCheapLeg(int leg) {
        switch (leg) {
            case 0: case 1: case 2: case 8:
                return true;
            default:
                return false;
        }
    }

    /** the first-walk estimate per leg (ms) — the adaptive memory
     *  (QrCore's lastLegCost) replaces it after the first run. */
    public static long legEstimateMs(int leg) {
        switch (leg) {
            case 3: return 300L;   // close-full (the field's 563 ms worst)
            case 4: return 150L;   // quarter
            case 5: return 60L;    // chroma
            case 6: return 80L;    // half-dilate
            case 7: return 200L;   // green-full
            case 8: return 60L;    // green-half
            case 1: return 40L;    // stretch
            case 2: return 25L;    // half
            default: return 90L;   // plain
        }
    }
}
