package com.bolt.browser.ui;

import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.View;
import android.widget.ImageButton;
import android.widget.LinearLayout;
import android.widget.TextView;

import androidx.recyclerview.widget.GridLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.bolt.browser.R;
import com.bolt.browser.core.DownloadEngine;
import com.bolt.browser.util.Fx;

import java.util.ArrayList;
import java.util.List;

/**
 * Download manager UI backed by Bolt's own download engine.
 *
 * v1.3.59 — THE REDESIGN (see ui/DlAdapter.kt for the full field report):
 * the rendering moved into the Kotlin DlAdapter — day-grouped sections
 * (Active strip + Today / Yesterday / dates), a compact one-line list row
 * with a preview tile and a single primary button, and a square-preview
 * CARD GRID with a header toggle (persisted pref "dlAsCards"). Long-press
 * opens the modern action sheet (DlSheet: open / share / copy link /
 * pause / retry / remove) instead of the old AlertDialog.
 *
 * What stayed from the earlier eras: the engine listener + 500 ms refresh
 * loop while anything is active (v1.3.10), the category chips with live
 * counts + "Retry all" (v1.3.40), and clear-finished (action button). */
public class DownloadsActivity extends BaseListActivity implements DownloadEngine.Listener {

    private final Handler ui = new Handler(Looper.getMainLooper());
    private boolean refreshing = false;
    private List<DownloadEngine.Item> items = new ArrayList<>();

    // ---- v1.3.59: the Kotlin adapter + grid/list plumbing ----
    private DlAdapter dlAd;
    private GridLayoutManager glm;
    private ImageButton viewBtn;
    private boolean cards;

    // ---- v1.4.37-beta85 (the merge, dec 3): ONE selection state —
    // FEAT's check-circles + ONE bar (Select all / Clear-adjacent Done /
    // Share / Pause-Resume / Retry / Remove). wip beta83's own duplicate
    // machine (selBtn + BatchBar.show) is RETIRED here: the shared
    // BatchBar stays the BaseListActivity family's law, Downloads rides
    // its richer own bar instead — no duplicate bar can ever stack.
    private boolean selecting = false;
    private final java.util.LinkedHashSet<Long> selectedIds = new java.util.LinkedHashSet<>();
    private ImageButton selectBtn;
    private View catBar, selBar, batchBar;
    private TextView selInfo, selToggle, batchShare, batchPause, batchRetry, batchRemove;

    // ---- v1.3.40 (round-4 #8): category tabs + retry-all ----
    private static final String[] CATS = {"all", "docs", "images", "video", "audio", "apk", "arch"};
    private static final String[] CAT_LABELS = {"All", "Docs", "Images", "Video", "Audio", "APK", "Archives"};
    private String cat = "all";
    private final java.util.HashMap<String, TextView> catChips = new java.util.HashMap<>();
    private TextView retryAllChip;
    /** v1.4.20 — the ask-every-time toggle chip ("Ask every time" on /
     *  "Direct download" off) at the head of the category row. */
    private TextView askChip;
    /** v1.3.91 — the sort choice (0 newest / 1 oldest / 2 name A-Z /
     *  3 name Z-A / 4 largest / 5 smallest), persisted as "sortDl". */
    private int sortMode = 0;
    /** the sort labels (built once — reload() runs every 500 ms while
     *  anything is active; the array was rebuilt per tick). */
    private String[] sortLabels;

    @Override
    protected String title() { return getString(R.string.downloads); }

