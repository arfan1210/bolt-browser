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
import kotlin.math.sqrt

/**
 * v1.4.37-beta6 (WIP 7, P1) — THE DESIGN SYSTEM, RE-TUNED TO ZEN (the calm
 * round: every constant now DELEGATES to [ZenTokens], the single source of
 * truth — warm neutrals, one calm terracotta accent, muted violet private,
 * 1px hairlines as the ONLY separator, 0dp elevation).
 *
 * History: wip6 shipped this object as the "Obsidian Voltage" neon system
 * (cyan #38BDF8 -> indigo #818CF8 over an icy #07090E OLED canvas). The
 * wip7 Zen round REMOVES the neon language entirely — the palette law is
 * now "warm neutrals": canvas #131315 / #F6F5F2, card #1C1C1F / #FFFFFF,
 * elevated #252529 / #ECEAE4, hairlines 9% white / 8% black, text #F2F1EE /
 * #1A1A1C, the calm accent #E8846B / #D4644A, private #A78BFA. The capsule
 * chrome rides a warm 80%-translucent glass with a UNIFORM 1px hairline
 * (the neon 12%->4% alpha-fade rim retired).
 *
 * The app is a Java-views app (no Jetpack Compose, per the zero-bloat law
 * and the size law); this object stays the Java-facing paint API for the
 * capsule/deck/start-page call sites (glassPill, gradient, elevated, the
 * wordmark) with values owned by ZenTokens. The springs (VoltSprings) and
 * the shield telemetry (VoltStats) survive unchanged — behavior is law.
 */
object Volt {

    // ---------------- dark (warm obsidian — delegated to ZenTokens) --------------
    /** Canvas: #131315 (was the neon #07090E OLED true-black). */
    const val CANVAS_DARK = ZenTokens.CANVAS_DARK
    /** Glass: the capsule fill — warm 80%-translucent obsidian. */
    const val GLASS_DARK = ZenTokens.GLASS_DARK
    /** Elevated card fill (the tab cards, the sheet pills). */
    const val ELEVATED_DARK = ZenTokens.ELEVATED_DARK
    /** Hairline — now UNIFORM (the neon 12%->4% fade retired; 9% white). */
    const val BORDER_TOP = ZenTokens.HAIRLINE_DARK
    const val BORDER_BOTTOM = ZenTokens.HAIRLINE_DARK
    /** Primary / Secondary text (warm off-white / warm gray). */
    const val TEXT_PRIMARY = ZenTokens.TEXT_DARK
    const val TEXT_SECONDARY = ZenTokens.TEXT2_DARK
    /**
     * The calm accent (dark #E8846B). The old cyan->indigo ELECTRIC PAIR is
     * RETIRED by the Zen palette law: one accent, no gradients — both ends
     * of the pair are the SAME terracotta so every legacy gradient call
     * site renders a calm solid. (Kept as a pair so no caller breaks.)
     */
    const val VOLT_CYAN = ZenTokens.ACCENT_DARK
    const val VOLT_INDIGO = ZenTokens.ACCENT_DARK
    /** Shield / Secure (a semantic green, unchanged by the calm round). */
    const val SHIELD_EMERALD = 0xFF10B981.toInt()
    /** Incognito Accent — the muted violet #A78BFA (was #C084FC). */
    const val INCOGNITO_VIOLET = ZenTokens.ACCENT_INCOGNITO
    /** Danger / Close. */
    const val DANGER_CORAL = 0xFFFB7185.toInt()

    // ---------------- light (warm paper — delegated to ZenTokens) --------------
    const val CANVAS_LIGHT = ZenTokens.CANVAS_LIGHT
    const val GLASS_LIGHT = ZenTokens.GLASS_LIGHT
    const val ELEVATED_LIGHT = 0xF5FFFFFF.toInt()
    const val INK = ZenTokens.TEXT_LIGHT
    const val INK_DIM = ZenTokens.TEXT2_LIGHT

    /** the light-mode accent (#D4644A — the deep end is the accent itself). */
    const val VOLT_INDIGO_DEEP = ZenTokens.ACCENT_LIGHT

    /** true when the CURRENT theme is the redesigned skin (skinStyle 5). */
    @JvmStatic fun isVolt(c: Context): Boolean =
        com.bolt.browser.util.Fx.skinStyle(c) == 5

    /** the calm accent — ONE color per mode (no gradient; solid by law). */
    @JvmStatic fun accentStart(c: Context): Int = ZenTokens.accent(c)
    @JvmStatic fun accentEnd(c: Context): Int = ZenTokens.accent(c)

    /** the incognito pair — the muted violet (solid). */
    @JvmStatic fun incognitoStart(c: Context): Int = ZenTokens.ACCENT_INCOGNITO
    @JvmStatic fun incognitoEnd(c: Context): Int = ZenTokens.ACCENT_INCOGNITO

    // ---------------- drawables (Robolectric-safe: every arm guarded) ------

    /**
     * THE CALM PILL PAINT — renders SOLID (the palette law retired the
     * electric gradient; start == end == the calm accent, so every legacy
     * gradient call site now paints one terracotta — incognito = violet).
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
     * THE GLASS PILL — the floating-capsule surface: the skin's own
     * 80% glass fill + the UNIFORM 1px hairline (the neon 12%->4% alpha
     * fade retired — a calm rim reads as one line). Full pill (the
     * capsule's CircleShape).
     * v1.4.37-beta13 (P6) — THE SKIN-ACCORDANCE LAW: the fill and the rim
     * read the LIVE skin's zen family (ZenTokens.glass / hairline) — on
     * Aura the capsule is violet glass over the violet browser, not the
     * Zen warm pair against it.
     */
    @JvmStatic fun glassPill(c: Context): HairlineDrawable {
        return HairlineDrawable(
                ZenTokens.glass(c),
                ZenTokens.hairline(c), ZenTokens.hairline(c), Int.MAX_VALUE)
    }

