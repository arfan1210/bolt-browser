package com.bolt.browser.ui

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Context
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Volt

/**
 * v1.4.37-beta6 (WIP 6, P3) — THE "BOLT ARC" RADIAL QUICK-MENU (the Neon
 * spec PART 4, the redesign's signature twist): tapping the capsule's bolt
 * trigger fans out the 5 power actions in an ergonomic arc — Shield,
 * Reader, Desktop, Downloads, Settings — "instead of a boring 3-dot
 * dropdown". The nodes animate along polar coordinates with spring physics
 * (the bouncy spring 0.68 / 400, a 25 ms stagger per item, scale
 * 0.4 -> 1.0 + alpha with the fan progress); tapping the scrim dismisses.
 *
 * FAITHFUL-REPLICATION NOTES (the app is a Java-views app — see the Volt
 * header): every color, radius, dimension, spring constant and the polar
 * math come from the spec's drop-in code; the ONE adaptation is the
 * ORIGIN — the spec's capsule floats at the BOTTOM above the nav bar, so
 * its arc fans up-right from the bottom-left (angles -82°..-8°). Bolt's
 * capsule lives in the TOP bar, so the arc mirrors: it fans DOWN-RIGHT
 * (+8°..+82°) from the bolt trigger's own on-screen position — menu next
 * to its trigger, same radius (360 px), same 25 ms stagger, same physics.
 * The ACTION IDS are the spec's own ("shield", "reader", "desktop",
 * "downloads", "settings"), wired to the existing handlers in
 * BrowserActivity.showBoltArc.
 */
