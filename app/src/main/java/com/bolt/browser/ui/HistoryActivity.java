package com.bolt.browser.ui;

import android.content.Intent;
import android.os.Bundle;

import com.bolt.browser.R;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Ui;

import org.json.JSONArray;
import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;

public class HistoryActivity extends BaseListActivity {

    // v1.4.37-beta83 (P1) — THE BATCH LAW OPT-IN: history rows carry no
    // long-press menu of their own, so the base's long-press entry rides
    // PLUS the header Select action; the single-tap open is untouched.
    @Override
    protected boolean batchSelectEnabled() { return true; }

    @Override
    protected String batchNoun() { return "history entries"; }

    @Override
    protected void onDeleteSelected(List<Object> keys) {
        java.util.ArrayList<String> urls = new java.util.ArrayList<>();
        for (Object k : keys) if (k instanceof String) urls.add((String) k);
        int n = prefs.removeHistoryUrls(urls);
        Fx.toast(this, "Removed " + n + (n == 1 ? " entry" : " entries"));
        refresh();
    }

    @Override
    protected String title() { return getString(R.string.history); }

    @Override
    protected void onCreate(android.os.Bundle b) {
        super.onCreate(b);
        // v1.3.91 — the shared sort pass (newest/oldest/name)
        addSortButton("sortHist", new String[]{
                getString(R.string.sort_newest_first),
                getString(R.string.sort_oldest_first),
                getString(R.string.sort_name_az),
                getString(R.string.sort_name_za)}, this::refresh);
        // v1.4.14 — THE SEARCH PASS: typing filters history rows in real
        // time by title or URL (BaseListActivity.rowMatches over sub)
        addSearchBar();
        // v1.4.37-beta83 (P1) — the batch entry's header door
        addSelectButton();
    }

    @Override
    protected void build() {
        // v1.3.35 empty state
        emptyIcon = R.drawable.ic_history;
        emptyTitleRes = R.string.empty_history_title;
        emptySubRes = R.string.empty_history_sub;
        List<Row> rows = new ArrayList<>();
        JSONArray h = prefs.history();
        // v1.3.91 — collect first, sort, then render (the legacy order was
        // newest-first by construction; the sort pass makes it a choice)
        List<JSONObject> es = new ArrayList<>();
        for (int i = 0; i < h.length(); i++) {
            JSONObject o = h.optJSONObject(i);
            if (o != null) es.add(o);
        }
        if (sortIdx == 1) {
            java.util.Collections.sort(es, (a, b) ->
                    Long.compare(a.optLong("time"), b.optLong("time")));
        } else if (sortIdx == 2 || sortIdx == 3) {
            final boolean az = sortIdx == 2;
            java.util.Collections.sort(es, (a, b) -> az
                    ? String.CASE_INSENSITIVE_ORDER.compare(
                            titleOf(a), titleOf(b))
                    : String.CASE_INSENSITIVE_ORDER.compare(
                            titleOf(b), titleOf(a)));
        } else {
            java.util.Collections.sort(es, (a, b) ->
                    Long.compare(b.optLong("time"), a.optLong("time")));
        }
        SimpleDateFormat f = new SimpleDateFormat("MMM d, HH:mm", Locale.getDefault());
        for (JSONObject o : es) {
            final String url = o.optString("url");
            String title = o.optString("title");
            String when = f.format(new Date(o.optLong("time")));
            Row r = new Row();
            r.icon = R.drawable.ic_history;
            r.title = title == null || title.isEmpty() ? url : title;
            r.sub = when + " — " + url;
            r.key = url;   // v1.4.37-beta83 (P1): the batch key
            r.click = v -> {
                // v1.4.14 — the incognito return route (Ui.browserOpenIntent):
                // history opened from the incognito side stays incognito
                startActivity(Ui.browserOpenIntent(this, url));
                finish();
            };
            rows.add(r);
        }
        if (rows.isEmpty()) {
            Row r = new Row();
            r.icon = R.drawable.ic_history;
            r.title = getString(R.string.empty);
            rows.add(r);
        }
        setRowsAnimated(rows);   // v1.3.91: the sort flip glides
        actionBtn.setVisibility(android.view.View.VISIBLE);
        actionBtn.setImageResource(R.drawable.ic_delete);
        // v1.4.37-beta6 (WIP 7 P5): the stock AlertDialog → the ZEN choice
        // sheet (the §5 law: no stock popups anywhere)
        actionBtn.setOnClickListener(v ->
                com.bolt.browser.util.Ui.choiceSheet(this, "Clear all history?",
                        new String[]{getString(R.string.delete),
                                getString(android.R.string.cancel)}, -1, (w) -> {
                            if (w == 0) {
                                prefs.clearHistory();
                                refresh();
                            }
                        }));
    }

    private String titleOf(JSONObject o) {
        String t = o.optString("title");
        String u = o.optString("url");
        return t == null || t.isEmpty() ? (u == null ? "" : u) : t;
    }
}
