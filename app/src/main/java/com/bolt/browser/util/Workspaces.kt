package com.bolt.browser.util

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/**
 * v1.3.40 — WORKSPACES (new code → Kotlin; field task 15: "merge Profiles +
 * Sessions into Chrome-style Workspaces — Study / Entertainment / Work").
 *
 * A workspace is a NAMED SPACE with its own tab set and its own PROFILE
 * RECORD (the login name attached to backups/exports). One space is LIVE at
 * a time: the browser's tab session ALWAYS stays a single session — a
 * switch snapshots the live tabs into the outgoing space, then loads the
 * target space's tabs into the live session. No parallel WebViews, no
 * second process; last-tab recovery (tabs.json) keeps describing exactly
 * one set — the active space's.
 *
 * Storage: workspaces.json = [{name, t, profile, tabs:[<Tab.toJson
 * SHAPES>], groups:[{id,name,color}], active:<idx>}] — the v1.4.37-beta91
 * (P4) FULL-FIDELITY shape: the tabs ride Tab's OWN serializer (the
 * one-serializer law — group/home/tid/pid/ca/lv/op/sw/hist survive a
 * space switch; the old (title,url) pairs dropped them, which ungrouped
 * and de-containerized every restored space), a per-space groups array
 * re-creates the folders (names + colors, ids matching the restored
 * tabs), the active index lands the space on the tab it was left on.
 * MIGRATION: the old [{name,t,profile,tabs:[{title,url}]}] entries load
 * UNCHANGED (a pair-only tab object IS a valid Tab.toJson shape — url +
 * title restore exactly as before, no group/pid/home keys present); the
 * sessions.json migration still runs on first touch; the old files stay
 * on disk untouched as rollback copies. First run with no sessions seeds
 * the field report's trio — Study, Entertainment, Work — plus the
 * implicit default space Personal.
 *
 * Cookie/data isolation is a deliberate ROUND-5 follow-up: this pass swaps
 * tabs and the profile name only.
 */
object Workspaces {

    const val PREF_ENABLED = "workspaces"
    const val PREF_ACTIVE = "activeWorkspace"
    /** v1.4.37-beta110 (P1.3) — the live session's space marker: written
     *  AFTER the target space's tabs are saved to tabs.json; a mismatch at
     *  cold start means the process died mid-switch. */
    const val PREF_LIVE = "liveWorkspace"
    const val DEFAULT_SPACE = "Personal"

    /** v1.4.37-beta110 (P1.3) — persist the LIVE space marker (after the
     *  switch's tm.save wrote tabs.json). */
    @JvmStatic
    fun markLive(c: Context, name: String) {
        try { if (name.isNotEmpty()) Prefs.get(c).set(PREF_LIVE, name) }
        catch (_: Throwable) {}
    }

