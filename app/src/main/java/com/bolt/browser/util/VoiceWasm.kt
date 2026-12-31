package com.bolt.browser.util

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Handler
import android.os.Looper
import android.view.ViewGroup
import android.webkit.ConsoleMessage
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileInputStream
import java.util.concurrent.atomic.AtomicInteger

/**
 * v1.4.37-beta22 (P3) — THE ON-DEVICE VOICE ENGINE (the WASM tier, the
 * fallback behind the system floor). The maintainer's ask: "non-google
 * or 3rd party dependent voice search… downloads on demand… a complete
 * super light weight voice recognition basically."
 *
 * THE OCR LAW, APPLIED TO SPEECH (v1.3.73's tesseract pattern verbatim):
 * the heavy part lives OUTSIDE the APK. This object owns
 *   (a) THE MODEL MANAGER — v1.4.37-beta23: moonshine-tiny in q8 ONNX
 *       (~32 MB, Apache-2.0, Useful Sensors' edge-native open weights —
 *       the lighter-model law) downloads ONCE from the pinned
 *       huggingface.co file CDN into
 *       filesDir/voicemodels/moonshine-tiny-ONNX/ (metered connections ask
 *       first — the math-fonts law); nothing ships in the APK but a
 *       ~4 KB host page;
 *   (b) THE HEADLESS HOST — a 1×1, never-attached, applicationContext
 *       WebView (the v1.4.11 rotation-leak law) that loads
 *       assets/voice.html pinned to cdn.jsdelivr.net; the page loads
 *       transformers.js (the WASM engine, ~0.9 MB, immutable-cached —
 *       the ONLY real-network fetch, exactly like tesseract.js) and the
 *       model bytes arrive through shouldInterceptRequest at
 *       https://bolt.voice/<model>/<file> from the local cache — the
 *       host never resolves, every model byte stays on the device;
 *   (c) THE CAPTURE — AudioRecord at 16 kHz mono PCM16 (the model's own
 *       rate: no resample, no MediaRecorder codec roulette), wrapped in
 *       a 44-byte WAV header, pushed as base64 in ~200 KB chunks.
 *
 * Recognition runs 100% on-device: no Google, no third-party service,
 * no account, no keys — the transcript never leaves the phone.
 */
object VoiceWasm {

    /** v1.4.37-beta23 (P1) — THE LIGHTER MODEL (the maintainer's ask: "the
     *  voice pack seems a bit too large, is it worth the 41mb? like is it
     *  as good as the ones like whisper flow… otherwise use a lighter
     *  option"). THE HONEST ANSWER: whisper-tiny.en is NOT whisper-flow-
     *  class (those run small/medium-tier models — far beyond a phone);
     *  tiny is the floor tier. THE SWAP: moonshine-tiny (Useful Sensors,
     *  Apache-2.0, 27 M params vs whisper-tiny's 39 M) — built for edge
     *  CPUs, roughly whisper-tiny accuracy on short-form dictation
     *  (exactly the voice-search use) at a fraction of the decode cost
     *  on a low-end phone, and the q8 set lands ~32 MB on disk vs 41 MB
     *  on the wire. English, 16 kHz mono — same capture path, same WAV
     *  wrap, same interceptor; only the repo + the file set change. */
    /** v1.4.37-beta31 (P4) — THE QUALITY TIER (the field: "the voice
     *  recognition does not seem to recognise what I say clearly or at
     *  all"): the beta23 lighter-model law traded quality for bytes —
     *  moonshine-TINY's 27 M params misread accented speech and quiet
     *  rooms. THE SWAP: moonshine-BASE (61 M params, the same Useful
     *  Sensors architecture, Apache-2.0) — the q8 set lands ~67 MB on
     *  disk (20.5 + 42.5 MB ONNX + the 4 MB tokenizer family) vs tiny's
     *  32 MB: 2.1x the bytes for the tier of accuracy the field is
     *  asking for, still 100 percent on-device, same capture path, same
     *  WAV wrap, same interceptor; only the repo + the file set + the
     *  floors change. The legacy sweep retires the tiny set on first
     *  use (one re-download for the beta30 user — the price of the
     *  quality tier, paid once). The decode cost roughly doubles per
     *  utterance (a couple of seconds on a low-end phone) — accepted
     *  knowingly: an answer the user can READ beats an instant wrong
     *  one. English, 16 kHz mono. */
    // v1.4.37-beta39 (P4) — THE TIER SYSTEM (the brain's brief,
    // verified against the live stack first): the Helio-G70 device's
    // "2 minutes for hello" names moonshine-BASE q8 WASM as the
    // bottleneck — the honest speed lever the WASM host can offer is
    // the TINY tier (27 M params, ~2x faster decode, ~32 MB) the beta31
    // quality round retired. THE LAW: BOTH tiers live side by side under
    // voicemodels/ (the sweep keeps BOTH dirs; the user's pick is the
    // pref voiceModel: 0 = Accurate (base, the default — the quality
    // tier the beta31 field report asked for) / 1 = Fast (tiny — the
    // slow-device tier); every file the pipeline touches resolves through
    // setFor(c) so the downloader, the ready() door, the interceptor and
    // the host page can never name different models (the model-name law's
    // own shape, now per-tier).
    /** the tier pref key: 0 = Accurate (moonshine-base), 1 = Fast (moonshine-tiny). */
    private const val TIER_PREF = "voiceModel"

    private class ModelSet(
        val name: String, val repo: String,
        val files: Array<String>, val min: Map<String, Long>,
        val approx: Long, val label: String)

    private val FILES_SHAPE = arrayOf(
        "config.json",
        "generation_config.json",
        "preprocessor_config.json",
        "special_tokens_map.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "onnx/encoder_model_quantized.onnx",
        "onnx/decoder_model_merged_quantized.onnx",
    )

    /** THE ACCURATE TIER (default): moonshine-base q8, ~67 MB, the beta31
     *  quality law's own set (floors unchanged). */
    private val BASE = ModelSet(
        "moonshine-base-ONNX", "onnx-community/moonshine-base-ONNX",
        FILES_SHAPE,
        mapOf(
            "special_tokens_map.json" to 1L,
            "generation_config.json" to 100L,
            "preprocessor_config.json" to 100L,
            "tokenizer.json" to 3_000_000L,
            "tokenizer_config.json" to 100_000L,
            "onnx/encoder_model_quantized.onnx" to 15_000_000L,
            "onnx/decoder_model_merged_quantized.onnx" to 35_000_000L,
        ),
        67_400_000L, "accurate")

    /** THE FAST TIER: moonshine-tiny q8, ~32 MB, the beta23 lighter-model
     *  law's own set (the floors from that round's own tree) — the
     *  Helio-class device's tier (the 61M-param base decodes ~2x slower
     *  than the 27M tiny on the same WASM lane). */
    private val TINY = ModelSet(
        "moonshine-tiny-ONNX", "onnx-community/moonshine-tiny-ONNX",
        FILES_SHAPE,
        mapOf(
            "special_tokens_map.json" to 1L,
            "generation_config.json" to 100L,
            "preprocessor_config.json" to 100L,
            "tokenizer.json" to 3_000_000L,
            "tokenizer_config.json" to 100_000L,
            "onnx/encoder_model_quantized.onnx" to 5_000_000L,
            "onnx/decoder_model_merged_quantized.onnx" to 15_000_000L,
        ),
        32_100_000L, "fast")

    /** resolve the live tier (the pref read; base when anything is off). */
    private fun setFor(c: Context?): ModelSet {
        try {
            if (c != null && Prefs.get(c).i(TIER_PREF, 0) == 1) return TINY
        } catch (_: Throwable) {}
        return BASE
    }

    /** v1.4.37-beta39 (P4) — the tier read for the UI (the voice
     *  panel's own labels): 1 = fast/tiny, 0 = accurate/base. */
    @JvmStatic
    fun tier(c: Context): Int = if (setFor(c) === TINY) 1 else 0

    /** v1.4.37-beta39 (P4) — the tier's own one-line label (the
     *  download sheet's honest description of WHAT lands). */
    @JvmStatic
    fun tierLabel(c: Context): String {
        return if (setFor(c) === TINY)
            "Fast — moonshine-tiny (~32 MB), ~2x faster decode on a slow device"
        else
            "Accurate — moonshine-base (~67 MB), the higher-accuracy tier"
    }

    /** v1.4.37-beta32 (P1) — THE MODEL-NAME LAW (per-tier now): the
     *  host page's %%BOLTVOICEMODEL%% token resolves to the LIVE tier's
     *  name at host-load time (the page and the downloader can never name
     *  different models). */
    @JvmStatic
    fun modelName(c: Context? = null): String = setFor(c).name

    /** the byte label for the UI (per-tier). */
    @JvmStatic
    fun approxBytes(c: Context): Long = setFor(c).approx

    /** v1.4.37-beta107 (P1.2) — THE ON-DISK TRUTH of the model store, in
     *  blocks (Android's unit): BOTH tier dirs are keepers on a tier
     *  switch, so a long-used install can hold base ~67 MB + tiny ~32 MB
     *  at once — the ~100 MB "other" bucket of the owner's beta106 log. */
    @JvmStatic
    fun diskBytes(c: Context): Long {
        var n = 0L
        try {
            val root = voiceRoot(c)
            if (!root.isDirectory) return 0L
            val stack = ArrayDeque<File>()
            stack.addLast(root)
            while (stack.isNotEmpty()) {
                val f = stack.removeLast()
                n += StorageTruth.nodeBytes(f)
                if (f.isDirectory) f.listFiles()?.forEach { stack.addLast(it) }
            }
        } catch (_: Throwable) {}
        return n
    }

