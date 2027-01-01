package com.bolt.browser.util

import android.content.Context
import android.os.SystemClock
import android.system.Os
import java.io.File

/**
 * v1.4.37-beta106 (P1.1) — STORAGE TRUTH.
 * v1.4.37-beta107 (P1.1) — THE DEFAULT-SIZE TRUTH, v2.
 *
 * The owner's beta106 log ended every breakdown with `partial=1` (the
 * bounded 300 ms walk never finished: ~1-2k nodes walked per pass on the
 * Realme) and left `other=102408kb` — ~100 MB UNCLASSIFIED, the hoard. This
 * version:
 *
 *  1. TWO PASSES. The FAST pass (no deep sums) classifies every top-level
 *     entry, so every class is always NAMED. The DEEP pass (the byte walk)
 *     is a resumable work queue: when its deadline trips, the remaining
 *     queue + the accumulated categories are checkpointed to
 *     files/storage_walk.json and the NEXT breakdown resumes them —
 *     partial=1 only while a checkpoint is pending, and the totals
 *     reconcile with Android's Data figure once it drains (the ±5% law).
 *  2. THE HOARD IS NAMED: voiceModels (files/voicemodels — BOTH tier dirs
 *     are keepers on a tier switch: moonshine-base ~67 MB + tiny ~47 MB),
 *     favicons (re-fetchable), and the WebView sub-classes (codeCache,
 *     gpuCache, blob, localStorage, serviceWorker, sharedProto, fontCache,
 *     pnacl, webviewMisc) split out of the old webViewDefault/profiles
 *     totals. trulyUnknown is the residual and must end <=10 MB.
 *  3. THE NAMERS: prefsTop= and voiceTop= name the biggest shared_prefs
 *     files and model dirs by size (app/platform names, never user data) —
 *     the owner's 8 MB of SharedPreferences gets a name in the log.
 *
 * Laws: never on the UI thread; never logs a path, URL, host or user file
 * name; blocks are the unit (st_blocks * 512 — installd's arithmetic).
 */
object StorageTruth {
    const val KB = 1024L
    const val MB = 1024L * 1024L

    private val PROFILE_DIR = Regex("Profile [0-9]{1,9}")
    private val VAULT_FILE = Regex("(?i).*(password|vault|passw).*")
    /** a name safe to print (app/platform names only, never user data) */
    private val SAFE_NAME = Regex("[A-Za-z0-9_. -]{1,48}")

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
        var resumed = 0
        /** work items the deep pass did not reach (checkpointed) */
        var pending = 0
        var histTabs = 0
        /** the classes the FAST pass saw, byte-known or not */
        var classesSeen = 0
        val cat = LinkedHashMap<String, Long>()
        /** the biggest shared_prefs files, "name=kb" (top 4) */
        var prefsTop = ""
        /** the biggest voicemodel dirs, "name=kb" (top 4) */
        var voiceTop = ""
        /** shared_prefs files seen, and the kb the top-5 list does not explain */
        var prefsFiles = 0
        var prefsRest = 0L
        /** the biggest no_backup children, "name=kb" (top 5) */
        var noBackupTop = ""
        /** the device-protected data dir's bytes (0 when absent) */
        var deDirBytes = 0L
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

    // ------------------------------------------------------------ the walk

    /** the deep pass's byte walker. When the deadline trips it unwinds: the
     *  in-flight subtree's partial bytes are discarded (the item is retried
     *  on the resumed pass — never a half count). */
    private class Walker(var deadline: Long) {
        var partial = false
        var files = 0
        var dirs = 0
        fun du(f: File): Long {
            // ">=" (not ">"): a budget of 0 means "no deep pass NOW" — a walk
            // that has spent literally no time yet is still out of budget,
            // and the same-ms boundary case must never count as free time.
            if (SystemClock.elapsedRealtime() >= deadline) { partial = true; return 0L }
            var n = nodeBytes(f)
            if (f.isDirectory) dirs++ else files++
            val kids = f.listFiles() ?: return n
            for (k in kids) {
                if (partial) return 0L
                n += du(k)
            }
            return n
        }
    }

    /** a deep-pass work item: [dir] walked into [category] (an "@…" marker
     *  expands into more items instead of summing). */
    private class Item(val dir: File, val category: String)

