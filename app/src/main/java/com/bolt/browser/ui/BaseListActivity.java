package com.bolt.browser.ui;

import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.bolt.browser.R;
import com.bolt.browser.util.BatchBar;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;
import com.bolt.browser.util.PressFx;
import com.bolt.browser.util.Ui;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Base for all list pages.
 *
 * v1.3.34 — THE MODERN LIST. Field report on v1.3.33: "deep settings …
 * lack polish and look early 2000 era windows xp style." The XP feel was
 * structural, not just colors:
 *  - bare 22dp gray icons floating next to text → now every row's icon sits
 *    in a 40dp ACCENT-TINTED rounded container (the Google Settings /
 *    LibreTube signature look; runtime accent applies);
 *  - rows were transparent ripple strips on the window background → now
 *    each row is a rounded surface CARD with a hairline outline, inset from
 *    the screen edge, separated by gaps (bg_row.xml + the spacing
 *    decoration below — the LibreTube settings grouping);
 *  - the Holo-era android.widget.Switch → Ui.ModernSwitch everywhere;
 *  - values were plain colored text → now accent pill chips;
 *  - bold-everything → sans-serif-medium titles, regular body.
 *
 * Rows can carry a {@code section} label (renders as a dim medium-weight
 * header above the row) so long pages group visually.
 */
public abstract class BaseListActivity extends AppCompatActivity {

    public static class Row {
        public int icon;
        public String title, sub, value;
        /** v1.3.39: long-press explainer (the "every button explains itself" pass) */
        public String hint;
        /** optional section label rendered above this row */
        public String section;
        public View.OnClickListener click;
        public View.OnLongClickListener longClick;
        public boolean switchRow;
        public boolean checked;
        public android.widget.CompoundButton.OnCheckedChangeListener switchChange;
        public boolean chevron = true;
        /** v1.4.37-beta63 — THE RADIO ROW (the preset picker's single-choice
         *  shape): the end slot carries a check mark — ACCENT when this
         *  row is the active pick, transparent otherwise (the column stays
         *  aligned); the row's click rides the normal click path (no
         *  switch, no chevron). */
        public boolean radioRow;
        /** v1.4.37-beta11 (P4) — THE DESTRUCTIVE FAMILY: a danger row
         *  paints its icon + title the muted red (isolated by the caller
         *  in its own bottom card — Gemini's deep settings spec). */
        public boolean danger;
        /** v1.4.37-beta83 (P1) — THE BATCH KEY: the row's identity in
         *  the selection set (a url, a download id, a host). Null = this
         *  row never selects (folders, ".. up" rows, bulk actions). */
        public Object key;
    }

    protected Prefs prefs;
    protected RecyclerView rv;
    protected BaseAdapter adapter = new BaseAdapter();
    protected TextView emptyView;
    protected ImageButton actionBtn;
    private final List<Object> items = new ArrayList<>();

    // ---- v1.3.91 — the SORT pass (the field report: "add sorting option
    // for downloads, bookmarks, saved pages etc. Make the experience
    // full, not half and consistent throughout. Ensure to use
    // satisfactory animations and polishing") ----
    /** the header's sort button (built by [addSortButton]; the same glyph
     *  on every list screen — the consistency ask). */
    protected ImageButton sortBtn;
    /** the persisted sort index for THIS screen ("sortDl"/"sortBm"/…);
     *  -1 = this screen has no sorting. */
    protected int sortIdx = -1;

    /** v1.3.91 — wire the sort button into the header. [key] persists the
     *  choice, [labels] are the sheet's options (index 0 = the default —
     *  newest), [onSort] re-runs the screen's build with the new order
     *  (call [setRowsAnimated] inside it for the move animation). */
    protected void addSortButton(final String key, final String[] labels,
            final Runnable onSort) {
        try {
            LinearLayout header = (LinearLayout) actionBtn.getParent();
            sortBtn = new ImageButton(this);
            sortBtn.setBackgroundResource(R.drawable.bg_item_round);
            sortBtn.setImageResource(R.drawable.ic_sort);
            sortBtn.setColorFilter(Fx.tint(this));
            sortIdx = prefs.i(key, 0);
            sortBtn.setOnClickListener(v -> {
                com.bolt.browser.util.Ui.tap(v);
                // v1.4.37-beta6 (WIP 7 P5): the stock single-choice
                // AlertDialog → the ZEN choice sheet (the §5 law)
                com.bolt.browser.util.Ui.choiceSheet(BaseListActivity.this,
                        getString(R.string.sort_by_list), labels,
                        Math.max(0, sortIdx), (w) -> {
                            if (w != sortIdx) {
                                sortIdx = w;
                                prefs.set(key, w);
                                onSort.run();
                            }
                        });
            });
            // keep the sort button right of the existing action/view buttons
            header.addView(sortBtn, Math.max(0, header.indexOfChild(actionBtn)));
        } catch (Throwable ignored) {}
    }

