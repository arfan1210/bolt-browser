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
 * horizontally-paged grid of BUTTON TILES — every tile a logo that names
 * its function (the icon-clarity audit: no reused or generic glyphs), a
 * 1–2 word label, and a live state sub-label; NO vertical lists anywhere
 * in the sheet body. The FIXED DOCK never scrolls horizontally.
 *
 * v1.4.37-beta12 (P1) — THE REGISTRY GROWS THE LIBRARY + THE AI + THE
 * DUPLICATE (the maintainer's round): the 3-dot sheet's Library grid
 * (Bookmarks / History / Downloads / Saved pages / Workspaces / Recently
 * closed — its Exit door re-homes as the dock's Close Bolt) + Bolt AI +
 * QR join the quick settings as tiles (One Element = One Place: the 3-dot
 * sheet keeps only page actions). The CUSTOMIZE tile is NOT in this
 * registry — the sheet renderer APPENDS it as the very last tile of the
 * matrix, pinned (the maintainer's ask), so the customizer can never
 * reorder or remove it.
 *
 * v1.4.37-beta13 (P1) — THE DOCK-SLOT LAW (the maintainer's ask: "make the
 * 3rd button customisable (the new tab one)"): the quick settings' fixed
 * LAST LINE wears three tiles — Settings / [THE CUSTOM SLOT] / Close Bolt
 * — and the middle slot's action rides its OWN preference ("qsDockTile",
 * default "newtab" = a fresh tab), swappable from the in-sheet editor.
 * The "newtab" tile therefore joins the registry (ACTION kind) but NOT
 * the DEFAULT matrix set — it is the dock's own default action, and the
 * dock pool keeps every momentary action that reads well as one tap.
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
 *
 * THE MIGRATION LAW (beta12, dated): a store still holding exactly the
 * beta11 default set is re-written to the beta12 default ONCE (the
 * standing pattern — the v1.4.33 popupNewTab reset law); a user who
 * reordered or re-picked their tiles keeps their arrangement untouched.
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
            // ---- v1.4.37-beta12 (P1): the library family + AI + duplicate
            // (the 3-dot's Library grid + QR + Bolt AI re-homed — One
            // Element = One Place)
            new Tile("duplicate", R.drawable.ic_copy, "Duplicate",
                    "Open the tab you are on again in a fresh tab — it joins its "
                            + "folder when the group toggle is on.",
                    ACTION),
            new Tile("ai", R.drawable.ic_fire, "Bolt AI",
                    "Your browser-wide AI assistant — chat, summarize the page, "
                            + "explain a selection, translate what you see.",
                    ACTION),
            new Tile("bookmarks", R.drawable.ic_bookmark, "Bookmarks",
                    "Your saved pages — folders, drag-to-arrange, search.", ACTION),
            new Tile("history", R.drawable.ic_history, "History",
                    "Everything you browsed — searchable, clearable per site.", ACTION),
            new Tile("downloads", R.drawable.ic_download, "Downloads",
                    "Files you downloaded — running, paused and finished.", ACTION),
            new Tile("saved", R.drawable.ic_offline, "Saved pages",
                    "Pages you saved as offline copies — tap to open, hold to delete.",
                    ACTION),
            new Tile("workspaces", R.drawable.ic_person, "Workspaces",
                    "Named spaces with their own tab sets — switch and the open "
                            + "tabs ride along.",
                    ACTION),
            new Tile("recent", R.drawable.ic_trash, "Recently closed",
                    "Closed tabs rest here for 7 days — restore one or the whole set.",
                    ACTION),
            // ---- v1.4.37-beta13 (P1): the DOCK tile (the custom slot's
            // default action — a fresh tab). NOT in the DEFAULT matrix set:
            // it lives on the fixed last line, one tap from everywhere.
            new Tile("newtab", R.drawable.ic_plus, "New tab",
                    "Open a fresh empty tab in the background and switch to it.",
                    ACTION),
    };

    /** the default active set — v1.4.37-beta12 (P1): the beta11 nine PLUS
     *  QR (re-homed from the 3-dot page grid) + Duplicate + Bolt AI + the
     *  three library pillars (Bookmarks / History / Downloads) = FIFTEEN
     *  user tiles, exactly ONE full 4x4 page with the pinned Customize
     *  tile closing it; the pool keeps the rest one + away. */
    public static final String[] DEFAULT = {
            "theme", "fullscreen", "glass", "anim",
            "webdark", "night", "adshield", "datasaver", "barpos",
            "qr", "duplicate", "ai",
            "bookmarks", "history", "downloads",
    };

    /** the beta11 default (the migration's comparison key, verbatim). */
    static final String[] DEFAULT_BETA11 = {
            "theme", "fullscreen", "glass", "anim",
            "webdark", "night", "adshield", "datasaver", "barpos",
    };

    public static Tile byId(String id) {
        for (Tile t : ALL) if (t.id.equals(id)) return t;
        return null;
    }

    /**
     * v1.4.37-beta12 (P3) — THE PINNED CUSTOMIZE TILE: the very LAST tile
     * of the quick settings matrix (the maintainer's ask), appended by the
     * sheet renderer and NEVER part of the user's registry — the id is not
     * in ALL, so byId() drops it from any store (it can never be saved,
     * reordered or removed by the customizer; it is always exactly there,
     * at the end).
     */
    public static final Tile CUSTOMIZE = new Tile("__customize__",
            R.drawable.ic_tune, "Customize",
            "Reorder, add or remove the quick settings tiles — this button "
                    + "always sits at the very end.",
            ACTION);

    /** the user's ordered active set; unknown ids drop, an empty/absent
     *  store falls back to DEFAULT.
     *  v1.4.37-beta12 (P1) — THE DATED MIGRATION: a store still holding
     *  exactly the beta11 default is re-written to the beta12 default
     *  (the user never re-picked, so nothing of theirs is lost); any
     *  other stored list — reordered or re-picked — is an explicit choice
     *  and rides untouched. Idempotent (the second read sees the new
     *  default). */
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
            return out;
        }
        // the beta11 -> beta12 default upgrade (the dated migration law):
        // the store still reads exactly the beta11 default set -> re-write
        // (an explicitly reordered list never matches the joined default)
        try {
            StringBuilder old = new StringBuilder();
            for (String id : DEFAULT_BETA11) {
                if (old.length() > 0) old.append(',');
                old.append(id);
            }
            if (raw.equals(old.toString())) {
                out.clear();
                for (String id : DEFAULT) { Tile t = byId(id); if (t != null) out.add(t); }
                save(c, Arrays.asList(DEFAULT));
            }
        } catch (Throwable ignored) {}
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

    // ---------------- v1.4.37-beta13 (P1) THE DOCK-SLOT LAW ----------------

    /** the custom slot's preference key ("newtab" = a fresh tab, default). */
    public static final String DOCK_KEY = "qsDockTile";

    /** the dock's middle slot default id. */
    public static final String DOCK_DEFAULT = "newtab";

    /** the dock pool — the momentary actions that read well as the fixed
     *  line's one-tap middle button (ACTION-shaped only: a toggle or a
     *  multi-state picker reads wrong as a permanent dock button). */
    public static final String[] DOCK_POOL = {
            "newtab", "duplicate", "incognito", "qr", "ai",
            "reader", "translate", "bookmarks", "history", "downloads",
    };

    /** the dock's middle tile: the stored id when it rides the pool (an
     *  unknown/retired id falls back to the default — the dock never
     *  renders blank). */
    public static Tile dockTile(Context c) {
        String id;
        try {
            id = Prefs.get(c).s(DOCK_KEY, DOCK_DEFAULT);
        } catch (Throwable t) {
            id = DOCK_DEFAULT;
        }
        Tile t = byId(id);
        if (t == null || !isDockCandidate(t)) t = byId(DOCK_DEFAULT);
        return t != null ? t : CUSTOMIZE;   // an unreachable last resort
    }

    /** true when [t]'s id rides the dock pool. */
    public static boolean isDockCandidate(Tile t) {
        if (t == null) return false;
        for (String id : DOCK_POOL) if (id.equals(t.id)) return true;
        return false;
    }

    /** persist the dock slot's pick (the editor's swap commit). */
    public static void saveDock(Context c, String id) {
        Tile t = byId(id);
        if (t != null && isDockCandidate(t))
            Prefs.get(c).set(DOCK_KEY, t.id);
    }
}
