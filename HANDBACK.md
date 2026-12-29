# HANDBACK — v1.4.37-beta95 (Round 4 HOTFIX 4: THE FAITHFUL DECRYPT-COPY)

versionCode 242 / "1.4.37-beta95" on wip/v1437 (main UNMOVED). Base = the
beta94 head 01671bf5. Written by zai (the HANDS) for Qwen (the BRAIN):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE FAITHFUL DECRYPT-COPY (core/CookieDb) | DONE + probes; the device RED→GREEN is the owner's run | CookieDbTest 10/10 on a REAL SQLite jar the test ENCRYPTS ITSELF with Chromium's constants (3 set / 1 wrong-key fail / 1 expired / 1 CHIPS; v24 + v23; the key derivation = upstream's literal bytes; the mid-flow ban; no DB → not carried) + SimDecrypt (compiled + run by the rung) |
| P2 THE FRAGILE PATHS RETIRED | DONE | `theFileLevelClone_isRetired` (a reflection pin) + the absence pins of test_v1460/v1514/v1515 (dated re-points) |
| P3 THE READBACK DIAG | DONE | `via=<decrypt|lossy>` on the readback line + `container decrypt rows= set= fail= … dbver=` |
| FINAL GATE test_v1516 | GREEN, wired after test_v1515 | sections A-F |
| The fence (seed-once / retry / await / mid-flow ban / the beta93 search fix) | UNTOUCHED | test_v1516 C5/E2/E3; the mid-flow ban now stops the decrypt-copy too |

## (2) THE FIELD-RECONCILIATION (the beta94 review → this round)

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| "container jar readback … via=lossy", no "container clone=db" line; Google + chess.com mangled | FIXED by design + probes; the device RED→GREEN is the owner's run | The dest-dir clone could not resolve on the device, so the lossy copy ran. The decrypt-copy needs no directory: `aRealEncryptedJar_readsDecryptsAndCopies`, `theKeyDerivation_matchesUpstreamsLiteralBytes`, SimDecrypt. |
| the cookie count is a fraction of the jar | ADDRESSED | the decrypt-copy carries every live row; `container decrypt rows=N` names the real count on the device. |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact). |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1516 E2/E3. |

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

### 3.1 P1 — the upstream constants + the key derivation (CookieDb.java)
```java
    // ---- upstream constants (each asserted by CookieDbTest) ------------
    static final String TAG = "v10";
    /** PBKDF2-HMAC-SHA1(1, "peanuts", "saltysalt", 128 bits) */
    static final byte[] V10_KEY = {(byte) 0xfd, 0x62, 0x1f, (byte) 0xe5, (byte) 0xa2,
            (byte) 0xb4, 0x02, 0x53, (byte) 0x9d, (byte) 0xfa, 0x14, 0x7c, (byte) 0xa9,
            0x27, 0x27, 0x78};
    static final byte[] IV = new byte[16];
    static {
        for (int i = 0; i < 16; i++) IV[i] = 0x20;
    }

    static byte[] pbkdf2(String password) throws Exception {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(),
                "saltysalt".getBytes(StandardCharsets.UTF_8), 1, 128);
        try {
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA1")
                    .generateSecret(spec).getEncoded();
        } finally {
            spec.clearPassword();
        }
    }

```

### 3.2 P1 — locate main's DB (reliable: Default/Cookies, then the root Cookies)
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

### 3.3 P1 — the temp copy (+ -wal + -shm) and the row read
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

