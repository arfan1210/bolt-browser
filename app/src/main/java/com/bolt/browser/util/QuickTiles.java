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
 * v1.4.37-beta14 (P1) — THE THREE-SLOT DOCK + THE BIG CATALOG: (a) ALL
 * THREE last-line slots are customizable now but POSITION-LOCKED (the
 * maintainer's ask: "make the settings and close bolt options be
 * customisable too, just locked in position with defaults set to bolt
 * ai on left, settings in middle and power off bolt on right") — the
 * defaults ride DOCK_DEFAULTS[ai / allsettings / poweroff] and each
 * slot keeps its own pref key; (b) "awful lack of settings to put in
 * the quick settings" — the registry grows the THIS-PAGE family
 * (find / share / save / shot / print / outline / watch / voice /
 * home / reload / sleep / tabs) and the SATELLITE family (vault /
 * sessions / scripts / appearance / backup), all POOL members
 * (addable from the customizer; the DEFAULT matrix set never
 * changes): the catalog roughly doubles.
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
            new Tile("adshield", R.drawable.ic_shieldoff, "Shield",
                    "The shield center — the master switch, filter lists, the "
                            + "element blocker and the blocked log.",
                    ACTION),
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
            // ---- v1.4.37-beta14 (P1): THE BIG CATALOG — the THIS-PAGE family
            // (the 3-dot strip + page grid's one-tap actions as choosable
            // pool tiles; a dated amendment to the One-Element law: the
            // POOL is choice, not duplication — the sheet keeps its own
            // defaults, the user can pull any action onto the quick board)
            new Tile("find", R.drawable.ic_search, "Find in page",
                    "Search for words on this page — matches are highlighted and counted.",
                    ACTION),
            new Tile("share", R.drawable.ic_share, "Share",
                    "Send this page's link to any app on the device.", ACTION),
            new Tile("save", R.drawable.ic_folder_plus, "Save page",
                    "Bookmark this page into a folder you pick.", ACTION),
            new Tile("shot", R.drawable.ic_camera, "Screenshot",
                    "Capture the whole scrollable page as one PNG, saved to Downloads.",
                    ACTION),
            new Tile("print", R.drawable.ic_print, "Print",
                    "Send this page to a printer, or save it as a PDF.", ACTION),
            new Tile("outline", R.drawable.ic_outline, "Outline",
                    "A table of contents from the page's headings — tap a line to jump.",
                    ACTION),
            new Tile("watch", R.drawable.ic_attach, "Watch later",
                    "The save-for-later queue — unread first, tap to open and mark read.",
                    ACTION),
            new Tile("voice", R.drawable.ic_mic, "Voice search",
                    "Speak a search query — the transcript fills the address field.",
                    ACTION),
            new Tile("home", R.drawable.ic_home, "Home",
                    "Back to the home screen with the search pill.", ACTION),
            new Tile("reload", R.drawable.ic_reload, "Reload",
                    "A fresh load of the page you are on.", ACTION),
            new Tile("sleep", R.drawable.ic_pause, "Sleep tabs",
                    "Freeze every background tab — its RAM comes back; each wakes "
                            + "exactly where you left it.",
                    ACTION),
            new Tile("tabs", R.drawable.ic_tabcount, "Tabs",
                    "The tab board — every open tab and group, switch and close.",
                    ACTION),
            // ---- v1.4.37-beta14 (P1): THE SATELLITE FAMILY (the deep tree's
            // own screens as one-tap pool tiles)
            new Tile("vault", R.drawable.ic_lock, "Passwords",
                    "The password vault — saved logins and their health check.",
                    ACTION),
            new Tile("sessions", R.drawable.ic_folder, "Sessions",
                    "Saved tab sets — restore a whole browsing session in one tap.",
                    ACTION),
            new Tile("scripts", R.drawable.ic_script, "Scripts",
                    "User scripts that reshape sites — your own rules per site.",
                    ACTION),
            new Tile("appearance", R.drawable.ic_palette, "Appearance",
                    "Skins, glass, address-bar side, the app icon — the look of Bolt.",
                    ACTION),
            new Tile("backup", R.drawable.ic_backup, "Backup",
                    "Export or restore your bookmarks, tabs and settings.",
                    ACTION),
            // ---- v1.4.37-beta14 (P1): THE DOCK'S OWN STOCK TILES — the
            // three-slot law needs registry entries for the fixed line's
            // defaults; they render like any tile ("poweroff" paints
            // zenTile's destructive arm) and can ride the matrix too.
            new Tile("allsettings", R.drawable.ic_gear, "All settings",
                    "The full settings tree — every deep setting, one hop away.",
                    ACTION),
            new Tile("poweroff", R.drawable.ic_power, "Close Bolt",
                    "Power Bolt off — a Yes/No ask guards an accidental tap.",
                    ACTION),
    };

    /** the default active set — v1.4.37-beta18 (P1): THE 4×3 LAW (the
     *  maintainer's ask: "lets make the quick settings 4*3 matrix instead,
     *  adjust the dimensions accordingly"). The page is THREE rows now,
     * so the one-page law lands on ELEVEN user tiles + the pinned Customize
     * = exactly one 4×3 page. THE TRIM: the four least-tapped tiles of the
     * beta12 fifteen retire to the POOL (Glass / Animations / Data saver /
     * Duplicate — every one still one + away in the customizer); the kept
     * eleven are the daily controls (Theme, Fullscreen, Darken sites, Night,
     * Ad shield, Address bar, QR, Bolt AI) + the three library pillars
     * (Bookmarks / History / Downloads).
     *
     *  v1.4.37-beta82 (P3) — THE FRESH-INSTALL DEFAULTS (the owner's
     * ask: the common actions on the board out of the box): Desktop site
     * JOINS the standing eleven (downloads, fullscreen and bookmarks
     * already ride) — the new default is the TWELVE, which paginates the
     * sheet honestly (a 4×3 page + the Customize pin + Desktop on the
     * next; the sheet is horizontally-paged by design). Fresh installs
     * get the twelve directly; a store still holding the beta18..beta81
     * ELEVEN verbatim rewrites ONCE (the never-re-picked migration — see
     * active()); a reordered or re-picked store is NEVER touched. */
    public static final String[] DEFAULT = {
            "theme", "fullscreen", "webdark", "night",
            "adshield", "barpos", "desktop",
            "qr", "ai",
            "bookmarks", "history", "downloads",
    };

    /** the beta11 default (the migration's comparison key, verbatim). */
    static final String[] DEFAULT_BETA11 = {
            "theme", "fullscreen", "glass", "anim",
            "webdark", "night", "adshield", "datasaver", "barpos",
    };

    /** the beta12..beta17 default (the FIFTEEN — the 4×4 one-page law's
     *  own set; the beta18 migration's comparison key, verbatim). */
    static final String[] DEFAULT_BETA17 = {
            "theme", "fullscreen", "glass", "anim",
            "webdark", "night", "adshield", "datasaver", "barpos",
            "qr", "duplicate", "ai",
            "bookmarks", "history", "downloads",
    };

    /** the beta18..beta81 default (the ELEVEN — the beta82 fresh-install
     *  round's comparison key, verbatim: a store holding exactly this
     *  never re-picked, so the twelve rewrite is safe). */
    static final String[] DEFAULT_BETA81 = {
            "theme", "fullscreen", "webdark", "night",
            "adshield", "barpos",
            "qr", "ai",
            "bookmarks", "history", "downloads",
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
     *  and rides untouched.
     *  v1.4.37-beta18 (P1) — THE 4×3 MIGRATION: a store still holding
     *  exactly the beta12..17 FIFTEEN is re-written to the beta18 ELEVEN
     *  (same reasoning — the user never re-picked; the four trimmed tiles
     *  move to the pool, never lost). Idempotent (the second read sees
     *  the new default).
     *  v1.4.37-beta82 (P3) — THE FRESH-INSTALL MIGRATION: a store still
     *  holding exactly the beta18..beta81 ELEVEN is re-written to the
     *  TWELVE (Desktop site joins — the owner's common-actions ask; the
     *  never-re-picked reasoning is the same — an explicitly reordered
     *  list never matches the joined default verbatim, so a customized
     *  layout is NEVER clobbered). Fresh installs read the twelve
     *  directly (no store -> DEFAULT). Idempotent. */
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
        // the dated default-upgrade chain (the migration law): the beta11
        // -> beta12 rewrite first (its own comparison key), then the
        // beta12..17 fifteen -> the beta18 eleven, then the beta82
        // twelve-join — a store still holding ANY earlier DEFAULT verbatim
        // is a store the user never re-picked — re-write (an explicitly
        // reordered list never matches any joined default)
        try {
            StringBuilder old11 = new StringBuilder();
            for (String id : DEFAULT_BETA11) {
                if (old11.length() > 0) old11.append(',');
                old11.append(id);
            }
            StringBuilder old17 = new StringBuilder();
            for (String id : DEFAULT_BETA17) {
                if (old17.length() > 0) old17.append(',');
                old17.append(id);
            }
            StringBuilder old81 = new StringBuilder();
            for (String id : DEFAULT_BETA81) {
                if (old81.length() > 0) old81.append(',');
                old81.append(id);
            }
            if (raw.equals(old11.toString()) || raw.equals(old17.toString())
                    || raw.equals(old81.toString())) {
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

    // ------------- v1.4.37-beta14 (P1) THE THREE-SLOT DOCK LAW -------------

    /** the slot indexes (position-locked: left / middle / right). */
    public static final int DOCK_LEFT = 0, DOCK_MID = 1, DOCK_RIGHT = 2;

    /** the middle slot's pref key (the beta13 key keeps its name — an
     *  existing pick survives the three-slot rework untouched). */
    public static final String DOCK_KEY = "qsDockTile";

    /** the per-slot preference keys. */
    public static final String[] DOCK_KEYS = {
            "qsDockLeft", DOCK_KEY, "qsDockRight",
    };

    /** the per-slot defaults — v1.4.37-beta14 (the maintainer's ask):
     * Bolt AI on the LEFT / All settings in the MIDDLE / Power off Bolt
     * on the RIGHT. (The beta13 middle default was "newtab"; a store
     * that never wrote a pick simply reads the new default — an
     * explicit pick is never overridden.) */
    public static final String[] DOCK_DEFAULTS = {
            "ai", "allsettings", "poweroff",
    };

    /**
     * v1.4.37-beta15 (P5) — THE DOCK-DEFAULTS MIGRATION (the maintainer's
     * field report: "both the left and middle ones are bolt ai and no
     * settings"). THE CORPSE: "qsDockTile" predates the three-slot law —
     * it was BETA13's CUSTOM-MIDDLE-SLOT pref, and a pick made under that
     * law (a natural "Bolt AI" try on the then-new custom slot) SURVIVED
     * into beta14 as the middle slot's stored value, so the promised
     * defaults (Bolt AI / All settings / Power off Bolt) never
     * materialized — the left defaulted to Bolt AI AND the middle still
     * read the old pick, and no settings button sat anywhere on the
     * line. THE LAW: ONE reset to the promised three-slot defaults, run
     * once per store (the "qsDockDefaults15" marker) — a pick made under
     * the three-slot law (beta14's editor wrote qsDockLeft/qsDockRight
     * too, so those stores carry all three keys) is indistinguishable
     * from a beta13-era pick on the middle alone, and the maintainer's
     * report asks for the promised defaults, so the line resets once
     * and every pick made from beta15 on survives untouched (the
     * standing dated-migration pattern — the v1.4.33 popupNewTab law).
     */
    public static void dockDefaultsMigration(Context c) {
        try {
            if (Prefs.get(c).b("qsDockDefaults15", false)) return;
            resetDock(c);
            Prefs.get(c).set("qsDockDefaults15", true);
        } catch (Throwable ignored) {}
    }

    /** write the promised three-slot defaults back (the one-time
     *  migration + the editor's Reset — the defaults are always
     *  reachable from the customizer). */
    public static void resetDock(Context c) {
        for (int slot = 0; slot < 3; slot++)
            Prefs.get(c).set(DOCK_KEYS[slot], DOCK_DEFAULTS[slot]);
    }

    /** the dock pool — every momentary action that reads well as a fixed
     *  one-tap dock tile (ACTION-shaped only: a toggle or a multi-state
     *  picker reads wrong as a permanent dock button). v1.4.37-beta14:
     *  the whole ACTION family joins (the three-slot law). */
    public static final String[] DOCK_POOL = {
            "newtab", "duplicate", "incognito", "qr", "ai",
            "reader", "translate", "bookmarks", "history", "downloads",
            "saved", "workspaces", "recent", "allsettings", "poweroff",
            "find", "share", "save", "shot", "print",
            "outline", "watch", "voice", "home", "reload",
            "sleep", "tabs", "vault", "sessions", "scripts",
            "appearance", "backup",
    };

    /** the dock slot's live tile: the stored id when it rides the pool
     *  (an unknown/retired id falls back to the slot default — a slot
     *  never renders blank). v1.4.37-beta15: the head runs the one-time
     *  dock-defaults migration (idempotent — the marker makes the
     *  second pass a no-op). */
    public static Tile dockTile(Context c, int slot) {
        if (slot < 0 || slot > 2) slot = DOCK_MID;
        dockDefaultsMigration(c);
        String id;
        try {
            id = Prefs.get(c).s(DOCK_KEYS[slot], DOCK_DEFAULTS[slot]);
        } catch (Throwable t) {
            id = DOCK_DEFAULTS[slot];
        }
        Tile t = byId(id);
        if (t == null || !isDockCandidate(t)) t = byId(DOCK_DEFAULTS[slot]);
        return t != null ? t : byId("allsettings");   // unreachable last resort
    }

    /** true when [t]'s id rides the dock pool. */
    public static boolean isDockCandidate(Tile t) {
        if (t == null) return false;
        for (String id : DOCK_POOL) if (id.equals(t.id)) return true;
        return false;
    }

    /** persist a slot's pick (the editor's swap commit). */
    public static void saveDock(Context c, int slot, String id) {
        if (slot < 0 || slot > 2) return;
        Tile t = byId(id);
        if (t != null && isDockCandidate(t))
            Prefs.get(c).set(DOCK_KEYS[slot], t.id);
    }
}