    // ---- v1.4.14 — THE SEARCH PASS (bookmarks & history: the field
    // report "no way to search through saved bookmarks or browsing
    // history") ----
    /** the header's search field (null = this screen has no search). */
    protected EditText searchBox;
    /** the UNFILTERED model of the last build(); the search pass filters
     *  THIS in place — no re-read of prefs per keystroke, so even a long
     *  history stays keystroke-fast. */
    protected List<Row> fullRows = new ArrayList<>();
    /** the live query ("" = show everything). */
    protected String searchQuery = "";

    /** v1.4.14 — wire a search bar under the header (opt-in: History and
     *  Bookmarks call this in onCreate). Typing filters the screen's rows
     * IN REAL TIME by title or sub (URL/date) — see rowMatches; clearing
     * the box restores the full list. The bar rides the same bg_urlbar
     * skin the omnibox field wears and a matching clear (X) affordance. */
    protected void addSearchBar() {
        try {
            LinearLayout header = (LinearLayout) actionBtn.getParent();
            LinearLayout root = (LinearLayout) header.getParent();
            LinearLayout bar = new LinearLayout(this);
            bar.setOrientation(LinearLayout.HORIZONTAL);
            bar.setGravity(android.view.Gravity.CENTER_VERTICAL);
            EditText et = new EditText(this);
            et.setBackgroundResource(R.drawable.bg_urlbar);
            et.setHint(R.string.search);
            et.setTextSize(15);
            et.setSingleLine(true);
            et.setPadding(Fx.dp(this, 12), Fx.dp(this, 10), Fx.dp(this, 8), Fx.dp(this, 10));
            et.setTextColor(Fx.txt(this));
            et.setHintTextColor(Fx.dim(this));
            try {
                ImageView glyph = new ImageView(this);
                glyph.setImageResource(R.drawable.ic_search);
                glyph.setColorFilter(Fx.tint(this));
                LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(
                        Fx.dp(this, 18), Fx.dp(this, 18));
                glp.rightMargin = Fx.dp(this, 8);
                glp.leftMargin = Fx.dp(this, 12);
                bar.addView(glyph, glp);
                et.setPadding(0, Fx.dp(this, 10), Fx.dp(this, 8), Fx.dp(this, 10));
            } catch (Throwable ignored) {}
            bar.addView(et, new LinearLayout.LayoutParams(0, -2, 1f));
            ImageButton clear = new ImageButton(this);
            clear.setImageResource(R.drawable.ic_close);
            clear.setBackgroundResource(R.drawable.bg_item_round);
            clear.setColorFilter(Fx.dim(this));
            clear.setVisibility(View.GONE);
            clear.setOnClickListener(v -> et.setText(""));
            bar.addView(clear, new LinearLayout.LayoutParams(
                    Fx.dp(this, 34), Fx.dp(this, 34)));
            et.addTextChangedListener(new TextWatcher() {
                public void afterTextChanged(Editable s) {
                    searchQuery = s.toString();
                    clear.setVisibility(s.length() == 0 ? View.GONE : View.VISIBLE);
                    applySearch();
                }
                public void beforeTextChanged(CharSequence a, int b, int c, int d) {}
                public void onTextChanged(CharSequence a, int b, int c, int d) {}
            });
            searchBox = et;
            LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(-1, -2);
            int side = Fx.dp(this, 14);
            blp.setMargins(side, Fx.dp(this, 2), side, Fx.dp(this, 6));
            root.addView(bar, Math.max(1, root.indexOfChild(rv)));
        } catch (Throwable ignored) {}
    }

    /** v1.4.14 — the live filter pass: renders the rows of [fullRows] that
     *  match the live query (all of them when the query is blank). */
    protected void applySearch() {
        String q = searchQuery == null ? "" : searchQuery.trim().toLowerCase(Locale.ROOT);
        List<Row> out = new ArrayList<>();
        for (Row r : fullRows) if (rowMatches(r, q)) out.add(r);
        renderRows(out, q);
    }

    /** the default match rule: case-insensitive substring on title or sub
     *  (for history/bookmarks, sub carries the URL — so "by URL or title"
     *  is one rule). Placeholder rows (no click, no switch — the "Empty"
     *  line) never match a query. */
    protected boolean rowMatches(Row r, String q) {
        if (q == null || q.isEmpty()) return true;
        if (r.click == null && !r.switchRow && r.longClick == null) return false;
        return (r.title != null && r.title.toLowerCase(Locale.ROOT).contains(q))
                || (r.sub != null && r.sub.toLowerCase(Locale.ROOT).contains(q));
    }

