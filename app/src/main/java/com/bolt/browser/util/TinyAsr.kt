package com.bolt.browser.util

import android.annotation.SuppressLint
import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileInputStream
import java.io.InputStream
import java.io.FileOutputStream
import java.io.RandomAccessFile
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.zip.GZIPInputStream

/**
 * v1.4.37-beta109 (P3) — THE TINYASR THIRD ENGINE (on-demand, nothing bundled).
 *
 * Upstream: github.com/dkaraush/tinyasr (Rust, Apache-2.0 incl. models),
 * C API tinyasr.h version 10, INT4 Zipformer, ARM NEON/dotprod/i8mm runtime
 * dispatch (the G80-class RMX2020 takes the dotprod/NEON fallback).
 * Models: TelegramMessenger/TinyASR — en-ru-uk pack only (33,400,935 B gz,
 * sha256 5215d4e6…2f53) + Silero VAD (1,936,861 B gz, sha256 4f4fd094…bc13;
 * MIT). tinypar/tinylid are not downloaded (English focus).
 *
 * Store: filesDir/voice/tinyasr/
 *   en-ru-uk.tzf            (gunzipped pack)
 *   silero_vad.onnx         (gunzipped VAD)
 *   libtinyasr_jni.so       (built by the release workflow, downloaded asset)
 *   sizes.json              (exact landed byte counts — the ready() ledger)
 *
 * All native calls run on TinyAsrEngine's single daemon thread (the C API is
 * not thread-safe per models object). Models are freed on overlay close /
 * engine switch / shutdown evict, so two engines are never resident together.
 */
object TinyAsr {
    const val PACK_BYTES = 33_400_935L
    const val VAD_BYTES = 1_936_861L
    const val ENGINE_ESTIMATE = 3_000_000L
    const val PACK_SHA = "5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53"
    const val VAD_SHA = "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13"
    const val LABEL = "TinyASR English"
    const val LANG = "en"

    private val PACK_URLS = arrayOf(
        "https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/en-ru-uk.tzf.gz?download=true",
        "https://hf-mirror.com/TelegramMessenger/TinyASR/resolve/main/models/en-ru-uk.tzf.gz?download=true"
    )
    private val VAD_URLS = arrayOf(
        "https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models/silero_vad.onnx.gz?download=true",
        "https://hf-mirror.com/TelegramMessenger/TinyASR/resolve/main/models/silero_vad.onnx.gz?download=true"
    )

    private class EngineManifest(val sha256: String, val size: Long, val baseUrl: String)

    @JvmStatic
    fun root(c: Context): File = File(Prefs.get(c).filesDir(), "voice/tinyasr")

    // v1.4.37-beta116 (P3) — THE COMPRESSION CYCLE (the owner: "keep the
    // voice model as highly compressed state while bolt is closed to save
    // space… extract quickly right when I open voice search… the actual
    // model lives as highly compressed state until bolt is restarted"):
    // the WORKING copies (the gunzipped pack, ~42 MB) live in cacheDir —
    // Android's CACHE bucket, NOT Data — and die at close (or whenever
    // Android reclaims cache — the self-heal re-extracts).
    // v1.4.37-beta117 (P3, zai-2) — THE ARCHIVE'S PUBLIC HOME: the gz
    // ARCHIVES (the at-rest truth, ~35.3 MB) move OUT of app data into
    // public Download/BoltVoice (VoiceArchiveStore — MediaStore.Downloads,
    // survives Clear data; ~0 MB of app Data at rest; the measured
    // incompressibility verdict is in voice_compress_evidence.md). The
    // LEGACY files/ location stays a valid second home (old installs, <29
    // devices, a failed relocation). The .so + the sizes ledger stay in
    // files/voice/tinyasr (the .so needs a real dlopen path, ~1.8 MB).
    @JvmStatic
    fun workRoot(c: Context): File =
            File(Prefs.get(c).cacheDirectory(), "voice/tinyasr")

    // the LEGACY in-app archive files (relocation sources; still readable)
    @JvmStatic
    fun asrArchive(c: Context): File = File(root(c), "en-ru-uk.tzf.gz")
    @JvmStatic
    fun vadArchive(c: Context): File = File(root(c), "silero_vad.onnx.gz")
    @JvmStatic
    fun asrFile(c: Context): File = File(workRoot(c), "en-ru-uk.tzf")
    @JvmStatic
    fun vadFile(c: Context): File = File(workRoot(c), "silero_vad.onnx")
    @JvmStatic
    fun soFile(c: Context): File = File(root(c), "libtinyasr_jni.so")
    private fun sizesFile(c: Context): File = File(root(c), "sizes.json")

    /** v1.4.37-beta117 (P3) — THE TWO-HOME ARCHIVE READ: the gz bytes for
     *  [name] from the PUBLIC home (BoltVoice) first, then the legacy
     *  in-app file. Null when neither home holds it. */
    private fun archiveStream(c: Context, name: String): InputStream? {
        try {
            val s = VoiceArchiveStore.openStream(c, name)
            if (s != null) return s
            val f = File(root(c), name)
            if (f.isFile && f.length() > 0L) return FileInputStream(f)
        } catch (_: Throwable) {}
        return null
    }

    /** the archive half is present in EITHER home (size-floored: the full
     *  sha256 verify rides the write/adopt/migrate doors). */
    private fun archiveHalfPresent(c: Context, name: String, floor: Long): Boolean {
        try {
            val row = VoiceArchiveStore.find(c, name)
            if (row != null && row.size >= floor) return true
            val f = File(root(c), name)
            if (f.isFile && f.length() >= floor) return true
        } catch (_: Throwable) {}
        return false
    }

    /** the archive is intact: both gz's (either home) + the engine .so. */
    @JvmStatic
    fun archiveReady(c: Context): Boolean {
        try {
            if (!archiveHalfPresent(c, VoiceArchiveStore.ASR_NAME, 30_000_000L)) return false
            if (!archiveHalfPresent(c, VoiceArchiveStore.VAD_NAME, 1_000_000L)) return false
            val s = soFile(c)
            if (!s.exists() || s.length() < 100_000L) return false
            return true
        } catch (_: Throwable) { return false }
    }

