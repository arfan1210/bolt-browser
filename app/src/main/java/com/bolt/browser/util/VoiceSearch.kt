package com.bolt.browser.util

import android.Manifest
import android.app.Activity
import android.app.Dialog
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

/**
 * v1.4.37-beta22 (P3) — THE VOICE ENGINE LADDER (the maintainer's ask:
 * "non-google or 3rd party dependent voice search… downloads on demand…
 * a complete super light weight voice recognition basically").
 *
 * Bolt's OWN overlay replaces the system recognizer activity — the mic
 * buttons (the omnibox mic, the home-pill mic, the quick action, the
 * menu row) all land here, and the ladder runs:
 *
 *   TIER A — THE SYSTEM FLOOR (zero APK bytes, zero downloads): the
 *   Android SpeechRecognizer SERVICE with EXTRA_PREFER_OFFLINE (and
 *   createOnDeviceSpeechRecognizer on 31+) — the device's own offline
 *   engine when one exists. No Google app activity, no cloud: on any
 *   error (no engine, offline unavailable, busy) the ladder falls to
 *   Tier B — never to the network.
 *
 *   TIER B — THE WASM ENGINE (the OCR law applied to speech, see
 *   VoiceWasm): v1.4.37-beta23 — moonshine-tiny in q8 ONNX (~32 MB,
 *   the lighter-model law: whisper-tiny.en's 41 MB was not whisper-
 *   flow-class, and moonshine matches its short-form dictation quality
 *   at ~2/3 the bytes and a fraction of the decode cost on a low-end
 *   CPU) downloads ONCE on demand into filesDir and runs fully
 *   on-device inside a headless WebView (transformers.js 3.7.6 WASM).
 *   No Google, no third-party service, no account — the transcript never
 *   leaves the phone. While the model is missing the overlay shows the
 *   one-time download offer (metered connections ask first — the
 *   math-fonts law).
 *
 * v1.4.37-beta23 (P1) — THE WAVE SPECTRUM (the maintainer's ask: "make
 * the voice animation like the wave spectrum moving kind to match the
 * voice, it should feel and look cooler"): the pulsing mic circle is
 * replaced by a live spectrum — a row of amplitude-driven bars riding
 * the REAL audio level (Tier A: the recognizer's own onRmsChanged dB;
 * Tier B: the capture's RMS envelope), each bar dancing at its own
 * phase so the row reads like a moving waveform, settling to a soft
 * breathing idle when nobody speaks.
 *
 * The transcript routes exactly like typing: [fillField] true drops it
 * into the caller's field (the omnibox flow — editable before GO);
 * false runs the search instantly (the home-pill flow).
 */
object VoiceSearch {

    /** the runtime-permission request code (BrowserActivity 1024). */
    const val PERM_REQ = 1024

    // ---------------------------------------------------------- the doors

    /**
     * the mic is always worth showing (Tier B is always possible after
     * its one-time download) — the old gate (a system recognizer must
     * exist) hid voice entirely on de-Googled devices.
     */
    @JvmStatic
    fun available(@Suppress("UNUSED_PARAMETER") ctx: Context): Boolean = true

    /** the pending launch after a permission grant (VoiceSearch itself
     *  is stateless between processes; one slot is enough — the mic is
     *  one-at-a-time by nature). */
    @Volatile private var pendingLaunch: PendingLaunch? = null

    private class PendingLaunch(val a: Activity,
                                val fillField: Boolean,
                                val onSaid: java.util.function.Consumer<String>,
                                val onSong: java.util.function.Consumer<String>?)

    /** v1.4.37-beta28 (P2) — THE SONG LEG (the field ask: "add the ability
     *  to search for songs using the voice"): the overlay grows a Song
     * button — the transcript routes to the music search (YouTube Music)
     * instead of the omnibox; [onSong] null falls back to [onSaid]. */
    @JvmStatic
    fun launch(a: Activity, fillField: Boolean,
                onSaid: java.util.function.Consumer<String>): Boolean =
            launch(a, fillField, onSaid, null)

    @JvmStatic
    fun launch(a: Activity, fillField: Boolean,
                onSaid: java.util.function.Consumer<String>,
                onSong: java.util.function.Consumer<String>?): Boolean {
        return try {
            if (!hasPermission(a)) {
                pendingLaunch = PendingLaunch(a, fillField, onSaid, onSong)
                ActivityCompat.requestPermissions(a,
                    arrayOf(Manifest.permission.RECORD_AUDIO), PERM_REQ)
                return true
            }
            VoiceOverlay(a, fillField, onSaid, onSong).show()
            true
        } catch (t: Throwable) {
            try { Fx.toast(a, "Voice input unavailable") } catch (ignored: Throwable) {}
            pendingLaunch = null
            false
        }
    }

    /** true when RECORD_AUDIO is granted. */
    fun hasPermission(a: Activity): Boolean =
        ContextCompat.checkSelfPermission(a, Manifest.permission.RECORD_AUDIO) ==
                PackageManager.PERMISSION_GRANTED

    /** BrowserActivity's onRequestPermissionsResult hand-off (code 1024). */
    @JvmStatic
    fun onPermissionResult(granted: Boolean): Boolean {
        val p = pendingLaunch ?: return false
        pendingLaunch = null
        if (!granted) {
            try { Fx.toast(p.a, "Microphone permission needed for voice input") } catch (ignored: Throwable) {}
            return true
        }
        try { VoiceOverlay(p.a, p.fillField, p.onSaid, p.onSong).show() } catch (t: Throwable) {}
        return true
    }

    // ------------------------------------------------------ tier A wiring

    /** a system recognizer service exists at all (the OFFLINE engine is
     *  what the ladder wants; availability only says SOME engine — the
     *  prefer-offline extra + the error fallback sort the rest out). */
    private fun sysAvailable(ctx: Context): Boolean = try {
        SpeechRecognizer.isRecognitionAvailable(ctx)
    } catch (t: Throwable) { false }

    /** v1.4.37-beta110 (P4.1) — THE ONLINE CONSENT: the System speech tier
     *  is NEVER default. Its first use asks plainly: the device's speech
     *  service gets the audio and it may leave the device. Accepting writes
     *  the voiceSysConsent pref; declining keeps the local engines.
     *  v1.4.37-beta112 (P7): the sheet says what the tier really is — the
     *  phone's OWN speech service (the owner's "what difference is it from
     *  the built-in one" — none), never a Bolt-served online lane. */
    @JvmStatic
    fun askOnlineConsent(a: Activity, onOk: Runnable) {
        try {
            Ui.noticeSheet(a, "Use the system speech service?",
                "This tier uses the phone's own speech service — the same one "
                        + "other apps use. Audio may leave the device (the "
                        + "service decides). No model is stored (0 MB). You "
                        + "can switch back to a local engine any time.",
                "Use system speech", Runnable {
                    try { Prefs.get(a).set("voiceSysConsent", true) } catch (ignored: Throwable) {}
                    try { onOk.run() } catch (ignored: Throwable) {}
                })
        } catch (t: Throwable) {
            try { onOk.run() } catch (ignored: Throwable) {}
        }
    }

    // ------------------------------------------------------ the overlay

