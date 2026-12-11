package com.bolt.browser.ui;

import android.app.Activity;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import com.bolt.browser.R;
import com.bolt.browser.util.DevLog;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Ui;

import java.util.List;

/**
 * v1.4.37-beta19 (P4) — THE DEVTOOLS (the maintainer's ask: "the inspect
 * element is not what I wanted. I want the proper console, network etc.
 * interface that is available in desktop chrome").
 *
 * A four-tab developer surface, the desktop DevTools shape at the fidelity
 * a WebView can honestly give:
 *
 *  - **Console** — every page console call + uncaught exception (fed by
 *    BoltChrome.onConsoleMessage into DevLog's bounded ring), level
 *    filters, copy/clear, and a live EVAL prompt that runs JavaScript on
 *    the shown tab and echoes the result.
 *  - **Network** — every http(s) request with its filter verdict
 *    (allow / block / redirect:kind), an All/Blocked filter, and the full
 *    URL on tap. No headers, no bodies — shouldInterceptRequest never sees
 *    them and nothing is invented.
 *  - **Elements** — the element-picker door + the picked-element history.
 *  - **Page** — the live tab's facts: URL, title, host, user agent.
 *
 * v1.4.37-beta20 (P3) — THE EDITABLE/ELEMENTS ROUND (the maintainer's
 * ask: "I want the editable/executable inspect elements, it is only
 * viewable now. Also darkmode clashes"):
 *  - THE ELEMENT EDITOR — every pick in the history is now LIVE: the pick
 *    stamps the element with a data-bolt-pick id on the page, and the
 *    editor re-finds it through the live WebView. Edit the element's
 *    inline CSS (apply live), its HTML (outerHTML replace), its text —
 *    hide/unhide it, remove it, copy its selector, or run JavaScript
 *    against it. Editable AND executable, exactly like the desktop
 *    Elements panel's live edits.
 *  - THE $0 CONVENTION — the inspector exposes window.$0 (the last
 *    picked element, Chrome's DevTools shape) — the Console's eval prompt
 *    documents it and the editor runs its JS against it.
 *  - THE DARK ACCORD — the activity's surfaces now paint on the themed
 *    canvas (ZenTokens.canvas + the hairline dividers): under the dark
 *    skins the panel is dark with light text everywhere (the beta19
 *    build rode the plain window background — a light sheet under dark
 *    mode = the clash the maintainer saw).
 *
 * THE LAWS THIS RIDES: everything stays ON the device (the rings are
 * process-local; nothing is sent anywhere); the popup consent children
 * still never feed the console (their chrome client forwards nothing);
 * the NO-SECRET-DIAG law rides Diag/toasts/release reports, and this is
 * none of those three — it is a developer surface the user opened on
 * purpose, like desktop Chrome's own DevTools.
 */
public class DevToolsActivity extends Activity {

    private static final int TAB_CONSOLE = 0, TAB_NETWORK = 1,
            TAB_ELEMENTS = 2, TAB_PAGE = 3;

