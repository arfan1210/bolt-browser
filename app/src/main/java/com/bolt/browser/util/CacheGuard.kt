package com.bolt.browser.util

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.webkit.WebView
import java.io.File

/**
 * v1.3.76 — CACHE GUARD (new code → Kotlin; the standing language rule).
 *
 * THE FIELD REPORT: "watching videos on facebook and youtube starts
 * accumulating storage in the browser data, maybe the cache based storage
 * for temporary data architecture is not holding on effectively."
 *
 * THE DIAGNOSIS (why "temporary" storage stopped being temporary):
 * WebView's disk caches have NO eviction pressure a light browser ever
 * exerts. Four subtrees grow without bound while video sites are used:
 *  - `Cache/` — the HTTP disk cache: Facebook's CDN video segments,
 *    thumbnails and player payloads are range-request responses with
 *    generous freshness, and they pile up per video watched;
 *  - `Code Cache/` — compiled JS: YouTube's player alone is megabytes of
 *    bytecode, recompiled and re-stored on every site update;
 *  - `Service Worker/CacheStorage/` — Facebook's service worker caches
 *    script and media subresources per origin, and nothing ever trims it
 *    (this is the biggest silent grower on FB);
 *  - `GPUCache/` + `Service Worker/ScriptCache` — smaller, same disease.
 * Chromium's own HTTP cache eviction only triggers at OS-reported disk
 * pressure — a 3 GB daily-driver phone hits "browser data is huge" in
 * Android settings LONG before the OS cares. So the browser itself has
 * to hold the line: MEASURE, and trim at budgets.
 *
 * v1.3.77 — THE USER'S STORAGE LAW, TAKEN AT ITS WORD. The v1.3.76
 * budgets (150/300 MB) were "a light browser's ceiling for a 3 GB
 * device" — but the field came back with real numbers: "I want the app
 * storage to remain around and within 50mb. Ideally less than 40 while
 * using and around 20 after closing it, but is now sitting at 60mb."
 * At 60 MB total the guard had NEVER fired — a budget that never fires
 * is a decoration. The new policy is sized from the arithmetic of the
 * user's own numbers: app code + site stores + OCR models cost roughly
 * 15–35 MB, so the cache subtrees must live inside ~24 MB for the total
 * to stay under 40 MB WHILE USING, and must be ~0 after closing for the
 * total to land near 20 MB. Three windows now enforce that:
 *  - STARTUP SWEEP (cold start, no renderer alive): over SOFT (24 MB)
 *    → physically empty every cache subtree (unchanged mechanics, the
 *    threshold moved from 150 to where it actually bites).
 *  - MID-SESSION AUDIT (onResume + a 3-minute foreground loop, one pass
 *    per 5 minutes — the v1.4.32 quiet pack): over SOFT → `WebView.clearCache(true)` posted to
 *    main (the HTTP cache, safe with live renderers) AND the Service
 *    Worker / GPUCache / Media Cache subtrees swept physically (a live
 *    service worker answers a cache miss from the network — pages keep
 *    working; shaders and media re-buffer). Over HARD (40 MB) the Code
 *    Cache joins (JS recompiles on the next load — slower loads are the
 *    price of the ceiling, and only a heavy session ever pays it).
 *  - EXIT SWEEP ([exit], new): physically empty EVERY cache subtree plus
 *    the app's own cacheDir, unconditionally — called from
 *    BrowserActivity.onDestroy (the user closed the browser) and from a
 *    5-minute-delayed onStop runnable (the swipe-away case where the
 *    process outlives the activity and no onDestroy ever runs; cancelled
 *    by onResume). "Around 20 MB after closing" is a promise about disk
 *    state AFTER death, so the sweep must run before death whenever the
 *    process gets the chance — and the next cold start's startup sweep
 *    finishes anything a racing renderer still held open.
 *
 * Honesty rules: never a file outside the allowlisted cache subtrees and
 * the app's own cacheDir (same discipline as SiteStorageWipe — cookies,
 * localStorage, IndexedDB and every other per-site store are NOT cache
 * and never touched; the OCR models under files/ocrfast are NOT cache —
 * they are user-downloaded data with their own metered confirm, and the
 * app size + those models are the reason "20 MB after closing" reads as
 * "around", not "at most"); every trim lands a diag line (`cache guard …`)
 * so field reports can see it working; the freed number is what the
 * sweep itself deleted.
 */
object CacheGuard {

    /** over SOFT the next check trims. v1.3.77: 150 MB -> 24 MB — the
     *  user's law is "under 50 MB total, ideally under 40 while using"
     *  and app code + site stores + OCR models already cost 15–35 MB of
     *  that; a budget that never fires (60 MB total vs a 150 MB budget)
     *  is a decoration, not a guard.
     *  v1.4.37-beta114 (P6): 24 -> 12 MB — the owner's beta114 ask ("it is
     *  still not under 50 MB under using conditions"): the renderer cache
     *  is the biggest during-use variable in Android's Data figure, and a
     *  12 MB rolling cap (with the 42 MB total budget below) holds the
     *  during-use TOTAL under 50 with headroom; pages keep a working
     *  newest-12 MB of HTTP cache. */
    private const val SOFT = 12L * 1024 * 1024

    /** over HARD a mid-session check also sweeps the Code Cache (the
     *  JS-compile grower — only a heavy session crosses 40 MB of cache
     *  subtrees, and recompiling on the next load is the honest price) */
    // v1.4.37-beta106 (P1.5): the owner's cap — WebView http cache <=32 MB
    // rolling (40 -> 32)
    // v1.4.37-beta114 (P6): 32 -> 20 MB — the same diet (the Code Cache
    // sweep tier rides 8 MB above the 12 MB SOFT cap)
    private const val HARD = 20L * 1024 * 1024

    /** mid-session audits are rate-limited (v1.3.77: one per 2 minutes —
     *  the foreground loop asks every 3, so a just-fired trim is not
     *  re-measured while its own clearCache is still in flight).
     *  v1.4.32 — the QUIET PACK: the trim-driven check rate-limit goes
     *  2 min -> 5 min — a trim storm's back-to-back checks each re-walked
     *  the same still-full dirs; five minutes is the honest re-measure
     *  gap (the exit doors + the 30-min idle audit keep their legs). */
    private const val MIN_INTERVAL_MS = 5 * 60 * 1000L

    /** v1.4.37-beta105 (P3) — THE APP-DATA BUDGET: the whole data dir must
     *  stay under 200 MB in normal use. Cache subtrees the guard already
     *  trims at 24/40 MB; what the budget adds is the TOTAL: over 200 MB the
     *  pass escalates — orphan container profiles go whole, every cache
     *  subtree of every not-open profile is emptied (no renderer holds
     *  them), the open containers' HTTP caches go through the API — and the
     *  line names what remains (site data of live/saved containers is the
     *  one grower no sweep may delete). */
    private const val DATA_BUDGET = 200L * 1024 * 1024
    /** v1.4.37-beta106 (P1.2) — THE TRUE BUDGET: Android's "Data" figure
     *  (StorageTruth: block-accurate, cache/ and code_cache/ excluded,
     *  external files included) evicted-to <= 64 MB of cache-class, a hard
     *  warning at >= 96 MB (the "Storage budget" row sets the first; the
     *  warning rides 32 MB above it).
     *  v1.4.37-beta114 (P6) — THE OWNER'S TOTAL LAW FINALLY HOLDS: 64 -> 42.
     *  Android's TOTAL = App (~6.5 MB) + Data (<= 42) + top-level Cache
     *  (~0.5) => the during-use TOTAL stays under ~49 MB without the model
     *  — the owner's "under 50 MB under using conditions even without the
     *  model installed". With the ~40 MB TinyASR model the total can never
     *  reach 42 (the model is a deliberate keep) — the model-aware
     *  escalation skip below keeps the with-model session from thrashing;
     *  the honest with-model math rides the HANDBACK. */
    const val EVICT_TO_DEFAULT_MB = 42L
    const val WARN_ABOVE_MB = 32L
    /** per not-open profile HTTP cache: oldest entries go until this much
     *  remains (whole-dir empties only if the budget still is not met).
     *  v1.4.37-beta114 (P6): 8 -> 4 MB — dormant profiles keep their newest
     *  4 MB each (the beta114 diet; a closed container re-opens warm on its
     *  newest pages, the rest re-fetches).
     *  v1.4.37-beta117 (P4.2, zai-2): 4 -> 1 MB — the owner's (e) order:
     *  dormant profiles' cache legs drop toward <=1.5 MB TOTAL at rest
     *  (a closed container re-opens with its newest page warm; the rest
     *  re-fetches — the PRIME LAW's reading: a dormant cache is storage,
     *  not browsing feel). */
    private val TRIM_KEEP = 1L * 1024 * 1024

