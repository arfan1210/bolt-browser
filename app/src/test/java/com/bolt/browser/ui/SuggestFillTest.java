package com.bolt.browser.ui;

import android.view.View;
import android.widget.EditText;

import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.bolt.browser.R;
import com.bolt.browser.core.Tab;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta113 (P5) — THE FILL BUTTON ON LIVE NETWORK SUGGESTIONS. The
 * owner: typing "Is super saiyan 4 s" showed the completion "Is super saiyan
 * 4 stronger than super saiyan 3?" with NO fill arrow — the v1.3.95 law gave
 * the fill only to local rows (history/bookmark/tab/shortcut URLs and past
 * searches), never to NetSuggest completions. Network rows now carry their
 * own "webq:" action: same row-body navigation as "search:", plus the fill
 * arrow that drops the full completion into the omnibox (cursor at the end,
 * list re-filters, NO navigation) so it can be edited before submitting.
 *
 * Driven through the REAL build/bind path (buildRows + onCreateViewHolder +
 * onBindViewHolder via the public RecyclerView.Adapter surface; the two
 * private members reached by reflection, the SettingsParityTest precedent).
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SuggestFillTest {

    private static final String QUERY = "is super saiyan 4 s";
    private static final String COMPLETION =
            "is super saiyan 4 stronger than super saiyan 3?";

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return a;
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    private static RecyclerView.Adapter adapter(BrowserActivity a, EditText field) {
        return a.new SuggestAdapter(field);
    }

    /** the row views inflate against a real RecyclerView parent (it needs a
     *  LayoutManager or the inflate throws — AndroidX's own law). */
    private static RecyclerView recycler(BrowserActivity a) {
        RecyclerView rv = new RecyclerView(a);
        rv.setLayoutManager(new LinearLayoutManager(a));
        return rv;
    }

    /** the private buildRows, element-wise out of reflection (no generic
     *  array casts — the raw list is copied one row at a time). */
    private static List<Object[]> buildRows(RecyclerView.Adapter ad,
            String q, String wq, List<String> wr) throws Exception {
        Method m = ad.getClass().getDeclaredMethod(
                "buildRows", String.class, String.class, List.class);
        m.setAccessible(true);
        return rowsOf(m.invoke(ad, q, wq, wr));
    }

    private static List<Object[]> rowsOf(Object raw) {
        List<Object[]> out = new ArrayList<>();
        for (Object o : (List<?>) raw) out.add((Object[]) o);
        return out;
    }

    @SuppressWarnings({"rawtypes"})
    private static void setItems(RecyclerView.Adapter ad, List<Object[]> rows)
            throws Exception {
        Field f = ad.getClass().getDeclaredField("items");
        f.setAccessible(true);
        List items = (List) f.get(ad);   // the ADAPTER's own list — mutate in place
        items.clear();
        for (Object[] r : rows) items.add(r);
    }

    private static Object[] rowByAction(List<Object[]> rows, String prefix) {
        for (Object[] r : rows) {
            if (r[3] != null && ((String) r[3]).startsWith(prefix)) return r;
        }
        return null;
    }

    private static int posOfAction(List<Object[]> rows, String prefix) {
        for (int i = 0; i < rows.size(); i++) {
            if (rows.get(i)[3] != null
                    && ((String) rows.get(i)[3]).startsWith(prefix)) return i;
        }
        return -1;
    }

    /** the network rows carry the webq type; the omnibox's own search row
     *  keeps its plain search type (filling it with its own text is a no-op). */
    @Test
    public void buildRows_typesNetworkCompletionsAsWebq() throws Exception {
        BrowserActivity a = fresh();
        EditText field = new EditText(a);
        List<Object[]> rows = buildRows(adapter(a, field), QUERY, QUERY,
                Arrays.asList(COMPLETION));
        Object[] net = rowByAction(rows, "webq:");
        assertNotNull("the network completion is typed webq:", net);
        assertEquals(COMPLETION, net[3].toString().substring(5));
        assertNotNull("the omnibox's own search row keeps its plain type",
                rowByAction(rows, "search:"));
    }

    /** THE HEADLINE: a bound network row shows the fill arrow; tapping it
     *  drops the full completion into the field (cursor at the end) and
     *  does NOT navigate — the owner then cuts the 3 and types blue. */
    @Test
    public void netRow_fillsTheFieldWithoutNavigating() throws Exception {
        BrowserActivity a = fresh();
        Tab active = a.tm.tabs.get(a.tm.active);
        boolean wasHome = active.isHome;
        EditText field = new EditText(a);
        field.setText(QUERY);
        RecyclerView.Adapter ad = adapter(a, field);
        List<Object[]> rows = buildRows(ad, QUERY, QUERY, Arrays.asList(COMPLETION));
        setItems(ad, rows);
        int pos = posOfAction(rows, "webq:");
        assertTrue(pos >= 0);
        RecyclerView.ViewHolder h = ad.onCreateViewHolder(recycler(a), 0);
        ad.onBindViewHolder(h, pos);
        View fill = h.itemView.findViewById(R.id.btn_sug_fill);
        View chev = h.itemView.findViewById(R.id.iv_sug_chevron);

        assertEquals("the network row carries the fill arrow", View.VISIBLE, fill.getVisibility());
        assertEquals("and drops the chevron", View.GONE, chev.getVisibility());
        assertTrue("tappable", fill.isClickable());
        fill.performClick();
        assertEquals("the full completion lands in the field",
                COMPLETION, field.getText().toString());
        assertEquals("cursor at the end", COMPLETION.length(), field.getSelectionEnd());
        assertEquals("NO navigation — the active tab is untouched",
                wasHome, a.tm.tabs.get(a.tm.active).isHome);
        assertEquals("the list stays alive for the next edit",
                rows.size(), ad.getItemCount());
    }

    /** the local rows keep their existing behavior: a URL row fills its
     *  decoded query/URL, the omnibox's own search row keeps the chevron. */
    @Test
    public void localRows_unchanged_urlFills_searchRowKeepsChevron() throws Exception {
        BrowserActivity a = fresh();
        EditText field = new EditText(a);
        field.setText(QUERY);
        RecyclerView.Adapter ad = adapter(a, field);
        List<Object[]> rows = new ArrayList<>();
        rows.add(new Object[]{R.drawable.ic_history, "Example",
                "https://example.com/?q=is+super+saiyan",
                "https://example.com/?q=is+super+saiyan"});
        rows.add(new Object[]{R.drawable.ic_search, "Search: " + QUERY,
                QUERY, "search:" + QUERY});
        setItems(ad, rows);
        RecyclerView rv = recycler(a);

        RecyclerView.ViewHolder url = ad.onCreateViewHolder(rv, 0);
        ad.onBindViewHolder(url, 0);
        View urlFill = url.itemView.findViewById(R.id.btn_sug_fill);
        assertEquals("a URL row keeps its fill", View.VISIBLE, urlFill.getVisibility());
        urlFill.performClick();
        assertEquals("the decoded query fills (the existing v1.3.95 law)",
                "is super saiyan", field.getText().toString());

        RecyclerView.ViewHolder sr = ad.onCreateViewHolder(rv, 0);
        ad.onBindViewHolder(sr, 1);
        assertEquals("the omnibox's own search row keeps the chevron",
                View.VISIBLE, sr.itemView.findViewById(R.id.iv_sug_chevron).getVisibility());
        assertEquals(View.GONE, sr.itemView.findViewById(R.id.btn_sug_fill).getVisibility());
    }

    /** the row BODY still navigates: a webq row body loads its text (the
     *  unchanged search behavior — the fill never stole it). */
    @Test
    public void netRowBody_stillNavigates() throws Exception {
        BrowserActivity a = fresh();
        EditText field = new EditText(a);
        RecyclerView.Adapter ad = adapter(a, field);
        List<Object[]> rows = new ArrayList<>();
        rows.add(new Object[]{R.drawable.ic_search, COMPLETION,
                "Search with Google", "webq:" + COMPLETION});
        setItems(ad, rows);
        RecyclerView.ViewHolder h = ad.onCreateViewHolder(recycler(a), 0);
        ad.onBindViewHolder(h, 0);
        h.itemView.performClick();
        assertFalse("the webq row body navigated away from home",
                a.tm.tabs.get(a.tm.active).isHome);
    }
}
