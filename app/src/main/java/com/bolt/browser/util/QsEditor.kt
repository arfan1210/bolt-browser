package com.bolt.browser.util

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Context
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.recyclerview.widget.GridLayoutManager
import androidx.recyclerview.widget.ItemTouchHelper
import androidx.recyclerview.widget.RecyclerView
import com.bolt.browser.R

/**
 * v1.4.37-beta13 (P3) — THE QUICK SETTINGS GRID EDITOR (the maintainer's
 * ask: "make the quick settings customizable in the quick settings view
 * in the grid form instead of the awkward list dragging it needs now").
 *
 * ONE builder, TWO doors: the in-sheet EDIT MODE (the Customize tile now
 * re-renders the quick settings sheet with THIS editor as its body — the
 * customization happens where the tiles live) and the QuickTilesActivity
 * screen (the deep tree's "Quick Settings" row — the same grid, one hop
 * from All settings). The awkward vertical list with drag handles is
 * RETIRED: the editor is the SAME GRID the sheet itself renders —
 *
 *   [ON THE SHEET]   the active tiles as tiles — tap = remove (it slides
 *                    to Available below), hold-drag = the launcher-style
 *                    4-way reorder (per-swap commits, an interrupted
 *                    drag still leaves a consistent order);
 *   [AVAILABLE]      the pool as tiles — tap = add (the tile lands at the
 *                    active set's end); hold still explains;
 *   [THE DOCK LINE]   the fixed last line's THREE slots — every slot is
 *                    customizable but POSITION-LOCKED (v1.4.37-beta14,
 *                    the maintainer's ask), each row swapping through the
 *                    shared choice sheet;
 *   [RESET]          the quiet reset row.
 *
 * Every mutation persists immediately (QuickTiles.save / QuickTiles.saveDock)
 * — the sheet re-reads on its next render, and the editor re-reads on
 * every rebuild (the model is the preference, never a cache).
 *
 * THE PINNED-TILE LAW: the Customize tile never appears here — it is not
 * in the user's registry, it is always the very last tile of the matrix.
 *
 * v1.4.37-beta14 (P3) — THE CANONICAL GEOMETRY: the editor's tiles render
 * at the SAME side and the SAME even gaps the sheet matrix paints
 * (Ui.gridSide / Ui.gridGap — one dimension everywhere; the span math
 * lands each cell on exactly side x side).
 *
 * v1.4.37-beta17 (P1) — THE SQUARE-ER GEOMETRY: the editor's cells ride
 * the matrix's own numbers (Ui.matrixTileW / Ui.matrixGap) so the
 * customization grid renders the tile the SHEET renders — the wide
 * square-ish cell the 4×4 spread lands, not the small canonical square
 * (the editor must preview the real anatomy or a drag reads wrong).
 */
object QsEditor {

    /** the editor item model (a flat list the GridLayoutManager spans). */
    private sealed class Item {
        class Caption(val text: String) : Item()
        class Active(val tile: QuickTiles.Tile) : Item()
        class Available(val tile: QuickTiles.Tile) : Item()
        class DockSlot(val slot: Int) : Item()
        object Reset : Item()
    }

    /** the dock-slot row labels (left / middle / right). */
    private val slotNames = arrayOf("The left button", "The middle button",
            "The right button")

