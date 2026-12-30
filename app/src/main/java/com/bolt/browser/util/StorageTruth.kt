package com.bolt.browser.util

import android.content.Context
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.Locale

/**
 * v1.4.37-beta106 (P1) — THE STORAGE TRUTH.
 *
 * The beta105 owner log showed "storage budget total=167mb over=0" beside
 * Android Settings "Data 185 MB": a budget blind to >=18 MB answers the
 * wrong question. This object walks the app data dir once and names every
 * class the brief lists:
 *   webViewDefaultMB, webViewProfilesMB, httpCacheMB, snapsMB, histBlobsMB,
 *   filtersDerivedMB, dbsMB, prefsMB, vaultMB, downloadsMB, otherMB, totalMB.
 * The walk excludes the top-level cache/code_cache dirs from totalMB (Android
 * Settings reports those in "Cache", not "Data"); app_webview cache subtrees
 * stay in totalMB because Settings counts them under Data.
 *
 * It also owns the one-time upgrade deep reclaim, the cache-class caps and
 * the honest before/after measurements. Everything here is blocking file IO:
 * call only from a worker thread (onAppStart/logAsync do that for callers).
 */
object StorageTruth {

    /** brief P1.5 caps */
    const val HTTP_CACHE_CAP = 32L * 1024 * 1024
    const val SNAPS_MAX_FILES = 20
    const val SNAPS_MAX_BYTES = 8L * 1024 * 1024
    const val HIST_CAP_PER_TAB = 64L * 1024
    const val HIST_CAP_TOTAL = 4L * 1024 * 1024
    const val FILTER_DERIVED_CAP = 16L * 1024 * 1024

    /** brief P1.2 default thresholds (stored overrides ride Prefs) */
    const val EVICT_TO_DEFAULT = 64L * 1024 * 1024
    const val WARN_AT_DEFAULT = 96L * 1024 * 1024

    private const val WALK_BUDGET_MS = 280L
    private const val MARKER = ".storage_deep_253"

    private val CACHE_NAMES = arrayOf(
            "Cache", "Code Cache", "GPUCache", "Media Cache",
            "GrShaderCache", "ShaderCache", "blob_storage", "Crashpad",
            "Optimization Guide")
    private val SW_COUNTED = arrayOf("CacheStorage", "ScriptCache")

    data class Breakdown(
            val webViewDefault: Long,
            val webViewProfiles: Long,
            val httpCache: Long,
            val snaps: Long,
            val histBlobs: Long,
            val filtersDerived: Long,
            val dbs: Long,
            val prefs: Long,
            val vault: Long,
            val downloads: Long,
            val other: Long,
            val totalBytes: Long,
            val cacheClassBytes: Long,
            val bounded: Boolean) {

        fun fields(): String = listOf(
                "webViewDefaultMB=" + mb(webViewDefault),
                "webViewProfilesMB=" + mb(webViewProfiles),
                "httpCacheMB=" + mb(httpCache),
                "snapsMB=" + mb(snaps),
                "histBlobsMB=" + mb(histBlobs),
                "filtersDerivedMB=" + mb(filtersDerived),
                "dbsMB=" + mb(dbs),
                "prefsMB=" + mb(prefs),
                "vaultMB=" + mb(vault),
                "downloadsMB=" + mb(downloads),
                "otherMB=" + mb(other),
                "totalMB=" + mb(totalBytes),
                "cacheClassMB=" + mb(cacheClassBytes),
                "bounded=" + (if (bounded) 1 else 0)
        ).joinToString(" ")

        @JvmOverloads
        fun line(tag: String, extra: String = ""): String =
                "storage breakdown tag=" + tag + " " + fields() + extra

        fun totalMB(): String = mb(totalBytes)
    }

    fun mb(b: Long): String = String.format(Locale.US, "%.2f", b / 1048576.0)

    /** true after the one-time beta106 deep reclaim ran once. */
    @JvmStatic
    fun deepReclaimDone(ctx: Context): Boolean {
        return try { File(ctx.filesDir, MARKER).isFile } catch (_: Throwable) { false }
    }