    /** v1.4.37-beta115 (P4, zai-B) — THE ROLLING HTTP-CACHE CAP: the whole
     *  HTTP cache across BOTH stores (app_webview* profiles + the top-level
     *  cache/ store modern WebView actually uses) stays under this,
     *  oldest-first, OPEN profiles included. The beta114 field corpse: the
     *  open profile's cache grew 33 -> 43 MB during use with NO guard on it
     *  (the budget judges `data` which excludes the cache class; the SOFT
     *  API clear only fired when app_webview* alone crossed the bar).
     *  Simple Cache entry files are deletable while a renderer is live —
     *  the backend's own eviction does exactly this; the worst case is a
     *  killed entry re-validating. 12 MB keeps the owner's during-use
     *  Android Total ~= app 6.3 + data ~30-36 + cache ~12.5 <= ~50-54 —
     *  the honest math rides the HANDBACK. */
    private val HTTP_CACHE_CAP = 12L * 1024 * 1024

    // v1.4.37-beta117 (P1.1, zai-1): the beta116 AT-REST FILTERS window constant
    // is retired with its exit-door sweep (the PRIME LAW — see exit()).

    /** Chromium's named-profile directories ("Profile <n>"): one per
     *  container since beta34. */
    private val PROFILE_DIR = Regex("Profile [0-9]{1,9}")

    /** v1.4.37-beta105 (P3) — one honest toast per process when the data
     *  budget cannot be met by eviction alone. */
    @Volatile private var budgetToasted = false

    /** v1.3.79 — THE SITE-DATA DIET. The v1.3.78 close-out emptied every
     *  CACHE subtree and the field still read "46 mb in app data": the
     *  grower is Local Storage + IndexedDB + service-worker registrations
     *  of logged-in sites (YouTube's IDB alone is tens of MB; they are
     *  site state, not cache — which is why v1.3.78 deliberately never
     *  touched them). The user's law is now explicit — "I need under
     *  20mb" — so the exit sweep takes them too, BEHIND A TOGGLE that
     *  defaults ON (Settings → Data → "Deep clean on close"): cookies
     *  are KEPT, so most sign-ins survive; a few token-in-LocalStorage
     *  sites sign out, and pages rebuild their caches on the next visit.
     *  Honesty rules unchanged: never outside this list, never mid-session.
     *  v1.3.82: "File System" joins (Chromium's per-site file store of
     *  the deprecated FileSystem API — sites keep REAL files there,
     *  separate from cookies and from IDB; the storage saga's blind
     *  spot) and "Session Storage" (per-tab stores that should have
     *  died with their tab but linger in leveldb). Both are site state,
     *  so they ride the SAME toggle — never the mid-session set.
     *  v1.3.86 — LOCAL STORAGE GOES BUDGET-GATED. The "a few
     *  token-in-LocalStorage sites sign out" line was the v1.3.85 401
     *  field report in disguise: zai keeps its auth JWT in
     *  localStorage.token, the wipe turned every reopen into an
     *  INVISIBLE GUEST session (guests can chat — the UI looks signed-in
     *  — but uploads get 401 "You do not have permission"; the guest
     *  bootstrap even rewrites the token cookie). Local Storage is
     *  KBs-to-few-MB in normal use (IndexedDB and Service Worker are the
     *  real growers and still go), so it now survives the diet unless it
     *  is ITSELF the grower (>= LOCAL_STORAGE_KEEP_BYTES) — logins live,
     *  the "under 20mb" arithmetic barely notices. */
    private val SITE_DATA = arrayOf(
            "Local Storage", "IndexedDB", "databases", "Databases",
            "Service Worker", "File System", "Session Storage",
            // v1.4.37-beta117 (P4.2, zai-2 — re-shaped after zai-1's BLOCK):
            // "Top Sites" and the "Network Action Predictor" are FILES at the
            // profile root that hold no login and NO browsing feel (they
            // rebuild on demand — the same class as the cache legs);
            // siteDataDirs now admits FILES for these names. Cookies/Web
            // Data/Local Storage keep the beta109 login law untouched.
            "Top Sites", "Network Action Predictor")

    /** v1.4.37-beta117 (P4.2, zai-2 + zai-1's shape) — "Visited Links" is a
     *  Chromium PROFILE FILE that grows with browsing and holds the :visited
     *  link colouring for the whole history: deleting it at EVERY close
     *  would reset that colouring on every launch (a browsing-feel cost the
     *  PRIME LAW forbids for ~1 MB). It rides the LOCAL STORAGE precedent
     *  instead: it survives the diet below this floor and only joins when
     *  it is ITSELF the grower (a fresh table rebuilds as the owner
     *  browses — the honest cost named in the sheet). */
    private val VISITED_LINKS_KEEP_BYTES = 4L * 1024 * 1024

    /** v1.3.86 — Local Storage survives the diet below this size; a bigger
     *  store means some origin is abusing it and the old wipe applies
     *  again (sign-outs accepted — the storage law outranks them there). */
    private const val LOCAL_STORAGE_KEEP_BYTES = 8L * 1024 * 1024

    /** the ONLY subtrees this guard may ever measure or delete — cache by
     *  construction: everything here rebuilds on demand and holds nothing
     *  the site cannot re-fetch or re-compile. `Cache` is the HTTP disk
     *  cache, `Code Cache` compiled JS, `GPUCache`/`GrShaderCache`/
     *  `ShaderCache` GPU shader caches (current WebView builds carry more
     *  than one), the two Service Worker trees are the SW's own fetch
     *  caches, `blob_storage` backs blob: URLs (a video session leaves
     *  tens of MB), `Crashpad` holds crash dumps. v1.3.78 additions:
     *  blob_storage + Crashpad + the shader caches — the v1.3.77 sweep
     *  never saw them and the total stayed "over 50 mb after closing".
     *  v1.3.82: `Optimization Guide` joins — the WebView provider's
     *  prediction-model cache (re-downloaded on demand; it is NOT site
     *  data and NOT user data — the one multi-MB subtree the allowlist
     *  was still blind to). */
    private val SUBTREES = arrayOf(
        "Cache", "HTTP Cache", "Code Cache", "GPUCache", "Media Cache",
        "GrShaderCache", "ShaderCache", "blob_storage", "Crashpad",
        "Optimization Guide",
        "Service Worker" + File.separator + "CacheStorage",
        "Service Worker" + File.separator + "ScriptCache")

    /** what a startup sweep may physically delete (everything); the
     *  mid-session SOFT set is the renderer-tolerant caches (a live SW
     *  re-fetches, shaders re-compile, media re-buffers — pages keep
     *  working); the HARD set adds the Code Cache (JS recompiles).
     *  v1.3.78: blob_storage NEVER joins the mid set — a live page's
     *  not-yet-read blob file must not vanish under it (held-open files
     *  are skipped by delete() anyway, but unopened ones are fair game
     *  and would break the page). */
    private val STARTUP_SET = SUBTREES
    private val MID_SET = arrayOf(
        "Service Worker" + File.separator + "CacheStorage",
        "Service Worker" + File.separator + "ScriptCache",
        "GPUCache", "Media Cache", "GrShaderCache", "ShaderCache", "Crashpad")
    private val HARD_SET = arrayOf("Code Cache")

    private val main = Handler(Looper.getMainLooper())

    @Volatile private var lastAuditAt = 0L
    @Volatile private var running = false

