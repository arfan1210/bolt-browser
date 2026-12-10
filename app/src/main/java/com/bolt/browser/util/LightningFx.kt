package com.bolt.browser.util

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.Shader
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.SoundPool
import android.view.View
import android.view.ViewGroup
import android.view.animation.AccelerateDecelerateInterpolator
import android.view.animation.DecelerateInterpolator
import java.io.File
import java.io.FileOutputStream
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

/**
 * v1.4.37-beta7 (P6) — THE LIGHTNING FX (Electric Zen, the spec §7):
 * three DISTINCT procedural lifecycle animations, pure Canvas — zero
 * dependencies, zero assets (the size law): STARTUP, NEW_TAB, SHUTDOWN.
 *
 * v1.4.37-beta12 (P7) — THE RADIAL EMBER FAMILY (the maintainer's field
 * asks: "make the animations appear from the centre to radially outwards
 * instead of the top of the screen" + "See if you find a better animation
 * to use that feels animated rather than just a cheap effect" + "try to
 * make the animations smoother, I want the most used style to be cross
 * fades"). The jagged top-down bolt and the flicker-phase cuts are
 * RETIRED — every mode now paints LIVE geometry measured from the exact
 * CENTER of the viewport:
 *
 *  1. STARTUP "Radial Bloom" — a soft radial glow blooms outward from the
 *     center, one primary ring and a staggered echo ring expand with an
 *     eased cubic, and the micro-sparks radiate with them; the whole
 *     family CROSS-FADES out (no geometric pop, no hard cuts).
 *  2. NEW_TAB "Center Pulse" — THE MOST-USED LAW: the quietest family
 *     member — one thin ring + a faint center glow on a pure cross-fade;
 *     elegant by restraint, never a cheap flash.
 *  3. SHUTDOWN "Collapse to Ember" — the veil cross-fades in while the
 *     ring CONTRACTS from the screen edge into a small bright ember at
 *     the center that fades last — the radial inverse.
 *
 * THE SMOOTHNESS LAW: every curve is an eased cubic (no flicker
 * functions, no alpha jumps); the exit phase of every mode is a pure
 * alpha cross-fade. The baselines stay the beta9 durations (820 / 650 /
 * 700 ms, [Motion.ms]-scaled; Off plays nothing), the theme-accordance
 * law keeps the core as the live accent blended toward white, and the
 * rendering keeps the THREE LAYERED STROKES (wide soft glow + mid accent
 * + bright core) with zero BlurMaskFilter / software layers.
 *
 * THE PREFS: "lightningFx" (default ON — the animations) and "uiSounds"
 * (default OFF — the ultra-low-volume cues) ride [Sfx]; the whole pass is
 * silent by default. Animations also respect the system's animator scale
 * (a reduced-motion device plays nothing).
 */
object LightningFx {

    enum class Mode { STARTUP, NEW_TAB, SHUTDOWN }

    /** once per process — the startup strike never repeats on warm resumes. */
    private var playedStartup = false

    @JvmStatic
    fun enabled(c: Context): Boolean {
        if (!Prefs.get(c).b("lightningFx", true)) return false
        // v1.4.37-beta8 (P3): the global Animation speed OFF disables all
        // motion — the strike never plays either (the "Off disables all
        // motion cleanly" law; the signature stays a content toggle)
        if (!Motion.enabled(c)) return false
        return try {
            ValueAnimator.areAnimatorsEnabled()   // reduced-motion respect
        } catch (t: Throwable) { true }
    }