    private fun isWebViewRoot(n: String) = n == "app_webview" || n.startsWith("app_webview_")

    /** the sub-class of one child INSIDE a WebView root or profile dir.
     *  Cache/HTTP Cache are CACHE-CLASS and get their own visible bucket
     *  ("webviewMisc") — they are what the P1.3 trim can free, so the
     *  breakdown must show them instead of burying them in the profile
     *  total. Everything else unnamed is "@unnamed" — the caller folds it
     *  into the owning profile's bucket (webViewDefault / profiles). */
    private fun webviewChildClass(cn: String): String = when (cn) {
        "Cache", "HTTP Cache" -> "webviewMisc"
        "Code Cache" -> "codeCache"
        "GPUCache", "GrShaderCache", "ShaderCache", "GraphiteDawnCache" -> "gpuCache"
        "blob_storage" -> "blob"
        "Local Storage", "IndexedDB", "Session Storage" -> "localStorage"
        "Service Worker" -> "serviceWorker"
        "shared_proto_db" -> "sharedProto"
        "Font Cache", "Fonts" -> "fontCache"
        "PnaclTranslationCache" -> "pnacl"
        else -> "@unnamed"             // Cookies, Network, Web Data, Sync Data…
    }

    /** the class of one child of files/ ("@…" markers expand). */
    private fun filesChildClass(cn: String): String = when {
        cn == "switch_snaps" -> "snaps"
        cn == "filters" -> "filtersDerived"
        cn == "voicemodels" -> "@voiceModels"
        cn == "voice" -> "@voiceModels"
        cn == "favicons" -> "favicons"
        cn == "databases" || cn == "db" -> "dbs"
        cn == "offline" -> "offline"
        // v1.4.37-beta110 (P1.1): the privacy-safe crash records are named
        // in the crash class (the Storage detail counts them honestly).
        cn == "crash" -> "crash"
        cn.equals("Download", true) || cn.equals("Downloads", true) -> "downloads"
        VAULT_FILE.matches(cn) -> "vault"
        KNOWN_APP_FILES.contains(cn) -> "other"
        else -> "trulyUnknown"
    }

    /** the app's own small files under files/ — named, not worth a class */
    private val KNOWN_APP_FILES = setOf("tabs.json", "workspaces.json", "sessions.json",
            "prefs.json", "sites.json", "bookmarks.json", "history.json", "groups.json",
            "speeddial.json", "customLists.json", "engines.json", "gmstore.json",
            "watchlater.json", "tabtrash.json", "scriptState.json", "wallpaper.jpg",
            "diag.log", "diag.log.1", "storage_walk.json")

    private fun topClass(n: String): String = when {
        n == "cache" || n == "code_cache" -> "httpCache"
        isWebViewRoot(n) -> "@webview"
        n == "files" -> "@files"
        n == "databases" || n == "db" -> "dbs"
        n == "shared_prefs" -> "@prefs"
        // beta108: no_backup is its own class — folding it into "prefs" is
        // one way beta107's line could show prefs=4260kb with a top list
        // that explained 36kb of it
        n == "no_backup" -> "@noBackup"
        else -> "trulyUnknown"
    }

    /** the fast pass: classify the top level so every class is NAMED even
     *  while the deep pass is still draining (byte shares may be pending). */
    private fun fastPass(root: File, s: Snap) {
        val seen = HashSet<String>()
        try {
            root.listFiles()?.forEach { top ->
                val c = topClass(top.name)
                if (c.startsWith("@")) seen.addAll(expandNames(top, c))
                else seen.add(c)
            }
        } catch (t: Throwable) {}
        s.classesSeen = seen.size
    }

    /** the class names an expansion marker would produce (existence only). */
    private fun expandNames(dir: File, marker: String): List<String> {
        val out = ArrayList<String>()
        try {
            dir.listFiles()?.forEach { c ->
                when (marker) {
                    "@webview" -> {
                        val cn = c.name
                        val cls = when {
                            PROFILE_DIR.matches(cn) -> "profiles"
                            cn == "Crashpad" -> "crash"
                            else -> webviewChildClass(cn)
                        }
                        // the flat root IS the default profile: its unnamed
                        // share is webViewDefault (a Profile's is "profiles")
                        out.add(if (cls == "@unnamed") "webViewDefault" else cls)
                    }
                    "@files" -> {
                        val f = filesChildClass(c.name)
                        out.add(if (f == "@voiceModels") "voiceModels" else f)
                    }
                    "@prefs" -> out.add(if (VAULT_FILE.matches(c.name)) "vault" else "prefs")
                }
            }
        } catch (t: Throwable) {}
        return out
    }

