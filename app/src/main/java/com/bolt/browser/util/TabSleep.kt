package com.bolt.browser.util

import android.content.Context
import android.view.View
import android.view.ViewGroup
import com.bolt.browser.core.Tab
import com.bolt.browser.core.TabManager

/**
 * v1.3.38 — TAB SLEEP / FOCUS MODE (menu item 7 of the round-2 modernization
 * menu; new code → Kotlin per the README language rule).
 *
 * Sleeping a tab DESTROYS its WebView (the renderer's RAM goes back to the
 * system — the point on a 3 GB device) while the Tab keeps url + scroll
 * position + its last thumbnail; selecting the tab rebuilds the WebView,
 * reloads the URL, and scrolls back to where you were.
 *
 * Never sleeps: the active tab, home tabs (a plain View, no renderer),
 * tabs holding/pausing media (the notification must keep reaching them).
 *
 * Triggers: automatic after "sleepAfter" minutes idle (Settings → Tabs,
 * default 30), the "Sleep other tabs" quick action / page-menu row (focus
 * mode), and "Sleep tab" in the switcher's per-tab options.
 */
object TabSleep {

    /** idle minutes before a background tab sleeps; 0 = automatic off. */
    @JvmStatic
    fun minutes(c: Context): Int = Prefs.get(c).i("sleepAfter", 30).coerceAtLeast(0)

    @JvmStatic
    fun canSleep(t: Tab): Boolean {
        return !t.isHome && t.web != null && !t.sleeping
                && !t.holdsMedia && !t.mediaPlaying
    }

    /** main-thread only (view detach + capture). Returns true when slept.
     *  v1.4.21 — HISTORY LIVES: the sleep captures the WebView's
     *  saveState() BEFORE the destroy (sleepState for the warm wake,
     *  histBlob for tabs.json) so the rebuilt view restores its
     *  back/forward list instead of loading t.url onto an empty one —
     *  the "back history lost after tab switch" corpse. */
    @JvmStatic
    fun sleep(t: Tab): Boolean {
        if (!canSleep(t)) return false
        val w = t.web ?: return false
        try { t.capture() } catch (ignored: Throwable) {}
        try { t.sleepScrollY = w.scrollY } catch (ignored: Throwable) {}
        try { t.saveHist(w) } catch (ignored: Throwable) {}
        try {
            (w.parent as? ViewGroup)?.removeView(w)
        } catch (ignored: Throwable) {}
        try { w.destroy() } catch (ignored: Throwable) {}
        t.web = null
        t.sleeping = true
        t.mediaPlaying = false
        t.boostable = false
        return true
    }

    /** focus mode: everything except [keepIndex]. Returns how many slept. */
    @JvmStatic
    fun sleepOthers(c: Context, tm: TabManager, keepIndex: Int): Int {
        var n = 0
        // v1.4.9: the thread law — snapshot under the list monitor, sleep
        // (a WebView teardown) outside it
        val snapshot: List<Tab> = synchronized(tm.tabs) { ArrayList(tm.tabs) }
        for (i in snapshot.indices) {
            if (i == keepIndex) continue
            if (sleep(snapshot[i])) n++
        }
        if (n > 0) tm.scheduleSave()
        return n
    }

    /** the automatic pass — run when the browser resumes. */
    @JvmStatic
    fun sweep(c: Context, tm: TabManager, activeIndex: Int) {
        val min = minutes(c)
        if (min <= 0) return
        val cutoff = System.currentTimeMillis() - min * 60_000L
        var n = 0
        // v1.4.9: the thread law — snapshot under the list monitor, sleep
        // (a WebView teardown) outside it
        val snapshot: List<Tab> = synchronized(tm.tabs) { ArrayList(tm.tabs) }
        for (i in snapshot.indices) {
            if (i == activeIndex) continue
            val t = snapshot[i]
            if (t.lastVisitedAt in 1 until cutoff && canSleep(t)) {
                if (sleep(t)) n++
            }
        }
        if (n > 0) tm.scheduleSave()
    }

