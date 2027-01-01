package com.bolt.browser.util

import android.content.ContentValues
import android.content.Context
import android.net.Uri
import android.os.Build
import android.provider.MediaStore

/**
 * v1.4.37-beta117 (P3, zai-2) — THE VOICE ARCHIVE'S PUBLIC HOME.
 *
 * The owner (d): "For tinyasr the voice model size in settings now says
 * 74mb. By high compression when not in use I meant compress to sub 5mb
 * and keep that only in app data… Otherwise doubling app size with cache
 * is useless just to save 4mb in app data." The measurement
 * (scripts/v1437b117/voice_compress_evidence.md, run twice
 * independently): the INT4-quantized pack is near-incompressible (best
 * codec saves ~0.84 MB of 33.4; sub-5 MB needs re-quantizing, which
 * breaks the owner-praised accuracy), and Android ships gzip/deflate
 * only — a stronger codec needs a native lib in the APK. THEREFORE the
 * honest superior variant: the compressed archives (the gz's, sha-pinned
 * upstream bytes) live OUTSIDE app data in public Download/BoltVoice
 * (MediaStore.Downloads, the beta116 OfflineStore pattern — survives
 * Clear data; ~0 MB of app Data at rest); the gunzipped working copies
 * stay in cacheDir ONLY while Bolt runs (Android's Cache bucket, gone at
 * close — the beta116 cycle, unchanged). The engine .so + sizes ledger
 * stay in files/voice/tinyasr (the .so needs a real dlopen path, ~1.8 MB
 * — stated honestly in the row).
 *
 * Every write follows the move-verify law (pending -> copy -> byte-verify
 * -> read-back -> sha256-verify -> finalize): a torn write never
 * finalizes, and a failed write NEVER deletes the source (never a
 * zero-copy state — the voice law).
 */
object VoiceArchiveStore {

    /** the MediaStore.Downloads relative path (Download/BoltVoice). */
    const val DIR_NOTE = "Download/BoltVoice"

    const val ASR_NAME = "en-ru-uk.tzf.gz"
    const val VAD_NAME = "silero_vad.onnx.gz"
    const val MIME = "application/gzip"

    /** MediaStore.Downloads exists 29+ (the RMX2020 target; <29 keeps the
     *  legacy in-app home — the honest limit, stated in the sheet). */
    @JvmStatic
    fun available(): Boolean = Build.VERSION.SDK_INT >= 29

    /** one committed archive row under BoltVoice (null when absent). The
     *  row match is re-checked IN CODE (name + path + finalized) — the
     *  selection is advisory: a provider that ignores it (tests, OEMs)
     *  must never leak another collection's row into this answer. */
    @JvmStatic
    fun find(c: Context, name: String): Row? {
        if (!available()) return null
        return try {
            val r = c.contentResolver
            r.query(MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                    arrayOf(MediaStore.MediaColumns._ID,
                            MediaStore.MediaColumns.DISPLAY_NAME,
                            MediaStore.MediaColumns.RELATIVE_PATH,
                            MediaStore.MediaColumns.SIZE,
                            MediaStore.MediaColumns.IS_PENDING),
                    MediaStore.MediaColumns.RELATIVE_PATH + " LIKE ? AND "
                            + MediaStore.MediaColumns.DISPLAY_NAME + " LIKE ?",
                    arrayOf("$DIR_NOTE%", name), null)?.use { k ->
                var out: Row? = null
                while (k.moveToNext()) {
                    val nm = k.getString(1) ?: continue
                    val path = k.getString(2) ?: continue
                    if (nm != name) continue
                    if (!path.startsWith(DIR_NOTE)) continue
                    val pending = !k.isNull(4) && k.getLong(4) != 0L
                    if (pending) continue
                    if (out != null) continue   // the FIRST committed row wins
                    val id = k.getLong(0)
                    val size = if (k.isNull(3)) 0L else k.getLong(3)
                    out = Row(Uri.withAppendedPath(
                            MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                            id.toString()), size)
                }
                out
            }
        } catch (_: Throwable) { null }
    }

    /** a committed row's uri + SIZE column (the cheap verify; the full
     *  sha256 rides the write/adopt/migrate doors only). */
    class Row(@JvmField val uri: Uri, @JvmField val size: Long)

