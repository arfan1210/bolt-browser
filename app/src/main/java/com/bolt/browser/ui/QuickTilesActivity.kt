package com.bolt.browser.ui

import android.os.Bundle
import android.widget.LinearLayout
import com.bolt.browser.util.Fx
import com.bolt.browser.util.QsEditor

/**
 * v1.4.37-beta11 (P1) — THE QUICK SETTINGS CUSTOMIZER (the maintainer's
 * round ask + Gemini's spec).
 *
 * v1.4.37-beta13 (P3) — THE GRID REWORK (the maintainer's ask: "make the
 * quick settings customizable in the quick settings view in the grid form
 * instead of the awkward list dragging it needs now"): the vertical list
 * with drag handles is RETIRED — this screen now hosts THE SAME GRID
 * EDITOR the quick settings sheet's own edit mode renders (QsEditor):
 * the active tiles as tiles (tap removes, hold-drag reorders 4-way), the
 * available pool as tiles (tap adds), the middle-button picker and the
 * reset row. ONE editor, TWO doors: the Customize tile opens it IN THE
 * SHEET; this screen stays the deep tree's own door (DeepSettings'
 * "Quick Settings" row) for when the sheet is not around.
 *
 * The screen carries zenScroll=false — the editor's RecyclerView owns
 * the scrolling (a RecyclerView inside the base ScrollView would never
 * scroll).
 */
class QuickTilesActivity : ZenSubActivity() {

    override val zenTitle = "Customize Quick Settings"
    override val zenScroll = false

    override fun onCreate(savedInstanceState: Bundle?) {
        Fx.theme(this)
        super.onCreate(savedInstanceState)
    }

    override fun buildContent(host: LinearLayout) {
        host.addView(QsEditor.build(this),
                LinearLayout.LayoutParams(-1, -1))
    }
}
