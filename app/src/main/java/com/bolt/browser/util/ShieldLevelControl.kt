package com.bolt.browser.util

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.os.Build
import android.os.Looper
import android.util.TypedValue
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.animation.DecelerateInterpolator
import android.view.animation.OvershootInterpolator

/**
 * v1.4.37-beta82 (P1) — THE SHIELD LEVEL SEGMENTED PILL (the beta81
 * slider's final shape): a 44dp full-width segmented control whose stops
 * ARE Bolt's own filter presets (the preset/filter-reload/persistence
 * logic and the existing apply channel live in
 * BrowserActivity.applyShieldDetent, untouched by this view).
 *
 * THE VISUAL LAW: a track pill (fill + 1dp stroke + 14dp radius + a 4dp
 * inner pad), equal segments, and a SLIDING ACTIVE PILL (10dp radius)
 * that carries the active segment. The active label rides the pill
 * (bold + the pill's own text color for the strength tiers, medium for
 * Off); the inactive labels are 11.5sp medium in the muted tone.
 * Colors are THEME-AWARE, resolved once at construction (the sheet
 * rebuilds per open, so the skin at open time is the truth).
 *
 * v1.4.37-beta89 (P0) — THE 4-STOP PILL (the owner's order: "DROP
 * BALANCED (4-stop pill Off/Fast/Strong/Ultra)"): the Balanced stop
 * retires (a legacy filterPreset=="balanced" migrates -> strong at the
 * Prefs read door). FOUR segments; EVERY stop carries its OWN distinct
 * color across the thumb, the sheet's badge and the caption family:
 * Off grey / Fast teal-green / Strong amber-orange / Ultra red-magenta
 * (the strength tiers no longer share one green — the level reads at a
 * glance).
 *
 * v1.4.37-beta89 (P1) — THE SLIDER FEEL (the owner's order verbatim:
 * "preview/thumb tracks finger 1:1 continuously; commit ONLY on
 * release; clean TAP commits tapped segment; micro-moves no-op (same
 * stop twice = no change); firmer detent haptic + spring
 * (Motion-scaled)"):
 *  - WHILE A DRAG IS LIVE the thumb's position is the finger's, 1:1 and
 *    continuous (pillPos follows the finger's x, clamped to the board —
 *    never a detent-snap mid-drag); the nearest detent (round of
 *    pillPos) drives the labels + the preview + the crossing beat.
 *  - COMMIT rides the release ONLY: the UP after a drag springs the
 *    thumb to the nearest detent and fires the select callback through
 *    performClick — never a drag frame; a stop equal to the committed
 *    one is a NO-OP (no callback, no haptic — the micro-move law).
 *  - A CLEAN TAP commits the TAPPED segment (floor semantics — the beta82
 *    round() shape read a tap on a label's right half as the NEXT stop;
 *    that half-segment miss is dead).
 *  - THE FIRMER DETENT HAPTIC: a crossing answers KEYBOARD_TAP (a weight
 *    above the old CLOCK_TICK; the commit keeps CONFIRM/VIRTUAL_KEY —
 *    still the firmest), both gated on the haptics pref; the release
 *    snap SPRINGS (OvershootInterpolator, Motion-scaled — the Off tier
 *    snaps flat, Motion's own law).
 *
 * v1.4.37-beta85 (P1-A) — THE TACTILE SLIDER: the thumb GROWS to 1.06x
 * while pressed (the elevation read: a manual shadow round-rect rides
 * under the grown pill — never setShadowLayer, which hardware rendering
 * ignores for shapes on old APIs) and SPRINGS home on release
 * (OvershootInterpolator 2f, Motion-scaled — the Off tier snaps flat);
 * the track's groove stroke BRIGHTENS while the thumb is up.
 * v1.4.37-beta89 (P2) — THE PRESS LINGER (the owner's order: "pressed
 * state clearly visible + lingers briefly AFTER finger lift (longer/
 * clearer than 110/160ms)"): the grow lands at DOWN (the press is
 * visible from the instant of touch) and the restore is DELAYED — the
 * pressed scale holds Motion-scaled after the finger leaves, then
 * springs home (beta90 P4: 300ms — the same-beat law with the PressFx
 * family). A fresh DOWN cancels the pending linger (rapid taps
 * never stack restores). performClick answers accessibility activation
 * (the beta85 a11y law: the UP path and TalkBack ride ONE commit door).
 *
 * The contentDescription announces the current level (the beta81 a11y
 * law, kept verbatim).
 */