class BoltArcMenu private constructor(
        private val activity: Activity,
        private val onAction: ActionCb
) {

    /** Java-side action callback (a real SAM for the Java host). */
    fun interface ActionCb { fun run(id: String) }

    companion object {
        /** the spec's ergonomic thumb-arc radius, in px. */
        const val RADIUS_PX = 360f
        /** the five power actions — the spec's ids, this app's icons — with
         *  the live active/badge state the HOST (BrowserActivity) supplies;
         *  this class never reads prefs itself (one owner, the sheet law). */
        @JvmStatic fun show(activity: Activity, anchor: View?,
                             actions: List<ArcNode>, onAction: ActionCb) {
            dismiss(activity)
            if (actions.isEmpty()) return
            val m = BoltArcMenu(activity, onAction)
            m.build(anchor, actions)
        }

        /** true when an arc overlay is live on this activity. */
        @JvmStatic fun isShowing(activity: Activity): Boolean {
            val root = activity.window.decorView as? ViewGroup ?: return false
            for (i in 0 until root.childCount) {
                val c = root.getChildAt(i)
                if (c.getTag(R.id.bolt_arc) == TAG) return true
            }
            return false
        }

        /** dismiss any live overlay on this activity (idempotent). */
        @JvmStatic fun dismiss(activity: Activity) {
            val root = activity.window.decorView as? ViewGroup ?: return
            for (i in 0 until root.childCount) {
                val c = root.getChildAt(i)
                if (c.getTag(R.id.bolt_arc) == TAG) { root.removeView(c); return }
            }
        }
        private const val TAG = "boltArcOverlay"
    }

    /** one arc action: the id rides the callback; active paints the cyan
     *  rim + fill; the badge joins the label ("Shield (12)"). */
    class ArcNode(@JvmField val id: String, @JvmField val icon: Int,
                  @JvmField val label: String, @JvmField val active: Boolean,
                  @JvmField val badge: String?)

    private lateinit var overlay: FrameLayout
    private val fans = ArrayList<View>()

    @SuppressLint("ClickableViewAccessibility")
    private fun build(anchor: View?, actions: List<ArcNode>) {
        // the origin: the bolt trigger's center on screen (the spec's own
        // trigger-anchored fan; falls back to the top-start corner)
        var ox = com.bolt.browser.util.Fx.dp(activity, 40)
        var oy = com.bolt.browser.util.Fx.dp(activity, 60)
        try {
            val loc = IntArray(2)
            anchor?.getLocationOnScreen(loc)
            if (anchor != null && anchor.width > 0) {
                ox = loc[0] + anchor.width / 2
                oy = loc[1] + anchor.height / 2
            }
        } catch (ignored: Throwable) {}

        overlay = FrameLayout(activity)
        overlay.setTag(R.id.bolt_arc, TAG)
        // the scrim (the spec: 0.55 black; tap-outside dismisses)
        overlay.setBackgroundColor(0x8C000000.toInt())
        overlay.setOnTouchListener { _, ev ->
            if (ev.action == MotionEvent.ACTION_DOWN || ev.action == MotionEvent.ACTION_UP) {
                dismissWithFade()
                true
            } else false
        }

        for ((index, node) in actions.withIndex()) {
            val col = LinearLayout(activity)
            col.orientation = LinearLayout.VERTICAL
            col.gravity = Gravity.CENTER_HORIZONTAL
            val circle = FrameLayout(activity)
            val g = GradientDrawable()
            g.shape = GradientDrawable.OVAL
            // the active node: VoltCyan at 22% + the cyan rim (the spec)
            g.setColor(if (node.active) 0x3838BDF8.toInt()
                    else if (dark()) Volt.ELEVATED_DARK else Volt.ELEVATED_LIGHT)
            g.setStroke(Math.max(1, com.bolt.browser.util.Fx.dp(activity, 1)),
                    if (node.active) Volt.VOLT_CYAN else Volt.BORDER_TOP.toInt())
            circle.background = g
            val ic = ImageView(activity)
            ic.setImageResource(node.icon)
            ic.setColorFilter(if (node.active) Volt.VOLT_CYAN
                    else if (dark()) Volt.TEXT_PRIMARY else Volt.INK)
            circle.addView(ic, FrameLayout.LayoutParams(
                    com.bolt.browser.util.Fx.dp(activity, 22),
                    com.bolt.browser.util.Fx.dp(activity, 22), Gravity.CENTER))
            val nodeDp = com.bolt.browser.util.Fx.dp(activity, 50)
            col.addView(circle, LinearLayout.LayoutParams(nodeDp, nodeDp))

            val label = TextView(activity)
            label.text = if (node.badge != null) "${node.label} (${node.badge})" else node.label
            label.textSize = 11f
            label.typeface = com.bolt.browser.util.Ui.medium()
            label.setTextColor(if (dark()) Volt.TEXT_PRIMARY else Volt.INK)
            val chip = GradientDrawable()
            chip.setCornerRadius(com.bolt.browser.util.Fx.dp(activity, 6).toFloat())
            chip.setColor(if (dark()) 0xCC07090E.toInt() else 0xCCFFFFFF.toInt())
            label.background = chip
            label.setPadding(com.bolt.browser.util.Fx.dp(activity, 6),
                    com.bolt.browser.util.Fx.dp(activity, 2),
                    com.bolt.browser.util.Fx.dp(activity, 6),
                    com.bolt.browser.util.Fx.dp(activity, 2))
            val llp = LinearLayout.LayoutParams(-2, -2)
            llp.topMargin = com.bolt.browser.util.Fx.dp(activity, 4)
            col.addView(label, llp)

            // the polar origin: the node's top-left sits so the CIRCLE's
            // center rides the arc; mirrored DOWN-RIGHT for the top capsule
            val lp = FrameLayout.LayoutParams(-2, -2)
            lp.leftMargin = ox - nodeDp / 2
            lp.topMargin = oy - nodeDp / 2
            overlay.addView(col, lp)

            // THE FAN: polar translation (mirrored DOWN-RIGHT for the
            // top-anchored capsule) + scale 0.4->1.0 + alpha, the bouncy
            // spring with the 25 ms per-item stagger (the spec's constants)
            col.scaleX = 0.4f
            col.scaleY = 0.4f
            col.alpha = 0f
            fans.add(col)
            col.postDelayed({
                com.bolt.browser.util.VoltSprings.animate(
                        0f, 1f,
                        com.bolt.browser.util.VoltSprings.DAMP_BOUNCY,
                        com.bolt.browser.util.VoltSprings.STIFF_BOUNCY,
                        { p ->
                            try {
                                val pos = com.bolt.browser.util.VoltSprings.polar(
                                        index, actions.size, RADIUS_PX, p)
                                col.translationX = pos[0]
                                col.translationY = -pos[1]
                                col.scaleX = 0.4f + 0.6f * p
                                col.scaleY = 0.4f + 0.6f * p
                                col.alpha = p.coerceIn(0f, 1f)
                            } catch (ignored: Throwable) {}
                        }, null)
            }, index * com.bolt.browser.util.VoltSprings.STAGGER_MS)

            col.setOnClickListener {
                com.bolt.browser.util.Ui.tap(it)
                onAction.run(node.id)
                dismissWithFade()
            }
        }

        val root = activity.window.decorView as ViewGroup
        root.addView(overlay, FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
    }

    private fun dark(): Boolean =
        com.bolt.browser.util.Prefs.get(activity).isDark()

    private fun dismissWithFade() {
        try {
            fans.forEach { it.animate().alpha(0f).setDuration(120L).start() }
            overlay.animate().alpha(0f).setDuration(140L).withEndAction {
                try { dismiss(activity) } catch (ignored: Throwable) {}
            }.start()
        } catch (ignored: Throwable) {
            dismiss(activity)
        }
    }
}
