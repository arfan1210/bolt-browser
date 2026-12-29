# HANDBACK — v1.4.37-beta96 (Round 4 HOTFIX 5: THE MERGE-COPY)

versionCode 243 / "1.4.37-beta96" on wip/v1437 (main UNMOVED). Base = the
beta95 head 8e8e56a0. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE MERGE-COPY (core/CookieDb.copyInto) — attributes from main's Cookies DB (plaintext columns), values from main's own CookieManager.getCookie, re-set into the container's manager as real Set-Cookie lines | DONE + probes; the device RED→GREEN is the owner's run | CookieDbTest 8/8 on a REAL SQLite jar with Chromium's own meta schema (meta key column; 5 set / 1 miss / 1 CHIPS / 1 expired / 1 plaintext; a refused write = fail; no DB = not carried; the mid-flow ban; the plain root wins) + SimMerge (compiled + run by the rung: the brief's HttpOnly + Domain=.google.com + SameSite=None + Secure row, value from a stubbed getCookie) |
| P1 the AES decrypt path DELETED | DONE | `theAesDecryptPath_isDeleted` (a reflection pin: no decryptValue / decryptWith / V10_KEY / EMPTY_KEY / CIPHER, no javax.crypto import) + test_v1517 B15 |
| P1 metaVersion reads Chromium's key column | DONE | `theMetaVersion_readsChromiumsOwnKeyColumn` (a table that ALSO carries a `name` column, as the beta95 fixture wrongly did — and still reads 0 for it, the live dbver=0 explained) |
| P2 no other behaviour change (fresh clean; seed-once skip; lossy fallback legs) | KEPT | the seed line byte-exact (test_v1517 C5); the fallback runs when the merge is not carried (C3); an abort writes nothing (C4) |
| FINAL GATE test_v1517 | GREEN, wired after test_v1516 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta95 review → this round)

| Reported (the owner's beta95 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `container decrypt rows=2315 set=0 fail=1775 … dbver=0` → "via=lossy", Google + chess.com mangled | FIXED by design + probes; the device RED→GREEN is the owner's run | Two independent corpses: (a) the AES decrypt opened NO row on the device (fail=1775, the peanuts/v10 recipe does not open this WebView build's blobs — NOT investigated further, the path is deleted); (b) `metaVersion()` read the column "name" (Chromium's key column is "key" — sql/meta_table.cc), so dbver read 0. Now no decrypt exists; values come from Chromium's own getCookie. `aRealJar_mergesMainValuesWithDbAttributes`. |
| the cookie count is a fraction of the jar | ADDRESSED | every live row with a value is written; `container merge rows=N set=M miss=K` names the real split on the device. |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact). |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1517 C5 (the seed line byte-exact), D2/D3. |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix (UNTOUCHED this round)
```xml
    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row's keyed-tag
         keys. View.setTag(int, Object) REFUSES framework ids (package byte
         0x01 — android.R.id.* throw IllegalArgumentException: "The key
         must be an application-specific resource id"); the beta91 pool keyed
         its rows by android.R.id.icon/title/text1 and the FIRST pooled bind
         crashed the browser on the first settings-search keystroke. An
         application id (package byte 0x7f) is the only legal key. -->
    <item name="sh_pool_icon" type="id" />
    <item name="sh_pool_title" type="id" />
    <item name="sh_pool_cat" type="id" />
</resources>
```
```java
    private void bindResultRow(int slot, Entry e) {
        LinearLayout row;
        ImageView ic;
        TextView title;
        TextView cat;
        if (slot < rowPool.size()) {
            row = rowPool.get(slot);
            ic = (ImageView) row.getTag(R.id.sh_pool_icon);
            title = (TextView) row.getTag(R.id.sh_pool_title);
            cat = (TextView) row.getTag(R.id.sh_pool_cat);
        } else {
            row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(android.view.Gravity.CENTER_VERTICAL);
            // v1.4.37-beta91 (P5) — the search rows ride the font law +
            // the roomier horizontal padding too
            row.setPadding(Fx.dp(this, 16), Fx.dp(this, 10), Fx.dp(this, 16), Fx.dp(this, 10));
            row.setBackground(com.bolt.browser.util.Ui.rowBg(this));
            row.setClickable(true);
            ic = new ImageView(this);
            ic.setColorFilter(Fx.tint(this));
            com.bolt.browser.util.Ui.iconify(ic, false);
            row.addView(ic, new LinearLayout.LayoutParams(Fx.dp(this, 30), Fx.dp(this, 30)));
            LinearLayout col = new LinearLayout(this);
            col.setOrientation(LinearLayout.VERTICAL);
            title = new TextView(this);
            title.setTextSize(shFont(16));
            title.setTextColor(Fx.txt(this));
            col.addView(title, new LinearLayout.LayoutParams(-1, -2));
            cat = new TextView(this);
            cat.setTextSize(shFont(12));
            cat.setTextColor(Fx.dim(this));
            col.addView(cat, new LinearLayout.LayoutParams(-1, -2));
            row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
            LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
            rlp.bottomMargin = Fx.dp(this, 8);
            results.addView(row, rlp);
            row.setTag(R.id.sh_pool_icon, ic);
            row.setTag(R.id.sh_pool_title, title);
            row.setTag(R.id.sh_pool_cat, cat);
            rowPool.add(row);
        }
        ic.setImageResource(e.icon);
        title.setText(e.title);
        cat.setText(e.cat);
        row.setOnClickListener(v -> e.open.run());
        row.setVisibility(android.view.View.VISIBLE);
```

