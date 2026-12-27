package com.bolt.browser.util

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.os.Build
import android.util.TypedValue
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.animation.DecelerateInterpolator
import android.view.animation.OvershootInterpolator

/**
 * v1.4.37-beta82 (P1) — THE SHIELD LEVEL SEGMENTED PILL (the beta81
 * slider's final shape): a 44dp full-width segmented control whose five
 * stops ARE Bolt's own filter presets (0=Off, 1=Fast, 2=Balanced,
 * 3=Strong, 4=Ultra — renamed nothing; the preset/filter-reload/
 * persistence logic and the existing apply channel live in
 * BrowserActivity.applyShieldDetent, untouched by this view).
 *
 * THE VISUAL LAW: a track pill (fill + 1dp stroke + 14dp radius + a 4dp
 * inner pad), five equal segments, and a SLIDING ACTIVE PILL (10dp
 * radius) that carries the active segment — animated 180ms decelerate,
 * SCALED by the Motion pref (the Off tier snaps: Motion.ms returns 0).
 * The active label rides the pill (bold + the pill's own text color for
 * the strength tiers, medium for Off); the inactive labels are 11.5sp
 * medium in the muted tone. Colors are THEME-AWARE: the dark set the
 * spec drew (track #111316/#262A30, Off #323741/#F3F4F6, strength
 * #34D399/#081C15, Ultra #F59E0B/#1A1204, labels #8E95A2) plus light
 * equivalents — resolved once at construction (the sheet rebuilds per
 * open, so the skin at open time is the truth).
 *
 * THE GESTURE LAW (tap AND drag, COMMIT ON RELEASE ONLY):
 * a DOWN never claims the stream by itself (the sheet's ScrollView keeps
 * its scroll); a horizontal MOVE past the platform slop CLAIMS the
 * gesture (requestDisallowInterceptTouchEvent) and drags the preview —
 * every detent crossing re-positions the pill, fires the CLOCK_TICK
 * haptic (gated on the haptics pref) + the SOFT TICK sound (gated on
 * the uiSounds pref — beta85 A) and PREVIEWS (the sheet's badge +
 * caption ride live); a vertical MOVE releases to the sheet's scroll and
 * CANCEL restores the committed detent. The UP after a drag, or a plain
 * TAP, snaps to the detent under the finger and COMMITS — the select
 * callback fires ONLY there (never per drag frame — the beta81
 * apply-per-frame corpse this round kills), and only when the level
 * actually moved off the last committed value.
 *
 * v1.4.37-beta85 (P1-A) — THE TACTILE SLIDER: the thumb GROWS to 1.06x
 * while a drag is live (the elevation read: a manual shadow round-rect
 * rides under the grown pill — never setShadowLayer, which hardware
 * rendering ignores for shapes on old APIs) and SPRINGS home on release
 * (OvershootInterpolator 2f, Motion-scaled — the Off tier snaps flat);
 * the track's groove stroke BRIGHTENS while the thumb is up; the commit
 * haptic is FIRMER than the crossing tick (CONFIRM on API 30+,
 * VIRTUAL_KEY below — still gated on the haptics pref); performClick
 * answers accessibility activation (the beta85 a11y law: the UP path and
 * TalkBack ride ONE commit door).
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

    private var level: Int = Math.max(0, Math.min(4, initial))
    private var committed: Int = level
    private var pillPos: Float = level.toFloat()
    private var anim: ValueAnimator? = null

    // v1.4.37-beta85 (P1-A) — THE TACTILE STATE: pillScale is the thumb
    // grow (1f idle -> ~1.06f while a drag is live -> spring home on
    // release); scaleAnim is its Motion-scaled spring animator.
    private var pillScale = 1f
    private var scaleAnim: ValueAnimator? = null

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
        val n = Math.max(0, Math.min(4, d))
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

    private fun userDetent(n: Int) {
        if (n == level) return
        level = n
        contentDescription = "Block strength " + NAMES[n]
        moveTo(n, true)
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
            // class above the crossing's CLOCK_TICK, still gated on the
            // haptics pref (the preview stays the light tick).
            if (hapticsOn) performHapticFeedback(
                if (Build.VERSION.SDK_INT >= 30)
                    HapticFeedbackConstants.CONFIRM
                else HapticFeedbackConstants.VIRTUAL_KEY)
        }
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

    private fun tick() {
        if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)
    }

    private fun detentAt(x: Float): Int {
        val pad = Fx.dp(context, 4).toFloat()
        val segW = (width - 2f * pad) / 5f
        if (segW <= 0f) return level
        // snap-to-detent: the NEAREST stop (round), clamped to the board
        val r = Math.round((x - pad) / segW)
        return Math.max(0, Math.min(4, r))
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                downX = e.x
                downY = e.y
                tracking = false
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
                        // beta85 A — the thumb GROWS the moment the drag
                        // claims the gesture (the elevation read begins)
                        thumbGrow(1.06f, false)
                    }
                }
                if (tracking) userDetent(detentAt(e.x))
                return true
            }
            MotionEvent.ACTION_UP -> {
                if (tracking) {
                    userDetent(detentAt(e.x))
                    parent?.requestDisallowInterceptTouchEvent(false)
                    // beta85 A — the thumb SPRINGS home (Overshoot 2f,
                    // Motion-scaled) as the drag releases
                    thumbGrow(1f, true)
                } else {
                    // a plain TAP: select the tapped segment + commit
                    userDetent(detentAt(e.x))
                }
                // beta85 a11y: the click event + the ONE commit door
                performClick()
                tracking = false
                return true
            }
            MotionEvent.ACTION_CANCEL -> {
                if (tracking) {
                    parent?.requestDisallowInterceptTouchEvent(false)
                    thumbGrow(1f, true)
                }
                tracking = false
                // the sheet scrolled us away: restore the committed detent
                setLevel(committed, true)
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
        val segW = (w - 2f * pad) / 5f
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
        // the five labels: the active one rides the pill
        textPaint.textSize = labelPx
        for (i in 0..4) {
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
        /** Bolt's own five preset names, in detent order 0..4. */
        @JvmField
        val NAMES = arrayOf("Off", "Fast", "Balanced", "Strong", "Ultra")

        /** the sliding pill's fill for a detent (theme-aware). */
        @JvmStatic
        fun pillFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF323741.toInt() else 0xFFE4E7EC.toInt()
            4 -> if (dark) 0xFFF59E0B.toInt() else 0xFFF59E0B.toInt()
            else -> if (dark) 0xFF34D399.toInt() else 0xFF34D399.toInt()
        }

        /** the active label's color for a detent (theme-aware; the
         *  strength tiers ride bold dark ink on the bright pill). */
        @JvmStatic
        fun pillText(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFFF3F4F6.toInt() else 0xFF2E3542.toInt()
            4 -> if (dark) 0xFF1A1204.toInt() else 0xFF1A1204.toInt()
            else -> if (dark) 0xFF081C15.toInt() else 0xFF081C15.toInt()
        }

        /** the sheet's status chip background for a detent. */
        @JvmStatic
        fun badgeFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF262A32.toInt() else 0xFFE9EDF2.toInt()
            4 -> if (dark) 0xFF3A2912.toInt() else 0xFFFDF1DC.toInt()
            else -> if (dark) 0xFF16352A.toInt() else 0xFFDCF5EA.toInt()
        }

        /** the sheet's status chip text color for a detent. */
        @JvmStatic
        fun badgeText(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF9CA3AF.toInt() else 0xFF5A6472.toInt()
            4 -> if (dark) 0xFFFBBF24.toInt() else 0xFFA15C07.toInt()
            else -> if (dark) 0xFF34D399.toInt() else 0xFF0F7A4E.toInt()
        }
    }
}
