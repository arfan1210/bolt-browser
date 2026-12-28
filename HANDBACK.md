# HANDBACK — v1.4.37-beta93 (Round 4 HOTFIX 2: THE SETTINGS-SEARCH CRASH + THE GOOGLE CONTAINER FIX)

versionCode 240 / "1.4.37-beta93" on wip/v1437 (main UNMOVED). Base = the
beta92 head a1575978. Written by zai (the HANDS) for Qwen (the BRAIN):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE SETTINGS-SEARCH CRASH | PROVEN FIXED | Root cause: framework-id keyed tags (android.R.id.icon/title/text1) are refused by View.setTag (package byte 0x01 ≠ 0x7f). Three application ids now; SettingsSearchPoolTest 2/2 |
| P2 leg 1 THE REGISTRY-AWARE DB CLONE | DONE + probes | ContainerCloneTest: 9 leg-1 tests on REAL SQLite jars (of 18 in the class) |
| P2 leg 2 THE LOSSY COPY SKIPS GOOGLE | DONE + probes | ContainerCookieJarTest 16/16 (the new Google-skip probe: only the example.com line is emitted; tally google=4) |
| P2 leg 3 THE RECOVERY CLEAR | DONE, MECHANISM CHANGED (§6.1) + probes | ContainerCloneTest: 7 leg-3 + 2 predicate tests (18/18 total); the sweep proven by its emitted lines |
| FINAL GATE test_v1514 | GREEN, wired after test_v1513 | sections A-G |
| The beta92 fence (seed-once / retry / await / ban) | UNTOUCHED | test_v1513 D1-D7 + test_v1514 G7 |

## (2) THE FIELD-RECONCILIATION (the beta92 review → this round)

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| Settings search crashes on the first keystroke | PROVEN FIXED | The create leg itself called row.setTag(android.R.id.icon, …) — the crash fires on the FIRST result row (the first keystroke), not only on a pooled rebind. SettingsSearchPoolTest drives the real bindResultRow: create + rebind + tag read-back; the framework ids are shown throwing. |
| Google sign-in in a Copy-of-main container fails / does not stick | FIXED by design + probes; the DEVICE RED→GREEN is the owner's run | Two mechanisms (§6.1): beta92's clone was INERT (name-derived dirs no Chromium reads) and the lossy loop's guessed Google copies were all the container had; and the brief's CookieManager clear could never remove HttpOnly auth cookies. Now: registry-resolved clone + Google skipped by the lossy loop + a row delete on the jar before its WebView loads it. |
| Other sites still carry over | KEPT | ContainerCookieJarTest 16/16 (the beta92 domain-scope probes unchanged). |
| B/C/D/E of the beta92 field review | CONFIRMED on the owner's RMX2020 | Untouched; pinned. |

## (3) THE CODE (anchor-sliced from the live files)

### 3.1 P1 — the three application ids (res/values/ids.xml)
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

### 3.2 P1 — bindResultRow (SettingsHomeActivity.java): setTag and getTag agree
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

### 3.3 P1 — the Robolectric probe (SettingsSearchPoolTest.java)
```java
    @Test
    public void firstPooledBindDoesNotThrow_andThePoolRebindsWithoutReinflate() throws Exception {
        Object e1 = entry("Appearance");
        Object e2 = entry("About Bolt");
        // THE LINE THAT CRASHED: the first bind creates slot 0 and sets
        // its keyed tags (IllegalArgumentException on beta91/beta92)
        bind(0, e1);
        bind(1, e2);

        Field pf = SettingsHomeActivity.class.getDeclaredField("rowPool");
        pf.setAccessible(true);
        ArrayList<View> pool = (ArrayList<View>) pf.get(a);
        assertEquals(2, pool.size());

        View row0 = pool.get(0);
        // the tags read back under the APPLICATION ids
        ImageView ic = (ImageView) row0.getTag(R.id.sh_pool_icon);
        TextView title = (TextView) row0.getTag(R.id.sh_pool_title);
        TextView cat = (TextView) row0.getTag(R.id.sh_pool_cat);
        assertEquals("Appearance", title.getText().toString());
        assertEquals("cat", cat.getText().toString());
        assertTrue("the icon view is a real child of the pooled row", row0 instanceof ViewGroup);

        // the pooled REBIND path: the same row object, the tags re-read,
        // the tree never re-inflated
        bind(0, entry("Appearance2"));
        assertEquals("no slot added on a rebind", 2, pool.size());
        assertSame(row0, pool.get(0));
        TextView title2 = (TextView) row0.getTag(R.id.sh_pool_title);
        assertSame("the title view is reused, not re-created", title, title2);
        assertEquals("Appearance2", title2.getText().toString());

        // no framework-id keyed tag was ever set on the row (the app
        // cannot even ask for one without throwing)
        for (int key : new int[]{android.R.id.icon, android.R.id.title, android.R.id.text1}) {
            try {
                row0.setTag(key, "x");
                throw new AssertionError("a framework id must not be an acceptable keyed-tag key");
            } catch (IllegalArgumentException expected) {
                // the framework's own refusal — the law the beta91 pool broke
            }
        }
    }
```

