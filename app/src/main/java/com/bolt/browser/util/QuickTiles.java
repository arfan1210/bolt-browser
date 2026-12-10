package com.bolt.browser.util;

import android.content.Context;

import com.bolt.browser.R;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;

/**
 * v1.4.37-beta11 (P1) — THE QUICK SETTINGS TILE REGISTRY (the maintainer's
 * round ask + Gemini's Zen spec): the 3-bar's quick settings sheet is a
 * HALF-SCREEN horizontally-paged grid of BUTTON TILES — every tile a logo
 * that names its function (the icon-clarity audit: no reused or generic
 * glyphs), a 1–2 word label, and a live state sub-label; NO vertical
 * lists anywhere in the sheet body. The FIXED DOCK (All settings /
 * Customize / Close) never scrolls horizontally.
 *
 * This class owns the STATIC registry (id, icon, label, kind, hint) and
 * the user's ORDER + SELECTION (the customizer screen writes it; the
 * sheet reads it). The LIVE binding — the current state string and the
 * tap handler — stays in BrowserActivity (it owns the prefs, the window
 * and the page).
 *
 * THE KINDS:
 *  - TOGGLE: a boolean; the tile paints the ON state (soft accent tint +
 *    accent hairline) and OFF (elevated neutral + muted hairline); the
 *    sub-label reads On/Off.
 *  - STATE: a multi-value control; the tile stays neutral and the
 *    sub-label carries the live value (Light/Dark/Follow system,
 *    Off/Fast/Normal/Slow, Top/Bottom) — legible without opening a list.
 *  - ACTION: a momentary command; the sub-label carries a 1–2 word
 *    descriptor (Clean text, In place, Private window, Scan).
 *
 * THE ORDER LAW: the preference is a comma-separated id list under
 * [PREF_KEY]. Unknown ids (a future rename, an older build's id) drop
 * silently; a stored list that filters empty falls back to DEFAULT
 * (the sheet never renders blank). reset() writes DEFAULT back.
 */
public class QuickTiles {

    public static final String PREF_KEY = "qsTiles";

    public static final int TOGGLE = 0, STATE = 1, ACTION = 2;

    public static class Tile {
        public final String id;
        public final int icon;
        public final String label;
        public final String hint;
        public final int kind;
        Tile(String id, int icon, String label, String hint, int kind) {
            this.id = id; this.icon = icon; this.label = label;
            this.hint = hint; this.kind = kind;
        }
    }

    /** the registry — order here is only the DEFAULT order; the user's
     *  order rides the pref. Every id is unique and stable. */
    public static final Tile[] ALL = {
            new Tile("theme", R.drawable.ic_theme, "Theme",
                    "Light, dark, or follow the system for every skin.", STATE),
            new Tile("fullscreen", R.drawable.ic_expand, "Fullscreen",
                    "Edge-to-edge pages — every bar hidden, the floating chevron brings them back.",
                    TOGGLE),
            new Tile("glass", R.drawable.ic_droplet, "Glass",
                    "The glass bars adapt to the content under them; off keeps the calm fixed glass.",
                    TOGGLE),
            new Tile("anim", R.drawable.ic_motion, "Animations",
                    "Off, Fast, Normal or Slow — the speed of every transition in the app.",
                    STATE),
            new Tile("webdark", R.drawable.ic_webdark, "Darken sites",
                    "Force a dark version of every site that has one (the page reloads to apply).",
                    TOGGLE),
            new Tile("night", R.drawable.ic_moon, "Night screen",
                    "A warm amber veil over every page for night reading.",
                    TOGGLE),
            new Tile("adshield", R.drawable.ic_shieldoff, "Ad shield",
                    "The master switch for the ad and tracker blocker (the page reloads to apply).",
                    TOGGLE),
            new Tile("datasaver", R.drawable.ic_datasaver, "Data saver",
                    "Load lighter pages on metered networks.", TOGGLE),
            new Tile("barpos", R.drawable.ic_barpos, "Address bar",
                    "Where the URL bar docks — the bars flip immediately.", STATE),
            // ---- the pool: not in the default set, addable from the customizer
            new Tile("desktop", R.drawable.ic_desktop, "Desktop site",
                    "Load the desktop version of the site you are on (per-site, then reload).",
                    TOGGLE),
            new Tile("reader", R.drawable.ic_reader, "Reader",
                    "The article as clean text — font, width, dark.", ACTION),
            new Tile("translate", R.drawable.ic_globe, "Translate",
                    "Translate the foreign-language parts of this page in place.", ACTION),
            new Tile("incognito", R.drawable.ic_incognito, "Private",
                    "Open a private window — history and site data stay in memory only.",
                    ACTION),
            new Tile("qr", R.drawable.ic_qr, "QR",
                    "Show this page as a QR code, or scan one with the camera.", ACTION),
    };

    /** the default active set (the beta10 surface sheet's own controls,
     *  re-homed as tiles — the maintainer's daily set, one page + change). */
    public static final String[] DEFAULT = {
            "theme", "fullscreen", "glass", "anim",
            "webdark", "night", "adshield", "datasaver", "barpos",
    };

    public static Tile byId(String id) {
        for (Tile t : ALL) if (t.id.equals(id)) return t;
        return null;
    }

    /** the user's ordered active set; unknown ids drop, an empty/absent
     *  store falls back to DEFAULT. */
    public static List<Tile> active(Context c) {
        String raw = Prefs.get(c).s(PREF_KEY, "");
        List<Tile> out = new ArrayList<>();
        if (raw != null && !raw.isEmpty()) {
            for (String id : raw.split(",")) {
                Tile t = byId(id.trim());
                if (t != null) out.add(t);
            }
        }
        if (out.isEmpty()) {
            for (String id : DEFAULT) { Tile t = byId(id); if (t != null) out.add(t); }
        }
        return out;
    }

    /** everything NOT active, registry order — the customizer's pool. */
    public static List<Tile> available(Context c) {
        List<Tile> act = active(c);
        List<Tile> out = new ArrayList<>();
        for (Tile t : ALL) if (!act.contains(t)) out.add(t);
        return out;
    }

    /** persist an explicit id list (the customizer's commit). */
    public static void save(Context c, List<String> ids) {
        // de-dup, keep order, drop unknowns — the list is small
        LinkedHashSet<String> seen = new LinkedHashSet<>();
        for (String id : ids) {
            if (id != null && byId(id) != null) seen.add(id);
        }
        StringBuilder sb = new StringBuilder();
        for (String id : seen) {
            if (sb.length() > 0) sb.append(',');
            sb.append(id);
        }
        Prefs.get(c).set(PREF_KEY, sb.toString());
    }

    /** write the default set back (the customizer's Reset). */
    public static void reset(Context c) {
        save(c, Arrays.asList(DEFAULT));
    }
}