    /** Walk the data dir. Bounded to <=280 ms; stops early and flags bounded=1. */
    @JvmStatic
    fun measure(ctx: Context): Breakdown {
        val app = ctx.applicationContext ?: ctx
        val deadline = SystemClock.uptimeMillis() + WALK_BUDGET_MS
        var bounded = false
        var webDef = 0L
        var webProf = 0L
        var http = 0L
        var snaps = 0L
        var hist = 0L
        var filters = 0L
        var dbs = 0L
        var prefs = 0L
        var vault = 0L
        var downloads = 0L
        var other = 0L
        var topCache = 0L

        fun expired(): Boolean {
            if (SystemClock.uptimeMillis() > deadline) { bounded = true; return true }
            return false
        }

        fun isWebRoot(n: String) = n == "app_webview" || n.startsWith("app_webview_")

        fun cacheSegments(rel: String): Boolean {
            val parts = rel.split(File.separatorChar)
            for (p in parts) if (p in CACHE_NAMES) return true
            for (i in 0 until parts.size - 1) {
                if (parts[i] == "Service Worker" && parts[i + 1] in SW_COUNTED) return true
            }
            return false
        }

        fun walkWeb(base: File, dir: File, rel: String) {
            if (expired()) return
            val kids = try { dir.listFiles() } catch (_: Throwable) { null } ?: return
            for (f in kids) {
                val r = if (rel.isEmpty()) f.name else rel + File.separator + f.name
                if (f.isDirectory) {
                    walkWeb(base, f, r)
                } else {
                    val len = try { f.length() } catch (_: Throwable) { 0L }
                    if (cacheSegments(r)) http += len
                    else if (rel.startsWith("Profile ")) webProf += len
                    else if (rel.startsWith("Default") || rel.isEmpty()) webDef += len
                    else if (r.contains(File.separator + "Profile ")) webProf += len
                    else webDef += len
                }
            }
        }

        fun walkFiles(f: File, top: String, rel: String) {
            if (expired()) return
            if (f.isDirectory) {
                val kids = try { f.listFiles() } catch (_: Throwable) { null } ?: return
                for (k in kids) walkFiles(k, top, if (rel.isEmpty()) k.name else rel + File.separator + k.name)
                return
            }
            val len = try { f.length() } catch (_: Throwable) { 0L }
            val first = if (rel.indexOf(File.separatorChar) >= 0) rel.substring(0, rel.indexOf(File.separatorChar)) else rel
            when {
                top == "files" && first == "switch_snaps" -> snaps += len
                top == "files" && first == "filters" -> filters += len
                top == "files" && (first == "passwords.dat" || first == "passwords.index.json") -> vault += len
                top == "files" && (first == "dlparts" || first == "Download") -> downloads += len
                top == "files" && (first == "tabs.json" || first == "workspaces.json"
                        || first == "prefs.json" || first == "sites.json"
                        || first == "bookmarks.json" || first == "history.json"
                        || first == "tabtrash.json" || first == "downloads.json"
                        || first == "tabs_active.json") -> prefs += len
                top == "files" -> other += len
                else -> other += len
            }
        }

        try {
            val dataDir = File(app.applicationInfo.dataDir)
            val kids = try { dataDir.listFiles() } catch (_: Throwable) { null } ?: emptyArray()
            for (c in kids) {
                if (expired()) break
                val n = c.name
                if (n == "cache" || n == "code_cache") {
                    topCache += duBounded(c, ::expired)
                    continue
                }
                when {
                    c.isDirectory && isWebRoot(n) -> walkWeb(c, c, "")
                    c.isDirectory && n == "databases" -> dbs += duBounded(c, ::expired)
                    c.isDirectory && (n == "shared_prefs" || n == "no_backup") -> prefs += duBounded(c, ::expired)
                    c.isDirectory && n == "files" -> walkFiles(c, "files", "")
                    c.isDirectory -> other += duBounded(c, ::expired)
                    else -> prefs += try { c.length() } catch (_: Throwable) { 0L }
                }
            }
            // hist blobs are strings inside tabs.json/workspaces.json:
            // name their share separately and subtract it from prefsMB.
            val tabsF = File(app.filesDir, "tabs.json")
            val wsF = File(app.filesDir, "workspaces.json")
            hist = estimateHistBytes(tabsF, ::expired) + estimateHistBytes(wsF, ::expired)
            if (hist > prefs) hist = prefs
            prefs -= hist
        } catch (_: Throwable) {}

        val total = webDef + webProf + http + snaps + hist + filters + dbs + prefs + vault + downloads + other
        val cacheClass = http + snaps + filters + topCache
        return Breakdown(webDef, webProf, http, snaps, hist, filters, dbs, prefs,
                vault, downloads, other, total, cacheClass, bounded)
    }

