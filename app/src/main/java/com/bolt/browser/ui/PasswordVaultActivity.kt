package com.bolt.browser.ui

import android.app.Activity
import android.app.KeyguardManager
import android.content.Context
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.PasswordVault
import com.bolt.browser.util.Prefs
import com.bolt.browser.util.Ui

/**
 * v1.3.38 — the PASSWORD VAULT screen (menu item 6 of the round-2
 * modernization menu; new code → Kotlin per the README language rule).
 *
 * Gated by the device credential (KeyguardManager.confirmDeviceCredential —
 * no androidx.biometric dependency, exactly as planned; on devices with no
 * secure lock screen the gate is skipped and a warning banner shows). The
 * list renders from the plain index (host + user); the password itself is
 * decrypted only per action: fill chip, copy, or reveal.
 *
 * Entries: main menu → "Saved passwords" (main process only — identity
 * data never crosses into the incognito process) + the settings search index.
 */
class PasswordVaultActivity : AppCompatActivity() {

    private lateinit var prefs: Prefs
    private var list: LinearLayout? = null
    private var emptyState: LinearLayout? = null
    private var gateShown = false

    // v1.4.28 — THE VAULT ACCESS GATE: the entries stay UNBUILT until the
    // device-credential prompt (request 1013) answers RESULT_OK. The old
    // screen built the whole list in onCreate and NEVER handled the gate's
    // result — cancelling the prompt left the entries fully visible behind
    // it (on a split-screen/large-panel device the prompt is an overlay,
    // not a full cover). Now: onCreate builds only the chrome; a cancelled
    // gate finish()es immediately; a passed gate latches [gatePassed] and
    // reveals the list. A device with no secure lock screen cannot be
    // gated — the red banner already tells that user to set one, and the
    // list shows as before.
    private var gatePassed = false

    override fun onCreate(savedInstanceState: Bundle?) {
        Fx.theme(this)
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_generic_list)
        prefs = Prefs.get(this)
        findViewById<TextView>(R.id.tv_g_title).text = "Saved passwords"
        findViewById<View>(R.id.rv_g).visibility = View.GONE
        findViewById<View>(R.id.btn_g_back).post {
            findViewById<android.widget.ImageButton>(R.id.btn_g_back).setColorFilter(Fx.dim(this))
        }
        findViewById<View>(R.id.btn_g_back).setOnClickListener { finish() }

        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        val pad = Fx.dp(this, 18)
        root.setPadding(pad, pad, pad, pad + Fx.dp(this, 12))
        val scroller = android.widget.ScrollView(this)
        scroller.setFillViewport(true)
        scroller.overScrollMode = View.OVER_SCROLL_NEVER
        scroller.addView(root, LinearLayout.LayoutParams(-1, -2))
        (findViewById<View>(R.id.btn_g_back).parent.parent as android.view.ViewGroup)
                .addView(scroller, LinearLayout.LayoutParams(-1, 0, 1f))

        // ---- master toggle: the save prompt ----
        root.addView(switchRow("Offer to save passwords",
                "Ask when you sign in to a site",
                prefs.b("pwSave", true)) { on -> prefs.set("pwSave", on) })

        // ---- v1.4.28 — the AUTOFILL GATE's pref (the security round's ask;
        // default ON). A successful unlock caches for ~60 s in the browser
        // process, so a login form + its follow-up confirm don't
        // double-prompt ----
        root.addView(switchRow("Require unlock for autofill",
                "Ask for device unlock before filling or picking saved passwords",
                prefs.b("pwGate", true)) { on -> prefs.set("pwGate", on) })

        // ---- v1.4.37-beta85 — EXTERNAL PASSWORD MANAGERS (Bitwarden,
        // Google Password Manager, Proton Pass, etc.) + CSV IMPORT ----
        autofillSub = addExternalManagerRow(root)
        root.addView(importCsvRow())

