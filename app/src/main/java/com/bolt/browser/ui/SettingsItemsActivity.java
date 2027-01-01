package com.bolt.browser.ui;

import android.content.Intent;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

import androidx.appcompat.app.AlertDialog;

import com.bolt.browser.R;
import com.bolt.browser.adblock.FilterEngine;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Ui;

import java.util.ArrayList;
import java.util.List;

/** One categorized settings page (driven by "cat" extra).
 *  v1.3.34: choice rows open modern bottom sheets (Ui.choiceSheet — grab
 *  handle, accent radio dots) instead of XP-era radio dialogs; rows carry
 *  section labels so long pages group visually. */
public class SettingsItemsActivity extends BaseListActivity {

    private String cat;

    /** v1.4.37-beta4 (P6) — the section screens render the CARD GRID
     *  (2 columns, ~2x the rows per screen — the maintainer's QoL ask). */
    @Override
    // v1.4.37-beta6 (WIP 7 P4): the tile grid retired — one column of grouped inset cards
    protected boolean rowsAsCards() { return false; }

    @Override
    protected String title() {
        String c = cat == null ? "" : cat;
        switch (c) {
            case "general": return getString(R.string.cat_general);
            case "tabs": return getString(R.string.cat_tabs);
            case "privacy": return getString(R.string.cat_privacy);
            case "media": return getString(R.string.cat_media);
            case "scripts": return getString(R.string.cat_scripts);
            case "interactions": return "Interactions";
            default: return getString(R.string.cat_advanced);
        }
    }

    /** v1.4.37-beta18 (P2) — a SETTINGS screen: its rows ride the
     *  user's browser-settings font offset (Appearance → Fonts). */
    @Override
    protected boolean settingsFontTree() { return true; }

    @Override
    protected void build() {
        cat = getIntent().getStringExtra(DeepSettingsActivity.CAT);
        if (cat == null) cat = "general";
        List<Row> rows = new ArrayList<>();
        switch (cat) {
            case "general": buildGeneral(rows); break;
            case "tabs": buildTabs(rows); break;
            case "privacy": buildPrivacy(rows); break;
            case "media": buildMedia(rows); break;
            case "scripts": buildScripts(rows); break;
            case "interactions": buildInteractions(rows); break;
            default: buildAdvanced(rows); break;
        }
        setRows(rows);
        // v1.4.37-beta109 (P1.2) — every search result deep-links its REAL row:
        // the special sheets still open directly; every other row scrolls to
        // the built row (a missing row is a phantom the parity test catches).
        final String pick = getIntent().getStringExtra("pick");
        if ("voice_models".equals(pick)) {
            new android.os.Handler(getMainLooper()).postDelayed(this::showVoiceModels, 250L);
        } else if ("storage_budget".equals(pick)) {
            new android.os.Handler(getMainLooper()).postDelayed(this::showStorageBudget, 250L);
        } else if (pick != null && !pick.isEmpty()) {
            new android.os.Handler(getMainLooper()).postDelayed(() -> {
                boolean ok = scrollToRowTitle(pick);
                try {
                    com.bolt.browser.util.Diag.log(this, "settings pick cat=" + cat
                            + " pick=" + pick + " found=" + (ok ? 1 : 0));
                } catch (Throwable ignored) {}
            }, 250L);
        }
    }