    /** v1.4.31 — THE FILE-VISIT BUDGET (mid-session passes only; the
     *  trim-storm corpse: the audit walked tens of thousands of cache
     *  entries back to back while the user was switching tabs). A pass
     *  touches at most this many entries measuring/deleting; whatever it
     *  did not reach waits for the next trigger. Startup and exit sweeps
     *  are UNBOUNDED — the storage law's promises are measured at true
     *  start/close, never budgeted. */
    private const val FILE_BUDGET = 60_000L
    @Volatile private var visitLeft = Long.MAX_VALUE

    /**
     * v1.3.77 — THE EXIT SWEEP. Physically empties EVERY cache subtree
     * plus the app's own cacheDir, unconditionally (no budget, no rate
     * limit): "around 20 MB after closing" is a promise about the disk
     * state AFTER the browser is gone, so at close time the temporary
     * data must actually be gone. Called from BrowserActivity.onDestroy
     * and (v1.3.79) IMMEDIATELY from onStop — the 45 s delay assumed the
     * process lives 45 s after swipe-away, and on the OEM-killer hardware
     * this browser fields-tests on (realme/ColorOS) that assumption is
     * simply false: the kill lands in seconds, the Handler runnable dies
     * with the process, and the user reads the pre-sweep total ten
     * minutes later ("still sitting at 51mb... 46mb in app data, even
     * after 10 minutes of closing the app fully"). Files a dying renderer
     * still holds open are skipped, never fatal — the next cold start's
     * startup sweep finishes them. Own thread; never blocks the caller.
     * v1.3.79: with "Deep clean on close" ON (default), the site-data
     * diet joins (Local Storage + IndexedDB + SW registrations + legacy
     * databases; cookies KEPT so most sign-ins survive) and the marker
     * pair (.boltexit-start/.boltexit-done) lets the NEXT cold start
     * finish a sweep a racing process death interrupted.
     * v1.4.31 — THE EXIT-SWEEP CADENCE LAW (the tab-hist storm corpse:
     * "cache guard exit … deep=1" fired at EVERY onStop — 15 times in 90
     * minutes — because v1.3.79 traded the v1.3.77 delay for an
     * immediate sweep, and every tab switch that parked the activity ran
     * the full close-out + site-data diet while the user was coming
     * right back). exit() now runs ONLY on TRUE exits, three doors:
     *   destroy — BrowserActivity.onDestroy (the real close);
     *   user    — an explicit user-initiated sweep (Settings "Clean now");
     *   delayed — the 5-minute delayed onStop runnable, CANCELLED by
     *             onResume (the v1.3.77 cadence restored; the OEM-kill
     *             window is still covered by the start/done marker pair
     *             + the next cold start's pending-exit finisher).
     * v1.4.33 — THE DOOR/DEEP MATRIX (the recents-wipe corpse: the field
     * diag read "cache guard exit door=delayed ... deep=1 freed=16mb"
     * after MERELY BACKGROUNDED to recents for 1-2 minutes — the delayed
     * door ran the full DEEP site-data diet and the logins-adjacent
     * stores went with it). The matrix:
     *   destroy (isFinishing-gated in the caller) — deep rides the pref;
     *   user    — deep rides the pref (an explicit sweep is a user act);
     *   update  — deep rides the pref (the installer close-out);
     *   delayed — deep=0 ALWAYS: a cache-subtree sweep ONLY, and the
     *             door itself waits 10 minutes of backgrounding (the
     *             BrowserActivity cadence). Merely switching apps can
     *             never again touch site data; the ~20 MB promise still
     *             holds at true close (destroy/user/update + the startup
     *             sweep + the pending-exit finisher are unchanged).
     * The door rides the diag line so the field can see which door
     * fired. The startup sweep and the pending-exit finisher are
     * UNCHANGED — the ~20 MB promise still holds at true close.
     */
    @JvmStatic
    @JvmOverloads
    fun exit(app: Context, door: String = "destroy") {
        val ctx = app.applicationContext
        // v1.4.31 — the exit sweep is UNBOUNDED (the ~20 MB promise is
        // measured at true close; the budget is a mid-session guard only)
        // v1.4.37-beta21 (P4, serial audit) — THE BUDGET VOID: this used to
        // reset visitLeft BEFORE the running check, so a busy exit path
        // (an audit in flight) both VOIDED that audit's 60k-file budget
        // AND silently dropped the exit sweep — now the reset happens
        // only when the sweep actually runs, and a busy exit leaves the
        // start marker so the NEXT session's completePendingExit finishes
        // the diet (the deferred sweep, no new machinery).
        synchronized(this) {
            if (running) {
                try { markExit(ctx, started = true) } catch (_: Throwable) {}
                return
            }
            running = true
        }
        visitLeft = Long.MAX_VALUE
        Thread({
            try {
                markExit(ctx, started = true)
                val dirs = cacheDirs(ctx)
                val before = sizeOf(dirs)
                var freedCache = emptyAll(dirs)
                var freedExt = 0L
                var freedSite = 0L
                var freedInc = 0L
                var freedFav = 0L
                // the app's own cacheDir is cache by definition (temp
                // captures, scratch files, AND v1.3.79: the on-demand OCR
                // models moved here from filesDir — re-downloadable by
                // construction, which is what "cache" means in the
                // storage law's arithmetic) — its CONTENTS go too, and so
                // does the app-specific EXTERNAL cache dir
                var freedAppCache = 0L
                try {
                    val cd = ctx.cacheDir
                    if (cd.isDirectory) freedAppCache += emptyAll(listOf(cd))
                } catch (_: Throwable) {}
                try {
                    val ed = ctx.externalCacheDir
                    if (ed != null && ed.isDirectory) freedExt += emptyAll(listOf(ed))
                } catch (_: Throwable) {}
                // v1.4.37-beta109 (P4.3/P4.1) — incognito dirs and the favicon
                // budget are part of every exit sweep; both name their freed bytes.
                try { freedInc = IncognitoWipe.wipe(ctx) } catch (_: Throwable) {}
                try { freedFav = FaviconStore.sweepOverBudget(ctx) } catch (_: Throwable) {}
                // v1.4.37-beta117 (P1.1, zai-1) — THE AT-REST FILTERS SWEEP IS
                // REVERTED (the PRIME LAW: performance is not worth
                // sacrificing). beta116's once-per-20h evict of the downloaded
                // lists here cost the owner a 6-minute first load on every cold
                // launch after an exit (the next start fell to the 4,174-rule
                // asset floor and re-downloaded 15 MB in front of the nav). The
                // lists persist at rest again; only the explicit Clean door
                // (convergeSync) may evict them, and only when over budget.
                // v1.3.79 — THE SITE-DATA DIET (toggle-gated, default ON);
                // v1.3.86 — LOGIN PRESERVATION: Local Storage survives
                // unless it is the grower (see LOCAL_STORAGE_KEEP_BYTES);
                // IndexedDB / Service Worker / File System / Session
                // Storage / legacy databases always go.
                // v1.4.33 — THE DOOR/DEEP MATRIX: the delayed door is the
                // cache-subtree sweep ONLY (deep=0) — merely backgrounding
                // to recents must never run the site-data diet; the deep
                // diet rides destroy/user/update alone.
                var deep = false
                try {
                    if (door == "delayed") {
                        deep = false
                    } else if (Prefs.get(ctx).deepCleanExit()) {
                        deep = true
                        val lsDirs = localStorageDirs(ctx)
                        val lsSize = sizeOf(lsDirs)
                        val keepLs = lsSize < LOCAL_STORAGE_KEEP_BYTES
                        if (!keepLs) {
                            try {
                                // the proper API first (clean LevelDB shutdown
                                // semantics); the physical sweep below catches
                                // whatever the async delete leaves behind
                                android.webkit.WebStorage.getInstance().deleteAllData()
                            } catch (_: Throwable) {}
                            try { Thread.sleep(250) } catch (_: InterruptedException) {
                                Thread.currentThread().interrupt()
                            }
                        }
                        freedSite += emptyAll(siteDataDirs(ctx, keepLs))
                        if (keepLs) {
                            try {
                                Diag.log(ctx, "cache guard ls-kept " + mb(lsSize)
                                        + "mb (logins)")
                            } catch (_: Throwable) {}
                        }
                    }
                } catch (_: Throwable) {}
                // v1.3.78 — THE EVIDENCE LINE: if the total is still over
                // target the report can now NAME the grower. One diag line
                // with the biggest app_webview children after the sweep
                // (anything the allowlist may never touch deliberately)
                // + the app's own filesDir top items.
                try {
                    val freed = freedCache + freedAppCache + freedExt + freedSite + freedInc + freedFav
                    // v1.4.37-beta109 (P4.4) — HONEST LABELS: freedBy= sums to
                    // freed= exactly; the per-class list is explicitly FOUND
                    // (what remains after the sweep), never a fake freed list.
                    Diag.log(ctx, "cache guard exit door=" + door + " " +
                            mb(before) + "mb freed=" + mb(freed) + "mb" +
                            " freedBy=cache:" + mb(freedCache) + "mb,appcache:" + mb(freedAppCache)
                            + "mb,extcache:" + mb(freedExt) + "mb,site:" + mb(freedSite)
                            + "mb,incognito:" + mb(freedInc) + "mb,favicons:" + mb(freedFav) + "mb" +
                            (if (deep) " deep=1"
                             else if (door == "delayed") " deep=0" else "") +
                            " found=" + breakdown(ctx).removePrefix(" | "))
                } catch (_: Throwable) {}
                markExit(ctx, started = false)
            } catch (_: Throwable) {
                // a cache trim must never crash the browser
            } finally {
                running = false
            }
        }, "bolt-cache-exit").start()
    }

