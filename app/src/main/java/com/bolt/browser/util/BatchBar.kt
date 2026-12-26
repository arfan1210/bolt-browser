package com.bolt.browser.util

import android.app.Activity
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView

/**
 * v1.4.37-beta83 (P1) — THE SHARED BATCH BAR: the bottom action bar of
 * the batch/multi-select law, one reusable helper every list rides (the
 * BaseListActivity screens, the Downloads grid, Watch Later, Tab Trash,
 * the per-site managers):
 *
 *   [ count live ]   SELECT ALL   CLEAR   DELETE (n)
 *
 *  - the count updates live on every tap-toggle ([update]);
 *  - DELETE asks FIRST — the destructive sweep never rides a bare tap
 *    (the §5 law, the TabTrash Empty-Trash precedent): a ZEN ask sheet
 *    with the noun the caller names ("downloads + their files",
 *    "bookmarks", "hosts"...);
 *  - CLEAR is the clean exit (the bar leaves, the rows go back to their
 *    normal single-tap actions — the caller's exit hook);
 *  - every bar button carries the PressFx observer itself (the round's
 *    own dogfood) and the bar rides the 16dp card surface + hairline
 *    (the zen row anatomy) as an overlay pinned to the window's content
 *    frame — no host layout is disturbed, any screen can host it.
 */
object BatchBar {

    private const val RED = 0xFFEF4444.toInt()   // the destructive family colour

    /** show the bar pinned to the bottom of [act]'s content frame.
     *  [noun] rides the confirm sheet's question; [onDelete] runs AFTER
     *  the confirm; [onClear] is the clean exit (caller re-renders). */
    @JvmStatic
    fun show(act: Activity, count: Int, noun: String,
             onSelAll: Runnable, onClear: Runnable, onDelete: Runnable): View {
        val pad = Fx.dp(act, 14)
        val bar = LinearLayout(act)
        bar.orientation = LinearLayout.HORIZONTAL
        bar.gravity = Gravity.CENTER_VERTICAL
        bar.setPadding(pad, pad - Fx.dp(act, 4), pad, pad - Fx.dp(act, 4))
        try { bar.background = Ui.rowBg(act) } catch (ignored: Throwable) {}

        val cnt = TextView(act)
        cnt.text = count.toString() + " selected"
        cnt.textSize = 15f
        cnt.typeface = Ui.medium()
        cnt.setTextColor(Fx.txt(act))
        cnt.tag = "count"
        bar.addView(cnt, LinearLayout.LayoutParams(0, -2, 1f))

        val all = chip(act, "Select all", Fx.accentText(act))
        all.setOnClickListener { v ->
            Ui.tap(v)
            onSelAll.run()
        }
        bar.addView(all, LinearLayout.LayoutParams(-2, -2).apply {
            marginEnd = pad
        })

        val clr = chip(act, "Clear", Fx.dim(act))
        clr.setOnClickListener { v ->
            Ui.tap(v)
            onClear.run()
        }
        bar.addView(clr, LinearLayout.LayoutParams(-2, -2).apply {
            marginEnd = pad
        })

        val del = chip(act, if (count > 0) "Delete ($count)" else "Delete", RED)
        del.setOnClickListener { v ->
            Ui.tap(v)
            val n = (bar.findViewWithTag<View>("count") as? TextView)?.text
                    ?.toString()?.split(" ")?.firstOrNull()?.toIntOrNull() ?: 0
            Ui.askSheet(act, "Delete $n $noun?", act.getString(
                    com.bolt.browser.R.string.yes), act.getString(
                    com.bolt.browser.R.string.no)) { onDelete.run() }
        }
        del.tag = "delete"
        bar.addView(del, LinearLayout.LayoutParams(-2, -2))

        PressFx.attach(all); PressFx.attach(clr); PressFx.attach(del)

        val host = act.findViewById<ViewGroup>(android.R.id.content)
        val lp = FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM)
        lp.leftMargin = pad; lp.rightMargin = pad; lp.bottomMargin = pad
        host.addView(bar, lp)
        return bar
    }

    /** the live count (+ the DELETE label) after a toggle. */
    @JvmStatic
    fun update(bar: View?, n: Int) {
        if (bar == null) return
        try {
            (bar.findViewWithTag<View>("count") as? TextView)?.text = n.toString() + " selected"
            (bar.findViewWithTag<View>("delete") as? TextView)?.text =
                    if (n > 0) "Delete ($n)" else "Delete"
        } catch (ignored: Throwable) {}
    }

    /** the bar leaves the screen (the clean exit). */
    @JvmStatic
    fun hide(bar: View?) {
        if (bar == null) return
        try {
            (bar.parent as? ViewGroup)?.removeView(bar)
        } catch (ignored: Throwable) {}
    }

    private fun chip(act: Activity, text: String, color: Int): TextView {
        val t = TextView(act)
        t.text = text
        t.textSize = 14f
        t.typeface = Ui.medium()
        t.setTextColor(color)
        t.isClickable = true
        return t
    }
}
