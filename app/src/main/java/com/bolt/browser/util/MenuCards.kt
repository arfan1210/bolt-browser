package com.bolt.browser.util

import android.app.Activity
import android.content.Context
import android.view.Gravity
import android.view.View
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView

/**
 * v1.3.39 — HYBRID MENUS (new code → Kotlin).
 *
 * Field request: "long lists are pretty exhausting to look at, make a few
 * of the settings (specially the site settings and top right 3 dot
 * settings) a mixture of horizontally scrolling cards and vertically
 * scrolling lists in the same menu (use this approach anywhere there is a
 * lot of options). Also since cards cannot hold the full title, for every
 * button (except the ones with a long press shortcut) make long pressing
 * them make a popup explaining its function and feature."
 *
 * [cardStrip] renders a row of fixed-width tappable cards (icon container
 * + short label) inside a horizontal scroller — the "quick actions" tier
 * of a hybrid menu. [explain] attaches the long-press explainer popup to
 * ANY view (cards, menu rows, settings cards) — the user asked for it on
 * every button that doesn't already own its long-press.
 */
object MenuCards {

    class Card(
            @JvmField val icon: Int,
            @JvmField val label: String,
            @JvmField val hint: String?,
            @JvmField val onClick: Runnable)

    /**
     * The horizontal card tier. v1.4.37-beta13 (P6) — THE TILE-LAW
     * REWORK (the maintainer's ask: "the tiles inside the top left site
     * settings are completely different. Make sizes, feel, colours,
     * look same for the same type of item"): every card renders through
     * THE ONE TILE RECIPE (Ui.zenTile — the same surface, glyph, label,
     * press and hold-to-explain the quick settings matrix and the 3-dot
     * grids paint) at the canonical Ui.tileSide, so a card in the site
     * sheet reads as the same item as a quick settings tile.
     *
     * v1.4.37-beta14 (P3) — THE ONE-RHYTHM LAW (the visual-audit round:
     * "use a common style, size, shape and shade for all"): the strip's
     * gaps now ride the canonical grid gap too (Ui.gridGap — the same
     * computed pitch the quick settings matrix spreads at), so a strip
     * reads as the same geometry as a grid row.
     *
     * v1.4.37-beta16 (P2) — THE NO-CUTOFF STRIP LAW (the maintainer's
     * field report: "the buttons in site settings get cut of screen
     * now, adjust or keep a safeguard to avoid off screening icons"):
     * the strip MEASURES its host's real content width first and the
     * card side becomes the LARGEST square that fits (Ui.stripSide,
     * capped at the canonical side, floored at 44dp); the leftover
     * centers the row. A five-card strip on a 360dp field renders five
     * 57dp cards INSIDE the width — the half-off last card is dead on
     * every width; a strip that still cannot fit at the floor keeps
     * scrolling (the deep home's five destinations fit everywhere now).
     */
    @JvmStatic
    @JvmOverloads
    fun cardStrip(c: Context, cards: List<Card>, hostPadDp: Int = 18): View {
        val hs = HorizontalScrollView(c)
        hs.setHorizontalScrollBarEnabled(false)
        // beta50 — CENTERED FIELD: never slice a logo at the rest edge;
        // leftover padding centers a fitting row, and the side is re-fit
        // against the gap we ACTUALLY use (stripSide used to assume a 4dp
        // gap while the row rendered at up to 8dp → a fitting five-card
        // strip still overflowed and cut the end tile mid-icon).
        hs.clipToPadding = false
        hs.overScrollMode = View.OVER_SCROLL_NEVER
        val strip = LinearLayout(c)
        strip.orientation = LinearLayout.HORIZONTAL
        val gap = Math.min(Ui.gridGap(c), Fx.dp(c, 8))
        val gapDp = Math.max(4, Math.round(gap / c.resources.displayMetrics.density))
        var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)
        val avail = c.resources.displayMetrics.widthPixels - Fx.dp(c, hostPadDp) * 2
        val minSide = Fx.dp(c, 40)
        val fit = if (cards.isEmpty()) side
        else (avail - (cards.size - 1) * gap) / cards.size
        if (fit >= minSide) side = Math.min(side, fit)
        val content = if (cards.isEmpty()) 0
        else cards.size * side + (cards.size - 1) * gap
        val edge = Math.max(0, (avail - content) / 2)
        strip.setPadding(edge, Fx.dp(c, 2), edge, Fx.dp(c, 2))
        for (card in cards) {
            val cv = cardView(c, card, side)
            val lp = cv.layoutParams as? LinearLayout.LayoutParams
                    ?: LinearLayout.LayoutParams(-2, -2)
            lp.marginStart = gap / 2
            lp.marginEnd = gap / 2
            cv.layoutParams = lp
            strip.addView(cv)
        }
        // beta51 — default view never slices a logo: re-measure, shrink
        // side until the whole row fits, then center; only if even the
        // floor overflows do we rest at scroll 0 with whole leading cards.
        hs.post {
            val w = hs.width - hs.paddingLeft - hs.paddingRight
            if (w <= 0 || cards.isEmpty()) return@post
            val n = cards.size
            var sideNow = side
            val fitSide = (w - (n - 1) * gap) / n
            if (fitSide >= minSide && fitSide < sideNow) {
                sideNow = fitSide
                for (i in 0 until strip.childCount) {
                    val child = strip.getChildAt(i)
                    val clp = child.layoutParams as? LinearLayout.LayoutParams
                            ?: continue
                    clp.width = sideNow
                    clp.height = sideNow
                    child.layoutParams = clp
                }
            }
            val contentNow = n * sideNow + (n - 1) * gap
            if (contentNow <= w) {
                val e = (w - contentNow) / 2
                strip.setPadding(e, strip.paddingTop, e, strip.paddingBottom)
                hs.scrollTo(0, 0)
            } else {
                strip.setPadding(0, strip.paddingTop, 0, strip.paddingBottom)
                hs.scrollTo(0, 0)
            }
        }
        hs.addView(strip)
        return hs
    }

    private fun cardView(c: Context, card: Card, side: Int): View {
        // ONE recipe with every other tile in the app (the beta13
        // tile-law round); the hold-to-explain rides zenTile's own hint
        // (the BoltHintPopup — the calm explainer), the press rides the
        // shared spring
        val v = Ui.zenTile(c, card.icon, card.label, null, false,
                card.hint ?: card.label, Runnable { card.onClick.run() })
        // the caller's fitted side (the no-cutoff law — the canonical
        // side the quick settings matrix and the 3-dot grids size by,
        // shrunk only when the host width demands it)
        v.layoutParams = LinearLayout.LayoutParams(side, side)
        return v
    }

    /** v1.4.37-beta8 (P3): the press scales read Motion (base 110ms down /
     *  160ms up — the longer, clearly-felt baseline); the Off tier skips
     *  the scale animation entirely (the press lands as a plain tap). */
    private fun pressScale(v: View) {
        try {
            v.setOnTouchListener(object : View.OnTouchListener {
                var down = false
                override fun onTouch(x: View, e: android.view.MotionEvent): Boolean {
                    when (e.actionMasked) {
                        android.view.MotionEvent.ACTION_DOWN -> {
                            down = true
                            val m = Motion.ms(x.context, 110L)
                            if (m <= 0L) return false
                            x.animate().scaleX(0.93f).scaleY(0.93f).setDuration(m).start()
                        }
                        android.view.MotionEvent.ACTION_UP, android.view.MotionEvent.ACTION_CANCEL -> {
                            if (down) {
                                down = false
                                val m = Motion.ms(x.context, 160L)
                                if (m <= 0L) { x.animate().cancel(); return false }
                                x.animate().scaleX(1f).scaleY(1f).setDuration(m).start()
                            }
                        }
                    }
                    return false
                }
            })
        } catch (t: Throwable) { }
    }

    /**
     * v1.4.37-beta6 (WIP 7 P2) — THE ZEN QUICK-TOGGLE GRID (the quick
     * sheet's top row): a 4-column equal-width grid of calm quick toggles
     * for the overflow sheet — Ad Shield / Reader / Desktop / Night — each
     * a 14dp ELEVATED pill (ZenTokens.elevated + the 1px hairline) with a
     * 0.95f press scale; long-press = the NON-MODAL toast hint (the old
     * AlertDialog explainer retired — calm surfaces never spawn popups).
     * [active] paints the calm accent glyph; inactive paints the dim one.
     *
     * v1.4.37-beta7 (P1) — THE FONTSCALE LAW (the field audit): the label
     * is MATCH-WIDTH inside its weighted pill (never wrap-width — a wrap
     * label at fontScale > 1.0 grows past the pill and collides with the
     * neighbours), the pill carries a 62dp minimumHeight so a scaled
     * label can never clip the icon above it, and every label sets
     * includeFontPadding=false (the tall font-band padding was the other
     * half of the vertical collision).
     */
    class Toggle(
            @JvmField val icon: Int,
            @JvmField val label: String,
            @JvmField val hint: String,
            @JvmField val active: Boolean,
            @JvmField val onClick: Runnable)

    @JvmStatic
    fun zenToggleGrid(c: Context, toggles: List<Toggle>): View {
        val grid = LinearLayout(c)
        grid.orientation = LinearLayout.HORIZONTAL
        val gap = Fx.dp(c, 6)
        for (t in toggles) {
            val pill = LinearLayout(c)
            pill.orientation = LinearLayout.VERTICAL
            pill.gravity = Gravity.CENTER_HORIZONTAL
            pill.setPadding(Fx.dp(c, 4), Fx.dp(c, 10), Fx.dp(c, 4), Fx.dp(c, 9))
            pill.minimumHeight = Fx.dp(c, 62)   // the fontScale law
            pill.background = ZenTokens.pillBg(c)   // elevated + hairline (14dp corners)
            (pill.background as? android.graphics.drawable.GradientDrawable)
                    ?.setCornerRadius(Fx.dp(c, 14).toFloat())

            val ic = ImageView(c)
            ic.setImageResource(t.icon)
            ic.setColorFilter(if (t.active) Fx.accent(c) else Fx.dim(c))
            pill.addView(ic, LinearLayout.LayoutParams(
                    Fx.dp(c, 22), Fx.dp(c, 22)))

            val label = TextView(c)
            label.text = t.label
            label.setTextSize(11f)
            label.typeface = Ui.medium()
            label.includeFontPadding = false
            label.setTextColor(if (t.active) Fx.accentText(c) else Fx.dim(c))
            label.maxLines = 1
            label.ellipsize = android.text.TextUtils.TruncateAt.END
            label.gravity = Gravity.CENTER
            // MATCH-WIDTH: the pill is the width law (a wrap label grows
            // past its weighted column at fontScale 1.3 and overlaps the
            // neighbouring pill — the ellipsize owns the tail instead)
            val llp = LinearLayout.LayoutParams(-1, -2)
            llp.topMargin = Fx.dp(c, 6)
            pill.addView(label, llp)

            pill.setOnClickListener {
                Ui.tap(it)
                t.onClick.run()
            }
            // the NON-MODAL hint (the calm law: a toast, never a popup)
            pill.setOnLongClickListener {
                Ui.tap(it)
                Fx.toast(c, t.hint)
                true
            }
            zenPressScale(pill)
            val lp = LinearLayout.LayoutParams(0, -2, 1f)
            lp.marginStart = gap / 2
            lp.marginEnd = gap / 2
            grid.addView(pill, lp)
        }
        return grid
    }

    /** THE SPRING PRESS (the spec §6, v1.4.37-beta7 P6 — the physics
     *  upgrade of the wip7 zen press): 0.92f scale on ACTION_DOWN, a
     *  spring-overshoot release back to 1.0f
     *  (OvershootInterpolator 1.35f) — the snappy tactile feel on every
     *  menu surface: toggle pills, card strips, the compact grid tiles.
     *  v1.4.37-beta8 (P3): the Motion tier scales it (110ms down / 160ms
     *  up base; the Off tier skips the scale entirely). */
    @JvmStatic
    fun press(v: View) {
        try {
            v.setOnTouchListener(object : View.OnTouchListener {
                var down = false
                override fun onTouch(x: View, e: android.view.MotionEvent): Boolean {
                    when (e.actionMasked) {
                        android.view.MotionEvent.ACTION_DOWN -> {
                            down = true
                            // v1.4.37-beta8 (P3): the Motion tier owns the
                            // spring press (base 110ms down / 160ms up —
                            // longer + perceivable; Off skips the scale)
                            val mDown = Motion.ms(x.context, 110L)
                            if (mDown <= 0L) return false
                            x.animate().cancel()
                            x.animate().scaleX(0.92f).scaleY(0.92f).setDuration(mDown).start()
                        }
                        android.view.MotionEvent.ACTION_UP, android.view.MotionEvent.ACTION_CANCEL -> {
                            if (down) {
                                down = false
                                val mUp = Motion.ms(x.context, 160L)
                                if (mUp <= 0L) { x.animate().cancel(); return false }
                                x.animate().cancel()
                                x.animate().scaleX(1f).scaleY(1f).setDuration(mUp)
                                        .setInterpolator(android.view.animation
                                                .OvershootInterpolator(1.35f)).start()
                            }
                        }
                    }
                    return false
                }
            })
        } catch (t: Throwable) { }
    }

    /** the zen press — internal alias (the wip7 name stays). */
    private fun zenPressScale(v: View) = press(v)

    /**
     * The explainer: long-press [v] → a NON-MODAL TOAST carrying the
     * button's title + what it does. v1.4.37-beta6 wip7: the old
     * androidx AlertDialog popup retired (the calm law — explainers never
     * spawn modal dialogs anymore; a quiet toast respects the page).
     */
    @JvmStatic
    fun explain(v: View, c: Context, title: String, text: String) {
        try {
            v.setOnLongClickListener {
                Ui.tap(it)
                Fx.toast(c, title + " — " + text)
                true
            }
        } catch (t: Throwable) { }
    }

    /** Java-friendly overload for BrowserActivity's sheet rows. */
    @JvmStatic
    fun explainRow(v: View, c: Context, title: String, text: String) = explain(v, c, title, text)

    /** shortcut: build a [Card]. */
    @JvmStatic
    fun card(icon: Int, label: String, hint: String, onClick: Runnable): Card =
            Card(icon, label, hint, onClick)
}