### 3.0b STANDING — the beta92 laws the lossy FALLBACK still rides (BrowserActivity.java)
```java
    public static String containerProfileDirFromRegistry(
            java.io.File registry, String profileName) {
        try {
            if (registry == null || !registry.isFile() || registry.length() <= 0
                    || registry.length() > 2L * 1024 * 1024) return null;
            byte[] raw = new byte[(int) registry.length()];
            int off = 0;
            java.io.FileInputStream in = new java.io.FileInputStream(registry);
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally {
                try { in.close(); } catch (Throwable ignored) {}
            }
            org.json.JSONObject o = new org.json.JSONObject(
                    new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
            org.json.JSONArray list = o.optJSONArray("profile.list");
            if (list == null) return null;
            for (int i = 0; i < list.length() && i < 512; i++) {
                org.json.JSONObject e = list.optJSONObject(i);
                if (e == null || !profileName.equals(e.optString("name"))) continue;
                String path = e.optString("path");
                // the ONE upstream shape: "Profile " + a decimal number
                return CONTAINER_PROFILE_DIR.matcher(path).matches() ? path : null;
            }
        } catch (Throwable ignored) {}
        return null;
    }

    public static final java.util.regex.Pattern CONTAINER_PROFILE_DIR =
            java.util.regex.Pattern.compile("Profile [0-9]{1,9}");
```
```java
    protected int copyCookiesToJar(android.webkit.CookieManager dst,
            java.util.HashSet<String> hosts) {
        int copied = 0;
        final int[] attrs = containerCopyAttrs.get();
        attrs[0] = 0;
        attrs[1] = 0;
        if (dst == null || hosts == null || hosts.isEmpty()) return 0;
        android.webkit.CookieManager src = android.webkit.CookieManager.getInstance();
        // dedup by (name, base) for the domain-cookie leg; seenTargets keeps
        // each host's read single-shot
        java.util.HashSet<String> seenTargets = new java.util.HashSet<>();
        java.util.HashSet<String> seenDomainCookies = new java.util.HashSet<>();
        for (String h : hosts) {
            try {
                if (h == null || h.isEmpty()) continue;
                String base = Fx.baseDomain(h);
                for (String hh : new String[]{h, base}) {
                    if (hh == null || hh.isEmpty()) continue;
                    String targetUrl = "https://" + hh + "/";
                    if (!seenTargets.add(targetUrl)) continue;
```

### 3.1 P1 — the class law (CookieDb.java)
```java
/** v1.4.37-beta96 (P1) — THE MERGE-COPY. History: the lossy getCookie
 *  copy returns name=value only (no attributes), so it can never carry
 *  HttpOnly / Domain / SameSite faithfully; beta95 replaced it with a
 *  DECRYPT of main's Cookies DB — and on the owner's device the AES
 *  decrypt failed for EVERY row (rows=2315 set=0 fail=1775: the peanuts/
 *  v10 recipe does not open this WebView build's blobs) and the meta
 *  version was read from the wrong column ("name" — Chromium's key column
 *  is "key", sql/meta_table.cc), so dbver read 0. It fell back to the
 *  lossy copy again.
 *  THE LAW NOW — MERGE THE TWO SOURCES, each doing what it is good at:
 *  (A) the DB's ATTRIBUTE columns are PLAINTEXT: host_key, name, path,
 *      expires_utc, is_secure, is_httponly, samesite,
 *      top_frame_site_key, has_expires (read from a private temp copy of
 *      main's DB + -wal + -shm — Chromium holds the original open);
 *  (B) the VALUES come from MAIN's own CookieManager.getCookie(url) —
 *      Chromium's own decrypt, all-inclusive (HttpOnly included);
 *  (C) each row is re-set into the CONTAINER's profile CookieManager as a
 *      real Set-Cookie line built from (A) with the value from (B).
 *  NO decrypt happens in this class any more. The lossy copy is the
 *  fallback whenever the merge is NOT carried (the DB unreadable, or
 *  set=0 — the caller's law, BrowserActivity).
 *  PRIVACY: counts only ever leave this class — never a host, a name or a
 *  value. */
public final class CookieDb {
```

