package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.MenuCards
import com.bolt.browser.util.TabTrash
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.3.39 — the TAB TRASH BIN screen (new code → Kotlin; menu-3 item 7).
 * Reached from the tabs switcher's dock trash button. Closed tabs rest here
 * for 7 days; restore reopens them as fresh tabs (exactly like a
 * crash-restore — URL + scroll position).
 *
 * v1.4.37-beta6 (WIP 7 P3) — THE TWO-BUTTON FIX (the spec's action bug):
 * the old single "Restore all · Empty trash" button only ever ran
 * restoreAll — two destructive-intent actions can never share one trigger.
 * The bottom row is now TWO distinct, unambiguous buttons — Restore All
 * (tonal) and Empty Trash (quiet, destructive-red label) — and Empty
 * Trash confirms through the ZEN choice sheet before wiping (Ui.choiceSheet,
 * the §5 law: no stock AlertDialogs anywhere).
 *
 * v1.4.37-beta6 (WIP 7 P4): migrated onto [ZenSubActivity] (the shared
 * chrome: 0dp-elevation top bar + 1px hairline + 18sp title + the warm
 * canvas; the activity_generic_list injection pattern retired).
 */
class TabTrashActivity : ZenSubActivity() {

    override val zenTitle = "Recently closed"

    private var list: LinearLayout? = null
    private var emptyState: LinearLayout? = null

    // ---- v1.4.37-beta83 (P1) — THE BATCH LAW (the shared helper): the
    // delete rides the new ONE-CYCLE TabTrash.removeEntries door (the
    // beta17 write-behind law); the restore single-tap is untouched
    // whenever NOT selecting ----
    private var selMode = false
    private val selPairs = LinkedHashSet<Pair<String, Long>>()
    private var bar: View? = null

    private fun enterSelection() {
        selMode = true
        selPairs.clear()
        bar = com.bolt.browser.util.BatchBar.show(this, 0, "closed tabs",
                {
                    val arr = TabTrash.list(this)
                    for (i in 0 until arr.length()) {
                        arr.optJSONObject(i)?.let {
                            selPairs.add(Pair(it.optString("url"), it.optLong("t", 0L)))
                        }
                    }
                    com.bolt.browser.util.BatchBar.update(bar, selPairs.size)
                    rebuild()
                },
                { exitSelection() },
                { runDelete() })
        rebuild()
    }

    private fun exitSelection() {
        selMode = false
        selPairs.clear()
        com.bolt.browser.util.BatchBar.hide(bar)
        bar = null
        rebuild()
    }

    private fun runDelete() {
        val pairs = selPairs.toList()
        exitSelection()
        val n = TabTrash.removeEntries(this, pairs)
        Fx.toast(this, "Removed $n closed tab${if (n == 1) "" else "s"}")
        rebuild()
    }

    override fun buildContent(root: LinearLayout) {
        list = LinearLayout(this)
        list!!.orientation = LinearLayout.VERTICAL
        root.addView(list, LinearLayout.LayoutParams(-1, -2))

        emptyState = Ui.emptyState(this, R.drawable.ic_trash,
                "Nothing here", "Closed tabs are kept for 7 days")
        root.addView(emptyState, LinearLayout.LayoutParams(-1, -2))

        // v1.4.37-beta6 (WIP 7 P3) — TWO DISTINCT BUTTONS (the action bug
        // fix): Restore All does exactly what it says; Empty Trash asks
        // first (a destructive sweep never rides a bare tap).
        val restoreAll = Ui.tonal(this, "Restore all")
        restoreAll.setOnClickListener {
            Ui.tap(it)
            val urls = TabTrash.restoreAll(this)
            if (urls.isEmpty()) { Fx.toast(this, "Trash is empty"); return@setOnClickListener }
            openAll(urls)
        }
        val empty = Ui.quiet(this, "Empty trash")
        empty.setTextColor(0xFFE5533D.toInt())
        empty.setOnClickListener {
            Ui.tap(it)
            if (TabTrash.list(this).length() == 0) {
                Fx.toast(this, "Trash is empty")
                return@setOnClickListener
            }
            Ui.choiceSheet(this, "Empty trash?",
                    arrayOf("Empty trash — remove all ${TabTrash.list(this).length()} closed tabs",
                            getString(android.R.string.cancel)), -1) { which ->
                if (which == 0) {
                    try { TabTrash.clear(this) } catch (ignored: Throwable) {}
                    rebuild()
                    Fx.toast(this, "Trash emptied")
                }
            }
        }
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        val rlp = LinearLayout.LayoutParams(0, Fx.dp(this, 48), 1f)
        rlp.marginEnd = Fx.dp(this, 10)
        row.addView(restoreAll, rlp)
        row.addView(empty, LinearLayout.LayoutParams(0, Fx.dp(this, 48), 1f))
        val clp = LinearLayout.LayoutParams(-1, -2)
        clp.topMargin = Fx.dp(this, 14)
        root.addView(row, clp)

        // v1.4.37-beta83 (P1) — the batch entry's door (Select)
        val select = Ui.quiet(this, "Select items")
        select.setOnClickListener {
            Ui.tap(it)
            enterSelection()
        }
        root.addView(select, LinearLayout.LayoutParams(-1, Fx.dp(this, 48)))
        rebuild()
    }

    private fun openAll(urls: List<String>) {
        try {
            val tm = com.bolt.browser.core.TabManager.get(this)
            for (u in urls) {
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

    private fun rebuild() {
        val host = list ?: return
        host.removeAllViews()
        val arr = TabTrash.list(this)
        emptyState?.visibility = if (arr.length() == 0) View.VISIBLE else View.GONE
        for (i in 0 until arr.length()) {
            val o = arr.optJSONObject(i) ?: continue
            host.addView(trashRow(o.optString("title"), o.optString("url"),
                    o.optLong("t", 0L)))
        }
    }

    /** v1.4.37-beta8 (P5): the row restores by (url, timestamp) — the
     *  reversed-index bug can never bite again (a concurrent prune cannot
     *  shift what restores). */
    private fun trashRow(title: String, url: String, at: Long): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = ZenTokens.cardBg(this)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        // v1.4.37-beta83 (P1) — THE SELECTION SHAPE: while selecting, the
        // row leads with the CHECK glyph (accent when selected, transparent
        // otherwise); the tap toggles — the restore single-tap is untouched
        // whenever NOT selecting
        if (selMode) {
            val mark = android.widget.ImageView(this)
            mark.setImageResource(R.drawable.ic_check)
            mark.setColorFilter(if (Pair(url, at) in selPairs) Fx.accentText(this) else 0x00000000)
            row.addView(mark, LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18)))
        }
        val av = android.widget.ImageView(this)
        av.setImageDrawable(com.bolt.browser.util.FaviconStore.avatar(
                this, Fx.hostOf(url), Fx.baseDomain(Fx.hostOf(url)), 36))
        row.addView(av, LinearLayout.LayoutParams(Fx.dp(this, 36), Fx.dp(this, 36)))
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = title.ifEmpty { url }
        t.textSize = 15f
        t.typeface = Ui.medium()
        t.setTextColor(Fx.txt(this))
        t.maxLines = 1
        t.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = Fx.hostOf(url)
        s.textSize = 12f
        s.setTextColor(Fx.dim(this))
        s.maxLines = 1
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        val clp = LinearLayout.LayoutParams(0, -2, 1f)
        clp.leftMargin = Fx.dp(this, 12)
        row.addView(col, clp)
        val chip = Ui.valueChip(this, "restore")
        row.addView(chip, LinearLayout.LayoutParams(-2, -2))
        MenuCards.explain(row, this, "Closed tab",
                "Closed $title — restoring reopens it as it was (URL + position).")
        row.setOnClickListener {
            Ui.tap(it)
            if (selMode) {
                val k = Pair(url, at)
                if (!selPairs.remove(k)) selPairs.add(k)
                com.bolt.browser.util.BatchBar.update(bar, selPairs.size)
                rebuild()
                return@setOnClickListener
            }
            val u = TabTrash.restoreEntry(this, url, at)
            if (u.isNotEmpty()) openAll(listOf(u)) else rebuild()
        }
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 8)   // the item-gap law
        row.layoutParams = lp
        return row
    }
}
