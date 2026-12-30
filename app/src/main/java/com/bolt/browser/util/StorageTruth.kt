package com.bolt.browser.util

import android.content.Context
import android.os.SystemClock
import android.system.Os
import java.io.File

/**
 * v1.4.37-beta106 (P1.1) — STORAGE TRUTH.
 *
 * The owner's Android 10 readings (Realme RMX2020): Data 181-185 MB on a
 * long-used install, while beta105's budget line said `storage budget
 * total=167mb over=0` — a measurement blind to >=18 MB, and blind to
 * WHERE the floor lives. Three reasons, all fixed here:
 *
 *  1. UNITS. CacheGuard.du sums File.length() — LOGICAL bytes. Android's
 *     Settings figure counts BLOCKS (installd's tree walk: st_blocks * 512
 *     for every node, directories included). A Chromium profile is
 *     thousands of small files; each rounds up to its allocation units.
 *  2. SCOPE. Android's "Data" EXCLUDES cache/ and code_cache/ (those are
 *     "Cache") and INCLUDES the external files dir. beta105's total did
 *     the opposite on both legs.
 *  3. CATEGORIES. One number cannot name a grower. This walk says which
 *     class holds the bytes — the owner's "what is the 185 MB floor".
 *
 * Laws: never on the UI thread; bounded (the walk stops at [budgetMs] and
 * says so — partial=1); never logs a path, URL, host or file name.
 */
object StorageTruth {
    const val KB = 1024L
    const val MB = 1024L * 1024L

    private val PROFILE_DIR = Regex("Profile [0-9]{1,9}")
    private val VAULT_FILE = Regex("(?i).*(password|vault|passw).*")

    /** one measurement. Every figure in BYTES (block-accurate). */
    class Snap {
        /** Android's "Data": data dir minus cache/ and code_cache/, plus the external files dir */
        var data = 0L
        /** Android's "Cache": cache/ + code_cache/ + the external cache dirs */
        var cache = 0L
        var ext = 0L
        var files = 0
        var dirs = 0
        var ms = 0L
        var partial = 0
        var histTabs = 0
        val cat = LinkedHashMap<String, Long>()
        fun add(k: String, v: Long) { cat[k] = (cat[k] ?: 0L) + v }
        fun total() = data + cache
    }

    /** block-accurate size of ONE node: st_blocks * 512 (the way installd
     *  counts). A stat that fails or carries no block count falls back to
     *  the logical length rounded to 4 KB; an empty file is 0. */
    @JvmStatic fun nodeBytes(f: File): Long {
        try {
            val st = Os.lstat(f.absolutePath)
            if (st.st_blocks > 0) return st.st_blocks * 512L
            if (st.st_size == 0L) return 0L
            return (st.st_size + 4095L) / 4096L * 4096L
        } catch (t: Throwable) {
            val len = if (f.isDirectory) 4096L else f.length()
            return (len + 4095L) / 4096L * 4096L
        }
    }

    private class Walker(val deadline: Long) {
        var partial = false
        var files = 0
        var dirs = 0
        fun du(f: File): Long {
            if (SystemClock.elapsedRealtime() > deadline) { partial = true; return 0L }
            var n = nodeBytes(f)
            if (f.isDirectory) dirs++ else files++
            val kids = f.listFiles() ?: return n
            for (k in kids) n += du(k)
            return n
        }
    }

    private fun isWebViewRoot(n: String) = n == "app_webview" || n.startsWith("app_webview_")

    /** the measurement (off the UI thread; bounded by [budgetMs]). */
    @JvmStatic fun measure(ctx: Context, budgetMs: Long = 300L): Snap {
        val s = Snap()
        val t0 = SystemClock.elapsedRealtime()
        val w = Walker(t0 + budgetMs)
        for (k in CATEGORIES) s.cat[k] = 0L
        try {
            val root = ctx.filesDir.parentFile
            if (root != null) {
                // the data categories FIRST (Android's "Data" classes) —
                // the cache tree (tens of thousands of Chromium cache
                // entries) walks LAST inside the same deadline
                val cacheRoots = ArrayList<File>()
                root.listFiles()?.sortedBy { it.name }?.forEach { top ->
                    val n = top.name
                    when {
                        n == "cache" || n == "code_cache" -> cacheRoots += top
                        else -> measureData(top, n, w, s)
                    }
                }
                for (c in cacheRoots) {
                    val b = w.du(c)
                    s.add("httpCache", b)
                    s.cache += b
                }
                // the data dir's own blocks + its loose files
                s.add("other", loose(top = root, w = w))
            }
            // the external files dir is part of Android's "Data"
            try {
                val exts = ctx.getExternalFilesDirs(null)
                if (exts != null) for (e in exts) {
                    if (e == null || !e.isDirectory) continue
                    val b = w.du(e)
                    val dl = logicalDownloadsIn(e)
                    s.ext += b
                    s.add("downloads", dl)
                    s.add("other", b - dl)
                }
            } catch (t: Throwable) {}
            try {
                val ecs = ctx.getExternalCacheDirs()
                if (ecs != null) for (e in ecs) {
                    if (e == null || !e.isDirectory) continue
                    s.cache += w.du(e)
                }
            } catch (t: Throwable) {}
        } catch (t: Throwable) {}
        s.files = w.files
        s.dirs = w.dirs
        s.partial = if (w.partial) 1 else 0
        // data = every category except httpCache (cache/ and code_cache/)
        for ((k, v) in s.cat) if (k != "httpCache") s.data += v
        s.ms = SystemClock.elapsedRealtime() - t0
        return s
    }

