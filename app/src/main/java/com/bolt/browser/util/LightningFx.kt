package com.bolt.browser.util

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.graphics.BlurMaskFilter
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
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
 * three DISTINCT procedural lifecycle animations, pure Canvas + BlurMaskFilter
 * — zero dependencies, zero assets (the size law):
 *
 *  1. STARTUP  "Ignition Strike" (520ms): a jagged vertical plasma bolt
 *     strikes from top-center, forks twice, blooms radially at impact and
 *     dissolves into the live browser. NON-BLOCKING by construction: the
 *     overlay rides the decor ABOVE the live chrome — the WebView/tab
 *     restore, the prewarm and the first layout all run underneath it.
 *     Once per process (a warm resume never re-strikes).
 *  2. NEW_TAB  "Arc Warp" (310ms): a fast diagonal electric arc sweeps
 *     across the viewport with radiating micro-sparks as the new tab fades
 *     in (openNewTab's own door).
 *  3. SHUTDOWN "Static Collapse" (340ms): the viewport compresses
 *     vertically into a glowing electric horizon line, then the line
 *     contracts horizontally into a final spark before finish().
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
        private val canvasBg = ZenTokens.canvas(context)
        private var progress = 0f

        private val boltPath = Path()
        private val branchPath = Path()
        private val sparks = Array(14) { floatArrayOf(0f, 0f, 0f, 0f) }

        private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
            color = accent
            maskFilter = BlurMaskFilter(Fx.dp(context, 10) * 1f, BlurMaskFilter.Blur.NORMAL)
        }
        private val corePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
            color = Color.WHITE
        }
        private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }

        init {
            setLayerType(LAYER_TYPE_SOFTWARE, null)   // BlurMaskFilter glow
            val rnd = Random(System.nanoTime())
            for (s in sparks) {
                s[0] = rnd.nextFloat() * 360f
                s[1] = 0.15f + rnd.nextFloat() * 0.35f
                s[2] = Fx.dp(context, 2) + rnd.nextFloat() * Fx.dp(context, 3)
                s[3] = rnd.nextFloat() * 0.3f
            }
        }

        override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
            super.onSizeChanged(w, h, oldw, oldh)
            if (w <= 0 || h <= 0) return
            buildGeometry(w.toFloat(), h.toFloat())
        }

        private fun buildGeometry(w: Float, h: Float) {
            val rnd = Random(System.currentTimeMillis())
            boltPath.reset()
            branchPath.reset()
            when (mode) {
                Mode.STARTUP -> {
                    // the vertical jagged strike, top-center -> the emblem
                    var x = w * 0.5f
                    var y = 0f
                    boltPath.moveTo(x, y)
                    val steps = 10
                    for (i in 1..steps) {
                        y = (h * 0.52f) * (i / steps.toFloat())
                        x = w * 0.5f + (if (i == steps) 0f
                                else (rnd.nextFloat() - 0.5f) * w * 0.16f)
                        boltPath.lineTo(x, y)
                        if (i == 4 || i == 7) {
                            branchPath.moveTo(x, y)
                            val dir = if (i == 4) -1f else 1f
                            branchPath.lineTo(x + dir * w * 0.14f, y + h * 0.07f)
                            branchPath.lineTo(x + dir * w * 0.22f, y + h * 0.12f)
                        }
                    }
                }
                Mode.NEW_TAB -> {
                    // the sweeping diagonal arc, bottom-right -> top-left
                    val steps = 9
                    boltPath.moveTo(w * 0.92f, h * 0.92f)
                    for (i in 1..steps) {
                        val t = i / steps.toFloat()
                        val jitter = if (i == steps) 0f
                                else (rnd.nextFloat() - 0.5f) * w * 0.12f
                        boltPath.lineTo(w * (0.92f - 0.84f * t) + jitter,
                                h * (0.92f - 0.84f * t) - jitter * 0.5f)
                    }
                }
                Mode.SHUTDOWN -> { /* drawn dynamically — the collapsing horizon */ }
            }
        }

        fun start(onDone: () -> Unit) {
            // v1.4.37-beta8 (P3): the three signatures' durations scale with
            // the global Motion tier (Off never reaches here — enabled()
            // gates it; Fast/Slow stretch the arcs with everything else)
            val dur = Motion.ms(getContext(), when (mode) {
                Mode.STARTUP -> 520L
                Mode.NEW_TAB -> 310L
                Mode.SHUTDOWN -> 340L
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
                start()
            }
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

        private fun drawStartup(c: Canvas, w: Float, h: Float) {
            val bgAlpha = ((1f - ((progress - 0.45f) / 0.55f).coerceIn(0f, 1f)) * 255).toInt()
            fillPaint.color = (canvasBg and 0x00FFFFFF) or (bgAlpha shl 24)
            c.drawRect(0f, 0f, w, h, fillPaint)

            val strikeAlpha = ((1f - ((progress - 0.35f) / 0.45f).coerceIn(0f, 1f)) * 255).toInt()
            if (strikeAlpha > 0) {
                val clipH = h * (progress / 0.35f).coerceAtMost(1f)
                c.save()
                c.clipRect(0f, 0f, w, clipH)
                glowPaint.strokeWidth = Fx.dp(context, 9) * 1f
                glowPaint.alpha = strikeAlpha
                corePaint.strokeWidth = Fx.dp(context, 3) * 1f
                corePaint.alpha = strikeAlpha
                c.drawPath(boltPath, glowPaint)
                c.drawPath(branchPath, glowPaint)
                c.drawPath(boltPath, corePaint)
                c.restore()
            }

            // the central radial bloom at the impact point
            if (progress > 0.28f) {
                val t = ((progress - 0.28f) / 0.72f).coerceIn(0f, 1f)
                val r = w * 0.65f * t
                val a = ((1f - t) * 140).toInt()
                fillPaint.shader = RadialGradient(
                        w * 0.5f, h * 0.52f, r.coerceAtLeast(1f),
                        (accent and 0x00FFFFFF) or (a shl 24),
                        accent and 0x00FFFFFF, Shader.TileMode.CLAMP
                )
                c.drawCircle(w * 0.5f, h * 0.52f, r, fillPaint)
                fillPaint.shader = null
            }
        }

        private fun drawNewTab(c: Canvas, w: Float, h: Float) {
            val alpha = (((1f - progress) * 235).toInt()).coerceAtLeast(0)
            glowPaint.strokeWidth = Fx.dp(context, 7) * 1f
            glowPaint.alpha = alpha
            corePaint.strokeWidth = Fx.dp(context, 2) * 1f
            corePaint.alpha = alpha
            c.drawPath(boltPath, glowPaint)
            c.drawPath(boltPath, corePaint)

            // the kinetic sparks radiating from the center
            fillPaint.color = (accent and 0x00FFFFFF) or (alpha shl 24)
            for (s in sparks) {
                val rad = Math.toRadians(s[0].toDouble())
                val dist = w * s[1] * progress
                val sx = w * 0.5f + (cos(rad) * dist).toFloat()
                val sy = h * 0.5f + (sin(rad) * dist).toFloat()
                c.drawCircle(sx, sy, s[2] * (1f - progress * 0.5f), fillPaint)
            }
        }

        private fun drawShutdown(c: Canvas, w: Float, h: Float) {
            // phase 1 (0..0.65): the vertical collapse to the horizon;
            // phase 2 (0.65..1): the horizon contracts into the final spark
            val cy = h * 0.5f
            val darkAlpha = (progress * 255).toInt().coerceIn(0, 255)
            fillPaint.color = (canvasBg and 0x00FFFFFF) or (darkAlpha shl 24)

            if (progress < 0.65f) {
                val t = progress / 0.65f
                val bandHalfH = (h * 0.5f) * (1f - t)
                c.drawRect(0f, 0f, w, cy - bandHalfH, fillPaint)
                c.drawRect(0f, cy + bandHalfH, w, h, fillPaint)

                glowPaint.strokeWidth = Fx.dp(context, 6) * 1f
                glowPaint.alpha = (t * 255).toInt()
                c.drawLine(0f, cy - bandHalfH, w, cy - bandHalfH, glowPaint)
                c.drawLine(0f, cy + bandHalfH, w, cy + bandHalfH, glowPaint)
            } else {
                c.drawRect(0f, 0f, w, h, fillPaint)
                val t = (progress - 0.65f) / 0.35f
                val halfW = (w * 0.5f) * (1f - t)
                val lineAlpha = ((1f - t) * 255).toInt()
                glowPaint.strokeWidth = Fx.dp(context, 8) * 1f
                glowPaint.alpha = lineAlpha
                corePaint.strokeWidth = Fx.dp(context, 2) * 1f
                corePaint.alpha = lineAlpha
                c.drawLine(w * 0.5f - halfW, cy, w * 0.5f + halfW, cy, glowPaint)
                c.drawLine(w * 0.5f - halfW, cy, w * 0.5f + halfW, cy, corePaint)
            }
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