    @JvmStatic
    @JvmOverloads
    fun play(activity: Activity, mode: Mode, incognito: Boolean = false, onEnd: Runnable? = null) {
        try {
            if (!enabled(activity)) {
                if (mode == Mode.STARTUP) playedStartup = true
                onEnd?.run()
                return
            }
            val decor = activity.window?.decorView as? ViewGroup ?: run {
                if (mode == Mode.STARTUP) playedStartup = true
                onEnd?.run()
                return
            }
            if (mode == Mode.STARTUP) {
                if (playedStartup) { onEnd?.run(); return }
                playedStartup = true
            }
            val overlay = LightningOverlayView(activity, mode, incognito)
            overlay.isClickable = false
            overlay.isFocusable = false
            decor.addView(overlay, ViewGroup.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT,
                    ViewGroup.LayoutParams.MATCH_PARENT))
            Sfx.play(activity, mode)
            overlay.start {
                try { decor.removeView(overlay) } catch (_: Throwable) {}
                onEnd?.run()
            }
        } catch (t: Throwable) {
            onEnd?.run()
        }
    }

    // ------------------------------------------------------------ the overlay

    private class LightningOverlayView(
            context: Context,
            private val mode: Mode,
            incognito: Boolean
    ) : View(context) {

        private val accent = if (incognito) ZenTokens.incognitoAccent(context)
                else ZenTokens.accent(context)
        // v1.4.37-beta10 (P3) — THE THEME-ACCORDANCE LAW: the core rides the
        // halo's own derivation (the live accent blended ~62% toward white)
        // instead of the hardcoded white-gold pair — the family reads as the
        // current theme's electricity on every skin (violet-lit in private)
        private val coreColor = androidx.core.graphics.ColorUtils
                .blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)
        private val canvasBg = ZenTokens.canvas(context)
        private var progress = 0f

        /** the radiating micro-sparks (per-play seeded angles/distances). */
        private val sparks = Array(14) { floatArrayOf(0f, 0f, 0f, 0f) }

        // THE THREE LAYERED STROKES (no BlurMaskFilter, no software layer):
        // [0] the wide soft outer glow (accent, low alpha),
        // [1] the mid accent stroke,
        // [2] the bright lit core (the theme-accordance derivation).
        private val strokes = Array(3) { Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        } }
        private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }

        init {
            strokes[0].color = accent
            strokes[1].color = accent
            strokes[2].color = coreColor
            seedSparks()
        }

        /** the smoothness law's curve (an eased cubic — no flicker cuts). */
        private fun easeOutCubic(t: Float): Float = 1f - (1f - t) * (1f - t) * (1f - t)

        private fun seedSparks() {
            val rnd = Random(System.nanoTime())
            for (s in sparks) {
                s[0] = rnd.nextFloat() * 360f
                s[1] = 0.18f + rnd.nextFloat() * 0.42f
                s[2] = Fx.dp(context, 2) + rnd.nextFloat() * Fx.dp(context, 3)
                s[3] = rnd.nextFloat() * 0.3f
            }
        }

        override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
            super.onSizeChanged(w, h, oldw, oldh)
            if (w <= 0 || h <= 0) return
            seedSparks()   // a fresh radial arrangement per geometry
        }

        fun start(onDone: () -> Unit) {
            // the beta9 baselines (clearly readable, Motion-scaled — Off
            // never reaches here; Fast/Slow stretch with everything else)
            val dur = Motion.ms(getContext(), when (mode) {
                Mode.STARTUP -> 820L
                Mode.NEW_TAB -> 650L
                Mode.SHUTDOWN -> 700L
            })
            ValueAnimator.ofFloat(0f, 1f).apply {
                duration = dur
                interpolator = if (mode == Mode.SHUTDOWN)
                    AccelerateDecelerateInterpolator() else DecelerateInterpolator()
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
        }

        /** v1.4.37-beta9 (T4) — THE DETACH LAW: an activity death mid-strike
         *  cancels the animator (the old view left a running animator on a
         *  detached view — the leak class). */
        private var animator: ValueAnimator? = null

        override fun onDetachedFromWindow() {
            try { animator?.cancel() } catch (_: Throwable) {}
            animator = null
            super.onDetachedFromWindow()
        }

        override fun onDraw(canvas: Canvas) {
            val w = width.toFloat()
            val h = height.toFloat()
            if (w <= 0f || h <= 0f) return
            when (mode) {
                Mode.STARTUP -> drawStartup(canvas, w, h)
                Mode.NEW_TAB -> drawNewTab(canvas, w, h)
                Mode.SHUTDOWN -> drawShutdown(canvas, w, h)
            }
        }

        /** THE CENTER-OUT LAW: every radius is measured from the viewport's
         *  exact center to its farthest corner — the animation radiates
         *  outward from the middle of the screen, never from an edge. */
        private fun centerRadius(w: Float, h: Float): Float {
            val cx = w * 0.5f
            val cy = h * 0.5f
            return Math.hypot(cx.toDouble(), cy.toDouble()).toFloat()
        }

        /** one expanding (or contracting) ring painted with the three-layer
         *  law: the wide soft glow + the mid accent + the bright core. */
        private fun ringLayers(c: Canvas, cx: Float, cy: Float, r: Float, alpha: Int) {
            if (alpha <= 0 || r <= 1f) return
            strokes[0].strokeWidth = Fx.dp(context, 14) * 1f
            strokes[0].alpha = (alpha * 0.20f).toInt().coerceAtMost(255)
            strokes[1].strokeWidth = Fx.dp(context, 5) * 1f
            strokes[1].alpha = (alpha * 0.65f).toInt().coerceAtMost(255)
            strokes[2].strokeWidth = Fx.dp(context, 2).toFloat()
            strokes[2].alpha = alpha
            c.drawCircle(cx, cy, r, strokes[0])
            c.drawCircle(cx, cy, r, strokes[1])
            c.drawCircle(cx, cy, r, strokes[2])
        }

        /** a soft radial glow centered at (cx, cy) — the bloom/ember fill. */
        private fun radialGlow(c: Canvas, cx: Float, cy: Float, r: Float,
                innerAlpha: Int, innerColor: Int) {
            if (r <= 1f || innerAlpha <= 0) return
            fillPaint.shader = RadialGradient(
                    cx, cy, r,
                    (innerColor and 0x00FFFFFF) or (innerAlpha shl 24),
                    innerColor and 0x00FFFFFF, Shader.TileMode.CLAMP
            )
            c.drawCircle(cx, cy, r, fillPaint)
            fillPaint.shader = null
        }

        private fun drawStartup(c: Canvas, w: Float, h: Float) {
            // "RADIAL BLOOM" — 0-38% the center glow blooms + the primary
            // ring expands; ~18% in, the dimmer echo ring follows; the
            // sparks radiate with the family; 55-100% everything CROSS-FADES
            // out (the smoothness law — no geometric pop, no hard cuts)
            val cx = w * 0.5f
            val cy = h * 0.5f
            val maxR = centerRadius(w, h)
            val fade = if (progress < 0.55f) 1f
                    else (1f - (progress - 0.55f) / 0.45f).coerceIn(0f, 1f)

            // the ambient wash — a subtle accent tint that decays with the fade
            val wash = ((1f - progress * 0.5f) * fade * 20).toInt().coerceIn(0, 20)
            if (wash > 0) {
                fillPaint.color = (accent and 0x00FFFFFF) or (wash shl 24)
                c.drawRect(0f, 0f, w, h, fillPaint)
            }

            // the soft center glow blooming outward
            val bloomR = maxR * 0.45f * easeOutCubic((progress / 0.45f).coerceIn(0f, 1f))
            radialGlow(c, cx, cy, bloomR, (fade * 110f).toInt().coerceIn(0, 110), coreColor)

            // the primary ring — the main wave, out to ~72% of the diagonal
            ringLayers(c, cx, cy,
                    maxR * 0.72f * easeOutCubic(progress.coerceIn(0f, 1f)),
                    (fade * 225f).toInt().coerceIn(0, 255))

            // the echo ring — staggered behind the primary, dimmer
            val r2 = ((progress - 0.18f) / 0.82f).coerceIn(0f, 1f)
            if (r2 > 0f) {
                ringLayers(c, cx, cy, maxR * 0.55f * easeOutCubic(r2),
                        (fade * 140f).toInt().coerceIn(0, 255))
            }

            // the micro-sparks radiate outward with the family
            val sparkA = (fade * 200f).toInt().coerceIn(0, 200)
            if (sparkA > 0) {
                fillPaint.color = (coreColor and 0x00FFFFFF) or (sparkA shl 24)
                val dist = easeOutCubic(progress.coerceIn(0f, 1f))
                for (s in sparks) {
                    val rad = Math.toRadians(s[0].toDouble())
                    val d = maxR * s[1] * dist
                    val sx = cx + (cos(rad) * d).toFloat()
                    val sy = cy + (sin(rad) * d).toFloat()
                    c.drawCircle(sx, sy, s[2] * (1f - progress * 0.55f), fillPaint)
                }
            }
        }

        private fun drawNewTab(c: Canvas, w: Float, h: Float) {
            // "CENTER PULSE" — THE MOST-USED LAW (the maintainer's ask: the
            // most used style is the cross-fade): the quietest family member
            // — ONE thin ring + a faint center glow, a pure alpha cross-fade
            val cx = w * 0.5f
            val cy = h * 0.5f
            val maxR = centerRadius(w, h)
            val fade = if (progress < 0.45f) 1f
                    else (1f - (progress - 0.45f) / 0.55f).coerceIn(0f, 1f)
            val glowR = maxR * 0.30f * easeOutCubic((progress / 0.55f).coerceIn(0f, 1f))
            radialGlow(c, cx, cy, glowR, (fade * 90f).toInt().coerceIn(0, 90), coreColor)
            ringLayers(c, cx, cy,
                    maxR * 0.62f * easeOutCubic(progress.coerceIn(0f, 1f)),
                    (fade * 190f).toInt().coerceIn(0, 255))
        }

        private fun drawShutdown(c: Canvas, w: Float, h: Float) {
            // "COLLAPSE TO EMBER" — the veil cross-fades in while the ring
            // CONTRACTS from the screen edge to the center, dimming into a
            // small bright ember that fades last (the radial inverse)
            val cx = w * 0.5f
            val cy = h * 0.5f
            val maxR = centerRadius(w, h)
            val veil = (progress / 0.7f).coerceIn(0f, 1f)
            fillPaint.color = (canvasBg and 0x00FFFFFF)
                    .or(((veil * 255).toInt().coerceIn(0, 255)) shl 24)
            c.drawRect(0f, 0f, w, h, fillPaint)

            // the contracting ring: the full diagonal closing to ~6%
            val contract = easeOutCubic(progress.coerceIn(0f, 1f))
            val r = maxR * (1f - 0.94f * contract)
            ringLayers(c, cx, cy, r, ((1f - progress * 0.75f) * 255f).toInt().coerceIn(0, 255))

            // the ember: brightens as the ring closes on it, fades in the
            // final 20%
            val emberA = if (progress < 0.8f)
                    ((progress / 0.8f) * 235f).toInt().coerceIn(0, 235)
                    else (235f * (1f - (progress - 0.8f) / 0.2f)).toInt().coerceIn(0, 235)
            radialGlow(c, cx, cy, maxR * 0.08f + 1f, emberA, coreColor)
        }
    }

    // ------------------------------------------------------------ the SFX

    /**
     * THE SOUND LAW (the spec §7): SILENT BY DEFAULT ("uiSounds", default
     * OFF); ultra-low-volume (~10%) synthesized micro-crackle cues via
     * SoundPool with USAGE_ASSISTANCE_SONIFICATION (the browser never
     * REQUESTS audio focus, so background media is never paused), and
     * auto-muted whenever the ringer is not NORMAL (silent / DND modes).
     * ZERO APK BYTES: the ~90ms crackle is SYNTHESIZED into a WAV in
     * cacheDir at runtime and loaded once (the size law).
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
                // the ringer law: never a sound outside RINGER_MODE_NORMAL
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

        /** synthesize the micro-crackle: a decaying white-noise burst seeded
         *  with a low sine thump, 90ms 22050Hz mono 16-bit, written as a WAV. */
        private fun synthCrackle(c: Context, mode: Mode): File? {
            return try {
                val sr = 22050
                val n = (sr * 0.090).toInt()
                val rnd = Random(7)
                val seedHz = when (mode) {
                    Mode.STARTUP -> 440.0
                    Mode.NEW_TAB -> 660.0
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
                    val h = java.nio.ByteBuffer.allocate(44).order(java.nio.ByteOrder.LITTLE_ENDIAN)
                    h.put("RIFF".toByteArray()); h.putInt(total)
                    h.put("WAVE".toByteArray()); h.put("fmt ".toByteArray())
                    h.putInt(16); h.putShort(1); h.putShort(1)
                    h.putInt(sr); h.putInt(sr * 2); h.putShort(2); h.putShort(16)
                    h.put("data".toByteArray()); h.putInt(data.size * 2)
                    out.write(h.array())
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