    private fun measureData(top: File, n: String, w: Walker, s: Snap) {
        when {
            isWebViewRoot(n) -> {
                top.listFiles()?.sortedBy { it.name }?.forEach { c ->
                    val cn = c.name
                    val cat = when {
                        PROFILE_DIR.matches(cn) -> "profiles"
                        cn == "Crashpad" -> "crash"
                        else -> "webViewDefault"
                    }
                    s.add(cat, w.du(c))
                }
                s.add("webViewDefault", loose(top, w))   // the root's own blocks + loose files
            }
            n == "files" -> {
                top.listFiles()?.sortedBy { it.name }?.forEach { c ->
                    val cn = c.name
                    val cat = when {
                        cn == "switch_snaps" -> "snaps"
                        cn == "filters" -> "filtersDerived"
                        cn == "databases" || cn == "db" -> "dbs"
                        cn == "offline" -> "offline"
                        cn.equals("Download", true) || cn.equals("Downloads", true) -> "downloads"
                        VAULT_FILE.matches(cn) -> "vault"
                        cn == "tabs.json" || cn == "workspaces.json" -> "other"   // the blob share is split out below
                        else -> "other"
                    }
                    s.add(cat, w.du(c))
                }
                // the history blobs live INSIDE tabs.json / workspaces.json
                // ("hist": a per-tab string, capped) — split their share out
                var blob = 0L
                var tabs = 0
                for (fn in arrayOf("tabs.json", "workspaces.json")) {
                    val f = File(top, fn)
                    if (!f.isFile) continue
                    val pair = histBlobBytes(f)
                    blob += pair.first
                    tabs += pair.second
                }
                if (blob > 0) { s.add("histBlobs", blob); s.add("other", -blob) }
                s.histTabs = tabs
                s.add("other", loose(top, w))
            }
            n == "databases" || n == "db" -> s.add("dbs", w.du(top))
            n == "shared_prefs" -> s.add("prefs", w.du(top))
            n == "no_backup" -> {
                top.listFiles()?.forEach { c ->
                    s.add(if (VAULT_FILE.matches(c.name)) "vault" else "prefs", w.du(c))
                }
            }
            else -> s.add("other", w.du(top))
        }
    }

