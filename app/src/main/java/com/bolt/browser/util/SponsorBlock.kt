package com.bolt.browser.util

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.webkit.WebView
import org.json.JSONArray
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL
import java.util.Collections
import java.util.WeakHashMap
import java.util.concurrent.Executors

/**
 * v1.4.37-beta75 — NATIVE SPONSORBLOCK (the extension port round).
 *
 * What it does, in Bolt's own terms: on a YouTube watch page the video id
 * goes to the SponsorBlock API, the answer's segments are injected into the
 * page's own <video> element, and the player seeks past each segment. No
 * extension, no user script, no bridge round trip per tick — ONE fetch and
 * ONE listener.
 *
 * Law compliance:
 *  - THE NO-SECRET-DIAG LAW: the diag carries the host + the segment count
 *    and nothing else (no video id, no titles).
 *  - incognito: never armed (the video id would leave the device).
 *  - the page is never broken: if the API answers nothing, is slow (6 s
 *    cap) or fails, the script is simply not injected.
 *  - idempotent per (WebView, video id): a re-arm on the same page posts
 *    nothing, a new video on the same WebView injects once more.
 *
 * Third party: the video id goes to sponsor.ajay.app (see THIRDPARTY.md).
 */
object SponsorBlock {

    private const val API = "https://sponsor.ajay.app/api/skipSegments"
    private val CATEGORIES = listOf("sponsor", "selfpromo", "interaction", "intro", "outro")

    /** the armed video id per WebView (one entry — a new id replaces it). */
    private val ARMED: MutableMap<WebView, String> =
            Collections.synchronizedMap(WeakHashMap<WebView, String>())

    private val io = Executors.newSingleThreadExecutor { r ->
        Thread(r, "bolt-sponsorblock").apply { priority = Thread.NORM_PRIORITY - 1 }
    }
    private val ui = Handler(Looper.getMainLooper())

    /** true when this URL is a YouTube watch page (PURE — probe-friendly). */
    @JvmStatic
    fun isWatchUrl(url: String?): Boolean {
        if (url == null || !url.startsWith("http")) return false
        return try {
            val u = java.net.URI(url)
            val host = u.host ?: return false
            (host == "youtube.com" || host.endsWith(".youtube.com"))
                    && u.path == "/watch" && videoId(url) != null
        } catch (t: Throwable) {
            false
        }
    }

    /** the ?v= video id, or null (PURE). */
    @JvmStatic
    fun videoId(url: String?): String? {
        if (url == null) return null
        return try {
            val q = url.substringAfter('?', "").substringBefore('#')
            var v: String? = null
            for (pair in q.split('&')) {
                if (pair.startsWith("v=") && pair.length > 2) v = pair.substring(2)
            }
            if (v == null || v.isEmpty() || v.length > 24) null else v
        } catch (t: Throwable) {
            null
        }
    }

    /**
     * arm the skipper for this page. Any thread (the load doors call it from
     * the interceptor's IO thread). Never throws.
     */
    @JvmStatic
    @JvmOverloads
    fun arm(w: WebView?, url: String?, ctx: Context?, incognito: Boolean = false) {
        try {
            if (w == null || ctx == null || incognito) return
            if (!isWatchUrl(url)) return
            val vid = videoId(url) ?: return
            synchronized(ARMED) {
                if (ARMED[w] == vid) return   // the idempotent law
                ARMED[w] = vid
            }
            io.execute {
                val segs = fetchSegments(vid)
                if (segs.isEmpty()) return@execute
                ui.post { inject(w, vid, segs) }
            }
        } catch (t: Throwable) {
        }
    }

