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
import android.view.animation.AccelerateInterpolator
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
 * LightningFx.play drives STARTUP, NEW_TAB, TYPED_SEARCH and SHUTDOWN; lifecycle
 * hooks and sound policy. The selected appIcon is read at playback so the
 * matching themed strike follows every launcher/logo selection.
 */
object LightningFx {

    enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN, TICK }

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
            // beta53 — pacing: open keeps the full beat; close is a
            // measured farewell (not a snap); in-app strikes are readable
            // again (the 620ms cap felt rushed).
            val dur = when (mode) {
                Mode.STARTUP -> durations[iconId]
                // the Neon exit has four legible stages (thunder, rays, beam,
                // prism) and needs more than the usual 70%
                Mode.SHUTDOWN -> if (iconId == 4) 1900L
                    else (durations[iconId] * 0.70f).toLong().coerceAtLeast(650L)
                Mode.NEW_TAB, Mode.TYPED_SEARCH -> minOf(durations[iconId], 980L)
                // v1.4.37-beta85 (P1-A): the TICK detent mode never reaches
                // the VISUAL strike (Sfx.play answers it above; this overlay
                // path is the crackle family's own) — the branch exists so
                // the when stays exhaustive over the grown enum.
                Mode.TICK -> 0L
            }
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
        /** 1:1 AI Studio scenes (Frost, Neon Prism). */
        private val studio = StudioFx(resources.displayMetrics.density)
        /** Neon open/close: the launcher icon formed out of refracted light. */
        private val neonLight = NeonLightFx()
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

        // Sparks for center theme
        private val sparks = Array(12) { FloatArray(4) } // angle, distFrac, len, delay01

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
                // Frost/Prism carry the source's own per-keyframe easing, so
                // their clock must be linear; the other three keep theirs.
                interpolator = when {
                    iconId >= 3 -> LinearInterpolator()
                    // Pika's farewell carries its own easing per stage
                    iconId == 1 && mode == Mode.SHUTDOWN -> LinearInterpolator()
                    mode == Mode.SHUTDOWN -> AccelerateInterpolator()
                    mode == Mode.STARTUP -> DecelerateInterpolator()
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
            // beta52 — THREE CATEGORIES (field: open = joyful embrace,
            // close = sad farewell that may cover the page, rest = quick
            // overlay that must NOT hide the background).
            when (mode) {
                Mode.STARTUP -> drawOpenEmbrace(canvas, w, h)
                Mode.SHUTDOWN -> drawCloseFarewell(canvas, w, h)
                else -> {
                    // in-app: themed beat + a short PER-ICON motif so
                    // new-tab / typed-search never read as the same strike
                    drawTheme(canvas, w, h)
                    drawInAppMotif(canvas, w, h)
                }
            }
        }

        /** brief unique flourish for NEW_TAB / TYPED_SEARCH (quick overlay). */
        private fun drawInAppMotif(c: Canvas, w: Float, h: Float) {
            val p = progress.coerceIn(0f, 1f)
            if (p < 0.15f || p > 0.92f) return
            val t = (p - 0.15f) / 0.77f
            when (iconId) {
                0 -> { // expanding electric ring
                    val a = (1f - t).coerceIn(0f, 1f) * 0.75f
                    stroke.color = argb(iconAccent, a)
                    stroke.strokeWidth = 3.5f
                    c.drawCircle(w * 0.5f, h * 0.5f, min(w, h) * (0.10f + t * 0.38f), stroke)
                }
                1 -> { // twin horizontal sparks
                    val a = (1f - t).coerceIn(0f, 1f) * 0.7f
                    stroke.color = argb(iconAccent, a)
                    stroke.strokeWidth = 3f
                    val y1 = h * 0.38f
                    val y2 = h * 0.62f
                    val x0 = w * 0.5f - w * 0.28f * t
                    val x1 = w * 0.5f + w * 0.28f * t
                    c.drawLine(x0, y1, x1, y1, stroke)
                    c.drawLine(x0, y2, x1, y2, stroke)
                }
                2 -> { // gold sparkle burst
                    val a = (1f - t).coerceIn(0f, 1f)
                    stroke.color = argb(iconAccent, a * 0.85f)
                    stroke.strokeWidth = 2.5f
                    val ang0 = t * 6f
                    for (i in 0 until 6) {
                        val ang = ang0 + i * (Math.PI.toFloat() / 3f)
                        val r0 = min(w, h) * 0.10f
                        val r1 = min(w, h) * (0.16f + 0.20f * t)
                        c.drawLine(
                            w * 0.5f + cos(ang) * r0, h * 0.5f + sin(ang) * r0,
                            w * 0.5f + cos(ang) * r1, h * 0.5f + sin(ang) * r1,
                            stroke)
                    }
                }
                3 -> { // frost: icy vertical shimmer bar
                    val a = (1f - t).coerceIn(0f, 1f) * 0.45f
                    fill.shader = null
                    fill.color = argb(iconAccent, a)
                    val bw = w * 0.03f
                    val cx = w * 0.5f + (t - 0.5f) * w * 0.5f
                    c.drawRect(cx - bw, 0f, cx + bw, h, fill)
                }
                else -> { // neon: diagonal pulse slash
                    val a = (1f - t).coerceIn(0f, 1f) * 0.75f
                    stroke.color = argb(iconAccent, a)
                    stroke.strokeWidth = 4.5f
                    val off = (t - 0.5f) * w * 0.4f
                    c.drawLine(w * 0.2f + off, h * 0.15f, w * 0.8f + off, h * 0.85f, stroke)
                }
            }
        }

        /** the five themed scenes (unchanged art — mode only wraps them). */
        private fun drawTheme(c: Canvas, w: Float, h: Float) {
            when (iconId) {
                0 -> drawCenter(c, w, h)
                1 -> drawPika(c, w, h)
                2 -> drawWizard(c, w, h)
                3 -> {
                    // beta53 — frost open/close run their own choreography
                    // (mountains up / clouds merge / bolt down; reverse on
                    // close). LIVE keeps the original Studio beat.
                    val fm = when (mode) {
                        Mode.STARTUP -> StudioFx.MODE_OPEN
                        Mode.SHUTDOWN -> StudioFx.MODE_CLOSE
                        else -> StudioFx.MODE_LIVE
                    }
                    studio.frost(c, w, h, progress * durations[3], fm)
                }
                else -> neonLight.draw(c, w, h, progress, 1f)
            }
        }

        // ---- beta54 — opaque icon-theme bg ↔ Bolt app theme + per-icon
        // motion personalities (open / close / in-app must not feel same) ----
        /** the selected launcher's flat brand colour (adaptive-icon bg). */
        private val iconThemeBg = when (iconId) {
            0 -> 0xFF4598F2.toInt()  // bolt default blue
            1 -> 0xFFFCDF53.toInt()  // pika yellow
            2 -> 0xFF2B1935.toInt()  // wizard plum
            3 -> 0xFF1B2637.toInt()  // frost navy
            else -> 0xFF5A282E.toInt() // neon wine
        }
        /** Bolt's own runtime theme surface (the destination of the crossfade). */
        private val boltAppBg = try {
            if (incognito) ZenTokens.elevated(context) else ZenTokens.card(context)
        } catch (_: Throwable) { 0xFF12141A.toInt() }
        private val iconAccent = when (iconId) {
            0 -> 0xFF7DD3FC.toInt()
            1 -> 0xFFFDE047.toInt()
            2 -> 0xFFFBBF24.toInt()
            3 -> 0xFFBAE6FD.toInt()
            else -> 0xFF22D3EE.toInt()
        }
        private fun mix(a: Int, b: Int, t: Float): Int {
            val u = t.coerceIn(0f, 1f)
            val ia = 255
            val ar = (a shr 16) and 0xFF; val ag = (a shr 8) and 0xFF; val ab = a and 0xFF
            val br = (b shr 16) and 0xFF; val bg = (b shr 8) and 0xFF; val bb = b and 0xFF
            val r = (ar + (br - ar) * u).toInt()
            val g = (ag + (bg - ag) * u).toInt()
            val bl = (ab + (bb - ab) * u).toInt()
            return (ia shl 24) or (r shl 16) or (g shl 8) or bl
        }
        /** opaque page cover: icon brand → Bolt theme → clear (open). */
        private fun openOpaqueBg(p: Float): Int {
            // 0–10% solid icon colour; 10–38% crossfade to Bolt theme;
            // 38–82% hold Bolt theme; 82–100% fade out to reveal the page
            return when {
                p < 0.10f -> iconThemeBg
                p < 0.38f -> mix(iconThemeBg, boltAppBg, (p - 0.10f) / 0.28f)
                p < 0.82f -> boltAppBg
                else -> {
                    val a = (1f - (p - 0.82f) / 0.18f).coerceIn(0f, 1f)
                    (boltAppBg and 0x00FFFFFF) or ((a * 255f).toInt() shl 24)
                }
            }
        }
        /** opaque cover reverse: Bolt theme → icon brand → clear (close). */
        private fun closeOpaqueBg(p: Float): Int {
            // 0–18% fade IN Bolt theme; 18–55% crossfade to icon colour;
            // 55–88% hold icon colour; 88–100% fade out
            return when {
                p < 0.18f -> {
                    val a = (p / 0.18f).coerceIn(0f, 1f)
                    (boltAppBg and 0x00FFFFFF) or ((a * 255f).toInt() shl 24)
                }
                p < 0.55f -> mix(boltAppBg, iconThemeBg, (p - 0.18f) / 0.37f)
                p < 0.88f -> iconThemeBg
                else -> {
                    val a = (1f - (p - 0.88f) / 0.12f).coerceIn(0f, 1f)
                    (iconThemeBg and 0x00FFFFFF) or ((a * 255f).toInt() shl 24)
                }
            }
        }

        /** The launcher icon's own night sky: light only reads on the dark. */
        private fun drawNeonCover(c: Canvas, w: Float, h: Float, a: Float) {
            if (a <= 0.004f) return
            fill.shader = LinearGradient(0f, 0f, w, h,
                    0xFF050711.toInt(), 0xFF120926.toInt(), Shader.TileMode.CLAMP)
            fill.alpha = (a * 255f).toInt().coerceIn(0, 255)
            c.drawRect(0f, 0f, w, h, fill)
            fill.shader = null
            fill.alpha = 255
        }

        /**
         * PIKA close: hops in, waves goodbye, crouches, then zips off to the
         * right leaving afterimages and a few sparks.
         */
        private fun drawPikaFarewell(c: Canvas, w: Float, h: Float, p: Float) {
            val bg = closeOpaqueBg(p)
            if ((bg ushr 24) != 0) {
                fill.shader = null
                fill.color = bg
                c.drawRect(0f, 0f, w, h, fill)
            }
            val short = min(w, h)
            val size = short * 0.56f
            val cx = w * 0.5f
            val cy = h * 0.47f
            val floor = cy + size * 0.40f

            val enter = seg(p, 0.02f, 0.20f)
            val wave = seg(p, 0.20f, 0.56f)
            val crouch = easeOutCubic(seg(p, 0.56f, 0.68f))
            val dash = seg(p, 0.68f, 0.88f)

            // soft white halo so the yellow face reads on the yellow cover
            val halo = enter * (1f - dash)
            radial(c, cx, cy, size * 0.95f, 0xFFFFFFFF.toInt(), halo * 0.75f)

            // contact shadow
            if (halo > 0.02f) {
                fill.shader = null
                fill.color = argb(0xFF78350F.toInt(), halo * 0.20f)
                val half = size * (0.30f + 0.05f * crouch)
                c.drawOval(RectF(cx - half, floor - size * 0.035f, cx + half, floor + size * 0.035f), fill)
            }

            val hop = if (wave > 0f && wave < 1f)
                kotlin.math.abs(sin(wave * Math.PI * 2.0)).toFloat() * size * 0.09f else 0f
            val tilt = sin(wave * Math.PI * 4.0).toFloat() * 11f - 9f * crouch * (1f - dash)
            val fly = dash * dash
            val x = cx + fly * (w * 0.5f + size)
            val popScale = easeOutBack(enter, 0.25f).coerceAtLeast(0f)
            // squash into the crouch, stretch out of it
            val sx = popScale * (1f + 0.16f * crouch * (1f - dash) + 0.45f * fly)
            val sy = popScale * (1f - 0.20f * crouch * (1f - dash) - 0.22f * fly)

            fun face(px: Float, alphaF: Float) {
                val sv = c.save()
                c.translate(px, floor - hop)
                c.scale(sx, sy)
                c.translate(-px, -floor)
                drawPikaFace(c, px, cy, size, tilt, alphaF)
                c.restoreToCount(sv)
            }

            if (dash > 0.05f) {
                // afterimages trail the runner
                for (i in 3 downTo 1) {
                    face(x - fly * w * 0.16f * i, (0.34f - 0.09f * i) * (1f - seg(p, 0.86f, 0.94f)))
                }
                // zig-zag lightning trail left behind
                val ta = (1f - seg(p, 0.80f, 0.98f)) * seg(p, 0.70f, 0.76f)
                if (ta > 0.02f) {
                    val trail = Path()
                    trail.moveTo(cx - size * 0.25f, cy)
                    val steps = 7
                    for (i in 1..steps) {
                        val tx = cx - size * 0.25f + (x - cx) * i / steps
                        val ty = cy + (if (i % 2 == 0) 1f else -1f) * size * 0.10f
                        trail.lineTo(tx, ty)
                    }
                    stroke.shader = null
                    stroke.color = argb(0xFF78350F.toInt(), ta * 0.85f)
                    stroke.strokeWidth = short * 0.030f
                    c.drawPath(trail, stroke)
                    stroke.color = argb(0xFFFFFFFF.toInt(), ta)
                    stroke.strokeWidth = short * 0.013f
                    c.drawPath(trail, stroke)
                }
            }
            face(x, seg(p, 0.02f, 0.10f))

            // goodbye sparks where he stood
            val burst = seg(p, 0.77f, 0.99f)
            if (burst > 0f && burst < 1f) {
                stroke.shader = null
                stroke.color = argb(0xFF78350F.toInt(), 1f - burst)
                stroke.strokeWidth = short * 0.012f
                val r0 = size * (0.12f + 0.45f * easeOutCubic(burst))
                val r1 = r0 + size * 0.12f * (1f - burst)
                for (i in 0 until 8) {
                    val ang = i * (Math.PI.toFloat() / 4f) + 0.3f
                    c.drawLine(cx + cos(ang) * r0, cy + sin(ang) * r0,
                            cx + cos(ang) * r1, cy + sin(ang) * r1, stroke)
                }
            }
        }

        /** easeOutBack — the joyful overshoot of an embrace. */
        private fun easeOutBack(t: Float, overshoot: Float): Float {
            val p = t.coerceIn(0f, 1f) - 1f
            val c1 = 1.1f + overshoot * 3f
            val c3 = c1 + 1f
            return 1f + c3 * p * p * p + c1 * p * p
        }

        /**
         * Wizard farewell: erase the magic thunder along its own stroke,
         * then let the wand break into drifting gold fragments.
         */
        private fun drawWizardFarewell(c: Canvas, w: Float, h: Float, p: Float) {
            val bg = closeOpaqueBg(p)
            if ((bg ushr 24) != 0) {
                fill.shader = null
                fill.color = bg
                c.drawRect(0f, 0f, w, h, fill)
            }

            val short = min(w, h)
            // Match drawWizard() exactly: same logo placement, scale, gold
            // halo stroke and cream core. Only the revealed path length runs
            // backwards, so the closing thunder is literally its reverse.
            val boltOut = easeOut(seg(p, 0.04f, 0.58f))
            val boltRemain = 1f - boltOut
            val wandBreak = easeOutCubic(seg(p, 0.58f, 0.98f))
            val logoH = short * 0.48f
            val logoScale = logoH / 50f
            val logoCx = w * 0.52f
            val logoCy = h * 0.44f
            if (boltRemain > 0.002f) {
                matrix.reset()
                matrix.postScale(logoScale, logoScale)
                matrix.postTranslate(logoCx - 32f * logoScale, logoCy - 32f * logoScale)
                val sv = c.save()
                c.concat(matrix)
                val pm = android.graphics.PathMeasure(centerBolt, false)
                val part = Path()
                pm.getSegment(0f, pm.length * boltRemain, part, true)
                stroke.color = argb(0xFFFBBF24.toInt(), 0.45f * (1f - 0.12f * boltOut))
                stroke.strokeWidth = (short * 0.012f).coerceAtLeast(3f)
                c.drawPath(part, stroke)
                stroke.color = argb(0xFFFFFBEB.toInt(), 1f - 0.10f * boltOut)
                stroke.strokeWidth = (short * 0.004f).coerceAtLeast(1.5f)
                c.drawPath(part, stroke)
                if (boltRemain > 0.55f) {
                    fill.shader = null
                    fill.color = argb(0xFFFDE047.toInt(), 0.85f * boltRemain)
                    c.drawCircle(40f, 16f, 2.2f, fill)
                    c.drawCircle(22f, 44f, 1.8f, fill)
                    c.drawCircle(46f, 36f, 1.6f, fill)
                }
                c.restoreToCount(sv)
            }

            // Same wand geometry and finish as drawWizard(): dark shadow,
            // brown-to-copper shaft, gold ferrules and glowing orb at its tip.
            val x0 = w * 0.12f
            val y0 = h * 0.88f
            val x1 = w * 0.40f
            val y1 = h * 0.50f
            val dx = x1 - x0
            val dy = y1 - y0
            val wandAlpha = 1f - wandBreak
            if (wandAlpha > 0.015f) {
                stroke.strokeCap = Paint.Cap.ROUND
                stroke.color = argb(0xFF180A06.toInt(), 0.40f * wandAlpha)
                stroke.strokeWidth = short * 0.046f
                c.drawLine(x0 + 4f, y0 + 6f, x1 + 4f, y1 + 6f, stroke)

                stroke.shader = LinearGradient(x0, y0, x1, y1,
                    0xFF2B140C.toInt(), 0xFFC47A3C.toInt(), Shader.TileMode.CLAMP)
                stroke.alpha = (wandAlpha * 255f).toInt().coerceIn(0, 255)
                stroke.strokeWidth = short * 0.038f
                c.drawLine(x0, y0, x1, y1, stroke)
                stroke.shader = null
                stroke.alpha = 255

                stroke.color = argb(0xFFD4A017.toInt(), wandAlpha)
                stroke.strokeWidth = short * 0.042f
                for (f in floatArrayOf(0.38f, 0.58f)) {
                    val bx = x0 + dx * f
                    val by = y0 + dy * f
                    val nx = -dy
                    val ny = dx
                    val nl = kotlin.math.sqrt(nx * nx + ny * ny).coerceAtLeast(1f)
                    val hx = nx / nl * short * 0.018f
                    val hy = ny / nl * short * 0.018f
                    c.drawLine(bx - hx, by - hy, bx + hx, by + hy, stroke)
                }

                val orbA = wandAlpha * (1f - 0.18f * boltOut)
                val orbR = short * 0.065f
                radial(c, x1, y1, orbR * 2f, 0xFFF59E0B.toInt(), orbA * 0.65f)
                fill.shader = RadialGradient(x1, y1, orbR,
                    0xFFFFFFFF.toInt(), 0xFFFDE047.toInt(), Shader.TileMode.CLAMP)
                fill.alpha = (orbA * 255f).toInt().coerceIn(0, 255)
                c.drawCircle(x1, y1, orbR, fill)
                fill.shader = null
                fill.alpha = 255
            }

            // The wand only starts fragmenting after its matching thunder has
            // completely retracted. Splinters inherit the original gold/copper.
            if (wandBreak > 0.002f) {
                for (i in 0 until 14) {
                    val u = (i + 0.5f) / 14f
                    val seed = i * 2.39996f
                    val px = x0 + dx * u
                    val py = y0 + dy * u
                    val drift = wandBreak * short * (0.075f + (i % 4) * 0.026f)
                    val ox = kotlin.math.cos(seed) * drift
                    val oy = kotlin.math.sin(seed) * drift - wandBreak * short * 0.04f
                    val a = (1f - wandBreak) * (0.55f + (i % 3) * 0.12f)
                    stroke.shader = null
                    stroke.color = argb(if (i % 3 == 0) 0xFFFFF1C2.toInt() else 0xFFC47A3C.toInt(), a)
                    stroke.strokeWidth = (short * (0.008f + (i % 3) * 0.002f)).coerceAtLeast(1.5f)
                    c.drawLine(px + ox, py + oy,
                        px + ox + kotlin.math.cos(seed + 0.8f) * short * 0.035f,
                        py + oy + kotlin.math.sin(seed + 0.8f) * short * 0.035f, stroke)
                    fill.shader = null
                    fill.color = argb(0xFFFDE68A.toInt(), a * 0.85f)
                    c.drawCircle(px + ox, py + oy, short * 0.006f, fill)
                }
            }
        }

        /**
         * APP OPEN — dramatic grow-in from a small mark, soft theme wash
         * briefly covering the page (welcome focus), then the themed beat
         * lands full-size with a per-icon overshoot.
         */
        /**
         * APP OPEN — opaque icon-brand cover crossfades into Bolt's theme,
         * then a PER-ICON personality lands the art (not one shared scale).
         */
        private fun drawOpenEmbrace(c: Canvas, w: Float, h: Float) {
            val p = progress.coerceIn(0f, 1f)
            if (iconId == 4) {
                drawNeonCover(c, w, h, 1f - seg(p, 0.86f, 1f))
                neonLight.draw(c, w, h, seg(p, 0.13f, 0.97f), 1f - seg(p, 0.86f, 1f))
                return
            }
            // 1) opaque themed cover (icon colour → Bolt app theme → clear)
            val bg = openOpaqueBg(p)
            val bgA = ((bg ushr 24) and 0xFF) / 255f
            if (bgA > 0.004f) {
                fill.shader = null
                fill.color = bg
                c.drawRect(0f, 0f, w, h, fill)
            }
            // soft accent bloom once Bolt theme holds
            if (p in 0.28f..0.85f) {
                val ba = ((p - 0.28f) / 0.12f).coerceIn(0f, 1f) *
                    (1f - (p - 0.75f).coerceIn(0f, 1f) / 0.10f).coerceIn(0f, 1f)
                radial(c, w * 0.5f, h * 0.5f, min(w, h) * 0.58f, iconAccent, ba * 0.35f)
            }

            if (iconId == 3) {
                // frost owns mountains/clouds/bolt — no whole-canvas scale
                drawTheme(c, w, h)
                return
            }

            // 2) per-icon personality (unique motion, not shared easeOutBack)
            val save = c.save()
            when (iconId) {
                0 -> { // BOLT — electric snap: scale + micro-jitter
                    val sp = ((p - 0.08f) / 0.70f).coerceIn(0f, 1f)
                    val sc = 0.35f + 0.75f * easeOutBack(sp, 0.22f)
                    val jx = if (sp < 0.35f) (1f - sp / 0.35f) * sin(sp * 48f) * w * 0.012f else 0f
                    c.translate(w * 0.5f + jx, h * 0.5f)
                    c.scale(sc, sc)
                    c.translate(-w * 0.5f, -h * 0.5f)
                    drawTheme(c, w, h)
                }
                1 -> { // PIKA — dash in from the left with a bounce
                    val sp = ((p - 0.06f) / 0.65f).coerceIn(0f, 1f)
                    val ease = 1f - (1f - sp) * (1f - sp)
                    val dx = (1f - ease) * -w * 0.55f
                    val sc = 0.70f + 0.35f * easeOutBack(sp, 0.28f)
                    c.translate(dx, 0f)
                    c.translate(w * 0.5f, h * 0.5f)
                    c.scale(sc, sc)
                    c.translate(-w * 0.5f, -h * 0.5f)
                    drawTheme(c, w, h)
                    // speed streaks while dashing
                    if (sp in 0.05f..0.70f) {
                        val sa = (1f - (sp - 0.05f) / 0.65f).coerceIn(0f, 1f) * 0.55f
                        stroke.color = argb(iconAccent, sa)
                        stroke.strokeWidth = 3f
                        for (i in 0 until 5) {
                            val y = h * (0.22f + 0.14f * i)
                            val len = w * (0.18f + 0.08f * ((i * 37) % 5))
                            c.drawLine(w * 0.08f, y, w * 0.08f + len, y, stroke)
                        }
                    }
                }
                2 -> { // WIZARD — spin-in with gold orbit
                    val sp = ((p - 0.10f) / 0.72f).coerceIn(0f, 1f)
                    val rot = (1f - easeOutBack(sp, 0.12f)) * -140f
                    val sc = 0.40f + 0.70f * easeOutBack(sp, 0.16f)
                    c.rotate(rot, w * 0.5f, h * 0.5f)
                    c.translate(w * 0.5f, h * 0.5f)
                    c.scale(sc, sc)
                    c.translate(-w * 0.5f, -h * 0.5f)
                    drawTheme(c, w, h)
                }
            }
            c.restoreToCount(save)
        }

        /**
         * APP CLOSE — farewell: reverse the themed beat, zoom out, fade,
         * and wash the page with a deep theme tint (may cover — focus).
         */
        /**
         * APP CLOSE — reverse opaque cover (Bolt theme → icon brand) and a
         * per-icon farewell personality (mirror of each open, not shared).
         */
        private fun drawCloseFarewell(c: Canvas, w: Float, h: Float) {
            val p = progress.coerceIn(0f, 1f)
            if (iconId == 4) {
                // the open timeline played backwards: thunder fades out from
                // its far end, the light returns to the source, the prism
                // crumbles. The night cover stays until the app is gone.
                val cover = seg(p, 0f, 0.12f)
                drawNeonCover(c, w, h, cover)
                neonLight.draw(c, w, h, 1f - seg(p, 0.13f, 0.97f), cover)
                return
            }
            if (iconId == 1) {
                drawPikaFarewell(c, w, h, p)
                return
            }
            if (iconId == 2) {
                drawWizardFarewell(c, w, h, p)
                return
            }
            if (iconId == 3) {
                // frost MODE_CLOSE: reverse stages; opaque cover still rides
                val bg = closeOpaqueBg(p)
                val bgA = ((bg ushr 24) and 0xFF) / 255f
                if (bgA > 0.004f) {
                    fill.shader = null
                    fill.color = bg
                    c.drawRect(0f, 0f, w, h, fill)
                }
                drawTheme(c, w, h)
                return
            }
            val bg = closeOpaqueBg(p)
            val bgA = ((bg ushr 24) and 0xFF) / 255f
            if (bgA > 0.004f) {
                fill.shader = null
                fill.color = bg
                c.drawRect(0f, 0f, w, h, fill)
            }
            // art fades under the cover
            val artAlpha = (1f - p * 0.85f).coerceIn(0f, 1f)
            if (artAlpha <= 0.02f) return

            val saved = progress
            // reverse the themed beat for center/pika/wizard/prism
            progress = 1f - p
            val layer = c.saveLayerAlpha(0f, 0f, w, h,
                    (artAlpha * 255f).toInt().coerceIn(0, 255))
            val save = c.save()
            when (iconId) {
                0 -> { // BOLT — snap back with a final spark
                    val sc = 1f - 0.40f * (p * p)
                    c.translate(w * 0.5f, h * 0.5f)
                    c.scale(sc, sc)
                    c.translate(-w * 0.5f, -h * 0.5f)
                    drawTheme(c, w, h)
                    if (p in 0.05f..0.35f) {
                        val ra = (1f - (p - 0.05f) / 0.30f).coerceIn(0f, 1f)
                        stroke.color = argb(iconAccent, ra * 0.8f)
                        stroke.strokeWidth = 4f
                        c.drawCircle(w * 0.5f, h * 0.5f, min(w, h) * (0.12f + p * 0.5f), stroke)
                    }
                }
                2 -> { // WIZARD — spin away
                    val e = easeOutCubic(p)
                    val rot = e * 160f
                    val sc = 1f - 0.45f * e
                    c.rotate(rot, w * 0.5f, h * 0.5f)
                    c.translate(w * 0.5f, h * 0.5f)
                    c.scale(sc, sc)
                    c.translate(-w * 0.5f, -h * 0.5f)
                    drawTheme(c, w, h)
                }
            }
            c.restoreToCount(save)
            c.restoreToCount(layer)
            progress = saved
        }

        private fun easeOutCubic(t: Float): Float {
            val p = t.coerceIn(0f, 1f)
            val u = 1f - p
            return 1f - u * u * u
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
    } // end ThemedFxView

    // ============================================================ the Sfx

    /**
     * Ultra-low-volume synthesized crackle (same policy as wip/v1437).
     * Silent by default ("uiSounds"); never requests audio focus.
     */
    object Sfx {

        private var pool: SoundPool? = null
        // v1.4.37-beta85 (P1-A) — THE PER-MODE CACHE: the old single
        // soundId field cached whichever mode synth'd FIRST and then
        // played THAT crackle for every other mode (a latent corpse:
        // NEW_TAB/SHUTDOWN answered with the STARTUP crackle whenever
        // STARTUP won the race). Each mode owns its own sound id now,
        // and the new TICK mode rides beside the crackles.
        private val soundIds =
                java.util.concurrent.ConcurrentHashMap<Mode, Int>()
        private val loading =
                java.util.Collections.newSetFromMap(
                        java.util.concurrent.ConcurrentHashMap<Mode, Boolean>())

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
                val known = soundIds[mode] ?: 0
                if (known == 0 && !loading.contains(mode)) {
                    loading.add(mode)
                    val f = if (mode == Mode.TICK) synthTick(c) else synthCrackle(c, mode)
                    if (f == null) { loading.remove(mode); return }
                    sp.setOnLoadCompleteListener { _, _, sid ->
                        if (sid > 0) soundIds[mode] = sid
                    }
                    sp.load(f.absolutePath, 1)
                }
                val cur = soundIds[mode] ?: 0
                if (cur > 0) sp.play(cur, 0.10f, 0.10f, 1, 0, 1f)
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
                    Mode.TICK -> 1180.0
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

        /** v1.4.37-beta85 (P1-A) — THE SOFT DETENT TICK (the shield
         *  slider's crossing sound): a ~45 ms pure sine pip at 1180 Hz
         *  with a fast exponential decay and NO noise component (the
         *  crackle family's hiss would read as static at detent cadence),
         *  riding the same 0.10 volume + uiSounds gate + ringer law.
         *  Same WAV header shape as the crackle writer above. */
        private fun synthTick(c: Context): File? {
            return try {
                val sr = 22050
                val n = (sr * 0.045).toInt()
                val data = ShortArray(n)
                for (i in 0 until n) {
                    val t = i.toDouble() / (n - 1).toDouble()
                    val env = Math.exp(-9.0 * t) * (1.0 - t)
                    val sine = Math.sin(2.0 * Math.PI * 1180.0 * t * 0.045)
                    data[i] = ((sine * env * 32767.0 * 0.5)
                            .coerceIn(-32767.0, 32767.0)).toInt().toShort()
                }
                val f = File(c.cacheDir, "bolt-tick.wav")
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