    private int tab = TAB_CONSOLE;
    private int conFilter = 0;        // 0 all, 1 errors, 2 warnings
    private boolean netBlockedOnly = false;
    private LinearLayout tabContent;
    private LinearLayout tabBar;
    private TextView pageHost;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        try { com.bolt.browser.util.NightScreen.apply(this); } catch (Throwable ignored) {}
        buildUi();
        // the live re-render: the rings fire on every feed
        DevLog.listen(this::render);
    }

    @Override
    protected void onDestroy() {
        DevLog.listen(null);
        super.onDestroy();
    }

    private void buildUi() {
        ScrollView sc = new ScrollView(this);
        sc.setFillViewport(true);
        // v1.4.37-beta20 (P3) — THE DARK ACCORD: the panel paints on the
        // themed canvas (the dark-mode clash fix — every surface below
        // reads skin-aware colors already; only the window background was
        // left to the platform's light default).
        try { sc.setBackgroundColor(
                com.bolt.browser.util.ZenTokens.canvas(this)); } catch (Throwable ignored) {}
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        sc.addView(root);
        setContentView(sc);

        // ---- the header: title + the live page host + close
        LinearLayout head = new LinearLayout(this);
        head.setOrientation(LinearLayout.HORIZONTAL);
        head.setGravity(Gravity.CENTER_VERTICAL);
        head.setPadding(Fx.dp(this, 16), Fx.dp(this, 14), Fx.dp(this, 16), Fx.dp(this, 6));
        TextView title = new TextView(this);
        title.setText("DevTools");
        title.setTextSize(18);
        title.setTypeface(Ui.medium());
        title.setTextColor(Fx.txt(this));
        head.addView(title, new LinearLayout.LayoutParams(0, -2, 1f));
        pageHost = new TextView(this);
        pageHost.setTextSize(12.5f);
        pageHost.setTextColor(Fx.dim(this));
        pageHost.setMaxWidth(Fx.dp(this, 160));
        pageHost.setMaxLines(1);
        pageHost.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        head.addView(pageHost, new LinearLayout.LayoutParams(-2, -2));
        TextView close = new TextView(this);
        close.setText(R.string.close);
        close.setTextSize(13.5f);
        close.setTextColor(Fx.accent(this));
        close.setPadding(Fx.dp(this, 12), Fx.dp(this, 8), Fx.dp(this, 4), Fx.dp(this, 8));
        close.setOnClickListener(v -> {
            Ui.tap(v);
            finish();
            com.bolt.browser.util.Motion.applyActivityClose(DevToolsActivity.this);
        });
        head.addView(close, new LinearLayout.LayoutParams(-2, -2));
        root.addView(head);

        // ---- the tab bar (v1.4.37-beta20 P3: the active tab now rides a
        // hairline underline on the themed surface — readable in dark)
        tabBar = new LinearLayout(this);
        tabBar.setOrientation(LinearLayout.HORIZONTAL);
        int pad = Fx.dp(this, 10);
        tabBar.setPadding(pad, Fx.dp(this, 4), pad, Fx.dp(this, 8));
        String[] names = { "Console", "Network", "Elements", "Page" };
        for (int i = 0; i < names.length; i++) {
            final int idx = i;
            TextView t = new TextView(this);
            t.setText(names[i]);
            t.setTextSize(13.5f);
            t.setTypeface(Ui.medium());
            t.setPadding(Fx.dp(this, 14), Fx.dp(this, 8), Fx.dp(this, 14), Fx.dp(this, 8));
            t.setOnClickListener(v -> {
                Ui.tap(v);
                tab = idx;
                render();
            });
            tabBar.addView(t, new LinearLayout.LayoutParams(-2, -2));
        }
        root.addView(tabBar);

        // ---- the swap-in content
        tabContent = new LinearLayout(this);
        tabContent.setOrientation(LinearLayout.VERTICAL);
        tabContent.setPadding(pad, 0, pad, pad);
        root.addView(tabContent, new LinearLayout.LayoutParams(-1, -2));
        render();
    }

    private void render() {
        try {
            tabContent.removeAllViews();
            for (int i = 0; i < tabBar.getChildCount(); i++) {
                TextView t = (TextView) tabBar.getChildAt(i);
                boolean on = i == tab;
                t.setTextColor(on ? Fx.accent(this) : Fx.dim(this));
                t.setAlpha(on ? 1f : 0.85f);
                t.setPaintFlags(on ? t.getPaintFlags()
                        | android.graphics.Paint.UNDERLINE_TEXT_FLAG
                        : t.getPaintFlags()
                        & ~android.graphics.Paint.UNDERLINE_TEXT_FLAG);
            }
            android.webkit.WebView w = DevLog.liveWeb();
            String host = "";
            try { if (w != null) host = com.bolt.browser.util.Fx.hostOf(w.getUrl()); } catch (Throwable ignored) {}
            pageHost.setText(host.isEmpty() ? "" : host);
            switch (tab) {
                case TAB_NETWORK: renderNetwork(); break;
                case TAB_ELEMENTS: renderElements(); break;
                case TAB_PAGE: renderPage(w); break;
                default: renderConsole(); break;
            }
        } catch (Throwable ignored) {}
    }

    // ------------------------------------------------------------- console

    private void renderConsole() {
        LinearLayout chips = new LinearLayout(this);
        chips.setOrientation(LinearLayout.HORIZONTAL);
        final String[] f = { "All", "Errors", "Warnings" };
        for (int i = 0; i < f.length; i++) {
            final int idx = i;
            TextView c = new TextView(this);
            c.setText(f[i]);
            c.setTextSize(12.5f);
            c.setTextColor(conFilter == i ? Fx.accent(this) : Fx.dim(this));
            c.setPadding(Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6));
            c.setOnClickListener(v -> { Ui.tap(v); conFilter = idx; render(); });
            chips.addView(c, new LinearLayout.LayoutParams(-2, -2));
        }
        TextView clr = new TextView(this);
        clr.setText(R.string.clear);
        clr.setTextSize(12.5f);
        clr.setTextColor(Fx.dim(this));
        clr.setPadding(Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6));
        clr.setOnClickListener(v -> { Ui.tap(v); DevLog.clearConsole(); });
        chips.addView(clr, new LinearLayout.LayoutParams(-2, -2));
        TextView cp = new TextView(this);
        cp.setText(R.string.copy);
        cp.setTextSize(12.5f);
        cp.setTextColor(Fx.dim(this));
        cp.setPadding(Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6));
        cp.setOnClickListener(v -> {
            Ui.tap(v);
            StringBuilder sb = new StringBuilder();
            for (DevLog.Con e : DevLog.console())
                sb.append('[').append(DevLog.levelTag(e.level)).append("] ")
                        .append(e.msg).append('\n');
            clip(sb.toString());
        });
        chips.addView(cp, new LinearLayout.LayoutParams(-2, -2));
        tabContent.addView(chips, new LinearLayout.LayoutParams(-1, -2));

        List<DevLog.Con> list = DevLog.console();
        int shown = 0;
        for (int i = list.size() - 1; i >= 0 && shown < 400; i--) {
            DevLog.Con e = list.get(i);
            if (conFilter == 1 && e.level != DevLog.ERROR) continue;
            if (conFilter == 2 && e.level != DevLog.WARNING) continue;
            shown++;
            tabContent.addView(consoleRow(e));
        }
        if (shown == 0) {
            TextView none = new TextView(this);
            none.setText("No console messages yet — browse a page and they land here.");
            none.setTextSize(13.5f);
            none.setTextColor(Fx.dim(this));
            none.setPadding(0, Fx.dp(this, 16), 0, 0);
            tabContent.addView(none, new LinearLayout.LayoutParams(-1, -2));
        }

        // ---- the eval prompt (the Console's REPL)
        TextView evHint = new TextView(this);
        // v1.4.37-beta20 (P3): the hint names the $0 convention — the
        // last picked element (the inspector's live handle)
        evHint.setText("Run JavaScript on the page — $0 is the last picked element");
        evHint.setTextSize(12.5f);
        evHint.setTextColor(Fx.dim(this));
        LinearLayout.LayoutParams ehLp = new LinearLayout.LayoutParams(-1, -2);
        ehLp.topMargin = Fx.dp(this, 14);
        tabContent.addView(evHint, ehLp);
        final EditText et = new EditText(this);
        et.setHint("document.title");
        et.setSingleLine();
        et.setTypeface(android.graphics.Typeface.MONOSPACE);
        et.setTextSize(13.5f);
        et.setTextColor(Fx.txt(this));
        et.setHintTextColor(Fx.dim(this));
        try { et.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this)); } catch (Throwable ignored) {}
        et.setPadding(Fx.dp(this, 14), Fx.dp(this, 12), Fx.dp(this, 14), Fx.dp(this, 12));
        LinearLayout.LayoutParams etLp = new LinearLayout.LayoutParams(0, -2, 1f);
        etLp.topMargin = Fx.dp(this, 6);
        android.widget.Button run = Ui.filled(this, "Run");
        run.setOnClickListener(v -> {
            Ui.tap(v);
            evalPrompt(et.getText().toString());
        });
        LinearLayout evRow = new LinearLayout(this);
        evRow.setOrientation(LinearLayout.HORIZONTAL);
        evRow.setGravity(Gravity.CENTER_VERTICAL);
        evRow.addView(et, etLp);
        LinearLayout.LayoutParams runLp = new LinearLayout.LayoutParams(-2, Fx.dp(this, 46));
        runLp.leftMargin = Fx.dp(this, 8);
        evRow.addView(run, runLp);
        LinearLayout.LayoutParams evLp = new LinearLayout.LayoutParams(-1, -2);
        evLp.topMargin = Fx.dp(this, 4);
        tabContent.addView(evRow, evLp);
        et.setOnEditorActionListener((tv, action, ev) -> {
            if (ev != null && ev.getKeyCode() == android.view.KeyEvent.KEYCODE_ENTER) {
                evalPrompt(et.getText().toString());
                return true;
            }
            return false;
        });
    }

    private View consoleRow(DevLog.Con e) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.VERTICAL);
        r.setPadding(0, Fx.dp(this, 7), 0, Fx.dp(this, 7));
        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView tag = new TextView(this);
        tag.setText(DevLog.levelTag(e.level));
        tag.setTextSize(10.5f);
        tag.setTypeface(Ui.medium());
        int color = e.level == DevLog.ERROR ? 0xFFE5484D
                : e.level == DevLog.WARNING ? 0xFFF5A524 : Fx.dim(this);
        tag.setTextColor(color);
        android.graphics.drawable.GradientDrawable tg =
                new android.graphics.drawable.GradientDrawable();
        tg.setCornerRadius(Fx.dp(this, 5));
        tg.setColor((color & 0x00FFFFFF) | 0x23000000);
        tag.setBackground(tg);
        tag.setPadding(Fx.dp(this, 5), Fx.dp(this, 1), Fx.dp(this, 5), Fx.dp(this, 1));
        top.addView(tag, new LinearLayout.LayoutParams(-2, -2));
        TextView stamp = new TextView(this);
        stamp.setText(DevLog.stamp(e.at));
        stamp.setTextSize(10.5f);
        stamp.setTextColor(Fx.dim(this));
        stamp.setPadding(Fx.dp(this, 8), 0, 0, 0);
        top.addView(stamp, new LinearLayout.LayoutParams(-2, -2));
        if (e.src != null && !e.src.isEmpty()) {
            TextView src = new TextView(this);
            String s = e.src;
            int slash = s.lastIndexOf('/');
            if (slash >= 0) s = s.substring(slash + 1);
            src.setText(s + (e.line > 0 ? ":" + e.line : ""));
            src.setTextSize(10.5f);
            src.setTextColor(Fx.dim(this));
            src.setMaxLines(1);
            src.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
            LinearLayout.LayoutParams sl = new LinearLayout.LayoutParams(0, -2, 1f);
            sl.leftMargin = Fx.dp(this, 10);
            src.setGravity(Gravity.RIGHT);
            top.addView(src, sl);
        }
        r.addView(top, new LinearLayout.LayoutParams(-1, -2));
        TextView msg = new TextView(this);
        msg.setText(e.msg);
        msg.setTextSize(13f);
        msg.setTypeface(android.graphics.Typeface.MONOSPACE);
        msg.setTextColor(e.level == DevLog.ERROR ? 0xFFEC7A80
                : e.level == DevLog.WARNING ? 0xFFE9B34D : Fx.txt(this));
        msg.setPadding(Fx.dp(this, 26), Fx.dp(this, 3), 0, 0);
        r.addView(msg, new LinearLayout.LayoutParams(-1, -2));
        return r;
    }

    /** run the prompt's JS on the live tab; the answer echoes as a row. */
    private void evalPrompt(String js) {
        try {
            if (js == null || js.trim().isEmpty()) return;
            android.webkit.WebView w = DevLog.liveWeb();
            if (w == null) {
                Fx.toast(this, "No live page");
                return;
            }
            DevLog.console(DevLog.DEBUG, "> " + js, "", 0);
            final String expr = js;
            w.evaluateJavascript(expr, value -> runOnUiThread(() ->
                    DevLog.console(DevLog.LOG,
                            "< " + (value == null ? "undefined" : value), "", 0)));
        } catch (Throwable t) {
            Fx.toast(this, "Eval failed");
        }
    }

    // ------------------------------------------------------------- network

    private void renderNetwork() {
        LinearLayout chips = new LinearLayout(this);
        chips.setOrientation(LinearLayout.HORIZONTAL);
        TextView all = new TextView(this);
        all.setText("All");
        all.setTextSize(12.5f);
        all.setTextColor(!netBlockedOnly ? Fx.accent(this) : Fx.dim(this));
        all.setPadding(Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6));
        all.setOnClickListener(v -> { Ui.tap(v); netBlockedOnly = false; render(); });
        chips.addView(all, new LinearLayout.LayoutParams(-2, -2));
        TextView blk = new TextView(this);
        blk.setText("Blocked");
        blk.setTextSize(12.5f);
        blk.setTextColor(netBlockedOnly ? Fx.accent(this) : Fx.dim(this));
        blk.setPadding(Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6));
        blk.setOnClickListener(v -> { Ui.tap(v); netBlockedOnly = true; render(); });
        chips.addView(blk, new LinearLayout.LayoutParams(-2, -2));
        TextView clr = new TextView(this);
        clr.setText(R.string.clear);
        clr.setTextSize(12.5f);
        clr.setTextColor(Fx.dim(this));
        clr.setPadding(Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6));
        clr.setOnClickListener(v -> { Ui.tap(v); DevLog.clearNetwork(); });
        chips.addView(clr, new LinearLayout.LayoutParams(-2, -2));
        tabContent.addView(chips, new LinearLayout.LayoutParams(-1, -2));

        List<DevLog.Net> list = DevLog.network();
        int shown = 0;
        for (int i = list.size() - 1; i >= 0 && shown < 400; i--) {
            DevLog.Net e = list.get(i);
            if (netBlockedOnly && !e.blocked()) continue;
            shown++;
            tabContent.addView(netRow(e));
        }
        if (shown == 0) {
            TextView none = new TextView(this);
            none.setText(netBlockedOnly
                    ? "Nothing blocked on this page."
                    : "No requests yet — load a page and every request lands here.");
            none.setTextSize(13.5f);
            none.setTextColor(Fx.dim(this));
            none.setPadding(0, Fx.dp(this, 16), 0, 0);
            tabContent.addView(none, new LinearLayout.LayoutParams(-1, -2));
        }
    }

    private View netRow(final DevLog.Net e) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(0, Fx.dp(this, 7), 0, Fx.dp(this, 7));
        View dot = new View(this);
        android.graphics.drawable.GradientDrawable d =
                new android.graphics.drawable.GradientDrawable();
        d.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        d.setColor(e.verdict.equals("allow")
                ? com.bolt.browser.util.Volt.SHIELD_EMERALD
                : e.verdict.equals("block") ? 0xFFE5484D : 0xFFF5A524);
        dot.setBackground(d);
        r.addView(dot, new LinearLayout.LayoutParams(Fx.dp(this, 8), Fx.dp(this, 8)));
        TextView line = new TextView(this);
        String host = com.bolt.browser.util.Fx.hostOf(e.url);
        String path = "";
        try {
            android.net.Uri u = android.net.Uri.parse(e.url);
            String p = u.getPath();
            path = p == null ? "" : p + (u.getQuery() != null && !p.contains("?") ? "" : "");
        } catch (Throwable ignored) {}
        line.setText(host + "  " + path);
        line.setTextSize(13f);
        line.setTypeface(android.graphics.Typeface.MONOSPACE);
        line.setTextColor(e.blocked() ? 0xFFEC7A80 : Fx.txt(this));
        line.setMaxLines(1);
        line.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        LinearLayout.LayoutParams ll = new LinearLayout.LayoutParams(0, -2, 1f);
        ll.leftMargin = Fx.dp(this, 10);
        r.addView(line, ll);
        TextView type = new TextView(this);
        type.setText(e.type);
        type.setTextSize(10.5f);
        type.setTextColor(Fx.dim(this));
        r.addView(type, new LinearLayout.LayoutParams(-2, -2));
        r.setOnClickListener(v -> {
            Ui.tap(v);
            Ui.noticeSheet(DevToolsActivity.this, e.verdict.equals("allow")
                    ? "Allowed" : (e.verdict.equals("block") ? "Blocked" : e.verdict),
                    e.url + "\n\n" + e.type, null, null);
        });
        return r;
    }

    // ------------------------------------------------------------ elements

    private void renderElements() {
        TextView hint = new TextView(this);
        hint.setText("Pick elements on the live page to inspect and EDIT them — "
                + "styles, HTML and text apply live; $0 names the last pick in "
                + "the Console; a pick can also be blocked forever on this site.");
        hint.setTextSize(13.5f);
        hint.setTextColor(Fx.dim(this));
        hint.setPadding(0, Fx.dp(this, 4), 0, Fx.dp(this, 8));
        tabContent.addView(hint, new LinearLayout.LayoutParams(-1, -2));

        android.widget.Button pick = Ui.filled(this, "Pick an element on the page");
        pick.setOnClickListener(v -> {
            Ui.tap(v);
            DevLog.takePick();
            finish();
            com.bolt.browser.util.Motion.applyActivityClose(DevToolsActivity.this);
        });
        tabContent.addView(pick, new LinearLayout.LayoutParams(-1, Fx.dp(this, 46)));

        List<String[]> picks = DevLog.picks();
        if (picks.isEmpty()) return;
        TextView hist = new TextView(this);
        hist.setText("Picked this session — tap to edit");
        hist.setTextSize(12.5f);
        hist.setTypeface(Ui.medium());
        hist.setTextColor(Fx.dim(this));
        LinearLayout.LayoutParams hl = new LinearLayout.LayoutParams(-1, -2);
        hl.topMargin = Fx.dp(this, 16);
        tabContent.addView(hist, hl);
        for (int i = picks.size() - 1; i >= 0; i--) {
            final String[] p = picks.get(i);
            LinearLayout r = new LinearLayout(this);
            r.setOrientation(LinearLayout.VERTICAL);
            r.setPadding(0, Fx.dp(this, 8), 0, Fx.dp(this, 8));
            TextView sel = new TextView(this);
            sel.setText(p[0]);
            sel.setTextSize(13f);
            sel.setTypeface(android.graphics.Typeface.MONOSPACE);
            sel.setTextColor(Fx.accent(this));
            r.addView(sel, new LinearLayout.LayoutParams(-1, -2));
            TextView meta = new TextView(this);
            meta.setText((p[1].isEmpty() ? p[0] : p[1])
                    + (p[2].isEmpty() ? "" : "." + p[2].replace(" ", "."))
                    + " — " + p[3] + " x " + p[4] + " px"
                    + (p[5].isEmpty() ? "" : " — \"" + p[5] + "\""));
            meta.setTextSize(12f);
            meta.setTextColor(Fx.dim(this));
            meta.setMaxLines(2);
            meta.setEllipsize(android.text.TextUtils.TruncateAt.END);
            r.addView(meta, new LinearLayout.LayoutParams(-1, -2));
            // v1.4.37-beta20 (P3) — THE EDITOR DOOR: a tap opens the element
            // editor (live styles / HTML / text / actions); the long-press
            // keeps the copy gesture
            r.setOnClickListener(v -> {
                Ui.tap(v);
                openElementEditor(p);
            });
            r.setOnLongClickListener(v -> {
                clip(p[0]);
                return true;
            });
            tabContent.addView(r, new LinearLayout.LayoutParams(-1, -2));
        }
    }

    /**
     * v1.4.37-beta20 (P3) — THE ELEMENT EDITOR (the "editable/executable"
     * round). The pick's live handle (data-bolt-pick id) re-finds the
     * element on the page through the live WebView; the sheet reads the
     * element's current inline CSS / HTML / text first, then every Apply
     * edits the LIVE element. The actions row carries hide / unhide /
     * remove / block-forever; the Run field executes JavaScript with the
     * element as $0 (Chrome's own convention).
     */
    private void openElementEditor(final String[] p) {
        final String pickId = p.length > 6 ? p[6] : "";
        final String sel = p[0];
        final android.webkit.WebView w = DevLog.liveWeb();
        if (w == null) {
            Fx.toast(this, "No live page");
            return;
        }
        final android.widget.LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        TextView t = new TextView(this);
        t.setText(sel);
        t.setTextSize(15);
        t.setTypeface(Ui.medium());
        t.setTextColor(Fx.txt(this));
        t.setMaxLines(2);
        t.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        t.setPadding(Fx.dp(this, 4), Fx.dp(this, 10), Fx.dp(this, 4), Fx.dp(this, 4));
        body.addView(t, new LinearLayout.LayoutParams(-1, -2));
        TextView sub = new TextView(this);
        sub.setText(pickId.isEmpty()
                ? "Older pick — no live handle; the CSS edits address the selector"
                : "Live element — edits apply to the picked element");
        sub.setTextSize(12f);
        sub.setTextColor(Fx.dim(this));
        sub.setPadding(Fx.dp(this, 4), 0, Fx.dp(this, 4), Fx.dp(this, 6));
        body.addView(sub, new LinearLayout.LayoutParams(-1, -2));

        // the address: by the live pick id when present, else the selector
        final String addr = pickId.isEmpty()
                ? "'" + sel.replace("'", "\\'") + "'"
                : "'[data-bolt-pick=\"" + pickId + "\"]'";

        final EditText css = new EditText(this);
        css.setHint("inline CSS (e.g. color: red; border: 1px solid)");
        css.setTypeface(android.graphics.Typeface.MONOSPACE);
        css.setTextSize(12.5f);
        css.setTextColor(Fx.txt(this));
        css.setHintTextColor(Fx.dim(this));
        css.setMinLines(2);
        css.setGravity(Gravity.TOP);
        try { css.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this)); } catch (Throwable ignored) {}
        css.setPadding(Fx.dp(this, 14), Fx.dp(this, 10), Fx.dp(this, 14), Fx.dp(this, 10));
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-1, -2);
        clp.topMargin = Fx.dp(this, 10);
        body.addView(css, clp);

        final EditText html = new EditText(this);
        html.setHint("outerHTML — replace the element wholesale");
        html.setTypeface(android.graphics.Typeface.MONOSPACE);
        html.setTextSize(12.5f);
        html.setTextColor(Fx.txt(this));
        html.setHintTextColor(Fx.dim(this));
        html.setMinLines(2);
        html.setGravity(Gravity.TOP);
        try { html.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this)); } catch (Throwable ignored) {}
        html.setPadding(Fx.dp(this, 14), Fx.dp(this, 10), Fx.dp(this, 14), Fx.dp(this, 10));
        LinearLayout.LayoutParams hlp = new LinearLayout.LayoutParams(-1, -2);
        hlp.topMargin = Fx.dp(this, 8);
        body.addView(html, hlp);

        final EditText js = new EditText(this);
        js.setHint("run JS — the element is $0 (e.g. $0.click())");
        js.setTypeface(android.graphics.Typeface.MONOSPACE);
        js.setTextSize(12.5f);
        js.setTextColor(Fx.txt(this));
        js.setHintTextColor(Fx.dim(this));
        js.setSingleLine();
        try { js.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this)); } catch (Throwable ignored) {}
        js.setPadding(Fx.dp(this, 14), Fx.dp(this, 10), Fx.dp(this, 14), Fx.dp(this, 10));
        LinearLayout.LayoutParams jlp = new LinearLayout.LayoutParams(-1, -2);
        jlp.topMargin = Fx.dp(this, 8);
        body.addView(js, jlp);

        // the prefill read (async: the page answers with the live values)
        w.evaluateJavascript("(function(){try{var e=document.querySelector("
                + addr + ");if(!e)return JSON.stringify(null);"
                + "return JSON.stringify({css:e.style.cssText||'',"
                + "html:e.outerHTML.slice(0,2000),text:(e.textContent||'').trim().slice(0,500)});"
                + "}catch(x){return JSON.stringify(null)}})()", res -> runOnUiThread(() -> {
            try {
                if (res != null && !"null".equals(res)) {
                    org.json.JSONObject o = new org.json.JSONObject(res);
                    if (css.getText().length() == 0 && o.has("css"))
                        css.setText(o.optString("css"));
                    if (o.has("html")) html.setText(o.optString("html"));
                }
            } catch (Throwable ignored) {}
        }));

        // the action row: Apply style / Apply HTML / Run / Hide / Remove / Block
        android.widget.Button applyCss = Ui.filled(this, "Apply style");
        applyCss.setOnClickListener(v -> {
            Ui.tap(v);
            evalOnPage("(function(){try{var e=document.querySelector("
                    + addr + ");if(e)e.style.cssText=" + jsString(css.getText().toString())
                    + ";}catch(x){}})()");
        });
        LinearLayout.LayoutParams alp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 46));
        alp.topMargin = Fx.dp(this, 12);
        body.addView(applyCss, alp);

        android.widget.Button applyHtml = Ui.filled(this, "Replace HTML");
        applyHtml.setOnClickListener(v -> {
            Ui.tap(v);
            evalOnPage("(function(){try{var e=document.querySelector("
                    + addr + ");if(e){var s=document.createElement('div');"
                    + "s.innerHTML=" + jsString(html.getText().toString()) + ";"
                    + "e.replaceWith.apply(e,Array.prototype.slice.call(s.childNodes));}}catch(x){}})()");
        });
        LinearLayout.LayoutParams ahlp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 46));
        ahlp.topMargin = Fx.dp(this, 8);
        body.addView(applyHtml, ahlp);

        android.widget.Button runJs = Ui.filled(this, "Run JS on $0");
        runJs.setOnClickListener(v -> {
            Ui.tap(v);
            String code = js.getText().toString();
            if (code.isEmpty()) return;
            evalOnPage("(function(){try{var $0=document.querySelector("
                    + addr + ");if($0){var r=(function(){" + code + "})();"
                    + "console.log('[Bolt $0] ' + String(r));}}catch(x){}})()");
        });
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 46));
        rlp.topMargin = Fx.dp(this, 8);
        body.addView(runJs, rlp);

        LinearLayout actRow = new LinearLayout(this);
        actRow.setOrientation(LinearLayout.HORIZONTAL);
        actRow.setGravity(Gravity.CENTER_VERTICAL);
        String[] acts = { "Hide", "Unhide", "Remove" };
        final Runnable[] fns = {
                () -> evalOnPage("(function(){try{var e=document.querySelector("
                        + addr + ");if(e)e.style.display='none';}catch(x){}})()"),
                () -> evalOnPage("(function(){try{var e=document.querySelector("
                        + addr + ");if(e)e.style.display='';}catch(x){}})()"),
                () -> evalOnPage("(function(){try{var e=document.querySelector("
                        + addr + ");if(e)e.remove();}catch(x){}})()")
        };
        for (int i = 0; i < acts.length; i++) {
            final int ix = i;
            TextView a = new TextView(this);
            a.setText(acts[i]);
            a.setTextSize(13f);
            a.setTypeface(Ui.medium());
            a.setTextColor(Fx.accent(this));
            a.setPadding(Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10));
            a.setOnClickListener(v -> {
                Ui.tap(v);
                fns[ix].run();
            });
            actRow.addView(a, new LinearLayout.LayoutParams(-2, -2));
        }
        TextView blk = new TextView(this);
        blk.setText("Block forever");
        blk.setTextSize(13f);
        blk.setTypeface(Ui.medium());
        blk.setTextColor(0xFFE5484D);
        blk.setPadding(Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10), Fx.dp(this, 10));
        blk.setOnClickListener(v -> {
            Ui.tap(v);
            String host = "";
            try { host = com.bolt.browser.util.Fx.hostOf(w.getUrl()); } catch (Throwable ignored) {}
            if (!host.isEmpty()) {
                com.bolt.browser.util.Prefs.get(this).addZap(host, sel);
                evalOnPage("(function(){try{document.querySelectorAll('"
                        + sel.replace("'", "\\'") + "').forEach(function(e){e.remove();});}catch(x){}})()");
                Fx.toast(this, "Hidden on " + host);
            }
        });
        actRow.addView(blk, new LinearLayout.LayoutParams(-2, -2));
        LinearLayout.LayoutParams arlp = new LinearLayout.LayoutParams(-1, -2);
        arlp.topMargin = Fx.dp(this, 6);
        body.addView(actRow, arlp);

        TextView closeRow = new TextView(this);
        closeRow.setText(R.string.close);
        closeRow.setTextSize(13.5f);
        closeRow.setTextColor(Fx.dim(this));
        closeRow.setPadding(Fx.dp(this, 4), Fx.dp(this, 14), Fx.dp(this, 4), Fx.dp(this, 6));
        closeRow.setOnClickListener(v -> {
            Ui.tap(v);
            if (sheet[0] != null) sheet[0].dismiss();
        });
        body.addView(closeRow, new LinearLayout.LayoutParams(-2, -2));

        sheet[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }

    /** run JS on the live page (the editor's execution door). */
    private void evalOnPage(String js) {
        try {
            android.webkit.WebView w = DevLog.liveWeb();
            if (w == null) {
                Fx.toast(this, "No live page");
                return;
            }
            w.evaluateJavascript(js, null);
        } catch (Throwable t) {
            Fx.toast(this, "Eval failed");
        }
    }

    /** JSON-quote a raw string into JS source. */
    private static String jsString(String s) {
        try {
            org.json.JSONObject o = new org.json.JSONObject();
            o.put("v", s == null ? "" : s);
            String j = o.toString();
            int c = j.indexOf(':');
            return j.substring(c + 1, j.length() - 1);
        } catch (Throwable t) {
            return "''";
        }
    }

    // ---------------------------------------------------------------- page

    private void renderPage(android.webkit.WebView w) {
        String url = "", ua = "";
        try {
            if (w != null) {
                url = w.getUrl() == null ? "" : w.getUrl();
                ua = w.getSettings().getUserAgentString();
            }
        } catch (Throwable ignored) {}
        addFact("URL", url);
        addFact("Host", url.isEmpty() ? "" : com.bolt.browser.util.Fx.hostOf(url));
        addFact("User agent", ua);
        String js = w == null ? "" : String.valueOf(w.getSettings().getJavaScriptEnabled());
        addFact("JavaScript", js);
        // v1.4.37-beta20 (P3): the pick handle state — the $0 convention's
        // honest read-back
        try {
            if (w != null) {
                addFact("$0", "the last picked element — Console and the "
                        + "element editor address it as $0");
            }
        } catch (Throwable ignored) {}
    }

    private void addFact(String k, String v) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.VERTICAL);
        r.setPadding(0, Fx.dp(this, 9), 0, Fx.dp(this, 9));
        TextView key = new TextView(this);
        key.setText(k);
        key.setTextSize(12.5f);
        key.setTextColor(Fx.dim(this));
        r.addView(key, new LinearLayout.LayoutParams(-1, -2));
        TextView val = new TextView(this);
        val.setText(v == null || v.isEmpty() ? "—" : v);
        val.setTextSize(13.5f);
        val.setTypeface(android.graphics.Typeface.MONOSPACE);
        val.setTextColor(Fx.txt(this));
        val.setTextIsSelectable(true);
        r.addView(val, new LinearLayout.LayoutParams(-1, -2));
        tabContent.addView(r, new LinearLayout.LayoutParams(-1, -2));
    }

    private void clip(String s) {
        try {
            android.content.ClipboardManager cm =
                    (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            cm.setPrimaryClip(android.content.ClipData.newPlainText("DevTools", s));
            Toast.makeText(this, R.string.copied, Toast.LENGTH_SHORT).show();
        } catch (Throwable ignored) {}
    }
}
