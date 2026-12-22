package com.bolt.browser.util

import android.animation.ValueAnimator
import android.app.Activity
import android.content.Context
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.SoundPool
import android.os.Handler
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import java.io.File
import java.io.FileOutputStream
import kotlin.random.Random

/**
 * Lifecycle host for the five AI Studio LightningFxOverlay variants.
 * The visual implementation (React-rendered SVG, keyframes and timings) is
 * bundled locally under assets/ and mounted in a transparent WebView; no
 * network request or remote code is involved. STARTUP, NEW_TAB, TYPED_SEARCH and SHUTDOWN
 * continue to share the browser's existing lifecycle hooks and sound policy.
 *
 * Animation playback respects the in-app motion toggle, Android animator
 * scale, and the reference's reduced-motion check. The selected appIcon is
 * read at the point of playback so the matching reference animation follows
 * every launcher/logo selection.
 */
object LightningFx {

    enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN }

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
                try {
                    com.bolt.browser.util.Diag.log(activity, "fx skip mode=$mode (disabled)")
                } catch (_: Throwable) {}
                onEnd?.run()
                return
            }
            // Prefer the activity's content FrameLayout (fl_root): it is
            // already measured/laid out above the browser chrome. DecorView
            // children can end up 0-sized or behind system insets on some
            // OEMs — the strike "starts" in JS but paints nothing.
            val decor = activity.window?.decorView as? ViewGroup ?: run {
                onEnd?.run()
                return
            }
            val parent: ViewGroup = try {
                activity.findViewById<ViewGroup>(com.bolt.browser.R.id.fl_root) ?: decor
            } catch (_: Throwable) { decor }
            if (mode == Mode.STARTUP) {
                if (playedStartup) { onEnd?.run(); return }
            }
            val iconId = try { Prefs.get(activity).appIcon().coerceIn(0, 4) } catch (_: Throwable) { 0 }
            try {
                com.bolt.browser.util.Diag.log(activity,
                    "fx play mode=$mode icon=$iconId parent=${if (parent === decor) "decor" else "fl_root"}")
            } catch (_: Throwable) {}
            val overlay = ReferenceLightningOverlay(activity, iconId)
            overlay.isClickable = false
            overlay.isFocusable = false
            overlay.isFocusableInTouchMode = false
            overlay.importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
            overlay.isHorizontalScrollBarEnabled = false
            overlay.isVerticalScrollBarEnabled = false
            overlay.overScrollMode = View.OVER_SCROLL_NEVER
            // NEVER consume touches: a stuck full-screen WebView would freeze
            // recents/gestures (the beta60 field report). Pass-through only.
            overlay.setOnTouchListener { _, _ -> false }
            parent.addView(overlay, ViewGroup.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT,
                    ViewGroup.LayoutParams.MATCH_PARENT))
            try { parent.bringChildToFront(overlay) } catch (_: Throwable) {}
            try { overlay.bringToFront() } catch (_: Throwable) {}
            Sfx.play(activity, mode)
            try {
                overlay.start {
                    try { parent.removeView(overlay) } catch (_: Throwable) {}
                    if (mode == Mode.STARTUP) playedStartup = true
                    onEnd?.run()
                }
            } catch (t: Throwable) {
                try { parent.removeView(overlay) } catch (_: Throwable) { }
                try { overlay.destroy() } catch (_: Throwable) { }
                throw t
            }
        } catch (t: Throwable) {
            onEnd?.run()
        }
    }

    /**
     * Android host for the original AI Studio LightningFxOverlay. The markup,
     * SVG artwork and keyframes are bundled verbatim from the reference source;
     * this WebView only supplies the selected icon id and lifecycle event.
     */
    private class ReferenceLightningOverlay(
            context: Context,
            private val iconId: Int
    ) : android.webkit.WebView(context) {
        private val main = Handler(Looper.getMainLooper())
        private var completed: (() -> Unit)? = null
        private var animationStarted = false
        private var pageLoaded = false
        private var startAttempts = 0
        private val finishAnimation = Runnable { finish() }
        private val loadWatchdog = Runnable { finish() }
        private val durations = longArrayOf(1700L, 2300L, 2000L, 2400L, 2100L)

        init {
            setBackgroundColor(android.graphics.Color.TRANSPARENT)
            // Leave the layer type at default (NONE): WebView owns its surface.
            // Forced SOFTWARE/HARDWARE layers composite blank on several OEM
            // skins — JS runs but nothing reaches the screen.
            // Click-through: never eat MotionEvent or the system recents
            // gesture can wedge while this view is attached.
            isClickable = false
            isFocusable = false
            setOnTouchListener { _, _ -> false }
            overScrollMode = View.OVER_SCROLL_NEVER
            isVerticalScrollBarEnabled = false
            isHorizontalScrollBarEnabled = false
            settings.javaScriptEnabled = true // reference React bundle runs locally, no network access
            settings.domStorageEnabled = false
            settings.allowFileAccess = true
            settings.allowContentAccess = false
            // Do NOT blockNetworkLoads: some WebView builds treat file://
            // subresource loads (css/js) as "network" and the strike page
            // never finishes — no animation, watchdog-only teardown.
            settings.blockNetworkLoads = false
            settings.loadsImagesAutomatically = true
            webViewClient = object : android.webkit.WebViewClient() {
                override fun onPageFinished(view: android.webkit.WebView?, url: String?) {
                    super.onPageFinished(view, url)
                    // Do NOT set animationStarted here — pollAndStart/tryStartFx
                    // gate on it and would bail immediately. It flips only when
                    // startLightningFx actually returns true.
                    if (animationStarted || completed == null) return
                    main.removeCallbacks(loadWatchdog)
                    // Hard ceiling: even if evaluateJavascript callbacks never
                    // fire, this overlay MUST detach (never wedge recents).
                    main.postDelayed(loadWatchdog, 8_000L)
                    pageLoaded = true
                    // React mounts and subscribes in an effect (sets
                    // __boltFxReady). Poll until the bridge is live, then
                    // start — a single fixed delay raced slow devices and
                    // aborted when startLightningFx was not yet defined.
                    startAttempts = 0
                    pollAndStart()
                }

                override fun onReceivedError(
                        view: android.webkit.WebView?,
                        request: android.webkit.WebResourceRequest?,
                        error: android.webkit.WebResourceError?) {
                    super.onReceivedError(view, request, error)
                    // Subresource noise must not kill a strike; only a dead
                    // main frame before the page loaded is fatal.
                    if (animationStarted || pageLoaded) return
                    if (request == null || request.isForMainFrame) {
                        // Give the deferred bundle one beat before giving up.
                        if (startAttempts == 0) {
                            startAttempts = 1
                            main.postDelayed({ if (!animationStarted && completed != null) pollAndStart() }, 200L)
                        } else {
                            finish()
                        }
                    }
                }
            }
        }

        /** Wait for window.startLightningFx + React's __boltFxReady, then fire. */
        private fun pollAndStart() {
            if (completed == null || animationStarted) return
            if (startAttempts > 60) { finish(); return }
            startAttempts++
            try {
                // Only the function must exist — __boltFxPending buffers the
                // event across React's late mount (do NOT require __boltFxReady;
                // that flag is set inside an effect and delayed/aborted strikes).
                evaluateJavascript(
                    "(typeof window.startLightningFx==='function')?'ready':'wait'"
                ) { result ->
                    if (completed == null || animationStarted) return@evaluateJavascript
                    if (result == "\"ready\"") {
                        tryStartFx()
                    } else {
                        main.postDelayed({ pollAndStart() }, 50L)
                    }
                }
            } catch (_: Throwable) {
                main.postDelayed({ pollAndStart() }, 50L)
            }
        }

        private fun tryStartFx() {
            if (completed == null || animationStarted) return
            try {
                evaluateJavascript("window.startLightningFx($iconId)") { result ->
                    if (completed != null) {
                        when (result) {
                            // boolean true/false JSON-encode without extra quotes
                            "true" -> {
                                animationStarted = true
                                try {
                                    com.bolt.browser.util.Diag.log(context,
                                        "fx start ok icon=$iconId ms=" + durations[iconId.coerceIn(0, 4)])
                                } catch (_: Throwable) {}
                                // startLightningFx dispatches immediately +
                                // timer retries (no RAF — overlay WebViews
                                // never paint frames). Probe after a beat.
                                main.postDelayed({
                                    try {
                                        evaluateJavascript(
                                            "(function(){var e=document.querySelector('[class*=bolt-]');if(!e)return'none';var r=e.getBoundingClientRect();return (e.className||'')+' '+Math.round(r.width)+'x'+Math.round(r.height)+'@'+Math.round(r.left)+','+Math.round(r.top);})()"
                                        ) { probe ->
                                            try {
                                                com.bolt.browser.util.Diag.log(context,
                                                    "fx paint " + (probe ?: "null"))
                                            } catch (_: Throwable) {}
                                        }
                                    } catch (_: Throwable) {}
                                }, 180L)
                                main.postDelayed(finishAnimation, durations[iconId.coerceIn(0, 4)] + 60L)
                            }
                            "false" -> finish() // reduced-motion / explicit skip
                            else -> {
                                // Bridge flaked — retry a few times instead of
                                // tearing down a strike the user should see.
                                if (startAttempts < 80) {
                                    main.postDelayed({ tryStartFx() }, 80L)
                                } else finish()
                            }
                        }
                    }
                }
            } catch (_: Throwable) {
                if (startAttempts < 80) main.postDelayed({ tryStartFx() }, 80L)
                else finish()
            }
        }

        private var loadIssued = false

        fun start(onDone: () -> Unit) {
            completed = onDone
            main.postDelayed(loadWatchdog, 10_000L)
            // Load only after a non-zero layout: a 0×0 WebView still runs JS
            // (fx start ok) but paints nothing visible.
            main.post { issueLoad(0) }
            // Fallback if layout never reports non-zero (still try once at 400ms)
            main.postDelayed({ issueLoad(1) }, 400L)
        }

        private fun issueLoad(fallback: Int) {
            if (completed == null || loadIssued) return
            if (fallback == 0 && (width <= 0 || height <= 0)) {
                main.postDelayed({ issueLoad(0) }, 32L)
                return
            }
            loadIssued = true
            try {
                com.bolt.browser.util.Diag.log(context,
                    "fx load ${width}x${height} fb=$fallback")
                loadUrl("file:///android_asset/lightning-fx.html?icon=$iconId")
            } catch (_: Throwable) { finish() }
        }

        override fun onTouchEvent(event: android.view.MotionEvent): Boolean = false

        override fun onInterceptTouchEvent(ev: android.view.MotionEvent): Boolean = false

        private fun finish() {
            val callback = completed ?: return
            completed = null
            pageLoaded = false
            main.removeCallbacks(finishAnimation)
            main.removeCallbacks(loadWatchdog)
            try { stopLoading() } catch (_: Throwable) { }
            try {
                com.bolt.browser.util.Diag.log(context,
                    "fx finish started=$animationStarted attempts=$startAttempts")
            } catch (_: Throwable) {}
            callback()
        }

        override fun onDetachedFromWindow() {
            main.removeCallbacks(finishAnimation)
            main.removeCallbacks(loadWatchdog)
            val callback = completed
            completed = null
            super.onDetachedFromWindow()
            try { destroy() } catch (_: Throwable) { }
            if (callback != null) main.post { callback() }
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
                    Mode.TYPED_SEARCH -> 880.0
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
