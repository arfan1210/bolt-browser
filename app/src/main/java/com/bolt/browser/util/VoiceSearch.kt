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
 *   VoiceWasm): whisper-tiny.en int8 ONNX (~41 MB) downloads ONCE on
 *   demand into filesDir and runs fully on-device inside a headless
 *   WebView (transformers.js WASM). No Google, no third-party service,
 *   no account — the transcript never leaves the phone. While the
 *   model is missing the overlay shows the one-time download offer
 *   (metered connections ask first — the math-fonts law).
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
                                val onSaid: java.util.function.Consumer<String>)

    /** true when RECORD_AUDIO is granted. */
    fun hasPermission(a: Activity): Boolean =
        ContextCompat.checkSelfPermission(a, Manifest.permission.RECORD_AUDIO) ==
                PackageManager.PERMISSION_GRANTED

    /**
     * LAUNCH: the permission gate first (the voice overlay owns the mic
     * for its whole life — unlike the old system-activity flow, the ask
     * happens up front, once, and Bolt's own overlay then never bounces
     * the user into another app). Returns true when the overlay opened.
     */
    @JvmStatic
    fun launch(a: Activity, fillField: Boolean,
                onSaid: java.util.function.Consumer<String>): Boolean {
        return try {
            if (!hasPermission(a)) {
                pendingLaunch = PendingLaunch(a, fillField, onSaid)
                ActivityCompat.requestPermissions(a,
                    arrayOf(Manifest.permission.RECORD_AUDIO), PERM_REQ)
                return true
            }
            VoiceOverlay(a, fillField, onSaid).show()
            true
        } catch (t: Throwable) {
            try { Fx.toast(a, "Voice input unavailable") } catch (ignored: Throwable) {}
            pendingLaunch = null
            false
        }
    }

    /** BrowserActivity's onRequestPermissionsResult hand-off (code 1024). */
    @JvmStatic
    fun onPermissionResult(granted: Boolean): Boolean {
        val p = pendingLaunch ?: return false
        pendingLaunch = null
        if (!granted) {
            try { Fx.toast(p.a, "Microphone permission needed for voice input") } catch (ignored: Throwable) {}
            return true
        }
        try { VoiceOverlay(p.a, p.fillField, p.onSaid).show() } catch (t: Throwable) {}
        return true
    }

    // ------------------------------------------------------ tier A wiring

    /** a system recognizer service exists at all (the OFFLINE engine is
     *  what the ladder wants; availability only says SOME engine — the
     *  prefer-offline extra + the error fallback sort the rest out). */
    private fun sysAvailable(ctx: Context): Boolean = try {
        SpeechRecognizer.isRecognitionAvailable(ctx)
    } catch (t: Throwable) { false }

    // ------------------------------------------------------ the overlay

    /**
     * Bolt's own listening card — a small centered dialog (the ZEN
     * family's typography and pill buttons): the pulsing mic, the live
     * partial transcript, Cancel / Done, and Tier B's one-time download
     * state. Owns the whole session: the ladder, the capture, the
     * recognizer teardown, and the result routing.
     */
    private class VoiceOverlay(
        private val a: Activity,
        private val fillField: Boolean,
        private val onSaid: java.util.function.Consumer<String>,
    ) {
        private val dlg: Dialog = Dialog(a)
        private val main = android.os.Handler(android.os.Looper.getMainLooper())
        private lateinit var status: TextView
        private lateinit var sub: TextView
        private lateinit var micRing: View
        private lateinit var done: android.widget.Button
        private var sysSr: SpeechRecognizer? = null
        private var capture: VoiceWasm.Capture? = null
        private var delivered = false
        private var pulsing = false

        fun show() {
            val body = LinearLayout(a)
            body.orientation = LinearLayout.VERTICAL
            body.setBackground(ZenTokens.pillBg(a))
            body.setPadding(Fx.dp(a, 26), Fx.dp(a, 26), Fx.dp(a, 26), Fx.dp(a, 18))
            body.layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)

            // the mic circle
            val ring = FrameLayout(a)
            val rlp = LinearLayout.LayoutParams(Fx.dp(a, 92), Fx.dp(a, 92))
            rlp.gravity = Gravity.CENTER_HORIZONTAL
            rlp.bottomMargin = Fx.dp(a, 16)
            val circleBg = try {
                val d = android.graphics.drawable.GradientDrawable()
                d.shape = android.graphics.drawable.GradientDrawable.OVAL
                d.setColor(Fx.accent(a))
                d
            } catch (t: Throwable) { null }
            val ringView = FrameLayout(a)
            micRing = ringView
            if (circleBg != null) ringView.background = circleBg
            val mic = ImageView(a)
            mic.setImageResource(com.bolt.browser.R.drawable.ic_mic)
            mic.setColorFilter(android.graphics.Color.WHITE)
            val mlp = FrameLayout.LayoutParams(Fx.dp(a, 38), Fx.dp(a, 38), Gravity.CENTER)
            ringView.addView(mic, mlp)
            ring.addView(ringView, FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
            body.addView(ring, rlp)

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

            // the button row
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
            val dlp = LinearLayout.LayoutParams(0, Fx.dp(a, 44), 1f)
            dlp.marginStart = Fx.dp(a, 8)
            done.setOnClickListener { stopAndDecode() }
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

        /** THE LADDER: Tier A when a system engine exists, else Tier B. */
        private fun start() {
            if (sysAvailable(a)) startSys()
            else startWasm()
        }

        // ---- TIER A: the offline system engine ----

        private fun startSys() {
            sub.text = if (Build.VERSION.SDK_INT >= 31) "System on-device engine" else "System engine (offline preferred)"
            try {
                val sr = if (Build.VERSION.SDK_INT >= 31)
                    SpeechRecognizer.createOnDeviceSpeechRecognizer(a)
                else SpeechRecognizer.createSpeechRecognizer(a)
                sysSr = sr
                sr.setRecognitionListener(object : RecognitionListener {
                    override fun onRmsChanged(rmsdB: Float) {
                        pulse(((rmsdB.coerceIn(0f, 12f)) / 12f))
                    }
                    override fun onPartialResults(partial: android.os.Bundle?) {
                        val ps = partial?.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION)
                        if (!ps.isNullOrEmpty() && ps[0].isNotBlank()) {
                            status.text = ps[0]
                        }
                    }
                    override fun onResults(results: android.os.Bundle?) {
                        val rs = results?.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION)
                        val said = rs?.firstOrNull { it.isNotBlank() }?.trim()
                        if (said.isNullOrEmpty()) tierAFailed("empty")
                        else deliver(said)
                    }
                    override fun onError(err: Int) { tierAFailed("sys-$err") }
                    override fun onReadyForSpeech(p: android.os.Bundle?) {}
                    override fun onBeginningOfSpeech() {}
                    override fun onEndOfSpeech() { status.text = "Decoding…" }
                    override fun onEvent(e: Int, b: android.os.Bundle?) {}
                    override fun onBufferReceived(b: ByteArray?) {}
                })
                val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                    RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
                if (Build.VERSION.SDK_INT >= 23) {
                    i.putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                }
                sr.startListening(i)
                // Tier A is a black box with no progress: fall to Tier B
                // when nothing at all arrives (no partial, no result)
                // within 8 s — the user is talking into a dead engine.
                main.postDelayed({
                    if (sysSr != null && !delivered && !wantsWasm &&
                            status.text == "Listening…") tierAFailed("silent")
                }, 8000L)
            } catch (t: Throwable) {
                tierAFailed("sys-throw")
            }
        }

        private var wantsWasm = false

        /** Tier A failed: Tier B silently when the model is already on
         *  disk (the user only ever sees one overlay), else the honest
         *  download state. */
        private fun tierAFailed(why: String) {
            stopSys()
            if (VoiceWasm.ready(a)) startWasm()
            else showDownloadState()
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
            sub.text = "On-device whisper model"
            status.text = "Listening…"
            val cap = VoiceWasm.Capture { lvl -> pulse(lvl / 100f) }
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
            status.text = "Decoding your words…"
            done.isEnabled = false
            Thread({
                val wav = try { cap.stop() } catch (t: Throwable) { null }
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
                                status.text = "Didn't catch that"
                                sub.text = "Tap the mic and speak again"
                                done.isEnabled = true
                                startWasm()
                            } else deliver(said)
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

        // ---- Tier B's missing-model state ----

        private fun showDownloadState() {
            status.text = "The on-device voice model"
            sub.text = "Downloads once (~41 MB) — Wi-Fi recommended"
            done.text = "Download"
            done.isEnabled = true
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
                            sub.text = "On-device whisper engine"
                            done.text = "Done"
                            done.setOnClickListener { stopAndDecode() }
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
         *  the instant search) and close. */
        private fun deliver(said: String) {
            if (delivered) return
            delivered = true
            try { onSaid.accept(said) } catch (ignored: Throwable) {}
            close()
        }

        private fun close() {
            teardown()
            try { dlg.dismiss() } catch (ignored: Throwable) {}
        }

        private fun teardown() {
            stopSys()
            try { capture?.cancel() } catch (ignored: Throwable) {}
            capture = null
        }

        /** the mic ring's pulse: scale + a soft alpha ring. */
        private fun pulse(level: Float) {
            val ring: View = micRing ?: return
            try {
                val s = 1f + level.coerceIn(0f, 1f) * 0.22f
                ring.animate().scaleX(s).scaleY(s)
                    .setDuration(140).start()
            } catch (ignored: Throwable) {}
            if (!pulsing) {
                pulsing = true
                try {
                    ring.postOnAnimation {
                        pulsing = false
                        ring.animate().scaleX(1f).scaleY(1f)
                            .setDuration(220).start()
                    }
                } catch (ignored: Throwable) {}
            }
        }
    }
}
