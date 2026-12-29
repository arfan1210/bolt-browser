# HANDBACK — v1.4.37-beta97 (Round 4 HOTFIX 6: THE SYNC MERGE-WRITE)

versionCode 244 / "1.4.37-beta97" on wip/v1437 (main UNMOVED). Base = the
beta96 head 2431996e. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands disagree
with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE SYNC MERGE-WRITE (core/CookieDb.copyInto): the writes ride the SYNC form dst.setCookie(url, line); the callback form + the CountDownLatch/okCount machinery are DELETED; the set-count is a READ-BACK through dst's own getCookie | DONE + probes; the device RED→GREEN is the owner's run | CookieDbTest 10/10 on a REAL SQLite jar (5 set READ-BACK-VERIFIED / 1 miss / 1 CHIPS / 1 expired / 1 plaintext; the sync-form pin: 5 sync writes, 0 callback calls; a refused write = fail; a silently-refused row = fail via the read-back; no DB = not carried; the mid-flow ban; the plain root wins) + SimMerge97 compiled + run by the rung (the beta96 corpse reproduced off-Looper: set=0 fail=4; the Looper-armed CONTROL lands 4; the sync form lands 4 off-Looper; the refused row counted) |
| P1 everything else stays (the values from main's getCookie; the DB attributes; setCookieLine; the CHIPS/expired/dup filters; the mid-flow Abort; the seed DONE resolution; the lossy fallback when the merge is not carried) | KEPT | test_v1518 B5-B11/C1-C7 (byte-exact pins from beta96); the seed line byte-exact (C5) |
| P2 the diag: the merge line's shape + the readback lane | KEPT, set now READ-BACK-VERIFIED | `container merge rows=N set=M miss=K … dbver=V` (C2); `container jar readback google=N accounts=N chess=N via=merge` (C6) |
| FINAL GATE test_v1518 | GREEN, wired after test_v1517 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta96 review → this round)