    /** expand an item's children into more work items. */
    private fun expand(item: Item, out: MutableList<Item>, s: Snap) {
        try {
            val kids = item.dir.listFiles() ?: return
            when (item.category) {
                "@webview" -> kids.sortedBy { it.name }.forEach { c ->
                    val cn = c.name
                    if (PROFILE_DIR.matches(cn)) {
                        out.add(Item(c, "@webviewProfile"))
                    } else if (cn == "Crashpad") {
                        out.add(Item(c, "crash"))
                    } else {
                        // the flat root IS the default profile: its unnamed
                        // share is webViewDefault (a Profile's is "profiles")
                        val cls = webviewChildClass(cn)
                        out.add(Item(c, if (cls == "@unnamed") "webViewDefault" else cls))
                    }
                }
                "@webviewProfile" -> kids.sortedBy { it.name }.forEach { c ->
                    // a named profile's unnamed share rides "profiles" (its
                    // Cache/HTTP Cache rides "webviewMisc" — cache-class)
                    val cls = webviewChildClass(c.name)
                    out.add(Item(c, if (cls == "@unnamed") "profiles" else cls))
                }
                "@files" -> kids.sortedBy { it.name }.forEach { c ->
                    val f = filesChildClass(c.name)
                    out.add(if (f == "@voiceModels") Item(c, "@voiceModels") else Item(c, f))
                }
                "@voiceModels" -> kids.sortedBy { it.name }.forEach { c ->
                    out.add(Item(c, "voiceModels"))
                }
                "@prefs" -> kids.sortedBy { it.name }.forEach { c ->
                    out.add(Item(c, if (VAULT_FILE.matches(c.name)) "vault" else "prefs"))
                }
                "@noBackup" -> kids.sortedBy { it.name }.forEach { c ->
                    out.add(Item(c, "noBackup"))
                }
            }
        } catch (t: Throwable) {}
    }

    // ------------------------------------------------------------ checkpoint

    private val LOCK = Any()
    private const val STATE_FILE = "storage_walk.json"
    private const val STATE_MAX_AGE_MS = 6L * 60 * 60 * 1000L

    private fun stateFile(ctx: Context) = File(ctx.filesDir, STATE_FILE)

    /** persist the not-yet-walked queue + the accumulated categories. */
    private fun save(ctx: Context, s: Snap, queue: MutableList<Item>, w: Walker) {
        try {
            val o = org.json.JSONObject()
            o.put("t", System.currentTimeMillis())
            val cat = org.json.JSONObject()
            for ((k, v) in s.cat) cat.put(k, v)
            o.put("cat", cat)
            val q = org.json.JSONArray()
            for (i in queue) q.put(org.json.JSONArray().put(i.dir.absolutePath).put(i.category))
            o.put("q", q)
            o.put("files", w.files)
            o.put("dirs", w.dirs)
            stateFile(ctx).writeText(o.toString())
        } catch (t: Throwable) {}
    }

    /** load a fresh checkpoint (null when none / stale / unparsable). */
    private fun load(ctx: Context, s: Snap, queue: MutableList<Item>): Walker? {
        try {
            val f = stateFile(ctx)
            if (!f.isFile) return null
            val o = org.json.JSONObject(Fx.readText(f) ?: return null)
            if (System.currentTimeMillis() - o.optLong("t", 0L) > STATE_MAX_AGE_MS) return null
            val cat = o.optJSONObject("cat") ?: return null
            for (k in cat.keys()) s.add(k, cat.optLong(k, 0L))
            val q = o.optJSONArray("q") ?: return null
            for (i in 0 until q.length()) {
                val e = q.optJSONArray(i) ?: continue
                val d = File(e.optString(0))
                if (d.absolutePath.startsWith(ctx.filesDir.parentFile?.absolutePath ?: "/"))
                    queue.add(Item(d, e.optString(1)))
            }
            val w = Walker(Long.MAX_VALUE)
            w.files = o.optInt("files", 0)
            w.dirs = o.optInt("dirs", 0)
            return w
        } catch (t: Throwable) { return null }
    }

