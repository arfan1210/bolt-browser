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
        /** v1.4.37-beta29 (P2) — THE SONG CHIP: the music leg rides INSIDE
         *  the wave row (a compact round pill beside the spectrum) — see
         *  THE TIDY CARD note in show(). */
        private lateinit var song: android.widget.Button
        /** v1.4.37-beta28 (P2) — the built-in-engine choice (the ask-first
         *  law): a quiet pill shown only in the download state. */
        private lateinit var builtIn: android.widget.Button
        /** v1.4.37-beta39 (P4) — the tier chips (Fast/Accurate) on the
         *  card — the voice model's own visible tier choice. */
        private lateinit var tierFast: android.widget.Button
        private lateinit var tierAcc: android.widget.Button
        private lateinit var tierTiny: android.widget.Button
        // v1.4.37-beta109 (P3) — the TinyASR streaming lane
        private var tinyCapture: TinyAsr.Capture? = null
        private var tinySession = 0L
        private val tinyCommitted = StringBuilder()
        private var tinyPartial = ""
        private var tinyPartials = 0
        private var tinyWants = false
        private var tinyGen = 0

        /** v1.4.37-beta39 (P4) — a tier flip re-decides the whole state:
         *  the engine re-checks readiness for the NEW tier's set (a
         *  missing set re-opens the download offer for it; a ready one
         *  starts the engine lane). Runs on the UI thread (the chips are
         *  on it). */
        private fun redecideAfterTierFlip() {
            try {
                com.bolt.browser.util.Diag.log(a, "voice tier flip model="
                        + VoiceWasm.tier(a) + " backend="
                        + (if (TinyAsr.isActive(a)) "tinyasr" else "moonshine"))
            } catch (ignored: Throwable) {}
            try {
                cancelSysStopTimer()
                stopSys()
                try { capture?.cancel() } catch (ignored: Throwable) {}
                capture = null
                stopTinyLane()
                if (TinyAsr.isActive(a)) {
                    TinyAsr.releaseMoonshineHost()
                    if (TinyAsr.ready(a)) startTiny() else showTinyDownloadState()
                } else {
                    if (VoiceWasm.ready(a)) startWasm()
                    else showDownloadState()
                }
            } catch (ignored: Throwable) {}
        }
        private var sysSr: SpeechRecognizer? = null
        private var capture: VoiceWasm.Capture? = null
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
                val extra = if (lane == "wasm") {
                    " " + (try { com.bolt.browser.util.VoiceWasm.lane()
                        ?: "threads=?" } catch (t: Throwable) { "threads=?" })
                } else ""
                com.bolt.browser.util.Diag.log(a, "voice tier=$lane live ms=$ms$extra")
            } catch (ignored: Throwable) {}
        }

        fun show() {
            val body = LinearLayout(a)
            body.orientation = LinearLayout.VERTICAL
            body.setBackground(ZenTokens.pillBg(a))
            body.setPadding(Fx.dp(a, 26), Fx.dp(a, 26), Fx.dp(a, 26), Fx.dp(a, 18))
            body.layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)

            // v1.4.37-beta29 (P2) — THE TIDY CARD (the field report: "the
            // buttons on the voice option are not well organised/designed
            // and look out of place and ugly. Like the music, download
            // buttons don't fit in the wave box and come out"). THE LAWS:
            // (a) the Song action rides INSIDE the wave row — a compact
            //     44dp round chip at the spectrum's right end, beside the
            //     audio it acts on — not a cramped 26%-width pill in the
            //     action row;
            // (b) the action row carries exactly TWO pills everywhere
            //     (Cancel + Done/Download, equal weight) so labels never
            //     wrap, never overflow, and the card keeps one shape in
            //     every state;
            // (c) the download state swaps the SAME two-pill row's labels
            //     (Download) and adds the one full-width built-in choice
            //     above it — the card grows one row, nothing moves.
            val waveRow = LinearLayout(a)
            waveRow.orientation = LinearLayout.HORIZONTAL
            waveRow.gravity = Gravity.CENTER_VERTICAL
            val wrlp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Fx.dp(a, 96))
            wrlp.bottomMargin = Fx.dp(a, 14)
            val mic = ImageView(a)
            mic.setImageResource(com.bolt.browser.R.drawable.ic_mic)
            mic.setColorFilter(Fx.accent(a))
            val mlp2 = LinearLayout.LayoutParams(Fx.dp(a, 26), Fx.dp(a, 26))
            mlp2.marginEnd = Fx.dp(a, 14)
            waveRow.addView(mic, mlp2)
            val wave = WaveView(a)
            waveView = wave
            waveRow.addView(wave, LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.MATCH_PARENT, 1f))
            // v1.4.37-beta28 (P2) was a "\u266A Song" pill shoehorned into
            // the action row at weight 0.72 — the music leg's new home is
            // HERE: one 44dp round chip, one glyph, always where the audio
            // is. The tap keeps its meaning: the next decode routes to the
            // music search (asSong).
            song = Ui.quiet(a, "\u266A")
            song.textSize = 18f
            try { song.contentDescription = "Search song" } catch (ignored: Throwable) {}
            song.setPadding(0, 0, 0, 0)
            val snlp = LinearLayout.LayoutParams(Fx.dp(a, 44), Fx.dp(a, 44))
            snlp.marginStart = Fx.dp(a, 10)
            song.setOnClickListener {
                asSong = true
                commitNow()
            }
            waveRow.addView(song, snlp)
            body.addView(waveRow, wrlp)

            // the status line (live partials land here)
            status = TextView(a)
            status.text = "Listening…"
            status.textSize = 17f
            status.typeface = Ui.medium()
            status.setTextColor(Fx.txt(a))
            status.gravity = Gravity.CENTER
            val slp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            body.addView(status, slp)

            // the engine line
            sub = TextView(a)
            sub.text = "On-device"
            sub.textSize = 13f
            sub.setTextColor(Fx.dim(a))
            sub.gravity = Gravity.CENTER
            val ubp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            ubp.topMargin = Fx.dp(a, 4)
            ubp.bottomMargin = Fx.dp(a, 16)
            body.addView(sub, ubp)

            // v1.4.37-beta39 (P4) — THE TIER ROW (the brain's fast-tier
            // ask, landed as a visible choice on the card itself): Fast
            // (moonshine-tiny, ~32 MB, ~2x faster decode — the slow-device
            // tier the Helio-G70 field report needs) vs Accurate
            // (moonshine-base, ~67 MB — the beta31 quality law). A tap
            // writes the voiceModel pref and re-decides the state: a tier
            // whose model is not on disk re-opens the download offer for
            // THAT tier; a ready tier goes straight to the engine (the
            // WASM host rebuilds itself through the model-name guard).
            val tierRow = LinearLayout(a)
            tierRow.orientation = LinearLayout.HORIZONTAL
            tierRow.gravity = Gravity.CENTER
            tierFast = Ui.quiet(a, "")
            tierAcc = Ui.quiet(a, "")
            tierTiny = Ui.quiet(a, "")
            tierFast.textSize = 11f
            tierAcc.textSize = 11f
            tierTiny.textSize = 11f
            val tfp = LinearLayout.LayoutParams(0, Fx.dp(a, 32), 1f)
            tfp.marginEnd = Fx.dp(a, 3)
            val tap = LinearLayout.LayoutParams(0, Fx.dp(a, 32), 1f)
            tap.marginEnd = Fx.dp(a, 3)
            val ttp = LinearLayout.LayoutParams(0, Fx.dp(a, 32), 1.2f)
            tierRow.addView(tierFast, tfp)
            tierRow.addView(tierAcc, tap)
            tierRow.addView(tierTiny, ttp)
            fun renderTier() {
                val tinyOn = TinyAsr.isActive(a)
                val t = VoiceWasm.tier(a)
                tierFast.text = if (!tinyOn && t == 1) "● Fast" else "Fast"
                tierAcc.text = if (!tinyOn && t == 0) "● Base" else "Base"
                tierTiny.text = if (tinyOn) "● TinyASR" else "TinyASR"
            }
            renderTier()
            tierTiny.setOnClickListener {
                if (!TinyAsr.isActive(a)) {
                    TinyAsr.setActive(a, true)
                    renderTier(); redecideAfterTierFlip()
                }
            }
            tierFast.setOnClickListener {
                val wasTiny = TinyAsr.isActive(a)
                if (wasTiny) TinyAsr.setActive(a, false)
                if (VoiceWasm.tier(a) != 1 || wasTiny) {
                    try { Prefs.get(a).set("voiceModel", 1) } catch (ignored: Throwable) {}
                    renderTier(); redecideAfterTierFlip()
                }
            }
            tierAcc.setOnClickListener {
                val wasTiny = TinyAsr.isActive(a)
                if (wasTiny) TinyAsr.setActive(a, false)
                if (VoiceWasm.tier(a) != 0 || wasTiny) {
                    try { Prefs.get(a).set("voiceModel", 0) } catch (ignored: Throwable) {}
                    renderTier(); redecideAfterTierFlip()
                }
            }
            val trlp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            trlp.bottomMargin = Fx.dp(a, 10)
            body.addView(tierRow, trlp)

            // v1.4.37-beta40 (P7) — THE FAST-LIVE (ONLINE) CHIP (the brief's
            // leg 2: surface the EXISTING online system recognizer as a
            // clearly-labeled OPT-IN choice ON THE CARD — the moment the
            // user FEELS the on-device latency; the default lanes stay
            // on-device, this chip is the user's own explicit online route).
            // A tap routes THIS session to the online recognizer (kind 2 —
            // Google's service; the phone's own engine is the settings
            // chooser's own row) with the honest label: live partials as
            // you speak, speech goes to the service.
            // v1.4.37-beta110 (P4.1) — THE SYSTEM (ONLINE) TIER: zero model
            // storage, streaming partials, onRmsChanged drives the SAME
            // spectrum. Explicit opt-in only: the first tap shows the honest
            // consent sheet (audio may leave the device).
            val fastLive = Ui.quiet(a, "System speech · 0 MB")
            fastLive.textSize = 12f
            fastLive.setOnClickListener {
                try {
                    if (!Prefs.get(a).b("voiceSysConsent", false)) {
                        VoiceSearch.askOnlineConsent(a, Runnable { runOnlineLane() })
                    } else {
                        runOnlineLane()
                    }
                } catch (ignored: Throwable) {}
            }
            val fllp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Fx.dp(a, 32))
            fllp.bottomMargin = Fx.dp(a, 6)
            body.addView(fastLive, fllp)

            // v1.4.37-beta28 (P2) — the built-in-choice pill (hidden until
            // the download state shows it — the ask-first law)
            builtIn = Ui.quiet(a, "Use built-in voice instead")
            val bilp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Fx.dp(a, 40))
            bilp.bottomMargin = Fx.dp(a, 10)
            builtIn.visibility = android.view.View.GONE
            body.addView(builtIn, bilp)

            // the button row — v1.4.37-beta29 (P2): exactly TWO pills
            // (THE TIDY CARD law) — Cancel quiet, Done filled; the Song
            // leg lives in the wave row above; the download state relabels
            // Done into Download on the same two-pill shape
            val row = LinearLayout(a)
            row.orientation = LinearLayout.HORIZONTAL
            row.gravity = Gravity.CENTER
            val rlp2 = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, Fx.dp(a, 44))
            val cancel = Ui.quiet(a, "Cancel")
            val clp = LinearLayout.LayoutParams(0, Fx.dp(a, 44), 1f)
            clp.marginEnd = Fx.dp(a, 8)
            cancel.setOnClickListener { close() }
            row.addView(cancel, clp)
            done = Ui.filled(a, "Done")
            val dlp = LinearLayout.LayoutParams(0, Fx.dp(a, 44), 1.12f)
            done.setOnClickListener { commitNow() }
            row.addView(done, dlp)
            body.addView(row, rlp2)

            try { dlg.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE) }
            catch (ignored: Throwable) {}
            dlg.setContentView(body)
            try {
                dlg.window?.let { w ->
                    w.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(0x00000000))
                    w.setDimAmount(0.4f)
                    val lp = w.attributes
                    lp.width = (a.resources.displayMetrics.widthPixels * 0.82f).toInt()
                    w.attributes = lp
                }
            } catch (ignored: Throwable) {}
            dlg.setOnCancelListener { teardown() }
            dlg.show()
            start()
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
                "bolt" -> startWasm()
                "online" -> {
                    if (!Prefs.get(a).b("voiceSysConsent", false)) {
                        VoiceSearch.askOnlineConsent(a, Runnable { runOnlineLane() })
                    } else {
                        runOnlineLane()
                    }
                }
                "google" -> startSys(2)
                "phone" -> startSys(1)
                else -> if (sysAvailable(a)) startSys(0) else startWasm()
            }
        }

        /** v1.4.37-beta110 (P4.1) — THE SYSTEM (ONLINE) LANE (kind 3): plain
         *  SpeechRecognizer with partials + rms, en-US default, no offline
         *  preference, no model on disk. */
        private fun runOnlineLane() {
            try {
                stopSys()
                try { capture?.cancel() } catch (ignored: Throwable) {}
                capture = null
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
                                    + "WebView. The local engines are the fallback: "
                                    + "Moonshine and TinyASR download once and run "
                                    + "on this phone.",
                            "Open local engines") {
                        val i = android.content.Intent(a,
                                com.bolt.browser.ui.SettingsItemsActivity::class.java)
                        i.putExtra(com.bolt.browser.ui.DeepSettingsActivity.CAT, "advanced")
                        i.putExtra("pick", "voice_models")
                        a.startActivity(i)
                    }
                } catch (ignored: Throwable) {}
            }
            if (VoiceWasm.ready(a)) startWasm()
            else showDownloadState()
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
            if (tinyCapture != null) stopAndDecodeTiny()
            else if (capture != null) stopAndDecode()
            else if (sysSr != null) finishSys()
            else close()
        }

        private fun stopSys() {
            try { sysSr?.stopListening() } catch (ignored: Throwable) {}
            try { sysSr?.cancel() } catch (ignored: Throwable) {}
            try { sysSr?.destroy() } catch (ignored: Throwable) {}
            sysSr = null
        }

        // ---- TIER B: the on-device WASM engine ----

        private fun startWasm() {
            if (!VoiceWasm.ready(a)) { showDownloadState(); return }
            wantsWasm = true
            resetLiveMemory()
            // v1.4.37-beta110 (P4.2) — THE WASM VERDICT: WebView 159 never
            // arms crossOriginIsolated on intercepted main frames (the
            // beta109 log: threads=1 sab=0 iso=0), so this lane is a SLOW
            // offline fallback. Labeled honestly — it is no longer called
            // fast or online.
            sub.text = "On-device moonshine engine (slow offline fallback, " +
                    (if (VoiceWasm.tier(a) == 1) "tiny" else "base") + ")"
            status.text = "Listening…"
            // v1.4.37-beta31 (P4) — the engine kind line: the overlay names
            // the QUALITY tier the user is on (base since beta31; a stale
            // tiny-era install re-downloads to it).
            // v1.4.37-beta30 (P5b) — THE HOST PREWARM: the decode Host
            // (its WebView + the pipeline page) builds on the UI thread
            // NOW, while the user is still speaking — the first Done tap
            // pays neither the WebView construction nor the cold pipe
            // build, and no worker thread ever constructs a View (the
            // Done-crash corpse's other half).
            try { VoiceWasm.prewarmHost(a) } catch (ignored: Throwable) {} 
            // v1.4.37-beta29 (P2): the song chip rides again once the
            // engine is live (it left with the download state)
            try { song.visibility = android.view.View.VISIBLE } catch (ignored: Throwable) {}
            // v1.4.37-beta30 (P6) — THE LIVE CAPTION (the field: I want
            // a live preview of the word I said like live caption —
            // this is important): the capture thread hands a WAV
            // snapshot every ~2.5 s to the snapshot decoder; every
            // partial transcript lands on the status line the same way
            // Tier A's onPartialResults always did — the on-device tier
            // finally captions live too.
            val cap = VoiceWasm.Capture({ lvl -> wave(lvl / 100f) }, { pcm ->
                try {
                    // v1.4.37-beta36 (P6) — THE BOUNDED LIVE WINDOW: the
                    // caption beat used to decode the WHOLE capture so far
                    // (5 s, 12 s, 20 s…) — the live decode cost grew with
                    // every spoken second (the "live text preview is even
                    // slower" field read), and a Done landing mid-live
                    // queued the FINAL decode behind a full-length one. THE
                    // LAW: the live window is the last ~4 s of speech — the
                    // caption's own horizon (the words being spoken NOW) —
                    // while the FINAL decode still owns the full trimmed
                    // capture (no accuracy loss where it matters).
                    val tail = if (pcm.size > 4 * 32_000)
                        pcm.copyOfRange(pcm.size - 4 * 32_000, pcm.size) else pcm
                    val wav = VoiceWasm.Capture.Companion.wav(tail)
                    VoiceWasm.liveDecode(a, wav) { said ->
                        try {
                            if (said.isNotBlank() && !delivered) {
                                // v1.4.37-beta40 (P7) — the first live
                                // caption stamps the wasm lane's own
                                // live ms (the latency truth the brief
                                // wants named per lane).
                                stampLive("wasm")
                                // v1.4.37-beta37 (P7) — THE BEST-RESULT
                                // MEMORY: the last non-blank live caption
                                // is kept as the fallback transcript (the
                                // final decode of a short capture can answer
                                // blank/garbage while the LIVE caption had
                                // already read the words — committing the
                                // best result, never the worse).
                                bestLiveSaid = said
                                main.post { if (!delivered) status.text = said }
                            }
                        } catch (ignored: Throwable) {}
                    }
                } catch (ignored: Throwable) {}
            }, {
                // v1.4.37-beta37 (P7) — THE VAD AUTO-STOP's overlay leg: the
                // capture's own silence detector (speech then ~1.3 s of
                // quiet) fires the EXACT Done path — finalize + decode, no
                // per-keystroke-style races (stopAndDecode is idempotent
                // through the capture=null swap). The diag names the stop's
                // own reason so the next log separates the auto-stop from a
                // user Done.
                try {
                    com.bolt.browser.util.Diag.log(a, "voice vad=stop reason=silence")
                } catch (ignored: Throwable) {}
                main.post {
                    try {
                        if (capture != null) stopAndDecode() else close()
                    } catch (ignored: Throwable) {}
                }
            })
            capture = cap
            if (!cap.start(a)) {
                status.text = "Microphone unavailable"
                sub.text = "Another app may be recording"
                done.isEnabled = false
                return
            }
            done.isEnabled = true
        }

        private fun stopAndDecode() {
            val cap = capture ?: run { close(); return }
            capture = null
            status.text = if (asSong) "Finding the song…" else "Decoding your words…"
            done.isEnabled = false
            Thread({
                val wav = try { cap.stop() } catch (t: Throwable) { null }
                // v1.4.37-beta36 (P6) — THE DONE VERDICT (the Done-too-fast
                // race's evidence line): Done FINALIZES — a null capture
                // names WHY (short | gate) and re-arms the mic honestly; a
                // real capture decodes (the previous job's pipe is never
                // reset-killed anymore — the per-utterance re-init corpse
                // died in the page half). done=wait = a live decode still
                // holds the pipe (the final queues behind, bounded by the
                // 4 s live window now); done=decode = the final owns it.
                try {
                    com.bolt.browser.util.Diag.log(a, "voice done verdict="
                            + (if (wav != null) "decode" else "no-burn"))
                } catch (ignored: Throwable) {}
                if (wav == null) {
                    main.post {
                        status.text = "Didn't catch that"
                        sub.text = "Tap the mic and speak again"
                        done.isEnabled = true
                        capture = null
                        startWasm()
                    }
                    return@Thread
                }
                VoiceWasm.transcribe(a, wav,
                    { said ->
                        main.post {
                            if (said.isBlank()) {
                                // v1.4.37-beta37 (P7) — THE BEST-RESULT COMMIT
                                // (the brief's ask: "commit the BEST result,
                                // never overwrite with a worse re-decode" —
                                // the field's "the transcript changes to
                                // wrong"): the final decode answered blank
                                // but the LIVE caption had already read the
                                // words — commit the LIVE transcript, never
                                // the worse answer. The diag names the source
                                // (src=live|final) so the next log counts
                                // both roads.
                                val live = bestLiveSaid
                                if (live != null && live.isNotBlank()) {
                                    deliver(live, "live")
                                } else {
                                    status.text = "Didn't catch that"
                                    sub.text = "Tap the mic and speak again"
                                    done.isEnabled = true
                                    startWasm()
                                }
                            } else deliver(said, "final")
                        }
                    },
                    { why ->
                        main.post {
                            status.text = "Voice engine failed"
                            sub.text = why.take(60) + " — try again"
                            done.isEnabled = true
                            startWasm()
                        }
                    })
            }, "bolt-voice-decode").start()
        }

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
                }
            } catch (ignored: Throwable) {}
        }

        private fun startTiny() {
            if (!TinyAsr.ready(a)) { showTinyDownloadState(); return }
            tinyWants = true
            resetLiveMemory()
            val gen = ++tinyGen
            sub.text = "On-device TinyASR engine (en · streaming)"
            status.text = "Listening…"
            try { song.visibility = android.view.View.VISIBLE } catch (ignored: Throwable) {}
            tinyCommitted.setLength(0)
            tinyPartial = ""
            tinyPartials = 0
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
                       else " · kept until you close Bolt (Settings > Voice models to keep)"))
            done.text = "Download"
            done.isEnabled = true
            builtIn.visibility = android.view.View.VISIBLE
            builtIn.setOnClickListener {
                try { com.bolt.browser.util.Diag.log(a, "voice tier built-in pick") }
                catch (ignored: Throwable) {}
                builtIn.visibility = android.view.View.GONE
                sysRetries = 0
                startSys(0)
            }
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

        // ---- Tier B's missing-model state ----

        /**
         * v1.4.37-beta28 (P2) — THE ASK-FIRST LAW (the field report: "it
         *  does not ask if to download or use the built in voice to text
         *  search"): the missing-model state offers BOTH roads up front —
         *  Download Bolt's on-device model, or keep using the phone's
         *  built-in (system) voice engine this session. The built-in leg
         *  re-arms Tier A directly (kind 0, the offline-preferred engine —
         *  the user whose engine pref fell through, or whose system tier
         *  errored once, keeps their phone's voice with zero downloads);
         *  if that tier fails again it honestly lands back here — the
         *  choice stays the user's, every time, never a forced download.
         */
        private fun showDownloadState() {
            try {
                com.bolt.browser.util.Diag.log(a, "voice tier download-offer")
            } catch (ignored: Throwable) {}
            // v1.4.37-beta29 (P2) — THE TIDY CARD's download state: the song
            // chip hides (no transcript exists to route yet) and the SAME
            // two-pill action row relabels Done -> Download; the built-in
            // choice stays the one full-width row above it. One card, one
            // shape, no pill ever spills.
            try { song.visibility = android.view.View.GONE } catch (ignored: Throwable) {}
            status.text = "The on-device voice model"
            // beta108: the size is honest and "once" no longer is — the
            // models evict at close unless "Keep voice models" is on
            sub.text = "Download " + VoiceWasm.tierLabel(a) +
                    (if (VoiceWasm.keepModels(a)) "" else " · kept until you close Bolt (Settings > Voice models to keep)")
            done.text = "Download"
            done.isEnabled = true
            builtIn.visibility = android.view.View.VISIBLE
            builtIn.setOnClickListener {
                try {
                    com.bolt.browser.util.Diag.log(a, "voice tier built-in pick")
                } catch (ignored: Throwable) {}
                builtIn.visibility = android.view.View.GONE
                sysRetries = 0
                startSys(0)
            }
            done.setOnClickListener {
                val metered = try {
                    val cm = a.getSystemService(Context.CONNECTIVITY_SERVICE)
                            as android.net.ConnectivityManager
                    cm.isActiveNetworkMetered
                } catch (t: Throwable) { false }
                if (metered && !Prefs.get(a).b("voiceModelMeteredOk", false)) {
                    sub.text = "Mobile data is on — download anyway?"
                    done.text = "Download now"
                    Prefs.get(a).set("voiceModelMeteredOk", true)
                    return@setOnClickListener
                }
                done.isEnabled = false
                status.text = "Downloading…"
                sub.text = "0 %"
                Thread({
                    val ok = try {
                        VoiceWasm.downloadBlocking(a) { p ->
                            main.post { sub.text = "$p %" }
                        }
                    } catch (t: Throwable) { false }
                    main.post {
                        if (ok) {
                            status.text = "Voice model ready"
                            sub.text = "On-device moonshine engine (" +
                                    (if (VoiceWasm.tier(a) == 1) "tiny" else "base") + ")"
                            done.text = "Done"
                            done.setOnClickListener { commitNow() }
                            startWasm()
                        } else {
                            status.text = "Download failed"
                            sub.text = "Check the connection and try again"
                            done.text = "Retry"
                            done.isEnabled = true
                            done.setOnClickListener { showDownloadState() }
                        }
                    }
                }, "bolt-voice-model").start()
            }
        }

        // ---- the plumbing ----

        /** route the transcript exactly like typing (the omnibox fill vs
         *  the instant search) and close.
         *  v1.4.37-beta28 (P2) — THE SONG ROUTE: a decode the Song button
         *  asked for delivers to the music-search consumer (the onSong leg)
         *  and clears the flag; a null onSong falls back to [onSaid].
         *  v1.4.37-beta37 (P7) — THE COMMIT DIAG (the brief's ask:
         *  result=committed|overwritten): every deliver names its source
         *  (src=final the full-capture decode — the accurate road; src=live
         *  the best-result fallback when the final answered blank) and the
         *  live caption's memory is retired with the card (never a stale
         *  transcript leaks into the next utterance). */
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
            delivered = true
            teardown()
            try { dlg.dismiss() } catch (ignored: Throwable) {}
        }

        private fun teardown() {
            stopSys()
            try { capture?.cancel() } catch (ignored: Throwable) {}
            capture = null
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
         * v1.4.37-beta24 (P5) — THE LIGHTNING SPECTRUM (the maintainer's
         * ask: "I want the spectrum/wave to be more taller and
         * preferably add a lightning style theme"): the row grows to
         * 104 dp and the bars trade their round-pill look for the
         * electric treatment — sharp-edged cores whose color climbs a
         * lightning gradient (deep indigo base -> electric cyan -> a
         * white-hot tip on the tallest), each bar wearing a soft outer
         * glow; a voice level JUMP fires a jagged lightning strike
         * across the panel that burns out over ~300 ms. Pure canvas,
         * zero APK bytes, still no animation framework.
         */
        private class WaveView(ctx: Context) : View(ctx) {
            private val bars = 28
            private val heights = FloatArray(bars) { 0.05f }
            @Volatile private var level = 0f
            private var avgLevel = 0f
            private val paint = android.graphics.Paint(
                android.graphics.Paint.ANTI_ALIAS_FLAG)
            private val glow = android.graphics.Paint(
                android.graphics.Paint.ANTI_ALIAS_FLAG)
            private val bolt = android.graphics.Paint(
                android.graphics.Paint.ANTI_ALIAS_FLAG)
            private var accent = 0xFF4F8CFF.toInt()
            /** a live strike: the fire time + the jagged points (null when cold). */
            private var strikeAt = 0L
            private var strikePts: FloatArray? = null

            init {
                try { accent = Fx.accent(ctx) } catch (ignored: Throwable) {}
                paint.style = android.graphics.Paint.Style.FILL
                glow.style = android.graphics.Paint.Style.FILL
                bolt.style = android.graphics.Paint.Style.STROKE
                bolt.strokeWidth = 3f
                bolt.strokeCap = android.graphics.Paint.Cap.ROUND
                bolt.strokeJoin = android.graphics.Paint.Join.ROUND
            }

            fun setLevel(v: Float) {
                level = v
                // THE STRIKE ARM: a sharp jump over the running average
                // fires the lightning flash (a clap, a stressed syllable)
                if (v > avgLevel + 0.22f && v > 0.25f && strikePts == null) {
                    strikeAt = android.os.SystemClock.uptimeMillis()
                    strikePts = jag()
                }
                try { postInvalidateOnAnimation() } catch (ignored: Throwable) {}
            }

            /** a jagged polyline across the panel (the bolt's geometry). */
            private fun jag(): FloatArray {
                val pts = FloatArray(14)
                val seed = android.os.SystemClock.uptimeMillis() % 1000
                for (i in 0 until 7) {
                    pts[i * 2] = -0.05f + 1.1f * i / 6f
                    pts[i * 2 + 1] = 0.15f + 0.7f * kotlin.math.abs(
                        kotlin.math.sin(i * 2.399f + seed))
                }
                return pts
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
                    val t = android.os.SystemClock.uptimeMillis() / 1000f
                    val lv = level
                    avgLevel += (lv - avgLevel) * 0.08f
                    val slot = w / bars
                    val bw = slot * 0.42f
                    val usable = h * 0.96f
                    for (i in 0 until bars) {
                        val phase = i * 0.62f
                        // each bar chases its own dancer: the live level
                        // scaled by two out-of-phase sines — a spectrum,
                        // never one moving block
                        val dance = 0.5f + 0.5f *
                                kotlin.math.sin(t * 2.6f + phase)
                        val dance2 = 0.5f + 0.5f *
                                kotlin.math.sin(t * 4.1f + phase * 1.7f + 1.1f)
                        val target = if (lv > 0.012f) {
                            val amp = Math.pow(lv.toDouble(), 0.72).toFloat()
                            (0.30f + 0.70f * (0.35f * dance + 0.65f * dance2)) * amp
                        } else {
                            // the electric simmer: a low uneven idle with a
                            // spark walking the row
                            val spark = if ((i + (t * 3).toInt()) % 9 == 0) 0.14f else 0f
                            0.06f + 0.05f * (0.5f + 0.5f *
                                    kotlin.math.sin(t * 1.3f + phase)) + spark
                        }
                        var cur = heights[i] + (target - heights[i]) * 0.38f
                        cur = cur.coerceIn(0.05f, 1f)
                        heights[i] = cur
                        val bh = (cur * usable).coerceAtLeast(slot * 0.9f)
                        val top = (h - bh) / 2f
                        val left = i * slot + (slot - bw) / 2f
                        // THE LIGHTNING PAIR: a soft wide glow body behind
                        // a sharp core whose color climbs with the bar's
                        // own height — deep indigo short bars, electric
                        // cyan mid bars, a white-hot tip at full voice
                        val heat = (cur * 1.25f).coerceAtMost(1f)
                        val r = (40 + 130 * heat).toInt()
                        val g = (70 + 165 * heat).toInt()
                        val b = (140 + 115 * heat).toInt()
                        glow.color = (0x30 shl 24) or (r shl 16) or (g shl 8) or b
                        canvas.drawRoundRect(left - bw * 0.35f, top - bw * 0.35f,
                                left + bw * 1.35f, top + bh + bw * 0.35f,
                                bw * 0.55f, bw * 0.55f, glow)
                        paint.color = (0xFF shl 24) or (r shl 16) or (g shl 8) or b
                        canvas.drawRect(left, top, left + bw, top + bh, paint)
                    }
                    // THE STRIKE: a jagged bolt burns across the panel for
                    // ~300 ms after a level jump — a white core over a cyan
                    // halo, fading as it goes
                    val pts = strikePts
                    if (pts != null) {
                        val age = android.os.SystemClock.uptimeMillis() - strikeAt
                        if (age > 320) {
                            strikePts = null
                        } else {
                            val fade = 1f - age / 320f
                            val path = android.graphics.Path()
                            for (i in 0 until 7) {
                                val px = pts[i * 2] * w
                                val py = pts[i * 2 + 1] * h
                                if (i == 0) path.moveTo(px, py) else path.lineTo(px, py)
                            }
                            bolt.color = ((0x66 * fade).toInt() shl 24) or 0x00CFFF
                            canvas.drawPath(path, bolt)
                            bolt.color = ((0xEE * fade).toInt() shl 24) or 0xFFFFFF
                            canvas.drawPath(path, bolt)
                        }
                    }
                } catch (ignored: Throwable) {}
                loop()
            }
        }
    }
}
