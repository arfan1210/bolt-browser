package com.bolt.browser.util

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.ColorFilter
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.PixelFormat
import android.graphics.RadialGradient
import android.graphics.Shader
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * v1.4.37-beta6 (WIP 6, P1) — THE VOLT DESIGN SYSTEM ("Obsidian Voltage"
 * dark / "Daylight Paper" light — the Neon UI-overhaul master spec).
 *
 * The app is a Java-views app (no Jetpack Compose, per the zero-bloat law
 * and the size law), so the spec's drop-in Compose components are
 * FAITHFULLY REPLICATED in the existing custom-view system: every exact
 * color hex, corner radius, dimension, spring physics constant and gesture
 * the spec names lives HERE as the single source of truth (the spec's
 * integration checklist §7 — wire the scroll listener to the capsule
 * collapse, the progress to the sparkline, the swipe to TabManager, the
 * arc actions to the existing handlers, keep the APK light — is pinned by
 * scripts/test_v1437f.py).
 *
 * SKIN LAW: Voltage is a SIXTH skin (id 5), the new DEFAULT. The five
 * existing skins (Classic/Aura/Mono/Origins/Pulse) keep 100% of their
 * behavior — every Volt arm is gated on skinStyle()==5, so no prior gate
 * or field-proven look changes under a user's chosen skin.
 */
object Volt {

    // ---------------- "Obsidian Voltage" dark (OLED) tokens ----------------
    /** Canvas Base: #07090E — true-black OLED friendly. */
    const val CANVAS_DARK = 0xFF07090E.toInt()
    /** Glass Surface: #121722 at 90% alpha. */
    const val GLASS_DARK = 0xE6121722.toInt()
    /** Elevated Surface: #1B2232 at 94% alpha. */
    const val ELEVATED_DARK = 0xF01B2232.toInt()
    /** Hairline Border: #FFFFFF 12% (top) -> 4% (bottom). */
    const val BORDER_TOP = 0x26FFFFFF
    const val BORDER_BOTTOM = 0x0AFFFFFF
    /** Primary / Secondary text. */
    const val TEXT_PRIMARY = 0xFFF8FAFC.toInt()
    const val TEXT_SECONDARY = 0xFF94A3B8.toInt()
    /** Volt Accent Start / End: electric cyan -> electric indigo. */
    const val VOLT_CYAN = 0xFF38BDF8.toInt()
    const val VOLT_INDIGO = 0xFF818CF8.toInt()
    /** Shield / Secure. */
    const val SHIELD_EMERALD = 0xFF10B981.toInt()
    /** Incognito Accent. */
    const val INCOGNITO_VIOLET = 0xFFC084FC.toInt()
    /** Danger / Close. */
    const val DANGER_CORAL = 0xFFFB7185.toInt()

    // ---------------- "Daylight Paper" light tokens ----------------
    // The spec names the light language but gives no hexes; these mirror
    // the dark geometry on paper (the same accent PAIR rides both).
    const val CANVAS_LIGHT = 0xFFF8FAFC.toInt()
    const val GLASS_LIGHT = 0xE6F7F8FC.toInt()
    const val ELEVATED_LIGHT = 0xF2FFFFFF.toInt()
    const val INK = 0xFF0F172A.toInt()
    const val INK_DIM = 0xFF64748B.toInt()

    /** the deep, readable end of the volt pair on paper (signature accent). */
    const val VOLT_INDIGO_DEEP = 0xFF4F46E5.toInt()

    /** true when the CURRENT theme is the Voltage skin (skinStyle 5). */
    @JvmStatic fun isVolt(c: Context): Boolean =
        com.bolt.browser.util.Fx.skinStyle(c) == 5

    /** the active volt gradient pair: cyan -> indigo (brand, both modes). */
    @JvmStatic fun accentStart(c: Context): Int = VOLT_CYAN
    @JvmStatic fun accentEnd(c: Context): Int =
        if (com.bolt.browser.util.Prefs.get(c).isDark()) VOLT_INDIGO else VOLT_INDIGO_DEEP

    /** the incognito gradient pair: violet -> indigo. */
    @JvmStatic fun incognitoStart(c: Context): Int = INCOGNITO_VIOLET
    @JvmStatic fun incognitoEnd(c: Context): Int = VOLT_INDIGO

    // ---------------- drawables (Robolectric-safe: every arm guarded) ------

