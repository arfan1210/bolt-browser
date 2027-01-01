package com.bolt.browser.util

import android.app.Activity
import android.app.AlertDialog
import android.app.Dialog
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.net.ConnectivityManager
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import android.util.Base64
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.Window
import android.webkit.ConsoleMessage
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import org.json.JSONArray
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.CountDownLatch
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicBoolean

/**
 * v1.3.72 — TRANSLATE SCREEN (new code → Kotlin; the standing language
 * rule). The v1.3.71 field report asked for it plainly: "add something
 * like translate screen (you know so that it can translate even on
 * images like for example manga in japanese to english)".
 *
 * v1.3.73 — THE SIZE LAW REWRITE. The v1.3.72 build shipped ML Kit's
 * BUNDLED OCR models and the APK jumped 2,541,549 B -> 23,426,101 B;
 * the user's law is a super-light base APK (≤ 5-6 MB — "22mb is much
 * higher than I can afford"). The bundled models are gone. OCR now runs
 * in a headless 1×1 WebView ([OcrHost]) on tesseract.js 5.1.1 (pinned,
 * LSTM-only wasm core) — the engine and the tessdata_fast language
 * models are fetched ONCE on demand and cached; the APK carries only a
 * 4 KB host page. No Google Play Services, no bundled models, works on
 * every device whose WebView has WebAssembly.
 *
 * v1.3.74 — THE MANGA PASS + THE AI BRANCH (the user's report: "it is
 * not detecting all the texts I see in a random japanese manga panel,
 * and the part it does detect, I am seeing random gibberish"). Two
 * cures ride the same on-demand law:
 *  - MANGA PREPROCESSING: a fit-to-screen manga capture leaves CJK
 *    strokes 12-18 px tall — below tesseract's comfort zone (that is
 *    the missed lines AND the gibberish). Manga scripts now feed the
 *    engine a ×2-upscaled, grayscale, percentile-contrast-stretched
 *    PNG (line art hates JPEG ringing), and a "Manga HD" script pulls
 *    tessdata_best jpn_vert (14.3 MB, one time, metered-confirmed) for
 *    the accuracy the fast model cannot reach on stylized art.
 *  - THE AI SCRIPT (row #1 in the picker): the screenshot goes to a
 *    vision LLM (Gemini free tier or any OpenAI-compatible endpoint)
 *    that reads manga better than any OCR the APK could afford — see
 *    util/AiBridge.kt for the feasibility verdict on the user's
 *    account-linking idea. The picker opens the key setup when no key
 *    is configured; a per-run confirm states exactly what leaves the
 *    device. Boxes come back on a 1000×1000 normalized grid.
 *
 * v1.3.75 — THE HONEST BUGFIX PASS (the user's report: "The AI mode also
 * is pretty buggy with no option to change inputs I once make"). The AI
 * stage's three v1.3.74 wounds: (1) the Gemini reply envelope was never
 * unwrapped, so every Gemini run "found no text" (fixed in AiBridge);
 * (2) the key-setup link navigated the CURRENT TAB — the manga image's
 * own tab — away to AI Studio (now a new tab via the opener
 * BrowserActivity passes in); (3) saving a key dead-ended the run (now
 * the capture continues). The picker gains an "AI settings" neutral
 * button — provider/key/model/base editable ANY time — and the AI
 * request ate a 2200 px image until v1.4.12's payload diet (1280 px
 * q75, ~200 KB — the mobile-network timeout/400/413 class). 
 * startWithScript() is the Bolt AI panel's direct entry.
 *
 * The pipeline:
 *
 *   capture (PixelSnap.viewShot — the window compositor's own PixelCopy
 *     path, the v1.3.40-proven GPU-true capture)
 *     → mode pick (AI — the primary; Basic OCR — the universal
 *       no-AI fallback, EN+JP+CN in one pass; remembered)
 *     → downscale ≤1600 px + JPEG q90 (AI: ≤1280 px q75), pushed to the
 *       OCR WebView in
 *       ~200 KB chunks (binder-safe)
 *     → OCR (tesseract.js; language models served from filesDir by
 *       shouldInterceptRequest at https://bolt.ocr/tess — never real
 *       network; paragraph-level units, the same granularity ML Kit's
 *       textBlocks gave; CJK space noise stripped)
 *     → translate (every OCR block through [PageTranslate.gtx] — the
 *       SAME endpoint, SAME SSRF whitelist and SAME dual-shape parser
 *       the page engine rides; one translation channel everywhere)
 *     → overlay (a full-screen dialog: the capture with each block's
 *       translation drawn OVER the original — the box fill and text
 *       color follow the region's sampled luminance, text auto-shrinks
 *       to fit the block, tap a box for the original + Copy, a language
 *       chip re-translates into any target, an OCR chip re-runs with a
 *       different script, Save renders the overlay into the bitmap and
 *       files it under Pictures).
 *
 * Privacy posture: the screenshot NEVER leaves the device — the OCR runs
 * in our own headless WebView against local model files, and the only
 * network touches are (a) the pinned cdn.jsdelivr.net engine download
 * and (b) the same translate endpoint the page translator already uses,
 * carrying the recognized TEXT (never the image). On metered connections
 * the one-time model download asks first.
 */
object ScreenTranslate {

    /** hosts NOTHING of its own — every translation goes through PageTranslate.gtx */
    private val POOL: ExecutorService = Executors.newFixedThreadPool(4) { r ->
        Thread(r, "bolt-scr").apply { isDaemon = true }
    }
    private val main = Handler(Looper.getMainLooper())

    /** cap per screen — line-level units, so dense pages get more of them
     *  (v1.3.74: 120 -> 160 — a busy manga page is line-dense) */
    private const val MAXBLK = 160

    // ---------------- v1.3.73: the script presets + model law ----------------

    /** v1.3.78 — TWO MODES, AT THE USER'S WORD (then v1.4.26 grew the
     *  MANGA pair back: the v1.4.25 fixed grid covers the art and leaves
     *  speech bubbles — the bubble-aware round restores the v1.3.74 line:
     *  AI Page (the grid, general pages) vs Manga (bubbles) vs Basic OCR.)
     *  "ai" = the AI Page grid (per-tile OCR + one text pass + per-tile
     *  vision cards on FIXED cells — full-page coverage); "auto" = the
     *  universal no-AI fallback; "manga"/"mangahd" = the BUBBLE-AWARE
     *  pass (jpn_vert OCR on the manga-preprocessed image, one card per
     *  speech bubble, HD = tessdata_best). */
    private val SCRIPT_KEYS = arrayOf("ai", "auto", "manga", "mangahd")
    private val SCRIPT_LABELS = arrayOf(
        "AI Page \u2014 grid OCR + one AI text pass (full page)",
        "Basic OCR \u2014 no AI (works offline of the AI key)",
        "Manga \u2014 bubble-aware (speech bubbles, vertical JP)",
        "Manga HD \u2014 the accurate vertical model (14 MB, one time)")

    private fun langsOf(k: String): Array<String> {
        // v1.4.24 — THE SOURCE-LANGUAGE LAW (the hardcoded-OCR-language
        // corpse: "screen translate very inaccurate"): v1.3.78 froze the
        // universal OCR pass to chi_sim+jpn+eng — the manga-era default —
        // and LANG_OK served nothing else, so any OTHER source script
        // (Bangla, Hindi, Arabic, Russian, ...) extracted almost nothing
        // (the field log: a full 720x1353 screen -> chars=50 lines=5) and
        // the hybrid then translated a tiny fraction of the screen. The
        // SOURCE language is now a user pick — SEPARATE from the translate
        // TARGET — spanning the app's own translate language list, with
        // "auto" keeping the legacy CN+JP+EN trio for the manga case;
        // the default is eng (Latin script), NOT chi_sim+jpn. The script
        // argument stays for call-shape compat; the pack decides.
        // v1.4.28 — THE VERT-FAMILY TRIM (the "OCR fails universally"
        // report): the wasm tesseract engine rejects the jpn_vert /
        // jpn_vertb model family outright (parameter warnings, chars=0
        // lines=0), and a poisoned worker takes later runs down with it.
        // The TRUSTED OCR languages are eng + chi_sim (field-proven on
        // other sites); "auto" drops to that pair — Japanese screens ride
        // the vision fallback (or the Manga mode's vision-primary path).
        val p = lastSrc ?: "eng"
        return if (p == "auto") arrayOf("chi_sim", "eng") else arrayOf(p)
    }

    /** v1.4.24 — the memoized source-language choice ("scrSrc" pref;
     * every pipeline entry resolves it BEFORE any langsOf call). */
    @Volatile private var lastSrc: String? = null
    private fun srcPack(a: Context): String {
        val mem = lastSrc
        if (mem != null && mem.isNotEmpty()) return mem
        var p = try { Prefs.get(a).s("scrSrc", "eng") } catch (t: Throwable) { "eng" }
        if (p != "auto" && p !in LANG_OK) p = "eng"
        lastSrc = p
        return p
    }
    private fun setSrc(a: Context, pack: String) {
        lastSrc = pack
        try { Prefs.get(a).set("scrSrc", pack) } catch (t: Throwable) {}
    }

    /** v1.4.24 — translate_codes -> the tesseract pack ids (the source
     * picker serves exactly the languages the app already lists). */
    private fun tessPackOf(code: String): String? = when (code) {
        "en" -> "eng"; "bn" -> "ben"; "hi" -> "hin"; "es" -> "spa"
        "ar" -> "ara"; "fr" -> "fra"; "de" -> "deu"; "pt" -> "por"
        "ru" -> "rus"; "zh-CN" -> "chi_sim"; "ja" -> "jpn"; "ko" -> "kor"
        "id" -> "ind"; "tr" -> "tur"; "ur" -> "urd"; "vi" -> "vie"
        else -> null
    }

    private fun scriptLabel(k: String): String = when (k) {
        "ai" -> "AI Page"; "manga" -> "Manga"; "mangahd" -> "Manga HD"; else -> "Basic" }

    /** v1.4.24 — the label the OCR-language door shows for a pack. */
    private fun srcLabelOf(a: Context, pack: String): String {
        if (pack == "auto") return "Auto (CN+JP+EN)"
        try {
            val codes = a.resources.getStringArray(com.bolt.browser.R.array.translate_codes)
            val langs = a.resources.getStringArray(com.bolt.browser.R.array.translate_langs)
            for (i in codes.indices) if (tessPackOf(codes[i]) == pack) return langs[i]
        } catch (t: Throwable) {}
        return pack
    }

    /** v1.4.24 — THE LOW-YIELD LAW: fewer non-whitespace characters than
     *  this on a full-screen capture means the OCR pass read only UI
     *  chrome or failed on the script entirely (the field log's 720x1353
     *  screen -> chars=50) — translating that sparse fragment looks
     *  broken. The vision model then reads the whole screen instead —
     *  language-agnostic, the accuracy safety net. The hybrid (OCR
     *  boxes + ONE textTranslate) runs only when OCR read WELL.
     *  v1.4.25: the floor now gates the AGGREGATE grid yield (a screen
     *  whose six tiles together read under this is vision territory);
     *  the per-tile decision rides [TILE_FLOOR]. */
    private const val YIELD_FLOOR = 120

    /** v1.4.28 — the manga pair's privacy latch (vision-primary sends the
     *  bubble-region images; the "ai" latch's wording says text-only, so
     *  the manga confirm carries its own words). */
    @Volatile private var mangaConfirmed = false

    /** v1.4.25 — THE GRID LAW (the thin-strip corpse: OCR chars=54
     *  lines=5 -> the vision fallback -> "vision ok lines=1" — ONE
     *  hallucinated box_2d painted a right-edge strip and the REST of
     *  the page stayed untranslated). The screen is GRID-TILED — 2 cols
     *  x 3 rows portrait / 3 x 2 landscape — for BOTH paths: every cell
     *  is OCR'd at NATIVE resolution; a cell OCR under-reads (< TILE_FLOOR
     *  chars) -> a per-tile VISION text-only pass is overlaid on THAT
     *  CELL. The model's box_2d is NEVER trusted for placement again —
     *  the FIXED grid regions place everything, so full-page coverage is
     *  geometric, not hallucination-dependent. */
    private const val TILE_FLOOR = 20

    /** v1.4.25 — PURE (probe-pinned): the grid geometry — 2 cols x 3 rows
     *  portrait (h >= w), 3 x 2 landscape; the last row/col absorbs the
     *  remainder so the cells tile the WHOLE bitmap exactly. */
    internal fun gridOf(w: Int, h: Int): Array<IntArray> {
        val cols = if (h >= w) 2 else 3
        val rows = if (h >= w) 3 else 2
        val cw = w / cols
        val ch = h / rows
        val out = ArrayList<IntArray>(cols * rows)
        for (r in 0 until rows) {
            for (c in 0 until cols) {
                val x = c * cw
                val y = r * ch
                val rw = if (c == cols - 1) w - x else cw
                val rh = if (r == rows - 1) h - y else ch
                out.add(intArrayOf(x, y, rw, rh))
            }
        }
        return out.toTypedArray()
    }

    /** v1.4.25 — PURE (probe-pinned): the MILD percentile contrast — a
     *  2/98 luminance stretch, bounded. The manga-era hard stretch hurt
     *  general text (the v1.4.24 under-read); this one only lifts faint
     *  ink so JPEG'd small text survives tesseract. The mapping:
     *  lum <= p2 -> 0, lum >= p98 -> 255, linear between. */
    internal fun stretchOf(p2: Int, p98: Int, lum: Int): Int {
        if (p98 <= p2) return lum
        val f = (lum - p2) * 255 / (p98 - p2)
        return f.coerceIn(0, 255)
    }

    /** in-place mild stretch on a tile bitmap (256-bin histogram of the
     *  REC-601 luminance — the SAME luminance the stretch maps; grayscale
     *  output: OCR tiles feed tesseract, color carries nothing for it). */
    private fun mildContrast(bmp: Bitmap) {
        try {
            val w = bmp.width
            val h = bmp.height
            if (w <= 0 || h <= 0 || w * h > 4_000_000) return
            val px = IntArray(w * h)
            bmp.getPixels(px, 0, w, 0, 0, w, h)
            val lum = IntArray(px.size)
            val hist = IntArray(256)
            for (i in px.indices) {
                val p = px[i]
                val y = (299 * (p and 0xFF) + 587 * ((p shr 8) and 0xFF) +
                        114 * ((p shr 16) and 0xFF)) / 1000
                lum[i] = y
                hist[y]++
            }
            var p2 = 0
            var p98 = 255
            try {
                val total = w * h
                var acc = 0
                for (i in 0 until 256) {
                    acc += hist[i]
                    if (acc >= total * 2 / 100) { p2 = i; break }
                }
                acc = 0
                for (i in 255 downTo 0) {
                    acc += hist[i]
                    if (acc >= total * 2 / 100) { p98 = i; break }
                }
            } catch (_: Throwable) {}
            if (p98 - p2 < 24) return                 // already contrasty
            val map = IntArray(256)
            for (i in 0 until 256) map[i] = stretchOf(p2, p98, i)
            for (i in px.indices) {
                val g = map[lum[i]]
                px[i] = (px[i] and (0xFF shl 24)) or (g shl 16) or (g shl 8) or g
            }
            bmp.setPixels(px, 0, w, 0, 0, w, h)
        } catch (_: Throwable) {}
    }

    /**
     * v1.4.25 — ONE GRID CELL's OCR encode: the NATIVE-resolution crop +
     * the mild stretch + JPEG q92 — NEVER downscaled (the <=1600
     * full-screen encode was the under-read's other half: a modern
     * 1440x3088 screenshot halved to 753x1600 before tesseract ever
     * ran, and small text died). Returns null on a bad crop. The tile
     * bitmap is NOT recycled here — the caller keeps it for the block
     * parser's ink analysis and recycles after.
     */
    private fun cropTile(bmp: Bitmap, rect: IntArray): Bitmap? {
        return try {
            val t = Bitmap.createBitmap(bmp, rect[0], rect[1], rect[2], rect[3])
            mildContrast(t)
            t
        } catch (t: Throwable) { null }
    }