| Reported (the owner's beta96 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `container merge rows=2326 set=0 miss=0 unread=0 fail=1785 dbver=24 why=ok` — every read answered, every write failed; the lossy fallback ran again (via=lossy) | CONFIRMED + FIXED; the device RED→GREEN is the owner's run | The diagnosis held on every leg (§6.2): the bare clone thread has no Looper (live code); AwCookieManager's CookieCallback constructor guards `if (Looper.myLooper() == null) throw new IllegalStateException(...)` and setCookie rethrows "SetCookie must be called on a thread with a running Looper." (chromium source, quoted verbatim this round); the same log's miss=0/unread=0 (sync reads) + the fallback's 445 sync writes prove the thread itself is fine — the FORM was the only difference. SimMerge97 reproduces the corpse (A) and its Looper-armed control (B) names the Looper as the distinguishing variable. |
| Google AND chess.com not carried by the merge | FIXED by design + probes | the writes ride the sync form (CookieDbTest: 5 sync writes, 0 callback calls); the read-back counts what actually landed. |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact); an abort writes nothing. |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1518 C5/D2/D3. |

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
/** v1.4.37-beta97 (P1) — THE SYNC MERGE-WRITE. The beta96 merge read
 *  everything right (rows=2326 miss=0 unread=0 dbver=24) but wrote via
 *  the CALLBACK form dst.setCookie(url, line, callback) — and Chromium's
 *  AwCookieManager requires a running Looper for it (CookieCallback's
 *  constructor throws IllegalStateException: "SetCookie must be called
 *  on a thread with a running Looper."), so on the Looper-less clone
 *  thread EVERY write threw: set=0 fail=1785, the lossy fallback ran.
 *  The write leg is now the SYNC form dst.setCookie(url, line) — the
 *  same form the fallback's 445 writes and every getCookie read proved
 *  on the same thread — and the set-count is a READ-BACK through dst's
 *  own getCookie (the sync form answers no boolean; carriage is
 *  verified, never presumed).
 *  v1.4.37-beta96 (P1) — THE MERGE-COPY. History: the lossy getCookie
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

### 3.2 STANDING — locate main's DB (the PLAIN app_webview root wins over a suffixed sibling)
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

### 3.3 STANDING — the temp copy (+ -wal + -shm), the row read, and metaVersion on Chromium's own key column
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

### 3.4 STANDING — the Set-Cookie line from the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires)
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

### 3.5 STANDING — the VALUES: readValues (one https getCookie per distinct live host+path, main's own manager)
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

### 3.6 P1 — THE SYNC MERGE-WRITE + THE READ-BACK (CookieDb.copyInto; the filter loop, the sync writes, the read-back count)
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
            // the writes — v1.4.37-beta97 (P1): the SYNC form
            // dst.setCookie(url, line). The beta96 callback form threw
            // IllegalStateException on EVERY write (set=0 fail=1785 on the
            // owner's log while the same thread's SYNC reads answered
            // every row): Chromium's AwCookieManager wraps the callback in
            // a CookieCallback whose constructor demands a running Looper
            // ("SetCookie must be called on a thread with a running
            // Looper." — android_webview/AwCookieManager.java), and the
            // merge runs on the clone thread, which has none. The sync
            // form is setCookieSync under the hood — no Looper, no
            // callback, no latch. The verdict comes from the READ-BACK
            // below, not from an answer the sync form never gives.
            boolean[] wrote = new boolean[live.size()];
            for (int i = 0; i < live.size(); i++) {
                final Row r = live.get(i);
                try {
                    dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));
                    wrote[i] = true;
                } catch (Throwable ignored) {
                    k.fail++;
                }
            }
            try { dst.flush(); } catch (Throwable ignored) {}
            // THE READ-BACK: the sync form answers no boolean, so carriage
            // is VERIFIED through dst's own getCookie — one read per
            // distinct live (host, path), the same target shape
            // readValues reads (a deep-path cookie answers through its own
            // path; HttpOnly cookies answer getCookie — proven by the
            // value reads on the owner's device). k.set counts only rows
            // the jar answers back; a row written but not answered counts
            // fail (the jar refused the line — set+fail stays = live).
            java.util.HashSet<String> landed = new java.util.HashSet<>();
            java.util.LinkedHashSet<String> targets = new java.util.LinkedHashSet<>();
            for (Row r : live) {
                targets.add(bare(r.host) + "|"
                        + (r.path == null || r.path.isEmpty() ? "/" : r.path));
            }
            for (String t : targets) {
                int bar = t.indexOf('|');
                String url = "https://" + t.substring(0, bar)
                        + (t.charAt(bar + 1) == '/' ? t.substring(bar + 1) : "/" + t.substring(bar + 1));
                String line = null;
                try { line = dst.getCookie(url); } catch (Throwable ignored) {}
                if (line == null) continue;
                for (String one : line.split(";")) {
                    int eq = one.indexOf('=');
                    if (eq <= 0) continue;
                    String name = one.substring(0, eq).trim();
                    if (!name.isEmpty()) landed.add(t.substring(0, bar) + "|" + name);
                }
            }
            int landedCount = 0;
            for (int i = 0; i < live.size(); i++) {
                Row r = live.get(i);
                if (landed.contains(bare(r.host) + "|" + r.name)) landedCount++;
                else if (wrote[i]) k.fail++;
            }
            k.set = landedCount;
        } catch (Throwable t) {
            k.why = "threw";
        }
        k.ms = android.os.SystemClock.uptimeMillis() - t0;
        return k;
    }
```

### 3.7 STANDING — the open-time wiring: the merge-copy first, the lossy copy when the merge is not carried (BrowserActivity.java)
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

### 3.10 The probes — metaVersion on the key column; the real-jar merge; the beta97 form + refusal probes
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
        assertEquals("five live cookies landed (3 + the deep path + the plaintext row) — "
                + "counted by the READ-BACK through dst's own jar", 5, d.set);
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
    @Test
    public void theWritesGoThroughTheSyncForm_theCallbackFormIsGone() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main());
        assertTrue(d.carried());
        assertEquals("every write rode the SYNC setCookie(url, line) — "
                + "the Looper-less clone thread's only legal form", 5, dst.syncForms);
        assertEquals("the callback form (AwCookieManager.CookieCallback — it demands a "
                + "running Looper and threw set=0 fail=1785 on the owner's beta96 log) "
                + "is NEVER called by the merge", 0, dst.callbackForms);
    }

    @Test
    public void aJarRefusedRow_isNotLanded_theReadbackCountsItFail() throws Exception {
        makeJar(24);
        Rec dst = new Rec();
        dst.droppedNames.add("SID");   // the jar accepts the line but silently drops it
        CookieDb.Copy d = CookieDb.copyInto(dst, ctx, null, main());
        assertEquals("5 written, none threw", 5, dst.lines.size());
        assertEquals("the read-back names only the 4 that answered back", 4, d.set);
        assertEquals("the silently-refused SID row counts fail (set+fail = live)", 1, d.fail);
        assertTrue(d.carried());
    }

```

### 3.11 The transcribed Sim — Chromium's CookieCallback law + the A/B/C/D legs (SimMerge97.java)
```java
    // ---- Chromium's law, transcribed (AwCookieManager) ---------------
    interface BoolCallback { void onResult(boolean ok); }

    static final class CookieCallback {
        final BoolCallback cb;
        final Object handler;   // the calling thread's handler — needs its Looper
        CookieCallback(BoolCallback cb) {
            if (cb != null) {
                if (HAS_LOOPER.get() != Boolean.TRUE) {
                    // android_webview/AwCookieManager.java, CookieCallback's
                    // constructor: new Handler() here throws on a Looper-less
                    // thread; setCookie rethrows with its own message
                    throw new IllegalStateException(
                            "new CookieCallback should be called on "
                                    + "a thread with a running Looper.");
                }
                this.cb = cb;
                this.handler = new Object();
            } else { this.cb = null; this.handler = null; }
        }
    }

    /** a mini container jar: honors Domain / Path (the RFC 6265 host +
     *  path-match laws) so a READ-BACK answers what really landed. */
    static class Jar {
        static final class Stored { boolean domain; String host, path, name, value; }
        final List<Stored> store = new ArrayList<>();
        int syncForms, callbackForms;

        void setCookieSync(String url, String line) {   // the SYNC form (setCookieSync)
            syncForms++;
            String u = url.substring(url.indexOf("://") + 3);
            String host = u.contains("/") ? u.substring(0, u.indexOf('/')) : u;
            Stored s = new Stored();
            s.host = host; s.path = "/"; s.domain = false; s.name = "?"; s.value = "";
            for (String one : line.split(";")) {
                String p = one.trim();
                int eq = p.indexOf('=');
                String k = eq > 0 ? p.substring(0, eq) : p;
                String v = eq > 0 ? p.substring(eq + 1) : "";
                if (s.name.equals("?")) { s.name = k; s.value = v; continue; }
                if (k.equalsIgnoreCase("Domain")) { s.domain = true; s.host = v; }
                else if (k.equalsIgnoreCase("Path")) s.path = v;
            }
            store.add(s);
        }

        void setCookieCallback(String url, String line, BoolCallback cb) {  // the LOOPER-DEMANDING form
            callbackForms++;
            // AwCookieManager.setCookie: the CookieCallback constructor
            // throws IllegalStateException off-Looper and setCookie rethrows
            // it ("SetCookie must be called on a thread with a running
            // Looper.") — the MERGE's own catch then counts the write fail
            CookieCallback cc = new CookieCallback(cb);
            setCookieSync(url, line);   // unreachable off-Looper (the guard threw)
            if (cb != null && cc.handler != null) cb.onResult(true);
        }

        String getCookie(String url) {
            String u = url.substring(url.indexOf("://") + 3);
            String host = u.contains("/") ? u.substring(0, u.indexOf('/')) : u;
            String path = u.contains("/") ? u.substring(u.indexOf('/')) : "/";
            StringBuilder sb = new StringBuilder();
            for (Stored s : store) {
                String sh = s.host.startsWith(".") ? s.host.substring(1) : s.host;
                boolean hostOk = s.domain
                        ? (host.equals(sh) || host.endsWith("." + sh))
                        : host.equals(s.host);
                boolean pathOk = s.path.equals("/") || path.equals(s.path)
                        || (path.startsWith(s.path) && (s.path.endsWith("/")
                            || path.charAt(s.path.length()) == '/'));
                if (hostOk && pathOk) {
                    if (sb.length() > 0) sb.append("; ");
                    sb.append(s.name).append('=').append(s.value);
                }
            }
            return sb.length() == 0 ? null : sb.toString();
        }
    }

