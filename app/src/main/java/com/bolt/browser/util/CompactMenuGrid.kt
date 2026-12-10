package com.bolt.browser.util

import android.content.Context
import android.graphics.drawable.GradientDrawable
import android.text.TextUtils
import android.view.Gravity
import android.view.View
import android.view.animation.DecelerateInterpolator
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView

/**
 * v1.4.37-beta7 (P4) — THE COMPACT MENU GRID (Electric Zen, the spec §3):
 * the zero-scroll 4-column icon grid that replaces the long vertical
 * scrolling list in the top-right overflow sheet. Every tile: a 14dp
 * elevated surface + the 1px hairline, a 24dp centered glyph, an 11.5sp
 * SINGLE-LINE ellipsized one-word label (the fontScale law — a tile can
 * never collide), a 74dp minimumHeight, the shared zen press, a
 * hold-to-explain [BoltHintPopup], and a staggered kinetic entrance
 * (18ms per tile, 200ms decelerate).
 *
 * [active] paints the calm-accent state (13% accent tint fill + the 1dp
 * accent border + accent glyph/label) — reserved for real toggles
 * (the grid's own rows are all momentary actions, so the callers pass
 * false; the capability rides for the future toggle tiles).
 */
object CompactMenuGrid {

    class Action(
            @JvmField val iconRes: Int,
            @JvmField val label: String,
            @JvmField val description: String,
            @JvmField val onClick: Runnable)

    /** Java-friendly builder (BrowserActivity's sheet builds its list in
     *  Java — this keeps the call sites one-liners). */
    @JvmStatic
    fun action(iconRes: Int, label: String, description: String, onClick: Runnable): Action =
            Action(iconRes, label, description, onClick)

    @JvmStatic
    @JvmOverloads
    fun build(c: Context, actions: List<Action>, columns: Int = 4): LinearLayout {
        val root = LinearLayout(c)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(Fx.dp(c, 8), Fx.dp(c, 6), Fx.dp(c, 8), Fx.dp(c, 6))
        val rows = actions.chunked(columns)
        var itemIndex = 0
        for (rowItems in rows) {
            val row = LinearLayout(c)
            row.orientation = LinearLayout.HORIZONTAL
            row.weightSum = columns.toFloat()
            for (act in rowItems) {
                val cell = buildCell(c, act, itemIndex++)
                // v1.4.37-beta13 (P6) — THE CANONICAL TILE SIDE: the cell
                // renders at the SAME side the quick settings matrix
                // derives (Ui.tileSide — one size for the same type of
                // item everywhere; the wrap-content corpse made the 3-dot
                // tiles read taller/narrower than the quick settings tiles)
                row.addView(cell, LinearLayout.LayoutParams(0,
                        Ui.tileSide(c), 1f).apply {
                    val m = Fx.dp(c, 4)
                    setMargins(m, m, m, m)
                })
            }
            // pad the incomplete last row so every tile stays uniform width
            repeat(columns - rowItems.size) {
                row.addView(View(c), LinearLayout.LayoutParams(0, 1, 1f))
            }
            root.addView(row, LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT))
        }
        return root
    }

    private fun buildCell(c: Context, act: Action, index: Int): View {
        // v1.4.37-beta12 (P2) — THE UNIFIED TILE LAW: the compact grid's
        // cell IS the quick settings tile now (Ui.zenTile — the same 16dp
        // corners, 24dp glyph, 11.5sp label, 76dp floor, spring press +
        // hold-to-explain); only the staggered kinetic entrance stays
        // this grid's own.
        val cell = Ui.zenTile(c, act.iconRes, act.label, null, false,
                act.description, act.onClick)

        // the staggered kinetic entrance — v1.4.37-beta8 (P3): the longer
        // perceivable baseline (28ms/tile stagger capped at 280ms, a 320ms
        // glide) scaled by the global Motion tier; the Off tier renders
        // every tile at rest immediately (no entrance animation at all)
        val enterMs = Motion.ms(c, 320L)
        if (enterMs <= 0L) {
            cell.alpha = 1f
            cell.translationY = 0f
        } else {
            cell.alpha = 0f
            cell.translationY = Fx.dp(c, 10).toFloat()
            cell.animate()
                    .alpha(1f)
                    .translationY(0f)
                    .setStartDelay(Motion.ms(c, (index * 28L).coerceAtMost(280L)))
                    .setDuration(enterMs)
                    .setInterpolator(DecelerateInterpolator())
                    .start()
        }

        return cell
    }
}