    /** v1.3.91 — THE ANIMATED REFRESH: like setRows, but a PURE REORDER of
     *  the same rows (the sort flip) animates through notifyItemMoved so
     *  the cards glide to their new homes (RecyclerView's built-in item
     *  animator); anything structural (adds/removes/section changes) falls
     *  back to the plain full refresh. */
    protected void setRowsAnimated(List<Row> list) {
        fullRows = new ArrayList<>(list);   // v1.4.14: the search pass always sees the latest model (both paths)
        List<Object> prev = new ArrayList<>(items);
        // build the new model exactly like setRows (sections + rows)
        List<Object> next = new ArrayList<>();
        String lastSection = null;
        for (Row r : list) {
            if (r.section != null && !r.section.equals(lastSection)) {
                next.add(r.section);
                lastSection = r.section;
            }
            next.add(r);
        }
        boolean sameSet = !prev.isEmpty() && prev.size() == next.size();
        if (sameSet) {
            java.util.HashMap<Object, Integer> counts = new java.util.HashMap<>();
            for (Object o : prev) {
                Object k = rowKey(o);
                counts.put(k, counts.getOrDefault(k, 0) + 1);
            }
            for (Object o : next) {
                Object k = rowKey(o);
                Integer c = counts.get(k);
                if (c == null || c == 0) { sameSet = false; break; }
                counts.put(k, c - 1);
            }
        }
        if (sameSet) {
            // simulate on a WORKING copy of the old order: for each target
            // slot j, find where the wanted row sits now (>= j; everything
            // before j is already correct), move it up, record the move —
            // the working copy converges on `next` and every move animates
            List<Object> working = new ArrayList<>(prev);
            for (int j = 0; j < working.size(); j++) {
                Object wantKey = rowKey(next.get(j));
                int at = -1;
                for (int k = j; k < working.size(); k++) {
                    if (rowKey(working.get(k)).equals(wantKey)) { at = k; break; }
                }
                if (at > j) {
                    Object moved = working.remove(at);
                    working.add(j, moved);
                    adapter.notifyItemMoved(at, j);
                }
            }
            items.clear();
            items.addAll(working);
        } else {
            setRows(list);
        }
    }

    /** the identity a pure reorder preserves (title+sub — the same row
     *  object may be rebuilt with new listeners on every pass). */
    private Object rowKey(Object o) {
        if (o instanceof Row) {
            Row r = (Row) o;
            return "r:" + r.title + "\u0001" + r.sub + "\u0001" + r.value;
        }
        return "s:" + o;
    }

    // ---- v1.4.37-beta83 (P1) — THE BATCH/MULTI-SELECT LAW (the owner's
    // standing ask): every list screen that opts in gets ONE reusable
    // selection machine — enter (the header Select action, or a long-press
    // on the lists whose rows carry no long-press menu of their own),
    // check marks on the rows, tap-to-toggle, SELECT ALL / CLEAR, the
    // bottom action bar with the LIVE count (util/BatchBar), DELETE with
    // a confirm sheet for the destructive sweep, and a clean exit (the
    // bar leaves, the rows' single-tap actions come back byte-identical).
    // ----

    /** opt-in — false by default: a screen enables batch selection by
     *  overriding this true AND implementing onDeleteSelected. */
    protected boolean batchSelectEnabled() { return false; }

    /** the noun the confirm sheet names ("Delete N <noun>?"). */
    protected String batchNoun() { return "items"; }

    /** the destructive hook: delete every selected key through the
     *  store's own API (a per-site store removes the ONE key — the site
     *  returns to the global default; everything else deletes truly).
     *  Runs AFTER the confirm sheet answered yes. */
    protected void onDeleteSelected(List<Object> keys) {}

    /** the selection set (insertion order — the confirm count reads it). */
    protected final java.util.LinkedHashSet<Object> selKeys =
            new java.util.LinkedHashSet<>();
    protected boolean selMode = false;
    private View selBar;   // v1.4.37-beta83: the shared BatchBar returns View

    /** the header's Select action (the batch entry on every enabled screen
     *  — the lists whose rows carry their own long-press menus keep those
     *  menus intact: the entry rides the header, never the row). */
    protected void addSelectButton() {
        try {
            LinearLayout header = (LinearLayout) actionBtn.getParent();
            ImageButton sel = new ImageButton(this);
            sel.setBackgroundResource(R.drawable.bg_item_round);
            sel.setImageResource(R.drawable.ic_check);
            sel.setColorFilter(Fx.tint(this));
            sel.setContentDescription("Select items");
            sel.setOnClickListener(v -> {
                Ui.tap(v);
                enterSelection(null);
            });
            header.addView(sel, Math.max(0, header.indexOfChild(actionBtn)));
        } catch (Throwable ignored) {}
    }

    protected void enterSelection(Object firstKey) {
        if (!batchSelectEnabled()) return;
        // v1.4.37-beta85 (ALSO FIX): THE DUPLICATE-BAR GUARD — a second
        // entry while a bar is already live (the header Select door tapped
        // twice; a long-press landing mid-selection) must never stack a
        // SECOND BatchBar over the first (the beta83 shape allowed it:
        // two counts, two DELETEs, one screen). The live bar wins.
        if (selBar != null) return;
        selMode = true;
        selKeys.clear();
        if (firstKey != null) selKeys.add(firstKey);
        selBar = BatchBar.show(this, selKeys.size(), batchNoun(),
                this::runSelectAll, this::exitSelection, this::runDeleteSelected);
        adapter.notifyDataSetChanged();
    }

    protected void toggleSel(Object k) {
        if (!selKeys.remove(k)) selKeys.add(k);
        if (selKeys.isEmpty()) { exitSelection(); return; }
        BatchBar.update(selBar, selKeys.size());
        adapter.notifyDataSetChanged();
    }