```
```java
                System.out.println("A. THE BETA96 CORPSE — the callback form on a Looper-less thread");
                Jar old = new Jar();
                int[] r = mergeWritesAndReadback(old, live, true);
                need(r[0] == 0 && r[1] == 4,
                        "every write threw IllegalStateException, caught per-write by the merge: "
                                + "set=0 fail=4 (the owner's field signature: set=0 fail=1785)");
                need(old.store.isEmpty() && old.callbackForms == 4,
                        "the CookieCallback constructor guard fired on every call "
                                + "(\"a thread with a running Looper\") — never a landed cookie");

                System.out.println("B. THE CONTROL — the SAME callback form on a Looper-ARMED thread lands all 4");
                HAS_LOOPER.set(Boolean.TRUE);   // the only variable that changes
                Jar armed = new Jar();
                int[] rArm = mergeWritesAndReadback(armed, live, true);
                need(rArm[0] == 4 && rArm[1] == 0,
                        "the Looper is the distinguishing variable, not the thread or the jar: "
                                + "set=4 fail=0 once armed");
                HAS_LOOPER.set(Boolean.FALSE);  // back to the bare-clone state

                System.out.println("C. THE FIX — the SYNC form lands cookies on the same Looper-less thread");
                Jar dst = new Jar();
                int[] r2 = mergeWritesAndReadback(dst, live, false);
                need(r2[0] == 4 && r2[1] == 0,
                        "the sync writes land OFF-LOOPER and the read-back counts them: set=4 fail=0");
                need(dst.syncForms == 4 && dst.callbackForms == 0,
                        "every write rode the SYNC form; the callback form is gone");
                String google = dst.getCookie("https://google.com/");
                need(google != null && google.contains("__Secure-1PSID=g1") && google.contains("SID=g2"),
                        "the google family answers back through dst's own getCookie: " + google);
                String deep = dst.getCookie("https://example.org/account");
                need(deep != null && deep.contains("pref=p"),
                        "a deep-path cookie answers through its OWN path: " + deep);

                System.out.println("D. THE READ-BACK names a refused row (never a silent loss)");
                Jar picky = new Jar() {
                    @Override void setCookieSync(String url, String line) {
                        if (line.startsWith("SID=")) { syncForms++; return; }  // accepted, silently dropped
                        super.setCookieSync(url, line);
                    }
                };
                int[] r3 = mergeWritesAndReadback(picky, live, false);
                need(r3[0] == 3 && r3[1] == 1,
                        "a written-but-refused row counts fail, set+fail = live: set=3 fail=1");
            } catch (Throwable e) {
                ran[0] = e;
            }
        }, "bolt-cookie-clone-sim");
        t.start();
        t.join(30000);
        need(ran[0] == null, "the merge legs ran clean on the bare thread (no uncaught corpse)");
        
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b97/)

