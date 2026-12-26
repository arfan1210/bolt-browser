package com.bolt.browser.util

import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.animation.OvershootInterpolator
import android.widget.EditText

/**
 * v1.4.37-beta83 (P0) — THE UNIVERSAL PRESS RESTORE. The beta80 visual
 * merge dropped the pressed-state change: presses stopped visibly
 * registering on the refresh button, the icons, the tiles, the rows.
 *
 * ONE observe-only helper for every pressable control, wired through the
 * SHARED BUILDERS so the arena's own views get it too (the five Ui sheet
 * builders — notice / form / input / choice / choiceColors — whose rows
 * carry no touch listener of their own; Ui.iconify; the BaseListActivity
 * + DlAdapter row holders + the DlSheet body; ZenSubActivity.zenRowCard;
 * the Appearance / Watch Later / Tab Trash rows; BrowserActivity's own
 * attachTree(flRoot) pass after the bar builds):
 *
 *  - DOWN: scale 0.92 + alpha 0.72 (theme-aware — alpha and scale read on
 *    every skin), 110ms base scaled by the Motion pref (the Off tier
 *    snaps: Motion.ms answers 0 and the press lands flat).
 *  - UP / CANCEL: the spring restore (OvershootInterpolator 1.35 — the
 *    house beta7 bar law), 160ms base, Motion-scaled.
 *  - a KEYBOARD_TAP haptic GATED on the haptics pref (the same gate
 *    Ui.tap rides).
 *  - the listener RETURNS FALSE — OBSERVE ONLY: the view keeps its own
 *    click + long-press (they still fire; nothing is consumed).
 *
 * THE CLOBBER LAW (the codebase's own documented corpse, named in the
 * comments at BrowserActivity's tilePressFx sites: "the second
 * setOnTouchListener SILENTLY REPLACED the first"): Android has no
 * listener getter, so PressFx never attaches where a house press listener
 * already owns the view — [reserve] is the escape hatch. THE STANDING
 * RESERVES: the toolbar bar buttons + the FAB drag + the tab cell
 * (BrowserActivity reserves them after wireViews), the sheet-menu rows
 * (they ride BrowserActivity.pressFx, and those sheets never flow through
 * the Ui sheet funnels), and the custom gesture controls —
 * ShieldLevelControl and Ui.SwipeDismissLayout reserve THEMSELVES in
 * their own constructors (their touch handling must survive every
 * attachTree). EditTexts are skipped (a field that scales per keystroke
 * reads as a glitch, and IME touches would fight the animation).
 */
object PressFx {

    /** views that already carry OUR observer (the WeakHashMap law: a
     *  recycled/detached view never re-attaches, a dead one is collected). */
    private val attached: MutableSet<View> =
            java.util.Collections.newSetFromMap(java.util.WeakHashMap<View, Boolean>())

    /** views a house press listener already OWNS — attach/attachTree skip
     *  them (the clobber law above). */
    private val reserved: MutableSet<View> =
            java.util.Collections.newSetFromMap(java.util.WeakHashMap<View, Boolean>())

    @JvmStatic
    fun reserve(v: View?) {
        if (v == null) return
        reserved.add(v)
        // a reserved view must never keep OUR observer either (reserve
        // can land after an attach — the same order-hazard, defused)
        attached.remove(v)
    }

    /** the observe-only press observer. No-op on null, non-clickable,
     *  EditText, reserved, or already-attached views. */
    @JvmStatic
    fun attach(v: View?) {
        if (v == null) return
        if (!v.isClickable && !v.isLongClickable) return
        if (v is EditText) return
        if (reserved.contains(v) || attached.contains(v)) return
        attached.add(v)
        v.setOnTouchListener { view, ev ->
            when (ev.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    try {
                        val d = Motion.ms(view.context, 110L)
                        if (d > 0L) view.animate().scaleX(0.92f).scaleY(0.92f)
                                .alpha(0.72f).setDuration(d).start()
                    } catch (ignored: Throwable) {}
                    try {
                        if (Prefs.get(view.context).haptics())
                            view.performHapticFeedback(
                                    android.view.HapticFeedbackConstants.KEYBOARD_TAP)
                    } catch (ignored: Throwable) {}
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    try {
                        view.animate().cancel()
                        val d = Motion.ms(view.context, 160L)
                        if (d <= 0L) {
                            // the Off tier snaps back with no animator
                            view.scaleX = 1f; view.scaleY = 1f; view.alpha = 1f
                        } else {
                            view.animate().scaleX(1f).scaleY(1f).alpha(1f)
                                    .setDuration(d)
                                    .setInterpolator(OvershootInterpolator(1.35f))
                                    .start()
                        }
                    } catch (ignored: Throwable) {}
                }
            }
            false   // OBSERVE ONLY — the view keeps its own click + long-press
        }
    }

    /** attach every pressable view under [root] (recursive; the same
     *  skips as [attach] apply per view). */
    @JvmStatic
    fun attachTree(root: View?) {
        if (root == null) return
        attach(root)
        if (root is ViewGroup) {
            for (i in 0 until root.childCount) attachTree(root.getChildAt(i))
        }
    }
}