    /** GET the segments; 6 s cap; [] on any failure. */
    private fun fetchSegments(vid: String): List<DoubleArray> {
        var conn: HttpURLConnection? = null
        return try {
            val cats = java.net.URLEncoder.encode(
                    CATEGORIES.joinToString("\",\"", "[\"", "\"]"), "UTF-8")
            val u = URL("$API?videoID=$vid&categories=$cats")
            val c = (u.openConnection() as HttpURLConnection).apply {
                connectTimeout = 6000
                readTimeout = 6000
                setRequestProperty("Accept", "application/json")
                setRequestProperty("User-Agent", "BoltBrowser")
            }
            conn = c
            if (c.responseCode != 200) return emptyList()
            val body = BufferedReader(InputStreamReader(c.inputStream)).use { it.readText() }
            val arr = JSONArray(body)
            val out = ArrayList<DoubleArray>(arr.length())
            for (i in 0 until arr.length()) {
                val seg = arr.optJSONObject(i)?.optJSONArray("segment") ?: continue
                if (seg.length() < 2) continue
                out.add(doubleArrayOf(seg.getDouble(0), seg.getDouble(1)))
            }
            out
        } catch (t: Throwable) {
            emptyList()
        } finally {
            try { conn?.disconnect() } catch (t: Throwable) {}
        }
    }

    /** the ONE injected script: the segment list + a timeupdate skipper +
     *  a small on-page notice so the user SEES that a skip happened (the
     *  beta78 field: "did not auto skip or showed any ui of sponsorblock").
     *  v1.4.37-beta79: the video element is rebound while it changes (a
     *  YouTube SPA swap replaces the <video> without a new document). */
    private fun inject(w: WebView, vid: String, segs: List<DoubleArray>) {
        try {
            val sb = StringBuilder()
            sb.append("(function(){try{")
            sb.append("if(window.__boltSb&&window.__boltSbId==='").append(vid).append("')return;")
            sb.append("window.__boltSb=1;window.__boltSbId='").append(vid).append("';")
            sb.append("var S=[")
            for ((i, s) in segs.withIndex()) {
                if (i > 0) sb.append(',')
                sb.append('[').append(s[0]).append(',').append(s[1]).append(']')
            }
            sb.append("];")
            sb.append("var skips=0,v=null,tries=0;")
            sb.append("function badge(t){try{")
            sb.append("var d=document.getElementById('bolt-sb-badge');")
            sb.append("if(!d){d=document.createElement('div');d.id='bolt-sb-badge';")
            sb.append("d.style.cssText='position:fixed;left:12px;bottom:14px;z-index:2147483647;")
            sb.append("background:rgba(20,20,20,.86);color:#fff;font:500 12px/1.4 sans-serif;")
            sb.append("padding:6px 10px;border-radius:8px;pointer-events:none;opacity:0;")
            sb.append("transition:opacity .15s';")
            sb.append("(document.body||document.documentElement).appendChild(d);}")
            sb.append("d.textContent=t;d.style.opacity='1';")
            sb.append("clearTimeout(d.__t);d.__t=setTimeout(function(){try{d.style.opacity='0';}catch(e){}},1600);")
            sb.append("}catch(e){}}")
            sb.append("function hitAt(t){for(var i=0;i<S.length;i++){")
            sb.append("if(t>=S[i][0]-0.2&&t<S[i][1]-0.5)return S[i][1];}return -1;}")
            sb.append("function bind(){")
            sb.append("var el=document.querySelector('video.html5-main-video')||document.querySelector('video');")
            sb.append("if(!el){if(++tries<240)setTimeout(bind,500);return;}")
            sb.append("if(v===el)return;v=el;")
            sb.append("el.addEventListener('timeupdate',function(){try{")
            sb.append("var n=hitAt(v.currentTime);")
            sb.append("if(n>=0){v.currentTime=n;skips++;badge('SponsorBlock: sponsor segment skipped');}")
            sb.append("}catch(e){}});")
            sb.append("}")
            sb.append("bind();")
            sb.append("setInterval(bind,1500);")
            sb.append("}catch(e){}})();")
            w.evaluateJavascript(sb.toString(), null)
            Diag.log(w.context, "sponsor sb host=youtube.com segs=" + segs.size)
        } catch (t: Throwable) {
        }
    }
}
