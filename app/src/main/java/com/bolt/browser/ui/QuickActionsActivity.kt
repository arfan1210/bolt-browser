package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.Prefs
import com.bolt.browser.util.QuickActions
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.3.38 — the QUICK ACTIONS settings screen (new code → Kotlin, per the
 * README language rule). FIELD FIX: "I want the quick actions to be
 * customisable in the settings, it works though" — the remapping UI used to
 * be a two-level nested sheet inside Appearance; it is now a real screen
 * with one row per toolbar button, the CURRENT action as a value chip, and a
 * one-tap remap sheet (per-button allowed lists keep every menu short).
 *
 * Entry points: Appearance → Interaction → "Long-press toolbar buttons",
 * and the Settings search index.
 *
 * v1.4.37-beta6 (WIP 7 P4): migrated onto [ZenSubActivity] (the shared
 * chrome); the rows list the CURRENT toolbar vocabulary — the merged
 * "overflow" slot + the retired reload button's absence ride automatically
 * through QuickActions.BUTTONS.
 */
class QuickActionsActivity : ZenSubActivity() {

    override val zenTitle
        get() = getString(R.string.long_press_actions)

    private lateinit var prefs: Prefs
    private var rows: LinearLayout? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        prefs = Prefs.get(this)
        super.onCreate(savedInstanceState)
    }

    override fun buildContent(list: LinearLayout) {
        val intro = TextView(this)
        intro.text = getString(R.string.long_press_actions_desc)
        intro.textSize = 13f
        intro.setTextColor(ZenTokens.textSecondary(this))
        intro.setPadding(0, 0, 0, Fx.dp(this, 10))
        list.addView(intro, LinearLayout.LayoutParams(-1, -2))

        rows = LinearLayout(this)
        rows!!.orientation = LinearLayout.VERTICAL
        list.addView(rows, LinearLayout.LayoutParams(-1, -2))
        buildRows()

        val reset = Ui.quiet(this, "Reset all to defaults")
        reset.setOnClickListener {
            Ui.tap(it)
            for (b in QuickActions.BUTTONS) prefs.set("lp_$b", QuickActions.defaultFor(b))
            buildRows()
        }
        val rlp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        rlp.topMargin = Fx.dp(this, 16)
        list.addView(reset, rlp)
    }

    private fun buildRows() {
        val host = rows ?: return
        host.removeAllViews()
        for (button in QuickActions.BUTTONS) {
            host.addView(buttonRow(button))
        }
    }

    /** one toolbar button: label + current action chip + chevron; tap = remap. */
    private fun buttonRow(button: String): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = ZenTokens.cardBg(this)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 8)   // the item-gap law
        row.layoutParams = lp

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val title = TextView(this)
        title.text = QuickActions.buttonLabel(this, button)
        title.textSize = 16f
        title.typeface = Ui.medium()
        title.setTextColor(ZenTokens.textPrimary(this))
        col.addView(title, LinearLayout.LayoutParams(-1, -2))
        val sub = TextView(this)
        sub.text = currentLabel(button)
        sub.textSize = 13f
        sub.setTextColor(ZenTokens.textSecondary(this))
        col.addView(sub, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))

        val chev = ImageView(this)
        chev.setImageResource(R.drawable.ic_chevron)
        chev.setColorFilter(Fx.dim(this))
        val clp = LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18))
        clp.leftMargin = Fx.dp(this, 6)
        row.addView(chev, clp)

        row.setOnClickListener {
            Ui.tap(it)
            val acts = QuickActions.actionsFor(button)
            val cur = prefs.lpAction(button, QuickActions.defaultFor(button))
            var sel = -1
            val labels = ArrayList<String>()
            for (a in acts) {
                labels.add(QuickActions.label(this, a))
                if (a == cur) sel = labels.size - 1
            }
            Ui.choiceSheet(this, QuickActions.buttonLabel(this, button),
                    labels.toTypedArray(), sel) { pick ->
                if (pick in acts.indices) {
                    prefs.set("lp_$button", acts[pick])
                    buildRows()
                }
            }
        }
        return row
    }

    private fun currentLabel(button: String): String {
        val cur = prefs.lpAction(button, QuickActions.defaultFor(button))
        return "Long-press → " + QuickActions.label(this, cur)
    }
}
