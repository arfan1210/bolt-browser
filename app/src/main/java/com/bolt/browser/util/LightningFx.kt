package com.bolt.browser.util

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.PathMeasure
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
import kotlin.math.abs
import kotlin.random.Random

/**
 * v1.4.37-beta7 (P6) — THE LIGHTNING FX (Electric Zen, the spec §7):
 * three DISTINCT procedural lifecycle animations, pure Canvas — zero
 * dependencies, zero assets (the size law):
 *
 *  1. STARTUP  "Ignition Strike": a jagged FULL-SCREEN plasma bolt strikes
 *     from top to bottom, forks twice, blooms radially and dissolves into
 *     the live browser. NON-BLOCKING by construction: the overlay rides
 *     the decor ABOVE the live chrome — the WebView/tab restore, the
 *     prewarm and the first layout all run underneath it. Once per process
 *     (a warm resume never re-strikes).
 *  2. NEW_TAB  "Arc Warp": a fast diagonal electric arc sweeps across the
 *     viewport with radiating micro-sparks as the new tab fades in
 *     (openNewTab's own door).
 *  3. SHUTDOWN "Static Collapse": the viewport compresses vertically into
 *     a glowing electric horizon line, then the line contracts horizontally
 *     into a final spark before finish().
 *
 * v1.4.37-beta9 (T4) — THE FULL-SCREEN UPGRADE (Gemini's round §4): the
 * strike now spans the WHOLE viewport on [PathMeasure] propagation (the
 * old bolt stopped at 52% height — a widget-sized flick), the baseline is
 * LONGER and clearly readable (~650–900ms, [Motion.ms]-scaled; Off still
 * plays nothing), and the rendering is THREE LAYERED STROKES — a wide
 * low-alpha accent glow, a mid accent stroke and a bright core (the live
 * accent blended toward white — the theme-accordance law's own lit color,
 * shared with the halo's spark head) —
 * with the heavy [android.graphics.BlurMaskFilter] + LAYER_TYPE_SOFTWARE
 * pair RETIRED (it forced a slow software layer on every frame of the
 * full-screen redraw; the layered strokes read the same on the GPU). The
 * three-phase law: 0–25% rapid strike propagation + a subtle ambient
 * flash (~10% alpha), 25–55% one-two energy flickers lighting the
 * secondary forks, 55–100% the smooth afterglow fade-out. The animator
 * now CANCELS in onDetachedFromWindow — an activity death mid-strike can
 * never leak a running animator on a detached view.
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
        // instead of the hardcoded white-gold pair — the strike reads as the
        // current theme's electricity on every skin (violet-lit in private)
        private val coreColor = androidx.core.graphics.ColorUtils
                .blendARGB(accent, 0xFFFFFFFF.toInt(), 0.62f)
        private val canvasBg = ZenTokens.canvas(context)
        private var progress = 0f

        private val boltPath = Path()
        private val forkPaths = ArrayList<Path>()
        private val sparks = Array(14) { floatArrayOf(0f, 0f, 0f, 0f) }
        private lateinit var boltMeasure: PathMeasure
        private val forkMeasures = ArrayList<PathMeasure>()
        private val drawPath = Path()

        // THE THREE LAYERED STROKES (no BlurMaskFilter, no software layer):
        // [0] the wide soft outer glow (accent, low alpha),
        // [1] the mid accent stroke,
        // [2] the bright white-gold/violet core.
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
            forkPaths.clear()
            forkMeasures.clear()
            when (mode) {
                Mode.STARTUP -> {
                    // v1.4.37-beta9 (T4): the strike now spans the WHOLE
                    // viewport — top edge to bottom edge (the old 52%-height
                    // bolt read as a small widget flash, not a strike)
                    var x = w * 0.5f
                    var y = 0f
                    boltPath.moveTo(x, y)
                    val steps = 12
                    for (i in 1..steps) {
                        y = (h * 0.98f) * (i / steps.toFloat())
                        x = w * 0.5f + (if (i == steps) 0f
                                else (rnd.nextFloat() - 0.5f) * w * 0.22f)
                        boltPath.lineTo(x, y)
                        if (i == 4 || i == 7 || i == 10) {
                            // the SECONDARY FORKS — lit during the flicker
                            // phase (25–55%), each its own measurable path
                            val fp = Path()
                            val dir = if (i == 4 || i == 10) -1f else 1f
                            fp.moveTo(x, y)
                            fp.lineTo(x + dir * w * 0.16f, y + h * 0.06f)
                            fp.lineTo(x + dir * w * 0.26f, y + h * 0.13f)
                            forkPaths.add(fp)
                            forkMeasures.add(PathMeasure(fp, false))
                        }
                    }
                }
                Mode.NEW_TAB -> {
                    // the sweeping diagonal arc, bottom-right -> top-left
                    // (now the full diagonal — corner to corner)
                    val steps = 10
                    boltPath.moveTo(w * 0.96f, h * 0.96f)
                    for (i in 1..steps) {
                        val t = i / steps.toFloat()
                        val jitter = if (i == steps) 0f
                                else (rnd.nextFloat() - 0.5f) * w * 0.14f
                        boltPath.lineTo(w * (0.96f - 0.92f * t) + jitter,
                                h * (0.96f - 0.92f * t) - jitter * 0.5f)
                    }
                    // one diagonal fork for the flicker phase
                    val fp = Path()
                    fp.moveTo(w * 0.55f, h * 0.45f)
                    fp.lineTo(w * 0.35f, h * 0.52f)
                    fp.lineTo(w * 0.18f, h * 0.42f)
                    forkPaths.add(fp)
                    forkMeasures.add(PathMeasure(fp, false))
                }
                Mode.SHUTDOWN -> { /* drawn dynamically — the collapsing horizon */ }
            }
            boltMeasure = PathMeasure(boltPath, false)
        }

        fun start(onDone: () -> Unit) {
            // v1.4.37-beta9 (T4): the longer, clearly readable baseline
            // (~650–900ms) scaled by the global Motion tier — Off never
            // reaches here (enabled() gates it); Fast/Slow stretch the
            // arcs with everything else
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

        /** the flicker phase's energy curve (25–55%): one-two pulses that
         *  light the secondary forks — a fast sine whose magnitude decays
         *  toward the afterglow. */
        private fun flickerEnergy(p: Float): Float {
            if (p < 0.25f || p > 0.60f) return 0f
            val t = (p - 0.25f) / 0.35f
            val pulse = abs(sin(t * Math.PI * 2.0).toFloat())
            return (pulse * (1f - t * 0.35f)).coerceIn(0f, 1f)
        }

        /** draw [p] of a measured path into [drawPath] (the propagation). */
        private fun segmentOf(m: PathMeasure, p: Float): Path {
            drawPath.reset()
            m.getSegment(0f, m.length * p.coerceIn(0f, 1f), drawPath, true)
            return drawPath
        }

        /** paint the three-layer law on a prepared path with a master alpha. */
        private fun paintLayers(c: Canvas, path: Path, alpha: Int,
                                flickerBoost: Float = 0f) {
            if (alpha <= 0) return
            // [0] the wide soft outer glow: 16dp at ~22% of master alpha
            strokes[0].strokeWidth = Fx.dp(context, 16) * 1f
            strokes[0].alpha = (alpha * 0.22f * (1f + flickerBoost)).toInt().coerceAtMost(255)
            // [1] the mid accent stroke: 6dp at ~70%
            strokes[1].strokeWidth = Fx.dp(context, 6) * 1f
            strokes[1].alpha = (alpha * (0.70f + flickerBoost * 0.3f)).toInt().coerceAtMost(255)
            // [2] the bright white-gold core: 2.5dp at full
            strokes[2].strokeWidth = Fx.dp(context, 5) / 2f
            strokes[2].alpha = alpha
            c.drawPath(path, strokes[0])
            c.drawPath(path, strokes[1])
            c.drawPath(path, strokes[2])
        }

        private fun drawStartup(c: Canvas, w: Float, h: Float) {
            // THE THREE-PHASE LAW:
            // 0–25%  the rapid full-screen strike propagation + the subtle
            //        ambient flash (~10% alpha accent wash);
            // 25–55% one-two energy flickers lighting the secondary forks;
            // 55–100% the smooth afterglow fade-out (bolt + forks + wash).
            val strikeEnd = (progress / 0.25f).coerceIn(0f, 1f)
            val fl = flickerEnergy(progress)
            val afterglow = when {
                progress < 0.55f -> 1f
                else -> (1f - (progress - 0.55f) / 0.45f).coerceIn(0f, 1f)
            }
            val master = (afterglow * (0.85f + fl * 0.15f) * 255f).toInt().coerceIn(0, 255)

            // the ambient flash: a subtle ~10% alpha accent wash over the
            // whole viewport while the strike propagates, decaying with it
            val flashA = (strikeEnd * (1f - progress * 0.6f) * 26).toInt().coerceIn(0, 26)
            if (flashA > 0) {
                fillPaint.color = (accent and 0x00FFFFFF) or (flashA shl 24)
                c.drawRect(0f, 0f, w, h, fillPaint)
            }

            // the propagated bolt (all three layers)
            if (master > 0 && strikeEnd > 0f) {
                paintLayers(c, segmentOf(boltMeasure, strikeEnd), master, fl * 0.6f)
            }

            // the secondary forks light up with the flicker (25–55%) —
            // each fork its own propagation, each flicker pulse lighting more
            if (fl > 0f || progress > 0.30f) {
                val forkEnd = if (progress < 0.25f) 0f
                        else ((progress - 0.25f) / 0.30f).coerceIn(0f, 1f)
                for (fm in forkMeasures) {
                    paintLayers(c, segmentOf(fm, forkEnd),
                            (master * (0.55f + fl * 0.45f)).toInt().coerceIn(0, 255))
                }
            }

            // the central radial bloom at the midpoint (the impact glow)
            if (progress > 0.18f && afterglow > 0f) {
                val t = ((progress - 0.18f) / 0.82f).coerceIn(0f, 1f)
                val r = w * 0.70f * t
                val a = ((1f - t) * 120).toInt()
                if (a > 0 && r > 1f) {
                    fillPaint.shader = RadialGradient(
                            w * 0.5f, h * 0.5f, r,
                            (accent and 0x00FFFFFF) or (a shl 24),
                            accent and 0x00FFFFFF, Shader.TileMode.CLAMP
                    )
                    c.drawCircle(w * 0.5f, h * 0.5f, r, fillPaint)
                    fillPaint.shader = null
                }
            }
        }

        private fun drawNewTab(c: Canvas, w: Float, h: Float) {
            // the same three-phase law on the diagonal: propagation
            // (0–30%), flicker+sparks (30–60%), afterglow fade (60–100%)
            val sweep = (progress / 0.30f).coerceIn(0f, 1f)
            val fl = flickerEnergy((progress - 0.05f).coerceIn(0f, 1f))
            val afterglow = when {
                progress < 0.60f -> 1f
                else -> (1f - (progress - 0.60f) / 0.40f).coerceIn(0f, 1f)
            }
            val alpha = (afterglow * 235f).toInt().coerceAtLeast(0)
            paintLayers(c, segmentOf(boltMeasure, sweep), alpha, fl * 0.5f)

            // the diagonal fork rides the flicker
            if (fl > 0f) {
                for (fm in forkMeasures) {
                    paintLayers(c, segmentOf(fm, fl),
                            (alpha * 0.6f).toInt().coerceAtMost(255))
                }
            }

            // the kinetic sparks radiating from the center
            fillPaint.color = (coreColor and 0x00FFFFFF) or (alpha shl 24)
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

                // the two horizon lines ride the three-layer law (a quick
                // flicker rides the last stretch before the contract)
                val fl = if (t > 0.7f) flickerEnergy(0.25f + t * 0.3f) else 0f
                drawGlowLine(c, 0f, cy - bandHalfH, w, cy - bandHalfH, (t * 255).toInt(), fl)
                drawGlowLine(c, 0f, cy + bandHalfH, w, cy + bandHalfH, (t * 255).toInt(), fl)
            } else {
                c.drawRect(0f, 0f, w, h, fillPaint)
                val t = (progress - 0.65f) / 0.35f
                val halfW = (w * 0.5f) * (1f - t)
                val lineAlpha = ((1f - t) * 255).toInt()
                drawGlowLine(c, w * 0.5f - halfW, cy, w * 0.5f + halfW, cy, lineAlpha, 0f)
            }
        }

        /** the three-layer law on a single line (the shutdown horizon). */
        private fun drawGlowLine(c: Canvas, x1: Float, y1: Float, x2: Float, y2: Float,
                                 alpha: Int, fl: Float) {
            if (alpha <= 0) return
            strokes[0].strokeWidth = Fx.dp(context, 14) * 1f
            strokes[0].alpha = (alpha * (0.25f + fl * 0.2f)).toInt().coerceAtMost(255)
            strokes[1].strokeWidth = Fx.dp(context, 5) * 1f
            strokes[1].alpha = (alpha * 0.72f).toInt().coerceAtMost(255)
            strokes[2].strokeWidth = Fx.dp(context, 2) * 1f
            strokes[2].alpha = alpha
            c.drawLine(x1, y1, x2, y2, strokes[0])
            c.drawLine(x1, y1, x2, y2, strokes[1])
            c.drawLine(x1, y1, x2, y2, strokes[2])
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
