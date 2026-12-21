package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Engines
import com.bolt.browser.util.Fx
import com.bolt.browser.util.MenuCards
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.3.39 — CUSTOM SEARCH ENGINES (new code → Kotlin; menu-3 item 6).
 * Reached from Deep settings → General → "Custom search engines".
 * Lists the engines with their !bang chips, adds via a small form
 * (name / URL template with %s / bang keyword), deletes on long-press.
 *
 * v1.4.37-beta6 (WIP 7 P4) — THE ZEN PASS: migrated onto [ZenSubActivity]
 * (the shared chrome); the add-engine form + the remove confirmation ride
 * the ZEN sheets (Ui.showSheet / Ui.choiceSheet — the §5 law).
 */
class EnginesActivity : ZenSubActivity() {

    override val zenTitle = "Custom search engines"

    private var list: LinearLayout? = null
    private var emptyState: LinearLayout? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        // v1.3.40 — presets ride along once (never over a curated list)
        try { Engines.seedPresets(this) } catch (ignored: Throwable) {}
        super.onCreate(savedInstanceState)
    }

    override fun buildContent(root: LinearLayout) {
        // v1.4.37-beta17 (P2): the label is a pure text component now —
        // this intro line carries its own bottom air
        val intro = Ui.sectionLabel(this,
                "Type the bang in the address bar: \"!w cats\" searches with the engine")
        val ilp = LinearLayout.LayoutParams(-1, -2)
        ilp.topMargin = Fx.dp(this, 4)
        ilp.bottomMargin = Fx.dp(this, 10)
        root.addView(intro, ilp)

        list = LinearLayout(this)
        list!!.orientation = LinearLayout.VERTICAL
        root.addView(list, LinearLayout.LayoutParams(-1, -2))

        emptyState = Ui.emptyState(this, R.drawable.ic_search,
                "No custom engines", "Add one below — e.g. Wikipedia")
        root.addView(emptyState, LinearLayout.LayoutParams(-1, -2))

        val add = Ui.filled(this, "Add engine")
        add.setOnClickListener { Ui.tap(it); showAdd() }
        val alp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        alp.topMargin = Fx.dp(this, 14)
        root.addView(add, alp)
        rebuild()
    }

    private fun rebuild() {
        val host = list ?: return
        host.removeAllViews()
        val es = Engines.list(this)
        emptyState?.visibility = if (es.isEmpty()) View.VISIBLE else View.GONE
        for ((i, e) in es.withIndex()) host.addView(engineRow(e, i))
    }

    private fun engineRow(e: Engines.Engine, idx: Int): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = ZenTokens.cardBg(this)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = e.name
        t.textSize = 16f
        t.typeface = Ui.medium()
        t.setTextColor(ZenTokens.textPrimary(this))
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = e.url
        s.textSize = 12f
        s.setTextColor(ZenTokens.textSecondary(this))
        s.maxLines = 1
        s.ellipsize = android.text.TextUtils.TruncateAt.MIDDLE
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))
        if (e.bang.isNotEmpty()) {
            val chip = Ui.valueChip(this, "!" + e.bang)
            row.addView(chip, LinearLayout.LayoutParams(-2, -2))
        }
        // v1.4.37-beta8 (P5) — Bug B: the old MenuCards.explain here was
        // DEAD CODE (the setOnLongClickListener on the next line overwrote
        // it every bind). The explain OWNS the long-press now and the
        // remove ask rides a TRAILING trash icon (the SessionsActivity
        // overflow pattern — a destructive action never hides behind the
        // explainer).
        // Bug A fixed too: the old template read "Searches with
        // $e.name." — Kotlin interpolated the Engine OBJECT, rendering
        // "Engines$Engine@<hash>.name"; ${e.name} is the real string.
        MenuCards.explain(row, this, e.name,
                "Searches with ${e.name}. In the address bar type \"!${e.bang} <query>\"" +
                        if (e.bang.isEmpty()) " (no bang keyword set — plain name only)" else "")
        val trash = android.widget.ImageView(this)
        trash.setImageResource(R.drawable.ic_trash)
        trash.setColorFilter(Fx.dim(this))
        trash.background = getDrawable(R.drawable.bg_item_round)
        trash.setPadding(Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10))
        trash.setOnClickListener {
            Ui.tap(it)
            // the ZEN confirmation sheet (was a stock AlertDialog)
            Ui.choiceSheet(this, "Remove \"${e.name}\"?",
                    arrayOf("Remove engine", getString(android.R.string.cancel)), -1) { which ->
                if (which == 0) {
                    Engines.removeAt(this, idx)
                    rebuild()
                }
            }
        }
        row.addView(trash, LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40)))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 8)   // the item-gap law
        row.layoutParams = lp
        return row
    }

    /** the add-engine form — a ZEN bottom sheet (was a stock AlertDialog). */
    private fun showAdd() {
        val body = Ui.sheetBody(this)
        val sheet = arrayOfNulls<android.app.Dialog>(1)
        val title = TextView(this)
        title.text = "Add search engine"
        title.textSize = 18f
        title.typeface = Ui.medium()
        title.setTextColor(ZenTokens.textPrimary(this))
        title.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8))
        body.addView(title, LinearLayout.LayoutParams(-1, -2))

        val name = EditText(this)
        name.hint = "Name (Wikipedia)"
        name.setSingleLine()
        name.background = ZenTokens.pillBg(this)
        name.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12))
        body.addView(name, LinearLayout.LayoutParams(-1, -2))
        val url = EditText(this)
        url.hint = "URL with %s — https://en.m.wikipedia.org/w/index.php?search=%s"
        url.setSingleLine()
        url.background = ZenTokens.pillBg(this)
        url.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12))
        body.addView(url, LinearLayout.LayoutParams(-1, -2))
        val bang = EditText(this)
        bang.hint = "Bang keyword (w) — optional"
        bang.setSingleLine()
        bang.background = ZenTokens.pillBg(this)
        bang.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12))
        body.addView(bang, LinearLayout.LayoutParams(-1, -2))

        val add = Ui.filled(this, getString(R.string.add))
        add.setOnClickListener {
            val err = Engines.add(this, name.text.toString(), url.text.toString(),
                    bang.text.toString())
            // v1.4.37-beta8 (P5) — Bug C: a validation error must KEEP the
            // sheet open with the typed input (the old path toasted the
            // error and dismissed anyway, discarding everything)
            if (err != null) { Fx.toast(this, err); return@setOnClickListener }
            dismissBody(sheet[0])
            rebuild()
        }
        val alp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        alp.topMargin = Fx.dp(this, 14)
        body.addView(add, alp)
        sheet[0] = Ui.showSheet(this, body)
    }

    private fun dismissBody(d: android.app.Dialog?) {
        try { d?.dismiss() } catch (ignored: Throwable) { }
    }
}