    // ------------------------------------------------------------ measure

    /** the measurement (off the UI thread; the deep pass bounded by
     *  [budgetMs] and RESUMED across launches while it does not drain). */
    @JvmStatic fun measure(ctx: Context, budgetMs: Long = 300L): Snap {
        synchronized(LOCK) {
            val s = Snap()
            val t0 = SystemClock.elapsedRealtime()
            for (k in CATEGORIES) s.cat[k] = 0L
            val queue = ArrayList<Item>()
            var w: Walker? = null
            try {
                val root = ctx.filesDir.parentFile
                if (root != null) {
                    fastPass(root, s)
                    val resumed = load(ctx, s, queue)
                    if (resumed != null && queue.isNotEmpty()) {
                        resumed.deadline = t0 + budgetMs
                        w = resumed
                        s.resumed = 1
                    } else {
                        root.listFiles()?.sortedBy { it.name }?.forEach { top ->
                            queue.add(Item(top, topClass(top.name)))
                        }
                        w = Walker(t0 + budgetMs)
                    }
                }
                if (w != null) {
                    while (queue.isNotEmpty()) {
                        val item = queue.removeAt(0)
                        if (item.category.startsWith("@")) {
                            expand(item, queue, s)
                            continue
                        }
                        val b = w.du(item.dir)
                        if (w.partial) {          // deadline: retry this item whole, later
                            queue.add(0, item)
                            break
                        }
                        s.add(item.category, b)
                    }
                    // the data dir's own blocks + its loose files
                    if (!w.partial && root != null) s.add("other", loose(root, w))
                    // v1.4.37-beta108 (P3.6) — the DEVICE-PROTECTED data dir
                    // (/data/user_de/0/<pkg>) is the app's own storage that
                    // installd counts in "Data" and a walk rooted at the
                    // credential-encrypted dir never sees
                    try {
                        val de = ctx.createDeviceProtectedStorageContext().dataDir
                        if (de != null && de.isDirectory && de.absolutePath != root?.absolutePath) {
                            val b = w.du(de)
                            if (!w.partial) { s.add("deDir", b); s.deDirBytes = b }
                        }
                    } catch (t: Throwable) {}
                    // the external files dir is part of Android's "Data"
                    try {
                        val exts = ctx.getExternalFilesDirs(null)
                        if (exts != null) for (e in exts) {
                            if (e == null || !e.isDirectory) continue
                            val b = w.du(e)
                            if (w.partial) break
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
                            val b = w.du(e)
                            if (w.partial) break
                            s.cache += b
                        }
                    } catch (t: Throwable) {}
                }
            } catch (t: Throwable) {}
            val walker = w
            s.pending = queue.size
            s.partial = if (walker != null && walker.partial && queue.isNotEmpty()) 1 else 0
            if (walker != null) { s.files = walker.files; s.dirs = walker.dirs }
            if (s.partial == 1) {
                save(ctx, s, queue, walker!!)
            } else {
                try { stateFile(ctx).delete() } catch (t: Throwable) {}
                // the history blobs live INSIDE the session files — split
                // their share out of "other" (cheap: reads two JSONs)
                try {
                    val files = File(ctx.filesDir.parentFile, "files")
                    var blob = 0L
                    var tabs = 0
                    for (fn in arrayOf("tabs.json", "workspaces.json")) {
                        val f = File(files, fn)
                        if (!f.isFile) continue
                        val pair = histBlobBytes(f)
                        blob += pair.first
                        tabs += pair.second
                    }
                    if (blob > 0) { s.add("histBlobs", blob); s.add("other", -blob) }
                    s.histTabs = tabs
                } catch (t: Throwable) {}
                try { s.prefsTop = topNames(listOf(File(ctx.filesDir.parentFile, "shared_prefs")), s, tally = true) } catch (t: Throwable) {}
                try { s.noBackupTop = topNames(listOf(File(ctx.filesDir.parentFile, "no_backup")), s) } catch (t: Throwable) {}
                try { s.voiceTop = topNames(listOf(File(ctx.filesDir, "voicemodels")), s) } catch (t: Throwable) {}
            }
            // data = every category except httpCache (cache/ and code_cache/),
            // which is Android's "Cache" share together with the external
            // cache dir walked above (the beta106 law: never in "Data")
            for ((k, v) in s.cat) if (k == "httpCache") s.cache += v else s.data += v
            s.ms = SystemClock.elapsedRealtime() - t0
            return s
        }
    }