    /** v1.4.37-beta109 (P1.1) — THE INTERACTIONS SECTION. The search index
     *  promised these rows under "Interaction" while the old entries opened
     *  Appearance's top page; now the section exists, every row is wired to
     *  its real pref/behavior, and the search entries land here. */
    private void buildInteractions(List<Row> rows) {
        rows.add(toggle(R.drawable.ic_mic, "Voice search",
                prefs.b("voiceSearch", true), (b, on) -> prefs.set("voiceSearch", on)));
        rows.add(toggle(R.drawable.ic_reload, getString(R.string.pull_to_refresh),
                prefs.pullToRefresh(), (b, on) -> prefs.set("pullToRefresh", on)));
        rows.add(toggle(R.drawable.ic_arrow_down, getString(R.string.url_bar_bottom),
                prefs.urlBarBottom(), (b, on) -> {
                    prefs.set("urlBarBottom", on);
                    com.bolt.browser.util.Fx.skinGen++;
                }));
        rows.add(toggle(R.drawable.ic_back, getString(R.string.edge_swipe),
                prefs.edgeNav(), (b, on) -> prefs.set("edgeNav", on)));
        rows.add(toggle(R.drawable.ic_arrow_down, getString(R.string.hide_bars_scroll),
                prefs.b("hideBarsScroll", true), (b, on) -> prefs.set("hideBarsScroll", on)));
        // v1.4.37-beta110 (P2.3) — THE FLOATING CHROME BUTTON toggle (<=2 taps
        // / 1 search: the Interactions section's own search entry).
        rows.add(toggle(R.drawable.ic_bars, "Floating chrome button",
                prefs.b("chromeFab", true), (b, on) -> {
                    prefs.set("chromeFab", on);
                    // v1.4.37-beta111 (P4) — FAB OFF while the bars are hidden
                    // must bring the bars back (never stranded): the hidden
                    // state is cleared at the toggle itself.
                    if (!on) prefs.set("chromeHidden", false);
                }));
        rows.add(toggle(R.drawable.ic_check, getString(R.string.haptics),
                prefs.haptics(), (b, on) -> prefs.set("haptics", on)));
        Row lp = choice(R.drawable.ic_edit, getString(R.string.long_press_actions),
                com.bolt.browser.util.QuickActions.label(this, prefs.lpAction("back",
                        com.bolt.browser.util.QuickActions.defaultFor("back"))) + "…",
                () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.QuickActionsActivity.class)));
        lp.sub = getString(R.string.long_press_actions_desc);
        rows.add(lp);
        final Row[] animRef = new Row[1];
        Row anim = choice(R.drawable.ic_motion, "Animation speed",
                com.bolt.browser.util.Motion.label(this), () -> {
                    final String[] tiers = com.bolt.browser.util.Motion.labels();
                    int cur = com.bolt.browser.util.Motion.speed(this);
                    Ui.choiceSheet(this, "Animation speed", tiers, cur, w -> {
                        prefs.setAnimSpeed(w);
                        refresh();
                    });
                });
        anim.sub = "Off, Fast, Normal or Slow — every transition and animation in the app scales with this";
        rows.add(anim);
        try {
            com.bolt.browser.util.Diag.log(this,
                    "settings interactions built rows=" + rows.size());
        } catch (Throwable ignored) {}
    }

    /** v1.3.31 — tabs switcher management (Settings > Tabs): the same
     *  preferences the tabs screen's 3-dot menu exposes, in settings form.
     *  v1.3.34 — the choosers are modern bottom sheets. v1.3.47 — the SORT
     *  row is removed (manual order only, see Prefs.tabsSort). */
    private void buildTabs(List<Row> rows) {
        final String[] groupPos = {getString(R.string.groups_on_top),
                getString(R.string.groups_in_order)};
        rows.add(choice(R.drawable.ic_folder, getString(R.string.groups_position),
                groupPos[prefs.groupsOnTop() ? 0 : 1], () ->
                Ui.choiceSheet(this, getString(R.string.groups_position), groupPos,
                        prefs.groupsOnTop() ? 0 : 1, w -> {
                    // v1.4.5 — the projection law, the settings door too:
                    // on-top -> follow-order MATERIALIZES the on-top visual
                    // into tm.tabs (folders stay at the top of the follow
                    // render; nothing jumps or reads as vanished); the
                    // reverse switch stays a pure view change. See
                    // TabsActivity.pickGroups for the law.
                    boolean wasOnTop = prefs.groupsOnTop();
                    if (wasOnTop && w == 1) {
                        try { com.bolt.browser.core.TabManager.get(this)
                                .materializeOnTopOrder(); } catch (Throwable ignored) {}
                    }
                    prefs.set("groupsOnTop", w == 0);
                    // v1.4.3 — one memory, two views: both placements derive
                    // the folder order from tm.tabs (first-member positions),
                    // so the toggle is a pure view change — no sync
                    refresh();
                })));
        final String[] views = {getString(R.string.view_cards), getString(R.string.view_list)};
        rows.add(choice(R.drawable.ic_tabcount, getString(R.string.tab_view),
                views[prefs.tabsAsCards() ? 0 : 1], () ->
                Ui.choiceSheet(this, getString(R.string.tab_view), views,
                        prefs.tabsAsCards() ? 0 : 1, w -> {
                    prefs.set("tabsAsCards", w == 0);
                    refresh();
                })));
        // v1.3.38 — TAB SLEEP (menu item 7): background tabs idle past this
        // many minutes lose their renderer (RAM back to the system); the tab
        // keeps url + scroll position + thumbnail and reloads when selected.
        final String[] sleeps = {"Off", "5 min", "15 min", "30 min", "1 h"};
        final int[] vals = {0, 5, 15, 30, 60};
        int cur = com.bolt.browser.util.TabSleep.minutes(this);
        int selS = cur <= 0 ? 0 : cur <= 5 ? 1 : cur <= 15 ? 2 : cur <= 30 ? 3 : 4;
        rows.add(choice(R.drawable.ic_moon, "Sleep background tabs",
                sleeps[selS], () ->
                Ui.choiceSheet(this, "Sleep background tabs after", sleeps, selS, w -> {
                    prefs.set("sleepAfter", vals[w]);
                    refresh();
                })));
        // v1.4.37-beta12 (P5) — THE GROUP-DESTINY TOGGLES (the maintainer's
        // ask): duplicated tabs open in the SAME group (default) or out of
        // it; the tab-count button's hold-to-new-tab shortcut follows the
        // same law (default: the new tab joins the folder you are reading)
        Row dup = toggle(R.drawable.ic_copy, "Duplicate tabs join the group",
                prefs.b("dupInGroup", true), (b, on) -> prefs.set("dupInGroup", on));
        dup.sub = "A duplicated tab opens inside the same folder as the original; off opens it loose on the grid";
        rows.add(dup);
        Row sc = toggle(R.drawable.ic_plus, "Hold-tabs new tab joins the group",
                prefs.b("newTabShortcutInGroup", true),
                (b, on) -> prefs.set("newTabShortcutInGroup", on));
        sc.sub = "Holding the tabs-count button opens the new tab inside the folder you are reading; off opens it loose";
        rows.add(sc);
        // v1.3.39 — TAB TRASH BIN (menu-3 #7, "default on, turn off-able in
        // deep settings"): closed tabs rest 7 days in the bin.
        Row trash = toggle(R.drawable.ic_trash, "Recently closed tabs",
                com.bolt.browser.util.TabTrash.enabled(this), (b, on) -> {
                    prefs.set("tabTrash", on);
                    refresh();
                });
        trash.sub = "Closed tabs wait 7 days in a trash list you can restore from";
        rows.add(trash);
        if (com.bolt.browser.util.TabTrash.enabled(this)) {
            rows.add(choice(R.drawable.ic_trash, "Open trash bin",
                    com.bolt.browser.util.TabTrash.list(this).length() + " in bin", () ->
                            startActivity(new Intent(this, com.bolt.browser.ui.TabTrashActivity.class))));
        }
    }

    private void buildGeneral(List<Row> rows) {
        String[] names = getResources().getStringArray(R.array.search_engine_names);
        Row se = choice(R.drawable.ic_search, getString(R.string.search_engine),
                names[Math.max(0, Math.min(names.length - 1, prefs.searchEngine()))], () ->
                Ui.choiceSheet(this, getString(R.string.search_engine), names,
                        prefs.searchEngine(), w -> {
                    prefs.set("searchEngine", w);
                    // v1.4.23 — THE HOME-PILL FOLLOW (the settings entry):
                    // the home search pill carries the active engine's mark
                    // (the raster PNG); the homeGen bump rebuilds the home
                    // so the pill shows the new mark the moment the engine
                    // switches here too — BOTH engine-selection entry
                    // points (this one + the omnibox picker) bump it, so the
                    // pill follows every switch (never a recreate).
                    com.bolt.browser.util.Fx.homeGen++;
                    refresh();
                }));
        se.section = getString(R.string.cat_general);
        rows.add(se);
        rows.add(action(R.drawable.ic_home, getString(R.string.homepage),
                prefs.homepage().equals("bolt:home") ? "Default (Bolt home)" : prefs.homepage(), () -> {
                    // v1.4.37-beta8 (P6): the stock input -> the input sheet
                    com.bolt.browser.util.Ui.inputSheet(this, getString(R.string.homepage),
                            "bolt:home or https://…", prefs.homepage(),
                            getString(R.string.save), val -> {
                                prefs.set("homepage", val.trim().isEmpty()
                                        ? "bolt:home" : val.trim());
                                refresh();
                            });
                }));
        Row rt = toggle(R.drawable.ic_tabcount, getString(R.string.restore_tabs),
                prefs.restoreTabs(), (b, on) -> prefs.set("restoreTabs", on));
        rt.section = getString(R.string.tabs);
        rows.add(rt);
        rows.add(toggle(R.drawable.ic_close, getString(R.string.confirm_tab_close),
                prefs.b("confirmClose", false), (b, on) -> prefs.set("confirmClose", on)));
        rows.add(toggle(R.drawable.ic_plus, getString(R.string.new_tab_background),
                prefs.b("newTabBg", false), (b, on) -> prefs.set("newTabBg", on)));
        // v1.3.39 — CUSTOM SEARCH ENGINES + BANGS (menu-3 #6, "in deep
        // settings only"): add engines ("!w cats" routes through them).
        Row ce = choice(R.drawable.ic_search, "Custom search engines",
                com.bolt.browser.util.Engines.list(this).size() + " added · !bangs", () ->
                        startActivity(new Intent(this, com.bolt.browser.ui.EnginesActivity.class)));
        ce.sub = "Add your own engines and type their !bang in the address bar";
        rows.add(ce);
        // v1.4.2 — LOCAL-FIRST SUGGESTIONS (the field ask: "when searching,
        // keep the options from bookmarks and shortcuts as a higher priority
        // recommendation when typing to search. Make a toggle to turn it on
        // or off in the deep settings"). ON: bookmarks + home-screen
        // shortcuts rank above history in the omnibox; OFF: the classic
        // order (history first, no shortcut rows).
        Row lf = toggle(R.drawable.ic_bookmark, getString(R.string.suggest_local_first),
                prefs.suggestLocalFirst(), (b, on) -> prefs.set("suggestLocalFirst", on));
        lf.sub = "While typing in the address bar, your bookmarks and home-screen shortcuts rank above history";
        rows.add(lf);
        // v1.4.13 — NETWORK SUGGESTIONS (the debounced engine pass): the
        // omnibox asks the SELECTED engine for completions after a 300 ms
        // typing pause (never on every keystroke, never in incognito).
        Row ns = toggle(R.drawable.ic_search, getString(R.string.suggest_network),
                prefs.suggestNetwork(), (b, on) -> prefs.set("suggestNetwork", on));
        ns.sub = "The address bar asks your search engine for completions after a 300 ms pause — never in incognito";
        rows.add(ns);
        // v1.4.37-beta22 (P3) — VOICE INPUT (the engine ladder's model
        // manager): the mic runs the offline system engine first and the
        // on-device moonshine model behind it (no Google, no third-party
        // service — the transcript never leaves the phone). The row shows
        // the model state; the sheet owns download/delete.
        long vmBytes = com.bolt.browser.util.TinyAsr.diskBytes(this);
        Row vm = choice(R.drawable.ic_mic, "Voice input",
                com.bolt.browser.util.TinyAsr.ready(this)
                        ? ("TinyASR ready (" + vmBytes / 1048576 + " MB)")
                        : (vmBytes > 0
                            ? "Engine incomplete — tap to finish the download"
                            : "TinyASR downloads on first use (~37 MB)"),
                () -> voiceModelSheet());
        vm.sub = "Fully on-device speech to text — fills the address bar, searches from the home pill";
        rows.add(vm);
        // v1.3.40 — WORKSPACES (field task 15): the session manager + the
        // backup "profile" merged into ONE Chrome-style concept — named
        // spaces with their own tab sets. Old sessions.json migrates on
        // first use; the live session stays single and last-tab recovery is
        // untouched (see util/Workspaces.kt).
        Row ws = toggle(R.drawable.ic_person, "Workspaces",
                com.bolt.browser.util.Workspaces.enabled(this), (b, on) -> {
                    prefs.set("workspaces", on);
                    refresh();
                });
        ws.sub = "Named spaces for your tab sets — Study, Entertainment, Work…";
        rows.add(ws);
        if (com.bolt.browser.util.Workspaces.enabled(this)) {
            int live = com.bolt.browser.util.Workspaces.list(this).size();
            rows.add(choice(R.drawable.ic_person, "Open workspaces",
                    live + " spaces · live: " + com.bolt.browser.util.Workspaces.active(this), () ->
                            startActivity(new Intent(this, com.bolt.browser.ui.WorkspacesActivity.class))));
        }
        // v1.3.40 (chunk 3) — BACKUP DISCOVERABILITY: also a row in deep
        // General AND indexed by both settings searches.
        Row bk = choice(R.drawable.ic_backup, getString(R.string.backup_export),
                "Choose what to back up", () ->
                        startActivity(new Intent(this, com.bolt.browser.ui.BackupActivity.class)));
        bk.sub = "Pick what a backup includes — bookmarks, history, tabs, passwords…";
        rows.add(bk);
    }

    private void buildPrivacy(List<Row> rows) {
        Row master = toggle(R.drawable.ic_filter, getString(R.string.adblock_master),
                prefs.adblockEnabled(), (b, on) -> {
                    prefs.setAdblock(on);
                    // v1.4.37-beta37 (P8) — the master-switch reload rides
                    // the coalesce gate (an instant full re-parse per flip
                    // was a contention leg; the debounce parses once).
                    FilterEngine.requestReload(this, "master");
                    // v1.4.37-beta24 (P1) — the master switch also drives the
                    // loopback tunnel (on routes the WebViews through it, off
                    // clears the override; the interceptor keeps blocking)
                    com.bolt.browser.util.TunnelBlock.apply(this);
                });
        master.section = getString(R.string.cat_privacy);
        rows.add(master);
        rows.add(choice(R.drawable.ic_script, getString(R.string.filter_lists),
                getString(R.string.filter_lists_desc),
                () -> startActivity(new Intent(this, FilterListsActivity.class))));
        rows.add(toggle(R.drawable.ic_close, getString(R.string.popup_blocker),
                prefs.popupBlock(), (b, on) -> prefs.set("popupBlock", on)));
        // v1.4.30 — THE SAME-SITE POPUP DESTINATION (default OFF = the
        // overlay child, which postMessage/window.opener OAuth flows
        // NEED): ON sends a site's classified popup into a NEW TAB at its
        // first classified navigation (the shared cookie jar rides; a
        // flow that talks back through window.opener will not complete —
        // the row's description names the trade-off).
        rows.add(toggle(R.drawable.ic_open_new,
                "Same-site popups open in a new tab",
                prefs.b("popupNewTab", false),
                (b, on) -> prefs.set("popupNewTab", on)));
        // v1.3.40 — URL TRACKER-PARAMETER CLEANER (round-4 #4): global master
        // switch (default ON). The per-site override lives on the page menu.
        rows.add(toggle(R.drawable.ic_filter, "Clean tracking parameters",
                prefs.cleanTrackers(), (b, on) -> prefs.set("cleanTrackers", on)));
        rows.add(toggle(R.drawable.ic_shieldoff, getString(R.string.block_adult),
                prefs.blockAdult(), (b, on) -> prefs.set("blockAdult", on)));
        rows.add(toggle(R.drawable.ic_info, getString(R.string.do_not_track),
                prefs.dnt(), (b, on) -> prefs.set("dnt", on)));
        Row cd = action(R.drawable.ic_delete, getString(R.string.clear_browsing_data),
                null, this::clearDataDialog);
        cd.section = getString(R.string.clear_browsing_data);
        // v1.4.37-beta11 (P4) — the destructive family: the wipe rows ride
        // their own bottom card and paint the muted red (the section
        // header isolates them at the page's tail — Gemini's spec).
        cd.danger = true;
        rows.add(cd);
        Row ce = action(R.drawable.ic_power, getString(R.string.clear_on_exit),
                null, this::exitChecklist);
        ce.danger = true;
        rows.add(ce);
        // v1.3.79 — THE STORAGE LAW'S NEW LEVER: "Deep clean on close"
        // (DEFAULT ON): every close path (swipe-away included — not just the
        // power-menu exit) clears Local Storage + IndexedDB + service
        // workers; cookies stay, so most sign-ins survive. This is what
        // pulls "app data after closing" from 46 MB toward the 20 MB law.
        Row deep = toggle(R.drawable.ic_trash, getString(R.string.deep_clean_exit),
                prefs.deepCleanExit(), (b, on) -> prefs.setDeepCleanExit(on));
        deep.sub = getString(R.string.deep_clean_exit_desc);
        rows.add(deep);
        // v1.3.82 — THE STORAGE METER: the storage-law saga ran blind from
        // the field side ("the size is still 50mb" arrived with no diag
        // line attached, and every round-trip cost a release). This row
        // shows the on-disk truth wherever the user is — data total,
        // cache portion, APK, and the biggest WebView/filesDir growers —
        // and "Clean now" runs the same close-out sweep an app close runs.
        Row st = action(R.drawable.ic_dl_arch, "Storage", null, this::showStorageReport);
        // zai review fix: the badge line Freebuff added was dead (assigned
        // then overwritten one line later) — merge both, badge first.
        st.sub = "cache-class vs user-data · see what uses space · clean temporary data now";
        rows.add(st);
        // v1.4.37-beta108 (P1.1) — moved to Advanced so browsing shows the rows
        // v1.3.38 — APP LOCK (menu item 8, opt-in as requested): the device
        // credential gates launching the browser; the re-lock row only
        // matters when the lock is on.
        Row lock = toggle(R.drawable.ic_lock, "App lock",
                prefs.b("appLock", false), (b, on) -> {
                    if (on) {
                        android.app.KeyguardManager km = (android.app.KeyguardManager)
                                getSystemService(KEYGUARD_SERVICE);
                        if (km != null && !km.isDeviceSecure()) {
                            Fx.toast(this, "Set a screen lock (PIN / pattern / biometrics) first");
                            refresh();
                            return;
                        }
                    }
                    prefs.set("appLock", on);
                    refresh();
                });
        lock.sub = "Ask the device credential when Bolt starts";
        rows.add(lock);
        if (prefs.b("appLock", false)) {
            rows.add(toggle(R.drawable.ic_moon, "Lock when backgrounded",
                    com.bolt.browser.util.AppLock.relockInBackground(this), (b, on) ->
                            prefs.set("appLockBg", on)));
        }
        // v1.3.39 — vault discoverability (field report: "no password vault
        // either"): the vault gets its deep-settings home next to the lock.
        Row vault = choice(R.drawable.ic_lock, "Saved passwords",
                com.bolt.browser.util.PasswordVault.count(this) + " logins · encrypted", () ->
                        startActivity(new Intent(this, com.bolt.browser.ui.PasswordVaultActivity.class)));
        vault.sub = "The login vault behind the device credential";
        rows.add(vault);
        // v1.4.37-beta79 — THE PASSWORD-MANAGER DOOR (the field, from the
        // extension ask): Chrome-style extensions cannot run in a WebView,
        // but Google, Bitwarden and Proton all fill web forms through
        // Android's own autofill service. This row names the current state
        // and opens the system picker where one of them can be chosen.
        Row pm = action(R.drawable.ic_lock, "Password manager autofill",
                autofillState(), () -> {
                    try {
                        startActivity(new Intent(
                                android.provider.Settings.ACTION_REQUEST_SET_AUTOFILL_SERVICE));
                    } catch (Throwable t) {
                        try {
                            startActivity(new Intent(android.provider.Settings.ACTION_SETTINGS));
                        } catch (Throwable ignored) {}
                    }
                });
        pm.sub = "Use Google, Bitwarden, Proton Pass and other autofill apps";
        rows.add(pm);
        // v1.4.37-beta86 — surface the built-in 2FA Authenticator right beside
        // Saved passwords and Password manager autofill.
        Row auth = choice(R.drawable.ic_lock, "Authenticator",
                "2FA codes · local", () ->
                        startActivity(new Intent(this, com.bolt.browser.ui.AuthenticatorActivity.class)));
        auth.sub = "Two-factor (TOTP) codes stored securely on this device";
        rows.add(auth);
        // v1.3.39 — PROFILES (menu-3 #13). v1.4.37-beta6 (WIP 7 P4): the
        // ONE-ROUTE LAW — profiles live UNDER Workspaces now (this row opens
        // the consolidated home; no duplicate profile route).
        Row prof = choice(R.drawable.ic_person, "Workspaces",
                com.bolt.browser.util.Profiles.count(this) + " profiles · encrypted", () ->
                        startActivity(new Intent(this, com.bolt.browser.ui.WorkspacesActivity.class)));
        prof.sub = "Named spaces — each carries its own tabs, profile and sessions";
        rows.add(prof);
    }

    /** v1.3.82 — the Storage row's dialog: measures on a worker thread
     *  (a full data-dir walk is blocking IO), fills the live report in,
     *  and "Clean now" runs the close-out sweep (CacheGuard.exit — cache
     *  subtrees always, the site-data diet behind its toggle; the
     *  v1.4.37-beta116 P1 convergence pass runs first so Data converges
     *  against evictTo, not just the cache axis). */
    private void showStorageReport() {
        // v1.4.37-beta8 (P6): the stock report popup -> the ZEN notice
        // sheet (the measuring message becomes the body; the thread below
        // rewrites the same TextView when the real numbers land)
        final android.widget.TextView[] msgRef = new android.widget.TextView[1];
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        TextView ttl = new TextView(this);
        ttl.setText("Storage");
        ttl.setTextSize(18);
        ttl.setTypeface(com.bolt.browser.util.Ui.medium());
        ttl.setTextColor(Fx.txt(this));
        ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
        TextView m = new TextView(this);
        m.setText("Measuring…");
        m.setTextSize(14);
        m.setTextColor(Fx.dim(this));
        m.setLineSpacing(Fx.dp(this, 2), 1f);
        body.addView(m, new LinearLayout.LayoutParams(-1, -2));
        msgRef[0] = m;
        android.widget.Button clean = com.bolt.browser.util.Ui.filled(this, "Clean now");
        clean.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            // v1.4.31 — door=user: the exit-sweep cadence law names this
            // user-initiated sweep in the diag (cache exit door=user).
            // v1.4.37-beta116 (P1, zai-B): converge Data first, then sweep.
            Fx.toast(this, "Cleaning temporary data…");
            try { dRef[0].dismiss(); } catch (Throwable ignored) {}
            new Thread(() -> {
                try { com.bolt.browser.util.CacheGuard.convergeSync(this); }
                catch (Throwable ignored) {}
                try { com.bolt.browser.util.CacheGuard.exit(this, "user"); }
                catch (Throwable ignored) {}
            }, "bolt-storage-clean").start();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 12);
        body.addView(clean, lp);
        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
        final android.app.Dialog d = dRef[0];
        new Thread(() -> {
            final String rep;
            try {
                rep = com.bolt.browser.util.CacheGuard.report(this);
            } catch (Throwable t) {
                return;
            }
            runOnUiThread(() -> {
                try {
                    if (d.isShowing()) msgRef[0].setText(rep);
                } catch (Throwable ignored) {}
            });
        }, "bolt-storage-report").start();
    }

    /** v1.4.37-beta106 (P1.2) — THE BUDGET SHEET: the truth (StorageTruth:
     *  blocks, Android's Data/Cache definition, by class), the evict-to
     *  chooser, the hard-warning line, "Clean now" (the beta116 convergence
     *  pass + the exit sweep + the orphan-profile sweep, then a re-measure). */
    void showStorageBudget() {
        final android.widget.TextView[] msgRef = new android.widget.TextView[1];
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        TextView ttl = new TextView(this);
        ttl.setText("Storage budget");
        ttl.setTextSize(18);
        ttl.setTypeface(com.bolt.browser.util.Ui.medium());
        ttl.setTextColor(Fx.txt(this));
        ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
        TextView m = new TextView(this);
        m.setText("Measuring…");
        m.setTextSize(14);
        m.setTextColor(Fx.dim(this));
        m.setLineSpacing(Fx.dp(this, 2), 1f);
        body.addView(m, new LinearLayout.LayoutParams(-1, -2));
        msgRef[0] = m;
        TextView warn = new TextView(this);
        warn.setTextSize(13);
        warn.setTextColor(Fx.dim(this));
        warn.setPadding(Fx.dp(this, 4), Fx.dp(this, 10), Fx.dp(this, 4), Fx.dp(this, 4));
        body.addView(warn, new LinearLayout.LayoutParams(-1, -2));
        // the evict-to chooser — v1.4.37-beta116 (P1, zai-B): EVERY value
        // the engine holds by default shows as a chip (32 / 42 / 64 / 128
        // — the owner's (f): the 42 the engine logs as evictTo=42mb was
        // absent while the sheet hardcoded 32/64/128), a custom current
        // value gains its own ACTIVE chip, and the active chip highlights.
        LinearLayout chips = new LinearLayout(this);
        chips.setOrientation(LinearLayout.HORIZONTAL);
        final long[] base = {32L, 42L, 64L, 128L};
        long curMb = prefs.storageEvictMb();
        java.util.List<Long> optList = new java.util.ArrayList<>();
        for (long b : base) optList.add(b);
        if (curMb > 0 && !optList.contains(curMb)) optList.add(curMb);
        final long[] opts = new long[optList.size()];
        for (int i = 0; i < opts.length; i++) opts[i] = optList.get(i);
        final TextView[] chipRefs = new TextView[opts.length];
        Runnable[] paint = new Runnable[1];
        paint[0] = () -> {
            long cur = prefs.storageEvictMb();
            warn.setText("Over the budget, cache-class data goes first (caches, closed containers' "
                    + "leftovers, crash reports). Hard warning at " + (cur + 32) + " MB. Logins, "
                    + "passwords, bookmarks, history and downloads are never touched.");
            for (int i = 0; i < opts.length; i++) {
                TextView c = chipRefs[i];
                if (c == null) continue;
                boolean on = opts[i] == cur;
                c.setTextColor(on ? Fx.txt(this) : Fx.dim(this));
                c.setBackgroundColor(on ? Fx.dim(this) : 0);
            }
        };
        for (int i = 0; i < opts.length; i++) {
            final long mb = opts[i];
            TextView c = new TextView(this);
            c.setText(mb + " MB" + (mb == 42L ? " · default" : ""));
            c.setTextSize(14);
            c.setPadding(Fx.dp(this, 14), Fx.dp(this, 8), Fx.dp(this, 14), Fx.dp(this, 8));
            LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-2, -2);
            clp.rightMargin = Fx.dp(this, 8);
            chips.addView(c, clp);
            chipRefs[i] = c;
            c.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                prefs.setStorageEvictMb(mb);
                paint[0].run();
                try {
                    com.bolt.browser.util.Diag.log(this, "storage budget set evictTo=" + mb
                            + "mb door=settings");
                } catch (Throwable ignored) {}
            });
        }
        body.addView(chips, new LinearLayout.LayoutParams(-1, -2));
        paint[0].run();
        // v1.4.37-beta116 (P1, zai-B) — THE CLEAN DOOR CONVERGES (the
        // owner's (g): three taps freed 7 MB of appcache once and Data
        // never moved): the CONVERGENCE pass runs first — the data-axis
        // ladder against evictTo — THEN the exit sweep (exit() after
        // convergeSync returns, so this pass is not holding `running`
        // when the sweep checks it), then the orphan reclaim + the
        // refreshed truth.
        android.widget.Button clean = com.bolt.browser.util.Ui.filled(this, "Clean now");
        clean.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            try {
                com.bolt.browser.util.Diag.log(this, "storage budget clean door=user");
            } catch (Throwable ignored) {}
            new Thread(() -> {
                try { com.bolt.browser.util.CacheGuard.convergeSync(this); }
                catch (Throwable ignored) {}
                try { com.bolt.browser.util.CacheGuard.exit(this, "user"); }
                catch (Throwable ignored) {}
                try {
                    final long[] r = com.bolt.browser.core.Tab.reclaimOrphanContainerProfiles(this);
                    com.bolt.browser.util.Diag.log(this, "storage budget orphans=" + r[0]
                            + " freedBytes=" + r[1]);
                } catch (Throwable ignored) {}
                final String rep;
                try { rep = com.bolt.browser.util.StorageTruth.report(this); }
                catch (Throwable t) { return; }
                runOnUiThread(() -> {
                    try { if (dRef[0] != null && dRef[0].isShowing()) msgRef[0].setText(rep); }
                    catch (Throwable ignored) {}
                });
            }, "bolt-storage-budget-clean").start();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 12);
        body.addView(clean, lp);
        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
        new Thread(() -> {
            final String rep;
            try { rep = com.bolt.browser.util.StorageTruth.report(this); }
            catch (Throwable t) { return; }
            runOnUiThread(() -> {
                try {
                    if (dRef[0] != null && dRef[0].isShowing()) msgRef[0].setText(rep);
                } catch (Throwable ignored) {}
            });
        }, "bolt-storage-report").start();
    }

    /** a small dir walk in blocks (the voice sheet's per-tier sizes). */
    private static long duBlocks(java.io.File root) {
        long n = 0L;
        try {
            java.util.ArrayDeque<java.io.File> stack = new java.util.ArrayDeque<>();
            stack.add(root);
            while (!stack.isEmpty()) {
                java.io.File f = stack.pop();
                n += com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.isDirectory()) {
                    java.io.File[] ks = f.listFiles();
                    if (ks != null) for (java.io.File k : ks) stack.push(k);
                }
            }
        } catch (Throwable ignored) {}
        return n;
    }

    /** v1.4.37-beta112 (P2) — one EQUAL-THIRDS slot for an engine block's
     *  button line (weight 1 + a 3dp breathing margin each side): the
     *  buttons share their OWN line, so no weighted label can ever be
     *  starved to a ~1ch vertical wrap again (the beta111 corpse). */
    private LinearLayout.LayoutParams voiceBtnSlot() {
        // v1.4.37-beta117 (P3.3, zai-2) — THE WRAP FIX: the old slot was
        // width=0/weight=1 — three pills split the row into thirds and
        // "Download" wrapped MID-WORD ("Downlo ad", the owner's Image A).
        // WRAP_CONTENT + a small min-width + single-line buttons: no label
        // ever wraps; the row scrolls its pills only if truly crowded.
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
        lp.leftMargin = Fx.dp(this, 3);
        lp.rightMargin = Fx.dp(this, 3);
        return lp;
    }

    /** v1.4.37-beta107 (P1.2) — THE VOICE MODELS SHEET: the on-disk truth
     *  per tier (BOTH dirs are keepers: base ~67 MB + tiny ~32 MB), a
     *  one-tap Delete (model FILES only — the tier choice stays), an
     *  honest re-download note, and the proof lines. */
    void showVoiceModels() {
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        // v1.4.37-beta110 (P5.1) — the shared house-style components (heading /
        // note / 48 dp row / badge) replace the bespoke text + row builds.
        body.addView(com.bolt.browser.util.Ui.sheetHeading(this, "Voice models"),
                new LinearLayout.LayoutParams(-1, -2));
        // v1.4.37-beta113 (P2) — the moonshine engines are RETIRED (the
        // owner: "remove the Moonshines fully and keep TinyASR or System
        // only"); the sheet lists TinyASR (the default) + the System speech
        // service, and the upgrade purge removed every moonshine file (the
        // corrupted one included) — scripts/v1437b113/ carries the evidence.
        TextView note = com.bolt.browser.util.Ui.sheetNote(this,
                "Two engines: TinyASR English (the recommended default — "
                + "on-device, streaming, ~37 MB download) and the System speech "
                + "service (the phone's own recognizer, 0 MB). Deleting removes "
                + "the downloaded engine's files only — voice search offers the "
                + "download again the next time you use it. With \"Keep voice "
                + "models\" off (the default) the engine's files leave when you "
                + "close Bolt."
                // v1.4.37-beta117 (P3, zai-2): with keep ON the compressed
                + " With \"Keep\" on, the compressed archive stays OUTSIDE "
                + "app data (Download/BoltVoice — survives Clear data; app "
                + "data keeps only the ~2 MB engine) and the ~40 MB "
                + "extracted copy lives in Cache only while Bolt runs."
                // v1.4.37-beta115 (P2, zai-B) — THE ENGLISH-ONLY STRIP
                // VERDICT, said plainly where the owner looks: the upstream
                // pack is one shared model with per-language tokenizers —
                // ru/uk ride nearly free (8% of the bytes) and cost nothing
                // at run time (the decoder is English-locked); no smaller
                // English pack exists upstream. Full evidence:
                // scripts/v1437b115/tinyasr_strip_verdict.md.
                + " The ~37 MB pack is the English pack — it ships as one "
                + "shared model with ru/uk riding along at no run-time cost; "
                + "no smaller English-only download exists.");
        body.addView(note, new LinearLayout.LayoutParams(-1, -2));

        // Keep toggle + Delete all stay ahead of the third-engine row so the
        // beta108 probe contract (the sheet's first 9,000 chars carry the
        // Delete-all diag) holds verbatim.
        android.widget.CheckBox keep = new android.widget.CheckBox(this);
        keep.setText("Keep voice models between sessions");
        keep.setChecked(com.bolt.browser.util.TinyAsr.keepModels(this));
        keep.setOnCheckedChangeListener((bv, on) ->
                com.bolt.browser.util.TinyAsr.setKeepModels(this, on));
        body.addView(keep, new LinearLayout.LayoutParams(-1, -2));

        // Delete all
        android.widget.Button delAll = com.bolt.browser.util.Ui.filled(this, "Delete all models");
        delAll.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            new Thread(() -> {
                long freed = com.bolt.browser.util.TinyAsr.deleteAll(this);
                try {
                    com.bolt.browser.util.Diag.log(this, "voice models delete name=all freedBytes=" + (freed / 1024) + "kb");
                    com.bolt.browser.util.StorageTruth.breakdown(this, "afterVoiceDelete", 0L);
                } catch (Throwable ignored) {}
                runOnUiThread(() -> {
                    try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                    Fx.toast(this, freed > 0
                            ? "Deleted " + (freed / (1024 * 1024)) + " MB — downloads again on next use"
                            : "No voice models were on disk");
                });
            }, "bolt-voice-delete").start();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 12);
        body.addView(delAll, lp);

        // v1.4.37-beta109 (P3) — THE THIRD ENGINE: TinyASR English.
        // On-demand only: the engine .so + pack + Silero VAD are downloaded
        // with an honest ~37 MB total, verified by sha256, and are never
        // bundled in the APK.
        {
            // v1.4.37-beta117 (P3, zai-2) — the THREE-WAY honest split (the
            // owner's (d): the old row summed the BoltVoice archive + the
            // cache working copy into ONE scary 74 MB number — two storage
            // classes added together). NEVER summed again: app data holds
            // the engine .so; the archive lives OUTSIDE app data; the
            // working copy exists only while voice is in use.
            final long dBytes = com.bolt.browser.util.TinyAsr.dataBytes(this);
            final long aBytes = com.bolt.browser.util.TinyAsr.archiveHomeBytes(this);
            final long wBytes = com.bolt.browser.util.TinyAsr.workingBytes(this);
            final boolean tact = com.bolt.browser.util.TinyAsr.isActive(this);
            // v1.4.37-beta112 (P2) — the same VERTICAL ENGINE BLOCK as the
            // Moonshine rows (label+badge line over the three-button line).
            LinearLayout block = com.bolt.browser.util.Ui.sheetBlock(this);
            block.setOrientation(LinearLayout.VERTICAL);
            LinearLayout labLine = com.bolt.browser.util.Ui.sheetRow(this);
            final TextView tlab = new TextView(this);
            tlab.setText("TinyASR English  " + (tact ? "(active)" : "(unused)"));
            tlab.setTextSize(14);
            tlab.setTextColor(Fx.txt(this));
            tlab.setMaxLines(2);
            tlab.setEllipsize(android.text.TextUtils.TruncateAt.END);
            labLine.addView(tlab, new LinearLayout.LayoutParams(0, -2, 1f));
            // v1.4.37-beta117 (P3) — the split line under the label (zai-1's
            // note adopted: never claim a cache that does not exist — the
            // cache clause prints ONLY while a working copy is live, same
            // gate as the settings row)
            final TextView split = new TextView(this);
            split.setText("app data " + (dBytes / (1024 * 1024)) + " MB · archive "
                    + (aBytes / (1024 * 1024)) + " MB in Download/BoltVoice"
                    + (wBytes > 0
                        ? " · cache " + (wBytes / (1024 * 1024)) + " MB while open"
                        : ""));
            split.setTextSize(12);
            split.setTextColor(Fx.txt(this));
            split.setMaxLines(2);
            split.setEllipsize(android.text.TextUtils.TruncateAt.END);
            labLine.addView(com.bolt.browser.util.Ui.badge(this, "Local"),
                    new LinearLayout.LayoutParams(-2, -2));
            block.addView(labLine, new LinearLayout.LayoutParams(-1, -2));
            block.addView(split, new LinearLayout.LayoutParams(-1, -2));
            LinearLayout row = com.bolt.browser.util.Ui.sheetRow(this);
            final android.widget.Button tdl = com.bolt.browser.util.Ui.quiet(this, "Download"); // v1.4.37-beta117 (P3.3): no label wraps mid-word
            tdl.setSingleLine();
            tdl.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                tdl.setEnabled(false);
                Fx.toast(this, com.bolt.browser.util.TinyAsr.totalLabel());
                new Thread(() -> {
                    boolean ok = false;
                    try {
                        ok = com.bolt.browser.util.TinyAsr.downloadBlockingInt(this, p -> runOnUiThread(() -> {
                            try { tlab.setText("TinyASR English  downloading " + p + " %"); }
                            catch (Throwable ignored) {}
                        }));
                    } catch (Throwable ignored) {}
                    final boolean fok = ok;
                    runOnUiThread(() -> {
                        try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                        Fx.toast(this, fok ? "TinyASR ready" : "TinyASR download failed");
                        if (fok) showVoiceModels();
                    });
                }, "bolt-tinyasr-download").start();
            });
            row.addView(tdl, voiceBtnSlot());
            android.widget.Button tuse = com.bolt.browser.util.Ui.quiet(this, "Use"); // v1.4.37-beta117 (P3.3): no label wraps mid-word
            tuse.setSingleLine();
            tuse.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                com.bolt.browser.util.TinyAsr.setActive(this, true);
                try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                Fx.toast(this, com.bolt.browser.util.TinyAsr.ready(this)
                        ? "TinyASR active" : "TinyASR selected — Download to finish");
                showVoiceModels();
            });
            row.addView(tuse, voiceBtnSlot());
            android.widget.Button tdel = com.bolt.browser.util.Ui.quiet(this, "Delete"); // v1.4.37-beta117 (P3.3): no label wraps mid-word
            tdel.setSingleLine();
            tdel.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                new Thread(() -> {
                    long freed = com.bolt.browser.util.TinyAsr.delete(this);
                    try {
                        com.bolt.browser.util.Diag.log(this, "voice models delete name=TinyASR"
                                + " freedBytes=" + (freed / 1024) + "kb");
                        com.bolt.browser.util.StorageTruth.breakdown(this, "afterVoiceDelete", 0L);
                    } catch (Throwable ignored) {}
                    runOnUiThread(() -> {
                        try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                        Fx.toast(this, freed > 0
                                ? "Deleted " + (freed / (1024 * 1024)) + " MB — downloads again on next use"
                                : "No TinyASR data on disk");
                    });
                }, "bolt-voice-delete").start();
            });
            row.addView(tdel, voiceBtnSlot());
            block.addView(row, new LinearLayout.LayoutParams(-1, -2));
            body.addView(block, new LinearLayout.LayoutParams(-1, -2));
        }

        // v1.4.37-beta110 (P4.3) — THE ONLINE TIER in the engine list: zero
        // model storage, labeled Online with its privacy note; Use asks
        // consent first (never default).
        {
            // v1.4.37-beta112 (P2) — the same VERTICAL ENGINE BLOCK: label +
            // badge line, then the full-width Use button (its own line).
            // v1.4.37-beta112 (P7) — THE HONEST LABEL: this tier IS the
            // phone's own speech service (the owner: "what difference is it
            // from the built-in one?" — none), so the row says so and the
            // badge reads System, never Online (the dead online label is
            // the corpse this round buries; the verdict note below says why
            // no cloud engine ships).
            LinearLayout block = com.bolt.browser.util.Ui.sheetBlock(this);
            block.setOrientation(LinearLayout.VERTICAL);
            LinearLayout labLine = com.bolt.browser.util.Ui.sheetRow(this);
            TextView lab = new TextView(this);
            final boolean onlineActive = "online".equals(prefs.voiceEngine());
            lab.setText("System speech (the phone's own service)  0 MB  "
                    + (onlineActive ? "(active)" : "(on demand)"));
            lab.setTextSize(14);
            lab.setTextColor(Fx.txt(this));
            lab.setMaxLines(2);
            lab.setEllipsize(android.text.TextUtils.TruncateAt.END);
            labLine.addView(lab, new LinearLayout.LayoutParams(0, -2, 1f));
            labLine.addView(com.bolt.browser.util.Ui.badge(this, "System"),
                    new LinearLayout.LayoutParams(-2, -2));
            block.addView(labLine, new LinearLayout.LayoutParams(-1, -2));
            android.widget.Button ouse = com.bolt.browser.util.Ui.quiet(this, "Use"); // v1.4.37-beta117 (P3.3): no label wraps mid-word
            ouse.setSingleLine();
            ouse.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                Runnable apply = () -> {
                    try { prefs.setVoiceEngine("online"); } catch (Throwable ignored) {}
                    try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                    Fx.toast(this, "System speech voice active — 0 MB");
                    showVoiceModels();
                };
                if (prefs.b("voiceSysConsent", false)) apply.run();
                else com.bolt.browser.util.VoiceSearch.askOnlineConsent(this, apply);
            });
            block.addView(ouse, new LinearLayout.LayoutParams(-1, Fx.dp(this, 48)));
            body.addView(block, new LinearLayout.LayoutParams(-1, -2));
        }

        // v1.4.37-beta112 (P7) — THE ONLINE VERDICT, said in the sheet so
        // the owner never has to ask again why there is no online engine:
        // no honest keyless free cloud STT exists (the candidates + reasons
        // ride scripts/v1437b112/online_voice_verdict.md); the System row
        // is the phone's own recognizer — identical to the built-in one.
        body.addView(com.bolt.browser.util.Ui.sheetNote(this,
                "Why no online engine: every free-looking cloud voice needs an "
                + "app key or a user account (Google, Microsoft, Azure, Whisper "
                + "hosts), and the Web Speech API does not exist in WebView. The "
                + "System row is the phone's own speech service — the same one "
                + "other apps use; when it is unavailable on this device, the "
                + "local engines above are the honest fallback."),
                new LinearLayout.LayoutParams(-1, -2));

        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }

    private void clearDataDialog() {
        // v1.4.37-beta8 (P6): the stock multi-choice popup -> the ZEN
        // switch sheet (browsing data + on-exit data share the builder)
        final boolean[] checks = {false, false, false, false, false};
        String[] names = {getString(R.string.clear_cache), getString(R.string.clear_history),
                getString(R.string.clear_cookies), getString(R.string.clear_storage),
                getString(R.string.clear_passwords)};
        Runnable wipe = () -> {
                    // real wipe (same process as the browser activity: the live
                    // WebViews are reachable through the shared TabManager).
                    // v1.3.13: the physical cache delete now reports how many
                    // bytes it actually freed — visible proof the app cache
                    // really is being emptied.
                    Fx.toast(this, getString(R.string.cleared));
                    com.bolt.browser.util.DataWipe.wipeAll(this,
                            checks[0], checks[1], checks[2], checks[3], checks[4],
                            freed -> runOnUiThread(() -> {
                                if (freed > 0) {
                                    Fx.toast(this, getString(R.string.cleared)
                                            + " · " + (freed / (1024 * 1024)) + " MB");
                                }
                            }));
                    // live pages must reload, otherwise they re-persist their
                    // in-memory login state right after the wipe
                    if (checks[2] || checks[3]) {
                        new android.os.Handler(getMainLooper()).postDelayed(
                                () -> com.bolt.browser.util.DataWipe.reloadAllTabs(this), 450);
                    }
        };
        switchChecklistSheet(getString(R.string.clear_browsing_data),
                getString(R.string.delete), names, checks, wipe);
    }

    private void exitChecklist() {
        // v1.4.37-beta8 (P6): the stock multi-choice popup -> the ZEN
        // switch sheet (the shared builder)
        final boolean[] checks = {prefs.clearExit("cache"), prefs.clearExit("history"),
                prefs.clearExit("cookies"), prefs.clearExit("storage"), prefs.clearExit("passwords")};
        String[] names = {getString(R.string.clear_cache), getString(R.string.clear_history),
                getString(R.string.clear_cookies), getString(R.string.clear_storage),
                getString(R.string.clear_passwords)};
        Runnable save = () -> {
                    prefs.set("exit_cache", checks[0]);
                    prefs.set("exit_history", checks[1]);
                    prefs.set("exit_cookies", checks[2]);
                    prefs.set("exit_storage", checks[3]);
                    prefs.set("exit_passwords", checks[4]);
        };
        switchChecklistSheet(getString(R.string.clear_on_exit),
                getString(R.string.save), names, checks, save);
    }

    /** v1.4.37-beta8 (P6) — the shared multi-toggle ZEN sheet (the stock
     *  setMultiChoiceItems retirement): a title, one modern-switch row per
     *  item, and the filled action button. */
    private void switchChecklistSheet(String title, String action, String[] names,
            final boolean[] checks, final Runnable onAction) {
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextSize(18);
        t.setTypeface(com.bolt.browser.util.Ui.medium());
        t.setTextColor(Fx.txt(this));
        t.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        for (int i = 0; i < names.length; i++) {
            final int idx = i;
            LinearLayout r = new LinearLayout(this);
            r.setOrientation(LinearLayout.HORIZONTAL);
            r.setGravity(Gravity.CENTER_VERTICAL);
            r.setPadding(Fx.dp(this, 4), Fx.dp(this, 6), Fx.dp(this, 4), Fx.dp(this, 6));
            TextView n = new TextView(this);
            n.setText(names[i]);
            n.setTextSize(15);
            n.setTextColor(Fx.txt(this));
            n.setMaxLines(1);
            n.setEllipsize(android.text.TextUtils.TruncateAt.END);
            r.addView(n, new LinearLayout.LayoutParams(0, -2, 1f));
            r.addView(com.bolt.browser.util.Ui.modernSwitch(this, checks[i],
                    on -> checks[idx] = on), new LinearLayout.LayoutParams(-2, -2));
            body.addView(r, new LinearLayout.LayoutParams(-1, -2));
        }
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        android.widget.Button ok = com.bolt.browser.util.Ui.filled(this, action);
        ok.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            try { dRef[0].dismiss(); } catch (Throwable ignored) {}
            if (onAction != null) {
                try { onAction.run(); } catch (Throwable ignored) {}
            }
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 14);
        body.addView(ok, lp);
        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }

    private void buildMedia(List<Row> rows) {
        // v1.4.37-beta4 (P5) — BACKGROUND PLAYBACK IS PER-SITE now (the
        // maintainer's decision: OFF for ALL sites by default; his
        // whitelist rides the exact-host siteBool "bgPlay"). The row
        // toggles the LIVE site when the browser shares one; with no
        // live site it says so honestly.
        String live = com.bolt.browser.ui.BrowserActivity.liveSiteHost;
        boolean liveOk = live != null && !live.isEmpty();
        // v1.4.37-beta109 (zai review fix, P1.2 parity law): the row TITLE is
        // the STABLE identifier the search index deep-links by — the live
        // host rode the title ("Background playback (github.com)") and broke
        // the parity match both in the suite (liveSiteHost leaks across
        // sandbox-shared classes) and ON DEVICE while browsing. The host
        // now rides the sub-line; the title never mutates.
        Row bgRow = toggle(R.drawable.ic_volume, getString(R.string.background_play),
                liveOk && com.bolt.browser.util.Prefs.get(this).siteBgAllowed(live),
                (b, on) -> {
                    if (!liveOk) {
                        Fx.toast(this, "Open a website first — the whitelist is per site");
                        return;
                    }
                    com.bolt.browser.util.Prefs.get(this).setSite(live, "bgPlay", on);
                    // the whitelist flip reaches the live tab's spoof
                    // immediately (the __boltSetMedia per-tab path)
                    com.bolt.browser.core.TabManager tmx =
                            com.bolt.browser.core.TabManager.get(this);
                    for (com.bolt.browser.core.Tab t : tmx.tabs) {
                        if (t.web == null) continue;
                        String js = "window.__boltSetMedia && window.__boltSetMedia('"
                                + com.bolt.browser.media.MediaHook.mediaSettingsJson(
                                        prefs, com.bolt.browser.util.Prefs.get(this)
                                                .siteBgAllowed(com.bolt.browser.util.Fx
                                                        .hostOf(t.url == null ? "" : t.url)))
                                        .replace("'", "\\'") + "')";
                        try { t.web.evaluateJavascript(js, null); } catch (Throwable ignored) {}
                    }
                });
        if (liveOk) bgRow.sub = "Per-site whitelist · toggling " + live
                + " · off everywhere by default";
        else bgRow.sub = "Per-site whitelist · open a website first";
        rows.add(bgRow);
        // v1.3.13: the "media notification" toggle is gone — the media
        // notification is now intrinsic to playback (it IS the background
        // playback engine and its control surface, Opera-style: it appears
        // when media starts, stays while paused until swiped, and controls
        // playback in-app / backgrounded / closed). A toggle that lied about
        // turning that off was worse than no toggle.
        // v1.4.21 — SHOW MEDIA ARTWORK (the artwork half of the notification
        // CAN honestly be turned off, and on API <= 29 it defaults OFF: the
        // SystemUI artwork-recycle family killed the user's process three
        // times over three releases — v1.3.22 guard, v1.3.27 fresh copy +
        // 1px shrink, v1.4.20 size cap, all reduced none cured; the v1.4.21
        // root cause was the SHARED artCopy() instance across
        // METADATA_KEY_ART/ALBUM_ART, now per-channel). OFF = text-only
        // notification, which cannot crash. The service re-reads the pref
        // at its next publish — no live push needed (the toggle lands on
        // the very next title/state change).
        Row art = toggle(R.drawable.ic_volume, getString(R.string.media_artwork),
                prefs.mediaArtwork(), (b, on) -> {
                    prefs.setMediaArtwork(on);
                    // an immediate re-publish so the change is visible now
                    try {
                        com.bolt.browser.media.MediaControlService
                                .requestPublish(this);
                    } catch (Throwable ignored) {}
                });
        art.sub = getString(R.string.media_artwork_desc);
        rows.add(art);
        Row booster = toggle(R.drawable.ic_volume, getString(R.string.media_booster),
                prefs.mediaBooster(), (b, on) -> {
                    prefs.setMediaBooster(on);
                    // push the new settings into live tabs immediately
                    String js = "window.__boltSetMedia && window.__boltSetMedia('"
                            + com.bolt.browser.media.MediaHook.mediaSettingsJson(prefs)
                                    .replace("'", "\\'") + "')";
                    com.bolt.browser.core.TabManager tmx =
                            com.bolt.browser.core.TabManager.get(this);
                    for (com.bolt.browser.core.Tab t : tmx.tabs) {
                        if (t.web != null) {
                            try { t.web.evaluateJavascript(js, null); } catch (Throwable ignored) {}
                        }
                    }
                });
        booster.sub = getString(R.string.media_booster_desc);
        rows.add(booster);
        // v1.3.79 — THE SILENCE SKIPPER (Settings default; the media FAB's
        // video-control sheet carries the in-session switch)
        Row skip = toggle(R.drawable.ic_next, getString(R.string.skip_silence),
                prefs.mediaSkip(), (b, on) -> {
                    prefs.setMediaSkip(on);
                    String js = "window.__boltSetMedia && window.__boltSetMedia('"
                            + com.bolt.browser.media.MediaHook.mediaSettingsJson(prefs)
                                    .replace("'", "\'") + "')";
                    com.bolt.browser.core.TabManager tmx =
                            com.bolt.browser.core.TabManager.get(this);
                    for (com.bolt.browser.core.Tab t : tmx.tabs) {
                        if (t.web != null) {
                            try { t.web.evaluateJavascript(js, null); } catch (Throwable ignored) {}
                        }
                    }
                });
        skip.sub = getString(R.string.skip_silence_desc);
        rows.add(skip);
        // v1.3.87 — THE SKIP TUNING (the field report: "give control options
        // for all these settings like relative 1x-8x speed for the silence,
        // start after x ms of silence appearing, stop before x ms of
        // non-silence part, also add the unique feature like ignore
        // silences for less than x ms"). One sheet (SkipTune.kt), shared
        // with the media FAB's video-control sheet; knobs apply live.
        rows.add(action(R.drawable.ic_tune, getString(R.string.skip_tune_row),
                prefs.skipFactor() + "x · start " + prefs.skipAttack() + " ms · rewind "
                        + prefs.skipRelease() + " ms · ignore <" + prefs.skipMinSilence() + " ms",
                () -> com.bolt.browser.util.SkipTune.sheet(this, prefs, () -> {
                    String js = "window.__boltSetMedia && window.__boltSetMedia('"
                            + com.bolt.browser.media.MediaHook.mediaSettingsJson(prefs)
                                    .replace("'", "\\'") + "')";
                    com.bolt.browser.core.TabManager tmx =
                            com.bolt.browser.core.TabManager.get(this);
                    for (com.bolt.browser.core.Tab t : tmx.tabs) {
                        if (t.web != null) {
                            try { t.web.evaluateJavascript(js, null); } catch (Throwable ignored) {}
                        }
                    }
                    refresh();
                })));
        rows.add(toggle(R.drawable.ic_speak, getString(R.string.vocal_boost),
                prefs.vocalOn(), (b, on) -> prefs.setVocalOn(on)));
        // v1.3.27 — background survival kit: the battery-optimization
        // whitelist + the OEM killer countermeasures (autostart deep links,
        // per-manufacturer instructions), one tap away. Also auto-offered
        // once, right after a session was killed while playing (the
        // heartbeat-evidence dialog from BrowserActivity.onResume).
        rows.add(action(R.drawable.ic_power, getString(R.string.background_survival),
                com.bolt.browser.util.BackgroundSurvival.statusLine(this), () ->
                        com.bolt.browser.util.BackgroundSurvival.showOffer(this, null)));
        String[] vols = {"200%", "300%", "400%"};
        int mv = prefs.i("maxVolume", 400);
        int sel = mv <= 200 ? 0 : mv <= 300 ? 1 : 2;
        rows.add(choice(R.drawable.ic_volume, getString(R.string.max_volume), mv + "%", () ->
                Ui.choiceSheet(this, getString(R.string.max_volume), vols, sel, w -> {
                    prefs.set("maxVolume", new int[]{200, 300, 400}[w]);
                    refresh();
                })));
        // v1.3.38 — AUTO PICTURE-IN-PICTURE (menu item 9): leaving via home
        // with a FULLSCREEN VIDEO up floats the video. Manual entry always
        // lives in the page menu.
        // v1.3.41: video-only — plain media never shrinks the whole site into
        // the window any more (v1.3.40 field report); it keeps playing as
        // background audio instead.
        Row ap = toggle(R.drawable.ic_arrow_up, "Auto picture-in-picture",
                prefs.b("autoPip", true), (b, on) -> prefs.set("autoPip", on));
        ap.sub = "Swiping home during a fullscreen video floats the video. Other media keeps playing as background audio.";
        rows.add(ap);
    }

    private void buildScripts(List<Row> rows) {
        rows.add(toggle(R.drawable.ic_script, getString(R.string.scripts_enabled),
                prefs.b("userscripts", true), (b, on) -> prefs.set("userscripts", on)));
        rows.add(choice(R.drawable.ic_code, getString(R.string.userscripts),
                "Manage userscripts", () ->
                        startActivity(new Intent(this, com.bolt.browser.scripts.UserscriptsActivity.class))));
    }

    private void buildAdvanced(List<Row> rows) {
        // (Interactions is its own builder since v1.4.37-beta109 P1.1.)
        // v1.4.37-beta9 (T7) — THE SCRIPTS FOLD: the standalone Userscripts
        // category retired; its two rows (the master switch + the manager
        // door) ride the top of "Backup & advanced" so every deep link and
        // the search index keep resolving (the "scripts" cat key still
        // routes here through the same builders).
        buildScripts(rows);
        // v1.4.37-beta108 (P1.1/P1.2) — THE REAL ROWS (not phantom search):
        // Storage budget + Voice models live here so browsing Settings shows them.
        Row budgetRow = action(R.drawable.ic_dl_arch, "Storage budget", null, this::showStorageBudget);
        budgetRow.sub = "Keep data under " + prefs.storageEvictMb() + " MB · see where it lives";
        rows.add(budgetRow);
        final Row[] vmRef = new Row[1];
        Row vm2 = action(R.drawable.ic_mic, "Voice models", null, this::showVoiceModels);
        vmRef[0] = vm2;
        rows.add(vm2);
        new Thread(() -> {
            // v1.4.37-beta117 (P3, zai-2) — the row NEVER sums the archive
            // (BoltVoice) with the working copy (Cache) again: the beta116
            // corpse summed 36,316 kb + 39,513 kb into "74 MB". The honest
            // split names each class where it lives.
            final long d, a, w;
            try {
                d = com.bolt.browser.util.TinyAsr.dataBytes(this);
                a = com.bolt.browser.util.TinyAsr.archiveHomeBytes(this);
                w = com.bolt.browser.util.TinyAsr.workingBytes(this);
            } catch (Throwable t) { return; }
            // v1.4.37-beta113 (P2): moonshine retired — TinyASR is the only
            // model on disk (the System speech tier stores nothing).
            final int models = (d > 0 || a > 0 || w > 0) ? 1 : 0;
            final String sub = (a > 0)
                    ? "0 MB app data · archive " + (a / (1024 * 1024))
                        + " MB in Download/BoltVoice"
                        + (w > 0 ? " · cache " + (w / (1024 * 1024)) + " MB while open" : "")
                    : (d > 0 || w > 0)
                        ? (d / (1024 * 1024)) + " MB app data · ~40 MB cache while open"
                        : "None on disk · downloaded only when you use voice";
            try { com.bolt.browser.util.Diag.log(this,
                    "settings voice row shown models=" + models
                            + " data=" + (d / 1024) + "kb archive=" + (a / 1024)
                            + "kb working=" + (w / 1024) + "kb"); }
            catch (Throwable ignored) {}
            runOnUiThread(() -> { try { vmRef[0].sub = sub; adapter.notifyDataSetChanged(); } catch (Throwable ignored) {} });
        }, "bolt-voice-size").start();
        // v1.4.37-beta9 (T7) — the BACKUP DOOR rides its named category now
        // ("Backup & advanced"): export/import + weekly auto-backup
        rows.add(action(R.drawable.ic_backup, getString(R.string.backup_export),
                "Export or import everything as a zip — pick exactly what rides along.",
                () -> startActivity(new Intent(this, BackupActivity.class))));
        String[] names = getResources().getStringArray(R.array.ua_names);
        Row ua = choice(R.drawable.ic_mobile, getString(R.string.global_ua),
                names[Math.max(0, Math.min(names.length - 1, prefs.uaIndex()))], () ->
                Ui.choiceSheet(this, getString(R.string.global_ua), names, prefs.uaIndex(), w -> {
                    prefs.set("ua", w);
                    refresh();
                }));
        ua.section = getString(R.string.cat_advanced);
        rows.add(ua);
        rows.add(toggle(R.drawable.ic_sun, getString(R.string.keep_screen_on),
                prefs.b("keepScreenOn", false), (b, on) -> prefs.set("keepScreenOn", on)));
        // v1.3.21 — self-service debugging surface. The three rows that turn
        // "it crashed" / "passkeys don't work" field reports into diagnoses:
        // live passkey capability probe (+ actionable guidance), one-tap
        // diagnostics export, and the web-engine cache repair.
        rows.add(choice(R.drawable.ic_lock, "Passkey status",
                com.bolt.browser.util.WebAuthnHelper.shortStatus(this), () ->
                // v1.4.37-beta8 (P6): the stock report -> the notice sheet
                com.bolt.browser.util.Ui.noticeSheet(this, "Passkey status",
                        com.bolt.browser.util.WebAuthnHelper.statusReport(this), null, null)));
        // v1.3.24: stored passkeys (BoltAuthenticator) — visibility + local wipe.
        // Sites manage their own side; this removes the DEVICE copy (and its
        // AndroidKeyStore keys) when a passkey was created by mistake or a
        // site-side removal left a stale discoverable credential behind.
        int pkCount = com.bolt.browser.util.BoltAuthenticator.count(this);
        rows.add(action(R.drawable.ic_lock, "Stored passkeys",
                pkCount == 0 ? "None stored yet — create one from a site's passkey option"
                        : (pkCount + " on this device — tap to remove them all"), () -> {
                    if (pkCount == 0) {
                        Fx.toast(this, "No stored passkeys");
                        return;
                    }
                    // v1.4.37-beta8 (P6): the stock confirm -> the notice sheet
                    com.bolt.browser.util.Ui.noticeSheet(this, "Remove stored passkeys?",
                            "Removes all " + pkCount + " passkey"
                                    + (pkCount == 1 ? "" : "s")
                                    + " stored on this device (site accounts are not"
                                    + " affected — sign in with password/2FA and remove"
                                    + " the passkey there too if needed).",
                            getString(R.string.ok), () -> {
                                new Thread(() -> {
                                    int n = com.bolt.browser.util.BoltAuthenticator.clearAll(this);
                                    runOnUiThread(() -> {
                                        Fx.toast(this, n + " passkey"
                                                + (n == 1 ? "" : "s") + " removed");
                                        refresh();
                                    });
                                }, "bolt-pkwipe").start();
                            });
                }));
        // v1.4.37-beta86 — surface the built-in 2FA Authenticator right under
        // Passkey status / Stored passkeys as well.
        rows.add(choice(R.drawable.ic_lock, "Authenticator",
                "2FA codes · local", () ->
                        startActivity(new Intent(this, com.bolt.browser.ui.AuthenticatorActivity.class))));
        rows.add(action(R.drawable.ic_info, "Copy diagnostics",
                "Renderer restarts, errors and web view version — paste it in chat with crash reports", () -> {
                    try {
                        String log = com.bolt.browser.util.Diag.tail(this, 20000);
                        android.content.ClipboardManager cm =
                                (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
                        cm.setPrimaryClip(android.content.ClipData.newPlainText("bolt-diag",
                                log.isEmpty() ? "(no diagnostics recorded)" : log));
                        Fx.toast(this, "Diagnostics copied to clipboard");
                    } catch (Throwable t) {
                        try { Fx.toast(this, "Copy failed"); } catch (Throwable ignored) {}
                    }
                }));
        // v1.4.37-beta41 (the beta41 brief) — SAVE DIAG AS .TXT (the
        // maintainer's one-tap file export): the whole log writes to a
        // timestamped .txt under files/shared (the FileProvider path the
        // QR share already owns) and leaves through the share sheet as
        // text/plain — upload the file as-is instead of
        // clipboard-copying it into chat.
        rows.add(action(R.drawable.ic_info, "Save diagnostics (.txt)",
                "Writes the log to a file and opens the share sheet — upload it as-is",
                () -> {
                    try {
                        String log = com.bolt.browser.util.Diag.tail(this, 20000);
                        java.io.File dir = new java.io.File(getFilesDir(), "shared");
                        //noinspection ResultOfMethodCallIgnored
                        dir.mkdirs();
                        String stamp = new java.text.SimpleDateFormat(
                                "yyyyMMdd-HHmmss", java.util.Locale.US)
                                .format(new java.util.Date());
                        java.io.File f = new java.io.File(dir,
                                "bolt-diag-" + stamp + ".txt");
                        try (java.io.FileOutputStream out =
                                     new java.io.FileOutputStream(f)) {
                            out.write((log.isEmpty()
                                    ? "(no diagnostics recorded)" : log)
                                    .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        }
                        android.net.Uri uri =
                                androidx.core.content.FileProvider.getUriForFile(
                                        this, getPackageName() + ".fileprovider", f);
                        android.content.Intent it = new android.content.Intent(
                                android.content.Intent.ACTION_SEND);
                        it.setType("text/plain");
                        it.putExtra(android.content.Intent.EXTRA_STREAM, uri);
                        it.putExtra(android.content.Intent.EXTRA_TITLE, f.getName());
                        it.addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        startActivity(android.content.Intent.createChooser(
                                it, "Share diagnostics"));
                        Fx.toast(this, f.getName() + " ready to share");
                    } catch (Throwable t) {
                        try { Fx.toast(this, "Save failed"); } catch (Throwable ignored) {}
                    }
                }));
        rows.add(action(R.drawable.ic_fire, "Repair web engine",
                "Clears cached page code — fixes pages that keep crashing", () ->
                new Thread(() -> {
                    long freed = 0;
                    try { freed = com.bolt.browser.util.DataWipe.wipeRendererCaches(this); }
                    catch (Throwable ignored) {}
                    final long f = freed;
                    runOnUiThread(() -> Fx.toast(this,
                            f > 1024 * 1024 ? "Web engine caches cleared ("
                                    + (f / 1024 / 1024) + " MB)"
                                    : "Web engine caches cleared"));
                }, "bolt-repair").start()));
        // v1.4.37-beta8 (P6d): the FULLSCREEN NOTCH toggle RETIRED here —
        // v1.4.37-beta8's P4 moved the row into Appearance's Surface &
        // chrome group ("Use the notch area") and the move left this copy
        // behind: two live toggles for one pref, two labels, two doors
        // (One Element = One Place). The skinGen bump left with it — the
        // reload-gate budget: SettingsItems holds ZERO recreate-channel
        // bumps now; the notch's layout-level bump lives in Appearance.
        // v1.3.39 — NIGHT SCREEN FILTER (menu-3 #9): intensity + auto
        // schedule ("configure automatic on and off with set up times").
        Row nOn = toggle(R.drawable.ic_moon, "Night screen",
                com.bolt.browser.util.NightScreen.scheduled(this), (b, on) -> {
                    prefs.set("nightOn", on);
                    prefs.set("nightAuto", false);
                    // v1.3.50 (field: "when I turn off or on night screen, I
                    // want live instant change without switching menus"):
                    // re-apply to every live window NOW — the settings toggle
                    // used to wait for the next resume/menu switch.
                    try { com.bolt.browser.util.NightScreen.recheck(this); }
                    catch (Throwable ignored) {}
                    refresh();
                });
        nOn.sub = "A warm amber veil over the page for night reading";
        rows.add(nOn);
        Row nAuto = toggle(R.drawable.ic_moon, "Auto on/off schedule",
                prefs.b("nightAuto", false), (b, on) -> {
                    prefs.set("nightAuto", on);
                    if (on) prefs.set("nightOn", true);
                    // v1.3.50: the schedule flip changes what scheduled()
                    // resolves to RIGHT NOW — apply it live, not on resume.
                    try { com.bolt.browser.util.NightScreen.recheck(this); }
                    catch (Throwable ignored) {}
                    refresh();
                });
        nAuto.sub = "Turns the filter on between the times below";
        rows.add(nAuto);
        if (prefs.b("nightAuto", false)) {
            rows.add(choice(R.drawable.ic_moon, "Turn on at",
                    com.bolt.browser.util.NightScreen.fmt(
                            prefs.i("nightFromM", 22 * 60)), () -> pickTime(true)));
            rows.add(choice(R.drawable.ic_moon, "Turn off at",
                    com.bolt.browser.util.NightScreen.fmt(
                            prefs.i("nightToM", 6 * 60)), () -> pickTime(false)));
        }
        rows.add(choice(R.drawable.ic_moon, "Night intensity",
                prefs.i("nightIntensity", 55) + "%", () -> {
                    final LinearLayout lay = new LinearLayout(this);
                    lay.setOrientation(LinearLayout.VERTICAL);
                    final TextView val = new TextView(this);
                    val.setText(prefs.i("nightIntensity", 55) + "%");
                    val.setGravity(Gravity.CENTER);
                    lay.addView(val, new LinearLayout.LayoutParams(-1, -2));
                    SeekBar sb = new SeekBar(this);
                    sb.setMax(100);
                    sb.setProgress(prefs.i("nightIntensity", 55));
                    sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                        public void onProgressChanged(SeekBar s, int pr, boolean fu) {
                            val.setText(pr + "%");
                            prefs.set("nightIntensity", pr);
                            // v1.3.48 — LIVE PREVIEW: every live veil (this
                            // dialog's included) recolors as the thumb moves,
                            // even when the schedule says OFF.
                            com.bolt.browser.util.NightScreen.preview(pr);
                        }
                        public void onStartTrackingTouch(SeekBar s) {}
                        public void onStopTrackingTouch(SeekBar s) {}
                    });
                    lay.addView(sb, new LinearLayout.LayoutParams(-1, -2));
                    // v1.3.48 — the dialog tints itself (uniform night screen)
                    // and reverts the preview when it closes.
                    // v1.4.37-beta8 (P6): the stock slider dialog -> the
                    // shared ZEN sheet door (the veil attaches itself; the
                    // preview reverts on dismiss)
                    android.app.Dialog ad = com.bolt.browser.util.Ui.showSheetView(this, lay);
                    ad.setOnDismissListener(d ->
                            com.bolt.browser.util.NightScreen.endPreview());
                }));
        // v1.3.49 → v1.3.50 — IN-APP BRIGHTNESS (field: "allow lowering overall
        // in app brightness throughout the app using a slider under the night
        // screen"; v1.3.50: "the slide is not 50 at middle, so looks
        // ununiform and ugly" + "only activate when night mode is on"):
        // a black veil on EVERY window (the same per-decor system the night
        // screen uses), a plain 0..100 scale with the default 50 resting in
        // the MIDDLE, live preview while the thumb moves — and the veil only
        // exists while the night screen is on (zero cost / zero effect
        // otherwise).
        Row bright = choice(R.drawable.ic_sun, "Brightness",
                prefs.i("appBrightness", 50) + "%", () -> {
                    final LinearLayout lay = new LinearLayout(this);
                    lay.setOrientation(LinearLayout.VERTICAL);
                    final TextView val = new TextView(this);
                    val.setText(prefs.i("appBrightness", 50) + "%");
                    val.setGravity(Gravity.CENTER);
                    lay.addView(val, new LinearLayout.LayoutParams(-1, -2));
                    SeekBar sb = new SeekBar(this);
                    sb.setMax(100);   // v1.3.50: plain 0..100 — 50 sits in the middle
                    sb.setProgress(prefs.i("appBrightness", 50));
                    sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
                        public void onProgressChanged(SeekBar s, int pr, boolean fu) {
                            val.setText(pr + "%");
                            prefs.set("appBrightness", pr);
                            // LIVE PREVIEW: v1.3.50's registry-backed
                            // refreshAll creates/recolors/removes the dim veil
                            // on EVERY live window as the thumb moves (the
                            // v1.3.49 map-only iteration had nothing to
                            // recolor while no veil existed — "no live
                            // feedback"). Night-gated: shows while the night
                            // screen is on, matching the stored effect.
                            com.bolt.browser.util.NightScreen.previewBrightness(pr);
                        }
                        public void onStartTrackingTouch(SeekBar s) {}
                        public void onStopTrackingTouch(SeekBar s) {}
                    });
                    lay.addView(sb, new LinearLayout.LayoutParams(-1, -2));
                    // v1.4.37-beta8 (P6): the stock slider dialog -> the
                    // shared ZEN sheet door (same laws)
                    android.app.Dialog ad = com.bolt.browser.util.Ui.showSheetView(this, lay);
                    ad.setOnDismissListener(d ->
                            com.bolt.browser.util.NightScreen.endBrightnessPreview());
                });
        bright.sub = "Dims the whole app — only while Night screen is on";
        rows.add(bright);
        // v1.3.39 — DATA SAVER (menu-3 #10, default off).
        Row ds = toggle(R.drawable.ic_download, "Data saver",
                com.bolt.browser.util.DataSaver.enabled(this), (b, on) -> {
                    prefs.set("dataSaver", on);
                    if (!on) com.bolt.browser.util.DataSaver.reset(this);
                    refresh();
                });
        ds.sub = "Block images while on a metered connection";
        rows.add(ds);
        if (com.bolt.browser.util.DataSaver.enabled(this)) {
            rows.add(toggle(R.drawable.ic_download, "Also on unmetered (Wi-Fi)",
                    prefs.b("dataSaverForce", false), (b, on) -> prefs.set("dataSaverForce", on)));
            Row st = action(R.drawable.ic_download, "Blocked so far",
                    com.bolt.browser.util.DataSaver.stats(this), () ->
                            Fx.toast(this, "Requests blocked since the toggle went on: "
                                    + com.bolt.browser.util.DataSaver.stats(this)));
            st.sub = "Tap to read the counter again (resets when the saver turns off)";
            rows.add(st);
        }
        Row info = new Row();
        info.icon = R.drawable.ic_info;
        info.title = getString(R.string.data_storage);
        info.sub = "User data: JSON files in Android/data/" + getPackageName() + "/files\n"
                + "Temp data: app cache directory";
        rows.add(info);
    }

    /** v1.3.39: HH:MM picker for the night-screen schedule (no dependency —
     *  two number pickers in a dialog). */
    private void pickTime(final boolean isFrom) {
        int def = isFrom ? prefs.i("nightFromM", 22 * 60) : prefs.i("nightToM", 6 * 60);
        final LinearLayout lay = new LinearLayout(this);
        lay.setOrientation(LinearLayout.VERTICAL);
        final android.widget.NumberPicker h = new android.widget.NumberPicker(this);
        final android.widget.NumberPicker m = new android.widget.NumberPicker(this);
        h.setMinValue(0); h.setMaxValue(23); h.setValue(def / 60);
        m.setMinValue(0); m.setMaxValue(59); m.setValue(def % 60);
        m.setWrapSelectorWheel(true);
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER);
        row.addView(h, new LinearLayout.LayoutParams(-2, -2));
        row.addView(m, new LinearLayout.LayoutParams(-2, -2));
        lay.addView(row, new LinearLayout.LayoutParams(-1, -2));
        // v1.4.37-beta8 (P6): the stock time-picker dialog -> the ZEN form
        // sheet (the pickers row IS the form)
        com.bolt.browser.util.Ui.showFormSheet(this,
                isFrom ? "Night screen turns ON at" : "Night screen turns OFF at",
                java.util.Collections.singletonList(lay), getString(R.string.save), () -> {
                    int min = h.getValue() * 60 + m.getValue();
                    prefs.set(isFrom ? "nightFromM" : "nightToM", min);
                    prefs.set("nightFrom", com.bolt.browser.util.NightScreen.fmt(min));
                    prefs.set("nightTo", com.bolt.browser.util.NightScreen.fmt(
                            prefs.i("nightToM", 6 * 60)));
                    // v1.3.50: a new schedule boundary can flip the night
                    // state THIS MINUTE — apply it live.
                    try { com.bolt.browser.util.NightScreen.recheck(this); }
                    catch (Throwable ignored) {}
                    refresh();
                    return true;
                });
    }

    /** v1.4.37-beta79 — the live autofill-service state, in plain words. */
    private String autofillState() {
        try {
            if (android.os.Build.VERSION.SDK_INT < 26) return "Android 8 or newer needed";
            android.view.autofill.AutofillManager am =
                    getSystemService(android.view.autofill.AutofillManager.class);
            if (am == null) return "Not available on this device";
            return am.hasEnabledAutofillServices()
                    ? "On \u00b7 tap to change the app"
                    : "Off \u00b7 tap to choose an app";
        } catch (Throwable t) {
            return "Tap to open the system setting";
        }
    }

    // helpers
    private Row toggle(int icon, String title, boolean checked,
            android.widget.CompoundButton.OnCheckedChangeListener change) {
        Row r = new Row();
        r.icon = icon;
        r.title = title;
        r.switchRow = true;
        r.checked = checked;
        r.switchChange = change;
        return r;
    }

    private Row choice(int icon, String title, String value, Runnable run) {
        Row r = new Row();
        r.icon = icon;
        r.title = title;
        r.value = value;
        r.click = v -> run.run();
        return r;
    }

    private Row action(int icon, String title, String sub, Runnable run) {
        Row r = new Row();
        r.icon = icon;
        r.title = title;
        r.sub = sub;
        r.click = v -> run.run();
        return r;
    }

    /** v1.4.37-beta22 (P3) — the voice-model sheet: download (with a
     *  live progress line) / delete. Metered connections ask first (the
     *  math-fonts law, one confirmation per app life).
     *  v1.4.37-beta26 (P4) — THE ENGINE CHOOSER joins (the maintainer's
     *  ask: "allow to change/choose audio input type, like the bolt's
     *  built-in one or google or their phone's built in one"): the sheet
     *  opens with the four engine rows (Auto — the offline-first ladder
     *  — Bolt's own moonshine, Google's voice service, the phone's own
     *  engine), then the model section below. */
    private void voiceModelSheet() {
        final android.widget.LinearLayout body =
                com.bolt.browser.util.Ui.sheetBody(this);
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        // v1.4.37-beta110 (P5.1) — the shared house-style heading.
        body.addView(com.bolt.browser.util.Ui.sheetHeading(this, "Voice input"),
                new android.widget.LinearLayout.LayoutParams(-1, -2));
        final android.widget.TextView st = new android.widget.TextView(this);

        // ---- v1.4.37-beta26 (P4) THE ENGINE CHOOSER ROWS ----
        // v1.4.37-beta40 (P7) — the online engines get the FAST-LIVE
        // framing (the brief's leg 2): the latency-sensitive choice is
        // labeled at its own point of use (live partials, speech goes to
        // the service) instead of the neutral engine names; the DEFAULT
        // stays the on-device ladder (auto).
        final String[][] ENGINES = {
                // v1.4.37-beta113 (P2) — the moonshine engine row is RETIRED
                // (the owner: "remove the Moonshines fully and keep TinyASR
                // or System only"); the on-device model behind the automatic
                // ladder is TinyASR now.
                {"auto", "Automatic (recommended)",
                        "The phone's offline engine first, TinyASR behind it"},
                // v1.4.37-beta110 (P4.1/P4.3) — the system speech tier, 0 MB,
                // never default: the first use asks the honest consent question.
                // v1.4.37-beta112 (P7): the label says what it IS (the phone's
                // own service — the owner's built-in-one question answered).
                {"online", "System speech (the phone's service) — 0 MB",
                        "Your device's speech service: live partials, audio may leave the device (asks first)"},
                {"google", "Fast live (online) — Google voice",
                        "Live partials as you speak; speech goes to Google's recognition service"},
                {"phone", "Fast live (online) — phone engine",
                        "The phone's own speech service, online or offline as it ships"},
        };
        String cur = "";
        try { cur = prefs.voiceEngine(); } catch (Throwable ignored) {}
        if (cur == null || cur.isEmpty()) cur = "auto";
        for (final String[] e : ENGINES) {
            android.widget.LinearLayout row = new android.widget.LinearLayout(this);
            row.setOrientation(android.widget.LinearLayout.HORIZONTAL);
            row.setGravity(android.view.Gravity.CENTER_VERTICAL);
            android.widget.RadioButton rb = new android.widget.RadioButton(this);
            rb.setChecked(e[0].equals(cur));
            rb.setPadding(Fx.dp(this, 4), Fx.dp(this, 10), Fx.dp(this, 8), Fx.dp(this, 10));
            android.widget.LinearLayout txt = new android.widget.LinearLayout(this);
            txt.setOrientation(android.widget.LinearLayout.VERTICAL);
            txt.setPadding(0, Fx.dp(this, 4), 0, Fx.dp(this, 4));
            android.widget.TextView l1 = new android.widget.TextView(this);
            l1.setText(e[1]);
            l1.setTextSize(16);
            l1.setTextColor(com.bolt.browser.util.Fx.txt(this));
            l1.setTypeface(com.bolt.browser.util.Ui.medium());
            android.widget.TextView l2 = new android.widget.TextView(this);
            l2.setText(e[2]);
            l2.setTextSize(13);
            l2.setTextColor(com.bolt.browser.util.Fx.dim(this));
            txt.addView(l1); txt.addView(l2);
            android.widget.LinearLayout.LayoutParams tlp =
                    new android.widget.LinearLayout.LayoutParams(0, -2, 1f);
            row.addView(rb, new android.widget.LinearLayout.LayoutParams(-2, -2));
            row.addView(txt, tlp);
            row.setOnClickListener(vv -> {
                if ("online".equals(e[0]) && !prefs.b("voiceSysConsent", false)) {
                    com.bolt.browser.util.VoiceSearch.askOnlineConsent(this, () -> {
                        try { prefs.setVoiceEngine("online"); } catch (Throwable ignored) {}
                        try { if (sheet[0] != null) sheet[0].dismiss(); } catch (Throwable ignored) {}
                        Fx.toast(this, "Voice engine: " + e[1]);
                        refresh();
                    });
                    return;
                }
                try { prefs.setVoiceEngine(e[0]); } catch (Throwable ignored) {}
                if (sheet[0] != null) sheet[0].dismiss();
                Fx.toast(this, "Voice engine: " + e[1]);
                refresh();
            });
            android.widget.LinearLayout.LayoutParams rlp =
                    new android.widget.LinearLayout.LayoutParams(-1, -2);
            rlp.topMargin = Fx.dp(this, 4);
            body.addView(row, rlp);
        }

        // v1.4.37-beta113 (P2) — the model section is TINYASR-ONLY (the
        // moonshine lane is retired; the download/delete ride TinyAsr's own
        // verified, sha256-pinned path — the same one the voice card uses).
        boolean ready = com.bolt.browser.util.TinyAsr.ready(this);
        long mb = com.bolt.browser.util.TinyAsr.diskBytes(this) / 1048576;
        st.setText(ready
                ? "TinyASR is downloaded (" + mb + " MB) — the recommended "
                        + "on-device engine, streaming, no network at all."
                : "TinyASR needs its one-time download (" + com.bolt.browser.util.TinyAsr.totalLabel()
                        + ") — range-resumable, sha256-verified. The System "
                        + "speech tier needs no download at all.");
        st.setTextSize(14);
        st.setTextColor(com.bolt.browser.util.Fx.dim(this));
        st.setPadding(Fx.dp(this, 6), Fx.dp(this, 16), Fx.dp(this, 6), Fx.dp(this, 12));
        body.addView(st, new android.widget.LinearLayout.LayoutParams(-1, -2));
        final android.widget.Button[] act = new android.widget.Button[1];
        if (ready) {
            act[0] = com.bolt.browser.util.Ui.quiet(this, "Delete engine files");
            act[0].setOnClickListener(vv -> {
                new Thread(() -> {
                    long freed = com.bolt.browser.util.TinyAsr.delete(this);
                    runOnUiThread(() -> {
                        try {
                            com.bolt.browser.util.Diag.log(getApplicationContext(),
                                    "voice models delete name=TinyASR freedBytes="
                                            + (freed / 1024) + "kb");
                        } catch (Throwable ignored) {}
                        if (sheet[0] != null) sheet[0].dismiss();
                        Fx.toast(this, "TinyASR files deleted — downloads again on next use");
                        refresh();
                    });
                }, "bolt-voice-delete").start();
            });
        } else {
            act[0] = com.bolt.browser.util.Ui.filled(this,
                    com.bolt.browser.util.TinyAsr.diskBytes(this) > 0
                            ? "Continue download (~" + mb + " MB)"
                            : "Download " + com.bolt.browser.util.TinyAsr.totalLabel());
            act[0].setOnClickListener(vv -> {
                act[0].setEnabled(false);
                st.setText("Downloading… 0 %");
                new Thread(() -> {
                    final boolean ok;
                    try {
                        ok = com.bolt.browser.util.TinyAsr.downloadBlockingInt(this,
                                p -> runOnUiThread(() -> st.setText(
                                        p >= 0 ? "Downloading… " + p + " %" : "Retrying…")));
                    } catch (Throwable t) { runOnUiThread(() -> {
                        Fx.toast(this, "Download failed");
                        if (sheet[0] != null) sheet[0].dismiss();
                        refresh();
                    }); return; }
                    final boolean fok = ok;
                    runOnUiThread(() -> {
                        Fx.toast(this, fok ? "TinyASR ready"
                                : "Download failed — tap again to retry");
                        if (sheet[0] != null) sheet[0].dismiss();
                        refresh();
                    });
                }, "voicemodel-dl").start();
            });
        }
        android.widget.LinearLayout.LayoutParams alp =
                new android.widget.LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        alp.topMargin = Fx.dp(this, 10);
        body.addView(act[0], alp);
        sheet[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }
}