    /** the elevated card fill (the tab cards, the sheet pills). */
    @JvmStatic fun elevated(c: Context, radiusDp: Int): GradientDrawable {
        val g = GradientDrawable()
        g.setColor(ZenTokens.elevated(c))
        g.setCornerRadius(Fx.dp(c, radiusDp).toFloat())
        return g
    }

    /**
     * THE AMBIENT WASH — the calm replacement for the neon cyan->indigo
     * radial glow: ONE whisper-warm terracotta wash at 5% over the plain
     * canvas (never over a custom wallpaper — the wallpaper law). It
     * reads as warmth, not as light.
     */
    @JvmStatic fun glow(c: Context): Drawable =
            GlowDrawable(com.bolt.browser.util.Prefs.get(c).isDark())

    /**
     * The wordmark paint. The neon gradient sweep retired — the mark now
     * wears the calm accent as a SOLID shader (start == end), so the
     * typography reads calm; the graceful accent fallback stays.
     */
    @JvmStatic fun applyWordmark(tv: android.widget.TextView) {
        try {
            var w = tv.width
            if (w <= 0) w = tv.layoutParams?.width ?: 0
            val span = if (w > 0) w.toFloat() else Fx.dp(tv.context, 220).toFloat()
            val a = ZenTokens.accent(tv.context)
            val p = tv.paint
            p.shader = LinearGradient(0f, 0f, span, 0f, a, a, Shader.TileMode.CLAMP)
            tv.invalidate()
        } catch (t: Throwable) {
            try { tv.setTextColor(ZenTokens.accent(tv.context)) } catch (ignored: Throwable) {}
        }
    }

    /** text on the accent fill (the pill labels): warm white on terracotta,
     *  paper white in light mode — the highest-contrast glyph color ON the
     *  calm accent itself. */
    @JvmStatic fun onGradient(c: Context): Int = ZenTokens.onAccent(c)

    // ------------------------------------------------------------------
    // THE HAIRLINE — the Zen separator: a UNIFORM 1px rim on the rounded
    // pill (the wip6 alpha-fade rim law retired; same hand-drawn carrier).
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
            // the rim: a uniform 1px hairline (rimTop == rimBottom in Zen;
            // the gradient arm survives for any caller that still fades)
            val stroke = Math.max(1f, (h / 44f).coerceAtLeast(0.8f))
            try {
                if (rimTop == rimBottom) {
                    paintRim.shader = null
                    paintRim.color = rimTop
                } else if (rimShader == null || shaderH != h) {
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

    /** the start-page ambient wash (one soft warm radial). */
    class GlowDrawable(private val dark: Boolean) : Drawable() {
        private val p1 = Paint(Paint.ANTI_ALIAS_FLAG)
        override fun draw(cv: Canvas) {
            val w = bounds.width().toFloat()
            val h = bounds.height().toFloat()
            if (w <= 0f || h <= 0f) return
            try {
                if (p1.shader == null) {
                    // the calm terracotta at 5% -> 0% (was the 9%/7% cyan+indigo pair)
                    val c = (if (dark) ZenTokens.ACCENT_DARK else ZenTokens.ACCENT_LIGHT) and 0x00FFFFFF
                    val start = (0x0D shl 24) or c   // ~5% alpha
                    val end = (0x00 shl 24) or c
                    p1.shader = RadialGradient(w / 2f, h * 0.10f, w * 0.95f,
                            start, end, Shader.TileMode.CLAMP)
                }
            } catch (ignored: Throwable) { return }
            cv.drawRect(0f, 0f, w, h, p1)
        }
        override fun setAlpha(alpha: Int) {}
        override fun setColorFilter(cf: ColorFilter?) {}
        override fun getOpacity(): Int = PixelFormat.TRANSLUCENT
    }
}

/**
 * THE MOTION PHYSICS — the spring constants (wip6, unchanged by the calm
 * round: the capsule morph, the scrub home, and the sheet settles keep
 * their proven feel — calm is a palette/shape law, not a physics change).
 * A ~40-line semi-implicit-Euler spring ticked by ValueAnimator frames,
 * driving ONLY GPU-accelerated view properties. No new dependencies.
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
    /** the (legacy radial) per-item stagger — kept for the sheet settles. */
    const val STAGGER_MS = 25L

    /**
     * The polar fan placement — the wip6 arc's math. RETIRES with the arc
     * in wip7 P2 (the Zen round replaces the radial menu with the calm
     * ZenQuickSheet bottom sheet); kept compiling only for that handoff.
     */
    @JvmStatic fun polar(index: Int, count: Int, radiusPx: Float, progress: Float): FloatArray {
        val angleDeg = -82.0 + (index * (74.0 / (count - 1).coerceAtLeast(1)))
        val rad = Math.toRadians(angleDeg)
        return floatArrayOf(
                (kotlin.math.cos(rad) * radiusPx * progress).toFloat(),
                (kotlin.math.sin(rad) * radiusPx * progress).toFloat())
    }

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
}

/**
 * THE SHIELD TELEMETRY — the real stats behind the start-page telemetry
 * pill (unchanged by the calm round). The BLOCKED-REQUEST counter is a real
 * count taken at the network veto points (BrowserActivity's two
 * FilterEngine.blocked arms). The "saved" figure is an HONEST ESTIMATE
 * (~15 KB per blocked request — the label says so, the constant is named
 * EST_KB). Hosts never ride these numbers (the no-secret-diag law holds).
 */
object VoltStats {
    /** blocks counted in THIS process; Java reads [sessionBlockedNow]. */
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