class ShieldLevelControl(
    c: Context,
    private val dark: Boolean,
    private val hapticsOn: Boolean,
    initial: Int,
) : View(c) {

    /** the preview callback: every VISUAL detent change fires it (drag
     *  crossings + taps) so the sheet's badge + caption ride LIVE. */
    fun interface PreviewListener {
        fun onPreview(level: Int, fromUser: Boolean)
    }

    /** the commit callback: fires ONLY on release/tap, only when the
     *  level moved off the last committed value — the preset apply NEVER
     *  rides a drag frame. */
    fun interface SelectListener {
        fun onSelect(level: Int)
    }

    private var previewCb: PreviewListener? = null
    private var selectCb: SelectListener? = null

    fun setPreviewListener(l: PreviewListener?) { previewCb = l }
    fun setSelectListener(l: SelectListener?) { selectCb = l }

    private var level: Int = Math.max(0, Math.min(3, initial))
    private var committed: Int = level
    private var pillPos: Float = level.toFloat()
    private var anim: ValueAnimator? = null

    // v1.4.37-beta85 (P1-A) — THE TACTILE STATE: pillScale is the thumb
    // grow (1f idle -> ~1.06f while a press is live -> spring home on
    // release); scaleAnim is its Motion-scaled spring animator.
    private var pillScale = 1f
    private var scaleAnim: ValueAnimator? = null

    // beta89 P2 — THE LINGER: the delayed spring-home after finger lift
    // (a fresh DOWN cancels it; the Off tier springs at once — Motion's
    // own law reads 0).
    private val lingerH = android.os.Handler(Looper.getMainLooper())
    private var lingerRun: Runnable? = null

    private val slop = ViewConfiguration.get(c).scaledTouchSlop
    private var downX = 0f
    private var downY = 0f
    private var tracking = false

    private val rect = RectF()
    private val rect2 = RectF()   // beta85 A: the manual shadow's rect
    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val pillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val shadowPaint = Paint(Paint.ANTI_ALIAS_FLAG)   // beta85 A
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG)

    private val trackRadius = Fx.dp(c, 14).toFloat()
    private val pillRadius = Fx.dp(c, 10).toFloat()
    private val strokeW = Math.max(1f, Fx.dp(c, 1).toFloat())
    private val labelPx = TypedValue.applyDimension(
        TypedValue.COMPLEX_UNIT_SP, 11.5f, c.resources.displayMetrics)

    init {
        fillPaint.style = Paint.Style.FILL
        strokePaint.style = Paint.Style.STROKE
        strokePaint.strokeWidth = strokeW
        pillPaint.style = Paint.Style.FILL
        shadowPaint.style = Paint.Style.FILL   // beta85 A: the fake elevation
        textPaint.style = Paint.Style.FILL
        textPaint.textAlign = Paint.Align.CENTER
        contentDescription = "Block strength " + NAMES[level]
        // beta85 a11y: the control is ACTIONABLE (TalkBack offers
        // activate -> performClick -> the same commit door as a tap).
        isClickable = true
        // v1.4.37-beta83 (P0) — the press-observer clobber law: the pill
        // owns its OWN touch handling (the tap/drag/claim/snap machine);
        // PressFx must never replace it anywhere a sheet body is walked
        PressFx.reserve(this)
    }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        // THE 44DP LAW: the height is exactly 44dp; the width rides the
        // parent (the sheet's header slot lays it out full-width).
        val h = Fx.dp(context, 44)
        val w = if (android.view.View.MeasureSpec.getMode(widthMeasureSpec)
                == android.view.View.MeasureSpec.EXACTLY)
            android.view.View.MeasureSpec.getSize(widthMeasureSpec)
        else Math.max(suggestedMinimumWidth, Fx.dp(context, 260))
        setMeasuredDimension(w, h)
    }

    /** programmatic reposition (the sheet's INITIAL position + any live
     *  sync): visual only — never previews, never commits. */
    fun setLevel(d: Int, animate: Boolean) {
        val n = Math.max(0, Math.min(3, d))
        level = n
        contentDescription = "Block strength " + NAMES[n]
        moveTo(n, animate)
    }

    /** the CURRENT shown detent (the sheet reads it back if it needs it). */
    fun currentLevel(): Int = level

    private fun moveTo(n: Int, animate: Boolean) {
        anim?.cancel()
        anim = null
        // the Motion pref scales the 180ms base; the Off tier answers 0 —
        // the pill SNAPS (no animator, no CPU) — Motion's own law.
        val dur = if (animate) Motion.ms(context, 180L) else 0L
        if (dur <= 0L) {
            pillPos = n.toFloat()
            invalidate()
            return
        }
        val a = ValueAnimator.ofFloat(pillPos, n.toFloat())
        a.duration = dur
        a.interpolator = DecelerateInterpolator()
        a.addUpdateListener { an ->
            pillPos = an.animatedValue as Float
            invalidate()
        }
        a.start()
        anim = a
    }

    /** beta89 P1 — THE RELEASE SPRING: the snap to the nearest detent on
     *  a drag's release (or a tap's select) rides a SPRING, not the flat
     *  decelerate — the release is a beat the finger feels. Motion-scaled
     *  (the Off tier snaps); never fights the 1:1 path (only called when
     *  the finger is GONE). */
    private fun springTo(n: Int) {
        anim?.cancel()
        anim = null
        val dur = Motion.ms(context, 220L)
        if (dur <= 0L) {
            pillPos = n.toFloat()
            invalidate()
            return
        }
        val a = ValueAnimator.ofFloat(pillPos, n.toFloat())
        a.duration = dur
        a.interpolator = OvershootInterpolator(1.6f)
        a.addUpdateListener { an ->
            pillPos = an.animatedValue as Float
            invalidate()
        }
        a.start()
        anim = a
    }

    /** beta89 P1 — THE 1:1 CONTINUOUS DRAG POSITION: the thumb's center
     *  follows the finger's x exactly (clamped to the board); no detent
     *  snapping mid-drag, no animator — the finger IS the position. */
    private fun fingerPos(x: Float): Float {
        val pad = Fx.dp(context, 4).toFloat()
        val segW = (width - 2f * pad) / 4f
        if (segW <= 0f) return pillPos
        return ((x - pad) / segW - 0.5f).coerceIn(0f, 3f)
    }

    /** beta89 P1 — THE CLEAN-TAP MAP: the segment UNDER the finger
     *  (floor, clamped). The beta82 round() shape read a tap on a label's
     *  right half as the NEXT stop — that half-segment miss is dead. */
    private fun detentAt(x: Float): Int {
        val pad = Fx.dp(context, 4).toFloat()
        val segW = (width - 2f * pad) / 4f
        if (segW <= 0f) return level
        return Math.max(0, Math.min(3,
                Math.floor(((x - pad) / segW).toDouble()).toInt()))
    }

    /** a drag frame: the thumb takes the finger's position 1:1; the
     *  NEAREST detent (round of pillPos) drives the labels/preview/beat
     *  when it CHANGES. */
    private fun dragFrame(x: Float) {
        pillPos = fingerPos(x)
        anim?.cancel()
        anim = null
        val near = Math.max(0, Math.min(3, Math.round(pillPos)))
        if (near != level) userDetent(near, false)
        invalidate()
    }

    /** a detent CHANGE: the labels/preview/beat fire here; the POSITION
     *  never moves inside this call on the drag path (the finger owns
     *  pillPos 1:1 — move=false); a tap moves with the release spring. */
    private fun userDetent(n: Int, move: Boolean) {
        if (n == level) return   // the micro-move no-op law
        level = n
        contentDescription = "Block strength " + NAMES[n]
        if (move) springTo(n)
        tick()
        // beta85 A: the uiSounds-gated soft tick rides every crossing
        // (the same beat as the haptic tick — never a drag frame: this
        // fires only on a detent CHANGE).
        try { com.bolt.browser.util.LightningFx.Sfx
                .play(context, com.bolt.browser.util.LightningFx.Mode.TICK)
        } catch (_: Throwable) {}
        previewCb?.onPreview(n, true)
        // beta85 a11y: speak the crossing for the accessibility user
        try { announceForAccessibility("Block strength " + NAMES[n])
        } catch (_: Throwable) {}
    }

    private fun commit() {
        if (level != committed) {
            committed = level
            selectCb?.onSelect(level)
            // beta85 A — THE FIRMER COMMIT HAPTIC: a real change answers
            // with CONFIRM (API 30+) / VIRTUAL_KEY (below) — a weight
            // class above the crossing's KEYBOARD_TAP, still gated on
            // the haptics pref (the preview stays the light tick).
            if (hapticsOn) performHapticFeedback(
                if (Build.VERSION.SDK_INT >= 30)
                    HapticFeedbackConstants.CONFIRM
                else HapticFeedbackConstants.VIRTUAL_KEY)
        }
        // beta89 P1 — the same-stop no-op: committing the stop that is
        // already committed does NOTHING (no callback, no haptic — the
        // owner's "same stop twice = no change").
    }

    /** beta85 a11y — THE ONE COMMIT DOOR: the UP path and accessibility
     *  activation (TalkBack's double-tap -> performClick) ride the same
     *  commit; super fires TYPE_VIEW_CLICKED and the announce names the
     *  level for the spoken verdict. */
    override fun performClick(): Boolean {
        super.performClick()
        commit()
        try { announceForAccessibility("Block strength " + NAMES[level])
        } catch (_: Throwable) {}
        return true
    }

    /** beta85 A — THE THUMB GROW: 1 -> 1.06, Motion-scaled (the Off tier
     *  snaps — the pill still reads fine at 1.06 with no animator). */
    private fun thumbGrow(to: Float, spring: Boolean) {
        scaleAnim?.cancel()
        scaleAnim = null
        val dur = Motion.ms(context, if (spring) 200L else 120L)
        if (dur <= 0L) {
            pillScale = to
            invalidate()
            return
        }
        val a = ValueAnimator.ofFloat(pillScale, to)
        a.duration = dur
        a.interpolator = if (spring) OvershootInterpolator(2f)
                         else DecelerateInterpolator()
        a.addUpdateListener { an ->
            pillScale = an.animatedValue as Float
            invalidate()
        }
        a.start()
        scaleAnim = a
    }

    /** beta89 P2 — THE PRESS LINGER: the pressed scale holds briefly
     *  AFTER the finger lifts (Motion-scaled 300ms — beta90 P4, the
     *  same-beat law with PressFx's grown linger), then springs home.
     *  A fresh DOWN cancels the pending restore first. */
    private fun lingerThenSpring() {
        try { lingerRun?.let { lingerH.removeCallbacks(it) } } catch (_: Throwable) {}
        lingerRun = null
        val hold = Motion.ms(context, 300L)
        if (hold <= 0L) {
            thumbGrow(1f, true)   // the Off tier: no lingering beat
            return
        }
        val r = Runnable {
            try {
                lingerRun = null
                thumbGrow(1f, true)
            } catch (_: Throwable) {}
        }
        lingerRun = r
        lingerH.postDelayed(r, hold)
    }

    private fun cancelLinger() {
        try { lingerRun?.let { lingerH.removeCallbacks(it) } } catch (_: Throwable) {}
        lingerRun = null
    }

    /** beta89 P1 — THE FIRMER CROSSING HAPTIC: KEYBOARD_TAP, a weight
     *  above the beta85 CLOCK_TICK (the owner's "firmer detent haptic"),
     *  still gated on the haptics pref. */
    private fun tick() {
        if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP)
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                downX = e.x
                downY = e.y
                tracking = false
                // beta89 P2 — the pressed state lands at the instant of
                // touch (clearly visible from the first frame); a rapid
                // re-tap cancels any pending linger restore first.
                cancelLinger()
                thumbGrow(1.06f, false)
                // DOWN claims the stream (the pill must see MOVE/UP) but
                // NEVER disallows the parent's intercept — the sheet's
                // ScrollView keeps its scroll until horizontal intent.
                return true
            }
            MotionEvent.ACTION_MOVE -> {
                val dx = e.x - downX
                val dy = e.y - downY
                if (!tracking) {
                    val horizontal = Math.abs(dx) > slop && Math.abs(dx) > Math.abs(dy) * 1.2f
                    if (horizontal) {
                        tracking = true
                        // the pill owns the gesture from here (the sheet
                        // must not scroll it away mid-drag)
                        parent?.requestDisallowInterceptTouchEvent(true)
                        // beta89 P1 — the 1:1 continuous drag takes over:
                        // any snap animation dies the moment the finger
                        // rules the position.
                        anim?.cancel()
                        anim = null
                    }
                }
                if (tracking) dragFrame(e.x)
                return true
            }
            MotionEvent.ACTION_UP -> {
                if (tracking) {
                    // the release is the ONLY commit door for a drag:
                    // spring to the nearest detent under the thumb, then
                    // the one commit.
                    parent?.requestDisallowInterceptTouchEvent(false)
                    val near = Math.max(0, Math.min(3, Math.round(pillPos)))
                    if (near != level) userDetent(near, false)
                    springTo(level)
                } else {
                    // beta89 P1 — A CLEAN TAP commits the TAPPED segment
                    // (floor semantics — never the next stop's half).
                    val tapped = detentAt(e.x)
                    if (tapped != level) userDetent(tapped, true)
                }
                // beta85 a11y: the click event + the ONE commit door
                performClick()
                // beta89 P2 — the pressed scale LINGERS briefly after
                // the lift, then springs home.
                lingerThenSpring()
                tracking = false
                return true
            }
            MotionEvent.ACTION_CANCEL -> {
                if (tracking) {
                    parent?.requestDisallowInterceptTouchEvent(false)
                }
                tracking = false
                // the sheet scrolled us away: restore the committed
                // detent (visual only — nothing commits on a cancel)
                setLevel(committed, true)
                lingerThenSpring()
                return true
            }
        }
        return super.onTouchEvent(e)
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return
        val pad = Fx.dp(context, 4).toFloat()
        val segW = (w - 2f * pad) / 4f
        val up = pillScale > 1.001f   // beta85 A: the thumb is up
        // the track
        rect.set(0f, 0f, w, h)
        fillPaint.color = if (dark) 0xFF111316.toInt() else 0xFFF1F3F6.toInt()
        canvas.drawRoundRect(rect, trackRadius, trackRadius, fillPaint)
        // beta85 A — THE GROOVE HIGHLIGHT: the stroke brightens while the
        // thumb is up (the track reads as the groove the thumb rides)
        strokePaint.color = if (up) {
            if (dark) 0xFF3D444D.toInt() else 0xFFC2CAD3.toInt()
        } else {
            if (dark) 0xFF262A30.toInt() else 0xFFD7DBE2.toInt()
        }
        canvas.drawRoundRect(rect, trackRadius, trackRadius, strokePaint)
        // the sliding active pill — beta85 A: scaled about ITS center while
        // the thumb is up (the grow), with the MANUAL shadow under it (a
        // translucent dark round-rect 1.5dp below — hardware-render safe
        // on every API; never setShadowLayer, which HW canvas ignores for
        // shapes below API 28 — the beta85 lesson)
        val ph = h - 2f * pad
        val sw = segW * pillScale
        val sh = ph * pillScale
        val cx = pad + pillPos * segW + segW / 2f
        if (up) {
            val lift = ((pillScale - 1f) / 0.06f).coerceIn(0f, 1f)
            shadowPaint.color = 0xFF000000.toInt()
            shadowPaint.alpha = (0x55 * lift).toInt().coerceAtLeast(0)
            val dy = Fx.dp(context, 2).toFloat() * lift
            rect2.set(cx - sw / 2f, h / 2f - sh / 2f + dy,
                    cx + sw / 2f, h / 2f + sh / 2f + dy)
            canvas.drawRoundRect(rect2, pillRadius, pillRadius, shadowPaint)
        }
        rect.set(cx - sw / 2f, h / 2f - sh / 2f, cx + sw / 2f, h / 2f + sh / 2f)
        pillPaint.color = pillFill(level, dark)
        canvas.drawRoundRect(rect, pillRadius, pillRadius, pillPaint)
        // the labels: the active one rides the pill
        textPaint.textSize = labelPx
        for (i in NAMES.indices) {
            val active = i == level
            textPaint.typeface = if (active && level != 0) Ui.bold() else Ui.medium()
            textPaint.color = if (active) pillText(level, dark)
                    else if (dark) 0xFF8E95A2.toInt() else 0xFF6B7280.toInt()
            val lx = pad + (i + 0.5f) * segW
            val fm = textPaint.fontMetrics
            val baseline = h / 2f - (fm.ascent + fm.descent) / 2f
            canvas.drawText(NAMES[i], lx, baseline, textPaint)
        }
    }

    companion object {
        /** v1.4.37-beta89 (P0) — Bolt's own FOUR preset names, in detent
         *  order 0..3 (the Balanced stop retired with the round; a legacy
         *  filterPreset=="balanced" migrates -> strong at the Prefs door). */
        @JvmField
        val NAMES = arrayOf("Off", "Low", "Strong", "Ultra")   // v1.4.37-beta117 (P2, zai-1): the unified enum names

        /** beta89 P0 — THE DISTINCT THUMB COLORS, one per stop (the
         *  owner's order: "distinct colors Off grey/Fast teal-green/
         *  Strong amber-orange/Ultra red-magenta"): the level reads at a
         *  glance from the thumb alone. Theme-aware. */
        @JvmStatic
        fun pillFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF323741.toInt() else 0xFFE4E7EC.toInt()
            1 -> 0xFF34D399.toInt()          // Fast teal-green
            2 -> 0xFFF59E0B.toInt()          // Strong amber-orange
            else -> 0xFFE11D48.toInt()       // Ultra red-magenta
        }

        /** the active label's color for a detent (theme-aware; the ink
         *  rides each stop's own fill — dark ink on the bright greens/
         *  ambers, near-white on the rose). */
        @JvmStatic
        fun pillText(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFFF3F4F6.toInt() else 0xFF2E3542.toInt()
            1 -> 0xFF081C15.toInt()
            2 -> 0xFF1A1204.toInt()
            else -> 0xFFFFF1F2.toInt()
        }

        /** the sheet's status chip background for a detent — each stop's
         *  OWN soft chip (beta89 P0: grey/green/amber/rose). */
        @JvmStatic
        fun badgeFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF262A32.toInt() else 0xFFE9EDF2.toInt()
            1 -> if (dark) 0xFF16352A.toInt() else 0xFFDCF5EA.toInt()
            2 -> if (dark) 0xFF3A2912.toInt() else 0xFFFDF1DC.toInt()
            else -> if (dark) 0xFF3B1020.toInt() else 0xFFFCE8EF.toInt()
        }

        /** the sheet's status chip text color for a detent. */
        @JvmStatic
        fun badgeText(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF9CA3AF.toInt() else 0xFF5A6472.toInt()
            1 -> if (dark) 0xFF34D399.toInt() else 0xFF0F7A4E.toInt()
            2 -> if (dark) 0xFFFBBF24.toInt() else 0xFFA15C07.toInt()
            else -> if (dark) 0xFFFB7185.toInt() else 0xFFBE123C.toInt()
        }
    }
}
