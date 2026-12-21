package com.bolt.browser.util

import android.animation.Animator
import android.animation.AnimatorListenerAdapter
import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Matrix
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
 * three DISTINCT procedural lifecycle animations, pure Canvas — zero
 * dependencies, zero assets (the size law): STARTUP, NEW_TAB, SHUTDOWN.
 *
 * v1.4.37-beta12 (P7) — the radial ember family (the rings) replaced the
 * jagged top-down bolt: every mode painted LIVE geometry measured from
 * the exact CENTER of the viewport.
 *
 * v1.4.37-beta13 (P7) — THE BOLT-ZOOM FAMILY (the maintainer's field
 * round: "the radial circle animation is not nice either. Maybe use a
 * bolts logo shaped lightning zooming in and out of the screen from the
 * center of screen"). THE RINGS ARE RETIRED — the mark itself is the
 * animation now: THE BOLT GLYPH (the launcher's own Material bolt shape,
 * hand-built as a Path — zero assets, the size law) zooms IN from the
 * center of the screen, breathes, and zooms back OUT, every phase
 * eased, every exit a pure CROSS-FADE:
 *
 *  1. STARTUP "BOLT BLOOM" — the bolt RISES from a third-size spark at
 *     the exact center (33% → 54% of the screen's short side), settling a
 *     few degrees of rotation as it lands; the micro-sparks radiate
 *     outward with it; the family holds one long breath, then zooms back
 *     OUT while the whole painting cross-fades away.
 *  2. NEW_TAB "CENTER BOLT" — THE MOST-USED LAW (the quietest member):
 *     a bolt (36%) zooms in, dwells, and cross-fades out on the same
 *     curve — one clear statement, never a cheap flash.
 *  3. SHUTDOWN "BOLT EMBER" — the veil cross-fades in while a BIG bolt
 *     (70%) zooms OUT into a small bright mark at the center that fades
 *     last — the power draining back into the mark.
 *
 * v1.4.37-beta14 (P7) — THE READ-THE-MARK ROUND (the maintainer's field
 * report: "the animation takes too long to load and stays too short to
 * clearly see what it is — make it at least clearer and understandable,
 * make all the animation speeds slower… also probably better to keep a
 * blank background while the animation fires"). THE PACING LAW:
 *  - THE BLANK CANVAS: every mode paints the theme's own canvas color,
 *    fully opaque, from the VERY FIRST frame — the mark reads against a
 *    clean blank background, and the canvas itself cross-fades away in
 *    the exit phase (never a hard cut onto the page);
 *  - THE SHORT LEAD-IN: the glyph is at full alpha by ~12% of the run
 *    (was ~24%) and starts from a THIRD of its size (not a point) —
 *    no long "nothing is happening" ramp;
 *  - THE LONG DWELL: the full-size breath holds ~42-46% of the run
 *    (was 16%) — the mark is clearly readable, not a flash;
 *  - THE SLOWER BASELINES: 1000 / 800 / 850ms (was 820 / 650 / 700),
 *    and every Motion tier is slower too (Fast 0.80x / Normal 1.25x /
 *    Slow 1.9x — the slower-everything law) — every mode, every
 *    setting, visibly calmer than beta13.
 *
 * v1.4.37-beta15 (P8) — THE RESPONSIVENESS ROUND (the maintainer's field
 * report: "the browser feels a bit sluggish when loading sites and
 * registering clicks"): STARTUP keeps its long readable run (once per
 * process — the splash) and SHUTDOWN keeps its 850ms ember, but the
 * MOST-USED member TRIMS: NEW_TAB runs 520ms (was 800) — the mark still
 * rises, dwells and reads (the same lead-in/dwell pacing on a shorter
 * clock), but the opaque canvas no longer gates a full second of fresh
 * content on every new tab. The Motion tiers return to the beta8–13
 * pace (Fast 0.65x / Normal 1.0x / Slow 1.5x), so every transition
 * around the mark lands snappy again.
 *
 * THE SMOOTHNESS LAW: every curve is an eased cubic (no flicker
 * functions, no alpha jumps); the exit phase of every mode is a pure
 * alpha cross-fade. The baselines are [Motion.ms]-scaled (Off plays
 * nothing), the theme-accordance law keeps the core as the live accent
 * blended toward white, and the rendering keeps THE THREE LAYERED
 * FILLS (the wide soft glow + the mid accent body + the bright lit
 * core) with zero BlurMaskFilter / software layers.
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

        /**
         * The transition uses the same flat-cap Bolt silhouette as the
         * refreshed launcher marks, mapped into a 24x24 viewport. It spans
         * x [6.5..18], y [3.5..20.5] and stays centered at (12, 12).
         */
        private val boltShape = Path().apply {
            moveTo(9.75f, 3.5f)
            lineTo(15.375f, 3.5f)
            lineTo(12.5f, 10f)
            lineTo(18f, 10f)
            lineTo(9.5f, 20.5f)
            lineTo(11f, 13f)
            lineTo(6.5f, 13f)
            close()
        }

        /** Angular discharge filaments add a restrained electric edge to the glyph. */
        private val dischargeShape = Path().apply {
            moveTo(16.6f, 6.1f); lineTo(18.3f, 4.8f); lineTo(17.4f, 7.0f)
            moveTo(18.1f, 12.2f); lineTo(19.5f, 11.1f); lineTo(18.9f, 13.2f)
            moveTo(6.8f, 16.0f); lineTo(5.2f, 17.4f); lineTo(6.0f, 15.2f)
            moveTo(10.4f, 21.3f); lineTo(9.2f, 22.5f); lineTo(10.8f, 21.9f)
        }

        private val glyphMatrix = Matrix()

        // THE THREE LAYERED FILLS (no BlurMaskFilter, no software layer):
        // [0] the wide soft outer glow (a magnified silhouette, low alpha),
        // [1] the mid accent body,
        // [2] the bright lit core (the theme-accordance derivation).
        private val fills = Array(3) { Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.FILL
        } }
        private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        private val dischargeAccentPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
            strokeWidth = 0.95f
        }
        private val dischargeCorePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
            strokeWidth = 0.38f
        }

        init {
            fills[0].color = accent
            fills[1].color = accent
            fills[2].color = coreColor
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
            // v1.4.37-beta14 (P7) — the slower baselines (the read-the-mark
            // round: a longer, clearly readable run; Motion-scaled — Off never
            // reaches here; Fast/Normal/Slow scale with the tier).
            // v1.4.37-beta15 (P8) — THE RESPONSIVENESS ROUND: NEW_TAB (the
            // most-used door — every fresh tab) trims 800 -> 520ms so the
            // opaque canvas never gates a full second of content; STARTUP
            // keeps its once-per-process readable bloom and SHUTDOWN its ember
            val dur = Motion.ms(getContext(), when (mode) {
                Mode.STARTUP -> 1000L
                Mode.NEW_TAB -> 520L
                Mode.SHUTDOWN -> 850L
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

        /**
         * THE CENTER-OUT LAW: the glyph's target height rides the screen's
         * SHORT SIDE (a wide landscape keeps the bolt on the same scale),
         * and the bolt's center is the viewport's EXACT center — the zoom
         * radiates from the middle of the screen, never an edge.
         */
        private fun glyphHeight(w: Float, h: Float): Float = Math.min(w, h) * 0.54f

        /**
         * paints the bolt at [cx, cy] with a glyph height of [heightPx],
         * rotated [deg] degrees, at [alpha] — the three-layer electricity:
         * the glow (a 1.22x silhouette), the 1.08x accent body, the core.
         */
        private fun drawBolt(c: Canvas, cx: Float, cy: Float,
                heightPx: Float, deg: Float, alpha: Int) {
            if (alpha <= 0 || heightPx <= 0.5f) return
            val s = heightPx / 18f          // the glyph spans 18 units tall
            drawLayer(c, cx, cy, s * 1.22f, deg, alpha * 0.18f, fills[0])
            drawLayer(c, cx, cy, s * 1.08f, deg, alpha * 0.62f, fills[1])
            drawLayer(c, cx, cy, s, deg, alpha.toFloat(), fills[2])
            drawDischarges(c, cx, cy, s, deg, alpha)
        }

        /** Crisp accent-and-core filaments branch from the silhouette edges. */
        private fun drawDischarges(c: Canvas, cx: Float, cy: Float,
                s: Float, deg: Float, alpha: Int) {
            if (alpha <= 0) return
            glyphMatrix.reset()
            if (deg != 0f) glyphMatrix.setRotate(deg, 12f, 12f)
            glyphMatrix.postScale(s, s)
            glyphMatrix.postTranslate(cx - 12f * s, cy - 12f * s)
            val accentAlpha = (alpha * 0.72f).toInt().coerceIn(0, 255)
            val coreAlpha = (alpha * 0.82f).toInt().coerceIn(0, 255)
            dischargeAccentPaint.color = accent
            dischargeAccentPaint.alpha = accentAlpha
            dischargeCorePaint.color = coreColor
            dischargeCorePaint.alpha = coreAlpha
            val sc = c.save()
            c.concat(glyphMatrix)
            c.drawPath(dischargeShape, dischargeAccentPaint)
            c.drawPath(dischargeShape, dischargeCorePaint)
            c.restoreToCount(sc)
        }

        /** one filled pass of the glyph (the matrix centers + scales +
         *  rotates the 24x24 shape around its own (12, 12)). */
        private fun drawLayer(c: Canvas, cx: Float, cy: Float, s: Float,
                deg: Float, alpha: Float, paint: Paint) {
            if (alpha <= 0f || s <= 0f) return
            paint.alpha = alpha.toInt().coerceIn(0, 255)
            glyphMatrix.reset()
            if (deg != 0f) {
                glyphMatrix.setRotate(deg, 12f, 12f)
            }
            glyphMatrix.postScale(s, s)
            glyphMatrix.postTranslate(cx - 12f * s, cy - 12f * s)
            paint.shader = null
            val sc = c.save()
            c.concat(glyphMatrix)
            c.drawPath(boltShape, paint)
            c.restoreToCount(sc)
        }

        /** a soft radial glow centered at (cx, cy) — the ember fill. */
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
            // "BOLT BLOOM" — v1.4.37-beta14 (P7), THE READ-THE-MARK PACING:
            // the BLANK CANVAS (the theme's own canvas color, opaque) from
            // the very first frame; the mark rises from a THIRD of its size
            // (the short lead-in — full alpha by 12% of the run), lands at
            // 54% of the short side, holds one LONG breath (the dwell —
            // 42% of the run, the "clearly see what it is" ask), then the
            // whole painting zooms OUT and cross-fades away onto the app
            val cx = w * 0.5f
            val cy = h * 0.5f
            val maxH = glyphHeight(w, h)
            val fade: Float
            val zoom: Float
            val rot: Float
            val canvasFade: Float
            if (progress < 0.28f) {
                val p = easeOutCubic(progress / 0.28f)
                zoom = 0.33f + 0.67f * p          // the zoom IN (from a third)
                fade = (progress / 0.12f).coerceIn(0f, 1f)   // the short lead-in
                rot = -8f * (1f - p)              // the settle
                canvasFade = 1f
            } else if (progress < 0.70f) {
                val p = (progress - 0.28f) / 0.42f
                zoom = 1f + 0.05f * Math.sin(p * Math.PI).toFloat()  // the LONG breath
                fade = 1f
                rot = 0f
                canvasFade = 1f
            } else {
                val p = easeOutCubic((progress - 0.70f) / 0.30f)
                zoom = 1.05f - 0.88f * p          // the zoom OUT
                fade = 1f - p                     // the cross-fade exit
                rot = 0f
                canvasFade = 1f - p               // the canvas fades WITH the mark
            }

            // THE BLANK CANVAS — opaque from frame 0, it fades only with
            // the exit (the "blank background while the animation fires"
            // law); a whisper of the accent wash rides it while it lives
            if (canvasFade > 0f) {
                val a = (canvasFade * 255f).toInt().coerceIn(0, 255)
                fillPaint.color = (canvasBg and 0x00FFFFFF) or (a shl 24)
                c.drawRect(0f, 0f, w, h, fillPaint)
                val wash = (canvasFade * 14f).toInt().coerceIn(0, 14)
                if (wash > 0) {
                    fillPaint.color = (accent and 0x00FFFFFF) or (wash shl 24)
                    c.drawRect(0f, 0f, w, h, fillPaint)
                }
            }

            // a faint center glow under the breathing mark
            radialGlow(c, cx, cy, maxH * 0.8f * zoom,
                    (fade * canvasFade * 70f).toInt().coerceIn(0, 70), coreColor)

            drawBolt(c, cx, cy, maxH * zoom, rot,
                    (fade * canvasFade * 255f).toInt().coerceIn(0, 255))

            // the micro-sparks radiate outward with the family
            val sparkA = (fade * canvasFade * 200f).toInt().coerceIn(0, 200)
            if (sparkA > 0) {
                fillPaint.color = (coreColor and 0x00FFFFFF) or (sparkA shl 24)
                val dist = easeOutCubic(progress.coerceIn(0f, 1f))
                val ring = Math.min(w, h) * 0.5f
                for (s in sparks) {
                    val rad = Math.toRadians(s[0].toDouble())
                    val d = ring * s[1] * dist
                    val sx = cx + (cos(rad) * d).toFloat()
                    val sy = cy + (sin(rad) * d).toFloat()
                    c.drawCircle(sx, sy, s[2] * (1f - progress * 0.55f), fillPaint)
                }
            }
        }

        private fun drawNewTab(c: Canvas, w: Float, h: Float) {
            // "CENTER BOLT" — v1.4.37-beta14 (P7), the read-the-mark pacing:
            // the BLANK CANVAS from frame 0, a slightly bigger mark (36%),
            // the SHORT lead-in (full alpha by 10%), a real DWELL (26% of the
            // run at full size), then the cross-fade exit — still the
            // quietest member, but the mark is clearly readable now
            val cx = w * 0.5f
            val cy = h * 0.5f
            val maxH = Math.min(w, h) * 0.36f
            val zoom: Float
            val fade: Float
            val canvasFade: Float
            if (progress < 0.26f) {
                val p = easeOutCubic(progress / 0.26f)
                zoom = 0.33f + 0.67f * p
                fade = (progress / 0.10f).coerceIn(0f, 1f)
                canvasFade = 1f
            } else if (progress < 0.64f) {
                val p = (progress - 0.26f) / 0.38f
                zoom = 1f + 0.04f * Math.sin(p * Math.PI).toFloat()   // the dwell
                fade = 1f
                canvasFade = 1f
            } else {
                val p = easeOutCubic((progress - 0.64f) / 0.36f)
                zoom = 1f - 0.45f * p
                fade = 1f - p
                canvasFade = 1f - p
            }
            // THE BLANK CANVAS (opaque from frame 0, fades with the exit)
            if (canvasFade > 0f) {
                val a = (canvasFade * 255f).toInt().coerceIn(0, 255)
                fillPaint.color = (canvasBg and 0x00FFFFFF) or (a shl 24)
                c.drawRect(0f, 0f, w, h, fillPaint)
            }
            drawBolt(c, cx, cy, maxH * zoom, 0f,
                    (fade * canvasFade * 235f).toInt().coerceIn(0, 255))
        }

        private fun drawShutdown(c: Canvas, w: Float, h: Float) {
            // "BOLT EMBER" — v1.4.37-beta14 (P7): the blank veil reaches
            // full opacity by 45% of the run (was 70%) — the whole
            // contraction reads against the clean blank canvas — while a
            // BIG mark (70%) zooms OUT into a small bright mark at the
            // center that fades last — the power draining back into the
            // glyph
            val cx = w * 0.5f
            val cy = h * 0.5f
            val veil = (progress / 0.45f).coerceIn(0f, 1f)
            fillPaint.color = (canvasBg and 0x00FFFFFF)
                    .or(((veil * 255).toInt().coerceIn(0, 255)) shl 24)
            c.drawRect(0f, 0f, w, h, fillPaint)

            val contract = easeOutCubic(progress.coerceIn(0f, 1f))
            val maxH = Math.min(w, h) * 0.70f
            val zoom = 1f - 0.92f * contract            // big -> small
            val boltA = ((1f - progress * 0.75f) * 255f).toInt().coerceIn(0, 255)
            drawBolt(c, cx, cy, maxH * zoom, 0f, boltA)

            // the ember glow: brightens as the mark contracts, fades in
            // the final 20%
            val emberA = if (progress < 0.8f)
                    ((progress / 0.8f) * 235f).toInt().coerceIn(0, 235)
                    else (235f * (1f - (progress - 0.8f) / 0.2f)).toInt().coerceIn(0, 235)
            radialGlow(c, cx, cy, Math.min(w, h) * 0.08f + 1f, emberA, coreColor)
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
