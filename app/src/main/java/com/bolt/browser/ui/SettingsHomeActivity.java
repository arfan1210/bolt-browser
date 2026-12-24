package com.bolt.browser.ui;

import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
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
        refreshBrandIcon();

        int dim = Fx.dim(this);
        ImageButton gear = findViewById(R.id.btn_sh_gear);
        ImageButton exit = findViewById(R.id.btn_sh_exit);
        gear.setImageResource(R.drawable.ic_backup);
        gear.setColorFilter(dim);
        gear.setContentDescription(getString(R.string.backup_export));
        gear.setTooltipText(getString(R.string.backup_export));
        exit.setImageResource(R.drawable.ic_back);
        exit.setColorFilter(dim);
        exit.setContentDescription("Back to browser");
        exit.setTooltipText("Back to browser");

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

        gear.setOnClickListener(v -> startActivity(new Intent(this, BackupActivity.class)));
        exit.setOnClickListener(v -> finish());

        // AI Studio-inspired landing: a Workspaces identity card and a
        // larger horizontally scrolling shortcut strip. Legacy toggle rows
        // stay hidden from the landing surface but remain searchable.
        findViewById(R.id.card_profile).setOnClickListener(v ->
                startActivity(new Intent(this,
                        com.bolt.browser.ui.WorkspacesActivity.class)));
        com.bolt.browser.util.MenuCards.explain(findViewById(R.id.card_profile), this,
                getString(R.string.workspaces),
                "Named spaces with their own tab sets — switch and the open tabs ride "
                        + "along. The old Sessions and the backup login name live here now.");
        refreshWorkspaceState();

        // v1.4.37-beta44 — THE SETTINGS MENU (field: "setting menus are
        // still not in the surface setting"). Explicit label + the five
        // destinations, own try/catch so a strip fault never blanks the page.
        try {
            android.view.ViewGroup quickHost = findViewById(R.id.ll_sh_quick);
            TextView menuLbl = new TextView(this);
            menuLbl.setText("Settings");
            menuLbl.setTextSize(13);
            menuLbl.setTypeface(Ui.medium());
            menuLbl.setTextColor(Fx.dim(this));
            LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(-1, -2);
            mlp.setMargins(Fx.dp(this, 2), Fx.dp(this, 4), 0, Fx.dp(this, 4));
            quickHost.addView(menuLbl, mlp);

            List<com.bolt.browser.util.MenuCards.Card> quick = new ArrayList<>();
            quick.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_droplet,
                    getString(R.string.appearance),
                    "Theme, accent color, dark mode, fonts and interaction switches.",
                    () -> startActivity(new Intent(this, AppearanceActivity.class))));
            quick.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_person,
                    getString(R.string.workspaces),
                    "Named spaces with their own tab sets — Study, Entertainment, Work.",
                    () -> startActivity(new Intent(this, WorkspacesActivity.class))));
            quick.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_backup,
                    getString(R.string.backup_export),
                    "Export, import and choose exactly what rides along.",
                    () -> startActivity(new Intent(this, BackupActivity.class))));
            quick.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_lock,
                    "Passwords",
                    "The encrypted login vault, behind the device credential.",
                    () -> startActivity(new Intent(this, PasswordVaultActivity.class))));
            quick.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_script,
                    getString(R.string.filter_lists),
                    "Which blocklists the adblock engine loads.",
                    () -> startActivity(new Intent(this, FilterListsActivity.class))));
            quickHost.addView(com.bolt.browser.util.MenuCards.cardStrip(this, quick, 18));
        } catch (Throwable ignored) {}

        android.view.ViewGroup stripHost = findViewById(R.id.ll_sh_strip);
        List<com.bolt.browser.util.MenuCards.Card> cards = new ArrayList<>();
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
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_history,
                "Watch later", "Your saved reading and video queue.",
                () -> Ui.launchSatellite(this, WatchLaterActivity.class)));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_lock,
                getString(R.string.authenticator), "One-time codes for your saved accounts.",
                () -> Ui.launchSatellite(this, AuthenticatorActivity.class)));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_lock,
                "Password vault", "Encrypted saved logins, protected by your device credential.",
                () -> Ui.launchSatellite(this, PasswordVaultActivity.class)));
        cards.add(com.bolt.browser.util.MenuCards.card(R.drawable.ic_script,
                "Userscripts", "Manage scripts that customize pages you visit.",
                () -> Ui.launchSatellite(this, com.bolt.browser.scripts.UserscriptsActivity.class)));
        stripHost.addView(settingsCardStrip(cards));
        settingsCategorySection(findViewById(R.id.ll_sh_deep));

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
        com.bolt.browser.util.MenuCards.explain(findViewById(R.id.card_backup), this,
                getString(R.string.backup_export), "Export/import everything as a zip — pick exactly what rides along.");

        setupSearch();
    }

    /** Full-width centered 2×4 shortcut matrix; narrow screens can pan horizontally. */
    private android.view.View settingsCardStrip(List<com.bolt.browser.util.MenuCards.Card> cards) {
        LinearLayout matrix = new LinearLayout(this);
        matrix.setOrientation(LinearLayout.VERTICAL);
        matrix.setPadding(0, Fx.dp(this, 2), 0, Fx.dp(this, 5));
        int rows = (cards.size() + 3) / 4;
        for (int r = 0; r < rows; r++) {
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            for (int c = 0; c < 4; c++) {
                int index = r * 4 + c;
                if (index >= cards.size()) break;
                com.bolt.browser.util.MenuCards.Card card = cards.get(index);
                LinearLayout slot = new LinearLayout(this);
                slot.setOrientation(LinearLayout.VERTICAL);
                slot.setGravity(android.view.Gravity.CENTER);
                slot.setPadding(Fx.dp(this, 3), 0, Fx.dp(this, 3), Fx.dp(this, 6));

                LinearLayout tile = new LinearLayout(this);
                tile.setOrientation(LinearLayout.VERTICAL);
                tile.setGravity(android.view.Gravity.CENTER_HORIZONTAL);
                tile.setPadding(Fx.dp(this, 5), Fx.dp(this, 7), Fx.dp(this, 5), Fx.dp(this, 5));
                tile.setBackground(Fx.cardBg(this, 14));
                ImageView icon = new ImageView(this);
                icon.setImageResource(card.icon);
                Ui.iconify(icon, true);
                GradientDrawable iconBg = new GradientDrawable();
                iconBg.setColor(Fx.accentSoft(this));
                iconBg.setCornerRadius(Fx.dp(this, 10));
                icon.setBackground(iconBg);
                icon.setPadding(Fx.dp(this, 7), Fx.dp(this, 7), Fx.dp(this, 7), Fx.dp(this, 7));
                tile.addView(icon, new LinearLayout.LayoutParams(Fx.dp(this, 32), Fx.dp(this, 32)));
                TextView title = new TextView(this);
                title.setText(card.label);
                title.setTextSize(10.5f);
                title.setTypeface(Ui.medium());
                title.setTextColor(Fx.txt(this));
                title.setSingleLine(true);
                title.setEllipsize(android.text.TextUtils.TruncateAt.END);
                title.setGravity(android.view.Gravity.CENTER);
                LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-1, -2);
                tlp.topMargin = Fx.dp(this, 4);
                tile.addView(title, tlp);
                TextView count = new TextView(this);
                count.setText(shortcutCount(card.label));
                count.setTextSize(9.5f);
                count.setTextColor(Fx.dim(this));
                count.setSingleLine(true);
                count.setGravity(android.view.Gravity.CENTER);
                tile.addView(count, new LinearLayout.LayoutParams(-1, -2));
                tile.setOnClickListener(v -> { Ui.tap(v); card.onClick.run(); });
                com.bolt.browser.util.MenuCards.explain(tile, this, card.label,
                        card.hint == null ? card.label : card.hint);
                slot.addView(tile, new LinearLayout.LayoutParams(-1, Fx.dp(this, 78)));
                row.addView(slot, new LinearLayout.LayoutParams(0, -2, 1f));
            }
            matrix.addView(row, new LinearLayout.LayoutParams(-1, -2));
        }

        android.widget.HorizontalScrollView scroller = new android.widget.HorizontalScrollView(this) {
            @Override protected void onSizeChanged(int w, int h, int oldw, int oldh) {
                super.onSizeChanged(w, h, oldw, oldh);
                sizeShortcutMatrix(this, matrix);
            }
        };
        scroller.setHorizontalScrollBarEnabled(false);
        scroller.setClipToPadding(false);
        scroller.setFillViewport(true);
        // beta-42: a 6dp bleed on each side so a partially-scrolled card
        // never reads as "sides cut" against the screen edge
        int edge = Fx.dp(this, 6);
        scroller.setPadding(edge, 0, edge, 0);
        scroller.addView(matrix, new android.widget.HorizontalScrollView.LayoutParams(-1, -2));
        scroller.post(() -> sizeShortcutMatrix(scroller, matrix));
        return scroller;
    }

    /** Equal-width columns fill the viewport; below the 72dp minimum the matrix scrolls. */
    private void sizeShortcutMatrix(android.widget.HorizontalScrollView scroller, LinearLayout matrix) {
        int viewport = scroller.getWidth() - scroller.getPaddingLeft() - scroller.getPaddingRight();
        if (viewport <= 0) return;
        int contentWidth = Math.max(viewport, Fx.dp(this, 72) * 4);
        android.widget.HorizontalScrollView.LayoutParams mlp =
                (android.widget.HorizontalScrollView.LayoutParams) matrix.getLayoutParams();
        if (mlp == null) mlp = new android.widget.HorizontalScrollView.LayoutParams(contentWidth, -2);
        mlp.width = contentWidth;
        matrix.setLayoutParams(mlp);
        for (int i = 0; i < matrix.getChildCount(); i++) {
            android.view.View child = matrix.getChildAt(i);
            android.widget.LinearLayout.LayoutParams rowLp =
                    (android.widget.LinearLayout.LayoutParams) child.getLayoutParams();
            rowLp.width = contentWidth;
            child.setLayoutParams(rowLp);
        }
    }

    /** Deep category destinations share this page; category detail screens remain intact. */
    private void settingsCategorySection(android.view.ViewGroup host) {
        host.removeAllViews();
        TextView heading = new TextView(this);
        heading.setText(getString(R.string.settings));
        heading.setTextSize(18);
        heading.setTypeface(Ui.medium());
        heading.setTextColor(Fx.txt(this));
        LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(-1, -2);
        hp.setMargins(Fx.dp(this, 2), Fx.dp(this, 6), 0, Fx.dp(this, 8));
        host.addView(heading, hp);

        String[] themes = getResources().getStringArray(R.array.theme_names);
        int ti = Math.max(0, Math.min(themes.length - 1, prefs.i("theme", 1)));
        String[] engines = getResources().getStringArray(R.array.search_engine_names);
        int ei = Math.max(0, Math.min(engines.length - 1, prefs.searchEngine()));
        addSettingsCategory(host, R.drawable.ic_tune, "Quick Settings",
                com.bolt.browser.util.QuickTiles.active(this).size() + " tiles · tap to customize", "quicktiles");
        addSettingsCategory(host, R.drawable.ic_droplet, getString(R.string.appearance),
                themes[ti] + " · " + com.bolt.browser.util.Motion.label(this), "appearance");
        addSettingsCategory(host, R.drawable.ic_gear, getString(R.string.cat_general),
                engines[ei] + (prefs.restoreTabs() ? " · Restore session" : ""), "general");
        addSettingsCategory(host, R.drawable.ic_tabcount, getString(R.string.cat_tabs),
                (prefs.groupsOnTop() ? "Groups on top" : "Groups in order")
                        + " · " + (prefs.tabsAsCards() ? "Cards" : "List"), "tabs");
        addSettingsCategory(host, R.drawable.ic_lock, getString(R.string.cat_privacy),
                (prefs.adblockEnabled() ? "Shield on" : "Shield off"), "privacy");
        addSettingsCategory(host, R.drawable.ic_volume, getString(R.string.cat_media),
                "Vol " + prefs.i("maxVolume", 400) + "% · background audio", "media");
        addSettingsCategory(host, R.drawable.ic_lock, "Passwords, profiles & passkeys",
                com.bolt.browser.util.PasswordVault.count(this) + " saved logins · profiles & passkeys", "passwords");
        String[] uas = getResources().getStringArray(R.array.ua_names);
        int ui = Math.max(0, Math.min(uas.length - 1, prefs.uaIndex()));
        addSettingsCategory(host, R.drawable.ic_code, getString(R.string.cat_advanced), "UA " + uas[ui], "advanced");
        String version = "?";
        try { version = getPackageManager().getPackageInfo(getPackageName(), 0).versionName; }
        catch (Throwable ignored) { }
        addSettingsCategory(host, R.drawable.ic_info, getString(R.string.about_bolt), "v" + version, "about");
    }

    private void addSettingsCategory(android.view.ViewGroup host, int icon, String title,
            String subtitle, String destination) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(android.view.Gravity.CENTER_VERTICAL);
        row.setPadding(Fx.dp(this, 12), Fx.dp(this, 9), Fx.dp(this, 12), Fx.dp(this, 9));
        row.setBackground(Fx.cardBg(this, 14));
        ImageView glyph = new ImageView(this);
        glyph.setImageResource(icon);
        Ui.iconify(glyph, true);
        row.addView(glyph, new LinearLayout.LayoutParams(Fx.dp(this, 36), Fx.dp(this, 36)));
        LinearLayout labels = new LinearLayout(this);
        labels.setOrientation(LinearLayout.VERTICAL);
        TextView name = new TextView(this);
        name.setText(title);
        name.setTextSize(14);
        name.setTypeface(Ui.medium());
        name.setTextColor(Fx.txt(this));
        labels.addView(name, new LinearLayout.LayoutParams(-1, -2));
        TextView detail = new TextView(this);
        detail.setText(subtitle);
        detail.setTextSize(11.5f);
        detail.setTextColor(Fx.dim(this));
        labels.addView(detail, new LinearLayout.LayoutParams(-1, -2));
        LinearLayout.LayoutParams llp = new LinearLayout.LayoutParams(0, -2, 1f);
        llp.setMargins(Fx.dp(this, 12), 0, Fx.dp(this, 8), 0);
        row.addView(labels, llp);
        ImageView chevron = new ImageView(this);
        chevron.setImageResource(R.drawable.ic_chevron);
        chevron.setColorFilter(Fx.dim(this));
        row.addView(chevron, new LinearLayout.LayoutParams(Fx.dp(this, 16), Fx.dp(this, 16)));
        row.setOnClickListener(v -> {
            Ui.tap(v);
            if ("quicktiles".equals(destination)) {
                startActivity(new Intent(this, QuickTilesActivity.class));
            } else if ("appearance".equals(destination)) {
                startActivity(new Intent(this, AppearanceActivity.class));
            } else if ("passwords".equals(destination)) {
                startActivity(new Intent(this, PasswordVaultActivity.class));
            } else if ("about".equals(destination)) {
                startActivity(new Intent(this, AboutActivity.class));
            } else {
                deepLink(destination);
            }
        });
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
        rlp.bottomMargin = Fx.dp(this, 6);
        host.addView(row, rlp);
    }

    private String shortcutCount(String label) {
        try {
            if (label.equals(getString(R.string.bookmarks)))
                return prefs.bookmarks().length() + " saved";
            if (label.equals(getString(R.string.history)))
                return prefs.history().length() + " recent";
            if (label.equals(getString(R.string.downloads)))
                return com.bolt.browser.core.DownloadEngine.exists()
                        ? com.bolt.browser.core.DownloadEngine.get(this).list().size() + " items" : "Queue";
            if ("Watch later".equals(label))
                return com.bolt.browser.util.WatchLater.count(this) + " saved";
            if (getString(R.string.authenticator).equals(label))
                return com.bolt.browser.util.BoltAuthenticator.count(this) + " accounts";
            if ("Password vault".equals(label))
                return com.bolt.browser.util.PasswordVault.count(this) + " logins";
            if ("Userscripts".equals(label)) return "Scripts";
            if (getString(R.string.offline_pages).equals(label)) return "Offline";
        } catch (Throwable ignored) { }
        return "Open";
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
        com.bolt.browser.util.MenuCards.explain(row, this, title, hint);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = Fx.dp(this, 6);
        host.addView(row, lp);
        return sw;
    }

    /** Show the launcher identity currently selected in Appearance settings. */
    private void refreshBrandIcon() {
        ImageView brand = findViewById(R.id.iv_sh_logo);
        if (brand == null) return;
        brand.setImageResource(com.bolt.browser.util.AppIconSwitch
                .selectedIconResource(this));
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
        refreshBrandIcon();
        // returning from Workspaces (switch/edit) refreshes both surfaces
        refreshWorkspaceState();
        settingsCategorySection(findViewById(R.id.ll_sh_deep));
        TextView prof = findViewById(R.id.tv_sh_profile);
        if (prof != null) {
            String n = prefs.profileName();
            prof.setText(n.isEmpty() ? "Not set" : n);
        }
    }

    // ------------------------------------------------------------ v1.3.36 settings search

    /** one searchable settings entry: icon, title, category caption, and the
     *  screen that owns it. */
    private static class Entry {
        final int icon;
        final String title;
        final String cat;
        final Runnable open;
        Entry(int icon, String title, String cat, Runnable open) {
            this.icon = icon; this.title = title; this.cat = cat; this.open = open;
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
                        com.bolt.browser.ui.ProfilesActivity.class))));
        out.add(new Entry(R.drawable.ic_history, "Sessions",
                getString(R.string.cat_general), () -> deepLink("general")));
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
        out.add(new Entry(R.drawable.ic_reload, getString(R.string.pull_to_refresh), getString(R.string.interaction), appearance));
        out.add(new Entry(R.drawable.ic_arrow_down, getString(R.string.url_bar_bottom), getString(R.string.interaction), appearance));
        out.add(new Entry(R.drawable.ic_back, getString(R.string.edge_swipe), getString(R.string.interaction), appearance));
        out.add(new Entry(R.drawable.ic_arrow_down, getString(R.string.hide_bars_scroll),
                getString(R.string.interaction), appearance));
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

        Runnable s = () -> deepLink("scripts");
        out.add(new Entry(R.drawable.ic_script, getString(R.string.scripts_enabled), getString(R.string.cat_scripts), s));
        out.add(new Entry(R.drawable.ic_code, getString(R.string.userscripts), getString(R.string.cat_scripts),
                () -> startActivity(new Intent(this, com.bolt.browser.scripts.UserscriptsActivity.class))));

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

    /** Wire search so results replace the landing content while the search
     *  field remains visible; clearing restores the cards. */
    private void setupSearch() {
        results = findViewById(R.id.ll_sh_results);
        contentCards = findViewById(R.id.ll_sh_main);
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
            if (!e.title.toLowerCase().contains(ql) && !e.cat.toLowerCase().contains(ql)) continue;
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