### 3.2 P1 — locate main's DB (the PLAIN app_webview root wins over a suffixed sibling)
```java
    /** main's Cookies DB: Default/Cookies first, then the single-layout root
     *  Cookies, in every WebView data root (plain + suffixed siblings). */
    static File locateMainDb(Context c) {
        try {
            File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return null;
            File[] kids = dataRoot.listFiles();
            if (kids == null) return null;
            // the PLAIN root (main's own profile) wins over any suffixed
            // sibling (the incognito root) whatever order listFiles() answers
            File fallback = null;
            File suffixed = null;
            for (File root : kids) {
                if (!root.isDirectory()) continue;
                String rn = root.getName();
                if (!(rn.equals("app_webview") || rn.startsWith("app_webview_"))) continue;
                File d = new File(new File(root, "Default"), "Cookies");
                if (d.isFile() && d.length() > 0) {
                    if (rn.equals("app_webview")) return d;
                    if (suffixed == null) suffixed = d;
                }
                File r = new File(root, "Cookies");
                if (r.isFile() && r.length() > 0) {
                    if (rn.equals("app_webview")) fallback = r;
                    else if (fallback == null && suffixed == null) suffixed = r;
                }
            }
            return fallback != null ? fallback : suffixed;
```

### 3.3 P1 — the temp copy (+ -wal + -shm), the row read, and metaVersion on Chromium's own key column
```java
    /** (1) copy the DB + -wal + -shm to a private temp dir, then read every
     *  row + the meta version. [why] names a refusal; rows stays 0. */
    public static Copy read(Context c, List<Row> out) {
        Copy k = new Copy();
        File src = locateMainDb(c);
        if (src == null) {
            k.why = "no-source";
            return k;
        }
        File dir = null;
        SQLiteDatabase db = null;
        try {
            dir = new File(c.getCacheDir(), "bolt-jar-" + System.nanoTime());
            if (!dir.isDirectory() && !dir.mkdirs()) {
                k.why = "no-tmp";
                return k;
            }
            // the copy under a read lock: a read-only cursor on the SOURCE
            // holds a read transaction while the files copy
            SQLiteDatabase ro = null;
            Cursor cur = null;
            try {
                ro = SQLiteDatabase.openDatabase(src.getAbsolutePath(), null,
                        SQLiteDatabase.OPEN_READONLY);
                cur = ro.rawQuery("SELECT COUNT(*) FROM cookies", null);
                cur.moveToFirst();
            } catch (Throwable ignored) {
            } finally {
                if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
                if (ro != null) { try { ro.close(); } catch (Throwable ignored) {} }
            }
            boolean haveDb = false;
            for (String s : SIBLINGS) {
                File f = new File(src.getParentFile(), "Cookies" + s);
                if (!f.isFile()) continue;
                try {
                    java.nio.file.Files.copy(f.toPath(), new File(dir, "Cookies" + s).toPath());
                    if (s.isEmpty()) haveDb = true;
                } catch (Throwable ignored) {}
            }
            if (!haveDb) {
                k.why = "copy-failed";
                return k;
            }
            // the COPY is ours: writable, so SQLite may rebuild a stale
            // wal-index when the copied -shm does not match the -wal
            db = SQLiteDatabase.openDatabase(new File(dir, "Cookies").getAbsolutePath(),
                    null, SQLiteDatabase.OPEN_READWRITE);
            k.dbver = metaVersion(db);
            String cols = "host_key, name, value, encrypted_value, path, expires_utc,"
                    + " is_secure, is_httponly, samesite, top_frame_site_key, has_expires";
            Cursor q = null;
            try {
                q = db.rawQuery("SELECT " + cols + " FROM cookies", null);
            } catch (Throwable first) {
                // an older schema: no top_frame_site_key column (v < 24)
                q = db.rawQuery("SELECT host_key, name, value, encrypted_value, path,"
                        + " expires_utc, is_secure, is_httponly, samesite, NULL, has_expires"
                        + " FROM cookies", null);
            }
            while (q.moveToNext()) {
                Row r = new Row();
                r.host = q.getString(0);
                r.name = q.getString(1);
                r.value = q.getString(2);
                r.encrypted = q.getBlob(3);
                r.path = q.getString(4);
                r.expiresUtc = q.getLong(5);
                r.secure = q.getInt(6);
                r.httponly = q.getInt(7);
                r.samesite = q.getInt(8);
                r.topFrame = q.isNull(9) ? "" : q.getString(9);
                r.hasExpires = q.getInt(10);
                out.add(r);
            }
            q.close();
            k.rows = out.size();
            k.why = "ok";
            return k;
        } catch (Throwable t) {
            k.why = "unreadable";
            out.clear();
            k.rows = 0;
            return k;
        } finally {
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
            if (dir != null) {
                for (String s : SIBLINGS) {
                    try { new File(dir, "Cookies" + s).delete(); } catch (Throwable ignored) {}
                }
                try {
                    new File(dir, "Cookies-journal").delete();
                    dir.delete();
                } catch (Throwable ignored) {}
            }
        }
    }

    static int metaVersion(SQLiteDatabase db) {
        Cursor q = null;
        try {
            // Chromium's sql::MetaTable: CREATE TABLE meta (key … PRIMARY KEY, value …)
            q = db.rawQuery("SELECT value FROM meta WHERE key = 'version'", null);
            return q.moveToFirst() ? Integer.parseInt(q.getString(0)) : 0;
        } catch (Throwable ignored) {
            return 0;
        } finally {
            if (q != null) { try { q.close(); } catch (Throwable ignored) {} }
        }
    }

```