- THE DIAGNOSIS'S OWN SOURCE: Chromium's AwCookieManager.java fetched
  verbatim this round — `setCookie(String url, String value)` is
  "Synchronous version of setCookie" (setCookieSync; no CookieCallback);
  `setCookie(url, value, callback)` wraps a CookieCallback whose
  constructor throws `IllegalStateException("new CookieCallback should
  be called on a thread with a running Looper.")` when
  `Looper.myLooper() == null`, rethrown by setCookie as "SetCookie must
  be called on a thread with a running Looper."
- THE PRISTINE RED: scripts/instant_load_probe_beta97.py on a pristine
  2431996e worktree → exit 1, 8 failures naming exactly the beta97 law
  (red_probe_beta97_pristine_2431996e.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..196]
  ALL GREEN — ladder_final.txt), the Robolectric suite 127/0/0/3
  (robo_tally.txt — beta96's 125 + 2: CookieDbTest re-cut 8 -> 10, the
  sync-form probe + the refused-row read-back probe).
- THE BUILD: APK 2,892,559 B (HEADROOM 107,441 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head 607adeb2; CI run 52517035577; SOURCE release 502331294
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta97) then RELEASES 502331531 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta97),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta97.apk sha256
  6a934cd6c8d173dbb78dc0a3094559d5c2deee9fabd73880c94ee5d4b9ec3650 (md5 2588a8374da62045a559f22a030fa79a); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1518 (the 190th rung): A the version; B P1 (B1-B15 — the class
  law, the beta96 merge laws that stay, the SYNC write form (B12a), the
  callback/latch RETIREMENT (B12b), the read-back verification + the
  refused-row accounting (B12c/d), carried/abort, the AES symbols
  RETIRED, no logging in the class); C the wiring (the merge line's
  shape, verdict=merge, the abort path, the seed line byte-exact, the
  readback lane); D the fence + the beta95 retirements; E the probes
  (the beta96 names + the beta97 form/refusal probes, the fixture's
  chromium schema, SimMerge97 compiled + run, the beta97 probe green);
  F the invariants.