        // ---- v1.4.19 — THE ADD-ENTRY DOOR (the manually-add/edit ask):
        // the vault had save/delete backend (saveEx upserts) but NO way to
        // create or edit an entry by hand — only the site-driven save
        // offer ever wrote rows. An "Add password" row rides the top of
        // the list; every entry gains Edit in its options sheet.
        root.addView(addEntryRow())

        // ---- device-credential note when there is no secure lock ----
        val km = getSystemService(Context.KEYGUARD_SERVICE) as KeyguardManager
        if (!km.isDeviceSecure) {
            val warn = TextView(this)
            warn.text = "No screen lock is set — set one (PIN / pattern / " +
                    "biometrics) to gate this vault behind the device credential."
            warn.textSize = 13f
            warn.setTextColor(0xFFB3261E.toInt())
            warn.setPadding(0, Fx.dp(this, 10), 0, 0)
            root.addView(warn, LinearLayout.LayoutParams(-1, -2))
        }

        list = LinearLayout(this)
        (list as LinearLayout).orientation = LinearLayout.VERTICAL
        root.addView(list, LinearLayout.LayoutParams(-1, -2))

        emptyState = Ui.emptyState(this, R.drawable.ic_lock,
                "No saved passwords", "Sign in to a site and accept the save prompt")
        root.addView(emptyState, LinearLayout.LayoutParams(-1, -2))