### 3.4 P1 — the Set-Cookie line from the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires)
```java
    /** an RFC 1123 HTTP-date ("EEE, dd MMM yyyy HH:mm:ss 'GMT'") */
    static String httpDate(long unixMs) {
        SimpleDateFormat f = new SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss 'GMT'",
                Locale.US);
        f.setTimeZone(TimeZone.getTimeZone("GMT"));
        return f.format(new Date(unixMs));
    }

    static boolean isExpired(Row r) {
        return r.hasExpires != 0 && r.expiresUtc > 0
                && r.expiresUtc / 1000 + CHROMIUM_EPOCH_MS
                        <= System.currentTimeMillis();
    }

    static String urlOf(Row r) {
        String bare = r.host.startsWith(".") ? r.host.substring(1) : r.host;
        return (r.secure != 0 ? "https" : "http") + "://" + bare + "/";
    }

    /** the line: name=value; Path=…; [Domain=…]; [Secure]; [HttpOnly];
     *  [SameSite=…]; [Expires=…]; [Partitioned]. A SameSite=None rides
     *  only with Secure (Chromium's own law). */
    static String setCookieLine(Row r, String value) {
        StringBuilder sb = new StringBuilder(r.name).append('=').append(value);
        sb.append("; Path=").append(r.path == null || r.path.isEmpty() ? "/" : r.path);
        if (r.host.startsWith(".")) sb.append("; Domain=").append(r.host);
        boolean secure = r.secure != 0;
        if (secure) sb.append("; Secure");
        if (r.httponly != 0) sb.append("; HttpOnly");
        if (r.samesite == 1) sb.append("; SameSite=Lax");
        else if (r.samesite == 2) sb.append("; SameSite=Strict");
        else if (r.samesite == 0 && secure) sb.append("; SameSite=None");
        if (r.hasExpires != 0 && r.expiresUtc > 0) {
            sb.append("; Expires=").append(httpDate(r.expiresUtc / 1000 + CHROMIUM_EPOCH_MS));
        }
        return sb.toString();
    }

```

### 3.5 P1 — the VALUES: readValues (one https getCookie per distinct live host+path, main's own manager)
```java
    /** (B) the VALUES: one getCookie read per distinct (host, path) of the
     *  rows, answered by MAIN's own CookieManager (Chromium's decrypt, all
     *  inclusive). Keyed by host|name. A read that returns nothing counts
     *  [unread]; the same name seen twice in one read (a host-only and a
     *  domain cookie sharing a name) keeps the first and counts [dup]. */
    static java.util.HashMap<String, String> readValues(CookieManager src, List<Row> rows, Copy k) {
        java.util.HashMap<String, String> out = new java.util.HashMap<>();
        java.util.LinkedHashSet<String> targets = new java.util.LinkedHashSet<>();
        for (Row r : rows) {
            if (r.host == null || r.host.isEmpty() || r.name == null || r.name.isEmpty()) continue;
            targets.add(bare(r.host) + "|" + (r.path == null || r.path.isEmpty() ? "/" : r.path));
        }
        for (String t : targets) {
            int bar = t.indexOf('|');
            String url = "https://" + t.substring(0, bar)
                    + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
            String line = null;
            try { line = src.getCookie(url); } catch (Throwable ignored) {}
            if (line == null || line.trim().isEmpty()) {
                k.unread++;
                continue;
            }
            for (String one : line.split(";")) {
                int eq = one.indexOf('=');
                if (eq <= 0) continue;
                String name = one.substring(0, eq).trim();
                if (name.isEmpty()) continue;
                String key = t.substring(0, bar) + "|" + name;
                if (out.putIfAbsent(key, one.substring(eq + 1)) != null) k.dup++;
            }
        }
        return out;
    }

    static String bare(String host) {
        return host.startsWith(".") ? host.substring(1) : host;
    }

```

