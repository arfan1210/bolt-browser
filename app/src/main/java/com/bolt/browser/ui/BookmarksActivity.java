package com.bolt.browser.ui;

import android.content.Intent;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.appcompat.app.AlertDialog;

import com.bolt.browser.R;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Ui;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

/** Bookmarks with folders: navigate in/out, add into any folder, move/rename/delete. */
public class BookmarksActivity extends BaseListActivity {

    /** "" = root */
    protected String curFolder = "";

    // v1.4.37-beta83 (P1) — THE BATCH LAW OPT-IN: the bookmark rows keep
    // their long-press OPTIONS sheet (rename/move/delete — the entry
    // rides the header Select action alone; the sheet stays reachable on
    // long-press even while a selection is live, by the base's own law).
    @Override
    protected boolean batchSelectEnabled() { return true; }

    @Override
    protected String batchNoun() { return "bookmarks"; }

    @Override
    protected void onDeleteSelected(List<Object> keys) {
        // v1.4.37-beta85 (ALSO FIX): the toast counts only SUCCESS — a key
        // the store never carried (a duplicate selection id, a row that
        // left between the tap and the sweep) no longer inflates the
        // announced number (removeBookmark answers since this round).
        int n = 0;
        for (Object k : keys) if (k instanceof String) {
            if (prefs.removeBookmark((String) k)) n++;
        }
        Fx.toast(this, "Removed " + n + (n == 1 ? " bookmark" : " bookmarks"));
        refresh();
    }

    /** v1.3.91 — the sort labels every list screen shares (downloads adds
     *  the two size rows; the order of the first four is identical
     *  everywhere = the consistency ask). */
    protected static final String[] SORTS = {
            null, null, null, null };   // filled in onCreate (needs strings)