    private fun duBounded(f: File, expired: () -> Boolean): Long {
        if (expired()) return 0L
        return try {
            if (f.isFile) f.length()
            else {
                var t = 0L
                val ks = f.listFiles()
                if (ks != null) for (k in ks) t += duBounded(k, expired)
                t
            }
        } catch (_: Throwable) { 0L }
    }

    private fun estimateHistBytes(f: File, expired: () -> Boolean): Long {
        if (!f.isFile || expired()) return 0L
        return try {
            val txt = readText(f, 16L * 1024 * 1024)
            val needle = "\"hist\""
            var idx = 0
            var sum = 0L
            while (true) {
                if (expired()) break
                val at = txt.indexOf(needle, idx)
                if (at < 0) break
                var i = at + needle.length
                while (i < txt.length && (txt[i] == ' ' || txt[i] == ':')) i++
                if (i < txt.length && txt[i] == '"') {
                    i++
                    var n = 0L
                    while (i < txt.length && txt[i] != '"') {
                        if (txt[i] == '\\' && i + 1 < txt.length) i++
                        n++; i++
                    }
                    sum += n
                }
                idx = i + 1
            }
            sum
        } catch (_: Throwable) { 0L }
    }

    private fun readText(f: File, max: Long): String {
        return try {
            if (!f.isFile || f.length() <= 0) return ""
            val n = Math.min(f.length(), max).toInt()
            val raw = ByteArray(n)
            var off = 0
            val inp = java.io.FileInputStream(f)
            try {
                while (off < n) {
                    val r = inp.read(raw, off, n - off)
                    if (r < 0) break
                    off += r
                }
            } finally { try { inp.close() } catch (_: Throwable) {} }
            String(raw, 0, off, Charsets.UTF_8)
        } catch (_: Throwable) { "" }
    }

    private fun countTree(f: File): Long {
        return try {
            if (!f.exists()) 0L
            else if (f.isFile) f.length()
            else {
                var t = 0L
                val ks = f.listFiles()
                if (ks != null) for (k in ks) t += countTree(k)
                t
            }
        } catch (_: Throwable) { 0L }
    }

    private fun rmContents(dir: File, deleted: LongArray): Long {
        var freed = 0L
        val kids = try { dir.listFiles() } catch (_: Throwable) { null } ?: return 0L
        for (k in kids) freed += rmTree(k, deleted)
        return freed
    }

    private fun rmTree(f: File, deleted: LongArray): Long {
        var freed = 0L
        try {
            if (f.isDirectory) {
                val kids = f.listFiles()
                if (kids != null) for (k in kids) freed += rmTree(k, deleted)
            }
            val len = if (f.isFile) f.length() else 0L
            if (f.delete()) { freed += len; deleted[0]++ }
        } catch (_: Throwable) {}
        return freed
    }

    /** all files under a directory (recursive), used by the oldest-first trims. */
    private fun filesUnder(dir: File, out: MutableList<File>, depth: Int = 0) {
        if (depth > 8) return
        val kids = try { dir.listFiles() } catch (_: Throwable) { null } ?: return
        for (f in kids) {
            if (f.isDirectory) filesUnder(f, out, depth + 1) else out.add(f)
        }
    }

