package com.bolt.browser.scripts;

import android.os.Bundle;
import android.view.View;
import android.widget.EditText;


import com.bolt.browser.ui.BaseListActivity;
import com.bolt.browser.R;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;

import java.io.File;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Manage userscripts: install from URL (Greasy Fork), create, edit, toggle, delete. */
public class UserscriptsActivity extends BaseListActivity {

    @Override
    protected String title() { return getString(R.string.userscripts); }
    /** v1.4.37-beta18 (P2) — a SETTINGS screen: its rows ride the
     *  user's browser-settings font offset (Appearance → Fonts). */
    @Override
    protected boolean settingsFontTree() { return true; }

    @Override
    protected void build() {
        // v1.3.35 empty state
        emptyIcon = R.drawable.ic_script;
        emptyTitleRes = R.string.empty_userscripts_title;
        emptySubRes = R.string.empty_userscripts_sub;
        List<Row> rows = new ArrayList<>();
        List<UserscriptEngine.Script> scripts = UserscriptEngine.all(this);
        final Map<String, Boolean> state = UserscriptEngine.loadState(this);
        for (final UserscriptEngine.Script s : scripts) {
            Row r = new Row();
            r.icon = R.drawable.ic_script;
            r.title = s.name;
            // v1.4.37-beta21 (P4, serial audit) — THE EMPTY-MATCH GUARD: a
            // script with only @include rules (no @match — the classic
            // Greasemonkey shape, common on Greasy Fork) has an EMPTY
            // matches list, and the old ternary fell into get(0) on it —
            // IndexOutOfBoundsException on opening the Userscripts screen
            // (UserscriptEngine.matches() itself treats "no rules = run
            // everywhere", so the state is fully legal).
            r.sub = s.matches.isEmpty()
                    ? (s.includes.isEmpty() ? "runs everywhere"
                        : s.includes.size() > 1 ? s.includes.size() + " include rules"
                            : s.includes.get(0))
                    : (s.matches.size() > 1 ? s.matches.size() + " match rules"
                        : s.matches.get(0));
            r.switchRow = true;
            r.checked = s.enabled;
            r.switchChange = (b, on) -> {
                state.put(s.file, on);
                UserscriptEngine.saveState(this, state);
            };
            r.click = v -> editScript(s);
            rows.add(r);
        }
        if (rows.isEmpty()) {
            Row r = new Row();
            r.icon = R.drawable.ic_script;
            r.title = getString(R.string.empty);
            r.sub = "Install userscripts from Greasy Fork URLs";
            rows.add(r);
        }
        setRows(rows);
        actionBtn.setVisibility(View.VISIBLE);
        actionBtn.setImageResource(R.drawable.ic_plus);
        actionBtn.setOnClickListener(v -> addDialog());
    }