    /** {blob bytes, tabs carrying one} of a session file (never throws). */
    fun histBlobBytes(f: File): Pair<Long, Int> {
        var bytes = 0L
        var tabs = 0
        try {
            val txt = Fx.readText(f) ?: return Pair(0L, 0)
            val arr = org.json.JSONArray(txt)
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                val inner = o.optJSONArray("tabs")
                if (inner != null) {
                    for (k in 0 until inner.length()) {
                        val t = inner.optJSONObject(k) ?: continue
                        val h = t.optString("hist", "")
                        if (h.isNotEmpty()) { bytes += h.length.toLong(); tabs++ }
                    }
                } else {
                    val h = o.optString("hist", "")
                    if (h.isNotEmpty()) { bytes += h.length.toLong(); tabs++ }
                }
            }
        } catch (t: Throwable) {}
        return Pair(bytes, tabs)
    }

    /** a directory's own blocks + its loose files (its sub-dirs are
     *  walked by the caller, each into its own category). */
    private fun loose(top: File, w: Walker): Long {
        var n = 0L
        try {
            n = nodeBytes(top)
            if (top.isDirectory) w.dirs++
            top.listFiles()?.forEach { c -> if (c.isFile) { n += w.du(c) } }
        } catch (t: Throwable) {}
        return n
    }

    /** the external files dir's Download(s) share (block-accurate). */
    private fun logicalDownloadsIn(ext: File): Long {
        var n = 0L
        try {
            ext.listFiles()?.forEach { c ->
                if (c.name.equals("Download", true) || c.name.equals("Downloads", true))
                    n += Walker(Long.MAX_VALUE).du(c)
            }
        } catch (t: Throwable) {}
        return n
    }

    @JvmField val CATEGORIES = arrayOf("webViewDefault", "profiles", "httpCache", "snaps", "histBlobs",
            "filtersDerived", "dbs", "prefs", "vault", "downloads", "crash", "offline", "other")

    fun kb(b: Long) = b / KB

    /** the diag line (privacy-safe: sizes, counts, timings only). */
    @JvmStatic fun line(phase: String, s: Snap): String {
        val sb = StringBuilder("storage breakdown phase=")
        sb.append(phase)
                .append(" data=").append(kb(s.data)).append("kb")
                .append(" cache=").append(kb(s.cache)).append("kb")
                .append(" total=").append(kb(s.total())).append("kb")
                .append(" ext=").append(kb(s.ext)).append("kb")
        for (k in CATEGORIES) sb.append(' ').append(k).append('=').append(kb(s.cat[k] ?: 0L)).append("kb")
        sb.append(" histTabs=").append(s.histTabs)
                .append(" files=").append(s.files)
                .append(" dirs=").append(s.dirs)
                .append(" ms=").append(s.ms)
                .append(" partial=").append(s.partial)
        return sb.toString()
    }

    // ------------------------------------------------------------ triggers

    /** the last measurement (the settings sheet reads it). */
    @Volatile private var last: Snap? = null
    @JvmStatic fun lastSnap(): Snap? = last

    private var lastAt = 0L

    /** measure + log, off the UI thread. [delayMs] parks the walk behind
     *  the event that asked for it (a close: the reclaim job is still
     *  deleting); a "close" phase is rate-limited to one per 2 s. */
    @JvmStatic
    fun breakdown(ctx: Context, phase: String, delayMs: Long = 0L) {
        try {
            val app = ctx.applicationContext ?: ctx
            val run = Runnable {
                try {
                    val now = SystemClock.elapsedRealtime()
                    if (phase == "close" && now - lastAt < 2000L) return@Runnable
                    lastAt = now
                    val snap = measure(app, 300L)
                    last = snap
                    Diag.log(app, line(phase, snap))
                } catch (t: Throwable) {}
            }
            val th = Thread({
                if (delayMs > 0) try { Thread.sleep(delayMs) } catch (i: InterruptedException) {}
                run.run()
            }, "bolt-storage-truth")
            th.isDaemon = true
            th.start()
        } catch (t: Throwable) {}
    }

    /** the human-readable breakdown for the settings sheet. */
    @JvmStatic fun report(ctx: Context): String {
        val s = measure(ctx, 1500L)
        last = s
        val mb = { b: Long -> String.format(java.util.Locale.US, "%.1f MB", b / 1024.0 / 1024.0) }
        return StringBuilder()
                .append("Android Data  ").append(mb(s.data)).append('\n')
                .append("Android Cache  ").append(mb(s.cache)).append('\n')
                .append("\nWhere the data lives\n")
                .append("WebView (main profile)  ").append(mb(s.cat["webViewDefault"] ?: 0L)).append('\n')
                .append("Containers (Profile dirs)  ").append(mb(s.cat["profiles"] ?: 0L)).append('\n')
                .append("Snapshots  ").append(mb(s.cat["snaps"] ?: 0L)).append('\n')
                .append("History (tab blobs)  ").append(mb(s.cat["histBlobs"] ?: 0L)).append('\n')
                .append("Filter lists  ").append(mb(s.cat["filtersDerived"] ?: 0L)).append('\n')
                .append("Databases  ").append(mb(s.cat["dbs"] ?: 0L)).append('\n')
                .append("Settings  ").append(mb(s.cat["prefs"] ?: 0L)).append('\n')
                .append("Password vault  ").append(mb(s.cat["vault"] ?: 0L)).append('\n')
                .append("Downloads  ").append(mb(s.cat["downloads"] ?: 0L)).append('\n')
                .append("Offline pages  ").append(mb(s.cat["offline"] ?: 0L)).append('\n')
                .append("Crash reports  ").append(mb(s.cat["crash"] ?: 0L)).append('\n')
                .append("Other  ").append(mb(s.cat["other"] ?: 0L)).append('\n')
                .append("HTTP cache (Android Cache)  ").append(mb(s.cat["httpCache"] ?: 0L)).append('\n')
                .toString()
    }
}