    private fun encodeTile(t: Bitmap, png: Boolean): Enc? {
        return try {
            val bo = ByteArrayOutputStream()
            // v1.4.27 — the PREPROCESS VARIANT's encode: manga tiles ride
            // PNG (line art hates JPEG ringing — the restored v1.3.74 law,
            // per tile now); every other tile keeps the JPEG 92 diet
            if (png) t.compress(Bitmap.CompressFormat.PNG, 100, bo)
            else t.compress(Bitmap.CompressFormat.JPEG, 92, bo)
            Enc(Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP),
                    t.width, t.height)
        } catch (t: Throwable) { null }
    }

    /** v1.4.27 — ONE MANGA TILE's preprocess (the v1.3.74 law applied PER
     *  TILE now — the whole-page pass is retired): the native-resolution
     *  crop, then the x2 NEAREST upscale ([mangaUpscale] — a fit-to-screen
     *  capture leaves CJK strokes 12-18 px tall, under tesseract's
     *  comfort zone), the grayscale HARD 5/95 percentile stretch
     *  ([hardStretch]), PNG-encoded by [encodeTile]. The boxes map back to
     *  tile coordinates by [ocrBlocks] (sx/sy already handles the 2x). */
    private fun cropTileManga(bmp: Bitmap, rect: IntArray): Bitmap? {
        return try {
            val t = Bitmap.createBitmap(bmp, rect[0], rect[1], rect[2], rect[3])
            val up = mangaUpscale(t)
            val pre = up ?: t
            hardStretch(pre)
            if (up == null) t else pre
        } catch (t: Throwable) { null }
    }

    /** the langs the downloader + interceptor will ever serve
     *  (v1.4.24: the source-law expansion — every language the app's
     *  translate list names; v1.4.26: jpn_vert + jpn_vertb are BACK —
     *  the manga scripts returned with the bubble-aware round) */
    private val LANG_OK = setOf(
        "eng", "jpn", "chi_sim", "ben", "hin", "spa", "ara", "fra",
        "deu", "por", "rus", "kor", "ind", "tur", "urd", "vie",
        "jpn_vert", "jpn_vertb")

    /** pinned model sources (https, GET, no redirects — the relay discipline).
     *  v1.3.74: tessdata_best for the HD alias, with its own fail-over;
     *  v1.4.26: the best pair is BACK (jpn_vertb — the Manga HD pass). */
    private val DL_HOSTS = arrayOf(
        "https://cdn.jsdelivr.net/gh/tesseract-ocr/tessdata_fast@main/",
        "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/")
    private val BEST_HOSTS = arrayOf(
        "https://cdn.jsdelivr.net/gh/tesseract-ocr/tessdata_best@main/",
        "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/")

    /** v1.4.26 — the repo a pack downloads from: everything rides the fast
     *  pair; jpn_vertb (the saved-under name for tessdata_best's jpn_vert)
     *  rides the BEST pair with its own fail-over. */
    private fun hostsFor(lang: String): Array<String> =
            if (lang == "jpn_vertb") BEST_HOSTS else DL_HOSTS

    /** v1.4.26 — the remote file name a pack downloads (jpn_vertb fetches
     *  tessdata_best's jpn_vert.traineddata but SAVES it under the -b name
     *  so the fast and best vertical models never collide in the cache). */
    private fun remoteFor(lang: String): String =
            if (lang == "jpn_vertb") "jpn_vert" else lang
    /** known sizes (bytes) — drives the metered-connection estimate
     *  (v1.3.78: the vertical/best models left with their scripts;
     *  v1.4.24: the source-law expansion adds every pack the picker
     *  serves, sizes read from the pinned tessdata_fast repo itself) */
    private val MODEL_BYTES = mapOf(
        "eng" to 4113088L, "jpn" to 2471260L, "chi_sim" to 2469156L,
        "ben" to 855841L, "hin" to 1122751L, "spa" to 2294433L,
        "ara" to 1432056L, "fra" to 1130365L, "deu" to 1525436L,
        "por" to 1982756L, "rus" to 3861738L, "kor" to 1677415L,
        "ind" to 1122661L, "tur" to 4550554L, "urd" to 1398718L,
        "vie" to 531275L,
        // v1.4.26 — the manga round: jpn_vert (tessdata_fast,
        // 3,037,480 B read from the pinned repo) + jpn_vertb (tessdata_best
        // jpn_vert, 14,330,809 B — saved under the -b name so the fast and
        // best vertical models never collide in the cache)
        "jpn_vert" to 3037480L, "jpn_vertb" to 14330809L)

    /** v1.3.78 — THE MODEL DIET — v1.4.26 RE-SCOPED: the jpn_vert/
     *  jpn_vertb models are no longer dead weight (the manga scripts came
     *  BACK with the bubble-aware round), so the diet no longer deletes
     *  them — it keeps sweeping the legacy filesDir/ocrfast tree and the
     *  stale .tmp leftovers only (a re-download would be the manga mode's
     *  own bill).
     *  v1.3.82: public + @JvmStatic — the UPDATE receiver calls it too
     *  (an app that cannot open — the v1.3.81 launcher trap — never runs
     *  the lazy OCR-path diet, so the legacy tree survived updates
     *  forever; now every APK install sweeps it). */
    @Volatile private var dietDone = false
    @JvmStatic
    fun modelDiet(a: Context) {
        if (dietDone) return
        dietDone = true
        try {
            var freed = 0L
            // v1.3.79: the models live in cacheDir now; the diet also
            // removes the whole legacy filesDir/ocrfast tree on upgrade
            try {
                val legacy = File(a.filesDir, "ocrfast")
                if (legacy.isDirectory) {
                    legacy.listFiles()?.forEach { f ->
                        val n = f.length()
                        if (f.delete() && n > 0) freed += n
                    }
                    try { legacy.delete() } catch (_: Throwable) {}
                }
            } catch (_: Throwable) {}
            val dir = File(a.cacheDir, "ocrfast")
            if (!dir.isDirectory) return
            // v1.4.26: the jpn_vert/jpn_vertb DELETION is gone (the manga
            // round owns them again); only interrupted-download tmps sweep
            try {
                dir.listFiles()?.forEach { f ->
                    if (f.name.endsWith(".tmp")) {
                        val n = f.length()
                        if (f.delete() && n > 0) freed += n
                    }
                }
            } catch (_: Throwable) {}
            if (freed > 0) try {
                Diag.log(a, "scr model diet freed=" + (freed / 1048576) + "mb")
            } catch (_: Throwable) {}
        } catch (_: Throwable) {}
    }

    /** a fast model is never smaller than this — guards truncated downloads */
    private const val MIN_MODEL = 400_000L

    /** remembered target (survives dialog closes within the process) */
    @Volatile private var lastTl: String? = null

    /** remembered OCR script */
    @Volatile private var lastScript: String = "auto"

    /** the live overlay (only one at a time) */
    private var dialog: Dialog? = null
    private var viewRef: ScreenView? = null
    private var schip: TextView? = null

    /** the headless OCR WebView (alive while the overlay is open, for re-runs) */
    private var host: OcrHost? = null

    /** the live progress dialog (model download / engine / recognition) */
    private var prog: ScrProgress? = null

    /** per-run guards: generation token + cancel flag (late callbacks no-op) */
    private val gen = AtomicInteger(0)
    @Volatile private var cancelled = false

    /** v1.3.74: the AI privacy confirm fires ONCE per process (still
     *  honest on the very first send of every run of the app) */
    @Volatile private var aiConfirmed = false

    /** the tab the AI setup link opens in (weak — never outlives the tab) */
    private var aiWeb: java.lang.ref.WeakReference<WebView>? = null

    /** v1.3.75: the NEW-TAB opener BrowserActivity passes in — the "Get a
     *  free Gemini key" link must NOT navigate the user's current tab (the
     *  v1.3.74 flow loaded AI Studio INTO the manga image's tab, destroying
     *  the thing being translated). Null → the old same-tab fallback. */
    @Volatile private var tabOpener: AiBridge.LinkOpener? = null

    /** one OCR block: box in BITMAP coordinates + texts + render cache */
    private class SBlock(val box: Rect, val orig: String, val light: Boolean) {
        @Volatile var trans: String? = null
        @Volatile var rev: Int = 0
        // v1.3.76 — the AI pass's matching kit: sampled surrounding color
        // (0 = not sampled -> legacy light/dark card), the original text's
        // single-line pixel height (font-size matching), vertical flag
        @Volatile var bg: Int = 0
        @Volatile var thPx: Float = 0f
        var layout: StaticLayout? = null
        var layoutRev: Int = -1
        var layoutW: Int = -1
        var layoutH: Int = -1
    }

    /** entry point — BrowserActivity's menu row. */
    @JvmStatic
    fun start(a: Activity, w: WebView?) = start(a, w, null)

    /**
     * v1.3.75: [openUrl] opens the AI-key link in a NEW TAB when the
     * caller can do that (BrowserActivity passes openNewTab); null keeps
     * the v1.3.74 same-tab fallback.
     */
    @JvmStatic
    fun start(a: Activity, w: WebView?, openUrl: AiBridge.LinkOpener?) {
        if (w == null) { Fx.toast(a, "No page to capture"); return }
        aiWeb = java.lang.ref.WeakReference(w)
        tabOpener = openUrl
        try { Diag.log(a, "scr ask") } catch (_: Throwable) {}
        dismiss()
        pickScript(a) { k ->
            lastScript = k
            try { Diag.log(a, "scr script $k") } catch (_: Throwable) {}
            Fx.toast(a, "Reading the screen\u2026")
            try {
                PixelSnap.viewShot(a, w) { b ->
                    try {
                        val bmp = b ?: softwareShot(w)
                        if (bmp == null) {
                            Fx.toast(a, "Could not capture the screen")
                            return@viewShot
                        }
                        try { Diag.log(a, "scr cap w=" + bmp.width + " h=" + bmp.height) }
                        catch (_: Throwable) {}
                        beginPipeline(a, bmp)
                    } catch (t: Throwable) {
                        Fx.toast(a, "Screen translation failed")
                    }
                }
            } catch (t: Throwable) {
                Fx.toast(a, "Screen translation failed")
            }
        }
    }

    /**
     * v1.3.75 — the Bolt AI panel's entry: run ONE script directly, no
     * picker (the panel's "Translate this screen" chip means the AI path;
     * the overlay's OCR: chip still re-picks any script afterwards).
     */
    @JvmStatic
    fun startWithScript(a: Activity, w: WebView?, script: String, openUrl: AiBridge.LinkOpener?) {
        if (w == null) { Fx.toast(a, "No page to capture"); return }
        aiWeb = java.lang.ref.WeakReference(w)
        tabOpener = openUrl
        lastScript = script
        try { Diag.log(a, "scr ask ai") } catch (_: Throwable) {}
        dismiss()
        Fx.toast(a, "Reading the screen\u2026")
        try {
            PixelSnap.viewShot(a, w) { b ->
                try {
                    val bmp = b ?: softwareShot(w)
                    if (bmp == null) {
                        Fx.toast(a, "Could not capture the screen")
                        return@viewShot
                    }
                    try { Diag.log(a, "scr cap w=" + bmp.width + " h=" + bmp.height) }
                    catch (_: Throwable) {}
                    beginPipeline(a, bmp)
                } catch (t: Throwable) {
                    Fx.toast(a, "Screen translation failed")
                }
            }
        } catch (t: Throwable) {
            Fx.toast(a, "Screen translation failed")
        }
    }

    /** API 24/25 / detached-window fallback (may be blank — best effort). */
    private fun softwareShot(w: WebView): Bitmap? {
        return try {
            if (w.width <= 0 || w.height <= 0) return null
            val b = Bitmap.createBitmap(w.width, w.height, Bitmap.Config.ARGB_8888)
            w.draw(Canvas(b))
            b
        } catch (t: Throwable) { null }
    }

    // ---------------- the pipeline (capture → models → OCR → blocks) ----------

    /** encode result handed to the OCR stage */
    private class Enc(val b64: String, val w: Int, val h: Int)

    private fun beginPipeline(a: Activity, bmp: Bitmap) {
        val g = gen.incrementAndGet()
        cancelled = false
        POOL.execute {
            try {
                pipeline(a, bmp, g)
            } catch (t: Throwable) {
                failOcr(a, bmp, g, "pipe", null)
            }
        }
    }

    /** v1.4.27 — ONE PIPELINE FOR EVERY MODE (the merged round): AI Page,
     *  Basic OCR and the Manga pair all ride the SAME per-tile
     *  native-resolution grid pass ([runGridOcr]) — small/zoomed-out text
     *  is read at native resolution on every screen — and every mode's
     *  cards place on CLUSTER regions ([bubblesOf] across tiles), never
     *  fixed grid cells and never model box_2d. Translation rides ONE
     *  channel: AI-configured screens go through the SAME
     *  [AiBridge.textTranslate] the AI-Page path always used (with its
     *  503/400 retry + cap ladders and the model chain — the accuracy
     *  source AND the failure fix); no-key screens ride the per-cluster
     *  gtx pass (the Basic law). Manga/Manga HD are a PREPROCESSING
     *  VARIANT of this one pipeline (the x2/grayscale/hard-5/95 PNG tile
     *  + the jpn_vert/jpn_vertb models), never a separate host path: the
     *  whole-page manga pass — the OcrHost run that stacked a slow
     *  recognize behind a stuck worker and failed after a few runs — is
     *  RETIRED. The stages below are thin adapters so the mode dispatch
     *  keeps its law (the picker still offers all four). */
    private fun pipeline(a: Activity, bmp: Bitmap, g: Int) {
        if (gen.get() != g) return
        try { modelDiet(a) } catch (_: Throwable) {}
        srcPack(a)   // v1.4.24: resolve the OCR source choice before any langs use
        val k = lastScript
        if (k == "ai") { runAiStage(a, bmp, g); return }
        // v1.4.26 — the Manga pair dispatches through its adapter (the
        // preprocess variant law); v1.4.27: runMangaStage now resolves the
        // vertical models and posts THE SAME grid stage — the separate
        // whole-page host run is gone
        if (k == "manga" || k == "mangahd") { runMangaStage(a, bmp, g, k == "mangahd"); return }
        // v1.4.25 — THE GRID: the basic path runs the same per-tile native-
        // resolution OCR; the whole-screen <=1600 encode is retired here too
        val langs = langsOf(k)
        if (!ensureModels(a, bmp, g, langs)) {
            if (gen.get() != g) return
            if (cancelled) cancelOcr(a, bmp, g)
            else failOcr(a, bmp, g, "dl", "Couldn't download OCR data — check connection")
            return
        }
        if (gen.get() != g) return
        val t0 = System.currentTimeMillis()
        main.post { runOneStage(a, bmp, langs, g, false, t0) }
    }

    /**
     * v1.4.12 — THE PAYLOAD DIET. v1.3.75 raised the AI path to 2200 px q90
     * ("more pixels" for manga strokes), but a modern phone screenshot at
     * 2200 px q90 base64s to 2–4 MB — mobile networks time out and strict
     * gateways answer 400/413 before the request ever lands. 1280 px long
     * edge at q75 base64s to ~200 KB: still comfortably legible for a vision
     * model's text extraction (the pixels of a 1080p screenshot mostly
     * survive 1:1), and it uploads near-instantly even on a weak cell link.
     * (The v1.3.75 "gibberish" report was the OCR FALLBACK being inaccurate,
     * not the AI resolution — the diet does not reopen it.)
     * v1.4.25: this encoder now serves ONLY the vision tile cards (every
     * OCR tile rides [cropTile]/[encodeTile] at native resolution instead —
     * the retired whole-screen <=1600 OCR encode was the small-text
     * under-read's other half).
     */
    private fun encodeAi(bmp: Bitmap): Enc? {
        return encodeScaled(bmp, 1280, 75)
    }

    /** the shared downscale+JPEG encoder behind [encodeAi]. */
    private fun encodeScaled(bmp: Bitmap, maxEdge: Int, q: Int): Enc? {
        return try {
            val sc = minOf(1f, maxEdge.toFloat() / maxOf(bmp.width, bmp.height))
            val w = maxOf(1, (bmp.width * sc).toInt())
            val h = maxOf(1, (bmp.height * sc).toInt())
            val src = if (sc < 1f) Bitmap.createScaledBitmap(bmp, w, h, true) else bmp
            val bo = ByteArrayOutputStream()
            src.compress(Bitmap.CompressFormat.JPEG, q, bo)
            if (src !== bmp) try { src.recycle() } catch (_: Throwable) {}
            Enc(Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP), w, h)
        } catch (t: Throwable) { null }
    }

    private fun modelFile(a: Context, lang: String): File =
        File(File(a.cacheDir, "ocrfast"), "$lang.traineddata")

    /**
     * make sure every needed model is on disk, downloading the missing
     * ones (with a byte-accurate progress dialog, and a confirmation
     * first when the connection is metered). BLOCKING — POOL only.
     */
    private fun ensureModels(a: Activity, bmp: Bitmap, g: Int, langs: Array<String>): Boolean {
        val todo = langs.distinct().filter {
            val f = modelFile(a, it); !f.exists() || f.length() <= MIN_MODEL
        }
        if (todo.isEmpty()) return true
        val bytes = todo.sumOf { MODEL_BYTES[it] ?: 2_500_000L }
        val metered = try {
            (a.getSystemService(Context.CONNECTIVITY_SERVICE) as? ConnectivityManager)
                ?.isActiveNetworkMetered ?: false
        } catch (_: Throwable) { false }
        if (metered && !confirmDialog(a,
                "Download OCR data?",
                "Translate screen needs to download " +
                        String.format("%.1f", bytes / 1048576.0) +
                        " MB of language data (one time).")) {
            return false
        }
        val pr = onMainGet { ScrProgress.show(a, "Translate screen") { cancelOcr(a, bmp, g) } }
            ?: return false
        prog = pr
        try {
            for ((i, lang) in todo.withIndex()) {
                if (cancelled || gen.get() != g) return false
                if (!downloadModel(a, lang, pr, i, todo.size)) return false
            }
        } finally {
            main.post { pr.close() }
            if (prog === pr) prog = null
        }
        return true
    }

    /** pinned https GET → cacheDir/ocrfast (v1.3.79: re-downloadable data
     *  IS cache — the close-out sweep frees it with everything else), with
     *  the second host as fail-over.
     *  v1.3.78: one fast repo pair — the best-grade alias left with its script. */
    private fun downloadModel(a: Activity, lang: String, pr: ScrProgress, idx: Int, total: Int): Boolean {
        if (lang !in LANG_OK) return false
        val dir = File(a.cacheDir, "ocrfast")
        if (!dir.exists()) dir.mkdirs()
        val out = File(dir, "$lang.traineddata")
        val tmp = File(dir, "$lang.traineddata.tmp")
        // v1.4.26 — the per-pack repo + remote name (jpn_vertb -> the best
        // repo's jpn_vert, saved under the -b name)
        val remote = remoteFor(lang)
        val hosts = hostsFor(lang)
        var fb = -1
        for ((hi, host) in hosts.withIndex()) {
            try {
                val c = URL(host + remote + ".traineddata").openConnection() as HttpURLConnection
                c.connectTimeout = 10000
                c.readTimeout = 30000
                c.instanceFollowRedirects = false
                try {
                    if (c.responseCode != 200) continue
                    val len = c.contentLengthLong
                    c.inputStream.use { ins ->
                        FileOutputStream(tmp).use { fos ->
                            val buf = ByteArray(16384)
                            var n: Int
                            var got = 0L
                            while (ins.read(buf).also { n = it } >= 0) {
                                if (cancelled) {
                                    try { tmp.delete() } catch (_: Throwable) {}
                                    return false
                                }
                                fos.write(buf, 0, n)
                                got += n
                                if (len > 0) {
                                    val pct = ((got * 100) / len).toInt()
                                    pr.set("OCR data ${idx + 1}/$total: $lang $pct%", pct)
                                } else pr.set("OCR data ${idx + 1}/$total: $lang\u2026", -1)
                            }
                        }
                    }
                } finally {
                    try { c.disconnect() } catch (_: Throwable) {}
                }
                if (tmp.length() > MIN_MODEL) {
                    if (out.exists()) out.delete()
                    if (tmp.renameTo(out)) {
                        fb = hi
                        try { Diag.log(a, "scr ocr dl $lang ok=" + out.length() + " fb=$fb") }
                        catch (_: Throwable) {}
                        return true
                    }
                }
            } catch (_: Throwable) { /* fail over to the next pinned host */ }
        }
        try { tmp.delete() } catch (_: Throwable) {}
        try { Diag.log(a, "scr ocr dlfail $lang") } catch (_: Throwable) {}
        return false
    }

    /** v1.4.27 — THE SHARED GRID STAGE (MAIN; the old runOcrStage and the
     *  aiOcrStage/mangaHostRun halves merged): spin the OCR host (lazily)
     *  and run the GRID recognize pass for EVERY mode — [manga] tiles get
     *  the preprocess variant ([cropTileManga]: x2 nearest upscale +
     *  grayscale + hard 5/95 stretch + PNG) and jpn_vert/b models;
     *  general tiles ride the mild-stretch JPEG. Per-tile results
     *  accumulate with their tile rects; ONE host failure ends the run
     *  through [onHostFail] (AI -> the vision grid; Basic/manga -> the
     *  honest failure). */
    private fun runOneStage(a: Activity, bmp: Bitmap, langs: Array<String>, g: Int,
                            manga: Boolean, t0: Long) {
        if (gen.get() != g) return
        val tiles = ArrayList<Pair<IntArray, ArrayList<SBlock>>>()   // rect -> blocks
        runGridOcr(a, bmp, g, langs,
                if (manga) "Translate screen \u2014 manga" else "Translate screen",
                manga,
                onTile = { rect, blocks, _ -> tiles.add(Pair(rect, blocks)) },
                onDone = { tileChars ->
                    if (gen.get() != g) return@runGridOcr
                    POOL.execute { mergedDone(a, bmp, tiles, tileChars, g, manga, t0) }
                },
                onHostFail = { msg ->
                    if (lastScript == "ai" && AiBridge.configured(a)) {
                        try { Diag.log(a, "scr ai ocr host fail -> vision grid") } catch (_: Throwable) {}
                        POOL.execute { visionFallback(a, bmp, g, lastTl ?: PageTranslate.deviceTl(), null) }
                    } else {
                        failOcr(a, bmp, g, "host " + (msg ?: "").take(40),
                                "Text recognition unavailable")
                    }
                })
    }

    /** v1.4.27 — POOL. THE MERGED DECISION: every mode's per-tile OCR
     *  results come together here. The per-tile char yield rides the Diag
     *  (the under-read verdicts' raw material); ALL collected line boxes —
     *  across tiles — cluster into bubble/paragraph regions
     *  ([mangaBlocks] over [bubblesOf]); ONE card per cluster (the
     *  cluster's own extent, the sampled local background, the median
     *  original line height, the stacked line breaks). Translation:
     *  AI-configured -> ONE numbered-cluster [AiBridge.textTranslate]
     *  with markBreaks (the SAME accuracy source + 503/400/cap ladders
     *  the AI-Page path rides; the ' ~ ' markers become the newlines the
     *  card stacks); no key -> the per-cluster gtx pass (the Basic law).
     *  The whole-screen YIELD_FLOOR guards the aggregate (OCR-blind art
     *  -> manga bright-region vision cards / AI grid cells); under-read
     *  TILES on the AI path still get the per-tile vision card on their
     *  own cell (the v1.4.25 geometric coverage net). */
    private fun mergedDone(a: Activity, bmp: Bitmap,
                           tiles: List<Pair<IntArray, ArrayList<SBlock>>>,
                           tileChars: IntArray, g: Int, manga: Boolean, t0: Long) {
        if (gen.get() != g) return
        try {
            val all = ArrayList<SBlock>()
            var chars = 0
            for (p in tiles) {
                for (b in p.second) chars += b.orig.count { !it.isWhitespace() }
                all.addAll(p.second)
            }
            for (i in tiles.indices) {
                val tc = tileChars.getOrElse(i) { 0 }
                try {
                    Diag.log(a, "scr tile " + i + " chars=" + tc + " lines=" + tiles[i].second.size +
                            (if (tc < TILE_FLOOR) " -> under-read" else " -> read"))
                } catch (_: Throwable) {}
            }
            val clusters = mangaBlocks(bmp, all)
            val tl = lastTl ?: PageTranslate.deviceTl()
            val ai = AiBridge.configured(a)
            try {
                Diag.log(a, "scr grid tiles=" + tiles.size + " chars=" + chars +
                        " lines=" + all.size + " clusters=" + clusters.size +
                        " path=" + (if (ai) "ai" else "gtx") +
                        (if (manga) " manga=1" else "") +
                        " ms=" + (System.currentTimeMillis() - t0))
            } catch (_: Throwable) {}
            if (ai) {
                if (all.isEmpty() || chars < YIELD_FLOOR) {
                    // OCR-blind (stylised art the models cannot read):
                    // manga -> the geometric bright-region vision cards;
                    // AI Page -> the vision grid cells
                    if (manga) visionRegions(a, bmp, g, tl, clusters)
                    else visionFallback(a, bmp, g, tl, null)
                    return
                }
                if (clusters.isEmpty()) {
                    failOcr(a, bmp, g, "empty", "No readable text on this screen")
                    return
                }
                prog?.set("Translating\u2026", -1)
                // ONE numbered-cluster request — the multi-line cluster
                // texts flatten for the numbered protocol, and the reply's
                // ' ~ ' markers become the newlines the card stacks
                val flat = clusters.map { it.orig.replace("\n", " ") }
                val out = AiBridge.textTranslate(a, flat, tl, true)
                if (gen.get() != g) return
                if (out == null) {
                    if (AiBridge.shouldTile(AiBridge.lastError)) {
                        // a genuine MAX_TOKENS cut of the ONE text reply:
                        // the vision grid, with the OCR transcript as context
                        val transcript = flat.joinToString("\n")
                        visionFallback(a, bmp, g, tl, transcript)
                        return
                    }
                    failOcr(a, bmp, g, "ai " + AiBridge.lastError.take(60),
                            "AI translation failed \u2014 " + AiBridge.lastError.take(60))
                    return
                }
                var got = 0
                for (i in clusters.indices) {
                    val t = if (i < out.size) out[i] else null
                    clusters[i].trans = t?.replace(" ~ ", "\n")
                    clusters[i].rev = 1
                    if (t != null) got++
                }
                // v1.4.25 — THE UNDER-READ TILES (AI Page only): each gets
                // the per-tile vision text-only card on its own grid cell
                // (geometric coverage, never box_2d); the transcript keeps
                // terminology consistent. Manga stays cluster/bubble-only
                // (its under-reads are art, not text).
                var visionCards = ArrayList<SBlock>()
                if (!manga) {
                    prog?.set("Reading missed regions\u2026", -1)
                    val ctxText = flat.joinToString("\n").take(4000)
                    visionCards = ArrayList<SBlock>()
                    for (p in tiles) {
                        if (gen.get() != g || cancelled) return
                        val tc = p.second.sumOf { it.orig.count { !it.isWhitespace() } }
                        if (tc >= TILE_FLOOR) continue
                        val card = visionTileCard(a, bmp, p.first, tl, ctxText)
                        if (card != null) visionCards.add(card)
                    }
                }
                val blocks = ArrayList<SBlock>(clusters.size + visionCards.size)
                blocks.addAll(clusters)
                blocks.addAll(visionCards)
                try {
                    Diag.log(a, "scr ai hybrid ok lines=" + clusters.size + " got=" + got +
                            " cells=" + visionCards.size +
                            " ms=" + (System.currentTimeMillis() - t0))
                } catch (_: Throwable) {}
                main.post { deliverAiBlocks(a, bmp, blocks, g) }
            } else {
                if (clusters.isEmpty()) {
                    failOcr(a, bmp, g, "empty", "No readable text on this screen")
                    return
                }
                // no key: the Basic law — the overlay + per-cluster gtx
                main.post { deliverBlocks(a, bmp, clusters, g) }
            }
        } catch (t: Throwable) {
            failOcr(a, bmp, g, "parse", null)
        }
    }

    private fun mapStatus(s: String, pct: Int): String = when {
        s.contains("core") -> "Loading OCR engine\u2026 (first time ~4 MB)"
        s.contains("initializ") -> "Starting OCR\u2026"
        s.contains("recogniz") -> "Reading text\u2026 $pct%"
        s.contains("language") -> "Loading OCR data\u2026"
        else -> "Reading text\u2026"
    }

    /** v1.4.23 — THE SHARED OCR BLOCK PARSER (pure-ish, probe-pinned in
     *  scripts/test_v1423.py): tesseract's line array -> SBlocks in BITMAP
     *  coordinates (the sent-image scale mapped back up), the ink
     *  analysis tightening every box to the glyphs, the local background
     *  and the original's own line height riding the matching kit. The
     *  BASIC path and the AI hybrid's stage (1) both call THIS — one
     *  parse, one law. Returns (blocks, non-whitespace chars). */
    private fun ocrBlocks(json: String, bmp: Bitmap, enc: Enc): Pair<ArrayList<SBlock>, Int> {
        val arr = JSONArray(json)
        val sx = bmp.width.toFloat() / enc.w
        val sy = bmp.height.toFloat() / enc.h
        val blocks = ArrayList<SBlock>()
        var chars = 0
        for (i in 0 until arr.length()) {
            val e = arr.optJSONArray(i) ?: continue
            if (e.length() < 5) continue
            val txt = cjkNormalize(e.optString(4).trim())
            if (txt.length < 2) continue
            val l = (e.optInt(0) * sx).toInt().coerceIn(0, bmp.width - 2)
            val t = (e.optInt(1) * sy).toInt().coerceIn(0, bmp.height - 2)
            val r = (e.optInt(2) * sx).toInt().coerceIn(l + 2, bmp.width)
            val b = (e.optInt(3) * sy).toInt().coerceIn(t + 2, bmp.height)
            val rect = Rect(l, t, r, b)
            if (rect.width() < 6 || rect.height() < 6) continue
            chars += txt.count { !it.isWhitespace() }
            // v1.3.77 — EVERY mode gets the matching kit: the ink analysis
            // tightens tesseract's boxes to the glyphs, paints the card in
            // the LOCAL background, and reads the original's own line
            // height for the font
            val an = analyze(bmp, rect)
            val sb = SBlock(an.rect, txt, regionLight(bmp, an.rect))
            sb.bg = an.bg
            sb.thPx = an.linePx
            blocks.add(sb)
            if (blocks.size >= MAXBLK) break
        }
        return Pair(blocks, chars)
    }

    /** blocks ready → new overlay, or swap into the open one (script re-run). */
    private fun deliverBlocks(a: Activity, bmp: Bitmap, blocks: ArrayList<SBlock>, g: Int) {
        if (gen.get() != g) return
        prog?.close()
        prog = null
        schip?.text = "Mode: " + scriptLabel(lastScript)
        val v = viewRef
        if (v != null && v.bmpRef() === bmp) {
            v.blocks.clear()
            v.blocks.addAll(blocks)
            translateAll(a, v, lastTl ?: PageTranslate.deviceTl())
        } else {
            openOverlay(a, bmp, blocks, false)
        }
    }

    /** tesseract pads CJK output with spaces — strip them between CJK chars. */
    private fun cjkNormalize(s: String): String {
        if (s.none { it.code >= 0x2E80 }) return s
        return try {
            s.replace(Regex("(?<=[\\u2E80-\\u9FFF\\u3040-\\u30FF\\uFF66-\\uFF9D])\\s+(?=[\\u2E80-\\u9FFF\\u3040-\\u30FF\\uFF66-\\uFF9D])"), "")
        } catch (t: Throwable) { s }
    }

    /** failure exit — recycles the bitmap only while the overlay does NOT own it. */
    private fun failOcr(a: Activity, bmp: Bitmap?, g: Int, detail: String, userMsg: String?) {
        main.post {
            try {
                if (gen.get() != g) return@post
                prog?.close(); prog = null
                teardownHost()
                val v = viewRef
                if (bmp != null && (v == null || v.bmpRef() !== bmp)) {
                    try { bmp.recycle() } catch (_: Throwable) {}
                }
                try { Diag.log(a, "scr ocr fail $detail") } catch (_: Throwable) {}
                if (!cancelled && userMsg != null) Fx.toast(a, userMsg)
                else if (!cancelled) Fx.toast(a, "Text recognition failed — try again")
            } catch (_: Throwable) {}
        }
    }

    // ---------------- v1.3.74: the AI stage (see AiBridge.kt) ----------------

    // (v1.4.25 — THE BOX-MAPPING RETIREMENT: tilePlace + iou, the v1.4.20
    // pure pair that re-placed tile-relative box_2d fractions onto the
    // full screen and seam-deduped them, left with the box_2d road itself —
    // the grid law places every card on FIXED cell geometry and the
    // model's coordinates are never consulted again. The pins followed
    // the code out: scripts/test_v1420.py's dated re-point.)

    /** v1.4.25 — THE TILE-OCR DRIVER (BOTH paths): every grid cell through
     *  the OCR host at NATIVE resolution ([cropTile] — no downscale, the
     *  mild stretch), the tile's blocks offset into BITMAP coordinates by
     *  [onTile] (POOL thread), the per-tile char yield riding the Diag.
     *  ONE host failure ends the run through [onHostFail] (a host that
     *  died once stays dead — the AI path lands on the vision grid, the
     *  BASIC path fails honestly); a per-tile PARSE hiccup only costs that
     *  cell's lines. [onDone] (POOL thread) carries the per-tile char
     *  yield array — the per-tile under-read verdicts' raw material. */
    private fun runGridOcr(a: Activity, bmp: Bitmap, g: Int, langs: Array<String>,
                           title: String,
                           manga: Boolean,
                           onTile: (rect: IntArray, blocks: ArrayList<SBlock>, chars: Int) -> Unit,
                           onDone: (tileChars: IntArray) -> Unit,
                           onHostFail: (msg: String?) -> Unit) {
        if (gen.get() != g) return
        if (prog == null) {
            prog = ScrProgress.show(a, title) { cancelOcr(a, bmp, g) }
        }
        val h = try {
            host ?: OcrHost(a).also { host = it }
        } catch (t: Throwable) {
            onHostFail("host")
            return
        }
        h.onProgress = { s, p -> prog?.set(mapStatus(s, p), p) }
        val tiles = gridOf(bmp.width, bmp.height)
        val tileChars = IntArray(tiles.size)
        fun next(i: Int) {
            if (gen.get() != g || cancelled) return
            if (i >= tiles.size) {
                POOL.execute { onDone(tileChars) }
                return
            }
            val rect = tiles[i]
            // v1.4.27 — the PREPROCESS VARIANT: a manga tile rides the
            // x2-nearest/grayscale/hard-5/95 PNG path (the v1.3.74 law,
            // per tile now); every other tile the mild-stretch JPEG
            val tile = if (manga) cropTileManga(bmp, rect) else cropTile(bmp, rect)
            if (tile == null) {
                tileChars[i] = 0
                try { Diag.log(a, "scr tile $i crop fail") } catch (_: Throwable) {}
                next(i + 1)
                return
            }
            val enc = encodeTile(tile, manga)
            if (enc == null) {
                try { tile.recycle() } catch (_: Throwable) {}
                tileChars[i] = 0
                next(i + 1)
                return
            }
            try { prog?.set("Reading text\u2026 tile " + (i + 1) + "/" + tiles.size, -1) }
            catch (_: Throwable) {}
            h.run(langs, enc.b64,
                { json ->
                    POOL.execute {
                        try {
                            val parsed = ocrBlocks(json, tile, enc)
                            for (sb in parsed.first) sb.box.offset(rect[0], rect[1])
                            tileChars[i] = parsed.second
                            onTile(rect, parsed.first, parsed.second)
                        } catch (t: Throwable) {
                            tileChars[i] = 0
                        } finally {
                            try { tile.recycle() } catch (_: Throwable) {}
                        }
                        next(i + 1)
                    }
                },
                { msg ->
                    try { tile.recycle() } catch (_: Throwable) {}
                    try { Diag.log(a, "scr tile $i ocr fail " + (msg ?: "").take(30)) }
                    catch (_: Throwable) {}
                    onHostFail(msg)
                })
        }
        next(0)
    }

    /** v1.4.25 — ONE UNDER-READ CELL's vision card: the cell image through
     *  [AiBridge.visionTileTranslate] (text-ONLY — the model's box_2d is
     *  never trusted for placement), the translation overlaid on its OWN
     *  fixed grid cell ([gridCard]). Null when the cell yields nothing
     *  (its failure is logged, never silent). POOL thread. */
    private fun visionTileCard(a: Activity, bmp: Bitmap, rect: IntArray,
                               tl: String, ctx: String?): SBlock? {
        val tile = try {
            Bitmap.createBitmap(bmp, rect[0], rect[1], rect[2], rect[3])
        } catch (_: Throwable) { null } ?: return null
        val enc = encodeAi(tile)
        try { tile.recycle() } catch (_: Throwable) {}
        if (enc == null) return null
        val text = try {
            AiBridge.visionTileTranslate(a, enc.b64, tl, enc.w, enc.h, ctx)
        } catch (_: Throwable) { null }
        if (text == null || text.isBlank() || text.length < 3) {
            try { Diag.log(a, "scr ai cell fail " + AiBridge.lastError.take(40)) }
            catch (_: Throwable) {}
            return null
        }
        return gridCard(bmp, rect, text)
    }

    /** v1.4.25 — PURE (probe-pinned): the CARD rect for a grid cell — the
     *  cell inset by [INSET] px, clamped inside the bitmap and never
     *  smaller than 8x8: the FIXED geometry that places every vision
     *  card (a hallucinated box_2d can never place anything again). */
    internal fun gridCardRect(w: Int, h: Int, rect: IntArray): Rect {
        var l = rect[0] + INSET
        var t = rect[1] + INSET
        var r = rect[0] + rect[2] - INSET
        var b = rect[1] + rect[3] - INSET
        if (r < l + 8) { l = rect[0]; r = rect[0] + rect[2] }
        if (b < t + 8) { t = rect[1]; b = rect[1] + rect[3] }
        if (l < 0) l = 0
        if (t < 0) t = 0
        if (r > w) r = w
        if (b > h) b = h
        if (r < l + 8) r = minOf(w, l + 8)
        if (b < t + 8) b = minOf(h, t + 8)
        return Rect(l, t, r, b)
    }

    /** the inset a grid card leaves around its cell (bitmap px). */
    private const val INSET = 6

    /** one translated text card on its FIXED grid cell: the cell rect
     *  ([gridCardRect]), the sampled local background + the ink analysis'
     *  line height (fallback: cell height / 10) for the font sizing.
     *  NO ROTATION, EVER: the card's text rides HORIZONTAL, wrapped —
     *  the v1.3.78 law a grid card inherits for free. */
    private fun gridCard(bmp: Bitmap, rect: IntArray, text: String): SBlock {
        val cr = gridCardRect(bmp.width, bmp.height, rect)
        val sb = SBlock(cr, text, regionLight(bmp, cr))
        sb.trans = text
        sb.rev = 1
        try {
            val an = analyze(bmp, cr)
            sb.bg = an.bg
            sb.thPx = if (an.linePx > 0f) an.linePx else rect[3] / 10f
        } catch (_: Throwable) {
            sb.thPx = rect[3] / 10f
        }
        return sb
    }

    /**
     * POOL thread. v1.4.23 — THE HYBRID AI SCRIPT (accuracy first);
     * v1.4.27 — THE ONE-PIPELINE ROUND: the AI prelude (the key check +
     * the honest privacy confirm) stays exactly where it was, then the
     * mode joins the SAME shared grid stage every mode rides
     * ([runOneStage] -> [mergedDone]): per-tile native-resolution OCR,
     * cluster placement, ONE numbered-cluster textTranslate (the SAME
     * accuracy source + 503/400 retry + cap ladders — the accuracy
     * source AND the failure fix).
     * (1) the on-device OCR pass (tesseract) reads the screen for ACCURATE
     *     text + box coordinates — nothing is hallucinated, boxes are real;
     * (2) ONE pure-text [AiBridge.textTranslate] request carries every
     * line, numbered, with the FULL screen as context — terminology stays
     * consistent, the model never invents box_2d, and the screenshot is
     * not sent at all;
     * (3) the vision path is DEMOTED to a fallback: it fires only when OCR
     *     cannot read the screen at all (empty result / engine failure —
     *     stylised manga) or on a genuine MAX_TOKENS cut of the text reply
     *     (CUT_OFF_ERR). The fallback goes full-screen FIRST, tiles only
     *     when the full-screen reply is itself cut (too dense), each tile
     *     carrying the full-screen OCR transcript as context, and merges
     *     boxes by absolute coordinates with the iou seam dedup.
     */
    private fun runAiStage(a: Activity, bmp: Bitmap, g: Int) {
        if (gen.get() != g) return
        if (!AiBridge.configured(a)) {
            main.post {
                if (gen.get() != g) return@post
                try { Diag.log(a, "scr ai cfg") } catch (_: Throwable) {}
                // v1.3.75: saving a key CONTINUES the run on the capture
                // that is still in hand — the v1.3.74 flow dead-ended here
                // (the user had to re-pick AI and re-capture the screen)
                AiBridge.configDialog(a, { url -> openAiUrl(a, url) }) {
                    if (gen.get() == g) {
                        try { Diag.log(a, "scr ai cfg saved") } catch (_: Throwable) {}
                        POOL.execute {
                            try { runAiStage(a, bmp, g) } catch (_: Throwable) {}
                        }
                    }
                }
            }
            return
        }
        if (!aiConfirmed) {
            // confirmDialog is POOL-safe (it posts the dialog to main itself
            // and latches HERE — wrapping it in onMainGet would deadlock main)
            val ok = confirmDialog(a, "Send text for AI translation?",
                "On-device OCR reads this screen first, and only the TEXT goes to " +
                        AiBridge.providerName(a) + " for translation in one request. " +
                        "If OCR cannot read the screen at all, the screenshot itself is " +
                        "sent instead. Everything else in Bolt stays on-device.")
            if (!ok) { cancelOcr(a, bmp, g); return }
            aiConfirmed = true
        }
        if (gen.get() != g) return
        srcPack(a)   // v1.4.24: resolve the OCR source choice before any langs use
        try {
            val tl = lastTl ?: PageTranslate.deviceTl()
            try {
                Diag.log(a, "scr ai hybrid ask prov=" + AiBridge.providerName(a) +
                        " model=" + aiModelForDiag(a) + " tl=" + tl +
                        " src=" + srcPack(a))
            } catch (_: Throwable) {}
            val t0 = System.currentTimeMillis()
            // THE OCR STAGE — the same models the basic script rides (the
            // CHOSEN source pack since v1.4.24, "auto" keeping the legacy
            // trio); the models download on demand exactly as before. The
            // shared grid stage takes it from here (per-tile native-res OCR
            // -> cluster cards -> ONE textTranslate with its ladders)
            val langs = langsOf("auto")
            if (!ensureModels(a, bmp, g, langs)) {
                if (gen.get() != g) return
                if (cancelled) cancelOcr(a, bmp, g)
                else failOcr(a, bmp, g, "dl", "Couldn't download OCR data — check connection")
                return
            }
            if (gen.get() != g) return
            main.post { runOneStage(a, bmp, langs, g, false, t0) }
        } catch (t: Throwable) {
            failOcr(a, bmp, g, "pipe", null)
        }
    }

    /** POOL. (3) THE VISION FALLBACK (demoted) — v1.4.25 THE GRID REWRITE:
     *  every grid cell through [visionTileCard] (text-only vision, the
     *  translation OVERLAID ON THE FIXED CELL — the model's box_2d is
     *  never consulted for placement; the v1.4.24 corpse painted ONE
     *  hallucinated box on a thin right strip while the rest of the page
     *  stayed untranslated). Each tile carries the OCR transcript as
     *  context when one exists. A cell that fails is logged and costs
     *  only itself; all-cells-failed is the honest failure. */
    private fun visionFallback(a: Activity, bmp: Bitmap, g: Int, tl: String,
                               transcript: String?) {
        if (gen.get() != g || cancelled) return
        try {
            Diag.log(a, "scr ai vision fallback grid" +
                    (if (transcript != null) " ctx=" + transcript.length + "ch" else ""))
        } catch (_: Throwable) {}
        try {
            prog?.set("Translating in regions\u2026", -1)
            val tiles = gridOf(bmp.width, bmp.height)
            val blocks = ArrayList<SBlock>()
            for ((i, rect) in tiles.withIndex()) {
                if (gen.get() != g || cancelled) return
                val card = visionTileCard(a, bmp, rect, tl, transcript)
                if (card != null) blocks.add(card)
            }
            if (blocks.isEmpty()) {
                failOcr(a, bmp, g, "ai " + AiBridge.lastError.take(60),
                        "AI translation failed — " + AiBridge.lastError.take(60))
                return
            }
            try { Diag.log(a, "scr ai vision ok cells=" + blocks.size) } catch (_: Throwable) {}
            main.post { deliverAiBlocks(a, bmp, blocks, g) }
        } catch (t: Throwable) {
            failOcr(a, bmp, g, "vision", null)
        }
    }

    // ---------------- v1.4.26 — THE MANGA ROUND (bubble-aware) ----------------

    /**
     * v1.4.26 — THE MANGA STAGE; v1.4.27 — the one-pipeline rewrite;
     * v1.4.28 — THE VISION-PRIMARY LAW (the "OCR fails universally"
     * corpse): the wasm tesseract engine REJECTS the jpn_vert/jpn_vertb
     * model family outright (the field log: every manga tile
     * chars=0 lines=0 with parameter warnings — those models are
     * tessdata_best vertical builds the wasm core cannot load), so
     * OCR-first manga can never read. The manga modes now ride the AI
     * VISION path DIRECTLY: the bright-region bubble detection
     * ([brightRegions]) + one vision card per bubble
     * ([visionRegions] -> [visionBubbleCard]) — the bubble clustering the
     * mode was built for, on the detector's own geometry instead of OCR
     * line boxes. No model download, no host page, no re-arm;
     * a-manga-without-an-AI-key asks for the key (there is no working
     * on-device vertical OCR to fall back to — the honest wording).
     * Manga HD's only difference is the ENCODE (1600 px / q90 vs
     * 1280 / q75 — [encodeScaled]). The manga PREPROCESS
     * ([cropTileManga] + the PNG tile) stays in the shared grid stage
     * (the retained manga variant, probe-pinned) for any future engine
     * that CAN read vertical JP.
     */
    private fun runMangaStage(a: Activity, bmp: Bitmap, g: Int, hd: Boolean) {
        if (gen.get() != g) return
        if (!AiBridge.configured(a)) {
            main.post {
                if (gen.get() != g) return@post
                try { Diag.log(a, "scr manga cfg") } catch (_: Throwable) {}
                // saving a key CONTINUES the run on the capture in hand
                AiBridge.configDialog(a, { url -> openAiUrl(a, url) }) {
                    if (gen.get() == g) {
                        try { Diag.log(a, "scr manga cfg saved") } catch (_: Throwable) {}
                        POOL.execute {
                            try { runMangaStage(a, bmp, g, hd) } catch (_: Throwable) {}
                        }
                    }
                }
            }
            return
        }
        if (!mangaConfirmed) {
            // confirmDialog is POOL-safe (it posts the dialog to main
            // itself and latches HERE)
            val ok = confirmDialog(a, "Send the manga page to AI?",
                "This screen's detected speech-bubble regions (images) go to " +
                        AiBridge.providerName(a) + " for reading and translation. " +
                        "On-device vertical-Japanese OCR does not work in this " +
                        "engine (the wasm core rejects the vertical models), so " +
                        "vision IS the manga path. Everything else stays on-device.")
            if (!ok) { cancelOcr(a, bmp, g); return }
            mangaConfirmed = true
        }
        if (gen.get() != g) return
        try {
            val tl = lastTl ?: PageTranslate.deviceTl()
            try {
                Diag.log(a, "scr manga vision primary hd=" + (if (hd) 1 else 0) +
                        " px=" + bmp.width + "x" + bmp.height)
            } catch (_: Throwable) {}
            val t0 = System.currentTimeMillis()
            POOL.execute { visionRegions(a, bmp, g, tl, ArrayList(), hd) }
        } catch (t: Throwable) {
            failOcr(a, bmp, g, "manga", null)
        }
    }
    /** v1.4.26 — the x2 NEAREST-NEIGHBOUR upscale (filter=false), capped:
     *  long edge <= 2600 px and <= 6.5 MP after the scale (a 1440x3088
     *  screenshot rides its own pixels; a fit-to-screen manga page doubles
     *  its 12-18 px strokes into tesseract's comfort zone — the v1.3.74
     *  law). Null when no upscale fits (the original rides as-is). */
    private fun mangaUpscale(bmp: Bitmap): Bitmap? {
        return try {
            val longEdge = maxOf(bmp.width, bmp.height)
            var f = 2f
            f = minOf(f, 2600f / longEdge)
            f = minOf(f, Math.sqrt(6_500_000.0 / (bmp.width.toLong() * bmp.height)).toFloat())
            if (f <= 1.02f) return null
            val w = (bmp.width * f).toInt().coerceAtLeast(1)
            val h = (bmp.height * f).toInt().coerceAtLeast(1)
            Bitmap.createScaledBitmap(bmp, w, h, false)
        } catch (t: Throwable) { null }
    }

    /** v1.4.26 — the HARD stretch (the manga-era law the mild 2/98 general
     *  pass replaced for SCREENS): grayscale + 5/95 percentile remap. Pure
     *  mapping = [stretchOf] (probe-pinned); the percentiles + the <24 skip
     *  are the manga law (probe-pinned constants in scripts/test_v1426.py). */
    private fun hardStretch(bmp: Bitmap) {
        try {
            val w = bmp.width
            val h = bmp.height
            if (w <= 0 || h <= 0 || w * h > 8_000_000) return
            val px = IntArray(w * h)
            bmp.getPixels(px, 0, w, 0, 0, w, h)
            val hist = IntArray(256)
            for (p in px) {
                val y = (299 * (p and 0xFF) + 587 * ((p shr 8) and 0xFF) +
                        114 * ((p shr 16) and 0xFF)) / 1000
                hist[y]++
            }
            val total = w * h
            var p5 = 0
            var p95 = 255
            var acc = 0
            for (i in 0 until 256) {
                acc += hist[i]
                if (acc >= total * 5 / 100) { p5 = i; break }
            }
            acc = 0
            for (i in 255 downTo 0) {
                acc += hist[i]
                if (acc >= total * 5 / 100) { p95 = i; break }
            }
            if (p95 - p5 < 24) return                 // already contrasty
            val map = IntArray(256)
            for (i in 0 until 256) map[i] = stretchOf(p5, p95, i)
            for (i in px.indices) {
                val g = map[(299 * (px[i] and 0xFF) + 587 * ((px[i] shr 8) and 0xFF) +
                        114 * ((px[i] shr 16) and 0xFF)) / 1000]
                px[i] = (px[i] and (0xFF shl 24)) or (g shl 16) or (g shl 8) or g
            }
            bmp.setPixels(px, 0, w, 0, 0, w, h)
        } catch (_: Throwable) {}
    }

    /**
     * v1.4.26 — PURE (probe-pinned): cluster OCR line boxes into BUBBLE
     * regions. Two boxes MERGE when their line-height-inflated rects touch:
     * every box is inflated by [BUBBLE_GROW] (0.6) x its own height in all
     * four directions (a bubble's stacked lines and a vertical column's
     * side-by-side runs sit within a fraction of a line height of each
     * other; distinct bubbles are a bubble-diameter apart). Repeated
     * union-merge over the inflated rects until stable; the cluster's box
     * is the UNION of the ORIGINAL member boxes + a [BUBBLE_PAD] (2) px pad,
     * clamped to the page. */
    internal fun bubblesOf(boxes: Array<Rect>): Array<Rect> {
        val out = ArrayList<Rect>()
        if (boxes.isEmpty()) return out.toTypedArray()
        val rects = ArrayList<Rect>(boxes.size)
        for (b in boxes) rects.add(Rect(b))
        var merged = true
        while (merged) {
            merged = false
            outer@ for (i in rects.indices) {
                for (j in i + 1 until rects.size) {
                    val gi = grownOf(rects[i])
                    val gj = grownOf(rects[j])
                    if (gi.left <= gj.right && gj.left <= gi.right &&
                            gi.top <= gj.bottom && gj.top <= gi.bottom) {
                        rects[i].union(rects[j])
                        rects.removeAt(j)
                        merged = true
                        break@outer
                    }
                }
            }
        }
        for (r in rects) {
            val cr = Rect(r.left - BUBBLE_PAD, r.top - BUBBLE_PAD,
                    r.right + BUBBLE_PAD, r.bottom + BUBBLE_PAD)
            if (cr.width() >= 8 && cr.height() >= 8) out.add(cr)
        }
        return out.toTypedArray()
    }

    /** the [bubblesOf] inflation helper (pure). */
    private fun grownOf(r: Rect): Rect {
        val dy = (BUBBLE_GROW * maxOf(1, r.height())).toInt()
        return Rect(r.left - dy, r.top - dy, r.right + dy, r.bottom + dy)
    }

    /** probe-pinned constants: the cluster inflation (0.6 x own height) and
     *  the bubble box pad (2 px). */
    internal const val BUBBLE_GROW = 0.6f
    internal const val BUBBLE_PAD = 2

    /** ONE bubble card per cluster: the cluster's own extent (ONLY the
     *  bubble's text — never a grid cell), the sampled bubble paper, the
     *  median ORIGINAL line height, the stacked-line text. POOL thread. */
    private fun mangaBlocks(bmp: Bitmap, lines: ArrayList<SBlock>): ArrayList<SBlock> {
        val out = ArrayList<SBlock>()
        if (lines.isEmpty()) return out
        val clusters = bubblesOf(Array(lines.size) { lines[it].box })
        for (cr in clusters) {
            val members = ArrayList<SBlock>()
            for (l in lines) {
                if (cr.contains(l.box.left, l.box.top) &&
                        cr.contains(l.box.right - 1, l.box.bottom - 1)) members.add(l)
            }
            if (members.isEmpty()) continue
            val text = members.joinToString("\n") { it.orig }
            val sb = SBlock(Rect(cr), text, regionLight(bmp, cr))
            sb.bg = sampleRing(bmp, cr)
            sb.thPx = medianLine(members)
            out.add(sb)
            if (out.size >= MAXBLK) break
        }
        return out
    }

    private fun medianLine(members: List<SBlock>): Float {
        val th = members.map { it.thPx }.filter { it > 0f }.sorted()
        return if (th.isEmpty()) 0f else th[th.size / 2]
    }

    /**
     * v1.4.26 — THE OCR-BLIND BUBBLE REGIONS (the manga vision path): the
     *  LOCAL, GEOMETRIC detector — bright connected regions on a ~1/8
     *  grayscale downscale that do NOT touch the image border (the page's
     *  own paper is border-connected; a bubble is an INTERIOR paper-white
     *  blob), sized 1.5%-25% of the page, aspect 0.25-4.0. Each uncovered
     *  region crops through the vision text-only pass and its card sits
     *  INSIDE the region — never a grid cell, never the art; box_2d stays
     *  retired. POOL thread.
     */
    private fun visionRegions(a: Activity, bmp: Bitmap, g: Int, tl: String,
                              bubbles: ArrayList<SBlock>, hd: Boolean = false) {
        if (gen.get() != g || cancelled) return
        try {
            Diag.log(a, "scr manga vision regions")
        } catch (_: Throwable) {}
        try {
            prog?.set("Reading missed bubbles\u2026", -1)
            val regions = brightRegions(bmp)
            val blocks = ArrayList<SBlock>(bubbles)
            for ((i, rr) in regions.withIndex()) {
                if (gen.get() != g || cancelled) return
                // a region already carrying OCR text is not ours to cover
                val covered = bubbles.any {
                    val interW = minOf(it.box.right, rr.right) - maxOf(it.box.left, rr.left)
                    val interH = minOf(it.box.bottom, rr.bottom) - maxOf(it.box.top, rr.top)
                    interW > 0 && interH > 0 &&
                            (interW * interH) * 2 >= rr.width() * rr.height()
                }
                if (covered) continue
                val card = visionBubbleCard(a, bmp, rr, tl, null, hd)
                if (card != null) blocks.add(card)
                else try { Diag.log(a, "scr manga region " + i + " fail") } catch (_: Throwable) {}
            }
            if (blocks.isEmpty()) {
                failOcr(a, bmp, g, "ai " + AiBridge.lastError.take(60),
                        "AI translation failed — " + AiBridge.lastError.take(60))
                return
            }
            try { Diag.log(a, "scr manga vision ok regions=" + blocks.size) } catch (_: Throwable) {}
            main.post { deliverAiBlocks(a, bmp, blocks, g) }
        } catch (t: Throwable) {
            failOcr(a, bmp, g, "vision", null)
        }
    }

    /** one vision card INSIDE its detected bubble region (the region's own
     *  rect — never a grid cell). POOL thread. */
    private fun visionBubbleCard(a: Activity, bmp: Bitmap, rr: Rect,
                                 tl: String, ctx: String?, hd: Boolean = false): SBlock? {
        val tile = try {
            Bitmap.createBitmap(bmp, rr.left, rr.top, rr.width(), rr.height())
        } catch (_: Throwable) { null } ?: return null
        // v1.4.28 — Manga HD's encode: 1600 px / q90 (vs the vision tile's
        // 1280 / q75) — the ONLY difference the HD mode keeps now that the
        // vertical OCR models are gone from the path
        val enc = if (hd) encodeScaled(tile, 1600, 90) else encodeAi(tile)
        try { tile.recycle() } catch (_: Throwable) {}
        if (enc == null) return null
        val text = try {
            AiBridge.visionTileTranslate(a, enc.b64, tl, enc.w, enc.h, ctx)
        } catch (_: Throwable) { null }
        if (text == null || text.isBlank() || text.length < 3) return null
        val sb = SBlock(Rect(rr), text, regionLight(bmp, rr))
        sb.trans = text
        sb.rev = 1
        sb.bg = sampleRing(bmp, rr)
        return sb
    }

    /**
     * v1.4.26 — PURE-ish (constants probe-pinned): the bright-region
     *  detector — [BRIGHT_TH] (>= 200) pixels on a downscale whose long
     *  edge is <= [BRIGHT_DS] (256), connected components (flood fill),
     *  border-touching components dropped (page paper), area in
     *  1.5%-25% of the page, aspect 0.25-4.0, the survivors scaled back to
     *  ORIGINAL coordinates, biggest first, capped at [BRIGHT_MAX] (8).
     *  POOL thread.
     */
    internal fun brightRegions(bmp: Bitmap): Array<Rect> {
        return try {
            val ds = minOf(BRIGHT_DS.toFloat() / maxOf(bmp.width, bmp.height), 1f)
            val w = maxOf(1, (bmp.width * ds).toInt())
            val h = maxOf(1, (bmp.height * ds).toInt())
            val small = Bitmap.createScaledBitmap(bmp, w, h, true)
            val px = IntArray(w * h)
            small.getPixels(px, 0, w, 0, 0, w, h)
            try { small.recycle() } catch (_: Throwable) {}
            val seen = BooleanArray(w * h)
            val found = ArrayList<IntArray>()   // x0,y0,x1,y1,area (downscale coords)
            for (y0 in 0 until h) {
                for (x0 in 0 until w) {
                    val i0 = y0 * w + x0
                    if (seen[i0]) continue
                    val l = lumOfPx(px[i0])
                    if (l < BRIGHT_TH) continue
                    // flood fill this bright component
                    var minX = x0; var maxX = x0
                    var minY = y0; var maxY = y0
                    var area = 0
                    val st = ArrayList<Int>()
                    st.add(i0); seen[i0] = true
                    while (st.isNotEmpty()) {
                        val i = st.removeAt(st.size - 1)
                        val x = i % w
                        val y = i / w
                        area++
                        if (x < minX) minX = x
                        if (x > maxX) maxX = x
                        if (y < minY) minY = y
                        if (y > maxY) maxY = y
                        if (x > 0 && !seen[i - 1] && lumOfPx(px[i - 1]) >= BRIGHT_TH) { seen[i - 1] = true; st.add(i - 1) }
                        if (x < w - 1 && !seen[i + 1] && lumOfPx(px[i + 1]) >= BRIGHT_TH) { seen[i + 1] = true; st.add(i + 1) }
                        if (y > 0 && !seen[i - w] && lumOfPx(px[i - w]) >= BRIGHT_TH) { seen[i - w] = true; st.add(i - w) }
                        if (y < h - 1 && !seen[i + w] && lumOfPx(px[i + w]) >= BRIGHT_TH) { seen[i + w] = true; st.add(i + w) }
                    }
                    // border-connected = the page's own paper, not a bubble
                    if (minX == 0 || minY == 0 || maxX == w - 1 || maxY == h - 1) continue
                    val rw = maxX - minX + 1
                    val rh = maxY - minY + 1
                    val pageN = w.toLong() * h
                    val areaN = area.toLong()
                    if (areaN * 100 < pageN * 3 / 2) continue        // < 1.5%
                    if (areaN * 100 > pageN * 25) continue           // > 25%
                    val ratio = maxOf(rw, rh).toFloat() / minOf(rw, rh)
                    if (ratio > 4f) continue
                    found.add(intArrayOf(minX, minY, maxX + 1, maxY + 1, area))
                }
            }
            found.sortByDescending { it[4] }
            val out = ArrayList<Rect>(minOf(found.size, BRIGHT_MAX))
            val inv = 1f / ds
            for (f in found) {
                if (out.size >= BRIGHT_MAX) break
                val l = (f[0] * inv).toInt().coerceIn(0, bmp.width - 8)
                val t = (f[1] * inv).toInt().coerceIn(0, bmp.height - 8)
                val r = (f[2] * inv).toInt().coerceAtMost(bmp.width).coerceAtLeast(l + 8)
                val b = (f[3] * inv).toInt().coerceAtMost(bmp.height).coerceAtLeast(t + 8)
                out.add(Rect(l, t, r, b))
            }
            out.toTypedArray()
        } catch (_: Throwable) { arrayOf() }
    }

    /** the [brightRegions] constants (probe-pinned). */
    internal const val BRIGHT_TH = 200
    internal const val BRIGHT_DS = 256
    internal const val BRIGHT_MAX = 8

    private fun lumOfPx(p: Int): Int =
            (299 * (p and 0xFF) + 587 * ((p shr 8) and 0xFF) + 114 * ((p shr 16) and 0xFF)) / 1000

    /** the model name WITHOUT the key ever leaving the diag channel.
     *  v1.4.21: names the EFFECTIVE translate model (the dedicated
     *  translate-model picker when set, the shared chat model otherwise). */
    private fun aiModelForDiag(a: Activity): String {
        return try {
            val sp = a.getSharedPreferences("bolt_ai", Context.MODE_PRIVATE)
            val m = sp.getString("translateModel", "")!!.ifBlank {
                sp.getString("model", "")!!
            }
            m.take(40).ifBlank { "default" }
        } catch (_: Throwable) { "default" }
    }

    /** AI blocks ready — translations are ALREADY in them (no gtx pass). */
    private fun deliverAiBlocks(a: Activity, bmp: Bitmap, blocks: ArrayList<SBlock>, g: Int) {
        if (gen.get() != g) return
        prog?.close()
        prog = null
        schip?.text = "Mode: " + scriptLabel(lastScript)
        val v = viewRef
        if (v != null && v.bmpRef() === bmp) {
            v.blocks.clear()
            v.blocks.addAll(blocks)
            v.invalidate()
        } else {
            openOverlay(a, bmp, blocks, true)
        }
    }

    /** user-cancel exit (progress dialog Cancel / metered decline mid-download). */
    private fun cancelOcr(a: Activity, bmp: Bitmap?, g: Int) {
        cancelled = true
        main.post {
            try {
                prog?.close(); prog = null
                teardownHost()
                val v = viewRef
                if (bmp != null && (v == null || v.bmpRef() !== bmp)) {
                    try { bmp.recycle() } catch (_: Throwable) {}
                }
                try { Diag.log(a, "scr ocr cancel") } catch (_: Throwable) {}
            } catch (_: Throwable) {}
        }
    }

    /** run [fn] on the main thread and wait briefly for its value (POOL only). */
    private fun <T> onMainGet(fn: () -> T): T? {
        var out: T? = null
        val lat = CountDownLatch(1)
        main.post {
            try { out = fn() } catch (_: Throwable) {} finally { lat.countDown() }
        }
        try { lat.await(30, TimeUnit.SECONDS) } catch (_: Throwable) {}
        return out
    }

    /** blocking yes/no dialog (POOL only — the latch waits for the user). */
    private fun confirmDialog(a: Activity, title: String, msg: String): Boolean {
        val lat = CountDownLatch(1)
        val ok = AtomicBoolean(false)
        main.post {
            try {
                AlertDialog.Builder(a)
                    .setTitle(title)
                    .setMessage(msg)
                    .setPositiveButton("Download") { d, _ ->
                        ok.set(true)
                        try { d.dismiss() } catch (_: Throwable) {}
                    }
                    .setNegativeButton("Cancel") { d, _ -> }
                    .setOnDismissListener { lat.countDown() }
                    .show()
            } catch (t: Throwable) { lat.countDown() }
        }
        try { lat.await(180, TimeUnit.SECONDS) } catch (_: Throwable) {}
        return ok.get()
    }

    /**
     * v1.3.77 — THE INK ANALYSIS (the matching kit's second act). The
     * v1.3.76 field report: "the manga text place detection and overlaying
     * covering only the old text portion got worse" — a card can only
     * cover the old text if its rect IS the text's extent, and neither
     * the model nor tesseract returns glyph-tight boxes on stylised art.
     * This measures the INK directly: sample the local background ring
     * (bubble paper / page tone / panel dark — [sampleRing]), profile the
     * pixels inside the box that differ from that background by
     * luminance, shrink the rect to the actual ink extents (guarded: a
     * side may never remove more than half the span — a bad ring guess
     * must not gut a good box), and read the dominant ink-band height
     * along the rows — the ORIGINAL's own line height, which is what the
     * overlay's font size starts from (v1.3.78: one axis for every text;
     * vertical originals ride the same row bands). POOL thread only (it walks
     * the box pixels, sampled ~64×64 max).
     */
    private class InkInfo(val rect: Rect, val bg: Int, val linePx: Float)

    /** ink = luminance ≥ this far from the sampled background */
    private const val INK_DELTA = 48

    private fun analyze(bmp: Bitmap, box: Rect): InkInfo {
        return try {
            val bg = sampleRing(bmp, box)
            val L = box.left.coerceAtLeast(0)
            val T = box.top.coerceAtLeast(0)
            val R = box.right.coerceAtMost(bmp.width)
            val B = box.bottom.coerceAtMost(bmp.height)
            if (R - L < 10 || B - T < 10) return InkInfo(box, bg, 0f)
            val lumBg = lumOf(bg)
            val step = maxOf(1, maxOf(R - L, B - T) / 64)
            val nRows = (B - T + step - 1) / step
            val nCols = (R - L + step - 1) / step
            val rowInk = IntArray(nRows)
            val colInk = IntArray(nCols)
            for (iy in 0 until nRows) {
                val y = minOf(B - 1, T + iy * step)
                for (ix in 0 until nCols) {
                    val x = minOf(R - 1, L + ix * step)
                    if (kotlin.math.abs(lumOf(bmp.getPixel(x, y)) - lumBg) >= INK_DELTA) {
                        rowInk[iy]++; colInk[ix]++
                    }
                }
            }
            // a row/column counts as inky at ~8% ink coverage — strokes
            // cover 30-60% of a text line's width, so 8% keeps faint
            // stylised glyphs and drops bleed-through noise
            val rowTh = maxOf(1, nCols / 12)
            val colTh = maxOf(1, nRows / 12)
            val r0 = firstInky(rowInk, rowTh)
            val r1 = if (r0 < 0) -1 else lastInky(rowInk, rowTh)
            val c0 = firstInky(colInk, colTh)
            val c1 = if (c0 < 0) -1 else lastInky(colInk, colTh)
            var nl = L; var nt = T; var nr = R; var nb = B
            if (r0 >= 0 && r1 >= r0) {
                val candTop = T + r0 * step - step
                val candBot = T + (r1 + 1) * step
                // a side may never remove more than half the span — a bad
                // ring guess must not gut a good box, but a bubble-margin
                // box (30-40% padding per side) MUST tighten
                if (candTop > T + (B - T) / 2) nt = candTop.coerceAtLeast(T)
                if (candBot < B - (B - T) / 2) nb = candBot.coerceAtMost(B)
            }
            if (c0 >= 0 && c1 >= c0) {
                val candLeft = L + c0 * step - step
                val candRight = L + (c1 + 1) * step
                if (candLeft > L + (R - L) / 2) nl = candLeft.coerceAtLeast(L)
                if (candRight < R - (R - L) / 2) nr = candRight.coerceAtMost(R)
            }
            var rect = Rect(nl, nt, nr, nb)
            if (rect.width() < 6 || rect.height() < 6) rect = Rect(box)
            // the ORIGINAL's own line height: median ink-band run along
            // the rows — the glyph/line height the font starts from
            // (v1.3.78: vertical originals ride the same row bands — one
            // stacked character per band is still the glyph size, the right
            // starting font for the horizontal text that replaced the
            // rotated-card design the field rejected)
            val linePx = medianBand(rowInk, rowTh, step)
            InkInfo(rect, bg, linePx)
        } catch (t: Throwable) {
            InkInfo(Rect(box), 0, 0f)
        }
    }

    /** first index whose count ≥ th, -1 when none */
    private fun firstInky(a: IntArray, th: Int): Int {
        for (i in a.indices) if (a[i] >= th) return i
        return -1
    }

    /** last index whose count ≥ th, -1 when none */
    private fun lastInky(a: IntArray, th: Int): Int {
        for (i in a.indices.reversed()) if (a[i] >= th) return i
        return -1
    }

    /** median run-length (in px) of the ≥th bands — the glyph/line height */
    private fun medianBand(a: IntArray, th: Int, step: Int): Float {
        val runs = ArrayList<Int>()
        var i = 0
        while (i < a.size) {
            if (a[i] >= th) {
                var j = i
                while (j < a.size && a[j] >= th) j++
                runs.add(j - i)
                i = j
            } else i++
        }
        if (runs.isEmpty()) return 0f
        runs.sort()
        return runs[runs.size / 2] * step.toFloat()
    }

    /** ITU-R BT.601 luminance of a 0xAARRGGBB color */
    private fun lumOf(c: Int): Int =
        (Color.red(c) * 299 + Color.green(c) * 587 + Color.blue(c) * 114) / 1000

    /** average luminance under the box (>127 = light region). */
    private fun regionLight(bmp: Bitmap, r: Rect): Boolean {
        return try {
            var sum = 0L
            var n = 0
            val sx = maxOf(1, r.width() / 20)
            val sy = maxOf(1, r.height() / 20)
            var y = r.top.coerceAtLeast(0)
            while (y < r.bottom.coerceAtMost(bmp.height)) {
                var x = r.left.coerceAtLeast(0)
                while (x < r.right.coerceAtMost(bmp.width)) {
                    val p = bmp.getPixel(x, y)
                    sum += (Color.red(p) * 299 + Color.green(p) * 587 + Color.blue(p) * 114) / 1000
                    n++
                    x += sx
                }
                y += sy
            }
            n > 0 && (sum / n) > 127
        } catch (t: Throwable) { true }
    }

    /**
     * v1.3.76 — the BACKGROUND RING. The v1.3.75 card was a fixed
     * light/dark slab, and the field said it "does not match the
     * backgrounds". This samples a thin ring JUST OUTSIDE the AI's tight
     * box (the bubble paper / page tone / panel dark that surrounds the
     * text), trims outliers with a median band, and returns the local
     * color — the card then paints with what is actually behind the text.
     * 0 on any failure (caller falls back to the legacy card).
     */
    private fun sampleRing(bmp: Bitmap, r: Rect): Int {
        return try {
            val m = maxOf(2, minOf(8, minOf(r.width(), r.height()) / 6))
            val pts = ArrayList<Long>(24)
            val l = r.left - m
            val rt = r.right + m
            val tp = r.top - m
            val bt = r.bottom + m
            // 4 samples per side, stepped along the ring
            for (i in 0 until 4) {
                val fx = l + (r.width() + 2 * m) * i / 3
                val fy = tp + (r.height() + 2 * m) * i / 3
                pts.add(point(bmp, fx, tp))
                pts.add(point(bmp, fx, bt))
                pts.add(point(bmp, l, fy))
                pts.add(point(bmp, rt, fy))
            }
            val good = pts.filter { it >= 0 }
            if (good.size < 6) return 0
            // median band: drop the wildest quartiles (art strokes that
            // clipped the ring) and average the middle
            val sorted = good.sorted()
            val lo = sorted.size / 4
            val hi = sorted.size - lo
            var rs = 0L; var gs = 0L; var bs = 0L; var n = 0
            for (i in lo until hi) {
                val p = sorted[i].toInt()
                rs += (p shr 16) and 0xFF; gs += (p shr 8) and 0xFF; bs += p and 0xFF; n++
            }
            if (n == 0) 0 else Color.rgb((rs / n).toInt(), (gs / n).toInt(), (bs / n).toInt())
        } catch (t: Throwable) { 0 }
    }

    /** one clamped pixel as 0xAARRGGBB, -1 when out of range */
    private fun point(bmp: Bitmap, x: Int, y: Int): Long {
        if (x < 0 || y < 0 || x >= bmp.width || y >= bmp.height) return -1L
        return bmp.getPixel(x, y).toLong() and 0xFFFFFFFFL
    }

    // ---------------- translation ----------------

    private fun translateAll(a: Activity, view: ScreenView, tl: String) {
        val blocks = view.blocks
        view.chip?.text = "\u2192 $tl \u00b7 \u2026"
        val ok = AtomicInteger(0)
        val done = AtomicInteger(0)
        val total = blocks.size
        for (b in blocks) {
            b.trans = null
            b.rev++
            POOL.execute {
                val r = PageTranslate.gtx(b.orig, tl)
                b.trans = r.first
                if (r.first != null) ok.incrementAndGet()
                val d = done.incrementAndGet()
                main.post {
                    try {
                        if (view.chip != null) {
                            view.chip?.text = if (d < total) "\u2192 $tl \u00b7 $d/$total"
                            else "\u2192 $tl"
                        }
                        view.invalidate()
                        if (d == total) {
                            try { Diag.log(a, "scr tx tl=$tl blocks=$total ok=" +
                                    ok.get() + " fail=" + (total - ok.get())) } catch (_: Throwable) {}
                            if (ok.get() == 0) Fx.toast(a, "Translation failed \u2014 check connection")
                        }
                    } catch (_: Throwable) {}
                }
            }
        }
    }

    // ---------------- the overlay ----------------

    private fun openOverlay(a: Activity, bmp: Bitmap, blocks: ArrayList<SBlock>, ai: Boolean) {
        val tl = lastTl ?: PageTranslate.deviceTl()
        val view = ScreenView(a, bmp, blocks)
        val bar = LinearLayout(a)
        bar.orientation = LinearLayout.HORIZONTAL
        bar.gravity = Gravity.CENTER_VERTICAL or Gravity.END
        val pad = Fx.dp(a, 10).toInt()
        bar.setPadding(pad, pad, pad, pad)

        fun chip(label: String, sizeDp: Int, bold: Boolean): TextView {
            val t = TextView(a)
            t.text = label
            t.textSize = sizeDp.toFloat()
            t.typeface = if (bold) com.bolt.browser.util.Ui.bold() else Typeface.DEFAULT
            t.setTextColor(Color.WHITE)
            t.setPadding(Fx.dp(a, 12).toInt(), Fx.dp(a, 7).toInt(), Fx.dp(a, 12).toInt(), Fx.dp(a, 7).toInt())
            try { t.setBackgroundResource(com.bolt.browser.R.drawable.bg_chip) } catch (_: Throwable) {}
            val lp = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            lp.leftMargin = Fx.dp(a, 8).toInt()
            t.layoutParams = lp
            return t
        }

        val chip = chip(tl.uppercase(), 12, true)
        chip.setOnClickListener {
            try { Diag.log(a, "scr pick") } catch (_: Throwable) {}
            pickLanguage(a, tl) { newTl ->
                lastTl = newTl
                translateAll(a, view, newTl)
            }
        }
        view.chip = chip
        val script = chip("Mode: " + scriptLabel(lastScript), 11, false)
        script.setOnClickListener {
            try { Diag.log(a, "scr scriptpick") } catch (_: Throwable) {}
            pickScript(a) { k ->
                if (k != lastScript) {
                    lastScript = k
                    try { Diag.log(a, "scr script $k") } catch (_: Throwable) {}
                    reRun(a, view, k)
                }
            }
        }
        schip = script
        // v1.3.77 — THE RECAPTURE CHIP (the live-reading loop): the v1.3.76
        // report said screen translate "is still not usable to translate
        // manga panels live" — the friction was the walk back through the
        // menu + picker for every new page. One tap now dismisses the
        // overlay, waits out the dialog animation, re-captures the CURRENT
        // screen and re-runs the SAME script — flip the manga page, tap ↻,
        // read, repeat.
        val redo = chip("\u21bb", 15, false)
        redo.setOnClickListener {
            try { Diag.log(a, "scr redo") } catch (_: Throwable) {}
            val w = aiWeb?.get()
            val op = tabOpener
            val k = lastScript
            dismiss()
            if (w != null && !a.isFinishing) {
                main.postDelayed({
                    try { startWithScript(a, w, k, op) } catch (_: Throwable) {}
                }, 450)
            }
        }
        val save = chip("Save", 12, false)
        save.setOnClickListener { save(a, view) }
        val close = chip("\u2715", 15, false)
        close.setOnClickListener { dismiss() }

        bar.addView(chip)
        bar.addView(script)
        bar.addView(redo)
        bar.addView(save)
        bar.addView(close)

        val root = FrameLayout(a)
        root.setBackgroundColor(Color.BLACK)
        val flp = FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
        root.addView(view, flp)
        val blp = FrameLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        bar.layoutParams = blp
        root.addView(bar)

        val d = Dialog(a)
        d.requestWindowFeature(Window.FEATURE_NO_TITLE)
        d.setContentView(root)
        d.setOnDismissListener {
            view.closed = true
            view.chip = null
            if (dialog === d) dialog = null
            viewRef = null
            schip = null
            teardownHost()
        }
        try {
            d.window?.setLayout(ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT)
        } catch (_: Throwable) {}
        d.show()
        try {
            d.window?.setLayout(ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT)
        } catch (_: Throwable) {}
        dialog = d
        viewRef = view
        // v1.3.74: AI blocks arrive WITH their translations (the model read
        // AND translated in one pass) — the per-line gtx round is for OCR
        if (!ai) translateAll(a, view, tl)
    }

    /** re-run on the SAME capture with a different script (overlay stays). */
    private fun reRun(a: Activity, view: ScreenView, k: String) {
        val bmp = view.bmpRef()
        val g = gen.incrementAndGet()
        cancelled = false
        POOL.execute {
            try {
                pipeline(a, bmp, g)
            } catch (t: Throwable) {
                failOcr(a, null, g, "pipe2", null)
            }
        }
    }

    /** the mode picker (AI / Basic OCR — v1.3.78: the script zoo is gone
     *  at the user's word; the universal Basic pass is the no-AI fallback).
     *  v1.3.75: the neutral "AI settings" button makes the provider / key /
     *  model / base URL EDITABLE any time — the v1.3.74 flow offered no way
     *  back into the config once a key existed ("no option to change inputs
     *  I once make"). Saving a key continues straight into the AI script. */
    private fun pickScript(a: Activity, onPick: (String) -> Unit) {
        try {
            // v1.4.37-beta115 (P3) — the stock 4-door picker retired onto
            // the house CHOICE SHEET (the audit law: every option list is
            // the sheet family; the extra doors ride their own rows).
            var def = SCRIPT_KEYS.indexOf(lastScript)
            if (def < 0) def = 0
            val rows = ArrayList<String>()
            SCRIPT_LABELS.forEach { rows.add(it) }
            rows.add("AI settings")
            rows.add("OCR language: " + srcLabelOf(a, srcPack(a)))
            com.bolt.browser.util.Ui.choiceSheet(a, "Translate screen",
                    rows.toTypedArray(), def) { w ->
                when (w) {
                    SCRIPT_LABELS.size -> {
                        try { Diag.log(a, "scr ai cfg edit") } catch (_: Throwable) {}
                        AiBridge.configDialog(a, { url -> openAiUrl(a, url) }) {
                            // saved a key — run the AI script the user was
                            // clearly setting up (the capture follows normally)
                            onPick("ai")
                        }
                    }
                    SCRIPT_LABELS.size + 1 -> {
                        // v1.4.24 — THE SOURCE-LANGUAGE DOOR (the
                        // hardcoded-OCR corpse): the OCR pass's language is
                        // now a pick, SEPARATE from the translate TARGET —
                        // this row opens the source picker, then returns HERE
                        // so the mode choice still completes.
                        try { Diag.log(a, "scr srcpick") } catch (_: Throwable) {}
                        pickSrcLanguage(a) { pickScript(a, onPick) }
                    }
                    else -> onPick(SCRIPT_KEYS[w])
                }
            }
        } catch (t: Throwable) {
            Fx.toast(a, "Could not open the language picker")
        }
    }

    /** v1.4.24 — the OCR SOURCE picker (the hardcoded-OCR-language
     *  corpse): the translate language list the target picker already
     *  uses — mapped to tesseract packs — plus the legacy Auto
     *  CN+JP+EN row for the manga case. The choice persists
     *  ("scrSrc"); every later OCR pass, hybrid or basic, rides it. */
    private fun pickSrcLanguage(a: Activity, then: () -> Unit) {
        try {
            val langs = a.resources.getStringArray(com.bolt.browser.R.array.translate_langs)
            val codes = a.resources.getStringArray(com.bolt.browser.R.array.translate_codes)
            val labels = ArrayList<String>(langs.size + 1)
            val packs = ArrayList<String>(langs.size + 1)
            for (i in codes.indices) {
                val p = tessPackOf(codes[i]) ?: continue
                labels.add(if (i < langs.size) langs[i] else codes[i])
                packs.add(p)
            }
            labels.add("Auto \u2014 CN+JP+EN (manga)")
            packs.add("auto")
            // v1.4.37-beta115 (P3) — the stock picker retired onto the
            // house choice sheet (dismiss-on-pick; outside = cancel).
            var def = packs.indexOf(srcPack(a))
            if (def < 0) def = 0
            com.bolt.browser.util.Ui.choiceSheet(a, "OCR reads which language?",
                    labels.toTypedArray(), def) { w ->
                setSrc(a, packs[w])
                try { Diag.log(a, "scr src " + packs[w]) } catch (_: Throwable) {}
                then()
            }
        } catch (t: Throwable) {
            Fx.toast(a, "Could not open the language picker")
        }
    }

    /** the key-link opener — NEW TAB when BrowserActivity wired one, the
     *  old same-tab load otherwise. */
    private fun openAiUrl(a: Activity, url: String) {
        val opener = tabOpener
        if (opener != null) {
            try { Fx.toast(a, "Opening in a new tab — come back after pasting the key") } catch (_: Throwable) {}
            try { opener.open(url) } catch (_: Throwable) {}
            return
        }
        try {
            val w = aiWeb?.get()
            if (w != null) {
                Fx.toast(a, "Opening AI Studio — create a free key, then come back")
                w.post { try { w.loadUrl(url) } catch (_: Throwable) {} }
            }
        } catch (_: Throwable) {}
    }

    /** the same single-choice language dialog the page translator uses. */
    private fun pickLanguage(a: Activity, cur: String, onPick: (String) -> Unit) {
        try {
            val langs = a.resources.getStringArray(com.bolt.browser.R.array.translate_langs)
            val codes = a.resources.getStringArray(com.bolt.browser.R.array.translate_codes)
            var def = 0
            for (i in codes.indices) if (codes[i] == cur) { def = i; break }
            // v1.4.37-beta115 (P3) — the stock picker retired onto the
            // house choice sheet.
            com.bolt.browser.util.Ui.choiceSheet(a,
                    a.getString(com.bolt.browser.R.string.translate_to),
                    langs, def) { w -> onPick(codes[w]) }
        } catch (t: Throwable) {
            Fx.toast(a, "Could not open the language picker")
        }
    }

    @JvmStatic
    fun dismiss() {
        val d = dialog ?: return
        dialog = null
        viewRef = null
        schip = null
        prog?.close()
        prog = null
        teardownHost()
        try { d.dismiss() } catch (_: Throwable) {}
    }

    private fun teardownHost() {
        val h = host ?: return
        host = null
        h.destroy()
    }

    // ---------------- save (composite render → Pictures) ----------------

    private fun save(a: Activity, view: ScreenView) {
        Thread({
            var uri: android.net.Uri? = null
            try {
                val out = view.composite() ?: throw IllegalStateException("composite failed")
                val name = "Bolt-translate-" + System.currentTimeMillis() + ".png"
                if (android.os.Build.VERSION.SDK_INT >= 29) {
                    val cv = android.content.ContentValues()
                    cv.put(android.provider.MediaStore.Images.Media.DISPLAY_NAME, name)
                    cv.put(android.provider.MediaStore.Images.Media.MIME_TYPE, "image/png")
                    uri = a.contentResolver.insert(
                        android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv)
                    if (uri == null) throw IllegalStateException("insert failed")
                    a.contentResolver.openOutputStream(uri)?.use { o ->
                        out.compress(Bitmap.CompressFormat.PNG, 100, o)
                    }
                } else {
                    @Suppress("DEPRECATION")
                    val dir = android.os.Environment.getExternalStoragePublicDirectory(
                        android.os.Environment.DIRECTORY_PICTURES)
                    if (dir != null && !dir.exists()) dir.mkdirs()
                    val f = java.io.File(dir, name)
                    java.io.FileOutputStream(f).use { out.compress(Bitmap.CompressFormat.PNG, 100, it) }
                    uri = android.net.Uri.fromFile(f)
                }
                try { if (out !== view.bmpRef()) out.recycle() } catch (_: Throwable) {}
            } catch (t: Throwable) {
                uri = null
            }
            val ok = uri != null
            try { Diag.log(a, "scr save ok=" + (if (ok) 1 else 0)) } catch (_: Throwable) {}
            a.runOnUiThread {
                Fx.toast(a, if (ok) "Saved to Pictures" else "Save failed")
            }
        }, "bolt-scrsave").start()
    }

    // ---------------- the progress dialog (downloads / engine / OCR) ----------

    private class ScrProgress private constructor(private val dlg: AlertDialog,
                                                  private val tv: TextView,
                                                  private val bar: ProgressBar) {
        fun set(msg: String, pct: Int) {
            main.post {
                try {
                    tv.text = msg
                    bar.isIndeterminate = pct < 0
                    if (pct >= 0) bar.progress = pct
                } catch (_: Throwable) {}
            }
        }
        fun close() {
            main.post { try { dlg.dismiss() } catch (_: Throwable) {} }
        }

        companion object {
            fun show(a: Activity, title: String, onCancel: () -> Unit): ScrProgress {
                val tv = TextView(a)
                tv.text = "Starting\u2026"
                val bar = ProgressBar(a, null, android.R.attr.progressBarStyleHorizontal)
                bar.max = 100
                bar.isIndeterminate = true
                val pad = Fx.dp(a, 20).toInt()
                val wrap = LinearLayout(a)
                wrap.orientation = LinearLayout.VERTICAL
                wrap.setPadding(pad, pad / 2, pad, 0)
                wrap.addView(tv)
                val lp = LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
                wrap.addView(bar, lp)
                val dlg = AlertDialog.Builder(a)
                    .setTitle(title)
                    .setView(wrap)
                    .setNegativeButton("Cancel") { d, _ ->
                        try { d.dismiss() } catch (_: Throwable) {}
                        onCancel()
                    }
                    .setCancelable(false)
                    .show()
                return ScrProgress(dlg, tv, bar)
            }
        }
    }

    // ---------------- the headless OCR WebView (tesseract.js host) ------------

    /**
     * A 1×1 INVISIBLE headless WebView. Loads the 4 KB asset page (base URL
     * pinned to cdn.jsdelivr.net so the tesseract.js engine + wasm core are
     * same-origin fetches served by the CDN's immutable cache), and serves
     * language models from filesDir through shouldInterceptRequest at
     * https://bolt.ocr/tess — the host never resolves anywhere; EVERY request
     * to it stays on the device. Results come back through the BoltOcr bridge.
     *
     * v1.4.11 — THE CONTEXT LEAK. The host WebView used to be built with the
     * ACTIVITY (`WebView(a)`) and attached to the activity's decor view — but
     * this object lives in the `ScreenTranslate` singleton, which outlives
     * every activity. Screen rotation destroyed the activity while the
     * singleton kept the WebView (context → the whole activity + its view
     * tree) pinned forever: the classic rotation leak. The WebView is now
     * built with `a.applicationContext` (an app-scoped context that never
     * dies) and is NEVER attached — a headless WebView needs no window to
     * load a page and run JS/wasm; every other context use inside this class
     * (asset read, model files, diag log) rides the same appCtx so no
     * activity reference survives construction.
     */
    private class OcrHost(a: Activity) {
        private val wv: WebView
        private val appCtx: Context = a.applicationContext
        private val mainH = Handler(Looper.getMainLooper())
        @Volatile private var destroyed = false
        @Volatile private var ready = false
        @Volatile private var onDone: ((String) -> Unit)? = null
        @Volatile private var onFail: ((String) -> Unit)? = null
        var onProgress: ((String, Int) -> Unit)? = null
        private var wd: Runnable? = null
        private var diagN = 0
        // v1.4.27 — the job sequence (the timeout's owner token): each
        // pushWhenReady arms its timer with its own number; a timer that
        // fires after an overtaking run replaced the callbacks is a no-op
        private val jobSeq = java.util.concurrent.atomic.AtomicInteger(0)

        init {
            // v1.4.11: appCtx, never the activity — see the class header (the
            // rotation leak). The activity parameter is read exactly once
            // here and never stored.
            wv = WebView(appCtx)
            wv.layoutParams = ViewGroup.LayoutParams(1, 1)
            wv.visibility = View.INVISIBLE
            val s = wv.settings
            s.javaScriptEnabled = true
            // no domStorage / no fileAccess / no database — the page owns
            // nothing local; models arrive through the interceptor below
            wv.addJavascriptInterface(Bridge(), "BoltOcr")
            wv.webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(v: WebView,
                                                     req: WebResourceRequest): WebResourceResponse? {
                    val u: Uri = req.url
                    if (u.host == "bolt.ocr") {
                        val lang = (u.lastPathSegment ?: "").substringBefore('.')
                        if (lang in LANG_OK) {
                            val f = modelFile(appCtx, lang)
                            if (f.exists() && f.length() > MIN_MODEL) {
                                val r = WebResourceResponse("application/octet-stream", null,
                                    FileInputStream(f))
                                r.responseHeaders = mapOf(
                                    "Access-Control-Allow-Origin" to "*",
                                    "Cache-Control" to "no-store")
                                return r
                            }
                        }
                        // unknown/missing model: a clean local 404 (never a
                        // real DNS attempt at bolt.ocr)
                        return WebResourceResponse("text/plain", "utf-8", 404, "Not Found",
                            mapOf("Access-Control-Allow-Origin" to "*"),
                            ByteArrayInputStream(ByteArray(0)))
                    }
                    return null // the pinned cdn.jsdelivr.net engine fetches pass through
                }
            }
            wv.webChromeClient = object : WebChromeClient() {
                override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                    // v1.4.28 — THE VISIBLE-FAIL LAW: console ERROR/WARNING
                    // lines (the wasm engine's model-parameter warnings)
                    // always ride the diag; routine lines stay capped.
                    val lv = m.messageLevel()
                    val errish = lv == ConsoleMessage.MessageLevel.ERROR
                            || lv == ConsoleMessage.MessageLevel.WARNING
                    if (errish || diagN < 12) {
                        if (!errish) diagN++
                        try { Diag.log(appCtx, "scr ocr console " + m.message()) } catch (_: Throwable) {}
                    }
                    return true
                }
            }
            // v1.4.11: NOT attached — the old decorView addView pinned the
            // WebView to the (dying-on-rotation) activity's window; a
            // headless app-context WebView runs its page unattached.
            val html = try {
                appCtx.assets.open("scr_ocr.html").bufferedReader().use { it.readText() }
            } catch (t: Throwable) { "" }
            wv.loadDataWithBaseURL("https://cdn.jsdelivr.net/", html, "text/html", "utf-8", null)
        }

        /** push the image in binder-safe chunks, then fire the OCR job.
         *  v1.4.26 — [mime] rides the data URL the host page builds (jpeg
         *  default; the manga pass sends PNG — line art hates JPEG
         *  ringing, the restored v1.3.74 law).
         *  v1.4.27 — THE RE-ARM (the fails-after-a-few-runs corpse): a
         *  run while a job is STILL pending means the page's tesseract
         *  worker is stuck in a slow/failed recognize (the retired
         *  whole-page manga pass stacked its next run behind one; the
         *  overwriting here orphaned the old callbacks and the stale
         *  150 s timeout later fired into the NEW job). A busy page is
         *  now RESET FIRST — window.__reset terminates the worker and
         *  clears the chunk queue — so the fresh run always starts on a
         *  clean worker instead of queueing forever behind a dead one.
         *  The page's own pending guard fails fast ('busy') if Kotlin
         *  ever loses the race. */
        fun run(langs: Array<String>, b64: String, done: (String) -> Unit,
                 fail: (String) -> Unit, mime: String = "jpeg") {
            mainH.post {
                if (destroyed) { fail("destroyed"); return@post }
                if (onDone != null || onFail != null) {
                    // the previous job never resolved: its callbacks are
                    // orphaned (their generation is stale — failOcr no-ops),
                    // and its stuck worker would queue this run forever
                    onDone = null
                    onFail = null
                    try {
                        wv.evaluateJavascript("window.__reset&&window.__reset()", null)
                    } catch (_: Throwable) {}
                }
                onDone = done
                onFail = fail
                pushWhenReady(langs.joinToString("+"), b64, 0, mime)
            }
        }

        private fun pushWhenReady(langs: String, b64: String, tries: Int, mime: String) {
            if (destroyed) return
            if (!ready) {
                if (tries >= 40) { val f = onFail; onDone = null; onFail = null; f?.invoke("page-timeout"); return }
                mainH.postDelayed({ pushWhenReady(langs, b64, tries + 1, mime) }, 500)
                return
            }
            for (c in b64.chunked(200_000)) {
                wv.evaluateJavascript("window.__push('$c')", null)
            }
            wv.evaluateJavascript("window.__ocr('$langs','$mime')", null)
            // v1.4.27 — THE SEQUENCE-GUARDED TIMEOUT: the timer only fires
            // the job it was armed for (an overtaking run replaced the
            // callbacks — its own timer owns the page now), and a TIMEOUT
            // ALSO re-arms the page (__reset kills the stuck worker so
            // every LATER run starts clean — the timeout used to leave the
            // page poisoned for good)
            val mySeq = jobSeq.incrementAndGet()
            val w = Runnable {
                if (jobSeq.get() != mySeq) return@Runnable
                val f = onFail ?: return@Runnable
                onDone = null
                onFail = null
                try {
                    wv.evaluateJavascript("window.__reset&&window.__reset()", null)
                } catch (_: Throwable) {}
                f.invoke("timeout")
            }
            wd = w
            mainH.postDelayed(w, 150_000)
        }

        fun destroy() {
            destroyed = true
            onDone = null
            onFail = null
            wd?.let { mainH.removeCallbacks(it) }
            mainH.post {
                try { (wv.parent as? ViewGroup)?.removeView(wv) } catch (_: Throwable) {}
                try { wv.destroy() } catch (_: Throwable) {}
            }
        }

        /** the page → Kotlin channel (bridge thread). */
        private inner class Bridge {
            @JavascriptInterface
            fun ready() { ready = true }

            @JavascriptInterface
            fun progress(status: String, pct: Int) {
                onProgress?.invoke(status, pct)
            }

            @JavascriptInterface
            fun done(json: String) {
                val d = onDone ?: return
                onDone = null
                onFail = null
                wd?.let { mainH.removeCallbacks(it) }
                d.invoke(json)
            }

            @JavascriptInterface
            fun fail(msg: String) {
                val f = onFail ?: return
                onDone = null
                onFail = null
                wd?.let { mainH.removeCallbacks(it) }
                f.invoke(msg)
            }

            @JavascriptInterface
            fun diag(s: String) {
                // v1.4.28 — THE VISIBLE-FAIL LAW: error-ish lines ALWAYS ride
                // the diag (the old 12-line cap could swallow an init/
                // recognize failure behind routine progress noise — the
                // "chars=0 lines=0 for ALL languages" report stayed
                // invisible); routine lines stay capped.
                val errish = s.contains("fail") || s.contains("error") || s.contains("warn")
                if (errish || diagN < 12) {
                    if (!errish) diagN++
                    try { Diag.log(appCtx, "scr ocr js $s") } catch (_: Throwable) {}
                }
            }
        }
    }

    // ---------------- the view (bitmap + translated boxes) ----------------

    private class ScreenView(a: Context, val bmp: Bitmap, val blocks: ArrayList<SBlock>) :
            View(a) {

        @Volatile var chip: TextView? = null
        var closed = false

        private val fillP = Paint(Paint.ANTI_ALIAS_FLAG)
        private val lineP = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            style = Paint.Style.STROKE
            strokeWidth = 2f
        }
        private val tmp = RectF()
        private val dens = resources.displayMetrics.density
        private val minPx = 9f * dens
        private val maxPx = 26f * dens

        fun bmpRef(): Bitmap = bmp

        override fun onDraw(c: Canvas) {
            try {
                c.drawColor(Color.BLACK)
                val vw = width.toFloat()
                val vh = height.toFloat()
                if (vw <= 0 || vh <= 0) return
                val sc = minOf(vw / bmp.width, vh / bmp.height)
                val dx = (vw - bmp.width * sc) / 2f
                val dy = (vh - bmp.height * sc) / 2f
                tmp.set(dx, dy, dx + bmp.width * sc, dy + bmp.height * sc)
                c.drawBitmap(bmp, null, tmp, null)
                for (b in blocks) drawBlock(c, b, sc, dx, dy)
            } catch (t: Throwable) {}
        }

        private fun drawBlock(c: Canvas, b: SBlock, sc: Float, dx: Float, dy: Float) {
            val l = dx + b.box.left * sc
            val t = dy + b.box.top * sc
            val r = dx + b.box.right * sc
            val bt = dy + b.box.bottom * sc
            if (r - l < 4 || bt - t < 4) return
            val tr = b.trans
            tmp.set(l, t, r, bt)
            // v1.3.76 — the matching kit: card paints the SAMPLED local
            // background (bubble paper / page tone), text contrasts with
            // that color, corners scale with the box, and the font starts
            // from the ORIGINAL text's own line height instead of w/6
            val bgc = if (b.bg != 0) b.bg
                else if (b.light) Color.argb(255, 252, 252, 253) else Color.argb(255, 18, 19, 23)
            val lum = (Color.red(bgc) * 299 + Color.green(bgc) * 587 + Color.blue(bgc) * 114) / 1000
            val radius = (minOf(r - l, bt - t) * 0.22f).coerceIn(4f * dens, 22f * dens)
            if (tr != null) {
                // translated: a card over the original text
                fillP.color = if (b.bg != 0)
                    Color.argb(242, Color.red(bgc), Color.green(bgc), Color.blue(bgc))
                else if (b.light) Color.argb(238, 252, 252, 253)
                else Color.argb(232, 18, 19, 23)
                c.drawRoundRect(tmp, radius, radius, fillP)
                val text = tr.ifBlank { b.orig }
                val tcol = if (lum > 140) Color.argb(255, 17, 18, 22)
                           else Color.argb(255, 240, 242, 246)
                run {
                    // v1.3.78: ONE text path — horizontal, wrapped,
                    // vertically centered. A tall narrow card (a manga
                    // column) reads as stacked lines, never sideways.
                    val lay = layoutFor(b, text, (tmp.width() - 8f * dens).toInt().coerceAtLeast(12),
                            (tmp.height() - 6f * dens).toInt(), tcol)
                    c.save()
                    c.clipRect(tmp)
                    // v1.3.77: the shrunk-to-fit text centers vertically in
                    // the card — a small translation riding a tall bubble
                    // must not cling to the card's top edge
                    val cy = t + ((bt - t) - lay.height) / 2f
                    c.translate(l + 4f * dens, if (cy > t) cy else t + 3f * dens)
                    lay.draw(c)
                    c.restore()
                }
            } else {
                // not yet translated (or failed): outlined original, dimmed
                lineP.color = Color.argb(150, 138, 180, 255)
                c.drawRoundRect(tmp, radius, radius, lineP)
                val lay = layoutFor(b, b.orig, (tmp.width() - 8f * dens).toInt().coerceAtLeast(12),
                        (tmp.height() - 6f * dens).toInt(), Color.argb(165, 255, 255, 255))
                c.save()
                c.clipRect(tmp)
                c.translate(l + 4f * dens, t + 3f * dens)
                lay.draw(c)
                c.restore()
            }
        }

        /** auto-shrinking StaticLayout, cached per (block, revision, size).
         *  v1.3.76: the STARTING size comes from the original text's own
         *  line height (thPx * sc) when the AI reported it — the v1.3.75
         *  w/6 heuristic is only the fallback now. v1.3.77: the start is
         *  also capped by the CARD's own height (a single line can never
         *  tower over its box — a wrong th must not force three shrink
         *  loops before the text fits). */
        private fun layoutFor(b: SBlock, text: String, wpx: Int, hpx: Int, color: Int): StaticLayout {
            val rev = b.rev
            val ex = b.layout
            if (ex != null && b.layoutRev == rev && b.layoutW == wpx && b.layoutH == hpx) return ex
            val tp = TextPaint(TextPaint.ANTI_ALIAS_FLAG)
            tp.color = color
            tp.typeface = com.bolt.browser.util.Ui.bold()
            val cap = maxOf(minPx, minOf(maxPx * 1.6f, hpx.toFloat()))
            var size = (if (b.thPx > 0f) (b.thPx * scaleHint()) else (wpx / 6f))
                .coerceIn(minPx, cap)
            var lay: StaticLayout
            while (true) {
                tp.textSize = size
                lay = StaticLayout.Builder.obtain(text, 0, text.length, tp, wpx)
                        .setAlignment(Layout.Alignment.ALIGN_CENTER)
                        .setLineSpacing(0f, 1.08f)
                        .setIncludePad(false)
                        .build()
                if (lay.height <= hpx || size <= minPx) break
                size = (size * 0.86f).coerceAtLeast(minPx)
            }
            b.layout = lay
            b.layoutRev = rev
            b.layoutW = wpx
            b.layoutH = hpx
            return lay
        }

        /** the screen-scale for thPx (bitmap px -> view px) */
        private fun scaleHint(): Float {
            val vw = width.toFloat()
            val vh = height.toFloat()
            if (vw <= 0 || vh <= 0 || bmp.width <= 0 || bmp.height <= 0) return 1f
            return minOf(vw / bmp.width, vh / bmp.height)
        }

        override fun onTouchEvent(e: MotionEvent): Boolean {
            if (e.action != MotionEvent.ACTION_UP) return true
            try {
                val vw = width.toFloat()
                val vh = height.toFloat()
                if (vw <= 0 || vh <= 0) return true
                val sc = minOf(vw / bmp.width, vh / bmp.height)
                val dx = (vw - bmp.width * sc) / 2f
                val dy = (vh - bmp.height * sc) / 2f
                val x = e.x
                val y = e.y
                var hit: SBlock? = null
                for (b in blocks) {
                    val l = dx + b.box.left * sc
                    val t = dy + b.box.top * sc
                    val r = dx + b.box.right * sc
                    val bt = dy + b.box.bottom * sc
                    if (x >= l && x <= r && y >= t && y <= bt) { hit = b; break }
                }
                hit?.let { showBlock(context, it) }
            } catch (t: Throwable) {}
            return true
        }

        private fun showBlock(ctx: Context, b: SBlock) {
            try {
                val tr = b.trans
                val msg = b.orig + "\n\n\u2193\n\n" + (tr ?: "\u2026")
                // v1.4.37-beta115 (P3) — the stock viewer retired onto the
                // house notice sheet (one filled Copy action; outside =
                // close); the sheet family needs an Activity — the
                // overlay's context unwraps to one, else the legacy stock
                // dialog serves the non-activity corner honestly.
                var act: Activity? = ctx as? Activity
                if (act == null) {
                    var c: Context = ctx
                    while (c is android.content.ContextWrapper) {
                        if (c is Activity) { act = c; break }
                        c = c.baseContext
                    }
                }
                val a = act
                if (a != null && !a.isFinishing) {
                    com.bolt.browser.util.Ui.noticeSheet(a,
                            if (tr != null) "Translated text" else "Original text",
                            msg, "Copy") {
                        try {
                            val cm = ctx.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                            cm.setPrimaryClip(ClipData.newPlainText("bolt", (tr ?: b.orig)))
                            Fx.toast(ctx, "Copied \u2713")
                        } catch (t: Throwable) {}
                    }
                    return
                }
                AlertDialog.Builder(ctx)
                        .setTitle(if (tr != null) "Translated text" else "Original text")
                        .setMessage(msg)
                        .setPositiveButton("Copy") { d, _ ->
                            try {
                                val cm = ctx.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                                cm.setPrimaryClip(ClipData.newPlainText("bolt", (tr ?: b.orig)))
                                Fx.toast(ctx, "Copied \u2713")
                            } catch (t: Throwable) {}
                            try { d.dismiss() } catch (_: Throwable) {}
                        }
                        .setNegativeButton("Close", null)
                        .show()
            } catch (t: Throwable) {}
        }

        /** bitmap + overlays rendered at BITMAP resolution (for Save). */
        fun composite(): Bitmap? {
            return try {
                val out = Bitmap.createBitmap(bmp.width, bmp.height, Bitmap.Config.ARGB_8888)
                val c = Canvas(out)
                c.drawBitmap(bmp, 0f, 0f, null)
                val saveMin = minPx / 2f   // bitmap px are denser than view px at fit<1
                for (b in blocks) drawBlockInto(c, b, saveMin)
                out
            } catch (t: Throwable) { null }
        }

        private fun drawBlockInto(c: Canvas, b: SBlock, minSize: Float) {
            val l = b.box.left.toFloat()
            val t = b.box.top.toFloat()
            val r = b.box.right.toFloat()
            val bt = b.box.bottom.toFloat()
            if (r - l < 4 || bt - t < 4) return
            tmp.set(l, t, r, bt)
            val tr = b.trans
            // v1.3.76: the composite paints the SAME matched card the live
            // overlay shows — sampled background, contrast text, scaled
            // corners, th-based font (v1.3.78: horizontal text only)
            val bgc = if (b.bg != 0) b.bg
                else if (b.light) Color.argb(255, 252, 252, 253) else Color.argb(255, 18, 19, 23)
            val lum = (Color.red(bgc) * 299 + Color.green(bgc) * 587 + Color.blue(bgc) * 114) / 1000
            val radius = (minOf(r - l, bt - t) * 0.22f).coerceIn(4f, 24f)
            if (tr != null) {
                fillP.color = if (b.bg != 0)
                    Color.argb(242, Color.red(bgc), Color.green(bgc), Color.blue(bgc))
                else if (b.light) Color.argb(238, 252, 252, 253)
                else Color.argb(232, 18, 19, 23)
                c.drawRoundRect(tmp, radius, radius, fillP)
                val text = tr.ifBlank { b.orig }
                val tcol = if (lum > 140) Color.argb(255, 17, 18, 22)
                           else Color.argb(255, 240, 242, 246)
                run {
                    // v1.3.78: the composite paints the same horizontal,
                    // centered card the live overlay shows — no rotated
                    // columns anywhere
                    val lay = fit(b, text, (tmp.width() - 8).toInt().coerceAtLeast(12),
                            (tmp.height() - 6).toInt(), tcol, minSize)
                    c.save()
                    c.clipRect(tmp)
                    val cy = t + ((bt - t) - lay.height) / 2f
                    c.translate(l + 4, if (cy > t) cy else t + 3)
                    lay.draw(c)
                    c.restore()
                }
            }
        }

        private fun fit(b: SBlock, text: String, wpx: Int, hpx: Int, color: Int,
                        minSize: Float): StaticLayout {
            val tp = TextPaint(TextPaint.ANTI_ALIAS_FLAG)
            tp.color = color
            tp.typeface = com.bolt.browser.util.Ui.bold()
            // bitmap space: thPx is already in bitmap pixels (scale 1);
            // the start is capped by the card height like the live overlay
            val cap = maxOf(minSize, minOf(42f, hpx.toFloat()))
            var size = (if (b.thPx > 0f) b.thPx else (wpx / 6f))
                .coerceIn(minSize, cap)
            var lay: StaticLayout
            while (true) {
                tp.textSize = size
                lay = StaticLayout.Builder.obtain(text, 0, text.length, tp, wpx)
                        .setAlignment(Layout.Alignment.ALIGN_CENTER)
                        .setLineSpacing(0f, 1.08f)
                        .setIncludePad(false)
                        .build()
                if (lay.height <= hpx || size <= minSize) break
                size = (size * 0.86f).coerceAtLeast(minSize)
            }
            return lay
        }
    }
}