    /**
     * builds the editor: a vertically-scrolling GRID RecyclerView. The
     * caller hosts it at match-parent size (the sheet body or the screen).
     * [onDockChanged] fires after any dock-slot swap commits — the host
     * re-renders its own dock line (the sheet's fixed last line).
     */
    @JvmStatic
    @JvmOverloads
    fun build(a: Activity, onDockChanged: Runnable? = null): RecyclerView {
        val adapter = EditorAdapter(a, onDockChanged)
        val rv = RecyclerView(a)
        rv.overScrollMode = View.OVER_SCROLL_NEVER
        // v1.4.37-beta14 (P3) — THE CANONICAL GEOMETRY: the span count +
        // the side/gap ride the shared helpers (the SAME grid the sheet
        // paints), and the item margins carry the half-gap so every
        // editor cell lands on the matrix's own square-ish tile
        // v1.4.37-beta17 (P1): the cells ride the CAPPED matrix gap and
        // the WIDE matrix tile — the editor previews the real anatomy
        val cols = Ui.gridCols(a)
        val gap = Ui.matrixGap(a)
        val lm = GridLayoutManager(a, cols)
        lm.spanSizeLookup = object : GridLayoutManager.SpanSizeLookup() {
            override fun getSpanSize(position: Int): Int =
                    if (adapter.currentItems.getOrNull(position) is Item.Active
                            || adapter.currentItems.getOrNull(position) is Item.Available)
                        1 else cols
        }
        rv.layoutManager = lm
        rv.adapter = adapter
        ItemTouchHelper(EditorDrag(adapter)).attachToRecyclerView(rv)
        // the span math: span width = tileW + gap exactly (the padding
        // derives from the real screen width), so a cell minus its
        // half-gap margins is the matrix's wide tile
        val w = a.resources.displayMetrics.widthPixels
        val tileW = Ui.matrixTileW(a)
        val spanW = tileW + gap
        val padX = ((w - cols * spanW) / 2).coerceAtLeast(0)
        rv.setPadding(padX, Fx.dp(a, 4), padX, Fx.dp(a, 8))
        rv.clipToPadding = false
        return rv
    }

    /** the adapter (the model IS the live preference — never a cache). */
    private class EditorAdapter(val a: Activity, val onDockChanged: Runnable?)
        : RecyclerView.Adapter<RecyclerView.ViewHolder>() {

        var currentItems: List<Item> = emptyList()
            private set

        init { rebuild() }

        private fun rebuild() {
            val out = mutableListOf<Item>()
            out.add(Item.Caption("On the sheet"))
            for (t in QuickTiles.active(a)) out.add(Item.Active(t))
            out.add(Item.Caption("Available"))
            val avail = QuickTiles.available(a)
            if (avail.isEmpty()) out.add(Item.Caption("Everything is on the sheet"))
            else for (t in avail) out.add(Item.Available(t))
            out.add(Item.Caption("The dock line — locked in place"))
            for (slot in 0..2) out.add(Item.DockSlot(slot))
            out.add(Item.Reset)
            currentItems = out
        }

        /** re-read the model + repaint (add / remove / dock-swap commits). */
        fun notifyRepaint() {
            rebuild()
            notifyDataSetChanged()
        }

        /** a drag swap: commit the model, glide the flat position. */
        fun commitMove(from: Int, to: Int) {
            rebuild()
            notifyItemMoved(from, to)
        }

        /** the active section's adapter range (the drag law). */
        fun activeAt(position: Int): Boolean =
                position >= 0 && position < currentItems.size
                        && currentItems[position] is Item.Active

        override fun getItemCount(): Int = currentItems.size

        override fun getItemViewType(position: Int): Int = when (currentItems[position]) {
            is Item.Caption -> 0
            is Item.Active -> 1
            is Item.Available -> 2
            is Item.DockSlot -> 3
            is Item.Reset -> 4
        }

        override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): RecyclerView.ViewHolder {
            val v = when (viewType) {
                // v1.4.37-beta17 (P2): the captions own their air explicitly
                // (the pure-text label + RV margins — the one-rhythm law)
                0 -> Ui.sectionLabel(parent.context, "").also {
                    val clp = RecyclerView.LayoutParams(-1, -2)
                    clp.topMargin = Fx.dp(parent.context, 26)
                    clp.bottomMargin = Fx.dp(parent.context, 10)
                    it.layoutParams = clp
                }
                1 -> cellWrap(parent.context)
                2 -> cellWrap(parent.context)
                3 -> dockRow(parent.context)
                else -> resetRow(parent.context)
            }
            return object : RecyclerView.ViewHolder(v) {}
        }

