package com.bolt.browser.ui

import android.content.Intent
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import com.bolt.browser.R
import com.bolt.browser.util.Fx
import com.bolt.browser.util.Ui
import com.bolt.browser.util.Workspaces
import com.bolt.browser.util.ZenTokens

/**
 * v1.3.40 — WORKSPACES (new code → Kotlin; field task 15): the Chrome-style
 * merge of the v1.3.39 "session manager" + the backup login-name "profile"
 * into ONE concept — named spaces (Study / Entertainment / Work …), each
 * carrying its own tab set and its own profile record.
 *
 * ONE SPACE IS LIVE AT A TIME. Switching snapshots the open tabs into the
 * outgoing space and loads the target's tabs into the single live session
 * (close-all + reopen, exactly the restore flow the session manager used —
 * tabs.json still describes exactly one set, so last-tabs recovery and the
 * no-multiple-sessions rule are untouched).
 *
 * v1.4.37-beta6 (WIP 7 P4) — THE ZEN CONSOLIDATION:
 *  - migrated onto [ZenSubActivity] (the shared chrome);
 *  - THE ONE-ROUTE LAW: Profiles (address & card) + Sessions now live
 *    UNDER Workspaces — the duplicate profile/session routes retired from
 *    Settings and the browser menu; this screen is THE home;
 *  - THE NESTED-BOX LAW: the boxes-inside-boxes action card strips are
 *    GONE — each space is ONE clean single-tap row (tap = the primary
 *    action) with a trailing overflow icon (a choice sheet);
 *  - the stock AlertDialogs (new / rename / profile / delete) ride the
 *    ZEN sheets (Ui.showSheet / Ui.choiceSheet — the §5 law).
 */
class WorkspacesActivity : ZenSubActivity() {

    override val zenTitle = "Workspaces"

    private var list: LinearLayout? = null
    private val incognito get() = com.bolt.browser.core.TabManager.INCOGNITO

    override fun buildContent(root: LinearLayout) {
        val note = TextView(this)
        note.text = if (incognito) {
            "Read-only in private mode — open Workspaces from the normal browser to switch spaces."
        } else {
            "One space is live at a time. Switching saves the open tabs into the outgoing " +
                    "space and opens the target's tabs — your single session and last-tabs " +
                    "recovery are never touched."
        }
        note.textSize = 13f
        note.setTextColor(ZenTokens.textSecondary(this))
        note.setPadding(0, 0, 0, Fx.dp(this, 10))
        root.addView(note, LinearLayout.LayoutParams(-1, -2))

        list = LinearLayout(this)
        list!!.orientation = LinearLayout.VERTICAL
        root.addView(list, LinearLayout.LayoutParams(-1, -2))

        // ---- v1.4.37-beta6 (WIP 7 P4) — THE CONSOLIDATION: Profiles and
        // Sessions live UNDER Workspaces (their duplicate routes retired
        // from Settings and the browser menu).
        addSection(root, "In workspaces")
        addRow(root, zenRowCard("Profiles",
                "Address & card profiles (encrypted) — one-tap fill on matching forms",
                R.drawable.ic_person,
                "Encrypted autofill profiles offered on matching forms") {
            startActivity(android.content.Intent(this, ProfilesActivity::class.java))
            com.bolt.browser.util.Motion.applyActivityOpen(this)
        })
        addRow(root, zenRowCard("Sessions",
                "Named snapshots of the open tabs — reopen a whole set later",
                R.drawable.ic_history,
                "Save the current tabs under a name to reopen the set later") {
            startActivity(android.content.Intent(this, SessionsActivity::class.java))
            com.bolt.browser.util.Motion.applyActivityOpen(this)
        })

        val add = Ui.filled(this, "New workspace")
        add.isEnabled = !incognito
        add.alpha = if (incognito) 0.55f else 1f
        add.setOnClickListener {
            if (incognito) return@setOnClickListener
            Ui.tap(it)
            showNew()
        }
        val alp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        alp.topMargin = Fx.dp(this, 14)
        root.addView(add, alp)
        rebuild()
    }

