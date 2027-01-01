package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.Sessions
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.3.39 — the SESSION MANAGER screen (new code → Kotlin; menu-3 item
 * 15). Save = name + snapshot of the open tabs; restore ASKS append vs
 * replace so the single-session model and the last-tabs recovery stay
 * untouched; share exports the session as a link list.
 *
 * v1.4.37-beta6 (WIP 7 P4) — THE ZEN PASS:
 *  - migrated onto [ZenSubActivity] (the shared chrome — the
 *    activity_generic_list injection pattern retired);
 *  - THE NESTED-BOX LAW: the boxes-inside-boxes card strip inside every
 *    session card is GONE — each session is ONE clean single-tap row (tap
 *    = restore) with a trailing overflow icon (a sheet: Restore / Share /
 *    Delete);
 *  - the stock AlertDialogs (the save-name input + the restore ask) ride
 *    the ZEN sheets (Ui.showSheet / Ui.choiceSheet — the §5 law).
 */
class SessionsActivity : ZenSubActivity() {

    override val zenTitle = "Sessions"

    private var list: LinearLayout? = null
    private var emptyState: LinearLayout? = null

    override fun buildContent(root: LinearLayout) {
        list = LinearLayout(this)
        list!!.orientation = LinearLayout.VERTICAL
        root.addView(list, LinearLayout.LayoutParams(-1, -2))

        emptyState = Ui.emptyState(this, R.drawable.ic_history,
                "No saved sessions", "Save the current tabs under a name to reopen the set later")
        root.addView(emptyState, LinearLayout.LayoutParams(-1, -2))

        val save = Ui.filled(this, "Save current tabs")
        save.setOnClickListener { Ui.tap(it); showSave() }
        val slp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        slp.topMargin = Fx.dp(this, 14)
        root.addView(save, slp)
        rebuild()
    }

    private fun currentTabs(): List<Pair<String, String>> {
        val out = ArrayList<Pair<String, String>>()
        try {
            val tm = com.bolt.browser.core.TabManager.get(this)
            for (t in tm.tabs) {
                if (t.isHome || t.url.isNullOrEmpty() || !t.url.startsWith("http")) continue
                out.add(Pair(t.title ?: "", t.url))
            }
        } catch (t: Throwable) { }
        return out
    }

