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
import android.os.SystemClock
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
 *
 * v1.4.37-beta57 — THE THREE DICTATED FAREWELLS + THE UNIFORM MARK. The owner
 * specified pika, wizard and neon closes in words, so they are no longer
 * variations on beta55's one-motion template: wizard is a stroke ERASE of the
 * logo and then a DISINTEGRATION of the wand, neon runs logo -> erased
 * right-to-left into LIGHT -> the light goes away -> the prism fades, and pika
 * is a classic cartoon IRIS OUT with a held, still face and a single WINK.
 * Beta56's easeReluctant leaves the close path with them. And the logo's SIZE
 * was four different fractions across the file — see markUnitFrac.
 *
 * v1.4.37-beta56 — softens pika and wizard, and puts NEON back exactly as
 * beta54 had it, honouring the owner's rejection of beta55's simplification of
 * that theme. Both are superseded by beta57 for pika/wizard/neon; bolt's close
 * and frost's StudioFx MODE_CLOSE are untouched.
 *
 * v1.4.37-beta55 — THE EPISODE GATE + THE ONE-GESTURE FAREWELL. STARTUP is now
 * armed per OPEN EPISODE rather than per process, so the close-bolt button (an
 * exit that keeps the cached process) can no longer mute every later opening
 * strike — see "the OPEN gate" below. SHUTDOWN was rebuilt: one brand mark, one
 * dominant motion per theme, no reversed full scene and no full-screen layer.
 * And the thunder glyph's transform order was wrong in a way that had been
 * drawing it off-screen — see drawCenterBoltAt.
 */
object LightningFx {

    enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN }

    // ---------------------------------------------------- the OPEN gate
    //
    // v1.4.37-beta55 — THE EPISODE GATE (the owner's field report: "app-
    // opening animations don't trigger when I close bolt with the close bolt
    // button and re-open"). THE ROOT, read off the owner's own log: the gate
    // below used to be ONCE PER PROCESS, and the close-bolt button does not
    // end the process. DataWipe.performExitClear only calls killProcess when
    // a clear-on-exit box is ticked — and Prefs.clearExit defaults EVERY box
    // to false ("a plain exit keeps the cached process for a fast relaunch")
    // — so the exit is finishAffinity() over a LIVE process, the next launcher
    // tap is an onNewIntent + onResume warm resume, and playedStartupIcon
    // still held the old value: the opening strike was silently skipped, on
    // EVERY re-open, forever. Four re-opens in the owner's log; three struck
    // no opening bolt at all. THE FIX: the gate is now once per OPEN EPISODE.
    // It re-arms on the two doors that genuinely mean "the app is gone and I
    // am coming back to it": the EXIT DOOR (the close-bolt button — immediate,
    // however fast the relaunch) and an AWAY SPELL (home button / gesture
    // dismiss / swipe from recents) longer than REARM_AWAY_MS, which keeps the
    // original law intact for the shape that law existed for — a peek-back (the
    // notification shade, a permission dialog, an alt-tab glance) must NEVER
    // re-strike over a page the user is reading.

    /** the icon whose STARTUP strike is spent for THIS episode (-1 = none). */
    private var playedStartupIcon = -1

    /** elapsedRealtime() of the moment the WHOLE app left the foreground;
     *  0 = never left, or this leave has already re-armed the gate. */
    private var leftForegroundAt = 0L

    /** the exit door was taken: the next open is a fresh OPEN, no matter how
     *  short the away spell was. Consumed by the next STARTUP decision. */
    private var exitDoorSeen = false

    /** away at least this long between leaving and returning = a RE-OPEN.
     *  Comfortably longer than a shade pull or a permission dialog, and well
     *  inside the window in which the OEM has usually NOT yet recycled us. */
    private const val REARM_AWAY_MS = 2200L

    /** called when appIcon pref changes (Prefs.setAppIcon) — allow STARTUP again. */
    @JvmStatic
    fun onAppIconChanged() {
        playedStartupIcon = -1
    }

    /** BoltApp's app-wide onActivityStopped edge (startedActivities == 0). It
     *  is the WHOLE-APP edge on purpose: in-app screens never reach it, so
     *  opening Settings or Translate must not re-arm the strike. */
    @JvmStatic
    fun onAppLeave() {
        try { leftForegroundAt = SystemClock.elapsedRealtime() } catch (_: Throwable) {}
    }

    /** the close-bolt button (and Settings' exit): re-arm unconditionally. */
    @JvmStatic
    fun onAppExit() {
        exitDoorSeen = true
    }

    /** Decide whether this resume counts as a fresh OPEN; returns the door
     *  that re-armed it ("exit" / "away") or null when it did not. A consumed
     *  leave re-arms exactly ONE strike, so a plain resume still holds — and
     *  because the door is named in the log, the next field read can tell a
     *  cold open from a re-armed warm one. */
    private fun rearmStartupGate(): String? {
        if (exitDoorSeen) {
            exitDoorSeen = false
            leftForegroundAt = 0L
            playedStartupIcon = -1
            return "exit"
        }
        val at = leftForegroundAt
        if (at > 0L && SystemClock.elapsedRealtime() - at >= REARM_AWAY_MS) {
            leftForegroundAt = 0L
            playedStartupIcon = -1
            return "away"
        }
        return null
    }

    /** how long the app has been away, for the diag line (0 = never left). */
    private fun awayMs(): Long {
        val at = leftForegroundAt
        if (at <= 0L) return 0L
        return try { SystemClock.elapsedRealtime() - at } catch (_: Throwable) { 0L }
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
                // do NOT mark STARTUP played, and do NOT consume the re-arm
                // door either — a disabled or motion-off first attempt must not
                // burn this episode's strike (beta55: the door stays armed so
                // the next resume still opens with its bolt)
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
                // beta55 — the gate is per EPISODE, not per process (see THE
                // OPEN GATE above): re-arm first, then honour it.
                val door = rearmStartupGate()
                if (playedStartupIcon == iconId) {
                    // the old silence was the bug's disguise — say WHY it did
                    // not strike so the next field log reads as a decision
                    try {
                        Diag.log(activity,
                            "fx gate held icon=$iconId away=${awayMs()}ms")
                    } catch (_: Throwable) {}
                    onEnd?.run(); return
                }
                if (door != null) {
                    try {
                        Diag.log(activity, "fx gate open door=$door icon=$iconId")
                    } catch (_: Throwable) {}
                }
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
            // beta55 — the close trims further: the owner's read was "some
            // don't look simple and have too much motion for a closing
            // animation", and a single-gesture farewell does not need 1.6 s
            // to say goodbye. Frost is exempt — its MODE_CLOSE is a staged
            // story (mountains, clouds, the bolt), not a flourish, and it
            // needs the room beta54 gave it.
            // beta56 — that trim is RETRACTED for pika, wizard and neon. A
            // sad farewell cannot be told quickly: the emotion lives in the
            // tail. Only the BOLT keeps beta55's snap pace (the owner named no
            // fault with it), and neon returns to the 1470 ms it had in beta54
            // alongside the rest of its reverted close. Pika and wizard go
            // back to beta54's own pacing too, so this round changes their
            // MOTION only and leaves the runtime the owner was living with.
            val dur = when (mode) {
                Mode.STARTUP -> durations[iconId]
                Mode.SHUTDOWN -> if (iconId == 0) {
                    (durations[iconId] * 0.60f).toLong().coerceIn(620L, 1200L)
                } else {
                    (durations[iconId] * 0.70f).toLong().coerceAtLeast(700L)
                }
                Mode.NEW_TAB, Mode.TYPED_SEARCH -> minOf(durations[iconId], 980L)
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
        private var animator: ValueAnimator? = null
        private val main = Handler(Looper.getMainLooper())

        private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
        private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }
        private val matrix = Matrix()
        /** beta55 — the closing mark's fill (reused, never allocated per frame). */
        private val closeBody = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.FILL
        }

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

        // ---- beta57: the ONE logo size + this round's drawing scratch.
        // Nothing here is allocated per frame.

        /** v1.4.37-beta57 — THE UNIFORM MARK. "The sizes of the lightning is
         *  not uniform currently, fix that too." The same launcher glyph was
         *  being drawn at 0.42 of the short edge in drawCenter (the open),
         *  0.44 in beta55's neon close, 0.46 in the bolt close and 0.48 in the
         *  wizard close AND drawWizard's open logo — so the logo visibly
         *  changed size between themes, and between one theme's own open and
         *  close. Every thunder-logo draw in this file now derives from this
         *  single number; only animation multiplies it. (Pika's FACE keeps its
         *  own 0.44 through faceH: it is a different glyph, and it was already
         *  consistent between its open and its close.) */
        private val markUnitFrac = 0.46f

        /** the app thunder logo's rest height for this viewport. */
        private fun markH(short: Float): Float = short * markUnitFrac

        /** the chubby pika face's rest height (viewBox 110). */
        private fun faceH(short: Float): Float = short * 0.44f

        /* Per-frame scratch for the close path, all built ONCE. Nothing here is
         * allocated inside onDraw: this is a 60fps canvas on the owner's own
         * device, and a Path or FloatArray churned per frame is a GC pause in
         * the middle of a farewell. markMeasure deliberately snapshots
         * centerBolt at construction — the glyph is a val, so the measure can
         * never go stale against it. */
        /** drives the wizard's stroke erase (beta57): length + getSegment. */
        private val markMeasure = android.graphics.PathMeasure(centerBolt, false)
        /** the surviving tail of the logo stroke, rebuilt every frame. */
        private val erasePath = Path()
        /** where the erase head is, in the glyph's own 64-unit space. */
        private val markPos = FloatArray(2)
        /** the cartoon iris ring (beta57) — rect minus circle, EVEN_ODD. */
        private val irisPath = Path()
        /** the closed eyelid arc (beta57). */
        private val winkPath = Path()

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
                else -> studio.prism(c, w, h, progress * durations[4])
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

        /** easeOutBack — the joyful overshoot of an embrace. */
        private fun easeOutBack(t: Float, overshoot: Float): Float {
            val p = t.coerceIn(0f, 1f) - 1f
            val c1 = 1.1f + overshoot * 3f
            val c3 = c1 + 1f
            return 1f + c3 * p * p * p + c1 * p * p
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
                    // orbiting gold spark while spinning in
                    if (sp < 0.75f) {
                        val oa = (1f - sp / 0.75f).coerceIn(0f, 1f)
                        val ang = sp * Math.PI.toFloat() * 4f
                        val r = min(w, h) * (0.18f + 0.22f * sp)
                        val ox = w * 0.5f + cos(ang) * r
                        val oy = h * 0.5f + sin(ang) * r
                        radial(c, ox, oy, min(w, h) * 0.06f, iconAccent, oa * 0.85f)
                    }
                }
                else -> { // NEON — diagonal slash reveal
                    val sp = ((p - 0.07f) / 0.68f).coerceIn(0f, 1f)
                    val sc = 0.55f + 0.55f * easeOutBack(sp, 0.20f)
                    val shear = (1f - easeOutCubic(sp)) * 0.28f
                    c.translate(w * 0.5f, h * 0.5f)
                    c.scale(sc, sc)
                    c.skew(shear, 0f)
                    c.translate(-w * 0.5f, -h * 0.5f)
                    drawTheme(c, w, h)
                    // cyan slash sweeping across
                    if (sp in 0.10f..0.80f) {
                        val t = (sp - 0.10f) / 0.70f
                        val sa = (1f - kotlin.math.abs(t * 2f - 1f)).coerceIn(0f, 1f) * 0.7f
                        stroke.color = argb(iconAccent, sa)
                        stroke.strokeWidth = 5f
                        val x = t * w * 1.3f - w * 0.15f
                        c.drawLine(x, 0f, x - h * 0.35f, h, stroke)
                    }
                }
            }
            c.restoreToCount(save)
        }

        /**
         * APP CLOSE — beta57, THE THREE FAREWELLS THE OWNER DICTATED.
         *
         * Beta55 made every close one distilled mark + one gesture; beta56
         * softened pika and wizard and put neon back to beta54. The owner has
         * now specified all three explicitly, which retires both the shared
         * "one motion" template and beta56's easing:
         *   - wizard: "the bolt logo stroke erase in order to vanish the logo
         *     and then the wand disintegrates"
         *   - neon: "the bolt logo to erase from right to go back to it's light
         *     and then the light goes away and the prism fades" + uniform size
         *   - pika: "like those classic cartoon closing like a closing circle
         *     with the pikachu winking instead of moving"
         *
         * "The bolt logo" is read as each mode's own app-icon thunder mark —
         * the launcher glyph, which is what centerBolt already is, tinted per
         * theme. Bolt (0) and frost (3) are untouched: no fault was reported
         * against either, and frost owns its StudioFx MODE_CLOSE story.
         *
         * TWO THEMES NOW OWN THEIR WHOLE FRAME, so the shared full-screen
         * wash must not run under them: pika, because the iris curtain IS the
         * cover (it paints theme -> brand in a shrinking circle instead of a
         * rectangle, which keeps beta54's handoff law), and neon, because the
         * cover holds FULLY OPAQUE from 0.55 to 0.88 and would hide the owner's
         * last beat — "the prism fades". Neon paints its own wine base instead,
         * so the page is still never visible. Bolt and wizard keep closeOpaqueBg
         * exactly as beta54 left it.
         */
        private fun drawCloseFarewell(c: Canvas, w: Float, h: Float) {
            val p = progress.coerceIn(0f, 1f)
            if (iconId == 3) {
                // frost MODE_CLOSE: reverse stages; opaque cover still rides
                val fbg = closeOpaqueBg(p)
                if (((fbg ushr 24) and 0xFF) / 255f > 0.004f) {
                    fill.shader = null
                    fill.color = fbg
                    c.drawRect(0f, 0f, w, h, fill)
                }
                drawTheme(c, w, h)
                return
            }
            if (iconId == 1) {
                // beta57 — the cartoon iris-out owns the whole frame
                closePikaIris(c, w, h, p)
                return
            }
            if (iconId == 4) {
                // beta57 — the prism IS the backdrop here: the owner's story
                // ends on "the prism fades", which a full-screen brand cover
                // would hide. closeNeonLight paints its own base.
                closeNeonLight(c, w, h, p)
                return
            }
            // the opaque cover: Bolt theme -> icon brand -> clear
            val bg = closeOpaqueBg(p)
            val bgA = ((bg ushr 24) and 0xFF) / 255f
            if (bgA > 0.004f) {
                fill.shader = null
                fill.color = bg
                c.drawRect(0f, 0f, w, h, fill)
            }
            val a = farewellAlpha(p)
            if (a <= 0.02f) return
            val short = min(w, h)
            when (iconId) {
                0 -> closeBolt(c, w * 0.5f, h * 0.46f, short, p, a)
                else -> closeWizardErase(c, w, h, short, p, a)
            }
        }

        /**
         * The per-theme fade, for the two farewells that ride the opaque cover.
         *
         * Beta57: the wizard's wand must still be SOLID when its
         * disintegration starts at 0.42, so the fade cannot even begin before
         * then — beta56's 0.28–0.92 schedule would have left it half-transparent
         * while pieces were still breaking off. Bolt keeps the beta55 snap.
         * Pika and neon are not here: closePikaIris and closeNeonLight own
         * their whole frame (the iris curtain and the wine base ARE their
         * covers) and shape their own alpha, so a shared schedule would only
         * double-fade them.
         */
        private fun farewellAlpha(p: Float): Float = when (iconId) {
            2 -> 1f - seg(p, 0.44f, 0.97f)          // wizard: solid until it breaks
            else -> 1f - seg(p, 0.06f, 0.72f)       // bolt: the beta55 snap
        }

        /** accelerate-away — still owns the BOLT farewell (a snap wants force
         *  behind it). Beta56's easeReluctant is retired with beta56's motion. */
        private fun easeIn(t: Float): Float {
            val u = t.coerceIn(0f, 1f)
            return u * u
        }

        /** the app thunder mark as a FILLED glyph with a gradient body. */
        private fun closeMark(c: Canvas, cx: Float, cy: Float, heightPx: Float,
                              deg: Float, alphaF: Float, from: Int, to: Int) {
            if (alphaF <= 0.02f || heightPx <= 1f) return
            closeBody.shader = LinearGradient(
                cx - heightPx * 0.30f, cy - heightPx * 0.30f,
                cx + heightPx * 0.30f, cy + heightPx * 0.30f,
                from, to, Shader.TileMode.CLAMP)
            drawCenterBoltAt(c, cx, cy, heightPx, deg, alphaF, closeBody)
            closeBody.shader = null
        }

        /** BOLT close — UNCHANGED from beta55/beta56 except that its mark now
         *  derives from markH (the uniform-size fix). The mark SNAPS INWARD to
         *  a point with a small tilt, a ring collapsing in behind it, and one
         *  flash as it leaves. */
        private fun closeBolt(c: Canvas, cx: Float, cy: Float, short: Float,
                              p: Float, a: Float) {
            val e = easeIn(p)
            val rA = a * (1f - seg(p, 0.04f, 0.58f))
            if (rA > 0.02f) {
                stroke.strokeCap = Paint.Cap.ROUND
                stroke.color = argb(iconAccent, rA * 0.60f)
                stroke.strokeWidth = (short * 0.009f).coerceAtLeast(2.5f)
                c.drawCircle(cx, cy, short * (0.30f - 0.20f * e), stroke)
            }
            val mh = markH(short) * (1f - 0.70f * e)
            radial(c, cx, cy, mh * 0.95f, iconAccent, a * 0.28f)
            closeMark(c, cx, cy, mh, 14f * e, a, 0xFFFFFFFF.toInt(), 0xFF2563EB.toInt())
            val fl = 1f - seg(p, 0.02f, 0.24f)
            if (fl > 0.02f) {
                radial(c, cx, cy, short * 0.20f, 0xFFFFFFFF.toInt(), fl * 0.30f)
            }
        }

        /**
         * PIKA close — beta57, "those classic cartoon closing like a closing
         * circle with the pikachu winking instead of moving".
         *
         * An IRIS OUT: the Looney-Tunes curtain, a ring closing from the
         * screen corners into a dot. The ring is painted with the same
         * Bolt-theme -> icon-brand colour schedule as the full-screen wash
         * (mix() is already opaque), so beta54's theme-handoff law still holds —
         * just in a circle instead of a rectangle. Unlike the wash it does NOT
         * fade back out at the tail: an iris that reopens is not an iris.
         *
         * THE FACE DOES NOT MOVE. The owner asked for a wink "instead of
         * moving", and the stillness is exactly what makes the wink read —
         * beta55 dashed it out and beta56 made it droop, and both were motion
         * where the gag needs a held pose. cx, cy, size and rotation are fixed
         * for the whole beat; the only thing animated on the character is one
         * eyelid.
         *
         * Beat: ring starts closing at 0.06 and reaches a circle that just
         * frames the face at 0.62; the wink runs 0.38–0.58 and HOLDS closed;
         * the ring pauses on the framing (a held beat — that pause is the
         * joke's timing), then swallows the dot by 0.96.
         */
        private fun closePikaIris(c: Canvas, w: Float, h: Float, p: Float) {
            val short = min(w, h)
            val cx = w * 0.5f
            val cy = h * 0.46f
            val size = faceH(short)

            // ---- the face, dead still, only the eye animating
            val faceA = 1f - seg(p, 0.88f, 0.97f)
            if (faceA > 0.03f) {
                radial(c, cx, cy + size * 0.30f, size * 0.72f,
                    0xFFFACC15.toInt(), faceA * 0.24f)
                drawPikaFace(c, cx, cy, size, 0f, faceA)
                drawPikaWink(c, cx, cy, size, faceA, seg(p, 0.38f, 0.58f))
            }

            // ---- the iris ring
            val rMax = kotlin.math.sqrt(w * w + h * h) * 0.52f
            val rFace = size * 0.62f
            val sweep = seg(p, 0.06f, 0.62f)
            val hold = seg(p, 0.62f, 0.74f)          // the comedic pause
            val pinch = seg(p, 0.74f, 0.96f)
            val r = when {
                pinch > 0f -> rFace * (1f - easeIn(pinch))
                hold > 0f -> rFace
                else -> rMax + (rFace - rMax) * sweep
            }
            if (r < rMax - 0.5f) {
                irisPath.reset()
                irisPath.addRect(0f, 0f, w, h, Path.Direction.CW)
                irisPath.addCircle(cx, cy, r.coerceAtLeast(0.5f), Path.Direction.CW)
                irisPath.fillType = Path.FillType.EVEN_ODD
                fill.shader = null
                fill.color = mix(boltAppBg, iconThemeBg, seg(p, 0.10f, 0.55f))
                c.drawPath(irisPath, fill)
                // a hairline of accent light on the inner edge of the curtain
                val ea = 0.5f * (1f - pinch)
                if (ea > 0.02f) {
                    stroke.strokeCap = Paint.Cap.ROUND
                    stroke.color = argb(iconAccent, ea)
                    stroke.strokeWidth = (short * 0.006f).coerceAtLeast(1.5f)
                    c.drawCircle(cx, cy, r, stroke)
                }
            }
        }

        /**
         * The right eye closing, drawn OVER drawPikaFace in the face\'s own unit
         * space. An overlay rather than a parameter, on purpose: drawPikaFace is
         * shared by the open and the in-app beats, and those must keep their
         * eyes wide.
         *
         * WHAT IT HAS TO COVER, measured off drawPikaFace: eye(71f, 52f) is a
         * r=5.6 dark disc (x 65.4..76.6, y 46.4..57.6) plus two white sparkles
         * reaching x 68.3..75.0, y 47.6..54.9. So the lid must hide that box —
         * a r=6.4 patch at (71,52) does it with margin.
         *
         * THE LID DESCENDS, IT DOES NOT APPEAR. A full-size patch gated on
         * wink>0.01 would make the eye POP shut instead of winking, so the
         * patch is clipped to the band the lid has covered so far and the lash
         * line is a quadratic whose belly walks from the disc\'s top edge to
         * just past its bottom. Control point 2*mid-52 puts the curve\'s
         * midpoint exactly at `mid`.
         *
         * A KNOWN, CHOSEN COMPROMISE: the face\'s own cream highlight
         * (RectF(26,35,64,57), rotated -14 deg about (45,46)) reaches x 66.1 at
         * y 52.1, so about 1.5 units of the descending lid sits on shaded skin
         * rather than flat yellow. Repainting the highlight over the lid would
         * double it across the whole band — a worse artifact than a ~4px tone
         * edge running along a dark lash line, one frame before the iris
         * swallows the face.
         */
        private fun drawPikaWink(c: Canvas, cx: Float, cy: Float, size: Float,
                                 alphaF: Float, wink: Float) {
            if (wink <= 0.01f || alphaF <= 0.03f) return
            val s = size / 110f
            val sv = c.save()
            c.translate(cx - 55f * s, cy - 55f * s)
            c.scale(s, s)
            // mid = how far the lid has come down: 46.4 (the disc\'s top edge,
            // eye open) -> 58.8 (past its bottom, eye shut).
            val mid = 46.4f + 12.4f * wink
            fill.shader = null
            fill.color = argb(0xFFFDE047.toInt(), alphaF)
            val pv = c.save()
            c.clipRect(63.6f, 44.6f, 78.4f, mid + 0.6f)
            c.drawCircle(71f, 52f, 6.4f, fill)
            c.restoreToCount(pv)
            // the lash line
            stroke.strokeCap = Paint.Cap.ROUND
            stroke.color = argb(0xFF292524.toInt(), alphaF)
            stroke.strokeWidth = 2.3f
            winkPath.reset()
            winkPath.moveTo(65.4f, 52f)
            winkPath.quadTo(71f, 2f * mid - 52f, 76.6f, 52f)
            c.drawPath(winkPath, stroke)
            // two lashes, only once it is properly shut, and only on skin above
            // the cheek (the right red cheek starts at y 58)
            if (wink > 0.62f) {
                val la = alphaF * (wink - 0.62f) / 0.38f
                stroke.color = argb(0xFF292524.toInt(), la)
                stroke.strokeWidth = 1.6f
                c.drawLine(76.4f, 53.0f, 79.4f, 55.0f, stroke)
                c.drawLine(74.8f, 54.2f, 76.2f, 56.8f, stroke)
            }
            c.restoreToCount(sv)
        }

        /**
         * WIZARD close — beta57, "the bolt logo stroke erase in order to vanish
         * the logo and then the wand disintegrates".
         *
         * BEAT 1 (0.06–0.44) THE STROKE ERASE. Beta54's open draws the logo on
         * with PathMeasure.getSegment(0, len*t); the farewell is that exact
         * mechanism run backwards — getSegment(len*e, len) — so the gold line
         * RETREATS from where it started and the logo is erased rather than
         * faded. The cream core and the gold halo both shrink, so it reads as
         * one line being unwritten.
         *
         * BEAT 2 (0.42–0.94) THE WAND DISINTEGRATES. The stick is cut into
         * seven pieces; starting at the TIP, each piece breaks off on a
         * stagger, drifts out along the wand's own normal while gravity pulls
         * it down, and fades. The crossguard belongs to the hilt piece and
         * scatters with it.
         * The orb is deliberately the LAST thing to go — it is the light of the
         * scene, and it shrinks out after the stick has already scattered.
         *
         * No spin, no bow, no translation of the composition: beta56's
         * easeReluctant drift is retired here in favour of the two erasures the
         * owner described.
         */
        private fun closeWizardErase(c: Canvas, w: Float, h: Float, short: Float,
                                     p: Float, a: Float) {
            val cx = w * 0.52f
            val cy = h * 0.44f
            val mh = markH(short)
            // ---------- beat 1: the logo is unwritten
            val erase = seg(p, 0.06f, 0.44f)
            if (erase < 1f && a > 0.02f) {
                val len = markMeasure.length
                if (len > 1f) {
                    erasePath.reset()
                    // keep the TAIL of the stroke: the head has been erased
                    markMeasure.getSegment(len * erase, len, erasePath, true)
                    val s = mh / 50f
                    val sv = c.save()
                    c.translate(cx, cy)
                    c.scale(s, s)
                    c.translate(-32f, -32f)
                    stroke.strokeCap = Paint.Cap.ROUND
                    stroke.strokeJoin = Paint.Join.ROUND
                    stroke.color = argb(0xFFFBBF24.toInt(), a * 0.55f)
                    stroke.strokeWidth = 2.6f
                    c.drawPath(erasePath, stroke)
                    stroke.color = argb(0xFFFFFBEB.toInt(), a)
                    stroke.strokeWidth = 1.1f
                    c.drawPath(erasePath, stroke)
                    c.restoreToCount(sv)
                    // One spark rides the erase HEAD. Its position comes from
                    // the PathMeasure itself (getPosTan at len*erase), mapped
                    // through the same transform as the stroke — NOT from a
                    // guessed x. centerBolt starts at (22,7) and runs right, so
                    // the head walks the top edge, then the long left diagonal
                    // down to the tail: the logo is unwritten the way it was
                    // written.
                    if (erase > 0.02f && erase < 0.98f &&
                        markMeasure.getPosTan(len * erase, markPos, null)) {
                        val hx = cx + (markPos[0] - 32f) * s
                        val hy = cy + (markPos[1] - 32f) * s
                        radial(c, hx, hy, short * 0.050f, 0xFFFFFBEB.toInt(), a * 0.80f)
                    }
                }
            }
            // ---------- beat 2: the wand breaks apart.
            // NOT gated on dis: the wand is a prop in this frame, so it has to
            // be lying there before it can shatter. Each piece is drawn intact
            // until its own stagger (local<=0) and only then flies, so ungating
            // the block costs nothing and avoids conjuring the stick out of
            // nowhere at 0.42. The geometry is deliberately IDENTICAL to the
            // open scene's wand below (base 0.12w/0.88h -> tip 0.40w/0.50h) —
            // the wand that disintegrates must be the wand the scene drew.
            val dis = seg(p, 0.42f, 0.94f)
            val baseX = w * 0.12f
            val baseY = h * 0.88f
            val tipX = w * 0.40f
            val tipY = h * 0.50f
            val dx = tipX - baseX
            val dy = tipY - baseY
            val nx = -dy
            val ny = dx
            val nl = kotlin.math.sqrt(nx * nx + ny * ny).coerceAtLeast(1f)
            val ux = nx / nl
            val uy = ny / nl
            stroke.strokeCap = Paint.Cap.ROUND
            val pieces = 7
            for (i in 0 until pieces) {
                val t0 = i / pieces.toFloat()
                val t1 = (i + 1f) / pieces
                // the TIP end (t near 1) breaks off first
                val startAt = (1f - t1) * 0.52f
                val local = seg(dis, startAt, startAt + 0.48f)
                if (local >= 1f) continue
                val sx = baseX + dx * t0
                val sy = baseY + dy * t0
                val ex = baseX + dx * t1
                val ey = baseY + dy * t1
                if (local <= 0f) {
                    stroke.shader = null
                    stroke.color = argb(0xFFC47A3C.toInt(), a * 0.92f)
                    stroke.strokeWidth = short * 0.034f
                    c.drawLine(sx, sy, ex, ey, stroke)
                    continue
                }
                // this piece drifts out along the normal and falls
                val fall = short * 0.20f * local * local
                val push = short * 0.09f * local * local
                val px = ux * push
                val py = uy * push + fall
                val pa = a * (1f - local)
                stroke.shader = null
                stroke.color = argb(0xFFC47A3C.toInt(), pa)
                stroke.strokeWidth = short * 0.034f * (1f - 0.30f * local)
                c.drawLine(sx + px, sy + py, ex + px, ey + py, stroke)
                // grit, one per piece, riding the same drift
                if (pa > 0.05f) {
                    fill.shader = null
                    fill.color = argb(0xFFFBBF24.toInt(), pa * 0.8f)
                    c.drawCircle(ex + px * 1.6f, ey + py * 1.6f,
                        (short * 0.008f).coerceAtLeast(1.5f), fill)
                }
                // The crossguard belongs to the hilt piece, so it scatters WITH
                // it — same drift, same fade — drawn across the stick rather
                // than as a separate object that would have to be timed twice.
                if (i == 0) {
                    val gx = ux * short * 0.042f
                    val gy = uy * short * 0.042f
                    stroke.strokeWidth = short * 0.018f
                    c.drawLine(sx + px - gx, sy + py - gy,
                        ex + px + gx * 0.6f, ey + py + gy * 0.6f, stroke)
                    stroke.strokeWidth = short * 0.034f
                }
            }
            // the orb goes last — the light leaves after the wood
            val orbT = seg(p, 0.72f, 0.94f)
            if (orbT < 1f) {
                val orbA = a * (1f - orbT)
                val or = short * 0.062f * (1f - 0.55f * orbT)
                if (or > 1f && orbA > 0.02f) {
                    radial(c, tipX, tipY, or * 2.8f, 0xFFF59E0B.toInt(), orbA * 0.60f)
                    fill.shader = RadialGradient(tipX, tipY, or,
                        0xFFFFFFFF.toInt(), 0xFFFDE047.toInt(), Shader.TileMode.CLAMP)
                    fill.alpha = (orbA * 255f).toInt().coerceIn(0, 255)
                    c.drawCircle(tipX, tipY, or, fill)
                    fill.shader = null
                    fill.alpha = 255
                }
            }
        }

        /**
         * NEON close — beta57, "go from the bolt logo to erase from right to go
         * back to it's light and then the light goes away and the prism fades".
         *
         * Four beats, in the owner's order, on the uniform mark size:
         *   0.00–0.08  the frame settles onto the prism's own wine base, so the
         *              page never bleeds through during the farewell.
         *   0.06–0.52  the thunder logo is ERASED RIGHT-TO-LEFT. A travelling
         *              clip edge crosses the mark, and what it removes does not
         *              vanish — it becomes LIGHT: a bright seam rides the edge
         *              and a bloom swells behind the mark. That is "erase from
         *              right to go back to its light".
         *   0.52–0.86  the mark is gone and only the light is left; it blooms
         *              wider and dims out — "then the light goes away".
         *   0.62–1.00  base, prism and any last glow fade together — "and the
         *              prism fades". One tail-fade, so nothing strands a layer.
         *
         * WHY NEON DROPS closeOpaqueBg. On bolt and wizard the cover is what
         * hides the page; neon hides it with its own wine base instead. And the
         * cover cannot be kept anyway: it is fully OPAQUE from 0.55 to 0.88, so
         * a prism fading out underneath it is a prism nobody sees. The owner's
         * last beat needs the backdrop visible at the end.
         *
         * WHY THE SCENE IS PINNED TO 0.12–0.175 OF ITS OWN TIMELINE. In
         * StudioFx.prism the hero bolt and the rainbow fan share a window —
         * hero opacity is 0 until 0.18 and 1 by 0.36, the fan 0 until 0.16. Any
         * progress that shows the fan also shows the scene's OWN bolt, which at
         * 720x1544 lands ~42px right and ~22px below centre and measures ~441px
         * tall against the icon mark's 331px: a second, bigger, off-centre bolt.
         * That is precisely the non-uniform lightning the owner asked to be
         * fixed, so it must not appear. 0.12–0.175 keeps wash, beam and the gem
         * at 0.7–1.0 and lets the fan just begin to grow (the light coming
         * back), while the scene's hero stays strictly at zero: one bolt on
         * screen, the uniform one, and it is mine. The mapping accounts for
         * durations[4]=2100ms against prism's 2020ms divisor — 0.175*2100/2020 =
         * 0.182, and heroKeys is still 0 there.
         *
         * COST, stated plainly: fading a theme this way needs one full-screen
         * saveLayerAlpha, because StudioFx.prism has no alpha parameter and its
         * washes cover the whole viewport (clipping the layer to a band would
         * simply cut the washes off). Beta54 paid that too, so this is not a
         * new cost — but the pin makes it CHEAPER than beta56 was: prism's own
         * internal bloom layer (saveLayerAlpha over bloomArea, drawn only when
         * hero opacity > 0.004) is never allocated here at all, and the scene is
         * no longer played backwards.
         */
        private fun closeNeonLight(c: Canvas, w: Float, h: Float, p: Float) {
            val short = min(w, h)
            val cx = w * 0.5f
            val cy = h * 0.46f
            val mh = markH(short)
            val hw = mh * 0.36f          // the glyph spans x 14..50 of a 64 box
            val erase = seg(p, 0.06f, 0.52f)
            val edge = cx + hw * (1f - 2f * erase)
            val out = 1f - seg(p, 0.62f, 1.00f)
            val frameA = min(seg(p, 0f, 0.08f), out)
            if (frameA <= 0.01f) return

            // ---- the wine base (this is neon's cover)
            fill.shader = null
            fill.color = argb(iconThemeBg, frameA)
            c.drawRect(0f, 0f, w, h, fill)

            // ---- the prism, pinned hero-down, fading LAST
            val saved = progress
            progress = 0.12f + 0.055f * p
            val layer = c.saveLayerAlpha(0f, 0f, w, h,
                (frameA * 255f).toInt().coerceIn(0, 255))
            drawTheme(c, w, h)
            c.restoreToCount(layer)
            progress = saved

            // ---- the light the erased part turned into
            val bloom = if (erase < 1f) 0.35f + 0.65f * erase
            else 1f - seg(p, 0.52f, 0.86f)
            if (bloom > 0.02f) {
                val br = mh * (0.42f + 0.85f * min(1f, bloom))
                // a dark vignette first, so the mark reads against the washes
                radial(c, cx, cy, mh * 1.15f, 0xFF0B0716.toInt(),
                    frameA * 0.34f * (1f - seg(p, 0.52f, 0.80f)))
                radial(c, cx + (edge - cx) * 0.22f, cy, br,
                    0xFF22D3EE.toInt(), bloom * frameA * 0.45f)
                radial(c, cx, cy, br * 0.60f, 0xFFA5F3FC.toInt(),
                    bloom * frameA * 0.32f)
            }
            // ---- the travelling erase seam
            if (erase > 0.001f && erase < 0.999f) {
                stroke.strokeCap = Paint.Cap.BUTT
                stroke.color = argb(0xFFE0F2FE.toInt(), frameA * 0.92f)
                stroke.strokeWidth = (short * 0.010f).coerceAtLeast(2.5f)
                c.drawLine(edge, cy - mh * 0.62f, edge, cy + mh * 0.62f, stroke)
                radial(c, edge, cy, mh * 0.30f, 0xFF67E8F9.toInt(), frameA * 0.55f)
            }
            // ---- what is left of the mark, to the LEFT of the seam
            if (erase < 1f) {
                val sv = c.save()
                c.clipRect(0f, 0f, edge.coerceAtLeast(0f), h)
                closeMark(c, cx, cy, mh, 0f, frameA,
                    0xFFE879F9.toInt(), 0xFF22D3EE.toInt())
                c.restoreToCount(sv)
            }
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

        /**
         * The app thunder mark, centred on (cx, cy) and rotated about its OWN
         * centre by [deg].
         *
         * v1.4.37-beta55 — THE MATRIX ORDER. This helper used postScale →
         * postRotate → postTranslate, i.e. M = S·R·T, which maps a point to
         * s·(p + t): the translation gets scaled a second time. Measured on the
         * owner's own viewport (720×1544, the RMX2020 in the log) with the
         * real unit = short·0.42·zoom range, the glyph landed at x 649…1313,
         * y 1508…3970 — OUTSIDE the screen for all but the first few frames of
         * the beat. The art was there in code and invisible on device: icon 0's
         * open showed its glow, its ring and its sparks (all drawn directly, no
         * matrix) but never the thunder logo the comment above it promises. The
         * correct order is scale-then-translate, M = T·S, which lands the glyph
         * dead centre at (cx, cy) for every scale. Rewritten with plain canvas
         * transforms so the composition reads at a glance, and pinned by
         * scripts/test_beta55_fx.py.
         *
         * NOT touched: drawWizard's own inline matrix. It carries the same
         * defect — but the wizard scene the owner named as the bar is
         * wand + orb + glows, and "fixing" it would drop a brand-new full-size
         * bolt into an animation that was approved as-is. That is the owner's
         * call for a round of its own, not a side effect of this one.
         */
        private fun drawCenterBoltAt(
            c: Canvas, cx: Float, cy: Float, heightPx: Float,
            deg: Float, alphaF: Float, body: Paint
        ) {
            if (alphaF <= 0f || heightPx <= 0.5f) return
            val scale = heightPx / 50f // glyph spans y 7..57 ≈ 50 units
            body.alpha = (alphaF * 255f).toInt().coerceIn(0, 255)
            // M = T·R·S: scale the unit glyph, spin it about its own centre,
            // then place that centre at (cx, cy).
            val sv = c.save()
            c.translate(cx, cy)
            if (deg != 0f) c.rotate(deg)
            c.scale(scale, scale)
            // glyph center in unit space ≈ (32, 32)
            c.translate(-32f, -32f)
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
            // beta57: markH, not a second literal — the logo that appears and
            // the logo that says goodbye must be the same size.
            val unit = markH(short) * zoom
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
                val unit = faceH(short)     // beta57: named accessor. A 110-
                                            // viewBox character, not the
                                            // thunder mark, so NOT markH.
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
                // beta57: markH — this logo was drawn ~4% larger than the bolt
                // mode's open logo and ~14% larger than the neon close's.
                val logoH = markH(short)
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