    /** v1.3.79 — the interrupted-sweep markers. exit() writes the "start"
     *  marker first and the "done" marker last; a cold start that finds
     *  start-without-done finishes the diet (the process died mid-sweep). */
    private fun markExit(ctx: Context, started: Boolean) {
        try {
            // v1.4.37-beta21 (P4, serial audit) — THE STALE-DONE CLEAR: the
            // done marker from the FIRST completed sweep used to live
            // forever, so every later session's `started` write left it
            // beside the new start marker — an interrupted exit then read
            // start-AND-done as "not pending" and the interrupted deep
            // diet was silently skipped forever. A sweep's start clears
            // the previous done.
            if (started) File(ctx.filesDir, ".boltexit-done").delete()
            val f = File(ctx.filesDir, if (started) ".boltexit-start" else ".boltexit-done")
            f.writeText(if (started) "s" else "d")
            if (!started) File(ctx.filesDir, ".boltexit-start").delete()
        } catch (_: Throwable) {}
    }

    /** true when a previous session's exit sweep was interrupted by process
     *  death (start marker without done) — the cold start asks once, before
     *  any tab WebView exists. */
    @JvmStatic
    fun pendingExit(ctx: Context): Boolean = try {
        File(ctx.filesDir, ".boltexit-start").exists() &&
                !File(ctx.filesDir, ".boltexit-done").exists()
    } catch (_: Throwable) { false }

    /** the interrupted-sweep finisher: no cache work (the startup check
     *  owns caches), ONLY the site-data diet + markers. */
    @JvmStatic
    fun completePendingExit(app: Context) {
        val ctx = app.applicationContext
        if (!pendingExit(ctx)) return
        visitLeft = Long.MAX_VALUE
        Thread({
            try {
                try {
                    if (Prefs.get(ctx).deepCleanExit()) {
                        // v1.3.86 — the same login-preserving budget as exit()
                        val keepLs = sizeOf(localStorageDirs(ctx)) < LOCAL_STORAGE_KEEP_BYTES
                        if (!keepLs) {
                            try { android.webkit.WebStorage.getInstance().deleteAllData() } catch (_: Throwable) {}
                        }
                        val freed = emptyAll(siteDataDirs(ctx, keepLs))
                        Diag.log(ctx, "cache guard resume-deep freed=" + mb(freed) + "mb"
                                + (if (keepLs) " ls-kept (logins)" else ""))
                    }
                } catch (_: Throwable) {}
                markExit(ctx, started = false)
            } catch (_: Throwable) {
            } finally {
            }
        }, "bolt-cache-resume").start()
    }

    /** every SITE-DATA directory that exists (the deep-clean delete set,
     *  across every app_webview* root and both on-disk layouts).
     *  v1.3.86: keepLocalStorage=true excludes the Local Storage trees —
     *  the login-preservation budget decided the caller keeps them. */
    private fun siteDataDirs(ctx: Context, keepLocalStorage: Boolean = false): List<File> {
        val out = ArrayList<File>()
        val dataDir = try {
            ctx.applicationInfo.dataDir
        } catch (_: Throwable) { null } ?: return out
        val roots = File(dataDir).listFiles() ?: return out
        for (root in roots) {
            val rn = root.name
            if (!root.isDirectory) continue
            if (!(rn == "app_webview" || rn.startsWith("app_webview_"))) continue
            for (profile in profileDirs(root)) {
                for (sub in SITE_DATA) {
                    if (keepLocalStorage && sub == "Local Storage") continue
                    val d = File(profile, sub)
                    // v1.4.37-beta117 (P4.2, zai-2): the Chromium DB names
                    // may be FILES at the profile root ("Visited Links" is,
                    // "Top Sites"/the predictor are on this class) — the
                    // diet admits both shapes (zai-1's BLOCK: a
                    // directories-only check made the names a no-op).
                    if (d.isDirectory) out.add(d)
                    else if (d.isFile) out.add(d)
                }
                // v1.4.37-beta117 (P4.2): "Visited Links" is budget-gated
                // (the Local Storage precedent — the :visited feel cost is
                // named in the sheet; only a GROWN table joins the diet)
                try {
                    val vl = File(profile, "Visited Links")
                    if (vl.isFile && vl.length() >= VISITED_LINKS_KEEP_BYTES) out.add(vl)
                } catch (_: Throwable) {}
            }
        }
        return out
    }

    /** the Local Storage trees alone (the v1.3.86 budget's measurer). */
    private fun localStorageDirs(ctx: Context): List<File> {
        val out = ArrayList<File>()
        try {
            val dataDir = ctx.applicationInfo.dataDir ?: return out
            val roots = File(dataDir).listFiles() ?: return out
            for (root in roots) {
                if (!root.isDirectory) continue
                if (!(root.name == "app_webview" || root.name.startsWith("app_webview_"))) continue
                for (profile in profileDirs(root)) {
                    val d = File(profile, "Local Storage")
                    if (d.isDirectory) out.add(d)
                }
            }
        } catch (_: Throwable) {}
        return out
    }

    /** v1.3.78 — the biggest on-disk children, for the field's eyes:
     *  ` | wv:Local Storage=12mb IndexedDB=8mb` + ` | files:ocrfast=9mb`.
     *  Read-only; nothing is deleted by this walk. */
    private fun breakdown(ctx: Context): String {
        return try {
            val dataDir = ctx.applicationInfo.dataDir ?: return ""
            val parts = ArrayList<String>()
            val wvRoots = File(dataDir).listFiles()?.filter {
                it.isDirectory && (it.name == "app_webview" || it.name.startsWith("app_webview_"))
            } ?: emptyList()
            val kidSizes = HashMap<String, Long>()
            for (root in wvRoots) {
                val cs = root.listFiles() ?: continue
                for (c in cs) {
                    val key = if (c.isDirectory) c.name else "(files)"
                    kidSizes[key] = (kidSizes[key] ?: 0L) + du(c)
                }
                // v1.4.37-beta105 (P3): the named container profiles' children
                // ride the breakdown too ("Profile 7/Cache=41mb" names the
                // grower) — Default's as before
                for (profile in profileDirs(root)) {
                    if (!profile.isDirectory || profile == root) continue
                    val dcs = profile.listFiles() ?: continue
                    for (c in dcs) {
                        val key = profile.name + "/" + c.name
                        kidSizes[key] = (kidSizes[key] ?: 0L) + du(c)
                    }
                }
            }
            kidSizes.entries.filter { it.value > 1048576L }
                .sortedByDescending { it.value }.take(6)
                .forEach { parts.add(it.key.substring(0, minOf(22, it.key.length)) +
                        "=" + mb(it.value) + "mb") }
            val sb = StringBuilder()
            if (parts.isNotEmpty()) sb.append(" | wv:").append(parts.joinToString(" "))
            // v1.3.79: the whole filesDir, top-3 children — any grower gets
            // named, not just the (now-relocated) OCR models
            try {
                val fk = HashMap<String, Long>()
                val fs = ctx.filesDir.listFiles() ?: emptyArray()
                for (f in fs) fk[f.name] = du(f)
                fk.entries.filter { it.value > 1048576L }
                        .sortedByDescending { it.value }.take(3)
                        .forEach { sb.append(" | files:").append(it.key.substring(0, minOf(14, it.key.length)))
                                .append("=").append(mb(it.value)).append("mb") }
            } catch (_: Throwable) {}
            // and the app's own cacheDir (should read ~0 after the sweep)
            try {
                val cd = du(ctx.cacheDir)
                if (cd > 1048576L) sb.append(" | cache:").append(mb(cd)).append("mb")
            } catch (_: Throwable) {}
            sb.toString()
        } catch (_: Throwable) { "" }
    }