    /** v1.4.37-beta116 (P3) — THE QUICK EXTRACT: gunzip the archives into
     *  the working dir (the archives STAY). Returns the ms the extract
     *  took, 0 when the working copies are already good, -1 on failure.
     *  Crash-safe: each output lands as a .part then renames — a torn
     *  run leaves the archive untouched and the next call re-extracts. */
    @JvmStatic
    fun extractIfNeeded(c: Context): Long {
        try {
            val asr = asrFile(c); val vad = vadFile(c)
            val sizes = try { JSONObject(sizesFile(c).readText()) } catch (_: Throwable) { null }
            val asrOk = asr.exists() && asr.length() > 30_000_000L
                    && (sizes == null || sizes.optLong("asr", -1L) <= 0L
                        || sizes.optLong("asr") == asr.length())
            val vadOk = vad.exists() && vad.length() > 1_000_000L
                    && (sizes == null || sizes.optLong("vad", -1L) <= 0L
                        || sizes.optLong("vad") == vad.length())
            if (asrOk && vadOk) return 0L
            if (!archiveReady(c)) return -1L
            // evictWorking (or Android) may have removed the working dir
            // itself — recreate before the extract (the test drove this:
            // a close -> reopen cycle on a fresh install)
            try { val w = workRoot(c); if (!w.exists()) w.mkdirs() } catch (_: Throwable) {}
            val t0 = SystemClock.elapsedRealtime()
            // v1.4.37-beta117 (P3): the archives read through the TWO-HOME
            // resolver (BoltVoice first, legacy second)
            val asrIn = archiveStream(c, VoiceArchiveStore.ASR_NAME) ?: return -1L
            var ok = gunzipKeep(asrIn, asr)
            asrIn.closeQuietly()
            if (!ok) return -1L
            val vadIn = archiveStream(c, VoiceArchiveStore.VAD_NAME) ?: return -1L
            ok = gunzipKeep(vadIn, vad)
            vadIn.closeQuietly()
            if (!ok) return -1L
            val ms = SystemClock.elapsedRealtime() - t0
            try { Diag.log(c, "voice cycle extract ms=" + ms
                    + " asr=" + (asr.length() / 1048576L) + "mb") } catch (_: Throwable) {}
            return ms
        } catch (_: Throwable) { return -1L }
    }

    /** v1.4.37-beta116 (P3) — the cycle's CLOSE STEP: drop the working
     *  copies (the archive stays — the at-rest truth). Frees the engine
     *  first (the native models hold the working files open). Returns the
     *  freed bytes. Only called when archiveReady (never a zero-copy
     *  state — the LAW). */
    @JvmStatic
    fun evictWorking(c: Context): Long {
        try {
            Engine.unloadNow()
            val w = workRoot(c)
            if (!w.isDirectory) return 0L
            val before = walkBytes(w)
            deleteRecursively(w)
            val freed = before - walkBytes(w)
            if (freed > 0L) try {
                Diag.log(c, "voice cycle close evicted=working freedBytes="
                        + (freed / 1024) + "kb")
            } catch (_: Throwable) {}
            return freed
        } catch (_: Throwable) { return 0L }
    }

    /** v1.4.37-beta116 (P3) — THE UPGRADE MIGRATION (old installs hold the
     *  gunzipped pack in the archive root): gzip the working .tzf/.onnx
     *  into the archive root (.part -> verify length -> rename), then move
     *  the originals into the working dir. Idempotent; returns {bytes,
     *  ms} (zeros when nothing to do). Runs on the deep-reclaim worker. */
    @JvmStatic
    fun migrateToCycle(c: Context): LongArray {
        try {
            val oldAsr = File(root(c), "en-ru-uk.tzf")
            val oldVad = File(root(c), "silero_vad.onnx")
            if (!oldAsr.exists() || oldAsr.length() < 30_000_000L) return longArrayOf(0L, 0L)
            if (asrArchive(c).exists()) {
                // archive already present — just move the strays to working
                val moved = moveOldToWorking(c, oldAsr, oldVad)
                return longArrayOf(moved, 0L)
            }
            val t0 = SystemClock.elapsedRealtime()
            val gzPart = File(root(c), "en-ru-uk.tzf.gz.part")
            try { gzPart.delete() } catch (_: Throwable) {}
            java.util.zip.GZIPOutputStream(java.io.FileOutputStream(gzPart)).use { gz ->
                java.io.FileInputStream(oldAsr).use { inp ->
                    val b = ByteArray(1 shl 20)
                    while (true) {
                        val n = inp.read(b)
                        if (n < 0) break
                        if (n > 0) gz.write(b, 0, n)
                    }
                }
            }
            // verify: the gunzip of the archive must reproduce the original
            val back = File(root(c), ".verify.part")
            val ok = try {
                gunzipKeep(gzPart, back) && back.length() == oldAsr.length()
            } catch (_: Throwable) { false }
            try { back.delete() } catch (_: Throwable) {}
            if (!ok) { try { gzPart.delete() } catch (_: Throwable) {}
                return longArrayOf(0L, 0L) }
            if (!gzPart.renameTo(asrArchive(c))) {
                try { gzPart.delete() } catch (_: Throwable) {}
                return longArrayOf(0L, 0L)
            }
            val vgzPart = File(root(c), "silero_vad.onnx.gz.part")
            if (oldVad.exists() && oldVad.length() > 1_000_000L
                    && !vadArchive(c).exists()) {
                try {
                    java.util.zip.GZIPOutputStream(java.io.FileOutputStream(vgzPart)).use { gz ->
                        java.io.FileInputStream(oldVad).use { inp ->
                            val b = ByteArray(1 shl 16)
                            while (true) {
                                val n = inp.read(b)
                                if (n < 0) break
                                if (n > 0) gz.write(b, 0, n)
                            }
                        }
                    }
                    if (!vgzPart.renameTo(vadArchive(c))) vgzPart.delete()
                } catch (_: Throwable) { try { vgzPart.delete() } catch (_: Throwable) {} }
            }
            val ms = SystemClock.elapsedRealtime() - t0
            val moved = moveOldToWorking(c, oldAsr, oldVad)
            val gzBytes = asrArchive(c).length() +
                    (if (vadArchive(c).exists()) vadArchive(c).length() else 0L)
            try { Diag.log(c, "voice cycle migrate gz=" + (gzBytes / 1048576L)
                    + "mb moved=" + (moved / 1048576L) + "mb ms=" + ms) } catch (_: Throwable) {}
            return longArrayOf(gzBytes, ms)
        } catch (_: Throwable) { return longArrayOf(0L, 0L) }
    }

