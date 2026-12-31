package com.bolt.browser.ui;

import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.ImageView;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;

import com.bolt.browser.R;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.HomeWallpaper;
import com.bolt.browser.util.Prefs;
import com.bolt.browser.util.AppIconSwitch;
import com.bolt.browser.util.QuickActions;
import com.bolt.browser.util.Ui;

/**
 * Appearance editor: skin (theme preset), light/dark MODE, accent palette,
 * interaction toggles, dark web, font size.
 *
 * v1.3.35 — the field report said "the different themes don't seem much
 * different and all of them don't have both a light and dark mode."
 * Everything here changed:
 *  - every skin has a LIGHT and a DARK variant; the Mode row (Light / Dark /
 *    Follow system) now applies to ALL skins, not just Classic
 *  - each skin has a SIGNATURE accent ("Auto" — the new default) so Aura
 *    reads violet-glass, Mono paper/ink, Origins sage, Pulse teal;
 *    "Wallpaper" pulls the real Material You color on API 31+
 *  - skin rows show a light+dark swatch pair so both variants are visible
 *    before switching
 *  - new Interaction section: pull-to-refresh + the settings bottom bar
 */
public class AppearanceActivity extends AppCompatActivity {

    private Prefs prefs;

    /** skin ids, names, one-line descriptions (strings in code: the app is
     * English-only by design — see translate_langs for in-page translation).
     * v1.4.37-beta6 (WIP 6 P1): VOLTAGE (id 5) is listed FIRST — the new
     * default skin — but the id mapping is explicit (SKIN_IDS), so the
     * display order never renumbers the stored pref. */
    private static final String[][] SKINS = {
            {"Zen", "Zen — warm neutrals, calm terracotta accent, the floating capsule"},
            {"Classic", "The original Bolt look — clean light, dark, or follow system"},
            {"Aura", "Violet glass — smoked indigo or frosted lilac, with real blur"},
            {"Mono", "Flat monochrome — paper & ink; sharp corners, bold icons"},
            {"Origins", "Warm and tactile — cream daylight or ember-brown dark"},
            {"Pulse", "Vibrant and expressive — electric teal on deep indigo"},
    };
    /** the SKIN ID each list row toggles (Voltage=5 first, then 0..4). */
    private static final int[] SKIN_IDS = {5, 0, 1, 2, 3, 4};
    /** preview swatches per skin: {lightBg, lightSurface, darkBg, darkSurface, accentDark, accentLight} */
    private static final int[][] SWATCHES = {
            // Zen (wip7 re-tune of the wip6 Voltage skin, id 5): #F6F5F2 warm
            // paper / #FFFFFF card over the #131315 warm obsidian canvas
            {0xFFF6F5F2, 0xFFFFFFFF, 0xFF131315, 0xFF1C1C1F, 0xFFE8846B, 0xFFD4644A},
            {0xFFFAFAFD, 0xFFFFFFFF, 0xFF0E0E13, 0xFF1A1A22, 0xFF3E8BFF, 0xFF3E8BFF},
            {0xFFF4F1FD, 0xFFF9F6FF, 0xFF0C0A1E, 0xFF161430, 0xFF9A7BFF, 0xFF7B5CFF},
            {0xFFFFFFFF, 0xFFFFFFFF, 0xFF000000, 0xFF0A0A0A, 0xFFEDEDED, 0xFF111111},
            {0xFFF0E9DB, 0xFFFAF5EA, 0xFF1B150E, 0xFF281F15, 0xFFF0A05A, 0xFFC96F4A},
            {0xFFF1EFFE, 0xFFFFFFFF, 0xFF131033, 0xFF201B4E, 0xFF00E5C0, 0xFF00A878},
    };

    /** v1.4.37-beta8 (P3) — THE MOTION CHOKE POINT: every internal open
     *  from this screen carries the global Animation-speed tier (Off snaps
     *  0/0, Fast/Slow override the pair, Normal rides the theme's 380ms
     *  XMLs — util/Motion). Covers every BaseListActivity screen (history,
     *  bookmarks, deep settings items, filter lists, downloads, offline
     *  pages, the authenticator). */
    @Override
    public void startActivity(android.content.Intent intent) {
        super.startActivity(intent);
        com.bolt.browser.util.Motion.applyActivityOpen(this);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        Fx.theme(this);
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_generic_list);
        prefs = Prefs.get(this);
        ((TextView) findViewById(R.id.tv_g_title)).setText(R.string.appearance);
        findViewById(R.id.btn_g_back).post(() ->
                ((android.widget.ImageButton) findViewById(R.id.btn_g_back)).setColorFilter(Fx.dim(this)));
        findViewById(R.id.btn_g_back).setOnClickListener(v -> finish());
        findViewById(R.id.rv_g).setVisibility(View.GONE);

        // v1.3.36 FIELD FIX ("I cannot scroll down in Appearance tab"): the
        // list used to be added straight into the root LinearLayout at
        // match_parent height — taller than the screen and unscrollable. It
        // now lives inside a fillViewport ScrollView carrying the remaining
        // space (the RecyclerView slot is GONE).
        LinearLayout list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        int p = Fx.dp(this, 18);
        list.setPadding(p, p, p, p + Fx.dp(this, 12));
        ScrollView scroller = new ScrollView(this);
        scroller.setFillViewport(true);
        scroller.setOverScrollMode(View.OVER_SCROLL_NEVER);
        scroller.addView(list, new LinearLayout.LayoutParams(-1, -2));
        ((android.view.ViewGroup) findViewById(R.id.btn_g_back).getParent().getParent())
                .addView(scroller, new LinearLayout.LayoutParams(-1, 0, 1f));

        // ---- Skin ----
        list.addView(section(getString(R.string.theme_style)));
        final View[] skinRows = new View[SKINS.length];
        for (int i = 0; i < SKINS.length; i++) {
            final int skinId = SKIN_IDS[i];
            skinRows[i] = skinRow(i);
            skinRows[i].setOnClickListener(v -> {
                if (prefs.skin() == skinId) return;
                prefs.set("skin", skinId);
                Fx.skinGen++;                  // long-lived screens recreate on resume
                recreate();                    // this screen re-themes immediately
            });
            list.addView(skinRows[i], rowLp());
        }

