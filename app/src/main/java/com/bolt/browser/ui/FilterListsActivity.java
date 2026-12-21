package com.bolt.browser.ui;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.TextView;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.bolt.browser.R;
import com.bolt.browser.adblock.FilterEngine;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;

import org.json.JSONObject;

import java.io.File;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Manage filter lists: enable/disable, add custom by URL, update, edit global custom rules. */
public class FilterListsActivity extends BaseListActivity {

    @Override
    protected String title() { return getString(R.string.filter_lists); }
    /** v1.4.37-beta18 (P2) — a SETTINGS screen: its rows ride the
     *  user's browser-settings font offset (Appearance → Fonts). */
    @Override
    protected boolean settingsFontTree() { return true; }

    @Override
    protected void build() {
        // v1.3.35 empty state (only when no lists at all)
        emptyIcon = R.drawable.ic_filter;
        emptyTitleRes = R.string.empty_filters_title;
        emptySubRes = R.string.empty_filters_sub;
        List<Row> rows = new ArrayList<>();
        // v1.4.37-beta62 — THE PERFORMANCE PROFILE (the weight round's
        // owner-owned switch, the brain's own law: the privacy-vs-speed
        // tradeoff is the OWNER's explicit call, NEVER a silent default
        // cut). DEFAULT OFF — every row below stays exactly as shipped for
        // a user who never touches it. ON: skips the HaGeZi giant (5.3 MB
        // of the ~11 MB resident engine — the single biggest parse + memory
        // lever) and trims the generic cosmetic sheet budget 96 KB -> 32 KB
        // (the antiafk stealth leg still first — the parse-order law). The
        // rows stay individually switchable either way; the profile state
        // rides the filters-state/weight lines (profile=1) so the next
        // field log names the trade it ran under. The switch routes through
        // the SAME debounced coalesce gate as every list toggle (ONE
        // re-parse after the trip).
        rows.add(profileRow());
        rows.add(builtIn("easylist", "EasyList", "Ads — easylist.to"));
        rows.add(builtIn("easyprivacy", "EasyPrivacy", "Trackers — easylist.to"));
        // v1.4.37-beta24 (P1) — THE STRONG-DEFAULTS LAW: all seven ride
        // DEFAULT ON (the maintainer's round verdict — "primary focus
        // making the adblock as strong as ublock"; beta23's trio-only
        // era is retired, and the DNS-grade legs are the layer the
        // tunnel's host-root refusals read). The beta23 "Extra (off)"
        // copy is gone — every row is an honest on-by-default list; the
        // per-site noAds switch stays the escape hatch for any site the
        // strong set over-blocks.
        rows.add(builtIn("peterlowe", "Peter Lowe's ad servers", "Ad servers — pgl.yoyo.org"));
        rows.add(builtIn("agmobile", "AdGuard Mobile ads", "Mobile ad networks"));
        rows.add(builtIn("agurltrack", "AdGuard URL tracking", "Redirect & tracking params"));
        rows.add(builtIn("agcookie", "AdGuard Cookie notices", "Consent banners"));
        rows.add(builtIn("hzpro", "HaGeZi Multi PRO", "Aggressive DNS-grade tier"));
        // v1.4.37-beta31 (P5) — THE ANTI-ADBLOCK LEG'S OWN ROW (the field's
        // ask: "make the adblock engine more hidden from websites so it
        // cannot block me for using ad-block"): the AAK list rides
        // default ON with the rest of the strong set — the blocker-DETECT
        // side (nag walls, detection scripts) meets the wall itself
        // blocked. Update all + the 72 h auto-update keep it fresh.
        rows.add(builtIn("antiafk", "Anti-adblock killer", "Hide the blocker from sites"));
        // v1.4.37-beta18 (P5) — THE DOWNLOAD-ONLY CATALOG (the Brave
        // model: a catalog, not a payload): two more well-known lists ride
        // DEFAULT OFF — tapping one ON downloads it through the built-in
        // update path (no bundled asset; "Update all" keeps it fresh).
        // Peter Lowe's classic host list + the uBO quick fixes (the
        // anti-adblock + breakage list).
        for (String[] cat : FilterEngine.DOWNLOAD_CATALOG) {
            rows.add(catalogBuiltIn(cat[0], cat[1]));
        }
        try {
            for (int i = 0; i < prefs.customLists().length(); i++) {
                JSONObject o = prefs.customLists().optJSONObject(i);
                if (o != null) rows.add(customRow(o));
            }
        } catch (Throwable ignored) {}

        Row add = new Row();
        add.icon = R.drawable.ic_plus;
        add.title = getString(R.string.add);
        add.sub = "Add a list by URL (e.g. from filterlists.com)";
        add.click = v -> addListDialog();
        rows.add(add);

        Row upd = new Row();
        upd.icon = R.drawable.ic_reload;
        upd.title = getString(R.string.update_all);
        upd.sub = "Update built-ins + extra lists";
        upd.click = v -> updateAll();
        rows.add(upd);

        Row rules = new Row();
        rules.icon = R.drawable.ic_edit;
        rules.title = "Custom rules";
        rules.sub = "One rule per line (EasyList syntax)";
        rules.click = v -> editCustomRules();
        rows.add(rules);

        setRows(rows);
    }

