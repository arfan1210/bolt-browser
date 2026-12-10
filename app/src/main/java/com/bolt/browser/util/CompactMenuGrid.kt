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
    fun build(c: Context, actions: List<Action>, columns: Int = 6,
            hostPadDp: Int = 18): LinearLayout {
        val root = LinearLayout(c)
        root.orientation = LinearLayout.VERTICAL
        // v1.4.37-beta16 (P2) — THE CENTERED FIELD: the canonical side
        // (the same square the quick settings matrix renders) MEASURED
        // against the host's real content width first — the side shrinks
        // (never the fit) when cols x side would overflow — the gap
        // CAPPED at 20dp (the 4×4 law's wider spread belongs to the
        // matrix; a fixed-cell grid reads calmer centered), every row
        // centered, and plain non-negative insets: no negative padding,
        // no negative margins, no off-screen tiles ever (the no-cutoff
        // safeguard).
        val cols = Ui.gridCols(c).coerceAtMost(columns)
        val hostContent = c.resources.displayMetrics.widthPixels - 2 * Fx.dp(c, hostPadDp)
        // the measure-first law: the largest square n columns fit inside
        // the host (never more than the canonical side)
        val fitSide = Math.min(Ui.gridSide(c), hostContent / cols - Fx.dp(c, 4))
        val side = Math.max(Fx.dp(c, 40), fitSide)
        // the gap budget: the leftover after cols x side, one gap per
        // cell — capped at 20dp, floored at 0 (a floor-hit host keeps the
        // tiles touching rather than pushing anything off-screen)
        val gap = Math.max(0, Math.min(Ui.gridGap(c), Math.min(Fx.dp(c, 20),
                (hostContent - cols * side) / cols)))
        // v1.4.37-beta15 (P2) — the tighter vertical rhythm: the row
        // pitch rides the quarter-tighter gapV (the horizontal even
        // spread keeps the full computed gap)
        val gapV = Ui.gridGapV(c)
        val pad = Ui.gridPad(c) - gap / 2
        root.setPadding(Math.max(0, pad), Fx.dp(c, 6), Math.max(0, pad), Fx.dp(c, 6))
        val rows = actions.chunked(cols)
        var itemIndex = 0
        for (rowItems in rows) {
            val row = LinearLayout(c)
            row.orientation = LinearLayout.HORIZONTAL
            row.gravity = Gravity.CENTER_HORIZONTAL
            for (act in rowItems) {
                val cell = buildCell(c, act, itemIndex++)
                // THE CANONICAL TILE: the exact side x side square, the
                // half-gap margins — one dimension everywhere (the beta13
                // wrap-content corpse stays dead)
                row.addView(cell, LinearLayout.LayoutParams(side, side).apply {
                    setMargins(gap / 2, gapV / 2, gap / 2, gapV / 2)
                })
            }
            // pad the incomplete last row so every tile stays uniform width
            repeat(cols - rowItems.size) {
                row.addView(View(c), LinearLayout.LayoutParams(side, 1).apply {
                    setMargins(gap / 2, gapV / 2, gap / 2, gapV / 2)
                })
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