### 3.6 P1 — the merge + the copy into the container's manager (live rows first, miss/plain split, the callback writes, the one bounded latch, the mid-flow ban)
```java
    /** asked every 32 rows: true once the container's first navigation
     *  committed — the mid-flow ban stops the copy (aborted=true). */
    public interface Abort {
        boolean navCommitted();
    }

    /** (B) the VALUES: one getCookie read per distinct (host, path) of the
     *  rows, answered by MAIN's own CookieManager (Chromium's decrypt, all
     *  inclusive). Keyed by host|name. A read that returns nothing counts
     *  [unread]; the same name seen twice in one read (a host-only and a
     *  domain cookie sharing a name) keeps the first and counts [dup]. */
    static java.util.HashMap<String, String> readValues(CookieManager src, List<Row> rows, Copy k) {
        java.util.HashMap<String, String> out = new java.util.HashMap<>();
        java.util.LinkedHashSet<String> targets = new java.util.LinkedHashSet<>();
        for (Row r : rows) {
            if (r.host == null || r.host.isEmpty() || r.name == null || r.name.isEmpty()) continue;
            targets.add(bare(r.host) + "|" + (r.path == null || r.path.isEmpty() ? "/" : r.path));
        }
        for (String t : targets) {
            int bar = t.indexOf('|');
            String url = "https://" + t.substring(0, bar)
                    + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
            String line = null;
            try { line = src.getCookie(url); } catch (Throwable ignored) {}
            if (line == null || line.trim().isEmpty()) {
                k.unread++;
                continue;
            }
            for (String one : line.split(";")) {
                int eq = one.indexOf('=');
                if (eq <= 0) continue;
                String name = one.substring(0, eq).trim();
                if (name.isEmpty()) continue;
                String key = t.substring(0, bar) + "|" + name;
                if (out.putIfAbsent(key, one.substring(eq + 1)) != null) k.dup++;
            }
        }
        return out;
    }

    static String bare(String host) {
        return host.startsWith(".") ? host.substring(1) : host;
    }

    /** the copy + the write; returns the counts (never a value). */
    public static Copy copyInto(CookieManager dst, Context c, Abort abort) {
        return copyInto(dst, c, abort, CookieManager.getInstance());
    }

    /** [src] = MAIN's own manager (the default profile's); a recorder rides
     *  here under Robolectric. */
    public static Copy copyInto(CookieManager dst, Context c, Abort abort, CookieManager src) {
        Copy k = new Copy();
        long t0 = android.os.SystemClock.uptimeMillis();
        try {
            List<Row> rows = new ArrayList<>();
            Copy read = read(c, rows);
            k.rows = read.rows;
            k.dbver = read.dbver;
            k.why = read.why;
            if (!"ok".equals(k.why)) {
                k.ms = android.os.SystemClock.uptimeMillis() - t0;
                return k;
            }
            // (A) the live rows first — dead ones (no name/host, CHIPS,
            // expired) never cost a read
            List<Row> live = new ArrayList<>();
            List<String> liveValues = new ArrayList<>();
            int n = 0;
            for (Row r : rows) {
                if (n++ % 32 == 0 && abort != null) {
                    boolean stop = false;
                    try { stop = abort.navCommitted(); } catch (Throwable ignored) {}
                    if (stop) {
                        k.aborted = true;
                        break;
                    }
                }
                if (r.name == null || r.name.isEmpty() || r.host == null || r.host.isEmpty()) {
                    k.skip++;
                    continue;
                }
                if (r.topFrame != null && !r.topFrame.isEmpty()) {
                    // CHIPS rows ride a partition key the app cannot set
                    k.chips++;
                    continue;
                }
                if (isExpired(r)) {
                    k.skip++;
                    continue;
                }
                live.add(r);
            }
            // (B) the values for exactly those rows
            java.util.HashMap<String, String> values = readValues(src, live, k);
            // (C) the merge: attribute row + main's value
            List<Row> out = new ArrayList<>();
            for (Row r : live) {
                String value = values.get(bare(r.host) + "|" + r.name);
                if (value == null && r.value != null && !r.value.isEmpty()) {
                    // a plaintext row (the pre-encryption era stores the value
                    // in clear) — never decrypted, simply read
                    value = r.value;
                    k.plain++;
                }
                if (value == null) {
                    // main's own manager did not answer this (host, name):
                    // no value, no write — never a guess
                    k.miss++;
                    continue;
                }
                out.add(r);
                liveValues.add(value);
            }
            live = out;
            // the writes: the callback form answers each verdict off-thread;
            // one latch resolves them all (bounded — never a hang)
            final java.util.concurrent.CountDownLatch done =
                    new java.util.concurrent.CountDownLatch(live.size());
            final int[] okCount = {0};
            for (int i = 0; i < live.size(); i++) {
                final Row r = live.get(i);
                final String value = liveValues.get(i);
                final String url = urlOf(r);
                final String line = setCookieLine(r, value);
                try {
                    dst.setCookie(url, line, ok -> {
                        if (ok != null && ok) okCount[0]++;
                        done.countDown();
                    });
                } catch (Throwable ignored) {
                    done.countDown();
                }
            }
            try { done.await(15, java.util.concurrent.TimeUnit.SECONDS); }
            catch (Throwable ignored) {}
            k.set = okCount[0];
            k.fail += live.size() - okCount[0];
            try { dst.flush(); } catch (Throwable ignored) {}
        } catch (Throwable t) {
            k.why = "threw";
        }
        k.ms = android.os.SystemClock.uptimeMillis() - t0;
        return k;
    }
```

