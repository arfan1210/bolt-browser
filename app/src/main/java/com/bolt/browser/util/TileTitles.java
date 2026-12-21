package com.bolt.browser.util;

import java.util.HashMap;
import java.util.Map;

/**
 * v1.4.37 wip5 (P6) — THE TILE TITLES (PURE, gate-compiled).
 * v1.4.37-beta6 (WIP 7 P4) — THE ABBREVIATIONS RETIRED (the Zen round:
 * "Retire TileTitles.java abbreviations — 'Bg play', 'Pull refresh',
 * 'Block 3rd-party', 'Links in Bolt'"). A setting's name is now its FULL
 * CLEAR SELF everywhere (the zen row carries the concise 1-line
 * description beside it — nothing hides behind a hold dialog anymore).
 * The class SURVIVES as the identity (compiled + pinned by the gates so
 * no abbreviation can silently return); the SHORT map is empty forever.
 */
public final class TileTitles {

    /** the pinned shorter alternatives — RETIRED (empty, permanent). */
    private static final Map<String, String> SHORT = new HashMap<>();

    private TileTitles() {}

    /**
     * the title's tile form: the identity (the retirement law — the full
     * title, always; the gate pins this so a shorter form can never
     * silently come back).
     */
    public static String shorter(String title) {
        if (title == null) return "";
        String s = SHORT.get(title);
        return s != null ? s : title;
    }
}
