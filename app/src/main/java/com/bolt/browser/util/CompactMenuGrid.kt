package com.bolt.browser.util

import android.content.Context
import android.graphics.drawable.GradientDrawable
import android.text.TextUtils
import android.view.Gravity
import android.view.View
import android.view.animation.DecelerateInterpolator
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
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
 *
 * v1.4.37-beta14 (P3) — THE CANONICAL FIELD LAW (the maintainer's ask:
 * "make all the tiles, anywhere in the entire app, the same dimension"):
 * the grid sizes itself from the REAL screen width through the shared
 * geometry helpers (Ui.gridCols / Ui.gridSide / Ui.gridGap) so a 3-dot
 * tile renders at the very same side as a quick settings tile — one
 * dimension everywhere.
 *
 * v1.4.37-beta16 (P2) — THE CENTERED FIELD (the no-cutoff safeguard):
 * the beta14 full-bleed trick (a NEGATIVE inset handing back the host
 * body's padding, with the page padding riding gridPad − gap/2) relied
 * on the computed gap staying under 24dp — the 4×4 law's wider spread
 * (36dp on a 360dp field) would push that math NEGATIVE and off-screen.
 * The grid now keeps the canonical side, CAPS its gap at 20dp, centers
 * each row inside the host's real content width, and pads with plain
 * non-negative insets: no negative margins, no negative padding, no
 * off-screen tiles — the safeguard the field report asked for.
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
    fun build(c: Context, actions: List<Action>, columns: Int = 4,
            hostPadDp: Int = 18): LinearLayout {
        val root = LinearLayout(c)
        root.orientation = LinearLayout.VERTICAL
        if (actions.isEmpty()) return root
        // Two rows and four evenly distributed visible columns; overflow
        // columns remain uniform and are reached with horizontal swipe.
        val visibleColumns = 4
        val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)
        // beta51 — ONE pad only: sheetBody already inset the list by
        // hostPadDp, so a second horizontal pad on root made the matrix
        // wider than the scroller (the 4th column sliced through the
        // icon in the default view). Size against the OUTER inset; draw
        // with zero horizontal pad so matrix width == scroller width.
        val hostContent = maxOf(Fx.dp(c, visibleColumns * 44),
                c.resources.displayMetrics.widthPixels - 2 * Fx.dp(c, hostPadDp))
        val columnWidth = hostContent / visibleColumns
        val horizontalGap = Fx.dp(c, 8)
        val verticalGap = Fx.dp(c, 6)
        val cellHeight = Fx.dp(c, 76)
        root.setPadding(0, Fx.dp(c, 6), 0, Fx.dp(c, 6))
        val scroller = HorizontalScrollView(c)
        scroller.isHorizontalScrollBarEnabled = false
        scroller.isFillViewport = true
        scroller.overScrollMode = View.OVER_SCROLL_NEVER
        scroller.clipToPadding = false
        val matrix = LinearLayout(c)
        matrix.orientation = LinearLayout.HORIZONTAL
        matrix.gravity = Gravity.CENTER_VERTICAL
        var itemIndex = 0
        for (columnIndex in 0 until columnCount) {
            val column = LinearLayout(c)
            column.orientation = LinearLayout.VERTICAL
            column.gravity = Gravity.CENTER_HORIZONTAL
            for (rowIndex in 0 until 2) {
                val actionIndex = columnIndex + rowIndex * columnCount
                val cell = if (actionIndex < actions.size) buildCell(c, actions[actionIndex], itemIndex++) else View(c)
                val cellWidth = (columnWidth - horizontalGap).coerceAtLeast(Fx.dp(c, 40))
                column.addView(cell, LinearLayout.LayoutParams(cellWidth, cellHeight).apply {
                    setMargins(horizontalGap / 2, verticalGap / 2, horizontalGap / 2, verticalGap / 2)
                })
            }
            matrix.addView(column, LinearLayout.LayoutParams(columnWidth, LinearLayout.LayoutParams.WRAP_CONTENT))
        }
        scroller.addView(matrix, FrameLayout.LayoutParams(columnWidth * columnCount, LinearLayout.LayoutParams.WRAP_CONTENT))
        // beta50 — CENTERED FIELD: a matrix narrower than the viewport
        // centers (fillViewport + measured edge padding); a wider one
        // starts at scroll 0 with the first column whole — the cut only
        // ever lands in the inter-column gap, never through a logo.
        scroller.post {
            val over = matrix.width - scroller.width
            if (over <= 0 && matrix.width > 0 && scroller.width > 0) {
                val e = (scroller.width - matrix.width) / 2
                matrix.setPadding(e, 0, e, 0)
            } else if (over > 0) {
                // scrollable overflow: rest at 0 so column 1–4 are whole;
                // the cut lands in the inter-column gap, never a glyph
                scroller.scrollTo(0, 0)
            }
        }
        root.addView(scroller, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT))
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