    /** v1.4.37-beta110 (P1.3) — THE CRASH-RESTORE LAW: cold start honors
     *  the last-active workspace. Normal start (marker == active): no-op.
     *  Crash/kill mid-switch (marker != active): the active space's saved
     *  record is re-applied to the live TabManager (before any WebView is
     *  built), tabs.json re-saved and the honest diag line logged.
     *  Returns 1 when a restore ran, 0 otherwise. Never throws. */
    @JvmStatic
    fun reconcileLive(c: Context): Int {
        try {
            if (com.bolt.browser.core.TabManager.INCOGNITO) return 0
            if (!enabled(c)) return 0
            val p = Prefs.get(c)
            val act = active(c)
            val live = p.s(PREF_LIVE, "")
            if (live.isEmpty()) { p.set(PREF_LIVE, act); return 0 }
            if (live == act) return 0
            val sp = list(c).firstOrNull { it.name == act }
            if (sp == null) { p.set(PREF_LIVE, act); return 0 }
            val tm = com.bolt.browser.core.TabManager.get(c)
            val fresh = ArrayList<com.bolt.browser.core.Tab>()
            for (o in sp.rawTabs) {
                val t = com.bolt.browser.core.Tab()
                val u = o.optString("url", "")
                t.url = u
                t.title = o.optString("title", "")
                t.isHome = o.optBoolean("home", u.isEmpty())
                if (o.has("tid")) { val rt = o.optLong("tid"); if (rt > 0) t.tid = rt }
                if (o.has("group")) t.groupId = o.optLong("group")
                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }
                restoreTabIdentity(o, t)
                if (o.has("ca")) t.createdAt = o.optLong("ca")
                if (o.has("lv")) t.lastVisitedAt = o.optLong("lv")
                if (o.has("op")) { val op = o.optLong("op"); if (op > 0) t.openerTid = op }
                if (o.optBoolean("sw", false)) t.spawnedWithUrl = true
                fresh.add(t)
            }
            if (fresh.isEmpty()) fresh.add(com.bolt.browser.core.Tab())
            synchronized(tm.tabs) {
                tm.tabs.clear()
                tm.tabs.addAll(fresh)
            }
            sp.groups?.let { p.replaceGroups(it) }
            tm.active = if (sp.activeIdx in tm.tabs.indices) sp.activeIdx else tm.tabs.size - 1
            tm.save()
            p.set(PREF_LIVE, act)
            try {
                Diag.log(c, "crash restore workspace=" + act + " tabs=" + tm.tabs.size)
            } catch (_: Throwable) {}
            return 1
        } catch (_: Throwable) { return 0 }
    }

    private fun file(c: Context): File =
            File(Prefs.get(c).filesDir(), "workspaces.json")

    class Space(@JvmField val name: String, @JvmField val at: Long,
                @JvmField val profile: String,
                /** v1.4.37-beta91 (P4) — the tab set rides Tab's OWN
                 *  serializer shape (one-serializer law; the derived [tabs]
                 *  pair view below keeps every legacy reader working). */
                @JvmField val rawTabs: List<org.json.JSONObject>,
                /** the space's OWN groups array (id/name/color) — null on
                 *  legacy (title,url)-pair spaces (no folders to restore). */
                @JvmField val groups: org.json.JSONArray?,
                /** the saved active-tab index (-1 = legacy/unknown → last). */
                @JvmField val activeIdx: Int) {
        val tabs: List<Pair<String, String>>
            get() = rawTabs.map { Pair(it.optString("title"), it.optString("url")) }
        val tabCount: Int get() = rawTabs.size

        /** the LEGACY (title,url)-pair constructor — the migration + the
         *  seeded trio ride it (a pair wraps into a minimal Tab.toJson
         *  shape; no groups, active unknown). */
        constructor(name: String, at: Long, profile: String,
                    tabs: List<Pair<String, String>>) : this(
                name, at, profile,
                tabs.map { org.json.JSONObject().put("title", it.first).put("url", it.second) },
                null, -1)
    }

    @JvmStatic
    fun enabled(c: Context): Boolean = Prefs.get(c).b(PREF_ENABLED, true)

    /** the name of the live space (never empty). */
    @JvmStatic
    fun active(c: Context): String {
        val n = Prefs.get(c).s(PREF_ACTIVE, DEFAULT_SPACE)
        return n.ifEmpty { DEFAULT_SPACE }
    }

    // ---------------------------------------------------------------- read

    @JvmStatic
    fun list(c: Context): List<Space> {
        migrateIfNeeded(c)
        val out = ArrayList<Space>()
        try {
            val arr = Fx.readJsonArray(file(c))
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                out.add(fromJson(o))
            }
        } catch (t: Throwable) { }
        // the active space must always exist as a record; materialize it if
        // a migration produced a list without it (keeps "Personal" real)
        val act = active(c)
        if (out.none { it.name == act }) {
            // v1.4.37-beta91 (P4): the materialized live record rides the
            // FULL snapshot too (Tab.toJson + groups + active — never the
            // lossy pair view)
            out.add(0, Space(act, System.currentTimeMillis(),
                    Prefs.get(c).profileName(), liveTabJsons(c),
                    liveGroups(c), liveActive(c)))
            persist(c, out)
        }
        return out
    }

    private fun fromJson(o: JSONObject): Space {
        // v1.4.37-beta91 (P4) — THE V2 READER: every tab entry rides WHOLE
        // (Tab.toJson's shape — group/home/tid/pid/ca/lv/op/sw/hist all
        // survive); a legacy (title,url) pair entry IS a valid minimal
        // shape, so old workspaces.json files load unchanged (the
        // migration law). A home tab carries home=true (a home entry may
        // have an empty url).
        val raws = ArrayList<JSONObject>()
        val ta = o.optJSONArray("tabs") ?: JSONArray()
        for (j in 0 until ta.length()) {
            val t = ta.optJSONObject(j) ?: continue
            if (t.optString("url").isNotEmpty() || t.optBoolean("home", false)) raws.add(t)
        }
        return Space(o.optString("name"), o.optLong("t"),
                o.optString("profile"), raws,
                o.optJSONArray("groups"), o.optInt("active", -1))
    }

    private fun persist(c: Context, spaces: List<Space>) {
        try {
            val arr = JSONArray()
            for (s in spaces) {
                val o = JSONObject()
                o.put("name", s.name)
                o.put("t", s.at)
                o.put("profile", s.profile)
                val ta = JSONArray()
                for (raw in s.rawTabs) ta.put(raw)
                o.put("tabs", ta)
                o.put("groups", s.groups ?: JSONArray())
                o.put("active", s.activeIdx)
                arr.put(o)
            }
            Fx.writeJsonArray(file(c), arr)
        } catch (t: Throwable) { }
    }

    // ---------------------------------------------------------------- write

    /** upsert a space (by name) with the given tabs/profile.
     *  v1.4.37-beta91 (P4) — the FULL-FIDELITY upsert: the raw Tab.toJson
     *  shapes + the space's groups array + the active index all ride the
     *  record (the one-serializer law). */
    @JvmStatic
    fun save(c: Context, name: String, profile: String,
             rawTabs: List<JSONObject>, groups: JSONArray?, activeIdx: Int): Boolean {
        if (name.isBlank()) return false
        val spaces = ArrayList(list(c))
        var found = false
        for (i in spaces.indices) {
            if (spaces[i].name == name) {
                spaces[i] = Space(name, System.currentTimeMillis(),
                        profile, rawTabs, groups, activeIdx)
                found = true
            }
        }
        if (!found) spaces.add(Space(name, System.currentTimeMillis(),
                profile, rawTabs, groups, activeIdx))
        persist(c, spaces)
        return true
    }

    @JvmStatic
    fun rename(c: Context, old: String, new: String): Boolean {
        if (new.isBlank()) return false
        val spaces = ArrayList(list(c))
        if (spaces.any { it.name == new }) return false   // name taken
        for (i in spaces.indices) {
            if (spaces[i].name == old) {
                // v1.4.37-beta91 (P4): a rename keeps the space's OWN full
                // record (rawTabs + groups + activeIdx — the pair view
                // would have degraded it to (title,url) only)
                spaces[i] = Space(new, spaces[i].at, spaces[i].profile,
                        spaces[i].rawTabs, spaces[i].groups, spaces[i].activeIdx)
            }
        }
        persist(c, spaces)
        if (active(c) == old) {
            // v1.4.37-beta111 (P2) — THE RENAME-MARKER FIX: the live marker
            // follows a rename of the ACTIVE space, so reconcileLive sees
            // live == active on the next cold start and leaves the live
            // tabs alone (the first-cold-start swap is gone). An
            // inactive-space rename never touches the marker. A marker
            // that already names another space (a real mid-switch crash)
            // stays untouched for reconcileLive's honest restore.
            val p = Prefs.get(c)
            val live = p.s(PREF_LIVE, "")
            p.set(PREF_ACTIVE, new)
            if (live.isEmpty() || live == old) p.set(PREF_LIVE, new)
        }
        return true
    }

    @JvmStatic
    fun delete(c: Context, name: String) {
        if (name == active(c)) return           // never delete the live space
        val spaces = ArrayList(list(c)).filter { it.name != name }
        persist(c, spaces)
    }

    /**
     * The switch: snapshot the LIVE TREE into the outgoing space (Tab's own
     * serializer shapes + the live groups array + the live active index —
     * v1.4.37-beta91 (P4)'s full-fidelity law), point the live-space pref at
     * the target, apply the target's profile name, and return the TARGET
     * SPACE (rawTabs + groups + activeIdx) for the caller to load into the
     * (single) live session. The caller owns the TabManager swap. The
     * incognito guard rides the live-snapshot helpers themselves (an
     * incognito process never persists its tabs).
     */
    @JvmStatic
    fun switchTo(c: Context, target: String,
                 liveRaw: List<JSONObject>, liveGroups: JSONArray?,
                 liveActive: Int): Space? {
        val spaces = ArrayList(list(c))
        val act = active(c)
        // 1. the outgoing space keeps the live tree (full fidelity)
        for (i in spaces.indices) {
            if (spaces[i].name == act) {
                spaces[i] = Space(act, System.currentTimeMillis(),
                        spaces[i].profile, liveRaw, liveGroups,
                        liveActive)
            }
        }
        // 2. target becomes the live space
        Prefs.get(c).set(PREF_ACTIVE, target)
        var prof = ""
        var tgt: Space? = null
        for (i in spaces.indices) {
            if (spaces[i].name == target) {
                prof = spaces[i].profile
                tgt = spaces[i]
            }
        }
        persist(c, spaces)
        // 3. the active workspace's profile rides along on backups
        if (prof.isNotEmpty()) Prefs.get(c).set("profileName", prof)
        return tgt
    }

    // ---------------------------------------------------------------- misc

    /** v1.4.37-beta91 (P4) — THE FULL LIVE SNAPSHOT (the switch/save path's
     *  source): EVERY tab through Tab's OWN serializer (groups, container
     *  pids, home tabs, sort stamps, opener chains — the one-serializer
     *  law), under the list monitor. NEVER in the incognito process
     *  (incognito tabs must not leak into a persisted store). */
    @JvmStatic
    fun liveTabJsons(c: Context): List<JSONObject> {
        if (com.bolt.browser.core.TabManager.INCOGNITO) return emptyList()
        val out = ArrayList<JSONObject>()
        try {
            val tm = com.bolt.browser.core.TabManager.get(c)
            synchronized(tm.tabs) {
                for (t in tm.tabs) {
                    // v1.4.37-beta104 (A4): capture the live back-history
                    // before the workspace snapshot, so a switched-out space
                    // keeps its back/forward list.
                    try { if (t.web != null) t.saveHist(t.web) } catch (ignored: Throwable) {}
                    try {
                        val o = t.toJson()
                        if (o.length() > 0) out.add(o)
                    } catch (ignored: Throwable) {}
                }
            }
        } catch (t: Throwable) { }
        return out
    }

    /** v1.4.37-beta104 (A2/A4) — restore the tab's persistent container
     *  profile identity and its back-history blob from a saved JSON shape. */
    @JvmStatic
    fun restoreTabIdentity(o: JSONObject, t: com.bolt.browser.core.Tab) {
        try {
            val cp = o.optString("cpn", "")
            if (cp.startsWith(com.bolt.browser.core.Tab.CONTAINER_PROFILE_PREFIX)
                    && cp.length <= 128) {
                t.containerProfile = cp
            }
            val hb = o.optString("hist", "")
            if (hb.isNotEmpty() && hb.length <= 131072) t.histBlob = hb
        } catch (ignored: Throwable) {}
    }

    /** the live GROUPS array, copied (the snapshot owns a stable record). */
    @JvmStatic
    fun liveGroups(c: Context): org.json.JSONArray {
        val out = org.json.JSONArray()
        try {
            val gs = Prefs.get(c).groups()
            for (i in 0 until gs.length()) out.put(gs.get(i))
        } catch (t: Throwable) { }
        return out
    }

    /** the live active-tab index (-1 in incognito / on any failure). */
    @JvmStatic
    fun liveActive(c: Context): Int {
        if (com.bolt.browser.core.TabManager.INCOGNITO) return -1
        return try { com.bolt.browser.core.TabManager.get(c).active } catch (t: Throwable) { -1 }
    }

    /** the live tab set, http pages only (the same filter Sessions used).
     *  NEVER in the incognito process: incognito tabs must not leak into a
     *  persisted store (TabManager itself never persists them either). */
    @JvmStatic
    fun liveTabs(c: Context): List<Pair<String, String>> {
        if (com.bolt.browser.core.TabManager.INCOGNITO) return emptyList()
        val out = ArrayList<Pair<String, String>>()
        try {
            val tm = com.bolt.browser.core.TabManager.get(c)
            // v1.4.9: the thread law — iteration under the list monitor
            synchronized(tm.tabs) {
                for (t in tm.tabs) {
                    if (t.isHome || t.url.isNullOrEmpty() || !t.url.startsWith("http")) continue
                    out.add(Pair(t.title ?: "", t.url))
                }
            }
        } catch (t: Throwable) { }
        return out
    }

    /** "share as a link list" — same format the session manager used. */
    @JvmStatic
    fun shareText(s: Space): String {
        val sb = StringBuilder(s.name).append(" (").append(s.tabs.size).append(" tabs)\n\n")
        for ((t, u) in s.tabs) sb.append(t.ifEmpty { u }).append("\n").append(u).append("\n\n")
        return sb.toString().trim()
    }

    // ---------------------------------------------------------------- migration

    /**
     * One-shot: v1.3.39 sessions.json → workspaces.json (each saved session
     * becomes a space; the old file is KEPT as the rollback copy). First
     * run with nothing to import seeds Personal + Study / Entertainment /
     * Work. Idempotent: runs only while workspaces.json is absent.
     */
    @JvmStatic
    fun migrateIfNeeded(c: Context) {
        try {
            if (file(c).exists()) return
            val spaces = ArrayList<Space>()
            try {
                val arr = Fx.readJsonArray(
                        File(Prefs.get(c).filesDir(), "sessions.json"))
                for (i in 0 until arr.length()) {
                    val o = arr.optJSONObject(i) ?: continue
                    spaces.add(fromJson(o))
                }
            } catch (t: Throwable) { }
            if (spaces.isEmpty()) {
                // seed the field report's trio + the implicit default
                // (v1.4.37-beta91 P4: the live record seeds FULL-FIDELITY)
                spaces.add(Space(DEFAULT_SPACE, System.currentTimeMillis(),
                        Prefs.get(c).profileName(), liveTabJsons(c),
                        liveGroups(c), liveActive(c)))
                for (n in arrayOf("Study", "Entertainment", "Work")) {
                    spaces.add(Space(n, 0L, "", emptyList()))
                }
            } else if (spaces.none { it.name == active(c) }) {
                // migrated sessions but no active-named space: keep Personal
                // as the live space so nothing gets overwritten by accident
                spaces.add(0, Space(DEFAULT_SPACE, System.currentTimeMillis(),
                        Prefs.get(c).profileName(), liveTabJsons(c),
                        liveGroups(c), liveActive(c)))
            }
            persist(c, spaces)
        } catch (t: Throwable) { }
    }
}
