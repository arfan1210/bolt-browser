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
 *     head (the live accent blended toward white — the theme's own lit
 *     color, violet-lit in the private face) orbits the tab's rounded
 *     border on a 3.2s seamless loop, a dim accent tail fading behind it.
 *  2. THE AMBIENT CORE: a ~15%-opacity radial inner wash of the accent
 *     (the "glow" — depth without hurting text contrast).
 *
 * [paintFill]=true renders the elevated surface fill (a pill's ACTIVE
 * background); false is the FOREGROUND mode (the TabsActivity card overlay
 * — glow + arc only, a transparent center so the card's own content reads
 * through; the wip7 card surface + hairline keep painting underneath).
 *
 * v1.4.37-beta8 (P3) — THE SPEED TIERS: the orbit's loop reads the global
 * Animation-speed pref (Motion) — Fast 2000ms, Normal 3200ms (the
 * baseline), Slow 5000ms; the OFF tier never starts the ValueAnimator at
 * all and renders a CLEAN STATIC ARC instead (the 2dp accent stroke + the
 * ambient inner glow — the identity holds, zero CPU).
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

    /** the Off tier's flag: no animator, the static arc paints instead. */
    private val motionOff = !Motion.enabled(context)
    private val accent = if (incognito) ZenTokens.incognitoAccent(context)
            else ZenTokens.accent(context)
    /** v1.4.37-beta10 (P3) — THE THEME-ACCORDANCE LAW: the spark head is
     *  DERIVED from the same live accent the stroke reads (blended ~62%
     *  toward white — the accent's own "lit" color) instead of the
     *  hardcoded white-gold; on every skin the orbit now reads as that
     *  theme's electricity (the violet keeps its white-lit core in the
     *  private face, ~the old #E9D5FF by construction). */
    private val sparkCore = androidx.core.graphics.ColorUtils
            .blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)
    private val bgFill = ZenTokens.elevated(context)

    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    /** the Off tier's static accent stroke (no shader, no animator). */
    private val staticStrokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = strokeWidthPx
        color = if (incognito) ZenTokens.incognitoAccent(context)
        else ZenTokens.accent(context)
    }
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = strokeWidthPx
    }

    private val rect = RectF()
    private val shaderMatrix = Matrix()
    private var sweepShader: SweepGradient? = null
    private var angle = 0f

    private val loopMs = when (Motion.speed(context)) {
        Motion.FAST -> 2000L
        Motion.SLOW -> 5000L
        else -> 3200L      // the Normal baseline (3.2s seamless orbit)
    }

    private val animator = ValueAnimator.ofFloat(0f, 360f).apply {
        duration = loopMs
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
        // the Off tier never animates — the static arc renders instead
        if (motionOff) return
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

        if (motionOff) {
            // the Off tier's STATIC ARC: a clean 2dp accent stroke (the
            // identity without the orbit) + the ambient glow above
            canvas.drawRoundRect(rect, cornerRadiusPx, cornerRadiusPx, staticStrokePaint)
            return
        }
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
        staticStrokePaint.alpha = alpha
    }

    override fun setColorFilter(colorFilter: ColorFilter?) {
        strokePaint.colorFilter = colorFilter
        glowPaint.colorFilter = colorFilter
        staticStrokePaint.colorFilter = colorFilter
    }

    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
}