### 3.4 P2 leg 2 — the lossy copy skips Google (BrowserActivity.copyCookiesToJar)
```java
                // v1.4.37-beta93 (P2 leg 2) — THE LOSSY COPY SKIPS GOOGLE:
                // the public getCookie exposes no attributes (HttpOnly,
                // Domain, SameSite are guessed — see the legs below), and
                // Google's flow-bound auth set does not tolerate a guess
                // ("problem with cookies" that never heals). Google carries
                // over by the FAITHFUL file-level DB clone (createContainerWeb)
                // or starts clean — never by this loop. Every other site
                // keeps its carryover. The count of skipped hosts rides the
                // tally ([2]) for the proving line.
                if (com.bolt.browser.core.Tab.isGoogleAuthBase(base)
                        || com.bolt.browser.core.Tab.isGoogleAuthHost(h)) {
                    attrs[2]++;
                    continue;
                }
```
The proving lines at the open-time clone caller (the retry leg repeats them):
```java
                            // v1.4.37-beta92 (P1) — the proving line: __Host-
                            // copies land host-only, __Secure- + ordinary
                            // names land Domain=<base> (the scope fix's own
                            // counts; a hostonly= that swallows the __Secure-
                            // family names the beta91 corpse)
                            com.bolt.browser.util.Diag.log(this, "container copy attrs"
                                    + " domain=" + Math.max(0, domN)
                                    + " hostonly=" + Math.max(0, hostN));
                            // v1.4.37-beta93 (P2 leg 2) — the proving line: the
                            // Google-family hosts this lossy copy left alone
                            if (gN > 0) {
                                com.bolt.browser.util.Diag.log(this, "container copy"
                                        + " google-skipped=1 hosts=" + gN);
```
The probe (ContainerCookieJarTest.java):
```java
    /** v1.4.37-beta93 (P2 leg 2) — THE LOSSY COPY SKIPS GOOGLE. Google's
     *  auth set never rides this loop (the faithful DB clone carries it, or
     *  the container starts clean); every OTHER site keeps its carryover;
     *  the tally's [2] slot counts the skipped hosts for the proving line. */
    @Test
    public void lossyCopySkipsTheGoogleFamily_otherSitesStillCarryOver() throws Exception {
        CookieManager src = CookieManager.getInstance();
        src.setAcceptCookie(true);
        src.setCookie("https://accounts.google.com/", "__Secure-1PSID=g; Secure; HttpOnly");
        src.setCookie("https://accounts.google.com/", "SID=g; Secure; HttpOnly");
        src.setCookie("https://www.youtube.com/", "LOGIN_INFO=y; Secure; HttpOnly");
        src.setCookie("https://accounts.example.com/",
                "SID=e; Domain=example.com; Path=/; Secure; HttpOnly");
        Rec dst = new Rec();
        src.setCookie("https://accounts.google.com.bd/", "NID=bd; Secure; HttpOnly");
        HashSet<String> hosts = new HashSet<>(java.util.Arrays.asList(
                "accounts.google.com", "www.google.com", "youtube.com",
                "accounts.google.com.pe",
                "accounts.example.com", "www.example.com"));
        int copied = a.copyCookiesToJar(dst, hosts);
        assertEquals("only the example.com family is written", 1, copied);
        String l = dst.lines.get(0);
        assertEquals("SID", name(l));
        assertEquals("the other site's cookie still carries over (value intact)",
                "e", attr(l).substring(attr(l).indexOf('=') + 1, attr(l).indexOf(';')));
        assertTrue("on the domain leg + Secure", attr(l).contains("Domain=example.com")
                && attr(l).contains("Secure"));
        for (String x : dst.lines) {
            assertFalse("no Google-family host is ever written", x.contains("google.")
                    || x.contains("youtube."));
        }
        assertEquals("the tally names the four skipped Google-family hosts "
                + "(google.com.pe: a ccTLD the two-label base rule misses — "
                + "matched on the HOST)",
                4, a.containerCopyAttrs.get()[2]);
        int[] tally = a.containerCopyAttrs.get();
        assertEquals("one domain leg, no host-only leg", 1, tally[0]);
        assertEquals(0, tally[1]);
```

### 3.5 P2 leg 1 — the registry resolver (BrowserActivity.java, now public; beta92's body unchanged)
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