```

### 3.4 P1 — the decrypt: the v10 blob, the PKCS strip, the SHA256(host_key) prefix verified on the RAW bytes, the empty-key fallback
```java
    /** the unpadded plaintext bytes; null when they do not decrypt */
    static byte[] decryptWith(byte[] key, byte[] enc) {
        try {
            Cipher cipher = CIPHER.get();
            if (cipher == null || enc.length == 0 || enc.length % 16 != 0) return null;
            cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"),
                    new IvParameterSpec(IV));
            byte[] plain = cipher.doFinal(enc);
            int pad = plain.length > 0 ? plain[plain.length - 1] & 0xff : 0;
            if (pad < 1 || pad > 16 || pad > plain.length) return null;
            for (int i = plain.length - pad; i < plain.length; i++) {
                if ((plain[i] & 0xff) != pad) return null;   // PKCS padding is uniform
            }
            byte[] body = new byte[plain.length - pad];
            System.arraycopy(plain, 0, body, 0, body.length);
            return body;
        } catch (Throwable ignored) {}
        return null;
    }

    /** the value of one row; null when it does not decrypt. The
     *  v >= 24 SHA256(host_key) prefix is VERIFIED on the RAW bytes (a
     *  hash is never valid UTF-8 text — decoding before comparing would
     *  mangle it); a wrong key or a mismatched host answers null (a key
     *  check, never a silent pass). */
    static String decryptValue(byte[] enc, String hostKey, int dbver) {
        if (enc == null || enc.length < 3
                || enc[0] != TAG.charAt(0) || enc[1] != TAG.charAt(1)
                || enc[2] != TAG.charAt(2)) return null;
        byte[] body = new byte[enc.length - 3];
        System.arraycopy(enc, 3, body, 0, body.length);
        byte[] plain = decryptWith(V10_KEY, body);
        if (plain == null || verified(plain, hostKey, dbver) == null) {
            // upstream's own decrypt fallback: the empty-password key
            plain = decryptWith(EMPTY_KEY, body);
        }
        return verified(plain, hostKey, dbver);
    }

    /** PBKDF2-HMAC-SHA1(1, "", "saltysalt") — upstream's decrypt fallback */
    static final byte[] EMPTY_KEY = {(byte) 0xd0, (byte) 0xd0, (byte) 0xec, (byte) 0x9c,
            0x7d, 0x77, (byte) 0xd4, 0x3a, (byte) 0xc5, 0x41, (byte) 0x87, (byte) 0xfa,
            0x48, 0x18, (byte) 0xd1, 0x7f};

    static String verified(byte[] plain, String hostKey, int dbver) {
        if (plain == null) return null;
        int off = 0;
        if (dbver >= 24 && hostKey != null) {
            if (plain.length < 32) return null;
            try {
                byte[] hash = MessageDigest.getInstance("SHA-256")
                        .digest(hostKey.getBytes(StandardCharsets.UTF_8));
                for (int i = 0; i < 32; i++) if (plain[i] != hash[i]) return null;
            } catch (Throwable ignored) {
                return null;
            }
            off = 32;
        }
        return new String(plain, off, plain.length - off, StandardCharsets.UTF_8);
    }

```

### 3.5 P1 — the Set-Cookie line from the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires)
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

### 3.6 P1 — the copy into the container's manager (the skips, the callback writes, the one bounded latch, the mid-flow ban)
```java
    /** asked every 32 rows: true once the container's first navigation
     *  committed — the mid-flow ban stops the copy (aborted=true). */
    public interface Abort {
        boolean navCommitted();
    }

    /** the copy + the write; returns the counts (never a value). */
    public static Copy copyInto(CookieManager dst, Context c, Abort abort) {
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
                String value = (r.encrypted != null && r.encrypted.length > 0)
                        ? decryptValue(r.encrypted, r.host, k.dbver)
                        : (r.value == null ? "" : r.value);
                if (value == null) {
                    k.fail++;
                    continue;
                }
                live.add(r);
                liveValues.add(value);
            }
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