    /**
     * THE VOLT GRADIENT — electric cyan -> electric indigo, horizontal
     * (the bolt trigger, the sparkline, the +New Tab pill, the active
     * strip). incognito=true swaps in the violet->indigo pair.
     */
    @JvmStatic fun gradient(c: Context, incognito: Boolean): GradientDrawable {
        val g = GradientDrawable()
        g.orientation = GradientDrawable.Orientation.LEFT_RIGHT
        g.setColors(intArrayOf(
                if (incognito) incognitoStart(c) else accentStart(c),
                if (incognito) incognitoEnd(c) else accentEnd(c)))
        return g
    }

    /**
     * THE GLASS PILL — the spec's floating-chrome surface: translucent
     * glass fill + the 1dp HAIRLINE whose alpha fades 12% (top) -> 4%
     * (bottom) — a vertical-gradient stroke, which GradientDrawable cannot
     * express, hence the hand-drawn [HairlineDrawable]. Full pill (the
     * capsule's CircleShape).
     */
    @JvmStatic fun glassPill(c: Context): HairlineDrawable {
        val dark = com.bolt.browser.util.Prefs.get(c).isDark()
        return HairlineDrawable(
                if (dark) GLASS_DARK else GLASS_LIGHT,
                BORDER_TOP.toInt(), BORDER_BOTTOM.toInt(), Int.MAX_VALUE)
    }

    /** the elevated card fill (the arc nodes, the tab cards). */
    @JvmStatic fun elevated(c: Context, radiusDp: Int): GradientDrawable {
        val dark = com.bolt.browser.util.Prefs.get(c).isDark()
        val g = GradientDrawable()
        g.setColor(if (dark) ELEVATED_DARK else ELEVATED_LIGHT)
        g.setCornerRadius(Fx.dp(c, radiusDp).toFloat())
        return g
    }

    /**
     * THE AMBIENT GLOW — a subtle radial cyan->indigo wash at the top of
     * the start page (the spec's "radial cyan-indigo ambient glow"). Two
     * stacked radial washes at 9% / 7% alpha so it reads as light, never
     * as a banner.
     */
    @JvmStatic fun glow(c: Context): Drawable = GlowDrawable()

    /**
     * The gradient-swept TEXT paint the BOLT wordmark wears (a horizontal
     * volt shader on the TextView's paint — returned so callers can also
     * size/weight it). Falls back to the accent color when shaders are
     * unavailable (Robolectric / OEM oddities).
     */
    @JvmStatic fun applyWordmark(tv: android.widget.TextView) {
        try {
            var w = tv.width
            if (w <= 0) w = tv.layoutParams?.width ?: 0
            val span = if (w > 0) w.toFloat() else Fx.dp(tv.context, 220).toFloat()
            val p = tv.paint
            p.shader = LinearGradient(0f, 0f, span, 0f,
                    accentStart(tv.context), accentEnd(tv.context),
                    Shader.TileMode.CLAMP)
            tv.invalidate()
        } catch (t: Throwable) {
            try { tv.setTextColor(accentEnd(tv.context)) } catch (ignored: Throwable) {}
        }
    }

    /** volt text on the gradient (the pill labels): canvas-dark on the
     * bright gradient, paper ink in light mode — the highest-contrast
     * glyph color ON the gradient itself. */
    @JvmStatic fun onGradient(c: Context): Int =
        if (com.bolt.browser.util.Prefs.get(c).isDark()) CANVAS_DARK else 0xFF08101E.toInt()

    // ------------------------------------------------------------------
    // THE HAIRLINE — hand-drawn because the alpha-fade border is the law:
    // top rim 12% white -> bottom rim 4% white, 1dp, rounded to the pill.
    // ------------------------------------------------------------------
    class HairlineDrawable(
            private val fill: Int,
            private val rimTop: Int,
            private val rimBottom: Int,
            private val radiusPx: Int
    ) : Drawable() {
        private val paintFill = Paint(Paint.ANTI_ALIAS_FLAG)
        private val paintRim = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
        }
        private var rimShader: LinearGradient? = null
        private var shaderH = -1f