    protected void runSelectAll() {
        // v1.4.37-beta85 (ALSO FIX): SELECT ALL respects the ACTIVE SEARCH
        // FILTER — it walks the RENDERED rows (the adapter's own model:
        // what the screen actually SHOWS), never the unfiltered fullRows.
        // A search narrowed to three rows arms exactly those three keys;
        // the pre-beta85 corpse armed every key the filter hid (the
        // confirm said 3, the sweep ate 300).
        for (Object o : items) {
            if (o instanceof Row) {
                Row r = (Row) o;
                if (r.key != null) selKeys.add(r.key);
            }
        }
        BatchBar.update(selBar, selKeys.size());
        adapter.notifyDataSetChanged();
    }

    protected void exitSelection() {
        selMode = false;
        selKeys.clear();
        BatchBar.hide(selBar);
        selBar = null;
        adapter.notifyDataSetChanged();
    }

    protected void runDeleteSelected() {
        // v1.4.37-beta85 (ALSO FIX): THE DELETE-AT-0 GUARD — an empty
        // selection never reaches the destructive door (no "Delete 0
        // items?" confirm; the button press is a plain no-op).
        if (selKeys.isEmpty()) return;
        List<Object> keys = new ArrayList<>(selKeys);
        exitSelection();
        try { onDeleteSelected(keys); } catch (Throwable ignored) {}
    }

    @Override
    protected void onResume() {
        super.onResume();
        // v1.4.37-beta83 (P0) — the universal press restore over this
        // screen's chrome (the header/search/chip buttons + the live
        // rows; guarded inside — no duplicates, no clobbers)
        try { PressFx.attachTree(findViewById(android.R.id.content)); }
        catch (Throwable ignored) {}
    }

    // ---- v1.3.35 empty-state hooks (subclasses set these in build()) ----
    protected int emptyIcon = R.drawable.ic_globe;
    protected int emptyTitleRes = R.string.empty;
    protected int emptySubRes = 0;
    private FrameLayout emptySlot;