    /** v1.4.37-beta62 — THE PERFORMANCE PROFILE ROW (the owner's switch —
     *  see build(); the sub line states its own trade so the cut is named
     *  AT the switch, never silent). */
    private Row profileRow() {
        Row r = new Row();
        r.icon = R.drawable.ic_reload;
        r.title = "Performance profile";
        r.sub = "Skips HaGeZi PRO (5.3MB) + trims the generic cosmetic sheet (96→32KB) — Via-class speed. Lists stay individually switchable; turn off anytime.";
        r.switchRow = true;
        r.checked = prefs.b("filterPerfProfile", false);
        r.switchChange = (b, on) -> {
            prefs.set("filterPerfProfile", on);
            Fx.toast(this, on ? "Performance profile ON — skips HaGeZi PRO + trims the cosmetic sheet"
                    : "Performance profile OFF — full protection set");
            // the same debounced coalesce as every list toggle (beta37 P8):
            // the fresh engine state parses ONCE after the trip settles.
            FilterEngine.requestReload(this, "profile");
            refresh();
        };
        return r;
    }

    private Row builtIn(final String key, String name, String sub) {
        Row r = new Row();
        r.icon = R.drawable.ic_filter;
        // v1.3.80 — built-ins are no longer frozen at build time: "Update
        // all" (below) fetches the live list from easylist.to into
        // filtersDir/builtin_<key>.txt and load() prefers it over the bundled
        // asset (with a 100 KB size guard — an error page must never blank the
        // adblock). Show the update date when one is present.
        // v1.4.37-beta22 (P1) — THE ON-DEMAND BUILT-INS: the six big lists
        // left the APK (the size round); the row shows the honest state —
        // "downloading…" while the file is not on disk yet, "off — downloads
        // on enable" when a re-enabled list still has to land. Peter Lowe
        // keeps its bundled asset (the offline floor).
        long ts = prefs.l("listTs_" + key, 0);
        String upd = ts > 0 ? " — updated " + java.text.DateFormat.getDateInstance(
                java.text.DateFormat.SHORT).format(new java.util.Date(ts)) : "";
        // v1.4.37-beta23 (P2) — the on-demand law widened: EVERY built-in
        // whose asset left the APK (easylist/easyprivacy + the four
        // opt-in legs) fetches on enable when its file is missing — the
        // beta22 gate checked only DOWNLOADED_DEFAULTS, which no longer
        // carries the opt-ins.
        boolean isDl = !"peterlowe".equals(key);
        final boolean onDemand = isDl;
        final File df = FilterEngine.builtinUpdateFile(prefs, key);
        String state;
        if (prefs.listEnabled(key)) {
            state = (onDemand && !df.exists()) ? "downloading…" : "enabled";
        } else {
            state = (onDemand && !df.exists())
                    ? "off — downloads on enable" : "disabled";
        }
        r.title = name;
        // v1.4.37-beta62 — THE WEIGHT ROW (the owner's decision data: the
        //  last parse's measured rules + bytes for THIS list, straight from
        //  the engine's weight table — the row names its own cost exactly
        //  where the switch lives; empty until the first load of the
        //  process completes, absent for a list disabled since boot).
        String wt = FilterEngine.listWeightText(key);
        r.sub = sub + " — " + state + (wt.isEmpty() ? "" : " · " + wt) + upd;
        r.switchRow = true;
        r.checked = prefs.listEnabled(key);
        r.switchChange = (b, on) -> {
            prefs.setListEnabled(key, on);
            // the on-demand built-ins fetch on enable when missing (the
            // switch can never claim an enabled list that is not on disk)
            if (on && onDemand && !df.exists()) {
                Fx.toast(this, "Downloading " + name + "…");
                new Thread(() -> {
                    String why = "";
                    try {
                        String txt = FilterEngine.downloadListText(
                                FilterEngine.builtinUpdateUrl(key));
                        if (txt == null) {
                            why = "download failed — check connection";
                        } else if (txt.length() > FilterEngine.builtinGuard(key)) {
                            Fx.writeText(df, txt);
                            prefs.set("listTs_" + key, System.currentTimeMillis());
                        } else {
                            why = "download too small (" + txt.length() / 1000 + " KB)";
                        }
                    } catch (Throwable t) {
                        why = "download failed";
                    }
                    final String fail = why;
                    runOnUiThread(() -> {
                        if (!fail.isEmpty()) Fx.toast(this, name + ": " + fail);
                        // v1.4.37-beta37 (P8) — THE TOGGLE COALESCE: a list
                        // switch routes through the debounced gate (three
                        // toggles in a settings trip = ONE parse after the
                        // run settles — each old instant warmAsync was a
                        // FULL 10-28 s re-parse on the field device).
                        FilterEngine.requestReload(this, "toggles");
                        refresh();
                    });
                }, "bdl-" + key).start();
            } else {
                // v1.4.37-beta37 (P8) — same coalesce for the on-disk toggle.
                FilterEngine.requestReload(this, "toggles");
            }
            refresh();
        };
        return r;
    }