        override fun onBindViewHolder(h: RecyclerView.ViewHolder, position: Int) {
            try {
                when (val it = currentItems[position]) {
                    is Item.Caption -> (h.itemView as TextView).text = it.text
                    is Item.Active -> bindCell(h.itemView, it.tile, true)
                    is Item.Available -> bindCell(h.itemView, it.tile, false)
                    is Item.DockSlot -> bindDockRow(h.itemView as LinearLayout, it.slot)
                    is Item.Reset -> Unit
                }
            } catch (ignored: Throwable) {}
        }

        /** one tile cell wrapper: [host frame at the matrix's wide tile]
         * (the active arm overlays its × badge inside the host; the item
         * margins carry the half-gaps — horizontal from the capped
         * matrix spread, vertical from its quarter-tighter rhythm — so
         * the cell lands on the SAME wide square-ish tile the sheet
         * renders; v1.4.37-beta17 (P1): the cell is Ui.matrixTileW wide
         * and as tall — the square-er anatomy, not the small square). */
        private fun cellWrap(ctx: Context): View {
            val wrap = FrameLayout(ctx)
            val host = FrameLayout(ctx)
            host.tag = "host"
            val cellSide = Ui.matrixTileW(a)
            wrap.addView(host, FrameLayout.LayoutParams(-1, cellSide))
            val gap = Ui.matrixGap(a)
            val gapV = Ui.matrixGapV(a)
            val lp = RecyclerView.LayoutParams(-1, cellSide)
            lp.setMargins(gap / 2, gapV / 2, gap / 2, gapV / 2)
            wrap.layoutParams = lp
            return wrap
        }

        private fun bindCell(v: View, t: QuickTiles.Tile, activeArm: Boolean) {
            val host = (v as FrameLayout).findViewWithTag<FrameLayout>("host")
            host.removeAllViews()
            val cell = if (activeArm) {
                // NO hold-to-explain on the active cell — the LONG-PRESS owns
                // the 4-way drag (the launcher law); the sub says the tap.
                Ui.zenTile(a, t.icon, t.label, "Tap to remove", false, null,
                        Runnable { removeTile(t) })
            } else {
                Ui.zenTile(a, t.icon, t.label, "Tap to add", false, t.hint,
                        Runnable { addTile(t) })
            }
            host.addView(cell, FrameLayout.LayoutParams(-1, -1))
            if (activeArm) {
                // the × badge — the remove affordance, inside the corner
                val x = ImageView(a)
                x.setImageResource(R.drawable.ic_close)
                x.setColorFilter(0xFFEF4444.toInt())
                val badge = GradientDrawable()
                badge.shape = GradientDrawable.OVAL
                badge.setColor((ZenTokens.card(a) and 0x00FFFFFF) or 0xF2000000.toInt())
                badge.setStroke(Math.max(1, Fx.dp(a, 1)), 0xFFEF4444.toInt())
                x.background = badge
                val blp = FrameLayout.LayoutParams(Fx.dp(a, 18), Fx.dp(a, 18),
                        Gravity.TOP or Gravity.END)
                blp.topMargin = Fx.dp(a, 3)
                blp.rightMargin = Fx.dp(a, 3)
                x.setOnClickListener { removeTile(t) }
                host.addView(x, blp)
            }
        }

        private fun removeTile(t: QuickTiles.Tile) {
            val live = QuickTiles.active(a)
            if (live.remove(t)) {
                QuickTiles.save(a, live.map { it.id })
                Fx.toast(a, t.label + " moved to Available")
                notifyRepaint()
            }
        }

        private fun addTile(t: QuickTiles.Tile) {
            val live = QuickTiles.active(a).toMutableList()
            if (!live.contains(t)) {
                live.add(t)
                QuickTiles.save(a, live.map { it.id })
                Fx.toast(a, t.label + " added to the sheet")
                notifyRepaint()
            }
        }