### 3.7 P1 wiring — the open-time clone: the merge-copy first, the lossy copy when the merge is not carried (BrowserActivity.java)
```java
                // v1.4.37-beta96 (P1) — THE MERGE-COPY is the PRIMARY carryover:
                // main's own CookieManager answers each VALUE (Chromium's
                // own decrypt, HttpOnly included) and main's Cookies DB
                // answers each row's ATTRIBUTES; together every cookie is
                // re-set into THIS container's profile manager with its real
                // Path / Domain / Secure / HttpOnly / SameSite / Expires.
                // (beta95's AES decrypt failed for every row on the device.)
                // The lossy getCookie copy is the LAST RESORT: when the DB is
                // absent/unreadable or the merge landed nothing (set=0).
                final String[] via = {"lossy"};
                final boolean[] midFlow = {false};
                if (navDone) {
                    copied = -1;   // the skip marker: nothing was written
                } else {
                    final int nC = n;
                    com.bolt.browser.core.CookieDb.Copy d =
                            com.bolt.browser.core.CookieDb.copyInto(dst, BrowserActivity.this,
                                    () -> {
                                        synchronized (containerNavDone) {
                                            return containerNavDone.contains(nC);
                                        }
                                    });
                    com.bolt.browser.util.Diag.log(this, "container merge"
                            + " rows=" + d.rows + " set=" + d.set + " miss=" + d.miss
                            + " chips=" + d.chips + " fail=" + d.fail
                            + " skip=" + d.skip + " plain=" + d.plain
                            + " unread=" + d.unread + " dup=" + d.dup
                            + " dbver=" + d.dbver + " why=" + d.why
                            + " ms=" + d.ms);
                    if (d.aborted) {
                        // THE MID-FLOW BAN stopped the copy: the jar now
                        // belongs to the page flow — NOTHING else is
                        // written, not even the fallback (read as nav-committed)
                        copied = -1;
                        midFlow[0] = true;
                    } else if (d.carried()) {
                        copied = d.set;
                        verdict = "merge";
                        via[0] = "merge";
                    } else {
                        // the fallback: the DB absent/unreadable, or the
                        // merge landed nothing (set=0 — the merge line
                        // names miss/unread; v1.4.37-beta96)
                        try {
                            copied = copyCookiesToJar(dst, hosts);
                            verdict = "fallback-lossy";
                        } catch (Throwable t) {
                            verdict = "threw";
                            cloneErr = t.getClass().getSimpleName();
                        }
                    }
                }
                final int n2 = copied;
                final boolean held = navDone || midFlow[0];
```

### 3.8 STANDING — the readback diag (BrowserActivity.java; via=<merge|lossy|retry> rides the seed's lane)
```java
    /** v1.4.37-beta94 (P3) — THE READBACK DIAG (privacy-safe: three FIXED
     *  hosts, cookie-NAME counts only — never a value, never a visited
     *  host). After the container's seed resolves (the faithful DB clone or
     *  the complete fallback) the container's OWN profile CookieManager
     *  answers what it holds: "container jar readback google=N accounts=N
     *  chess=N via=<merge|lossy|retry>". The profile manager resolves on
     *  the UI thread (ProfileStore is a UI-thread API); the three
     *  SYNCHRONOUS reads (CookieManager has no async getCookie) run on a
     *  background thread — never a UI-thread block on the store load. */
    protected void containerJarReadback(final int n, final String via) {
        ui.post(() -> {
            final String[] err = new String[1];
            final android.webkit.CookieManager cm =
                    resolveContainerCookieManager("bolt-container-" + n, false, err);
            if (cm == null) {
                try {
                    com.bolt.browser.util.Diag.log(this, "container jar readback"
                            + " unavailable=" + (err[0] == null ? "-" : err[0])
                            + " via=" + via);
                } catch (Throwable ignored) {}
                return;
            }
            final android.content.Context logTo = this;
            new Thread(() -> readbackJob(cm, logTo, via),
                    "container-readback").start();
        });
    }

    /** the three reads + the one line (package-visible: the V4 law — the
     *  REAL loop runs under Robolectric against a recorder manager; the
     *  returned string IS the line that rides the DevLog). */
    static String readbackCounts(final android.webkit.CookieManager cm, final String via) {
        try {
            int g = countNames(cm.getCookie("https://www.google.com/"));
            int a = countNames(cm.getCookie("https://accounts.google.com/"));
            int ch = countNames(cm.getCookie("https://www.chess.com/"));
            return "container jar readback"
                    + " google=" + Math.max(0, g) + " accounts=" + Math.max(0, a)
                    + " chess=" + Math.max(0, ch) + " via=" + via;
        } catch (Throwable ignored) {}
        return null;
    }

    /** the background-thread half of containerJarReadback. */
    static void readbackJob(final android.webkit.CookieManager cm,
            final android.content.Context logTo, final String via) {
        String line = readbackCounts(cm, via);
        if (line != null) com.bolt.browser.util.Diag.logSync(logTo, line);
    }

    /** cookie NAMES per line ("a=1; b=2" -> 2); never a value rides on. */
```

### 3.9 STANDING — createContainerWeb (Tab.java): the profile registers BEFORE the WebView; no clone call
```java
    public static WebView createContainerWeb(Context c, int n, boolean night) {
        try {
            String name = "bolt-container-" + n;
            // v1.4.37-beta95 (P2): THE FILE-LEVEL DB CLONE IS RETIRED. It
            // needed the profile's "Profile <n>" dir, which this device's
            // registry never resolved ("jar probe=unregistered") — so the
            // clone never fired and the lossy getCookie copy ran instead.
            // The carryover is now THE DECRYPT-COPY (core/CookieDb: main's
            // own Cookies DB read + decrypted + re-set with real attributes
            // into the container's profile CookieManager — no directory at
            // all). The profile is still registered BEFORE the WebView
            // constructs, so the view is born into it.
            try {
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                if (ps != null) ps.getOrCreateProfile(name);
            } catch (Throwable ignored) {}
```