    /** v1.4.37-beta107 (P1.2) — DELETE every model file (the tier CHOICE
     *  pref survives; the feature re-downloads on next use with an honest
     *  toast). Returns the freed bytes, measured before/after. */
    @JvmStatic
    fun deleteModels(c: Context): Long {
        try {
            val root = voiceRoot(c)
            if (!root.isDirectory) return 0L
            val before = diskBytes(c)
            root.deleteRecursively()
            val after = diskBytes(c)
            return maxOf(0L, before - after)
        } catch (_: Throwable) { return 0L }
    }

    /** the voice-model ROOT (holds the per-model directories). */
    @JvmStatic
    fun modelNames(): Array<String> = arrayOf(BASE.name, TINY.name)

    @JvmStatic
    fun modelSize(c: Context, name: String): Long {
        try {
            val d = File(voiceRoot(c), name)
            if (!d.isDirectory) return 0L
            var n = 0L
            val stack = ArrayDeque<File>()
            stack.addLast(d)
            while (stack.isNotEmpty()) {
                val f = stack.removeLast()
                n += StorageTruth.nodeBytes(f)
                if (f.isDirectory) f.listFiles()?.forEach { stack.addLast(it) }
            }
            return n
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun isActive(c: Context, name: String): Boolean =
        name == setFor(c).name

    @JvmStatic
    fun modelCount(c: Context): Int {
        var n = 0
        for (name in modelNames()) if (modelSize(c, name) > 0) n++
        return n
    }

    @JvmStatic
    fun deleteModel(c: Context, name: String): Long {
        try {
            val d = File(voiceRoot(c), name)
            if (!d.isDirectory) return 0L
            val before = modelSize(c, name)
            d.deleteRecursively()
            val after = modelSize(c, name)
            return maxOf(0L, before - after)
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun evictUnusedTiers(c: Context): Long {
        var freed = 0L
        val active = setFor(c).name
        for (name in modelNames()) {
            if (name == active) continue
            freed += deleteModel(c, name)
        }
        return freed
    }

    @JvmStatic
    fun keepModels(c: Context): Boolean =
        try { Prefs.get(c).b("keepVoiceModels", false) } catch (_: Throwable) { false }

    @JvmStatic
    fun setKeepModels(c: Context, on: Boolean) {
        try { Prefs.get(c).set("keepVoiceModels", on) } catch (_: Throwable) {}
    }

    @JvmStatic
    fun voiceRoot(c: Context): File =
        File(Prefs.get(c).filesDir(), "voicemodels")

    /** the CURRENT model's own directory (beta23: per-model — the
     *  whisper era stored everything FLAT in the root, and a moonshine
     *  pipeline served whisper's stale flat files would fail at
     *  runtime). */
    @JvmStatic
    fun modelDir(c: Context): File = File(voiceRoot(c), setFor(c).name)

    /** v1.4.37-beta23 (P1) — THE LEGACY SWEEP: the beta22 whisper-tiny.en
     *  set rode FLAT inside the voicemodels root (~41 MB of files that
     *  are NOT moonshine's and must never be served to it — the same
     *  names, different bodies: a stale tokenizer.json passes the new
     *  floor while decoding garbage). Everything in the root that is
     *  not the CURRENT model's own directory leaves the disk, once per
     *  process, before any ready()/serve/download check. */
    @Volatile private var legacySwept = false

    @JvmStatic
    private fun pruneLegacy(c: Context) {
        if (legacySwept) return
        legacySwept = true
        try {
            val root = voiceRoot(c)
            // v1.4.37-beta39 (P4) — BOTH tier dirs are KEEPERS now (the
            // tier switch must not re-download a set the other tier
            // already holds); the sweep kills only the whisper-era flat
            // residue + anything unknown.
            val keep = setOf(BASE.name, TINY.name)
            root.listFiles()?.forEach { f ->
                if (f.name !in keep) {
                    try { f.deleteRecursively() } catch (_: Throwable) {}
                }
            }
            // v1.4.37-beta29 (P1) — THE BETA28 PART-NAME SWEEP (the write-
            // corpse round): the beta28 downloader minted its .part files
            // under a DOT-PREFIXED name (".onnx/encoder….onnx.part" inside
            // a HIDDEN .onnx/ directory — the rename target onnx/ never
            // existed and every download died at the FileNotFoundException
            // write-back). Those dead names (the hidden .onnx/ dir, the flat
            // ".config.json.part" files) leave the disk once, here — in
            // BOTH tier dirs now.
            for (kn in keep) {
                val md = File(root, kn)
                md.listFiles()?.forEach { f ->
                    if (f.name.startsWith(".")) {
                        try { f.deleteRecursively() } catch (_: Throwable) {}
                    }
                }
            }
        } catch (_: Throwable) {}
    }

    private fun fileFor(c: Context, rel: String): File = File(modelDir(c), rel)

    /** true when every file is present and guard-passing (the legacy
     *  sweep runs first — a stale whisper-era flat file must never pass
     *  for the moonshine set).
     *  v1.4.37-beta34 (P3) — THE INTEGRITY LAW (the field: "the voice
     *  engine detects sound as the waves do change, but it does not form
     *  any words or makes any text"). The live-pipeline repro this session
     *  (the exact voice.html code path + moonshine-base q8 in a real
     *  browser) decoded a 4.5 s clip perfectly — the pipeline is sound,
     *  so a device that never decodes is a DEVICE-side corpse, and the
     *  prime suspect is a TRUNCATED model file: the floor is a MINIMUM,
     *  not the truth (a 36 MB decoder of the 42.5 MB body passes the
     *  35 MB floor forever — the beta28-era rename fallback even wrote
     *  those short bodies deliberately). THE LAW: a download that
     *  completes writes the file's EXACT byte count into sizes.json;
     *  ready() demands the manifest match when a manifest exists (a
     *  floor-only legacy set passes for now and the verify sweep pins
     *  it below). */
    @JvmStatic
    fun ready(c: Context): Boolean {
        pruneLegacy(c)
        val man = readManifest(c)
        val ms = setFor(c)
        for (f in ms.files) {
            val fh = fileFor(c, f)
            val floor = ms.min[f] ?: 200L
            if (!fh.exists() || fh.length() < floor) return false
            val want = man.optLong(f, -1L)
            if (want > 0 && fh.length() != want) return false
        }
        return true
    }

    /** v1.4.37-beta34 (P3) — the sizes manifest (file -> exact bytes,
     *  written only when the full body landed; the integrity law's
     *  ledger). */
    private fun manifestFile(c: Context): File = File(modelDir(c), "sizes.json")

    private fun readManifest(c: Context): org.json.JSONObject {
        try {
            val f = manifestFile(c)
            if (f.exists() && f.length() in 2..4096) {
                return org.json.JSONObject(f.readText())
            }
        } catch (_: Throwable) {}
        return org.json.JSONObject()
    }

    private fun writeManifest(c: Context, man: org.json.JSONObject) {
        try {
            manifestFile(c).writeText(man.toString())
        } catch (_: Throwable) {}
    }

    /** v1.4.37-beta34 (P3) — THE LEGACY VERIFY SWEEP (once per process,
     *  background — prewarmHost arms it): an install whose model files
     *  predate the integrity law has NO manifest, and a floor-passing
     *  TRUNCATED file rides it forever. Each file's remote total is
     *  probed once (the same probeTotal the downloader rides); a
     *  mismatch DELETES the file (the honest state — the download offer
     *  re-arms) and every match is pinned into the manifest so the
     *  sweep never re-probes a good set. */
    @Volatile private var verifySwept = false

    @JvmStatic
    fun verifyModelIntegrityAsync(c: Context) {
        if (verifySwept) return
        verifySwept = true
        val ctx = c.applicationContext
        Thread({
            try {
                val ms = setFor(ctx)
                val man = readManifest(ctx)
                var changed = false
                for (f in ms.files) {
                    try {
                        val fh = fileFor(ctx, f)
                        if (!fh.exists()) continue
                        if (man.optLong(f, -1L) == fh.length()) continue
                        val total = try {
                            probeTotal(ms.repo, f, MIRRORS)
                        } catch (_: Throwable) { -1L }
                        if (total > 0 && fh.length() != total) {
                            try { fh.delete() } catch (_: Throwable) {}
                            try {
                                Diag.log(ctx, "voice verify " + f
                                        + " short " + fh.length() + "/" + total
                                        + " — wiped, re-download offered")
                            } catch (_: Throwable) {}
                            changed = true
                        } else if (total > 0) {
                            man.put(f, fh.length())
                            changed = true
                        }
                    } catch (_: Throwable) {}
                }
                if (changed) writeManifest(ctx, man)
            } catch (_: Throwable) {}
        }, "bolt-voice-verify").start()
    }

    /** v1.4.37-beta34 (P3) — THE DECODE SELF-HEAL (the integrity law's
     *  in-session leg): a pipeline failure that smells like the MODEL
     *  (onnx/wasm/model/session/tensor/graph/fetch markers in the page's
     *  own error text) wipes the model set ONCE per process — the ready()
     *  door then honestly re-offers the download, and the next download
     *  (the resumable ladder + the manifest write) lands a known-good
     *  set. A timing/abort/blocked error never wipes (the model may be
     *  perfectly fine). Returns true when the wipe ran. */
    @Volatile private var selfHealed = false

    @JvmStatic
    fun selfHealIfModelError(c: Context, why: String?): Boolean {
        try {
            if (selfHealed) return false
            val w = (why ?: "").lowercase()
            val modelish = listOf("onnx", "wasm", "model", "session",
                    "tensor", "graph", "protobuf", "fetch", "invalid", "corrupt")
                    .any { w.contains(it) }
            if (!modelish) return false
            selfHealed = true
            val ctx = c.applicationContext
            try {
                val dir = modelDir(ctx)
                dir.listFiles()?.forEach { f ->
                    try { f.deleteRecursively() } catch (_: Throwable) {}
                }
            } catch (_: Throwable) {}
            try {
                Diag.log(ctx, "voice selfheal wipe why=" + w.take(80))
            } catch (_: Throwable) {}
            return true
        } catch (_: Throwable) {
            return false
        }
    }

    /** bytes already on disk (the settings row shows the size). */
    @JvmStatic
    fun downloadedBytes(c: Context): Long {
        pruneLegacy(c)
        var s = 0L
        val ms0 = setFor(c)
        for (f in ms0.files) { val fh = fileFor(c, f); if (fh.exists()) s += fh.length() }
        return s
    }

    /**
     * THE ONE-TIME DOWNLOAD (the OCR-model law): sequential, resumable
     * per file (a file that already passes its floor is skipped), gzip
     * requested where the CDN honors it, every file written atomically
     * through the temp-rename. [prog] rides (0..100, -1 = failed) on the
     * caller's thread. Synchronous — run off the UI thread. Returns true
     * when the whole set is on disk.
     * v1.4.37-beta24 (P5) — THE MIRROR LADDER + THE PER-FILE DIAG (the
     * field report: "the voice recognition engine fails to download"
     * with no evidence line): huggingface.co answers its big LFS bodies
     * with a 302 to a signed CDN, and on slow or filtered networks that
     * hop is exactly where the beta23 chain died — every failure now
     * falls to the hf-mirror.com mirror (the same paths, 1:1) before
     * the file gives up, and EVERY leg rides a diag line naming the
     * file + the mirror base domain so the next report names the dead
     * step in one look (the filter-guard law's evidence shape).
     * v1.4.37-beta26 (P4) — THE RESUME LAW (the field report: "the
     * download of the voice model still fails every time"). THE CORPSE,
     * reproduced from this very sandbox: the download was ONE un-resumed
     * GET per file — the 20 MB decoder body over a weak mobile link dies
     * somewhere in the middle, EVERYTHING already fetched is thrown
     * away, and the next attempt starts over from byte 0 and dies again
     * (the field read exactly that: ~11 MB stuck forever — every small
     * file plus the 8 MB encoder, the 20 MB decoder never landing). On
     * top of that, the hf-mirror leg answered 308 — which HttpURLConnection
     * does NOT auto-follow (only 301/302/303) — so the mirror was a
     * silent dud. THE LAW: (a) every big file downloads in 2 MB RANGE
     * CHUNKS, each chunk its own connection — a stall only loses one
     * chunk, never the file; (b) the chunk loop RESUMES from whatever
     * the .part already holds (Range: bytes=N-), so a retry continues
     * across attempts, mirrors and app restarts; (c) redirects are
     * followed MANUALLY — 302/303/307/308 alike, the Range header
     * carried across the hop (the 308 corpse); (d) the progress rides
     * real BYTES against the Content-Range total, not the file count
     * (the "0 %" for minutes shape). */
    @JvmStatic
    fun downloadBlocking(c: Context,
                         prog: java.util.function.IntConsumer): Boolean {
        val ctx = c.applicationContext
        pruneLegacy(ctx)
        val dir = modelDir(ctx)
        if (!dir.exists()) dir.mkdirs()
        var done = 0
        val ms = setFor(ctx)
        for (f in ms.files) {
            val fh = fileFor(ctx, f)
            val floor = ms.min[f] ?: 200L
            if (fh.exists() && fh.length() >= floor) { done++; continue }
            val ok = downloadFileResumable(ctx, dir, f, floor,
                { p ->
                    // overall = files already landed + this file's share
                    prog.accept(((done * 100) + p) / ms.files.size)
                })
            if (!ok) {
                prog.accept(-1)
                return false
            }
            // v1.4.37-beta34 (P3) — THE MANIFEST WRITE: the completed body's
            // EXACT byte count is the integrity ledger — ready() from now on
            // demands file-length == manifest (a truncated re-copy can never
            // ride the floor again). Only a body THIS download finished gets
            // pinned (a floor-passing skip may be a truncated legacy file —
            // the verify sweep owns probing and pinning those).
            try {
                val man = readManifest(ctx)
                man.put(f, fh.length())
                writeManifest(ctx, man)
            } catch (_: Throwable) {}
            done++
            prog.accept(done * 100 / ms.files.size)
        }
        return ready(ctx)
    }

    /** the chunk size — 2 MB: small enough that a mobile stall loses
     *  seconds, not minutes; big enough that the per-connection
     *  overhead stays noise. */
    private const val CHUNK = 2_097_152L

    /** v1.4.37-beta27 (P2) — THE COMPLETE SENTINEL: fetchChunk's return
     *  contract grows one value. >0 = bytes appended; 0 = this attempt
     *  failed (the ladder's next leg); −2 = the server answered 416 on a
     *  `from > 0` range — NOTHING is left at the resume point, the file
     *  is whole. A negative never collides with a byte count. */
    private const val COMPLETE = -2L

    /** v1.4.37-beta26 (P4) — THE RESUMABLE FILE LEG: ranges, retries and
     *  the manual redirect walk. [pct] rides 0..100 for THIS file's
     *  bytes. Returns true when the file passes its floor on disk.
     *  v1.4.37-beta27 (P2) — THE COMPLETE-SIGNAL LAW (the field report:
     *  "the download never moves up from 0%" — the diag read exactly
     *  `voice dl onnx/encoder_model_quantized.onnx short at=7937661/0
     *  tries=1..24"). THE CORPSE: some mirrors answer a RANGE request
     *  206 WITHOUT a total (a `bytes a-b/*` wildcard or a chunked body
     *  with no Content-Range at all), so `total` stays 0; the final
     *  chunk then hits EOF exactly at the file end and writes its
     *  (short) bytes — `have` reaches the COMPLETE size — but the loop
     *  condition `total == 0L || have < total` keeps asking for one more
     *  chunk; the server answers 416 (range start == file size is
     *  unsatisfiable), fetchChunk reads a non-206 and returns 0, and
     *  the retry ladder burns 24 attempts at a file that was already
     *  whole. THE LAWS: (a) a 416 on a `from > 0` range is the
     *  COMPLETE signal (the COMPLETE sentinel −2L rides out of
     *  fetchChunk; its `Content-Range: bytes */TOTAL` names the truth
     *  when the mirror carries it); (b) when the body never names a
     *  total, ONE `Range: bytes=0-0` PROBE per file learns it from the
     *  `Content-Range: bytes 0-0/TOTAL` line nearly every server
     *  answers; (c) progress rides real bytes EVEN under an unknown
     *  total (at-least-floor scaling, capped at 99 — 100 only on
     *  completion), so the bar moves the way the field expects. */
    private fun downloadFileResumable(ctx: Context, dir: File, rel: String,
                                      floor: Long, pct: (Int) -> Unit): Boolean {
        val ms2 = setFor(ctx)
        // v1.4.37-beta29 (P1) — THE SAME-DIRECTORY PART LAW (the field
        // report: "the voice engine still fails to download", the diag
        // reading "voice dl onnx/encoder_model_quantized.onnx
        // write=FileNotFoundException"). THE CORPSE: the .part rode a
        // DOT-PREFIXED name — File(dir, "." + rel + ".part") — so for the
        // onnx/* bodies the part landed inside a HIDDEN dir/.onnx/
        // directory while the FINAL file targets dir/onnx/…, and THAT
        // directory was never created anywhere in the code: the rename
        // failed (target parent absent) and the byte-copy fallback threw
        // FileNotFoundException — a COMPLETELY downloaded body was
        // discarded on the very last move, every time, for every onnx
        // file, and ready() never passed. THE LAW: the .part rides the
        // FINAL file's own directory (File(dir, rel + ".part") — its
        // parentFile mkdirs() below then creates dir/onnx/ for both the
        // part and the final name), and the final file's parent gets an
        // explicit mkdirs() belt before the move. The resume-across-
        // restarts law is unchanged — the name is stable and the .part
        // keeps its bytes.
        val part = File(dir, "$rel.part")
        part.parentFile?.mkdirs()
        File(dir, rel).parentFile?.mkdirs()
        // how much of the file the .part already holds; the TOTAL comes
        // from the first 206's Content-Range (bytes a-b/TOTAL)
        var have = if (part.exists()) part.length() else 0L
        var total = 0L
        var totalProbed = false
        var attempts = 0
        val out = java.io.RandomAccessFile(part, "rw")
        try {
            out.setLength(have)
            var complete = false
            while (!complete && (total == 0L || have < total)) {
                if (attempts >= 24) return false   // the bounded ladder end
                val n = try {
                    fetchChunk(ctx, ms2.repo, rel, have, MIRRORS, attempts, out) { t ->
                        if (t > total) total = t
                    }
                } catch (t: Throwable) { 0L }
                if (n == COMPLETE) {
                    // the 416 law: the server says nothing is left at `have`
                    // — the file is whole. Its Content-Range named a total we
                    // may not have had (fetchChunk already fed it to onTotal);
                    // an unnamed total takes `have` as the truth now.
                    if (total < have) total = have
                    complete = true
                    break
                }
                if (n <= 0L) {
                    attempts++
                    // v1.4.37-beta26 (P4) — the per-leg diag (the beta24
                    // evidence law rides the new downloader): every failed
                    // chunk names the file + the resume point + the attempt
                    // count so the next field report names the dead step
                    try {
                        Diag.log(ctx, "voice dl " + rel + " short at=" + have
                                + "/" + total + " tries=" + attempts)
                    } catch (_: Throwable) {}
                    // v1.4.37-beta28 (P2) — THE BACKOFF LAW (the field
                    // report: "the voice engine now again says download
                    // failed"): the old ladder retried a dead/misfiring
                    // mirror as fast as the loop could open sockets — a
                    // rate-limiting mirror answers 429/5xx to the hammer,
                    // every leg fails inside a second, 24 attempts burn in
                    // half a minute and the overlay reads Download failed.
                    // A polite ladder waits between legs (500 ms growing
                    // to 4 s) — the mirror recovers, the .part keeps its
                    // bytes, the resume carries the progress forward.
                    try {
                        val wait = (500L + attempts * 400L).coerceAtMost(4000L)
                        Thread.sleep(wait)
                    } catch (_: Throwable) {}
                    // v1.4.37-beta27 (P2) — the ladder end must also PROBE:
                    // a stuck `short at=N/0` loop is usually a wildcard-total
                    // mirror that the one-shot 0-0 probe can pin down
                    if (total == 0L && !totalProbed && have >= floor) {
                        totalProbed = true
                        try {
                            val t = probeTotal(ms2.repo, rel, MIRRORS)
                            if (t > 0) total = t
                            if (t in 1..have) { complete = true; break }
                        } catch (_: Throwable) {}
                    }
                    continue
                }
                have += n
                attempts = 0
                // v1.4.37-beta27 (P2) — THE MOVING BAR: even an unnamed
                // total shows honest motion (at-least-floor scaling, never
                // 100 — completion owns that); a known total rides the
                // exact share as before
                if (total > 0) {
                    val p = ((have * 100) / total).toInt()
                    pct(p.coerceIn(0, 100))
                } else {
                    val scale = if (floor > 0) floor else 1L
                    pct((have * 100 / scale).toInt().coerceIn(1, 99))
                    if (!totalProbed) {
                        totalProbed = true
                        try {
                            val t = probeTotal(ms2.repo, rel, MIRRORS)
                            if (t > 0) total = t
                        } catch (_: Throwable) {}
                    }
                }
            }
        } finally {
            try { out.close() } catch (_: Throwable) {}
        }
        if (total > 0 && have < total) return false
        if (have < floor) {
            // a finished body UNDER the floor is an error page, not a
            // model — the filter-guard law; delete and say no
            try { part.delete() } catch (_: Throwable) {}
            try {
                Diag.log(ctx, "voice dl $rel short total=$have floor=$floor")
            } catch (_: Throwable) {}
            return false
        }
        val fh = fileFor(ctx, rel)
        return try {
            // v1.4.37-beta29 (P1) — the belt of the same-directory law: the
            // final parent exists by construction, but mkdirs() is cheap
            // and idempotent — the last move may never die on a directory
            // that was one call away.
            try { fh.parentFile?.mkdirs() } catch (_: Throwable) {}
            if (fh.exists()) fh.delete()
            if (part.renameTo(fh)) true else {
                // the rename fallback (the beta23 law)
                fh.writeBytes(part.inputStream().readBytes())
                part.delete()
                fh.length() >= floor
            }
        } catch (t: Throwable) {
            try {
                Diag.log(ctx, "voice dl $rel write=" + t.javaClass.simpleName)
            } catch (_: Throwable) {}
            false
        }
    }

    /**
     * v1.4.37-beta26 (P4) — THE BOUNDED CHUNK FETCH: ONE [CHUNK]-sized
     * range from [from], written STRAIGHT into [out] as the bytes arrive
     * (a mid-stream death loses nothing — everything already written is
     * the new resume point). Redirects (302/303/307/308 —
     * HttpURLConnection only auto-follows the first three) are followed
     * MANUALLY with the Range header carried across hops (the
     * hf-mirror.com 308 corpse). [onTotal] rides the file's full size
     * once the Content-Range names it. The caller's [attemptHint] walks
     * the mirror ladder on early after straight failures. Returns the
     * bytes appended (0 = this attempt failed).
     */
    private fun fetchChunk(ctx: Context, repo: String, rel: String, from: Long,
                           mirrors: Array<String>, attemptHint: Int,
                           out: java.io.RandomAccessFile,
                           onTotal: (Long) -> Unit): Long {
        for (m in mirrors.indices) {
            // the hint ladder: after 3 straight failures on the first
            // mirror, prefer the next one before burning it again
            val idx = if (attemptHint >= 3 && m == 0 && mirrors.size > 1) 1 else m
            val base = mirrors[idx]
            var url = "$base/$repo/resolve/main/$rel"
            // v1.4.37-beta28 (P2) — the dead-leg diag: each failure names
            // the file, the HTTP code and the mirror, so the next "download
            // failed" report reads the dead step in one look.
            fun legFail(code: Int, why: String) {
                try {
                    Diag.log(ctx, "voice dl " + rel + " " + why
                            + " code=" + code + " via=" + Fx.diagHost(base))
                } catch (_: Throwable) {}
            }
            try {
                for (hop in 0 until 5) {
                    val conn = java.net.URL(url).openConnection()
                            as java.net.HttpURLConnection
                    conn.connectTimeout = 15000
                    conn.readTimeout = 20000
                    conn.instanceFollowRedirects = false
                    conn.setRequestProperty("User-Agent",
                        "Mozilla/5.0 (Linux; Android 10) Bolt/1.4")
                    conn.setRequestProperty("Range",
                        "bytes=$from-${from + CHUNK - 1}")
                    val code: Int = try { conn.responseCode } catch (t: Throwable) {
                        legFail(-1, "net")
                        conn.disconnect(); break
                    }
                    if (code in 300..399) {
                        val loc = conn.getHeaderField("Location")
                        conn.disconnect()
                        if (loc == null) break
                        url = java.net.URL(java.net.URL(url), loc).toString()
                        continue
                    }
                    if (code != 200 && code != 206) {
                        // v1.4.37-beta27 (P2) — THE 416-COMPLETION LAW: a
                        // 416 on a `from > 0` range request says the resume
                        // point sits AT (or past) the file end — the .part
                        // already holds the whole body. The wildcard-total
                        // corpse burned its whole 24-attempt ladder here on
                        // a complete file. The 416's own
                        // `Content-Range: bytes */TOTAL` names the truth when
                        // the mirror carries it (fed to onTotal); from==0
                        // 416 stays a failure (a zero-byte/gone file).
                        if (code == 416 && from > 0) {
                            try {
                                val cr416 = conn.getHeaderField("Content-Range")
                                if (cr416 != null && cr416.contains("/")) {
                                    val t416 = cr416.substring(
                                        cr416.lastIndexOf('/') + 1)
                                        .trim().toLongOrNull() ?: 0L
                                    if (t416 > 0) try { onTotal(t416) } catch (_: Throwable) {}
                                }
                            } catch (_: Throwable) {}
                            conn.disconnect()
                            return COMPLETE
                        }
                        if (code != 416) legFail(code, "http")
                        conn.disconnect(); break
                    }
                    // a 200 answers the WHOLE body: only honest at from=0
                    if (code == 200 && from > 0) {
                        legFail(200, "whole-body")
                        conn.disconnect(); break
                    }
                    // the total once: Content-Range bytes a-b/TOTAL (206).
                    // v1.4.37-beta27 (P2) — THE HONEST TOTAL: a gzip body's
                    // contentLengthLong is the COMPRESSED length (smaller
                    // than the real file) — feeding it as the total could
                    // end a download early and promote a TRUNCATED body
                    // that passes its floor. Content-Length rides only for
                    // an IDENTITY-encoded body.
                    val encPre = conn.contentEncoding
                    val crPre = conn.getHeaderField("Content-Range")
                    val tot = if (crPre != null && crPre.contains("/")) {
                        crPre.substring(crPre.lastIndexOf('/') + 1).toLongOrNull() ?: 0L
                    } else if ("gzip".equals(encPre, true)) 0L
                    else conn.contentLengthLong
                    if (tot > 0) try { onTotal(tot) } catch (_: Throwable) {}
                    // a gzip body on a RANGE request is a CDN misstep —
                    // only honest for the from-0 whole-file read
                    val enc = conn.contentEncoding
                    if ("gzip".equals(enc, true) && from > 0) {
                        conn.disconnect(); break
                    }
                    val inp = if ("gzip".equals(enc, true))
                        java.util.zip.GZIPInputStream(conn.inputStream)
                    else conn.inputStream
                    var wrote = 0L
                    try {
                        out.seek(from)
                        val b = ByteArray(65536)
                        while (true) {
                            val n = inp.read(b)
                            if (n < 0) break
                            out.write(b, 0, n)
                            wrote += n
                        }
                    } finally {
                        try { inp.close() } catch (_: Throwable) {}
                        conn.disconnect()
                    }
                    if (wrote > 0) return wrote
                    break   // empty body: the ladder's next leg
                }
            } catch (_: Throwable) {
                // this mirror leg failed — the ladder's next leg
            }
        }
        return 0L
    }

    /**
     * v1.4.37-beta27 (P2) — THE ONE-BYTE TOTAL PROBE: a `Range: bytes=0-0`
     * request reads the file's full size off the
     * `Content-Range: bytes 0-0/TOTAL` response line — one byte on the
     * wire, honored by virtually every HTTP server even when the big-body
     * responses ride chunked encoding or a wildcard `*` total. Walks the
     * same manual redirect ladder (302/303/307/308, the hf-mirror shape)
     * and the mirror list; returns 0 when nobody names a total (the
     * caller keeps its unknown-total fallbacks).
     */
    private fun probeTotal(repo: String, rel: String, mirrors: Array<String>): Long {
        for (base in mirrors) {
            var url = "$base/$repo/resolve/main/$rel"
            try {
                for (hop in 0 until 5) {
                    val conn = java.net.URL(url).openConnection()
                            as java.net.HttpURLConnection
                    conn.connectTimeout = 10000
                    conn.readTimeout = 10000
                    conn.instanceFollowRedirects = false
                    conn.setRequestProperty("User-Agent",
                        "Mozilla/5.0 (Linux; Android 10) Bolt/1.4")
                    conn.setRequestProperty("Range", "bytes=0-0")
                    val code: Int = try { conn.responseCode } catch (t: Throwable) {
                        conn.disconnect(); break
                    }
                    if (code in 300..399) {
                        val loc = conn.getHeaderField("Location")
                        conn.disconnect()
                        if (loc == null) break
                        url = java.net.URL(java.net.URL(url), loc).toString()
                        continue
                    }
                    if (code != 206 && code != 200) { conn.disconnect(); break }
                    try {
                        val cr = conn.getHeaderField("Content-Range")
                        if (cr != null && cr.contains("/")) {
                            val t = cr.substring(cr.lastIndexOf('/') + 1)
                                    .trim().toLongOrNull() ?: 0L
                            if (t > 0) return t
                        }
                        // a 200 answer to a range probe carries the plain
                        // Content-Length of the whole body (some mirrors)
                        if (code == 200) {
                            val cl = conn.contentLengthLong
                            if (cl > 0) return cl
                        }
                    } finally {
                        try { conn.disconnect() } catch (_: Throwable) {}
                    }
                    break
                }
            } catch (_: Throwable) {
                // this mirror leg failed — the next leg
            }
        }
        return 0L
    }

    /** v1.4.37-beta24 (P5) — the mirror ladder: huggingface.co first,
     * then hf-mirror.com (the community mirror that carries the same
     * resolve paths 1:1 — the standard fallback where the HF CDN hop is
     * slow or filtered). */
    private val MIRRORS = arrayOf(
        "https://huggingface.co",
        "https://hf-mirror.com",
    )

    // ---------------------------------------------------------- the host

    /**
     * THE HEADLESS HOST (the OcrHost law): 1×1, invisible, NEVER
     * attached, applicationContext-scoped (the rotation-leak law), one
     * job at a time, timeouts armed per job, results through the
     * BoltVoice bridge. Constructed lazily on first use; one page load
     * per process; window.__reset re-arms between jobs.
     */
    private class Host(a: Activity) {
        private val appCtx: Context = a.applicationContext
        private val main = Handler(Looper.getMainLooper())
        /** v1.4.37-beta39 (P4) — the tier this host's page was built for
         *  (a tier flip mid-session rebuilds the host through host()'s
         *  own model guard below — the page and the disk can never name
         *  different models, the model-name law's per-tier shape). */
        @Volatile var builtModel: String? = null
        private val wv: WebView
        @Volatile private var destroyed = false
        @Volatile private var onDone: ((String) -> Unit)? = null
        @Volatile private var onFail: ((String) -> Unit)? = null
        /** v1.4.37-beta30 (P6) — the live-caption one-shot slot. */
        @Volatile private var onLive: ((String) -> Unit)? = null
        private val jobSeq = AtomicInteger(0)

        init {
            wv = WebView(appCtx)
            wv.layoutParams = ViewGroup.LayoutParams(1, 1)
            wv.visibility = android.view.View.INVISIBLE
            val s = wv.settings
            s.javaScriptEnabled = true
            // wasm needs this on the old WebView builds
            try { s.allowFileAccess = false } catch (_: Throwable) {}
            wv.addJavascriptInterface(Bridge(), "BoltVoice")
            wv.webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(v: WebView,
                        req: WebResourceRequest): WebResourceResponse? {
                    // v1.4.37-beta23: the sweep guards the serve too — a
                    // stale whisper-era flat file must never reach the
                    // moonshine pipeline (same names, wrong bodies).
                    pruneLegacy(appCtx)
                    val u = req.url
                    if (u.host == "bolt.voice") {
                        // v1.4.37-beta40 (P7) — THE HOST PAGE rides the
                        // intercepted origin too: https://bolt.voice/host/voice.html
                        // serves the built page WITH the COOP/COEP pair — a
                        // loadUrl main frame CAN carry them (a
                        // loadDataWithBaseURL page NEVER could — the beta39
                        // multi-thread refutation's own root), so
                        // crossOriginIsolated can arm and SharedArrayBuffer
                        // exists for the ORT threaded wasm. The jsDelivr lib
                        // + wasm fetches ride CORS mode + ACAO:* (they pass
                        // COEP require-corp); the model bytes are same-origin.
                        val p = u.path ?: ""
                        if (p == "/host/voice.html") {
                            val html = try {
                                builtModel = setFor(appCtx).name
                                appCtx.assets.open("voice.html")
                                        .bufferedReader().use { it.readText() }
                                        .replace("%%BOLTVOICEMODEL%%", builtModel ?: "")
                            } catch (t: Throwable) { "" }
                            val r = WebResourceResponse("text/html", "utf-8",
                                    ByteArrayInputStream(html.toByteArray()))
                            r.responseHeaders = mapOf(
                                    "Cross-Origin-Opener-Policy" to "same-origin",
                                    "Cross-Origin-Embedder-Policy" to "require-corp",
                                    "Cross-Origin-Resource-Policy" to "same-origin",
                                    "Cache-Control" to "no-store")
                            return r
                        }
                        // v1.4.37-beta39 (P4) - the tier-resolved serve: the
                        // path may name EITHER tier's dir (a mid-session tier
                        // flip keeps the old host page until its own rebuild
                        // serves the old model - both dirs exist on disk)
                        val servedName = u.path!!.trim('/').substringBefore('/')
                        val srvSet = if (servedName == TINY.name) TINY else BASE
                        val f = File(voiceRoot(appCtx), servedName
                                + "/" + u.path!!.removePrefix("/" + servedName + "/"))
                        val floor = srvSet.min[u.path!!
                                .removePrefix("/" + servedName + "/")] ?: 200L
                        if (f.exists() && f.length() >= floor) {
                            val r = WebResourceResponse("application/octet-stream",
                                null, FileInputStream(f))
                            r.responseHeaders = mapOf(
                                "Access-Control-Allow-Origin" to "*",
                                "Cache-Control" to "no-store")
                            return r
                        }
                        return WebResourceResponse("text/plain", "utf-8", 404,
                            "Not Found", mapOf("Access-Control-Allow-Origin" to "*"),
                            ByteArrayInputStream(ByteArray(0)))
                    }
                    return null   // the pinned jsDelivr library fetch passes
                }
            }
            wv.webChromeClient = object : WebChromeClient() {
                override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                    try { Diag.log(appCtx, "voice wasm console " + m.message()) } catch (_: Throwable) {}
                    return true
                }
            }
            // v1.4.37-beta40 (P7) — THE INTERCEPTED-ORIGIN HOST: the page
            // LOADS from https://bolt.voice/host/voice.html (the
            // shouldInterceptRequest above serves the built html WITH the
            // COOP/COEP pair) instead of loadDataWithBaseURL — the beta39
            // refutation's own workaround: a loadUrl main frame CAN carry
            // the crossOriginIsolated pair, so SharedArrayBuffer arms and
            // the ORT threaded wasm lane becomes reachable (numThreads>1
            // when crossOriginIsolated — see the page's THREADS TRUTH
            // block). The html build stays here for the fallback: if the
            // intercepted load ever fails, the loadDataWithBaseURL shape
            // still renders the page single-threaded.
            try {
                wv.loadUrl("https://bolt.voice/host/voice.html")
            } catch (t: Throwable) {
                val html = try {
                    builtModel = setFor(appCtx).name
                    appCtx.assets.open("voice.html").bufferedReader().use { it.readText() }
                            .replace("%%BOLTVOICEMODEL%%", builtModel!!)
                } catch (t2: Throwable) { "" }
                wv.loadDataWithBaseURL("https://cdn.jsdelivr.net/", html,
                    "text/html", "utf-8", null)
            }
        }

        /** the bridge — the transcript (or the failure) comes home. */
        private inner class Bridge {
            @JavascriptInterface
            fun result(text: String) {
                val cb = onDone
                onDone = null; onFail = null
                main.post { cb?.invoke(text) }
            }

            /** v1.4.37-beta30 (P6) — the LIVE CAPTION channel: a
             * mid-flight decode's partial transcript rides home the same
             * way, but never disturbs the pending final decode (the
             * HOST's one-shot onLive slot, read through the inner
             * class's outer reference). */
            @JavascriptInterface
            fun live(text: String) {
                val cb = onLive
                onLive = null
                main.post { cb?.invoke(text) }
            }

            @JavascriptInterface
            fun fail(why: String) {
                val cb = onFail
                onDone = null; onFail = null
                main.post { cb?.invoke(why) }
            }

            /** v1.4.37-beta35 (P3) — THE STAGE LAW's bridge: the page names
             *  its rungs as they clear (lib landed / pipe built) — pure diag,
             *  never blocks a decode. */
            @JavascriptInterface
            fun stage(s: String) {
                try {
                    Diag.log(appCtx, "voice stage " + (s ?: "?"))
                    // v1.4.37-beta39 (P4) - THE THREADS TRUTH: the page
                    // reports its own WASM thread lane at lib-land time
                    // ('threads=N cores=M'); the decode line reads the cache
                    // so every voice decode names the lane it actually ran on
                    val t = s ?: ""
                    if (t.startsWith("threads=")) {
                        lastThreads = t
                    }
                } catch (_: Throwable) {}
            }
        }

        /**
         * v1.4.37-beta30 (P6) — THE LIVE DECODE: a mid-flight snapshot
         * decode for the live caption. Rides the SAME page and pipe; the
         * page-side guard skips it when the pipeline is busy with a real
         * decode (a skipped caption is honest — the next beat catches
         * up). onLive is one-shot per call.
         */
        fun liveDecode(b64: String, audioBytes: Int, live: (String) -> Unit) {
            main.post {
                if (destroyed) return@post
                onLive = live
                try {
                    val CH = 200_000
                    var i = 0
                    while (i < b64.length) {
                        val part = b64.substring(i, minOf(i + CH, b64.length))
                        wv.evaluateJavascript(
                            "window.__livePush&&window.__livePush('" + part + "')", null)
                        i += CH
                    }
                    wv.evaluateJavascript(
                        "window.__live&&window.__live(" + audioBytes + ")", null)
                } catch (t: Throwable) {
                    onLive = null
                }
            }
        }

        /** push the WAV in ~200 KB chunks, then fire the decode. */
        fun run(b64: String, audioBytes: Int, done: (String) -> Unit,
               fail: (String) -> Unit) {
            main.post {
                if (destroyed) { fail("destroyed"); return@post }
                val seq = jobSeq.incrementAndGet()
                // a previous job never resolved: re-arm the page first
                // (the OCR busy-guard law)
                if (onDone != null || onFail != null) {
                    onDone = null; onFail = null
                    try { wv.evaluateJavascript("window.__reset&&window.__reset()", null) } catch (_: Throwable) {}
                }
                onDone = done
                onFail = fail
                try {
                    val CH = 200_000
                    var i = 0
                    while (i < b64.length) {
                        val part = b64.substring(i, minOf(i + CH, b64.length))
                        val js = "window.__push&&window.__push('" + part + "')"
                        wv.evaluateJavascript(js, null)
                        i += CH
                    }
                    wv.evaluateJavascript(
                        "window.__voice&&window.__voice($audioBytes)", null)
                } catch (t: Throwable) {
                    onDone = null; onFail = null
                    fail("push")
                }
                // the watchdog: moonshine on a low-end CPU is fast, but
                // the FIRST run also builds the pipeline — 150 s covers
                // the worst decode + the cold build
                main.postDelayed({
                    if (jobSeq.get() == seq && onDone != null) {
                        onDone = null; onFail = null
                        fail("timeout")
                        try { wv.evaluateJavascript("window.__reset&&window.__reset()", null) } catch (_: Throwable) {}
                    }
                }, 150_000L)
            }
        }

        fun destroy() {
            destroyed = true
            main.post {
                try { wv.stopLoading(); wv.destroy() } catch (_: Throwable) {}
            }
        }
    }

    @Volatile private var host: Host? = null
    @Volatile private var hostAliveAt = 0L
    /** v1.4.37-beta39 (P4) - the page's own threads report (the stage
     *  line's cache; '?' until the page lands its lib). */
    @Volatile private var lastThreads: String? = null

    /** v1.4.37-beta40 (P7) — the live-lane accessor: the page's own
     *  threads= cores= sab= iso= report (the stage line's cache) for
     *  the live-stamp line — the lane truth the field decides on. */
    @JvmStatic
    fun lane(): String? = lastThreads

    /** v1.4.37-beta109 (P3) — unload the Moonshine WebView host when the
     *  TinyASR engine takes over (the never-two-engines-resident law). */
    @JvmStatic
    @Synchronized
    fun releaseHost() {
        try { host?.destroy() } catch (_: Throwable) {}
        host = null
        hostAliveAt = 0L
    }

    /** one host per process (rebuilt after a destroy, and after a TIER
     *  flip — v1.4.37-beta39 (P4): the page must re-name the model the
     *  disk now carries, the model-name law's per-tier shape). */
    @Synchronized private fun host(a: Activity): Host {
        val h = host
        val wantModel = setFor(a).name
        if (h != null && h.builtModel == wantModel
                && System.currentTimeMillis() - hostAliveAt < 600_000L) return h
        h?.destroy()
        val nh = Host(a)
        host = nh
        hostAliveAt = System.currentTimeMillis()
        return nh
    }

    /**
     * THE DECODE DOOR: [wav] is a complete WAV (44-byte header + PCM16
     * mono 16 kHz); the transcript rides [done] on the UI thread, a
     * failure rides [fail] (UI thread too).
     */
    @JvmStatic
    fun transcribe(a: Activity, wav: ByteArray,
                   done: (String) -> Unit, fail: (String) -> Unit) {
        if (!ready(a)) { fail("no-model"); return }
        val b64 = android.util.Base64.encodeToString(
            wav, android.util.Base64.NO_WRAP)
        // v1.4.37-beta31 (P8) — THE DECODE EVIDENCE (the vaguer-description
        // law): the next "the voice does not recognise what I say" report
        // carries the audio seconds + the decode ms + the transcript length
        // — a 2.1 s clip decoding in 3 s to len=0 names a MODEL problem;
        // len=7 names a hearing-the-user problem; the line rides the
        // wrapped callback, not the raw one.
        // v1.4.37-beta32 (P1) — THE FAIL TWIN rides the same law (the
        // beta31 field report had NO voice lines at all: the fail path
        // was silent, so the model-name 404 corpse was invisible — now
        // every decode failure names its reason; a "model fetch" fail
        // line is the stale-page/model-mismatch read-back).
        // v1.4.37-beta34 (P3) — THE SELF-HEAL rides the fail twin: a
        // model-shaped failure (onnx/wasm/session markers in the error)
        // wipes the model set once per process and re-offers the download
        // (the integrity law's in-session leg — the prime suspect for
        // "the waves move but no text ever forms" was a floor-passing
        // TRUNCATED body served to the ONNX runtime, which then rejects
        // every session build; the wipe + the manifest-verified re-download
        // lands a known-good set).
        val t0 = android.os.SystemClock.elapsedRealtime()
        val secs = (wav.size - 44) / 32000.0
        fun wrapDone(s: String) {
            try {
                // v1.4.37-beta39 (P4) - model= names the TIER that served
                // (base/tiny) and threads= the page's own WASM lane report
                // (the brief's exact diag; the slow-device class reads its
                // answer off one line now)
                Diag.log(a, "voice decode ms="
                        + (android.os.SystemClock.elapsedRealtime() - t0)
                        + " model=" + setFor(a).name
                        + " threads=" + (lastThreads ?: "?")
                        + " audio=" + String.format("%.1f", secs) + "s"
                        + " tokens=" + (s.trim().split(Regex("\\s+"))
                                .count { it.isNotEmpty() })
                        + " len=" + s.trim().length)
            } catch (_: Throwable) {}
            done(s)
        }
        fun wrapFail(why: String) {
            try {
                Diag.log(a, "voice fail why=" + (why ?: "?")
                        + " model=" + setFor(a).name + " audio=" + String.format("%.1f", secs) + "s")
            } catch (_: Throwable) {}
            try {
                if (selfHealIfModelError(a, why)) {
                    android.os.Handler(android.os.Looper.getMainLooper()).post {
                        try {
                            Fx.toast(a, "Voice model was corrupt — downloading a fresh copy")
                        } catch (_: Throwable) {}
                    }
                }
            } catch (_: Throwable) {}
            fail(why)
        }
        // v1.4.37-beta30 (P5) — THE HOST THREAD LAW (the field: the
        // voice engine downloads fine but crashes after Done — the first
        // decode built the Host WebView ON THE DECODE WORKER THREAD; a
        // WebView constructed or driven off the UI thread throws the
        // thread-affinity error as an UNCAUGHT exception on that worker
        // — the crash screen). The host is now built and driven on the
        // MAIN looper, always: the callbacks were already UI-thread
        // posts, so the caller contract is unchanged.
        android.os.Handler(android.os.Looper.getMainLooper()).post {
            try {
                host(a).run(b64, wav.size - 44, ::wrapDone, ::wrapFail)
            } catch (t: Throwable) {
                fail("host")
            }
        }
    }

    /**
     * v1.4.37-beta30 (P5b) — THE HOST PREWARM: build the decode Host
     * (its WebView + the pipeline page) on the UI thread BEFORE the user
     * finishes speaking, so the first Done tap pays neither the WebView
     * construction nor the pipeline cold build, and the decode thread
     * never constructs a View. Idempotent per 10-minute host lifetime.
     */
    @JvmStatic
    fun prewarmHost(a: Activity) {
        try {
            // v1.4.37-beta34 (P3) — THE LEGACY VERIFY rides the prewarm (once
            // per process, background thread): a floor-passing TRUNCATED
            // body is the prime no-text suspect; the sweep probes the remote
            // totals and wipes the mismatch, so the download offer re-arms
            // before the user ever taps Done on a dead set.
            try { verifyModelIntegrityAsync(a) } catch (ignored: Throwable) {}
            android.os.Handler(android.os.Looper.getMainLooper()).post {
                try { host(a) } catch (ignored: Throwable) {}
            }
        } catch (ignored: Throwable) {}
    }

    /**
     * v1.4.37-beta30 (P6) — THE LIVE-CAPTION DOOR: decode the audio-so-
     * far NOW (a snapshot WAV), delivering the partial transcript to
     * [live] on the UI thread. Never blocks, never fails loudly — a busy
     * or cold pipe just skips the beat.
     */
    @JvmStatic
    fun liveDecode(a: Activity, wav: ByteArray, live: (String) -> Unit) {
        try {
            if (!ready(a)) return
            if (wav.size <= 44) return
            val b64 = android.util.Base64.encodeToString(
                wav, android.util.Base64.NO_WRAP)
            android.os.Handler(android.os.Looper.getMainLooper()).post {
                try { host(a).liveDecode(b64, wav.size - 44, live) }
                catch (ignored: Throwable) {}
            }
        } catch (ignored: Throwable) {}
    }

    // -------------------------------------------------------- the capture

    /** THE CAPTURE: 16 kHz mono PCM16 through AudioRecord — the model's
     *  own sample rate (no resample, no codec roulette). [onLevel] rides
     *  the UI thread (0..100, the overlay's pulse); stop() returns the
     *  WAV bytes (or null when nothing was captured).
     *  v1.4.37-beta33 (P2) — THE NOISE-GATE LAW (the field: "the voice
     *  engine probably has a lot of noise as when I don't speak, still
     *  there is a wave form. As a result I don't get any result at all —
     *  like no text is formed to search"). THE CORPSE: the waveform drew
     *  the RAW RMS (mic self-noise + ambient + AGC pumping reads 50-300
     *  even in silence), so the wave always moved AND the decoder got
     *  fed pure noise (a garbage-in-garbage-out decode — no text). THE
     *  LAW, three legs: (1) THE ADAPTIVE FLOOR — a running ambient floor
     *  (decays toward every quiet chunk, drifts up slowly) and the wave
     *  draws RMS-ABOVE-FLOOR (silence now reads FLAT, the wave moves only
     *  for speech); (2) THE SPEECH SEEN FLAG — a chunk above floor*2.5+120
     *  marks real speech: stop() with NO speech seen answers null (the
     *  honest "Didn't hear you — no decode burn") and the live-caption
     *  beat only fires around speech (noise-only beats never burn the
     *  pipe); (3) THE TRIM — the returned WAV keeps the speech region
     *  with 240 ms pads (leading/trailing noise drops out — the decoder
     *  sees words, not room). */
    class Capture(private val onLevel: (Int) -> Unit,
                 private val onLive: ((ByteArray) -> Unit)? = null,
                 /** v1.4.37-beta37 (P7) — THE VAD AUTO-STOP (the brief's own
                  *  ask, verified against the beta36 log: the captures ran
                  *  secs=9.0/19.3 with NO auto-stop — the user had to tap
                  *  Done on a slow WASM pipe every single time): after real
                  *  speech, ~1.3 s of silence fires [onVadSilence] ONCE on
                  *  the main thread — the overlay runs the exact Done path
                  *  (finalize + decode the trimmed capture). A PAUSE that
                  *  outruns the window simply re-arms the mic through the
                  *  existing no-burn leg — Chrome's own voice search shape. */
                 private val onVadSilence: (() -> Unit)? = null) {
        private var rec: AudioRecord? = null
        private var thread: Thread? = null
        @Volatile private var running = false
        private val buf = ByteArrayOutputStream()
        private var lastLive = 0L
        // v1.4.37-beta33 (P2) — the noise-gate state: the adaptive ambient
        // floor, the speech-seen flag, the last speech stamp (the wave + the
        // live beat + the stop verdict all read the GATED values)
        @Volatile private var noiseFloor = 240.0
        @Volatile private var speechSeen = false
        @Volatile private var lastSpeechAt = 0L
        // v1.4.37-beta35 (P3) — THE AMPLITUDE-AGNOSTIC GATE (the field:
        // "the voice engine still fails to produce any texts from my
        // voice"): the old gate demanded rms > floor*2.5+120 — an ABSOLUTE
        // amplitude bar that a low-gain mic (many OEM builds cap the
        // VOICE_RECOGNITION source) NEVER clears: speech RMS 1.5-2x above
        // a quiet floor still loses, speechSeen never sets, stop()
        // answers null, no decode, NO TEXT, no diag — while the WAVE
        // (rms-floor normalized) visibly moves the whole time. THE LAW:
        // the gate errs toward DECODING now — several OR'ed criteria
        // (the old absolute one kept, a relative one for low-gain mics,
        // a dynamic-range one that watches the capture's own min/max):
        // a false positive costs one wasted decode; a false negative was
        // the whole corpse. The peak/floor ride the gate-null diag so the
        // next log names the mic's own scale.
        @Volatile private var peakRms = 0.0
        @Volatile private var minRms = 1.0e9
        // v1.4.37-beta38 (P4) — THE MEDIAN BAND (the VAD-starvation corpse,
        // root-caused from the field log's own numbers: floor=1 with an
        // 8.3 s capture and NO vad=stop — on a quiet mic the DYN bar
        // (peak>min*3.5 && rms>min*2.2) degenerates to near-zero
        // thresholds (min≈1-3), so EVERY noise chunk re-marked speech
        // and lastSpeechAt stayed fresh forever — the 1.3 s silence
        // window never elapsed; the same numbers starved the trim
        // (audio=0.7s of an 8.3s capture) and the decode got a
        // sliver (tokens=0). THE LAW: a 12-chunk ring (~1.5 s) of chunk
        // RMS values keeps a running MEDIAN — the noise band's own
        // center — and the low-gain speech criterion becomes
        // rms > med*1.35+20 (replacing the floor-relative bar whose
        // additive term collapsed with the floor). The median ALSO
        // rises while speech runs (speech chunks enter the ring), so
        // post-speech silence sits FAR below it — no re-mark, the
        // window elapses, vad=stop fires. med= rides the capture line
        // so the next log names the noise band's center.
        private val medRing = DoubleArray(12)
        @Volatile private var medN = 0
        private var medIdx = 0
        @Volatile private var medVal = -1.0
        private fun medPush(rms: Double) {
            try {
                medRing[medIdx] = rms
                medIdx = (medIdx + 1) % medRing.size
                if (medN < medRing.size) medN++
                val filled = if (medN >= medRing.size) medRing else medRing.copyOf(medN)
                filled.sort()
                medVal = filled[filled.size / 2]
            } catch (_: Throwable) {}
        }
        // v1.4.37-beta35 (P3) — the capture's own app context (the gate-null
        // diag's logger; set at start()).
        @Volatile private var awakeCtx: Context? = null

        fun start(ctx: Context): Boolean {
            if (running) return true
            running = true
            awakeCtx = ctx.applicationContext
            try {
                val sr = 16_000
                val min = AudioRecord.getMinBufferSize(sr,
                    AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
                // v1.4.37-beta31 (P4) — THE ASR-GRADE SOURCE (the field:
                // "the voice recognition does not seem to recognise what
                // I say clearly or at all"): the raw MIC source hands the
                // model UNPROCESSED audio — no noise suppression, no gain —
                // and a quiet or noisy room decodes into garbage. The
                // VOICE_RECOGNITION source routes through the device's own
                // voice-processing chain (NS/AGC — the same path the system
                // recognizer records); where an OEM refuses it the honest
                // fallback is the plain MIC (a source that fails to
                // initialize never blocks the mic).
                @SuppressLint("MissingPermission")   // the caller owns the grant
                var r: android.media.AudioRecord? = null
                try {
                    r = AudioRecord(android.media.MediaRecorder.AudioSource.VOICE_RECOGNITION,
                        sr, AudioFormat.CHANNEL_IN_MONO,
                        AudioFormat.ENCODING_PCM_16BIT, min * 2)
                } catch (t: Throwable) { r = null }
                if (r == null || r.state != android.media.AudioRecord.STATE_INITIALIZED) {
                    try { r?.release() } catch (_: Throwable) {}
                    r = AudioRecord(MediaRecorder.AudioSource.MIC, sr,
                        AudioFormat.CHANNEL_IN_MONO,
                        AudioFormat.ENCODING_PCM_16BIT, min * 2)
                }
                if (r == null || r.state != android.media.AudioRecord.STATE_INITIALIZED) {
                    running = false; return false
                }
                rec = r
                r.startRecording()
                thread = Thread({
                    try {
                        val chunk = ShortArray(2048)
                        val main = Handler(Looper.getMainLooper())
                        var lastUi = 0L
                        while (running) {
                            val n = r.read(chunk, 0, chunk.size)
                            if (n <= 0) continue
                            val b = ByteArray(n * 2)
                            var sum = 0L
                            for (i in 0 until n) {
                                val v = chunk[i].toInt()
                                sum += (v * v).toLong()
                                b[i * 2] = (v and 0xff).toByte()
                                b[i * 2 + 1] = ((v shr 8) and 0xff).toByte()
                            }
                            synchronized(buf) { buf.write(b) }
                            val now = android.os.SystemClock.uptimeMillis()
                            // v1.4.37-beta33 (P2) — THE ADAPTIVE FLOOR +
                            // THE SPEECH GATE (the noise-gate law's live
                            // half): the floor decays toward every quiet
                            // chunk (a floor only silence can lower) and
                            // drifts up toward a louder room so the
                            // baseline re-tracks; a chunk above
                            // floor*2.5+120 marks speech (the wave and the
                            // live beat read the GATED values from here).
                            val rms = Math.sqrt(sum.toDouble() / n)
                            if (rms > peakRms) peakRms = rms
                            if (rms < minRms) minRms = rms
                            medPush(rms)
                            if (rms < noiseFloor) {
                                noiseFloor = 0.7 * noiseFloor + 0.3 * rms
                            } else {
                                noiseFloor = Math.min(noiseFloor + 0.001, rms * 0.9)
                            }
                            // v1.4.37-beta35 (P3) — THE AMPLITUDE-AGNOSTIC
                            // SPEECH GATE: the old single absolute bar
                            // (floor*2.5+120) never cleared on low-gain mics —
                            // the "wave moves, no text, no diag" corpse.
                            // v1.4.37-beta38 (P4) — THE MEDIAN BAND LAW: the
                            // gate fires on ANY of (a) the old absolute bar
                            // (a loud mic, unchanged); (b) the MEDIAN bar
                            // rms > med*1.35+20 (replaces the floor-relative
                            // bar — its additive term collapsed with the
                            // floor on a quiet mic and marked every noise
                            // chunk, starving the VAD silence window; the
                            // ring median names the noise band's own center
                            // and only real speech clears it — the first
                            // ~1 s keeps the old floor-relative bar until
                            // the ring arms at 8 samples); (c) the
                            // DYNAMIC-RANGE bar, now gated by the median too
                            // (on a quiet mic min≈1-3 degenerated it into a
                            // near-zero bar that marked EVERYTHING — the
                            // VAD-starvation corpse's own engine).
                            val med = medVal
                            val abs1 = rms > noiseFloor * 2.5 + 120.0
                            val rel = if (med > 0.0 && medN >= 8)
                                    rms > med * 1.35 + 20.0
                            else rms > noiseFloor * 1.6 + 25.0
                            val dyn = peakRms > minRms * 3.5 && rms > minRms * 2.2
                                    && (med <= 0.0 || rms > med * 1.25)
                            if (abs1 || rel || dyn) {
                                speechSeen = true
                                lastSpeechAt = now
                            }
                            // v1.4.37-beta37 (P7) — THE VAD AUTO-STOP: speech
                            // happened, then ~1.3 s of silence — the user
                            // finished their query; fire the Done path once
                            // (the main-thread hop is the overlay's own law).
                            if (onVadSilence != null && speechSeen
                                    && lastSpeechAt > 0
                                    && now - lastSpeechAt > 1300L) {
                                running = false
                                try {
                                    Handler(Looper.getMainLooper()).post {
                                        try { onVadSilence.invoke() } catch (x3: Throwable) {}
                                    }
                                } catch (x4: Throwable) {}
                                break
                            }
                            // v1.4.37-beta30 (P6) — the LIVE-CAPTION PUMP:
                            // v1.4.37-beta31 (P4) — THE 1 s BEAT (the
                            // field: "I want to see what I said added
                            // every 1 second instead of 2.5s"): the beat
                            // drops to 1 s and the first-caption gate to
                            // 1.0 s of speech — the caption grows at
                            // conversational cadence, not lecture cadence;
                            // a busy pipe still skips (a caption may lag a
                            // beat, never delay the word).
                            // v1.4.37-beta33 (P2) — the beat fires only
                            // around REAL speech (now-lastSpeech < 2.5 s —
                            // a noise-only second never burns a decode).
                            if (onLive != null && now - lastLive > 1000
                                    && buf.size() >= 16_000 * 2
                                    && now - lastSpeechAt < 2500) {
                                lastLive = now
                                val snap = synchronized(buf) { buf.toByteArray() }
                                try { onLive?.invoke(snap) } catch (x2: Throwable) {}
                            }
                            if (now - lastUi > 120) {
                                lastUi = now
                                // the wave draws RMS-ABOVE-FLOOR (silence
                                // reads FLAT — the field's own ask)
                                val lvl = ((rms - noiseFloor) / 650.0)
                                        .coerceIn(0.0, 1.0)
                                main.post { onLevel((lvl * 100).toInt()) }
                            }
                        }
                    } catch (_: Throwable) {
                    }
                }, "bolt-voice-mic").also { it.start() }
                return true
            } catch (t: Throwable) {
                running = false
                return false
            }
        }

        /** stop the mic and return the WAV (null when under ~0.3 s of
         *  audio — a tap, not a phrase — or when THE NOISE GATE never saw
         *  speech: v1.4.37-beta33 (P2), the honest no-burn answer for a
         *  silence-only capture — the field's "wave form moves but no
         *  text is formed" was pure noise fed to the decoder). The body
         *  TRIMS to the speech region (a 100 ms-RMS envelope, a speech
         *  mask, 240 ms pads) so the decoder sees words, not room. */
        fun stop(): ByteArray? {
            running = false
            try { thread?.join(1500) } catch (_: Throwable) {}
            try { rec?.stop(); rec?.release() } catch (_: Throwable) {}
            rec = null
            val pcm: ByteArray
            synchronized(buf) { pcm = buf.toByteArray() }
            // v1.4.37-beta36 (P6) — THE CAPTURE VERDICT (the stage/timing
            // breakdown: the stop names its numbers so a slow/broken
            // session is attributable to a STAGE — the brief's own diag
            // spec). verdict=short (<0.3 s), gate (no speech seen — the
            // honest no-burn), speech (the decode rides).
            val verdict: String
            if (pcm.size < 16_000 * 2 * 3 / 10) verdict = "short"
            else if (!speechSeen) verdict = "gate"
            else verdict = "speech"
            try {
                Diag.log(awakeCtx, "voice capture sr=16000"
                        + " secs=" + String.format("%.1f", pcm.size / 32000.0)
                        + " frames=" + (pcm.size / 2)
                        + " peak=" + peakRms.toInt()
                        + " floor=" + noiseFloor.toInt()
                        // v1.4.37-beta38 (P4) — the MEDIAN band's center +
                        // the TRIM verdict ride the capture line: med= names
                        // the noise band the speech gate now reads, and
                        // trims= names what the trim kept (the 0.7s-of-8.3s
                        // corpse is countable now — a starving trim names
                        // itself in the same line as the gate that fed it).
                        + " med=" + (if (medVal > 0) medVal.toInt() else 0)
                        + " verdict=" + verdict)
            } catch (_: Throwable) {}
            if (pcm.size < 16_000 * 2 * 3 / 10) return null   // <0.3 s
            // v1.4.37-beta35 (P3) — THE GATE-NULL DIAG (the same field's
            // evidence law): a null answer is never silent again — the
            // seconds + the peak/floor numbers name the mic's own scale on
            // the device, and the next "no text" log tells whether the
            // gate (peak~floor = a dead mic gate) or the decode owned it.
            if (!speechSeen) {
                return null   // the noise gate: no decode burn
            }
            val rawSecs = pcm.size / 32000.0
            val trimmed = trimSpeech(pcm)
            try {
                if (trimmed.size != pcm.size) {
                    Diag.log(awakeCtx, "voice trim kept=" + String.format("%.1fs", trimmed.size / 32000.0)
                            + " of=" + String.format("%.1fs", rawSecs))
                }
            } catch (_: Throwable) {}
            return wav(trimmed)
        }

        /** v1.4.37-beta33 (P2) — THE SPEECH TRIM (the noise-gate law's
         *  decode half): a 100 ms-envelope over the PCM, a speech mask,
         *  the speech region + 240 ms pads. All-speech or trim-failure
         *  keeps the whole capture (the honest fallback — never a
         *  shorter-than-spoken answer).
         *  v1.4.37-beta38 (P4) — THE RELATIVE TRIM GATE: the old mask bar
         *  (p10*2.5+120 — an absolute-flavored bar wearing a percentile
         *  hat) cut low-gain speech to slivers on a quiet mic (the
         *  field's own numbers: 0.7 s kept of an 8.3 s capture -> the
         *  decode got a fragment -> tokens=0). The beta35 amplitude-
         *  agnostic law now owns the trim too: the mask bar is
         *  p10*1.9+25 — RELATIVE-first, scale-adaptive both ways (a quiet
         *  mic's p10≈2 gates at ~29; a loud room's p10≈100 gates at
         *  215) — the decoder finally receives the whole spoken region. */
        private fun trimSpeech(pcm: ByteArray): ByteArray {
            try {
                val sr = 16_000
                val frame = sr / 10   // 100 ms in samples
                val nFrames = pcm.size / 2 / frame
                if (nFrames < 4) return pcm
                val env = DoubleArray(nFrames)
                for (f in 0 until nFrames) {
                    var sum = 0.0
                    val base = f * frame
                    for (i in 0 until frame) {
                        val lo = pcm[(base + i) * 2].toInt() and 0xff
                        val hi = pcm[(base + i) * 2 + 1].toInt() and 0xff
                        val v = lo or (hi shl 8)
                        val s = if (v >= 32768) v - 65536 else v
                        sum += (s * s).toDouble()
                    }
                    env[f] = Math.sqrt(sum / frame)
                }
                val sorted = env.copyOf().also { it.sort() }
                val floor = sorted[(sorted.size * 0.1).toInt()
                        .coerceIn(0, sorted.size - 1)]
                // v1.4.37-beta38 (P4) — the relative trim gate (see the
                // header): p10*1.9+25 replaces p10*2.5+120.
                val gate = floor * 1.9 + 25.0
                var first = -1
                var last = -1
                for (f in 0 until nFrames) {
                    if (env[f] > gate) {
                        if (first < 0) first = f
                        last = f
                    }
                }
                if (first < 0) return pcm
                val padFrames = 3   // ~240 ms (3 x 100 ms)
                val f0 = (first - padFrames).coerceAtLeast(0)
                val f1 = (last + 1 + padFrames).coerceAtMost(nFrames)
                val s0 = f0 * frame * 2
                val s1 = f1 * frame * 2
                if (s0 <= 0 && s1 >= pcm.size) return pcm
                val out = ByteArray(s1 - s0)
                System.arraycopy(pcm, s0, out, 0, out.size)
                return out
            } catch (_: Throwable) {
                return pcm
            }
        }

        fun cancel() {
            running = false
            try { thread?.join(800) } catch (_: Throwable) {}
            try { rec?.stop(); rec?.release() } catch (_: Throwable) {}
            rec = null
        }

        companion object {
            /** THE WAV WRAP: a 44-byte RIFF header + the PCM body —
             *  little-endian mono 16 kHz 16-bit (the format the page's
             *  pcmToFloat decodes). */
            fun wav(pcm: ByteArray): ByteArray {
                val total = 44 + pcm.size
                val h = ByteArray(44)
                fun le(off: Int, v: Int, len: Int) {
                    for (i in 0 until len) h[off + i] = ((v shr (8 * i)) and 0xff).toByte()
                }
                "RIFF".toByteArray().copyInto(h, 0)
                le(4, total - 8, 4)
                "WAVE".toByteArray().copyInto(h, 8)
                "fmt ".toByteArray().copyInto(h, 12)
                le(16, 16, 4)          // chunk size
                le(20, 1, 2)            // PCM
                le(22, 1, 2)            // mono
                le(24, 16_000, 4)       // sample rate
                le(28, 32_000, 4)       // byte rate
                le(32, 2, 2)            // block align
                le(34, 16, 2)           // bits per sample
                "data".toByteArray().copyInto(h, 36)
                le(40, pcm.size, 4)
                val out = ByteArray(total)
                h.copyInto(out, 0)
                pcm.copyInto(out, 44)
                return out
            }
        }
    }
}