    /**
     * One guard pass. [startup] = true for the cold-start sweep (full
     * authority, always runs); false for the rate-limited mid-session
     * audit. [web] is ANY live WebView of this app — `clearCache` is an
     * INSTANCE API whose effect is app-global (the whole HTTP cache), so
     * one is as good as another; null (no tabs) skips the API path and
     * leaves the HTTP cache to the next startup sweep. Safe to call from
     * anywhere — the work rides its own thread and the only UI-thread
     * touch is the posted `clearCache`.
     */
    @JvmStatic
    @JvmOverloads
    fun check(app: Context, startup: Boolean, web: WebView? = null) {
        val ctx = app.applicationContext
        val now = SystemClock.elapsedRealtime()
        synchronized(this) {
            if (running) return
            if (!startup && lastAuditAt != 0L && now - lastAuditAt < MIN_INTERVAL_MS) return
            lastAuditAt = now
            running = true
        }
        Thread({
            try {
                run(ctx, startup, web)
            } catch (_: Throwable) {
                // a cache trim must never crash the browser
            } finally {
                running = false
            }
        }, "bolt-cache-guard").start()
    }

    /** v1.4.37-beta116 (P1, zai-B) — THE CLEAN DOOR'S CONVERGENCE PASS: run
     *  the FULL budget pass (the round-1 pressure + the data-axis ladder +
     *  the escalation) INLINE on the caller's worker thread — no 5-minute
     *  throttle, no thread of its own — so the budget sheet's "Clean now"
     *  actually converges Data against evictTo (the beta115 door ran only
     *  the exit sweep: three taps freed 7 MB of appcache once and Data
     *  never moved, 77.74 -> 77.73). Call exit() AFTER this returns so the
     *  sweep is not deferred by this pass holding `running`. Returns false
     *  when an audit is already in flight (the door says so in the diag;
     *  exit() still runs with its own deferral semantics). */
    @JvmStatic
    fun convergeSync(app: Context): Boolean {
        val ctx = app.applicationContext
        synchronized(this) {
            if (running) {
                try { Diag.log(ctx, "storage budget clean busy=1") } catch (_: Throwable) {}
                return false
            }
            running = true
        }
        try {
            run(ctx, false, null, true)
        } catch (_: Throwable) {
            // a cache trim must never crash the caller
        } finally {
            running = false
        }
        return true
    }

    private fun run(ctx: Context, startup: Boolean, web: WebView?, user: Boolean = false) {
        // v1.4.31 — the file-visit budget: mid-session passes are bounded,
        // the startup sweep is not (see FILE_BUDGET)
        visitLeft = if (startup) Long.MAX_VALUE else FILE_BUDGET
        val dirs = cacheDirs(ctx)
        val before = sizeOf(dirs)
        if (before < SOFT) {
            if (startup) try {
                Diag.log(ctx, "cache guard ok " + mb(before))
            } catch (_: Throwable) {}
            // v1.4.37-beta105 (P3): a small cache total can still hide a data
            // dir over budget (site data)
            budgetPass(ctx, startup, web, user)
            return
        }
        if (startup) {
            // no renderer is alive at cold start (BrowserActivity calls this
            // right after destroyStaleWebViews): every cache file is dead —
            // delete the CONTENTS, the directories themselves stay. Every
            // one of these rebuilds on demand; that is what cache means.
            val freed = emptyAll(dirsOf(dirs, STARTUP_SET))
            Diag.log(ctx, "cache guard start " + mb(before) + "mb freed=" + mb(freed) + "mb")
            // v1.4.37-beta105 (P3): the budget is judged AFTER the sweep too
            // (site data may still hold the data dir over 200 MB)
            budgetPass(ctx, startup, web, user)
            return
        }
        // v1.4.37-beta115 (P4, zai-B) — THE ROLLING CAP OWNS THE HTTP CACHE
        // MID-SESSION: oldest-first to the 12MB cap ACROSS BOTH STORES
        // (the beta115 field corpse: the open profile's cache grew
        // 33 -> 43 MB during use while every guard walked app_webview*
        // only — the API path below fired all-or-nothing at best, and
        // never in the owner's log window). The v1.3.77 API path
        // (clearCache(true) — an INSTANCE method with an app-global
        // effect; one WebView of the app is as good as any other)
        // becomes the FALLBACK: it fires only when the rolling cap alone
        // cannot bring the cache class under SOFT (a dead/detached
        // instance falls back to the startup sweep's ownership).
        val capFreed = try { capHttpCaches(ctx) } catch (_: Throwable) { 0L }
        val cacheLeft = try {
            sizeOf(dirsOf(dirs, arrayOf("Cache", "HTTP Cache")))
        } catch (_: Throwable) { before }
        var apiFired = 0
        if (cacheLeft >= SOFT) {
            apiFired = 1
            main.post {
                try {
                    web?.clearCache(true)
                } catch (_: Throwable) {
                    // a dead/detached instance — the startup sweep owns the case
                }
            }
        }
        // v1.3.77: the renderer-tolerant subtrees sweep at SOFT now (the
        // SW caches are Facebook's biggest silent grower — waiting for
        // 300 MB was waiting forever); the Code Cache joins at HARD
        var freed = emptyAll(dirsOf(dirs, MID_SET))
        if (before >= HARD) {
            freed += emptyAll(dirsOf(dirs, HARD_SET))
        }
        Diag.log(ctx, "cache guard trim " + mb(before) + "mb api=" + apiFired
                + " cap=" + mb(capFreed) + "mb"
                + (if (freed > 0) " freed=" + mb(freed) + "mb" else ""))
        if (freed > 12L * 1024 * 1024) {
            main.post {
                try {
                    Fx.toast(ctx, "Trimmed " + mb(freed) + " MB of temporary cache")
                } catch (_: Throwable) {}
            }
        }
        // v1.4.37-beta105 (P3): the open CONTAINER profiles' HTTP caches too
        // (clearCache is per profile; the single `web` above is the default
        // profile's) + the app-data budget
        clearOpenContainerCaches(openProfiles(ctx, live = true))
        budgetPass(ctx, startup, web, user)
    }

    // ---------------------------------------------------------------- v1.4.37-beta105 (P3)

    /** every profile dir under a WebView root: "Default", the root itself
     *  (the legacy flat layout) and every named container profile. */
    private fun profileDirs(root: File): List<File> {
        val out = ArrayList<File>()
        out.add(File(root, "Default"))
        out.add(root)
        try {
            val cs = root.listFiles() ?: return out
            for (c in cs) if (c.isDirectory && PROFILE_DIR.matches(c.name)) out.add(c)
        } catch (_: Throwable) {}
        return out
    }

    /** the container profile names live tabs ride ([live] = only tabs whose
     *  WebView is built — their profile has a renderer). Never builds the
     *  TabManager (peek). */
    private fun openProfiles(ctx: Context, live: Boolean): HashSet<String> {
        val out = HashSet<String>()
        try {
            val tm = com.bolt.browser.core.TabManager.peek() ?: return out
            val tabs = ArrayList<com.bolt.browser.core.Tab>()
            synchronized(tm.tabs) { tabs.addAll(tm.tabs) }
            for (t in tabs) {
                val n = t.containerProfile ?: continue
                if (!n.startsWith(com.bolt.browser.core.Tab.CONTAINER_PROFILE_PREFIX)) continue
                if (live && t.web == null) continue
                out.add(n)
            }
        } catch (_: Throwable) {}
        return out
    }