        // ---- the dock line's rows (three customizable POSITION-LOCKED
        // slots — the beta14 three-slot law)
        private fun dockRow(ctx: Context): View {
            val row = LinearLayout(ctx)
            row.orientation = LinearLayout.HORIZONTAL
            row.gravity = Gravity.CENTER_VERTICAL
            row.background = ZenTokens.cardBg(ctx)
            row.minimumHeight = Fx.dp(ctx, 54)
            row.setPadding(Fx.dp(ctx, 14), Fx.dp(ctx, 10), Fx.dp(ctx, 14), Fx.dp(ctx, 10))
            return row
        }

        private fun bindDockRow(row: LinearLayout, slot: Int) {
            row.removeAllViews()
            val t = QuickTiles.dockTile(a, slot)
            val ic = ImageView(a)
            ic.setImageResource(t.icon)
            ic.setColorFilter(if ("poweroff" == t.id) 0xFFEF4444.toInt()
                    else Fx.accent(a))
            row.addView(ic, LinearLayout.LayoutParams(Fx.dp(a, 22), Fx.dp(a, 22)))
            val col = LinearLayout(a)
            col.orientation = LinearLayout.VERTICAL
            val name = TextView(a)
            name.text = slotNames[slot]
            name.textSize = 15f
            name.typeface = Ui.medium()
            name.setTextColor(ZenTokens.textPrimary(a))
            name.maxLines = 1
            col.addView(name, LinearLayout.LayoutParams(-1, -2))
            val subline = TextView(a)
            subline.text = t.label + " — tap to change"
            subline.textSize = 12.5f
            subline.setTextColor(Fx.dim(a))
            subline.maxLines = 1
            col.addView(subline, LinearLayout.LayoutParams(-1, -2))
            val clp = LinearLayout.LayoutParams(0, -2, 1f)
            clp.leftMargin = Fx.dp(a, 13)
            row.addView(col, clp)
            val chev = ImageView(a)
            chev.setImageResource(R.drawable.ic_chevron)
            chev.setColorFilter(Fx.dim(a))
            row.addView(chev, LinearLayout.LayoutParams(Fx.dp(a, 18), Fx.dp(a, 18)))
            MenuCards.press(row)
            val slotWord = when (slot) { 0 -> "left"; 2 -> "right"; else -> "middle" }
            BoltHintPopup.attach(row, slotNames[slot],
                    "The dock line's $slotWord tile is yours — locked in position, " +
                            "swappable from the pool.")
            row.setOnClickListener {
                Ui.tap(it)
                pickDockNow(slot)
            }
        }

        /** the dock picker (the shared choice sheet, over whatever is open). */
        fun pickDockNow(slot: Int) {
            pickDock(a, slot) { notifyRepaint(); onDockChanged?.run() }
        }