- instant_load_probe_beta97: RED 8 on the pristine beta96 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1518.
- repin_gates_1518: 243/1.4.37-beta96 → 244/1.4.37-beta97 (165 files;
  idempotent 0 on the second run); dated re-points: test_v1517's B12
  (the callback form + latch) onto the SYNC law + absence pins; the
  probe family onto the beta97 probe; the Robolectric baseline label
  125/0/0/3 → 127/0/0/3 on both CI copies (byte-identical,
  test_v1505 pins that).
- MAINTAINER.md: the beta94 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order; the live file stood at 52,313 B); the beta97
  record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS DIFFER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (1) CHOSEN — the SYNC write form + a full read-back verification:
  every live row written with dst.setCookie(url, line); after the
  writes + flush, one getCookie per distinct live (host, path) through
  dst itself; k.set counts only rows the jar answers back; fail counts
  a write that threw AND a written-but-refused row. PROS: the minimal
  diff (the write block only); the device-proven form (the fallback's
  445 sync writes on the very thread); no Looper anywhere; no latch
  (the sync form blocks until the write lands — one less hang
  surface); set is VERIFIED, not presumed — the diag line and the
  fallback decision (carried() = set>0) become read-true. CONS: one
  extra read pass per distinct (host, path) (the same cost class the
  value reads already pay — miss=0/unread=0 proved them fast); the
  sync form answers no per-write boolean (the read-back replaces it).
  (2) A HandlerThread for the callback form — REJECTED: a THIRD thread
  in the clone flow (read on one, write on another, the latch bridging
  them), one Handler per write (CookieCallback constructs one per
  call), the latch await still needed — more machinery than the corpse
  it replaces, for no gain the sync form does not already give.
  (3) Posting the writes to the UI thread (ui.post) — REJECTED: 1785
  blocking setCookieSync IPCs on the main thread is jank/ANR risk, and
  the mid-flow ordering races the page loads.