    private Row catalogBuiltIn(final String key, String name) {
        Row r = new Row();
        r.icon = R.drawable.ic_filter;
        boolean on = prefs.listEnabled(key, false);
        File f = FilterEngine.builtinUpdateFile(prefs, key);
        String state = on
                ? (f.exists() ? "enabled" : "downloading…")
                : (f.exists() ? "ready — off" : "off — downloads on enable");
        r.title = name;
        r.sub = "Extra list (downloads on enable) — " + state;
        r.switchRow = true;
        r.checked = on;
        r.switchChange = (b, enable) -> {
            prefs.setListEnabled(key, enable);
            if (enable && !f.exists()) {
                Fx.toast(this, "Downloading " + name + "…");
                new Thread(() -> {
                    String why = "";
                    try {
                        String txt = downloadText(FilterEngine.builtinUpdateUrl(key));
                        String[] cat = FilterEngine.catalogEntry(key);
                        long guard = cat != null ? Long.parseLong(cat[3]) : 100_000L;
                        if (txt == null) {
                            why = "download failed — check connection";
                            prefs.setListEnabled(key, false);
                        } else if (txt.length() > guard) {
                            Fx.writeText(f, txt);
                            prefs.set("listTs_" + key, System.currentTimeMillis());
                        } else {
                            // the download failed the guard — the switch
                            // goes back off rather than claiming a list
                            // that is not there
                            why = "download too small (" + txt.length() / 1000
                                    + " KB) — update the app";
                            prefs.setListEnabled(key, false);
                        }
                    } catch (Throwable t) {
                        why = "download failed";
                        prefs.setListEnabled(key, false);
                    }
                    final String fail = why;
                    runOnUiThread(() -> {
                        if (!fail.isEmpty()) Fx.toast(this, name + ": " + fail);
                        // v1.4.37-beta37 (P8) — the catalog toggle rides the
                        // coalesce gate too (ONE parse after the settings trip).
                        FilterEngine.requestReload(this, "toggles");
                        refresh();
                    });
                }, "catdl-" + key).start();
            } else {
                // v1.4.37-beta37 (P8) — the coalesce gate (see above).
                FilterEngine.requestReload(this, "toggles");
            }
            refresh();
        };
        return r;
    }