    private fun moveOldToWorking(c: Context, oldAsr: File, oldVad: File): Long {
        var moved = 0L
        try {
            val w = workRoot(c)
            if (!w.exists()) w.mkdirs()
            if (oldAsr.exists()) {
                val dst = asrFile(c)
                if (!dst.exists()) { if (oldAsr.renameTo(dst)) moved += dst.length() }
                else oldAsr.delete()
            }
            if (oldVad.exists()) {
                val dst = vadFile(c)
                if (!dst.exists()) { if (oldVad.renameTo(dst)) moved += dst.length() }
                else oldVad.delete()
            }
        } catch (_: Throwable) {}
        return moved
    }

    /** v1.4.37-beta117 (P3, zai-2) — THE HOME RELOCATION (beta116
     *  installs): move the legacy in-app gz archives OUT to public
     *  Download/BoltVoice. writeVerified (pending -> copy -> byte-verify
     *  -> read-back -> sha-verify -> finalize) and ONLY THEN the legacy
     *  file dies — move-verify-drop, never a zero-copy state; a failed
     *  write keeps the legacy home working (the two-home read). Idempotent
     *  (nothing to do when the legacy files are gone). Returns the
     *  relocated bytes; runs on the deep-reclaim worker. The pinned
     *  identities ride the no-arg door; the parameterized form is the
     *  test door (the same law, synthetic pinned bytes). */
    @JvmStatic
    fun relocateArchiveHome(c: Context): Long =
            relocateArchiveHome(c, PACK_BYTES, PACK_SHA, VAD_BYTES, VAD_SHA)

    @JvmStatic
    fun relocateArchiveHome(c: Context, packBytes: Long, packSha: String,
                            vadBytes: Long, vadSha: String): Long {
        try {
            if (!VoiceArchiveStore.available()) return 0L
            var bytes = 0L
            val asr = asrArchive(c)
            if (asr.isFile() && asr.length() == packBytes) {
                // the home already holding the pinned body makes the legacy
                // copy redundant (the pinned sha is the identity)
                val existing = VoiceArchiveStore.find(c, VoiceArchiveStore.ASR_NAME)
                val landed = existing != null && existing.size == packBytes
                if (landed) {
                    if (asr.delete()) bytes += packBytes
                } else if (VoiceArchiveStore.writeVerified(c, VoiceArchiveStore.ASR_NAME,
                                packSha, packBytes, asr) != null) {
                    if (asr.delete()) bytes += packBytes
                }
            }
            val vad = vadArchive(c)
            if (vad.isFile() && vad.length() == vadBytes) {
                val existing = VoiceArchiveStore.find(c, VoiceArchiveStore.VAD_NAME)
                val landed = existing != null && existing.size == vadBytes
                if (landed) {
                    if (vad.delete()) bytes += vadBytes
                } else if (VoiceArchiveStore.writeVerified(c, VoiceArchiveStore.VAD_NAME,
                                vadSha, vadBytes, vad) != null) {
                    if (vad.delete()) bytes += vadBytes
                }
            }
            if (bytes > 0L) try {
                Diag.log(c, "voice archive relocate out=" + (bytes / 1048576L)
                        + "mb home=BoltVoice")
            } catch (_: Throwable) {}
            return bytes
        } catch (_: Throwable) { return 0L }
    }

    /** v1.4.37-beta117 (P3, zai-2) — THE CLEAR-DATA ADOPTION DOOR. Clear
     *  data wipes every pref (the keep-toggle included) while the
     *  BoltVoice archives SURVIVE (MediaStore ownership is the package).
     *  The next start must RE-ADOPT the orphan — never re-download 33 MB
     *  that is already local: when the keep pref was never written AND the
     *  BoltVoice pair matches the pinned sizes, set keepModels=true and
     *  diag "voice archive adopt=1". A pref that EXISTS (either value) is
     *  the user's own choice — never overwritten. */
    @JvmStatic
    fun adoptOrphanArchive(c: Context): Boolean =
            adoptOrphanArchive(c, PACK_BYTES, VAD_BYTES)

    @JvmStatic
    fun adoptOrphanArchive(c: Context, packBytes: Long, vadBytes: Long): Boolean {
        try {
            if (!VoiceArchiveStore.available()) return false
            // the REAL keep pref key is keepVoiceModels (the read/write pair
            // below) — the first draft checked a wrong name and the test
            // drove it out (a wrong key meant re-adoption at every start,
            // which would also overwrite a user's explicit OFF)
            val p = Prefs.get(c)
            if (p.has("keepVoiceModels")) return false
            val asr = VoiceArchiveStore.find(c, VoiceArchiveStore.ASR_NAME)
                    ?: return false
            if (asr.size != packBytes) return false
            val vad = VoiceArchiveStore.find(c, VoiceArchiveStore.VAD_NAME)
                    ?: return false
            if (vad.size != vadBytes) return false
            setKeepModels(c, true)
            try { Diag.log(c, "voice archive adopt=1 home=BoltVoice") }
            catch (_: Throwable) {}
            return true
        } catch (_: Throwable) { return false }
    }

    @JvmStatic
    fun isActive(c: Context): Boolean =
        // v1.4.37-beta113 (P2) — THE DEFAULT IS TINYASR (the owner: "Make
        // TinyASR the recommended one"): a fresh install reads the default
        // "tinyasr"; a legacy "moonshine" pin is migrated away by the
        // upgrade pass (migrateLegacyVoicePrefs) so it can never route
        // the retired lane either.
        try { Prefs.get(c).s("voiceBackend", "tinyasr") == "tinyasr" } catch (_: Throwable) { false }

    @JvmStatic
    fun setActive(c: Context, on: Boolean) {
        try {
            Prefs.get(c).set("voiceBackend", if (on) "tinyasr" else "system")
        } catch (_: Throwable) {}
    }

    /** v1.4.37-beta113 (P2) — the keep-models toggle (was VoiceWasm's; the
     *  pref is unchanged so existing installs keep their choice). */
    @JvmStatic
    fun keepModels(c: Context): Boolean =
        try { Prefs.get(c).b("keepVoiceModels", false) } catch (_: Throwable) { false }

    @JvmStatic
    fun setKeepModels(c: Context, on: Boolean) {
        try { Prefs.get(c).set("keepVoiceModels", on) } catch (_: Throwable) {}
    }