    @Override
    protected void build() {
        // v1.3.35 empty state (rows are driven by reload() through the adapter)
        emptyIcon = R.drawable.ic_download;
        emptyTitleRes = R.string.empty_downloads_title;
        emptySubRes = R.string.empty_downloads_sub;
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // v1.3.59: the redesigned list — DlAdapter (Kotlin) on a grid layout
        // manager that spans 2 for cards and collapses to 1 column for the
        // compact list (headers always span everything)
        cards = prefs.b("dlAsCards", true);
        dlAd = new DlAdapter(this, new DlAdapter.Host() {
            @Override
            public void onPrimary(DownloadEngine.Item it) { primary(it); }
            @Override
            public void onOptions(DownloadEngine.Item it) {
                DlSheet.INSTANCE.show(DownloadsActivity.this, it);
            }
            @Override
            public boolean isSelecting() { return selecting; }
            @Override
            public boolean isSelected(long id) { return selectedIds.contains(id); }
            @Override
            public void onToggleSelect(DownloadEngine.Item it) { toggleSelection(it); }
        });
        glm = new GridLayoutManager(this, 2);
        glm.setSpanSizeLookup(new GridLayoutManager.SpanSizeLookup() {
            @Override
            public int getSpanSize(int pos) {
                return dlAd.isHeader(pos) || !dlAd.getCards() ? 2 : 1;
            }
        });
        rv.setLayoutManager(glm);
        rv.setAdapter(dlAd);

        actionBtn.setImageResource(R.drawable.ic_delete);
        actionBtn.setOnClickListener(v -> confirmClearFinished());
        buildViewToggle();
        // v1.4.37-beta85 (the merge, dec 3): wip's separate header Select
        // door (buildSelectButton) is GONE — feat's selectBtn (built inside
        // buildViewToggle) is the ONE entry into the ONE selection machine.
        buildCatRow();
        buildSelectionBar();
        buildBatchBar();
        // v1.3.91 — the shared sort pass (the same glyph + sheet as
        // bookmarks / history / saved pages; downloads adds the size rows)
        sortLabels = new String[]{
                getString(R.string.sort_newest_first),
                getString(R.string.sort_oldest_first),
                getString(R.string.sort_name_az),
                getString(R.string.sort_name_za),
                getString(R.string.sort_largest_first),
                getString(R.string.sort_smallest_first)};
        sortMode = prefs.i("sortDl", 0);
        addSortButton("sortDl", sortLabels, () -> {
            sortMode = sortIdx;
            reload();
        });
        reload();
        // v1.4.15 — THE LISTENER LAW. The activity implements
        // DownloadEngine.Listener and dutifully removes itself in onDestroy,
        // but never REGISTERED: the UI was deaf to engine events and leaned
        // entirely on the 500 ms refreshLoop poll (progress arrived up to
        // half a second late, and "switch tabs and back" felt disconnected
        // or reset). Registered here, onDownloadsChanged() drives reload()
        // the instant a download starts / advances / completes. addListener is
        // contains()-guarded (idempotent), so the onResume re-arm is free.
        DownloadEngine.get(this).addListener(this);
    }

    @Override
    protected void onResume() {
        super.onResume();
        // v1.4.15: belt-and-braces — re-arm the event feed every resume (the
        // engine's listener set is process-global; the contains() guard makes
        // the double registration a no-op). Events that fired while paused
        // already reloaded through onDownloadsChanged()'s ui.post.
        DownloadEngine.get(this).addListener(this);
    }

    // ---------------------------------------------------------------- v1.3.59 view toggle