    /** the save-name ask — a ZEN sheet (was a stock AlertDialog). */
    private fun showSave() {
        val tabs = currentTabs()
        if (tabs.isEmpty()) { Fx.toast(this, "No open pages to save"); return }
        val body = Ui.sheetBody(this)
        val sheet = arrayOfNulls<android.app.Dialog>(1)
        val title = TextView(this)
        title.text = "Save session (${tabs.size} tabs)"
        title.textSize = 18f
        title.typeface = Ui.medium()
        title.setTextColor(ZenTokens.textPrimary(this))
        title.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8))
        body.addView(title, LinearLayout.LayoutParams(-1, -2))
        val et = EditText(this)
        et.hint = "Session name"
        et.setSingleLine()
        et.background = ZenTokens.pillBg(this)
        et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12))
        body.addView(et, LinearLayout.LayoutParams(-1, -2))
        val saveBtn = Ui.filled(this, getString(R.string.save))
        saveBtn.setOnClickListener {
            val n = et.text.toString().trim().ifEmpty {
                java.text.SimpleDateFormat("MMM d HH:mm", java.util.Locale.US)
                        .format(java.util.Date())
            }
            if (Sessions.save(this, n, tabs)) Fx.toast(this, "Session saved")
            sheet[0]?.dismiss()
            rebuild()
        }
        val lp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        lp.topMargin = Fx.dp(this, 14)
        body.addView(saveBtn, lp)
        sheet[0] = Ui.showSheet(this, body)
    }



    private fun rebuild() {
        val host = list ?: return
        host.removeAllViews()
        val ss = Sessions.list(this)
        emptyState?.visibility = if (ss.isEmpty()) View.VISIBLE else View.GONE
        for ((i, s) in ss.withIndex()) host.addView(sessionRow(s, i))
    }

    /** ONE clean single-tap row (tap = the restore ask) + a trailing
     *  overflow icon (Restore / Share / Delete) — no nested boxes. */
    private fun sessionRow(s: Sessions.Saved, idx: Int): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = ZenTokens.cardBg(this)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 12), Fx.dp(this, 14))

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = s.name
        t.textSize = 16f
        t.typeface = Ui.medium()
        t.setTextColor(ZenTokens.textPrimary(this))
        t.maxLines = 1
        t.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val d = TextView(this)
        d.text = java.text.SimpleDateFormat("MMM d, HH:mm", java.util.Locale.US)
                .format(java.util.Date(s.at)) + " · " + s.tabs.size + " tabs"
        d.textSize = 13f
        d.setTextColor(ZenTokens.textSecondary(this))
        d.maxLines = 1
        col.addView(d, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))

        // the trailing overflow icon (the boxes-inside-boxes strip retired)
        val more = android.widget.ImageView(this)
        more.setImageResource(R.drawable.ic_more)
        more.setColorFilter(Fx.dim(this))
        more.background = getDrawable(R.drawable.bg_item_round)
        more.setPadding(Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10))
        row.addView(more, LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40)))
        more.setOnClickListener {
            Ui.tap(it)
            // v1.4.37-beta11 (P3): the session row menu joins THE ZEN ACTION
            // SHEET family (Restore rides the filled primary — the star
            // action); handlers byte-identical.
            val primary = Ui.ActionRow(R.drawable.ic_history, "Restore",
                    "Bring the saved tabs back — add or replace.",
                    false, Runnable { askRestore(s) })
            val rows = listOf(
                    Ui.ActionRow(R.drawable.ic_share, "Share",
                            "Send the session's tab list to any app.", false,
                            Runnable {
                                try {
                                    val i = android.content.Intent(android.content.Intent.ACTION_SEND)
                                    i.type = "text/plain"
                                    i.putExtra(android.content.Intent.EXTRA_TEXT, Sessions.shareText(s))
                                    startActivity(android.content.Intent.createChooser(i, "Share session"))
                                } catch (t: Throwable) { }
                            }),
                    Ui.ActionRow(R.drawable.ic_trash, "Delete",
                            "Remove the saved session.", true,
                            Runnable {
                                Sessions.deleteAt(this, idx)
                                rebuild()
                            }))
            Ui.actionSheet(this, s.name, "${s.tabs.size} tabs", primary, rows)
        }

        // tap the row itself = the restore ask
        row.setOnClickListener {
            Ui.tap(it)
            askRestore(s)
        }
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 8)   // the item-gap law
        row.layoutParams = lp
        return row
    }

    /** the restore ask — a ZEN choice sheet (was a stock AlertDialog). */
    private fun askRestore(s: Sessions.Saved) {
        Ui.choiceSheet(this, "Restore \"${s.name}\"",
                arrayOf("Add to open tabs (${s.tabs.size} tabs)",
                        "Replace open tabs (${s.tabs.size} tabs)"), -1) { which ->
            restore(s, which == 1)
        }
    }

    private fun restore(s: Sessions.Saved, replace: Boolean) {
        try {
            val tm = com.bolt.browser.core.TabManager.get(this)
            if (replace) {
                // replace = close everything, then restore (still ONE live
                // session — tabs.json keeps describing exactly one set)
                while (tm.tabs.isNotEmpty()) tm.close(tm.tabs.size - 1)
            }
            for ((_, u) in s.tabs) {
                val t = com.bolt.browser.core.Tab()
                t.isHome = false
                t.url = u
                tm.tabs.add(t)
            }
            tm.active = tm.tabs.size - 1
            tm.save()
        } catch (t: Throwable) { }
        finish()
    }
}
