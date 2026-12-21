package com.bolt.browser.util;

/**
 * v1.4.37-beta2 (P6) — THE PULL-TO-REFRESH GATE (PURE, gate-compiled).
 *
 * PTR EXISTED AND SHIPPED since v1.3.35 (MediaAwareContent's hand-rolled
 * nested-scroll pane, theme-accent spinner, no dependency; pref
 * pullToRefresh default ON) — the field's "missing in Bolt" report
 * contradicts the source; what the task's spec adds that was genuinely
 * missing is the SELECTION gate: a text-selection ActionMode must never
 * turn into a refresh (the pull accumulator armed while the floating
 * toolbar owned the gesture). This class is the arm/commit decision the
 * pane rides, gate-compiled as a decision table.
 *
 * Rows:
 *   disabled / home / refreshing          -> never arm
 *   selection ActionMode active           -> never arm (the P6 gate)
 *   not at scrollY 0 (content consumed)   -> never arm (the nested-scroll
 *        contract already guarantees it; the row pins the law)
 *   everything else                       -> arm (the pull accumulates;
 *        commit at the pane's trigger, refresh = the reload-to-X law)
 */
public final class PtrGate {

    private PtrGate() {}

    /** PURE arm decision. */
    public static boolean arm(boolean pullEnabled, boolean isHome,
            boolean refreshing, boolean selectionActionModeActive,
            boolean contentConsumed) {
        if (!pullEnabled) return false;
        if (isHome) return false;
        if (refreshing) return false;
        if (selectionActionModeActive) return false;
        if (contentConsumed) return false;
        return true;
    }
}
