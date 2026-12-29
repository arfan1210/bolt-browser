# HANDBACK — v1.4.37-beta94 (Round 4 HOTFIX 3: THE FAITHFUL DB-CLONE REFRESH)

versionCode 241 / "1.4.37-beta94" on wip/v1437 (main UNMOVED). Base = the
beta93 head 81e22996. Written by zai (the HANDS) for Qwen (the BRAIN):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE FAITHFUL DB-CLONE REFRESH | DONE + probes; the device RED→GREEN is the owner's run | ContainerCloneTest 14/14 on REAL SQLite jars (a stale dest replaced byte-exact + marked; a sibling with a live WebView refused, unmarked; no want → untouched; -wal/-journal/-shm deleted) |
| P2a The Google skip is deleted (the fallback carries Google) | DONE + probes | ContainerCookieJarTest `lossyFallbackCarriesGoogle_andEveryOtherSite` |
| P2b The recovery clear + predicates deleted | DONE | `theRetiredBeta93MachineryIsGone` (reflection pin) |
| P2c The lossy copy skipped when the DB clone carried | DONE (static pins C4–C6) | the seed line byte-exact; `container seed skip=db-clone` |
| P3 THE READBACK DIAG | DONE + probes | `theReadbackDi_countsNames_onlyAndRidesOneLine` (the exact line) |
| FINAL GATE test_v1515 | GREEN, wired after test_v1514 | sections A-F |
| The fence (seed-once / retry / await / ban / the beta93 search fix) | UNTOUCHED | test_v1515 E3/E4 + test_v1513 D1-D7 |

## (2) THE FIELD-RECONCILIATION (the beta93 review → this round)

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| An existing Copy-of-main container carries no Google and a mangled chess.com | FIXED by design + probes; the device RED→GREEN is the owner's run | beta93's never-overwrite gate kept the mangled jar forever; the one-time refresh replaces it with main's faithful jar (`leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive`). |
| The cookie count fell 775→452→300-600 | EXPLAINED + FIXED | the lossy copy's (name, base) dedup + attribute guessing over the jar — it now never runs over a carried clone; the faithful clone keeps every row. |
| Never overwrite a live DB | KEPT | `leg1_aSiblingWithALiveWebView_neverOverwrites`: how=exists-live, bytes untouched, unmarked. |
| Fresh stays clean | KEPT | no want → how=nowant; `withdrawDbClone` drops the carried flag. |
| Other sites still carry | KEPT | the fallback is complete (Google + youtube + the example site). |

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

### 3.1 P1 — createContainerWeb (Tab.java): register → the clone (a brand-new dest OR the one-time refresh) → BoltWeb; a carried clone is recorded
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
            if (files > 0) markDbCloneCarried(n);
            if (files > 0 || "refresh".equals(sCloneMeta[1])
                    || "exists-live".equals(sCloneMeta[1])) {
                com.bolt.browser.util.Diag.log(c, "container clone=db files=" + files
                        + " dir=" + sCloneMeta[0] + " how=" + sCloneMeta[1]
                        + " lock=" + sCloneMeta[2]);
            }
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

### 3.2 P1 — the want's two doors + the carried-clone flag (Tab.java)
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
        synchronized (DB_CLONED) { DB_CLONED.remove(Integer.valueOf(n)); }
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

