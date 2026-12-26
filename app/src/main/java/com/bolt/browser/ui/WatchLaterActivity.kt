package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.Prefs
import com.bolt.browser.util.Ui
import com.bolt.browser.util.WatchLater

/**
 * v1.3.38 — the WATCH LATER screen (the reading/video queue; new code →
 * Kotlin per the README language rule).
 *
 * Unread items first with a dot marker, read items dimmed. Tap = open in the
 * current tab + mark read; long-press = options (mark read/unread, remove).
 * "Clear read" sweeps the finished tail. Entries: page menu "Watch later",
 * the watch_later quick action, and the settings search index.
 *
 * v1.4.37-beta6 (WIP 7 P4): migrated onto [ZenSubActivity] (the shared
 * chrome: 0dp-elevation top bar + 1px hairline + 18sp title + the warm
 * canvas; the activity_generic_list injection pattern retired).
 */
class WatchLaterActivity : ZenSubActivity() {

    override val zenTitle = "Watch later"

    private lateinit var prefs: Prefs
    private var list: LinearLayout? = null
    private var emptyState: LinearLayout? = null

    // ---- v1.4.37-beta83 (P1) — THE BATCH LAW (the shared helper): the
    // rows keep their long-press OPTIONS sheet (mark read/remove — the
    // entry rides the Select button; the sheet stays reachable even
    // while selecting, by the hand-rolled twin of the base's law) ----
    private var selMode = false
    private val selUrls = LinkedHashSet<String>()
    private var bar: View? = null

    private fun enterSelection() {
        selMode = true
        selUrls.clear()
        bar = com.bolt.browser.util.BatchBar.show(this, 0, "saved items",
                { selUrls.addAll(WatchLater.list(this).map { it.url });
                    com.bolt.browser.util.BatchBar.update(bar, selUrls.size); rebuild() },
                { exitSelection() },
                { runDelete() })
        rebuild()
    }

    private fun exitSelection() {
        selMode = false
        selUrls.clear()
        com.bolt.browser.util.BatchBar.hide(bar)
        bar = null
        rebuild()
    }

    private fun runDelete() {
        val urls = selUrls.toList()
        exitSelection()
        for (u in urls) WatchLater.remove(this, u)
        Fx.toast(this, "Removed ${urls.size} item${if (urls.size == 1) "" else "s"}")
        rebuild()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        prefs = Prefs.get(this)
        super.onCreate(savedInstanceState)
    }

    override fun buildContent(host: LinearLayout) {
        list = LinearLayout(this)
        list!!.orientation = LinearLayout.VERTICAL
        host.addView(list, LinearLayout.LayoutParams(-1, -2))

        emptyState = Ui.emptyState(this, R.drawable.ic_bookmark,
                "Nothing saved for later", "Use the page menu → \"Watch later\"")
        host.addView(emptyState, LinearLayout.LayoutParams(-1, -2))

        val clear = Ui.quiet(this, "Clear read items")
        clear.setOnClickListener {
            Ui.tap(it)
            val n = WatchLater.clearRead(this)
            Fx.toast(this, if (n > 0) "Removed $n read items" else "No read items")
            rebuild()
        }
        val clp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        clp.topMargin = Fx.dp(this, 14)
        host.addView(clear, clp)

        // v1.4.37-beta83 (P1) — the batch entry's door (Select)
        val select = Ui.quiet(this, "Select items")
        select.setOnClickListener {
            Ui.tap(it)
            enterSelection()
        }
        val slp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        slp.topMargin = Fx.dp(this, 6)
        host.addView(select, slp)

        // deep link: WatchLaterActivity can be asked to open a URL straight away
        intent?.dataString?.let { open(it) }
        rebuild()
    }

    private fun rebuild() {
        val host = list ?: return
        host.removeAllViews()
        val items = WatchLater.list(this)
        emptyState?.visibility = if (items.isEmpty()) View.VISIBLE else View.GONE
        for (m in items) host.addView(itemRow(m))
    }