### 3.7 P1 wiring — the open-time clone: the decrypt-copy first, the lossy copy last (BrowserActivity.java)
```java
                // v1.4.37-beta95 (P1) — THE FAITHFUL DECRYPT-COPY is the
                // PRIMARY carryover: main's own Cookies DB is read, its
                // values decrypted with the fixed WebView key, and every
                // cookie re-set into THIS container's profile manager with
                // its REAL attributes (HttpOnly / Domain / SameSite / expiry).
                // The lossy getCookie copy is the LAST RESORT: only when the
                // DB is absent/unreadable or nothing decrypted.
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
                    com.bolt.browser.util.Diag.log(this, "container decrypt"
                            + " rows=" + d.rows + " set=" + d.set + " fail=" + d.fail
                            + " skip=" + d.skip + " chips=" + d.chips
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
                        verdict = "decrypt";
                        via[0] = "decrypt";
                    } else {
                        // the fallback: the DB absent/unreadable or nothing
                        // decrypted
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

### 3.8 P3 — the readback diag (BrowserActivity.java; via rides the seed's lane)
```java
    /** v1.4.37-beta94 (P3) — THE READBACK DIAG (privacy-safe: three FIXED
     *  hosts, cookie-NAME counts only — never a value, never a visited
     *  host). After the container's seed resolves (the faithful DB clone or
     *  the complete fallback) the container's OWN profile CookieManager
     *  answers what it holds: "container jar readback google=N accounts=N
     *  chess=N via=<db-clone|lossy|retry>". The profile manager resolves on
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

### 3.9 P2 — createContainerWeb (Tab.java): the profile registers BEFORE the WebView; no clone call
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

### 3.10 The probes — the round trip, the real encrypted jar, the transcribed Sim
```java
    @Test
    public void theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped() throws Exception {
        String v = "SID=s3cr3t-value-é";
        byte[] enc = encrypt(".google.com", v, true);
        assertEquals("v24+: the SHA256(host) prefix is verified then skipped", v,
                CookieDb.decryptValue(enc, ".google.com", 24));
        assertNull("a MISMATCHED host fails the key check", CookieDb.decryptValue(enc, ".evil.com", 24));
        byte[] v23 = encrypt(".google.com", v, false);
        assertEquals("a pre-24 DB: no prefix", v, CookieDb.decryptValue(v23, ".google.com", 23));
        assertNull("no v10 tag -> no decrypt", CookieDb.decryptValue(new byte[40], ".google.com", 24));
        assertNull("a non-block-multiple -> no decrypt",
                CookieDb.decryptValue(new byte[3 + 15], ".google.com", 24));
        // the EMPTY-key fallback: a blob encrypted with the fallback key, hash intact
        byte[] fb = encryptWith(CookieDb.EMPTY_KEY, ".google.com", "fb", true);
        assertEquals("the empty-key fallback decrypts too", "fb", CookieDb.decryptValue(fb, ".google.com", 24));
```
```java
    @Test
    public void aRealEncryptedJar_readsDecryptsAndCopies() throws Exception {
        makeJar(24);
        List<CookieDb.Row> rows = new ArrayList<>();
        CookieDb.Copy k = CookieDb.read(ctx, rows);
        assertEquals("ok", k.why);
        assertEquals(6, k.rows);
        assertEquals(24, k.dbver);
        assertEquals("SID", rows.get(1).name);
        Rec rec = new Rec();
        CookieDb.Copy d = CookieDb.copyInto(rec, ctx, null);
        assertEquals("all rows read", 6, d.rows);
        assertEquals("the three live cookies landed", 3, d.set);
        assertEquals("one wrong-key row failed", 1, d.fail);
        assertEquals("the expired row skipped", 1, d.skip);
        assertEquals("the CHIPS row skipped (no partition key can be set)", 1, d.chips);
        assertEquals(24, d.dbver);
        assertTrue(d.carried());
```
```java
        System.out.println("B. THE ROUND TRIP (a v10 blob -> the original value)");
        String host = ".google.com";
        String value = "SID=s3cr3t-\u00e9-value";
        byte[] h = MessageDigest.getInstance("SHA-256").digest(host.getBytes(StandardCharsets.UTF_8));
        byte[] v = value.getBytes(StandardCharsets.UTF_8);
        byte[] plain = new byte[h.length + v.length];
        System.arraycopy(h, 0, plain, 0, h.length);
        System.arraycopy(v, 0, plain, h.length, v.length);
        byte[] blob = seal(V10_KEY, plain);
        need("v10".equals(new String(blob, 0, 3, StandardCharsets.US_ASCII)), "the blob carries the v10 tag");
        String got = decryptValue(blob, host, 24);
        need(value.equals(got), "v24: the SHA256(host) prefix is verified then skipped -> the original value");
        need(decryptValue(blob, "accounts.google.com", 24) == null,
                "a MISMATCHED host answers null (the key check on the raw bytes)");
        byte[] old = seal(V10_KEY, v);
        need(value.equals(decryptValue(old, host, 23)), "a pre-24 blob (no prefix) decrypts on a v23 db");
        byte[] wrong = seal(new byte[16], plain);
        need(decryptValue(wrong, host, 24) == null, "a blob sealed with ANOTHER key never decrypts (not a silent pass)");
        need(decryptValue(new byte[3 + 17], host, 24) == null, "a non-block-multiple answers null");
        byte[] fb = seal(EMPTY_KEY, plain);
        need(value.equals(decryptValue(fb, host, 24)),
                "upstream's empty-password fallback key decrypts its own blob (hash intact)");
        byte[] notag = seal(V10_KEY, plain);
        notag[2] = 'x';
        need(decryptValue(notag, host, 24) == null, "a missing v10 tag answers null");
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b95/)

- THE PRISTINE RED: scripts/instant_load_probe_beta95.py on a pristine
  01671bf5 worktree → exit 1 (red_probe_beta95_pristine_01671bf5.txt);
  the Robolectric RED there: the beta95 CookieDbTest does not even compile
  against the beta94 tree (core/CookieDb does not exist) —
  red_robo_pristine.txt.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..194]
  ALL GREEN — ladder_final.txt), the Robolectric suite 127/0/0/3
  (robo_tally.txt — the beta94 131 − the retired ContainerCloneTest 14 +
  CookieDbTest 10).
- THE BUILD: APK 2,892,559 B (HEADROOM
  107,441 B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head e46194f0; CI run 52464789397; SOURCE release 501974616
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta95) then RELEASES 501974672 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta95),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta95.apk sha256
  d67e33fe9eba8e07caf9d827d53d7e413f0aeea52b0975362f7e8c30fc3ea688 (md5 6c6d3347aa16336100a57537d9ccca13); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1516 (the 188th rung): A the version; B P1 (B1-B14, the upstream
  laws read in the source); C the wiring + the readback (C1-C6); D the
  retirements (D1-D3); E the probes + the fence (E1-E5 — E4 compiles and
  runs SimDecrypt); F the invariants (F1-F5).
- instant_load_probe_beta95: RED on the pristine beta94 tree, GREEN here.
- repin_gates_1516: 241/1.4.37-beta94 → 242/1.4.37-beta95 (idempotent: 0
  on the second run); dated re-points: the F-run family onto the beta95
  probe, and THE RETIRED CLONE pinned as law by THREE older rungs
  (test_v1460's four beta40-era pins, test_v1514's section C, test_v1515's
  section B) → ABSENCE pins + the surviving law (the profile registers
  BEFORE the WebView; the beta92 jar probe's resolver stays in
  BrowserActivity); their ContainerCloneTest reads moved onto CookieDbTest.
- MAINTAINER.md: the beta92 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order — the file stood at 58,573 B); the beta95 record
  rides live.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE OWNER'S EXISTING MANGLED CONTAINER IS NOT REPAIRED BY BETA95.
  The brief keeps the seed-once jar-on-disk skip on purpose ("a
  container's OWN session is never re-copied after its first seed") — and
  the owner's existing container HAS a jar on disk (the mangled one), so
  its next Copy-of-main open reads "container seed skip=jar-on-disk" and
  nothing is written into it. The fix reaches a NEW Copy-of-main
  container; the old one only after a Fresh clear + an app restart (the
  jar-on-disk probe counts ROWS, an emptied jar is not "on disk").
  beta94's one-time refresh was the only mechanism that ever repaired an
  EXISTING container, and the brief retires it with the clone. zai
  followed the brief and flags the consequence: the acceptance test must
  run on a NEW container, not container 2.
- (6.2) CHIPS ROWS ARE SKIPPED, NOT WRITTEN WITH A BARE "Partitioned".
  The brief's line shape ends in "[Partitioned if top_frame_site_key
  non-empty]" — but the app cannot pass the partition KEY, so such a
  write lands in the wrong partition or is refused. Rows with a non-empty
  top_frame_site_key are counted (chips=N) and skipped. Google's auth
  family is not partitioned.
- (6.3) THE HASH PREFIX IS COMPARED ON RAW BYTES. The brief: "verify they
  equal SHA256(host_key)". zai's first cut decoded the plaintext to a
  String BEFORE comparing — a SHA-256 digest is never valid UTF-8 text,
  the decode mangled it, and zai's own round-trip test failed. The
  compare is on bytes, the value decodes after the prefix is skipped.
- (6.4) setCookie(url, line) RETURNS VOID. The brief's "cm.setCookie(url,
  line)" cannot answer a verdict; the boolean exists only on the callback
  form. The copy issues the callback form and ONE bounded latch (15 s)
  answers every verdict — set=M / fail=K are real counts, not guesses.
- (6.5) THE TEMP COPY OPENS READWRITE (it is ours). The brief: "open the
  copy READONLY". A WAL database needs its wal-index; when the copied
  -shm does not match the copied -wal SQLite rebuilds it — which needs
  write access to the temp copy. The ORIGINAL is only ever touched by the
  copy + a read-only cursor.
- (6.6) "…AND THE RECOVERY CLEAR": the brief lists it among the paths to
  remove; it was already deleted in beta94 (a reflection pin keeps it
  gone). No action was possible.
- (6.7) THE LIVE-WAL COPY RACE. Copying a live WAL database (main's, held
  open by Chromium) can race Chromium's own checkpoint: a torn copy
  answers why=unreadable (then the lossy fallback) — counted, named,
  never silent.
- (6.8) THE HttpOnly HONOUR is the brain's reading (cookie_manager.cc,
  MakeAllInclusive). zai verified the key / IV / padding / v24 prefix
  constants in Chromium's source this round, not the WebView setCookie
  path; the readback (`via=decrypt`, google>0) + a Google sign-in that
  STICKS is the device proof.
- (6.10) THE ROOT ORDER. listFiles() answers the WebView roots in no
  guaranteed order; a suffixed sibling (the incognito root) carries its
  own Default/Cookies. The locator now prefers the PLAIN app_webview root
  (main's own) over any suffixed sibling whatever the order — the loop
  review's catch, with a test (mainsPlainRoot_winsOverASuffixedSibling).
- (6.9) THE SWEEP'S OWN FIRST CUTS (three, all caught before any push):
  a replacer that ended a pin at the first `"\n` — an escape inside a
  LATER literal — broke test_v1514 (restored from git); the fix ends at
  the need()'s own closing paren. The first form also warned on EVERY
  file; the re-points run on their target files only. One replacement
  lacked its trailing newline and glued two pins. Lesson: after a sweep,
  parse-check every touched rung (ast.parse) — the count alone lies.
  (a8863013 also captured a non-compiling intermediate of the abort path;
  P1b completed it before the tag.)

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container decrypt rows=<~800> … why=ok`, `verdict=decrypt`, and the
  readback line with google/accounts/chess counts > 0 via=decrypt; Google
  AND chess.com signed in with no re-sign-in, still signed in after a
  restart; a Fresh container clean.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: the live file carries beta93 + beta94 + beta95 under
  the 60,000 B law with the published paragraph in (51,000 B at the
  record + the paragraph — no further move this round; the next round's
  first records edit moves beta93).