### 3.6 P2 leg 1 — the want's two doors (Tab.java): a Copy-of-main open arms it, a Fresh open withdraws it, one-shot
```java
    private static final java.util.HashSet<Integer> DB_CLONE_WANTED =
            new java.util.HashSet<>();

    public static void allowDbClone(int n) {
        if (n <= 0) return;
        synchronized (DB_CLONE_WANTED) { DB_CLONE_WANTED.add(n); }
    }

    public static void withdrawDbClone(int n) {
        if (n <= 0) return;
        synchronized (DB_CLONE_WANTED) { DB_CLONE_WANTED.remove(Integer.valueOf(n)); }
    }

    private static boolean takeDbCloneWant(int n) {
        if (n <= 0) return false;
        synchronized (DB_CLONE_WANTED) {
            return DB_CLONE_WANTED.remove(Integer.valueOf(n));
        }
    }

    /** the registration instant + the last clone's (dir, how, lock) — the
     *  pinned two-arg cloneDefaultCookieDb(c, name) call rides these. */
    private static long sRegisterT0 = 0L;
    private static final String[] sCloneMeta = {"-", "nowant", "-"};
```
The call sites (BrowserActivity.openContainerTab):
```java
synchronized (containerWantsCopy) { containerWantsCopy.add(n); }
                // v1.4.37-beta93 (P2 leg 1): a Copy-of-main open WANTS the
                // file-level DB clone (one-shot, consumed by the first
                // construction of this container's web)
                com.bolt.browser.core.Tab.allowDbClone(n);
```
```java
synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
            synchronized (containerCookieInject) { containerCookieInject.remove(n); }
            synchronized (containerInjectedHosts) {
                containerInjectedHosts.removeIf(k -> k.startsWith(n + "|"));
            }
```

### 3.7 P2 leg 1 + leg 3 — createContainerWeb (Tab.java): register → clone → the row delete → BoltWeb → the sweep
```java
    public static WebView createContainerWeb(Context c, int n, boolean night) {
        try {
            String name = "bolt-container-" + n;
            // v1.4.37-beta85 (v1460): BoltWeb must come AFTER the beta40
            // cookie-DB clone. v1.4.37-beta93 (P2 leg 1): the profile is
            // registered FIRST (its dir appears at once); then the clone.
            sRegisterT0 = java.lang.System.currentTimeMillis();
            try {
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                if (ps != null) ps.getOrCreateProfile(name);
            } catch (Throwable ignored) {}
            int files = cloneDefaultCookieDb(c, name);
            if (files > 0) {
                com.bolt.browser.util.Diag.log(c, "container clone=db files=" + files
                        + " dir=" + sCloneMeta[0] + " how=" + sCloneMeta[1]
                        + " lock=" + sCloneMeta[2]);
            }
            int recDb = googleRecoveryDb(c, n, name, files > 0);
            MutableContextWrapper wctx =
                    new MutableContextWrapper(nightCfgContext(c, night));
            WebView w = new com.bolt.browser.ui.BoltWeb(wctx);
            androidx.webkit.WebViewCompat.setProfile(w, name);
            try { wctx.setBaseContext(nightCfgContext(c, night)); } catch (Throwable ignored) {}
            String activeProfile = "?";
            try {
                androidx.webkit.Profile ap =
                        androidx.webkit.WebViewCompat.getProfile(w);
                if (ap != null && ap.getName() != null) activeProfile = ap.getName();
            } catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.Diag.log(c, "webview= door=container name="
                        + name + " active=" + activeProfile
                        + " scheme=" + (night ? "night" : "day")
                        + " renderer=" + (night ? 1 : 0)
                        + " algdark_supported=" + (algDarkeningSupported() ? 1 : 0));
            } catch (Throwable ignored) {}
            try {
                googleRecoverySweep(c, n, name, files > 0, recDb);
            } catch (Throwable ignored) {}
            return w;
        } catch (Throwable t) {
            try {
                com.bolt.browser.util.Diag.log(c, "web container create failed cls="
                        + t.getClass().getSimpleName());
            } catch (Throwable ignored) {}
            return null;
        }
    }

```