    /** the registered dir of every open container profile — a cache dir
     *  under one of these belongs to a profile a renderer is using. With a
     *  live default WebView its "Default" dir rides too. */
    private fun openPaths(ctx: Context, web: WebView?): HashSet<String> {
        val out = HashSet<String>()
        for (n in openProfiles(ctx, live = true)) {
            try {
                val d = com.bolt.browser.core.Tab.containerProfileDir(ctx, n)
                if (d != null) out.add(d.absolutePath + File.separator)
            } catch (_: Throwable) {}
        }
        if (web != null) {
            try {
                val dataDir = ctx.applicationInfo.dataDir ?: return out
                for (root in File(dataDir).listFiles() ?: emptyArray()) {
                    if (!root.isDirectory) continue
                    if (!(root.name == "app_webview" || root.name.startsWith("app_webview_"))) continue
                    out.add(File(root, "Default").absolutePath + File.separator)
                }
            } catch (_: Throwable) {}
        }
        return out
    }

    /** v1.4.37-beta105 (P3) — clearCache(true) on every OPEN container
     *  WebView (the API is per profile; posted to main — the instance law). */
    private fun clearOpenContainerCaches(open: HashSet<String>) {
        if (open.isEmpty()) return
        try {
            val tm = com.bolt.browser.core.TabManager.peek() ?: return
            val webs = ArrayList<WebView>()
            synchronized(tm.tabs) {
                for (t in tm.tabs) {
                    val w = t.web
                    if (w != null && open.contains(t.containerProfile)) webs.add(w)
                }
            }
            if (webs.isEmpty()) return
            main.post {
                for (w in webs) try { w.clearCache(true) } catch (_: Throwable) {}
            }
        } catch (_: Throwable) {}
    }

    /** the profile a cache dir belongs to: an OPEN profile's registered
     *  path, or the "<root>/<profile dir>/" prefix of a not-open named
     *  profile; null = the legacy flat layout or the not-open Default. (The
     *  brief's "50 MB per profile (or less)" needs no ceiling of its own:
     *  the shared SOFT/HARD budget — 24/40 MB for ALL profiles together —
     *  is the "or less".) */
    private fun profileKey(d: File, open: HashSet<String>): String? {
        val p = d.absolutePath
        for (o in open) if (p.startsWith(o)) return o
        val par = d.parentFile ?: return null
        return if (PROFILE_DIR.matches(par.name)) par.absolutePath + File.separator else null
    }

