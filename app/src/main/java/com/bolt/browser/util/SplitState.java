package com.bolt.browser.util;

import android.content.Context;

import org.json.JSONObject;

/**
 * v1.4.37-beta111 (P1.2) — THE SPLIT SURVIVAL RECORD.
 *
 * The split pair used to live only in activity fields: an activity
 * recreation (theme flip, config change, OEM rebuild) or a process death
 * silently dropped it — the owner-visible "split vanished" bug. This record
 * persists the pair by tab TIDS (never list indexes — a close, reorder or
 * workspace swap shifts indexes but never a tab's id), the ratio, the
 * focused pane and the chrome-hidden state. BrowserActivity.restoreSplitFromState
 * re-mounts the pair in onCreate only when BOTH tids are still live.
 *
 * Storage: Prefs key "splitState" = {"top":tid,"bot":tid,"ratio":0.5,
 * "focus":"top"|"bot","hidden":0|1}. Cleared on a real exit / a vanished
 * member. Never throws.
 */
public final class SplitState {

    public static final String KEY = "splitState";

    public final long topTid;
    public final long botTid;
    public final float ratio;
    public final boolean focusBot;
    public final boolean chromeHidden;

    public SplitState(long topTid, long botTid, float ratio,
                      boolean focusBot, boolean chromeHidden) {
        this.topTid = topTid;
        this.botTid = botTid;
        this.ratio = ratio;
        this.focusBot = focusBot;
        this.chromeHidden = chromeHidden;
    }

    /** persist the live pair (no-op for invalid/duplicate ids). */
    public static void save(Context c, long topTid, long botTid, float ratio,
                            boolean focusBot, boolean chromeHidden) {
        try {
            if (c == null) return;
            if (topTid <= 0 || botTid <= 0 || topTid == botTid) return;
            JSONObject o = new JSONObject();
            o.put("top", topTid);
            o.put("bot", botTid);
            o.put("ratio", (double) ratio);
            o.put("focus", focusBot ? "bot" : "top");
            o.put("hidden", chromeHidden ? 1 : 0);
            Prefs.get(c).set(KEY, o.toString());
        } catch (Throwable ignored) {}
    }

    /** the persisted record, or null when none/invalid. */
    public static SplitState load(Context c) {
        try {
            if (c == null) return null;
            String raw = Prefs.get(c).s(KEY, "");
            if (raw == null || raw.isEmpty()) return null;
            JSONObject o = new JSONObject(raw);
            long t = o.optLong("top", 0L);
            long b = o.optLong("bot", 0L);
            if (t <= 0 || b <= 0 || t == b) return null;
            boolean focusBot = "bot".equals(o.optString("focus", "top"));
            boolean hidden = o.optInt("hidden", 0) == 1;
            return new SplitState(t, b, (float) o.optDouble("ratio", 0.5),
                    focusBot, hidden);
        } catch (Throwable ignored) {
            return null;
        }
    }

    /** clear the record (real exit, or a member is gone). */
    public static void clear(Context c) {
        try { if (c != null) Prefs.get(c).remove(KEY); } catch (Throwable ignored) {}
    }
}