    /** Delete files oldest-first until count <= keepFiles and bytes <= keepBytes.
     *  Returns the real bytes removed and fills deleted[0] with file count. */
    fun trimOldestFiles(dir: File, keepFiles: Int, keepBytes: Long, deleted: LongArray): Long {
        val fs = ArrayList<File>()
        filesUnder(dir, fs)
        if (fs.isEmpty()) return 0L
        fs.sortWith(Comparator { a, b -> java.lang.Long.compare(a.lastModified(), b.lastModified()) })
        var total = fs.sumOf { try { it.length() } catch (_: Throwable) { 0L } }
        var count = fs.size
        var freed = 0L
        var i = 0
        while (i < fs.size && (count > keepFiles || total > keepBytes)) {
            val f = fs[i]
            val len = try { f.length() } catch (_: Throwable) { 0L }
            try {
                if (f.delete()) { total -= len; count--; freed += len; deleted[0]++ }
            } catch (_: Throwable) {}
            i++
        }
        return freed
    }

    @JvmStatic
    fun trimDirOldest(dir: File, keepBytes: Long, deleted: LongArray = LongArray(1)): Long =
            trimOldestFiles(dir, Int.MAX_VALUE, keepBytes, deleted)

    /** Delete all allowlisted cache subtrees under every app_webview root. */
    private fun clearProfileCaches(app: Context, deleted: LongArray): Long {
        var freed = 0L
        try {
            val dataDir = File(app.applicationInfo.dataDir)
            val roots = dataDir.listFiles() ?: return 0L
            for (root in roots) {
                if (!root.isDirectory) continue
                val rn = root.name
                if (rn != "app_webview" && !rn.startsWith("app_webview_")) continue
                val profiles = ArrayList<File>()
                val d = File(root, "Default")
                if (d.isDirectory) profiles.add(d)
                val pk = root.listFiles()
                if (pk != null) for (k in pk) {
                    if (k.isDirectory && k.name.startsWith("Profile ")) profiles.add(k)
                }
                profiles.add(root)
                for (p in profiles) {
                    for (name in CACHE_NAMES) {
                        val c = File(p, name)
                        if (c.isDirectory) freed += rmContents(c, deleted)
                    }
                    freed += rmContents(File(File(p, "Service Worker"), "CacheStorage"), deleted)
                    freed += rmContents(File(File(p, "Service Worker"), "ScriptCache"), deleted)
                }
            }
        } catch (_: Throwable) {}
        return freed
    }