    /** v1.4.37-beta105 (P3) — THE APP-DATA BUDGET pass (see DATA_BUDGET).
     *  Mid-session the walk rides the pass's file budget — an exhausted
     *  budget cannot judge the total and the pass stays silent (the
     *  startup pass is unbounded and exact). */
    private fun budgetPass(ctx: Context, startup: Boolean, web: WebView?, user: Boolean = false) {
        try {
            // v1.4.37-beta115 (P4, zai-B) — THE ROLLING CAP FIRST, ALWAYS:
            // the budget below judges `data` which EXCLUDES the cache class,
            // so the http cache can NEVER be caught by the evictTo logic —
            // and the beta114 model-aware skip (round 2) must never be able
            // to freeze it either. Every path into budgetPass (startup,
            // onResume, the 3-minute foreground loop, the mid-session run)
            // caps the http cache before anything else; the model skip
            // below only guards the round-2 escalation, and keep=voiceModels
            // protects the voiceModels class alone.
            try { capHttpCaches(ctx) } catch (_: Throwable) {}
            // v1.4.37-beta106 (P1.2) — THE TRUE MEASUREMENT. beta105 summed
            // File.length() over the WHOLE data dir (cache/ and code_cache/
            // included): 167 "mb" against Android's 185 MB Data — blind to
            // blocks, directory blocks and the external files dir, and
            // counting a class Android does not. StorageTruth measures the
            // way installd does (bounded, 300 ms).
            val before = StorageTruth.measure(ctx, 300L)
            val total = before.data
            val evictToMb = try { com.bolt.browser.util.Prefs.get(ctx).storageEvictMb() }
                            catch (_: Throwable) { EVICT_TO_DEFAULT_MB }
            val evictTo = evictToMb * 1024 * 1024
            val warnAt = evictTo + WARN_ABOVE_MB * 1024 * 1024
            val unit = " blocks=1 evictTo=" + evictToMb + "mb warn=" + (warnAt / (1024 * 1024)) + "mb"
            if (total <= evictTo) {
                if (startup) Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=0"
                        + " cache=" + mb(before.cache) + "mb" + unit)
                return
            }
            if (visitLeft <= 0) return
            var evicted = 0L
            var orphans = 0
            var oldestFirst = 0L
            try {
                val r = com.bolt.browser.core.Tab.reclaimOrphanContainerProfiles(ctx)
                orphans = r[0].toInt(); evicted += r[1]
            } catch (_: Throwable) {}
            // v1.4.37-beta107 (P1.3/P3) — the 8 MB filter cap (re-derivable
            // lists go whole; the engine re-reads from the bundled assets).
            // v1.4.37-beta117 (P1.1, zai-1) — THAT DOOR IS CLOSED FOR
            // AUTOMATIC PASSES (the PRIME LAW: performance is not worth
            // sacrificing). The owner's beta116 log: the full ultra/ublock
            // tier holds ~15 MB of lists, permanently over the 8 MB cap, so
            // this round-1 door stripped ALL of them on EVERY automatic
            // budget pass ("filters evict files=12 freedBytes=15167488") and
            // the next start re-downloaded them in front of the first
            // navigation. The bytes are only MEASURED here now; the explicit
            // Clean door (convergeSync -> the ladder's filters rung) is the
            // one evictor. The inactive-container diet below is untouched.
            var filtersKept = 0L
            try {
                filtersKept = com.bolt.browser.adblock.FilterEngine.downloadedListsBytes(ctx)
            } catch (_: Throwable) {}
            // and the inactive-container diet (kept=1 profiles' caches)
            try {
                val t = com.bolt.browser.core.Tab.trimSavedContainerCaches(ctx)
                evicted += t[1]
            } catch (_: Throwable) {}
            val open = openPaths(ctx, web)
            // not-open = the flat layout / an open-less Default (key null) OR a named
            // profile no renderer holds (a key not in the open set)
            val dormant = dirsOf(cacheDirs(ctx), STARTUP_SET)
                    .filter { profileKey(it, open)?.let { it in open } != true }
            // v1.4.37-beta106 (P1.5) — OLDEST FIRST: the not-open profiles'
            // HTTP caches give up their oldest entries before anything is
            // emptied whole (a rolling cap keeps the newest pages fast)
            for (d in dormant) {
                if (d.name == "Cache") oldestFirst += trimHttpCacheOldestFirst(d, TRIM_KEEP)
            }
            evicted += oldestFirst
            var afterSnap = StorageTruth.measure(ctx, 300L)
            // v1.4.37-beta116 (P1, zai-B) — THE DATA-AXIS CONVERGENCE
            // LADDER. The beta114 skip gate froze ALL eviction whenever the
            // kept model alone held the total over the target (the owner's
            // three-clean log: biggest=voiceModels keep=voiceModels skip=1
            // evicted=0mb — twice), and the old round 2 freed almost
            // nothing on the DATA axis anyway: its levers (dormant
            // whole-empty, open-cache clear, clearCache) are cache-CLASS,
            // which StorageTruth's `data` excludes. THE LAW NOW: a kept
            // [U] class protects ONLY itself; every [C] data class still
            // gives, least-harm-first, until the budget is met or [C] is
            // exhausted:
            //   rung 1: snapshots (tab-switcher thumbs — re-captured on use)
            //   rung 2: favicons (pure cache — re-fetched as you browse)
            //   rung 3: the downloaded filter legs OLDEST-FIRST (the
            //           bundled assets serve the moment a file is gone;
            //           fetchMissingAsync refetches, one coalesced parse)
            //   rung 4: the beta114 escalation (dormant whole-empty + the
            //           open-cache clear — mostly cache-axis, kept for the
            //           TOTAL; still gated so a kept model never thrashes
            //           the live session for a target it cannot reach)
            // After the ladder the honest kept-remainder state: still over
            // + the non-kept data under evictTo = only kept user data
            // remains — the diag names it; skip=1 is retired.
            var keptFloor = 0L
            var snapsFreed = 0L
            var favsFreed = 0L
            var listsFreed = 0L
            // v1.4.37-beta117 (P1.3/1.4, zai-1) — THE PRIME LAW NARROWS THE
            // LADDER TO THE EXPLICIT CLEAN DOOR. beta116 ran these data-class
            // rungs on EVERY automatic pass; with the voice archive keeping
            // the total over the target (remainder=kept) that evicted for
            // nothing — the favicon store was held at 36 KB and the snap disk
            // at 1 file (the owner: favicons and snapshots gone, first loads
            // slow). Automatic passes never buy budget with browsing feel;
            // `user` is true only through convergeSync (the Clean doors).
            if (user && afterSnap.data > evictTo) {
                val est = { afterSnap.data - snapsFreed - favsFreed - listsFreed }
                try {
                    snapsFreed = com.bolt.browser.util.SwitchSnapDisk.clearAll(
                            File(Prefs.get(ctx).filesDir(), "switch_snaps"))
                } catch (_: Throwable) {}
                if (est() > evictTo)
                    try { favsFreed = com.bolt.browser.util.FaviconStore.clearAll(ctx) }
                    catch (_: Throwable) {}
                if (est() > evictTo)
                    try {
                        listsFreed = com.bolt.browser.adblock.FilterEngine
                                .evictDownloadedListsOldestFirst(ctx, est() - evictTo)
                    } catch (_: Throwable) {}
                if (snapsFreed + favsFreed + listsFreed > 0L)
                    afterSnap = StorageTruth.measure(ctx, 300L)
            }
            if (afterSnap.data > evictTo) {
                // the Snap's categories are the EXPANDED names (the @
                // markers expand in StorageTruth — CATEGORIES carries
                // "voiceModels", and biggest() answers the same key)
                keptFloor = try { afterSnap.cat["voiceModels"] ?: 0L } catch (_: Throwable) { 0L }
                if (afterSnap.data - keptFloor > evictTo) {
                    evicted += emptyAll(dormant)
                    clearOpenContainerCaches(openProfiles(ctx, live = true))
                    if (web != null) main.post { try { web.clearCache(true) } catch (_: Throwable) {} }
                    afterSnap = StorageTruth.measure(ctx, 300L)
                }
            }
            val after = afterSnap.data
            Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=1 evicted=" +
                    mb(evicted) + "mb after=" + mb(after) + "mb orphans=" + orphans +
                    " dormant=" + dormant.size + " open=" + open.size +
                    " overAfter=" + (if (after > evictTo) 1 else 0) +
                    " cache=" + mb(before.cache) + "mb oldestFirst=" + mb(oldestFirst) + "mb" +
                    // v1.4.37-beta117 (P1.1, zai-1): the automatic passes MEASURE
                    // the lists and never evict them (the 8 MB cap door is
                    // closed outside the Clean door — see the note above)
                    " filters=" + mb(filtersKept) + "mb filtersCap=auto-off" +
                    // v1.4.37-beta117 (zai-1): the ladder token names itself only
                    // when the explicit Clean door ran it; automatic passes say so.
                    (if (user) " ladder=snaps:" + (snapsFreed / 1024) + "kb,favicons:" + (favsFreed / 1024)
                            + "kb,filters:" + (listsFreed / 1024) + "kb"
                     else " ladder=auto-off") +
                    " biggest=" + biggest(afterSnap) +
                    (if (keptFloor > 0 && after > evictTo) " keep=voiceModels" else "") +
                    (if (keptFloor > 0 && after > evictTo && after - keptFloor <= evictTo)
                        " remainder=kept nonKept=" + mb(after - keptFloor) + "mb" else "") +
                    unit +
                    (if (startup) " startup=1" else ""))
            if (after > evictTo && !budgetToasted) {
                budgetToasted = true
                val big = biggest(afterSnap)
                val hard = after >= warnAt
                main.post {
                    try {
                        if (big == "voiceModels") {
                            // v1.4.37-beta108 (P1.5) — NO DEAD-END: the budget
                            // names the hoard AND opens the one row that frees
                            // it (a Toast cannot be tapped; the snackbar can).
                            // The ACTIVE model is never auto-deleted here.
                            val a = com.bolt.browser.BoltApp.currentActivity()
                            val msg = "Voice models use " + mb(afterSnap.cat.getOrElse("voiceModels") { 0L }) + " MB"
                            val open = Runnable {
                                try {
                                    val i = android.content.Intent(ctx, com.bolt.browser.ui.SettingsItemsActivity::class.java)
                                    i.putExtra(com.bolt.browser.ui.DeepSettingsActivity.CAT, "advanced")
                                    i.putExtra("pick", "voice_models")
                                    ctx.startActivity(i)
                                } catch (_: Throwable) {}
                            }
                            var shown = false
                            if (a != null && !a.isFinishing) {
                                try {
                                    Ui.snackbar(a, msg, "Review", open)
                                    shown = true
                                } catch (_: Throwable) {}
                            }
                            if (!shown) Fx.toast(ctx, msg + " — Settings > Voice models to free it")
                            Diag.log(ctx, "storage budget notice=voiceModels bytes=" +
                                    mb(afterSnap.cat.getOrElse("voiceModels") { 0L }) + "mb tap=1")
                        } else {
                            Fx.toast(ctx, "Storage is " + mb(after) + " MB — over the " +
                                    evictToMb + " MB budget" + (if (hard) " (hard warning)" else "") +
                                    ", mostly " + big + ". Close unused container tabs")
                        }
                    } catch (_: Throwable) {}
                }
            }
        } catch (_: Throwable) {}
    }

    /** the category holding the most bytes of a measurement (a class name,
     *  never a path): the line's "who" when site data alone holds the dir
     *  over budget. */
    private fun biggest(snap: StorageTruth.Snap): String {
        var best = "-"
        var bestV = 0L
        for ((k, v) in snap.cat) if (k != "httpCache" && v > bestV) { bestV = v; best = k }
        return best
    }

    /** v1.4.37-beta106 (P1.5) — OLDEST-FIRST eviction of a Simple Cache
     *  directory (Chromium's only disk-cache backend since the blockfile
     *  was removed): entries are file groups named <hash>_0 / _1 / _s.
     *  Whole groups go, oldest first, until the dir is under [target]; the
     *  index and any file it cannot group are untouched. Returns the bytes
     *  removed. */
    /** v1.4.37-beta115 (P4, zai-B) — THE ROLLING CAP PASS: every "Cache" /
     *  "HTTP Cache" dir across BOTH stores, entry groups pooled and sorted
     *  OLDEST-FIRST GLOBALLY (a cold entry in the open profile loses its
     *  place to a hot one in a dormant profile — age is the only rank), the
     *  oldest groups deleted until the POOL is under [HTTP_CACHE_CAP]. Runs
     *  on every guard pass (startup, onResume, the 3-minute foreground
     *  loop, the budget pass) — BEFORE the budget's model-aware skip, so
     *  NOTHING can freeze it. Returns the bytes freed. */
    fun capHttpCaches(ctx: Context): Long {
        try {
            val dirs = dirsOf(cacheDirs(ctx), arrayOf("Cache", "HTTP Cache"))
            if (dirs.isEmpty()) return 0L
            class Grp(val dir: File, val key: String, var bytes: Long, var at: Long,
                      val files: MutableList<File>)
            val groups = ArrayList<Grp>()
            var total = 0L
            for (d in dirs) {
                val files = d.listFiles() ?: continue
                val byKey = HashMap<String, Grp>()
                for (f in files) {
                    if (!f.isFile) continue
                    val nm = f.name
                    val i = nm.lastIndexOf('_')
                    if (i < 8) continue                      // the index, a stray file
                    val g = byKey.getOrPut(nm.substring(0, i)) {
                        Grp(d, nm.substring(0, i), 0L, 0L, ArrayList()) }
                    val len = f.length()
                    g.bytes += len
                    g.at = maxOf(g.at, f.lastModified())
                    g.files.add(f)
                    total += len
                }
                groups.addAll(byKey.values)
            }
            if (total <= HTTP_CACHE_CAP) return 0L
            var left = total
            var freed = 0L
            for (g in groups.sortedBy { it.at }) {
                if (left <= HTTP_CACHE_CAP) break
                for (f in g.files) {
                    val len = f.length()
                    if (f.delete()) { freed += len; left -= len }
                }
            }
            if (freed > 0L) try {
                Diag.log(ctx, "httpcache cap total=" + mb(total) + "mb freed="
                        + mb(freed) + "mb left=" + mb(left) + "mb dirs=" + dirs.size)
            } catch (_: Throwable) {}
            return freed
        } catch (_: Throwable) { return 0L }
    }

    fun trimHttpCacheOldestFirst(dir: File, target: Long): Long {
        try {
            val files = dir.listFiles() ?: return 0L
            class Grp(val key: String, var bytes: Long, var at: Long)
            val groups = HashMap<String, Grp>()
            var total = 0L
            for (f in files) {
                if (!f.isFile) continue
                val nm = f.name
                val i = nm.lastIndexOf('_')
                if (i < 8) continue                      // the index, a stray file
                val key = nm.substring(0, i)
                val g = groups.getOrPut(key) { Grp(key, 0L, 0L) }
                val len = f.length()
                g.bytes += len
                g.at = maxOf(g.at, f.lastModified())
                total += len
            }
            if (total <= target) return 0L
            var left = total
            var freed = 0L
            for (g in groups.values.sortedBy { it.at }) {
                if (left <= target) break
                for (f in files) {
                    val nm = f.name
                    val i = nm.lastIndexOf('_')
                    if (i < 8 || nm.substring(0, i) != g.key || !f.isFile) continue
                    val len = f.length()
                    if (f.delete()) { freed += len; left -= len }
                }
            }
            return freed
        } catch (_: Throwable) { return 0L }
    }

    /** every allowlisted cache directory that exists, across every
     *  `app_webview*` root and both on-disk layouts (modern `<root>/Default/
     *  <sub>` and legacy flat `<root>/<sub>`) and — v1.4.37-beta105 (P3) —
     *  every named container profile (`<root>/Profile <n>`): profileDirs. */
    private fun cacheDirs(ctx: Context): List<File> {
        val out = ArrayList<File>()
        val dataDir = try {
            ctx.applicationInfo.dataDir
        } catch (_: Throwable) { null } ?: return out
        val roots = File(dataDir).listFiles() ?: return out
        for (root in roots) {
            val rn = root.name
            if (!root.isDirectory) continue
            // v1.4.37-beta115 (P4, zai-B) — THE TOP-LEVEL CACHE STORE JOINS
            // THE WALK. Modern WebView (the owner's 159.0.8154) keeps its
            // HTTP cache INSIDE the app's own cache dirs — <data>/cache/
            // Default/Cache, code_cache/… — NOT under app_webview. The
            // beta115 field log is the corpse: httpCache 33828kb grew to
            // 43252kb during use while EVERY guard walked app_webview* only
            // (~10.5MB there): `before` never crossed SOFT, the mid-session
            // run returned silent, the budget judges `data` which EXCLUDES
            // the cache class — so the single biggest during-use grower had
            // NO guard on it at all. Both stores walk now.
            val isCacheStore = rn == "cache" || rn == "code_cache"
            if (!(isCacheStore || rn == "app_webview" || rn.startsWith("app_webview_"))) continue
            // v1.4.37-beta105 (P3): every named container profile too — the
            // beta104 walk saw Default only, so a container's caches were
            // invisible to every budget here
            for (profile in profileDirs(root)) {
                for (sub in SUBTREES) {
                    val d = File(profile, sub)
                    if (d.isDirectory) out.add(d)
                }
            }
        }
        return out
    }

    /** the subset of [all] whose path ends with one of [set]'s relative
     *  paths (path-suffix match: `…/Default/Cache` matches "Cache" and
     *  `…/Service Worker/CacheStorage` matches its two-segment name) */
    private fun dirsOf(all: List<File>, set: Array<String>): List<File> {
        val out = ArrayList<File>()
        for (d in all) {
            val p = d.absolutePath
            for (s in set) {
                if (p.endsWith(s)) { out.add(d); break }
            }
        }
        return out
    }

    /** total bytes under every dir (missing dirs are free) */
    private fun sizeOf(dirs: List<File>): Long {
        var total = 0L
        for (d in dirs) total += du(d)
        return total
    }

    private fun du(f: File): Long {
        var total = 0L
        try {
            if (visitLeft <= 0) return 0L
            if (f.isFile) {
                visitLeft--
                return f.length()
            }
            val cs = f.listFiles() ?: return 0L
            for (c in cs) total += du(c)
        } catch (_: Throwable) {}
        return total
    }

    /** delete the CONTENTS of each dir (the dir itself stays — Chromium
     *  expects its cache roots to exist); returns bytes removed */
    private fun emptyAll(dirs: List<File>): Long {
        var freed = 0L
        for (d in dirs) {
            // v1.4.37-beta117 (P4.2, zai-2): the list may carry plain FILES
            // (the Chromium DB names — "Top Sites", the predictor, a grown
            // "Visited Links"); a directory empties its CONTENTS, a file
            // IS the store and dies itself.
            if (d.isFile) { freed += rm(d); continue }
            val cs = try { d.listFiles() } catch (_: Throwable) { null } ?: continue
            for (c in cs) freed += rm(c)
        }
        return freed
    }

    /** delete f if possible; returns the bytes actually removed (a file a
     *  live process still holds is skipped, never fatal — it dies at the
     *  next sweep) */
    private fun rm(f: File): Long {
        return try {
            var freed = 0L
            if (visitLeft <= 0) return 0L
            if (f.isDirectory) {
                val cs = f.listFiles()
                if (cs != null) for (c in cs) freed += rm(c)
            }
            try { freed += f.length() } catch (_: Throwable) {}
            visitLeft--
            if (f.delete()) freed else 0L
        } catch (_: Throwable) {
            0L
        }
    }

    private fun mb(b: Long): Long = b / (1024 * 1024)

    /** v1.3.82 — THE FIELD-VISIBLE STORAGE REPORT (Settings → Privacy →
     *  Storage): the storage-law saga ran blind from the field side
     *  ("still 50mb" arrived with no diag line attached, and every
     *  round-trip cost a release). Same read-only walk the exit diag
     *  line uses, plus the numbers Android's own Settings page shows:
     *  the data dir total, the cache portion of it, and the APK. BLOCKING
     *  (a full disk walk) — call from a worker thread, never the UI. */
    @JvmStatic
    fun report(ctx: Context): String {
        return try {
            val app = ctx.applicationContext
            val dataDir = try {
                app.applicationInfo.dataDir
            } catch (_: Throwable) { null }
            val data = dataDir?.let { du(File(it)) } ?: 0L
            val cache = du(app.cacheDir) +
                    (try { app.externalCacheDir?.let { du(it) } ?: 0L } catch (_: Throwable) { 0L })
            val apk = try {
                File(app.applicationInfo.sourceDir).length()
            } catch (_: Throwable) { 0L }
            val sb = StringBuilder()
            sb.append("App data: ").append(mb(data)).append(" MB")
                    .append("  (temporary cache: ").append(mb(cache)).append(" MB)")
                    .append("\nApp code (APK): ").append(mb(apk)).append(" MB")
            val bk = breakdown(app)
            if (bk.isNotEmpty()) sb.append("\n").append(bk.trimStart(' ', '|'))
            sb.append("\n\nData that survives every sweep: cookies + saved " +
                    "logins, Local Storage (login tokens — kept under " +
                    "8 MB), filters, bookmarks/history, saved pages, the " +
                    "custom wallpaper — user data, never deleted here.")
            sb.toString()
        } catch (_: Throwable) {
            "App data: ? (measurement failed)"
        }
    }
}