        // ---- Mode (applies to EVERY skin: light / dark / follow system) ----
        list.addView(section(getString(R.string.mode)));
        LinearLayout modes = new LinearLayout(this);
        String[] tn = getResources().getStringArray(R.array.theme_names);
        final TextView[] tchips = new TextView[3];
        for (int i = 0; i < 3; i++) {
            final int idx = i;
            tchips[i] = new TextView(this);
            tchips[i].setText(tn[i]);
            tchips[i].setGravity(Gravity.CENTER);
            tchips[i].setTextSize(14);
            tchips[i].setTypeface(Ui.medium());
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, Fx.dp(this, 40), 1f);
            lp.rightMargin = Fx.dp(this, 6);
            tchips[i].setLayoutParams(lp);
            tchips[i].setOnClickListener(v -> {
                prefs.set("theme", idx);
                // v1.4.37-beta27 (P2) — THE MASTER-SWITCH LAW: the global
                // mode flip re-aligns the web (an explicit webDark pin from
                // any earlier toggle must not outlive the master) and the
                // live sweep channel tells the browser to apply it to the
                // open pages the moment the user returns
                prefs.resetWebDarkOverride();
                Fx.webGen++;
                Fx.skinGen++;
                styleChips(tchips, idx);
                recreate();     // re-theme this screen with the new lightness
            });
            modes.addView(tchips[i]);
        }
        styleChips(tchips, prefs.i("theme", 1));
        list.addView(modes, new LinearLayout.LayoutParams(-1, -2));

        // ---- Accent: Auto (skin signature) / Wallpaper (31+) / fixed swatches ----
        list.addView(section(getString(R.string.accent_color)));
        LinearLayout acc = new LinearLayout(this);
        acc.setGravity(Gravity.CENTER_VERTICAL);

        // Auto dot — shows the CURRENT skin's signature
        acc.addView(accentDot(-1, Fx.skinAccent(prefs.skin(), prefs.isDark()),
                getString(R.string.accent_auto)), dotLp(0));
        // Wallpaper dot — real Material You on API 31+
        if (Build.VERSION.SDK_INT >= 31) {
            acc.addView(accentDot(-2, Fx.wallpaperAccent(this),
                    getString(R.string.accent_wallpaper)), dotLp(0));
        }
        // fixed swatches
        final int n = Fx.ACCENTS.length;
        for (int i = 0; i < n; i++) {
            acc.addView(accentDot(i, Fx.ACCENTS[i], null), dotLp(0));
        }
        list.addView(acc, new LinearLayout.LayoutParams(-1, -2));

        // ---- v1.4.37-beta8 (P4) — THE FOUR SEGREGATED GROUPS ----
        // Gemini's round §4A: button-style settings live in FOUR clearly
        // segregated groups (each a labeled section on this screen — the
        // surface sheet + the settings hub grid door into them):
        //   1. Buttons & bars — the toolbar buttons' own settings
        //   2. Surface & chrome — the chrome shell's look + placement
        //   3. Motion & feedback — every animation/gesture feel pref
        //   4. Start page & cards — the start page's own surface
        // The gesture rows came HOME from the hub's "Tabs & gestures"
        // section (the hub is a category grid now — §4B; the pref KEYS
        // are untouched, only the rows' home moved; the census gate pins
        // key equality).

        // v1.4.37-beta49 — Quick Settings moved HERE (was its own row on
        // the Settings landing; the field called it redundant there).
        list.addView(section("Quick Settings"));
        list.addView(rowWithChevron("Customize tiles",
                com.bolt.browser.util.QuickTiles.active(this).size()
                        + " tiles on the 3-bar sheet · tap to add, remove, reorder",
                "",
                v -> startActivity(new Intent(this, QuickTilesActivity.class))));

        // ---- Group 1: Buttons & bars ----
        list.addView(section("Buttons & bars"));
        // v1.3.38: the remapping UI is now a REAL SCREEN (QuickActionsActivity,
        // Kotlin) — one row per button, current action as a value chip,
        // one-tap remap — instead of the two nested sheets.
        list.addView(rowWithChevron(getString(R.string.long_press_actions),
                getString(R.string.long_press_actions_desc),
                QuickActions.label(this, prefs.lpAction("back",
                        QuickActions.defaultFor("back"))) + "…",
                v -> startActivity(new Intent(this, QuickActionsActivity.class))));
        // the fixed 5-slot bar, explained (hold any button for its
        // shortcut; the layout itself is intentionally NOT user-configurable
        // — one layout, zero drift, the beta6 de-dup law; hold THIS row for
        // the full story)
        LinearLayout barRow = new LinearLayout(this);
        barRow.setOrientation(LinearLayout.VERTICAL);
        barRow.setBackground(Fx.cardBg(this, 0));
        barRow.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14));
        TextView bt = new TextView(this);
        bt.setText("Bottom bar layout");
        bt.setTextSize(16);
        bt.setTextColor(Fx.txt(this));
        barRow.addView(bt, new LinearLayout.LayoutParams(-1, -2));
        TextView bs = new TextView(this);
        bs.setText("Back / Forward / Home / Tabs / Settings — the fixed five; hold any "
                + "button for its shortcut");
        bs.setTextSize(13);
        bs.setTextColor(Fx.dim(this));
        barRow.addView(bs, new LinearLayout.LayoutParams(-1, -2));
        com.bolt.browser.util.BoltHintPopup.attach(barRow, "Bottom bar layout",
                "The bottom bar reads Back, Forward, Home, the numbered Tabs button, and "
                        + "Settings. Hold any button to fire its long-press shortcut "
                        + "(remappable in Long-press actions). The layout stays fixed by "
                        + "design — one arrangement, nothing moves between updates.");
        list.addView(barRow);
        // v1.4.37-beta91 (P3) — OPEN MY GROUP FIRST (default ON): when the
        // tab you are reading sits inside a group, opening the tabs
        // switcher lands INSIDE that group's folder sheet (the folder you
        // are already in — zero extra taps); OFF opens the normal grid.
        list.addView(rowWithSwitch("Open my group first",
                "Opening the tabs switcher lands inside the folder sheet when the tab "
                        + "you're reading is in a group; off opens the normal grid",
                prefs.openGroupFirst(),
                on -> prefs.setOpenGroupFirst(on)));

        // ---- Group 2: Surface & chrome ----
        list.addView(section("Surface & chrome"));
        list.addView(rowWithSwitch(getString(R.string.url_bar_bottom),
                getString(R.string.url_bar_bottom_desc), prefs.urlBarBottom(),
                on -> {
                    prefs.set("urlBarBottom", on);
                    Fx.skinGen++;
                }));
        list.addView(rowWithSwitch(getString(R.string.hide_bars_scroll),
                getString(R.string.hide_bars_scroll_desc), prefs.b("hideBarsScroll", true),
                on -> prefs.set("hideBarsScroll", on)));
        // v1.4.37-beta24 (P3) — THE KEYBOARD-BAR ROW (the maintainer's
        // ask: "give an option in settings to toggle it either way" for
        // the keyboard hiding the bottom toolbar): default ON = the bar
        // hides while typing (more page on screen); OFF keeps the classic
        // docked toolbar above the keyboard.
        list.addView(rowWithSwitch("Hide the bar while typing",
                "The bottom toolbar hides while the keyboard is open — more of the "
                        + "page fits on screen; off keeps the toolbar docked above "
                        + "the keyboard",
                prefs.kbHideBar(),
                on -> prefs.setKbHideBar(on)));
        list.addView(rowWithSwitch(getString(R.string.fullscreen_mode),
                "Every Bolt bar and the status bar stay hidden — true edge-to-edge pages; "
                        + "the floating chevron button brings them back",
                com.bolt.browser.util.Fullscreen.on(this),
                on -> {
                    // skinGen stays (the reload-gate budget): edge-to-edge
                    // is a LAYOUT-level change — insets + bar geometry
                    prefs.set(com.bolt.browser.util.Fullscreen.PREF, on);
                    Fx.skinGen++;
                }));
        list.addView(rowWithSwitch("Use the notch area",
                "In fullscreen, stretch the page into the cutout band too",
                com.bolt.browser.util.Fullscreen.notch(this),
                on -> {
                    // skinGen stays (the reload-gate budget): the cutout
                    // band stretch is a LAYOUT-level change (window insets)
                    prefs.set(com.bolt.browser.util.Fullscreen.PREF_NOTCH, on);
                    Fx.skinGen++;
                }));
        list.addView(rowWithSwitch("Adaptive glass",
                "The glass bars detect whether the content under them is light or dark and "
                        + "tint themselves to match; off keeps the calm fixed glass",
                prefs.b("adaptiveGlass", true),
                on -> {
                    // v1.4.37-beta8 (P6d): NEVER the recreate channel —
                    // noteGlassLum reads this pref LIVE at every sample, so
                    // the browser re-drives it as a bar REPAINT on resume
                    // (the reload-gate law: skinGen is for layout-level
                    // changes only; this is a tint)
                    prefs.set("adaptiveGlass", on);
                }));

        // ---- Group 3: Motion & feedback ----
        list.addView(section("Motion & feedback"));
        // v1.4.37-beta8 (P3) — THE ANIMATION-SPEED ROW (the global Motion
        // tier: Off / Fast / Normal / Slow — every transition in the app)
        final LinearLayout[] animRow = new LinearLayout[1];
        animRow[0] = rowWithChevron("Animation speed",
                "Off, Fast, Normal or Slow — every transition and animation in the app "
                        + "scales with this",
                com.bolt.browser.util.Motion.label(this),
                v -> {
                    final String[] tiers = com.bolt.browser.util.Motion.labels();
                    int cur = com.bolt.browser.util.Motion.speed(this);
                    Ui.choiceSheet(this, "Animation speed", tiers, cur, w -> {
                        prefs.setAnimSpeed(w);
                        try {
                            ((TextView) animRow[0].getChildAt(1))
                                    .setText(com.bolt.browser.util.Motion.label(this));
                        } catch (Throwable ignored) { }
                    });
                });
        list.addView(animRow[0]);
        // v1.4.37-beta19 (P1) — THE TRANSITIONS ROW (the maintainer's ask:
        // "in appearance give the ability to choose from the different
        // transitions like the thanos snap disintegrate, default sliding
        // ones, fade etc."). ONE pref owns how every menu/sheet CLOSES and
        // how the scroll-hidden toolbars leave: Slide (the default —
        // today's exact behavior), Fade (the pixels stay put and fade),
        // Snap disintegrate (the TESTING tier — the thanos-snap dust;
        // the maintainer tests it this beta before confirming). Default
        // stays Slide so nothing changes for anyone who never opens it.
        final LinearLayout[] fxRow = new LinearLayout[1];
        fxRow[0] = rowWithChevron("Transitions",
                "How menus close and the scroll-hidden bars leave — Slide (default), "
                        + "Fade, or the experimental Snap disintegrate (testing this beta)",
                com.bolt.browser.util.TransitionFx.label(this,
                        com.bolt.browser.util.TransitionFx.style(this)),
                v -> {
                    final String[] styles = com.bolt.browser.util.TransitionFx.labels();
                    int cur = com.bolt.browser.util.TransitionFx.style(this);
                    Ui.choiceSheet(this, "Transitions", styles, cur, w -> {
                        prefs.set(com.bolt.browser.util.TransitionFx.PREF, w);
                        try {
                            ((TextView) fxRow[0].getChildAt(1))
                                    .setText(com.bolt.browser.util.TransitionFx
                                            .label(this, w));
                        } catch (Throwable ignored) { }
                    });
                });
        list.addView(fxRow[0]);
        list.addView(rowWithSwitch(getString(R.string.haptics),
                getString(R.string.haptics_desc), prefs.haptics(),
                on -> prefs.set("haptics", on)));
        list.addView(rowWithSwitch(getString(R.string.toolbar_swipe),
                getString(R.string.toolbar_swipe_desc), prefs.toolbarSwipe(),
                on -> prefs.set("toolbarSwipe", on)));
        list.addView(rowWithSwitch(getString(R.string.edge_swipe),
                getString(R.string.edge_swipe_desc), prefs.edgeNav(),
                on -> prefs.set("edgeNav", on)));
        list.addView(rowWithSwitch(getString(R.string.pull_to_refresh),
                getString(R.string.pull_to_refresh_desc), prefs.pullToRefresh(),
                on -> prefs.set("pullToRefresh", on)));
        // the pull-distance sensitivity (from the hub — the global pull length)
        final String[] pullDists = {"Near (60 dp)", "Normal (76 dp)", "Far (100 dp)"};
        final int[] pullVals = {60, 76, 100};
        int pdCur = prefs.i("ptrPullDp", 76);
        int pdIdx = 1;
        for (int i = 0; i < pullVals.length; i++) if (pullVals[i] == pdCur) pdIdx = i;
        final int pdIdxF = pdIdx;
        final LinearLayout[] pdRow = new LinearLayout[1];
        pdRow[0] = rowWithChevron("Pull distance",
                "How far the pull must travel before it refreshes",
                pullDists[pdIdxF],
                v -> Ui.choiceSheet(this, "Pull distance", pullDists, pdIdxF, w -> {
                    prefs.set("ptrPullDp", pullVals[w]);
                    try { ((TextView) pdRow[0].getChildAt(1)).setText(pullDists[w]); }
                    catch (Throwable ignored) { }
                }));
        list.addView(pdRow[0]);
        // v1.4.37-beta7 (P6) — THE LIGHTNING ROWS (the spec §7): the
        // animations toggle (default ON — power users can disable them) and
        // the SOUND toggle (default OFF — the pass is silent by default;
        // when on, tiny 10%-volume synthesized cues ride the FX, never
        // requesting audio focus, muted outside RINGER_MODE_NORMAL).
        list.addView(rowWithSwitch("Lightning animations",
                "The Ignition Strike on cold start, the Arc Warp on new tabs, the Static Collapse on exit",
                com.bolt.browser.util.LightningFx.enabled(this),
                on -> prefs.set("lightningFx", on)));
        list.addView(rowWithSwitch("Lightning sound effects",
                "Ultra-low-volume synthesized feedback with the lightning animations (silent in DND)",
                com.bolt.browser.util.LightningFx.Sfx.enabled(this),
                on -> prefs.set("uiSounds", on)));
        // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET's own switch: the
        // field-log round's instrument toggle (default OFF — the release
        // runs lean; ON re-arms the per-tap / per-nav measurement the
        // DevLog field reads ride: the touch-drop checks, the latency
        // probe, the frame sampler, the tail watcher, the loadslow
        // read). The functional legs (the dark probe, the media hook,
        // the keyboard-open repair) never rode the gate.
        list.addView(rowWithSwitch("Field diagnostics",
                "Measurement instrumentation for field-log rounds (tap checks, timing polls, frame sampling) — off for a leaner, faster release",
                prefs.diagInstrument(),
                on -> prefs.set("diagInstrument", on)));

        // ---- Start page (v1.3.37): the custom wallpaper ----
        list.addView(section(getString(R.string.start_page)));
        list.addView(rowWithChevron(getString(R.string.wallpaper),
                getString(R.string.wallpaper_desc),
                prefs.homeWallpaper() ? getString(R.string.wallpaper_adjust)
                        : getString(R.string.wallpaper_default),
                v -> showWallpaperSheet()));
        // v1.3.38 — the suggested-sites row moved OFF the home and lives here
        // (default off — the field report asked for it off the homepage;
        // on = the old behavior back).
        list.addView(rowWithSwitch("Suggested sites",
                "Chips of your most-visited sites under a sparse speed dial",
                prefs.b("suggestedSites", false),
                on -> {
                    prefs.set("suggestedSites", on);
                    Fx.homeGen++;   // v1.3.53: the home rebuilds — never a browser recreate (tab reloads)
                }));
        // v1.3.92 — THE HANDEDNESS OF THE PAGED GRID (the field spec:
        // "with option to customise right or left for left handed and
        // right handed person"). Off = the first page sits on the LEFT and
        // new pages extend rightward (the right-handed default); on = the
        // first page sits on the RIGHT and they extend leftward, so the
        // thumb that holds the phone reaches page one.
        list.addView(rowWithSwitch("Icon pages right-to-left",
                "Left-handed layout: the first page sits on the right and pages extend leftward",
                prefs.b("sdPagesRtl", false),
                on -> {
                    prefs.set("sdPagesRtl", on);
                    Fx.homeGen++;
                }));
        // v1.3.79 — THE CUSTOMIZABLE START LOGO: Bolt mark / blank / custom
        // image (long-pressing the logo on the home page opens the same
        // picker)
        list.addView(rowWithChevron(getString(R.string.home_logo),
                "The mark above the search bar — pick another look or go blank",
                new String[]{"Bolt mark", "Blank", "Custom image"}[Math.max(0, Math.min(2,
                        prefs.homeLogo() == 2 ? 2 : prefs.homeLogo()))],
                v -> showHomeLogoOptions()));

        // ---- App icon (v1.3.79) ----
        list.addView(section(getString(R.string.app_icon)));
        list.addView(rowWithChevron(getString(R.string.app_icon),
                "The launcher icon — a few colorways; links and the running app are untouched",
                AppIconSwitch.NAMES[Math.max(0, Math.min(AppIconSwitch.NAMES.length - 1,
                        prefs.appIcon()))],
                v -> showAppIconOptions()));

        // ---- Darken websites ----
        list.addView(section(getString(R.string.dark_web_pages)));
        LinearLayout dwRow = rowWithSwitch(getString(R.string.dark_web_pages),
                getString(R.string.dark_web_desc), prefs.webDark(),
                on -> {
                    prefs.set("webDark", on);
                    // v1.4.37-beta39 (P1) - the explicit-choice marker (one
                    // of the ONLY two webDark write sites; the skin/mode
                    // toggles never write it - the never-write law)
                    prefs.pinWebDarkChoice();
                    // v1.4.37-beta27 (P2) — the LIVE channel: the browser
                    // sweeps every live tab on resume (the old write-only
                    // row left every open page on its old mode until a
                    // manual refresh)
                    Fx.webGen++;
                });
        list.addView(dwRow);
        // v1.4.37-beta114 (zai-B, the owner's additional ask) — THE
        // HOLD-ELEMENTS TOGGLE: "add the option turn off hold elements for
        // dark fixes with default being turned off as keeping it on it
        // interferes when I try to copy texts, instead of the text being
        // selected I get the pop up for dark fixes." Default OFF — the
        // long-press returns to the native text-selection path; turning it
        // on re-arms BOTH hold doors (the bare-element picker + the link
        // sheet's dark row). The site menu's dark-fixes editor is always
        // available (it is not hold-triggered).
        LinearLayout holdRow = rowWithSwitch("Hold for dark fixes",
                "Long-press a page element to pick its dark verdict — off keeps long-press free for text selection",
                prefs.b("darkFixHold", false),
                on -> prefs.set("darkFixHold", on));
        list.addView(holdRow);
        // v1.3.40 — PER-SITE DARK EXCEPTIONS MANAGER (round-4 #12): the
        // page-menu chip's backlog, one screen with bulk toggle + reset.
        LinearLayout exRow = new LinearLayout(this);
        exRow.setOrientation(LinearLayout.HORIZONTAL);
        exRow.setGravity(Gravity.CENTER_VERTICAL);
        exRow.setBackground(Fx.cardBg(this, 0));
        exRow.setPadding(Fx.dp(this, 16), Fx.dp(this, 13), Fx.dp(this, 16), Fx.dp(this, 13));
        LinearLayout.LayoutParams exLp = new LinearLayout.LayoutParams(-1, -2);
        exLp.topMargin = Fx.dp(this, 4);
        exRow.setLayoutParams(exLp);
        LinearLayout exCol = new LinearLayout(this);
        exCol.setOrientation(LinearLayout.VERTICAL);
        TextView exT = new TextView(this);
        exT.setText("Per-site dark overrides");
        exT.setTextSize(16);
        exT.setTextColor(Fx.txt(this));
        exCol.addView(exT, new LinearLayout.LayoutParams(-1, -2));
        TextView exS = new TextView(this);
        int exN = com.bolt.browser.ui.SiteDarkActivity.count(this);
        exS.setText(exN == 0 ? "Manage the sites you forced dark/light from the page menu"
                : exN + " site" + (exN == 1 ? "" : "s") + " with an override — bulk toggle & reset");
        exS.setTextSize(13);
        exS.setTextColor(Fx.dim(this));
        exCol.addView(exS, new LinearLayout.LayoutParams(-1, -2));
        exRow.addView(exCol, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView exBadge = new TextView(this);
        if (exN > 0) {
            exBadge.setText(String.valueOf(exN));
            exBadge.setTextColor(Fx.accentText(this));
            exBadge.setTextSize(13);
            exBadge.setTypeface(com.bolt.browser.util.Ui.medium());
            exRow.addView(exBadge, new LinearLayout.LayoutParams(-2, -2));
        }
        ImageView exChev = new ImageView(this);
        exChev.setImageResource(R.drawable.ic_chevron);
        exChev.setColorFilter(Fx.dim(this));
        LinearLayout.LayoutParams chLp = new LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18));
        chLp.leftMargin = Fx.dp(this, 6);
        exRow.addView(exChev, chLp);
        exRow.setOnClickListener(v ->
                com.bolt.browser.ui.SiteDarkActivity.launch(this));
        list.addView(exRow);
        // v1.4.37-beta83 (P3) — THE PER-SITE DESKTOP MANAGER ROW (the
        // task book's own gap: the overrides existed with no screen —
        // the SiteDark row's own shape, one store key over)
        LinearLayout dxRow = new LinearLayout(this);
        dxRow.setOrientation(LinearLayout.HORIZONTAL);
        dxRow.setGravity(Gravity.CENTER_VERTICAL);
        dxRow.setBackground(Fx.cardBg(this, 0));
        dxRow.setPadding(Fx.dp(this, 16), Fx.dp(this, 13), Fx.dp(this, 16), Fx.dp(this, 13));
        LinearLayout.LayoutParams dxLp = new LinearLayout.LayoutParams(-1, -2);
        dxLp.topMargin = Fx.dp(this, 4);
        dxRow.setLayoutParams(dxLp);
        LinearLayout dxCol = new LinearLayout(this);
        dxCol.setOrientation(LinearLayout.VERTICAL);
        TextView dxT = new TextView(this);
        dxT.setText("Desktop sites");
        dxT.setTextSize(16);
        dxT.setTextColor(Fx.txt(this));
        dxCol.addView(dxT, new LinearLayout.LayoutParams(-1, -2));
        TextView dxS = new TextView(this);
        int dxN = com.bolt.browser.ui.SiteDesktopActivity.count(this);
        dxS.setText(dxN == 0 ? "Manage the sites you asked for the desktop version"
                : dxN + " site" + (dxN == 1 ? "" : "s") + " with an override — bulk toggle & reset");
        dxS.setTextSize(13);
        dxS.setTextColor(Fx.dim(this));
        dxCol.addView(dxS, new LinearLayout.LayoutParams(-1, -2));
        dxRow.addView(dxCol, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView dxBadge = new TextView(this);
        if (dxN > 0) {
            dxBadge.setText(String.valueOf(dxN));
            dxBadge.setTextColor(Fx.accentText(this));
            dxBadge.setTextSize(13);
            dxBadge.setTypeface(com.bolt.browser.util.Ui.medium());
            dxRow.addView(dxBadge, new LinearLayout.LayoutParams(-2, -2));
        }
        ImageView dxChev = new ImageView(this);
        dxChev.setImageResource(R.drawable.ic_chevron);
        dxChev.setColorFilter(Fx.dim(this));
        LinearLayout.LayoutParams dxChLp = new LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18));
        dxChLp.leftMargin = Fx.dp(this, 6);
        dxRow.addView(dxChev, dxChLp);
        dxRow.setOnClickListener(v ->
                com.bolt.browser.ui.SiteDesktopActivity.launch(this));
        com.bolt.browser.util.PressFx.attach(dxRow);
        list.addView(dxRow);
        // v1.4.37-beta72 (T1) — THE ENGINE CHOICE (the promotion): the
        // owner's E2 device read validated the native paint (Bolt
        // 33.13 s vs Via 29.87 s — near parity, cricinfo FASTER; the
        // E1 filter engine was the ~15 s culprit), so NATIVE is the
        // DEFAULT. v1.4.37-beta85 (the merge, dec 5): feat's separate
        // "Dark Reader style (beta)" switch row FOLDS INTO this ONE row —
        // the two-choice engine law: Native (DEFAULT — Chromium darkens
        // pages itself, verdict-gated: a new native-dark site briefly
        // double-darkens once then heals; zero JS, zero settle tail) /
        // "Dark Reader style" (classic E1 + feat's Dark Reader
        // filter-mode sheet — the fallback the owner reaches in one tap;
        // darkEngineE2=false AND darkReaderStyle=true, always as the
        // pair, so the two prefs can never contradict). ONE tap cycles
        // the two states; the flip live-sweeps the tabs (webGen); the
        // toggle diag + the per-host 'dark e2' line keep riding. The
        // darkEngineE2 default (true) stays untouched.
        final TextView e2Val = new TextView(this);
        e2Val.setTextColor(Fx.accentText(this));
        e2Val.setTextSize(13);
        e2Val.setTypeface(com.bolt.browser.util.Ui.medium());
        e2Val.setMaxLines(1);
        e2Val.setText(prefs.darkEngineE2() ? "Native" : "Dark Reader style");
        LinearLayout e2Row = new LinearLayout(this);
        e2Row.setOrientation(LinearLayout.HORIZONTAL);
        e2Row.setGravity(Gravity.CENTER_VERTICAL);
        e2Row.setBackground(Fx.cardBg(this, 0));
        e2Row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14));
        LinearLayout.LayoutParams e2lp = new LinearLayout.LayoutParams(-1, -2);
        e2lp.topMargin = Fx.dp(this, 4);
        e2Row.setLayoutParams(e2lp);
        LinearLayout e2col = new LinearLayout(this);
        e2col.setOrientation(LinearLayout.VERTICAL);
        TextView e2t = new TextView(this);
        e2t.setText("Dark engine");
        e2t.setTextSize(16);
        e2t.setTextColor(Fx.txt(this));
        e2col.addView(e2t, new LinearLayout.LayoutParams(-1, -2));
        TextView e2s = new TextView(this);
        e2s.setText("Native (default): the browser engine darkens pages "
                + "itself — the ~15 s load win. A new dark site briefly "
                + "double-darkens once, then heals (the verdict learns). "
                + "Dark Reader style: the classic filter engine wearing "
                + "the Dark Reader filter-mode sheet. Tap to switch");
        e2s.setTextSize(13);
        e2s.setTextColor(Fx.dim(this));
        e2col.addView(e2s, new LinearLayout.LayoutParams(-1, -2));
        e2Row.addView(e2col, new LinearLayout.LayoutParams(0, -2, 1f));
        e2Row.addView(e2Val, new LinearLayout.LayoutParams(-2, -2));
        e2Row.setOnClickListener(v -> {
            try {
                boolean nativeOn = !prefs.darkEngineE2();
                // the PAIR law (dec 5): Native = E2 on + DR off;
                // Dark Reader style = E2 off + DR on — one row, one
                // state machine, two prefs that can never contradict.
                prefs.set("darkEngineE2", nativeOn);
                prefs.set("darkReaderStyle", !nativeOn);
                e2Val.setText(nativeOn ? "Native" : "Dark Reader style");
                try {
                    com.bolt.browser.util.Diag.log(this,
                            "dark engine engine=" + (nativeOn ? "native"
                                    : "darkreader"));
                } catch (Throwable ignored) {}
                // the LIVE channel: the resume sweep strips E1's paint
                // + re-asserts the allowed bit + re-arms the payloads
                Fx.webGen++;
            } catch (Throwable ignored) {}
        });
        list.addView(e2Row);

        // ---- Font size ----
        list.addView(section(getString(R.string.font_size)));
        final TextView fsVal = new TextView(this);
        fsVal.setText(prefs.fontSize() + "%");
        fsVal.setTextColor(Fx.accentText(this));
        fsVal.setGravity(Gravity.CENTER);
        list.addView(fsVal, new LinearLayout.LayoutParams(-1, -2));
        SeekBar sb = new SeekBar(this);
        sb.setMax(60);
        sb.setProgress(prefs.fontSize() - 80);
        sb.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar s, int pr, boolean fromUser) {
                fsVal.setText((80 + pr) + "%");
                prefs.set("fontSize", 80 + pr);
                // v1.4.37-beta27 (P2) — the LIVE channel: open tabs re-apply
                // the text zoom on resume (the old row left every open
                // page at the old size until a manual refresh)
                Fx.webGen++;
            }
            @Override public void onStartTrackingTouch(SeekBar s) {}
            @Override public void onStopTrackingTouch(SeekBar s) {}
        });
        list.addView(sb, new LinearLayout.LayoutParams(-1, -2));

        // v1.4.37-beta18 (P2) — THE SETTINGS-FONT FAMILY (the maintainer's
        // ask: "maybe the font in deep settings could benefit from half
        // point font size increase. Make an option in appearance to adjust
        // fonts for site and browser settings separately"). The WEB font
        // slider above stays the page-scale it always was; the two rows
        // below own the SETTINGS typography — one offset for the BROWSER
        // settings (the deep tree + its sub-screens), one for the SITE
        // settings (the per-site sheet). Default 15.5sp = the +0.5 bump;
        // a five-step picker (14 / 15 / 15.5 / 16.5 / 17.5sp).
        list.addView(section("Settings fonts"));
        list.addView(settingsFontRow("Browser settings font",
                "Every row in the deep settings tree and its sub-screens.",
                prefs.fontBoostBrowser(), "fontBoostBrowser"));
        list.addView(settingsFontRow("Site settings font",
                "The rows on the per-site sheet (top-left site button).",
                prefs.fontBoostSite(), "fontBoostSite"));

        // v1.4.37-beta83 (P0) — THE UNIVERSAL PRESS RESTORE: the whole
        // Appearance column (every switch row, chevron row, chip and the
        // two per-site manager rows) gets the observe-only press observer
        // (rows here are click-only — no house touch listener is clobbered)
        try {
            com.bolt.browser.util.PressFx.attachTree(
                    findViewById(android.R.id.content));
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta18 (P2) — one SETTINGS-FONT row: title + sub + the
     *  live size chip; the tap opens the shared five-step picker
     *  (-10 / 0 / 5 / 15 / 25 tenths of an sp over the old 15sp base —
     *  14 / 15 / 15.5 / 16.5 / 17.5sp rendered). [prefKey] picks the
     *  surface the write lands on ("fontBoostBrowser"/"fontBoostSite"). */
    private LinearLayout settingsFontRow(String title, String sub,
            int curTenths, final String prefKey) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setBackground(Fx.cardBg(this, 0));
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 13), Fx.dp(this, 16), Fx.dp(this, 13));
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextSize(16);
        t.setTextColor(Fx.txt(this));
        col.addView(t, new LinearLayout.LayoutParams(-1, -2));
        TextView s = new TextView(this);
        s.setText(sub);
        s.setTextSize(13);
        s.setTextColor(Fx.dim(this));
        col.addView(s, new LinearLayout.LayoutParams(-1, -2));
        row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView chip = new TextView(this);
        chip.setText((15f + curTenths / 10f) + " sp");
        chip.setTextColor(Fx.accentText(this));
        chip.setTextSize(13);
        chip.setTypeface(com.bolt.browser.util.Ui.medium());
        row.addView(chip, new LinearLayout.LayoutParams(-2, -2));
        ImageView chev = new ImageView(this);
        chev.setImageResource(R.drawable.ic_chevron);
        chev.setColorFilter(Fx.dim(this));
        LinearLayout.LayoutParams chLp = new LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18));
        chLp.leftMargin = Fx.dp(this, 6);
        row.addView(chev, chLp);
        row.setOnClickListener(v -> {
            Ui.tap(v);
            final int[] vals = { -10, 0, 5, 15, 25 };
            String[] labels = new String[vals.length];
            int sel = 0;
            for (int i = 0; i < vals.length; i++) {
                labels[i] = (15f + vals[i] / 10f) + " sp"
                        + (vals[i] == 5 ? "  ·  default" : "");
                if (vals[i] == curTenths) sel = i;
            }
            com.bolt.browser.util.Ui.choiceSheet(this, title, labels, sel, pick -> {
                int v10 = vals[Math.max(0, Math.min(vals.length - 1, pick))];
                if ("fontBoostBrowser".equals(prefKey)) prefs.setFontBoostBrowser(v10);
                else prefs.setFontBoostSite(v10);
                chip.setText((15f + v10 / 10f) + " sp");
            });
        });
        return row;
    }

    // ---------------------------------------------------------------- accent dots

    /** one accent choice: a colored dot (+ optional tiny caption). value is
     *  -1 Auto / -2 Wallpaper / >=0 a fixed swatch; marks the active pick
     *  with a contrast-aware ring (the old white ring was invisible on light
     *  backgrounds). */
    private View accentDot(final int value, int color, String caption) {
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.CENTER_HORIZONTAL);

        View dot = new View(this);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL);
        g.setColor(color);
        boolean active = prefs.accentIndex() == value;
        if (active) g.setStroke(Fx.dp(this, 3), Fx.txt(this));
        else g.setStroke(Math.max(1, Fx.dp(this, 1)), 0x33888888);
        dot.setBackground(g);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(Fx.dp(this, 40), Fx.dp(this, 40));
        dlp.gravity = Gravity.CENTER_HORIZONTAL;
        col.addView(dot, dlp);

        if (caption != null) {
            TextView t = new TextView(this);
            t.setText(caption);
            t.setTextSize(11);
            t.setTextColor(Fx.dim(this));
            t.setGravity(Gravity.CENTER);
            LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(
                    Fx.dp(this, 58), -2);
            tlp.topMargin = Fx.dp(this, 3);
            col.addView(t, tlp);
        } else {
            // keep rows aligned with the captioned dots
            View sp = new View(this);
            LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(1, Fx.dp(this, 17));
            col.addView(sp, slp);
        }

        col.setOnClickListener(v -> {
            prefs.set("accent", value);
            Fx.skinGen++;
            recreate();     // re-accent the whole screen
        });
        return col;
    }

    private LinearLayout.LayoutParams dotLp(int unused) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
        lp.rightMargin = Fx.dp(this, 10);
        return lp;
    }

    // ---------------------------------------------------------------- skin rows

    /** one selectable skin preset row: name + description + light&dark
     *  preview swatches + the active marker */
    private View skinRow(int idx) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        int ph = Fx.dp(this, 14), pv = Fx.dp(this, 12);
        row.setPadding(ph, pv, ph, pv);

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(this);
        t.setText(SKINS[idx][0]);
        t.setTextSize(16);
        t.setTypeface(Ui.medium());
        t.setTextColor(Fx.txt(this));
        col.addView(t, new LinearLayout.LayoutParams(-1, -2));
        TextView s = new TextView(this);
        s.setText(SKINS[idx][1]);
        s.setTextSize(13);
        s.setTextColor(Fx.dim(this));
        col.addView(s, new LinearLayout.LayoutParams(-1, -2));
        row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));

        // preview swatches: light pair, divider, dark pair, accent dot —
        // both variants visible at a glance
        LinearLayout sw = new LinearLayout(this);
        sw.setOrientation(LinearLayout.HORIZONTAL);
        sw.setGravity(Gravity.CENTER_VERTICAL);
        int[] sc = SWATCHES[idx];
        int[] colors = {sc[0], sc[1], sc[4], sc[2], sc[3], sc[5]};
        for (int i = 0; i < colors.length; i++) {
            if (i == 3) {  // thin divider between the light and dark halves
                View d = new View(this);
                GradientDrawable dg = new GradientDrawable();
                dg.setColor(0x00000000);
                d.setBackground(dg);
                LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(
                        Fx.dp(this, 4), Fx.dp(this, 1));
                dlp.leftMargin = Fx.dp(this, 3);
                dlp.rightMargin = Fx.dp(this, 3);
                sw.addView(d, dlp);
                continue;
            }
            View dot = new View(this);
            GradientDrawable g = new GradientDrawable();
            g.setShape(GradientDrawable.OVAL);
            g.setColor(colors[i]);
            g.setStroke(Math.max(1, Fx.dp(this, 1)), 0x33888888);
            dot.setBackground(g);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(Fx.dp(this, 13), Fx.dp(this, 13));
            lp.leftMargin = Fx.dp(this, 3);
            sw.addView(dot, lp);
        }
        row.addView(sw, new LinearLayout.LayoutParams(-2, -2));

        // active marker
        ImageView mark = new ImageView(this);
        mark.setImageResource(R.drawable.ic_check);
        // WIP 6: compare by the row's SKIN_ID (Voltage=5 first) — never the
        // list position (the beta6 reorder would otherwise mis-mark).
        mark.setColorFilter(prefs.skin() == SKIN_IDS[idx] ? Fx.accentText(this) : 0x00000000);
        LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(Fx.dp(this, 20), Fx.dp(this, 20));
        mlp.leftMargin = Fx.dp(this, 10);
        row.addView(mark, mlp);

        styleSkinRow(row, idx);
        return row;
    }

    /** the card treatment + active state of a skin row */
    private void styleSkinRow(View row, int idx) {
        row.setBackground(Fx.cardBg(this, 0));   // v1.3.35: per-skin radius
        float active = prefs.skin() == SKIN_IDS[idx] ? 1f : 0.72f;
        row.setAlpha(active);
    }

    private LinearLayout.LayoutParams rowLp() {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = Fx.dp(this, 6);
        return lp;
    }

    private void styleChips(TextView[] chips, int active) {
        for (int i = 0; i < chips.length; i++) {
            boolean on = i == active;
            GradientDrawable g = new GradientDrawable();
            g.setCornerRadius(Fx.dp(this, 999));
            if (on) {
                g.setColor(Fx.accent(this));
                chips[i].setTextColor(Fx.onAccent(this));
            } else {
                g.setColor(Fx.surface2(this));
                chips[i].setTextColor(Fx.txt(this));
            }
            chips[i].setBackground(g);
        }
    }

    /** v1.3.79 — start-logo options (mirrors BrowserActivity's picker). */
    private void showHomeLogoOptions() {
        Ui.choiceSheet(this, getString(R.string.home_logo),
                new String[]{getString(R.string.home_logo_default),
                        getString(R.string.home_logo_blank),
                        getString(R.string.home_logo_custom)},
                -1, idx -> {
                    if (idx == 2) {
                        try {
                            Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                            i.addCategory(Intent.CATEGORY_OPENABLE);
                            i.setType("image/*");
                            startActivityForResult(Intent.createChooser(i,
                                    getString(R.string.home_logo)), 1013);
                            return;
                        } catch (Throwable t) {
                            Fx.toast(this, getString(R.string.wallpaper_pick_failed));
                        }
                    }
                    prefs.setHomeLogo(idx);
                    Fx.homeGen++;
                });
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == 1013 && resultCode == RESULT_OK
                && data != null && data.getData() != null) {
            // decode + persist on a worker, then flip the pref + rebuild
            final android.net.Uri uri = data.getData();
            new Thread(() -> {
                boolean ok = false;
                try {
                    android.graphics.Bitmap bmp = android.graphics.BitmapFactory.decodeStream(
                            getContentResolver().openInputStream(uri));
                    if (bmp != null) {
                        int longE = Math.max(bmp.getWidth(), bmp.getHeight());
                        if (longE > 512) {
                            float sc = 512f / longE;
                            android.graphics.Bitmap sm = android.graphics.Bitmap.createScaledBitmap(bmp,
                                    Math.round(bmp.getWidth() * sc), Math.round(bmp.getHeight() * sc), true);
                            if (sm != bmp) bmp.recycle();
                            bmp = sm;
                        }
                        java.io.FileOutputStream fo = new java.io.FileOutputStream(prefs.homeLogoFile());
                        bmp.compress(android.graphics.Bitmap.CompressFormat.PNG, 92, fo);
                        try { fo.close(); } catch (Throwable ignored) {}
                        bmp.recycle();
                        ok = prefs.homeLogoFile().length() > 0;
                    }
                } catch (Throwable ignored) {}
                final boolean saved = ok;
                runOnUiThread(() -> {
                    if (saved) { prefs.setHomeLogo(2); Fx.homeGen++; }
                    else Fx.toast(this, getString(R.string.wallpaper_pick_failed));
                });
            }, "bolt-logo").start();
        }
    
        if (requestCode == 1013 && resultCode == RESULT_OK
                && data != null && data.getData() != null) {
            // v1.3.79 — the custom home logo landed (showHomeLogoOptions)
            final android.net.Uri uri = data.getData();
            new Thread(() -> {
                boolean ok = false;
                try {
                    android.graphics.Bitmap bmp = android.graphics.BitmapFactory.decodeStream(
                            getContentResolver().openInputStream(uri));
                    if (bmp != null) {
                        int longE = Math.max(bmp.getWidth(), bmp.getHeight());
                        if (longE > 512) {
                            float sc = 512f / longE;
                            android.graphics.Bitmap sm = android.graphics.Bitmap.createScaledBitmap(bmp,
                                    Math.round(bmp.getWidth() * sc), Math.round(bmp.getHeight() * sc), true);
                            if (sm != bmp) bmp.recycle();
                            bmp = sm;
                        }
                        java.io.FileOutputStream fo = new java.io.FileOutputStream(prefs.homeLogoFile());
                        bmp.compress(android.graphics.Bitmap.CompressFormat.PNG, 92, fo);
                        try { fo.close(); } catch (Throwable ignored) {}
                        bmp.recycle();
                        ok = prefs.homeLogoFile().length() > 0;
                    }
                } catch (Throwable ignored) {}
                final boolean saved = ok;
                runOnUiThread(() -> {
                    if (saved) { prefs.setHomeLogo(2); Fx.homeGen++; }
                    else Fx.toast(AppearanceActivity.this, getString(R.string.wallpaper_pick_failed));
                });
            }, "bolt-logo").start();
        }}

    /** Side-by-side gallery for all five selectable launcher identities. */
    private void showAppIconOptions() {
        final int selected = Math.max(0, Math.min(AppIconSwitch.COUNT - 1, prefs.appIcon()));
        final String[] labels = {"Bolt", "Pika", "Wizard", "Frost", "Neon"};
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        LinearLayout body = Ui.sheetBody(this);
        TextView title = new TextView(this);
        title.setText(getString(R.string.app_icon));
        title.setTextSize(18);
        title.setTypeface(Ui.medium());
        title.setTextColor(Fx.txt(this));
        title.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 4));
        body.addView(title, new LinearLayout.LayoutParams(-1, -2));
        TextView hint = new TextView(this);
        hint.setText("Compare all five designs side by side — swipe to see the full row.");
        hint.setTextSize(12);
        hint.setTextColor(Fx.dim(this));
        hint.setPadding(Fx.dp(this, 4), 0, Fx.dp(this, 4), Fx.dp(this, 12));
        body.addView(hint, new LinearLayout.LayoutParams(-1, -2));
        HorizontalScrollView scroller = new HorizontalScrollView(this);
        scroller.setHorizontalScrollBarEnabled(false);
        scroller.setFillViewport(true);
        scroller.setOverScrollMode(View.OVER_SCROLL_NEVER);
        scroller.setClipToPadding(false);
        LinearLayout gallery = new LinearLayout(this);
        gallery.setOrientation(LinearLayout.HORIZONTAL);
        gallery.setGravity(Gravity.CENTER);
        // beta50 — fit all five identities inside the content width so the
        // default look is a centered row with no half-cut logo (the old
        // fixed 62dp cards + 3dp margins overran a 360dp field and sliced
        // the end tile).
        final int galleryN = AppIconSwitch.COUNT;
        final int galleryGap = Fx.dp(this, 6);
        final int galleryAvail = getResources().getDisplayMetrics().widthPixels
                - Fx.dp(this, 18) * 2;
        final int galleryCardW = Math.max(Fx.dp(this, 48),
                Math.min(Fx.dp(this, 62),
                        (galleryAvail - galleryGap * galleryN) / galleryN));
        for (int i = 0; i < AppIconSwitch.COUNT; i++) {
            final int idx = i;
            final boolean active = idx == selected;
            LinearLayout card = new LinearLayout(this);
            card.setOrientation(LinearLayout.VERTICAL);
            card.setGravity(Gravity.CENTER);
            card.setPadding(Fx.dp(this, 3), Fx.dp(this, 6), Fx.dp(this, 3), Fx.dp(this, 5));
            GradientDrawable bg = new GradientDrawable();
            bg.setCornerRadius(Fx.dp(this, 14));
            bg.setColor(Fx.surface2(this));
            bg.setStroke(Math.max(1, Fx.dp(this, 1)), active ? Fx.accent(this) : Fx.outline(this));
            card.setBackground(bg);
            ImageView icon = new ImageView(this);
            icon.setImageResource(AppIconSwitch.iconResource(idx));
            icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            card.addView(icon, new LinearLayout.LayoutParams(Fx.dp(this, 48), Fx.dp(this, 48)));
            TextView name = new TextView(this);
            name.setText(labels[idx]);
            name.setTextSize(10);
            name.setTypeface(Ui.medium());
            name.setTextColor(active ? Fx.accent(this) : Fx.txt(this));
            name.setGravity(Gravity.CENTER);
            name.setSingleLine(true);
            card.addView(name, new LinearLayout.LayoutParams(-1, -2));
            TextView state = new TextView(this);
            state.setText(active ? "Selected" : " ");
            state.setTextSize(8);
            state.setTypeface(Ui.medium());
            state.setTextColor(Fx.accent(this));
            state.setGravity(Gravity.CENTER);
            card.addView(state, new LinearLayout.LayoutParams(-1, -2));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(galleryCardW, Fx.dp(this, 100));
            lp.setMargins(galleryGap / 2, 0, galleryGap / 2, 0);
            gallery.addView(card, lp);
            card.setContentDescription(labels[idx] + (active ? ", selected" : ""));
            card.setOnClickListener(v -> {
                Ui.tap(v);
                boolean changed = idx != prefs.appIcon();
                if (changed) {
                    AppIconSwitch.apply(this, idx);
                    prefs.setAppIcon(idx);
                    Fx.homeGen++;
                    Fx.toast(this, "Icon changed — if the launcher is slow to refresh, restart it");
                }
                try { com.bolt.browser.util.TransitionFx.dismissSheet(sheet[0]); } catch (Throwable ignored) {}
                if (changed) {
                    // The selected theme's original AI Studio full-screen effect follows the sheet exit.
                    getWindow().getDecorView().postDelayed(() ->
                            com.bolt.browser.util.LightningFx.play(AppearanceActivity.this,
                                    com.bolt.browser.util.LightningFx.Mode.NEW_TAB), 220L);
                }
            });
        }
        scroller.addView(gallery, new HorizontalScrollView.LayoutParams(-2, -2));
        scroller.post(() -> {
            int over = gallery.getWidth() - scroller.getWidth();
            if (over <= 0 && gallery.getWidth() > 0 && scroller.getWidth() > 0) {
                int e = (scroller.getWidth() - gallery.getWidth()) / 2;
                gallery.setPadding(e, 0, e, 0);
            }
        });
        body.addView(scroller, new LinearLayout.LayoutParams(-1, -2));
        sheet[0] = Ui.showSheet(this, body);
    }

    private TextView section(String t) {
        TextView tv = new TextView(this);
        tv.setText(t);
        tv.setTextSize(14);
        tv.setTypeface(Ui.medium());
        tv.setTextColor(Fx.dim(this));
        tv.setPadding(0, Fx.dp(this, 22), 0, Fx.dp(this, 10));
        return tv;
    }

    private LinearLayout rowWithSwitch(String title, String sub, boolean checked,
            Ui.OnToggle change) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setBackground(Fx.cardBg(this, 0));
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14));
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
        rlp.topMargin = Fx.dp(this, 4);
        row.setLayoutParams(rlp);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextSize(16);
        t.setTextColor(Fx.txt(this));
        col.addView(t, new LinearLayout.LayoutParams(-1, -2));
        if (sub != null) {
            TextView s = new TextView(this);
            s.setText(sub);
            s.setTextSize(13);
            s.setTextColor(Fx.dim(this));
            col.addView(s, new LinearLayout.LayoutParams(-1, -2));
        }
        row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
        Ui.ModernSwitch sw = Ui.modernSwitch(this, checked, change);
        row.addView(sw, new LinearLayout.LayoutParams(-2, -2));
        return row;
    }

    // ------------------------------------------------ v1.3.37 rows + sheets

    /** a tappable row with a trailing value chip + chevron (the sub-screen /
     *  sheet-opening pattern). */
    private LinearLayout rowWithChevron(String title, String sub, String value,
            View.OnClickListener click) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setBackground(Fx.cardBg(this, 0));
        row.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 14));
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
        rlp.topMargin = Fx.dp(this, 4);
        row.setLayoutParams(rlp);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(this);
        t.setText(title);
        t.setTextSize(16);
        t.setTextColor(Fx.txt(this));
        col.addView(t, new LinearLayout.LayoutParams(-1, -2));
        if (sub != null) {
            TextView s = new TextView(this);
            s.setText(sub);
            s.setTextSize(13);
            s.setTextColor(Fx.dim(this));
            col.addView(s, new LinearLayout.LayoutParams(-1, -2));
        }
        row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
        if (value != null) {
            TextView v = new TextView(this);
            v.setText(value);
            v.setTextColor(Fx.accentText(this));
            v.setTextSize(13);
            v.setTypeface(Ui.medium());
            v.setMaxLines(1);
            v.setEllipsize(android.text.TextUtils.TruncateAt.END);
            row.addView(v, new LinearLayout.LayoutParams(-2, -2));
        }
        ImageView chev = new ImageView(this);
        chev.setImageResource(R.drawable.ic_chevron);
        chev.setColorFilter(Fx.dim(this));
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(Fx.dp(this, 18), Fx.dp(this, 18));
        clp.leftMargin = Fx.dp(this, 6);
        row.addView(chev, clp);
        row.setOnClickListener(click);
        return row;
    }

    /** Start page wallpaper: Default / Choose image / Adjust (v1.3.38 — the
     *  crop + blur + dim studio; picker result = request 1008). */
    private void showWallpaperSheet() {
        Ui.choiceSheet(this, getString(R.string.wallpaper),
                new String[]{ getString(R.string.wallpaper_default),
                        "Built-in wallpapers",
                        getString(R.string.wallpaper_choose),
                        getString(R.string.wallpaper_adjust) },
                HomeWallpaper.active(this) ? 3 : 0, idx -> {
                    if (idx == 0) {
                        HomeWallpaper.remove(this, null);
                        recreate();      // refresh this row's value chip
                    } else if (idx == 1) {
                        com.bolt.browser.util.DefaultWallpapers.showPicker(this);
                    } else if (idx == 3) {
                        startActivity(new Intent(this, WallpaperAdjustActivity.class));
                    } else {
                        HomeWallpaper.choose(this, 1008);
                    }
                });
    }
}