    /** v1.4.37-beta8 (P3) — THE MOTION CHOKE POINT: every internal open
     *  from this screen carries the global Animation-speed tier (Off snaps
     *  0/0, Fast/Slow override the pair, Normal rides the theme's 380ms
     *  XMLs — util/Motion). Covers every BaseListActivity screen (history,
     *  bookmarks, deep settings items, filter lists, downloads, offline
     *  pages, the authenticator). */
    @Override
    public void startActivity(android.content.Intent intent) {
        super.startActivity(intent);
        com.bolt.browser.util.Motion.applyActivityOpen(this);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        Fx.theme(this);
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_generic_list);
        prefs = Prefs.get(this);
        rv = findViewById(R.id.rv_g);
        emptyView = findViewById(R.id.tv_g_empty);
        actionBtn = findViewById(R.id.btn_g_action);
        if (rowsAsCards()) {
            androidx.recyclerview.widget.GridLayoutManager gm =
                    new androidx.recyclerview.widget.GridLayoutManager(this, 2);
            gm.setSpanSizeLookup(new androidx.recyclerview.widget
                    .GridLayoutManager.SpanSizeLookup() {
                @Override public int getSpanSize(int position) {
                    try {
                        Object o = items.get(position);
                        return (o instanceof String) ? 2 : 1;   // headers span both
                    } catch (Throwable t) {
                        return 1;
                    }
                }
            });
            rv.setLayoutManager(gm);
        } else {
            rv.setLayoutManager(new LinearLayoutManager(this));
        }
        rv.setAdapter(adapter);
        // v1.4.37-beta6 (WIP 7 P4) — THE GROUPED-INSET GEOMETRY: rows in
        // the SAME section touch (the stroke pair overlaps by 1px = ONE
        // internal hairline); a GROUP-FIRST row opens a fresh card with
        // the item gap above it (the section label carries the 20dp
        // section gap). The 2-column tile grid retired.
        // v1.4.37-beta17 (P2) — THE ONE-RHYTHM LIST LAW (the maintainer's
        // ask: "make the line spaces between the lists a bit more
        // consistent in the deep settings"). THE CORPSE: a section label
        // fell through the decoration's else-branch and received the
        // IN-GROUP -1px offset — the label's only separation from the
        // previous list was its own 18dp XML padding, while the row
        // below it opened at 16dp: the inter-list air (~17dp) read
        // nearly HALF the zen screens' 68dp for the same visual event,
        // and inconsistent WITHIN one screen (17 above a label vs 16
        // to its first row vs 0 between touching rows). THE LAW — one
        // rhythm everywhere, the air owned by the decoration:
        //   - a LABEL carries GAP_SECTION (38dp) above it — the inter-list
        //     air, the same number the zen screens ride;
        //   - the first row under a label opens at GAP_ITEM (16dp) — the
        //     same air as between separate cards;
        //   - rows inside one list keep touching (the internal hairline).
        rv.addItemDecoration(new RecyclerView.ItemDecoration() {
            @Override
            public void getItemOffsets(@NonNull android.graphics.Rect outRect,
                    @NonNull View view, @NonNull RecyclerView parent,
                    @NonNull RecyclerView.State state) {
                int pos = parent.getChildAdapterPosition(view);
                outRect.top = 0;
                outRect.left = 0;
                outRect.right = 0;
                if (pos < 0) return;
                if (pos == 0) {
                    // a screen-top cushion for a leading label (the pure-text
                    // label no longer carries its own padding)
                    try {
                        if (items.get(0) instanceof String) outRect.top =
                                Fx.dp(BaseListActivity.this, 12);
                    } catch (Throwable t) { }
                    return;
                }
                try {
                    Object cur = items.get(pos);
                    if (cur instanceof String) {
                        // the label opens a new list: the full inter-list
                        // air above it (was the -1px in-group corpse)
                        outRect.top = Fx.dp(BaseListActivity.this,
                                com.bolt.browser.util.ZenTokens.GAP_SECTION_DP);
                        return;
                    }
                    Object prev = items.get(pos - 1);
                    if (prev instanceof String) {
                        // the row opens a group: the item-gap law
                        outRect.top = Fx.dp(BaseListActivity.this,
                                com.bolt.browser.util.ZenTokens.GAP_ITEM_DP);
                    } else {
                        // inside a group: rows touch, strokes overlap by 1px
                        outRect.top = -Math.max(1, Fx.dp(BaseListActivity.this, 1));
                    }
                } catch (Throwable t) { }
            }
        });
        // v1.4.37-beta8 (P3): the Motion tier owns the close transition
        findViewById(R.id.btn_g_back).setOnClickListener(v -> {
            // v1.4.37-beta83 (P1) — a live selection exits FIRST (the
            // clean exit; the screen stays)
            if (selMode) { exitSelection(); return; }
            com.bolt.browser.util.Motion.applyActivityClose(this);
            finish();
        });
        // v1.3.35 — the modern empty state (icon medallion + title + sub)
        // replaces the lone gray "empty" line; the old TextView stays hidden.
        // emptySlot is a stable container so rebuilds on refresh are trivial.
        emptyView.setVisibility(View.GONE);
        emptySlot = new FrameLayout(this);
        LinearLayout root = (LinearLayout) emptyView.getParent();
        LinearLayout.LayoutParams elp = new LinearLayout.LayoutParams(-1, 0, 1f);
        root.addView(emptySlot, elp);
        emptySlot.setVisibility(View.GONE);
        build();
        // NOTE: build() MUST run before title(): subclasses (e.g. SettingsItemsActivity)
        // read their intent extras inside build() and title() depends on that state.
        ((TextView) findViewById(R.id.tv_g_title)).setText(title());
        int tint = Fx.tint(this);
        findViewById(R.id.btn_g_back).post(() -> {
            ImageButton b = findViewById(R.id.btn_g_back);
            b.setColorFilter(tint);
        });
        actionBtn.setColorFilter(tint);
    }

    protected abstract String title();
    protected abstract void build();

    /** v1.4.37-beta18 (P2) — THE SETTINGS-FONT LAW's scope switch: true on
     *  a SETTINGS screen (its rows ride the user's browser-settings font
     *  boost — the deep tree, its sub-screens, the filter lists, the
     *  scripts and the vault's list screens); false on a CONTENT list
     *  (bookmarks, history, downloads, saved pages — their rows keep the
     *  canonical 15/13sp anatomy whatever the settings font says). */
    protected boolean settingsFontTree() { return false; }

    /** v1.4.37-beta4 (P6) — THE CARD GRID MODE. v1.4.37-beta6 (WIP 7 P4):
     *  RETIRED — the Zen round renders ONE column of GROUPED INSET CARDS
     *  (16dp rounded containers, internal 1px hairlines, full clear
     *  titles — the "cramped Opera-style tiles" the spec eliminates).
     *  The method stays (subclass overrides now return false) so the
     *  render path keeps its single shape. */
    protected boolean rowsAsCards() { return false; }

    protected void setRows(List<Row> list) {
        fullRows = new ArrayList<>(list);   // v1.4.14: the unfiltered model; the RENDER is the search-filtered view
        applySearch();
    }

    /** v1.4.37-beta109 (P1.2) — parity/readback hook: the rows this screen built. */
    protected List<Row> rowsSnapshot() {
        return new ArrayList<>(fullRows);
    }

    /** v1.4.37-beta109 (P1.2) — a search result deep-link lands on its real row:
     *  scroll the built list to the row whose title matches [title]. Returns
     *  true when the row exists (a false means the caller was a phantom and
     *  the test/probe must see it). */
    protected boolean scrollToRowTitle(String title) {
        try {
            if (title == null || fullRows == null) return false;
            String want = title.trim();
            List<Object> render = new ArrayList<>();
            String lastSection = null;
            int pos = -1;
            for (Row r : fullRows) {
                if (r.section != null && !r.section.equals(lastSection)) {
                    render.add(r.section);
                    lastSection = r.section;
                }
                if (r.title != null && r.title.equalsIgnoreCase(want)) pos = render.size();
                render.add(r);
            }
            if (pos < 0) return false;
            if (rv != null) {
                final int p = pos;
                rv.scrollToPosition(p);
                rv.post(() -> {
                    try {
                        RecyclerView.ViewHolder vh = rv.findViewHolderForAdapterPosition(p);
                        if (vh != null) {
                            vh.itemView.setAlpha(0.55f);
                            vh.itemView.animate().alpha(1f).setDuration(360L).start();
                        }
                    } catch (Throwable ignored) {}
                });
            }
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.14 — the RENDER half of setRows (items fill + notify + empty
     *  state), split out so the search pass can re-render without
     * re-capturing the unfiltered model. [liveQuery] is the query that
     * produced [list] ("" = unfiltered): an empty RENDER while a query is
     * live shows a "no matches" line instead of the screen's empty art. */
    private void renderRows(List<Row> list, String liveQuery) {
        items.clear();
        String lastSection = null;
        for (Row r : list) {
            if (r.section != null && !r.section.equals(lastSection)) {
                items.add(r.section);
                lastSection = r.section;
            }
            items.add(r);
        }
        adapter.notifyDataSetChanged();
        boolean empty = items.isEmpty();
        rv.setVisibility(empty ? View.GONE : View.VISIBLE);
        emptySlot.setVisibility(empty ? View.VISIBLE : View.GONE);
        if (empty) {
            emptySlot.removeAllViews();
            if (liveQuery != null && !liveQuery.isEmpty()) {
                // a query that matches nothing is its own state — not the
                // screen's "nothing saved yet" art
                TextView nm = new TextView(this);
                nm.setText("No matches for \u201C" + liveQuery.trim() + "\u201D");
                nm.setTextSize(15);
                nm.setTextColor(Fx.dim(this));
                nm.setGravity(android.view.Gravity.CENTER);
                nm.setPadding(Fx.dp(this, 40), Fx.dp(this, 40), Fx.dp(this, 40), Fx.dp(this, 40));
                emptySlot.addView(nm, new FrameLayout.LayoutParams(-1, -2,
                        android.view.Gravity.CENTER));
            } else {
                View art = Ui.emptyState(this, emptyIcon,
                        getString(emptyTitleRes),
                        emptySubRes != 0 ? getString(emptySubRes) : null);
                FrameLayout.LayoutParams alp = new FrameLayout.LayoutParams(-1, -2);
                alp.gravity = android.view.Gravity.CENTER;
                emptySlot.addView(art, alp);
            }
        }
    }

    /** v1.3.35: toggle the modern empty state from screens that manage
     *  their own adapters (Downloads). */
    protected void showEmpty(boolean empty) {
        rv.setVisibility(empty ? View.GONE : View.VISIBLE);
        emptySlot.setVisibility(empty ? View.VISIBLE : View.GONE);
        if (empty) {
            emptySlot.removeAllViews();
            View art = Ui.emptyState(this, emptyIcon,
                    getString(emptyTitleRes),
                    emptySubRes != 0 ? getString(emptySubRes) : null);
            FrameLayout.LayoutParams alp = new FrameLayout.LayoutParams(-1, -2);
            alp.gravity = android.view.Gravity.CENTER;
            emptySlot.addView(art, alp);
        }
    }

    protected void refresh() { build(); }

    protected class BaseAdapter extends RecyclerView.Adapter<BaseAdapter.H> {

        private static final int TYPE_ROW = 0;
        private static final int TYPE_SECTION = 1;

        @NonNull
        @Override
        public H onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            int lay = viewType == TYPE_SECTION
                    ? R.layout.item_section_label : R.layout.item_list_row;
            View v;
            // v1.4.37-beta6 (WIP 7 P4): item_card_row (the Opera-style tile)
            // RETIRED — every row is the shared zen row (item_list_row)
            v = LayoutInflater.from(parent.getContext())
                    .inflate(lay, parent, false);
            if (viewType == TYPE_ROW) {
                // v1.3.35: per-skin corner radius (Mono sharp, Origins round)
                // — a programmatic rowBg instead of the fixed-16dp XML one
                try { v.setBackground(Ui.rowBg(BaseListActivity.this)); } catch (Throwable ignored) {}
                // v1.4.37-beta83 (P0) — the universal press restore on
                // every list row (click-only views — the observer is safe)
                PressFx.attach(v);
            }
            return new H(v);
        }

        @Override
        public void onBindViewHolder(@NonNull H h, int pos) {
            Object o = items.get(pos);
            // v1.4.37-beta18 (P2) — THE HALF-POINT LAW: a settings screen's
            // rows + section labels ride the user's browser-settings font
            // offset (default +0.5sp over the old 15/13/14sp XML anatomy —
            // the maintainer's half-point ask; Appearance → Fonts tunes it
            // separately from the site-settings sheet's own offset)
            float boost = 0f;
            if (settingsFontTree()) {
                try { boost = prefs.fontBoostBrowser() / 10f; } catch (Throwable ignored) {}
            }
            if (boost != 0f) {
                try {
                    h.title.setTextSize(15f + boost);
                    h.sub.setTextSize(13f + boost);
                    h.section.setTextSize(14f + boost);
                } catch (Throwable ignored) {}
            }
            if (o instanceof String) {
                h.section.setText((String) o);
                return;
            }
            final Row r = (Row) o;
            // icon: fill the 40dp frame and give it the accent container
            // treatment (soft accent fill + accent icon — the modern
            // settings look; glass skin gets the translucent fill + rim)
            if (r.icon != 0) {
                h.icon.setImageResource(r.icon);
                h.icon.setLayoutParams(new android.widget.FrameLayout.LayoutParams(-1, -1));
                Ui.iconify(h.icon, true);
                h.icon.setVisibility(View.VISIBLE);
            } else {
                h.icon.setVisibility(View.INVISIBLE);
            }
            // v1.4.37-beta6 (WIP 7 P4) — THE ZEN GROUPED-INSET CARD: every
            // row paints the group's card — the 16dp surface fill + the 1px
            // hairline, corners rounded only at the group's outer edges
            // (first: top; last: bottom); touching rows inside a group
            // overlap their strokes by 1px = ONE internal hairline.
            boolean first = pos == 0 || items.get(pos - 1) instanceof String;
            boolean last = pos == items.size() - 1 || items.get(pos + 1) instanceof String;
            try {
                float zr = Fx.dp(BaseListActivity.this,
                        com.bolt.browser.util.ZenTokens.RADIUS_CARD_DP);
                android.graphics.drawable.GradientDrawable zg =
                        new android.graphics.drawable.GradientDrawable();
                zg.setColor(Fx.surface(BaseListActivity.this));
                zg.setCornerRadii(new float[]{first ? zr : 0, first ? zr : 0,
                        first ? zr : 0, first ? zr : 0,
                        last ? zr : 0, last ? zr : 0,
                        last ? zr : 0, last ? zr : 0});
                zg.setStroke(Math.max(1, Fx.dp(BaseListActivity.this, 1)),
                        Fx.outline(BaseListActivity.this));
                h.itemView.setBackground(zg);
                h.itemView.setElevation(0f);   // the 0dp law — hairlines only
            } catch (Throwable ignored) { }
            // v1.4.37-beta6 (WIP 7 P4) — THE FULL-TITLE LAW: TileTitles'
            // abbreviations retired; a setting's name is its full clear
            // self (the concise 1-line description rides r.sub).
            h.title.setText(r.title == null ? "" : r.title);
            // v1.4.37-beta11 (P4) — THE DESTRUCTIVE FAMILY: the danger row
            // paints its icon + title the muted red (0xFFEF4444 — the zen
            // action sheet's own destructive colour); a recycled row never
            // keeps the red (the color is set per bind).
            h.title.setTextColor(r.danger ? 0xFFEF4444
                    : Fx.txt(BaseListActivity.this));
            if (r.danger && r.icon != 0) {
                try { h.icon.setColorFilter(0xFFEF4444); } catch (Throwable ignored) {}
            }
            // v1.3.39: long-press → the explainer popup
            // v1.4.37-beta21 (P4, serial audit) — THE HINT SURVIVES: the old
            // shape installed explainRow's listener here and the generic
            // long-click fallback below immediately OVERWROTE it — the
            // "every button explains itself" hint could never fire (a
            // long-press just opened the row). The one listener below owns
            // all three tiers now: longClick, the hint toast, the click
            // fallback.
            if (r.sub != null) {
                h.sub.setText(r.sub);
                h.sub.setVisibility(View.VISIBLE);
            } else h.sub.setVisibility(View.GONE);
            h.end.removeAllViews();
            // v1.4.37-beta83 (P1) — THE SELECTION SHAPE: while selecting,
            // every selectable row carries the CHECK MARK (the radio row's
            // own ic_check pattern — accent when selected, transparent
            // otherwise; the column never jumps) and the tap toggles the
            // selection — the normal single-tap actions are untouched
            // whenever NOT selecting.
            if (selMode && r.key != null) {
                ImageView mark = new ImageView(BaseListActivity.this);
                mark.setImageResource(R.drawable.ic_check);
                mark.setColorFilter(selKeys.contains(r.key)
                        ? Fx.accentText(BaseListActivity.this) : 0x00000000);
                h.end.addView(mark, new LinearLayout.LayoutParams(
                        Fx.dp(BaseListActivity.this, 20), Fx.dp(BaseListActivity.this, 20)));
                h.itemView.setOnClickListener(v -> toggleSel(r.key));
                h.itemView.setOnLongClickListener(v -> {
                    // a live menu (bookmarks' options sheet) stays reachable
                    // even while selecting — the long-press keeps its own law
                    if (r.longClick != null) return r.longClick.onLongClick(v);
                    return true;
                });
            } else if (r.switchRow) {
                Ui.ModernSwitch sw = Ui.modernSwitch(BaseListActivity.this, r.checked, on -> {
                    if (r.switchChange != null) r.switchChange.onCheckedChanged(null, on);
                });
                h.end.addView(sw, new LinearLayout.LayoutParams(-2, -2));
                h.itemView.setOnClickListener(v -> sw.toggle(true));
            } else if (r.radioRow) {
                // v1.4.37-beta63 — the preset picker's marker: the accent
                // check on the active tier, a transparent check on the rest
                // (AppearanceActivity's own skin-row trick — the column
                // never jumps between rows).
                // v1.4.37-beta117 (P2, zai-1) — THE MARK DRAWS ONLY WHEN CHECKED. The old shape drew
                // the glyph on EVERY radioRow with a fully transparent tint
                // for the unchecked ones; the owner's beta116 screenshot
                // showed TWO checked preset rows (Low + uBlock) under one
                // preset — a tint the device did not honour is the only
                // way that could paint. A fixed-width spacer keeps the
                // column from jumping; the glyph exists only for the
                // checked row (exactly one under the unified enum).
                if (r.checked) {
                    ImageView mark = new ImageView(BaseListActivity.this);
                    mark.setImageResource(R.drawable.ic_check);
                    mark.setColorFilter(Fx.accentText(BaseListActivity.this));
                    h.end.addView(mark, new LinearLayout.LayoutParams(
                            Fx.dp(BaseListActivity.this, 20), Fx.dp(BaseListActivity.this, 20)));
                } else {
                    android.view.View gap = new android.view.View(BaseListActivity.this);
                    h.end.addView(gap, new LinearLayout.LayoutParams(
                            Fx.dp(BaseListActivity.this, 20), Fx.dp(BaseListActivity.this, 20)));
                }
            } else if (r.value != null) {
                TextView v = Ui.valueChip(BaseListActivity.this, r.value);
                LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
                lp.rightMargin = Fx.dp(BaseListActivity.this, 6);
                h.end.addView(v, lp);
                addChevron(h);
            } else if (r.click != null) {
                addChevron(h);
            }
            // v1.4.37-beta83 (P1): in selection mode the toggle listener
            // the selection block set above STAYS — the normal wiring below
            // must not overwrite it (the single-tap law: byte-identical
            // whenever NOT selecting)
            if (selMode && r.key != null) {
                // keep the toggleSel listener from the selection block
            } else if (!r.switchRow && r.click != null) {
                h.itemView.setOnClickListener(r.click);
            } else if (!r.switchRow) {
                h.itemView.setOnClickListener(null);
            }
            h.itemView.setOnLongClickListener(v -> {
                // v1.4.37-beta83 (P1) — THE BATCH ENTRY: on an enabled
                // screen a row with NO long-press menu of its own enters
                // the selection on long-press (the rows that DO carry one
                // — the bookmarks' options sheet — keep it; those screens
                // enter through the header's Select action instead)
                if (!selMode && r.key != null && r.longClick == null
                        && batchSelectEnabled()) {
                    enterSelection(r.key);
                    return true;
                }
                if (r.longClick != null) return r.longClick.onLongClick(v);
                if (r.hint != null) {
                    // the explainer toast, inline (explainRow would re-set
                    // this very listener)
                    try { com.bolt.browser.util.Ui.tap(v); } catch (Throwable ignored) {}
                    try { com.bolt.browser.util.Fx.toast(BaseListActivity.this,
                            r.title + " — " + r.hint); } catch (Throwable ignored) {}
                    return true;
                }
                if (r.click != null) { r.click.onClick(v); return true; }
                return false;
            });
            // v1.4.37-beta6 (WIP 7 P4): the 1dp elevation whisper retired —
            // hairlines separate surfaces, never shadows (the 0dp law)
            h.itemView.setElevation(0f);
        }

        private void addChevron(H h) {
            ImageView chev = new ImageView(BaseListActivity.this);
            chev.setImageResource(R.drawable.ic_chevron);
            chev.setColorFilter(Fx.dim(BaseListActivity.this));
            h.end.addView(chev, new LinearLayout.LayoutParams(
                    Fx.dp(BaseListActivity.this, 18), Fx.dp(BaseListActivity.this, 18)));
        }

        @Override
        public int getItemCount() { return items.size(); }

        @Override
        public int getItemViewType(int position) {
            return items.get(position) instanceof String ? TYPE_SECTION : TYPE_ROW;
        }

        class H extends RecyclerView.ViewHolder {
            ImageView icon;
            TextView title, sub, section;
            LinearLayout end;
            H(View v) {
                super(v);
                icon = v.findViewById(R.id.iv_row_icon);
                title = v.findViewById(R.id.tv_row_title);
                sub = v.findViewById(R.id.tv_row_sub);
                section = v.findViewById(R.id.tv_row_section);
                // section-label rows have none of the row internals — every
                // access below must tolerate a missing view
                View chev = v.findViewById(R.id.iv_row_chevron);
                if (chev != null) chev.setVisibility(View.GONE);
                ViewGroup fl = (ViewGroup) v.findViewById(R.id.fl_row_end);
                if (fl != null) {
                    end = new LinearLayout(BaseListActivity.this);
                    end.setOrientation(LinearLayout.HORIZONTAL);
                    end.setGravity(android.view.Gravity.CENTER_VERTICAL);
                    fl.addView(end, new ViewGroup.LayoutParams(-2, -2));
                }
            }
        }
    }
}