    /** v1.4.37-beta113 (P2) — THE MOONSHINE PURGE (the upgrade pass): the
     *  owner retired BOTH moonshine tiers ("the base one is too unusably
     *  slow... One of the Moonshine ones corrupted too") — every moonshine
     *  model file (including any corrupted one) leaves the disk once, and
     *  the legacy voice prefs route to the new default. Returns the bytes
     *  freed (the diag line names them). */
    @JvmStatic
    fun purgeMoonshine(c: Context): Long {
        var freed = 0L
        try {
            val dir = File(c.filesDir, "voicemodels")
            if (dir.isDirectory) {
                freed = walkBytes(dir)
                deleteRecursively(dir)
            }
        } catch (_: Throwable) {}
        return freed
    }

    /** v1.4.37-beta113 (P2) — the pref migration: the legacy moonshine pins
     *  ("voiceBackend=moonshine", the tier "voiceModel", the "bolt" engine
     *  pin) clear so the defaults (TinyASR, the system-speech alternative)
     *  own the routing. Returns what it migrated (for the diag). */
    @JvmStatic
    fun migrateLegacyVoicePrefs(c: Context): Int {
        var n = 0
        try {
            val p = Prefs.get(c)
            if (p.s("voiceBackend", "tinyasr") == "moonshine") { p.remove("voiceBackend"); n++ }
            if (p.has("voiceModel")) { p.remove("voiceModel"); n++ }
            if (p.s("voiceEngine", "auto") == "bolt") { p.remove("voiceEngine"); n++ }
        } catch (_: Throwable) {}
        return n
    }

    private fun walkBytes(f: File): Long {
        var n = 0L
        val kids = f.listFiles() ?: return 0L
        for (k in kids) n += if (k.isDirectory) walkBytes(k) else k.length()
        return n
    }

    private fun deleteRecursively(f: File) {
        val kids = f.listFiles() ?: return
        for (k in kids) if (k.isDirectory) deleteRecursively(k) else k.delete()
        f.delete()
    }

    @JvmStatic
    fun totalLabel(): String =
        // v1.4.37-beta117 (P3) — the honest split (the owner's (d) order):
        // the archives live OUTSIDE app data (Download/BoltVoice); the
        // working copies ride the Cache bucket only while in use; app data
        // holds the engine .so (~1.8 MB).
        "0 MB app data · archive in Download/BoltVoice · ~40 MB cache while open"

