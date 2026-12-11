package com.bolt.browser.ui;

import android.app.Activity;
import android.content.Intent;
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
 *  - **Elements** — the element-picker door (the in-page picker or the
 *    classic inspector) + the picked-element history with each pick's
 *    selector, tag, size and the Zap action.
 *  - **Page** — the live tab's facts: URL, title, host, user agent.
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

        // ---- the tab bar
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
        evHint.setText("Run JavaScript on the page");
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
        hint.setText("Pick elements on the live page to inspect and hide them. "
                + "A pick shows its selector, size and text — and can be blocked "
                + "forever on this site.");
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
        hist.setText("Picked this session");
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
            r.setOnClickListener(v -> {
                Ui.tap(v);
                clip(p[0]);
            });
            r.setOnLongClickListener(v -> {
                clip(p[0]);
                return true;
            });
            tabContent.addView(r, new LinearLayout.LayoutParams(-1, -2));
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
