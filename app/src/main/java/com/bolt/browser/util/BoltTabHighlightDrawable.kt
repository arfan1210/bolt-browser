package com.bolt.browser.util

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.ColorFilter
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.RadialGradient
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.SweepGradient
import android.graphics.drawable.Drawable
import android.view.animation.LinearInterpolator

/**
 * v1.4.37-beta7 (P5) — THE ARC-PULSE HALO (Electric Zen, the spec §5):
 * the signature ACTIVE-TAB highlight — an animated electric-arc border + a
 * subtle ambient glow that replaces the flat/static accent outline.
 *
 *  1. THE LIVING PERIMETER: a SweepGradient stroke (2dp) whose bright spark
 *     head (warm white-gold #FFE4C4 — electric violet-white #E9D5FF in the
 *     private face) orbits the tab's rounded border on a 3.2s seamless
 *     loop, a dim accent tail fading behind it.
 *  2. THE AMBIENT CORE: a ~15%-opacity radial inner wash of the accent
 *     (the "glow" — depth without hurting text contrast).
 *
 * [paintFill]=true renders the elevated surface fill (the bottom strip's
 * ACTIVE pill background); false is the FOREGROUND mode (the TabsActivity
 * card overlay — glow + arc only, a transparent center so the card's own
 * content reads through; the wip7 card surface + hairline keep painting
 * underneath).
 *
 * LIFECYCLE (the battery law): the animator runs ONLY between [start] and
 * [stop] — callers start on attach/resume and stop on detach/pause so a
 * backgrounded screen animates NOTHING (zero CPU wakeups).
 */
class BoltTabHighlightDrawable(
        context: Context,
        private val cornerRadiusPx: Float = Fx.dp(context, 14).toFloat(),
        private val strokeWidthPx: Float = Fx.dp(context, 2).toFloat(),
        incognito: Boolean = false,
        private val paintFill: Boolean = true
) : Drawable() {

    private val accent = if (incognito) ZenTokens.incognitoAccent(context)
            else ZenTokens.accent(context)
    private val sparkCore = if (incognito) 0xFFE9D5FF.toInt() else 0xFFFFE4C4.toInt()
    private val bgFill = ZenTokens.elevated(context)

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = strokeWidthPx
    }

    private val rect = RectF()
    private val shaderMatrix = Matrix()
    private var sweepShader: SweepGradient? = null
    private var angle = 0f

    private val animator = ValueAnimator.ofFloat(0f, 360f).apply {
        duration = 3200L
        repeatCount = ValueAnimator.INFINITE
        interpolator = LinearInterpolator()
        addUpdateListener {
            angle = it.animatedValue as Float
            invalidateSelf()
        }
    }

    /** the battery law's guard: true only while the orbit animator runs. */
    fun isRunning(): Boolean = animator.isRunning

    fun start() {
        if (!animator.isStarted) animator.start()
    }

    fun stop() {
        if (animator.isRunning) animator.cancel()
    }

    override fun onBoundsChange(bounds: Rect) {
        super.onBoundsChange(bounds)
        val inset = strokeWidthPx / 2f
        rect.set(bounds.left + inset, bounds.top + inset,
                bounds.right - inset, bounds.bottom - inset)
        val cx = rect.centerX()
        val cy = rect.centerY()

        // the orbiting electric arc: a bright spark head + a soft fading tail
        val dimAccent = (accent and 0x00FFFFFF) or 0x33000000
        val clear = accent and 0x00FFFFFF
        sweepShader = SweepGradient(
                cx, cy,
                intArrayOf(clear, dimAccent, accent, sparkCore, accent, clear),
                floatArrayOf(0f, 0.55f, 0.78f, 0.85f, 0.92f, 1f)
        )
        strokePaint.shader = sweepShader

        // the subtle inner ambient wash (~15% accent)
        glowPaint.shader = RadialGradient(
                cx, cy, maxOf(rect.width(), rect.height()) * 0.65f,
                (accent and 0x00FFFFFF) or 0x26000000,
                clear,
                Shader.TileMode.CLAMP
        )
        fillPaint.color = bgFill
    }

    override fun draw(canvas: Canvas) {
        if (rect.isEmpty) return
        if (paintFill) {
            canvas.drawRoundRect(rect, cornerRadiusPx, cornerRadiusPx, fillPaint)
        }
        canvas.drawRoundRect(rect, cornerRadiusPx, cornerRadiusPx, glowPaint)

        sweepShader?.let { shader ->
            shaderMatrix.reset()
            shaderMatrix.setRotate(angle, rect.centerX(), rect.centerY())
            shader.setLocalMatrix(shaderMatrix)
            canvas.drawRoundRect(rect, cornerRadiusPx, cornerRadiusPx, strokePaint)
        }
    }

    override fun setAlpha(alpha: Int) {
        fillPaint.alpha = alpha
        strokePaint.alpha = alpha
        glowPaint.alpha = alpha
    }

    override fun setColorFilter(colorFilter: ColorFilter?) {
        strokePaint.colorFilter = colorFilter
        glowPaint.colorFilter = colorFilter
    }

    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}