    private void addDialog() {
        // v1.4.37-beta6 (WIP 7 P5): the stock input dialog → the ZEN sheet
        // (the §5 law: no stock popups anywhere). New script rides the
        // sheet's second button.
        final android.widget.LinearLayout body =
                com.bolt.browser.util.Ui.sheetBody(this);
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        final android.widget.TextView t = new android.widget.TextView(this);
        t.setText(R.string.add_script);
        t.setTextSize(18);
        t.setTypeface(com.bolt.browser.util.Ui.medium());
        t.setTextColor(Fx.txt(this));
        t.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8));
        body.addView(t, new android.widget.LinearLayout.LayoutParams(-1, -2));
        final EditText et = new EditText(this);
        et.setHint("https://greasyfork.org/.../script.user.js");
        et.setSingleLine();
        et.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this));
        et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12));
        body.addView(et, new android.widget.LinearLayout.LayoutParams(-1, -2));
        android.widget.Button add = com.bolt.browser.util.Ui.filled(this, getString(R.string.add));
        add.setOnClickListener(vv -> {
            String u = et.getText().toString().trim();
            if (u.startsWith("http")) install(u);
            if (sheet[0] != null) sheet[0].dismiss();
        });
        android.widget.LinearLayout.LayoutParams alp =
                new android.widget.LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        alp.topMargin = Fx.dp(this, 14);
        body.addView(add, alp);
        android.widget.Button newS = com.bolt.browser.util.Ui.quiet(this, getString(R.string.new_script));
        newS.setOnClickListener(vv -> {
            if (sheet[0] != null) sheet[0].dismiss();
            newScript();
        });
        android.widget.LinearLayout.LayoutParams nlp =
                new android.widget.LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        nlp.topMargin = Fx.dp(this, 8);
        body.addView(newS, nlp);
        sheet[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }


    private void install(final String url) {
        Fx.toast(this, "Downloading script…");
        new Thread(() -> {
            // v1.4.37-beta21 (P4, serial audit) — the download closes its
            // connection/streams on EVERY path now and checks the status:
            // a 404/500 HTML error page used to be saved verbatim as a
            // script, get wrapped with a synthetic @match * header (no
            // ==UserScript== marker inside), and run everywhere.
            HttpURLConnection c = null;
            try {
                c = (HttpURLConnection) new URL(url).openConnection();
                c.setConnectTimeout(15000);
                c.setReadTimeout(20000);
                c.setRequestProperty("User-Agent",
                        "Mozilla/5.0 (Linux; Android 10) BoltBrowser/1.2");
                final int status = c.getResponseCode();
                if (status != 200) {
                    final String st = String.valueOf(status);
                    runOnUiThread(() -> Fx.toast(this,
                            "Download failed (HTTP " + st + ")"));
                    return;
                }
                String code;
                try (InputStream in = c.getInputStream()) {
                    java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                    byte[] b = new byte[8192];
                    int n;
                    while ((n = in.read(b)) > 0) bo.write(b, 0, n);
                    code = new String(bo.toByteArray(), StandardCharsets.UTF_8);
                }
                if (!code.contains("==UserScript==")) code =
                        "// ==UserScript==\n// @name Script\n// @match *\n// ==/UserScript==\n"
                                + code;
                String name = "script_" + System.currentTimeMillis() + ".user.js";
                File f = new File(Prefs.get(this).scriptsDir(), name);
                Fx.writeText(f, code);
                runOnUiThread(() -> {
                    Fx.toast(this, "Script installed");
                    refresh();
                });
            } catch (Throwable e) {
                runOnUiThread(() -> Fx.toast(this, "Download failed"));
            } finally {
                if (c != null) try { c.disconnect(); } catch (Throwable ignored) {}
            }
        }, "scriptdl").start();
    }

    private void newScript() {
        String template = "// ==UserScript==\n// @name        My script\n"
                + "// @match      https://example.com/*\n// @grant       none\n"
                + "// ==/UserScript==\n\nconsole.log('Hello from Bolt userscript');\n";
        editRaw("script_" + System.currentTimeMillis() + ".user.js", template, true);
    }

    private void editScript(final UserscriptEngine.Script s) {
        // v1.4.37-beta11 (P3): the script row menu joins THE ZEN ACTION
        // SHEET family (was a bare text list); handlers byte-identical.
        final File f = new File(Prefs.get(this).scriptsDir(), s.file);
        List<com.bolt.browser.util.Ui.ActionRow> rows = new ArrayList<>();
        rows.add(new com.bolt.browser.util.Ui.ActionRow(R.drawable.ic_edit,
                getString(R.string.edit),
                "Open it in the built-in editor.", false, () ->
                editRaw(s.file, Fx.readText(f), false)));
        rows.add(new com.bolt.browser.util.Ui.ActionRow(R.drawable.ic_trash,
                getString(R.string.delete),
                "Remove the script from the manager.", true, () -> {
                    f.delete();
                    // v1.4.37-beta21 (P4, serial audit) — the toggle-state
                    // entry dies with the script (scriptState.json only
                    // grows before; every deleted script left its row
                    // behind forever, parsed on every signature check).
                    try {
                        Map<String, Boolean> st = UserscriptEngine.loadState(this);
                        st.remove(s.file);
                        UserscriptEngine.saveState(this, st);
                    } catch (Throwable ignored) {}
                    refresh();
                }));
        com.bolt.browser.util.Ui.actionSheet(this, s.name,
                "The userscript manager", null, rows);
    }

    private void editRaw(final String file, String code, final boolean isNew) {
        // v1.4.37-beta6 (WIP 7 P5): the stock editor dialog → the ZEN sheet
        final android.widget.LinearLayout body =
                com.bolt.browser.util.Ui.sheetBody(this);
        final android.app.Dialog[] sheet = new android.app.Dialog[1];
        final android.widget.TextView t = new android.widget.TextView(this);
        t.setText(R.string.edit);
        t.setTextSize(18);
        t.setTypeface(com.bolt.browser.util.Ui.medium());
        t.setTextColor(Fx.txt(this));
        t.setPadding(Fx.dp(this, 6), Fx.dp(this, 12), Fx.dp(this, 6), Fx.dp(this, 8));
        body.addView(t, new android.widget.LinearLayout.LayoutParams(-1, -2));
        final EditText et = new EditText(this);
        et.setText(code);
        et.setTypeface(android.graphics.Typeface.MONOSPACE);
        et.setTextSize(13);
        et.setMinLines(12);
        et.setGravity(android.view.Gravity.TOP);
        et.setBackground(com.bolt.browser.util.ZenTokens.pillBg(this));
        et.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12));
        body.addView(et, new android.widget.LinearLayout.LayoutParams(-1, -2));
        android.widget.Button save = com.bolt.browser.util.Ui.filled(this, getString(R.string.save));
        save.setOnClickListener(vv -> {
            File f = new File(Prefs.get(this).scriptsDir(), file);
            Fx.writeText(f, et.getText().toString());
            Fx.toast(this, getString(R.string.saved));
            if (sheet[0] != null) sheet[0].dismiss();
            refresh();
        });
        android.widget.LinearLayout.LayoutParams slp =
                new android.widget.LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        slp.topMargin = Fx.dp(this, 14);
        body.addView(save, slp);
        sheet[0] = com.bolt.browser.util.Ui.showSheet(this, body);
    }
}