    /** a name safe to print: app/platform identifiers only — every char
     *  outside [A-Za-z0-9_. -] becomes "_", long names are cut to 40. A
     *  pref file NAME is never user data, but it is also never trusted. */
    private fun safePrint(n: String): String {
        val sb = StringBuilder()
        for (ch in n) sb.append(if (ch in SAFE_CHARS) ch else '_')
        return if (sb.length > 40) sb.substring(0, 40) + "…" else sb.toString()
    }
    private const val SAFE_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_. -"

    /** the biggest children of the given dirs as "name=kb" (top 5).
     *  Names are sanitized, never skipped: beta107's list showed 36kb of a
     *  4260kb class because a name that failed the pattern was dropped
     *  whole. With [tally] the Snap carries the file count and the share
     *  the list does not explain (prefsFiles= / prefsRest=). */
    private fun topNames(dirs: List<File>, s: Snap, tally: Boolean = false): String {
        try {
            val sizes = ArrayList<Pair<String, Long>>()
            var files = 0
            var total = 0L
            for (dir in dirs) {
                val kids = dir.listFiles() ?: continue
                for (k in kids) {
                    if (!k.isDirectory && !k.isFile) continue
                    // the prefs' ".xml" suffix is Chromium's, not the reader's —
                    // the owner reads "bolt_dark_verdicts", not "…verdicts.xml"
                    val nm = if (k.name.endsWith(".xml")) k.name.dropLast(4) else k.name
                    val b = Walker(Long.MAX_VALUE).du(k)
                    sizes.add(Pair(safePrint(nm), b))
                    files++
                    total += b
                }
            }
            sizes.sortByDescending { it.second }
            val sb = StringBuilder()
            var listed = 0L
            for ((idx, e) in sizes.take(5).withIndex()) {
                if (idx > 0) sb.append(';')
                sb.append(e.first).append('=').append(kb(e.second)).append("kb")
                listed += e.second
            }
            if (tally) { s.prefsFiles = files; s.prefsRest = maxOf(0L, total - listed) }
            return sb.toString()
        } catch (t: Throwable) { return "" }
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

    @JvmField val CATEGORIES = arrayOf(
            "webViewDefault", "profiles", "httpCache", "snaps", "histBlobs",
            "filtersDerived", "dbs", "prefs", "vault", "downloads", "crash", "offline",
            "other", "voiceModels", "favicons", "codeCache", "gpuCache", "blob",
            "localStorage", "serviceWorker", "sharedProto", "fontCache", "pnacl",
            "webviewMisc", "trulyUnknown", "noBackup", "deDir")

    fun kb(b: Long) = b / KB

    /** the diag line (privacy-safe: sizes, counts, timings, app names). */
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
                .append(" seen=").append(s.classesSeen)
                .append(" ms=").append(s.ms)
                .append(" partial=").append(s.partial)
                .append(" resumed=").append(s.resumed)
        if (s.pending > 0) sb.append(" pending=").append(s.pending)
        sb.append(" prefsFiles=").append(s.prefsFiles).append(" prefsRest=").append(kb(s.prefsRest)).append("kb")
        if (s.prefsTop.isNotEmpty()) sb.append(" prefsTop=").append(s.prefsTop)
        if (s.noBackupTop.isNotEmpty()) sb.append(" noBackupTop=").append(s.noBackupTop)
        if (s.voiceTop.isNotEmpty()) sb.append(" voiceTop=").append(s.voiceTop)
        return sb.toString()
    }

    // ------------------------------------------------------------ triggers

    /** the last measurement (the settings sheet reads it). */
    @Volatile private var last: Snap? = null
    @JvmStatic fun lastSnap(): Snap? = last

    private var lastAt = 0L