    /**
     * Bolt's own listening card — a small centered dialog (the ZEN
     * family's typography and pill buttons): the live wave spectrum,
     * the live partial transcript, Cancel / Done, and Tier B's one-time
     * download state. Owns the whole session: the ladder, the capture,
     * the recognizer teardown, and the result routing.
     */
    private class VoiceOverlay(
        private val a: Activity,
        private val fillField: Boolean,
        private val onSaid: java.util.function.Consumer<String>,
        private val onSong: java.util.function.Consumer<String>?,
    ) {
        /** v1.4.37-beta28 (P2) — the song leg: the next decode delivers to
         *  the music search (the Song button sets it before Done/decode). */
        private var asSong = false
        private val dlg: Dialog = Dialog(a)
        private val main = android.os.Handler(android.os.Looper.getMainLooper())
        private lateinit var status: TextView
        private lateinit var sub: TextView
        private var waveView: WaveView? = null
        private lateinit var done: android.widget.Button
        // v1.4.37-beta113 (P3) — THE GEMINI-SPEC OVERLAY STATE: the pause
        // toggle (the mic circle), the editable transcript, the blinking
        // caret, the resume prefix (a paused TinyASR session continues its
        // transcript), and the selector's animated coral pill.
        private var paused = false
        private var editing = false
        private var caretOn = false
        private var resumePrefix: String? = null
        private var lastSysIntent: android.content.Intent? = null
        private var pillDot: android.view.View? = null
        private var pillLabel: TextView? = null
        private var pillWrap: android.view.View? = null
        private var coralPill: android.view.View? = null
        private var micCaption: TextView? = null
        // v1.4.37-beta115 (P1) — the sheet's own bits: the engine detail
        // line under the selector, the cached glass backdrop, the exit-
        // animation guard.
        private var engineDetail: TextView? = null
        private var glassCache: android.graphics.Bitmap? = null
        private var exiting = false
        /** v1.4.37-beta29 (P2) — THE SONG CHIP: the music leg rides INSIDE
         *  the wave row (a compact round pill beside the spectrum) — see
         *  THE TIDY CARD note in show(). */
        private lateinit var song: android.widget.Button
        // v1.4.37-beta109 (P3) — the TinyASR streaming lane
        private var tinyCapture: TinyAsr.Capture? = null
        private var tinySession = 0L
        private val tinyCommitted = StringBuilder()
        private var tinyPartial = ""
        private var tinyPartials = 0
        private var tinyWants = false
        private var tinyGen = 0

        private var sysSr: SpeechRecognizer? = null
        private var delivered = false
        // v1.4.37-beta105 (P1) — THE TIER-A COMMIT STATE: the system engine
        // has no capture object — Done/Song stop the recognizer and deliver
        // its best final/partial result (the beta104 Done called
        // stopAndDecode, saw capture==null and CLOSED the card, throwing the
        // spoken words away on every phone-engine session).
        private var sysKind = 0
        private var sysStopping = false
        private var sysRetries = 0
        // v1.4.37-beta110 (P4.1) — the System (online) lane's diag counters
        private var sysPartials = 0
        private var sysRms = 0
        @Volatile private var lastSysText: String? = null
        private var sysStopTimer: Runnable? = null

        /** v1.4.37-beta40 (P7) — THE LIVE-LANE STAMP: the session's start
         *  clock + the first-partial flag — the brief's
         *  voice tier=sys|wasm live ms= line (the latency truth of the
         *  lane the session actually ran on; the wasm half carries the
         *  page's own threads= sab= report). */
        private var sessionStartMs = 0L
        private var liveStamped = false

        private fun stampLive(lane: String) {
            if (liveStamped) return
            liveStamped = true
            try {
                val ms = android.os.SystemClock.elapsedRealtime() - sessionStartMs
                com.bolt.browser.util.Diag.log(a, "voice tier=$lane live ms=$ms")
            } catch (ignored: Throwable) {}
        }

        fun show() {
            // v1.4.37-beta113 (P3) — THE GEMINI-SPEC VOICE SHEET (the owner:
            // "The button layouts and the entire voice input screen look
            // unpolished. Redesign it per the Gemini design below"): the
            // two-option selector capsule (TinyASR | System Speech, the
            // animated coral pill), the live status pill, the mirrored
            // coral-blue spectrum, the Live Transcript card (the blinking
            // caret + tap-to-edit), and the Song/Clear/Done action row.
            // The palette is the design's own (#1D1E23 surface, coral
            // #F08A6E, blue-violet-coral spectrum). The recognition lanes
            // (TinyASR streaming + System speech) are UNTOUCHED — this is
            // the UI/UX redesign, not an engine rewrite.
            // v1.4.37-beta115 (P1) — THE SQUARE-ISH CENTERED GLASS CARD
            // (the owner: "Make the entire menu more square-ish and centered
            // on screen or a bit near the top but not too much. The skinny
            // thin menu looks bad. Also not glassy/fade-y/transparency
            // enough — barely transparent currently"): the sheet becomes a
            // centered card with SHORT selector labels ("TinyASR" /
            // "System" — the detail moves to the line under the selector),
            // a REAL glass surface (the house pipeline: the activity's own
            // decor snapshot -> downsample -> StackBlur -> the translucent
            // fill over it, cached per show, plain translucent fallback),
            // and the house motion beat on enter/exit + the state swaps.
            val body = LinearLayout(a)
            body.orientation = LinearLayout.VERTICAL
            val ph = Fx.dp(a, 14)
            body.setPadding(ph, Fx.dp(a, 8), ph, Fx.dp(a, 12))
            // THE GLASS LAYERS: the blurred backdrop (the page reads
            // through) under the design's fill at ~62% alpha + hairline,
            // radius 22dp on ALL corners (the square-ish card law).
            val fill = android.graphics.drawable.GradientDrawable()
            fill.setColor(0x9E1D1E23.toInt())
            fill.cornerRadius = Fx.dp(a, 22).toFloat()
            fill.setStroke(Math.max(1, Fx.dp(a, 1)), 0x2EFFFFFF)
            try {
                val blur = glassBackdrop()
                if (blur != null) {
                    val layers = android.graphics.drawable.LayerDrawable(
                            arrayOf(blur, fill))
                    body.background = layers
                } else body.background = fill
            } catch (ignored: Throwable) { body.background = fill }

            // (0) the drag handle + the Cancel affordance (one row: the
            // handle centered, Cancel at the end — the compact sheet has no
            // full-width action bar anymore)
            val topRow = android.widget.FrameLayout(a)
            val handle = android.view.View(a)
            val hbg = android.graphics.drawable.GradientDrawable()
            hbg.setColor(0xFF5E606A.toInt())
            hbg.cornerRadius = Fx.dp(a, 2).toFloat()
            handle.background = hbg
            topRow.addView(handle, android.widget.FrameLayout.LayoutParams(
                    Fx.dp(a, 38), Fx.dp(a, 4), Gravity.CENTER))
            val cancel = outlinePill("Cancel", false)
            cancel.setOnClickListener { close() }
            try {
                cancel.textSize = 13f
                cancel.minimumHeight = 0
                cancel.setPadding(Fx.dp(a, 12), 0, Fx.dp(a, 12), 0)
            } catch (ignored: Throwable) {}
            topRow.addView(cancel, android.widget.FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT,
                    ViewGroup.LayoutParams.WRAP_CONTENT,
                    Gravity.END or Gravity.CENTER_VERTICAL))
            val trlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT,
                    ViewGroup.LayoutParams.WRAP_CONTENT)
            trlp.topMargin = Fx.dp(a, 2)
            body.addView(topRow, trlp)