    private fun rebuild() {
        val host = list ?: return
        host.removeAllViews()
        val spaces = Workspaces.list(this)
        val act = Workspaces.active(this)
        // Match AI Studio's responsive workspace grid: a single roomy card
        // per row on phones, two columns only when the window has tablet width.
        val twoColumns = resources.configuration.screenWidthDp >= 600
        var i = 0
        while (i < spaces.size) {
            if (!twoColumns) {
                val lp = LinearLayout.LayoutParams(-1, -2)
                lp.topMargin = Fx.dp(this, 8)
                host.addView(spaceCard(spaces[i], spaces[i].name == act), lp)
                i++
                continue
            }
            val row = LinearLayout(this)
            row.orientation = LinearLayout.HORIZONTAL
            val first = spaces[i]
            val left = LinearLayout.LayoutParams(0, -2, 1f)
            left.marginEnd = Fx.dp(this, 5)
            row.addView(spaceCard(first, first.name == act), left)
            if (i + 1 < spaces.size) {
                val second = spaces[i + 1]
                val right = LinearLayout.LayoutParams(0, -2, 1f)
                right.marginStart = Fx.dp(this, 5)
                row.addView(spaceCard(second, second.name == act), right)
            } else {
                row.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
            }
            val lp = LinearLayout.LayoutParams(-1, -2)
            lp.topMargin = Fx.dp(this, 8)
            host.addView(row, lp)
            i += 2
        }
    }

    /** ONE clean single-tap row (tap = the primary action) + a trailing
     *  overflow icon — no nested card strips (the nested-box law). */
    /** Responsive cards mirror AI Studio's active marker, profile, tab count,
     * and primary action without hiding useful state in the overflow menu. */
    private fun spaceCard(s: Workspaces.Space, isActive: Boolean): View {
        val card = LinearLayout(this)
        card.orientation = LinearLayout.VERTICAL
        card.background = GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            cornerRadius = Fx.dp(this@WorkspacesActivity, 18).toFloat()
            setColor(ZenTokens.card(this@WorkspacesActivity))
            setStroke(Fx.dp(this@WorkspacesActivity, if (isActive) 2 else 1),
                    if (isActive) Fx.accent(this@WorkspacesActivity)
                    else ZenTokens.hairline(this@WorkspacesActivity))
        }
        card.setPadding(Fx.dp(this, 12), Fx.dp(this, 12), Fx.dp(this, 12), Fx.dp(this, 10))

