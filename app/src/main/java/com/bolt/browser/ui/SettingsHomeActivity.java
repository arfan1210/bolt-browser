package com.bolt.browser.ui;

import android.content.Context;
import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.widget.EditText;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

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
 *  app and deep-links to the right screen (the Google Settings pattern).
 *  v1.4.37-beta48: identity left for QS. v1.4.37-beta49: search bar
 *  RESTORED; top strip is Personalised settings ordered by live usage;
 *  the 2×4 library matrix is gone; the Quick Settings row lives under
 *  Appearance instead. */
public class SettingsHomeActivity extends AppCompatActivity {

    private Prefs prefs;
    /** v1.3.40 — handles for the list-tier switches (the settings-search
     *  deep-links toggle them). */
    private Ui.ModernSwitch fsSwitch, adSwitch;
    private LinearLayout results;
    private android.view.ViewGroup contentCards;
    // v1.4.37-beta91 (P1) — THE SEARCH-PERF STATE: the debounced watcher's
    // pending render (a ~120 ms postDelayed on the main handler — fast
    // typing collapses to ONE render per pause; clearing the field renders
    // synchronously), the cached clear button (the old code findViewById'd
    // it on every keystroke), and the RECYCLED results pool (rows rebind,
    // they never re-inflate — the old code rebuilt the whole column per
    // keystroke).
    private final android.os.Handler uiHandler =
            new android.os.Handler(android.os.Looper.getMainLooper());
    private Runnable searchDebounce;
    private android.view.View searchClear;
    private static final int SEARCH_ROW_CAP = 12;
    private final ArrayList<LinearLayout> rowPool = new ArrayList<>();
    private TextView moreRowCached;
    private android.view.View emptyStateCached;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        Fx.theme(this);
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_settings_home);
        prefs = Prefs.get(this);

        // v1.4.37-beta49 — identity stays on QS; search bar is back at
        // the top of THIS page; the strip below is Personalised settings.

        // v1.3.34 — accent icon containers on every card (the Google
        // Settings / LibreTube signature look)
        int[] iconIds = {R.id.iv_sh_backup};
        for (int id : iconIds) {
            ImageView iv = findViewById(id);
            if (iv != null) Ui.iconify(iv, true);
        }
        // light skins: cards get a whisper of elevation
        if (Ui.wantShadows(this)) {
            int[] cardIds = {R.id.card_backup};
            for (int id : cardIds) {
                android.view.View v = findViewById(id);
                if (v != null) v.setElevation(Fx.dp(this, 1));
            }
        }

        // v1.4.37-beta49 — PERSONALISED SETTINGS: the top strip ranks a
        // destination pool by how often each was opened (setUse_* prefs).
        // The old fixed "Settings" five and the 2×4 library matrix are gone.
        buildPersonalisedStrip();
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
        // v1.4.37-beta91 (P5) — the settings-home font law rides the
        // headings too (the +0.5f base + the slider's +0.5sp default = the
        // brief's exact +1sp; the slider moves it live on the next visit)
        heading.setTextSize(shFont(18));
        heading.setTypeface(Ui.medium());
        heading.setTextColor(Fx.txt(this));
        LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(-1, -2);
        hp.setMargins(Fx.dp(this, 2), Fx.dp(this, 6), 0, Fx.dp(this, 8));
        host.addView(heading, hp);

        String[] themes = getResources().getStringArray(R.array.theme_names);
        int ti = Math.max(0, Math.min(themes.length - 1, prefs.i("theme", 1)));
        String[] engines = getResources().getStringArray(R.array.search_engine_names);
        int ei = Math.max(0, Math.min(engines.length - 1, prefs.searchEngine()));
        // beta49: the Quick Settings row is gone from this list (it lives
        // under Appearance now — "sort of redundant" per the field).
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
        addSettingsCategory(host, R.drawable.ic_back, "Interactions",
                (prefs.b("voiceSearch", true) ? "Voice search on" : "Voice search off")
                        + " · gestures, bars & haptics", "interactions");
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
        // v1.4.37-beta91 (P5) — a little horizontal row padding (12 -> 16dp:
        // the roomier +1sp rows never read cramped against the card edge)
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 9), Fx.dp(this, 16), Fx.dp(this, 9));
        row.setBackground(Fx.cardBg(this, 14));
        ImageView glyph = new ImageView(this);
        glyph.setImageResource(icon);
        Ui.iconify(glyph, true);
        row.addView(glyph, new LinearLayout.LayoutParams(Fx.dp(this, 36), Fx.dp(this, 36)));
        LinearLayout labels = new LinearLayout(this);
        labels.setOrientation(LinearLayout.VERTICAL);
        TextView name = new TextView(this);
        name.setText(title);
        name.setTextSize(shFont(14));
        name.setTypeface(Ui.medium());
        name.setTextColor(Fx.txt(this));
        labels.addView(name, new LinearLayout.LayoutParams(-1, -2));
        TextView detail = new TextView(this);
        detail.setText(subtitle);
        detail.setTextSize(shFont(11.5f));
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
            bumpUse(destination);
            openDestination(destination);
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

    /** v1.4.37-beta91 (P5) — THE SETTINGS-HOME FONT LAW: the MAIN settings
     *  menu honors the Appearance font slider (fontBoostBrowser — every
     *  inner menu already rode it; this surface was the last hardcoded
     *  one, the brief's own P5). The +0.5f base plus the slider's own
     *  +0.5sp default render EXACTLY +1sp over the old hardcoded sizes
     *  ("raise its defaults by +1sp (NOT 1.5)" — at the default slider the
     *  rows read one step bigger, never a step and a half); a user who
     *  slides the font down reads today's sizes again, up reads bigger.
     *  Inner menus stay untouched. */
    private float shFont(float old) {
        try { return old + 0.5f + prefs.fontBoostBrowser() / 10f; }
        catch (Throwable t) { return old + 1f; }
    }

    /** v1.3.40 — one LIST-TIER row: iconified icon + title + modern switch
     *  (the BackupActivity row pattern, now on the surface). */
    private Ui.ModernSwitch toggleRow(android.view.ViewGroup host, int icon, String title,
            boolean on, String hint, Ui.OnToggle cb) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(android.view.Gravity.CENTER_VERTICAL);
        row.setBackground(Fx.cardBg(this, 0));
        // v1.4.37-beta91 (P5) — the same roomier horizontal padding law
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12));
        ImageView iv = new ImageView(this);
        iv.setImageResource(icon);
        Ui.iconify(iv, true);
        row.addView(iv, new LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40)));
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextSize(shFont(16));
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

    @Override
    protected void onResume() {
        super.onResume();
        // beta49: identity lives on QS; category list + the usage-ordered
        // Personalised strip both refresh on return (usage may have moved).
        settingsCategorySection(findViewById(R.id.ll_sh_deep));
        buildPersonalisedStrip();
    }

    /** v1.4.37-beta49 — one tap = +1 on setUse_<key>; the top strip
     *  reorders around what the user actually opens. */
    private void bumpUse(String key) {
        try {
            String k = "setUse_" + key;
            prefs.set(k, prefs.i(k, 0) + 1);
        } catch (Throwable ignored) { }
    }

    /**
     * v1.4.37-beta49 — PERSONALISED SETTINGS. Fixed pool of destinations;
     * each open (from this strip or the category list) bumps setUse_<key>.
     * Top 5 by count — ties keep pool order, so a fresh install still reads
     * Appearance → Workspaces → Backup → Passwords → Filter lists until
     * usage says otherwise.
     */
    private void buildPersonalisedStrip() {
        try {
            android.view.ViewGroup host = findViewById(R.id.ll_sh_quick);
            if (host == null) return;
            host.removeAllViews();
            TextView menuLbl = new TextView(this);
            menuLbl.setText("Personalised settings");
            menuLbl.setTextSize(shFont(13));
            menuLbl.setTypeface(Ui.medium());
            menuLbl.setTextColor(Fx.dim(this));
            LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(-1, -2);
            mlp.setMargins(Fx.dp(this, 2), Fx.dp(this, 4), 0, Fx.dp(this, 4));
            host.addView(menuLbl, mlp);

            final String[] keys = {
                    "appearance", "workspaces", "backup", "passwords", "filter_lists",
                    "general", "tabs", "privacy", "media", "interactions", "advanced", "about"
            };
            final int[] icons = {
                    R.drawable.ic_droplet, R.drawable.ic_person, R.drawable.ic_backup,
                    R.drawable.ic_lock, R.drawable.ic_script,
                    R.drawable.ic_gear, R.drawable.ic_tabcount, R.drawable.ic_lock,
                    R.drawable.ic_volume, R.drawable.ic_back, R.drawable.ic_code, R.drawable.ic_info
            };
            final String[] labels = {
                    getString(R.string.appearance), getString(R.string.workspaces),
                    getString(R.string.backup_export), "Passwords", getString(R.string.filter_lists),
                    getString(R.string.cat_general), getString(R.string.cat_tabs),
                    getString(R.string.cat_privacy), getString(R.string.cat_media),
                    "Interactions", getString(R.string.cat_advanced), getString(R.string.about_bolt)
            };
            final String[] hints = {
                    "Theme, accent, dark mode, fonts and interaction.",
                    "Named spaces with their own tab sets.",
                    "Export, import and choose what rides along.",
                    "The encrypted login vault, behind device credential.",
                    "Which blocklists the adblock engine loads.",
                    "Home page, search engine, suggestions, session.",
                    "Groups, card/list layout, tab behaviour.",
                    "Shield, trackers, cookies, clear data, app lock.",
                    "Volume, background audio, picture-in-picture.",
                    "Voice search, gestures, bars, haptics and toolbar holds.",
                    "User agent, keep-screen-on, repair tools.",
                    "Version, licenses, update checker."
            };
            Integer[] idx = new Integer[keys.length];
            for (int i = 0; i < keys.length; i++) idx[i] = i;
            // stable selection sort by use count desc (pool order on ties)
            for (int a = 0; a < idx.length; a++) {
                for (int b = a + 1; b < idx.length; b++) {
                    int ua = prefs.i("setUse_" + keys[idx[a]], 0);
                    int ub = prefs.i("setUse_" + keys[idx[b]], 0);
                    if (ub > ua) { Integer t = idx[a]; idx[a] = idx[b]; idx[b] = t; }
                }
            }
            List<com.bolt.browser.util.MenuCards.Card> quick = new ArrayList<>();
            for (int n = 0; n < 5 && n < idx.length; n++) {
                final int i = idx[n];
                quick.add(com.bolt.browser.util.MenuCards.card(icons[i],
                        labels[i], hints[i], () -> {
                            bumpUse(keys[i]);
                            openDestination(keys[i]);
                        }));
            }
            host.addView(com.bolt.browser.util.MenuCards.cardStrip(this, quick, 18));
        } catch (Throwable ignored) { }
    }

    /** route a pool/category key to its screen (shared by both entry points). */
    private void openDestination(String destination) {
        if ("quicktiles".equals(destination)) {
            startActivity(new Intent(this, QuickTilesActivity.class));
        } else if ("appearance".equals(destination)) {
            startActivity(new Intent(this, AppearanceActivity.class));
        } else if ("passwords".equals(destination)) {
            startActivity(new Intent(this, PasswordVaultActivity.class));
        } else if ("about".equals(destination)) {
            startActivity(new Intent(this, AboutActivity.class));
        } else if ("workspaces".equals(destination)) {
            startActivity(new Intent(this, WorkspacesActivity.class));
        } else if ("backup".equals(destination)) {
            startActivity(new Intent(this, BackupActivity.class));
        } else if ("filter_lists".equals(destination)) {
            startActivity(new Intent(this, FilterListsActivity.class));
        } else {
            deepLink(destination);
        }
    }

    // ------------------------------------------------------------ v1.3.36 settings search

    /** one searchable settings entry: icon, title, category caption, and the
     *  screen that owns it.
     *  v1.4.37-beta91 (P1) — THE PRECOMPUTED SEARCH KEY: the lowercase
     *  title + category, built ONCE at index-build time (the old scan
     *  allocated two lowercase strings per entry PER KEYSTROKE — the
     *  typed-lag's allocation half). */
    static class Entry {
        final int icon;
        final String title;
        final String cat;
        final Runnable open;
        final String key;
        String destCat, destPick;
        Entry(int icon, String title, String cat, Runnable open) {
            this.icon = icon; this.title = title; this.cat = cat; this.open = open;
            this.key = (title + " " + cat).toLowerCase();
        }
    }

    /** v1.4.37-beta112 (P3) — THE SHARED SETTINGS-INDEX SINK: every index
     *  entry's destination routes through these doors so the QUICK
     *  SETTINGS sheet can search the SAME 82-entry index this screen's
     *  search field searches (the owner: "Search in quick settings does
     *  not work and takes me to deep settings after clicking to search.
     *  Make the search in quick settings also search ALL the settings").
     *  The home screen answers the two surface-card doors with its own
     *  live switches; every other door is the plain launch / deep link /
     *  hint the entry always used — ONE index, TWO consumers, ONE parity
     *  count (settings parity entries=81 phantoms=0 at beta112; 82 since
     *  the beta114 hold-for-dark-fixes entry — the >=81 assertion grows).
     */
    public interface Sink {
        Context ctx();
        void launch(Intent i);
        void satellite(Class<?> cls);
        void deep(String cat, String pick);
        void hint(String msg);
        void surfaceCard(int card);
        int CARD_FULLSCREEN = 1;
        int CARD_ADBLOCK = 2;
    }

    /** v1.4.37-beta112 (P3) — the shared index build: ONE index, the home
     *  search and the quick-settings search both read it. */
    static List<Entry> buildIndexFor(Context c, Sink sink) {
        return new IndexBuild(c, sink).build();
    }

    /** v1.4.37-beta112 (P3) — one build object carries the ctx + sink so the
     *  entry declarations keep the exact call shapes this screen's old
     *  buildIndex() wrote (deepPickEntry / interactionEntry keep their
     *  5-/2-arg shapes; the lambdas route through the sink, never `this`,
     *  so the quick-settings sheet builds the identical list). */
    private static final class IndexBuild {
        final Context c;
        final Sink sink;
        IndexBuild(Context c, Sink sink) { this.c = c; this.sink = sink; }

        Entry entry(int icon, String title, String cat, Runnable open) {
            return new Entry(icon, title, cat, open);
        }

        /** v1.4.37-beta109 (P1.2) — a category deep-link that also lands on a real row. */
        Entry deepPickEntry(int icon, String title, String cat, final String catKey,
                            final String pick) {
            Entry e = new Entry(icon, title, cat, () -> sink.deep(catKey, pick));
            e.destCat = catKey; e.destPick = pick;
            return e;
        }

        /** one search entry whose real destination is the Interactions section. */
        Entry interactionEntry(int icon, String title) {
            return deepPickEntry(icon, title, c.getString(R.string.interaction), "interactions", title);
        }

        List<Entry> build() {
            List<Entry> out = new ArrayList<>();
            // surface screens
            // v1.3.39: Appearance now lives in the DEEP tree — the entry
            // deep-links through the deep settings' new Appearance category.
            out.add(entry(R.drawable.ic_droplet, c.getString(R.string.appearance),
                    c.getString(R.string.cat_appearance), () -> sink.launch(new Intent(c,
                            DeepSettingsActivity.class))));
            // v1.4.0 — About + update checker, searchable like everything else
            out.add(entry(R.drawable.ic_info, c.getString(R.string.about_bolt),
                    c.getString(R.string.settings), () -> sink.launch(new Intent(c,
                            AboutActivity.class))));
            out.add(entry(R.drawable.ic_bookmark, c.getString(R.string.bookmarks),
                    c.getString(R.string.settings), () -> sink.satellite(BookmarksActivity.class)));
            out.add(entry(R.drawable.ic_history, c.getString(R.string.history),
                    c.getString(R.string.settings), () -> sink.satellite(HistoryActivity.class)));
            out.add(entry(R.drawable.ic_download, c.getString(R.string.downloads),
                    c.getString(R.string.settings), () -> sink.satellite(DownloadsActivity.class)));
            out.add(entry(R.drawable.ic_offline, c.getString(R.string.offline_pages),
                    c.getString(R.string.settings), () -> sink.satellite(OfflinePagesActivity.class)));
            out.add(entry(R.drawable.ic_backup, c.getString(R.string.backup_export),
                    c.getString(R.string.settings), () -> sink.launch(new Intent(c,
                            BackupActivity.class))));
            out.add(entry(R.drawable.ic_person, c.getString(R.string.profile),
                    c.getString(R.string.settings),
                    () -> sink.launch(new Intent(c, WorkspacesActivity.class))));
            out.add(entry(R.drawable.ic_filter, c.getString(R.string.adblock),
                    c.getString(R.string.settings), () -> sink.surfaceCard(Sink.CARD_ADBLOCK)));
            out.add(entry(R.drawable.ic_lock, c.getString(R.string.authenticator),
                    c.getString(R.string.settings), () -> sink.launch(new Intent(c,
                            AuthenticatorActivity.class))));
            // v1.3.38 new-feature entries
            out.add(entry(R.drawable.ic_bookmark, "Watch later",
                    c.getString(R.string.settings), () -> sink.launch(new Intent(c,
                            WatchLaterActivity.class))));
            out.add(entry(R.drawable.ic_lock, "Saved passwords",
                    c.getString(R.string.settings), () -> sink.launch(new Intent(c,
                            PasswordVaultActivity.class))));
            out.add(interactionEntry(R.drawable.ic_edit, c.getString(R.string.long_press_actions)));
            out.add(entry(R.drawable.ic_droplet, "Adjust wallpaper",
                    c.getString(R.string.cat_appearance), () -> sink.launch(new Intent(c,
                            WallpaperAdjustActivity.class))));
            // v1.3.39 new-feature entries
            out.add(entry(R.drawable.ic_expand, c.getString(R.string.fullscreen_mode),
                    c.getString(R.string.settings), () -> sink.surfaceCard(Sink.CARD_FULLSCREEN)));
            out.add(entry(R.drawable.ic_trash, "Recently closed tabs",
                    c.getString(R.string.cat_tabs), () -> sink.launch(new Intent(c,
                            TabTrashActivity.class))));
            out.add(entry(R.drawable.ic_reader, "Reader view",
                    "Page menu", () -> sink.hint("Open any article → ⋮ → Reader view")));
            out.add(entry(R.drawable.ic_outline, "Page outline",
                    "Page menu", () -> sink.hint("Open a long page → ⋮ → Page outline")));
            out.add(entry(R.drawable.ic_print, "Full-page screenshot",
                    "Page menu", () -> sink.hint("Open a page → ⋮ → Shot")));
            out.add(entry(R.drawable.ic_calc, "Instant answers",
                    "Address bar", () -> sink.hint("Type math or units in the address bar: 12*34, 100kg in lbs")));
            out.add(entry(R.drawable.ic_search, "Custom search engines",
                    c.getString(R.string.cat_general), () -> sink.launch(new Intent(c,
                            EnginesActivity.class))));
            out.add(deepPickEntry(R.drawable.ic_moon, "Night screen", c.getString(R.string.cat_advanced), "advanced", "Night screen"));
            out.add(deepPickEntry(R.drawable.ic_sun, "Brightness", c.getString(R.string.cat_advanced), "advanced", "Brightness"));
            out.add(deepPickEntry(R.drawable.ic_download, "Data saver", c.getString(R.string.cat_advanced), "advanced", "Data saver"));
            // v1.3.40 — tracker cleaner + per-site zoom (round-4 #4/#5) indexed
            out.add(deepPickEntry(R.drawable.ic_filter, "Clean tracking parameters", c.getString(R.string.cat_privacy), "privacy", "Clean tracking parameters"));
            out.add(entry(R.drawable.ic_tune, "Site zoom",
                    "Page menu", () -> sink.hint("Open a site → ⋮ → Site zoom")));
            out.add(entry(R.drawable.ic_person, "Address & card profiles",
                    c.getString(R.string.cat_privacy), () -> sink.launch(new Intent(c,
                            ProfilesActivity.class))));
            out.add(entry(R.drawable.ic_history, "Sessions",
                    c.getString(R.string.cat_general), () -> sink.launch(new Intent(c,
                            WorkspacesActivity.class))));
            // v1.3.40 — Workspaces (Profiles+Sessions merged) indexed here too
            out.add(entry(R.drawable.ic_person, "Workspaces",
                    c.getString(R.string.cat_general), () -> sink.launch(new Intent(c,
                            WorkspacesActivity.class))));
            // v1.3.40 — backup indexed here too (was reachable only via the
            // surface card before)
            out.add(entry(R.drawable.ic_backup, c.getString(R.string.backup_export),
                    c.getString(R.string.cat_general), () -> sink.launch(new Intent(c,
                            BackupActivity.class))));

            // v1.4.37-beta109 (P1.1) — the Interactions section is real now.
            out.add(deepPickEntry(R.drawable.ic_back, "Interactions", c.getString(R.string.settings),
                    "interactions", null));
            // appearance rows (the dedicated screen owns them)
            Runnable appearance = () -> sink.launch(new Intent(c, AppearanceActivity.class));
            out.add(entry(R.drawable.ic_globe, "Suggested sites",
                    c.getString(R.string.cat_appearance), appearance));
            out.add(interactionEntry(R.drawable.ic_mic, "Voice search"));
            for (String skin : new String[]{"Classic", "Aura", "Mono", "Origins", "Pulse"}) {
                out.add(entry(R.drawable.ic_droplet, skin + " theme", c.getString(R.string.cat_appearance), appearance));
            }
            out.add(entry(R.drawable.ic_moon, c.getString(R.string.mode), c.getString(R.string.cat_appearance), appearance));
            // v1.3.40 — per-site dark exceptions manager (round-4 #12)
            out.add(entry(R.drawable.ic_moon, "Per-site dark overrides",
                    c.getString(R.string.cat_appearance), () ->
                            sink.launch(new Intent(c, SiteDarkActivity.class))));
            // v1.3.40 — weekly auto-backup (round-4 #14) deep-links to the screen
            out.add(entry(R.drawable.ic_backup, "Weekly auto-backup",
                    c.getString(R.string.backup_export), () ->
                            sink.launch(new Intent(c, BackupActivity.class))));
            out.add(entry(R.drawable.ic_droplet, c.getString(R.string.accent_color), c.getString(R.string.cat_appearance), appearance));
            out.add(entry(R.drawable.ic_moon, c.getString(R.string.dark_web_pages), c.getString(R.string.cat_appearance), appearance));
            // v1.4.37-beta114 (zai-B, the owner's additional ask): the
            // hold-for-dark-fixes toggle rides the Appearance screen's
            // Dark web pages section (81 -> 82 entries; the >=81 parity
            // assertion grows with it).
            out.add(entry(R.drawable.ic_moon, "Hold for dark fixes",
                    c.getString(R.string.cat_appearance), appearance));
            out.add(entry(R.drawable.ic_edit, c.getString(R.string.font_size), c.getString(R.string.cat_appearance), appearance));
            out.add(interactionEntry(R.drawable.ic_reload, c.getString(R.string.pull_to_refresh)));
            out.add(interactionEntry(R.drawable.ic_arrow_down, c.getString(R.string.url_bar_bottom)));
            out.add(interactionEntry(R.drawable.ic_back, c.getString(R.string.edge_swipe)));
            out.add(interactionEntry(R.drawable.ic_arrow_down, c.getString(R.string.hide_bars_scroll)));
            out.add(interactionEntry(R.drawable.ic_check, c.getString(R.string.haptics)));

            // deep categories
            out.add(deepPickEntry(R.drawable.ic_search, c.getString(R.string.search_engine), c.getString(R.string.cat_general), "general", c.getString(R.string.search_engine)));
            out.add(deepPickEntry(R.drawable.ic_home, c.getString(R.string.homepage), c.getString(R.string.cat_general), "general", c.getString(R.string.homepage)));
            out.add(deepPickEntry(R.drawable.ic_tabcount, c.getString(R.string.restore_tabs), c.getString(R.string.cat_general), "general", c.getString(R.string.restore_tabs)));
            out.add(deepPickEntry(R.drawable.ic_close, c.getString(R.string.confirm_tab_close), c.getString(R.string.cat_general), "general", c.getString(R.string.confirm_tab_close)));
            out.add(deepPickEntry(R.drawable.ic_plus, c.getString(R.string.new_tab_background), c.getString(R.string.cat_general), "general", c.getString(R.string.new_tab_background)));

            out.add(deepPickEntry(R.drawable.ic_folder, c.getString(R.string.groups_position), c.getString(R.string.cat_tabs), "tabs", c.getString(R.string.groups_position)));
            out.add(deepPickEntry(R.drawable.ic_tabcount, c.getString(R.string.tab_view), c.getString(R.string.cat_tabs), "tabs", c.getString(R.string.tab_view)));
            out.add(deepPickEntry(R.drawable.ic_moon, "Sleep background tabs", c.getString(R.string.cat_tabs), "tabs", "Sleep background tabs"));

            out.add(deepPickEntry(R.drawable.ic_filter, c.getString(R.string.adblock_master), c.getString(R.string.cat_privacy), "privacy", c.getString(R.string.adblock_master)));
            out.add(entry(R.drawable.ic_script, c.getString(R.string.filter_lists), c.getString(R.string.cat_privacy),
                    () -> sink.launch(new Intent(c, FilterListsActivity.class))));
            out.add(deepPickEntry(R.drawable.ic_close, c.getString(R.string.popup_blocker), c.getString(R.string.cat_privacy), "privacy", c.getString(R.string.popup_blocker)));
            out.add(deepPickEntry(R.drawable.ic_shieldoff, c.getString(R.string.block_adult), c.getString(R.string.cat_privacy), "privacy", c.getString(R.string.block_adult)));
            out.add(deepPickEntry(R.drawable.ic_info, c.getString(R.string.do_not_track), c.getString(R.string.cat_privacy), "privacy", c.getString(R.string.do_not_track)));
            out.add(deepPickEntry(R.drawable.ic_delete, c.getString(R.string.clear_browsing_data), c.getString(R.string.cat_privacy), "privacy", c.getString(R.string.clear_browsing_data)));
            out.add(deepPickEntry(R.drawable.ic_power, c.getString(R.string.clear_on_exit), c.getString(R.string.cat_privacy), "privacy", c.getString(R.string.clear_on_exit)));
            out.add(deepPickEntry(R.drawable.ic_lock, "App lock", c.getString(R.string.cat_privacy), "privacy", "App lock"));

            out.add(deepPickEntry(R.drawable.ic_volume, c.getString(R.string.background_play), c.getString(R.string.cat_media), "media", c.getString(R.string.background_play)));
            out.add(deepPickEntry(R.drawable.ic_volume, c.getString(R.string.media_booster), c.getString(R.string.cat_media), "media", c.getString(R.string.media_booster)));
            out.add(deepPickEntry(R.drawable.ic_speak, c.getString(R.string.vocal_boost), c.getString(R.string.cat_media), "media", c.getString(R.string.vocal_boost)));
            out.add(deepPickEntry(R.drawable.ic_power, c.getString(R.string.background_survival), c.getString(R.string.cat_media), "media", c.getString(R.string.background_survival)));
            out.add(deepPickEntry(R.drawable.ic_volume, c.getString(R.string.max_volume), c.getString(R.string.cat_media), "media", c.getString(R.string.max_volume)));
            out.add(deepPickEntry(R.drawable.ic_arrow_up, "Auto picture-in-picture", c.getString(R.string.cat_media), "media", "Auto picture-in-picture"));

            out.add(deepPickEntry(R.drawable.ic_script, c.getString(R.string.scripts_enabled), c.getString(R.string.cat_scripts), "scripts", c.getString(R.string.scripts_enabled)));
            out.add(entry(R.drawable.ic_code, c.getString(R.string.userscripts), c.getString(R.string.cat_scripts),
                    () -> sink.launch(new Intent(c,
                            com.bolt.browser.scripts.UserscriptsActivity.class))));

            out.add(deepPickEntry(R.drawable.ic_mobile, c.getString(R.string.global_ua), c.getString(R.string.cat_advanced), "advanced", c.getString(R.string.global_ua)));
            out.add(deepPickEntry(R.drawable.ic_sun, c.getString(R.string.keep_screen_on), c.getString(R.string.cat_advanced), "advanced", c.getString(R.string.keep_screen_on)));
            out.add(deepPickEntry(R.drawable.ic_lock, "Passkey status", c.getString(R.string.cat_advanced), "advanced", "Passkey status"));
            out.add(deepPickEntry(R.drawable.ic_lock, "Stored passkeys", c.getString(R.string.cat_advanced), "advanced", "Stored passkeys"));
            out.add(deepPickEntry(R.drawable.ic_info, "Copy diagnostics", c.getString(R.string.cat_advanced), "advanced", "Copy diagnostics"));
            out.add(deepPickEntry(R.drawable.ic_fire, "Repair web engine", c.getString(R.string.cat_advanced), "advanced", "Repair web engine"));
            // v1.4.37-beta107 (P1.2) — THE VOICE MODELS: findable by "voice"
            out.add(entry(R.drawable.ic_mic, "Voice models", c.getString(R.string.cat_advanced),
                    () -> sink.deep("advanced", "voice_models")));
            // v1.4.37-beta106 (P1.2) — THE STORAGE BUDGET: one search opens the sheet
            out.add(entry(R.drawable.ic_dl_arch, "Storage budget", c.getString(R.string.cat_advanced),
                    () -> sink.deep("advanced", "storage_budget")));
            return out;
        }
    }

    private void deepPick(String cat, String pick) {
        Intent i = new Intent(this, SettingsItemsActivity.class);
        i.putExtra(DeepSettingsActivity.CAT, cat);
        if (pick != null && !pick.isEmpty()) i.putExtra("pick", pick);
        startActivity(i);
    }

    private List<Entry> index;

    /** v1.4.37-beta112 (P3) — the HOME sink: this screen's two surface-card
     *  doors answer with their own live switches (the search entries keep
     *  their one-tap toggles exactly as the old inline lambdas had them). */
    private final Sink homeSink = new Sink() {
        @Override public Context ctx() { return SettingsHomeActivity.this; }
        @Override public void launch(Intent i) { startActivity(i); }
        @Override public void satellite(Class<?> cls) {
            Ui.launchSatellite(SettingsHomeActivity.this, cls);
        }
        @Override public void deep(String cat, String pick) { deepPick(cat, pick); }
        @Override public void hint(String msg) { Fx.toast(SettingsHomeActivity.this, msg); }
        @Override public void surfaceCard(int card) {
            if (card == Sink.CARD_FULLSCREEN) { if (fsSwitch != null) fsSwitch.toggle(true); }
            else if (card == Sink.CARD_ADBLOCK) { if (adSwitch != null) adSwitch.toggle(true); }
        }
    };

    /** the full settings index — every row the app exposes, each pointing at
     *  the screen that owns it. Rows render from here for search results.
     *  v1.4.37-beta112 (P3): the body moved into the shared IndexBuild
     *  (buildIndexFor) so the quick-settings sheet searches the SAME list;
     *  this screen's own search behavior is unchanged. */
    private List<Entry> buildIndex() {
        return buildIndexFor(this, homeSink);
    }

    private void deepLink(String cat) {
        Intent i = new Intent(this, SettingsItemsActivity.class);
        i.putExtra(DeepSettingsActivity.CAT, cat);
        startActivity(i);
    }

    /** beta49: the search bar is BACK — wire the field, clear button, and
     *  results column exactly as the pre-beta48 landing did.
     *  v1.4.37-beta91 (P1) — THE SEARCH-PERF LAW: the index builds once
     *  (beta49's law) but the RENDER ran synchronously on every keystroke
     *  (a full lowercase scan + a fresh row inflation per key press — the
     *  typed-lag this round owns). The watcher now DEBOUNCES ~120 ms (fast
     *  typing collapses to one render per pause; clearing the field still
     *  clears instantly — the empty-query leg stays synchronous), the scan
     *  reads the Entry's PRECOMPUTED lowercase key (no per-keystroke
     *  allocation), and the results RECYCLE a bounded row pool (rebind,
     *  never re-inflate; the column caps at 12 rows + a "+N more"
     *  affordance). The index itself is untouched — every setting,
     *  subsetting and menu stays findable (the completeness law). */
    private void setupSearch() {
        results = findViewById(R.id.ll_sh_results);
        contentCards = findViewById(R.id.ll_sh_main);
        index = buildIndex();
        try {
            int phantoms = 0;
            for (Entry e : index) {
                if (e.cat != null && e.cat.equalsIgnoreCase("Interaction")
                        && !"interactions".equals(e.destCat)) phantoms++;
                if (e.destCat != null && e.destPick != null && e.destPick.isEmpty()) phantoms++;
            }
            com.bolt.browser.util.Diag.log(this,
                    "settings parity entries=" + index.size() + " phantoms=" + phantoms);
        } catch (Throwable ignored) {}
        final EditText et = findViewById(R.id.et_sh_search);
        searchClear = findViewById(R.id.btn_sh_search_clear);
        ImageView si = findViewById(R.id.iv_sh_search);
        if (si != null) si.setColorFilter(Fx.dim(this));
        if (et == null || results == null) return;
        et.addTextChangedListener(new android.text.TextWatcher() {
            public void afterTextChanged(android.text.Editable s) {
                final String q = s.toString();
                if (q.trim().isEmpty()) { renderSearch(q); return; }
                if (searchDebounce != null) uiHandler.removeCallbacks(searchDebounce);
                searchDebounce = () -> renderSearch(q);
                uiHandler.postDelayed(searchDebounce, 120);
            }
            public void beforeTextChanged(CharSequence a, int b, int c, int d) {}
            public void onTextChanged(CharSequence a, int b, int c, int d) {}
        });
        if (searchClear != null) searchClear.setOnClickListener(v -> et.setText(""));
    }

    /** rebuild the results column for a query (case-insensitive substring
     *  on title and category — the Entry's PRECOMPUTED lowercase key).
     *  v1.4.37-beta91 (P1) — THE RECYCLED COLUMN: rows come from the pool
     *  (rebind in place, never re-inflate), the column caps at
     *  SEARCH_ROW_CAP rows and names the rest ("+N more — keep typing to
     *  narrow"), and rows beyond the hit count go GONE (a recycled row can
     *  never leak a stale hit). */
    private void renderSearch(String q) {
        if (results == null || contentCards == null) return;
        if (searchClear != null) searchClear.setVisibility(
                q == null || q.isEmpty() ? android.view.View.GONE : android.view.View.VISIBLE);
        boolean active = q != null && !q.trim().isEmpty();
        contentCards.setVisibility(active ? android.view.View.GONE : android.view.View.VISIBLE);
        results.setVisibility(active ? android.view.View.VISIBLE : android.view.View.GONE);
        int shown = 0;
        int found = 0;
        if (active) {
            String ql = q.trim().toLowerCase();
            for (Entry e : index) {
                if (!e.key.contains(ql)) continue;
                found++;
                if (shown < SEARCH_ROW_CAP) { bindResultRow(shown, e); shown++; }
            }
        }
        for (int i = shown; i < rowPool.size(); i++) {
            rowPool.get(i).setVisibility(android.view.View.GONE);
        }
        if (!active) {
            if (moreRowCached != null) moreRowCached.setVisibility(android.view.View.GONE);
            if (emptyStateCached != null) emptyStateCached.setVisibility(android.view.View.GONE);
            return;
        }
        if (found == 0) {
            ensureEmptyState();
        } else {
            if (emptyStateCached != null) emptyStateCached.setVisibility(android.view.View.GONE);
            if (found > SEARCH_ROW_CAP) {
                TextView more = moreRow();
                more.setText("+" + (found - SEARCH_ROW_CAP) + " more — keep typing to narrow");
                more.setVisibility(android.view.View.VISIBLE);
            } else if (moreRowCached != null) {
                moreRowCached.setVisibility(android.view.View.GONE);
            }
        }
    }

    /** v1.4.37-beta91 (P1) — one pooled result row: created once per slot,
     *  REBOUND per query (icon, title, category, listener) — the row tree
     *  never re-inflates.
     *  v1.4.37-beta93 (P1) — THE CRASH FIX: the child views ride the row's
     *  keyed tags under APPLICATION ids (R.id.sh_pool_icon/title/cat —
     *  res/values/ids.xml). The beta91 pool keyed them by android.R.id.*:
     *  View.setTag(int, Object) throws IllegalArgumentException for a
     *  framework id ("The key must be an application-specific resource
     *  id"), so the very first bind crashed the browser on the first
     *  settings-search keystroke (the owner's stack). The pool law — no
     *  re-inflation — is unchanged. */
    private void bindResultRow(int slot, Entry e) {
        LinearLayout row;
        ImageView ic;
        TextView title;
        TextView cat;
        if (slot < rowPool.size()) {
            row = rowPool.get(slot);
            ic = (ImageView) row.getTag(R.id.sh_pool_icon);
            title = (TextView) row.getTag(R.id.sh_pool_title);
            cat = (TextView) row.getTag(R.id.sh_pool_cat);
        } else {
            row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(android.view.Gravity.CENTER_VERTICAL);
            // v1.4.37-beta91 (P5) — the search rows ride the font law +
            // the roomier horizontal padding too
            row.setPadding(Fx.dp(this, 16), Fx.dp(this, 10), Fx.dp(this, 16), Fx.dp(this, 10));
            row.setBackground(com.bolt.browser.util.Ui.rowBg(this));
            row.setClickable(true);
            ic = new ImageView(this);
            ic.setColorFilter(Fx.tint(this));
            com.bolt.browser.util.Ui.iconify(ic, false);
            row.addView(ic, new LinearLayout.LayoutParams(Fx.dp(this, 30), Fx.dp(this, 30)));
            LinearLayout col = new LinearLayout(this);
            col.setOrientation(LinearLayout.VERTICAL);
            title = new TextView(this);
            title.setTextSize(shFont(16));
            title.setTextColor(Fx.txt(this));
            col.addView(title, new LinearLayout.LayoutParams(-1, -2));
            cat = new TextView(this);
            cat.setTextSize(shFont(12));
            cat.setTextColor(Fx.dim(this));
            col.addView(cat, new LinearLayout.LayoutParams(-1, -2));
            row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
            LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
            rlp.bottomMargin = Fx.dp(this, 8);
            results.addView(row, rlp);
            row.setTag(R.id.sh_pool_icon, ic);
            row.setTag(R.id.sh_pool_title, title);
            row.setTag(R.id.sh_pool_cat, cat);
            rowPool.add(row);
        }
        ic.setImageResource(e.icon);
        title.setText(e.title);
        cat.setText(e.cat);
        row.setOnClickListener(v -> e.open.run());
        row.setVisibility(android.view.View.VISIBLE);
    }

    /** the capped column's "+N more" affordance — a capped column never
     *  silently hides hits; the count names exactly how many more exist. */
    private TextView moreRow() {
        if (moreRowCached == null) {
            moreRowCached = new TextView(this);
            moreRowCached.setTextSize(shFont(12));
            moreRowCached.setTextColor(Fx.dim(this));
            moreRowCached.setPadding(Fx.dp(this, 16), Fx.dp(this, 6),
                    Fx.dp(this, 16), Fx.dp(this, 4));
            results.addView(moreRowCached, new LinearLayout.LayoutParams(-1, -2));
        }
        return moreRowCached;
    }

    private void ensureEmptyState() {
        if (emptyStateCached == null) {
            emptyStateCached = com.bolt.browser.util.Ui.emptyState(this, R.drawable.ic_search,
                    getString(R.string.no_settings_found), null);
            results.addView(emptyStateCached, new LinearLayout.LayoutParams(-1, -2));
        }
        emptyStateCached.setVisibility(android.view.View.VISIBLE);
    }

    private void confirmExit() {
        // v1.4.37-beta115 (P3) — the stock message-AlertDialog retired onto
        // the house notice sheet (the audit: every confirm rides the same
        // sheet family, motion + press law included; a tap outside = No).
        String msg = getString(R.string.exit_warning);
        com.bolt.browser.util.Ui.noticeSheet(this, "Exit Bolt?", msg,
                getString(R.string.yes), this::exitNow);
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