- (6.2) THE DIAGNOSIS CONFIRMED, NOT TAKEN ON FAITH. The brief asked
  for confirmation before the fix; all three legs held: (a) the live
  caller thread is a bare `new Thread("bolt-cookie-clone")` — no
  Looper.prepare() anywhere in the flow; (b) the chromium source
  (fetched this round, quoted in §4) shows the CookieCallback
  constructor guard + setCookie's rethrow — the exact
  IllegalStateException the brief predicted; (c) the owner's own log is
  the controlled experiment: on the SAME thread, sync reads answered
  every row (miss=0 unread=0) and the fallback's 445 sync writes
  landed, while all 1785 callback writes failed — the FORM is the only
  variable. No contradiction found; the fix proceeded.
- (6.3) THE BRIEF'S SUGGESTED PROBE, HONESTLY SCOPED. The brief
  suggested "a Robolectric probe that calls the callback form
  off-Looper and observes the throw". Under Robolectric the CookieManager
  is a SHADOW (an in-memory map) — the Looper guard lives in the
  WebView PROVIDER (chromium's AwCookieManager), which Robolectric
  does not load, so the throw cannot be observed there. The honest
  instruments: the verbatim chromium source (§4), the owner's field
  log (the controlled experiment), and SimMerge97's TRANSCRIBED guard
  (the law modeled in plain Java, run by the rung). The Robolectric
  suite pins what it CAN see: the form used (5 sync, 0 callback) and
  the read-back counting.
- (6.4) THE fail= SEMANTICS (a reading of the brief). The brief:
  "set k.set to the number actually landed; keep k.fail for write
  exceptions". A row the jar ACCEPTS but silently REFUSES (e.g. a
  __Host- name with a path the spec forbids) throws nothing and would
  be invisible — neither set nor fail — a silent loss. zai counted it
  fail (set + fail = live, beta96's own arithmetic; the read-back
  exists precisely to catch this row class; CookieDbTest's
  aJarRefusedRow pins it). The brief's goal (never a silent loss) is
  served; the letter differs.
- (6.5) THE OWNER'S EXISTING CONTAINER IS NOT REPAIRED BY BETA97 (the
  beta96 §6.1 law rides): the seed-once jar-on-disk skip stays — the
  acceptance test is a NEW Copy-of-main container.
- (6.6) THE SWEEP CORPSE (the loop review's catch): the first run of
  repin_gates_1518 wrote test_v1517's re-pointed B12 as a multi-line
  string literal (a Python SyntaxError) and a comma that made `and`
  an argument. The loop review caught both via py_compile over EVERY
  repinned file — now part of the sweep convention (the record rides
  MAINTAINER's beta97 entry).
- (6.7) THE DEAD IMPORT: beta97 removes CookieDb's unused
  `java.nio.charset.StandardCharsets` import (a decrypt-era leftover,
  unused since beta96 deleted the crypto). No behaviour change.
- (6.8) THE MID-LOOP ABORT RACE — pre-existing, NAMED not fixed. The
  Abort check runs every 32 rows INSIDE the filter loop; a nav-commit
  detected mid-loop still breaks to the write leg with the rows already
  filtered (the immediate-abort case writes nothing — the pinned test
  covers only that). A first navigation that commits during the filter's
  ms-scale window can therefore see a partial seed written after commit
  — the exact clobber the ban exists to stop, but bounded to <32 rows of
  drift between checks. beta95/beta96 shipped this shape; the brief's
  keep-everything-else law forbids re-shaping it on this hotfix — the
  brain weighs it next round (the clean fix: a single held-check after
  the filter loop, before the writes).

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container merge rows=<N> set=<M> miss=<K> … dbver=<24|…> why=ok`
  with M > 0 (READ-BACK-VERIFIED), `verdict=merge`, and the readback
  line with google/accounts/chess counts > 0 via=merge; Google AND
  chess.com signed in with no re-sign-in, still signed in after a
  restart; a Fresh container clean. The corpse to send back if not:
  the merge line — set=0 with fail=live names a write-side refusal,
  miss>0 names main's manager answering nothing.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the
  offline backup file should be re-issued to whichever value the owner
  means).
- MAINTAINER size: the live file carries beta95 + beta96 + beta97
  records under the 60,000 B law (52,110 B at this build); the
  next round's first records edit moves beta95.
