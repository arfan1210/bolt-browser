package com.bolt.browser.ui;

import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.view.View;
import android.widget.TextView;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;

import com.bolt.browser.R;
import com.bolt.browser.core.TabManager;
import com.bolt.browser.media.MediaControlService;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;
import com.bolt.browser.util.Ui;

import java.util.ArrayList;
import java.util.List;

/** Opera-like settings landing: profile, library, appearance, adblock, backup, exit + gear.
 *  v1.3.34: card icons get the accent-container treatment, the adblock
 *  switch is the modern one.
 *  v1.3.36: the bottom quick-settings pill bar is REMOVED (the root of the
 *  reported settings duplication) and the duplicate gear card follows the
 *  top-right gear as the single deep-settings entry. New: SETTINGS SEARCH —
 *  a field that filters a hand-rolled index of every setting row in the
 *  app and deep-links to the right screen (the Google Settings pattern). */
public class SettingsHomeActivity extends AppCompatActivity {

    private Prefs prefs;
    /** v1.3.40 — handles for the list-tier switches (the settings-search
     *  deep-links toggle them). */
    private Ui.ModernSwitch fsSwitch, adSwitch;
    private LinearLayout results;
    private android.view.ViewGroup contentCards;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        Fx.theme(this);
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_settings_home);
        prefs = Prefs.get(this);

        TextView prof = findViewById(R.id.tv_sh_profile);
        prof.setText(prefs.profileName().isEmpty() ? "Not set" : prefs.profileName());

        int dim = Fx.dim(this);
        ImageButton gear = findViewById(R.id.btn_sh_gear);
        ImageButton exit = findViewById(R.id.btn_sh_exit);
        gear.setColorFilter(dim);
        exit.setColorFilter(0xFFEF4444);

        // v1.3.34 — accent icon containers on every card (the Google
        // Settings / LibreTube signature look)
        int[] iconIds = {R.id.iv_sh_person, R.id.iv_sh_backup};
        for (int id : iconIds) {
            ImageView iv = findViewById(id);
            if (iv != null) Ui.iconify(iv, true);
        }
        // light skins: cards get a whisper of elevation
        if (Ui.wantShadows(this)) {
            int[] cardIds = {R.id.card_profile, R.id.card_backup};
            for (int id : cardIds) {
                android.view.View v = findViewById(id);
                if (v != null) v.setElevation(Fx.dp(this, 1));
            }
        }

        gear.setOnClickListener(v -> startActivity(new Intent(this, DeepSettingsActivity.class)));
        exit.setOnClickListener(v -> confirmExit());

        // v1.3.40 — THE HYBRID SURFACE (field task 11) + WORKSPACES (task
        // 15). Card tier: a horizontally scrolling destination strip. List
        // tier: fullscreen/adblock as switch rows + the backup row. The
        // identity card opens Workspaces — the Profiles + Sessions merge.
        findViewById(R.id.card_profile).setOnClickListener(v ->
                startActivity(new Intent(this,
                        com.bolt.browser.ui.WorkspacesActivity.class)));
        // v1.4.37-beta7 (P3) — the surface rows went TITLE-ONLY; every
        // full explanation rides the hold-to-explain ANCHORED popup
        com.bolt.browser.util.BoltHintPopup.attach(findViewById(R.id.card_profile),
                getString(R.string.workspaces),
                "Named spaces with their own tab sets — switch and the open tabs ride "
                        + "along. The old Sessions and the backup login name live here now.");
        refreshWorkspaceState();

        android.view.ViewGroup stripHost = findViewById(R.id.ll_sh_strip);
        List<com.bolt.browser.util.MenuCards.Card> cards = new ArrayList<>();
        // v1.3.75 — BOLT AI reaches Settings too (the user's ask: "accessible
        // anywhere inside the browser, like in settings, tabs, websites").
        // No page context here — the panel chats; its page chips explain
        // themselves; the key link copies to the clipboard.
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_fire,
                "Bolt AI", "The browser-wide AI assistant — chat, summarize pages, translate what you see.",
                () -> {
                    try {
                        com.bolt.browser.util.BoltAi.open(this, null, null);
                    } catch (Throwable t) {
                        Fx.toast(this, "Could not open Bolt AI");
                    }
                }));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_bookmark,
                getString(R.string.bookmarks), "Saved pages with folders — tap a bookmark to open it.",
                () -> Ui.launchSatellite(this, BookmarksActivity.class)));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_history,
                getString(R.string.history), "Recently visited pages; clear them from Privacy → Clear browsing data.",
                () -> Ui.launchSatellite(this, HistoryActivity.class)));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_download,
                getString(R.string.downloads), "Bolt's own download engine: queue, pause/resume/retry.",
                () -> Ui.launchSatellite(this, DownloadsActivity.class)));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_offline,
                getString(R.string.offline_pages), "Pages saved as files that open without network.",
                () -> Ui.launchSatellite(this, OfflinePagesActivity.class)));
        stripHost.addView(com.bolt.browser.util.MenuCards.cardStrip(this, cards));

        // the LIST TIER: the two toggles as compact rows (was two big cards)
        android.view.ViewGroup rowsHost = findViewById(R.id.ll_sh_rows);
        fsSwitch = toggleRow(rowsHost, R.drawable.ic_expand, getString(R.string.fullscreen_mode),
                com.bolt.browser.util.Fullscreen.on(this),
                "Fullscreen browsing: every Bolt bar and the Android status bar stay hidden "
                        + "for true edge-to-edge pages (notch included when the deep-settings "
                        + "toggle allows it). A moveable floating button brings the bars back; "
                        + "scrolling works as usual.",
                on -> {
                    prefs.set(com.bolt.browser.util.Fullscreen.PREF, on);
                    Fx.skinGen++;           // the browser re-applies on next resume
                });
        adSwitch = toggleRow(rowsHost, R.drawable.ic_filter, getString(R.string.adblock),
                prefs.adblockEnabled(),
                "Master switch for the ad and tracker blocker.",
                on -> prefs.setAdblock(on));

        // v1.4.2 — THE ABOUT ROW MOVED TO DEEP SETTINGS (the field report:
        // "move the about bolt to deep settings"). The surface keeps only
        // what changes daily; About is reference material. The row now
        // lives at the bottom of the DeepSettings category list (with the
        // live version chip), and BOTH settings searches still find it.

        findViewById(R.id.card_backup).setOnClickListener(v ->
                startActivity(new Intent(this, BackupActivity.class)));
        // v1.4.37-beta7 (P3) — the backup card's inline description retired
        // (the title-only law); the full text rides the hint popup
        com.bolt.browser.util.BoltHintPopup.attach(findViewById(R.id.card_backup),
                getString(R.string.backup_export),
                "Export/import everything as a zip — pick exactly what rides along.");
        try {
            // the XML sub (backup_desc) hides — the title carries the row
            android.view.ViewGroup cg = (android.view.ViewGroup) findViewById(R.id.card_backup);
            for (int i = cg.getChildCount() - 1; i >= 0; i--) {
                android.view.View ch = cg.getChildAt(i);
                if (ch instanceof android.view.ViewGroup
                        && ((android.view.ViewGroup) ch).getChildCount() >= 2
                        && ((android.view.ViewGroup) ch).getChildAt(1) instanceof TextView) {
                    ((android.view.ViewGroup) ch).getChildAt(1).setVisibility(android.view.View.GONE);
                }
            }
        } catch (Throwable ignored) {}

        // v1.4.37-beta3 (P10) — THE SETTINGS HUB (the maintainer's findability
        // round): stable grouped sections on ONE screen, the three named
        // hunting paths inline (Tabs & gestures / Site settings /
        // Userscripts), every pref row reachable from exactly one hub
        // section, zero pref-key changes (the census gate pins it).
        buildHub();

        setupSearch();
    }

    // ------------------------------------------------------------ v1.4.37-beta3 (P10) the hub

    // v1.4.37-beta4 (P6) — THE HUB CARD GRID: the hub renders COMPACT
    // CARDS in a 2-column grid (the maintainer's QoL ask: "settings must
    // be CARD-type, not long lists — few rows fit per screen"). Every
    // card: icon + title + one-line state; long-press = the themed
    // description dialog (what it does, default, scope — the
    // MenuCards.explain machinery); a toggle card carries its switch on
    // the card. Sections keep their headers (full-width); the three
    // named fixtures + the search + the pref keys are unchanged (the
    // census gate pins key equality).

    /** v1.4.37-beta6 (WIP 7 P4) — THE ZEN HUB ROW (the Opera-style tile
     *  retired): one full-width HORIZONTAL row — icon + the FULL clear
     *  title + the one-line state, the toggle's switch at the end (never
     *  beside the icon, never underlapping the title).
     *  v1.4.37-beta7 (P3) — THE TITLE-ONLY LAW (Gemini's declutter round):
     *  the SURFACE rows show ONLY the short name + icon + a real on/off
     *  state indicator ("On"/"Off"/live value) — every inline
     *  description/subtitle RETIRED from the surface (zero description
     *  lines = zero text-overlap surface); the full description lives in
     *  the hold-to-explain ANCHORED popup ([BoltHintPopup]) and in the
     *  DEEP settings screens (which keep their inline descriptions — the
     *  law covers the surface only). The pref keys, the sections and the
     *  fixtures are unchanged (the census gate pins key equality). */
    private TextView hubCard(android.view.ViewGroup host, int icon, String title,
            String state, String desc, Ui.ModernSwitch sw, Runnable open) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.HORIZONTAL);
        card.setGravity(android.view.Gravity.CENTER_VERTICAL);
        card.setBackground(Fx.cardBg(this, 0));
        card.setPadding(Fx.dp(this, 16), Fx.dp(this, 14),
                Fx.dp(this, 12), Fx.dp(this, 14));
        card.setMinimumHeight(Fx.dp(this, 52));   // v1.4.37-beta7 (P1): the touch-target + fontScale law

        ImageView iv = new ImageView(this);
        iv.setImageResource(icon);
        Ui.iconify(iv, true);
        card.addView(iv, new android.widget.LinearLayout.LayoutParams(
                Fx.dp(this, 24), Fx.dp(this, 24)));

        final TextView t = new TextView(this);
        // v1.4.37-beta6 (WIP 7 P4) — THE FULL-TITLE LAW: TileTitles'
        // abbreviations retired; the row is wide, single-line ellipsize
        // owns the tail (a stepped-down size would hide words).
        // v1.4.37-beta7 (P1) — includeFontPadding=false (the fontScale
        // band was the vertical-collision half).
        t.setText(title);
        t.setTextSize(15);
        t.setTypeface(Ui.medium());
        t.setTextColor(Fx.txt(this));
        t.setSingleLine(true);
        t.setEllipsize(android.text.TextUtils.TruncateAt.END);
        t.setIncludeFontPadding(false);
        android.widget.LinearLayout.LayoutParams tlp =
                new android.widget.LinearLayout.LayoutParams(
                        0, android.widget.LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        tlp.leftMargin = Fx.dp(this, 12);
        card.addView(t, tlp);

        // the one-line state rides beside the switch (a quiet dim chip) —
        // ONLY a real state indicator (On/Off/live value); the title-only
        // law hides the chip entirely when there is no real state
        // (v1.4.37-beta7 (P1): the chip is CAPPED at 118dp with
        // END-ellipsize — a long state at fontScale 1.3 used to push the
        // switch off the card's right edge).
        TextView s = new TextView(this);
        s.setText(state);
        s.setTextSize(12);
        s.setTextColor(Fx.dim(this));
        s.setSingleLine(true);
        s.setEllipsize(android.text.TextUtils.TruncateAt.END);
        s.setIncludeFontPadding(false);
        android.widget.LinearLayout.LayoutParams slp =
                new android.widget.LinearLayout.LayoutParams(
                        android.widget.LinearLayout.LayoutParams.WRAP_CONTENT,
                        android.widget.LinearLayout.LayoutParams.WRAP_CONTENT);
        slp.rightMargin = Fx.dp(this, 8);
        s.setMaxWidth(Fx.dp(this, 118));
        if (state != null && !state.isEmpty()) card.addView(s, slp);
        else s.setVisibility(android.view.View.GONE);
        if (sw != null) {
            card.addView(sw, new android.widget.LinearLayout.LayoutParams(-2, -2));
            // v1.3.34: the whole row IS the switch's target (the touch law)
            card.setOnClickListener(v -> sw.toggle(true));
        } else {
            card.setOnClickListener(v -> {
                try { Ui.tap(v); } catch (Throwable ignored) {}
                open.run();
            });
        }
        // THE HOLD LAW v2 (v1.4.37-beta7 P3): every row carries its
        // description in the ANCHORED hold-to-explain popup (the surface
        // is title-only — the gate still pins "no card without one")
        com.bolt.browser.util.BoltHintPopup.attach(card, title, desc);
        card.setElevation(0f);   // the 0dp law — hairlines only
        hubCardGrid(host, card);
        return s;
    }

    /** place one hub row — v1.4.37-beta6 (WIP 7 P4): ONE COLUMN (the
     *  2-column pairing retired; the grouped inset rows stack full-width
     *  with the 8dp item gap — the spatial law). */
    private void hubCardGrid(android.view.ViewGroup host, View card) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = Fx.dp(this, 8);
        host.addView(card, lp);
    }

    /** one hub card: icon + title (+ real state), a chevron door.
     *  v1.4.37-beta7 (P3): TITLE-ONLY — the old inline sub rides the
     *     hold-to-explain popup instead. */
    private TextView hubRow(android.view.ViewGroup host, int icon, String title,
            String sub, Runnable open) {
        return hubCard(host, icon, title, "", sub, null, open);
    }

    /** one hub toggle CARD (a pref row living IN the hub — the same keys
     *  the old screens wrote; the census gate pins key equality; the
     *  switch lives ON the card). */
    private void hubToggle(android.view.ViewGroup host, int icon, String title,
            String sub, String key, boolean def, boolean postSkinGen) {
        boolean on = prefs.b(key, def);
        Ui.ModernSwitch sw = Ui.modernSwitch(this, on, o -> {
            prefs.set(key, o);
            if (postSkinGen) Fx.skinGen++;   // the browser re-layouts its chrome
        });
        hubCard(host, icon, title, on ? "On" : "Off", sub, sw, () -> sw.toggle(true));
    }

    /** one section header (v1.4.37-beta6 WIP 7 P4: the 20dp section-gap
     *  law rides the header — the grouped inset cards below it). */
    private TextView hubHeader(android.view.ViewGroup host, String title) {
        TextView h = new TextView(this);
        h.setText(title);
        h.setTextSize(15);
        h.setTypeface(Ui.medium());
        h.setTextColor(Fx.accentText(this));
        h.setPadding(Fx.dp(this, 4), Fx.dp(this, 14), Fx.dp(this, 4), Fx.dp(this, 2));
        host.addView(h, new LinearLayout.LayoutParams(-1, -2));
        return h;
    }

    /** (the full-width hub row of beta3 retired — the CARD GRID above is
     *  the one renderer now.) */

    /**
     * v1.4.37-beta3 (P10) — THE NINE GROUPED SECTIONS. The maintainer's
     * THREE named hunting paths are INLINE (the rows are visible at one
     * glance; the toggles are the second tap at most):
     *  1. Tabs & gestures — ALL FIVE gesture toggles together (the rows
     *     moved here from the THEME screen's Interaction section; the pref
     *     keys are untouched; each carries a one-line description).
     *  2. Site settings — the live site pinned at top, the "Desktop site
     *     for this page" row opening the SAME per-site sheet the page menu
     *     uses (one owner, two doors — BrowserActivity.siteSettingsOpener),
     *     plus the per-site managers.
     *  3. Userscripts — its own top-level section (no longer a satellite
     *     of a satellite).
     * The remaining sections door to the screens that own them.
     */
    private void buildHub() {
        android.view.ViewGroup host = findViewById(R.id.ll_sh_rows);
        if (host == null) return;

        hubHeader(host, getString(R.string.cat_appearance));
        hubRow(host, R.drawable.ic_droplet, getString(R.string.appearance),
                "Themes, mode, accent, start page, app icon",
                () -> startActivity(new Intent(this, AppearanceActivity.class)));

        hubHeader(host, "Tabs & gestures");
        hubToggle(host, R.drawable.ic_back, getString(R.string.toolbar_swipe),
                getString(R.string.toolbar_swipe_desc), "toolbarSwipe", true, false);
        hubToggle(host, R.drawable.ic_back, getString(R.string.edge_swipe),
                getString(R.string.edge_swipe_desc), "edgeNav", true, false);
        hubToggle(host, R.drawable.ic_reload, getString(R.string.pull_to_refresh),
                getString(R.string.pull_to_refresh_desc), "pullToRefresh", true, false);
        // v1.4.37-beta4 (P2) — THE PULL-DISTANCE SENSITIVITY ROW (the
        // global pull length; the per-site opt-out rides the per-site
        // sheet's own "Pull to refresh" row)
        final String[] pullDists = {"Near (" + 60 + " dp)", "Normal (" + 76 + " dp)",
                "Far (" + 100 + " dp)"};
        final int[] pullVals = {60, 76, 100};
        int pdCur = prefs.i("ptrPullDp", 76);
        int pdIdx = 1;
        for (int i = 0; i < pullVals.length; i++) if (pullVals[i] == pdCur) pdIdx = i;
        final int pdIdxF = pdIdx;
        final TextView[] pdSubH = new TextView[1];
        // v1.4.37-beta7 (P3): a REAL live state (the distance word) rides
        // the chip; the full explanation rides the hold popup
        TextView pdSub = hubCard(host, R.drawable.ic_arrow_down, "Pull distance",
                pullDists[pdIdxF],
                "How far the pull must travel before it refreshes — Near (60 dp), "
                        + "Normal (76 dp) or Far (100 dp).",
                null, () -> Ui.choiceSheet(this, "Pull distance", pullDists, pdIdxF, w -> {
                    prefs.set("ptrPullDp", pullVals[w]);
                    try { pdSubH[0].setText(pullDists[w]); } catch (Throwable ignored) {}
                }));
        pdSubH[0] = pdSub;
        hubToggle(host, R.drawable.ic_arrow_down, getString(R.string.hide_bars_scroll),
                getString(R.string.hide_bars_scroll_desc), "hideBarsScroll", true, false);
        hubToggle(host, R.drawable.ic_arrow_down, getString(R.string.url_bar_bottom),
                getString(R.string.url_bar_bottom_desc), "urlBarBottom", false, true);

        hubHeader(host, "Site settings");
        String live = BrowserActivity.liveSiteHost;
        boolean liveOk = live != null && !live.isEmpty();
        hubRow(host, R.drawable.ic_desktop, liveOk
                        ? getString(R.string.site_settings) + " · " + live
                        : getString(R.string.site_settings),
                liveOk ? "The page menu's per-site sheet — every override for the site you are on"
                        : "Open a page first — the per-site sheet needs a live site",
                () -> {
                    Runnable door = BrowserActivity.siteSettingsOpener;
                    if (door != null) door.run();
                    else Fx.toast(this, "Open a website first");
                });
        hubRow(host, R.drawable.ic_desktop, "Desktop site for this page",
                "Opens the same per-site sheet — its \"Always desktop\" toggle is the switch",
                () -> {
                    Runnable door = BrowserActivity.siteSettingsOpener;
                    if (door != null) door.run();
                    else Fx.toast(this, "Open a website first");
                });
        hubRow(host, R.drawable.ic_moon, "Per-site dark overrides",
                "Every site you forced dark, editable in one list",
                () -> startActivity(new Intent(this, SiteDarkActivity.class)));

        hubHeader(host, getString(R.string.cat_privacy));
        hubRow(host, R.drawable.ic_lock, getString(R.string.cat_privacy),
                "Adblock, trackers, cookies, clear data, app lock",
                () -> deepLink("privacy"));

        hubHeader(host, "Downloads & media");
        hubRow(host, R.drawable.ic_volume, getString(R.string.cat_media),
                "Background play, booster, PiP, background survival",
                () -> deepLink("media"));

        hubHeader(host, "Userscripts");
        hubToggle(host, R.drawable.ic_script, getString(R.string.scripts_enabled),
                "The master switch — off stops every script everywhere",
                "userscripts", true, false);
        hubRow(host, R.drawable.ic_code, getString(R.string.userscripts),
                "The manager: install from URL, per-script toggles, update checks",
                () -> startActivity(new Intent(this,
                        com.bolt.browser.scripts.UserscriptsActivity.class)));

        hubHeader(host, "Network & data");
        hubRow(host, R.drawable.ic_search, getString(R.string.cat_general),
                "Engines, homepage, suggestions, sessions",
                () -> deepLink("general"));

        hubHeader(host, getString(R.string.cat_advanced));
        hubRow(host, R.drawable.ic_tune, getString(R.string.cat_advanced),
                "User agent, passkeys, diagnostics, display",
                () -> startActivity(new Intent(this, DeepSettingsActivity.class)));

        hubHeader(host, getString(R.string.about_bolt));
        hubRow(host, R.drawable.ic_info, getString(R.string.about_bolt),
                "Version, updates, the project's documents",
                () -> startActivity(new Intent(this, AboutActivity.class)));
    }

    /** v1.3.40 — one LIST-TIER row: iconified icon + title + modern switch
     *  (the BackupActivity row pattern, now on the surface). */
    private Ui.ModernSwitch toggleRow(android.view.ViewGroup host, int icon, String title,
            boolean on, String hint, Ui.OnToggle cb) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(android.view.Gravity.CENTER_VERTICAL);
        row.setBackground(Fx.cardBg(this, 0));
        row.setPadding(Fx.dp(this, 14), Fx.dp(this, 12), Fx.dp(this, 14), Fx.dp(this, 12));
        ImageView iv = new ImageView(this);
        iv.setImageResource(icon);
        Ui.iconify(iv, true);
        row.addView(iv, new LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40)));
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextSize(16);
        t.setTypeface(Ui.medium());
        t.setTextColor(Fx.txt(this));
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(0, -2, 1f);
        tlp.setMargins(Fx.dp(this, 14), 0, 0, 0);
        row.addView(t, tlp);
        Ui.ModernSwitch sw = Ui.modernSwitch(this, on, cb);
        row.addView(sw, new LinearLayout.LayoutParams(-2, -2));
        row.setOnClickListener(v -> sw.toggle(true));
        // v1.4.37-beta7 (P3): the hold law rides the ANCHORED popup (the
        // surface rows are title-only; the toast stays the deep-settings
        // explainer)
        com.bolt.browser.util.BoltHintPopup.attach(row, title, hint);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = Fx.dp(this, 6);
        host.addView(row, lp);
        return sw;
    }

    /** the Workspaces card subtitle: live space + its live tab count. */
    private void refreshWorkspaceState() {
        try {
            TextView sub = findViewById(R.id.tv_sh_ws_sub);
            if (sub == null) return;
            String act = com.bolt.browser.util.Workspaces.active(this);
            int n = com.bolt.browser.util.Workspaces.liveTabs(this).size();
            sub.setText(act + " · " + n + " tabs");
        } catch (Throwable ignored) { }
    }

    @Override
    protected void onResume() {
        super.onResume();
        // returning from Workspaces (switch/edit) refreshes both surfaces
        refreshWorkspaceState();
        TextView prof = findViewById(R.id.tv_sh_profile);
        if (prof != null) {
            String n = prefs.profileName();
            prof.setText(n.isEmpty() ? "Not set" : n);
        }
    }

    // ------------------------------------------------------------ v1.3.36 settings search

    /** one searchable settings entry: icon, title, category caption, and the
     *  screen that owns it. v1.4.37-beta3 (P10): syn carries the SEARCH
     *  SYNONYMS — the words the maintainer hunts with that never matched
     *  substring on title+category ('pc' for desktop, 'tampermonkey' for
     *  userscripts, 'gesture' for the toggles). */
    private static class Entry {
        final int icon;
        final String title;
        final String cat;
        final Runnable open;
        final String syn;
        Entry(int icon, String title, String cat, Runnable open) {
            this(icon, title, cat, open, "");
        }
        Entry(int icon, String title, String cat, Runnable open, String syn) {
            this.icon = icon; this.title = title; this.cat = cat;
            this.open = open; this.syn = syn == null ? "" : syn;
        }
    }

    private List<Entry> index;

    /** the full settings index — every row the app exposes, each pointing at
     *  the screen that owns it. Rows render from here for search results. */
    private List<Entry> buildIndex() {
        List<Entry> out = new ArrayList<>();
        // surface screens
        // v1.3.39: Appearance now lives in the DEEP tree — the entry
        // deep-links through the deep settings' new Appearance category.
        out.add(new Entry(R.drawable.ic_droplet, getString(R.string.appearance),
                getString(R.string.cat_appearance), () -> startActivity(new Intent(this,
                        DeepSettingsActivity.class))));
        // v1.4.0 — About + update checker, searchable like everything else
        out.add(new Entry(R.drawable.ic_info, getString(R.string.about_bolt),
                getString(R.string.settings), () -> startActivity(new Intent(this,
                        AboutActivity.class))));
        out.add(new Entry(R.drawable.ic_bookmark, getString(R.string.bookmarks),
                getString(R.string.settings), () -> Ui.launchSatellite(this, BookmarksActivity.class)));
        out.add(new Entry(R.drawable.ic_history, getString(R.string.history),
                getString(R.string.settings), () -> Ui.launchSatellite(this, HistoryActivity.class)));
        out.add(new Entry(R.drawable.ic_download, getString(R.string.downloads),
                getString(R.string.settings), () -> Ui.launchSatellite(this, DownloadsActivity.class)));
        out.add(new Entry(R.drawable.ic_offline, getString(R.string.offline_pages),
                getString(R.string.settings), () -> Ui.launchSatellite(this, OfflinePagesActivity.class)));
        out.add(new Entry(R.drawable.ic_backup, getString(R.string.backup_export),
                getString(R.string.settings), () -> startActivity(new Intent(this, BackupActivity.class))));
        out.add(new Entry(R.drawable.ic_person, getString(R.string.profile),
                getString(R.string.settings), () -> findViewById(R.id.card_profile).performClick()));
        out.add(new Entry(R.drawable.ic_filter, getString(R.string.adblock),
                getString(R.string.settings), () -> {
                    if (adSwitch != null) adSwitch.toggle(true);
                }));
        out.add(new Entry(R.drawable.ic_lock, getString(R.string.authenticator),
                getString(R.string.settings), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.AuthenticatorActivity.class))));
        // v1.3.38 new-feature entries
        out.add(new Entry(R.drawable.ic_bookmark, "Watch later",
                getString(R.string.settings), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.WatchLaterActivity.class))));
        out.add(new Entry(R.drawable.ic_lock, "Saved passwords",
                getString(R.string.settings), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.PasswordVaultActivity.class))));
        out.add(new Entry(R.drawable.ic_edit, getString(R.string.long_press_actions),
                getString(R.string.interaction), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.QuickActionsActivity.class))));
        out.add(new Entry(R.drawable.ic_droplet, "Adjust wallpaper",
                getString(R.string.cat_appearance), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.WallpaperAdjustActivity.class))));
        // v1.3.39 new-feature entries
        out.add(new Entry(R.drawable.ic_expand, getString(R.string.fullscreen_mode),
                getString(R.string.settings), () -> {
                    if (fsSwitch != null) fsSwitch.toggle(true);
                }));
        out.add(new Entry(R.drawable.ic_trash, "Recently closed tabs",
                getString(R.string.cat_tabs), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.TabTrashActivity.class))));
        out.add(new Entry(R.drawable.ic_reader, "Reader view",
                "Page menu", () -> Fx.toast(this, "Open any article → ⋮ → Reader view")));
        out.add(new Entry(R.drawable.ic_outline, "Page outline",
                "Page menu", () -> Fx.toast(this, "Open a long page → ⋮ → Page outline")));
        out.add(new Entry(R.drawable.ic_print, "Full-page screenshot",
                "Page menu", () -> Fx.toast(this, "Open a page → ⋮ → Shot")));
        out.add(new Entry(R.drawable.ic_calc, "Instant answers",
                "Address bar", () -> Fx.toast(this, "Type math or units in the address bar: 12*34, 100kg in lbs")));
        out.add(new Entry(R.drawable.ic_search, "Custom search engines",
                getString(R.string.cat_general), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.EnginesActivity.class))));
        out.add(new Entry(R.drawable.ic_moon, "Night screen",
                getString(R.string.cat_advanced), () -> deepLink("advanced")));
        out.add(new Entry(R.drawable.ic_sun, "Brightness",
                getString(R.string.cat_advanced), () -> deepLink("advanced")));
        out.add(new Entry(R.drawable.ic_download, "Data saver",
                getString(R.string.cat_advanced), () -> deepLink("advanced")));
        // v1.3.40 — tracker cleaner + per-site zoom (round-4 #4/#5) indexed
        out.add(new Entry(R.drawable.ic_filter, "Clean tracking parameters",
                getString(R.string.cat_privacy), () -> deepLink("privacy")));
        out.add(new Entry(R.drawable.ic_tune, "Site zoom",
                "Page menu", () -> Fx.toast(this, "Open a site → ⋮ → Site zoom")));
        out.add(new Entry(R.drawable.ic_person, "Address & card profiles",
                getString(R.string.cat_privacy), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.WorkspacesActivity.class))));
        out.add(new Entry(R.drawable.ic_history, "Sessions",
                getString(R.string.cat_general), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.WorkspacesActivity.class))));
        // v1.3.40 — Workspaces (Profiles+Sessions merged) indexed here too
        out.add(new Entry(R.drawable.ic_person, "Workspaces",
                getString(R.string.cat_general), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.WorkspacesActivity.class))));
        // v1.3.40 — backup indexed here too (was reachable only via the
        // surface card before)
        out.add(new Entry(R.drawable.ic_backup, getString(R.string.backup_export),
                getString(R.string.cat_general), () -> startActivity(new Intent(this,
                        com.bolt.browser.ui.BackupActivity.class))));

        // appearance rows (the dedicated screen owns them)
        Runnable appearance = () -> startActivity(new Intent(this, AppearanceActivity.class));
        out.add(new Entry(R.drawable.ic_globe, "Suggested sites",
                getString(R.string.cat_appearance), appearance));
        out.add(new Entry(R.drawable.ic_mic, "Voice search",
                getString(R.string.interaction), appearance));
        for (String skin : new String[]{"Classic", "Aura", "Mono", "Origins", "Pulse"}) {
            out.add(new Entry(R.drawable.ic_droplet, skin + " theme", getString(R.string.cat_appearance), appearance));
        }
        out.add(new Entry(R.drawable.ic_moon, getString(R.string.mode), getString(R.string.cat_appearance), appearance));
        // v1.3.40 — per-site dark exceptions manager (round-4 #12)
        out.add(new Entry(R.drawable.ic_moon, "Per-site dark overrides",
                getString(R.string.cat_appearance), () ->
                        startActivity(new Intent(this, SiteDarkActivity.class))));
        // v1.3.40 — weekly auto-backup (round-4 #14) deep-links to the screen
        out.add(new Entry(R.drawable.ic_backup, "Weekly auto-backup",
                getString(R.string.backup_export), () ->
                        startActivity(new Intent(this, BackupActivity.class))));
        out.add(new Entry(R.drawable.ic_droplet, getString(R.string.accent_color), getString(R.string.cat_appearance), appearance));
        out.add(new Entry(R.drawable.ic_moon, getString(R.string.dark_web_pages), getString(R.string.cat_appearance), appearance));
        out.add(new Entry(R.drawable.ic_edit, getString(R.string.font_size), getString(R.string.cat_appearance), appearance));
        out.add(new Entry(R.drawable.ic_reload, getString(R.string.pull_to_refresh), getString(R.string.interaction),
                this::showHubSections,
                "gesture pull refresh ptr down reload"));
        out.add(new Entry(R.drawable.ic_arrow_down, getString(R.string.url_bar_bottom), getString(R.string.interaction),
                this::showHubSections,
                "dock flip bottom address bar gesture"));
        out.add(new Entry(R.drawable.ic_back, getString(R.string.edge_swipe), getString(R.string.interaction),
                this::showHubSections,
                "gesture edge back forward swipe peek"));
        out.add(new Entry(R.drawable.ic_arrow_down, getString(R.string.hide_bars_scroll),
                getString(R.string.interaction), this::showHubSections,
                "gesture hide bars scroll toolbars"));
        // v1.4.37-beta3 (P10) — the toolbar-swipe row was MISSING from the
        // index entirely (the first fixture's toggle was unsearchable)
        out.add(new Entry(R.drawable.ic_back, getString(R.string.toolbar_swipe),
                getString(R.string.interaction), this::showHubSections,
                "gesture swipe toolbar tabs switch slide"));
        // v1.4.37-beta3 (P10) — FIXTURE 2: desktop mode's synonyms are the
        // maintainer's named search words (the per-site sheet rides the
        // Site settings section; the manager row is one tap away)
        out.add(new Entry(R.drawable.ic_desktop, "Desktop site",
                "Site settings", this::showHubSections,
                "desktop pc computer desktop site ua request"));
        out.add(new Entry(R.drawable.ic_check, getString(R.string.haptics), getString(R.string.interaction), appearance));

        // deep categories
        Runnable g = () -> deepLink("general");
        out.add(new Entry(R.drawable.ic_search, getString(R.string.search_engine), getString(R.string.cat_general), g));
        out.add(new Entry(R.drawable.ic_home, getString(R.string.homepage), getString(R.string.cat_general), g));
        out.add(new Entry(R.drawable.ic_tabcount, getString(R.string.restore_tabs), getString(R.string.cat_general), g));
        out.add(new Entry(R.drawable.ic_close, getString(R.string.confirm_tab_close), getString(R.string.cat_general), g));
        out.add(new Entry(R.drawable.ic_plus, getString(R.string.new_tab_background), getString(R.string.cat_general), g));

        Runnable t = () -> deepLink("tabs");
        out.add(new Entry(R.drawable.ic_folder, getString(R.string.groups_position), getString(R.string.cat_tabs), t));
        out.add(new Entry(R.drawable.ic_tabcount, getString(R.string.tab_view), getString(R.string.cat_tabs), t));
        out.add(new Entry(R.drawable.ic_moon, "Sleep background tabs", getString(R.string.cat_tabs), t));

        Runnable p = () -> deepLink("privacy");
        out.add(new Entry(R.drawable.ic_filter, getString(R.string.adblock_master), getString(R.string.cat_privacy), p));
        out.add(new Entry(R.drawable.ic_script, getString(R.string.filter_lists), getString(R.string.cat_privacy),
                () -> startActivity(new Intent(this, FilterListsActivity.class))));
        out.add(new Entry(R.drawable.ic_close, getString(R.string.popup_blocker), getString(R.string.cat_privacy), p));
        out.add(new Entry(R.drawable.ic_shieldoff, getString(R.string.block_adult), getString(R.string.cat_privacy), p));
        out.add(new Entry(R.drawable.ic_info, getString(R.string.do_not_track), getString(R.string.cat_privacy), p));
        out.add(new Entry(R.drawable.ic_delete, getString(R.string.clear_browsing_data), getString(R.string.cat_privacy), p));
        out.add(new Entry(R.drawable.ic_power, getString(R.string.clear_on_exit), getString(R.string.cat_privacy), p));
        out.add(new Entry(R.drawable.ic_lock, "App lock", getString(R.string.cat_privacy), p));

        Runnable m = () -> deepLink("media");
        out.add(new Entry(R.drawable.ic_volume, getString(R.string.background_play), getString(R.string.cat_media), m));
        out.add(new Entry(R.drawable.ic_volume, getString(R.string.media_booster), getString(R.string.cat_media), m));
        out.add(new Entry(R.drawable.ic_speak, getString(R.string.vocal_boost), getString(R.string.cat_media), m));
        out.add(new Entry(R.drawable.ic_power, getString(R.string.background_survival), getString(R.string.cat_media), m));
        out.add(new Entry(R.drawable.ic_volume, getString(R.string.max_volume), getString(R.string.cat_media), m));
        out.add(new Entry(R.drawable.ic_arrow_up, "Auto picture-in-picture", getString(R.string.cat_media), m));

        // v1.4.37-beta3 (P10) — FIXTURE 3: Userscripts is its own top-level
        // hub section (the synonyms are the maintainer's named words — the
        // the buried scripts satellite deep-link is gone from this index)
        out.add(new Entry(R.drawable.ic_script, getString(R.string.scripts_enabled), "Userscripts",
                this::showHubSections,
                "scripts userscript enable toggle"));
        out.add(new Entry(R.drawable.ic_code, getString(R.string.userscripts), "Userscripts",
                () -> startActivity(new Intent(this, com.bolt.browser.scripts.UserscriptsActivity.class)),
                "scripts userscript tampermonkey greasyfork gm install update"));

        Runnable a = () -> deepLink("advanced");
        out.add(new Entry(R.drawable.ic_mobile, getString(R.string.global_ua), getString(R.string.cat_advanced), a));
        out.add(new Entry(R.drawable.ic_sun, getString(R.string.keep_screen_on), getString(R.string.cat_advanced), a));
        out.add(new Entry(R.drawable.ic_lock, "Passkey status", getString(R.string.cat_advanced), a));
        out.add(new Entry(R.drawable.ic_lock, "Stored passkeys", getString(R.string.cat_advanced), a));
        out.add(new Entry(R.drawable.ic_info, "Copy diagnostics", getString(R.string.cat_advanced), a));
        out.add(new Entry(R.drawable.ic_fire, "Repair web engine", getString(R.string.cat_advanced), a));
        return out;
    }

    private void deepLink(String cat) {
        Intent i = new Intent(this, SettingsItemsActivity.class);
        i.putExtra(DeepSettingsActivity.CAT, cat);
        startActivity(i);
    }

    /** v1.4.37-beta3 (P10) — the search rows for the hub's inline sections
     *  land on the hub itself: the sections are INLINE on this screen, so
     *  clearing the search puts the row one glance away (the <=2-tap law:
     *  search hit -> the section's rows are visible; the row's own tap is
     *  the second tap). */
    private void showHubSections() {
        try {
            EditText et = findViewById(R.id.et_sh_search);
            if (et != null) et.setText("");
        } catch (Throwable ignored) {}
    }

    /** wire the search field: typing filters the index into result rows and
     *  swaps the normal cards out; clearing swaps them back. */
    private void setupSearch() {
        results = findViewById(R.id.ll_sh_results);
        contentCards = findViewById(R.id.ll_sh_content);
        index = buildIndex();
        final EditText et = findViewById(R.id.et_sh_search);
        final ImageButton clear = findViewById(R.id.btn_sh_search_clear);
        ImageView si = findViewById(R.id.iv_sh_search);
        if (si != null) si.setColorFilter(Fx.dim(this));
        et.addTextChangedListener(new android.text.TextWatcher() {
            public void afterTextChanged(android.text.Editable s) { renderSearch(s.toString()); }
            public void beforeTextChanged(CharSequence a, int b, int c, int d) {}
            public void onTextChanged(CharSequence a, int b, int c, int d) {}
        });
        clear.setOnClickListener(v -> et.setText(""));
    }

    /** rebuild the results column for a query (case-insensitive substring on
     *  title and category). */
    private void renderSearch(String q) {
        findViewById(R.id.btn_sh_search_clear).setVisibility(
                q == null || q.isEmpty() ? android.view.View.GONE : android.view.View.VISIBLE);
        boolean active = q != null && !q.trim().isEmpty();
        contentCards.setVisibility(active ? android.view.View.GONE : android.view.View.VISIBLE);
        results.setVisibility(active ? android.view.View.VISIBLE : android.view.View.GONE);
        results.removeAllViews();
        if (!active) return;
        String ql = q.trim().toLowerCase();
        int tint = Fx.tint(this);
        int found = 0;
        for (Entry e : index) {
            if (!e.title.toLowerCase().contains(ql)
                    && !e.cat.toLowerCase().contains(ql)
                    && !e.syn.toLowerCase().contains(ql)) continue;
            found++;
            if (found > 12) break;
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(android.view.Gravity.CENTER_VERTICAL);
            row.setPadding(Fx.dp(this, 12), Fx.dp(this, 10), Fx.dp(this, 12), Fx.dp(this, 10));
            row.setBackground(com.bolt.browser.util.Ui.rowBg(this));
            row.setClickable(true);
            row.setOnClickListener(v -> e.open.run());
            ImageView ic = new ImageView(this);
            ic.setImageResource(e.icon);
            ic.setColorFilter(tint);
            com.bolt.browser.util.Ui.iconify(ic, false);
            row.addView(ic, new LinearLayout.LayoutParams(Fx.dp(this, 30), Fx.dp(this, 30)));
            LinearLayout col = new LinearLayout(this);
            col.setOrientation(LinearLayout.VERTICAL);
            TextView title = new TextView(this);
            title.setText(e.title);
            title.setTextSize(16);
            title.setTextColor(Fx.txt(this));
            col.addView(title, new LinearLayout.LayoutParams(-1, -2));
            TextView cat = new TextView(this);
            cat.setText(e.cat);
            cat.setTextSize(12);
            cat.setTextColor(Fx.dim(this));
            col.addView(cat, new LinearLayout.LayoutParams(-1, -2));
            row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
            LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
            rlp.bottomMargin = Fx.dp(this, 8);
            results.addView(row, rlp);
        }
        if (found == 0) {
            results.addView(com.bolt.browser.util.Ui.emptyState(this, R.drawable.ic_search,
                    getString(R.string.no_settings_found), null));
        }
    }

    /** v1.4.37-beta8 (P3) — THE MOTION CHOKE POINT: every internal open
     *  from this screen carries the global Animation-speed tier (Off snaps
     *  0/0, Fast/Slow override the pair, Normal rides the theme's 380ms
     *  XMLs — util/Motion). */
    @Override
    public void startActivity(android.content.Intent intent) {
        super.startActivity(intent);
        com.bolt.browser.util.Motion.applyActivityOpen(this);
    }

    private void confirmExit() {
        new AlertDialog.Builder(this)
                .setMessage(R.string.exit_warning)
                .setPositiveButton(R.string.yes, (d, w) -> exitNow())
                .setNegativeButton(R.string.no, null)
                .show();
    }

    private void exitNow() {
        // v1.3.13: THIS is the settings-side power button. The clear-on-exit
        // checklist runs through the ORDERED exit wipe (pages wiped -> media
        // stopped -> WebViews destroyed -> cache emptied synchronously ->
        // finish + process kill), which is what finally makes the App Settings
        // cache figure actually drop. Swipe-from-recents never comes through
        // here — wiping is bound to the button exactly as requested.
        if (TabManager.INCOGNITO) {
            // incognito process: wipe and die
            try { stopService(new Intent(this, MediaControlService.class)); } catch (Throwable ignored) {}
            try {
                android.webkit.CookieManager cm = android.webkit.CookieManager.getInstance();
                cm.removeAllCookies(null);
                cm.flush();
                android.webkit.WebStorage.getInstance().deleteAllData();
            } catch (Throwable ignored) {}
            android.os.Process.killProcess(android.os.Process.myPid());
            return;
        }
        com.bolt.browser.util.DataWipe.performExitClear(this, prefs);
    }
}
