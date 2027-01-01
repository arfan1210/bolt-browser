package com.bolt.browser.util;

import android.content.Context;

import com.bolt.browser.R;

/**
 * v1.3.37 — the vocabulary of LONG-PRESS QUICK ACTIONS for the toolbar
 * buttons. The browser dispatches a code through
 * BrowserActivity.runQuickAction(code); Appearance → Interaction →
 * "Long-press toolbar buttons" remaps each button.
 *
 * Per-button ALLOWED lists (not one global list) keep every choice menu
 * short and sensible — the forward button has no "close tab", the settings
 * button has no "find in page". Defaults follow the familiar patterns:
 * hold BACK/FORWARD → the tab's own history (Chrome/Firefox), hold TABS →
 * new tab, hold HOME → bookmarks, hold RELOAD → hard reload (the
 * pre-existing behavior).
 */
public final class QuickActions {

    private QuickActions() {}

    // action codes
    public static final String NONE = "none";
    public static final String NEW_TAB = "new_tab";
    public static final String CLOSE_TAB = "close_tab";
    public static final String TAB_HISTORY = "tab_history";
    public static final String TABS = "tabs";
    public static final String HOME = "home";
    public static final String BOOKMARKS = "bookmarks";
    public static final String HISTORY = "history";
    public static final String DOWNLOADS = "downloads";
    public static final String APPEARANCE = "appearance";
    public static final String SHARE = "share";
    public static final String FIND = "find";
    public static final String HARD_RELOAD = "hard_reload";
    public static final String QR = "qr";
    // v1.3.38 vocabulary additions (new features → their toolbar shortcuts)
    public static final String WATCH_LATER = "watch_later";
    public static final String VOICE = "voice";
    public static final String SHARE_QR = "share_qr";
    public static final String SLEEP = "sleep_others";
    public static final String PIP = "pip";
    // v1.3.39 vocabulary additions (round-3 menu features)
    public static final String READER = "reader";
    public static final String OUTLINE = "outline";
    public static final String FULLSHOT = "fullshot";
    public static final String FULLSCREEN = "fullscreen";
    public static final String NIGHT = "night";
    public static final String TRASH = "trash";

    /** toolbar button keys (also the pref suffix: prefs "lp_" + key).
     *  v1.4.37-beta6 (WIP 7 P2) — THE DE-DUP VOCABULARY: the old "menu"
     *  and "more" slots MERGED into the single "overflow" trigger (the
     *  capsule's 4th element); the "reload" button retired (Reload rides
     *  the overflow sheet's top + pull-to-refresh). The remap UI (Appearance
     *  → Interaction) lists exactly the buttons that exist now.
     *  v1.4.37-beta7 (P2) — THE "bars" SLOT: the bottom-right surface-settings
     *  trigger registered its own long-press vocabulary (the saved prefs
     *  stay backward-compatible — "lp_bars" is simply NEW; every existing
     *  lp_* key keeps its stored action). */
    public static final String[] BUTTONS = {
            "back", "forward", "home", "tabs", "overflow", "bars"
    };

    public static String[] actionsFor(String button) {
        switch (button) {
            case "back":     return new String[]{ TAB_HISTORY, CLOSE_TAB, NEW_TAB, TABS, HISTORY, WATCH_LATER, READER, NIGHT, NONE };
            case "forward":  return new String[]{ TAB_HISTORY, NEW_TAB, TABS, HISTORY, WATCH_LATER, READER, FULLSHOT, NONE };
            case "home":     return new String[]{ BOOKMARKS, NEW_TAB, TABS, DOWNLOADS, WATCH_LATER, TRASH, NIGHT, NONE };
            case "tabs":     return new String[]{ NEW_TAB, CLOSE_TAB, DOWNLOADS, HISTORY, SLEEP, TRASH, OUTLINE, NONE };
            // the merged overflow slot: the union of the old menu + more
            // lists (both doors' actions stay reachable from the one door)
            case "overflow": return new String[]{ APPEARANCE, BOOKMARKS, DOWNLOADS, HISTORY, VOICE,
                    NEW_TAB, SHARE, FIND, QR, SHARE_QR, WATCH_LATER, PIP, READER,
                    OUTLINE, FULLSHOT, FULLSCREEN, NIGHT, NONE };
            // v1.4.37-beta7 (P2): the surface trigger's own list — the
            // settings-adjacent quick actions
            case "bars":     return new String[]{ APPEARANCE, NIGHT, FULLSCREEN, TABS, BOOKMARKS,
                    DOWNLOADS, NONE };
            default:         return new String[]{ NONE };
        }
    }

    public static String defaultFor(String button) {
        switch (button) {
            case "back": case "forward": return TAB_HISTORY;
            case "home":   return BOOKMARKS;
            case "tabs": case "overflow": return NEW_TAB;
            case "bars":   return APPEARANCE;
            default:       return NONE;
        }
    }

    /** localized label for an action code ("" when unknown). */
    public static String label(Context c, String code) {
        if (c == null || code == null) return "";
        switch (code) {
            case NONE:       return c.getString(R.string.qa_none);
            case NEW_TAB:    return c.getString(R.string.qa_new_tab);
            case CLOSE_TAB:  return c.getString(R.string.qa_close_tab);
            case TAB_HISTORY:return c.getString(R.string.qa_tab_history);
            case TABS:       return c.getString(R.string.qa_tabs);
            case HOME:       return c.getString(R.string.qa_home);
            case BOOKMARKS:  return c.getString(R.string.qa_bookmarks);
            case HISTORY:    return c.getString(R.string.qa_history);
            case DOWNLOADS:  return c.getString(R.string.qa_downloads);
            case APPEARANCE: return c.getString(R.string.qa_appearance);
            case SHARE:      return c.getString(R.string.qa_share);
            case FIND:       return c.getString(R.string.qa_find);
            case HARD_RELOAD:return c.getString(R.string.qa_hard_reload);
            case QR:         return c.getString(R.string.qa_qr);
            case WATCH_LATER: return c.getString(R.string.qa_watch_later);
            case VOICE:       return c.getString(R.string.qa_voice);
            case SHARE_QR:    return c.getString(R.string.qa_share_qr);
            case SLEEP:       return c.getString(R.string.qa_sleep);
            case PIP:         return c.getString(R.string.qa_pip);
            case READER:      return "Reader view";
            case OUTLINE:     return "Page outline";
            case FULLSHOT:    return "Full-page screenshot";
            case FULLSCREEN:  return "Fullscreen on/off";
            case NIGHT:       return "Night screen on/off";
            case TRASH:       return "Recently closed";
            default:         return code;
        }
    }

    /** localized label for a toolbar button key ("" when unknown). */
    public static String buttonLabel(Context c, String button) {
        if (c == null || button == null) return "";
        switch (button) {
            case "back":    return c.getString(R.string.lp_back);
            case "forward": return c.getString(R.string.lp_forward);
            case "home":    return c.getString(R.string.lp_home);
            case "tabs":    return c.getString(R.string.lp_tabs);
            case "overflow": return c.getString(R.string.lp_more);
            case "bars":     return c.getString(R.string.lp_bars);
            default:        return button;
        }
    }
}