        override fun draw(cv: Canvas) {
            val w = bounds.width().toFloat()
            val h = bounds.height().toFloat()
            if (w <= 0f || h <= 0f) return
            val r = if (radiusPx >= Int.MAX_VALUE || radiusPx > h / 2f) h / 2f else radiusPx.toFloat()
            paintFill.color = fill
            cv.drawRoundRect(0f, 0f, w, h, r, r, paintFill)
            // the rim: top alpha -> bottom alpha, ~1dp
            val stroke = Math.max(1f, (h / 44f).coerceAtLeast(0.8f))
            try {
                if (rimShader == null || shaderH != h) {
                    val made = LinearGradient(0f, 0f, 0f, h, rimTop, rimBottom,
                            Shader.TileMode.CLAMP)
                    rimShader = made
                    paintRim.shader = made
                    shaderH = h
                }
            } catch (ignored: Throwable) {
                paintRim.shader = null
                paintRim.color = rimTop
            }
            paintRim.strokeWidth = stroke
            val half = stroke / 2f
            cv.drawRoundRect(half, half, w - half, h - half, r, r, paintRim)
        }

        override fun setAlpha(alpha: Int) {
            paintFill.alpha = alpha
            paintRim.alpha = alpha
            invalidateSelf()
        }
        override fun setColorFilter(cf: ColorFilter?) {}
        override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
    }

    /** the start-page ambient glow (two soft radial washes). */
    class GlowDrawable : Drawable() {
        private val p1 = Paint(Paint.ANTI_ALIAS_FLAG)
        private val p2 = Paint(Paint.ANTI_ALIAS_FLAG)
        override fun draw(cv: Canvas) {
            val w = bounds.width().toFloat()
            val h = bounds.height().toFloat()
            if (w <= 0f || h <= 0f) return
            try {
                if (p1.shader == null)
                    p1.shader = RadialGradient(w / 2f, h * 0.10f, w * 0.95f,
                            0x1738BDF8, 0x0038BDF8, Shader.TileMode.CLAMP)
                if (p2.shader == null)
                    p2.shader = RadialGradient(w * 0.72f, h * 0.22f, w * 0.80f,
                            0x12818CF8, 0x00818CF8, Shader.TileMode.CLAMP)
            } catch (ignored: Throwable) { return }
            cv.drawRect(0f, 0f, w, h, p1)
            cv.drawRect(0f, 0f, w, h, p2)
        }
        override fun setAlpha(alpha: Int) {}
        override fun setColorFilter(cf: ColorFilter?) {}
        override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
    }
}

/**
 * THE MOTION PHYSICS — the spec's spring constants, replicated natively
 * (no Compose, no androidx.dynamicanimation dependency; a ~40-line
 * semi-implicit-Euler spring ticked by ValueAnimator frames, driving ONLY
 * GPU-accelerated view properties: translationX/Y, rotation, scale, alpha,
 * and the capsule's height morph).
 *
 *   Standard UI Spring: dampingRatio 0.78f, stiffness MediumLow (400f)
 *   Snappy Gesture:     dampingRatio 0.65f, stiffness Medium (1500f)
 *   Radial Fan-Out:    dampingRatio 0.68f (the drop-in BoltArcMenu code's
 *                      bouncy()), stiffness MediumLow, 25 ms stagger/item
 *
 * (Spring.StiffnessMediumLow == 400f and StiffnessMedium == 1500f are the
 * framework's own constants — the physics is identical.)
 */
object VoltSprings {
    /** Java-side callbacks (fun interfaces = real SAMs for the Java callers). */
    fun interface FloatCb { fun on(f: Float) }
    fun interface EndCb { fun on() }

    const val DAMP_SMOOTH = 0.78f
    const val STIFF_SMOOTH = 400f     // Spring.StiffnessMediumLow
    const val DAMP_SNAPPY = 0.65f
    const val STIFF_SNAPPY = 1500f    // Spring.StiffnessMedium
    const val DAMP_BOUNCY = 0.68f
    const val STIFF_BOUNCY = 400f     // Spring.StiffnessMediumLow
    /** the radial fan's per-item stagger. */
    const val STAGGER_MS = 25L