    /** the card/list segmented icon next to the clear-finished action —
     *  the same cards-vs-list vocabulary as the tab switcher, persisted. */
    private void buildViewToggle() {
        try {
            LinearLayout header = (LinearLayout) actionBtn.getParent();
            viewBtn = new ImageButton(this);
            viewBtn.setBackgroundResource(R.drawable.bg_item_round);
            viewBtn.setImageResource(cards ? R.drawable.ic_dl_rows : R.drawable.ic_dl_grid);
            viewBtn.setOnClickListener(v -> {
                cards = !cards;
                prefs.set("dlAsCards", cards);
                restyleViewToggle();
                dlAd.setCards(cards);
                com.bolt.browser.util.Ui.tap(v);
            });
            viewBtn.setColorFilter(Fx.tint(this));
            header.addView(viewBtn, Math.max(0, header.indexOfChild(actionBtn)));
            // batch-select toggle (check mark enters selection mode)
            selectBtn = new ImageButton(this);
            selectBtn.setBackgroundResource(R.drawable.bg_item_round);
            selectBtn.setImageResource(R.drawable.ic_check);
            selectBtn.setContentDescription(getString(R.string.select_downloads));
            selectBtn.setColorFilter(Fx.tint(this));
            selectBtn.setVisibility(View.GONE);
            selectBtn.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                if (selecting) exitSelection(); else enterSelection();
            });
            header.addView(selectBtn, Math.max(0, header.indexOfChild(actionBtn)));
        } catch (Throwable ignored) {}
    }

    private void restyleViewToggle() {
        try {
            viewBtn.setImageResource(cards ? R.drawable.ic_dl_rows : R.drawable.ic_dl_grid);
            viewBtn.setColorFilter(Fx.tint(this));
        } catch (Throwable ignored) {}
    }

    /** tap = the state's primary action (open / resume / retry / pause). */
    private void primary(DownloadEngine.Item it) {
        DownloadEngine eng = DownloadEngine.get(this);
        switch (it.status) {
            case DownloadEngine.ST_DONE: DlSheet.INSTANCE.openFile(this, it); break;
            case DownloadEngine.ST_PAUSED: eng.resume(it.id); break;
            case DownloadEngine.ST_FAILED: eng.retry(it.id); break;
            default: eng.pause(it.id); break;
        }
    }

    // ---------------------------------------------------------------- v1.3.40 category tabs

    /** a horizontally scrolling chip row under the header: All / Docs /
     *  Images / Video / Audio / APK / Archives (with counts), plus a
     *  "Retry all" chip that appears while anything sits FAILED. */
    private void buildCatRow() {
        try {
            LinearLayout root = (LinearLayout) rv.getParent();
            android.widget.HorizontalScrollView hsv = new android.widget.HorizontalScrollView(this);
            hsv.setHorizontalScrollBarEnabled(false);
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            int h = Fx.dp(this, 4);
            row.setPadding(Fx.dp(this, 14), h, Fx.dp(this, 14), h);
            hsv.addView(row, new android.widget.HorizontalScrollView.LayoutParams(
                    -2, -2));
            for (int i = 0; i < CATS.length; i++) {
                final String key = CATS[i];
                TextView chip = new TextView(this);
                chip.setText(CAT_LABELS[i]);
                chip.setTextSize(13);
                chip.setTypeface(com.bolt.browser.util.Ui.medium());
                chip.setPadding(Fx.dp(this, 14), h, Fx.dp(this, 14), h);
                chip.setOnClickListener(v -> {
                    cat = key;
                    restyleChips();
                    reload();
                });
                LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
                lp.rightMargin = Fx.dp(this, 6);
                row.addView(chip, lp);
                catChips.put(key, chip);
            }
            retryAllChip = new TextView(this);
            retryAllChip.setText(R.string.retry);
            retryAllChip.setTextSize(13);
            retryAllChip.setTypeface(com.bolt.browser.util.Ui.medium());
            retryAllChip.setPadding(Fx.dp(this, 14), h, Fx.dp(this, 14), h);
            retryAllChip.setVisibility(View.GONE);
            retryAllChip.setOnClickListener(v -> {
                DownloadEngine eng = DownloadEngine.get(this);
                int n = 0;
                for (DownloadEngine.Item it : eng.list())
                    if (it.status == DownloadEngine.ST_FAILED) { eng.retry(it.id); n++; }
                if (n > 0) Fx.toast(this, "Retrying " + n + " download" + (n == 1 ? "" : "s"));
            });
            row.addView(retryAllChip, new LinearLayout.LayoutParams(-2, -2));
            // v1.4.20 — THE ASK-EVERY-TIME TOGGLE (user-approved default
            // ASK): tapping flips the downloadAsk pref — every door (http,
            // blob:, data:) rides the rename + destination dialog when on,
            // and the v1.4.16 direct paths when off. The chip labels the
            // STATE, not the action, so the row never lies.
            askChip = new TextView(this);
            askChip.setTextSize(13);
            askChip.setTypeface(com.bolt.browser.util.Ui.medium());
            askChip.setPadding(Fx.dp(this, 14), h, Fx.dp(this, 14), h);
            askChip.setOnClickListener(v -> {
                boolean nv = !prefs.downloadAsk();
                prefs.setDownloadAsk(nv);
                restyleAskChip();
                com.bolt.browser.util.Ui.tap(v);
                Fx.toast(this, nv ? "Downloads will ask every time"
                        : "Downloads will save directly");
            });
            row.addView(askChip, new LinearLayout.LayoutParams(-2, -2));
            restyleAskChip();
            catBar = hsv;
            root.addView(hsv, 1);   // between the header and the list
            restyleChips();
        } catch (Throwable ignored) {}
    }

    // ---------------------------------------------------------------- batch selection

    /** the selection status row that replaces the category chips while
     *  picking downloads: count + Select all / Deselect all + Done. */
    private void buildSelectionBar() {
        try {
            LinearLayout root = (LinearLayout) rv.getParent();
            LinearLayout bar = new LinearLayout(this);
            bar.setOrientation(LinearLayout.HORIZONTAL);
            bar.setGravity(android.view.Gravity.CENTER_VERTICAL);
            int side = Fx.dp(this, 14);
            int v = Fx.dp(this, 6);
            bar.setPadding(side, v, side, v);
            selInfo = new TextView(this);
            selInfo.setTextSize(13);
            selInfo.setTypeface(com.bolt.browser.util.Ui.medium());
            selInfo.setTextColor(Fx.txt(this));
            bar.addView(selInfo, new LinearLayout.LayoutParams(0, -2, 1f));
            selToggle = new TextView(this);
            selToggle.setTextSize(13);
            selToggle.setTypeface(com.bolt.browser.util.Ui.medium());
            selToggle.setTextColor(Fx.accent(this));
            selToggle.setPadding(Fx.dp(this, 12), v, Fx.dp(this, 12), v);
            selToggle.setBackgroundResource(R.drawable.bg_item_round);
            bar.addView(selToggle, new LinearLayout.LayoutParams(-2, -2));
            TextView done = new TextView(this);
            done.setText(R.string.done);
            done.setTextSize(13);
            done.setTypeface(com.bolt.browser.util.Ui.medium());
            done.setTextColor(Fx.accent(this));
            done.setPadding(Fx.dp(this, 12), v, Fx.dp(this, 12), v);
            done.setBackgroundResource(R.drawable.bg_item_round);
            done.setOnClickListener(x -> {
                com.bolt.browser.util.Ui.tap(x);
                exitSelection();
            });
            bar.addView(done, new LinearLayout.LayoutParams(-2, -2));
            selBar = bar;
            bar.setVisibility(View.GONE);
            root.addView(bar, 1);
        } catch (Throwable ignored) {}
    }

    /** the bottom batch-action bar: Share / Pause / Retry / Remove. */
    private void buildBatchBar() {
        try {
            LinearLayout root = (LinearLayout) rv.getParent();
            LinearLayout bar = new LinearLayout(this);
            bar.setOrientation(LinearLayout.HORIZONTAL);
            bar.setGravity(android.view.Gravity.CENTER_VERTICAL);
            int p = Fx.dp(this, 10);
            bar.setPadding(p, Fx.dp(this, 6), p, p);
            batchShare = batchButton(bar, R.string.share, v -> batchShare());
            batchPause = batchButton(bar, R.string.pause_dl, v -> batchPause());
            batchRetry = batchButton(bar, R.string.retry, v -> batchRetry());
            batchRemove = batchButton(bar, R.string.remove, v -> batchRemove());
            batchBar = bar;
            bar.setVisibility(View.GONE);
            root.addView(bar, new LinearLayout.LayoutParams(-1, -2));
        } catch (Throwable ignored) {}
    }

    private TextView batchButton(LinearLayout bar, int labelRes, View.OnClickListener click) {
        TextView b = new TextView(this);
        b.setText(labelRes);
        b.setTextSize(13);
        b.setGravity(android.view.Gravity.CENTER);
        b.setTypeface(com.bolt.browser.util.Ui.medium());
        b.setBackgroundResource(R.drawable.bg_item_round);
        b.setClickable(true);
        b.setOnClickListener(click);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, Fx.dp(this, 42), 1f);
        lp.setMargins(Fx.dp(this, 3), 0, Fx.dp(this, 3), 0);
        bar.addView(b, lp);
        return b;
    }

    private void enterSelection() {
        selecting = true;
        selectedIds.clear();
        dlAd.notifyDataSetChanged();
        updateSelectionUi();
        Fx.toast(this, getString(R.string.select_hint));
    }

    // v1.4.37-beta85 (the merge's drift fix, named by the compile leg):
    // the P0 merge made this private while the beta85 BaseListActivity
    // hardening kept the base's own exitSelection() protected — the
    // override visibility must match (javac's law).
    @Override
    protected void exitSelection() {
        selecting = false;
        selectedIds.clear();
        dlAd.notifyDataSetChanged();
        reload();
    }

    private void toggleSelection(DownloadEngine.Item it) {
        if (!selectedIds.remove(it.id)) selectedIds.add(it.id);
        dlAd.notifyDataSetChanged();
        updateSelectionUi();
    }

    private void updateSelectionUi() {
        try {
            boolean hasItems = !items.isEmpty();
            if (selectBtn != null) {
                selectBtn.setVisibility(selecting || hasItems ? View.VISIBLE : View.GONE);
                selectBtn.setImageResource(selecting ? R.drawable.ic_close : R.drawable.ic_check);
                selectBtn.setContentDescription(getString(
                        selecting ? R.string.exit_selection : R.string.select_downloads));
                selectBtn.setColorFilter(Fx.tint(this));
            }
            if (selBar != null) selBar.setVisibility(selecting ? View.VISIBLE : View.GONE);
            if (catBar != null) catBar.setVisibility(selecting ? View.GONE : View.VISIBLE);
            if (batchBar != null) batchBar.setVisibility(selecting ? View.VISIBLE : View.GONE);
            if (!selecting) return;
            selInfo.setText(getString(R.string.selected_count, selectedIds.size()));
            boolean all = hasItems && selectedIds.size() == items.size();
            selToggle.setText(all ? getString(R.string.deselect_all)
                    : getString(R.string.select_all, items.size()));
            selToggle.setOnClickListener(v -> {
                if (all) selectedIds.clear();
                else for (DownloadEngine.Item it : items) selectedIds.add(it.id);
                dlAd.notifyDataSetChanged();
                updateSelectionUi();
            });
            int shareN = 0, pauseN = 0, retryN = 0;
            for (DownloadEngine.Item it : pickSelected()) {
                if (it.status == DownloadEngine.ST_DONE) shareN++;
                if (it.status == DownloadEngine.ST_RUNNING
                        || it.status == DownloadEngine.ST_QUEUED) pauseN++;
                if (it.status == DownloadEngine.ST_FAILED
                        || it.status == DownloadEngine.ST_PAUSED) retryN++;
            }
            styleBatch(batchShare, shareN > 0, false);
            styleBatch(batchPause, pauseN > 0, false);
            styleBatch(batchRetry, retryN > 0, false);
            styleBatch(batchRemove, selectedIds.size() > 0, true);
            TextView t = findViewById(R.id.tv_g_title);
            if (t != null) t.setText(getString(R.string.selected_count, selectedIds.size()));
        } catch (Throwable ignored) {}
    }

    private void styleBatch(TextView b, boolean enabled, boolean danger) {
        try {
            if (b == null) return;
            b.setEnabled(enabled);
            b.setAlpha(enabled ? 1f : 0.38f);
            b.setTextColor(!enabled ? Fx.dim(this)
                    : danger ? 0xFFDC2626 : Fx.accent(this));
        } catch (Throwable ignored) {}
    }

    private List<DownloadEngine.Item> pickSelected() {
        List<DownloadEngine.Item> out = new ArrayList<>();
        for (DownloadEngine.Item it : DownloadEngine.get(this).list()) {
            if (selectedIds.contains(it.id)) out.add(it);
        }
        return out;
    }

    private void batchShare() {
        try {
            List<DownloadEngine.Item> picks = new ArrayList<>();
            for (DownloadEngine.Item it : pickSelected()) {
                if (it.status == DownloadEngine.ST_DONE
                        && it.finalUri != null && !it.finalUri.isEmpty()) picks.add(it);
            }
            if (picks.isEmpty()) {
                Fx.toast(this, getString(R.string.share_selected_empty));
                return;
            }
            DownloadEngine eng = DownloadEngine.get(this);
            ArrayList<android.net.Uri> uris = new ArrayList<>();
            String mime = null;
            boolean mixed = false;
            for (DownloadEngine.Item it : picks) {
                android.content.Intent view = eng.openFileIntent(it);
                if (view == null || view.getData() == null) continue;
                uris.add(view.getData());
                String t = view.getType();
                if (mime == null) mime = t;
                else if (t == null || !mime.equals(t)) mixed = true;
            }
            if (uris.isEmpty()) {
                Fx.toast(this, getString(R.string.share_selected_empty));
                return;
            }
            if (uris.size() == 1) {
                android.content.Intent send = new android.content.Intent(
                        android.content.Intent.ACTION_SEND);
                send.setType(mime == null ? "*/*" : mime);
                send.putExtra(android.content.Intent.EXTRA_STREAM, uris.get(0));
                send.addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION);
                startActivity(android.content.Intent.createChooser(send, getString(R.string.share)));
                return;
            }
            android.content.Intent send = new android.content.Intent(
                    android.content.Intent.ACTION_SEND_MULTIPLE);
            send.setType(mixed || mime == null ? "*/*" : mime);
            send.putExtra(android.content.Intent.EXTRA_STREAM, uris);
            send.addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION);
            android.content.ClipData clip = android.content.ClipData.newUri(
                    getContentResolver(), "downloads", uris.get(0));
            for (int i = 1; i < uris.size(); i++)
                clip.addItem(new android.content.ClipData.Item(uris.get(i)));
            send.setClipData(clip);
            startActivity(android.content.Intent.createChooser(send, getString(R.string.share)));
        } catch (Throwable e) {
            Fx.toast(this, getString(R.string.share_selected_empty));
        }
    }

    private void batchPause() {
        DownloadEngine eng = DownloadEngine.get(this);
        int n = 0;
        for (DownloadEngine.Item it : pickSelected()) {
            if (it.status == DownloadEngine.ST_RUNNING
                    || it.status == DownloadEngine.ST_QUEUED) { eng.pause(it.id); n++; }
        }
        if (n == 0) Fx.toast(this, getString(R.string.nothing_to_do));
        reload();
    }

    private void batchRetry() {
        DownloadEngine eng = DownloadEngine.get(this);
        int n = 0;
        for (DownloadEngine.Item it : pickSelected()) {
            if (it.status == DownloadEngine.ST_FAILED
                    || it.status == DownloadEngine.ST_PAUSED) { eng.resume(it.id); n++; }
        }
        if (n == 0) Fx.toast(this, getString(R.string.nothing_to_do));
        reload();
    }

    private void batchRemove() {
        final List<DownloadEngine.Item> picks = pickSelected();
        // v1.4.37-beta85 (the merge, dec 3): the Delete-at-0 guard — an
        // empty selection never reaches the confirm sheet.
        if (picks.isEmpty()) return;
        final DownloadEngine eng = DownloadEngine.get(this);
        com.bolt.browser.util.Ui.askSheet(this,
                getString(R.string.remove_selected_q, picks.size()),
                getString(R.string.remove), getString(R.string.cancel), () -> {
                    // v1.4.37-beta85 (the merge, dec 3): REMOVE = wip's
                    // deleteWithFile AFTER the confirm (entry + partial +
                    // THE STORED FILE; running/queued rows cancel-then-
                    // remove inside it) — feat's entry-only delete left
                    // the finished files on disk.
                    for (DownloadEngine.Item it : picks) eng.deleteWithFile(it.id);
                    selecting = false;
                    selectedIds.clear();
                    dlAd.notifyDataSetChanged();
                    reload();
                });
    }

    /** the ask-every-time chip's label + look follows the live pref */
    private void restyleAskChip() {
        try {
            if (askChip == null) return;
            boolean on = prefs.downloadAsk();
            askChip.setText(on ? "Ask every time" : "Direct download");
            askChip.setBackgroundResource(on ? R.drawable.bg_chip_active : R.drawable.bg_chip);
            askChip.setTextColor(on ? Fx.accent(this) : Fx.dim(this));
        } catch (Throwable ignored) {}
    }

    private void restyleChips() {
        try {
            for (java.util.Map.Entry<String, TextView> e : catChips.entrySet()) {
                boolean on = e.getKey().equals(cat);
                e.getValue().setBackgroundResource(on ? R.drawable.bg_chip_active : R.drawable.bg_chip);
                e.getValue().setTextColor(on ? Fx.accent(this) : Fx.dim(this));
            }
        } catch (Throwable ignored) {}
    }

    /** bucket an item by MIME type / file extension — v1.3.59: delegated to
     *  the Kotlin DlTypes so the screen, the shelf and the adapter share
     *  ONE vocabulary. */
    private String catOf(DownloadEngine.Item it) {
        return DlTypes.INSTANCE.catOf(it.mime, it.name);
    }

    // ---------------------------------------------------------------- data + refresh

    private void reload() {
        List<DownloadEngine.Item> all = DownloadEngine.get(this).list();
        // v1.3.40: apply the category filter + refresh chip counts
        items = new ArrayList<>();
        int[] counts = new int[CATS.length];
        int failed = 0;
        for (DownloadEngine.Item it : all) {
            String c = catOf(it);
            for (int i = 1; i < CATS.length; i++) if (CATS[i].equals(c)) counts[i]++;
            counts[0]++;
            if (it.status == DownloadEngine.ST_FAILED) failed++;
            if (cat.equals("all") || cat.equals(c)) items.add(it);
        }
        for (int i = 0; i < CATS.length; i++) {
            TextView chip = catChips.get(CATS[i]);
            if (chip != null) chip.setText(CAT_LABELS[i] + " " + counts[i]);
        }
        if (retryAllChip != null) {
            retryAllChip.setVisibility(failed > 0 ? View.VISIBLE : View.GONE);
            if (failed > 0) retryAllChip.setText(getString(R.string.retry) + " all (" + failed + ")");
        }
        // v1.3.91 — THE SORT: the day-grouped model only makes sense in
        // time order; a name/size sort renders ONE flat section ("Sorted
        // by …") instead of misleading day headers over reordered rows
        java.util.Collections.sort(items, (a, b) -> {
            switch (sortMode) {
                case 1: return Long.compare(a.time, b.time);
                case 2: return String.CASE_INSENSITIVE_ORDER.compare(a.name, b.name);
                case 3: return String.CASE_INSENSITIVE_ORDER.compare(b.name, a.name);
                case 4: return Long.compare(b.total, a.total);
                case 5: return Long.compare(a.total, b.total);
                default: return Long.compare(b.time, a.time);
            }
        });
        // v1.3.59: the grouped model (Active strip + day sections) is built
        // inside the adapter; v1.3.91: a name/size sort renders ONE honest
        // flat header and the sort flip ANIMATES (notifyItemMoved glide)
        String flatLabel = sortMode > 0 && sortLabels != null
                && sortMode < sortLabels.length ? sortLabels[sortMode] : null;
        if (selecting) {
            java.util.HashSet<Long> visible = new java.util.HashSet<>();
            for (DownloadEngine.Item it : items) visible.add(it.id);
            selectedIds.retainAll(visible);
        }
        dlAd.submit(items, sortMode != 0, flatLabel, sortMode != 0);
        showEmpty(items.isEmpty());   // v1.3.35: modern empty state
        boolean hasFinished = false;
        for (DownloadEngine.Item it : items) {
            if (it.status == DownloadEngine.ST_DONE) { hasFinished = true; break; }
        }
        actionBtn.setVisibility(!selecting && hasFinished ? View.VISIBLE : View.GONE);
        updateSelectionUi();
        TextView t = findViewById(R.id.tv_g_title);
        if (t != null && !selecting) t.setText(getString(R.string.downloads) + " ("
                + (cat.equals("all") ? items.size() : items.size() + "/" + all.size()) + ")");
        ui.removeCallbacks(refreshLoop);
        if (DownloadEngine.get(this).anyActive()) ui.postDelayed(refreshLoop, 500);
    }

    private final Runnable refreshLoop = new Runnable() {
        @Override
        public void run() {
            if (isFinishing() || isDestroyed()) return;
            if (refreshing) return;
            refreshing = true;
            reload();
            refreshing = false;
        }
    };

    @Override
    public void onDownloadsChanged() {
        ui.post(() -> {
            if (isFinishing() || isDestroyed() || refreshing) return;
            refreshing = true;
            reload();
            refreshing = false;
        });
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        DownloadEngine.get(this).removeListener(this);
        ui.removeCallbacks(refreshLoop);
    }

    // ---------------------------------------------------------------- helpers

    private void confirmClearFinished() {
        int finished = 0;
        for (DownloadEngine.Item it : items) if (it.status == DownloadEngine.ST_DONE) finished++;
        if (finished == 0) return;
        final DownloadEngine eng = DownloadEngine.get(this);
        // v1.4.37-beta8 (P6): the stock confirm -> the ZEN ask sheet
        com.bolt.browser.util.Ui.askSheet(this, getString(R.string.clear_finished_q) + " (" + finished + ")",
                getString(R.string.yes), getString(R.string.no), () -> {
                    // v1.4.37-beta21 (P4, serial audit) — THE SCOPE MATCHES
                    // THE COUNT: the confirmed number counts the ACTIVE
                    // CATEGORY's finished items, but the old loop deleted
                    // every finished download in the registry — a
                    // "Clear finished (1)?" on the Images chip wiped
                    // finished APKs from every other category too. The
                    // delete rides the same filter the count did.
                    for (DownloadEngine.Item it : eng.list()) {
                        if (it.status == DownloadEngine.ST_DONE
                                && ("all".equals(cat) || catOf(it).equals(cat))) {
                            eng.delete(it.id);
                        }
                    }
                    reload();
                });
    }
}
