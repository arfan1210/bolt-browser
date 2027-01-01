package com.bolt.browser.ui

import android.content.Intent
import android.os.Bundle
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.Prefs
import com.bolt.browser.util.Ui

/**
 * v1.4.37-beta83 (P3) — THE PER-SITE DESKTOP MANAGER (none existed: the
 * overrides accumulated from the site menu's "Always desktop" switch +
 * the page-menu row + the quick-settings tile with NO screen to sweep
 * them — the task book's own gap).
 *
 * The SiteDarkActivity shape, one store key over: every host carrying a
 * "desktop" override in sites.json gets a switch row (tap = flip this
 * site — the single-tap law, untouched whenever not selecting), plus:
 *  - Turn all ON / Turn all OFF (the bulk toggles);
 *  - Reset all (header trash — removeSiteKeyAll("desktop"), confirmed);
 *  - THE BATCH LAW (the round's own): header Select + long-press entry,
 *    check marks, SELECT ALL / CLEAR, the bottom bar with the live
 *    count, DELETE with a confirm sheet — removeSiteKey("desktop") per
 *    host: the site returns to the GLOBAL default (the global UA
 *    preset); adblock/dark/zoom on the same host survive.
 *
 * Reached from Appearance ("Desktop sites", beside the per-site dark
 * row). The override's own application paths (Tab.applyUaFor's
 * siteBool(host,"desktop") read + Redirects' desktop-pref guard) are
 * byte-untouched — this screen only manages the store.
 */
class SiteDesktopActivity : BaseListActivity() {

    // build() runs from the BASE onCreate, before this class's own field
    // initializers — lazy, not lateinit
    private val p: Prefs by lazy { Prefs.get(this) }

    // v1.4.37-beta83 (P3) — THE BATCH LAW OPT-IN (the same law the dark
    // screen rides: switch rows keep their single-tap flip)
    override fun batchSelectEnabled(): Boolean = true

    override fun batchNoun(): String = "site overrides"

    override fun onDeleteSelected(keys: MutableList<Any>?) {
        var n = 0
        for (k in keys.orEmpty()) if (k is String && p.removeSiteKey(k, "desktop")) n++
        Fx.toast(this, "Cleared $n override${if (n == 1) "" else "s"} — the global default rides")
        refresh()
    }

    override fun title(): String = "Desktop sites"

    /** a SETTINGS screen: its rows ride the user's browser-settings font
     *  offset (the SiteDark law). */
    override fun settingsFontTree(): Boolean = true

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // header action = Reset all (confirm first)
        actionBtn.setImageResource(R.drawable.ic_trash)
        actionBtn.setOnClickListener { confirmResetAll() }
        // v1.4.37-beta83 (P3) — the batch entry's header door
        addSelectButton()
    }

    override fun build() {
        val rows = ArrayList<Row>()
        val sites = p.siteKeysWith("desktop")

        // ---- bulk actions ----
        val bulk = Row()
        bulk.section = "Bulk"
        rows.add(bulk)
        if (sites.isNotEmpty()) {
            val on = Row().apply {
                icon = R.drawable.ic_desktop
                title = "Turn all ON"
                sub = "Every listed site gets its desktop override switched on"
                click = android.view.View.OnClickListener {
                    for (d in sites) p.setSite(d, "desktop", true)
                    Fx.toast(this@SiteDesktopActivity,
                            "Desktop forced ON for ${sites.size} site${if (sites.size == 1) "" else "s"}")
                    refresh()
                }
                chevron = false
            }
            rows.add(on)
            val off = Row().apply {
                icon = R.drawable.ic_desktop
                title = "Turn all OFF"
                // v1.4.37-beta85 (dec 8): Turn all OFF = THE RESET — every
                // desktop override is REMOVED (removeSiteKey), never written
                // as an explicit false (a lingering false override shadows
                // the global desktop default and defeats the site's own
                // responsive behaviour forever); after the reset the GLOBAL
                // default rules every listed site again.
                sub = "Removes every desktop override — the global default rules again"
                click = android.view.View.OnClickListener {
                    var n = 0
                    for (d in sites) if (p.removeSiteKey(d, "desktop")) n++
                    Fx.toast(this@SiteDesktopActivity,
                            "Desktop override reset for $n site${if (n == 1) "" else "s"} — the default rules")
                    refresh()
                }
                chevron = false
            }
            rows.add(off)
        }

        // ---- the overrides list ----
        if (sites.isEmpty()) {
            val hint = Row().apply {
                icon = R.drawable.ic_info
                title = "No per-site desktop overrides yet"
                sub = "Use the page menu → \"Desktop site\" while on a site and the override lands here"
                click = null
                chevron = false
            }
            rows.add(hint)
            setRows(rows)
            return
        }
        for (d in sites) {
            val r = Row().apply {
                icon = R.drawable.ic_desktop
                title = d
                sub = if (p.siteBool(d, "desktop", false)) "always desktop"
                      else "always mobile"
                key = d   // v1.4.37-beta83 (P3): the batch key
                switchRow = true
                checked = p.siteBool(d, "desktop", false)
                switchChange = android.widget.CompoundButton.OnCheckedChangeListener { _, on ->
                    p.setSite(d, "desktop", on)
                }
                hint = "This site's desktop override (set from the page menu or the site menu). Flip it here; a batch delete returns the site to the global default."
            }
            rows.add(r)
        }
        setRows(rows)
    }

    private fun confirmResetAll() {
        val n = p.siteKeysWith("desktop").size
        if (n == 0) {
            Fx.toast(this, "Nothing to reset")
            return
        }
        Ui.choiceSheet(this, "Remove the desktop override from all $n site${if (n == 1) "" else "s"}?",
                arrayOf("Remove overrides", getString(android.R.string.cancel)), -1) { which ->
            if (which == 0) {
                val done = p.removeSiteKeyAll("desktop")
                Fx.toast(this, "Cleared $done override${if (done == 1) "" else "s"}")
                refresh()
            }
        }
    }

    companion object {
        /** the count badge the linking row shows. */
        @JvmStatic
        fun count(ctx: android.content.Context): Int {
            return try {
                Prefs.get(ctx).siteKeysWith("desktop").size
            } catch (t: Throwable) {
                0
            }
        }

        @JvmStatic
        fun launch(ctx: android.content.Context) {
            try {
                ctx.startActivity(Intent(ctx, SiteDesktopActivity::class.java))
            } catch (ignored: Throwable) {}
        }
    }
}