### 3.10 The probes — metaVersion on the key column; the real jar merge; the transcribed Sim
```java
    @Test
    public void theMetaVersion_readsChromiumsOwnKeyColumn() throws Exception {
        makeJar(24);
        List<CookieDb.Row> rows = new ArrayList<>();
        CookieDb.Copy k = CookieDb.read(ctx, rows);
        assertEquals("ok", k.why);
        assertEquals("sql::MetaTable's key column ('key') — beta95 asked for 'name' and read 0",
                24, k.dbver);
        assertEquals(8, k.rows);
    }

```
```java
    @Test
    public void aRealJar_mergesMainValuesWithDbAttributes() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        Rec main = main();
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main);
        assertEquals("ok", d.why);
        assertEquals("every row of main's jar", 8, d.rows);
        assertEquals(24, d.dbver);
        assertEquals("five live cookies landed (3 + the deep path + the plaintext row)", 5, d.set);
        assertEquals("one row main's manager did not answer", 1, d.miss);
        assertEquals(1, d.chips);
        assertEquals("the expired row", 1, d.skip);
        assertEquals("the plaintext row used its clear value", 1, d.plain);
        assertEquals(0, d.fail);
        assertTrue(d.carried());
        List<String> names = new ArrayList<>();
        for (String l : dst.lines) names.add(lineName(l));
        assertEquals(names.toString(), "__Secure-1PSID", names.get(0));
        assertTrue("the domain + HttpOnly + SameSite=None cookie (value from main): " + dst.lines.get(0),
                dst.lines.get(0).startsWith("https://google.com/ :: __Secure-1PSID=g1; Path=/; Domain=.google.com; Secure; HttpOnly; SameSite=None; Expires="));
        assertTrue(dst.lines.get(1).contains(" :: SID=g2; Path=/; Domain=.google.com; Secure; HttpOnly; Expires="));
        assertTrue("a plain host-only session cookie lands on http with main's value: " + dst.lines.get(2),
                dst.lines.get(2).equals("http://www.chess.com/ :: session=c1; Path=/"));
        assertTrue("the deep-path cookie was READ through its own path and lands with it "
                + "(the Domain attribute is the stored host_key): " + dst.lines.get(3),
                dst.lines.get(3).startsWith("https://example.org/ :: pref=p; Path=/account; Domain=.example.org;"
                        + " Secure; SameSite=Lax"));
        assertEquals("the plaintext row", "http://plain.example/ :: clear=in-the-clear; Path=/; Domain=.plain.example",
                dst.lines.get(4));
        assertFalse("a cookie main does not answer is never written", names.contains("gone"));
        assertFalse("a CHIPS row is never written", names.contains("chips"));
        assertFalse("an expired row is never written", names.contains("dead"));
        assertTrue("one read per distinct LIVE (host, path) — the expired and CHIPS rows cost none: "
                + main.reads, main.reads.size() == 5 && main.reads.contains("https://example.org/account")
                && main.reads.contains("https://missing.example/")
                && !main.reads.contains("https://old.example/"));
        for (String l : dst.lines) {
            assertFalse("never a value the manager did not answer: " + l, l.contains("=x;") || l.contains("=y;"));
        }
    }

```
```java
        System.out.println("B. THE LINE from the attribute columns (the brief's probe row)");
        String l1 = line(r1.host, r1.name, values.get("google.com|__Secure-1PSID"), "/", 1, 1, 0, 1, r1.expiresUtc);
        boolean attrs = l1.contains("; HttpOnly") && l1.contains("; Domain=.google.com")
                && l1.contains("; SameSite=None") && l1.contains("; Secure");
        need(attrs, "is_httponly=1 + host_key=.google.com + samesite=0 -> HttpOnly + Domain=.google.com + SameSite=None + Secure: " + l1);
        need(l1.startsWith("__Secure-1PSID=g1;"), "the VALUE in the line is main's answer (g1), not an AES output");
        String l2 = line(r2.host, r2.name, "c1", "/", 0, 0, -1, 0, 0);
        need(l2.equals("session=c1; Path=/"), "a plain host-only session cookie: no Domain, no Expires, no SameSite");
        need(line("www.chess.com", "s", "v", "/", 0, 0, 0, 0, 0).equals("s=v; Path=/"),
                "SameSite=None never rides without Secure");
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b96/)

- THE PRISTINE RED: scripts/instant_load_probe_beta96.py on a pristine
  8e8e56a0 worktree → exit 1 (red_probe_beta96_pristine_8e8e56a0.txt);
  the Robolectric RED there: the beta96 CookieDbTest does not compile
  against the beta95 tree (the fixture's meta schema, readValues, the
  merge probes are new) — red_robo_pristine.txt.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..195]
  ALL GREEN — ladder_final.txt), the Robolectric suite 125/0/0/3
  (robo_tally.txt — the beta95 127 − 2: CookieDbTest 10 → 8 after the
  decrypt probes retired).
- THE BUILD: APK 2,892,563 B (HEADROOM
  107,437 B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head 2431996e; CI run 52501745246; SOURCE release 502233665
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta96) then RELEASES 502233732 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta96),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta96.apk sha256
  2f6151a3bffc8196a2762cdb317bcf4dfeeba06800af2197372a7f9ab4d220a4 (md5 c00a7a04c7d00f146183c7ad6f413db2); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1517 (the 189th rung): A the version; B P1 (B1-B15 — the key
  column, the attribute columns, the temp copy, readValues' https reads
  + putIfAbsent dup count, the 4-arg copyInto on main's manager, the
  live-rows-first filter, miss/plain, the line's attributes, the callback
  + latch, carried/abort, the AES symbols RETIRED, no logging in the
  class); C the wiring (the merge line, verdict=merge, the abort path,
  the seed line byte-exact, the readback lane); D the fence + the beta95
  retirements; E the probes (SimMerge compiled + run; the probe green);
  F the invariants.
- instant_load_probe_beta96: RED on the pristine beta95 tree, GREEN here.
- repin_gates_1517: 242/1.4.37-beta95 → 243/1.4.37-beta96 (idempotent: 0
  on the second run — a dated comment reads the same with one "#" or a
  second left by an earlier sweep); dated re-points: test_v1516's
  decrypt-law section B RETIRED to absence pins, its C/E/F pins and
  test_v1515's D3/E1/F2 + test_v1514's F1 moved onto the merge probes;
  the probe family onto the beta96 probe.
- MAINTAINER.md: the beta93 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta96 record rides live.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE OWNER'S EXISTING CONTAINER IS NOT REPAIRED BY BETA96. Same as
  beta95 (§6.1 there): the seed-once jar-on-disk skip is kept on purpose,
  and the owner's existing container has a jar on disk — its next
  Copy-of-main open reads "container seed skip=jar-on-disk". The merge
  reaches a NEW Copy-of-main container. The acceptance test must run on a
  NEW container, not the existing one.
- (6.2) THE READS ARE PER (host, path), NOT PER HOST. The brief says
  "per-host value map". Chromium's getCookie(url) answers the cookies that
  match that URL's path; a deep-path cookie (.example.org /account) is
  absent from the answer for https://example.org/. readValues issues one
  read per distinct live (host, path) and keys by host|name — a test
  (the deep-path row) carries it. Cost: one IPC per distinct (host, path)
  of the LIVE rows only (dead rows never cost a read — the filter runs
  first; an earlier cut read for all 2,315 rows, caught in review).
- (6.3) A NAME SEEN TWICE KEEPS THE FIRST AND COUNTS dup=N. A host-only
  and a domain cookie can share a name on one host; getCookie's answer
  does not say which row it belongs to. putIfAbsent keeps the first;
  dup=N names it on the device. Never a guess written twice.
- (6.4) THE FALLBACK IS WIDER THAN THE BRIEF. The brief: "FALLBACK: lossy
  copy only if the DB is unreadable". The code runs the lossy copy
  whenever the merge is NOT carried — the DB absent/unreadable OR set=0
  (test_v1517 C3). Reason: a merge that reads the DB and lands nothing
  (every write refused, or main's manager answering nothing) must not
  leave the container empty when the lossy copy could still carry
  something; the lossy copy never overwrites an HttpOnly cookie (Chromium
  refuses), so it cannot mangle what the merge landed — and it runs only
  when the merge landed NOTHING. An ABORTED copy writes nothing at all
  (C4, the mid-flow ban). The merge line's `set=0 miss=N unread=N why=ok`
  is still the corpse to read if the fallback fires.
- (6.5) PLAINTEXT ROWS. A row whose value column is non-empty (the
  pre-encryption era) is written with that value (plain=N) when main's
  manager does not answer it. The brief is silent on them; deleting a
  readable value would be a loss, so they ride — counted.
- (6.6) WHY THE PEANUTS RECIPE FAILED IS NOT INVESTIGATED. The brief says
  "DO NOT decrypt anymore"; zai deleted the path without spending the
  round on the key's provenance (a hardware-bound or a build-specific key
  is the open hypothesis). The question is recorded, not answered.
- (6.7) THE FIXTURE LESSON (this round's own catch). The beta95 test
  fixture created `meta` with a `name` column BECAUSE the code read one —
  a test that mirrors the bug hides the bug. The beta96 fixture carries
  Chromium's literal schema (pinned by test_v1517 E) and a test feeds the
  wrong column to prove it reads 0.
- (6.8) THE BRIEF's PROBE ROW. "is_httponly=1 + host_key=.google.com +
  samesite=0 → … SameSite=None; Secure": SameSite=None rides ONLY with
  Secure (Chromium's own law); the test row is secure=1, so the line is
  as the brief wrote it; an insecure samesite=0 row gets no SameSite
  attribute (SimMerge pins both).

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container merge rows=<N> set=<M> miss=<K> … dbver=<24|…> why=ok`,
  `verdict=merge`, and the readback line with google/accounts/chess
  counts > 0 via=merge; Google AND chess.com signed in with no
  re-sign-in, still signed in after a restart; a Fresh container clean.
  The corpse to send back if not: the merge line (set/miss/unread/dup/
  why) — it names which side answered nothing.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: the live file carries beta94 + beta95 + beta96 under
  the 60,000 B law (49,987 B at the record); the next round's first
  records edit moves beta94.