    /** the archive bytes (a committed row's stream; null when absent). */
    @JvmStatic
    fun openStream(c: Context, name: String): java.io.InputStream? {
        if (!available()) return null
        val row = find(c, name) ?: return null
        return try {
            c.contentResolver.openInputStream(row.uri)
        } catch (_: Throwable) { null }
    }

    /** write one archive into BoltVoice: pending -> copy -> byte-verify ->
     *  read-back -> sha256-verify -> finalize. Returns the freed uri on
     *  success, null on ANY failure (a failure leaves no pending corpse
     *  and NEVER deletes the source file — the move-verify law). */
    @JvmStatic
    fun writeVerified(c: Context, name: String, sha: String,
                      expectBytes: Long, src: java.io.File): Uri? {
        if (!available() || !src.isFile()) return null
        if (sha.length != 64) return null
        val r = c.contentResolver
        var pending: Uri? = null
        // a failure deletes its own pending corpse and NEVER the source
        fun fail(p: Uri?): Uri? {
            if (p != null) try { r.delete(p, null, null) }
            catch (_: Throwable) {}
            return null
        }
        try {
            val cv = ContentValues()
            cv.put(MediaStore.MediaColumns.DISPLAY_NAME, name)
            cv.put(MediaStore.MediaColumns.MIME_TYPE, MIME)
            cv.put(MediaStore.MediaColumns.RELATIVE_PATH, DIR_NOTE)
            cv.put(MediaStore.MediaColumns.IS_PENDING, 1)
            val p = r.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv)
                    ?: return fail(null)   // nothing inserted — nothing to clean
            pending = p
            var wrote = 0L
            java.io.FileInputStream(src).use { inp ->
                r.openOutputStream(p).use { out ->
                    if (out == null) return fail(p)
                    val buf = ByteArray(1 shl 16)
                    while (true) {
                        val n = inp.read(buf)
                        if (n < 0) break
                        if (n > 0) { out.write(buf, 0, n); wrote += n }
                    }
                    out.flush()
                }
            }
            // the copy must carry every byte (a torn copy never finalizes)
            if (wrote != src.length() || wrote != expectBytes) return fail(p)
            // the read-back verify (real streams both ways)
            var readBack = 0L
            var digest: java.security.MessageDigest? = null
            try {
                digest = java.security.MessageDigest.getInstance("SHA-256")
            } catch (_: Throwable) {}
            r.openInputStream(p).use { back ->
                if (back == null) return fail(p)
                val vb = ByteArray(1 shl 16)
                while (true) {
                    val m = back.read(vb)
                    if (m < 0) break
                    readBack += m
                    digest?.update(vb, 0, m)
                }
            }
            if (readBack != expectBytes) return fail(p)
            val d = digest?.digest()
            val sb = StringBuilder(if (d != null) d.size * 2 else 0)
            if (d != null) for (b in d) sb.append(String.format("%02x", b.toInt() and 0xff))
            if (sb.toString() != sha.lowercase()) return fail(p)
            val fin = ContentValues()
            fin.put(MediaStore.MediaColumns.IS_PENDING, 0)
            if (r.update(p, fin, null, null) < 1) return fail(p)
            return p
        } catch (_: Throwable) {
            return fail(pending)
        }
    }

    /** delete every BoltVoice archive row (the Delete-all door + the
     *  keep-OFF close). Returns the deleted rows (count; the bytes were
     *  never app Data — Android's Download holds them). */
    @JvmStatic
    fun clear(c: Context): Int {
        if (!available()) return 0
        var n = 0
        try {
            val r = c.contentResolver
            r.query(MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                    arrayOf(MediaStore.MediaColumns._ID),
                    MediaStore.MediaColumns.RELATIVE_PATH + " LIKE ?",
                    arrayOf("$DIR_NOTE%"), null)?.use { k ->
                while (k.moveToNext()) {
                    val uri = Uri.withAppendedPath(
                            MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                            k.getLong(0).toString())
                    try { r.delete(uri, null, null); n++ } catch (_: Throwable) {}
                }
            }
        } catch (_: Throwable) {}
        return n
    }

    /** the home's honest state for the row's math: the two archives'
     *  committed bytes (0 when the home is empty or unavailable). */
    @JvmStatic
    fun archiveBytes(c: Context): Long {
        if (!available()) return 0L
        var n = 0L
        try {
            for (name in arrayOf(ASR_NAME, VAD_NAME)) {
                val row = find(c, name) ?: continue
                n += row.size
            }
        } catch (_: Throwable) {}
        return n
    }
}