    @Override
    protected String title() { return getString(R.string.bookmarks); }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        SORTS[0] = getString(R.string.sort_newest_first);
        SORTS[1] = getString(R.string.sort_oldest_first);
        SORTS[2] = getString(R.string.sort_name_az);
        SORTS[3] = getString(R.string.sort_name_za);
        // v1.3.91 — the SORT pass: the same glyph + sheet as downloads /
        // history / saved pages; the choice persists per screen.
        addSortButton("sortBm", SORTS, this::refresh);
        // v1.4.14 — THE SEARCH PASS: typing filters bookmark rows (and
        // folder rows — they are rows too) in real time by title or URL
        addSearchBar();
        // folder-aware back navigation (rewired after BaseListActivity's finish())
        findViewById(R.id.btn_g_back).setOnClickListener(v -> {
            // v1.4.37-beta83 (P1) — a live selection exits FIRST
            if (selMode) { exitSelection(); return; }
            if (!curFolder.isEmpty()) {
                curFolder = "";
                refresh();
            } else {
                finish();
            }
        });
        // v1.4.37-beta83 (P1) — the batch entry's header door (the rows'
        // own long-press menus stay untouched)
        addSelectButton();
    }

    @Override
    protected void build() {
        // v1.3.35 empty state
        emptyIcon = R.drawable.ic_bookmark;
        emptyTitleRes = R.string.empty_bookmarks_title;
        emptySubRes = R.string.empty_bookmarks_sub;
        List<Row> rows = new ArrayList<>();
        final JSONArray bm = prefs.bookmarks();

        if (curFolder.isEmpty()) {
            // folders first
            for (final String folder : prefs.bookmarkFolders()) {
                Row fr = new Row();
                fr.icon = R.drawable.ic_folder;
                fr.title = folder;
                fr.sub = prefs.bookmarkCountIn(folder) + " bookmarks";
                fr.click = v -> {
                    curFolder = folder;
                    refresh();
                };
                fr.longClick = v -> {
                    folderOptions(folder);
                    return true;
                };
                rows.add(fr);
            }
        } else {
            // ".. up" row
            Row up = new Row();
            up.icon = R.drawable.ic_arrow_up;
            up.title = curFolder;
            up.sub = getString(R.string.root_folder);
            up.click = v -> {
                curFolder = "";
                refresh();
            };
            rows.add(up);
        }

        for (int i = 0; i < bm.length(); i++) {
            JSONObject o = bm.optJSONObject(i);
            if (o == null) continue;
            final String url = o.optString("url");
            final String title = o.optString("title");
            if (!curFolder.isEmpty() && !curFolder.equals(o.optString("folder", ""))) continue;
            if (curFolder.isEmpty() && !o.optString("folder", "").isEmpty()) continue;
            Row r = new Row();
            r.icon = R.drawable.ic_bookmark;
            r.title = title == null || title.isEmpty() ? url : title;
            r.sub = url;
            r.key = url;   // v1.4.37-beta83 (P1): the batch key (folders never select)
            r.click = v -> {
                // v1.4.14 — the incognito return route: a bookmark opened
                // from the incognito side returns to IncognitoActivity
                // (Ui.browserOpenIntent), never the normal browser
                startActivity(Ui.browserOpenIntent(this, url));
                finish();
            };
            final String fTitle = title == null || title.isEmpty() ? url : title;
            r.longClick = v -> {
                bookmarkOptions(url, fTitle);
                return true;
            };
            rows.add(r);
        }
        // v1.3.91 — THE SORT: folders stay pinned above; the bookmark
        // rows themselves reorder (newest is the legacy default order —
        // addBookmark appends, so reversed = newest; name sorts are
        // case-insensitive). A pure reorder glides through
        // setRowsAnimated; any structural change (add/delete/navigate)
        // falls back to the plain rebuild.
        final List<Row> bmRows = rows.subList(curFolder.isEmpty()
                ? Math.min(prefs.bookmarkFolders().size(), rows.size())
                : 1, rows.size());
        java.util.Comparator<Row> cmp = null;
        if (sortIdx == 0) {
            cmp = (a, b) -> Long.compare(timeOfUrl(b.sub), timeOfUrl(a.sub));
        } else if (sortIdx == 1) {
            cmp = (a, b) -> Long.compare(timeOfUrl(a.sub), timeOfUrl(b.sub));
        }
        if (sortIdx == 2 || sortIdx == 3) {
            final boolean az = sortIdx == 2;
            cmp = (a, b) -> az
                    ? String.CASE_INSENSITIVE_ORDER.compare(a.title, b.title)
                    : String.CASE_INSENSITIVE_ORDER.compare(b.title, a.title);
        }
        if (cmp != null) {
            try { java.util.Collections.sort(bmRows, cmp); } catch (Throwable ignored) {}
        }
        if (rows.isEmpty()) {
            Row r = new Row();
            r.icon = R.drawable.ic_bookmark;
            r.title = getString(R.string.empty);
            rows.add(r);
        }
        setRowsAnimated(rows);   // v1.3.91: a pure sort reorder glides; else full rebuild
        // keep the header in sync when navigating folders
        TextView tv = findViewById(R.id.tv_g_title);
        if (tv != null) {
            tv.setText(curFolder.isEmpty() ? getString(R.string.bookmarks) : curFolder);
            tv.setGravity(Gravity.CENTER_VERTICAL);
        }
        actionBtn.setVisibility(View.VISIBLE);
        actionBtn.setImageResource(R.drawable.ic_plus);
        actionBtn.setOnClickListener(v -> addBookmarkDialog("", "", ""));
    }

    /** v1.3.91 — the bookmark's saved time by url (0 when the entry
     *  predates the time field — sorts as "oldest", the honest slot). */
    private long timeOfUrl(String url) {
        try {
            JSONArray bm = prefs.bookmarks();
            for (int i = 0; i < bm.length(); i++) {
                JSONObject o = bm.optJSONObject(i);
                if (o != null && o.optString("url").equals(url)) {
                    return o.optLong("time", 0L);
                }
            }
        } catch (Throwable ignored) {}
        return 0L;
    }

    /** long-press menu for one bookmark */
    protected void bookmarkOptions(final String url, final String title) {
        // v1.4.37-beta11 (P3): the bookmark row menu joins THE ZEN ACTION
        // SHEET family (the glyph wells + the red destructive tail); the
        // handlers ride byte-identical from the beta8 dispatch.
        List<Ui.ActionRow> rows = new ArrayList<>();
        rows.add(new Ui.ActionRow(R.drawable.ic_open_new,
                getString(R.string.open_in_new_tab),
                "Open it in a fresh tab (the incognito side stays incognito).",
                false, () -> {
                    // v1.4.14 — open-in-new-tab rides the same return
                    // route (incognito side stays incognito)
                    startActivity(Ui.browserOpenIntent(this, url));
                    finish();
                }));
        rows.add(new Ui.ActionRow(R.drawable.ic_folder,
                getString(R.string.move_to_folder),
                "File it under a folder (or make a new one).", false,
                () -> pickFolderFor(url)));
        rows.add(new Ui.ActionRow(R.drawable.ic_edit, getString(R.string.rename),
                "A new name for the bookmark.", false, () ->
                Ui.inputSheet(this, getString(R.string.rename),
                        getString(R.string.title_label), title,
                        getString(R.string.save), name -> {
                            prefs.renameBookmark(url, name.trim());
                            refresh();
                        })));
        rows.add(new Ui.ActionRow(R.drawable.ic_trash, getString(R.string.delete),
                "Remove the bookmark — undo puts it back at its slot.", true, () -> {
                    // v1.4.6 — DELETE + UNDO (the user's ask: an undo
                    // for "deleting anything, be it tab, shortcut,
                    // bookmark, saved pages etc."; the v1.3.91
                    // shortcut/folder pattern): the row is captured
                    // whole with its GLOBAL index, and Undo puts it
                    // back at the same slot inside the 3.5 s window.
                    org.json.JSONObject gone = null;
                    int goneAt = -1;
                    try {
                        JSONArray all = prefs.bookmarks();
                        for (int i = 0; i < all.length(); i++) {
                            org.json.JSONObject o = all.optJSONObject(i);
                            if (o != null && o.optString("url").equals(url)) {
                                gone = o;
                                goneAt = i;
                                break;
                            }
                        }
                    } catch (Throwable ignored) {}
                    prefs.removeBookmark(url);
                    refresh();
                    if (gone != null) {
                        final org.json.JSONObject back = gone;
                        final int at = goneAt;
                        Ui.snackbar(this, getString(R.string.bookmark_removed),
                                getString(R.string.undo), () -> {
                                    try {
                                        prefs.insertBookmark(Math.min(at,
                                                prefs.bookmarks().length()), back);
                                        refresh();
                                    } catch (Throwable ignored) {}
                                }, Ui.UNDO_MS, null);
                    }
                }));
        Ui.actionSheet(this, title, "Your saved pages", null, rows);
    }

    protected void pickFolderFor(final String url) {
        final List<String> folders = prefs.bookmarkFolders();
        List<String> opts = new ArrayList<>();
        opts.add(getString(R.string.root_folder));
        opts.addAll(folders);
        opts.add(getString(R.string.new_folder));
        // v1.4.37-beta8 (P6): the stock folder picker -> the ZEN choice
        // sheet + input sheet
        Ui.choiceSheet(this, getString(R.string.move_to_folder),
                opts.toArray(new String[0]), -1, w -> {
                    if (w == opts.size() - 1) {
                        Ui.inputSheet(this, getString(R.string.new_folder),
                                getString(R.string.title_label), "",
                                getString(R.string.add), name -> {
                                    prefs.moveBookmark(url, name.trim());
                                    refresh();
                                });
                    } else if (w == 0) {
                        prefs.moveBookmark(url, "");
                        refresh();
                    } else {
                        prefs.moveBookmark(url, folders.get(w - 1));
                        refresh();
                    }
                });
    }

    /** long-press menu for a folder */
    protected void folderOptions(final String folder) {
        // v1.4.37-beta11 (P3): the folder menu joins THE ZEN ACTION SHEET
        // family; the handlers ride byte-identical.
        List<Ui.ActionRow> rows = new ArrayList<>();
        rows.add(new Ui.ActionRow(R.drawable.ic_edit, getString(R.string.rename),
                "A new name for the folder.", false, () ->
                Ui.inputSheet(this, getString(R.string.rename),
                        getString(R.string.title_label), folder,
                        getString(R.string.save), name -> {
                            prefs.renameFolder(folder, name.trim());
                            refresh();
                        })));
        rows.add(new Ui.ActionRow(R.drawable.ic_trash, getString(R.string.delete_folder),
                "Remove the folder — its bookmarks move to the root.", true, () -> {
                    prefs.deleteFolder(folder);
                    refresh();
                }));
        Ui.actionSheet(this, folder, "A bookmark folder", null, rows);
    }

    /** add dialog with optional folder choice; prefilled when launched from the browser */
    protected void addBookmarkDialog(String preTitle, String preUrl, String preFolder) {
        int txt = Fx.txt(this);
        int dim = Fx.dim(this);
        LinearLayout wrap = new LinearLayout(this);
        wrap.setOrientation(LinearLayout.VERTICAL);
        int p = Fx.dp(this, 20);
        wrap.setPadding(p, p / 2, p, 0);
        final EditText etTitle = new EditText(this);
        etTitle.setHint(R.string.name);
        etTitle.setText(preTitle);
        etTitle.setTextColor(txt);
        wrap.addView(etTitle, new LinearLayout.LayoutParams(-1, -2));
        final EditText etUrl = new EditText(this);
        etUrl.setHint("https://…");
        etUrl.setText(preUrl);
        etUrl.setTextColor(txt);
        wrap.addView(etUrl, new LinearLayout.LayoutParams(-1, -2));
        // folder row
        LinearLayout frow = new LinearLayout(this);
        frow.setOrientation(LinearLayout.HORIZONTAL);
        frow.setGravity(Gravity.CENTER_VERTICAL);
        frow.setPadding(0, Fx.dp(this, 6), 0, 0);
        TextView fl = new TextView(this);
        fl.setText(R.string.folder);
        fl.setTextColor(dim);
        fl.setTextSize(14);
        frow.addView(fl, new LinearLayout.LayoutParams(-2, -2));
        final String[] chosen = {preFolder == null ? "" : preFolder};
        final TextView fname = new TextView(this);
        fname.setText(chosen[0].isEmpty() ? getString(R.string.root_folder) : chosen[0]);
        fname.setTextColor(Fx.accentText(this));
        fname.setTextSize(14);
        fname.setTypeface(com.bolt.browser.util.Ui.bold());
        fname.setPadding(Fx.dp(this, 8), 0, Fx.dp(this, 8), 0);
        frow.addView(fname, new LinearLayout.LayoutParams(0, -2, 1f));
        frow.setOnClickListener(v -> {
            final List<String> folders = prefs.bookmarkFolders();
            if (curFolder != null && !curFolder.isEmpty() && !folders.contains(curFolder)) {
                folders.add(curFolder);
            }
            List<String> opts = new ArrayList<>();
            opts.add(getString(R.string.root_folder));
            opts.addAll(folders);
            opts.add(getString(R.string.new_folder));
            // v1.4.37-beta8 (P6): the stock folder picker + add form ->
            // the ZEN choice sheet + form sheet
            Ui.choiceSheet(BookmarksActivity.this, getString(R.string.folder),
                    opts.toArray(new String[0]), -1, w2 -> {
                        if (w2 == opts.size() - 1) {
                            Ui.inputSheet(BookmarksActivity.this,
                                    getString(R.string.new_folder),
                                    getString(R.string.title_label), "",
                                    getString(R.string.add), name -> {
                                        chosen[0] = name.trim();
                                        fname.setText(chosen[0].isEmpty()
                                                ? getString(R.string.root_folder) : chosen[0]);
                                    });
                        } else if (w2 == 0) {
                            chosen[0] = "";
                            fname.setText(R.string.root_folder);
                        } else {
                            chosen[0] = folders.get(w2 - 1);
                            fname.setText(chosen[0]);
                        }
                    });
        });
        wrap.addView(frow, new LinearLayout.LayoutParams(-1, -2));
        Ui.showFormSheet(this, getString(R.string.add_bookmark),
                java.util.Collections.singletonList(wrap), getString(R.string.add), () -> {
                    String title = etTitle.getText().toString().trim();
                    String u = etUrl.getText().toString().trim();
                    if (title.isEmpty()) title = Fx.hostOf(u);
                    if (u.startsWith("http")) {
                        prefs.addBookmark(title, u, chosen[0]);
                        refresh();
                        return true;
                    }
                    Fx.toast(this, "Enter a full https:// address");
                    return false;
                });
    }
}