    /**
     * Animate [from] to [end] with the given spring. The callback fires on
     * every frame with the integrated value; [onEnd] once settled. RETURNS
     * the animator — a caller mid-morph cancels the prior run before
     * starting the next (the capsule collapse law).
     */
    @JvmStatic fun animate(from: Float, end: Float, damping: Float, stiffness: Float,
                           onUpdate: FloatCb, onEnd: EndCb? = null): ValueAnimator {
        val omega = sqrt(stiffness)
        // settle time ~= 4 time-constants (underdamped): 4/(zeta*omega) sec
        val settleMs = ((4.0 / (damping.toDouble() * omega)) * 1000.0)
                .toLong().coerceIn(160L, 900L)
        var x = from
        var v = 0f
        var last = android.os.SystemClock.uptimeMillis()
        val va = ValueAnimator.ofFloat(0f, 1f)
        va.duration = settleMs
        va.addUpdateListener {
            val now = android.os.SystemClock.uptimeMillis()
            var dt = (now - last) / 1000f
            last = now
            if (dt <= 0f) return@addUpdateListener
            if (dt > 0.05f) dt = 0.05f   // a dropped frame never teleports
            // semi-implicit Euler, mass = 1
            val k = stiffness
            val cAmt = 2f * damping * omega
            val steps = Math.max(1, (dt / (1f / 120f)).toInt())   // sub-step for stiffness 1500
            val sd = dt / steps
            for (i in 0 until steps) {
                val a = k * (end - x) - cAmt * v
                v += a * sd
                x += v * sd
            }
            onUpdate.on(x)
        }
        va.addListener(object : android.animation.AnimatorListenerAdapter() {
            override fun onAnimationEnd(a: android.animation.Animator) {
                onUpdate.on(end)
                onEnd?.on()
            }
        })
        va.start()
        return va
    }

    /** the fan's polar placement for one node (index i of n) at progress p. */
    @JvmStatic fun polar(index: Int, count: Int, radiusPx: Float, progress: Float): FloatArray {
        val angleDeg = -82.0 + (index * (74.0 / (count - 1).coerceAtLeast(1)))
        val rad = Math.toRadians(angleDeg)
        return floatArrayOf(
                (cos(rad) * radiusPx * progress).toFloat(),
                (sin(rad) * radiusPx * progress).toFloat())
    }
}

/**
 * THE SHIELD TELEMETRY — the real stats behind the start-page telemetry
 * pill and the Arc's Shield badge. The BLOCKED-REQUEST counter is a real
 * count taken at the network veto points (BrowserActivity's two
 * FilterEngine.blocked arms). The "saved" figure is an HONEST ESTIMATE
 * (~15 KB per blocked request — the label says so, the constant is named
 * EST_KB, and the gate pins the wording); it never pretends to be measured.
 * Hosts never ride these numbers (the no-secret-diag law holds).
 */
object VoltStats {
    /** blocks counted in THIS process (the Arc badge); Java reads
     *  [sessionBlockedNow] (the field itself is Kotlin-private). */
    val sessionBlocked = java.util.concurrent.atomic.AtomicLong()

    @JvmStatic fun sessionBlockedNow(): Long = sessionBlocked.get()

    /** ~15 KB per blocked request — an ESTIMATE, labeled as one in the UI. */
    const val EST_KB_PER_BLOCK = 15L

    private const val KEY = "voltBlk"
    /** session count already folded into the persisted total (no double count). */
    private var flushed = 0L
    private var dirty = 0

    /** call at every network veto (cheap: an AtomicLong + a periodic flush). */
    @JvmStatic fun noteBlocked(c: Context) {
        sessionBlocked.incrementAndGet()
        dirty++
        if (dirty >= 8) {   // batch the JSON write; the last ≤7 ride the onStop flush
            dirty = 0
            flush(c)
        }
    }

    /** fold this session's new blocks into the persisted total (onStop). */
    @JvmStatic fun flush(c: Context) {
        try {
            val cur = sessionBlocked.get()
            if (cur == flushed) return
            com.bolt.browser.util.Prefs.get(c).set(KEY, persisted(c) + cur - flushed)
            flushed = cur
        } catch (ignored: Throwable) {}
    }

    private fun persisted(c: Context): Long =
        try { com.bolt.browser.util.Prefs.get(c).l(KEY, 0L) } catch (t: Throwable) { 0L }

    /** all-time blocked-request count (persisted + this session's unfushed). */
    @JvmStatic fun blockedAllTime(c: Context): Long = persisted(c) + sessionBlocked.get() - flushed

    /** the estimated KB saved, all-time. */
    @JvmStatic fun kbSavedEstimate(c: Context): Long = blockedAllTime(c) * EST_KB_PER_BLOCK

    /**
     * The telemetry pill's line: "1,420 Trackers Blocked • ≈48 MB Saved"
     * (real count + the labeled estimate).
     */
    @JvmStatic fun telemetryLine(c: Context): String {
        val n = blockedAllTime(c)
        val mb = kbSavedEstimate(c) / 1024L
        return "%,d Trackers Blocked • ≈%,d MB Saved".format(n, mb)
    }
}