    private Row customRow(final JSONObject o) {
        final String file = o.optString("file");
        Row r = new Row();
        r.icon = R.drawable.ic_filter;
        r.title = o.optString("name", file);
        r.sub = o.optString("url") + " — " + (o.optBoolean("enabled", true) ? "enabled" : "disabled");
        r.switchRow = true;
        r.checked = o.optBoolean("enabled", true);
        r.switchChange = (b, on) -> {
            try { o.put("enabled", on); prefs.saveCustomLists(); } catch (Throwable ignored) {}
            // v1.4.37-beta37 (P8) — the custom-list toggle rides the
            // coalesce gate.
            FilterEngine.requestReload(this, "toggles");
            refresh();
        };
        return r;
    }

    private void addListDialog() {
        // v1.4.37-beta6 (WIP 7 P5): the stock input dialog → the ZEN sheet
        final android.widget.LinearLayout body =
                com.bolt.browser.util.Ui.sheetBody(this);
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        final TextView t = new TextView(this);
        t.setText(R.string.add);
        t.setTextSize(18);
        t.setTypeface(com.bolt.browser.util.Ui.medium());
        t.setTextColor(com.bolt.browser.util.Fx.txt(this));
        t.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8));
        body.addView(t, new android.widget.LinearLayout.LayoutParams(-1, -2));
        final EditText et = new EditText(this);
        et.setHint("https://example.com/list.txt");
        et.setSingleLine();
        et.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this));
        et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12));
        body.addView(et, new android.widget.LinearLayout.LayoutParams(-1, -2));
        android.widget.Button add = com.bolt.browser.util.Ui.filled(this, getString(R.string.add));
        add.setOnClickListener(vv -> {
            String u = et.getText().toString().trim();
            if (u.startsWith("http")) downloadList(u);
            if (sheet[0] != null) sheet[0].dismiss();
        });
        android.widget.LinearLayout.LayoutParams alp =
                new android.widget.LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        alp.topMargin = Fx.dp(this, 14);
        body.addView(add, alp);
        sheet[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }


    private void downloadList(final String url) {
        Fx.toast(this, "Downloading list…");
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                c.setConnectTimeout(15000);
                c.setReadTimeout(30000);
                java.io.InputStream in = c.getInputStream();
                java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                byte[] b = new byte[8192];
                int n;
                while ((n = in.read(b)) > 0) bo.write(b, 0, n);
                String txt = new String(bo.toByteArray(), StandardCharsets.UTF_8);
                String name = url;
                int slash = name.lastIndexOf('/');
                if (slash >= 0) name = name.substring(slash + 1);
                String file = "custom_" + System.currentTimeMillis() + "_" + name;
                File f = new File(prefs.filtersDir(), file);
                Fx.writeText(f, txt);
                JSONObject o = new JSONObject();
                o.put("name", name);
                o.put("url", url);
                o.put("file", file);
                o.put("enabled", true);
                prefs.customLists().put(o);
                prefs.saveCustomLists();
                runOnUiThread(() -> {
                    Fx.toast(this, "List added (" + txt.split("\n").length + " lines)");
                    // v1.4.37-beta37 (P8) — the custom-add rides the
                    // coalesce gate (the fresh list parses once).
                    FilterEngine.requestReload(this, "custom-add");
                    refresh();
                });
            } catch (Throwable e) {
                runOnUiThread(() -> Fx.toast(this, "Download failed"));
            }
        }, "listdl").start();
    }

    private void updateAll() {
        Fx.toast(this, "Updating…");
        new Thread(() -> {
            try {
                // v1.3.80 — the BUILT-IN lists update too (they were frozen
                // at build time; the bundled copies ship two weeks stale).
                // Same discipline as the OCR model downloads: https, no
                // redirects followed blindly, and a size guard on the result
                // (a real list is megabytes; an error page is kilobytes).
                // v1.4.37-beta18 (P5): the DOWNLOAD-ONLY catalog rides the
                // same path with its own per-key guard (the uBO quick
                // fixes list is naturally ~30 KB — the old blanket 100 KB
                // guard would have rejected it as an "error page").
                // v1.4.37-beta21 (P2): the seven bundled lists all update
                // through this path with their per-key guards (FilterEngine.
                // builtinGuard); the catalog rides the same loop below.
                java.util.List<String> keys = new java.util.ArrayList<>(
                        java.util.Arrays.asList("easylist", "easyprivacy",
                                "peterlowe", "agmobile", "agurltrack",
                                "agcookie", "hzpro", "antiafk"));
                for (String[] cat : FilterEngine.DOWNLOAD_CATALOG) {
                    if (prefs.listEnabled(cat[0], false) || FilterEngine
                            .builtinUpdateFile(prefs, cat[0]).exists()) {
                        keys.add(cat[0]);
                    }
                }
                for (String key : keys) {
                    try {
                        File f = FilterEngine.builtinUpdateFile(prefs, key);
                        String txt = downloadText(FilterEngine.builtinUpdateUrl(key));
                        String[] cat = FilterEngine.catalogEntry(key);
                        long guard = cat != null ? Long.parseLong(cat[3])
                                : FilterEngine.builtinGuard(key);
                        if (txt != null && txt.length() > guard) {
                            Fx.writeText(f, txt);
                            prefs.set("listTs_" + key, System.currentTimeMillis());
                        }
                    } catch (Throwable ignored) {}
                }
                for (int i = 0; i < prefs.customLists().length(); i++) {
                    org.json.JSONObject o = prefs.customLists().optJSONObject(i);
                    if (o == null || !o.optBoolean("enabled", true)) continue;
                    try {
                        String txt = downloadText(o.optString("url"));
                        if (txt != null && !txt.isEmpty()) {
                            Fx.writeText(new File(prefs.filtersDir(), o.optString("file")), txt);
                        }
                    } catch (Throwable ignored) {}
                }
                runOnUiThread(() -> {
                    // v1.4.37-beta37 (P8) — THE UPDATE-ALL COALESCE: the
                    // fresh lists ride the debounced gate (ONE parse after
                    // the downloads settle — the old warmAsync raced its own
                    // per-list siblings into the gen=1..4 contention).
                    FilterEngine.requestReload(this, "update-all");
                    Fx.toast(this, "Lists updated");
                    refresh();
                });
            } catch (Throwable ignored) {}
        }, "listupd").start();
    }

    /** v1.3.80 — one HTTPS GET as text with sane timeouts, or null. */
    private static String downloadText(String url) {
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(15000);
            c.setReadTimeout(30000);
            java.io.InputStream in = c.getInputStream();
            java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
            byte[] b = new byte[8192];
            int n;
            while ((n = in.read(b)) > 0) bo.write(b, 0, n);
            return new String(bo.toByteArray(), StandardCharsets.UTF_8);
        } catch (Throwable t) {
            return null;
        }
    }

    private void editCustomRules() {
        // v1.4.37-beta6 (WIP 7 P5): the stock editor dialog → the ZEN sheet
        final android.widget.LinearLayout body =
                com.bolt.browser.util.Ui.sheetBody(this);
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        final TextView t = new TextView(this);
        t.setText("Custom rules");
        t.setTextSize(18);
        t.setTypeface(com.bolt.browser.util.Ui.medium());
        t.setTextColor(com.bolt.browser.util.Fx.txt(this));
        t.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8));
        body.addView(t, new android.widget.LinearLayout.LayoutParams(-1, -2));
        final EditText et = new EditText(this);
        et.setText(prefs.s("customRules", ""));
        et.setMinLines(8);
        et.setTypeface(android.graphics.Typeface.MONOSPACE);
        et.setTextSize(14);
        et.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this));
        et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12));
        body.addView(et, new android.widget.LinearLayout.LayoutParams(-1, -2));
        android.widget.Button save = com.bolt.browser.util.Ui.filled(this, getString(R.string.save));
        save.setOnClickListener(vv -> {
            prefs.set("customRules", et.getText().toString());
            Fx.toast(this, "Saved");
            if (sheet[0] != null) sheet[0].dismiss();
        });
        android.widget.LinearLayout.LayoutParams slp =
                new android.widget.LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        slp.topMargin = Fx.dp(this, 14);
        body.addView(save, slp);
        sheet[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }
}