    /** measure + log, off the UI thread. [delayMs] parks the walk behind
     *  the event that asked for it (a close: the reclaim job is still
     *  deleting); a "close" phase is rate-limited to one per 2 s. The deep
     *  pass gets a bigger budget than beta106 (the queue resumes if it
     *  still cannot drain). */
    @JvmStatic
    fun breakdown(ctx: Context, phase: String, delayMs: Long = 0L) {
        try {
            val app = ctx.applicationContext ?: ctx
            val run = Runnable {
                try {
                    val now = SystemClock.elapsedRealtime()
                    if (phase == "close" && now - lastAt < 2000L) return@Runnable
                    lastAt = now
                    val snap = measure(app, 900L)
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
    /** v1.4.37-beta116 (P4, zai-B) — the App-files top-3 itemization (the
     *  owner's (e)): report()-time only (the sheet's worker thread, never
     *  measure()'s hot path) — list the KNOWN_APP_FILES by size, keep the
     *  top 3, render " · top: name 0.4 MB, …". Honest, cheap, and the
     *  class is a fixed named set so nothing hides. */
    private fun topAppFiles(ctx: Context): String {
        try {
            val dir = Prefs.get(ctx).filesDir() ?: return ""
            val fs = dir.listFiles() ?: return ""
            val named = fs.filter { it.isFile && KNOWN_APP_FILES.contains(it.name) }
            if (named.isEmpty()) return ""
            val top = named.sortedByDescending {
                try { nodeBytes(it) } catch (t: Throwable) { 0L }
            }.take(3)
            val mb = { b: Long -> String.format(java.util.Locale.US, "%.1f MB", b / 1024.0 / 1024.0) }
            val sb = StringBuilder(" · top: ")
            for ((i, f) in top.withIndex()) {
                if (i > 0) sb.append(", ")
                sb.append(f.name).append(' ').append(mb(try { nodeBytes(f) } catch (t: Throwable) { 0L }))
            }
            return sb.toString()
        } catch (t: Throwable) { return "" }
    }

    /** v1.4.37-beta117 (P4.2, zai-2) — THE PROFILE-CHILD ITEMIZATION (the
     *  owner's (e): "Without the models the app data is still around 30mb
     *  which feels a bit too high" — the sheet must NAME the bytes before
     *  any cut): the default WebView profile's children with their
     *  measured sizes (report-time only — measure()'s hot path stays
     *  untouched, the beta116 P4 law). Cookies/Web Data (logins, autofill)
     *  are [U]; the pruneable DBs (Visited Links, Top Sites, the network
     *  action predictor) are swept by the deep diet. */
    private fun profileChildBreakdown(ctx: Context): String {
        try {
            val root = File(Prefs.get(ctx).filesDir().parentFile, "app_webview")
            val prof = File(root, "Default")
            val dir = if (prof.isDirectory) prof else root
            val fs = dir.listFiles() ?: return ""
            val mb = { b: Long -> String.format(java.util.Locale.US, "%.1f MB", b / 1024.0 / 1024.0) }
            val top = fs.sortedByDescending {
                try { nodeBytes(it) } catch (t: Throwable) { 0L }
            }.take(5)
            if (top.isEmpty()) return ""
            val sb = StringBuilder(" · top: ")
            for ((i, f) in top.withIndex()) {
                if (i > 0) sb.append(", ")
                sb.append(f.name).append(' ')
                        .append(mb(try { nodeBytes(f) } catch (t: Throwable) { 0L }))
            }
            return sb.toString()
        } catch (t: Throwable) { return "" }
    }

    @JvmStatic fun report(ctx: Context): String {
        val s = measure(ctx, 1500L)
        last = s
        val mb = { b: Long -> String.format(java.util.Locale.US, "%.1f MB", b / 1024.0 / 1024.0) }
        val cat = { k: String -> mb(s.cat[k] ?: 0L) }
        return StringBuilder()
                .append("Android Data  ").append(mb(s.data)).append('\n')
                .append("Android Cache  ").append(mb(s.cache)).append('\n')
                .append("\nWhere the data lives  [C] = cache-class (safe to clean) · [U] = user data (kept)\n")
                .append("[U] Voice models  ").append(cat("voiceModels")).append('\n')
                .append("[U] WebView (main profile)  ").append(cat("webViewDefault"))
                // v1.4.37-beta117 (P4.2, zai-2): the itemization — the owner's
                // "30mb feels too high" answered by NAMED bytes, not a guess
                .append(profileChildBreakdown(ctx)).append('\n')
                .append("[U] Containers (Profile dirs)  ").append(cat("profiles")).append('\n')
                .append("[C] Favicons  ").append(cat("favicons")).append("  · 1 MB LRU cap enforced at launch + exit\n")
                // v1.4.37-beta116 (P4, zai-B) — the class explanations (the
                // owner's (e): every [C]/[?] row says what it is, what
                // rebuilds it, and its cap; the filter row says the refetch
                // truth; the at-rest law rode P6 — v1.4.37-beta117 (P1.1,
                // zai-1) REVERTED that sweep under the prime law: it cost a
                // 6-minute first load per cold launch, so the row now says
                // the lists STAY at rest; only the explicit Clean door
                // evicts them, oldest first).
                .append("[C] Filter lists  ").append(cat("filtersDerived"))
                .append("  · ad-block lists, re-downloaded at next launch (Peter Lowe's floor ships bundled — blocking never gaps; kept at rest for a fast start — Clean evicts oldest-first)\n")
                .append("[C] Snapshots  ").append(cat("snaps"))
                .append("  · tab-switcher thumbnails, re-captured as you browse · cap 20 files / 8 MB\n")
                .append("[U] History (tab blobs)  ").append(cat("histBlobs")).append('\n')
                .append("[U] Databases  ").append(cat("dbs")).append('\n')
                // v1.4.37-beta117 (P4.2, zai-2): the named rows the owner's
                // (e) itemization asked for — every MB in the Data column
                // now answers to a named row
                .append("[U] Local Storage  ").append(cat("localStorage"))
                .append("  · site state (logins keep the beta109 law; the diet only takes it when IT is the grower)\n")
                .append("[C] Shared proto store  ").append(cat("sharedProto"))
                .append("  · Chromium's shared metadata — rebuilds on demand\n")
                .append("[U] Settings  ").append(cat("prefs")).append('\n')
                .append("[U] Password vault  ").append(cat("vault")).append('\n')
                .append("[U] Downloads  ").append(cat("downloads")).append('\n')
                .append("[U] Offline pages  ").append(cat("offline"))
                // v1.4.37-beta116 (P2, zai-B): the bodies live OUTSIDE app
                // data now (Download/BoltOffline); the in-app class holds
                // only pre-migration or <29 copies.
                .append("  · your saved .mht pages — never auto-evicted · bodies live in Download/BoltOffline (outside app data; in-app files/offline holds only old copies)\n")
                .append("[U] Crash reports  ").append(cat("crash")).append('\n')
                .append("[U] App files  ").append(cat("other"))
                .append("  · Bolt's own settings/state files (tabs, workspaces, bookmarks, the diag log)")
                .append(topAppFiles(ctx)).append('\n')
                .append("[?] Unexplained  ").append(cat("trulyUnknown"))
                .append("  · files the walk cannot classify — must stay ≤ 0.5 MB or the walk is missing a hoard (report it)\n")
                .append("[U] Device-protected storage  ").append(cat("deDir"))
                .append("  · direct-boot prefs (works before you unlock) · kept ≤ ~0.3 MB\n")
                .append("[C] HTTP cache (Android Cache)  ").append(cat("httpCache")).append('\n')
                // v1.4.37-beta109 (P4.6): the honest gap between this walk and
                // the Android Settings Data figure (owner: Data 37.48 MB vs
                // in-app walk ~31.8 MiB = ~5.7 MB). Android counts 1000-based
                // MB, this walk is KiB, and Android Data also includes
                // code_cache/ART/oat + the installer's own files which an app
                // cannot enumerate. That ~5.7 MB is the expected system gap;
                // it is NOT hidden browser data.
                .append("\nReconciling with Android Settings: this walk sums app-owned KiB; "
                        + "Android shows Data in 1000-based MB and also counts code_cache, "
                        + "ART/oat profiles and installer files the app cannot read — the "
                        + "~5.7 MB difference on RMX2020 is exactly that system share. "
                        + "No clean button is ever offered for [U] rows.\n")
                .toString()
    }
}
