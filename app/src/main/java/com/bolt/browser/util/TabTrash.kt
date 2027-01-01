package com.bolt.browser.util

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/**
 * v1.3.39 — TAB TRASH BIN (new code → Kotlin; menu-3 item 7).
 * User spec: "default on, turn off-able in deep settings".
 *
 * Every closed tab (and everything "Close all" sweeps) drops into
 * filesDir/tabtrash.json with its URL/title/scroll/group; entries expire
 * after 7 days. Restore rebuilds the tab exactly like a crash-restore
 * does (WebView lazily rebuilt from the URL). Kept SEPARATE from the
 * one-tab undo snackbar — the trash is the "three days later" safety net.
 */
object TabTrash {

    const val PREF = "tabTrash"
    private const val KEEP_MS = 7L * 24 * 3600 * 1000

    private fun file(c: Context): File = File(Prefs.get(c).filesDir(), "tabtrash.json")

    @JvmStatic
    fun enabled(c: Context): Boolean = Prefs.get(c).b(PREF, true)

    /** record a tab about to be closed (home tabs carry nothing worth keeping).
     *  v1.4.37-beta17 (P5) — THE WRITE-BEHIND LAW: the read-modify-write
     *  (parse the bin, append, prune, fsync) rode the UI thread per close;
     *  the entry JSON is built on the caller NOW (a cheap field snapshot)
     *  and the file cycle rides the trash's own single writer — ordered,
     *  off-main, one fsync at a time. The last entry can be lost to a
     *  process death inside the post window (the bin is a convenience,
     *  never a ledger). */
    @JvmStatic
    fun onClose(c: Context, t: com.bolt.browser.core.Tab?) {
        try {
            if (t == null || !enabled(c) || t.isHome || t.url.isNullOrEmpty()
                    || !t.url.startsWith("http")) return
            postWrite(c, listOf(entryOf(t)))
        } catch (e: Throwable) { }
    }

    /** v1.4.37-beta17 (P5) — THE BATCH DOOR: the close-all sweep handed ONE
     *  tab at a time to [onClose], paying the full read+prune+write cycle
     *  PER closed tab — N IO cycles on the UI thread while the user
     *  watched the sweep. The batch builds every entry once and pays ONE
     *  file cycle for all of them. */
    @JvmStatic
    fun onCloseBatch(c: Context, list: List<com.bolt.browser.core.Tab?>) {
        try {
            if (!enabled(c)) return
            val entries = ArrayList<JSONObject>(list.size)
            for (t in list) {
                if (t == null || t.isHome || t.url.isNullOrEmpty()
                        || !t.url.startsWith("http")) continue
                entries.add(entryOf(t))
            }
            if (entries.isEmpty()) return
            postWrite(c, entries)
        } catch (e: Throwable) { }
    }

    /** the entry snapshot (built on the caller, read on the writer). */
    private fun entryOf(t: com.bolt.browser.core.Tab): JSONObject {
        val o = JSONObject()
        o.put("t", System.currentTimeMillis())
        o.put("url", t.url)
        o.put("title", t.title ?: "")
        o.put("group", t.groupId)
        try { o.put("scroll", t.sleepScrollY) } catch (e: Throwable) { }
        return o
    }

    /** the trash's own single writer (ordered file cycles, never the UI
     *  thread; daemon — the bin is a convenience, not a ledger). */
    private val trashIo: java.util.concurrent.ExecutorService =
            java.util.concurrent.Executors.newSingleThreadExecutor { r ->
                Thread(r, "tabtrash-io").apply { isDaemon = true }
            }

    private fun postWrite(c: Context, entries: List<JSONObject>) {
        trashIo.execute {
            try {
                val arr = read(c)
                for (o in entries) arr.put(o)
                write(c, prune(arr))
            } catch (e: Throwable) { }
        }
    }

    private fun prune(arr: JSONArray): JSONArray {
        val now = System.currentTimeMillis()
        val out = JSONArray()
        for (i in 0 until arr.length()) {
            val o = arr.optJSONObject(i) ?: continue
            if (now - o.optLong("t") < KEEP_MS) out.put(o)
        }
        return out
    }

    private fun read(c: Context): JSONArray = Fx.readJsonArray(file(c))

    /** v1.4.37-beta17 (P5): every WRITE rides [trashIo] — one serialized
     *  writer means the read-modify-write cycles (append / delete / clear)
     *  can never interleave and lose each other's entries. */
    private fun write(c: Context, arr: JSONArray) {
        trashIo.execute {
            try { Fx.writeJsonArray(file(c), arr) } catch (t: Throwable) { }
        }
    }

