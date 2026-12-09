package com.bolt.browser.ui

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.MenuCards
import com.bolt.browser.util.Profiles
import com.bolt.browser.util.Ui
import com.bolt.browser.util.ZenTokens

/**
 * v1.3.39 — the ADDRESS & CARD PROFILES editor (new code → Kotlin;
 * menu-3 item 13). The store is AndroidKeyStore-encrypted (Profiles.kt);
 * this screen manages it behind the device-credential gate like the
 * password vault. Forms detected on pages get a "Fill profile" chip.
 *
 * v1.4.37-beta6 (WIP 7 P4) — THE ZEN PASS: migrated onto [ZenSubActivity]
 * (the shared chrome); the stock AlertDialog editor rides the ZEN sheet
 * (Ui.showSheet — the §5 law: no stock popups), with the Remove action as
 * a quiet destructive-red button instead of a buried neutral button.
 */
class ProfilesActivity : ZenSubActivity() {

    override val zenTitle = "Profiles"

    private var list: LinearLayout? = null
    private var emptyState: LinearLayout? = null

    override fun buildContent(root: LinearLayout) {
        list = LinearLayout(this)
        list!!.orientation = LinearLayout.VERTICAL
        root.addView(list, LinearLayout.LayoutParams(-1, -2))

        emptyState = Ui.emptyState(this, R.drawable.ic_person,
                "No profiles", "Save a name/address/card profile to fill matching forms")
        root.addView(emptyState, LinearLayout.LayoutParams(-1, -2))

        val add = Ui.filled(this, "Add profile")
        add.setOnClickListener { Ui.tap(it); showEditor(null) }
        val alp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        alp.topMargin = Fx.dp(this, 14)
        root.addView(add, alp)
        rebuild()
    }

    private fun rebuild() {
        val host = list ?: return
        host.removeAllViews()
        val ps = Profiles.list(this)
        emptyState?.visibility = if (ps.isEmpty()) View.VISIBLE else View.GONE
        for (p in ps) host.addView(profileRow(p))
    }

    private fun profileRow(p: Profiles.Profile): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = ZenTokens.cardBg(this)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = p.label
        t.textSize = 16f
        t.typeface = Ui.medium()
        t.setTextColor(ZenTokens.textPrimary(this))
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = listOfNotNull(p.name.ifEmpty { null }, p.email.ifEmpty { null },
                if (p.values["card"]?.isNotEmpty() == true) "•••• card" else null)
                .joinToString(" · ")
        s.textSize = 13f
        s.setTextColor(ZenTokens.textSecondary(this))
        s.maxLines = 1
        s.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))
        MenuCards.explain(row, this, p.label,
                "Encrypted profile (name, address, card) — offered as a one-tap fill on matching forms.")
        row.setOnClickListener { showEditor(p) }
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 8)   // the item-gap law
        row.layoutParams = lp
        return row
    }

    /** the profile editor — a ZEN bottom sheet (was a stock AlertDialog). */
    private fun showEditor(existing: Profiles.Profile?) {
        val labels = arrayOf("Profile name", "Full name", "Email", "Phone", "Organization",
                "Address", "Address line 2", "City", "Postal code", "Country",
                "Card number", "Expiry (MM/YY)", "CVC")
        val body = Ui.sheetBody(this)
        val title = TextView(this)
        title.text = if (existing == null) "Add profile" else "Edit profile"
        title.textSize = 18f
        title.typeface = Ui.medium()
        title.setTextColor(ZenTokens.textPrimary(this))
        title.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8))
        body.addView(title, LinearLayout.LayoutParams(-1, -2))

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val fields = ArrayList<EditText>()
        for (k in Profiles.FIELDS) {
            val et = EditText(this)
            et.hint = labels.getOrElse(Profiles.FIELDS.indexOf(k)) { k }
            if (existing != null) et.setText(existing.values[k] ?: "")
            et.background = ZenTokens.pillBg(this)
            et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12))
            fields.add(et)
            val lp = LinearLayout.LayoutParams(-1, -2)
            lp.topMargin = Fx.dp(this, 8)
            col.addView(et, lp)
        }
        body.addView(col, LinearLayout.LayoutParams(-1, -2))

        val save = Ui.filled(this, getString(R.string.save))
        save.setOnClickListener {
            val name = fields[0].text.toString().trim()
            if (name.isEmpty()) { Fx.toast(this, "Profile needs a name"); return@setOnClickListener }
            val m = LinkedHashMap<String, String>()
            for ((i, k) in Profiles.FIELDS.withIndex()) m[k] = fields[i].text.toString().trim()
            Profiles.save(this, Profiles.Profile(m))
            dismissBody(body)
            rebuild()
        }
        val slp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        slp.topMargin = Fx.dp(this, 14)
        body.addView(save, slp)

        if (existing != null) {
            val remove = Ui.quiet(this, getString(R.string.remove))
            remove.setTextColor(0xFFE5533D.toInt())
            remove.setOnClickListener {
                Profiles.delete(this, existing.label)
                dismissBody(body)
                rebuild()
            }
            val rlp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
            rlp.topMargin = Fx.dp(this, 8)
            body.addView(remove, rlp)
        }
        Ui.showSheet(this, body)
    }

    private fun dismissBody(body: View) {
        try {
            var p: View? = body
            while (p != null) {
                if (p is android.app.Dialog) { p.dismiss(); return }
                val parent = p.parent
                p = if (parent is View) parent else null
            }
        } catch (ignored: Throwable) { }
    }
}
