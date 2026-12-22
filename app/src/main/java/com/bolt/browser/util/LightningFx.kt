package com.bolt.browser.util

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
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
import android.view.ViewGroup
import android.view.animation.AccelerateDecelerateInterpolator
import android.view.animation.DecelerateInterpolator
import android.view.animation.LinearInterpolator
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
 * STARTUP, NEW_TAB, TYPED_SEARCH and SHUTDOWN keep the existing lifecycle
 * hooks and sound policy. The selected appIcon is read at playback so the
 * matching themed strike follows every launcher/logo selection.
 */
object LightningFx {

    enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN }

    /** once per process — the startup strike never repeats on warm resumes. */
    private var playedStartup = false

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
                if (mode == Mode.STARTUP) playedStartup = true
                onEnd?.run()
                return
            }
            val decor = activity.window?.decorView as? ViewGroup ?: run {
                if (mode == Mode.STARTUP) playedStartup = true
                onEnd?.run()
                return
            }
            val parent: ViewGroup = try {
                activity.findViewById<ViewGroup>(com.bolt.browser.R.id.fl_root) ?: decor
            } catch (_: Throwable) { decor }
            if (mode == Mode.STARTUP) {
                if (playedStartup) { onEnd?.run(); return }
            }
            val iconId = try { Prefs.get(activity).appIcon().coerceIn(0, 4) } catch (_: Throwable) { 0 }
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
            parent.addView(overlay, ViewGroup.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
            try { parent.bringChildToFront(overlay) } catch (_: Throwable) {}
            Sfx.play(activity, mode)
            val dur = durations[iconId]
            try {
                Diag.log(activity, "fx start ok icon=$iconId ms=$dur native=1")
            } catch (_: Throwable) {}
            overlay.start(dur) {
                try { parent.removeView(overlay) } catch (_: Throwable) {}
                if (mode == Mode.STARTUP) playedStartup = true
                try {
                    Diag.log(activity, "fx finish started=true attempts=1 native=1")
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

        // Shared bolt glyphs (AI Studio paths, unit viewBox)
        private val centerBolt = Path().apply {
            // viewBox 64: M22 7H47L36.5 26.5H50L21.5 57L27.5 33H14.5Z
            moveTo(22f, 7f); lineTo(47f, 7f); lineTo(36.5f, 26.5f)
            lineTo(50f, 26.5f); lineTo(21.5f, 57f); lineTo(27.5f, 33f)
            lineTo(14.5f, 33f); close()
        }
        // Pika tail-bolt (viewBox 110): body + ears simplified to one glyph
        private val pikaBolt = Path().apply {
            moveTo(6f, 68f); lineTo(24f, 68f); lineTo(19f, 52f)
            lineTo(31f, 52f); lineTo(27f, 40f); lineTo(12f, 40f)
            lineTo(15f, 52f); lineTo(4f, 52f); close()
            moveTo(30f, 31f); lineTo(13f, 10f); lineTo(41f, 21f); close()
            moveTo(77f, 29f); lineTo(96f, 9f); lineTo(67f, 20f); close()
            // head ellipse approximated as oval path
            moveTo(15f, 60f)
            cubicTo(15f, 39f, 35f, 23f, 55f, 23f)
            cubicTo(75f, 23f, 95f, 39f, 95f, 60f)
            cubicTo(95f, 81f, 75f, 97f, 55f, 97f)
            cubicTo(35f, 97f, 15f, 81f, 15f, 60f)
            close()
        }
        // Neon prism bolt (viewBox 700x660)
        private val neonBolt = Path().apply {
            moveTo(398f, 54f); lineTo(572f, 54f); lineTo(432f, 272f)
            lineTo(620f, 272f); lineTo(208f, 520f); lineTo(308f, 320f)
            lineTo(168f, 320f); close()
        }
        // Frost ice bolt (viewBox 220x340)
        private val iceBolt = Path().apply {
            moveTo(74f, 28f); lineTo(156f, 28f); lineTo(122f, 138f)
            lineTo(176f, 138f); lineTo(76f, 318f); lineTo(98f, 182f)
            lineTo(40f, 182f); close()
        }

        // Wizard main zigzag path (viewBox 1000, diagonal from lower-left energy)
        private val wizMain = Path().apply {
            moveTo(140f, 820f)
            lineTo(320f, 640f)
            lineTo(250f, 640f)
            lineTo(430f, 420f)
            lineTo(360f, 420f)
            lineTo(560f, 180f)
        }
        private val wizFork1 = Path().apply {
            moveTo(320f, 640f); lineTo(480f, 700f); lineTo(430f, 560f)
        }
        private val wizFork2 = Path().apply {
            moveTo(430f, 420f); lineTo(600f, 470f); lineTo(540f, 340f)
        }

        // Sparks for center theme
        private val sparks = Array(12) { FloatArray(4) } // angle, distFrac, len, delay01
        private val snow = Array(16) { FloatArray(5) }   // x0, y0, dx, dy, rot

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
            for (n in snow) {
                n[0] = rnd.nextFloat()
                n[1] = -0.05f - rnd.nextFloat() * 0.15f
                n[2] = (rnd.nextFloat() - 0.5f) * 0.35f
                n[3] = 0.55f + rnd.nextFloat() * 0.7f
                n[4] = rnd.nextFloat() * 360f
            }
        }

        override fun onDetachedFromWindow() {
            try { animator?.cancel() } catch (_: Throwable) {}
            animator = null
            main.removeCallbacksAndMessages(null)
            super.onDetachedFromWindow()
        }

        fun start(durationMs: Long, onDone: () -> Unit) {
            val dur = Motion.ms(context, durationMs).coerceAtLeast(400L)
            ValueAnimator.ofFloat(0f, 1f).apply {
                this.duration = dur
                interpolator = when (mode) {
                    Mode.SHUTDOWN -> AccelerateDecelerateInterpolator()
                    else -> DecelerateInterpolator()
                }
                addUpdateListener {
                    progress = it.animatedValue as Float
                    invalidate()
                }
                addListener(object : AnimatorListenerAdapter() {
                    override fun onAnimationEnd(animation: Animator) = onDone()
                })
                animator = this
                start()
            }
            // First-frame paint log (the field signal that used to be "none")
            main.post {
                try {
                    Diag.log(context, "fx paint native icon=$iconId p=0")
                } catch (_: Throwable) {}
            }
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

        private fun easeInOut(t: Float): Float {
            val p = t.coerceIn(0f, 1f)
            return if (p < 0.5f) 2f * p * p else 1f - (-2f * p + 2f).let { it * it } / 2f
        }

        private fun seg(p: Float, a: Float, b: Float): Float =
            ((p - a) / (b - a).coerceAtLeast(1e-6f)).coerceIn(0f, 1f)

        private fun argb(color: Int, alphaF: Float): Int {
            val a = (alphaF.coerceIn(0f, 1f) * 255f).toInt()
            return (a shl 24) or (color and 0x00FFFFFF)
        }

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

        private fun drawPathScaled(
            c: Canvas, path: Path, cx: Float, cy: Float,
            unit: Float, scale: Float, deg: Float, alphaF: Float, paint: Paint
        ) {
            if (alphaF <= 0f || scale <= 0f) return
            paint.alpha = (alphaF * 255f).toInt().coerceIn(0, 255)
            matrix.reset()
            matrix.postScale(scale, scale)
            if (deg != 0f) matrix.postRotate(deg, cx, cy)
            matrix.postTranslate(cx - unit * 0.5f * scale, cy - unit * 0.5f * scale)
            val save = c.save()
            c.concat(matrix)
            c.drawPath(path, paint)
            c.restoreToCount(save)
        }

        // ------------------------------------------------------ icon 0 BOLT

        private fun drawCenter(c: Canvas, w: Float, h: Float) {
            val cx = w * 0.5f
            val cy = h * 0.5f
            val short = min(w, h)
            val p = progress

            // veil: dark blue radial (bolt-center-veil)
            val veilA = when {
                p < 0.12f -> p / 0.12f
                p < 0.78f -> 1f
                else -> 1f - seg(p, 0.78f, 1f)
            }
            radial(c, cx, cy, short * 0.70f, 0xFF38BDF8.toInt(), veilA * 0.24f)
            radial(c, cx, cy, short * 0.95f, 0xFF080D1A.toInt(), veilA * 0.55f)

            // expanding ring (bolt-center-ring)
            val ringP = easeOut(seg(p, 0.08f, 0.70f))
            val ringR = short * (0.14f + 0.22f * ringP)
            val ringA = veilA * (1f - ringP * 0.55f)
            if (ringA > 0.02f) {
                stroke.color = argb(0xFF7DD3FC.toInt(), ringA * 0.7f)
                stroke.strokeWidth = 2.5f
                c.drawCircle(cx, cy, ringR, stroke)
                radial(c, cx, cy, ringR * 1.15f, 0xFF2563EB.toInt(), ringA * 0.25f)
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

            // glow under glyph
            radial(c, cx, cy, short * 0.28f * zoom, 0xFF38BDF8.toInt(), fade * 0.45f)

            // glyph: white→sky→blue gradient via layered fills
            val unit = short * 0.42f * zoom  // 64-unit box height≈ glyph
            val scale = unit / 64f
            // outer glow
            fill.shader = null
            drawPathScaled(c, centerBolt, cx, cy, 64f, scale * 1.12f, 0f, fade * 0.35f,
                Paint(fill).apply { color = 0xFF38BDF8.toInt() })
            // body
            val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.FILL
                shader = LinearGradient(
                    cx - unit * 0.3f, cy - unit * 0.3f,
                    cx + unit * 0.3f, cy + unit * 0.3f,
                    0xFFFFFFFF.toInt(), 0xFF2563EB.toInt(),
                    Shader.TileMode.CLAMP
                )
                alpha = (fade * 255).toInt().coerceIn(0, 255)
            }
            matrix.reset()
            matrix.postScale(scale, scale)
            matrix.postTranslate(cx - 32f * scale, cy - 32f * scale)
            val sv = c.save(); c.concat(matrix)
            c.drawPath(centerBolt, body)
            c.restoreToCount(sv)
            body.shader = null
        }

        // ------------------------------------------------------ icon 1 PIKA

        private fun drawPika(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // ground glow (bolt-pika-glow)
            val glowA = when {
                p < 0.16f -> p / 0.16f
                p < 0.80f -> 1f
                else -> 1f - seg(p, 0.80f, 1f)
            }
            radial(c, w * 0.5f, h * 0.78f, w * 0.55f, 0xFFFACC15.toInt(), glowA * 0.30f)

            // track: speed lines + sparkles translating left→right (bolt-pika-track)
            val trackT = p
            val trackX = (-0.34f + 1.56f * trackT) * w
            val trackY = h * 0.72f + sin(trackT * Math.PI * 2.2).toFloat() * h * 0.04f
            val trackA = when {
                trackT < 0.10f -> trackT / 0.10f
                trackT > 0.90f -> 1f - (trackT - 0.90f) / 0.10f
                else -> 1f
            }
            if (trackA > 0.02f) {
                stroke.strokeCap = Paint.Cap.ROUND
                // three yellow speed lines
                stroke.color = argb(0xFFFACC15.toInt(), trackA * 0.88f)
                stroke.strokeWidth = short * 0.012f
                c.drawLine(trackX - short * 0.28f, trackY - short * 0.04f,
                    trackX + short * 0.10f, trackY - short * 0.04f, stroke)
                c.drawLine(trackX - short * 0.22f, trackY,
                    trackX + short * 0.16f, trackY, stroke)
                c.drawLine(trackX - short * 0.30f, trackY + short * 0.04f,
                    trackX + short * 0.06f, trackY + short * 0.04f, stroke)
                stroke.color = argb(0xFFFEF08A.toInt(), trackA * 0.82f)
                stroke.strokeWidth = short * 0.007f
                c.drawLine(trackX - short * 0.18f, trackY - short * 0.015f,
                    trackX + short * 0.12f, trackY - short * 0.015f, stroke)
                // sparkle stars
                fill.color = argb(0xFFFEF08A.toInt(), trackA)
                c.drawCircle(trackX + short * 0.08f, trackY - short * 0.07f, short * 0.012f, fill)
                fill.color = argb(0xFFFDE047.toInt(), trackA)
                c.drawCircle(trackX - short * 0.10f, trackY + short * 0.06f, short * 0.010f, fill)
            }

            // spinning pika bolt (bolt-pika-spin) riding the track
            if (trackA > 0.02f) {
                val deg = -20f + 760f * easeInOut(trackT)
                val unit = short * 0.34f
                val scale = unit / 110f
                // drop shadow glow
                radial(c, trackX + unit * 0.15f, trackY + unit * 0.1f, unit * 0.55f,
                    0xFFFACC15.toInt(), trackA * 0.45f)
                val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.FILL
                    color = 0xFFFACC15.toInt()
                    alpha = (trackA * 255).toInt().coerceIn(0, 255)
                }
                val outline = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.STROKE
                    color = 0xFF292524.toInt()
                    strokeWidth = 3.3f * scale
                    strokeJoin = Paint.Join.ROUND
                    alpha = (trackA * 255).toInt().coerceIn(0, 255)
                }
                matrix.reset()
                matrix.postScale(scale, scale)
                matrix.postRotate(deg, trackX, trackY)
                matrix.postTranslate(trackX - 55f * scale, trackY - 55f * scale)
                val sv = c.save(); c.concat(matrix)
                c.drawPath(pikaBolt, body)
                c.drawPath(pikaBolt, outline)
                c.restoreToCount(sv)
            }
        }

        // --------------------------------------------------- icon 2 WIZARD

        private fun drawWizard(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // gold/purple wash (bolt-wand-glow)
            val washA = when {
                p < 0.20f -> p / 0.20f
                p < 0.72f -> 1f - 0.15f * seg(p, 0.20f, 0.72f)
                else -> 0.85f * (1f - seg(p, 0.72f, 1f))
            }
            radial(c, w * 0.32f, h * 0.68f, short * 0.55f, 0xFFFBBF24.toInt(), washA * 0.28f)
            radial(c, w * 0.40f, h * 0.55f, short * 0.70f, 0xFF4C1D95.toInt(), washA * 0.20f)

            // stroke-draw: main gold path draws on then fades (bolt-stroke-draw)
            val drawP = easeOut(seg(p, 0.16f, 0.42f))
            val drawFade = when {
                p < 0.16f -> 0f
                p < 0.66f -> 1f
                else -> 1f - seg(p, 0.66f, 0.95f)
            }
            if (drawP > 0.01f && drawFade > 0.02f) {
                // measure path length roughly via path measure
                val pm = android.graphics.PathMeasure(wizMain, false)
                val total = pm.length
                val shown = total * drawP
                val partial = Path()
                pm.getSegment(0f, shown, partial, true)

                stroke.strokeCap = Paint.Cap.ROUND
                // soft wide gold
                stroke.color = argb(0xFFFBBF24.toInt(), drawFade * 0.52f)
                stroke.strokeWidth = short * 0.028f
                c.drawPath(partial, stroke)
                // bright cream core
                stroke.color = argb(0xFFFFFBEB.toInt(), drawFade)
                stroke.strokeWidth = short * 0.008f
                c.drawPath(partial, stroke)

                // forks draw slightly later
                val forkP = easeOut(seg(p, 0.24f, 0.50f))
                if (forkP > 0.02f) {
                    for (fork in listOf(wizFork1, wizFork2)) {
                        val fm = android.graphics.PathMeasure(fork, false)
                        val fp = Path()
                        fm.getSegment(0f, fm.length * forkP, fp, true)
                        stroke.color = argb(0xFFF59E0B.toInt(), drawFade * 0.85f)
                        stroke.strokeWidth = short * 0.014f
                        c.drawPath(fp, stroke)
                    }
                }
            }

            // wand sweep (bolt-wand-sweep): enters from lower-left, settles, exits
            val wand: Float // 0 offscreen → 1 on screen → 0 out
            val wandRot: Float
            val wandScale: Float
            when {
                p < 0.20f -> {
                    val t = easeOut(p / 0.20f)
                    wand = t
                    wandRot = -32f * (1f - t)
                    wandScale = 0.92f + 0.08f * t
                }
                p < 0.74f -> {
                    val t = seg(p, 0.20f, 0.74f)
                    wand = 1f
                    wandRot = 6f * sin(t * Math.PI).toFloat()
                    wandScale = 1f + 0.03f * sin(t * Math.PI).toFloat()
                }
                else -> {
                    val t = easeOut(seg(p, 0.74f, 1f))
                    wand = 1f - t
                    wandRot = -22f * t
                    wandScale = 0.90f
                }
            }
            if (wand > 0.02f) {
                // wand geometry: bottom-left → mid, matching the icon's diagonal
                val tipX = w * 0.42f
                val tipY = h * 0.48f
                val baseX = w * 0.12f
                val baseY = h * 0.88f
                val dx = tipX - baseX
                val dy = tipY - baseY
                // enter offset along the diagonal
                val enter = (1f - wand)
                val ox = -dx * 0.45f * enter - short * 0.05f * enter
                val oy = dy * 0.35f * enter + short * 0.08f * enter
                val bX = baseX + ox
                val bY = baseY + oy
                val tX = tipX + ox
                val tY = tipY + oy

                val wandAlpha = wand
                // shadow stick
                stroke.strokeCap = Paint.Cap.ROUND
                stroke.color = argb(0xFF180A06.toInt(), wandAlpha * 0.45f)
                stroke.strokeWidth = short * 0.048f * wandScale
                c.drawLine(bX + 4f, bY + 6f, tX + 4f, tY + 6f, stroke)
                // gradient stick: dark brown → copper
                val stick = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.STROKE
                    strokeCap = Paint.Cap.ROUND
                    strokeWidth = short * 0.040f * wandScale
                    shader = LinearGradient(bX, bY, tX, tY,
                        0xFF2B140C.toInt(), 0xFFC47A3C.toInt(), Shader.TileMode.CLAMP)
                    alpha = (wandAlpha * 255).toInt().coerceIn(0, 255)
                }
                c.drawLine(bX, bY, tX, tY, stick)
                stick.shader = null
                // gold bands
                stroke.color = argb(0xFFD4A017.toInt(), wandAlpha)
                stroke.strokeWidth = short * 0.044f * wandScale
                for (f in floatArrayOf(0.38f, 0.58f)) {
                    val bx = bX + dx * f * wandScale
                    val by = bY + dy * f * wandScale
                    val nx = -dy; val ny = dx
                    val nl = kotlin.math.sqrt(nx * nx + ny * ny).coerceAtLeast(1f)
                    val hx = nx / nl * short * 0.020f
                    val hy = ny / nl * short * 0.020f
                    c.drawLine(bx - hx, by - hy, bx + hx, by + hy, stroke)
                }
                // white orb at tip (bolt-wand-orb) — pulses mid-run
                val orbP = seg(p, 0.22f, 0.62f)
                val orbScale = when {
                    p < 0.22f -> 0.25f
                    orbP < 0.35f -> 0.25f + (1.22f - 0.25f) * easeOut(orbP / 0.35f)
                    orbP < 0.75f -> 1.22f - 0.27f * seg(orbP, 0.35f, 0.75f)
                    else -> 0.95f - 0.75f * seg(orbP, 0.75f, 1f)
                }
                val orbA = when {
                    p < 0.22f -> 0f
                    p < 0.70f -> wandAlpha
                    else -> wandAlpha * (1f - seg(p, 0.70f, 0.92f))
                }
                if (orbA > 0.03f && orbScale > 0.05f) {
                    val or = short * 0.07f * orbScale
                    radial(c, tX, tY, or * 2.2f, 0xFFF59E0B.toInt(), orbA * 0.7f)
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

            // sky gradient veil (bolt-frost-sky)
            val skyA = when {
                p < 0.16f -> p / 0.16f
                p < 0.74f -> 1f - 0.08f * seg(p, 0.16f, 0.74f)
                else -> 0.92f * (1f - seg(p, 0.74f, 1f))
            }
            fill.shader = LinearGradient(
                0f, 0f, 0f, h,
                intArrayOf(
                    argb(0xFF080E1C.toInt(), skyA * 0.82f),
                    argb(0xFF0F203A.toInt(), skyA * 0.58f),
                    argb(0xFF1C4A74.toInt(), skyA * 0.34f),
                    argb(0xFFBAE6FD.toInt(), skyA * 0.28f)
                ),
                floatArrayOf(0f, 0.42f, 0.76f, 1f),
                Shader.TileMode.CLAMP
            )
            c.drawRect(0f, 0f, w, h, fill)
            fill.shader = null

            // flash at top (bolt-frost-flash)
            val flash = when {
                p < 0.26f -> 0f
                p < 0.36f -> seg(p, 0.26f, 0.36f)
                p < 0.46f -> 1f - 0.7f * seg(p, 0.36f, 0.46f)
                p < 0.72f -> 0.3f + 0.55f * sin(seg(p, 0.46f, 0.72f) * Math.PI).toFloat()
                else -> 0.3f * (1f - seg(p, 0.72f, 1f))
            }
            if (flash > 0.02f) {
                radial(c, w * 0.5f, h * 0.18f, short * 0.65f, 0xFFE0F2FE.toInt(), flash * 0.55f)
            }

            // clouds band (bolt-frost-clouds) — two soft arcs drifting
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
                fill.shader = LinearGradient(0f, cloudDy, 0f, h * 0.30f + cloudDy,
                    0xFF1E293B.toInt(), 0xFF334155.toInt(), Shader.TileMode.CLAMP)
                fill.alpha = (cloudA * 235).toInt().coerceIn(0, 255)
                val cloudPath = Path().apply {
                    moveTo(-20f, cloudDy)
                    lineTo(w + 20f, cloudDy)
                    lineTo(w + 20f, h * 0.14f + cloudDy)
                    cubicTo(w * 0.85f, h * 0.20f + cloudDy, w * 0.75f, h * 0.13f + cloudDy,
                        w * 0.62f, h * 0.17f + cloudDy)
                    cubicTo(w * 0.50f, h * 0.22f + cloudDy, w * 0.40f, h * 0.14f + cloudDy,
                        w * 0.28f, h * 0.18f + cloudDy)
                    cubicTo(w * 0.15f, h * 0.23f + cloudDy, w * 0.08f, h * 0.16f + cloudDy,
                        -20f, h * 0.15f + cloudDy)
                    close()
                }
                c.drawPath(cloudPath, fill)
                fill.shader = null
                fill.alpha = 255
            }

            // peaks (bolt-frost-peaks)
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
            if (peakA > 0.03f) {
                fill.color = argb(0xFF1E293B.toInt(), peakA)
                val far = Path().apply {
                    moveTo(0f, h + peakDy)
                    lineTo(0f, h * 0.66f + peakDy)
                    lineTo(w * 0.12f, h * 0.58f + peakDy)
                    lineTo(w * 0.24f, h * 0.64f + peakDy)
                    lineTo(w * 0.40f, h * 0.50f + peakDy)
                    lineTo(w * 0.55f, h * 0.60f + peakDy)
                    lineTo(w * 0.70f, h * 0.46f + peakDy)
                    lineTo(w * 0.85f, h * 0.58f + peakDy)
                    lineTo(w, h * 0.54f + peakDy)
                    lineTo(w, h + peakDy)
                    close()
                }
                c.drawPath(far, fill)
                fill.color = argb(0xFF0F172A.toInt(), peakA)
                val near = Path().apply {
                    moveTo(0f, h + peakDy)
                    lineTo(0f, h * 0.78f + peakDy)
                    lineTo(w * 0.18f, h * 0.70f + peakDy)
                    lineTo(w * 0.36f, h * 0.76f + peakDy)
                    lineTo(w * 0.55f, h * 0.68f + peakDy)
                    lineTo(w * 0.78f, h * 0.74f + peakDy)
                    lineTo(w, h * 0.70f + peakDy)
                    lineTo(w, h + peakDy)
                    close()
                }
                c.drawPath(near, fill)
                // snow caps
                fill.color = argb(0xFFE0F2FE.toInt(), peakA * 0.9f)
                c.drawCircle(w * 0.40f, h * 0.50f + peakDy, short * 0.03f, fill)
                c.drawCircle(w * 0.70f, h * 0.46f + peakDy, short * 0.035f, fill)
            }

            // ice bolt drop (bolt-frost-icebolt)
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
                    iceY = 0f; iceScale = 1.03f - 0.03f * seg(iceP, 0.28f, 0.40f); iceA = 0.88f + 0.12f * seg(iceP, 0.28f, 0.40f)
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
                val unitH = short * 0.55f * iceScale
                val scale = unitH / 340f
                val cx = w * 0.5f
                val cy = h * 0.48f + iceY
                radial(c, cx, cy, unitH * 0.55f, 0xFF7DD3FC.toInt(), iceA * 0.40f)
                val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.FILL
                    shader = LinearGradient(
                        cx - unitH * 0.2f, cy - unitH * 0.4f,
                        cx + unitH * 0.2f, cy + unitH * 0.4f,
                        0xFFFFFFFF.toInt(), 0xFF38BDF8.toInt(), Shader.TileMode.CLAMP
                    )
                    alpha = (iceA * 255).toInt().coerceIn(0, 255)
                }
                matrix.reset()
                matrix.postScale(scale, scale)
                matrix.postTranslate(cx - 110f * scale, cy - 170f * scale)
                val sv = c.save(); c.concat(matrix)
                c.drawPath(iceBolt, body)
                // white crest
                body.shader = null
                body.color = 0xFFFFFFFF.toInt()
                body.alpha = (iceA * 230).toInt().coerceIn(0, 255)
                val crest = Path().apply {
                    moveTo(66f, 30f); lineTo(164f, 30f)
                    cubicTo(140f, 45f, 100f, 45f, 66f, 30f); close()
                }
                c.drawPath(crest, body)
                c.restoreToCount(sv)
                body.shader = null
            }

            // snowflakes (bolt-snowflake-fall)
            if (p > 0.10f && p < 0.95f) {
                fill.color = argb(0xFFE0F2FE.toInt(), 0.85f)
                val fall = seg(p, 0.10f, 0.95f)
                for (n in snow) {
                    val life = ((fall - n[1] * 0.2f) / 0.8f).coerceIn(0f, 1f)
                    if (life <= 0f) continue
                    val sx = (n[0] + n[2] * life) * w
                    val sy = (n[1] + 0.15f + n[3] * life) * h
                    val a = when {
                        life < 0.18f -> life / 0.18f
                        life > 0.76f -> 1f - (life - 0.76f) / 0.24f
                        else -> 1f
                    }
                    fill.alpha = (a * 220).toInt().coerceIn(0, 255)
                    val r = short * 0.012f * (0.7f + 0.4f * (1f - life))
                    c.drawCircle(sx, sy, r, fill)
                }
                fill.alpha = 255
            }
        }

        // ---------------------------------------------------- icon 4 NEON

        private fun drawNeon(c: Canvas, w: Float, h: Float) {
            val p = progress
            val short = min(w, h)

            // prism wash (bolt-prism-wash)
            val washA = when {
                p < 0.22f -> p / 0.22f
                p < 0.72f -> 1f - 0.16f * seg(p, 0.22f, 0.72f)
                else -> 0.84f * (1f - seg(p, 0.72f, 1f))
            }
            radial(c, w * 0.52f, h * 0.48f, short * 0.70f, 0xFFC084FC.toInt(), washA * 0.24f)
            radial(c, w * 0.28f, h * 0.76f, short * 0.50f, 0xFF22D3EE.toInt(), washA * 0.18f)
            radial(c, w * 0.30f, h * 0.72f, short * 0.35f, 0xFFFFFFFF.toInt(), washA * 0.16f)

            // scale SVG 700x660 to fit
            val box = min(w * 0.90f, h * 0.86f)
            val sx = box / 700f
            val sy = box / 660f
            val ox = (w - 700f * sx) * 0.5f
            val oy = (h - 660f * sy) * 0.5f
            fun X(v: Float): Float = ox + v * sx
            fun Y(v: Float): Float = oy + v * sy

            // beam (bolt-prism-beam)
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

            // prism fan (bolt-prism-fan)
            val fanP = easeOut(seg(p, 0.16f, 0.36f))
            val fanA = when {
                p < 0.16f -> 0f
                p < 0.74f -> 0.92f - 0.20f * seg(p, 0.36f, 0.74f)
                else -> 0.72f * (1f - seg(p, 0.74f, 1f))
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
                fanTri(355f, 280f, 295f, 392f, 0xFF22D3EE.toInt(), 0.22f / 0.92f)
                fanTri(510f, 255f, 365f, 380f, 0xFFE879F9.toInt(), 0.19f / 0.92f)
                fanTri(575f, 145f, 430f, 305f, 0xFFFDE047.toInt(), 0.13f / 0.92f)
            }

            // hero neon bolt (bolt-neon-hero)
            val heroP = p
            val heroScale: Float
            val heroA: Float
            val heroDx: Float
            val heroDy: Float
            when {
                heroP < 0.18f -> { heroScale = 0.16f; heroA = 0f; heroDx = 0f; heroDy = 0f }
                heroP < 0.36f -> {
                    val t = easeOut(seg(heroP, 0.18f, 0.36f))
                    heroScale = 0.16f + 0.85f * t
                    heroA = t
                    heroDx = 0f; heroDy = 0f
                }
                heroP < 0.54f -> {
                    heroScale = 1.01f + 0.03f * seg(heroP, 0.36f, 0.54f)
                    heroA = 1f; heroDx = 0f; heroDy = 0f
                }
                heroP < 0.74f -> {
                    heroScale = 1.04f - 0.04f * seg(heroP, 0.54f, 0.74f)
                    heroA = 0.96f; heroDx = 0f; heroDy = 0f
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
                // bloom
                radial(c, cx, cy, short * 0.40f * sc, 0xFFE879F9.toInt(), heroA * 0.35f)
                val body = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    style = Paint.Style.FILL
                    shader = LinearGradient(
                        X(168f), Y(520f), X(572f), Y(54f),
                        intArrayOf(
                            0xFF22D3EE.toInt(),
                            0xFF818CF8.toInt(),
                            0xFFE879F9.toInt(),
                            0xFFF43F5E.toInt(),
                            0xFFFDE047.toInt()
                        ),
                        floatArrayOf(0f, 0.28f, 0.56f, 0.80f, 1f),
                        Shader.TileMode.CLAMP
                    )
                    alpha = (heroA * 255).toInt().coerceIn(0, 255)
                }
                matrix.reset()
                matrix.postScale(sx * sc, sy * sc)
                matrix.postTranslate(
                    cx - 400f * sx * sc + heroDx * 0f,
                    cy - 290f * sy * sc
                )
                // re-center properly: path center ~ (400, 290) in SVG units
                matrix.reset()
                matrix.postScale(sx * sc, sy * sc)
                matrix.postTranslate(cx - 394f * sx * sc, cy - 287f * sy * sc)
                val sv = c.save(); c.concat(matrix)
                c.drawPath(neonBolt, body)
                // white edge
                body.shader = null
                stroke.color = argb(0xFFFFFFFF.toInt(), heroA * 0.82f)
                stroke.strokeWidth = 4f
                c.drawPath(neonBolt, stroke)
                c.restoreToCount(sv)
                body.shader = null
            }

            // prism body base (small glass triangle bottom-left)
            val bodyP = easeOut(seg(p, 0.18f, 0.32f))
            val bodyA = when {
                p < 0.18f -> 0f
                p < 0.72f -> 1f
                else -> 1f - seg(p, 0.72f, 1f)
            }
            if (bodyP > 0.02f && bodyA > 0.03f) {
                val cx = X(152f); val cy = Y(528f)
                val sc = (0.65f + 0.39f * bodyP) * 1f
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
                c.restoreToCount(sv)
                fill.shader = null
                fill.alpha = 255
            }
        }
    }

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