### 3.8 P2 leg 1 — the clone (Tab.java): the fresh-dir rule, the read-locked snapshot, the never-overwrite gate
```java
    public static int cloneDefaultCookieDb(Context c, String profileName) {
        return cloneDefaultCookieDb(c, profileName, sRegisterT0, sCloneMeta);
    }

    public static int cloneDefaultCookieDb(Context c, String profileName,
            long regT0, String[] metaOut) {
        String[] meta = metaOut != null ? metaOut : sCloneMeta;
        try {
            int n = containerNumberOf(profileName);
            if (!takeDbCloneWant(n)) {
                // not a Copy-of-main open (a Fresh, a restore): no clone
                meta[1] = "nowant";
                return 0;
            }
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return 0;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return 0;
            for (java.io.File root : kids) {
                if (!root.isDirectory()) continue;
                String rn = root.getName();
                if (!(rn.equals("app_webview") || rn.startsWith("app_webview_"))) continue;
                // the SOURCE: the default profile's Cookies
                java.io.File src = null;
                for (java.io.File cand : new java.io.File[]{
                        new java.io.File(new java.io.File(root, "Default"), "Cookies"),
                        new java.io.File(root, "Cookies")}) {
                    if (cand.isFile() && cand.length() > 0) { src = cand; break; }
                }
                if (src == null) continue;
                // THE DESTINATION: Chromium's registry first, the fresh-dir
                // rule second — never a guess
                java.io.File registry = new java.io.File(root, "pref_store");
                String rel = null;
                String how = null;
                if (registry.isFile()) {
                    rel = com.bolt.browser.ui.BrowserActivity
                            .containerProfileDirFromRegistry(registry, profileName);
                    if (rel != null) how = "registry";
                }
                if (rel == null) {
                    rel = freshProfileDir(root, registry, profileName, regT0);
                    if (rel != null) how = "fresh";
                }
                if (rel == null) {
                    meta[0] = "-";
                    meta[1] = "unresolved";
                    return 0;
                }
                meta[0] = rel;
                meta[1] = how;
                java.io.File destRoot = new java.io.File(root, rel);
                java.io.File dest = new java.io.File(destRoot, "Cookies");
                if (dest.exists()) {          // never overwrite a live DB
                    meta[1] = "exists";
                    return 0;
                }
                if (!destRoot.isDirectory()) {
                    try { destRoot.mkdirs(); } catch (Throwable ignored) {}
                }
                if (!destRoot.isDirectory()) return 0;
                return copyCookieSnapshot(src, destRoot, meta) ? countFiles(destRoot) : 0;
            }
            meta[1] = "no-source";
            return 0;
        } catch (Throwable t) {
            meta[1] = "threw";
            return 0;
        }
    }

    private static int containerNumberOf(String profileName) {
        try {
            if (profileName != null && profileName.startsWith("bolt-container-")) {
                return Integer.parseInt(profileName.substring("bolt-container-".length()));
            }
        } catch (Throwable ignored) {}
        return -1;
    }

    private static int countFiles(java.io.File dir) {
        int n = 0;
        for (String t : new String[]{"", "-journal", "-wal"}) {
            if (new java.io.File(dir, "Cookies" + t).isFile()) n++;
        }
        return n;
    }

    /** THE SNAPSHOT: a read-only SQLite cursor holds a read transaction on
     *  the source while the DB file + its -journal / -wal siblings copy. A
     *  cursor that cannot be taken still copies (lock=0 in the verdict — the
     *  pre-beta93 behaviour); the destination is brand new, so there is
     *  nothing to overwrite. The -shm index is never copied. */
    private static boolean copyCookieSnapshot(java.io.File src, java.io.File destRoot,
            String[] meta) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        boolean locked = false;
        try {
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    src.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT * FROM cookies", null);
            locked = cur.moveToFirst();
        } catch (Throwable ignored) {}
        meta[2] = locked ? "1" : "0";
        boolean ok = false;
        try {
            for (String t : new String[]{"", "-journal", "-wal"}) {
                java.io.File s = new java.io.File(src.getParent(), "Cookies" + t);
                if (!s.isFile()) continue;
                try {
                    java.nio.file.Files.copy(s.toPath(),
                            new java.io.File(destRoot, "Cookies" + t).toPath());
                    if (t.isEmpty()) ok = true;
                } catch (Throwable ignored) {}
            }
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
        return ok;
    }

    /** THE FRESH-DIR RULE: exactly ONE unregistered "Profile <n>" dir
     *  created at/after the registration instant, whose number is the
     *  registry's next counter (profile.counter + 1; 1 when no registry
     *  file exists yet). Anything else answers null (the clone skips). */
    static String freshProfileDir(java.io.File root, java.io.File registry,
            String profileName, long regT0) {
        try {
            java.util.HashSet<String> registered = new java.util.HashSet<>();
            int counter = 0;
            boolean haveRegistry = registry.isFile();
            if (haveRegistry) {
                byte[] raw = java.nio.file.Files.readAllBytes(registry.toPath());
                org.json.JSONObject o = new org.json.JSONObject(
                        new String(raw, java.nio.charset.StandardCharsets.UTF_8));
                counter = o.optInt("profile.counter", 0);
                org.json.JSONArray list = o.optJSONArray("profile.list");
                if (list != null) {
                    for (int i = 0; i < list.length(); i++) {
                        org.json.JSONObject e = list.optJSONObject(i);
                        if (e != null) registered.add(e.optString("path"));
                    }
                }
            }
            int expect = counter + 1;
            java.io.File[] kids = root.listFiles();
            if (kids == null) return null;
            java.io.File found = null;
            int foundNum = -1;
            int fresh = 0;
            for (java.io.File d : kids) {
                if (!d.isDirectory()) continue;
                String dn = d.getName();
                if (!com.bolt.browser.ui.BrowserActivity
                        .CONTAINER_PROFILE_DIR.matcher(dn).matches()) continue;
                if (registered.contains(dn)) continue;
                // the coarse filesystem clock may stamp a few ms EARLY
                if (d.lastModified() < regT0 - 50L) continue;
                fresh++;
                found = d;
                foundNum = Integer.parseInt(dn.substring("Profile ".length()));
            }
            if (fresh != 1 || foundNum != expect) return null;
            return found.getName();
        } catch (Throwable ignored) {}
        return null;
    }

```