        // v1.4.28 — THE VAULT ACCESS GATE: entries stay withheld until the
        // gate passes. A device with no secure lock screen has nothing to
        // gate with — the list builds now (the warning banner above already
        // names the exposure); a secure device builds ONLY after
        // onActivityResult(1013) lands RESULT_OK.
        val km0 = getSystemService(Context.KEYGUARD_SERVICE) as KeyguardManager
        if (!km0.isDeviceSecure) gatePassed = true
        rebuild()
    }

    private var autofillSub: TextView? = null

    override fun onResume() {
        super.onResume()
        autofillSub?.text = autofillManagerState()
        if (!gateShown) showGate()
    }

    /** v1.4.28 — THE GATE RESULT (the corpse: the old screen had NO
     *  onActivityResult — cancelling the credential prompt left the
     *  entries visible). Cancel/back -> finish() NOW, entries never
     *  revealed; RESULT_OK -> latch + build the list. */
    override fun onActivityResult(requestCode: Int, resultCode: Int,
                                  data: android.content.Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == 1013) {
            if (resultCode == Activity.RESULT_OK) {
                gatePassed = true
                rebuild()
            } else {
                try { list?.removeAllViews() } catch (_: Throwable) {}
                finish()
            }
        } else if (requestCode == 1014 && resultCode == Activity.RESULT_OK) {
            val uri = data?.data ?: return
            importCsvFromUri(uri)
        }
    }

    private fun autofillManagerState(): String {
        return try {
            if (android.os.Build.VERSION.SDK_INT < 26) "Android 8 or newer needed"
            else {
                val am = getSystemService(android.view.autofill.AutofillManager::class.java)
                when {
                    am == null -> "Autofill service unavailable"
                    am.hasEnabledAutofillServices() ->
                        "Active · tap to switch (Google, Bitwarden, Proton Pass)"
                    else ->
                        "Off · tap to choose Google, Bitwarden, Proton Pass, etc."
                }
            }
        } catch (_: Throwable) {
            "Tap to choose your password manager"
        }
    }

    private fun openAutofillPicker() {
        try {
            val i = if (android.os.Build.VERSION.SDK_INT >= 26) {
                android.content.Intent(android.provider.Settings.ACTION_REQUEST_SET_AUTOFILL_SERVICE).apply {
                    data = android.net.Uri.parse("package:$packageName")
                }
            } else {
                android.content.Intent(android.provider.Settings.ACTION_SETTINGS)
            }
            startActivity(i)
        } catch (_: Throwable) {
            try {
                startActivity(android.content.Intent(android.provider.Settings.ACTION_SETTINGS))
            } catch (_: Throwable) {
                Fx.toast(this, "Open Android Settings → Autofill service")
            }
        }
    }

    private fun addExternalManagerRow(root: LinearLayout): TextView {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = Fx.cardBg(this, 0)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 10)
        row.layoutParams = lp
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = "Password manager autofill"
        t.textSize = 16f
        t.setTextColor(Fx.txt(this))
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = autofillManagerState()
        s.textSize = 13f
        s.setTextColor(Fx.dim(this))
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))
        val chev = android.widget.ImageView(this)
        chev.setImageResource(R.drawable.ic_chevron)
        chev.setColorFilter(Fx.dim(this))
        row.addView(chev, LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18)))
        row.setOnClickListener { v ->
            Ui.tap(v)
            openAutofillPicker()
        }
        root.addView(row)
        return s
    }

    private fun importCsvRow(): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = Fx.cardBg(this, 0)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 4)
        row.layoutParams = lp
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = "Import from Google / Bitwarden / Proton"
        t.textSize = 15f
        t.setTextColor(Fx.txt(this))
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = "Import a CSV export into Bolt's encrypted vault"
        s.textSize = 13f
        s.setTextColor(Fx.dim(this))
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))
        val chev = android.widget.ImageView(this)
        chev.setImageResource(R.drawable.ic_chevron)
        chev.setColorFilter(Fx.dim(this))
        row.addView(chev, LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18)))
        row.setOnClickListener { v ->
            Ui.tap(v)
            if (!gatePassed) {
                Fx.toast(this, "Unlock the vault first")
                return@setOnClickListener
            }
            try {
                val intent = android.content.Intent(android.content.Intent.ACTION_OPEN_DOCUMENT).apply {
                    addCategory(android.content.Intent.CATEGORY_OPENABLE)
                    type = "*/*"
                    putExtra(android.content.Intent.EXTRA_MIME_TYPES,
                            arrayOf("text/csv", "text/comma-separated-values", "text/plain", "application/octet-stream"))
                }
                startActivityForResult(intent, 1014)
            } catch (_: Throwable) {
                Fx.toast(this, "Couldn't open file picker")
            }
        }
        return row
    }

    private fun importCsvFromUri(uri: android.net.Uri) {
        Fx.toast(this, "Importing passwords…")
        Thread({
            val res = try {
                val text = contentResolver.openInputStream(uri)?.use {
                    it.bufferedReader(Charsets.UTF_8).readText()
                } ?: ""
                PasswordVault.importCsv(this, text)
            } catch (_: Throwable) {
                null
            }
            runOnUiThread {
                if (res == null) {
                    Fx.toast(this, "Couldn't read CSV file")
                } else if (res.imported == 0) {
                    Fx.toast(this, "No logins found in CSV (${res.skipped} skipped)")
                } else {
                    Fx.toast(this, "Imported ${res.imported} passwords"
                            + if (res.skipped > 0) " (${res.skipped} skipped)" else "")
                    rebuild()
                }
            }
        }, "bolt-pw-csv-import").start()
    }

    /** device-credential gate (once per visit; the fill chip in the browser
     *  is not re-gated — the user is mid-session there).
     *  v1.4.28 — when the gate intent is unavailable (createConfirmDevice
     *  CredentialIntent null on a secure device — an OEM quirk), the screen
     *  passes through rather than sitting empty forever. */
    private fun showGate() {
        try {
            val km = getSystemService(Context.KEYGUARD_SERVICE) as KeyguardManager
            if (!km.isDeviceSecure) return          // nothing to gate with
            gateShown = true
            val i = km.createConfirmDeviceCredentialIntent("Bolt is locked",
                    "Unlock to view saved passwords")
            if (i != null) startActivityForResult(i, 1013)
            else { gatePassed = true; rebuild() }
        } catch (ignored: Throwable) {
        }
    }

    private fun switchRow(title: String, sub: String, checked: Boolean,
            change: (Boolean) -> Unit): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = Fx.cardBg(this, 0)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 4)
        row.layoutParams = lp
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = title
        t.textSize = 16f
        t.setTextColor(Fx.txt(this))
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = sub
        s.textSize = 13f
        s.setTextColor(Fx.dim(this))
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))
        val sw = Ui.modernSwitch(this, checked, Ui.OnToggle { on -> change(on) })
        row.addView(sw, LinearLayout.LayoutParams(-2, -2))
        return row
    }

    /** v1.4.19 — the "Add password" row (the add/edit ask). Main process
     *  only by construction: this activity never runs in :incognito (the
     *  manifest keeps identity data out of that process). */
    private fun addEntryRow(): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = Fx.cardBg(this, 0)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 10)
        row.layoutParams = lp
        val ic = android.widget.ImageView(this)
        ic.setImageResource(R.drawable.ic_plus)
        ic.setColorFilter(Fx.accentText(this))
        Ui.iconify(ic, true)
        row.addView(ic, LinearLayout.LayoutParams(Fx.dp(this, 28), Fx.dp(this, 28)))
        val t = TextView(this)
        t.text = "Add password"
        t.textSize = 15f
        t.typeface = Ui.medium()
        t.setTextColor(Fx.accentText(this))
        val tp = LinearLayout.LayoutParams(-2, -2)
        tp.leftMargin = Fx.dp(this, 12)
        row.addView(t, tp)
        row.setOnClickListener { v ->
            Ui.tap(v)
            addOrEdit(null)
        }
        return row
    }

    /** v1.4.19 — THE ADD/EDIT DIALOG (host / username / password, riding
     *  PasswordVault.saveEx — the SAME upsert the site-driven save offer
     *  uses, so a hand-made entry is indistinguishable from a captured
     *  one: encrypted under the keystore key, indexed, filled by the
     *  chip). Editing an entry whose (host, user) CHANGED deletes the old
     *  row first — a true edit, not a fork. */
    private fun addOrEdit(e: PasswordVault.Entry?) {
        val pad = Fx.dp(this, 8)
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        col.setPadding(pad, pad, pad, 0)
        fun field(hint: String, value: String, password: Boolean): EditText {
            val et = EditText(this)
            et.hint = hint
            et.setText(value)
            et.textSize = 15f
            et.setTextColor(Fx.txt(this))
            et.setHintTextColor(Fx.dim(this))
            et.isSingleLine = true
            if (password) {
                et.inputType = android.text.InputType.TYPE_CLASS_TEXT or
                        android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD
            }
            col.addView(et, LinearLayout.LayoutParams(-1, -2))
            return et
        }
        val host = field("Site (example.com)", e?.host ?: "", false)
        val user = field("Username", e?.user ?: "", false)
        val passEt = field("Password", "", true)
        if (e != null) {
            // prefill the password from the vault (decrypt for THIS entry's
            // exact host+user — findAll's newest-first would grab the wrong
            // account on multi-account sites)
            val full = PasswordVault.findAll(this, e.host)
                    .firstOrNull { it.user == e.user }
            if (full?.pass != null) passEt.setText(full.pass)
        }
        // v1.4.37-beta115 (P3) — the stock form-AlertDialog retired onto
        // the house FORM SHEET (Ui.showFormSheet, the beta8 retire law):
        // the fields ride the pill style + the sheet's motion/press laws;
        // the sheet stays open ONLY on a failed save (the toast names it).
        val fields = ArrayList<android.view.View>()
        fields.add(host)
        fields.add(user)
        fields.add(passEt)
        Ui.showFormSheet(this,
                if (e == null) "Add password" else "Edit saved login",
                fields, getString(R.string.save)) {
            val h = host.text.toString().trim()
            val u = user.text.toString().trim()
            val p = passEt.text.toString()
            if (h.isEmpty() || p.isEmpty()) {
                Fx.toast(this, "Site and password are required")
                false
            } else {
                // a changed identity is a true EDIT: the old row goes
                // first, then the upsert lands the new one
                if (e != null && (h != e.host || u != e.user)) {
                    PasswordVault.delete(this, e.host, e.user)
                }
                when (PasswordVault.saveEx(this, h, u, p)) {
                    PasswordVault.SAVE_OK -> {
                        Fx.toast(this, if (e == null) "Saved" else "Updated")
                        rebuild()
                        true
                    }
                    PasswordVault.SAVE_INPUT -> {
                        Fx.toast(this, "Site and password are required"); false
                    }
                    PasswordVault.SAVE_UNREADABLE -> {
                        Fx.toast(this, "The vault can't be read — reset it first"); false
                    }
                    else -> {
                        Fx.toast(this, "Could not save - vault write failed"); false
                    }
                }
            }
        }
    }

    private fun rebuild() {
        // v1.4.28 — the VAULT ACCESS GATE's withhold: entries (even the
        // plain index rows — hosts + usernames) are NEVER built while the
        // gate is unanswered.
        if (!gatePassed) return
        val host = list ?: return
        host.removeAllViews()
        PasswordVault.checkHealth(this)   // v1.3.91: refresh `unreadable`
        val entries = PasswordVault.index(this)
        // v1.3.91 — the unreadable-vault banner: the index says N but the
        // encrypted file cannot be decrypted (stale keystore key after a
        // device restore, or a truncated file from an old mid-write kill).
        // This is exactly the "asks to save, never fills" corpse — surfaced
        // here with the reset action instead of an empty-looking vault.
        // v1.3.95 — the reset now shows whenever the vault is unreadable,
        // EVEN WITH AN EMPTY INDEX (the old `entries.isNotEmpty()` gate hid
        // the only recovery path for a corpse whose derived index was empty
        // — saves refused forever with no way out).
        if (PasswordVault.unreadable) {
            val warn = TextView(this)
            warn.text = "The vault file can't be read with this device's key " +
                    "(often after restoring backups onto a new phone). Saved logins " +
                    "can't be filled until the vault is reset."
            warn.textSize = 13f
            warn.setTextColor(0xFFB3261E.toInt())
            warn.setPadding(0, Fx.dp(this, 10), 0, 0)
            val wp = LinearLayout.LayoutParams(-1, -2)
            host.addView(warn, wp)
            val reset = TextView(this)
            reset.text = "Reset vault (delete the unreadable file)"
            reset.textSize = 14f
            reset.typeface = com.bolt.browser.util.Ui.bold()
            reset.setTextColor(Fx.accentText(this))
            reset.setPadding(0, Fx.dp(this, 6), 0, Fx.dp(this, 6))
            reset.setOnClickListener {
                // v1.4.37-beta115 (P3) — the stock confirm retired onto the
                // house notice sheet (one filled action; outside = cancel).
                Ui.noticeSheet(this, "Delete the unreadable vault?",
                        "The listed logins cannot be recovered on this device.",
                        getString(R.string.yes)) {
                    PasswordVault.deleteAll(this)
                    rebuild()
                }
            }
            host.addView(reset, LinearLayout.LayoutParams(-1, -2))
        }
        emptyState?.visibility = if (entries.isEmpty()) View.VISIBLE else View.GONE
        for (e in entries) {
            host.addView(entryRow(e))
        }
    }

    private fun entryRow(e: PasswordVault.Entry): View {
        val row = LinearLayout(this)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.background = Fx.cardBg(this, 0)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14))
        val lp = LinearLayout.LayoutParams(-1, -2)
        lp.topMargin = Fx.dp(this, 4)
        row.layoutParams = lp

        val ic = android.widget.ImageView(this)
        ic.setImageResource(R.drawable.ic_lock)
        ic.setColorFilter(Fx.tint(this))
        Ui.iconify(ic, true)
        row.addView(ic, LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40)))

        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        val t = TextView(this)
        t.text = e.host
        t.textSize = 16f
        t.typeface = Ui.medium()
        t.setTextColor(Fx.txt(this))
        t.maxLines = 1
        t.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(t, LinearLayout.LayoutParams(-1, -2))
        val s = TextView(this)
        s.text = e.user.ifBlank { "(no username)" }
        s.textSize = 13f
        s.setTextColor(Fx.dim(this))
        s.maxLines = 1
        s.ellipsize = android.text.TextUtils.TruncateAt.END
        col.addView(s, LinearLayout.LayoutParams(-1, -2))
        row.addView(col, LinearLayout.LayoutParams(0, -2, 1f))

        val chev = android.widget.ImageView(this)
        chev.setImageResource(R.drawable.ic_chevron)
        chev.setColorFilter(Fx.dim(this))
        row.addView(chev, LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18)))

        row.setOnClickListener { v ->
            Ui.tap(v)
            options(e)
        }
        return row
    }

    private fun options(e: PasswordVault.Entry) {
        // v1.4.37-beta11 (P3): the vault's entry menu joins THE ZEN ACTION
        // SHEET family (the glyph wells + the red destructive tail — one
        // renderer for every action menu); handlers byte-identical.
        val rows = listOf(
                Ui.ActionRow(R.drawable.ic_person, "Copy username",
                        "The username to the clipboard.", false,
                        Runnable { copy("Bolt username", e.user) }),
                Ui.ActionRow(R.drawable.ic_lock, "Copy password",
                        "The password to the clipboard (the device credential gates the vault).", false,
                        Runnable {
                            val full = PasswordVault.find(this, e.host)
                            val pass = full?.pass
                            if (pass != null) copy("Bolt password", pass)
                            else Fx.toast(this, "Not found")
                        }),
                Ui.ActionRow(R.drawable.ic_info, "Reveal password",
                        "Show the password on screen — it never leaves the device.", false,
                        Runnable { reveal(e) }),
                Ui.ActionRow(R.drawable.ic_edit, "Edit",
                        "Change the saved username or password.", false,
                        Runnable { addOrEdit(e) }),
                Ui.ActionRow(R.drawable.ic_trash, "Delete",
                        "Remove this saved login.", true,
                        Runnable { confirmDelete(e) }))
        Ui.actionSheet(this, e.host, "The encrypted login vault", null, rows)
    }

    private fun copy(label: String, text: String) {
        try {
            val cm = getSystemService(Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager
            cm.setPrimaryClip(android.content.ClipData.newPlainText(label, text))
            Fx.toast(this, getString(R.string.copied))
        } catch (ignored: Throwable) {
        }
    }

    private fun reveal(e: PasswordVault.Entry) {
        val full = PasswordVault.find(this, e.host)
        val pass = full?.pass
        if (pass == null) {
            Fx.toast(this, "Not found")
            return
        }
        val tv = TextView(this)
        tv.text = pass
        tv.textSize = 16f
        tv.typeface = com.bolt.browser.util.Ui.mono()
        tv.setTextColor(Fx.txt(this))
        val pad = Fx.dp(this, 22)
        tv.setPadding(pad, pad / 2, pad, 0)
        tv.setTextIsSelectable(true)
        // v1.4.37-beta115 (P3) — the stock view-AlertDialog retired onto
        // the house form sheet (the selectable TextView rides as the field;
        // the filled action copies + closes).
        val fields = ArrayList<android.view.View>()
        fields.add(tv)
        Ui.showFormSheet(this, e.host, fields, getString(R.string.copy)) {
            copy("Bolt password", pass)
            true
        }
    }

    private fun confirmDelete(e: PasswordVault.Entry) {
        // v1.4.37-beta115 (P3) — the stock confirm retired onto the house
        // notice sheet (one filled destructive action; outside = cancel).
        Ui.noticeSheet(this, "Delete the saved login?",
                "The saved login for " + e.host + " goes.",
                getString(R.string.delete)) {
            PasswordVault.delete(this, e.host, e.user)
            rebuild()
        }
    }

    companion object {
        /** shared launch helper so future callers stay one-liners. */
        fun open(a: Activity) {
            a.startActivity(android.content.Intent(a, PasswordVaultActivity::class.java))
        }
    }
}