    private fun itemRow(m: WatchLater.Item): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = Fx.cardBg(this, 0)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 8)   // the item-gap law
        row.layoutParams = lp

        // v1.4.37-beta83 (P1) — THE SELECTION SHAPE: while selecting, the
        // unread dot becomes the CHECK glyph (accent when selected,
        // transparent otherwise) and the tap toggles — the normal tap
        // (open + mark read) is untouched whenever NOT selecting
        val selecting = selMode
        if (selecting) {
            val mark = android.widget.ImageView(this)
            mark.setImageResource(R.drawable.ic_check)
            mark.setColorFilter(if (selUrls.contains(m.url)) Fx.accentText(this) else 0x00000000)
            row.addView(mark, LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18)))
        }

        // unread dot (the non-selecting shape)
        if (!selecting) {
        val dot = View(this)
        val g = android.graphics.drawable.GradientDrawable()
        g.shape = android.graphics.drawable.GradientDrawable.OVAL
        g.setColor(if (m.read) 0x00000000 else Fx.accent(this))
        dot.background = g
        row.addView(dot, LinearLayout.LayoutParams(Fx.dp(this, 9), Fx.dp(this, 9)))
        }   // !selecting — the dot rides only the normal shape

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = m.title.ifBlank { m.url }
        t.textSize = 16f
        t.typeface = Ui.medium()
        t.setTextColor(if (m.read) Fx.dim(this) else Fx.txt(this))
        t.maxLines = 1
        t.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = Fx.hostOf(m.url) + " · " + ago(m.addedAt)
        s.textSize = 13f
        s.setTextColor(Fx.dim(this))
        s.maxLines = 1
        s.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        val clp2 = LinearLayout.LayoutParams(0, -2, 1f)
        clp2.leftMargin = Fx.dp(this, 12)
        row.addView(col, clp2)

        val chev = android.widget.ImageView(this)
        chev.setImageResource(R.drawable.ic_chevron)
        chev.setColorFilter(Fx.dim(this))
        row.addView(chev, LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18)))

        row.setOnClickListener { v ->
            if (selecting) {
                if (!selUrls.remove(m.url)) selUrls.add(m.url)
                com.bolt.browser.util.BatchBar.update(bar, selUrls.size)
                rebuild()
                return@setOnClickListener
            }
            Ui.tap(v)
            open(m.url)
        }
        row.setOnLongClickListener {
            Ui.tap(it)
            options(m)
            true
        }
        return row
    }

    private fun options(m: WatchLater.Item) {
        // v1.4.37-beta11 (P3): the queue's row menu joins THE ZEN ACTION
        // SHEET family (was a bare text list); handlers byte-identical.
        val rows = listOf(
                Ui.ActionRow(R.drawable.ic_check,
                        if (m.read) "Mark as unread" else "Mark as read",
                        "Flip the read state.", false,
                        Runnable {
                            WatchLater.markRead(this, m.url, !m.read)
                            rebuild()
                        }),
                Ui.ActionRow(R.drawable.ic_trash, "Remove",
                        "Take it out of the queue (undo puts it back).", true,
                        Runnable {
                            WatchLater.remove(this, m.url)
                            Ui.snackbar(this, getString(R.string.watchlater_removed),
                                    getString(R.string.undo), {
                                WatchLater.restore(this, m.url, m.title, m.addedAt, m.read)
                                rebuild()
                            }, Ui.UNDO_MS, null)
                            rebuild()
                        }))
        Ui.actionSheet(this, m.title.ifBlank { m.url }, "The save-for-later queue", null, rows)
    }

    /** open in the browser and mark read (result contract: data = url). */
    private fun open(url: String) {
        WatchLater.markRead(this, url, true)
        val i = android.content.Intent(this, BrowserActivity::class.java)
        i.data = android.net.Uri.parse(url)
        i.addFlags(android.content.Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
        startActivity(i)
    }

    private fun ago(t: Long): String {
        val min = (System.currentTimeMillis() - t) / 60000L
        return when {
            min < 1 -> "just now"
            min < 60 -> "$min min ago"
            min < 60 * 24 -> "${min / 60} h ago"
            else -> "${min / (60 * 24)} d ago"
        }
    }
}
