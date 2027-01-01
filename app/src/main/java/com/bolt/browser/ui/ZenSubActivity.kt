package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.FrameLayout
import android.widget.ImageButton
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.MenuCards
import com.bolt.browser.util.Motion
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.4.37-beta6 (WIP 7 P4) — THE ZEN SUB-ACTIVITY BASE (the spec §4):
 * one design system for every sub-screen. The old `activity_generic_list`
 * inflation pattern (hide rv_g, inject a ScrollView into
 * `btn_g_back.parent.parent`) is GONE; every sub-screen extends this base
 * and gets IDENTICAL chrome by construction:
 *
 *  - the top bar: 0dp elevation (NO drop shadow), a 44dp back button, an
 *    18sp medium title, and a 1px BOTTOM HAIRLINE (ZenTokens.hairline) —
 *    the surface is separated by a line, never by a shadow;
 *  - the canvas: ZenTokens.canvas (warm obsidian / warm paper);
 *  - the content: a scroll column with 16dp screen padding, 8dp item gaps,
 *    20dp section gaps (the spatial law);
 *  - [zenRowCard] / [zenGroupCard]: the reusable row builders — 16dp card
 *    surface + the 1px hairline, 16x14dp internal padding; grouped cards
 *    separate their rows with INTERNAL hairlines (never nested borders).
 *
 * Migrated screens: WatchLater, TabTrash, Profiles, Engines, Sessions,
 * QuickActions (the six the spec names) — and BaseListActivity's screens
 * (History, SiteDark, FilterLists, Userscripts) carry the same geometry
 * through their own shared base (see the alignment notes there).
 */
abstract class ZenSubActivity : AppCompatActivity() {

    /** the screen's title (18sp medium, set in the top bar). */
    protected open val zenTitle: String = ""

    /** v1.4.37-beta13 (P3) — screens that own their own scrolling (the grid
     *  editor's RecyclerView) set this FALSE: the content column attaches
     *  DIRECTLY to the chrome (a RecyclerView inside the base ScrollView
     *  would never scroll — nested scrolling steals the touch stream). */
    protected open val zenScroll: Boolean = true

    /** the scrollable content column (16dp screen padding). */
    protected lateinit var zenContent: LinearLayout
        private set

    override fun onCreate(savedInstanceState: Bundle?) {
        Fx.theme(this)
        super.onCreate(savedInstanceState)

        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setBackgroundColor(ZenTokens.canvas(this))

        // ---- the top bar: 0dp elevation, back, 18sp medium title, hairline
        val bar = LinearLayout(this)
        bar.orientation = LinearLayout.HORIZONTAL
        bar.gravity = Gravity.CENTER_VERTICAL
        bar.setPadding(Fx.dp(this, 6), Fx.dp(this, 4), Fx.dp(this, 6), Fx.dp(this, 4))
        val back = ImageButton(this)
        back.setImageResource(R.drawable.ic_back)
        back.background = getDrawable(R.drawable.bg_item_round)
        back.setColorFilter(Fx.dim(this))
        back.contentDescription = getString(R.string.back)
        bar.addView(back, LinearLayout.LayoutParams(Fx.dp(this, 44), Fx.dp(this, 44)))
        val title = TextView(this)
        title.text = zenTitle
        title.textSize = 18f
        title.typeface = Ui.medium()
        title.setTextColor(ZenTokens.textPrimary(this))
        val tlp = LinearLayout.LayoutParams(0, -2, 1f)
        tlp.leftMargin = Fx.dp(this, 6)
        bar.addView(title, tlp)
        root.addView(bar, LinearLayout.LayoutParams(-1, -2))
        // v1.4.37-beta8 (P3): the Motion tier owns the close transition
        back.setOnClickListener { Motion.applyActivityClose(this); finish() }

        // the 1px bottom hairline (the ONLY separator)
        val line = View(this)
        line.setBackgroundColor(ZenTokens.hairline(this))
        root.addView(line, LinearLayout.LayoutParams(-1, Math.max(1, Fx.dp(this, 1))))

        // ---- the scroll column (16dp screen padding; 8dp item / 20dp gaps)
        zenContent = LinearLayout(this)
        zenContent.orientation = LinearLayout.VERTICAL
        val pad = Fx.dp(this, ZenTokens.PAD_SCREEN_DP)
        zenContent.setPadding(pad, Fx.dp(this, 12), pad, Fx.dp(this, 20))
        if (zenScroll) {
            val scroller = ScrollView(this)
            scroller.setFillViewport(true)
            scroller.overScrollMode = View.OVER_SCROLL_NEVER
            scroller.addView(zenContent, LinearLayout.LayoutParams(-1, -2))
            root.addView(scroller, LinearLayout.LayoutParams(-1, 0, 1f))
        } else {
            root.addView(zenContent, LinearLayout.LayoutParams(-1, 0, 1f))
        }

        setContentView(root)
        buildContent(zenContent)
    }

    /** the screen's rows (called once after the chrome is up). */
    protected abstract fun buildContent(host: LinearLayout)