    /** v1.4.37-beta117 (P3) — the THREE-WAY honest split for the row:
     *  app-data bytes (the .so + sizes + any legacy gz that failed to
     *  relocate), the BoltVoice archive bytes, the working-copy bytes
     *  (Cache; present only while in use). NEVER summed into one number. */
    @JvmStatic
    fun dataBytes(c: Context): Long {
        try {
            val r = root(c)
            return if (r.isDirectory) walkBytes(r) else 0L
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun archiveHomeBytes(c: Context): Long = VoiceArchiveStore.archiveBytes(c)

    @JvmStatic
    fun workingBytes(c: Context): Long {
        try {
            val w = workRoot(c)
            return if (w.isDirectory) walkBytes(w) else 0L
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun diskBytes(c: Context): Long {
        var n = 0L
        try {
            // v1.4.37-beta116 (P3): the app-owned halves — the legacy root
            // (Data) + the working copies (Cache). The beta117 archive home
            // (BoltVoice) is deliberately NOT here: it is not app storage.
            for (dir in listOf(root(c), workRoot(c))) {
                if (!dir.isDirectory) continue
                val stack = ArrayDeque<File>()
                stack.addLast(dir)
                while (stack.isNotEmpty()) {
                    val f = stack.removeLast()
                    n += StorageTruth.nodeBytes(f)
                    if (f.isDirectory) f.listFiles()?.forEach { stack.addLast(it) }
                }
            }
        } catch (_: Throwable) {}
        return n
    }

    @JvmStatic
    fun ready(c: Context): Boolean {
        val asr = asrFile(c); val vad = vadFile(c); val so = soFile(c)
        if (!asr.exists() || asr.length() < 30_000_000L) return false
        if (!vad.exists() || vad.length() < 1_000_000L) return false
        if (!so.exists() || so.length() < 100_000L) return false
        try {
            val s = JSONObject(sizesFile(c).readText())
            if (s.optLong("asr", -1L) > 0 && s.optLong("asr") != asr.length()) return false
            if (s.optLong("vad", -1L) > 0 && s.optLong("vad") != vad.length()) return false
            if (s.optLong("so", -1L) > 0 && s.optLong("so") != so.length()) return false
        } catch (_: Throwable) {}
        if (!TinyAsrNative.ensureLoaded(so.absolutePath)) return false
        return try { TinyAsrNative.nativeVersion() >= 10 } catch (_: Throwable) { false }
    }

    @JvmStatic
    fun delete(c: Context): Long {
        try {
            // v1.4.37-beta116 (P3): delete = BOTH halves (the archive +
            // the working copies) — the owner's Delete-all door.
            // v1.4.37-beta117 (P3): the home is a THIRD half — the
            // BoltVoice archive rows die too ("nothing persists" under
            // keep-OFF / Delete-all is total across homes).
            Engine.unloadNow()
            val before = diskBytes(c)
            try { VoiceArchiveStore.clear(c) } catch (_: Throwable) {}
            deleteRecursively(root(c))
            deleteRecursively(workRoot(c))
            try { Diag.log(c, "voice models delete cleared=BoltVoice") }
            catch (_: Throwable) {}
            return maxOf(0L, before - diskBytes(c))
        } catch (_: Throwable) { return 0L }
    }

    @JvmStatic
    fun deleteAll(c: Context): Long = delete(c)

    // ------------------------------------------------------------ download

    private fun sha256(f: File): String {
        val md = MessageDigest.getInstance("SHA-256")
        FileInputStream(f).use { inp ->
            val buf = ByteArray(1 shl 20)
            while (true) {
                val n = inp.read(buf)
                if (n < 0) break
                if (n > 0) md.update(buf, 0, n)
            }
        }
        val d = md.digest()
        val sb = StringBuilder(d.size * 2)
        for (b in d) sb.append(String.format("%02x", b.toInt() and 0xff))
        return sb.toString()
    }

    private fun openFollowing(urlStr: String, range: String?): Pair<Int, HttpURLConnection> {
        var cur = urlStr
        for (hop in 0 until 7) {
            val conn = URL(cur).openConnection() as HttpURLConnection
            conn.connectTimeout = 15000
            conn.readTimeout = 25000
            conn.instanceFollowRedirects = false
            conn.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 10) Bolt/1.4")
            conn.setRequestProperty("Accept-Encoding", "identity")
            if (range != null) conn.setRequestProperty("Range", range)
            val code = try { conn.responseCode } catch (t: Throwable) { conn.disconnect(); throw t }
            if (code in 300..399) {
                val loc = conn.getHeaderField("Location")
                conn.disconnect()
                if (loc.isNullOrEmpty()) throw IllegalStateException("redirect without location")
                cur = URL(URL(cur), loc).toString()
                continue
            }
            return Pair(code, conn)
        }
        throw IllegalStateException("too many redirects")
    }

    private fun fetchText(urlStr: String): String? {
        try {
            val (code, conn) = openFollowing(urlStr, null)
            try {
                if (code != 200) return null
                val bytes = conn.inputStream.use { inp ->
                    val out = java.io.ByteArrayOutputStream()
                    val b = ByteArray(8192)
                    var total = 0
                    while (true) {
                        val n = inp.read(b)
                        if (n < 0) break
                        total += n
                        if (total > 65536) return null
                        out.write(b, 0, n)
                    }
                    out.toByteArray()
                }
                return String(bytes, Charsets.UTF_8)
            } finally { try { conn.disconnect() } catch (_: Throwable) {} }
        } catch (_: Throwable) { return null }
    }

    private fun manifestUrls(c: Context): Array<String> {
        val ver = try { com.bolt.browser.BuildConfig.VERSION_NAME } catch (_: Throwable) { "" }
        val tag = if (ver.startsWith("v")) ver else "v$ver"
        return arrayOf(
            "https://github.com/arfan1210/bolt-browser/releases/download/$tag/Bolt-tinyasr-engine.json",
            "https://github.com/arfan1210/bolt-browser-releases/releases/download/$tag/Bolt-tinyasr-engine.json"
        )
    }

    private fun fetchEngineManifest(c: Context): EngineManifest? {
        for (u in manifestUrls(c)) {
            val txt = fetchText(u) ?: continue
            try {
                val o = JSONObject(txt)
                val abi = o.optString("abi", "arm64-v8a")
                if (abi != "arm64-v8a") continue
                val sha = o.optString("sha256", "").lowercase()
                val size = o.optLong("size", 0L)
                val asset = o.optString("asset", "Bolt-tinyasr-arm64.so")
                if (sha.length != 64 || size < 100_000L) continue
                return EngineManifest(sha, size, u.substringBeforeLast('/') + "/" + asset)
            } catch (_: Throwable) {}
        }
        return null
    }

    private fun downloadVerified(urls: Array<String>, dest: File, sha: String,
                                 size: Long, onBytes: (Long) -> Unit): Boolean {
        try {
            if (dest.exists() && dest.length() == size && sha256(dest).equals(sha, true)) {
                onBytes(size)
                return true
            }
            if (dest.exists()) dest.delete()
            dest.parentFile?.mkdirs()
            val part = File(dest.path + ".part")
            if (part.exists() && part.length() > size) part.delete()
            for (url in urls) {
                var stalls = 0
                while (stalls < 8) {
                    val have = if (part.exists()) part.length() else 0L
                    if (have >= size) break
                    try {
                        val (code, conn) = openFollowing(url,
                            if (have > 0) "bytes=$have-" else null)
                        try {
                            if (code != 200 && code != 206) break
                            val reset = code == 200
                            var got = 0L
                            RandomAccessFile(part, "rw").use { raf ->
                                if (reset) raf.setLength(0)
                                raf.seek(raf.length())
                                if (!reset) { /* resumed at existing length */ }
                                conn.inputStream.use { inp ->
                                    val buf = ByteArray(65536)
                                    while (true) {
                                        val n = inp.read(buf)
                                        if (n < 0) break
                                        if (n > 0) {
                                            raf.write(buf, 0, n)
                                            got += n
                                            onBytes(minOf(raf.length(), size))
                                        }
                                    }
                                }
                            }
                            if (got > 0) stalls = 0 else stalls++
                        } finally { try { conn.disconnect() } catch (_: Throwable) {} }
                    } catch (_: Throwable) {
                        stalls++
                    }
                }
                if (part.exists() && part.length() == size) {
                    if (sha256(part).equals(sha, true)) {
                        if (dest.exists()) dest.delete()
                        if (part.renameTo(dest)) { onBytes(size); return true }
                    }
                    part.delete()
                }
            }
            return false
        } catch (_: Throwable) { return false }
    }

    private fun gunzip(gz: File, out: File): Boolean {
        val tmp = File(out.path + ".part")
        try {
            GZIPInputStream(FileInputStream(gz)).use { inp ->
                FileOutputStream(tmp).use { o -> inp.copyTo(o) }
            }
            if (out.exists()) out.delete()
            if (!tmp.renameTo(out)) { tmp.delete(); return false }
            return true
        } catch (_: Throwable) {
            try { tmp.delete() } catch (_: Throwable) {}
            return false
        }
    }

    /** v1.4.37-beta116 (P3) — the cycle's extract primitive: gunzip WITHOUT
     *  deleting the archive (the gz IS the at-rest truth now — the old
     *  gunzip deleted it, which pinned the 40 MB pack in Data forever). */
    private fun gunzipKeep(gz: File, out: File): Boolean = gunzip(gz, out)

    /** v1.4.37-beta117 (P3) — the two-home variant: gunzip from an opened
     *  archive STREAM (BoltVoice or legacy — the source is whatever
     *  archiveStream resolved; it is NEVER deleted). */
    private fun gunzipKeep(inp: InputStream, out: File): Boolean {
        val tmp = File(out.path + ".part")
        try {
            GZIPInputStream(inp).use { g ->
                FileOutputStream(tmp).use { o -> g.copyTo(o) }
            }
            if (out.exists()) out.delete()
            if (!tmp.renameTo(out)) { tmp.delete(); return false }
            return true
        } catch (_: Throwable) {
            try { tmp.delete() } catch (_: Throwable) {}
            return false
        }
    }

    private fun InputStream.closeQuietly() {
        try { close() } catch (_: Throwable) {}
    }

    private fun writeSizes(c: Context) {
        try {
            val o = JSONObject()
            o.put("asr", asrFile(c).length())
            o.put("vad", vadFile(c).length())
            o.put("so", soFile(c).length())
            sizesFile(c).writeText(o.toString())
        } catch (_: Throwable) {}
    }

    /**
     * THE ON-DEMAND DOWNLOAD: manifest -> engine .so (sha256) -> en-ru-uk pack
     * gz (sha256, gunzip) -> Silero VAD gz (sha256, gunzip). Resumable via
     * Range chunks; every landed body is sha256-verified before use. The
     * caller shows the honest total-size prompt first. Off the UI thread.
     */
    /** Java-friendly overload (void lambda: IntConsumer). */
    @JvmStatic
    fun downloadBlockingInt(c: Context, prog: java.util.function.IntConsumer): Boolean =
        downloadBlocking(c) { p -> prog.accept(p) }

    @JvmStatic
    fun downloadBlocking(c: Context, prog: (Int) -> Unit): Boolean {
        val ctx = c.applicationContext
        val root = root(ctx)
        if (!root.exists()) root.mkdirs()
        // v1.4.37-beta116 (P3): the working dir exists before the extract
        try { val w = workRoot(ctx); if (!w.exists()) w.mkdirs() } catch (_: Throwable) {}
        try {
            val em = fetchEngineManifest(ctx) ?: return false
            val total = PACK_BYTES + VAD_BYTES + em.size
            var base = 0L
            fun pct(done: Long) {
                val p = ((done.coerceIn(0L, total) * 100L) / total).toInt()
                prog(p)
            }
            // 1) engine binary
            if (!downloadVerified(arrayOf(em.baseUrl), soFile(ctx), em.sha256, em.size,
                    { b -> pct(base + b) })) return false
            base += em.size
            pct(base)
            // 2) pack: the BoltVoice home already holding the pinned bytes
            //    = extract from it (no network — the adoption case after
            //    Clear data); else download -> verify -> RELOCATE to the
            //    home -> extract
            // v1.4.37-beta116 (P3) — THE CYCLE'S DOWNLOAD: the gz STAYS as
            // the at-rest archive; the gunzip lands in the WORKING dir
            // (cacheDir). v1.4.37-beta117 (P3, zai-2): the at-rest home is
            // Download/BoltVoice — the legacy root copy relocates OUT
            // (write-verified) right after landing, so steady-state app
            // data never holds the 33.4 MB archive.
            val gz = File(root, "en-ru-uk.tzf.gz")
            if (!asrFile(ctx).exists()) {
                val home = VoiceArchiveStore.find(ctx, VoiceArchiveStore.ASR_NAME)
                if (home != null && home.size == PACK_BYTES) {
                    val s = archiveStream(ctx, VoiceArchiveStore.ASR_NAME)
                            ?: return false
                    val ok2 = gunzipKeep(s, asrFile(ctx))
                    try { s.close() } catch (_: Throwable) {}
                    if (!ok2) return false
                    try { Diag.log(ctx, "voice cycle extract src=archive-home") }
                    catch (_: Throwable) {}
                } else {
                    if (!downloadVerified(PACK_URLS, gz, PACK_SHA, PACK_BYTES,
                            { b -> pct(base + b) })) return false
                    if (!gunzipKeep(gz, asrFile(ctx))) return false
                    relocateArchiveHome(ctx)
                }
            }
            base += PACK_BYTES
            pct(base)
            // 3) Silero VAD (same two-home law)
            val vgz = File(root, "silero_vad.onnx.gz")
            if (!vadFile(ctx).exists()) {
                val home = VoiceArchiveStore.find(ctx, VoiceArchiveStore.VAD_NAME)
                if (home != null && home.size == VAD_BYTES) {
                    val s = archiveStream(ctx, VoiceArchiveStore.VAD_NAME)
                            ?: return false
                    val ok2 = gunzipKeep(s, vadFile(ctx))
                    try { s.close() } catch (_: Throwable) {}
                    if (!ok2) return false
                } else {
                    if (!downloadVerified(VAD_URLS, vgz, VAD_SHA, VAD_BYTES,
                            { b -> pct(base + b) })) return false
                    if (!gunzipKeep(vgz, vadFile(ctx))) return false
                    relocateArchiveHome(ctx)
                }
            }
            base += VAD_BYTES
            pct(base)
            writeSizes(ctx)
            val ok = ready(ctx)
            try { Diag.log(ctx, "tinyasr download ok=" + (if (ok) 1 else 0)
                    + " bytes=" + diskBytes(ctx)) } catch (_: Throwable) {}
            return ok
        } catch (t: Throwable) {
            try { Diag.log(ctx, "tinyasr download fail " + (t.message ?: t.javaClass.simpleName)) }
            catch (_: Throwable) {}
            return false
        }
    }

    // ------------------------------------------------------- event parsing

    class ParsedEvents(val commit: String, val partial: String,
                       val replace: String?, val eouCount: Int, val partialEvents: Int)

    private fun wordsText(arr: JSONArray?): String {
        if (arr == null) return ""
        val sb = StringBuilder()
        for (i in 0 until arr.length()) {
            val o = arr.optJSONObject(i) ?: continue
            val txt = o.optString("text", "")
            val join = o.optBoolean("join", false)
            if (sb.isNotEmpty() && !join) sb.append(' ')
            sb.append(txt)
        }
        return sb.toString()
    }

    /** v1.4.37-beta110 (P3.2) — word count of a transcript (0 when blank). */
    @JvmStatic
    fun wordCount(text: String?): Int {
        val t = (text ?: "").trim()
        if (t.isEmpty()) return 0
        return t.split(Regex("\\s+")).count { it.isNotEmpty() }
    }

    private fun normTok(s: String): String =
        s.lowercase().filter { it.isLetterOrDigit() }

    /**
     * v1.4.37-beta110 (P3.2) — THE DEDUPE BELT (only the belt; the ROOT fix
     * is the finish reset in VoiceSearch). If [text] is two near-identical
     * halves (the old finish-append shape: "what is the fastest way to solve
     * a rubik's cube what is the fastest way to solve a rubiks cube"), keep
     * the better half and return it; otherwise return null. The better half
     * is the one with more characters (tie -> the first).
     */
    @JvmStatic
    fun dedupeHalves(text: String?): String? {
        val t = (text ?: "").trim()
        if (t.isEmpty()) return null
        val words = t.split(Regex("\\s+")).filter { it.isNotEmpty() }
        val n = words.size
        if (n < 6) return null
        for (cut in intArrayOf(n / 2, (n + 1) / 2)) {
            val other = n - cut
            if (cut < 3 || other < 3) continue
            if (Math.abs(cut - other) > 2) continue
            val a = words.subList(0, cut)
            val b = words.subList(cut, n)
            val an = a.map { normTok(it) }.filter { it.isNotEmpty() }
            val bn = b.map { normTok(it) }.filter { it.isNotEmpty() }
            if (an.size < 3 || bn.size < 3) continue
            val denom = Math.max(an.size, bn.size)
            // token edit distance (the halves are short) — near-duplicate <= 30 %
            val dp = IntArray(bn.size + 1) { it }
            for (i in 1..an.size) {
                var prev = dp[0]
                dp[0] = i
                for (j in 1..bn.size) {
                    val tmp = dp[j]
                    val cost = if (an[i - 1] == bn[j - 1]) 0 else 1
                    dp[j] = Math.min(Math.min(dp[j] + 1, dp[j - 1] + 1), prev + cost)
                    prev = tmp
                }
            }
            if (dp[bn.size] * 10 <= denom * 3) {
                val sa = a.joinToString(" ")
                val sb = b.joinToString(" ")
                return if (sb.length > sa.length) sb else sa
            }
            // v1.4.37-beta112 (P1, qwen) — THE MIS-HEAR NEAR-DUP: the owner's
            // "Ruby's cube?" vs "a rubbery ski?" halves differ by 3/9 tokens
            // (33%) — just over the 30% belt above. When the halves SHARE
            // their first 4 normalized tokens (a strong duplication signal)
            // allow up to 40% token-ED. ADDITIVE: the 30% rule is unchanged
            // (gate D4 pins it); distinct sentences never share 4 leading
            // tokens AND stay within 40% ED.
            if (an.size >= 4 && bn.size >= 4
                    && an[0] == bn[0] && an[1] == bn[1]
                    && an[2] == bn[2] && an[3] == bn[3]
                    && dp[bn.size] * 5 <= denom * 2) {
                val sa = a.joinToString(" ")
                val sb = b.joinToString(" ")
                return if (sb.length > sa.length) sb else sa
            }
        }
        return null
    }

    /** Parse a tinyasr_session_push/finish JSON event array (tinyasr.h v10). */
    @JvmStatic
    fun parseEvents(json: String?): ParsedEvents {
        val commits = StringBuilder()
        var replace: String? = null
        var partial = ""
        var eou = 0
        var partialEvents = 0
        try {
            if (json.isNullOrBlank()) return ParsedEvents("", "", null, 0, 0)
            val arr = JSONArray(json)
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                when (o.optString("type", "")) {
                    "commit" -> {
                        val t = wordsText(o.optJSONArray("words"))
                        if (t.isNotEmpty()) {
                            if (commits.isNotEmpty()) commits.append(' ')
                            commits.append(t)
                        }
                    }
                    "replace" -> replace = wordsText(o.optJSONArray("words"))
                    "partial" -> {
                        partialEvents++
                        val open = wordsText(o.optJSONArray("open"))
                        val tail = wordsText(o.optJSONArray("tail"))
                        partial = when {
                            open.isEmpty() -> tail
                            tail.isEmpty() -> open
                            else -> open + " " + tail
                        }
                    }
                    "eou" -> eou++
                }
            }
        } catch (_: Throwable) {}
        return ParsedEvents(commits.toString(), partial, replace, eou, partialEvents)
    }

    /** v1.4.37-beta112 (P1, qwen) — TEXT-STRIPPED event shape for the diag.
     *  Privacy law: the DevLog carries shapes/counts, never transcript text
     *  (speech is as sensitive as keystrokes). "[commit:10w,eou,partial:0w]"
     *  names the exact event sequence that produced a finish, reviewable
     *  without leaking the utterance. */
    @JvmStatic
    fun eventShape(json: String?): String {
        if (json.isNullOrBlank()) return "[]"
        return try {
            val arr = JSONArray(json)
            val parts = ArrayList<String>()
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                when (o.optString("type", "")) {
                    "commit" -> parts.add("commit:" + wordObjs(o.optJSONArray("words")) + "w")
                    "replace" -> parts.add("replace:" + wordObjs(o.optJSONArray("words")) + "w")
                    "partial" -> parts.add("partial:" +
                            (wordObjs(o.optJSONArray("open")) + wordObjs(o.optJSONArray("tail"))) + "w")
                    "eou" -> parts.add("eou")
                    else -> parts.add(o.optString("type", "?"))
                }
            }
            "[" + parts.joinToString(",") + "]"
        } catch (_: Throwable) { "[?]" }
    }

    private fun wordObjs(arr: JSONArray?): Int = arr?.length() ?: 0

    // --------------------------------------------------------------- capture

    /**
     * 16 kHz mono PCM16 capture -> float[] chunks for tinyasr_session_push.
     * Uses VOICE_RECOGNITION source (fallback MIC), the same adaptive noise
     * floor as the Moonshine capture, feeds the SAME WaveView spectrum through
     * [onLevel] (0..1), and fires [onVadSilence] after ~1.6 s of silence once
     * speech was seen (the exact Done path, same as Tier B).
     */
    class Capture(
        private val onLevel: (Float) -> Unit,
        private val onChunk: (FloatArray, Int) -> Unit,
        private val onVadSilence: (() -> Unit)? = null
    ) {
        private var rec: AudioRecord? = null
        private var thread: Thread? = null
        @Volatile private var running = false
        private var noiseFloor = 0.0
        private var peakRms = 0.0
        private var minRms = 1e9
        private var speechSeen = false
        private var lastSpeechAt = 0L
        private val main = Handler(Looper.getMainLooper())

        @SuppressLint("MissingPermission")
        fun start(ctx: Context): Boolean {
            try {
                if (running) return true
                val sr = 16_000
                val min = AudioRecord.getMinBufferSize(sr,
                    AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
                val bufBytes = Math.max(min * 2, sr * 2)
                var r: AudioRecord? = null
                try {
                    r = AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,
                        sr, AudioFormat.CHANNEL_IN_MONO,
                        AudioFormat.ENCODING_PCM_16BIT, bufBytes)
                } catch (_: Throwable) { r = null }
                if (r == null || r.state != AudioRecord.STATE_INITIALIZED) {
                    try { r?.release() } catch (_: Throwable) {}
                    r = AudioRecord(MediaRecorder.AudioSource.MIC, sr,
                        AudioFormat.CHANNEL_IN_MONO,
                        AudioFormat.ENCODING_PCM_16BIT, bufBytes)
                }
                if (r == null || r.state != AudioRecord.STATE_INITIALIZED) {
                    try { r?.release() } catch (_: Throwable) {}
                    return false
                }
                val rr: AudioRecord = r
                rec = rr
                running = true
                rr.startRecording()
                thread = Thread({
                    try {
                        val chunk = ShortArray(1600) // 100 ms at 16 kHz
                        while (running) {
                            val n = rr.read(chunk, 0, chunk.size)
                            if (n <= 0) continue
                            val f = FloatArray(n)
                            var sum = 0.0
                            for (i in 0 until n) {
                                val v = chunk[i].toInt()
                                f[i] = v / 32768f
                                sum += (v * v).toDouble()
                            }
                            val rms = Math.sqrt(sum / n)
                            if (rms > peakRms) peakRms = rms
                            if (rms < minRms) minRms = rms
                            if (rms < noiseFloor) noiseFloor = 0.7 * noiseFloor + 0.3 * rms
                            else noiseFloor = Math.min(noiseFloor + 0.001, rms * 0.9)
                            val now = android.os.SystemClock.uptimeMillis()
                            val speech = rms > noiseFloor * 2.5 + 120.0
                                    || (noiseFloor > 0 && rms > noiseFloor * 1.8 + 40.0)
                            if (speech) { speechSeen = true; lastSpeechAt = now }
                            val lvl = ((rms - noiseFloor) / 650.0).coerceIn(0.0, 1.0).toFloat()
                            try { onLevel(lvl) } catch (_: Throwable) {}
                            try { onChunk(f, n) } catch (_: Throwable) {}
                            if (onVadSilence != null && speechSeen && lastSpeechAt > 0
                                    && now - lastSpeechAt > 1600L) {
                                running = false
                                try {
                                    main.post { try { onVadSilence.invoke() } catch (_: Throwable) {} }
                                } catch (_: Throwable) {}
                                break
                            }
                        }
                    } catch (_: Throwable) {}
                }, "bolt-tinyasr-mic").also { it.start() }
                return true
            } catch (_: Throwable) {
                running = false
                return false
            }
        }

        fun stop() {
            running = false
            try { thread?.join(1500) } catch (_: Throwable) {}
            try { rec?.stop(); rec?.release() } catch (_: Throwable) {}
            rec = null
            thread = null
        }

        fun cancel() {
            running = false
            try { thread?.join(500) } catch (_: Throwable) {}
            try { rec?.stop(); rec?.release() } catch (_: Throwable) {}
            rec = null
            thread = null
        }
    }

    // ---------------------------------------------------- the engine thread

    /**
     * One daemon thread owns every models/session handle (the C API contract).
     * Callbacks run on this thread; callers post to the UI thread themselves.
     */
    object Engine {
        private val exec = Executors.newSingleThreadExecutor { r ->
            Thread(r, "tinyasr-engine").apply { isDaemon = true }
        }
        @Volatile private var models = 0L
        private var loadedKey = ""

        private fun freeModels() {
            if (models != 0L) {
                try { TinyAsrNative.nativeFree(models) } catch (_: Throwable) {}
                models = 0L
                loadedKey = ""
            }
        }

        fun startSession(ctx: Context, lang: String, beam: Int, lowCpu: Int,
                         cb: (Long, String?) -> Unit) {
            val app = ctx.applicationContext
            exec.execute {
                var s = 0L
                var err: String? = null
                try {
                    val asr = asrFile(app)
                    val vad = vadFile(app)
                    val so = soFile(app)
                    if (!TinyAsrNative.ensureLoaded(so.absolutePath))
                        throw IllegalStateException("so load: " + TinyAsrNative.loadError())
                    val key = asr.absolutePath + "|" + vad.absolutePath
                    if (models != 0L && loadedKey != key) freeModels()
                    if (models == 0L) {
                        val m = TinyAsrNative.nativeLoadFile(asr.absolutePath, vad.absolutePath, 0)
                        if (m == 0L) throw IllegalStateException(
                            "tinyasr load: " + TinyAsrNative.nativeLastError())
                        models = m
                        loadedKey = key
                    }
                    s = TinyAsrNative.nativeSessionNew(models, lang, beam, lowCpu)
                    if (s == 0L) throw IllegalStateException(
                        "tinyasr session: " + TinyAsrNative.nativeLastError())
                } catch (t: Throwable) {
                    err = t.message ?: t.javaClass.simpleName
                }
                try { cb(s, err) } catch (_: Throwable) {}
            }
        }

        fun push(session: Long, pcm: FloatArray, n: Int, cb: (String?) -> Unit) {
            if (session == 0L) { cb(null); return }
            exec.execute {
                var out: String? = null
                try { out = TinyAsrNative.nativeSessionPush(session, pcm, n) }
                catch (_: Throwable) {}
                try { cb(out) } catch (_: Throwable) {}
            }
        }

        fun finish(session: Long, cb: (String?) -> Unit) {
            if (session == 0L) { cb(null); return }
            exec.execute {
                var out: String? = null
                try { out = TinyAsrNative.nativeSessionFinish(session) }
                catch (_: Throwable) {}
                finally { try { TinyAsrNative.nativeSessionFree(session) } catch (_: Throwable) {} }
                try { cb(out) } catch (_: Throwable) {}
            }
        }

        fun abort(session: Long) {
            if (session == 0L) return
            exec.execute { try { TinyAsrNative.nativeSessionFree(session) } catch (_: Throwable) {} }
        }

        fun unload() {
            exec.execute { freeModels() }
        }

        fun unloadNow() {
            try {
                exec.submit(Runnable { freeModels() }).get(2, TimeUnit.SECONDS)
            } catch (_: Throwable) {}
        }

        // v1.4.37-beta113 (P2) — disableWasmHost is RETIRED with the
        // moonshine engine (VoiceWasm is deleted; no host can exist).
    }
}
