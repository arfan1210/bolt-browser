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
     * The horizontal card tier. Cards: ~80dp wide with a REAL 6dp gap
     * between them (v1.3.40 de-congestion: cards used to touch edge to
     * edge, which read as one crowded band), icon container + a 12sp
     * single-line label (uniform — the field report's "keep all the
     * shortcuts uniform" instinct, applied to menus), card background per
     * skin, ripple, haptics. Long-press = the explainer popup.
     */
    @JvmStatic
    fun cardStrip(c: Context, cards: List<Card>): View {
        val hs = HorizontalScrollView(c)
        hs.setHorizontalScrollBarEnabled(false)
        val strip = LinearLayout(c)
        strip.orientation = LinearLayout.HORIZONTAL
        val pad = Fx.dp(c, 6)
        strip.setPadding(pad, Fx.dp(c, 2), pad, Fx.dp(c, 2))
        for (card in cards) {
            val cv = cardView(c, card)
            val lp = cv.layoutParams as? LinearLayout.LayoutParams ?: LinearLayout.LayoutParams(-2, -2)
            lp.marginStart = Fx.dp(c, 3)
            lp.marginEnd = Fx.dp(c, 3)
            cv.layoutParams = lp
            strip.addView(cv)
        }
        hs.addView(strip)
        return hs
    }

    private fun cardView(c: Context, card: Card): View {
        val v = LinearLayout(c)
        v.orientation = LinearLayout.VERTICAL
        v.gravity = Gravity.CENTER_HORIZONTAL
        val padH = Fx.dp(c, 10)
        val padV = Fx.dp(c, 12)
        v.setPadding(padH, padV, padH, Fx.dp(c, 10))
        v.setBackgroundResource(com.bolt.browser.R.drawable.bg_card)

        val icon = ImageView(c)
        icon.setImageResource(card.icon)
        icon.layoutParams = android.widget.FrameLayout.LayoutParams(-1, -1)
        Ui.iconify(icon, true)
        val fl = android.widget.FrameLayout(c)
        val side = Fx.dp(c, 40)
        fl.layoutParams = LinearLayout.LayoutParams(side, side)
        fl.addView(icon)
        v.addView(fl)

        val label = TextView(c)
        label.text = card.label
        label.setTextSize(12f)
        label.typeface = Ui.medium()
        label.includeFontPadding = false   // the fontScale law
        label.setTextColor(Fx.txt(c))
        label.maxLines = 1
        label.ellipsize = android.text.TextUtils.TruncateAt.END
        label.gravity = Gravity.CENTER
        // v1.3.40: 64→76dp label width — the bump to 12sp labels made the
        // old width clip; wider labels also chip away at the "cards cannot
        // hold the full title" complaint.
        // v1.4.37-beta7 (P1): the width stays the card's width law (the
        // scaled-font band can never widen past it — END-ellipsize owns the
        // tail) and the card carries a 92dp minimumHeight so the vertical
        // stack never clips under fontScale.
        val llp = LinearLayout.LayoutParams(Fx.dp(c, 76), -2)
        llp.topMargin = Fx.dp(c, 7)
        v.minimumHeight = Fx.dp(c, 92)
        v.addView(label, llp)

        v.setOnClickListener {
            Ui.tap(it)
            card.onClick.run()
        }
        explain(v, c, card.label, card.hint ?: card.label)
        // press feedback
        pressScale(v)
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