        // ---- the reset row (the quiet pill)
        private fun resetRow(ctx: Context): View {
            val b = Ui.quiet(ctx, "Reset tiles to default")
            val lp = LinearLayout.LayoutParams(-1, Fx.dp(ctx, 48))
            lp.topMargin = Fx.dp(ctx, 14)
            lp.bottomMargin = Fx.dp(ctx, 8)
            b.layoutParams = lp
            b.setOnClickListener {
                Ui.tap(it)
                QuickTiles.reset(ctx)
                // v1.4.37-beta15 (P5): the Reset restores the DOCK line's
                // promised defaults too — the bar's Bolt AI / All
                // settings / Power off trio is always reachable from
                // the customizer (the "not editable" corpse's cure)
                QuickTiles.resetDock(ctx)
                Fx.toast(ctx, "Default tiles and dock restored")
                notifyRepaint()
                onDockChanged?.run()
            }
            return b
        }
    }

    /**
     * THE DOCK PICKER — the one shared door for a dock slot's swap (the
     * sheet's own dock tiles in edit mode AND the editor's rows all ride
     * this; the picker commits, the host re-renders itself).
     */
    @JvmStatic
    @JvmOverloads
    fun pickDock(a: Activity, slot: Int, onPicked: Runnable? = null) {
        val pool = QuickTiles.DOCK_POOL.mapNotNull { QuickTiles.byId(it) }
        val names = pool.map { it.label }.toTypedArray()
        val cur = QuickTiles.dockTile(a, slot)
        val sel = pool.indexOfFirst { it.id == cur.id }.coerceAtLeast(0)
        val slotWord = when (slot) { 0 -> "left"; 2 -> "right"; else -> "middle" }
        Ui.choiceSheet(a, "The $slotWord button", names, sel) { w ->
            if (w in pool.indices) {
                QuickTiles.saveDock(a, slot, pool[w].id)
                Fx.toast(a, "The $slotWord button is now " + pool[w].label)
            }
            onPicked?.run()
        }
    }

    /**
     * THE LAUNCHER-STYLE REORDER: hold-drag an active tile, it swaps with
     * its grid neighbours on every crossing (per-swap commits through
     * QuickTiles.save — an interrupted drag still leaves a consistent
     * order; the same law the old list drag rode). [canDropOver] keeps the
     * drag INSIDE the active section (captions, available tiles and the
     * rows are not drop targets).
     */
    private class EditorDrag(val ad: EditorAdapter) : ItemTouchHelper.Callback() {

        private fun draggable(vh: RecyclerView.ViewHolder?): Boolean {
            val p = vh?.bindingAdapterPosition ?: return false
            return ad.activeAt(p)
        }

        override fun getMovementFlags(rv: RecyclerView, vh: RecyclerView.ViewHolder): Int =
                if (draggable(vh)) makeMovementFlags(
                        ItemTouchHelper.UP or ItemTouchHelper.DOWN
                                or ItemTouchHelper.LEFT or ItemTouchHelper.RIGHT, 0)
                else 0

        override fun canDropOver(rv: RecyclerView, current: RecyclerView.ViewHolder,
                target: RecyclerView.ViewHolder): Boolean = draggable(target)

        override fun onMove(rv: RecyclerView, a: RecyclerView.ViewHolder,
                b: RecyclerView.ViewHolder): Boolean {
            val from = a.bindingAdapterPosition
            val to = b.bindingAdapterPosition
            if (from == RecyclerView.NO_POSITION || to == RecyclerView.NO_POSITION
                    || from == to || !draggable(a) || !draggable(b)) return false
            val aObj = (ad.currentItems.getOrNull(from) as? Item.Active)?.tile ?: return false
            val bObj = (ad.currentItems.getOrNull(to) as? Item.Active)?.tile ?: return false
            val live = QuickTiles.active(rv.context).toMutableList()
            val f = live.indexOf(aObj)
            val t = live.indexOf(bObj)
            if (f < 0 || t < 0) return false
            live.add(t, live.removeAt(f))
            QuickTiles.save(rv.context, live.map { it.id })
            ad.commitMove(from, to)
            return true
        }

        override fun onSwiped(vh: RecyclerView.ViewHolder, dir: Int) { /* no swipe */ }

        override fun onSelectedChanged(vh: RecyclerView.ViewHolder?, actionState: Int) {
            super.onSelectedChanged(vh, actionState)
            if (vh != null && actionState == ItemTouchHelper.ACTION_STATE_DRAG) {
                vh.itemView.elevation = Fx.dp(vh.itemView.context, 6).toFloat()
                vh.itemView.alpha = 0.92f
            }
        }

        override fun clearView(rv: RecyclerView, vh: RecyclerView.ViewHolder) {
            super.clearView(rv, vh)
            vh.itemView.elevation = 0f
            vh.itemView.alpha = 1f
        }

        override fun isLongPressDragEnabled(): Boolean = true
    }
}
