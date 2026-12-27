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
 *  - DOWN: scale 0.90 + alpha 0.60 (theme-aware — alpha and scale read on
 *    every skin), 150ms base scaled by the Motion pref (the Off tier
 *    snaps: Motion.ms answers 0 and the press lands flat).
 *  - UP / CANCEL: v1.4.37-beta89 (P2) — THE PRESS LINGER (the owner's
 *    order: "pressed state clearly visible + lingers briefly AFTER
 *    finger lift (longer/clearer than 110/160ms)"): the pressed state
 *    HOLDS Motion-scaled 170ms after the finger leaves, THEN the spring
 *    restore (OvershootInterpolator 1.35 — the house beta7 bar law),
 *    260ms Motion-scaled. A fresh DOWN cancels the pending restore
 *    (rapid taps never stack animators); the Off tier snaps back with
 *    no animator and no hold.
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

    /** beta89 P2 — the pending LINGER-RESTORE per view (a fresh DOWN
     *  removes + cancels it; a dead view collects with the map). */
    private val lingers: MutableMap<View, Runnable> =
            java.util.Collections.synchronizedMap(java.util.WeakHashMap<View, Runnable>())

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
                        // beta89 P2 — a rapid re-tap cancels the pending
                        // linger restore before the new press lands.
                        val pend = lingers.remove(view)
                        if (pend != null) view.removeCallbacks(pend)
                        view.animate().cancel()
                        val d = Motion.ms(view.context, 150L)
                        if (d > 0L) view.animate().scaleX(0.90f).scaleY(0.90f)
                                .alpha(0.60f).setDuration(d).start()
                    } catch (ignored: Throwable) {}
                    try {
                        if (Prefs.get(view.context).haptics())
                            view.performHapticFeedback(
                                    android.view.HapticFeedbackConstants.KEYBOARD_TAP)
                    } catch (ignored: Throwable) {}
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    try {
                        // beta89 P2 — THE LINGER: the pressed state holds
                        // briefly AFTER the finger lifts (clearly longer
                        // than the old 160ms instant restore), then the
                        // spring home. The Motion Off tier snaps at once.
                        val pend = lingers.remove(view)
                        if (pend != null) view.removeCallbacks(pend)
                        val hold = Motion.ms(view.context, 170L)
                        val springBack = Runnable {
                            try {
                                lingers.remove(view)
                                view.animate().cancel()
                                val d = Motion.ms(view.context, 260L)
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
                        if (hold <= 0L) {
                            springBack.run()
                        } else {
                            lingers[view] = springBack
                            view.postDelayed(springBack, hold)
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