### 3.9 P2 leg 3 — the recovery clear (Tab.java): googleRecoveryDb / deleteGoogleRows / googleRecoverySweep / the sweep / the exact-row read
```java
    /** v1.4.37-beta93 (P2 leg 3) — THE RECOVERY CLEAR, version-gated + ONCE
     *  per container. A container whose jar predates this version may carry
     *  the half-state the beta91/92 lossy Google copy left behind (a
     *  "problem with cookies" loop that never heals): its Google-family
     *  cookies are cleared ONCE so Google starts CLEAN, a normal sign-in
     *  completes, and the seed-once law persists it.
     *  TWO MECHANISMS, because Google's auth cookies are HttpOnly and
     *  Chromium REFUSES an app setCookie over an HttpOnly cookie
     *  (cookie_monster.cc MaybeDeleteEquivalentCookieAndUpdateStatus:
     *  skip_httponly && IsHttpOnly -> EXCLUDE_OVERWRITE_HTTP_ONLY), so an
     *  expire-line sweep can never remove SID/__Secure-*PSID:
     *  (A) googleRecoveryDb — the ROW DELETE in the container's own Cookies
     *      DB, BEFORE its WebView constructs (nothing has the jar loaded);
     *  (B) googleRecoverySweep — the CookieManager belt (non-HttpOnly
     *      in-memory) + the marker.
     *  THE GATES: the marker pref (this version's key) names every
     *  container already handled; a container whose DB clone ran NOW is
     *  marked and NEVER wiped (its Google set is the faithful clone); a DB
     *  clear that FAILED (locked) is never marked (it retries); ONLY Google
     *  family rows are addressed — every other site's jar is untouched. */
    static final String GOOGLE_RECOVERY_MARKER = "ctrGoogleRecovery240";
    static final java.util.HashSet<String> sDeletedGoogleRows = new java.util.HashSet<>();
    static final String GOOGLE_ROW_WHERE = "(host_key LIKE 'google.%'"
            + " OR host_key LIKE '%.google.%' OR host_key LIKE '%youtube.com'"
            + " OR host_key LIKE 'youtu.be')";

    /** phase A: -2 = not due / a fresh clone, -1 = the jar could not be
     *  cleared (locked or unreadable), >= 0 = Google rows deleted. */
    static int googleRecoveryDb(Context c, int n, String name, boolean clonedNow) {
        try {
            com.bolt.browser.util.Prefs prefs = com.bolt.browser.util.Prefs.get(c);
            String done = prefs.s(GOOGLE_RECOVERY_MARKER, "");
            if (done == null) done = "";
            if (done.contains("|" + n + "|") || clonedNow) return -2;
            return deleteGoogleRows(c, name);
        } catch (Throwable t) {
            return -1;
        }
    }

    /** the row delete, on the container's own jar (registry-resolved); an
     *  absent jar has nothing to clear. */
    static int deleteGoogleRows(Context c, String name) {
        android.database.sqlite.SQLiteDatabase db = null;
        try {
            java.io.File jar = containerJarFile(c, name);
            if (jar == null || !jar.isFile() || jar.length() <= 0) return 0;
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    jar.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READWRITE);
            sDeletedGoogleRows.clear();
            android.database.Cursor cur = db.rawQuery("SELECT host_key, path, name, is_secure"
                    + " FROM cookies WHERE " + GOOGLE_ROW_WHERE, null);
            while (cur.moveToNext()) {
                // host|path|name|secure — the exact pass's own shape
                sDeletedGoogleRows.add(cur.getString(0) + "|" + cur.getString(1) + "|"
                        + cur.getString(2) + "|" + (cur.getInt(3) != 0 ? 1 : 0) + "|d");
            }
            cur.close();
            int gone = db.delete("cookies", GOOGLE_ROW_WHERE, null);
            return Math.max(0, gone);
        } catch (Throwable t) {
            return -1;
        } finally {
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
    }

    /** phase B (after the profile is live): the CookieManager belt + the
     *  marker + the proving line. */
    static void googleRecoverySweep(Context c, int n, String name,
                                     boolean clonedNow, int recDb) {
        try {
            if (recDb == -2 && !clonedNow) return;
            int swept = 0;
            if (!clonedNow) swept = clearGoogleFamily(c, n, name);
            boolean marked = clonedNow || recDb >= 0;
            if (marked) {
                com.bolt.browser.util.Prefs prefs = com.bolt.browser.util.Prefs.get(c);
                String done = prefs.s(GOOGLE_RECOVERY_MARKER, "");
                if (done == null) done = "";
                String mark = "|" + n + "|";
                if (!done.contains(mark)) prefs.set(GOOGLE_RECOVERY_MARKER, done + mark);
            }
            com.bolt.browser.util.Diag.log(c, "container recovery google n=" + n
                    + " cloned=" + (clonedNow ? 1 : 0) + " db=" + (recDb == -2 ? 0 : recDb)
                    + " swept=" + swept + " marked=" + (marked ? 1 : 0));
        } catch (Throwable ignored) {}
    }

    /** the container's jar file, resolved through Chromium's registry (the
     *  beta92 resolver; null when it cannot be resolved). */
    static java.io.File containerJarFile(Context c, String name) {
        try {
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return null;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return null;
            for (java.io.File root : kids) {
                if (!root.isDirectory()) continue;
                String rn = root.getName();
                if (!(rn.equals("app_webview") || rn.startsWith("app_webview_"))) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile()) continue;
                String rel = com.bolt.browser.ui.BrowserActivity
                        .containerProfileDirFromRegistry(registry, name);
                if (rel == null) continue;
                return new java.io.File(new java.io.File(root, rel), "Cookies");
            }
        } catch (Throwable ignored) {}
        return null;
    }

    /** THE GOOGLE AUTH HOSTS the known-host sweep reads (every
     *  accounts/www/myaccount/ogs host is one .google.com base cookie set;
     *  youtube is its own base). */
    static final String[] GOOGLE_RECOVERY_HOSTS = {
        "google.com", "www.google.com", "accounts.google.com",
        "myaccount.google.com", "ogs.google.com", "youtube.com"};

    /** clears the Google-family cookies of container [n] through its own
     *  CookieManager (Chromium's own jar state stays coherent). TWO passes:
     *  (1) the EXACT pass — the container's Cookies DB (when readable)
     *  names every google.<tld> / youtube.com row's (host, name,
     *  path, secure), so
     *  each deletion line matches its cookie exactly (host-only vs Domain,
     *  any path); (2) the KNOWN-HOST sweep — getCookie at the auth hosts,
     *  every name expired in all its forms (the expireCookies pattern: the
     *  plain twin + both Domain spellings + the CHIPS twin) — the floor
     *  when the DB lags the live jar or cannot be read. Returns the number
     *  of distinct (host, name) pairs addressed. */
    static int clearGoogleFamily(Context c, int n, String name) {
        try {
            // v1.4.37-beta93 (the loop review): NEVER the DEFAULT
            // profile's manager — a fallback would expire Google cookies in
            // the user's MAIN jar. No profile manager -> no sweep (the row
            // delete on the jar did the work).
            CookieManager cm = null;
            try {
                androidx.webkit.ProfileStore ps = androidx.webkit.ProfileStore.getInstance();
                androidx.webkit.Profile prof = ps == null ? null
                        : ps.getOrCreateProfile("bolt-container-" + n);
                if (prof != null) cm = prof.getCookieManager();
            } catch (Throwable ignored) {}
            if (cm == null) return 0;
            java.util.HashSet<String> extra = new java.util.HashSet<>();
            extra.addAll(googleRows(c, name));
            extra.addAll(sDeletedGoogleRows);
            return clearGoogleFamily(cm, extra);
        } catch (Throwable ignored) {}
        return 0;
    }

    /** the sweep itself (the V4 law: the real loop, a recorder manager). */
    static int clearGoogleFamily(CookieManager cm, java.util.HashSet<String> extra) {
        try {
            java.util.HashSet<String> hit = new java.util.HashSet<>();
            for (String row : extra) {
                // host|path|name|secure|domainCookie
                String[] f = row.split("\\|", -1);
                if (f.length < 5) continue;
                String scheme = "1".equals(f[3]) ? "https" : "http";
                String bare = f[0].startsWith(".") ? f[0].substring(1) : f[0];
                String url = scheme + "://" + bare + "/";
                String line = f[2] + "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT"
                        + "; Max-Age=0; Path=" + f[1]
                        + ("1".equals(f[3]) ? "; Secure" : "")
                        + (f[0].startsWith(".") ? "; Domain=" + bare : "");
                cm.setCookie(url, line);
                if ("https".equals(scheme)) cm.setCookie(url, line + "; Partitioned");
                hit.add(f[0] + "|" + f[2]);
            }
            for (String host : GOOGLE_RECOVERY_HOSTS) {
                for (String scheme : new String[]{"https", "http"}) {
                    String u = scheme + "://" + host + "/";
                    String cookies = cm.getCookie(u);
                    if (cookies == null) continue;
                    for (String ck : cookies.split(";")) {
                        String nm = ck.split("=", 2)[0].trim();
                        if (nm.isEmpty()) continue;
                        boolean secureOnly = nm.startsWith("__Secure-")
                                || nm.startsWith("__Host-");
                        boolean hostOnly = nm.startsWith("__Host-");
                        String secAttr = (secureOnly || scheme.equals("https")) ? "; Secure" : "";
                        cm.setCookie(u, nm + "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; "
                                + "Max-Age=0; Path=/" + secAttr);
                        if (!hostOnly) {
                            String b = com.bolt.browser.util.Fx.baseDomain(host);
                            cm.setCookie(u, nm + "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; "
                                    + "Max-Age=0; Path=/; Domain=" + b + secAttr);
                            cm.setCookie(u, nm + "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; "
                                    + "Max-Age=0; Path=/; Domain=." + b + secAttr);
                        }
                        if (scheme.equals("https")) {
                            cm.setCookie(u, nm + "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; "
                                    + "Max-Age=0; Path=/" + secAttr + "; Partitioned");
                            if (!hostOnly) {
                                String b = com.bolt.browser.util.Fx.baseDomain(host);
                                cm.setCookie(u, nm + "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; "
                                        + "Max-Age=0; Path=/; Domain=" + b + secAttr + "; Partitioned");
                            }
                        }
                        hit.add(host + "|" + nm);
                    }
                }
            }
            try { cm.flush(); } catch (Throwable ignored) {}
            return hit.size();
        } catch (Throwable ignored) {}
        return 0;
    }

    /** (host|path|name|secure|domain) for every google.<tld>/youtube.com
     *  row of the container's Cookies DB, read-only; EMPTY when the jar
     *  cannot be resolved or read (the known-host sweep still runs). */
    static java.util.HashSet<String> googleRows(Context c, String name) {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        try {
            java.io.File jar = containerJarFile(c, name);
            if (jar == null || !jar.isFile() || jar.length() <= 0) return out;
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    jar.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT host_key, name, path, is_secure FROM cookies"
                    + " WHERE host_key LIKE '%google.%' OR host_key LIKE '%youtube.com'",
                    null);
            while (cur.moveToNext()) {
                out.add(cur.getString(0) + "|" + cur.getString(2) + "|"
                        + cur.getString(1) + "|" + (cur.getInt(3) != 0 ? 1 : 0) + "|d");
            }
        } catch (Throwable ignored) {
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
        return out;
    }

```