    /** the live entries (pruned), newest first. */
    @JvmStatic
    fun list(c: Context): JSONArray {
        val arr = prune(read(c))
        // v1.4.37-beta17 (P5): the prune's write-back rides the writer too
        // (aging-out stays, the UI read stays synchronous — it may miss an
        // entry inside the tiny post window, which lands in milliseconds)
        trashIo.execute {
            try { Fx.writeJsonArray(file(c), arr) } catch (t: Throwable) { }
        }
        val out = JSONArray()
        for (i in arr.length() - 1 downTo 0) out.put(arr.optJSONObject(i))
        return out
    }

    /** restore entry [idx] as a fresh tab; returns its URL ("" = miss).
     *  v1.4.37-beta8 (P5) — THE REVERSED-INDEX FIX: [idx] arrives from the
     *  REVERSED list() order (newest first) but read() returns the raw
     *  UNREVERSED array — the old code restored+deleted the OLDEST entry
     *  when the user tapped the NEWEST (and vice versa). The map now
     *  resolves the true raw index; restoreEntry (url + timestamp) is the
     *  prune-proof door the UI uses (a concurrent prune can never shift
     *  what restores). */
    @JvmStatic
    fun restore(c: Context, idx: Int): String {
        return restoreAt(c, idx, null, 0L)
    }

    /** restore by (url, timestamp) — the exact entry the UI row showed. */
    @JvmStatic
    fun restoreEntry(c: Context, url: String, at: Long): String {
        return restoreAt(c, -1, url, at)
    }

    private fun restoreAt(c: Context, idx: Int, url: String?, at: Long): String {
        try {
            val arr = read(c)
            val o: JSONObject? = if (url != null) {
                // walk in the SAME newest-first order list() renders: the
                // FIRST match restores (a duplicate pair restores the
                // newest, matching what the user tapped)
                for (i in arr.length() - 1 downTo 0) {
                    val e = arr.optJSONObject(i) ?: continue
                    if (e.optString("url") == url && e.optLong("t") == at) return restoreObj(c, arr, e)
                }
                return ""
            } else {
                // map the reversed UI index onto the raw array
                if (idx < 0) return ""
                val realIdx = arr.length() - 1 - idx
                if (realIdx < 0 || realIdx >= arr.length()) return ""
                arr.optJSONObject(realIdx)
            }
            if (o == null) return ""
            return restoreObj(c, arr, o)
        } catch (t: Throwable) { return "" }
    }

    private fun restoreObj(c: Context, arr: JSONArray, o: JSONObject): String {
        // v1.4.37-beta17 (P5): the deletion rides the (url, t) pair through
        // the single writer — object identity cannot cross threads, and a
        // pending append must never be lost to this delete
        postDelete(c, o.optString("url"), o.optLong("t"))
        return o.optString("url")
    }

    /** remove ONE entry (the first newest-first (url,t) match) on the writer. */
    private fun postDelete(c: Context, url: String, at: Long) {
        trashIo.execute {
            try {
                val arr = read(c)
                for (i in arr.length() - 1 downTo 0) {
                    val e = arr.optJSONObject(i) ?: continue
                    if (e.optString("url") == url && e.optLong("t") == at) {
                        arr.remove(i)
                        break
                    }
                }
                Fx.writeJsonArray(file(c), arr)
            } catch (t: Throwable) { }
        }
    }

    /** v1.4.37-beta83 (P1) — THE BATCH DELETE DOOR: every (url, t) pair
     *  the selection captured rides ONE read-modify-write cycle through
     *  the single writer (the beta17 write-behind law — N per-row deletes
     *  would pay N full file cycles). Returns how many entries were
     *  actually removed. */
    @JvmStatic
    fun removeEntries(c: Context, pairs: List<Pair<String, Long>>): Int {
        if (pairs.isEmpty()) return 0
        return try {
            val arr = read(c)
            var n = 0
            for (p in pairs) {
                for (i in arr.length() - 1 downTo 0) {
                    val e = arr.optJSONObject(i) ?: continue
                    if (e.optString("url") == p.first && e.optLong("t") == p.second) {
                        arr.remove(i)
                        n++
                        break
                    }
                }
            }
            if (n > 0) write(c, arr)
            n
        } catch (t: Throwable) { 0 }
    }

    /** restore everything (Close-all undo); returns the URL list. */
    @JvmStatic
    fun restoreAll(c: Context): List<String> {
        try {
            val arr = read(c)
            val out = ArrayList<String>()
            for (i in 0 until arr.length()) {
                val u = arr.optJSONObject(i)?.optString("url") ?: continue
                if (u.isNotEmpty()) out.add(u)
            }
            write(c, JSONArray())
            return out
        } catch (t: Throwable) { return emptyList() }
    }

    @JvmStatic
    fun clear(c: Context) = write(c, JSONArray())
}