### 3.3 P1 — the clone: the exists gate → refreshRefusal → the sibling delete → the snapshot → the marker; the refresh gate itself (Tab.java)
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
                java.io.File destRoot = new java.io.File(root, rel);
                java.io.File dest = new java.io.File(destRoot, "Cookies");
                if (dest.exists()) {
                    // NEVER overwrite a live DB. A STALE one (a container
                    // jar an earlier version's lossy copy left mangled)
                    // refreshes ONCE per container, this version only, and
                    // only when no sibling tab of this container holds a
                    // live WebView (the DB is not open in this process).
                    String refusal = refreshRefusal(c, n, dest);
                    if (refusal != null) {
                        meta[1] = refusal;
                        return 0;
                    }
                    for (String t : new String[]{"", "-wal", "-journal", "-shm"}) {
                        try { new java.io.File(destRoot, "Cookies" + t).delete(); }
                        catch (Throwable ignored) {}
                    }
                    how = "refresh";
                }
                meta[1] = how;
                if (!destRoot.isDirectory()) {
                    try { destRoot.mkdirs(); } catch (Throwable ignored) {}
                }
                if (!destRoot.isDirectory()) return 0;
                if (!copyCookieSnapshot(src, destRoot, meta)) return 0;
                if ("refresh".equals(how)) markDbRefresh(c, n);
                return countFiles(destRoot);
            }
            meta[1] = "no-source";
            return 0;
        } catch (Throwable t) {
            meta[1] = "threw";
            return 0;
        }
    }

    /** v1.4.37-beta94 (P1) — THE ONE-TIME DB REFRESH's gate. Returns the
     *  refusal word ("exists-live": a sibling tab of this container holds a
     *  live WebView, the DB is open; "exists": this container was already
     *  refreshed by this version), or null when the refresh may run. The
     *  marker rides the app prefs, so it survives restarts. */
    static final String DB_REFRESH_MARKER = "ctrDbRefresh241";

    static String refreshRefusal(Context c, int n, java.io.File dest) {
        try {
            if (containerSiblingLive(c, n)) return "exists-live";
            com.bolt.browser.util.Prefs prefs = com.bolt.browser.util.Prefs.get(c);
            String done = prefs.s(DB_REFRESH_MARKER, "");
            if (done != null && done.contains("|" + n + "|")) return "exists";
        } catch (Throwable ignored) {}
        return null;
    }

    /** any OTHER tab of container [n] with a live WebView? (the tab being
     *  built has web == null while its web is being constructed). */
    static boolean containerSiblingLive(Context c, int n) {
        try {
            if (n <= 0) return false;
            java.util.List<Tab> tabs = TabManager.get(c).tabs;
            synchronized (tabs) {
                for (Tab t : tabs) {
                    if (t != null && t.profileId == n && t.web != null) return true;
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    static void markDbRefresh(Context c, int n) {
        try {
            com.bolt.browser.util.Prefs prefs = com.bolt.browser.util.Prefs.get(c);
            String done = prefs.s(DB_REFRESH_MARKER, "");
            if (done == null) done = "";
            String mark = "|" + n + "|";
            if (!done.contains(mark)) prefs.set(DB_REFRESH_MARKER, done + mark);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta94 (P2c) — THE DB-CLONE CARRIED: the construction that
     *  just copied main's jar into the container reports it HERE; the
     *  lossy-copy call site then skips the lossy copy and resolves the seed
     *  (a guessed-attribute copy over a faithful jar is the clobber the
     *  owner's falling cookie count named). A Fresh open withdraws it. */
    private static final java.util.HashSet<Integer> DB_CLONED = new java.util.HashSet<>();

    public static void markDbCloneCarried(int n) {
        synchronized (DB_CLONED) { DB_CLONED.add(n); }
    }

    public static boolean dbCloneCarried(int n) {
        synchronized (DB_CLONED) { return DB_CLONED.contains(n); }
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
     *  nothing to overwrite (a refresh deletes the dest's old
     *  Cookies/-wal/-journal/-shm BEFORE this runs — beta94). The -shm
     *  index is never copied. */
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

### 3.4 P2a — the copy loop head (BrowserActivity.copyCookiesToJar): the Google skip is gone, the tally is two legs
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
```

### 3.5 P2c — the lossy call site (BrowserActivity.openContainerTab): a carried clone skips the lossy copy
```java
            // v1.4.37-beta94 (P2c) — THE FAITHFUL CLONE CARRIED: main's jar
            // landed file-level in the container (every cookie, every
            // attribute). No lossy copy rides over it (the guessed-attribute
            // rewrite was the clobber the falling cookie count named); the
            // seed resolves DONE + the latch counts down. The lossy copy runs
            // ONLY when the DB clone did not carry (no source / unresolved
            // dir / a live sibling / a fresh open) — and it is COMPLETE.
            if (copyMain && com.bolt.browser.core.Tab.dbCloneCarried(n)) {
                if (seedState(n) == SEED_PENDING) seedSet(n, SEED_DONE);
                seedCountdown(n);
                try {
                    com.bolt.browser.util.Diag.log(this, "container seed skip=db-clone");
                } catch (Throwable ignored) {}
                containerJarReadback(n, "db-clone");
            } else if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);
```

### 3.6 P3 — the readback diag (BrowserActivity.java)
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

### 3.7 The probes — the refresh (ContainerCloneTest.java)
```java
    @Test
    public void leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive() throws Exception {
        File live = staleDest();
        byte[] stale = bytes(live);
        File src = new File(new File(root, "Default"), "Cookies");
        Tab.allowDbClone(1);
        String[] m = meta();
        int files = clone("bolt-container-1", 0L, m);
        assertEquals("main's jar replaced the stale one", 1, files);
        assertEquals("refresh", m[1]);
        assertArrayEquals("the dest is now main's jar, byte-exact", bytes(src), bytes(live));
        assertEquals("main's 3 rows, not the stale 7", 3, rows(live, "1=1"));
        assertTrue("the marker names the container", marker().contains("|1|"));
        // the SECOND copy-open: handled once — the dest is left alone
        byte[] fresh = bytes(live);
        Tab.allowDbClone(1);
        String[] m2 = meta();
        assertEquals(0, clone("bolt-container-1", 0L, m2));
        assertEquals("exists", m2[1]);
        assertArrayEquals(fresh, bytes(live));
        assertEquals("the stale 7-row jar was replaced", 3, rows(live, "1=1"));
```
```java
    @Test
    public void leg1_aSiblingWithALiveWebView_neverOverwrites() throws Exception {
        File live = staleDest();
        byte[] before = bytes(live);
        Tab t = new Tab();
        t.profileId = 1;
        t.web = new android.webkit.WebView(ctx);
        TabManager.get(ctx).tabs.add(t);
        try {
            assertTrue(Tab.containerSiblingLive(ctx, 1));
            Tab.allowDbClone(1);
            String[] m = meta();
            assertEquals(0, clone("bolt-container-1", 0L, m));
            assertEquals("exists-live", m[1]);
            assertArrayEquals("a LIVE Chromium's DB is never overwritten", before, bytes(live));
            assertEquals("never marked — it retries when the sibling is gone", "", marker());
            // the sibling dies: the refresh may run
            TabManager.get(ctx).tabs.remove(t);
            assertFalse(Tab.containerSiblingLive(ctx, 1));
            Tab.allowDbClone(1);
            assertEquals(1, clone("bolt-container-1", 0L, meta()));
            assertTrue(marker().contains("|1|"));
        } finally {
            TabManager.get(ctx).tabs.remove(t);
```

### 3.8 The probes — the complete fallback + the readback line (ContainerCookieJarTest.java)
```java
    /** v1.4.37-beta94 (P2a) — THE LOSSY FALLBACK IS COMPLETE: the beta93
     *  Google skip is retired; when the faithful DB clone did not carry,
     *  this loop carries EVERY visited site's cookies — Google too. */
    @Test
    public void lossyFallbackCarriesGoogle_andEveryOtherSite() throws Exception {
        CookieManager src = CookieManager.getInstance();
        src.setAcceptCookie(true);
        src.setCookie("https://accounts.google.com/", "__Secure-1PSID=g; Secure; HttpOnly");
        src.setCookie("https://accounts.google.com/", "SID=g; Secure; HttpOnly");
        src.setCookie("https://www.youtube.com/", "LOGIN_INFO=y; Secure; HttpOnly");
        src.setCookie("https://accounts.example.com/",
                "SID=e; Domain=example.com; Path=/; Secure; HttpOnly");
        Rec dst = new Rec();
        HashSet<String> hosts = new HashSet<>(java.util.Arrays.asList(
                "accounts.google.com", "www.youtube.com", "accounts.example.com"));
        int copied = a.copyCookiesToJar(dst, hosts);
        List<String> names = new ArrayList<>();
        for (String l : dst.lines) names.add(name(l));
        assertTrue("Google's auth names ride the fallback: " + dst.lines,
                names.contains("__Secure-1PSID") && names.contains("SID"));
        assertTrue("youtube rides the fallback", names.contains("LOGIN_INFO"));
        assertEquals("the other site keeps its carryover",
                1, named(dst.lines, "SID").stream()
                        .filter(l -> attr(l).startsWith("SID=e")).count());
        assertEquals("the return value counts the emitted lines", dst.lines.size(), copied);
        int[] tally = a.containerCopyAttrs.get();
        assertEquals("every line rode a counted leg", copied, tally[0] + tally[1]);
```
```java
    /** v1.4.37-beta94 (P3) — THE READBACK DIAG: three fixed hosts, NAME
     *  counts only; the one line names the seed's lane. */
    @Test
    public void theReadbackDi_countsNames_onlyAndRidesOneLine() throws Exception {
        Rec cm = new Rec();
        cm.jar.put("https://www.google.com/", "__Secure-1PSID=g; SID=s; HSID=h");
        cm.jar.put("https://accounts.google.com/", "__Secure-1PSID=g; SID=s");
        cm.jar.put("https://www.chess.com/", "session=c; cf_clearance=x; _cfuvid=u; ");
        String line = com.bolt.browser.ui.BrowserActivity.readbackCounts(cm, "db-clone");
        assertEquals("the one line that rides the DevLog (counts only)", 
                "container jar readback google=3 accounts=2 chess=3 via=db-clone", line);
        assertEquals("an empty jar reads all zeros",
                "container jar readback google=0 accounts=0 chess=0 via=lossy",
                com.bolt.browser.ui.BrowserActivity.readbackCounts(new Rec(), "lossy"));
        assertEquals("a name-less token is not a cookie", 1,
                com.bolt.browser.ui.BrowserActivity.countNames("a=1;; =2; ;b"));
        assertEquals(0, com.bolt.browser.ui.BrowserActivity.countNames(null));
        assertEquals(0, com.bolt.browser.ui.BrowserActivity.countNames(""));
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b94/)

- THE PRISTINE RED: scripts/instant_load_probe_beta94.py on a pristine
  81e22996 worktree → exit 1, 10 FAILs (red_probe_beta94_pristine_81e22996.txt);
  the Robolectric RED there: the complete-fallback probe on the beta93
  lossy loop FAILS (gradle exit 1, the one selected test — red_robo_pristine.txt)
  and the beta94 clone probes do not even compile against the beta93 Tab.java
  (refreshRefusal / DB_CLONED do not exist — red_robo_pristine_compile.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..193]
  ALL GREEN — ladder_final.txt), the Robolectric suite 131/0/0/3
  (robo_131.txt — the beta93 134 − 4 retired recovery/predicate probes,
  the skip probe replaced by two (fallback + readback): 131).
- THE BUILD: APK 2,876,175 B (HEADROOM
  123,825 B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head 09acf156; CI run 52442056748; SOURCE release 501831300
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta94) then RELEASES 501831339 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta94),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta94.apk sha256
  4522d73f87c529b40a4a2f0938c70b1b84d998a38e80f5cfa69a239b4dddddd5 (md5 9bc379a1de91bdc44ac3c23243b331c5); /latest stays v1.4.36 (vc150) on both repos; main UNMOVED.

## (5) THE GATES

- test_v1515 (the 187th rung): A the version; B P1 (B1-B11); C P2
  (C1-C8); D P3 (D1-D3); E the probes + the fence (E1-E5); F the
  invariants (F1-F5).
- instant_load_probe_beta94: RED on the pristine beta93 tree, GREEN on
  this tree.
- repin_gates_1515: 240/1.4.37-beta93 → 241/1.4.37-beta94 in 162 files
  (idempotent: 0 on the second run); dated re-points: the F-run family
  onto the beta94 probe (14 rungs), test_v1460's exists-gate literal onto
  the refresh gate, test_v1514's retired skip/recovery pins onto ABSENCE
  pins (never green-vacuous), the Robolectric baseline label on both CI
  copies.
- MAINTAINER.md: the beta91 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order — the file stood at 59,699 B); the beta94 record
  rides live.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE REFRESH CANNOT TELL MANGLED FROM FINE. beta91's law ("a
  seeded container NEVER re-clones — the clobber the owner named is
  dead") is suspended ONCE by this version: EVERY existing container's
  own session is replaced by main's jar at its next Copy-of-main open,
  including a container that deliberately held a different account. The
  brief orders exactly this (marker ctrDbRefresh241, once per container);
  the consequence is recorded here so the owner decides it knowingly. The
  alternative the hands considered and did NOT take: refreshing only
  containers the lossy copy seeded (a "seeded by lossy" marker) — beta93
  wrote no such marker, so the mangled containers cannot be named; a
  rule that refreshed none of them would fix nothing.
- (6.2) THE SIBLING CHECK IS A NECESSARY, NOT A SUFFICIENT, LIVENESS
  TEST. Chromium destroys a profile's BrowserContext asynchronously after
  its last WebView dies; a Copy-open in that window sees no live sibling
  while the context still holds the jar (and its final flush may still
  land). The refresh copies under main's read lock (lock=1) but the
  DEST is unguarded. Honest limit: the owner's DevLog line
  (`how=refresh lock=<0|1>`) and the readback (`via=db-clone`) name it if
  the copy landed stale.
- (6.3) THE READBACK IS SYNCHRONOUS ON A BACKGROUND THREAD. The brief
  asked for the profile CookieManager's getCookie; CookieManager has NO
  async getCookie (only setCookie takes a callback), so the profile
  manager resolves on the UI thread (ProfileStore is a UI-thread API)
  and the three reads run on a background thread — never a UI-thread
  block on the store load. The line is written logSync (it must survive
  the process).
- (6.4) THE DEAD METHODS ARE DELETED, NOT LEFT. The brief allowed either;
  a dead Google-only wipe is a loaded footgun in a file the next round
  edits — deleted (the row delete, the expire-line sweep, the jar reader
  and the Google predicates), and a
  reflection pin (`theRetiredBeta93MachineryIsGone`) keeps them gone.
- (6.5) THE SEED MACHINE IS NOT TOUCHED — EXCEPT THE BRIEF'S OWN LINE.
  The lossy call site is the seed machine's tail; P2c's skip resolves the
  seed DONE + counts the latch (the bounded await proceeds). The pinned
  beta91 seed line is byte-exact (`} else if (copyMain && seedState(n) ==
  SEED_PENDING) cloneMainCookiesIntoContainer(n);` contains it).
- (6.6) THE FIXED-KEY CLAIM IS THE BRAIN'S, NOT VERIFIED HERE. zai did
  not re-read posix_key_provider.cc this round; the fixed "peanuts" key
  matches zai's own beta93 note (PosixKeyProvider::GetKey returns a fixed
  hardcoded v10 key). The device's readback line is the proof.
- (6.7) test_v1514's RETIRED PINS: the beta93 rung pinned the Google skip
  and the recovery clear as laws; leaving them green would have been
  green-vacuous. They are dated re-points onto absence pins.
- (6.8) A COSMETIC LEFTOVER the hands did NOT touch: a Copy-open of a
  jar-on-disk container still toasts "Container N — keeping its existing
  logins" (the seed gate's own wording) while the refresh replaces that
  jar with main's. The next toast ("copying logins, isolated from main")
  follows at once; the seed machine is fenced.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: the existing container's Copy-open — the
  DevLog's `how=refresh`, `skip=db-clone`, and the readback line with
  google/accounts/chess counts > 0; Google AND chess.com signed in with
  no re-sign-in, and still signed in after a restart; a Fresh container
  clean; other sites carry.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: the live file carries beta92 + beta93 + beta94 under
  the 60,000 B law with the published paragraph in (no further move
  this round; the next round's first records edit moves beta92).