    private fun trimHistFile(f: File, used: LongArray, deleted: LongArray): Long {
        if (!f.isFile) return 0L
        val oldLen = try { f.length() } catch (_: Throwable) { 0L }
        if (oldLen <= 0) return 0L
        var changed = false
        try {
            val arr = Fx.readJsonArray(f)
            fun trimTab(o: JSONObject) {
                val h = o.optString("hist", "")
                if (h.isEmpty()) return
                val n = h.length.toLong()
                if (n > HIST_CAP_PER_TAB || used[0] + n > HIST_CAP_TOTAL) {
                    o.remove("hist")
                    changed = true
                    deleted[0]++
                } else {
                    used[0] += n
                }
            }
            // tabs.json: [tab,...] — workspaces.json: [{tabs:[tab,...]},...]
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                if (f.name.startsWith("workspaces")) {
                    val tabs = o.optJSONArray("tabs") ?: continue
                    for (j in 0 until tabs.length()) {
                        val t = tabs.optJSONObject(j) ?: continue
                        trimTab(t)
                    }
                } else {
                    trimTab(o)
                }
            }
            if (changed) {
                Fx.writeJsonArray(f, arr)
            }
        } catch (_: Throwable) {}
        val newLen = try { f.length() } catch (_: Throwable) { oldLen }
        return if (newLen < oldLen) oldLen - newLen else 0L
    }

    private fun trimFilterDerived(app: Context, keepBytes: Long, deleted: LongArray): Long {
        val dir = File(app.filesDir, "filters")
        if (!dir.isDirectory) return 0L
        val fs = ArrayList<File>()
        val kids = try { dir.listFiles() } catch (_: Throwable) { null } ?: return 0L
        for (f in kids) {
            if (f.isFile && (f.name.startsWith("builtin_") || f.name.endsWith(".pc")
                            || f.name.endsWith(".precompile"))) fs.add(f)
        }
        if (fs.isEmpty()) return 0L
        fs.sortWith(Comparator { a, b -> java.lang.Long.compare(a.lastModified(), b.lastModified()) })
        var total = fs.sumOf { try { it.length() } catch (_: Throwable) { 0L } }
        var freed = 0L
        var i = 0
        while (i < fs.size && total > keepBytes) {
            val f = fs[i]
            val len = try { f.length() } catch (_: Throwable) { 0L }
            try {
                if (f.delete()) { total -= len; freed += len; deleted[0]++ }
            } catch (_: Throwable) {}
            i++
        }
        return freed
    }

    /** Clear the re-downloadable derived filter files at SHUTDOWN. */
    @JvmStatic
    fun clearDerivedOnShutdown(ctx: Context): Long {
        val app = ctx.applicationContext ?: ctx
        val deleted = LongArray(1)
        val freed = trimFilterDerived(app, 0L, deleted)
        try {
            Diag.log(app, "storage derivedCleared freedMB=" + mb(freed) + " items=" + deleted[0])
        } catch (_: Throwable) {}
        return freed
    }

    /**
     * P1.4 — ONE-TIME DEEP RECLAIM on upgrade. Evicts cache-class, over-cap
     * derived data and orphan/legacy container profiles. Never touches the
     * password vault, bookmarks, history db, live profile cookies/logins,
     * user downloads, or the tab/workspace records (only over-cap `hist`
     * keys inside them are removed; every other key stays byte-identical).
     * Returns long[]{freedBytes, items}.
     */
    @JvmStatic
    @JvmOverloads
    fun deepReclaim(ctx: Context, force: Boolean = false): LongArray {
        val app = ctx.applicationContext ?: ctx
        val out = LongArray(2)
        if (!force && deepReclaimDone(app)) return out
        val deleted = LongArray(1)
        val before = measure(app)
        try {
            Diag.log(app, before.line("deep-before"))
        } catch (_: Throwable) {}
        var expected = 0L
        try {
            // 1) orphan/legacy container profiles (never referenced live/workspace)
            try {
                val r = com.bolt.browser.core.Tab.deepReclaimContainerProfiles(app)
                expected += r[0]
                deleted[0] += r[1]
            } catch (_: Throwable) {}
            // 2) all allowlisted WebView cache subtrees (cache-class by definition)
            expected += clearProfileCaches(app, deleted)
            // 3) snapshots on disk <= 20 files and <= 8 MB
            val snapDir = File(app.filesDir, "switch_snaps")
            if (snapDir.isDirectory) expected += trimOldestFiles(snapDir, SNAPS_MAX_FILES, SNAPS_MAX_BYTES, deleted)
            // 4) hist blobs <= 64 KB/tab and <= 4 MB total
            val used = LongArray(1)
            expected += trimHistFile(File(app.filesDir, "tabs.json"), used, deleted)
            expected += trimHistFile(File(app.filesDir, "workspaces.json"), used, deleted)
            // 5) derived filter precompile/download files <= 16 MB
            expected += trimFilterDerived(app, FILTER_DERIVED_CAP, deleted)
            // 6) the app cache dir is cache-class too
            run {
                val cd = app.cacheDir
                if (cd != null && cd.isDirectory) expected += rmContents(cd, deleted)
            }
        } catch (_: Throwable) {}
        val after = measure(app)
        val measured = Math.max(0L, before.totalBytes - after.totalBytes)
        // honest number: measured before/after (never an estimate)
        out[0] = measured
        out[1] = deleted[0]
        try {
            Diag.log(app, "storage deepReclaim freedMB=" + mb(measured)
                    + " items=" + out[1] + " beforeMB=" + before.totalMB()
                    + " afterMB=" + after.totalMB()
                    + " expectedBytes=" + expected)
            Diag.log(app, after.line("deep-after"))
            File(app.filesDir, MARKER).writeText("253")
        } catch (_: Throwable) {}
        return out
    }

    /** P1.2 — evict cache-class files oldest-first until the cache-class total
     *  is <= targetBytes. Covers WebView cache subtrees, switch snaps, derived
     *  filter files and the app cache dir. Returns the real bytes removed. */
    @JvmStatic
    fun evictCacheClassTo(ctx: Context, targetBytes: Long): Long {
        val app = ctx.applicationContext ?: ctx
        val files = ArrayList<File>()
        try {
            val dataDir = File(app.applicationInfo.dataDir)
            val roots = dataDir.listFiles() ?: emptyArray()
            for (root in roots) {
                if (!root.isDirectory) continue
                val rn = root.name
                if (rn == "cache" || rn == "code_cache") {
                    filesUnder(root, files)
                    continue
                }
                if (rn != "app_webview" && !rn.startsWith("app_webview_")) continue
                val profiles = ArrayList<File>()
                val d = File(root, "Default")
                if (d.isDirectory) profiles.add(d)
                val pk = root.listFiles()
                if (pk != null) for (k in pk) {
                    if (k.isDirectory && k.name.startsWith("Profile ")) profiles.add(k)
                }
                profiles.add(root)
                for (p in profiles) {
                    for (name in CACHE_NAMES) {
                        val c = File(p, name)
                        if (c.isDirectory) filesUnder(c, files)
                    }
                    val sw = File(p, "Service Worker")
                    for (name in SW_COUNTED) {
                        val c = File(sw, name)
                        if (c.isDirectory) filesUnder(c, files)
                    }
                }
            }
            val snapDir = File(app.filesDir, "switch_snaps")
            if (snapDir.isDirectory) filesUnder(snapDir, files)
            val fdir = File(app.filesDir, "filters")
            val fk = try { fdir.listFiles() } catch (_: Throwable) { null }
            if (fk != null) for (f in fk) {
                if (f.isFile && (f.name.startsWith("builtin_") || f.name.endsWith(".pc")
                                || f.name.endsWith(".precompile"))) files.add(f)
            }
            val cd = app.cacheDir
            if (cd != null && cd.isDirectory) filesUnder(cd, files)
        } catch (_: Throwable) {}
        if (files.isEmpty()) return 0L
        files.sortWith(Comparator { a, b -> java.lang.Long.compare(a.lastModified(), b.lastModified()) })
        var total = files.sumOf { try { it.length() } catch (_: Throwable) { 0L } }
        var freed = 0L
        var i = 0
        while (i < files.size && total > targetBytes) {
            val f = files[i]
            val len = try { f.length() } catch (_: Throwable) { 0L }
            try {
                if (f.delete()) { total -= len; freed += len }
            } catch (_: Throwable) {}
            i++
        }
        return freed
    }

    /** Startup door: one-time deep reclaim if needed, then the startup breakdown. */
    @JvmStatic
    fun onAppStart(ctx: Context) {
        val app = ctx.applicationContext ?: ctx
        Thread({
            try {
                if (!deepReclaimDone(app)) deepReclaim(app, false)
                val b = measure(app)
                Diag.log(app, b.line("startup"))
            } catch (_: Throwable) {}
        }, "bolt-storage-truth").apply { isDaemon = true }.start()
    }

    @JvmStatic
    fun logNow(ctx: Context, tag: String) {
        val app = ctx.applicationContext ?: ctx
        try {
            val b = measure(app)
            Diag.log(app, b.line(tag))
        } catch (_: Throwable) {}
    }

    @JvmStatic
    fun logAsync(ctx: Context, tag: String) {
        val app = ctx.applicationContext ?: ctx
        Thread({
            try { Diag.log(app, measure(app).line(tag)) } catch (_: Throwable) {}
        }, "bolt-storage-log").apply { isDaemon = true }.start()
    }
}
