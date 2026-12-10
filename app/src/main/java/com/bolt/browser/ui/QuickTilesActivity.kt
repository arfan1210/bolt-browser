package com.bolt.browser.ui

import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.ImageButton
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.recyclerview.widget.ItemTouchHelper
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.bolt.browser.R
import com.bolt.browser.util.BoltHintPopup
import com.bolt.browser.util.Fx
import com.bolt.browser.util.MenuCards
import com.bolt.browser.util.QuickTiles
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.4.37-beta11 (P1) — THE QUICK SETTINGS CUSTOMIZER (the maintainer's
 * round ask + Gemini's spec): two clean sections — ACTIVE TILES (drag the
 * handle to reorder, the trailing x removes) and AVAILABLE TILES (the +
 * adds), plus Reset to default. Every mutation persists immediately
 * through QuickTiles.save (the sheet re-reads on its next open).
 *
 * The drag rides the group sheet's own law: ItemTouchHelper UP|DOWN with
 * per-swap commits (notifyItemMoved) — even an interrupted drag leaves a
 * consistent order behind.
 */
class QuickTilesActivity : ZenSubActivity() {

    override val zenTitle = "Customize Quick Settings"

    private val active = ArrayList<QuickTiles.Tile>()
    private lateinit var activeRv: RecyclerView
    private lateinit var availHost: LinearLayout
    private var emptyLine: TextView? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        Fx.theme(this)
        super.onCreate(savedInstanceState)
    }

    override fun buildContent(host: LinearLayout) {
        active.addAll(QuickTiles.active(this))

        addSection(host, "ACTIVE TILES")
        val cap = TextView(this)
        cap.text = "Hold and drag to reorder — the \u00d7 removes"
        cap.textSize = 12.5f
        cap.setTextColor(Fx.dim(this))
        cap.setPadding(Fx.dp(this, 4), 0, Fx.dp(this, 4), Fx.dp(this, 8))
        host.addView(cap, LinearLayout.LayoutParams(-1, -2))

        activeRv = RecyclerView(this)
        activeRv.layoutManager = LinearLayoutManager(this)
        activeRv.isNestedScrollingEnabled = false
        activeRv.overScrollMode = View.OVER_SCROLL_NEVER
        activeRv.adapter = ActAdapter()
        host.addView(activeRv, LinearLayout.LayoutParams(-1, -2))
        ItemTouchHelper(dragCb).attachToRecyclerView(activeRv)

        emptyLine = TextView(this)
        emptyLine?.text = "No tiles — the sheet will show the default set"
        emptyLine?.textSize = 13f
        emptyLine?.setTextColor(Fx.dim(this))
        emptyLine?.setPadding(Fx.dp(this, 4), Fx.dp(this, 4), Fx.dp(this, 4), 0)
        host.addView(emptyLine, LinearLayout.LayoutParams(-1, -2))

        addSection(host, "AVAILABLE TILES")
        availHost = LinearLayout(this)
        availHost.orientation = LinearLayout.VERTICAL
        host.addView(availHost, LinearLayout.LayoutParams(-1, -2))

        val reset = Ui.quiet(this, "Reset to default")
        reset.setOnClickListener {
            Ui.tap(it)
            QuickTiles.reset(this)
            active.clear()
            active.addAll(QuickTiles.active(this))
            activeRv.adapter?.notifyDataSetChanged()
            rebuildAvail()
            Fx.toast(this, "Default tile set restored")
        }
        val rlp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        rlp.topMargin = Fx.dp(this, 16)
        host.addView(reset, rlp)

        rebuildAvail()
        syncEmpty()
    }

    private fun persist() = QuickTiles.save(this, active.map { it.id })

    private fun syncEmpty() {
        emptyLine?.visibility = if (active.isEmpty()) View.VISIBLE else View.GONE
    }

    private fun rebuildAvail() {
        availHost.removeAllViews()
        for (t in QuickTiles.available(this)) {
            val row = LinearLayout(this)
            row.orientation = LinearLayout.HORIZONTAL
            row.gravity = Gravity.CENTER_VERTICAL
            row.background = ZenTokens.cardBg(this)
            row.setPadding(Fx.dp(this, 14), Fx.dp(this, 12), Fx.dp(this, 14), Fx.dp(this, 12))

            val ic = ImageView(this)
            ic.setImageResource(t.icon)
            ic.setColorFilter(ZenTokens.textPrimary(this))
            row.addView(ic, LinearLayout.LayoutParams(Fx.dp(this, 22), Fx.dp(this, 22)))

            val col = LinearLayout(this)
            col.orientation = LinearLayout.VERTICAL
            val name = TextView(this)
            name.text = t.label
            name.textSize = 15f
            name.typeface = Ui.medium()
            name.setTextColor(ZenTokens.textPrimary(this))
            name.maxLines = 1
            name.ellipsize = android.text.TextUtils.TruncateAt.END
            col.addView(name, LinearLayout.LayoutParams(-1, -2))
            val hint = TextView(this)
            hint.text = t.hint
            hint.textSize = 12.5f
            hint.setTextColor(Fx.dim(this))
            hint.maxLines = 2
            hint.ellipsize = android.text.TextUtils.TruncateAt.END
            col.addView(hint, LinearLayout.LayoutParams(-1, -2))
            val clp = LinearLayout.LayoutParams(0, -2, 1f)
            clp.leftMargin = Fx.dp(this, 12)
            clp.rightMargin = Fx.dp(this, 10)
            row.addView(col, clp)

            val add = ImageButton(this)
            add.setImageResource(R.drawable.ic_plus)
            add.background = null
            add.setColorFilter(Fx.accent(this))
            add.setOnClickListener {
                Ui.tap(it)
                active.add(t)
                activeRv.adapter?.notifyItemInserted(active.size - 1)
                persist(); rebuildAvail(); syncEmpty()
            }
            row.addView(add, LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40)))
            MenuCards.press(row)
            row.setOnClickListener {
                Ui.tap(it)
                active.add(t)
                activeRv.adapter?.notifyItemInserted(active.size - 1)
                persist(); rebuildAvail(); syncEmpty()
            }
            BoltHintPopup.attach(row, "Add " + t.label, t.hint)
            val lp = LinearLayout.LayoutParams(-1, -2)
            lp.topMargin = Fx.dp(this, 8)
            availHost.addView(row, lp)
        }
        if (QuickTiles.available(this).isEmpty()) {
            val none = TextView(this)
            none.text = "Everything is on the sheet"
            none.textSize = 13f
            none.setTextColor(Fx.dim(this))
            none.setPadding(Fx.dp(this, 4), Fx.dp(this, 6), Fx.dp(this, 4), 0)
            availHost.addView(none, LinearLayout.LayoutParams(-1, -2))
        }
    }

    /** the active-tiles list: [drag handle] [icon] [label + kind] [x]. */
    private inner class ActAdapter : RecyclerView.Adapter<ActAdapter.Holder>() {
        inner class Holder(v: View) : RecyclerView.ViewHolder(v)

        override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): Holder {
            val row = LinearLayout(this@QuickTilesActivity)
            row.orientation = LinearLayout.HORIZONTAL
            row.gravity = Gravity.CENTER_VERTICAL
            row.background = ZenTokens.cardBg(this@QuickTilesActivity)
            row.setPadding(Fx.dp(this@QuickTilesActivity, 12),
                    Fx.dp(this@QuickTilesActivity, 10),
                    Fx.dp(this@QuickTilesActivity, 8),
                    Fx.dp(this@QuickTilesActivity, 10))
            return Holder(row)
        }

        override fun onBindViewHolder(h: Holder, pos: Int) {
            try {
                val row = h.itemView as LinearLayout
                row.removeAllViews()
                val t = active[pos]

                val handle = ImageView(this@QuickTilesActivity)
                handle.setImageResource(R.drawable.ic_menu_3bars)
                handle.setColorFilter(Fx.dim(this@QuickTilesActivity))
                handle.contentDescription = "Reorder"
                row.addView(handle, LinearLayout.LayoutParams(Fx.dp(this@QuickTilesActivity, 20), Fx.dp(this@QuickTilesActivity, 44)))

                val ic = ImageView(this@QuickTilesActivity)
                ic.setImageResource(t.icon)
                ic.setColorFilter(Fx.accent(this@QuickTilesActivity))
                val ilp = LinearLayout.LayoutParams(Fx.dp(this@QuickTilesActivity, 22), Fx.dp(this@QuickTilesActivity, 22))
                ilp.leftMargin = Fx.dp(this@QuickTilesActivity, 10)
                row.addView(ic, ilp)

                val col = LinearLayout(this@QuickTilesActivity)
                col.orientation = LinearLayout.VERTICAL
                val name = TextView(this@QuickTilesActivity)
                name.text = t.label
                name.textSize = 15f
                name.typeface = Ui.medium()
                name.setTextColor(ZenTokens.textPrimary(this@QuickTilesActivity))
                name.maxLines = 1
                name.ellipsize = android.text.TextUtils.TruncateAt.END
                col.addView(name, LinearLayout.LayoutParams(-1, -2))
                val kind = TextView(this@QuickTilesActivity)
                kind.text = when (t.kind) {
                    QuickTiles.TOGGLE -> "Toggle"
                    QuickTiles.STATE -> "Multi-state"
                    else -> "Action"
                }
                kind.textSize = 12f
                kind.setTextColor(Fx.dim(this@QuickTilesActivity))
                col.addView(kind, LinearLayout.LayoutParams(-1, -2))
                val clp = LinearLayout.LayoutParams(0, -2, 1f)
                clp.leftMargin = Fx.dp(this@QuickTilesActivity, 12)
                clp.rightMargin = Fx.dp(this@QuickTilesActivity, 10)
                row.addView(col, clp)

                val rm = ImageButton(this@QuickTilesActivity)
                rm.setImageResource(R.drawable.ic_close)
                rm.background = null
                rm.setColorFilter(Fx.dim(this@QuickTilesActivity))
                rm.contentDescription = "Remove"
                rm.setOnClickListener {
                    Ui.tap(it)
                    val p = h.bindingAdapterPosition
                    if (p >= 0 && p < active.size) {
                        active.removeAt(p)
                        notifyItemRemoved(p)
                        persist(); rebuildAvail(); syncEmpty()
                    }
                }
                row.addView(rm, LinearLayout.LayoutParams(Fx.dp(this@QuickTilesActivity, 40), Fx.dp(this@QuickTilesActivity, 40)))
                MenuCards.press(row)
                BoltHintPopup.attach(row, t.label, t.hint)
            } catch (ignored: Throwable) {}
        }

        override fun getItemCount(): Int = active.size
    }

    /** the drag: per-swap commits (the group sheet's own law — an
     *  interrupted drag still leaves a consistent order). */
    private val dragCb = object : ItemTouchHelper.SimpleCallback(
            ItemTouchHelper.UP or ItemTouchHelper.DOWN, 0) {
        override fun onMove(rv: RecyclerView, a: RecyclerView.ViewHolder,
                b: RecyclerView.ViewHolder): Boolean {
            val from = a.bindingAdapterPosition; val to = b.bindingAdapterPosition
            if (from == RecyclerView.NO_POSITION || to == RecyclerView.NO_POSITION
                    || from == to) return false
            if (to > active.size - 1 || from > active.size - 1) return false
            active.add(to, active.removeAt(from))
            activeRv.adapter?.notifyItemMoved(from, to)
            persist()
            return true
        }
        override fun onSwiped(vh: RecyclerView.ViewHolder, dir: Int) { /* no swipe */ }
        override fun getMovementFlags(rv: RecyclerView, vh: RecyclerView.ViewHolder): Int =
                makeMovementFlags(ItemTouchHelper.UP or ItemTouchHelper.DOWN, 0)
        override fun onSelectedChanged(vh: RecyclerView.ViewHolder?, actionState: Int) {
            super.onSelectedChanged(vh, actionState)
            if (vh != null && actionState == ItemTouchHelper.ACTION_STATE_DRAG) {
                vh.itemView.elevation = Fx.dp(this@QuickTilesActivity, 6).toFloat()
                vh.itemView.alpha = 0.92f
            }
        }
        override fun clearView(rv: RecyclerView, vh: RecyclerView.ViewHolder) {
            super.clearView(rv, vh)
            vh.itemView.elevation = 0f
            vh.itemView.alpha = 1f
        }
    }
}
