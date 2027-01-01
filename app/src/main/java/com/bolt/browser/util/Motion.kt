package com.bolt.browser.util

import android.app.Activity
import android.content.Context
import com.bolt.browser.R

/**
 * v1.4.37-beta8 (P3) — THE MOTION LAW (Gemini's round §3): ONE global
 * animation-speed pref owns every transition in the app. The old fixed
 * 180–200ms flicks were too brief to perceive; the new baseline is
 * deliberately longer (activity transitions 380ms, sheets 340ms enter /
 * 260ms exit, grids 320ms, hint popups 280ms) AND user-scalable:
 *
 *  - **Off** (0): instant — every caller snaps to its end state (0ms, no
 *    animator, no CPU); the halo renders its STATIC arc instead of the
 *    orbit.
 *  - **Fast** (1): 0.65x — still snappy.
 *  - **Normal** (2): 1.0x — the calm, clearly-felt baseline (the default).
 *  - **Slow** (3): 1.5x — leisurely, unmissable.
 *
 * v1.4.37-beta14 (P6) stretched every tier (the "slower everything" ask:
 * 0.80x / 1.25x / 1.9x). v1.4.37-beta15 (P8) — THE RESPONSIVENESS ROUND
 * (the maintainer's field report: "the browser feels a bit sluggish
 * when loading sites and registering clicks"): the tiers return to the
 * beta8–13 pace — press feedback lands at its designed 110/160ms again,
 * sheet morphs and activity transitions stop dragging — while the
 * READ-THE-MARK law stays owned by the LightningFx baselines (STARTUP
 * keeps its long readable run; only the most-used NEW_TAB trimmed).
 * The paired activity-transition XMLs follow: 240ms fast / 560ms slow.
 *
 * EVERY programmatic duration goes through [ms]; every activity open/close
 * goes through [applyActivityOpen] / [applyActivityClose] (the Normal tier
 * rides the theme's own transition XMLs — the other tiers override per
 * pair; Off snaps with the 0/0 pair). The pref key rides the generic store
 * (`Prefs.animSpeed()`), defaulting to Normal.
 */
object Motion {

    /** the pref key (Prefs.animSpeed reads/writes it). */
    const val PREF = "animSpeed"

    /** the tiers (the stored ints — never renumber). */
    const val OFF = 0
    const val FAST = 1
    const val NORMAL = 2
    const val SLOW = 3

    /** the stored tier (default Normal). */
    @JvmStatic
    fun speed(c: Context): Int = Prefs.get(c).animSpeed()

    /** true unless the tier is Off — the "no motion at all" law. */
    @JvmStatic
    fun enabled(c: Context): Boolean = speed(c) != OFF

    /**
     * scale a NORMAL-tier base duration into the current tier
     * (v1.4.37-beta15 — the responsiveness round):
     * Off -> 0 (the caller must snap, never animate), Fast -> 0.75x
     * (beta53 — the field: transitions felt too fast), Normal -> 1.0x,
     * Slow -> 1.5x.
     */
    @JvmStatic
    fun ms(c: Context, baseNormalMs: Long): Long = when (speed(c)) {
        OFF -> 0L
        FAST -> (baseNormalMs * 0.75f).toLong()
        SLOW -> (baseNormalMs * 1.5f).toLong()
        else -> baseNormalMs
    }

    /** the tier's label (the choice rows + the live state chips read it). */
    @JvmStatic
    @JvmOverloads
    fun label(c: Context, tier: Int = speed(c)): String = when (tier) {
        OFF -> "Off"
        FAST -> "Fast"
        SLOW -> "Slow"
        else -> "Normal"
    }

    /** the full choice list (labels in tier order 0..3). */
    @JvmStatic
    fun labels(): Array<String> = arrayOf("Off", "Fast", "Normal", "Slow")

    /**
     * call right after [Activity.startActivity]: Fast/Slow override the
     * tier's own transition pair, OFF snaps with the 0/0 pair, and NORMAL
     * rides the theme's default pair (the 380ms XMLs — no override).
     */
    @JvmStatic
    fun applyActivityOpen(a: Activity) {
        try {
            when (speed(a)) {
                OFF -> a.overridePendingTransition(0, 0)
                FAST -> a.overridePendingTransition(
                        R.anim.bolt_open_enter_fast, R.anim.bolt_open_exit_fast)
                SLOW -> a.overridePendingTransition(
                        R.anim.bolt_open_enter_slow, R.anim.bolt_open_exit_slow)
            }
        } catch (_: Throwable) { }
    }

    /** call right after finish(): the tier's CLOSE pair (same law). */
    @JvmStatic
    fun applyActivityClose(a: Activity) {
        try {
            when (speed(a)) {
                OFF -> a.overridePendingTransition(0, 0)
                FAST -> a.overridePendingTransition(
                        R.anim.bolt_close_enter_fast, R.anim.bolt_close_exit_fast)
                SLOW -> a.overridePendingTransition(
                        R.anim.bolt_close_enter_slow, R.anim.bolt_close_exit_slow)
            }
        } catch (_: Throwable) { }
    }
}