        val header = LinearLayout(this)
        header.orientation = LinearLayout.HORIZONTAL
        header.gravity = Gravity.CENTER_VERTICAL
        val avatar = android.widget.ImageView(this)
        val avatarAccent = Fx.accent(this)
        avatar.setImageResource(if (isActive) R.drawable.ic_check else R.drawable.ic_folder)
        avatar.setColorFilter(if (isActive) ZenTokens.onAccent(this) else avatarAccent)
        avatar.scaleType = android.widget.ImageView.ScaleType.CENTER
        avatar.setPadding(Fx.dp(this, 9), Fx.dp(this, 9), Fx.dp(this, 9), Fx.dp(this, 9))
        avatar.background = GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            cornerRadius = Fx.dp(this@WorkspacesActivity, 12).toFloat()
            setColor(if (isActive) avatarAccent else Fx.accentSoft(this@WorkspacesActivity))
        }
        header.addView(avatar, LinearLayout.LayoutParams(Fx.dp(this, 38), Fx.dp(this, 38)))

        val identity = LinearLayout(this)
        identity.orientation = LinearLayout.VERTICAL
        val name = TextView(this)
        name.text = s.name
        name.textSize = 15f
        name.typeface = Ui.medium()
        name.setTextColor(ZenTokens.textPrimary(this))
        name.maxLines = 1
        name.ellipsize = android.text.TextUtils.TruncateAt.END
        identity.addView(name, LinearLayout.LayoutParams(-1, -2))
        val status = TextView(this)
        status.text = (if (isActive) "ACTIVE · " else "") + describe(s)
        status.textSize = 11f
        status.setTextColor(if (isActive) Fx.accent(this) else ZenTokens.textSecondary(this))
        status.maxLines = 2
        status.ellipsize = android.text.TextUtils.TruncateAt.END
        identity.addView(status, LinearLayout.LayoutParams(-1, -2))
        val ilp = LinearLayout.LayoutParams(0, -2, 1f)
        ilp.marginStart = Fx.dp(this, 9)
        header.addView(identity, ilp)

        val more = workspaceIconButton(R.drawable.ic_more, "More workspace actions")
        header.addView(more, LinearLayout.LayoutParams(Fx.dp(this, 34), Fx.dp(this, 34)))
        more.setOnClickListener { Ui.tap(it); showOverflowMenu(s, isActive) }
        card.addView(header)

        val profile = TextView(this)
        profile.text = "Profile · " + (s.profile.ifBlank { "Not set" })
        profile.textSize = 11.5f
        profile.setTextColor(ZenTokens.textSecondary(this))
        profile.maxLines = 1
        profile.ellipsize = android.text.TextUtils.TruncateAt.END
        val plp = LinearLayout.LayoutParams(-1, -2)
        plp.topMargin = Fx.dp(this, 10)
        card.addView(profile, plp)

        val primary = Ui.filled(this, if (isActive) "Edit profile" else "Switch to space")
        primary.textSize = 12f
        primary.isEnabled = !incognito
        primary.alpha = if (incognito) 0.55f else 1f
        primary.setOnClickListener {
            if (incognito) return@setOnClickListener
            Ui.tap(it)
            if (isActive) editProfile(s) else doSwitch(s)
        }
        val primaryLp = LinearLayout.LayoutParams(-1, Fx.dp(this, 40))
        primaryLp.topMargin = Fx.dp(this, 12)
        card.addView(primary, primaryLp)

        val actions = LinearLayout(this)
        actions.orientation = LinearLayout.HORIZONTAL
        actions.gravity = Gravity.END or Gravity.CENTER_VERTICAL
        val share = workspaceIconButton(R.drawable.ic_share, "Share workspace links")
        share.setOnClickListener { Ui.tap(it); shareWorkspace(s) }
        actions.addView(share, LinearLayout.LayoutParams(Fx.dp(this, 34), Fx.dp(this, 34)))
        if (!isActive && !incognito) {
            val delete = workspaceIconButton(R.drawable.ic_trash, "Delete workspace")
            delete.setColorFilter(com.bolt.browser.util.Volt.DANGER_CORAL)
            delete.setOnClickListener { Ui.tap(it); confirmDelete(s) }
            val dlp = LinearLayout.LayoutParams(Fx.dp(this, 34), Fx.dp(this, 34))
            dlp.marginStart = Fx.dp(this, 4)
            actions.addView(delete, dlp)
        }
        val alp = LinearLayout.LayoutParams(-1, -2)
        alp.topMargin = Fx.dp(this, 4)
        card.addView(actions, alp)
        return card
    }

    private fun workspaceIconButton(icon: Int, description: String): android.widget.ImageButton {
        return android.widget.ImageButton(this).apply {
            setImageResource(icon)
            background = getDrawable(R.drawable.bg_item_round)
            setColorFilter(ZenTokens.textSecondary(this@WorkspacesActivity))
            contentDescription = description
            tooltipText = description
            scaleType = android.widget.ImageView.ScaleType.CENTER
            setPadding(Fx.dp(this@WorkspacesActivity, 8), Fx.dp(this@WorkspacesActivity, 8),
                    Fx.dp(this@WorkspacesActivity, 8), Fx.dp(this@WorkspacesActivity, 8))
        }
    }

    private fun shareWorkspace(s: Workspaces.Space) {
        try {
            val i = Intent(Intent.ACTION_SEND)
            i.type = "text/plain"
            i.putExtra(Intent.EXTRA_TEXT, Workspaces.shareText(s))
            startActivity(Intent.createChooser(i, "Share workspace"))
        } catch (_: Throwable) { Fx.toast(this, "Could not share workspace") }
    }

    private fun confirmDelete(s: Workspaces.Space) {
        if (incognito) return
        Ui.choiceSheet(this, "Delete \"${s.name}\"?",
                arrayOf("Delete workspace", getString(android.R.string.cancel)), -1) { which ->
            if (which == 0) { Workspaces.delete(this, s.name); rebuild() }
        }
    }

    /** the per-space actions — ONE choice sheet (was the nested card strip). */
    private fun showOverflowMenu(s: Workspaces.Space, isActive: Boolean) {
        // v1.4.37-beta11 (P3): the workspace row menu joins THE ZEN ACTION
        // SHEET family (the glyph wells + the red destructive tail); the
        // dynamic rows keep their exact conditions and handlers, Delete
        // keeps its confirm ask.
        val rows = ArrayList<Ui.ActionRow>()
        if (isActive && !incognito) rows.add(Ui.ActionRow(R.drawable.ic_person, "Edit profile",
                "The name and the icon of the space.", false, Runnable { editProfile(s) }))
        else if (!isActive && !incognito) rows.add(Ui.ActionRow(R.drawable.ic_check, "Switch to this space",
                "Make it the active space — its tabs ride along.", false, Runnable { doSwitch(s) }))
        if (!incognito) rows.add(Ui.ActionRow(R.drawable.ic_tabcount, "Save current tabs here",
                "Snapshot the open tabs into this space.", false, Runnable {
            // v1.4.37-beta91 (P4): the snapshot rides Tab's own serializer
            // (groups/containers/home/active survive the save too)
            val raw = Workspaces.liveTabJsons(this)
            if (raw.isEmpty()) { Fx.toast(this, "No open pages to save"); return@Runnable }
            Workspaces.save(this, s.name, s.profile, raw,
                    Workspaces.liveGroups(this), Workspaces.liveActive(this))
            Fx.toast(this, "${raw.size} tabs saved into \"${s.name}\"")
            rebuild()
        }))
        if (!incognito) rows.add(Ui.ActionRow(R.drawable.ic_edit, "Rename",
                "A new name for the space.", false, Runnable { showRename(s) }))
        rows.add(Ui.ActionRow(R.drawable.ic_share, "Share",
                "Send the space's tab list to any app.", false, Runnable {
            try {
                val i = android.content.Intent(android.content.Intent.ACTION_SEND)
                i.type = "text/plain"
                i.putExtra(android.content.Intent.EXTRA_TEXT, Workspaces.shareText(s))
                startActivity(android.content.Intent.createChooser(i, "Share workspace"))
            } catch (t: Throwable) { }
        }))
        if (!isActive && !incognito) rows.add(Ui.ActionRow(R.drawable.ic_trash, "Delete",
                "Remove the space (its saved tabs go with it).", true, Runnable {
            Ui.choiceSheet(this, "Delete \"${s.name}\"?",
                    arrayOf("Delete workspace", getString(android.R.string.cancel)), -1) { w ->
                if (w == 0) {
                    Workspaces.delete(this, s.name)
                    rebuild()
                }
            }
        }))
        Ui.actionSheet(this, s.name, if (isActive) "The active space" else null, null, rows)
    }

    private fun describe(s: Workspaces.Space): String {
        val act = Workspaces.active(this)
        val liveCount = Workspaces.liveTabs(this).size
        val n = if (s.name == act) (if (liveCount > 0) liveCount else s.tabCount) else s.tabCount
        val when_ = if (s.at > 0) java.text.SimpleDateFormat(" · MMM d, HH:mm",
                java.util.Locale.US).format(java.util.Date(s.at)) else ""
        return "$n tabs$when_"
    }

    // ---------------------------------------------------------------- actions

    private fun doSwitch(s: Workspaces.Space) {
        if (incognito) return
        try {
            val tm = com.bolt.browser.core.TabManager.get(this)
            // v1.4.37-beta91 (P4) — THE FULL-FIDELITY SWITCH: the outgoing
            // space snapshots the LIVE tree through Tab's OWN serializer
            // (groups, container pids, home tabs, the active index ride the
            // record — the one-serializer law), and the target space
            // restores ALL of it: folders re-create with their names +
            // colors, container tabs re-attach their profiles by id (the
            // profile dirs persist on disk — "bolt-container-<pid>"),
            // home tabs stay home, the switch lands on the tab the space
            // was left on. The old (title,url) pairs dropped every one of
            // those — the ungrouping + de-containerizing bug this round
            // owns. Legacy spaces (pair-only entries, no groups/active)
            // restore exactly as before (the migration law).
            val target = Workspaces.switchTo(this, s.name,
                    Workspaces.liveTabJsons(this), Workspaces.liveGroups(this),
                    Workspaces.liveActive(this))
            // load the target space into THE single live session (same flow
            // the session manager's "replace" restore used)
            // v1.4.37-beta105 (P2) — THE CLOSE LAW's one exception: these
            // tabs were SAVED into their space's record above (switchTo),
            // so they close with keepIdentity=true — their container
            // profiles stay on disk for the next switch back. Every other
            // close in the app reclaims the profile at once.
            while (tm.tabs.isNotEmpty()) tm.close(tm.tabs.size - 1, true)
            var homeKept = 0
            var containersKept = 0
            for (o in target?.rawTabs ?: emptyList()) {
                val t = com.bolt.browser.core.Tab()
                val u = o.optString("url", "")
                t.url = u
                t.title = o.optString("title", "")
                t.isHome = o.optBoolean("home", u.isEmpty())
                if (o.has("tid")) { val rt = o.optLong("tid"); if (rt > 0) t.tid = rt }
                if (o.has("group")) t.groupId = o.optLong("group")
                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }
                Workspaces.restoreTabIdentity(o, t)
                if (o.has("ca")) t.createdAt = o.optLong("ca")
                if (o.has("lv")) t.lastVisitedAt = o.optLong("lv")
                if (o.has("op")) { val op = o.optLong("op"); if (op > 0) t.openerTid = op }
                if (o.optBoolean("sw", false)) t.spawnedWithUrl = true
                if (t.isHome) homeKept++
                if (t.profileId > 0) containersKept++
                tm.tabs.add(t)
            }
            // the space's OWN groups array re-creates the folders (a
            // self-consistent snapshot: the ids match the restored tabs'
            // groupId; never a cross-space graft)
            target?.groups?.let { com.bolt.browser.util.Prefs.get(this).replaceGroups(it) }
            if (tm.tabs.isEmpty()) {
                val home = com.bolt.browser.core.Tab()
                tm.tabs.add(home)
            }
            // land on the SAVED active tab (legacy/unknown -> the last one)
            val savedActive = target?.activeIdx ?: -1
            tm.active = if (savedActive in tm.tabs.indices) savedActive else tm.tabs.size - 1
            tm.save()
            // v1.4.37-beta110 (P1.3): the live space marker follows the
            // saved session — a cold start after a crash mid-switch can
            // tell "saved target" from "old space's tabs.json".
            Workspaces.markLive(this, s.name)
            try {
                com.bolt.browser.util.Diag.log(this, "workspace switch tabs=" + tm.tabs.size
                        + " groups=" + (target?.groups?.length() ?: 0)
                        + " home=" + homeKept + " container=" + containersKept
                        + " active=" + tm.active)
            } catch (ignored: Throwable) {}
        } catch (t: Throwable) { }
        Fx.toast(this, "Switched to \"${s.name}\"")
        finish()
    }

    /** the workspace-profile name ask — a ZEN sheet (was an AlertDialog). */
    private fun editProfile(s: Workspaces.Space) {
        if (incognito) return
        textSheet(R.string.profile,
                "The name attached to backups and exports while this workspace is live.",
                null, s.profile, "Save") { n ->
            // v1.4.37-beta91 (P4): the non-live space keeps its OWN
            // full-fidelity record (rawTabs + groups + active — a profile
            // rename never degrades the space to pair-only)
            val live = s.name == Workspaces.active(this)
            Workspaces.save(this, s.name, n,
                    if (live) Workspaces.liveTabJsons(this) else s.rawTabs,
                    if (live) Workspaces.liveGroups(this) else s.groups,
                    if (live) Workspaces.liveActive(this) else s.activeIdx)
            if (live) {
                com.bolt.browser.util.Prefs.get(this).set("profileName", n)
            }
            rebuild()
        }
    }

    private fun showRename(s: Workspaces.Space) {
        if (incognito) return
        textSheet(0, "Rename workspace", null, s.name, "Save") { n ->
            if (n.isEmpty() || n == s.name) return@textSheet
            if (!Workspaces.rename(this, s.name, n)) {
                Fx.toast(this, "That name is already used")
            }
            rebuild()
        }
    }

    private fun showNew() {
        if (incognito) return
        textSheet(0, "New workspace", null, "", "Save") { n ->
            if (n.isEmpty()) return@textSheet
            if (Workspaces.list(this).any { it.name == n }) {
                Fx.toast(this, "That name is already used")
                return@textSheet
            }
            // v1.4.37-beta91 (P4): the new empty space rides the full-
            // fidelity shape too (empty raw tabs, no groups, active -1)
            Workspaces.save(this, n, "", emptyList(), null, -1)
            rebuild()
        }
    }

    /** the shared text-input sheet (the §5 law: no stock input dialogs). */
    private fun textSheet(titleRes: Int, titleText: String?, hint: String?, preset: String,
                          btn: String, onDone: (String) -> Unit) {
        val body = Ui.sheetBody(this)
        val sheet = arrayOfNulls<android.app.Dialog>(1)
        val title = TextView(this)
        title.text = if (titleRes != 0) getString(titleRes) else (titleText ?: "")
        title.textSize = 18f
        title.typeface = Ui.medium()
        title.setTextColor(ZenTokens.textPrimary(this))
        title.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8))
        body.addView(title, LinearLayout.LayoutParams(-1, -2))
        if (titleText != null && titleRes == 0) {
            val msg = TextView(this)
            msg.text = titleText
            msg.textSize = 13f
            msg.setTextColor(ZenTokens.textSecondary(this))
            msg.setPadding(Fx.dp(this, 6), 0, Fx.dp(this, 6), Fx.dp(this, 6))
            body.addView(msg, LinearLayout.LayoutParams(-1, -2))
        }
        val et = EditText(this)
        et.hint = hint
        et.setText(preset)
        et.setSingleLine()
        et.background = ZenTokens.pillBg(this)
        et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12))
        body.addView(et, LinearLayout.LayoutParams(-1, -2))
        val ok = Ui.filled(this, btn)
        ok.setOnClickListener {
            onDone(et.text.toString().trim())
            dismissBody(sheet[0])
        }
        val lp = LinearLayout.LayoutParams(-1, Fx.dp(this, 48))
        lp.topMargin = Fx.dp(this, 14)
        body.addView(ok, lp)
        sheet[0] = Ui.showSheet(this, body)
    }

    private fun dismissBody(d: android.app.Dialog?) {
        try { d?.dismiss() } catch (ignored: Throwable) { }
    }
}