            // (A) THE MODEL SELECTOR — the segmented capsule, TWO options
            val selRoot = android.widget.FrameLayout(a)
            val selLp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, Fx.dp(a, 46))
            selLp.topMargin = Fx.dp(a, 14)
            val capsule = android.graphics.drawable.GradientDrawable()
            capsule.setColor(0xFF1A1B20.toInt())
            capsule.cornerRadius = Fx.dp(a, 999).toFloat()
            capsule.setStroke(Math.max(1, Fx.dp(a, 1)), 0xFF4A4D57.toInt())
            selRoot.background = capsule

            // the animated coral pill (behind the ACTIVE half)
            val coral = android.graphics.drawable.GradientDrawable()
            coral.setColor(0xFF2B2223.toInt())
            coral.cornerRadius = Fx.dp(a, 999).toFloat()
            coral.setStroke(Math.max(1, Fx.dp(a, 2)), 0xFFF08A6E.toInt())
            val pill = android.view.View(a)
            pill.contentDescription = "Active engine segment"
            pill.background = coral
            selRoot.addView(pill, android.widget.FrameLayout.LayoutParams(
                    0, Fx.dp(a, 40), Gravity.START or Gravity.CENTER_VERTICAL))
            coralPill = pill
            val coralGlow = android.graphics.drawable.GradientDrawable()
            coralGlow.setColor(0x33F08A6E)
            coralGlow.cornerRadius = Fx.dp(a, 999).toFloat()
            try { pill.background = android.graphics.drawable.LayerDrawable(
                    arrayOf(coralGlow, coral)) } catch (ignored: Throwable) {}

            // the two halves' labels ride ON TOP of the pill
            val halves = LinearLayout(a)
            halves.orientation = LinearLayout.HORIZONTAL
            val tinyHalf = LinearLayout(a)
            tinyHalf.orientation = LinearLayout.HORIZONTAL
            tinyHalf.gravity = Gravity.CENTER
            val check = ImageView(a)
            check.setImageResource(com.bolt.browser.R.drawable.ic_check)
            check.setColorFilter(0xFFF08A6E.toInt())
            val cklp = LinearLayout.LayoutParams(Fx.dp(a, 14), Fx.dp(a, 14))
            cklp.marginEnd = Fx.dp(a, 4)
            tinyHalf.addView(check, cklp)
            val tinyLabel = TextView(a)
            // v1.4.37-beta115 (P1.1): the SHORT label (the owner: "The
            // texts of the models are too big with the brackets and
            // details. Keep only TinyASR and System in the model selector
            // pills") — the detail moved to the line under the selector.
            tinyLabel.text = "TinyASR"
            tinyLabel.textSize = 14f
            tinyLabel.typeface = Ui.medium()
            tinyLabel.setTextColor(0xFFEAEBED.toInt())
            tinyLabel.setSingleLine(true)
            tinyHalf.addView(tinyLabel, LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            halves.addView(tinyHalf, LinearLayout.LayoutParams(0, Fx.dp(a, 46), 1f))
            val sysLabel = TextView(a)
            sysLabel.text = "System"
            sysLabel.textSize = 14f
            sysLabel.setTextColor(0xFFC8CBD4.toInt())
            sysLabel.setSingleLine(true)
            sysLabel.gravity = Gravity.CENTER
            halves.addView(sysLabel, LinearLayout.LayoutParams(0, Fx.dp(a, 46), 1f))
            selRoot.addView(halves, android.widget.FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
            tinyHalf.setOnClickListener {
                Ui.tap(it)
                // v1.4.37-beta114 (P1): route the tap through the selector —
                // beta113 no-oped when isActive was already true, so after a
                // System tap the pill NEVER returned to the TinyASR half (the
                // other half of the owner's Image B). Tapping a half means
                // "make this the active engine".
                // v1.4.37-beta114 (P1 review, zai-B): EXCEPT when that half
                // is ALREADY the active engine and its lane is LIVE — the
                // unconditional route restarted the engine MID-UTTERANCE and
                // CLEARED the live transcript (startTiny wipes tinyCommitted;
                // runOnlineLane resets the sys memory). The owner taps the
                // capsule to confirm the engine, not to restart it. A
                // dead/stale lane (no capture, paused, or editing) still
                // routes — the stuck-pill fix holds.
                if (TinyAsr.isActive(a) && tinyCapture != null
                        && !paused && !editing) {
                    positionCoralPill(true)
                } else selectEngine(true)
            }
            sysLabel.setOnClickListener {
                Ui.tap(it)
                // v1.4.37-beta114 (P1 review, zai-B): the mirrored guard —
                // tapping the active System half mid-session keeps the live
                // partials; anything else routes the selector.
                if (!TinyAsr.isActive(a) && sysSr != null
                        && !paused && !editing) {
                    positionCoralPill(false)
                } else selectEngine(false)
            }
            body.addView(selRoot, selLp)
            // v1.4.37-beta115 (P1.1) — THE DETAIL LINE under the selector
            // (the label detail moved off the pills): the ACTIVE engine's
            // own state — TinyASR: offline + the pack size + downloaded or
            // not; System: built-in speech, 0 MB. Updated on every flip +
            // the download's completion.
            val detail = TextView(a)
            detail.textSize = 11.5f
            detail.setTextColor(0xFF9FA3B0.toInt())
            detail.gravity = Gravity.CENTER
            detail.setSingleLine(true)
            val dlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            dlp.topMargin = Fx.dp(a, 6)
            body.addView(detail, dlp)
            engineDetail = detail
            refreshEngineDetail()
            // the coral pill sizes itself to half the capsule once laid out
            try {
                selRoot.post {
                    try {
                        val halfW = selRoot.width / 2
                        val lp = pill.layoutParams as android.widget.FrameLayout.LayoutParams
                        lp.width = halfW - Fx.dp(a, 3) * 2
                        pill.layoutParams = lp
                        // v1.4.37-beta114 (P1) — THE INVERTED-PILL CORPSE: the
                        // beta113 argument was !isActive && engine=="online" —
                        // with TinyASR ACTIVE (the default) that is FALSE, so the
                        // coral pill sat on the SYSTEM half while TinyASR was the
                        // working engine (the owner's Image B: "TinyASR is
                        // selected and working but the System is still
                        // selected"). The pill follows the ACTUAL active engine
                        // (the voiceBackend state) — exactly ONE active segment.
                        positionCoralPill(TinyAsr.isActive(a))
                    } catch (ignored: Throwable) {}
                }
            } catch (ignored: Throwable) {}
            try {
                com.bolt.browser.util.Diag.log(a, "voice selector active="
                        + (if (TinyAsr.isActive(a)) "tinyasr" else "system"))
            } catch (ignored: Throwable) {}

            // (B + the state line) THE LIVE STATUS PILL — alone, centered.
            // v1.4.37-beta114 (P1.1): the truncated engine subtitle
            // ("On-device TinyASR engine (en · stream…") no longer sits beside
            // the pill (the owner's Image B); the engine's identity rides the
            // selector capsule itself, the pill carries the session state,
            // and the sub line lives BELOW the spectrum where the download
            // states need a full-width line of their own.
            val stateRow = LinearLayout(a)
            stateRow.orientation = LinearLayout.HORIZONTAL
            stateRow.gravity = Gravity.CENTER
            val srlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            srlp.topMargin = Fx.dp(a, 10)
            sub = TextView(a)
            sub.text = "On-device"
            sub.textSize = 12.5f
            sub.setTextColor(0xFF9FA3B0.toInt())
            sub.setSingleLine(true)
            sub.ellipsize = android.text.TextUtils.TruncateAt.END
            // the pill capsule (the pulsing dot + the label)
            val pillBox = LinearLayout(a)
            pillBox.orientation = LinearLayout.HORIZONTAL
            pillBox.gravity = Gravity.CENTER_VERTICAL
            val pillBg = android.graphics.drawable.GradientDrawable()
            pillBg.setColor(0x24F08A6E)
            pillBg.cornerRadius = Fx.dp(a, 999).toFloat()
            pillBg.setStroke(Math.max(1, Fx.dp(a, 1)), 0x59F08A6E)
            pillBox.background = pillBg
            pillBox.setPadding(Fx.dp(a, 12), Fx.dp(a, 6), Fx.dp(a, 12), Fx.dp(a, 6))
            val dot = android.view.View(a)
            val dotBg = android.graphics.drawable.GradientDrawable()
            dotBg.setColor(0xFFF08A6E.toInt())
            dotBg.cornerRadius = Fx.dp(a, 999).toFloat()
            dot.background = dotBg
            pillBox.addView(dot, LinearLayout.LayoutParams(Fx.dp(a, 7), Fx.dp(a, 7)))
            val pillTxt = TextView(a)
            pillTxt.text = "Listening..."
            pillTxt.textSize = 13f
            pillTxt.typeface = Ui.medium()
            pillTxt.setTextColor(0xFFF2957A.toInt())
            val ptlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            ptlp.marginStart = Fx.dp(a, 7)
            pillBox.addView(pillTxt, ptlp)
            stateRow.addView(pillBox, LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            body.addView(stateRow, srlp)
            pillDot = dot
            pillLabel = pillTxt
            pillWrap = pillBox
            // the dot's pulse
            try {
                dot.animate().alpha(0.35f).setDuration(530L)
                        .withEndAction { dot.animate().alpha(1f).setDuration(530L).start() }
                        .start()
            } catch (ignored: Throwable) {}

            // (C) THE SPECTRUM — the mirrored gradient bars (compact 56dp)
            val wave = WaveView(a)
            waveView = wave
            val wvlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, Fx.dp(a, 56))
            wvlp.topMargin = Fx.dp(a, 8)
            body.addView(wave, wvlp)
            // v1.4.37-beta114 (P1.1): the engine/status line — BELOW the
            // spectrum now, centered, carrying the download states' own
            // full-width line ("42 %", "Mobile data is on — …") and the
            // engine line while listening.
            val sublp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            sublp.topMargin = Fx.dp(a, 6)
            sub.gravity = Gravity.CENTER
            body.addView(sub, sublp)

            // (D) THE LIVE TRANSCRIPT CARD — v1.4.37-beta114 (P5) THE
            // REFLOW: the owner ("Move the Song/Clear button below and let
            // the blank space in middle be for the live transcript preview")
            // — the card's middle IS the preview now; its old header row
            // (title + Song + Clear) moved to the action row BELOW the
            // card, the footer folded to one line. A small muted label
            // names the card above it.
            val cardTitle = TextView(a)
            cardTitle.text = "Live Transcript"
            cardTitle.textSize = 12f
            cardTitle.typeface = Ui.medium()
            cardTitle.setTextColor(0xFF9B9FAD.toInt())
            val ctlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            ctlp.topMargin = Fx.dp(a, 12)
            ctlp.bottomMargin = Fx.dp(a, 6)
            body.addView(cardTitle, ctlp)

            val card = LinearLayout(a)
            card.orientation = LinearLayout.VERTICAL
            val cardBg = android.graphics.drawable.GradientDrawable(
                    android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
                    intArrayOf(0xE631292A.toInt(), 0xE627282F.toInt(), 0xE6262D3B.toInt()))
            cardBg.cornerRadius = Fx.dp(a, 16).toFloat()
            cardBg.setStroke(Math.max(1, Fx.dp(a, 1)), 0x29FFFFFF)
            card.background = cardBg
            card.setPadding(Fx.dp(a, 14), Fx.dp(a, 12), Fx.dp(a, 14), Fx.dp(a, 10))
            val clp2 = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            body.addView(card, clp2)

            // the transcript area: an EditText (tap to edit) carrying the
            // live partials + the blinking caret — THE CARD'S MIDDLE
            val et = android.widget.EditText(a)
            et.textSize = 19f
            et.typeface = Ui.medium()
            et.setTextColor(0xFFF4F5F7.toInt())
            et.setHint("Start speaking...")
            et.setHintTextColor(0xFF6B6F7B.toInt())
            et.setBackgroundColor(0x00000000)
            et.gravity = Gravity.TOP.or(Gravity.START)
            et.setLineSpacing(Fx.dp(a, 4).toFloat(), 1f)
            et.isFocusableInTouchMode = false
            et.isFocusable = false
            et.isCursorVisible = false
            et.inputType = android.text.InputType.TYPE_CLASS_TEXT
                    .or(android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE)
                    .or(android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS)
            et.minHeight = Fx.dp(a, 112)
            et.isVerticalScrollBarEnabled = true
            status = et
            card.addView(et, LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            // tap the text -> the edit mode (recognition pauses; Clear/Done stay)
            et.setOnClickListener {
                if (!editing && !delivered) enterEditing()
            }
            // the footer, folded to one muted line (the design's two
            // affordances: it is live; the text is editable)
            val foot = TextView(a)
            foot.text = "Transcribing speech in real-time · Tap text to edit"
            foot.textSize = 11.5f
            foot.setTextColor(0xFF83879A.toInt())
            foot.setSingleLine(true)
            foot.ellipsize = android.text.TextUtils.TruncateAt.END
            val flp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            flp.topMargin = Fx.dp(a, 6)
            card.addView(foot, flp)

            // (E) THE ACTION ROW — [Song] [Clear] [Done/Download]: the
            // owner's reflow (f)+(g). Done/Download is the THEME-coloured
            // filled pill (P3): "Download" while the active engine's model
            // is missing (tapping downloads INLINE in the sheet), "Done"
            // once the model is there or System is chosen.
            val bar = LinearLayout(a)
            bar.orientation = LinearLayout.HORIZONTAL
            bar.gravity = Gravity.CENTER_VERTICAL
            val barlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            barlp.topMargin = Fx.dp(a, 12)
            barlp.bottomMargin = Fx.dp(a, 8)

            // the Song chip (the shipped music-search leg)
            song = android.widget.Button(a)
            song.text = "Song"
            song.isAllCaps = false
            song.textSize = 13.5f
            song.typeface = Ui.medium()
            song.setTextColor(0xFFE4E6EC.toInt())
            val songBg = android.graphics.drawable.GradientDrawable()
            songBg.setColor(0x0AFFFFFF)
            songBg.cornerRadius = Fx.dp(a, 999).toFloat()
            songBg.setStroke(Math.max(1, Fx.dp(a, 1)), 0xFF5A5D68.toInt())
            song.background = songBg
            song.setPadding(Fx.dp(a, 12), 0, Fx.dp(a, 12), 0)
            song.minimumHeight = Fx.dp(a, 40)
            song.visibility = android.view.View.VISIBLE
            try { song.contentDescription = "Search song" } catch (ignored: Throwable) {}
            song.setOnClickListener {
                Ui.tap(it)
                asSong = true
                commitNow()
                try {
                    com.bolt.browser.util.Diag.log(a, "voice song action=route")
                } catch (ignored: Throwable) {}
            }
            bar.addView(song, LinearLayout.LayoutParams(0, Fx.dp(a, 40), 1f))

            // the Clear pill (trash icon + label)
            val clear = android.widget.Button(a)
            clear.text = "Clear"
            clear.isAllCaps = false
            clear.textSize = 13.5f
            clear.typeface = Ui.medium()
            clear.setTextColor(0xFFE4E6EC.toInt())
            val clearBg = android.graphics.drawable.GradientDrawable()
            clearBg.setColor(0x0AFFFFFF)
            clearBg.cornerRadius = Fx.dp(a, 999).toFloat()
            clearBg.setStroke(Math.max(1, Fx.dp(a, 1)), 0xFF5A5D68.toInt())
            clear.background = clearBg
            clear.setPadding(Fx.dp(a, 12), 0, Fx.dp(a, 12), 0)
            clear.minimumHeight = Fx.dp(a, 40)
            val trash = resourcesCompat(TrashRes)
            if (trash != null) {
                androidx.core.graphics.drawable.DrawableCompat.setTint(trash.mutate(), 0xFFDCDFE6.toInt())
                clear.setCompoundDrawablesWithIntrinsicBounds(trash, null, null, null)
                clear.compoundDrawablePadding = Fx.dp(a, 6)
            }
            clear.setOnClickListener {
                Ui.tap(it)
                status.text = ""
                tinyCommitted.setLength(0)
                tinyPartial = ""
                bestLiveSaid = null
                lastSysText = null
            }
            val clp = LinearLayout.LayoutParams(0, Fx.dp(a, 40), 1f)
            clp.marginStart = Fx.dp(a, 8)
            clp.marginEnd = Fx.dp(a, 8)
            bar.addView(clear, clp)

            // Done/Download — THE THEME BUTTON (P3): coral filled
            done = filledPill("Done")
            done.setOnClickListener { commitNow() }
            bar.addView(done, LinearLayout.LayoutParams(0, Fx.dp(a, 40), 1.25f))
            body.addView(bar, barlp)
            // v1.4.37-beta115 (P1.4) — THE STAGGER SETTLE: the transcript
            // card and the action row settle in after the surface (a 50/
            // 110ms stagger, Motion-scaled, Off lands directly) — the
            // sheet assembles like every other house surface instead of
            // appearing fully-formed.
            try {
                val cardSettle = com.bolt.browser.util.Motion.ms(a, 190L)
                if (cardSettle > 0L) {
                    val settles = ArrayList<Pair<android.view.View, Long>>()
                    settles.add(Pair<android.view.View, Long>(card, 50L))
                    settles.add(Pair<android.view.View, Long>(bar, 110L))
                    for ((v, delay) in settles) {
                        v.translationY = Fx.dp(a, 12).toFloat()
                        v.alpha = 0f
                        v.animate().translationY(0f).alpha(1f)
                                .setDuration(cardSettle)
                                .setStartDelay(delay)
                                .setInterpolator(android.view.animation.DecelerateInterpolator())
                                .start()
                    }
                }
            } catch (ignored: Throwable) {}

            // (F) THE MIC ROW — compact: one soft halo + the coral mic
            // circle + its caption inline to the right (the session's
            // pause/resume toggle; P5.2's "keep a mic toggle accessible")
            val micRow = LinearLayout(a)
            micRow.orientation = LinearLayout.HORIZONTAL
            micRow.gravity = Gravity.CENTER
            val mrlp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            mrlp.topMargin = Fx.dp(a, 4)
            val micCol = android.widget.FrameLayout(a)
            val halo = android.graphics.drawable.GradientDrawable()
            halo.setColor(0x33F08A6E)
            halo.cornerRadius = Fx.dp(a, 999).toFloat()
            val haloView = android.view.View(a)
            haloView.background = halo
            micCol.addView(haloView, android.widget.FrameLayout.LayoutParams(
                    Fx.dp(a, 72), Fx.dp(a, 72), Gravity.CENTER))
            val micBg = android.graphics.drawable.GradientDrawable()
            micBg.setColor(0xFFF08A6E.toInt())
            micBg.cornerRadius = Fx.dp(a, 999).toFloat()
            val micBtn = android.widget.ImageButton(a)
            micBtn.setImageResource(com.bolt.browser.R.drawable.ic_mic)
            micBtn.setColorFilter(0xFFFFFFFF.toInt())
            micBtn.background = micBg
            micBtn.setPadding(Fx.dp(a, 13), Fx.dp(a, 13), Fx.dp(a, 13), Fx.dp(a, 13))
            micBtn.contentDescription = "Pause or resume listening"
            micCol.addView(micBtn, android.widget.FrameLayout.LayoutParams(
                    Fx.dp(a, 46), Fx.dp(a, 46), Gravity.CENTER))
            micRow.addView(micCol, LinearLayout.LayoutParams(
                    Fx.dp(a, 72), Fx.dp(a, 72)))
            val caption = TextView(a)
            caption.text = "Tap to pause"
            caption.textSize = 12.5f
            caption.setTextColor(0xFFA6AAB7.toInt())
            val caplp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            caplp.marginStart = Fx.dp(a, 10)
            micRow.addView(caption, caplp)
            micCaption = caption
            micBtn.setOnClickListener {
                Ui.tap(it)
                togglePause()
            }
            // the halo pulse (the gentle outward beat)
            try {
                haloView.animate().scaleX(1.12f).scaleY(1.12f).setDuration(900L)
                        .withEndAction {
                            haloView.animate().scaleX(1f).scaleY(1f).setDuration(900L)
                                    .withEndAction { haloView.postInvalidate() }.start()
                        }.start()
            } catch (ignored: Throwable) {}
            body.addView(micRow, mrlp)

            try { dlg.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE) }
            catch (ignored: Throwable) {}
            dlg.setContentView(body)
            // v1.4.37-beta114 (P2) — THE COMPACT WINDOW; v1.4.37-beta115
            // (P1.2) — THE SQUARE-ISH CENTERED CARD: width = the screen
            // minus 28dp total margins (full-ish, never the skinny 356dp
            // column), height content-wrapped CAPPED at ~62% of the screen,
            // vertically centered slightly above the middle (the owner:
            // "centered on screen or a bit near the top but not too much")
            // — not a bottom-anchored tall column. The page stays visible
            // behind the light dim + the glass; tap-outside dismisses; the
            // keyboard still resizes the sheet (the edit mode).
            try { dlg.setCanceledOnTouchOutside(true) } catch (ignored: Throwable) {}
            try {
                dlg.window?.let { w ->
                    w.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
                    w.setDimAmount(0.32f)
                    w.setGravity(Gravity.CENTER_HORIZONTAL or Gravity.CENTER_VERTICAL)
                    val lp = w.attributes
                    lp.width = a.resources.displayMetrics.widthPixels - Fx.dp(a, 28)
                    lp.height = android.view.WindowManager.LayoutParams.WRAP_CONTENT
                    lp.y = -(a.resources.displayMetrics.heightPixels / 24)  // a touch above center
                    lp.softInputMode = android.view.WindowManager.LayoutParams
                            .SOFT_INPUT_ADJUST_RESIZE
                    w.attributes = lp
                }
            } catch (ignored: Throwable) {}
            dlg.setOnCancelListener { teardown() }
            dlg.show()
            // v1.4.37-beta115 (P1.4) — THE HOUSE MOTION BEAT on the enter:
            // the card rides up 24dp + fades in (the Motion tier scales it;
            // Off lands directly — the toast/snackbar law, Ui.java :596).
            try {
                val inMs = com.bolt.browser.util.Motion.ms(a, 220L)
                if (inMs > 0L) {
                    body.translationY = Fx.dp(a, 24).toFloat()
                    body.alpha = 0f
                    body.animate().translationY(0f).alpha(1f).setDuration(inMs)
                            .setInterpolator(android.view.animation.DecelerateInterpolator())
                            .start()
                }
            } catch (ignored: Throwable) {}
            start()
            startCaret()
        }

        /** v1.4.37-beta114 (P3) — THE THEME BUTTON: the coral filled pill
         *  (Done / Download — the owner: "Make this button the theme
         *  colour"), radius 999, white label, soft coral glow on the
         *  stroke; the disabled state dims to the quiet surface. */
        private fun filledPill(label: String): android.widget.Button {
            val b = android.widget.Button(a)
            b.text = label
            b.isAllCaps = false
            b.textSize = 14f
            b.typeface = Ui.medium()
            b.setTextColor(0xFFFFFFFF.toInt())
            val bg = android.graphics.drawable.GradientDrawable()
            bg.setColor(0xFFF08A6E.toInt())
            bg.cornerRadius = Fx.dp(a, 999).toFloat()
            bg.setStroke(Math.max(1, Fx.dp(a, 1)), 0x66FFB195)
            b.background = bg
            b.setPadding(Fx.dp(a, 14), 0, Fx.dp(a, 14), 0)
            b.minimumHeight = Fx.dp(a, 40)
            return b
        }

        /** v1.4.37-beta113 (P3) — one outlined pill (Cancel / Done) per the
         *  design: radius 999, 1px #565963 hairline, label #F0F1F4 15sp
         *  medium; Done carries a leading coral check. */
        private fun outlinePill(label: String, withCheck: Boolean): android.widget.Button {
            val b = android.widget.Button(a)
            b.text = label
            b.isAllCaps = false
            b.textSize = 15f
            b.typeface = Ui.medium()
            b.setTextColor(0xFFF0F1F4.toInt())
            val bg = android.graphics.drawable.GradientDrawable()
            bg.setColor(0x0AFFFFFF)
            bg.cornerRadius = Fx.dp(a, 999).toFloat()
            bg.setStroke(Math.max(1, Fx.dp(a, 1)), 0xFF565963.toInt())
            b.background = bg
            b.setPadding(Fx.dp(a, 14), 0, Fx.dp(a, 14), 0)
            b.minimumHeight = Fx.dp(a, 44)
            if (withCheck) {
                try {
                    val d = androidx.core.content.ContextCompat.getDrawable(
                            a, com.bolt.browser.R.drawable.ic_check)
                    if (d != null) androidx.core.graphics.drawable.DrawableCompat.setTint(d.mutate(), 0xFFF08A6E.toInt())
                    b.setCompoundDrawablesWithIntrinsicBounds(d, null, null, null)
                    b.compoundDrawablePadding = Fx.dp(a, 6)
                } catch (ignored: Throwable) {}
            }
            return b
        }

        /** the trash icon for the Clear pill. */
        private val TrashRes get() = com.bolt.browser.R.drawable.ic_trash
        private fun resourcesCompat(res: Int): android.graphics.drawable.Drawable? =
                try { androidx.core.content.ContextCompat.getDrawable(a, res) }
                catch (t: Throwable) { null }

        /** v1.4.37-beta113 (P3) — position the animated coral pill on its
         *  half (true = TinyASR/left, false = System/right). */
        private fun positionCoralPill(tinySide: Boolean) {
            try {
                val pill = coralPill ?: return
                val parent = pill.parent as? android.view.View ?: return
                val halfW = parent.width / 2
                val w = pill.layoutParams.width.takeIf { it > 0 } ?: (halfW - Fx.dp(a, 6))
                val target = if (tinySide) Fx.dp(a, 3) else halfW + Fx.dp(a, 3)
                if (pill.width == 0) {
                    val lp = pill.layoutParams
                    lp.width = w
                    pill.layoutParams = lp
                }
                // v1.4.37-beta115 (P1.4): the pill GLIDES to its half (the
                // Motion tier scales it; Off lands directly) — beta113/114
                // hard-set translationX after cancelling the animator, so
                // the "animated pill" was a comment that lied.
                val ms = com.bolt.browser.util.Motion.ms(a, 170L)
                if (ms <= 0L || pill.width == 0) {
                    pill.animate().cancel()
                    pill.translationX = target.toFloat()
                } else {
                    pill.animate().translationX(target.toFloat())
                            .setDuration(ms)
                            .setInterpolator(android.view.animation.DecelerateInterpolator())
                            .start()
                }
            } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta115 (P1.1) — the ACTIVE engine's own detail line (the
         *  label detail moved OFF the pills: "Offline · <size> · downloaded
         *  | not downloaded" / "Built-in speech · 0 MB"). */
        private fun refreshEngineDetail() {
            try {
                val d = engineDetail ?: return
                d.text = if (TinyAsr.isActive(a)) {
                    if (TinyAsr.ready(a)) "Offline · " + TinyAsr.totalLabel() + " · downloaded"
                    else "Offline · " + TinyAsr.totalLabel() + " · not downloaded"
                } else "Built-in speech · 0 MB"
            } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta115 (P1.3) — THE GLASS BACKDROP (the house pipeline):
         *  the activity's own decor snapshot, downsampled to 1/6 and
         *  StackBlurred (the WallpaperStyle path's own helper, radius 3 on
         *  the small bitmap — cheap on a G80), stretched under the
         *  translucent fill so the page reads through the sheet. Cached
         *  per show (never recomputed mid-session); any failure falls back
         *  to the plain translucent fill (the beta114 surface). */
        private fun glassBackdrop(): android.graphics.drawable.BitmapDrawable? {
            try {
                if (glassCache != null) {
                    return android.graphics.drawable.BitmapDrawable(a.resources, glassCache)
                }
                val decor = a.window?.decorView ?: return null
                decor.setDrawingCacheEnabled(true)
                val shot = try { decor.drawingCache } catch (t: Throwable) { null }
                if (shot == null || shot.width <= 0) return null
                val w = shot.width / 6
                val h = shot.height / 6
                if (w <= 0 || h <= 0) return null
                val small = android.graphics.Bitmap.createScaledBitmap(shot, w, h, true)
                val blurred = com.bolt.browser.util.StackBlur.blur(small, 3)
                glassCache = blurred
                return android.graphics.drawable.BitmapDrawable(a.resources, blurred)
            } catch (t: Throwable) {
                return null
            }
        }

        /** v1.4.37-beta113 (P3) — the selector's answer: tiny=true routes the
         *  TinyASR lane (its download state if the engine is missing),
         *  false routes the System speech lane (its consent gate). */
        private fun selectEngine(tiny: Boolean) {
            if (tiny) {
                if (!TinyAsr.isActive(a)) TinyAsr.setActive(a, true)
                stopSys()
                positionCoralPill(true)
                editing = false; paused = false
                refreshEngineDetail()
                try {
                    com.bolt.browser.util.Diag.log(a, "voice selector active=tinyasr")
                } catch (ignored: Throwable) {}
                startTiny()
            } else {
                // v1.4.37-beta114 (P1): persist the System choice symmetrically
                // — beta113 moved the pill without writing voiceBackend, so the
                // pill and the engine state DIVERGED (the pill said System,
                // start() ran TinyASR, and the pill could never come back).
                if (TinyAsr.isActive(a)) TinyAsr.setActive(a, false)
                stopTinyLane()
                positionCoralPill(false)
                editing = false; paused = false
                refreshEngineDetail()
                try {
                    com.bolt.browser.util.Diag.log(a, "voice selector active=system")
                } catch (ignored: Throwable) {}
                if (!Prefs.get(a).b("voiceSysConsent", false)) {
                    VoiceSearch.askOnlineConsent(a, Runnable { runOnlineLane() })
                } else runOnlineLane()
            }
        }

        /** v1.4.37-beta113 (P3) — the live status pill + its states. */
        private fun setPill(state: String) {
            val box = pillWrap ?: return
            val txt = pillLabel ?: return
            try {
                when (state) {
                    "listening" -> {
                        txt.text = "Listening..."
                        txt.setTextColor(0xFFF2957A.toInt())
                        pillDot?.visibility = android.view.View.VISIBLE
                    }
                    "paused" -> {
                        txt.text = "Paused"
                        txt.setTextColor(0xFF9FA3B0.toInt())
                        pillDot?.visibility = android.view.View.INVISIBLE
                    }
                    else -> {
                        txt.text = state
                        txt.setTextColor(0xFF9FA3B0.toInt())
                        pillDot?.visibility = android.view.View.INVISIBLE
                    }
                }
            } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta113 (P3) — THE PAUSE TOGGLE (the coral mic): pauses
         *  the recognition WITHOUT discarding the transcript; resume
         *  CONTINUES it (the TinyASR lane re-arms with its committed text
         *  as the resume prefix; the System lane re-starts listening).
         *  v1.4.37-beta113 (P3, zai-B review fix): while the transcript is
         *  in the edit mode the mic is the edit door's EXIT, never a
         *  listening toggle — resuming the engine under an open editor
         *  would let live partials clobber the user's in-progress edits
         *  (and the System lane's onResults could deliver the ENGINE's
         *  text, discarding the open edit session). The exit stays
         *  PAUSED; the edited text becomes the TinyASR resume prefix, so
         *  a resumed session continues FROM the user's words. */
        private fun togglePause() {
            if (delivered) return
            if (editing) {
                editing = false
                try {
                    val t = status.text.toString().trim()
                    tinyCommitted.setLength(0)
                    if (t.isNotEmpty()) tinyCommitted.append(t)
                    resumePrefix = t
                    status.isFocusableInTouchMode = false
                    status.isFocusable = false
                    status.isCursorVisible = false
                    val imm = a.getSystemService(Context.INPUT_METHOD_SERVICE)
                            as android.view.inputmethod.InputMethodManager
                    imm.hideSoftInputFromWindow(status.windowToken, 0)
                } catch (ignored: Throwable) {}
                micCaption?.text = "Tap to resume"
                setPill("paused")
                return
            }
            if (!paused) {
                paused = true
                micCaption?.text = "Tap to resume"
                setPill("paused")
                try {
                    if (tinyCapture != null) {
                        val keep = tinyCommitted.toString()
                        resumePrefix = keep
                        stopTinyLane()
                    } else {
                        sysSr?.stopListening()
                    }
                } catch (ignored: Throwable) {}
            } else {
                paused = false
                micCaption?.text = "Tap to pause"
                setPill("listening")
                try {
                    if (tinyWants || TinyAsr.isActive(a)) {
                        if (tinyCapture == null) startTiny()   // applies resumePrefix
                    } else sysSr?.startListening(lastSysIntent)
                } catch (ignored: Throwable) {}
            }
        }

        /** v1.4.37-beta113 (P3) — the edit door: a tap on the transcript
         *  pauses the recognition and turns the text editable; Done
         *  delivers the EDITED text. */
        private fun enterEditing() {
            editing = true
            paused = true
            micCaption?.text = "Tap to resume"
            setPill("Editing")
            try {
                if (tinyCapture != null) {
                    resumePrefix = tinyCommitted.toString()
                    stopTinyLane()
                } else sysSr?.stopListening()
            } catch (ignored: Throwable) {}
            try {
                status.isFocusableInTouchMode = true
                status.isFocusable = true
                status.isCursorVisible = true
                status.requestFocus()
                val imm = a.getSystemService(Context.INPUT_METHOD_SERVICE)
                        as android.view.inputmethod.InputMethodManager
                imm.showSoftInput(status, 0)
            } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta113 (P3) — the blinking caret: while listening (not
         *  paused, not editing) the live transcript carries a soft blue-grey
         *  "|" after the latest word, blinking ~2Hz. */
        private val caretTick = object : Runnable {
            override fun run() {
                try {
                    if (delivered || paused || editing || !dlg.isShowing) return
                    caretOn = !caretOn
                    val cur = status.text.toString()
                    val base = cur.trimEnd('|')
                    if (base.isEmpty()) return
                    val span = android.text.SpannableString(base + if (caretOn) "|" else "")
                    if (caretOn) span.setSpan(
                            android.text.style.ForegroundColorSpan(0xFFB8C0D4.toInt()),
                            base.length, base.length + 1,
                            android.text.Spannable.SPAN_EXCLUSIVE_EXCLUSIVE)
                    status.text = span
                } catch (ignored: Throwable) {}
                main.postDelayed(this, 530L)
            }
        }
        private fun startCaret() {
            try { main.postDelayed(caretTick, 530L) } catch (ignored: Throwable) {}
        }

        /** THE LADDER, CHOOSER-AWARE (v1.4.37-beta26 P4): the engine
         *  pref routes first — "bolt" skips the system tier, "google" and
         *  "phone" pin their own service — and "auto" (the default) keeps
         *  the beta22 ladder: the phone's offline engine, Tier B behind. */
        private fun start() {
            val eng = try { Prefs.get(a).voiceEngine() } catch (t: Throwable) { "auto" }
            sessionStartMs = android.os.SystemClock.elapsedRealtime()
            liveStamped = false
            try {
                com.bolt.browser.util.Diag.log(a, "voice tier start engine=" + eng)
            } catch (ignored: Throwable) {}
            sysRetries = 0
            resetLiveMemory()
            if (TinyAsr.isActive(a)) { startTiny(); return }
            when (eng) {
                // v1.4.37-beta113 (P2): the moonshine lane is RETIRED —
                // "bolt" (the old moonshine pin) falls to the TinyASR offer.
                "bolt" -> showTinyDownloadState()
                "online" -> {
                    if (!Prefs.get(a).b("voiceSysConsent", false)) {
                        VoiceSearch.askOnlineConsent(a, Runnable { runOnlineLane() })
                    } else {
                        runOnlineLane()
                    }
                }
                "google" -> startSys(2)
                "phone" -> startSys(1)
                else -> if (sysAvailable(a)) startSys(0) else showTinyDownloadState()
            }
        }

        /** v1.4.37-beta110 (P4.1) — THE SYSTEM (ONLINE) LANE (kind 3): plain
         *  SpeechRecognizer with partials + rms, en-US default, no offline
         *  preference, no model on disk. */
        private fun runOnlineLane() {
            try {
                stopSys()
                stopTinyLane()
                sysPartials = 0
                sysRms = 0
                sysRetries = 0
                resetLiveMemory()
                status.text = "Listening…"
                sub.text = "System speech — 0 MB, partials as you speak"
                startSys(3)
            } catch (ignored: Throwable) {}
        }

        // ---- TIER A: the system engine (kind 0 = offline preferred, the
        // ladder default; kind 1 = the phone's own service as shipped,
        // online allowed; kind 2 = Google's recognition service) ----

        private fun startSys(kind: Int) {
            cancelSysStopTimer()
            sysKind = kind
            sysStopping = false
            lastSysText = null
            wantsWasm = false
            resetLiveMemory()
            sub.text = when (kind) {
                1 -> "Phone's built-in engine"
                2 -> "Google voice engine"
                3 -> "System speech — the phone's service, 0 MB"
                else -> if (Build.VERSION.SDK_INT >= 31)
                    "System on-device engine" else "System engine (offline preferred)"
            }
            try {
                // v1.4.37-beta26 (P4) — THE ENGINE KIND: kind 2 pins
                // Google's own recognition service inside Bolt's card
                // (the quicksearchbox component; where the Google app
                // is absent the component form dies at bind — the plain
                // service takes over, which on most phones IS Google's);
                // kind 1 keeps the phone's OEM service as shipped (the
                // online-capable default, no offline preference); kind 0
                // is the ladder's offline-preferred default.
                val sr = when (kind) {
                    2 -> {
                        val comp = android.content.ComponentName(
                            "com.google.android.googlequicksearchbox",
                            "com.google.android.voicesearch.service.GoogleRecognitionService")
                        try {
                            SpeechRecognizer.createSpeechRecognizer(a, comp)
                        } catch (t: Throwable) {
                            SpeechRecognizer.createSpeechRecognizer(a)
                        }
                    }
                    1 -> SpeechRecognizer.createSpeechRecognizer(a)
                    3 -> SpeechRecognizer.createSpeechRecognizer(a)
                    else -> if (Build.VERSION.SDK_INT >= 31)
                        SpeechRecognizer.createOnDeviceSpeechRecognizer(a)
                    else SpeechRecognizer.createSpeechRecognizer(a)
                }
                sysSr = sr
                sr.setRecognitionListener(object : RecognitionListener {
                    override fun onRmsChanged(rmsdB: Float) {
                        if (kind == 3) sysRms++
                        wave(((rmsdB.coerceIn(0f, 12f)) / 12f))
                    }
                    override fun onPartialResults(partial: android.os.Bundle?) {
                        val ps = partial?.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION)
                        if (!ps.isNullOrEmpty() && ps[0].isNotBlank()) {
                            if (kind == 3) sysPartials++
                            stampLive("sys")
                            lastSysText = ps[0]
                            sysRetries = 0
                            status.text = ps[0]
                        }
                    }
                    override fun onResults(results: android.os.Bundle?) {
                        cancelSysStopTimer()
                        val wasStopping = sysStopping
                        sysStopping = false
                        val rs = results?.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION)
                        val said = rs?.firstOrNull { it.isNotBlank() }?.trim()
                        if (!said.isNullOrEmpty()) {
                            deliver(said)
                        } else {
                            val live = lastSysText
                            if (wasStopping && !live.isNullOrBlank()) deliver(live, "live")
                            else sysNoMatch()
                        }
                    }
                    override fun onError(err: Int) {
                        cancelSysStopTimer()
                        val wasStopping = sysStopping
                        sysStopping = false
                        stopSys()
                        if (wasStopping) {
                            val live = lastSysText
                            if (!live.isNullOrBlank()) deliver(live, "live")
                            else sysNoMatch()
                        } else if (err == SpeechRecognizer.ERROR_NO_MATCH
                                || err == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
                            sysNoMatch()
                        } else {
                            tierAFailed("sys-$err")
                        }
                    }
                    override fun onReadyForSpeech(p: android.os.Bundle?) {}
                    override fun onBeginningOfSpeech() {}
                    override fun onEndOfSpeech() {
                        if (!sysStopping) status.text = "Decoding…"
                    }
                    override fun onEvent(e: Int, b: android.os.Bundle?) {}
                    override fun onBufferReceived(b: ByteArray?) {}
                })
                val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                    RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
                if (kind == 0 && Build.VERSION.SDK_INT >= 23) {
                    i.putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                }
                if (kind == 3) {
                    // v1.4.37-beta110 (P4.1): System (online), en-US default
                    i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US")
                }
                // v1.4.37-beta113 (P3): the intent rides a field so the
                // pause/resume toggle can re-startListening verbatim.
                lastSysIntent = i
                sr.startListening(i)
                // Tier A is a black box with no progress: fall to Tier B
                // when nothing at all arrives (no partial, no result)
                // within 8 s — the user is talking into a dead engine.
                main.postDelayed({
                    if (sysSr != null && !delivered && !wantsWasm &&
                            !sysStopping && lastSysText == null)
                        tierAFailed("silent")
                }, 8000L)
            } catch (t: Throwable) {
                tierAFailed("sys-throw")
            }
        }

        private var wantsWasm = false

        /** v1.4.37-beta37 (P7) — the last non-blank live caption (the
         *  best-result commit's memory; retired at every deliver). */
        @Volatile private var bestLiveSaid: String? = null

        /** v1.4.37-beta111 (P3) — THE STALE-CAPTION KILL: every session
         *  (re)start clears the live-caption memory, so a retry or a
         *  fallback inside the same overlay can never commit the previous
         *  utterance's caption. deliver() still clears it as the belt. */
        private fun resetLiveMemory() {
            bestLiveSaid = null
        }

        /** Tier A failed: Tier B silently when the model is already on
         *  disk (the user only ever sees one overlay), else the honest
         *  download state. */
        private fun tierAFailed(why: String) {
            cancelSysStopTimer()
            sysStopping = false
            val wasOnline = sysKind == 3
            lastSysText = null
            stopSys()
            // v1.4.37-beta110 (P4.1): an unavailable online service is named
            // honestly and the local engines are offered (never a silent
            // full — and never a fake "online" label on a dead lane).
            if (wasOnline) {
                try {
                    com.bolt.browser.util.Diag.log(a, "voice engine=system unavailable=1 reason=" + why)
                    // v1.4.37-beta112 (P7) — THE ACTIONABLE FAILURE: the old
                    // bare toast named nothing; the notice sheet names the
                    // missing service, states the online verdict (no honest
                    // keyless cloud STT exists — every candidate needs an app
                    // key or a user account; the Web Speech API is absent from
                    // WebView), and offers the LOCAL engines one tap away
                    // (the owner's device: sys-3/sys-13, the phone's speech
                    // service never produces audio).
                    com.bolt.browser.util.Diag.log(a, "voice sys fail sheet=1 reason=" + why)
                } catch (ignored: Throwable) {}
                try {
                    com.bolt.browser.util.Ui.noticeSheet(a,
                            "System speech unavailable",
                            "The phone's own speech service did not answer (reason "
                                    + why + "). There is no honest free online engine "
                                    + "to fall back to — every keyless-looking cloud "
                                    + "candidate needs an app key or a user account, "
                                    + "and the Web Speech API does not exist in "
                                    + "WebView. The local engine is the fallback: "
                                    + "TinyASR downloads once and runs on this "
                                    + "phone (Settings > Voice models).",
                            "Open local engines") {
                        val i = android.content.Intent(a,
                                com.bolt.browser.ui.SettingsItemsActivity::class.java)
                        i.putExtra(com.bolt.browser.ui.DeepSettingsActivity.CAT, "advanced")
                        i.putExtra("pick", "voice_models")
                        a.startActivity(i)
                    }
                } catch (ignored: Throwable) {}
            }
            // v1.4.37-beta113 (P2): the moonshine lane is retired — the
            // dead system lane falls to the TinyASR offer (beta112's
            // actionable sheet already names it for the sys-3/sys-13 case).
            // v1.4.37-beta114 (P1): the fall HONORS the model now — when
            // TinyASR is already on disk the stale download offer was the
            // owner's continuity break (a "Download" state over a ready
            // engine); it starts instead.
            if (TinyAsr.ready(a)) startTiny() else showTinyDownloadState()
        }

        /** v1.4.37-beta105 (P1) — cancel the post-Done result timer. */
        private fun cancelSysStopTimer() {
            val r = sysStopTimer
            sysStopTimer = null
            if (r != null) try { main.removeCallbacks(r) } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta105 (P1) — TIER A NO-MATCH: the user said nothing
         *  (or the engine timed out). Stay on the phone's own engine with
         *  an honest retry — the beta104 path dumped the user into the
         *  on-device download offer after one quiet moment. Two misses in
         *  a row fall through to the ordinary ladder.
         */
        private fun sysNoMatch() {
            cancelSysStopTimer()
            stopSys()
            if (delivered) return
            if (sysRetries < 2) {
                sysRetries++
                status.text = "Didn't catch that"
                sub.text = "Tap Done and speak again"
                main.postDelayed({
                    try {
                        if (!delivered && sysSr == null) startSys(sysKind)
                    } catch (ignored: Throwable) {}
                }, 350L)
            } else {
                tierAFailed("no-match")
            }
        }

        /** v1.4.37-beta105 (P1) — TIER A'S DONE/SONG: stop the recognizer and
         *  wait for its final result; a 2.5 s watchdog commits the best
         *  live partial (or retries honestly) so a stuck engine can never
         *  leave the card frozen.
         */
        private fun finishSys() {
            val sr = sysSr ?: run { close(); return }
            if (sysStopping) return
            sysStopping = true
            status.text = if (asSong) "Finding the song…" else "Decoding…"
            try {
                sr.stopListening()
            } catch (t: Throwable) {
                sysStopping = false
                val live = lastSysText
                if (!live.isNullOrBlank()) deliver(live, "live") else sysNoMatch()
                return
            }
            val r = Runnable {
                if (delivered || !sysStopping) return@Runnable
                sysStopping = false
                val live = lastSysText
                if (!live.isNullOrBlank()) deliver(live, "live") else sysNoMatch()
            }
            sysStopTimer = r
            main.postDelayed(r, 2500L)
        }

        /** v1.4.37-beta105 (P1) — THE ONE COMMIT DOOR for Done and the Song
         *  chip: finalize the WASM capture when it owns the mic, stop the
         *  system recognizer when Tier A owns it, else just close.
         */
        private fun commitNow() {
            // v1.4.37-beta113 (P3) — THE EDIT DOOR: an edited transcript is
            // what the user meant — deliver the EditText's own text, never
            // the engine's last partial.
            if (editing) {
                val t = status.text.toString().trim()
                if (t.isEmpty()) close() else deliver(t, "edited")
                return
            }
            if (tinyCapture != null) stopAndDecodeTiny()
            else if (sysSr != null) finishSys()
            else close()
        }

        private fun stopSys() {
            try { sysSr?.stopListening() } catch (ignored: Throwable) {}
            try { sysSr?.cancel() } catch (ignored: Throwable) {}
            try { sysSr?.destroy() } catch (ignored: Throwable) {}
            sysSr = null
        }

        // ------------------------------------------------------------------
        // v1.4.37-beta113 (P2) — THE MOONSHINE LANE IS RETIRED. The owner:
        // "the base one is too unusably slow and the Moonshine fast one is
        // about as accurate as TinyASR. So remove the Moonshines fully and
        // keep TinyASR or System only. One of the Moonshine ones corrupted
        // too." TIER B (startWasm / stopAndDecode / showDownloadState / the
        // VoiceWasm.Capture lane) is DELETED, not disabled — no path can
        // invoke it. The engines are TinyASR (default, on-device) and the
        // System speech service (the phone's own recognizer).
        // ------------------------------------------------------------------

        // ---- TIER C: the on-device TinyASR streaming engine (P3) ----

        /** stop the TinyASR capture + free its session (never leaves a
         *  session or the 33 MB model resident after a card closes). */
        private fun stopTinyLane() {
            tinyWants = false
            tinyGen++
            try { tinyCapture?.cancel() } catch (ignored: Throwable) {}
            tinyCapture = null
            val s = tinySession
            tinySession = 0L
            if (s != 0L) {
                try { TinyAsr.Engine.abort(s) } catch (ignored: Throwable) {}
            }
            try { TinyAsr.Engine.unload() } catch (ignored: Throwable) {}
            tinyPartial = ""
        }

        private fun applyTinyEvents(ev: TinyAsr.ParsedEvents) {
            if (ev.commit.isNotBlank()) {
                if (tinyCommitted.isNotEmpty()) tinyCommitted.append(' ')
                tinyCommitted.append(ev.commit)
            }
            if (ev.replace != null) {
                tinyCommitted.setLength(0)
                tinyCommitted.append(ev.replace)
            }
            if (ev.partialEvents > 0) tinyPartials += ev.partialEvents
            // v1.4.37-beta112 (P1, qwen) — THE STALE-PARTIAL KILL (the live
            // doubling root): upstream display() emits an EMPTY partial once
            // a sentence freezes (session.rs: open drained -> the display key
            // changes -> Partial{open:[],tail:[]}). Assign the partial
            // UNCONDITIONALLY when the batch carries partial events so the
            // empty one clears the old full-sentence partial. The beta111
            // `isNotEmpty` guard kept the stale partial, so buildTinyLive =
            // committed + stale partial = the owner's doubled sentence.
            if (ev.partialEvents > 0) {
                tinyPartial = ev.partial
            } else if (ev.commit.isNotBlank() || ev.replace != null) {
                // belt: a commit/replace batch with no partial event — the
                // frozen words left the open region, so the old partial is
                // stale (upstream always re-displays after a freeze).
                tinyPartial = ""
            }
        }

        private fun buildTinyLive(): String {
            val c = tinyCommitted.toString().trim()
            val p = tinyPartial.trim()
            return when {
                c.isEmpty() -> p
                p.isEmpty() -> c
                else -> "$c $p"
            }
        }

        /** live word-by-word partials + commits from session_push. */
        private fun handleTinyJson(json: String) {
            try {
                val ev = TinyAsr.parseEvents(json)
                applyTinyEvents(ev)
                val live = buildTinyLive()
                if (live.isNotBlank()) {
                    stampLive("tinyasr")
                    bestLiveSaid = live
                    if (status.text.toString() != live) status.text = live
                    // v1.4.37-beta114 (P4) — THE LIVE-LINE: the streaming
                    // events render in the transcript card WHILE speaking
                    // (the owner: "only loads up in the search bar after I am
                    // completely done speaking, so it is not live"). Privacy
                    // law: word COUNTS only — never the utterance text.
                    try {
                        com.bolt.browser.util.Diag.log(a, "voice live update words="
                                + TinyAsr.wordCount(live))
                    } catch (ignored: Throwable) {}
                }
            } catch (ignored: Throwable) {}
        }

        private fun startTiny() {
            // v1.4.37-beta116 (P3) — THE COMPRESSION CYCLE'S QUICK EXTRACT:
            // the archive (the gz's) is the at-rest truth; when the working
            // copies are gone (fresh open, close-evict, Android's own cache
            // reclaim) they gunzip right here — the owner's "extract quickly
            // right when I open voice search" — then the lane arms. Only a
            // missing ARCHIVE falls to the download offer.
            if (!TinyAsr.ready(a)) {
                if (TinyAsr.archiveReady(a)) {
                    try {
                        sub.text = "Preparing the offline engine…"
                        done.isEnabled = false
                    } catch (ignored: Throwable) {}
                    Thread({
                        val ms = TinyAsr.extractIfNeeded(a)
                        main.post {
                            if (delivered) return@post
                            if (ms >= 0L) startTiny()
                            else showTinyDownloadState()
                        }
                    }, "bolt-tinyasr-extract").start()
                    return
                }
                showTinyDownloadState(); return
            }
            tinyWants = true
            resetLiveMemory()
            val gen = ++tinyGen
            sub.text = "On-device TinyASR engine (en · streaming)"
            status.text = "Listening…"
            try { song.visibility = android.view.View.VISIBLE } catch (ignored: Throwable) {}
            tinyCommitted.setLength(0)
            tinyPartial = ""
            tinyPartials = 0
            // v1.4.37-beta113 (P3): a resumed session continues its transcript
            resumePrefix?.let { tinyCommitted.append(it) }
            resumePrefix = null
            try {
                TinyAsr.Engine.startSession(a, TinyAsr.LANG, 4, 1) { session, err ->
                    main.post {
                        if (delivered || gen != tinyGen) {
                            if (session != 0L) try { TinyAsr.Engine.abort(session) } catch (ignored: Throwable) {}
                            return@post
                        }
                        if (session == 0L || err != null) {
                            status.text = "TinyASR engine failed"
                            sub.text = (err ?: "load").take(70) + " — try again"
                            done.isEnabled = true
                            return@post
                        }
                        tinySession = session
                        val cap = TinyAsr.Capture(
                            { lvl -> main.post { wave(lvl) } },
                            { f, n ->
                                TinyAsr.Engine.push(session, f, n) { json ->
                                    if (!json.isNullOrBlank()) {
                                        main.post {
                                            if (!delivered && gen == tinyGen) handleTinyJson(json)
                                        }
                                    }
                                }
                            },
                            {
                                main.post {
                                    try {
                                        if (!delivered && gen == tinyGen && tinyCapture != null)
                                            stopAndDecodeTiny()
                                    } catch (ignored: Throwable) {}
                                }
                            }
                        )
                        tinyCapture = cap
                        if (!cap.start(a)) {
                            tinyCapture = null
                            tinySession = 0L
                            TinyAsr.Engine.abort(session)
                            status.text = "Microphone unavailable"
                            sub.text = "Another app may be recording"
                            done.isEnabled = false
                            return@post
                        }
                        done.isEnabled = true
                    }
                }
            } catch (t: Throwable) {
                status.text = "TinyASR engine failed"
                sub.text = "Tap the mic and try again"
                done.isEnabled = true
            }
        }

        private fun stopAndDecodeTiny() {
            val cap = tinyCapture ?: run { close(); return }
            tinyCapture = null
            val gen = tinyGen
            val session = tinySession
            tinySession = 0L
            status.text = if (asSong) "Finding the song…" else "Decoding…"
            done.isEnabled = false
            Thread({
                try { cap.stop() } catch (ignored: Throwable) {}
                TinyAsr.Engine.finish(session) { json ->
                    main.post {
                        if (delivered || gen != tinyGen) return@post
                        val ev = TinyAsr.parseEvents(json)
                        // v1.4.37-beta112 (P1, qwen) — THE TRUE v10 FINISH
                        // CONTRACT (pinned upstream tinyasr.h + session.rs
                        // finish_here at c2e03f26): finish COMMITS the
                        // still-open trailing words; it does NOT re-emit the
                        // whole utterance. `replace` fires ONLY when tinypar
                        // is loaded — Bolt never loads it. The beta110 reset
                        // threw away the streamed sentence (the owner's
                        // commits=43 words=0), forcing the doubled live
                        // fallback. Keep the streamed commits; finish events
                        // APPEND (applyTinyEvents honors replace if present).
                        val streamed = tinyCommitted.length
                        applyTinyEvents(ev)
                        val finishMode = if (ev.replace != null) "replace" else "append"
                        var finalText = buildTinyLive().trim()
                        try {
                            com.bolt.browser.util.Diag.log(a, "voice tinyasr finish mode="
                                    + finishMode + " commits=" + streamed
                                    + " words=" + TinyAsr.wordCount(finalText)
                                    + " raw=" + TinyAsr.eventShape(json))
                        } catch (ignored: Throwable) {}
                        // P3.2 belt (kept): collapse a near-duplicate pair if
                        // one ever arrives (the root fix is the stale-partial
                        // kill + additive finish above).
                        val deduped = TinyAsr.dedupeHalves(finalText)
                        if (deduped != null) {
                            finalText = deduped
                            try {
                                com.bolt.browser.util.Diag.log(a, "voice dedupe fired=1")
                            } catch (ignored: Throwable) {}
                        }
                        val words = TinyAsr.wordCount(finalText)
                        try {
                            com.bolt.browser.util.Diag.log(a,
                                "voice engine=tinyasr stream=1 partials=" + tinyPartials
                                        + " finalWords=" + words + " spectrum="
                                        + (if (waveView != null) 1 else 0))
                        } catch (ignored: Throwable) {}
                        if (finalText.isNotBlank()) {
                            deliver(finalText, "final")
                        } else {
                            val live = bestLiveSaid
                            if (!live.isNullOrBlank()) {
                                deliver(live, "live")
                            } else {
                                status.text = "Didn't catch that"
                                sub.text = "Tap the mic and speak again"
                                done.isEnabled = true
                                startTiny()
                            }
                        }
                    }
                }
            }, "bolt-tinyasr-decode").start()
        }

        private fun showTinyDownloadState() {
            try { com.bolt.browser.util.Diag.log(a, "voice tinyasr download-offer") }
            catch (ignored: Throwable) {}
            try { song.visibility = android.view.View.GONE } catch (ignored: Throwable) {}
            status.text = "TinyASR English"
            // zai review fix: the `+` cannot START a line outside parens in
            // Kotlin (Unresolved reference) — the concatenation is wrapped.
            sub.text = ("Download " + TinyAsr.totalLabel()
                    + (if (TinyAsr.keepModels(a)) ""
                       else " · not kept after close (Settings > Voice models to keep)"))
            done.text = "Download"
            done.isEnabled = true
            // v1.4.37-beta113 (P2): the "Use built-in voice instead" pill
            // is RETIRED (the owner named it) — the System speech choice
            // lives on the P113 selector capsule + the settings sheet.
            done.setOnClickListener {
                val metered = try {
                    val cm = a.getSystemService(Context.CONNECTIVITY_SERVICE)
                            as android.net.ConnectivityManager
                    cm.isActiveNetworkMetered
                } catch (t: Throwable) { false }
                if (metered && !Prefs.get(a).b("tinyAsrMeteredOk", false)) {
                    sub.text = "Mobile data is on — download anyway?"
                    done.text = "Download now"
                    Prefs.get(a).set("tinyAsrMeteredOk", true)
                    return@setOnClickListener
                }
                done.isEnabled = false
                status.text = "Downloading…"
                sub.text = "0 %"
                Thread({
                    val ok = try {
                        TinyAsr.downloadBlocking(a) { p ->
                            main.post { sub.text = "$p %" }
                        }
                    } catch (t: Throwable) { false }
                    main.post {
                        if (delivered) return@post
                        if (ok) {
                            status.text = "TinyASR ready"
                            sub.text = "On-device TinyASR engine (en · streaming)"
                            done.text = "Done"
                            done.setOnClickListener { commitNow() }
                            // v1.4.37-beta114 (P1.3): the download's finish
                            // marks TinyASR ACTIVE + re-renders the selector so
                            // the coral pill sits on the TinyASR half over the
                            // freshly-installed engine.
                            try {
                                if (!TinyAsr.isActive(a)) TinyAsr.setActive(a, true)
                                positionCoralPill(true)
                                refreshEngineDetail()
                                com.bolt.browser.util.Diag.log(a,
                                        "voice selector active=tinyasr")
                            } catch (ignored: Throwable) {}
                            startTiny()
                        } else {
                            status.text = "Download failed"
                            sub.text = "Check the connection and try again"
                            done.text = "Retry"
                            done.isEnabled = true
                            done.setOnClickListener { showTinyDownloadState() }
                        }
                    }
                }, "bolt-tinyasr-model").start()
            }
        }

        private fun deliver(said: String) { deliver(said, "final") }

        private fun deliver(said: String, src: String) {
            if (delivered) return
            // v1.4.37-beta112 (P1, qwen) — THE BELT ON EVERY DOOR: the
            // bestLiveSaid fallback (tiny / wasm / sys) bypassed the
            // final-text dedupe, so a doubled live string could commit.
            // Collapse a near-duplicate pair HERE — the single commit door
            // for every lane (brief 1.3: dedupe on EVERY deliver path).
            var out = said.trim()
            val dd = TinyAsr.dedupeHalves(out)
            if (dd != null) {
                out = dd
                try {
                    com.bolt.browser.util.Diag.log(a, "voice dedupe fired=1 src=" + src)
                } catch (ignored: Throwable) {}
            }
            delivered = true
            if (sysKind == 3) {
                try {
                    com.bolt.browser.util.Diag.log(a, "voice engine=system stream=1 partials="
                            + sysPartials + " rms=" + sysRms)
                } catch (ignored: Throwable) {}
            }
            try {
                com.bolt.browser.util.Diag.log(a, "voice result=committed"
                        + " src=" + src + " len=" + out.length)
            } catch (ignored: Throwable) {}
            bestLiveSaid = null
            val song = asSong
            asSong = false
            try {
                if (song && onSong != null) onSong.accept(out)
                else onSaid.accept(out)
            } catch (ignored: Throwable) {}
            close()
        }

        private fun close() {
            // v1.4.37-beta115 (P1.4) — THE HOUSE MOTION BEAT on the exit:
            // the card rides down + fades (Motion-scaled; Off lands
            // directly), then the real dismiss — the same law the toast/
            // snackbar exit follows (Ui.java :615). The system-dismiss
            // paths (outside-tap/back) keep the native instant exit.
            if (exiting) return
            exiting = true
            delivered = true
            teardown()
            val outMs = try { com.bolt.browser.util.Motion.ms(a, 180L) } catch (t: Throwable) { 0L }
            val bodyView = try {
                (dlg.findViewById<android.view.View>(android.R.id.content)
                        as? android.view.ViewGroup)?.getChildAt(0)
            } catch (t: Throwable) { null }
            if (outMs > 0L && bodyView != null) {
                try {
                    bodyView.animate().translationY(Fx.dp(a, 24).toFloat())
                            .alpha(0f).setDuration(outMs)
                            .setInterpolator(android.view.animation.AccelerateInterpolator())
                            .withEndAction { try { dlg.dismiss() } catch (ignored: Throwable) {} }
                            .start()
                    return
                } catch (ignored: Throwable) {}
            }
            try { dlg.dismiss() } catch (ignored: Throwable) {}
        }

        private fun teardown() {
            try { main.removeCallbacks(caretTick) } catch (ignored: Throwable) {}
            paused = false
            editing = false
            stopSys()
            stopTinyLane()
            try { TinyAsr.Engine.unload() } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta23 (P1) — THE WAVE SPECTRUM DRIVER: every level
         *  sample (Tier A's onRmsChanged envelope / Tier B's capture
         *  RMS, 0..1) feeds the bars; the view owns its own animation
         *  loop while attached. */
        private fun wave(level: Float) {
            val w: WaveView = waveView ?: return
            try { w.setLevel(level.coerceIn(0f, 1f)) } catch (ignored: Throwable) {}
        }

        /**
         * v1.4.37-beta113 (P3) — THE GEMINI SPECTRUM: ~40 rounded-cap bars
         * MIRRORED above/below a 1px center hairline, a horizontal
         * blue-violet-coral-blue gradient, soft bloom behind the tall bars,
         * organic peaks in the center tapering to dots at the edges, driven
         * by the live mic level (the beta29 dancer engine is kept — this is
         * the restyle only; the lightning strike retired with the old card).
         */
        private class WaveView(ctx: Context) : View(ctx) {
            private val bars = 40
            private val heights = FloatArray(bars) { 0.05f }
            @Volatile private var level = 0f
            private var avgLevel = 0f
            private val paint = android.graphics.Paint(
                android.graphics.Paint.ANTI_ALIAS_FLAG)
            private val glow = android.graphics.Paint(
                android.graphics.Paint.ANTI_ALIAS_FLAG)
            private val line = android.graphics.Paint(
                android.graphics.Paint.ANTI_ALIAS_FLAG)
            private var grad: android.graphics.LinearGradient? = null

            init {
                paint.style = android.graphics.Paint.Style.FILL
                glow.style = android.graphics.Paint.Style.FILL
                line.style = android.graphics.Paint.Style.STROKE
                line.strokeWidth = 1f
            }

            fun setLevel(v: Float) {
                level = v
                try { postInvalidateOnAnimation() } catch (ignored: Throwable) {}
            }

            override fun onAttachedToWindow() {
                super.onAttachedToWindow()
                loop()
            }

            /** the self-driven frame loop (stops with detach — the
             *  dialog's dismissal tears the view off the tree). */
            private fun loop() {
                try { postInvalidateOnAnimation() } catch (ignored: Throwable) {}
            }

            override fun onDraw(canvas: android.graphics.Canvas) {
                try {
                    val w = width.toFloat()
                    val h = height.toFloat()
                    if (w <= 0f || h <= 0f) { loop(); return }
                    if (grad == null) {
                        // blue #5E94F5 -> violet #8378EC -> coral #F08A6E ->
                        // coral #F27B63 -> blue #6294F5
                        grad = android.graphics.LinearGradient(
                                0f, 0f, w, 0f,
                                intArrayOf(0xFF5E94F5.toInt(), 0xFF8378EC.toInt(),
                                        0xFFF08A6E.toInt(), 0xFFF27B63.toInt(),
                                        0xFF6294F5.toInt()),
                                floatArrayOf(0f, 0.35f, 0.55f, 0.75f, 1f),
                                android.graphics.Shader.TileMode.CLAMP)
                        paint.shader = grad
                    }
                    val t = android.os.SystemClock.uptimeMillis() / 1000f
                    val lv = level
                    avgLevel += (lv - avgLevel) * 0.08f
                    // the center hairline: #464A5C
                    line.color = 0xFF464A5C.toInt()
                    canvas.drawLine(0f, h / 2f, w, h / 2f, line)
                    val slot = w / bars
                    val bw = slot * 0.55f
                    val usable = h * 0.42f          // each half's reach
                    for (i in 0 until bars) {
                        val phase = i * 0.62f
                        // each bar chases its own dancer (the beta29 law):
                        // two out-of-phase sines — a spectrum, never one
                        // moving block
                        val dance = 0.5f + 0.5f *
                                kotlin.math.sin(t * 2.6f + phase)
                        val dance2 = 0.5f + 0.5f *
                                kotlin.math.sin(t * 4.1f + phase * 1.7f + 1.1f)
                        // organic peaks in the CENTER; the edges taper to dots
                        val centerBias = kotlin.math.sin(Math.PI * (i + 0.5) / bars).toFloat()
                        val target = if (lv > 0.012f) {
                            val amp = Math.pow(lv.toDouble(), 0.72).toFloat()
                            (0.30f + 0.70f * (0.35f * dance + 0.65f * dance2)) *
                                    (0.35f + 0.65f * centerBias) * amp
                        } else {
                            // the idle simmer: a low uneven breathing
                            0.05f + 0.05f * (0.5f + 0.5f *
                                    kotlin.math.sin(t * 1.3f + phase)) * centerBias
                        }
                        var cur = heights[i] + (target - heights[i]) * 0.38f
                        cur = cur.coerceIn(0.04f, 1f)
                        heights[i] = cur
                        val half = (cur * usable).coerceAtLeast(slot * 0.4f)
                        val top = h / 2f - half
                        val bot = h / 2f + half
                        val left = i * slot + (slot - bw) / 2f
                        // the soft bloom behind the tall bars
                        if (cur > 0.45f) {
                            glow.color = 0x2EF08A6E
                            canvas.drawRoundRect(left - bw * 0.5f, top - bw * 0.4f,
                                    left + bw * 1.5f, bot + bw * 0.4f,
                                    bw * 0.8f, bw * 0.8f, glow)
                        }
                        canvas.drawRoundRect(left, top, left + bw, bot,
                                bw / 2f, bw / 2f, paint)
                    }
                } catch (ignored: Throwable) {}
                loop()
            }
        }
    }
}
