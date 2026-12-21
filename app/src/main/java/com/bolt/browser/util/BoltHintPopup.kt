package com.bolt.browser.util

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.HapticFeedbackConstants
import android.view.View
import android.view.ViewGroup
import android.view.View.OnAttachStateChangeListener
import android.view.animation.OvershootInterpolator
import android.widget.LinearLayout
import android.widget.PopupWindow
import android.widget.TextView

/**
 * v1.4.37-beta7 (P3) — THE BOLT HINT POPUP (Electric Zen, the spec §2):
 * the hold-to-explain floating card for every TITLE-ONLY surface row and
 * compact icon tile. Long-press any row/tile → an ANCHORED popup carrying
 * the option's name + exactly what it does, with a haptic tick and a
 * spring pop-in (OvershootInterpolator 1.4f, 180ms).
 *
 * DESIGN NOTES (the blueprint, adapted to the repo's laws):
 *  - the card: ZenTokens.elevated fill, 16dp corners, the 1dp accent
 *    stroke, 16x12dp padding — one calm floating card (the popup is an
 *    OVERLAY, not an in-surface card, so it carries elevation to separate
 *    from the page beneath; the 0dp law governs surfaces, not overlays);
 *  - NON-FOCUSABLE by design (the sheet under it keeps its focus — a
 *    focusable popup would steal the sheet's touch stream; outside-touch
 *    dismisses);
 *  - auto-dismisses when its anchor leaves the window (rows inside
 *    recycling sheets must never leak a dangling popup);
 *  - positions ABOVE the anchor when there is room, else below; clamped
 *    to the screen with a 12dp margin.
 *
 * MenuCards.explain stays the TOAST explainer for rows that already show
 * their description inline (deep settings, sheet action rows); THIS popup
 * is for the surfaces that went title-only (the surface settings hub +
 * the compact grid tiles).
 */
object BoltHintPopup {

    private var activePopup: PopupWindow? = null

    /** attach the hold-to-explain to [anchor] (replaces any prior
     *  long-press listener — the surfaces that use this own their rows). */
    @JvmStatic
    fun attach(anchor: View, title: String, description: String) {
        try {
            anchor.setOnLongClickListener { v ->
                try {
                    v.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
                } catch (_: Throwable) { }
                show(v, title, description)
                true
            }
        } catch (_: Throwable) { }
    }

    @JvmStatic
    fun show(anchor: View, title: String, description: String) {
        try {
            dismiss()
            val c: Context = anchor.context
            val card = LinearLayout(c).apply {
                orientation = LinearLayout.VERTICAL
                val padH = Fx.dp(c, 16)
                val padV = Fx.dp(c, 12)
                setPadding(padH, padV, padH, padV)
                background = GradientDrawable().apply {
                    setColor(ZenTokens.elevated(c))
                    cornerRadius = Fx.dp(c, 16).toFloat()
                    // v1.4.37-beta17 (P6) — THE RIM LAW: the hairline, like
                    // every other zen rim (was the only accent-stroked
                    // surface in the app); the elevation stays — a floating
                    // popup NEEDS to read above its page
                    setStroke(Math.max(1, Fx.dp(c, 1)), ZenTokens.hairline(c))
                }
                elevation = Fx.dp(c, 10).toFloat()
            }

            val tvTitle = TextView(c).apply {
                text = title
                textSize = 14f
                typeface = Ui.medium()
                setIncludeFontPadding(false)
                setTextColor(ZenTokens.accent(c))
            }
            val tvDesc = TextView(c).apply {
                text = description
                textSize = 13f
                setIncludeFontPadding(false)
                setLineSpacing(Fx.dp(c, 2).toFloat(), 1.0f)
                setTextColor(ZenTokens.textPrimary(c))
                setPadding(0, Fx.dp(c, 4), 0, 0)
            }
            card.addView(tvTitle)
            card.addView(tvDesc)

            val maxW = (c.resources.displayMetrics.widthPixels * 0.78f).toInt()
            card.measure(
                    View.MeasureSpec.makeMeasureSpec(maxW, View.MeasureSpec.AT_MOST),
                    View.MeasureSpec.makeMeasureSpec(0, View.MeasureSpec.UNSPECIFIED))

            val popup = PopupWindow(card, card.measuredWidth,
                    ViewGroup.LayoutParams.WRAP_CONTENT, false).apply {
                setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
                isOutsideTouchable = true
                isTouchable = false
                isClippingEnabled = false
            }

            val loc = IntArray(2)
            anchor.getLocationInWindow(loc)
            val x = (loc[0] + anchor.width / 2 - card.measuredWidth / 2)
                    .coerceIn(Fx.dp(c, 12),
                            c.resources.displayMetrics.widthPixels - card.measuredWidth - Fx.dp(c, 12))
            val showAbove = loc[1] > card.measuredHeight + Fx.dp(c, 48)
            val y = if (showAbove) loc[1] - card.measuredHeight - Fx.dp(c, 8)
            else loc[1] + anchor.height + Fx.dp(c, 8)

            popup.showAtLocation(anchor, Gravity.NO_GRAVITY, x, y)
            activePopup = popup

            // v1.4.37-beta8 (P5) — THE LISTENER-LEAK FIX: every show()
            // used to register ANOTHER OnAttachStateChangeListener on the
            // anchor and never removed it (an anchor shown N hints carried
            // N dead listeners forever). The listener now un-registers
            // itself both when the popup dismisses AND when the anchor
            // detaches — the popup dies with its anchor (recycled rows,
            // dismissed sheets) and the anchor's listener list stays clean.
            val detachListener = object : OnAttachStateChangeListener {
                override fun onViewAttachedToWindow(v: View) { }
                override fun onViewDetachedFromWindow(v: View) {
                    try { anchor.removeOnAttachStateChangeListener(this) } catch (_: Throwable) { }
                    try { if (popup.isShowing) popup.dismiss() } catch (_: Throwable) { }
                }
            }
            anchor.addOnAttachStateChangeListener(detachListener)
            popup.setOnDismissListener {
                try { anchor.removeOnAttachStateChangeListener(detachListener) } catch (_: Throwable) { }
            }

            // the spring pop-in — v1.4.37-beta8 (P3): a 280ms base scaled
            // by the Motion tier; the Off tier shows the card at rest
            // immediately (a hint never waits on motion)
            val popMs = Motion.ms(c, 280L)
            if (popMs <= 0L) {
                card.scaleX = 1f
                card.scaleY = 1f
                card.alpha = 1f
            } else {
                card.scaleX = 0.86f
                card.scaleY = 0.86f
                card.alpha = 0f
                card.animate()
                        .scaleX(1f).scaleY(1f).alpha(1f)
                        .setDuration(popMs)
                        .setInterpolator(OvershootInterpolator(1.4f))
                        .start()
            }
        } catch (_: Throwable) { }
    }

    @JvmStatic
    fun dismiss() {
        try { activePopup?.dismiss() } catch (_: Throwable) { }
        activePopup = null
    }
}
