package com.bolt.browser.util;

import java.util.HashMap;
import java.util.Map;

/**
 * v1.4.37 wip5 (P6) — THE TILE TITLES (PURE, gate-compiled).
 *
 * The field ask: "settings cards — text too long/small, hides under
 * controls; BIGGER button-like tiles, Opera-style, long text hidden,
 * shorter word alternatives". The tile's title is a <=2-WORD form of
 * the setting's full name; the full name stays in the hold-for-
 * description dialog (the P6 beta4 hold law: every tile carries its
 * description — the dialog owns the long text, the tile NEVER renders
 * it). The map is PINNED here (the gate compiles this class and runs
 * the rows) so a tile title can never silently regress to the long
 * form.
 */
public final class TileTitles {

    /** the pinned shorter alternatives (the full name -> the tile form). */
    private static final Map<String, String> SHORT = new HashMap<>();

    static {
        SHORT.put("Pull-to-refresh", "Pull refresh");
        SHORT.put("Background playback", "Bg play");
        SHORT.put("Hide bars when scrolling", "Auto-hide bars");
        SHORT.put("Block third-party sites", "Block 3rd-party");
        SHORT.put("Same-site popups open in a new tab", "Popups: new tab");
        SHORT.put("Confirm tab close with dialog", "Confirm close");
        SHORT.put("Show bookmarks on home screen", "Home bookmarks");
        SHORT.put("Restore tabs on startup", "Restore tabs");
        SHORT.put("Ask where to download", "Ask download");
        SHORT.put("Save passwords in Bolt", "Save passwords");
        SHORT.put("Translate pages automatically", "Auto-translate");
        SHORT.put("Night screen dimming", "Night screen");
        SHORT.put("Force dark web pages", "Force dark");
        SHORT.put("Desktop site by default", "Desktop default");
        SHORT.put("Open external links in Bolt", "Links in Bolt");
        SHORT.put("Show site settings icon", "Site icon");
        SHORT.put("Show search suggestions", "Suggestions");
        SHORT.put("Clear on exit", "Clear on exit");
        SHORT.put("Scroll-to-hide toolbars", "Auto-hide bars");
    }

    private TileTitles() {}

    /**
     * the tile's title form: the pinned shorter alternative when one
     * exists, else the title itself (a title that is already <=2 words
     * rides unchanged — the probe pins "Site settings" -> itself).
     */
    public static String shorter(String title) {
        if (title == null) return "";
        String s = SHORT.get(title);
        return s != null ? s : title;
    }
}