    /** v1.4.37-beta39 (P0) — THE STOP-SLEEP LEG (BoltApp's
     * onActivityStopped / startedActivities==0 door: the app left the
     * foreground ENTIRELY): sleep the background tabs whose idle age
     * ALREADY exceeds the user's own sleepAfter window — the same
     * criterion sweep() applies at resume, applied while the app sits
     * backgrounded instead, so the renderers are released BEFORE the OEM
     * killer arrives (a backgrounded Bolt holding live renderers is the
     * top of the kill list). The user's policy governs: sleepAfter=0
     * (automatic off) sleeps nothing here — their choice. Media tabs and
     * the active tab stay awake (canSleep's own law). Main-thread only
     * (the view-detach law; the lifecycle callback delivers there).
     * v1.4.37-beta40 (P0): the FULL-STOP door now also runs the PRESSURE
     * PASS after this leg (see sleepForPressure) — the field's 91-tab
     * corpse: sleepIdleForStop alone left ~85 WebViews resident at the
     * kill moment and lmkd shot the whole process; this leg stays (the
     * user's own window, the beta39 law), the pressure pass completes
     * the survival move over its survivors. */
    @JvmStatic
    fun sleepIdleForStop(c: Context, tm: TabManager): Int {
        val min = minutes(c)
        if (min <= 0) return 0
        val cutoff = System.currentTimeMillis() - min * 60_000L
        var n = 0
        val snapshot: List<Tab> = synchronized(tm.tabs) { ArrayList(tm.tabs) }
        for (i in snapshot.indices) {
            if (i == Math.max(0, tm.active)) continue
            val t = snapshot[i]
            if (t.lastVisitedAt in 1 until cutoff && canSleep(t)) {
                if (sleep(t)) n++
            }
        }
        if (n > 0) tm.scheduleSave()
        return n
    }

    /** v1.4.37-beta40 (P0) — THE PRESSURE PASS (the 91-tab OS
     * memory-kill class: at the full stop sleepIdleForStop had slept
     * only the tabs idle past the user's 30-minute window, so ~85/91
     * WebViews stayed RESIDENT and lmkd shot the whole process — no
     * UNCAUGHT line, rendererGone prioAtExit kills, a cold restart).
     * The pressure law: sleep EVERY sleepable background tab REGARDLESS
     * of idle age (pressure overrides the idle policy), keeping only
     *   the recent 2-4 — by lastVisitedAt among the tabs still AWAKE
     *     (the full-stop door runs the idle-per-policy leg first; this
     *     pass recomputes its keep band over that leg's survivors, so
     *     the beta39 law and the beta40 law compose instead of
     *     colliding; lastVisitedAt=0 = unknown -> treated as NOW, the
     *     trim-pass precedent at BrowserActivity's own table),
     *   the media holders (canSleep's own law — the notification must
     *     reach them; media never yields to the cap),
     *   and the active tab;
     * then cap the live WebView count at ~12 — the recent-keep band
     * shrinks 4 -> 2 while the projected awake set exceeds the cap (a
     * media-heavy session keeps every media tab: its own law wins over
     * the cap, honestly unbudgeted).
     * Main-thread only (view detach + capture — the lifecycle law). */
    @JvmStatic
    @JvmOverloads
    fun sleepForPressure(c: Context, tm: TabManager,
                         keepRecent: Int = 4, cap: Int = 12): Int {
        val snapshot: List<Tab> = synchronized(tm.tabs) { ArrayList(tm.tabs) }
        if (snapshot.size <= 1) return 0
        val active = Math.max(0, tm.active)
        val nowMs = System.currentTimeMillis()
        // the never-sleep set: the active tab + the media holders
        val never = HashSet<Tab>()
        for (i in snapshot.indices) {
            val t = snapshot[i]
            if (i == active) { never.add(t); continue }
            if (t.holdsMedia || t.mediaPlaying) never.add(t)
        }
        // the sleepable background, ranked most-recent-first
        val bg = ArrayList<Tab>()
        for (i in snapshot.indices) {
            val t = snapshot[i]
            if (never.contains(t) || !canSleep(t)) continue
            bg.add(t)
        }
        bg.sortByDescending { if (it.lastVisitedAt > 0) it.lastVisitedAt else nowMs }
        // the cap: shrink the recent-keep band 4 -> 2 while the projected
        // awake set (never-sleep tabs holding a web + the kept band) crosses it
        var keepN = keepRecent.coerceIn(2, 4)
        val neverAwake = never.count { it.web != null }
        while (keepN > 2 && neverAwake + keepN > cap) keepN--
        val keep = HashSet(bg.take(keepN))
        var slept = 0
        for (t in snapshot) {
            if (never.contains(t) || keep.contains(t)) continue
            if (sleep(t)) slept++
        }
        if (slept > 0) tm.scheduleSave()
        return slept
    }

    /** woken in showTab: the rebuilt WebView loads the url; this restores
     *  the reading position once the page finished. */
    @JvmStatic
    fun restoreScroll(t: Tab, w: View) {
        if (!t.sleeping || t.sleepScrollY <= 0) {
            t.sleeping = false
            return
        }
        val y = t.sleepScrollY
        t.sleeping = false
        t.sleepScrollY = 0
        try {
            w.postDelayed({
                try { (w as? android.webkit.WebView)?.scrollTo(0, y) } catch (ignored: Throwable) {}
            }, 350)
        } catch (ignored: Throwable) {}
    }
}
