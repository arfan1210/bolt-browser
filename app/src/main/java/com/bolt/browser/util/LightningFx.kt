package com.bolt.browser.util

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.SoundPool
import android.os.Handler
import android.os.Looper
import android.view.View
import android.view.ViewTreeObserver
import android.view.ViewGroup
import android.view.animation.AccelerateDecelerateInterpolator
import android.view.animation.DecelerateInterpolator
import java.io.File
import java.io.FileOutputStream
import java.util.Random
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.sin

/**
 * Native host for the five AI Studio LightningFxOverlay variants.
 *
 * v1.4.37-beta63 — THE NATIVE PORT LAW: the WebView + React host never
 * painted on device (`fx start ok` then `fx paint "none"` forever — the
 * overlay WebView does not produce frames, so neither RAF nor React's
 * effect ever ran). The wip/v1437 LightningOverlayView proved that a
 * plain [View] + [ValueAnimator] + Canvas DOES paint on this hardware.
 *
 * Each icon theme is cloned from the AI Studio React scenes (SVG paths,
 * palette, pacing from lightning-fx.css keyframes) and drawn natively.
 * LightningFx.play drives STARTUP, NEW_TAB, TYPED_SEARCH and SHUTDOWN; lifecycle
 * hooks and sound policy. The selected appIcon is read at playback so the
 * matching themed strike follows every launcher/logo selection.
 */
object LightningFx {

    enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN }

    /** once per process per icon — warm resumes skip the same theme; an icon
     *  change clears this so the next open strikes with the NEW theme. */
    private var playedStartupIcon = -1

    /** called when appIcon pref changes (Prefs.setAppIcon) — allow STARTUP again. */
    @JvmStatic
    fun onAppIconChanged() {
        playedStartupIcon = -1
    }

    /** AI Studio DURATION_MS per icon (0..4). */
    private val durations = longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)

    @JvmStatic
    fun enabled(c: Context): Boolean {
        if (!Prefs.get(c).b("lightningFx", true)) return false
        if (!Motion.enabled(c)) return false
        return try {
            ValueAnimator.areAnimatorsEnabled()
        } catch (t: Throwable) { true }
    }

    @JvmStatic
    @JvmOverloads
    fun play(activity: Activity, mode: Mode, incognito: Boolean = false, onEnd: Runnable? = null) {
        try {
            if (!enabled(activity)) {
                try {
                    Diag.log(activity, "fx skip mode=$mode (disabled)")
                } catch (_: Throwable) {}
                // do NOT mark STARTUP played — a disabled first attempt must not
                // burn the once-per-open strike for the rest of the process
                onEnd?.run()
                return
            }
            val decor = activity.window?.decorView as? ViewGroup ?: run {
                onEnd?.run()
                return
            }
            // STARTUP rides the DECOR (above every content/chrome child that
            // fl_root could re-front mid-launch); NEW_TAB/TYPED/SHUTDOWN keep
            // fl_root so page chrome stays under the strike.
            val parent: ViewGroup = if (mode == Mode.STARTUP) decor else try {
                activity.findViewById<ViewGroup>(com.bolt.browser.R.id.fl_root) ?: decor
            } catch (_: Throwable) { decor }
            val iconId = try { Prefs.get(activity).appIcon().coerceIn(0, 4) } catch (_: Throwable) { 0 }
            if (mode == Mode.STARTUP) {
                if (playedStartupIcon == iconId) { onEnd?.run(); return }
            }
            try {
                Diag.log(activity,
                    "fx play mode=$mode icon=$iconId parent=${if (parent === decor) "decor" else "fl_root"} native=1")
            } catch (_: Throwable) {}
            val overlay = ThemedFxView(activity, iconId, mode, incognito)
            overlay.isClickable = false
            overlay.isFocusable = false
            overlay.isFocusableInTouchMode = false
            overlay.importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
            overlay.setOnTouchListener { _, _ -> false }
            // Keep the strike above anything the launcher/restore paints later.
            try {
                overlay.elevation = 10000f
                overlay.translationZ = 10000f
            } catch (_: Throwable) {}
            parent.addView(overlay, ViewGroup.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
            try { parent.bringChildToFront(overlay) } catch (_: Throwable) {}
            Sfx.play(activity, mode)
            val dur = durations[iconId]
            try {
                Diag.log(activity, "fx start ok icon=$iconId ms=$dur native=1")
            } catch (_: Throwable) {}
            // Start only once the overlay has a real size — a 0×0 first
            // frame makes onDraw bail and the whole strike invisible.
            overlay.startWhenLaidOut(dur) {
                try { parent.removeView(overlay) } catch (_: Throwable) {}
                // only burn the once-per-open strike if the run actually had size
                if (mode == Mode.STARTUP && overlay.startedWithSize) {
                    playedStartupIcon = iconId
                }
                try {
                    Diag.log(activity,
                        "fx finish started=${overlay.startedWithSize} icon=$iconId native=1")
                } catch (_: Throwable) {}
                onEnd?.run()
            }
        } catch (t: Throwable) {
            onEnd?.run()
        }
    }

    // ============================================================ the overlay

    /**
     * Clones the five AI Studio scenes with Canvas + ValueAnimator.
     * Progress is 0..1 over the icon's duration; each theme maps that to
     * the same beats as the CSS keyframes.
     */
    private class ThemedFxView(
            context: Context,
            private val iconId: Int,
            private val mode: Mode,
            incognito: Boolean
    ) : View(context) {

        private var progress = 0f
        private var animator: ValueAnimator? = null
        private val main = Handler(Looper.getMainLooper())

        private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }
        private val matrix = Matrix()

        // THE APP THUNDER LOGO (AI Studio center glyph / launcher mark).
        // Used by center FX AND as the frost ice strike (user: use the app icon logo).
        private val centerBolt = Path().apply {
            // viewBox 64: M22 7H47L36.5 26.5H50L21.5 57L27.5 33H14.5Z
            moveTo(22f, 7f); lineTo(47f, 7f); lineTo(36.5f, 26.5f)
            lineTo(50f, 26.5f); lineTo(21.5f, 57f); lineTo(27.5f, 33f)
            lineTo(14.5f, 33f); close()
        }

        // Neon prism bolt (viewBox 700x660)
        private val neonBolt = Path().apply {
            moveTo(398f, 54f); lineTo(572f, 54f); lineTo(432f, 272f)
            lineTo(620f, 272f); lineTo(208f, 520f); lineTo(308f, 320f)
            lineTo(168f, 320f); close()
        }

        // Sparks for center theme
        private val sparks = Array(12) { FloatArray(4) } // angle, distFrac, len, delay01

        // AI Studio Vh() snowflake table: xFrac, yFrac, sizeFrac(of short),
        // driftXFrac, fallYFrac, spinDeg, delay01, opacity
        private val snowVh = arrayOf(
            floatArrayOf(.06f, .08f, 28f, .024f, .22f, 120f, .00f, .90f),
            floatArrayOf(.16f, .02f, 20f, -.018f, .26f, -135f, .09f, .80f),
            floatArrayOf(.26f, .12f, 34f, .030f, .24f, 95f, .04f, .92f),
            floatArrayOf(.36f, .04f, 18f, -.020f, .27f, -165f, .14f, .78f),
            floatArrayOf(.46f, .10f, 26f, .016f, .23f, 130f, .06f, .86f),
            floatArrayOf(.58f, .06f, 36f, -.028f, .255f, -110f, .02f, .92f),
            floatArrayOf(.68f, .14f, 22f, .022f, .22f, 150f, .11f, .82f),
            floatArrayOf(.78f, .04f, 30f, -.026f, .25f, -125f, .07f, .88f),
            floatArrayOf(.89f, .12f, 26f, -.018f, .215f, 145f, .05f, .86f),
            floatArrayOf(.12f, .36f, 24f, .026f, .19f, -125f, .12f, .78f),
            floatArrayOf(.31f, .42f, 20f, -.016f, .185f, 135f, .16f, .74f),
            floatArrayOf(.64f, .38f, 24f, .020f, .195f, -140f, .10f, .78f),
            floatArrayOf(.83f, .40f, 22f, -.024f, .18f, 125f, .13f, .80f),
            floatArrayOf(.49f, .30f, 16f, .014f, .21f, 160f, .18f, .72f)
        )

        private val accent = try {
            if (incognito) ZenTokens.incognitoAccent(context) else ZenTokens.accent(context)
        } catch (_: Throwable) { 0xFF3E8BFF.toInt() }

        init {
            seed()
        }

        private fun seed() {
            val rnd = Random(42L + iconId)
            for (s in sparks) {
                s[0] = rnd.nextFloat() * 360f
                s[1] = 0.25f + rnd.nextFloat() * 0.55f
                s[2] = 8f + rnd.nextFloat() * 18f
                s[3] = rnd.nextFloat() * 0.35f
            }
        }

        override fun onDetachedFromWindow() {
            try { animator?.cancel() } catch (_: Throwable) {}
            animator = null
            main.removeCallbacksAndMessages(null)
            super.onDetachedFromWindow()
        }

        /** true once start() ran with a real (non-zero) size — STARTUP only
         *  burns playedStartupIcon when the strike was actually visible. */
        var startedWithSize = false
            private set

        fun startWhenLaidOut(durationMs: Long, onDone: () -> Unit) {
            if (animator != null) return
            if (width > 0 && height > 0) {
                start(durationMs, onDone)
                return
            }
            // 0×0 first frame makes onDraw bail — NEVER start blind (an invisible
            // run used to burn playedStartup so themed opens never struck again).
            val listener = object : ViewTreeObserver.OnGlobalLayoutListener {
                override fun onGlobalLayout() {
                    if (width > 0 && height > 0) {
                        try {
                            viewTreeObserver.removeOnGlobalLayoutListener(this)
                        } catch (_: Throwable) {}
                        start(durationMs, onDone)
                    }
                    // still zero — keep waiting for the next layout pass
                }
            }
            try {
                viewTreeObserver.addOnGlobalLayoutListener(listener)
            } catch (_: Throwable) {
                main.post {
                    if (animator == null) start(durationMs, onDone)
                }
            }
            // poll for size (layout can lag the first GlobalLayout callback)
            val poll = object : Runnable {
                override fun run() {
                    if (animator != null) return
                    if (width > 0 && height > 0) {
                        try {
                            viewTreeObserver.removeOnGlobalLayoutListener(listener)
                        } catch (_: Throwable) {}
                        start(durationMs, onDone)
                    } else {
                        main.postDelayed(this, 50L)
                    }
                }
            }
            main.postDelayed(poll, 50L)
            // ultimate fallback: if the parent never sizes, start anyway after 1.2s
            // (better a late strike than none) — startedWithSize stays false so
            // STARTUP will retry on the next resume
            main.postDelayed({
                if (animator == null) start(durationMs, onDone)
            }, 1200L)
        }

        fun start(durationMs: Long, onDone: () -> Unit) {
            if (animator != null) return
            startedWithSize = width > 0 && height > 0
            val dur = Motion.ms(context, durationMs).coerceAtLeast(400L)
            ValueAnimator.ofFloat(0f, 1f).apply {
                this.duration = dur
                interpolator = when (mode) {
                    Mode.SHUTDOWN -> AccelerateDecelerateInterpolator()
                    else -> DecelerateInterpolator()
                }
                addUpdateListener {
                    progress = it.animatedValue as Float
                    // Re-front every frame — restore/chrome paths call
                    // bringChildToFront on siblings and would bury the strike.
                    try {
                        (parent as? ViewGroup)?.bringChildToFront(this@ThemedFxView)
                    } catch (_: Throwable) {}
                    invalidate()
                }
                addListener(object : AnimatorListenerAdapter() {
                    override fun onAnimationEnd(animation: Animator) = onDone()
                })
                animator = this
                start()
            }
            try {
                Diag.log(context, "fx paint native icon=$iconId p=0")
            } catch (_: Throwable) {}
        }

        override fun onDraw(canvas: Canvas) {
            val w = width.toFloat()
            val h = height.toFloat()
            if (w <= 0f || h <= 0f) return
            when (iconId) {
                0 -> drawCenter(canvas, w, h)
                1 -> drawPika(canvas, w, h)
                2 -> drawWizard(canvas, w, h)
                3 -> drawFrost(canvas, w, h)
                else -> drawNeon(canvas, w, h)
            }
        }

        // ---------------------------------------------------------- helpers

        private fun easeOut(t: Float): Float {
            val p = t.coerceIn(0f, 1f)
            return 1f - (1f - p) * (1f - p) * (1f - p)
        }

        private fun seg(p: Float, a: Float, b: Float): Float =
            ((p - a) / (b - a).coerceAtLeast(1e-6f)).coerceIn(0f, 1f)

        private fun argb(color: Int, alphaF: Float): Int {
            val a = (alphaF.coerceIn(0f, 1f) * 255f).toInt()
            return (a shl 24) or (color and 0x00FFFFFF)
        }

        /** Local radial only — never a full-screen veil (transparent-BG law). */
        private fun radial(c: Canvas, cx: Float, cy: Float, r: Float, color: Int, alphaF: Float) {
            if (r <= 1f || alphaF <= 0f) return
            fill.shader = RadialGradient(
                cx, cy, r,
                argb(color, alphaF),
                argb(color, 0f),
                Shader.TileMode.CLAMP
            )
            c.drawCircle(cx, cy, r, fill)
            fill.shader = null
        }

        /**
         * ic_brand_frost crystal thunder (NOT the AI Studio classic zigzag):
         * 4-point star-bolt traced from the 512² icon — top peak, left/right
         * star arms with concave notches, lower arms, long bottom spike.
         * Icon pixel coords (512 viewBox).
         */
        private val frostIceBolt = Path().apply {
            moveTo(287f, 55f)     // top peak
            lineTo(340f, 160f)    // right of top spike
            lineTo(392f, 176f)    // right star arm tip
            lineTo(322f, 241f)    // right notch (concave)
            lineTo(372f, 283f)    // lower-right arm tip
            lineTo(310f, 340f)    // bottom spike, right edge
            lineTo(255f, 420f)    // bottom tip
            lineTo(210f, 340f)    // bottom spike, left edge
            lineTo(131f, 277f)    // lower-left arm tip
            lineTo(213f, 199f)    // left notch (concave)
            lineTo(175f, 145f)    // left star arm tip
            lineTo(250f, 140f)    // left of top spike
            close()
        }
        private val frostIceSnowHead = Path().apply {
            // snow cap riding the top peak (icon's white head)
            moveTo(275f, 58f)
            lineTo(302f, 60f)
            lineTo(338f, 158f)
            lineTo(312f, 150f)
            lineTo(296f, 162f)
            lineTo(278f, 150f)
            lineTo(258f, 162f)
            lineTo(242f, 148f)
            lineTo(232f, 156f)
            close()
        }
        private val frostIceSnowShelf = Path().apply {
            // ice highlight band across the waist facets
            moveTo(213f, 199f)
            lineTo(322f, 241f)
            lineTo(300f, 268f)
            lineTo(230f, 232f)
            close()
        }
        private val frostIceFacetTop = Path().apply {
            moveTo(287f, 55f); lineTo(340f, 160f); lineTo(300f, 155f); lineTo(268f, 150f); close()
        }
        private val frostIceFacetMid = Path().apply {
            moveTo(322f, 241f); lineTo(392f, 176f); lineTo(372f, 283f); lineTo(330f, 270f); close()
        }
        private val frostIceFacetTip = Path().apply {
            moveTo(310f, 340f); lineTo(372f, 283f); lineTo(255f, 420f); lineTo(270f, 350f); close()
        }
        private val frostIceFacetLeft = Path().apply {
            moveTo(175f, 145f); lineTo(213f, 199f); lineTo(131f, 277f); lineTo(165f, 220f); close()
        }

        private fun drawCenterBoltAt(
            c: Canvas, cx: Float, cy: Float, heightPx: Float,
            deg: Float, alphaF: Float, body: Paint
        ) {
            if (alphaF <= 0f || heightPx <= 0.5f) return
            val scale = heightPx / 50f // glyph spans y 7..57 ≈ 50 units
            body.alpha = (alphaF * 255f).toInt().coerceIn(0, 255)
            matrix.reset()
            matrix.postScale(scale, scale)
            if (deg != 0f) matrix.postRotate(deg, cx, cy)
            // glyph center in unit space ≈ (32, 32)
            matrix.postTranslate(cx - 32f * scale, cy - 32f * scale)
            val sv = c.save(); c.concat(matrix)
            c.drawPath(centerBolt, body)
            c.restoreToCount(sv)
        }

        /** 6-arm AI Studio snowflake (Jh): 3 axes @ 0/60/120 + barbs + hub. */
        private fun drawSnowflake(c: Canvas, cx: Float, cy: Float, size: Float, deg: Float, alphaF: Float) {
            if (alphaF <= 0.02f || size < 2f) return
            val s = size / 40f
            stroke.color = argb(0xFFFFFFFF.toInt(), alphaF)
            stroke.strokeWidth = (1.9f * s).coerceAtLeast(1f)
            stroke.strokeCap = Paint.Cap.ROUND
            stroke.strokeJoin = Paint.Join.ROUND
            fill.color = argb(0xFFE0F2FE.toInt(), alphaF)
            val sv = c.save()
            c.rotate(deg, cx, cy)
            c.translate(cx - 20f * s, cy - 20f * s)
            c.scale(s, s)
            for (a in intArrayOf(0, 60, 120)) {
                val r = c.save()
                c.rotate(a.toFloat(), 20f, 20f)
                c.drawLine(20f, 3.5f, 20f, 36.5f, stroke)
                // barbs
                val barb = Path().apply {
                    moveTo(15.8f, 8.5f); lineTo(20f, 12.5f); lineTo(24.2f, 8.5f)
                    moveTo(15.8f, 31.5f); lineTo(20f, 27.5f); lineTo(24.2f, 31.5f)
                }
                c.drawPath(barb, stroke)
                c.restoreToCount(r)
            }
            stroke.color = argb(0xFF38BDF8.toInt(), alphaF)
            stroke.strokeWidth = 1f
            c.drawCircle(20f, 20f, 2.8f, stroke)
            fill.color = argb(0xFFE0F2FE.toInt(), alphaF)
            c.drawCircle(20f, 20f, 2.2f, fill)
            c.restoreToCount(sv)
            stroke.strokeWidth = 2f
        }

        /**
         * AI Studio Himalayas (1200×320): far ridge + snowcaps + near ridge +
         * mist band — exact path points from the frost-peaks SVG.
         */
        private fun drawHimalayas(c: Canvas, w: Float, h: Float, alphaF: Float, dy: Float) {
            if (alphaF <= 0.03f) return
            val sx = w / 1200f
            // User: mountains too low / not enough snowy — cover ~52% of the
            // screen (AI Studio's 34vh was a desktop window; phone needs more).
            val bandH = min(h * 0.52f, w * 1.15f)
            val sy = bandH / 320f
            fun X(v: Float): Float = v * sx
            fun Y(v: Float): Float = h - bandH + v * sy + dy

            // far ridge (him-far: #E0F2FE → #64748B → #1E293B)
            val far = Path().apply {
                moveTo(X(0f), Y(320f)); lineTo(X(0f), Y(212f))
                lineTo(X(86f), Y(164f)); lineTo(X(142f), Y(184f))
                lineTo(X(238f), Y(112f)); lineTo(X(318f), Y(158f))
                lineTo(X(406f), Y(126f)); lineTo(X(502f), Y(178f))
                lineTo(X(588f), Y(64f)); lineTo(X(668f), Y(128f))
                lineTo(X(744f), Y(96f)); lineTo(X(846f), Y(168f))
                lineTo(X(954f), Y(92f)); lineTo(X(1042f), Y(148f))
                lineTo(X(1136f), Y(118f)); lineTo(X(1200f), Y(162f))
                lineTo(X(1200f), Y(320f)); close()
            }
            fill.shader = LinearGradient(
                0f, Y(64f), 0f, Y(320f),
                intArrayOf(0xFFE0F2FE.toInt(), 0xFF64748B.toInt(), 0xFF1E293B.toInt()),
                floatArrayOf(0f, 0.52f, 1f),
                Shader.TileMode.CLAMP
            )
            fill.alpha = (alphaF * 0.96f * 255).toInt().coerceIn(0, 255)
            c.drawPath(far, fill)
            // extra snow shelf along the far skyline (more "snowy" per user)
            stroke.color = argb(0xFFF0F9FF.toInt(), alphaF * 0.55f)
            stroke.strokeWidth = (bandH * 0.012f).coerceAtLeast(2f)
            val ridge = Path().apply {
                moveTo(X(0f), Y(212f)); lineTo(X(86f), Y(164f)); lineTo(X(142f), Y(184f))
                lineTo(X(238f), Y(112f)); lineTo(X(318f), Y(158f)); lineTo(X(406f), Y(126f))
                lineTo(X(502f), Y(178f)); lineTo(X(588f), Y(64f)); lineTo(X(668f), Y(128f))
                lineTo(X(744f), Y(96f)); lineTo(X(846f), Y(168f)); lineTo(X(954f), Y(92f))
                lineTo(X(1042f), Y(148f)); lineTo(X(1136f), Y(118f)); lineTo(X(1200f), Y(162f))
            }
            c.drawPath(ridge, stroke)

            // snowcaps (exact AI Studio polygons)
            fill.shader = null
            fun cap(pts: FloatArray, color: Int, a: Float) {
                val path = Path()
                path.moveTo(X(pts[0]), Y(pts[1]))
                var i = 2
                while (i < pts.size) { path.lineTo(X(pts[i]), Y(pts[i + 1])); i += 2 }
                path.close()
                fill.color = argb(color, alphaF * a)
                c.drawPath(path, fill)
            }
            cap(floatArrayOf(238f, 112f, 284f, 156f, 242f, 152f, 218f, 170f, 188f, 154f), 0xFFF0F9FF.toInt(), 0.88f)
            cap(floatArrayOf(588f, 64f, 650f, 132f, 602f, 126f, 574f, 152f, 534f, 140f), 0xFFFFFFFF.toInt(), 0.94f)
            cap(floatArrayOf(744f, 96f, 794f, 150f, 752f, 142f, 726f, 158f, 704f, 142f), 0xFFE0F2FE.toInt(), 0.82f)
            cap(floatArrayOf(954f, 92f, 1012f, 148f, 968f, 138f, 936f, 156f, 902f, 138f), 0xFFF0F9FF.toInt(), 0.86f)

            // near ridge (him-near: #334155 → #1E293B → #0F172A)
            val near = Path().apply {
                moveTo(X(0f), Y(320f)); lineTo(X(0f), Y(238f))
                lineTo(X(112f), Y(188f)); lineTo(X(204f), Y(224f))
                lineTo(X(322f), Y(176f)); lineTo(X(442f), Y(232f))
                lineTo(X(560f), Y(198f)); lineTo(X(692f), Y(246f))
                lineTo(X(824f), Y(172f)); lineTo(X(956f), Y(226f))
                lineTo(X(1086f), Y(178f)); lineTo(X(1200f), Y(220f))
                lineTo(X(1200f), Y(320f)); close()
            }
            fill.shader = LinearGradient(
                0f, Y(176f), 0f, Y(320f),
                intArrayOf(0xFF334155.toInt(), 0xFF1E293B.toInt(), 0xFF0F172A.toInt()),
                floatArrayOf(0f, 0.55f, 1f),
                Shader.TileMode.CLAMP
            )
            fill.alpha = (alphaF * 255).toInt().coerceIn(0, 255)
            c.drawPath(near, fill)

            // near snowcaps
            fill.shader = null
            cap(floatArrayOf(112f, 188f, 162f, 218f, 124f, 214f, 96f, 226f, 74f, 212f), 0xFFBAE6FD.toInt(), 0.72f)
            cap(floatArrayOf(322f, 176f, 382f, 216f, 336f, 206f, 302f, 222f, 272f, 204f), 0xFFE0F2FE.toInt(), 0.78f)
            cap(floatArrayOf(824f, 172f, 888f, 214f, 842f, 206f, 806f, 224f, 774f, 202f), 0xFFE0F2FE.toInt(), 0.80f)
            cap(floatArrayOf(1086f, 178f, 1138f, 212f, 1096f, 204f, 1064f, 220f, 1038f, 202f), 0xFFBAE6FD.toInt(), 0.72f)

            // mist band (him-mist)
            fill.shader = LinearGradient(
                0f, Y(210f), 0f, Y(320f),
                argb(0xFFE0F2FE.toInt(), 0f),
                argb(0xFFBAE6FD.toInt(), 0.46f),
                Shader.TileMode.CLAMP
            )
            fill.alpha = (alphaF * 255).toInt().coerceIn(0, 255)
            c.drawRect(X(0f), Y(210f), X(1200f), Y(320f), fill)
            fill.shader = null
            fill.alpha = 255
        }

        /** Full AI Studio front-facing chubby Pikachu (viewBox 110). */
        private fun drawPikaFace(c: Canvas, cx: Float, cy: Float, size: Float, deg: Float, alphaF: Float) {
            if (alphaF <= 0.03f || size < 4f) return
            val s = size / 110f
            val sv = c.save()
            c.rotate(deg, cx, cy)
            c.translate(cx - 55f * s, cy - 55f * s)
            c.scale(s, s)

            val dark = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFF292524.toInt(); this.alpha = (alphaF * 255).toInt()
            }
            val yellow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFFFDE047.toInt(); this.alpha = (alphaF * 255).toInt()
            }
            val yellow2 = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFFFACC15.toInt(); this.alpha = (alphaF * 255).toInt()
            }
            val outline = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE; color = 0xFF292524.toInt()
                strokeWidth = 3.3f; strokeJoin = Paint.Join.ROUND
                this.alpha = (alphaF * 255).toInt()
            }

            // tail bolt (left)
            val tail = Path().apply {
                moveTo(6f, 68f); lineTo(24f, 68f); lineTo(19f, 52f)
                lineTo(31f, 52f); lineTo(27f, 40f); lineTo(12f, 40f)
                lineTo(15f, 52f); lineTo(4f, 52f); close()
            }
            c.drawPath(tail, yellow2); c.drawPath(tail, outline)
            val tailTip = Path().apply { moveTo(6f, 68f); lineTo(15f, 68f); lineTo(14f, 60f); lineTo(7f, 60f); close() }
            val brown = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFF78350F.toInt(); this.alpha = (alphaF * 204).toInt()
            }
            c.drawPath(tailTip, brown)

            // ears
            // compact runner ears (ic_runner_pika: short triangles, not tall)
            val earL = Path().apply { moveTo(32f, 32f); lineTo(18f, 16f); lineTo(44f, 24f); close() }
            val earR = Path().apply { moveTo(74f, 30f); lineTo(92f, 14f); lineTo(64f, 23f); close() }
            c.drawPath(earL, yellow2); c.drawPath(earL, outline)
            c.drawPath(earR, yellow2); c.drawPath(earR, outline)
            val tipL = Path().apply { moveTo(18f, 16f); lineTo(24f, 24f); lineTo(29f, 19f); close() }
            val tipR = Path().apply { moveTo(92f, 14f); lineTo(86f, 22f); lineTo(81f, 17f); close() }
            c.drawPath(tipL, dark); c.drawPath(tipR, dark)

            // chubby body/head — ic_runner_pika is a WIDE short oval
            // (viewport 36×32, rx 11.5 ry 10 on head) → widen + flatten
            val body = RectF(12f, 26f, 98f, 96f)
            c.drawOval(body, yellow)
            c.drawOval(body, outline)

            // highlight + belly
            val hi = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFFFEF9C3.toInt()
                this.alpha = (alphaF * 0.72f * 255).toInt()
            }
            val hip = RectF(26f, 35f, 64f, 57f)
            c.save(); c.rotate(-14f, 45f, 46f); c.drawOval(hip, hi); c.restore()
            hi.color = 0xFFFEF08A.toInt(); hi.alpha = (alphaF * 0.65f * 255).toInt()
            c.drawOval(RectF(35f, 68f, 79f, 92f), hi)

            // cheek stripes
            val stripe = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE; color = 0xFF78350F.toInt()
                strokeCap = Paint.Cap.ROUND; this.alpha = (alphaF * 255).toInt()
            }
            stripe.strokeWidth = 5.2f
            val s1 = Path().apply { moveTo(18f, 60f); quadTo(25f, 55f, 32f, 60f) }
            c.drawPath(s1, stripe)
            stripe.strokeWidth = 4.6f
            val s2 = Path().apply { moveTo(21f, 72f); quadTo(28f, 68f, 35f, 72f) }
            c.drawPath(s2, stripe)

            // eyes with sparkles
            fun eye(ex: Float, ey: Float) {
                c.drawCircle(ex, ey, 5.6f, dark)
                val white = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.FILL; color = 0xFFFFFFFF.toInt()
                    this.alpha = (alphaF * 255).toInt()
                }
                c.drawCircle(ex + 1.8f, ey - 2.2f, 2.2f, white)
                white.alpha = (alphaF * 0.85f * 255).toInt()
                c.drawCircle(ex - 1.6f, ey + 1.8f, 1.1f, white)
            }
            eye(44f, 52f); eye(71f, 52f)

            // red cheeks
            val cheek = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFFEF4444.toInt()
                this.alpha = (alphaF * 0.92f * 255).toInt()
            }
            // ic_runner_pika cheeks are large and low — match that weight
            c.drawOval(RectF(20.5f, 58f, 41.5f, 74.5f), cheek)
            c.drawOval(RectF(72.5f, 58f, 93.5f, 74.5f), cheek)
            cheek.color = 0xFFFCA5A5.toInt(); cheek.alpha = (alphaF * 0.8f * 255).toInt()
            c.drawOval(RectF(25f, 61.5f, 33f, 65.5f), cheek)
            c.drawOval(RectF(77f, 61.5f, 85f, 65.5f), cheek)

            // nose + smile
            c.drawOval(RectF(55.4f, 56f, 59.6f, 59f), dark)
            val smile = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE; color = 0xFF292524.toInt()
                strokeWidth = 2.8f; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND
                this.alpha = (alphaF * 255).toInt()
            }
            val mouth = Path().apply {
                moveTo(49.5f, 62.5f)
                quadTo(53.5f, 67.5f, 57.5f, 62.5f)
                quadTo(61.5f, 67.5f, 65.5f, 62.5f)
            }
            c.drawPath(mouth, smile)

            // feet
            val foot = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL; color = 0xFFFACC15.toInt()
                this.alpha = (alphaF * 255).toInt()
            }
            val footO = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE; color = 0xFF292524.toInt()
                strokeWidth = 2.5f; this.alpha = (alphaF * 255).toInt()
            }
            c.drawOval(RectF(32f, 82f, 52f, 94f), foot)
            c.drawOval(RectF(32f, 82f, 52f, 94f), footO)
            c.drawOval(RectF(64f, 82f, 84f, 94f), foot)
            c.drawOval(RectF(64f, 82f, 84f, 94f), footO)

            c.restoreToCount(sv)
        }

        // ------------------------------------------------------ icon 0 BOLT

        private fun drawCenter(c: Canvas, w: Float, h: Float) {
            val cx = w * 0.5f
            val cy = h * 0.5f
            val short = min(w, h)
            val p = progress

            // LOCAL glow only — no full-screen veil (transparent-BG law)
            val veilA = when {
                p < 0.12f -> p / 0.12f
                p < 0.78f -> 1f
                else -> 1f - seg(p, 0.78f, 1f)
            }
            radial(c, cx, cy, short * 0.55f, 0xFF38BDF8.toInt(), veilA * 0.20f)

            // expanding ring (bolt-center-ring)
            val ringP = easeOut(seg(p, 0.08f, 0.70f))
            val ringR = short * (0.14f + 0.22f * ringP)
            val ringA = veilA * (1f - ringP * 0.55f)
            if (ringA > 0.02f) {
                stroke.color = argb(0xFF7DD3FC.toInt(), ringA * 0.7f)
                stroke.strokeWidth = 2.5f
                c.drawCircle(cx, cy, ringR, stroke)
                radial(c, cx, cy, ringR * 1.15f, 0xFF2563EB.toInt(), ringA * 0.22f)
            }

            // glyph zoom: rise → breathe → exit (bolt-center-glyph keyframes)
            val zoom: Float
            val fade: Float
            when {
                p < 0.22f -> {
                    val t = easeOut(p / 0.22f)
                    zoom = 0.35f + 0.65f * t
                    fade = (p / 0.10f).coerceIn(0f, 1f)
                }
                p < 0.72f -> {
                    val t = (p - 0.22f) / 0.50f
                    zoom = 1f + 0.05f * sin(t * Math.PI).toFloat()
                    fade = 1f
                }
                else -> {
                    val t = easeOut(seg(p, 0.72f, 1f))
                    zoom = 1.05f - 0.75f * t
                    fade = 1f - t
                }
            }

            // sparks radiating
            val sparkA = fade * 0.9f
            if (sparkA > 0.05f) {
                fill.color = argb(0xFFBAE6FD.toInt(), sparkA)
                val dist = easeOut(seg(p, 0.15f, 0.90f))
                for (s in sparks) {
                    if (p < s[3]) continue
                    val rad = Math.toRadians(s[0].toDouble())
                    val d = short * 0.48f * s[1] * dist
                    val sx = cx + (cos(rad) * d).toFloat()
                    val sy = cy + (sin(rad) * d).toFloat()
                    val sr = s[2] * 0.15f * (1f - dist * 0.5f)
                    c.drawCircle(sx, sy, sr, fill)
                }
            }

            radial(c, cx, cy, short * 0.28f * zoom, 0xFF38BDF8.toInt(), fade * 0.40f)

            // app thunder logo with white→sky→blue gradient
            val unit = short * 0.42f * zoom
            val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL
                shader = LinearGradient(
                    cx - unit * 0.3f, cy - unit * 0.3f,
                    cx + unit * 0.3f, cy + unit * 0.3f,
                    0xFFFFFFFF.toInt(), 0xFF2563EB.toInt(),
                    Shader.TileMode.CLAMP
                )
            }
            drawCenterBoltAt(c, cx, cy, unit, 0f, fade, body)
            body.shader = null
        }

        // ------------------------------------------------------ icon 1 PIKA

        private fun drawPika(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // LOCAL glow follows the runner (was pinned to the floor)
            val glowA = when {
                p < 0.10f -> p / 0.10f
                p > 0.90f -> 1f - (p - 0.90f) / 0.10f
                else -> 1f
            }

            // CONSISTENT linear speed across the full width (user: too slow +
            // uneven). One ease-out only for the entrance pop, then constant v.
            // Centered vertically (user: was too low at 70%).
            val trackT = p  // linear 0→1 over the whole duration
            val trackX = (-0.18f + 1.36f * trackT) * w
            val trackY = h * 0.46f + sin(trackT * Math.PI * 2f).toFloat() * h * 0.02f
            val trackA = when {
                p < 0.05f -> p / 0.05f
                p > 0.94f -> 1f - (p - 0.94f) / 0.06f
                else -> 1f
            }
            radial(c, trackX, trackY + short * 0.16f, short * 0.28f,
                0xFFFACC15.toInt(), glowA * 0.22f)

            // speed lines behind the face
            if (trackA > 0.02f) {
                stroke.strokeCap = Paint.Cap.ROUND
                stroke.color = argb(0xFFFACC15.toInt(), trackA * 0.85f)
                stroke.strokeWidth = short * 0.011f
                c.drawLine(trackX - short * 0.30f, trackY - short * 0.05f,
                    trackX - short * 0.08f, trackY - short * 0.05f, stroke)
                c.drawLine(trackX - short * 0.26f, trackY,
                    trackX - short * 0.05f, trackY, stroke)
                c.drawLine(trackX - short * 0.32f, trackY + short * 0.05f,
                    trackX - short * 0.10f, trackY + short * 0.05f, stroke)
                stroke.color = argb(0xFFFEF08A.toInt(), trackA * 0.8f)
                stroke.strokeWidth = short * 0.006f
                c.drawLine(trackX - short * 0.22f, trackY - short * 0.02f,
                    trackX - short * 0.08f, trackY - short * 0.02f, stroke)
                fill.color = argb(0xFFFEF08A.toInt(), trackA)
                c.drawCircle(trackX - short * 0.12f, trackY - short * 0.08f, short * 0.011f, fill)
                fill.color = argb(0xFFFDE047.toInt(), trackA)
                c.drawCircle(trackX - short * 0.18f, trackY + short * 0.07f, short * 0.009f, fill)
            }

            // track: speed lines + sparkles (bolt-pika-track)
            // FRONT-FACING chubby Pikachu — gentle roll (face stays readable),
            // one soft tumble rather than a 760° side blur.
            if (trackA > 0.02f) {
                // CSS bolt-pika-spin: -20° → 740° (760° total), linear-ish
                // with the track — 2 consistent turns, face still readable.
                val deg = -20f + 760f * trackT
                val unit = short * 0.44f
                radial(c, trackX, trackY + unit * 0.35f, unit * 0.55f,
                    0xFFFACC15.toInt(), trackA * 0.40f)
                drawPikaFace(c, trackX, trackY, unit, deg, trackA)
            }
        }

        // --------------------------------------------------- icon 2 WIZARD

        private fun drawWizard(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // LOCAL gold/purple glow only (transparent-BG law)
            val washA = when {
                p < 0.20f -> p / 0.20f
                p < 0.72f -> 1f - 0.15f * seg(p, 0.20f, 0.72f)
                else -> 0.85f * (1f - seg(p, 0.72f, 1f))
            }
            radial(c, w * 0.40f, h * 0.48f, short * 0.48f, 0xFFFBBF24.toInt(), washA * 0.22f)
            radial(c, w * 0.36f, h * 0.55f, short * 0.55f, 0xFF4C1D95.toInt(), washA * 0.14f)

            // wand tip + logo (bolt-wand-sweep / magic)
            // MAGICAL stroke-draw of the APP THUNDER LOGO (thin, not electric forks).
            // Same glyph as centerBolt — thinner gold + cream core (user ask).
            val drawP = easeOut(seg(p, 0.14f, 0.44f))
            val drawFade = when {
                p < 0.14f -> 0f
                p < 0.70f -> 1f
                else -> 1f - seg(p, 0.70f, 0.96f)
            }
            if (drawP > 0.01f && drawFade > 0.02f) {
                val logoH = short * 0.48f
                val scale = logoH / 50f
                val cx = w * 0.52f
                val cy = h * 0.44f
                // clip reveal: draw partial via alpha on layered thin strokes
                // (thin like default bolt — no fat electric polyline)
                matrix.reset()
                matrix.postScale(scale, scale)
                matrix.postTranslate(cx - 32f * scale, cy - 32f * scale)

                // soft gold glow pass (thin)
                stroke.color = argb(0xFFFBBF24.toInt(), drawFade * 0.45f)
                stroke.strokeWidth = (short * 0.012f).coerceAtLeast(3f)
                val sv = c.save(); c.concat(matrix)
                // progressive reveal using path measure on centerBolt
                val pm = android.graphics.PathMeasure(centerBolt, false)
                val part = Path()
                pm.getSegment(0f, pm.length * drawP, part, true)
                // transform path by drawing in unit space
                c.drawPath(part, stroke)
                // cream core thinner
                stroke.color = argb(0xFFFFFBEB.toInt(), drawFade)
                stroke.strokeWidth = (short * 0.004f).coerceAtLeast(1.5f)
                c.drawPath(part, stroke)
                // faint sparkles along the logo
                if (drawP > 0.5f) {
                    fill.color = argb(0xFFFDE047.toInt(), drawFade * 0.85f)
                    c.drawCircle(40f, 16f, 2.2f, fill)
                    c.drawCircle(22f, 44f, 1.8f, fill)
                    c.drawCircle(46f, 36f, 1.6f, fill)
                }
                c.restoreToCount(sv)
            }

            // wand sweep (bolt-wand-sweep)
            val wand: Float
            val wandScale: Float
            when {
                p < 0.20f -> {
                    val t = easeOut(p / 0.20f)
                    wand = t
                    wandScale = 0.92f + 0.08f * t
                }
                p < 0.74f -> {
                    wand = 1f
                    wandScale = 1f + 0.03f * sin(seg(p, 0.20f, 0.74f) * Math.PI).toFloat()
                }
                else -> {
                    val t = easeOut(seg(p, 0.74f, 1f))
                    wand = 1f - t
                    wandScale = 0.90f
                }
            }
            if (wand > 0.02f) {
                val tipX = w * 0.40f
                val tipY = h * 0.50f
                val baseX = w * 0.12f
                val baseY = h * 0.88f
                val dx = tipX - baseX
                val dy = tipY - baseY
                val enter = (1f - wand)
                val ox = -dx * 0.40f * enter - short * 0.04f * enter
                val oy = dy * 0.30f * enter + short * 0.07f * enter
                val bX = baseX + ox
                val bY = baseY + oy
                val tX = tipX + ox
                val tY = tipY + oy

                stroke.strokeCap = Paint.Cap.ROUND
                stroke.color = argb(0xFF180A06.toInt(), wand * 0.40f)
                stroke.strokeWidth = short * 0.046f * wandScale
                c.drawLine(bX + 4f, bY + 6f, tX + 4f, tY + 6f, stroke)
                val stick = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.STROKE
                    strokeCap = Paint.Cap.ROUND
                    strokeWidth = short * 0.038f * wandScale
                    shader = LinearGradient(bX, bY, tX, tY,
                        0xFF2B140C.toInt(), 0xFFC47A3C.toInt(), Shader.TileMode.CLAMP)
                    alpha = (wand * 255).toInt().coerceIn(0, 255)
                }
                c.drawLine(bX, bY, tX, tY, stick)
                stick.shader = null
                stroke.color = argb(0xFFD4A017.toInt(), wand)
                stroke.strokeWidth = short * 0.042f * wandScale
                for (f in floatArrayOf(0.38f, 0.58f)) {
                    val bx = bX + dx * f * wandScale
                    val by = bY + dy * f * wandScale
                    val nx = -dy; val ny = dx
                    val nl = kotlin.math.sqrt(nx * nx + ny * ny).coerceAtLeast(1f)
                    val hx = nx / nl * short * 0.018f
                    val hy = ny / nl * short * 0.018f
                    c.drawLine(bx - hx, by - hy, bx + hx, by + hy, stroke)
                }
                // orb
                val orbP = seg(p, 0.22f, 0.62f)
                val orbScale = when {
                    p < 0.22f -> 0.25f
                    orbP < 0.35f -> 0.25f + (1.22f - 0.25f) * easeOut(orbP / 0.35f)
                    orbP < 0.75f -> 1.22f - 0.27f * seg(orbP, 0.35f, 0.75f)
                    else -> 0.95f - 0.75f * seg(orbP, 0.75f, 1f)
                }
                val orbA = when {
                    p < 0.22f -> 0f
                    p < 0.70f -> wand
                    else -> wand * (1f - seg(p, 0.70f, 0.92f))
                }
                if (orbA > 0.03f && orbScale > 0.05f) {
                    val or = short * 0.065f * orbScale
                    radial(c, tX, tY, or * 2.0f, 0xFFF59E0B.toInt(), orbA * 0.65f)
                    fill.shader = RadialGradient(
                        tX, tY, or,
                        0xFFFFFFFF.toInt(),
                        0xFFFDE047.toInt(),
                        Shader.TileMode.CLAMP
                    )
                    fill.alpha = (orbA * 255).toInt().coerceIn(0, 255)
                    c.drawCircle(tX, tY, or, fill)
                    fill.shader = null
                    fill.alpha = 255
                }
            }
        }

        // ---------------------------------------------------- icon 3 FROST

        private fun drawFrost(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // NO full-screen sky fill — transparent-BG law.
            // Soft top flash only (local).
            val skyA = when {
                p < 0.16f -> p / 0.16f
                p < 0.74f -> 1f - 0.08f * seg(p, 0.16f, 0.74f)
                else -> 0.92f * (1f - seg(p, 0.74f, 1f))
            }
            val flash = when {
                p < 0.26f -> 0f
                p < 0.36f -> seg(p, 0.26f, 0.36f)
                p < 0.46f -> 1f - 0.7f * seg(p, 0.36f, 0.46f)
                p < 0.72f -> 0.3f + 0.55f * sin(seg(p, 0.46f, 0.72f) * Math.PI).toFloat()
                else -> 0.3f * (1f - seg(p, 0.72f, 1f))
            }
            if (flash > 0.02f) {
                radial(c, w * 0.5f, h * 0.16f, short * 0.55f, 0xFFE0F2FE.toInt(), flash * 0.40f * skyA)
            }

            // clouds band (local, top third only — not full-bleed)
            val cloudA = when {
                p < 0.22f -> p / 0.22f
                p < 0.72f -> 1f
                else -> 1f - seg(p, 0.72f, 1f)
            }
            val cloudDy = when {
                p < 0.22f -> -48f * (1f - easeOut(p / 0.22f))
                p < 0.72f -> 0f
                else -> -38f * seg(p, 0.72f, 1f)
            }
            if (cloudA > 0.03f) {
                // exact AI Studio storm paths (1200×320), mapped to top band
                val sx = w / 1200f
                val band = min(h * 0.28f, 300f)
                val sy = band / 320f
                fun CX(v: Float) = v * sx
                fun CY(v: Float) = v * sy + cloudDy

                val rim = Path().apply {
                    moveTo(CX(-60f), CY(0f)); lineTo(CX(1260f), CY(0f)); lineTo(CX(1260f), CY(158f))
                    cubicTo(CX(1210f), CY(205f), CX(1130f), CY(198f), CX(1075f), CY(162f))
                    cubicTo(CX(1020f), CY(220f), CX(915f), CY(215f), CX(860f), CY(172f))
                    cubicTo(CX(795f), CY(232f), CX(680f), CY(232f), CX(612f), CY(184f))
                    cubicTo(CX(545f), CY(238f), CX(422f), CY(232f), CX(365f), CY(178f))
                    cubicTo(CX(305f), CY(224f), CX(205f), CY(218f), CX(148f), CY(168f))
                    cubicTo(CX(88f), CY(212f), CX(12f), CY(204f), CX(-60f), CY(156f))
                    close()
                }
                fill.shader = LinearGradient(0f, CY(0f), 0f, CY(200f),
                    0xFF1E293B.toInt(), 0xFF64748B.toInt(), Shader.TileMode.CLAMP)
                fill.alpha = (cloudA * 0.88f * 255).toInt().coerceIn(0, 255)
                c.drawPath(rim, fill)

                val dark = Path().apply {
                    moveTo(CX(-40f), CY(0f)); lineTo(CX(1240f), CY(0f)); lineTo(CX(1240f), CY(116f))
                    cubicTo(CX(1185f), CY(168f), CX(1098f), CY(162f), CX(1042f), CY(124f))
                    cubicTo(CX(982f), CY(178f), CX(880f), CY(172f), CX(820f), CY(128f))
                    cubicTo(CX(756f), CY(190f), CX(645f), CY(186f), CX(588f), CY(138f))
                    cubicTo(CX(518f), CY(196f), CX(408f), CY(186f), CX(350f), CY(132f))
                    cubicTo(CX(288f), CY(182f), CX(192f), CY(174f), CX(134f), CY(126f))
                    cubicTo(CX(76f), CY(172f), CX(-2f), CY(162f), CX(-40f), CY(120f))
                    close()
                }
                fill.shader = LinearGradient(0f, CY(0f), 0f, CY(160f),
                    0xFF070C18.toInt(), 0xFF334155.toInt(), Shader.TileMode.CLAMP)
                fill.alpha = (cloudA * 255).toInt().coerceIn(0, 255)
                c.drawPath(dark, fill)
                fill.shader = null
                fill.alpha = 255
            }

            // HIMALAYAS — exact AI Studio peaks (user: you did not copy them)
            val peakA = when {
                p < 0.24f -> p / 0.24f
                p < 0.72f -> 1f
                else -> 1f - 0.08f * seg(p, 0.72f, 1f)
            }
            val peakDy = when {
                p < 0.24f -> 44f * (1f - easeOut(p / 0.24f))
                p < 0.72f -> 0f
                else -> 34f * seg(p, 0.72f, 1f)
            }
            drawHimalayas(c, w, h, peakA, peakDy)

            // ice bolt drop (bolt-frost-icebolt) = APP ICON thunder, snow-on-head
            // exact ic_brand_frost crystal star-bolt — not the classic zigzag
            val iceP = p
            val iceY: Float
            val iceScale: Float
            val iceA: Float
            when {
                iceP < 0.16f -> { iceY = -short * 0.20f; iceScale = 0.55f; iceA = 0f }
                iceP < 0.28f -> {
                    val t = easeOut(seg(iceP, 0.16f, 0.28f))
                    iceY = -short * 0.20f * (1f - t)
                    iceScale = 0.55f + 0.48f * t
                    iceA = t
                }
                iceP < 0.40f -> {
                    iceY = 0f
                    iceScale = 1.03f - 0.03f * seg(iceP, 0.28f, 0.40f)
                    iceA = 0.88f + 0.12f * seg(iceP, 0.28f, 0.40f)
                }
                iceP < 0.72f -> {
                    iceY = 0f
                    iceScale = 1f + 0.04f * sin(seg(iceP, 0.40f, 0.72f) * Math.PI).toFloat()
                    iceA = 1f
                }
                else -> {
                    val t = seg(iceP, 0.72f, 1f)
                    iceY = short * 0.10f * t
                    iceScale = 1f - 0.08f * t
                    iceA = 1f - t
                }
            }
            if (iceA > 0.03f) {
                // APP ICON thunder exactly (ic_brand_frost / bolt-frost-icebolt):
                // crystal 4-point star-bolt + snow-on-head — icon silhouette.
                val unitH = short * 0.52f * iceScale
                val cx = w * 0.5f
                val cy = h * 0.46f + iceY
                // crystal bolt y 55..420 (365px), center ≈ (261, 237) in 512 space
                // soft local glow only (no bolt-shaped silhouette artifact)
                radial(c, cx, cy, unitH * 0.55f, 0xFF7DD3FC.toInt(), iceA * 0.38f)

                val iceScaleU = unitH / 365f
                matrix.reset()
                matrix.postScale(iceScaleU, iceScaleU)
                matrix.postTranslate(cx - 261f * iceScaleU, cy - 237f * iceScaleU)
                val ssv = c.save(); c.concat(matrix)

                // drop shadow (AI Studio translate(4,6) #0284C7)
                fill.shader = null
                fill.color = argb(0xFF0284C7.toInt(), iceA * 0.42f)
                val shadow = Path(frostIceBolt)
                val sh = c.save(); c.translate(4f, 6f)
                c.drawPath(shadow, fill)
                c.restoreToCount(sh)

                // body: ice gradient + white magic border (exact icon/AI Studio)
                fill.shader = LinearGradient(
                    175f, 420f, 392f, 55f,
                    intArrayOf(
                        0xFFFFFFFF.toInt(), 0xFFF0F9FF.toInt(),
                        0xFFBAE6FD.toInt(), 0xFF38BDF8.toInt()
                    ),
                    floatArrayOf(0f, 0.30f, 0.68f, 1f),
                    Shader.TileMode.CLAMP
                )
                fill.alpha = (iceA * 255).toInt().coerceIn(0, 255)
                c.drawPath(frostIceBolt, fill)

                stroke.color = argb(0xFFFFFFFF.toInt(), iceA)
                stroke.strokeWidth = 5.5f
                stroke.strokeJoin = Paint.Join.ROUND
                stroke.strokeCap = Paint.Cap.ROUND
                c.drawPath(frostIceBolt, stroke)
                fill.shader = null

                // icon facets
                fill.color = argb(0xFFFFFFFF.toInt(), iceA * 0.82f)
                c.drawPath(frostIceFacetTop, fill)
                fill.color = argb(0xFFE0F2FE.toInt(), iceA * 0.78f)
                c.drawPath(frostIceFacetMid, fill)
                fill.color = argb(0xFF0EA5E9.toInt(), iceA * 0.34f)
                c.drawPath(frostIceFacetTip, fill)
                fill.color = argb(0xFF7DD3FC.toInt(), iceA * 0.52f)
                c.drawPath(frostIceFacetLeft, fill)

                // SNOW ON HEAD — icon's snow cap (exact AI Studio paths)
                fill.color = argb(0xFFFFFFFF.toInt(), iceA * 0.98f)
                c.drawPath(frostIceSnowHead, fill)
                fill.color = argb(0xFFFFFFFF.toInt(), iceA * 0.95f)
                c.drawPath(frostIceSnowShelf, fill)

                c.restoreToCount(ssv)
                fill.color = argb(0xFFFFFFFF.toInt(), 1f)
                fill.alpha = 255
            }

            // snowflakes (bolt-snowflake-fall) — real Jh glyphs
            // REAL 6-arm snowflakes from AI Studio Vh() table (user: lacking snowflakes)
            if (p > 0.06f && p < 0.98f) {
                for (n in snowVh) {
                    val delay = n[6]
                    val lifeRaw = (p - delay) / (0.92f - delay).coerceAtLeast(0.05f)
                    if (lifeRaw <= 0f) continue
                    val life = lifeRaw.coerceIn(0f, 1f)
                    val sx = (n[0] + n[3] * life) * w
                    val sy = (n[1] * h) + n[4] * life * h
                    val a = when {
                        life < 0.16f -> life / 0.16f
                        life > 0.74f -> (1f - (life - 0.74f) / 0.26f)
                        else -> 1f
                    } * n[7] * skyA
                    val sizePx = (n[2] / 36f) * short * 0.10f  // scale px sizes to screen
                    val deg = n[5] * life
                    drawSnowflake(c, sx, sy, sizePx, deg, a)
                }
            }
        }

        // ---------------------------------------------------- icon 4 NEON

        private fun drawNeon(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // LOCAL wash only (transparent-BG law) — ic_brand_neon blue-purple
            val washA = when {
                p < 0.22f -> p / 0.22f
                p < 0.72f -> 1f - 0.16f * seg(p, 0.22f, 0.72f)
                else -> 0.84f * (1f - seg(p, 0.72f, 1f))
            }
            radial(c, w * 0.52f, h * 0.48f, short * 0.48f, 0xFFA279E4.toInt(), washA * 0.20f)
            radial(c, w * 0.30f, h * 0.72f, short * 0.32f, 0xFF4A97C1.toInt(), washA * 0.14f)

            val box = min(w * 0.90f, h * 0.86f)
            val sx = box / 700f
            val sy = box / 660f
            val ox = (w - 700f * sx) * 0.5f
            val oy = (h - 660f * sy) * 0.5f
            fun X(v: Float): Float = ox + v * sx
            fun Y(v: Float): Float = oy + v * sy

            // ===== NARRATIVE: light hits the prism → refraction fan → rays form the bolt =====

            // 1) white beam strikes the prism (bolt-prism-beam)
            val beamP = easeOut(seg(p, 0.02f, 0.20f))
            val beamA = when {
                p < 0.02f -> 0f
                p < 0.84f -> 1f
                else -> 1f - seg(p, 0.84f, 1f)
            }
            if (beamP > 0.02f && beamA > 0.03f) {
                val x1 = X(18f); val y1 = Y(572f)
                val x2 = X(18f + (128f - 18f) * beamP); val y2 = Y(572f + (528f - 572f) * beamP)
                stroke.strokeCap = Paint.Cap.ROUND
                stroke.color = argb(0xFFFFFFFF.toInt(), beamA * 0.26f)
                stroke.strokeWidth = 9f * sx
                c.drawLine(x1, y1, x2, y2, stroke)
                stroke.color = argb(0xFFFFFFFF.toInt(), beamA)
                stroke.strokeWidth = 3.2f * sx
                c.drawLine(x1, y1, x2, y2, stroke)
            }

            // 2) prism body (glass triangle the beam hits)
            val bodyP = easeOut(seg(p, 0.10f, 0.28f))
            val bodyA = when {
                p < 0.10f -> 0f
                p < 0.78f -> 1f
                else -> 1f - seg(p, 0.78f, 1f)
            }
            if (bodyP > 0.02f && bodyA > 0.03f) {
                val cx = X(152f); val cy = Y(528f)
                val sc = 0.65f + 0.39f * bodyP
                matrix.reset()
                matrix.postScale(sx * sc, sy * sc)
                matrix.postTranslate(cx - 152f * sx * sc, cy - 528f * sy * sc)
                val tri = Path().apply {
                    moveTo(152f, 470f); lineTo(202f, 558f); lineTo(102f, 558f); close()
                }
                fill.shader = LinearGradient(X(102f), Y(558f), X(202f), Y(470f),
                    0xCCFFFFFF.toInt(), 0x66FFFFFF.toInt(), Shader.TileMode.CLAMP)
                fill.alpha = (bodyA * 255).toInt().coerceIn(0, 255)
                val sv = c.save(); c.concat(matrix)
                c.drawPath(tri, fill)
                // inner reflection line (icon's white edge)
                stroke.color = argb(0xFFFFFFFF.toInt(), bodyA * 0.9f)
                stroke.strokeWidth = 3.2f * sx
                c.drawPath(tri, stroke)
                c.restoreToCount(sv)
                fill.shader = null
                fill.alpha = 255
                // hit sparkle where the beam meets the glass
                if (beamP > 0.9f) {
                    radial(c, X(128f), Y(528f), short * 0.08f,
                        0xFFFFFFFF.toInt(), beamA * bodyA * 0.55f)
                }
            }

            // 3) refraction fan — rays in the ICON's blue→purple→pink→amber band
            //    (bolt-prism-fan); they sweep out from the prism toward the bolt slot
            val fanP = easeOut(seg(p, 0.16f, 0.42f))
            val fanA = when {
                p < 0.16f -> 0f
                p < 0.58f -> 0.92f
                p < 0.78f -> 0.92f - 0.55f * seg(p, 0.58f, 0.78f) // rays collapse as bolt forms
                else -> 0.37f * (1f - seg(p, 0.78f, 1f))
            }
            if (fanP > 0.02f && fanA > 0.03f) {
                val oxp = X(180f); val oyp = Y(520f)
                fun fanTri(tx: Float, ty: Float, mx: Float, my: Float, color: Int, mult: Float) {
                    val path = Path()
                    path.moveTo(oxp, oyp)
                    path.lineTo(oxp + (X(tx) - oxp) * fanP, oyp + (Y(ty) - oyp) * fanP)
                    path.lineTo(oxp + (X(mx) - oxp) * fanP, oyp + (Y(my) - oyp) * fanP)
                    path.close()
                    fill.color = argb(color, fanA * mult)
                    c.drawPath(path, fill)
                }
                // icon-sampled: periwinkle → orchid → coral (not AI cyan/indigo)
                fanTri(355f, 280f, 295f, 392f, 0xFF7085DA.toInt(), 0.22f / 0.92f)
                fanTri(510f, 255f, 365f, 380f, 0xFFDA7CF9.toInt(), 0.19f / 0.92f)
                fanTri(575f, 145f, 430f, 305f, 0xFFEE5AA6.toInt(), 0.13f / 0.92f)
                // fourth ray: icon's blue base
                fanTri(420f, 360f, 340f, 430f, 0xFF4A97C1.toInt(), 0.16f / 0.92f)
            }

            // 4) the refracted rays CONVERGE into the hero bolt (bolt-neon-hero):
            //    bolt alpha tracks the fan collapse so it reads as "rays form the icon"
            val heroP = p
            val heroScale: Float
            val heroA: Float
            val heroDx: Float
            val heroDy: Float
            when {
                // hold off until rays have swept (fan owns 0.16–0.42)
                heroP < 0.34f -> { heroScale = 0.22f; heroA = 0f; heroDx = 0f; heroDy = 0f }
                heroP < 0.52f -> {
                    val t = easeOut(seg(heroP, 0.34f, 0.52f))
                    heroScale = 0.22f + 0.82f * t
                    heroA = t
                    // drift from prism toward final slot as rays land
                    heroDx = (1f - t) * X(40f)
                    heroDy = (1f - t) * Y(40f)
                }
                heroP < 0.74f -> {
                    heroScale = 1.01f + 0.03f * seg(heroP, 0.52f, 0.74f)
                    heroA = 1f; heroDx = 0f; heroDy = 0f
                }
                else -> {
                    val t = easeOut(seg(heroP, 0.74f, 1f))
                    heroScale = 1f + 0.08f * t
                    heroA = 1f - t
                    heroDx = 16f * t * sx
                    heroDy = -22f * t * sy
                }
            }
            if (heroA > 0.03f) {
                val cx = X(400f) + heroDx
                val cy = Y(290f) + heroDy
                val sc = heroScale
                radial(c, cx, cy, short * 0.40f * sc, 0xFFA279E4.toInt(), heroA * 0.30f)
                val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.FILL
                    shader = LinearGradient(
                        // bottom-left blue → top-right amber — ic_brand_neon axis
                        X(168f), Y(520f), X(572f), Y(54f),
                        intArrayOf(
                            0xFF4A97C1.toInt(),  // blue base (icon bottom)
                            0xFF7085DA.toInt(),  // periwinkle
                            0xFFA279E4.toInt(),  // purple mid
                            0xFFDA7CF9.toInt(),  // orchid
                            0xFFEE5AA6.toInt(),  // pink
                            0xFFF8AC58.toInt()   // amber tip (icon top)
                        ),
                        floatArrayOf(0f, 0.18f, 0.38f, 0.58f, 0.78f, 1f),
                        Shader.TileMode.CLAMP
                    )
                }
                matrix.reset()
                matrix.postScale(sx * sc, sy * sc)
                matrix.postTranslate(cx - 394f * sx * sc, cy - 287f * sy * sc)
                val sv = c.save(); c.concat(matrix)
                body.alpha = (heroA * 255).toInt().coerceIn(0, 255)
                c.drawPath(neonBolt, body)
                body.shader = null
                stroke.color = argb(0xFFFFFFFF.toInt(), heroA * 0.82f)
                stroke.strokeWidth = 4f
                c.drawPath(neonBolt, stroke)
                c.restoreToCount(sv)
            }
        }
    } // end ThemedFxView

    // ============================================================ the Sfx

    /**
     * Ultra-low-volume synthesized crackle (same policy as wip/v1437).
     * Silent by default ("uiSounds"); never requests audio focus.
     */
    object Sfx {

        private var pool: SoundPool? = null
        private var soundId = 0
        private var loading = false

        @JvmStatic
        fun enabled(c: Context): Boolean =
            try { Prefs.get(c).b("uiSounds", false) } catch (t: Throwable) { false }

        @JvmStatic
        fun play(c: Context, mode: Mode) {
            try {
                if (!enabled(c)) return
                val am = c.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
                if (am.ringerMode != AudioManager.RINGER_MODE_NORMAL) return
                val sp = pool ?: SoundPool.Builder()
                    .setMaxStreams(2)
                    .setAudioAttributes(AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                        .build())
                    .build()
                    .also { pool = it }
                if (soundId == 0 && !loading) {
                    loading = true
                    val f = synthCrackle(c, mode)
                    if (f == null) { loading = false; return }
                    sp.setOnLoadCompleteListener { _, _, sid ->
                        if (sid > 0) soundId = sid
                    }
                    sp.load(f.absolutePath, 1)
                }
                if (soundId > 0) sp.play(soundId, 0.10f, 0.10f, 1, 0, 1f)
            } catch (_: Throwable) { }
        }

        private fun synthCrackle(c: Context, mode: Mode): File? {
            return try {
                val sr = 22050
                val n = (sr * 0.090).toInt()
                val rnd = Random(7)
                val seedHz = when (mode) {
                    Mode.STARTUP -> 440.0
                    Mode.NEW_TAB, Mode.TYPED_SEARCH -> 660.0
                    Mode.SHUTDOWN -> 220.0
                }
                val data = ShortArray(n)
                for (i in 0 until n) {
                    val t = i / (n - 1).toDouble()
                    val env = Math.exp(-6.0 * t) * (1.0 - t)
                    val sine = Math.sin(2.0 * Math.PI * seedHz * t * 0.09)
                    val noise = (rnd.nextFloat() * 2.0 - 1.0) * 0.6
                    val v = (sine * 0.45 + noise) * env
                    data[i] = (v * 32767.0 * 0.6).toInt().coerceIn(-32767, 32767).toShort()
                }
                val f = File(c.cacheDir, "bolt-crackle.wav")
                FileOutputStream(f).use { out ->
                    val total = 36 + data.size * 2
                    val hdr = java.nio.ByteBuffer.allocate(44).order(java.nio.ByteOrder.LITTLE_ENDIAN)
                    hdr.put("RIFF".toByteArray()); hdr.putInt(total)
                    hdr.put("WAVE".toByteArray()); hdr.put("fmt ".toByteArray())
                    hdr.putInt(16); hdr.putShort(1); hdr.putShort(1)
                    hdr.putInt(sr); hdr.putInt(sr * 2); hdr.putShort(2); hdr.putShort(16)
                    hdr.put("data".toByteArray()); hdr.putInt(data.size * 2)
                    out.write(hdr.array())
                    val b = java.nio.ByteBuffer.allocate(data.size * 2)
                        .order(java.nio.ByteOrder.LITTLE_ENDIAN)
                    for (s in data) b.putShort(s)
                    out.write(b.array())
                }
                f
            } catch (_: Throwable) { null }
        }
    }
}