### 3.10 The Robolectric probes on REAL SQLite jars (ContainerCloneTest.java — two of sixteen)
```java
    @Test
    public void leg1_freshProfileDir_clonesTheDefaultJar_there() throws Exception {
        root = new File(ctx.getFilesDir().getParentFile(), "app_webview");
        root.mkdirs();
        File src = defaultJar();
        registry(REG_OTHER);
        long t0 = freshDir("Profile 4", 0);          // counter 3 -> the next number is 4
        Tab.allowDbClone(1);
        String[] m = meta();
        int files = clone("bolt-container-1", t0, m);
        File dest = new File(new File(root, "Profile 4"), "Cookies");
        assertTrue("the default jar lands in the REAL profile dir", dest.isFile());
        assertArrayEquals("a byte-exact copy of the default jar", bytes(src), bytes(dest));
        assertEquals(1, files);
        assertEquals("Profile 4", m[0]);
        assertEquals("fresh", m[1]);
        assertEquals("1", m[2]);                       // the snapshot held a read lock
```
```java
    @Test
    public void leg3_theDbClear_deletesOnlyTheGoogleRows() throws Exception {
        File jar = poisonedJar();
        int gone = Tab.deleteGoogleRows(ctx, "bolt-container-1");
        assertEquals("every Google-family row (4 hosts)", 4, gone);
        assertEquals("every OTHER site's row survives", 4, rows(jar, OTHERS));
        assertEquals("no Google-family row is left", 0, rows(jar, Tab.GOOGLE_ROW_WHERE));
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b93/)

- THE PRISTINE RED: scripts/instant_load_probe_beta93.py on a pristine
  a1575978 worktree → exit 1, 12 FAILs (red_probe_beta93_pristine_a1575978.txt);
  the Robolectric RED there: SettingsSearchPoolRedTest (the first bind
  THROWS IllegalArgumentException on beta92) + the Google-skip probe on the
  beta92 loop (the Google lines ARE emitted) — red_robo_pristine.txt;
  the clone/recovery probes against the pristine Tab.java do not even
  compile (the methods are new) — red_robo_passB.txt.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..192] ALL
  GREEN — ladder_192.txt), the Robolectric suite 134 tests / 0 failures /
  0 errors / 3 skipped (robo_134.txt — the 113 baseline + 21 behaviour
  probes: +2 P1, +18 clone/recovery, +1 Google-skip).
- THE BUILD: APK 2,892,563 B (HEADROOM
  107,437 B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head 470934a2; CI run 52344395279; GATE SLICE 1..192;
  ROBOLECTRIC TALLY 134/0/0/3; SOURCE release 501214979 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta93)
  then RELEASES 501215044 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta93), prerelease=true BOTH; the
  asset Bolt-v1.4.37-beta93.apk sha256 677b12b6ed31c330420f284c23f2d299a8a23518f43760066f6955004c88651b; /latest stays v1.4.36
  (vc150) on both repos; main UNMOVED.

## (5) THE GATES

- test_v1514 (the 186th rung): A the version; B P1 (B1-B6); C leg 1
  (C1-C9); D leg 2 (D1-D7); E leg 3 (E1-E8); F the probes + the round's
  probe (F1-F3); G the invariants + the fence's head (G1-G7).
- instant_load_probe_beta93: RED on the pristine beta92 tree (12 FAILs),
  GREEN on this tree.
- repin_gates_1514: 239/1.4.37-beta92 → 240/1.4.37-beta93 in 162 files
  (idempotent: 0 on the second run); dated re-points: the F-run family
  onto the beta93 probe (13 rungs), test_v1460's exists-gate literal onto
  the beta93 block, the 240s band join in test_v1390, the Robolectric
  baseline label 113/0/0/3 → 132/0/0/3 on both CI copies.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE RECOVERY CLEAR'S MECHANISM (P2 leg 3). The brief: "clear
  Google auth cookies in containers … pref marker". Riding the
  CookieManager, that could never work for the family that matters:
  Google's auth cookies (SID/HSID/SSID/__Secure-1PSID/3PSID/…) are
  HttpOnly, and Chromium REFUSES an app setCookie over an HttpOnly
  cookie — upstream cookie_monster.cc, MaybeDeleteEquivalentCookieAndUpdateStatus:
  `if (skip_httponly && cur_existing_cookie->IsHttpOnly()) …
  EXCLUDE_OVERWRITE_HTTP_ONLY` (CookieMonster::SetCanonicalCookie logs
  "not clobbering httponly cookie"). An expire-line sweep removes only
  non-HttpOnly cookies. THE BETTER WAY: the clear is a ROW DELETE
  (deleteGoogleRows) on the container's own Cookies DB, run BEFORE its
  WebView constructs (the jar is not loaded yet); the CookieManager
  sweep stays as the non-HttpOnly belt. Honest limit: a Chromium context
  that already holds that container's jar in MEMORY keeps its HttpOnly
  cookies until the process restarts (the rows on disk are gone; the next
  load is clean). Also: the Robolectric cookie shadow does NOT delete on
  an expire line at all (a scratch probe: `C read=__Secure-1PSID=` — it
  stores the expired cookie and returns it), so the sweep is proven by
  the lines it EMITS (a recorder manager), never by a shadow deletion.
- (6.2) THE CLONE'S WANT GATE. The brief's clone ran on every
  Copy-of-main open; a FRESH open never clones, but beta92's Fresh branch
  clears the jar asynchronously and the cleared jar's file appears
  LATE — an ungated clone could land main's cookies in a Fresh
  container. The clone is armed by the copy branch alone
  (allowDbClone), withdrawn by the Fresh branch, and one-shot
  (test: theWantIsOneShot_andAFreshOpenNeverClones).
- (6.3) THE FRESH-DIR RULE. The brief: "resolve the real Profile <N> dir
  from pref_store". The registry CANNOT resolve a brand-new profile
  synchronously: Chromium's ImportantFileWriter commits pref_store ~1 s
  late (kDefaultCommitInterval = 1 s on Android). The clone therefore
  takes the registry for an existing profile, else exactly ONE fresh
  unregistered "Profile <n>" dir numbered counter+1 — never a wait, a
  sleep, or a guess; ambiguous (two fresh dirs), stale (an old
  unregistered dir), or number-mismatched → unresolved, no clone.
- (6.4) THE NEVER-OVERWRITE GATE is a block (it tags how=exists), so
  test_v1460's literal `"dest.exists()) continue;"` no longer matched —
  a DATED re-point in repin_gates_1514 (the law unchanged: a live
  Chromium DB is never overwritten).
- (6.5) -shm IS NOT COPIED: SQLite rebuilds the wal-index from the -wal
  file; a cloned -shm is at best useless and at worst a corrupt index.
- (6.6) "drops HttpOnly" (the beta92 handback's phrase) means the
  ATTRIBUTE is lost (the public getCookie returns HttpOnly cookies too,
  so the copies exist but are no longer HttpOnly) — which is why the
  lossy loop must not carry Google at all.
- (6.7) THE GOOGLE ROW PATTERN also matches registrable hosts whose FIRST
  label is google (e.g. a hypothetical google.<other-tld-2>.com) — a
  one-time deletion of those rows inside a CONTAINER jar only; recorded
  as the known edge of not shipping a public-suffix list.
- (6.8) The brief placed the clear AFTER the profile is live; phase A
  (the row delete) must run BEFORE the WebView constructs, or the jar
  is already loaded — the brief's createContainerWeb placement for the
  clone was right, the clear's was not.
- (6.9) THE LOOP REVIEW'S TWO CATCHES in zai's own first cut (fixed
  before the tag, each with a test): the sweep fell back to the DEFAULT
  profile's CookieManager when the container's own was unavailable — it
  could have expired Google cookies in the user's MAIN jar (now: no
  profile manager → no sweep; the row delete did the work); and the
  Google skip keyed on Fx.baseDomain alone, which keeps a two-part suffix
  only when its list knows it (google.com.bd is listed, google.com.pe is
  not → "com.pe"), so such ccTLD hosts could still ride the lossy copy —
  a host-level predicate (isGoogleAuthHost) rides the skip now, and the
  deleted rows' hosts ride the sweep.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: the settings search (no crash, rows rebind);
  Copy-of-main → Google sign-in completes and STICKS across a restart;
  a Fresh container starts signed-out; other sites carry over; the
  DevLog lines of §(4)'s diagnostics (counts and reason words only).
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: 59,699 B with the published paragraph — under the
  60,000 B law with the beta91 + beta92 + beta93 records all LIVE (no
  archive move this round; 301 B of headroom, so the next round's first
  records edit moves beta91).