    /** a section label — v1.4.37-beta17 (P2) THE ONE-RHYTHM LAW: 38dp of
     *  air above (the inter-list gap, GAP_SECTION), and NOTHING below —
     *  the first row's own 16dp item gap carries the label→content air
     *  (the beta16 label→row gap read 32dp — the label's 16 bottom
     *  margin DOUBLED with the row's own 16 top margin; one rhythm now:
     *  every list separates from the next at 38, every row sits 16 from
     *  whatever precedes it — label or row alike). */
    protected fun addSection(host: LinearLayout, text: String): TextView {
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, ZenTokens.GAP_SECTION_DP)
        return addSection(host, text, lp)
    }

    /** @hide internal overload with custom layout params (first section). */
    protected fun addSection(host: LinearLayout, text: String,
                             lp: LinearLayout.LayoutParams): TextView {
        val t = Ui.sectionLabel(this, text)
        host.addView(t, lp)
        return t
    }

    /**
     * THE ZEN ROW CARD — one clean row: the 16dp card surface + the 1px
     * hairline (0dp elevation), 16dp x 14dp internal padding, an optional
     * 40dp icon container, title + sub lines, and a trailing slot
     * (chip/chevron — add your own views into it). Long-press = the calm
     * toast explainer ([hint]) when non-null.
     */
    protected fun zenRowCard(title: String, sub: String?, icon: Int,
                             hint: String?, onClick: Runnable? = null): LinearLayout {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = ZenTokens.cardBg(this)
        row.setPadding(Fx.dp(this, ZenTokens.PAD_CARD_H_DP),
                Fx.dp(this, ZenTokens.PAD_CARD_V_DP),
                Fx.dp(this, ZenTokens.PAD_CARD_H_DP),
                Fx.dp(this, ZenTokens.PAD_CARD_V_DP))

        if (icon != 0) {
            val fl = FrameLayout(this)
            val ic = ImageView(this)
            ic.setImageResource(icon)
            Ui.iconify(ic, true)
            fl.addView(ic, FrameLayout.LayoutParams(-1, -1, Gravity.CENTER))
            fl.layoutParams = LinearLayout.LayoutParams(Fx.dp(this, 34), Fx.dp(this, 34))
            row.addView(fl)
        }

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = title
        t.textSize = 15f
        t.typeface = Ui.medium()
        t.includeFontPadding = false   // v1.4.37-beta7 (P1): the fontScale band law
        t.setTextColor(ZenTokens.textPrimary(this))
        t.maxLines = 1
        t.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        if (sub != null) {
            val s = TextView(this)
            s.text = sub
            s.textSize = 13f
            s.includeFontPadding = false
            s.setTextColor(ZenTokens.textSecondary(this))
            s.maxLines = 2
            s.ellipsize = android.text.TextUtils.TruncateAt.END
            col.addView(s, LinearLayout.LayoutParams(-1, -2))
        }
        val clp = LinearLayout.LayoutParams(0, -2, 1f)
        clp.leftMargin = if (icon != 0) Fx.dp(this, 12) else 0
        // v1.4.37-beta7 (P1) — THE TRAILING-SLOT LAW: the text column is
        // WEIGHTED with a 10dp end margin so the title/sub can never
        // collide with the trailing chip/chevron at any fontScale.
        clp.rightMargin = Fx.dp(this, 10)
        row.addView(col, clp)

        val end = LinearLayout(this)
        end.orientation = LinearLayout.HORIZONTAL
        end.gravity = Gravity.CENTER_VERTICAL
        row.addView(end, LinearLayout.LayoutParams(-2, -2))

        if (onClick != null) {
            row.setOnClickListener {
                Ui.tap(it)
                onClick.run()
            }
        }
        if (hint != null) MenuCards.explain(row, this, title, hint)
        // v1.4.37-beta83 (P0) — the universal press restore (every zen row;
        // click-only views — the observer is safe)
        com.bolt.browser.util.PressFx.attach(row)
        return row
    }

    /** add a row card to [host] with the 8dp item-gap law. */
    protected fun addRow(host: LinearLayout, row: View) {
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, ZenTokens.GAP_ITEM_DP)
        host.addView(row, lp)
    }

    /**
     * THE ZEN GROUP CARD — one 16dp rounded container grouping related
     * rows separated by 1px INTERNAL hairlines (never a border inside a
     * border): add rows with [ZenGroup.addRow]; the group paints itself.
     */
    protected inner class ZenGroup {
        val container = LinearLayout(this@ZenSubActivity)
        private var first = true

        init {
            container.orientation = LinearLayout.VERTICAL
            container.background = ZenTokens.cardBg(this@ZenSubActivity)
        }

        /** add a pre-built row view; internal hairlines ride between rows. */
        fun addRow(v: View) {
            if (!first) {
                val d = View(this@ZenSubActivity)
                d.setBackgroundColor(ZenTokens.hairline(this@ZenSubActivity))
                val h = Math.max(1, Fx.dp(this@ZenSubActivity, 1))
                val lp = LinearLayout.LayoutParams(-1, h)
                lp.leftMargin = Fx.dp(this@ZenSubActivity, 62)
                container.addView(d, lp)
            }
            first = false
            container.addView(v, LinearLayout.LayoutParams(-1, -2))
        }

        fun attach(host: LinearLayout) {
            val lp = LinearLayout.LayoutParams(-1, -2)
            lp.topMargin = Fx.dp(this@ZenSubActivity, ZenTokens.GAP_SECTION_DP)
            host.addView(container, lp)
        }
    }
}
