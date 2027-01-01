package com.bolt.browser.util

import android.content.Context
import java.io.File

/**
 * v1.4.37-beta109 (P4.3) — THE INCOGNITO DISK WIPE.
 *
 * Bolt's incognito process sets WebView.setDataDirectorySuffix("boltinc").
 * Chromium then keeps its private profile in <dataDir>/app_webview_boltinc
 * and its no-backup mirror in <dataDir>/no_backup/.webview_boltinc. The old
 * cold-start wipe cleared cookies/storage through the APIs but never removed
 * those directories, so ~4.1 MB stayed on disk after the session (the
 * owner's beta108 log: noBackupTop=.webview_boltinc=4112kb).
 *
 * This wipe is physical and idempotent. It only ever touches names that
 * carry the incognito suffix; the main profile (app_webview, .webview) is
 * never touched. Call it on incognito close and on app exit (and the next
 * incognito cold start finishes anything a racing renderer still held).
 */
object IncognitoWipe {
    private const val SUFFIX = "boltinc"

    @JvmStatic
    fun wipe(ctx: Context): Long {
        val app = ctx.applicationContext
        var freed = 0L
        try {
            val dataDir = app.applicationInfo?.dataDir ?: return 0L
            val targets = ArrayList<File>()
            targets.add(File(dataDir, "app_webview_$SUFFIX"))
            val nb = File(dataDir, "no_backup")
            targets.add(File(nb, ".webview_$SUFFIX"))
            targets.add(File(nb, ".webview-$SUFFIX"))
            // Chromium may leave a suffixed cookie/profile sibling too
            for (f in (File(dataDir).listFiles() ?: emptyArray())) {
                if (f.isDirectory && f.name.startsWith("app_webview_$SUFFIX")) targets.add(f)
            }
            for (t in targets) {
                if (!t.exists()) continue
                freed += deleteRecursively(t)
            }
        } catch (_: Throwable) {}
        try {
            Diag.log(app, "incognito wipe freedBytes=$freed")
        } catch (_: Throwable) {}
        return freed
    }

    private fun deleteRecursively(f: File): Long {
        var n = 0L
        try {
            if (f.isDirectory) {
                val kids = f.listFiles()
                if (kids != null) for (k in kids) n += deleteRecursively(k)
            } else {
                val b = try { StorageTruth.nodeBytes(f) } catch (_: Throwable) { f.length() }
                if (f.delete()) n += b
                return n
            }
            if (f.delete()) n += try { StorageTruth.nodeBytes(f) } catch (_: Throwable) { 0L }
        } catch (_: Throwable) {}
        return n
    }
}
