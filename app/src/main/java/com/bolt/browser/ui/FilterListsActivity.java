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
        // v1.4.37-beta63 — THE PRESET PICKER (the owner's directive: "make
        // 4 filter presets in the surface setting shield. Make it Fast,
        // Balanced, Strong, Ultra" — the owner's own names). The
        // single-choice rows at the TOP of the screen (Shield -> Filter
        // lists, <=2 taps — the most-hunted-settings law), REPLACING
        // beta62's two-state profileRow: the perf-profile switch retires
        // INTO the preset (the migration preserves protection exactly for
        // every state). Each row names its tier's TRADE and its LIVE
        // rules/MB from the weight table (the cut is named AT the switch,
        // never silent). The single pref filterPreset derives the
        // effective list set below, the cosmetic budget, the
        // scriptlet/procedural gates and the wave law (Fast has NO heavy
        // wave — the load IS complete). A manual list toggle moves the
        // state to "Custom" (the row below shows it); re-selecting a
        // preset re-derives.
        // v1.4.37-beta89 (P0) — THE BALANCED ROW RETIRES (the owner's
        // order: "FilterLists drop Balanced"): the pill owns the 4-stop
        // surface (Off/Fast/Strong/Ultra) and the picker keeps its own
        // two named rows — Low (fast) + uBlock; a legacy "balanced" pref
        // migrates to strong at the read door (Prefs). The middle tiers
        // (strong/ultra) live on the shield pill; this screen's rows are
        // the speed tier, the everything tier, and the user's own lists.
        String preset = prefs.filterPreset();
        // v1.4.37-beta66 (ROOT 2) — the Fast row NAMES the EasyList
        // inclusion (a NAMED protection increase for speed, never
        // silent): Fast now blocks the display-ad workload
        // (doubleclick/googlesyndication-class) from page 1 — the tier
        // earns its name by blocking the garbage, not by skipping
        // protection.
        // v1.4.37-beta72 (uBlock port round) — TWO LEVELS: Low,
        // uBlock (the beta89 retirement drops the middle row). The first
        // uses the basic (light) set; the second is full-on uBlock (every
        // list, uncapped sheet, scriptlets, procedural matchers, the
        // element blocker and the hard popup).
        // v1.4.37-beta117 (P2, zai-1) (P2, zai-1) — THE UNIFIED ENUM ON THE DEEP PAGE TOO: the
        // same four stops as the shield pill (Off / Low / Strong / Ultra),
        // exactly one checked (r.checked = id.equals(preset) — no
        // fall-through). LOW = the old Low (fast) tier; ULTRA = the full
        // list set (the old uBlock row merged into it — the owner's (c)).
        rows.add(presetRow(preset, "", "Off",
                "No ad-blocking: the master switch off (the shield pill's first stop)"));
        rows.add(presetRow(preset, "low", "Low",
                "Via-class speed WITH ad-blocking: the 4 light lists + EasyList "
                        + "(~3MB — the display-ads blocked from page 1), site-only "
                        + "cosmetic, no scriptlets, no heavy wave"));
        rows.add(presetRow(preset, "strong", "Strong",
                "The balanced protection: the Low set + AdGuard cookie/privacy "
                        + "(~78K rules, no HaGeZi), scriptlets + text matchers"));
        rows.add(presetRow(preset, "ultra", "Ultra",
                "The full list set: every built-in + uBlock Origin lists, "
                        + "AdGuard Base, HaGeZi Ultimate; full parse on first "
                        + "load; the 128 KB per-page cosmetic cap (the beta87 "
                        + "field cap — the full set under the prime law), all "
                        + "scriptlets + procedural filters"));
        if ("custom".equals(preset)) {
            Row c = new Row();
            c.icon = R.drawable.ic_edit;
            c.title = "Custom";
            String wt = FilterEngine.presetWeightText("custom");
            c.sub = "Your own list picks — the preset re-derives when you "
                    + "re-select above" + (wt.isEmpty() ? "" : " · " + wt);
            c.radioRow = true;
            c.checked = true;
            c.click = v -> Fx.toast(this,
                    "Custom: your own list set — pick a preset above to re-derive");
            rows.add(c);
        }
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

    /** v1.4.37-beta63 — THE PRESET ROW (the picker's single-choice row:
     *  the radio check marks the active tier; the click writes the one
     *  pref, re-fires the first-run fetch for lists the tier needs but
     *  does not have on disk — the on-demand download law: a preset
     *  never claims a list that is not there — and routes through the
     *  SAME debounced coalesce as every list toggle (ONE re-parse after
     *  the trip; beta37 P8). The live weight rides the ACTIVE tier's
     *  row only — the weight table speaks for the tier that ran under
     *  it (every row's trade line already names its expected MB). */
    private Row presetRow(String preset, String id, String name, String trade) {
        Row r = new Row();
        r.icon = R.drawable.ic_filter;
        r.section = "".equals(id) ? "Filter preset" : null;   // beta117 P2: the section header rides the FIRST row (Off)
        r.title = name;
        String wt = id.equals(preset) ? FilterEngine.presetWeightText(id) : "";
        // beta89 P0 — the balanced default note retired with the row (a
        // legacy "balanced" pref reads as strong at the door, so no row
        // ever needs the tag again)
        r.sub = trade + (wt.isEmpty() ? "" : " · " + wt);
        r.radioRow = true;
        r.checked = id.equals(preset);
        r.hint = "One pref derives the list set, the cosmetic budget, the "
                + "scriptlet/text-matcher gates and the wave law. Manual "
                + "list toggles below move to Custom; re-selecting re-derives.";
        // v1.4.37-beta119 (zai-B, P1.5) — THE COMPATIBILITY NOTE on the
        // Ultra row (the owner's YouTube report): Ultra never blocks
        // YouTube's video hosts or the major sites' essentials — kept by
        // removing Bolt's own cover lines on the video resolver (beta118),
        // NOT by a whitelist. The other rows keep the plain hint.
        if ("ultra".equals(id)) {
            r.hint = r.hint + " Under Ultra, YouTube's video hosts and the major "
                    + "sites' essential hosts are never blocked (compatibility "
                    + "kept without a whitelist — beta118).";
        }
        r.click = v -> {
            if (id.equals(preset) && !"".equals(id)) return;   // already the running tier
            if ("".equals(id)) {
                // beta117 P2: the Off row IS the shield pill's first stop
                // (master ad-block off + the tunnel's own state + the
                // pending preset reload cancelled — applyShieldDetent(0)'s
                // law, reached from the deep page)
                prefs.setFilterPreset("");
                prefs.setAdblock(false);
                try { com.bolt.browser.util.TunnelBlock.apply(this); } catch (Throwable ignored) {}
                try { FilterEngine.cancelPendingPresetReload(this, "off"); } catch (Throwable ignored) {}
                refresh();
                return;
            }
            prefs.setFilterPreset(id);
            prefs.setAdblock(true);
            // v1.4.37-beta87 — THE PRESET GEN BUMP (the owner's live-apply
            // law — the pill's commit door has it; the picker rides the same
            // law): the commit rides the fingerprint's pgen so the coalesced
            // load NEVER reads skip=unchanged — the parse always publishes,
            // the warm sweep fires, the post-parse reload applies the tier
            // to the live tab without a restart.
            try { FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
            Fx.toast(this, name + " — " + trade);
            // v1.4.37-beta64 — THE TUNNEL SYNCS WITH THE TIER (the
            // fast-path round's own law): fast CLEARS the loopback proxy
            // override (no request pays the hop; blocks answer the
            // interceptor directly), every other tier re-installs it (the
            // beta63 connection-level law byte-identical). The same sync
            // rides the engine's on-warm listener in BrowserActivity, so
            // every load completion re-asserts the tier's own state.
            try { com.bolt.browser.util.TunnelBlock.syncPreset(this); }
            catch (Throwable ignored) {}
            // the on-demand law: fetch lists the new tier needs but does
            // not have on disk (idempotent — nothing missing, no fetch).
            try { FilterEngine.fetchMissingAsync(this); } catch (Throwable ignored) {}
            // v1.4.37-beta88 (Round 1.1) — THE INSTANT SWAP FIRST (the same
            // law as the pill's commit door): a cached tier's compiled
            // build goes live HERE — O(1), zero parsing, no delayed
            // reload; only a miss routes through the debounced parse
            // (its publish records the build — the next commit swaps).
            boolean swapped = false;
            try { swapped = FilterEngine.tryPresetSwap(this); }
            catch (Throwable ignored) {}
            if (!swapped) {
                // the same debounced coalesce as every list toggle (beta37 P8):
                // ONE re-parse after the trip settles.
                FilterEngine.requestReload(this, "preset");
            }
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
        // v1.4.37-beta63 — THE EFFECTIVE READ: under a named preset the
        // row shows the DERIVED state (the preset owns the set); the raw
        // list_ prefs speak only under "custom".
        boolean on = prefs.filterListOn(key);
        String state;
        if (on) {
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
        // v1.4.37-beta119 (zai-B, P1.5) — THE TIER WORDS: the row names the
        // presets that carry this list (derived from the engine's own
        // predicate, never a hand-written table) — the owner's ask "show
        // which lists are in ultra"
        r.sub = sub + " — " + state + " · in " + FilterEngine.tierMembership(key)
                + (wt.isEmpty() ? "" : " · " + wt) + upd;
        r.switchRow = true;
        r.checked = on;
        r.switchChange = (b, on2) -> {
            // v1.4.37-beta63 — THE CUSTOM SNAPSHOT: a manual toggle under
            // a named preset first writes all eight list prefs to the
            // current DERIVED values (the visible change stays exactly the
            // one list the user touched), then applies this toggle and
            // moves the state to "custom" (shown — the preset re-derives
            // on re-select).
            prefs.snapshotFilterLists();
            prefs.setListEnabled(key, on2);
            prefs.setFilterPreset("custom");
            // the on-demand built-ins fetch on enable when missing (the
            // switch can never claim an enabled list that is not on disk)
            if (on2 && onDemand && !df.exists()) {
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
        // v1.4.37-beta72 (uBlock round) — the ublock tier includes the whole
        // catalog (uBlock Origin lists + AdGuard Base + HaGeZi Ultimate):
        // the row reads ON under ublock and names the tier's own ride.
        boolean tierOn = FilterEngine.presetCatalogOn(prefs.filterPreset(), key);
        boolean on = prefs.listEnabled(key, false) || tierOn;
        File f = FilterEngine.builtinUpdateFile(prefs, key);
        // v1.4.37-beta64 — THE FAST-TRUTH RIDE WORD (the fast-truth round's
        // honest surface): under the fast preset the catalog legs do NOT
        // parse (the 305K-rule catalog leak this round killed — the tier's
        // ~12K-rule ready build is the weight the picker's Fast row
        // names); the row NAMES the ride state so the gate is never
        // silent — the user's own opt-in switch keeps its state and the
        // legs parse again the moment the tier moves off fast.
        // v1.4.37-beta87 — THE CATALOG SCOPE (the owner's perf law, dated:
        // "CATALOG NOT EVERY TIER"): the catalog rows now parse ONLY under
        // ultra/ublock (derived) or the custom tier (the explicit opt-in) —
        // balanced/strong/fast parse NONE (the 306K-rule pair rode every
        // bounded tier under the beta64 law: strong's ~673K-rule / 10 s
        // parse / 333MB PSS read; the perf round kills it). The word now
        // names the REAL ride; the row's opt-in switch keeps its state and
        // the legs parse again the moment the tier moves to Ultra (or the
        // user's own Custom set).
        // v1.4.37-beta88 (Round 1.1, dated supersedes the beta87 ultra half
        // — the owner's order verbatim: "REMOVE ... the 300k catalog from
        // strong/ultra DEFAULTS"): ultra joins the bounded tiers — the
        // catalog rows ride ONLY the legacy uBlock tier (derived) and the
        // custom tier's explicit opt-in. The pill's four stops parse
        // NONE, whatever the row's switch state (the owner's own device
        // carries the opted-in pair; the shrink is the point). The row
        // names the real ride honestly.
        // v1.4.37-beta89 (P0) — the balanced arm of the detector RETIRES
        // with the stop (the read door migrates the value; the arm was
        // dead code the same day).
        boolean boundedTier = "low".equals(prefs.filterPreset())
                || "strong".equals(prefs.filterPreset())
                || "ultra".equals(prefs.filterPreset());
        String state = on
                ? (f.exists() ? "enabled" : "downloading…")
                : (f.exists() ? "ready — off" : "off — downloads on enable");
        if (tierOn) state = (f.exists() ? "enabled" : "downloading…")
                // v1.4.37-beta119 (zai-B): the uBlock tier merged INTO Ultra
                // (beta117) — the caption names the live tier
                + " — part of the Ultra tier";
        if (on && boundedTier)
            // v1.4.37-beta119 (zai-B): "uBlock" is Ultra since the beta117
            // unification — the ride word names the live tier
            state = state + " — rides in Custom + Ultra tiers only";
        r.title = name;
        r.sub = "Extra list (downloads on enable) — " + state;
        r.switchRow = true;
        r.checked = on;
        r.switchChange = (b, enable) -> {
            if (FilterEngine.presetCatalogOn(prefs.filterPreset(), key)) {
                // the ultra tier owns the whole catalog: a manual off is
                // refused with the honest word (switch to Low for the
                // manual opt-in mode — beta89: the Balanced row is gone).
                // v1.4.37-beta119 (zai-B): the toast names the live tier
                // (uBlock merged into Ultra at beta117 — the probe's E4
                // caught the last user-facing dead word).
                if (!enable) Fx.toast(this,
                        "Part of the Ultra tier — pick Low to turn it off");
                refresh();
                return;
            }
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
        // v1.4.37-beta64 — the custom downloaded lists ride the same
        // fast-truth law as the catalog legs (named at the row, never a
        // silent cut): they parse in every tier EXCEPT fast.
        // v1.4.37-beta89 (P0) — the caption word rides the 4-stop pill:
        // the tier above Low is Strong now (Balanced retired), so the
        // honest ride word names the Low tier's boundary, not a dead stop.
        String cdState = o.optBoolean("enabled", true) ? "enabled" : "disabled";
        if (o.optBoolean("enabled", true) && "low".equals(prefs.filterPreset()))
            cdState = cdState + " — rides above the Low tier";
        r.sub = o.optString("url") + " — " + cdState;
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
                    if (prefs.listEnabled(cat[0], false)
                            || FilterEngine.presetCatalogOn(
                                    prefs.filterPreset(), cat[0])
                            || FilterEngine
                            .builtinUpdateFile(prefs, cat[0]).exists()) {
                        keys.add(cat[0]);
                    }
                }
                // v1.4.37-beta64 — THE CATALOG REFRESH RIDES THE SAME LAW
                // as the parse (the fast-truth gate): under the fast
                // preset the catalog + custom downloaded lists do not
                // parse (loadInner's own gate) — refreshing them would
                // re-download megabytes the tier never reads (the owner's
                // adguardbase 2.9MB + hageziult 6.2MB on a mobile link).
                // A tier switch off fast resumes the refreshes through
                // the same paths (the built-ins' own 24h auto-update law
                // is untouched — it never carried the catalog keys).
                boolean fastTier = "low".equals(prefs.filterPreset());
                if (fastTier) {
                    for (String[] cat : FilterEngine.DOWNLOAD_CATALOG) {
                        keys.remove(cat[0]);
                    }
                }
                for (String key : keys) {
                    try {
                        // v1.4.37-beta63 — the preset's wire cost: an OFF
                        // tier list stays as-is on disk (no re-download of
                        // 5.3MB the engine is not parsing — the refresh
                        // rides the 24h auto-update once the list turns on).
                        // The gate owns the PRESET-DERIVED built-ins only:
                        // the catalog legs are the user's own opt-ins and
                        // ride beside every tier (they refresh always).
                        boolean presetDerived = false;
                        for (String bk : FilterEngine.BUILTIN_KEYS)
                            if (bk.equals(key)) { presetDerived = true; break; }
                        if (presetDerived && !prefs.filterListOn(key)) continue;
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
                    if (fastTier) continue;   // v1.4.37-beta64: the custom downloaded lists ride the same fast gate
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
        et.setTypeface(com.bolt.browser.util.Ui.mono());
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
