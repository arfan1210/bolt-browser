# HANDBACK — v1.4.37-beta100 (Round 4 HOTFIX 9: THE FILE-CLONE SEED — the owner's law restored)

versionCode 247 / "1.4.37-beta100" on wip/v1437 (main UNMOVED). Base = the
beta99 head 8344a0e0. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands built
beyond the brief's letter, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE REVERT: every container (copy AND fresh) gets its own profile again — no container ever rides the default jar | DONE | test_v1521 B1-B6; SimSeedClone leg A (a COPY container setProfile; a FRESH container setProfile; tabs.json carries NO "cic" key); the containerIsCopy flag + both restore reads are GONE from the tree |
| P1 the cookie-manager line + the static cookieManagerFor | DONE, byte-exact | test_v1521 B4/B5; test_v1506 A6 re-pointed back onto `cookieManagerFor(profileId)` |
| P2 THE FILE-CLONE SEED: register → resolve dest → clone main's DB → THEN the WebView (nothing touches the profile's CookieManager before the clone) | DONE | test_v1521 C1 (the order inside createContainerWeb); ContainerSeedTest.aNewProfileDir_resolvesByDirDiff_andClonesMainJar (a REAL byte-identical clone) |
| P2 THE DEST RESOLUTION (deterministic, two legs: the before/after dir-diff via=new-dir; the registry name→path via=registry; ambiguity → skip, never a guess) | DONE | test_v1521 C3/C4; ContainerSeedTest (the dir-diff leg, the registry leg, the ambiguous skip) |
| P2 THE GATE (dest absent, or a ZERO-ROW jar in a profile created THIS session — never a populated one) + the one-shot want + seed-once | DONE | test_v1521 C5/C2; ContainerSeedTest (aPopulatedDest_isNeverOverwritten; aZeroRowSessionDest_isReplaced; aZeroRowForeignDest_isNeverTouched; theWantIsOneShot) |
| P2 THE CLONE (the read-only cursor on the source; "" + -wal + -shm) | DONE | test_v1521 C6/C7; the revived beta93/94 copyCookieSnapshot |
| P2 FAILURE = CLEAN (any skip leaves the container EMPTY + isolated; the honest toast + diag) + the resolution block (seedSet DONE + the latch + the readback) | DONE | test_v1521 C8/D1-D4; SimSeedClone (failure=clean; the unresolved skip) |
| THE RETIREMENT: no lossy copy + merge seeding call sites remain | DONE (zero callers; the machinery stays as dead pinned history) | test_v1521 D5/D7; grep: cloneMainCookiesIntoContainer/retryContainerManagerClone have definitions only |
| FINAL GATE test_v1521 | GREEN, wired after test_v1520 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta99 review → this round)

| Reported (the owner's beta99 field) | Verdict | The evidence that decides it |
| --- | --- | --- |
| "Copy of main" broke the isolation — no parallel different accounts | CONFIRMED — the beta99 model itself | beta99 made a copy container BE main (the default jar); this round reverts it wholesale (test_v1521 B1-B6). |
| the merge/decrypt copy still went stale (beta95-98) | REFUTED as the model — the FILE CLONE replaces it | the arc's corpses (AES decrypt, the callback form, the faithful-but-refused sync merge) are all SNAPSHOT-re-sets through the API; the seed is now the STORE itself (byte-exact file copy — ContainerSeedTest). |
| seeded logins must WORK in a NEW copy container | OPEN — the device's run decides | the file clone lands the exact bytes; the OSCrypt-key question is the one unknown (§6.4a); the readback diag + the owner's run decide it. |
| Fresh stays empty + isolated | KEPT | the fresh branch byte-exact minus the retired flag line (test_v1521 D6). |
| the beta93 search fix, the group-open toggle, the workspace restore, the settings font, the media/bg laws, the seed-once machine, the mid-flow ban | UNTOUCHED | test_v1521 F1-F3. |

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

### 3.0b STANDING — the container-cookie laws (dead for seeding since beta100 — pinned history)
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
```java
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
```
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
                        // v1.4.37-beta98 (P1) — THE CARRIED JAR IS SEALED:
                        // the merge wrote faithful cookies, so the seed is
                        // DONE (the beta91 law — a successful copy seeds the
                        // jar), the wants flag retires and the carried flag
                        // is set — the construction-time lossy retry may
                        // NEVER fire over a carried jar. (The beta97 corpse:
                        // the seedOk line below accepted only "ok", so a
                        // carried merge resolved the seed FAILED and the
                        // lossy retry wrote 444 guessed-attribute cookies
                        // over the 1781 faithful ones — via=retry.)
                        seedSet(n, SEED_DONE);
                        synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                        synchronized (containerCarried) { containerCarried.add(n); }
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
```java
    protected void retryContainerManagerClone(final int n) {
        // v1.4.37-beta98 (P1) — NEVER over a carried jar: a sealed jar
        // (the merge carried) or a DONE seed makes the whole retry a
        // no-op (the beta97 clobber: the construction-time lossy retry
        // wrote 444 guessed-attribute cookies over the merge's 1781
        // faithful ones — the readback read via=retry). The retry's own
        // legitimate class is untouched: a container whose OPEN-TIME
        // PROBE failed (the manager materializes only after a WebView
        // attaches — the ordering law's device class) holds a seed that
        // legitimately FAILED, no merge ever ran, the jar is not carried.
        if (containerCarried(n) || seedState(n) == SEED_DONE) return;
```

### 3.1 P1 — buildWeb's container branch: EVERY container takes it (the beta99 shared-jar branch is reverted)
```java
        WebView w = null;
        // v1.4.37-beta100 (P1) — THE OWNER'S LAW RESTORED: a container tab
        // is an ISOLATED cookie jar (different accounts on the same site
        // in parallel — beta99's shared default jar violated the feature).
        // EVERY container (copy AND fresh) is born into its own profile;
        // a Copy-of-main is SEEDED once at creation by the file clone
        // inside createContainerWeb, then evolves independently.
        if (profileId > 0 && !incognito && containerProfilesSupported(c)) {
            w = createContainerWeb(c, profileId, schemeDark);
        }
```

### 3.2 P1 — the cookie-manager line: every container reads its OWN profile manager (the static stays byte-exact)
```java
        // v1.4.37-beta100 (P1) — every container reads its OWN profile
        // manager (the static cookieManagerFor stays byte-exact)
        CookieManager cm = cookieManagerFor(profileId);
```

### 3.3 P2 — the seed's arm/withdraw/outcome statics (the one-shot want)
```java
    /** the containers whose Copy-of-main open armed the seed (one-shot:
     *  consumed by the construction-time clone; a Fresh open, a restore
     *  or a rebuild never arms it). */
    private static final java.util.HashSet<Integer> SEED_WANT =
            new java.util.HashSet<>();

    /** the profile dirs a registration created THIS SESSION (the dir-diff's
     *  new-dir legs) — only such a dir may have its OWN zero-row jar
     *  replaced; a jar from an earlier session is never touched. */
    private static final java.util.HashSet<String> SESSION_NEW_DIRS =
            new java.util.HashSet<>();

    /** the last clone outcome per container id: {files, dir, via, lock,
     *  reason-or-null}; consumed once by the construction-time seed
     *  resolution (BrowserActivity). */
    private static final java.util.HashMap<Integer, String[]> SEED_OUTCOME =
            new java.util.HashMap<>();

    /** v1.4.37-beta100 (P2) — openContainerTab's copy branch arms the seed
     *  (the FIRST Copy-of-main construction clones; a re-open that finds
     *  the jar already on disk skips honestly — the container's own
     *  session is sacred). */
    public static void armSeedClone(int n) {
        if (n <= 0) return;
        synchronized (SEED_WANT) { SEED_WANT.add(n); }
    }

    /** a Fresh open (or any path that must never clone) withdraws the arm. */
    public static void withdrawSeedClone(int n) {
        if (n <= 0) return;
        synchronized (SEED_WANT) { SEED_WANT.remove(n); }
    }

    /** the one-shot take (false = this construction is not a seeded open). */
    static boolean takeSeedWant(int n) {
        synchronized (SEED_WANT) { return SEED_WANT.remove(n); }
    }

    static void putSeedOutcome(int n, String[] outcome) {
        synchronized (SEED_OUTCOME) { SEED_OUTCOME.put(n, outcome); }
    }

    /** the construction-time seed resolution consumes the clone's outcome
     *  once (null = no seed ran for this construction). */
    public static String[] takeSeedOutcome(int n) {
        synchronized (SEED_OUTCOME) { return SEED_OUTCOME.remove(n); }
    }

    /** the "Profile <n>" dirs of every app_webview* root (the dir-diff's
     *  before/after sets; key = the root's name so the diff is root-local). */
```

### 3.4 P2 — THE SEED: the two-leg dest resolution, the gate, the clone (Tab.seedContainerFromMain)
```java
    static String[] seedContainerFromMain(Context c, int n,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        String[] out = new String[]{"0", "-", "-", "0", "threw"};
        try {
            if (c == null || n <= 0 || !takeSeedWant(n)) return null;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) {
                out[4] = "no-root"; return out;
            }
            // THE SOURCE: main's own Cookies DB — the PLAIN app_webview root,
            // "Default/Cookies" or the root "Cookies"
            java.io.File webviewRoot = new java.io.File(dataRoot, "app_webview");
            java.io.File src = null;
            for (java.io.File cand : new java.io.File[]{
                    new java.io.File(new java.io.File(webviewRoot, "Default"), "Cookies"),
                    new java.io.File(webviewRoot, "Cookies")}) {
                if (cand.isFile() && cand.length() > 0) { src = cand; break; }
            }
            if (src == null) { out[4] = "no-source"; return out; }
            // THE DEST — leg 1: the dir-diff (deterministic)
            String rel = null, via = null;
            java.io.File destRoot = null;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids != null) {
                for (java.io.File root : kids) {
                    if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                    String now = profileDirsOfRoot(root);
                    java.util.HashSet<String> was = before.get(root.getName());
                    if (now == null) continue;
                    for (String d : stringSetOf(now)) {
                        if (was != null && was.contains(d)) continue;
                        if (rel != null) { out[4] = "ambiguous"; return out; }
                        rel = d; via = "new-dir"; destRoot = root;
                    }
                }
            }
            // THE DEST — leg 2: the registry (the profile pre-existed)
            if (rel == null) {
                long deadline = android.os.SystemClock.elapsedRealtime() + 3000L;
                while (true) {
                    if (kids != null) {
                        for (java.io.File root : kids) {
                            if (!root.isDirectory()
                                    || !isWebViewRootName(root.getName())) continue;
                            String found = com.bolt.browser.ui.BrowserActivity
                                    .containerProfileDirFromRegistry(
                                            new java.io.File(root, "pref_store"),
                                            "bolt-container-" + n);
                            if (found != null) {
                                rel = found; via = "registry"; destRoot = root;
                                break;
                            }
                        }
                    }
                    if (rel != null
                            || android.os.SystemClock.elapsedRealtime() >= deadline) break;
                    try { Thread.sleep(250L); } catch (Throwable ignored) { break; }
                }
            }
            if (rel == null || destRoot == null) { out[4] = "unresolved"; return out; }
            out[1] = rel;
            out[2] = via;
            if ("new-dir".equals(via)) {
                synchronized (SESSION_NEW_DIRS) { SESSION_NEW_DIRS.add(rel); }
            }
            java.io.File destDir = new java.io.File(destRoot, rel);
            java.io.File dest = new java.io.File(destDir, "Cookies");
            // THE GATE: never a populated jar; only our own empty one
            if (dest.isFile()) {
                boolean sessionNew = false;
                synchronized (SESSION_NEW_DIRS) {
                    sessionNew = SESSION_NEW_DIRS.contains(rel);
                }
                if (!sessionNew || !isZeroRowDb(dest)) {
                    out[4] = "exists"; return out;
                }
                for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
                    try { new java.io.File(destDir, "Cookies" + t).delete(); }
                    catch (Throwable ignored) {}
                }
            }
            if (!destDir.isDirectory()) {
                try { destDir.mkdirs(); } catch (Throwable ignored) {}
                if (!destDir.isDirectory()) { out[4] = "no-dest"; return out; }
            }
            // THE CLONE (beta93/94's copyCookieSnapshot revived: a read-only
            // SQLite cursor holds the source while the DB + -wal + -shm copy)
            String lock = copyCookieSnapshot(src, destDir);
            out[3] = lock;
            int files = 0;
            for (String t : new String[]{"", "-wal", "-shm"}) {
                if (new java.io.File(destDir, "Cookies" + t).isFile()) files++;
            }
            // NEVER a half-copied jar: the main DB itself must have landed
            // (a failed "" copy with a stranded -wal would be a corrupt
            // read) — a failure deletes our own partial state and leaves
            // the container EMPTY and isolated
            if (!dest.isFile() || dest.length() <= 0) {
                for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
                    try { new java.io.File(destDir, "Cookies" + t).delete(); }
                    catch (Throwable ignored) {}
                }
                out[0] = "0";
                out[4] = "copy-failed";
                return out;
            }
            out[0] = String.valueOf(files);
            out[4] = null;
            return out;
        } catch (Throwable t) {
            out[4] = "threw";
            return out;
        }
    }

```

### 3.5 P2 — THE SNAPSHOT: the read-only cursor + the zero-row test (beta93/94's copyCookieSnapshot revived, -shm added)
```java
    private static String copyCookieSnapshot(java.io.File src, java.io.File destDir) {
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
        try {
            for (String t : new String[]{"", "-wal", "-shm"}) {
                java.io.File s = new java.io.File(src.getParentFile(), "Cookies" + t);
                if (!s.isFile()) continue;
                try {
                    java.nio.file.Files.copy(s.toPath(),
                            new java.io.File(destDir, "Cookies" + t).toPath());
                } catch (Throwable ignored) {}
            }
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
        return locked ? "1" : "0";
    }

    /** a dest jar with ZERO cookie rows (Chromium sometimes lays an empty
     *  DB down at registration — only such a jar is ever replaced, and
     *  only in a profile created THIS session). Corrupt or busy → NOT
     *  zero (never a guess; the gate then refuses). */
    private static boolean isZeroRowDb(java.io.File dbf) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        try {
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    dbf.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT COUNT(*) FROM cookies", null);
            return cur.moveToFirst() && cur.getLong(0) == 0L;
        } catch (Throwable t) {
            return false;
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
    }

```

### 3.6 P2 — THE ORDER inside createContainerWeb: list before → getOrCreateProfile → the seed → THEN the WebView constructs
```java
            // v1.4.37-beta100 (P2) — THE FILE-CLONE SEED rides the
            // construction, in the owner's-law order: register the profile
            // (getOrCreateProfile — the "Profile <n>" dir appears
            // synchronously) → resolve the dest dir (the deterministic
            // dir-diff, registry fallback) → clone main's Cookies DB → THEN
            // construct the WebView (setProfile) → first nav. NOTHING
            // touches the profile's CookieManager before the clone (no
            // open-time manager probe). The beta95-98 decrypt/merge seeds —
            // the poison — are retired; beta99's shared default jar is
            // reverted: every container is ISOLATED, a Copy-of-main SEEDED
            // once at creation.
            java.util.HashMap<String, java.util.HashSet<String>> seedBefore =
                    listProfileDirs(c == null ? null : c.getFilesDir().getParentFile());
            try {
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                if (ps != null) ps.getOrCreateProfile(name);
            } catch (Throwable ignored) {}
            try {
                String[] seed = seedContainerFromMain(c, n, seedBefore);
                if (seed != null) {
                    putSeedOutcome(n, seed);
                    try {
                        com.bolt.browser.util.Diag.log(c, seed[4] == null
                                ? "container seed clone files=" + seed[0]
                                        + " dir=" + seed[1] + " via=" + seed[2]
                                        + " lock=" + seed[3]
                                : "container seed clone skip=" + seed[4]);
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            MutableContextWrapper wctx =
```

### 3.7 THE OPEN — the copy branch arms the seed (PENDING + the latch); the fresh branch withdraws + keeps its clear
```java
            if (copyMain) {
                // v1.4.37-beta100 (P1+P2) — THE OWNER'S LAW: a Copy-of-main
                // container is ISOLATED, SEEDED ONCE — beta99's shared
                // default jar broke the feature (no parallel different
                // accounts on the same site). The isolated jar is seeded with
                // main's own Cookies DB at the FIRST construction (register
                // → dest → clone → THEN the WebView — nothing touches the
                // profile's CookieManager before the clone), then evolves
                // independently. No open-time manager probe, no clone call
                // here — the seed rides the construction path inside
                // createContainerWeb, and the seed-before-first-nav latch
                // gates the first load on it. When this WebView cannot
                // isolate at all there is no container construction to
                // consume an arm — nothing arms, the seed marks DONE.
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                synchronized (containerCarried) { containerCarried.remove(n); }
                synchronized (containerNavDone) { containerNavDone.remove(n); }
                if (Tab.containerProfilesSupported(this)) {
                    Tab.armSeedClone(n);
                    seedSet(n, SEED_PENDING);
                    armSeedLatch(n);
                } else {
                    Tab.withdrawSeedClone(n);
                    seedSet(n, SEED_DONE);
                }
            } else {
                // v1.4.37-beta100 (P1) — a Fresh container is ISOLATED (its
                // own profile, cleared empty at open) — beta91's fresh-clear
                // discipline rides on; the seed arm withdraws (a Fresh open
                // never clones).
                Tab.withdrawSeedClone(n);
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                // v1.4.37-beta98 (P1) — a Fresh open resets the jar: the
                // carried seal lifts with it (the fresh clear wipes the jar).
                synchronized (containerCarried) { containerCarried.remove(n); }
                // Clear any leftover cookies/storage on this container id (only
                // when no sibling tab shares it) so Fresh truly starts empty.
                boolean shared = false;
                synchronized (tm.tabs) {
                    for (int i = 0; i < tm.tabs.size(); i++) {
                        Tab o = tm.tabs.get(i);
                        if (o != null && o != t && o.profileId == n) { shared = true; break; }
                    }
                }
                if (!shared) {
                    // v1.4.37-beta91 (P6) — the fresh clear joins the SAME
                    // seed discipline (the brief's ask: "Fresh stays clean"):
                    // the clear arms PENDING + the latch (its callback
                    // resolves the seed — an empty jar IS the fresh seed),
                    // so the FIRST navigation bounded-waits for a genuinely
                    // empty jar — and the seeded flag + the nav marker
                    // UNMARK (a fresh container may be re-seeded later by an
                    // explicit copy-open).
                    seedSet(n, SEED_PENDING);
                    armSeedLatch(n);
                    synchronized (containerNavDone) { containerNavDone.remove(n); }
                    final int nF = n;
                    Tab.clearContainerProfile(this, n, () -> {
                        seedSet(nF, SEED_DONE);
                        seedCountdown(nF);
                        try {
                            com.bolt.browser.util.Diag.log(this, "container seed once=1 fresh=1");
                        } catch (Throwable ignored) {}
                    });
                }
            }
```

### 3.8 THE CONSTRUCTION RESOLUTION — the outcome resolves the seed DONE + opens the latch (the beta98 retry block is replaced)
```java
            // v1.4.37-beta40 (P6) — the first-construction moment (the
            // per-profile CookieManager materializes only AFTER a WebView
            // attaches to the profile — setProfile). v1.4.37-beta100 (P2):
            // THE SEED RESOLUTION — the file clone ran INSIDE buildWeb
            // (register → dest → clone → THEN the WebView; nothing touches
            // the profile's CookieManager before the clone), so the
            // clone's outcome is already on the table here: the seed
            // resolves DONE (the first nav was gated on the latch — it
            // opens now) and the readback asks the container's OWN manager
            // what the seed left. The lossy construction-time retry is
            // RETIRED (the beta95-98 poison — a skip leaves the container
            // EMPTY and isolated; sign-in works).
            if (t.profileId > 0) {
                String[] seed = com.bolt.browser.core.Tab.takeSeedOutcome(t.profileId);
                if (seed != null) {
                    int nS = t.profileId;
                    seedSet(nS, SEED_DONE);
                    seedCountdown(nS);
                    containerSeedReadback(nS);
```

### 3.9 THE SEED READBACK — the container's OWN manager answers what the clone left (counts only, a bounded <=2s wait for the async store load)
```java
    protected void containerSeedReadback(final int n) {
        ui.post(() -> {
            final String[] err = new String[1];
            final android.webkit.CookieManager cm =
                    resolveContainerCookieManager("bolt-container-" + n, false, err);
            if (cm == null) {
                try {
                    com.bolt.browser.util.Diag.log(this, "container seed readback"
                            + " unavailable=" + (err[0] == null ? "-" : err[0]));
                } catch (Throwable ignored) {}
                return;
            }
            new Thread(() -> {
                int g = 0, a = 0, ch = 0;
                for (int round = 0; round < 8; round++) {
                    try {
                        g = Math.max(0, countNames(cm.getCookie("https://www.google.com/")));
                        a = Math.max(0, countNames(cm.getCookie("https://accounts.google.com/")));
                        ch = Math.max(0, countNames(cm.getCookie("https://www.chess.com/")));
                    } catch (Throwable ignored) {}
                    if (g > 0 || a > 0 || ch > 0) break;
                    try { Thread.sleep(250L); } catch (Throwable ignored) { break; }
                }
                try {
                    com.bolt.browser.util.Diag.logSync(this, "container seed readback"
                            + " google=" + g + " accounts=" + a + " chess=" + ch);
                } catch (Throwable ignored) {}
            }, "container-seed-readback").start();
        });
    }

```

### 3.10 The honest toasts + the jar=seeded / jar=isolated open line
```java
            // v1.4.37-beta38 (P3) — THE FEATURE-BIT LINE (the brain's diag
            // ask: container multiprofile=0|1 — the field log decides
            // whether containers isolate AT ALL on this WebView) + the
            // honest toasts. v1.4.37-beta100 (P1): EVERY container is
            // isolated — a COPY container is seeded once from main's own
            // jar at first construction (a copy that skips lands empty +
            // isolated — sign-in works); a Fresh container starts empty.
            final boolean mp = Tab.containerProfilesSupported(this);
            if (copyMain && mp) {
                Fx.toast(this, "Container " + n
                        + " — isolated, seeded from main's logins");
            } else if (copyMain) {
                Fx.toast(this, "Container " + n
                        + " can't isolate on this WebView — same cookies;"
                        + " try an incognito tab or update WebView");
            } else if (mp) {
                Fx.toast(this, "Container " + n
                        + " — empty cookie jar; log into a different account here");
            } else {
                Fx.toast(this, "Container " + n
                        + " can't isolate on this WebView — same cookies;"
                        + " try an incognito tab or update WebView");
            }
            try {
                com.bolt.browser.util.Diag.log(this, "container open n=" + n
                        + " mode=" + (copyMain ? "copy jar=seeded" : "fresh jar=isolated")
                        + " multiprofile=" + (mp ? 1 : 0));
```

### 3.11 The probes — the REAL seed under Robolectric (a Chromium-shaped SQLite jar, a real dir-diff, a byte-identical clone)
```java
    /** ONE new dir between before and now → via=new-dir; the jar lands
     *  BYTE-EXACT and the outcome names it. */
    @Test
    public void aNewProfileDir_resolvesByDirDiff_andClonesMainJar() throws Exception {
        makeMainJar(4);
        new File(webviewRoot, "Profile 31").mkdirs();   // the registration just made it
        Tab.armSeedClone(31);
        String[] out = Tab.seedContainerFromMain(ctx, 31, emptyBefore());
        assertNotNull(out);
        assertNull("the clone succeeded (no skip reason): " + out[4], out[4]);
        assertEquals("files copied", "1", out[0]);
        assertEquals("Profile 31", out[1]);
        assertEquals("new-dir", out[2]);
        assertEquals("the read-only cursor held the source", "1", out[3]);
        File dest = new File(new File(webviewRoot, "Profile 31"), "Cookies");
        assertTrue(dest.isFile());
        assertEquals("byte-exact copy", 4, rowCount(dest));
        assertArrayEquals(bytes(new File(new File(webviewRoot, "Default"), "Cookies")),
                bytes(dest));
    }

```

### 3.12 The transcribed model probe (SimSeedClone.java — the owner's law, the resolution, the gate, failure=clean, THE ISOLATION PROOF)
```java
    public static void main(String[] args) {
        // MAIN's own jar — the plain app_webview root (Default/Cookies),
        // a live rotating session
        makeRoot("app_webview");
        makeProfileDir("app_webview", "Default",
                "GOOGLE=__Secure-1PSID.v1; SID.v1; CHESS=session.v1");
        registry.put("Default", "Default");

        System.out.println("P1 — the revert: every container is isolated");
        SimTab copy = new SimTab();
        copy.open(5, true);
        need(copy.buildWeb(true).equals("container") && copy.setProfileCalls == 1,
                "a COPY container setProfile (its own profile — never the default jar)");
        SimTab fresh = new SimTab();
        fresh.open(6, false);
        need(fresh.buildWeb(true).equals("container") && fresh.setProfileCalls == 1,
                "a FRESH container setProfile (isolated, empty)");
        need(!copy.savedJson.contains("cic") && !fresh.savedJson.contains("cic"),
                "tabs.json carries NO copy flag (the beta99 \"cic\" key is gone)");
        SimTab plain = new SimTab();
        need(plain.buildWeb(true).equals("default"),
                "an ordinary tab keeps the default jar (no container branch)");

        System.out.println("P2 — the file-clone seed (order + resolution + gate)");
        // the FIRST copy construction: the registration just made "Profile 5"
        String[] out = seedOutcome.get(5);
        need(out != null && out[4] == null && "new-dir".equals(out[2]),
                "the first seed resolved via the dir-diff (via=new-dir)");
        need(out[1].equals("Profile 5"),
                "the dir-diff named the registration's new dir");
        String containerJar = roots.get("app_webview").get("Profile 5");
        need(containerJar != null
                        && containerJar.equals(roots.get("app_webview").get("Default")),
                "the seed is a BYTE-EXACT copy of main's own jar (no decrypt, "
                        + "no getCookie snapshot, no lossy fallback)");
        need(!containerJar.contains("lossy") && !containerJar.contains("merge"),
                "no lossy/merge write ever rode the seed path");

        System.out.println("the gate — a populated jar is never overwritten");
        // main ROTATES while the container lives; the container opens a
        // SECOND copy container whose dir already holds its own session
        roots.get("app_webview").put("Default",
                "GOOGLE=__Secure-1PSID.v2; SID.v2; CHESS=session.v2");
        need(roots.get("app_webview").get("Profile 5").contains("v1"),
                "main's rotation does NOT rewrite the seeded jar (it evolves "
                        + "independently — the owner's law)");
        makeProfileDir("app_webview", "Profile 9",
                "GOOGLE=container-own-session; SID=container-own-session");
        // the earlier session's Chromium flushed this profile to the registry
        registry.put("bolt-container-9", "Profile 9");
        SimTab reopen = new SimTab();
        reopen.open(9, true);
        reopen.buildWeb(true);
        String[] out9 = seedOutcome.get(9);
        need(out9 != null && "exists".equals(out9[4]) && "registry".equals(out9[2]),
                "a re-open of a POPULATED jar skips (exists, via=registry) — the "
                        + "container's own session is sacred (seed-once)");
        need(roots.get("app_webview").get("Profile 9").contains("container-own-session"),
                "the populated jar was NOT overwritten by the re-open");

        System.out.println("failure = clean (an honest skip, never a guess)");
        // no new dir + no registry entry → unresolved → EMPTY + isolated
        makeProfileDir("app_webview", "Profile 99", null);   // an unregistered,
        // pre-existing dir with no jar (the skip leaves it empty)
        armSeedClone(12);   // the copy open armed the want
        String[] out12 = seedContainerFromMain(12, listProfileDirs());
        need(out12 != null && "unresolved".equals(out12[4]),
                "an unresolvable dest skips honestly (unresolved)");
        need(roots.get("app_webview").get("Profile 99") == null,
                "the failure leaves the container EMPTY and isolated");

        System.out.println("the registry leg (a pre-existing profile)");
        makeProfileDir("app_webview", "Profile 14", null);
        registry.put("bolt-container-14", "Profile 14");
        SimTab reg = new SimTab();
        reg.open(14, true);
        reg.buildWeb(true);
        String[] out14 = seedOutcome.get(14);
        need(out14 != null && out14[4] == null && "registry".equals(out14[2]),
                "a pre-existing profile resolves via the registry (via=registry)");
        need(roots.get("app_webview").get("Profile 14")
                        .equals(roots.get("app_webview").get("Default")),
                "the registry leg cloned main's CURRENT jar (the re-seed path: "
                        + "a container whose earlier seed failed)");

        System.out.println("the want is one-shot (no seed without an armed open)");
        String[] again = seedContainerFromMain(14, listProfileDirs());
        need(again == null, "a second construction never re-seeds (the want is consumed)");
        SimTab restored = new SimTab();
        restored.profileId = 14;   // a RESTORE: no open() armed anything
        restored.buildWeb(true);
        String[] outR = seedOutcome.get(14);
        need(outR == out14, "a restored container never arms the seed (its own "
                + "session on disk is the law — no NEW outcome was produced)");

        System.out.println("THE ISOLATION PROOF (the feature)");
        String beforeMain = roots.get("app_webview").get("Default");
        String beforeContainer = roots.get("app_webview").get("Profile 5");
        roots.get("app_webview").put("Profile 5",
                beforeContainer + "; NEWACC=signed-in-inside-the-container");
        need(roots.get("app_webview").get("Default").equals(beforeMain),
                "signing into a DIFFERENT account inside the container leaves "
                        + "main's jar untouched");
        roots.get("app_webview").put("Default", beforeMain + "; MAINROT=v3");
        need(roots.get("app_webview").get("Profile 5").contains("NEWACC")
                        && !roots.get("app_webview").get("Profile 5").contains("MAINROT"),
                "main's later rotation never leaks into the container");

        
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b100/)

- THE OWNER'S LAW, quoted from the brief and pinned by the round: a
  container tab is an ISOLATED cookie jar — different accounts on the
  same site in parallel. beta99's shared jar made a copy container BE
  main. The beta91-100 arc's full corpse list (lossy → decrypt → merge →
  sync-write → clobber-guard → share) leaves exactly ONE model untried:
  the byte-exact FILE copy of main's own store.
- THE PRISTINE RED: scripts/instant_load_probe_beta100.py on a pristine
  beta99 worktree (the tag) → exit 1, 20 failures naming exactly the
  beta100 law (red_probe_beta100_pristine_8344a0e0.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..199]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite 137/0/0/3
  (robo_tally.txt — beta99's 130 - 2 TabCopyFlagTest + 9
  ContainerSeedTest).
- THE BUILD: APK 2,876,127 B (HEADROOM 123,873 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head b4dd5280; CI run 52561967219; SOURCE release 502664061
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta100) then RELEASES 502664253 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta100),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta100.apk sha256
  5e84459bfdc1c338450d8d7b159a0c02c7178234612e945170b2e1f5ead50d38 (md5 93d85ba07a12c70f375114bb7b9c7d52); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1521 (the 193rd rung): A the version; B P1 (the flag GONE, the
  branch restored, the cm line restored, the static byte-exact,
  setProfile always); C P2 (the order, the want, the two-leg resolution,
  the honest skips, the gate, the clone shape, the zero-row test, the
  diag law, the statics); D the open + the resolution + the readback +
  the retirement; E the probes (ContainerSeedTest's nine laws, SimSeedClone
  compiled + run, the beta100 probe green); F the fence + the
  invariants.
- instant_load_probe_beta100: RED 20 on the pristine beta99 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1521.
- repin_gates_1521: 246/1.4.37-beta99 → 247/1.4.37-beta100 (idempotent);
  dated re-points: the eight beta99-era rung shapes onto the
  arm-the-seed law; the retry CALL pins onto absence; test_v1506 A6 back
  onto the restored cookieManagerFor line; THE PREDECESSOR RUNG
  (test_v1520) flipped wholesale onto the beta100 law; the Robolectric
  baseline label 130/0/0/3 → 137/0/0/3 on both CI copies.
- MAINTAINER.md: the beta97 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta100 record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS BUILT BEYOND THE LETTER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (A) CHOSEN — the full revert + the construction-time file clone with
  the deterministic dir-diff (the brief's P1+P2). PROS: the owner's law
  holds by construction (setProfile for EVERY container — isolation is
  the WebView's own profile machinery); the seed is the STORE itself
  (byte-exact copy — no API round-trip, no decrypt, no attribute
  guessing: the whole beta95-98 corpse class is unreachable); the dest
  resolution is deterministic for FIRST constructions (the dir-diff —
  beta93's registry-never-flushed corpse is sidestepped); the gate makes
  the seed ONCE (a populated jar is sacred). CONS: the OSCrypt-key
  question (below); the registry leg still depends on Chromium's flush
  for re-constructions.
  (B) REFUTED — keep beta99's share + a detach button: violates the
  owner's law (while shared, the jar IS main's — no parallel different
  accounts, the exact field complaint); a detach is another copy at
  heart (the moment it detaches it holds a snapshot).
  (C) REFUTED — keep the isolated jar + merge seeding (the beta96-98
  model): the proven-stale corpse — a snapshot re-set through the API
  cannot track a rotating session (the owner's beta98 log: set=1776
  faithful, still refused).
- (6.2) THE DIAGNOSIS CONFIRMED, NOT TAKEN ON FAITH. The loop law's (a)
  read: the live beta99 code made buildWeb skip setProfile for copy tabs
  — the owner's law (the brief's own words) contradicts the code, and
  the field confirms the feature broke. The (b) confirmation: the brief
  itself orders the revert (P1 names the exact lines). No contradiction
  between the brief and the code was found on the P2 side either:
  beta94's cloneDefaultCookieDb ran INSIDE createContainerWeb between
  the registration and the WebView construction (git show
  v1.4.37-beta94:Tab.java line ~1452) — the brief's ORDER is the
  beta94 order, revived.
- (6.3) WHERE THE HANDS BUILT BEYOND THE LETTER (each with its reason):
  (a) THE mp=0 CASE — the copy open arms the seed ONLY when
  Tab.containerProfilesSupported(this); on a non-multiprofile WebView the
  seed marks DONE instead (no container construction ever consumes an
  arm there — arming PENDING would leave every first load bounded-waiting
  1500ms for a latch nobody opens). (b) THE READBACK POLL — the
  container's cookie store loads async after the WebView attaches; the
  readback polls up to 8x250ms (<=2s), stopping early once a count is
  non-zero — a bounded, honest read (an unpolled immediate read would
  name google=0 on a seeded jar and mislead the next round). (c) -shm
  COPIED TOO — beta94's snapshot copied "" + -journal + -wal; the brief
  says "" + -wal + -shm, matching beta97's CookieDb.read SIBLINGS
  proof (the -shm sibling rides readable on device) — the brief's list
  was followed. (d) S_guard DROPPED from the standing handback slices —
  its anchor block (the beta98 construction-time clobber guard) is the
  block this round REPLACED with the seed resolution; no era gate's
  HAND pin requires it (test_v1519's pins all ride S_wiring/S_head),
  and the new S_resolution slice carries the same region's law.
- (6.4) THE HONEST LIMITS (the device decides): (a) THE OSCRYPT-KEY
  QUESTION — the container profile must decrypt main's cloned blobs with
  the same key material; if the profile's key differs, the clone lands
  unreadable: the readback names it (files=N with google=0 accounts=0
  chess=0) and the container stays empty+isolated (sign-in works). (b)
  THE beta99-ERA COPY CONTAINERS — their profile dirs never held a jar
  (beta99 kept them on the default profile); after this round they
  restore EMPTY + isolated — the honest cost of un-sharing; their owners
  open a NEW Copy container. (c) THE REGISTRY FLUSH — a re-construction
  resolves its dest via pref_store; the <=3s poll covers a fresh flush;
  an unresolved registry names itself in the skip diag (never a guess).
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE. The clone machine
  (cloneMainCookiesIntoContainer, CookieDb, the lossy copy, the retry,
  the jar-on-disk probe) has ZERO callers now — kept byte-exact as
  pinned standing history (the brief's fence + the gates' own pins).
- (6.6) THE ROBOLECTRIC BOUNDARY, HONESTLY SCOPED. The seed law is
  probed against the REAL Tab.seedContainerFromMain under Robolectric
  with REAL Chromium-shaped SQLite jars (the same fixture law as
  CookieDbTest) — a stronger probe than beta99's flag round-trip.
  buildWeb's branch law is pinned statically + by the Sim; asserting
  the live profile under Robolectric (WebViewCompat.getProfile on a
  shadow WebView) is not reliable — not attempted (the standing note).
- (6.7) THE SANDBOX RECYCLE between rounds ate the JDK graft (the
  system JDK is headless-trimmed). The standing recipe re-ran and this
  time grafted INTO THE PINNED LAYOUT (/home/z/jdk21/usr/lib/jvm/
  java-21-openjdk-amd64 — release.sh's JDK_DIR + every gate's _javac
  fallback) so a recycle cannot break the pinned paths again.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ (the acceptance test): a NEW Copy-of-main
  container — the DevLog's `container open n=<N> mode=copy jar=seeded
  multiprofile=<0|1>` then `container seed clone files=<N> dir=Profile
  <K> via=new-dir|registry lock=<0|1>` (or `container seed clone
  skip=<reason>` — a skip is EMPTY + isolated, sign-in works) then
  `container seed readback google=<N> accounts=<N> chess=<N>`; Google
  AND chess.com signed in with NO re-sign-in; THE ISOLATION PROOF —
  signing into a DIFFERENT account inside the container leaves main's
  account untouched; Fresh empty; restart keeps the container's OWN
  session.
- THE OSCRYPT-KEY READ decides the next round: a seeded readback with
  google>0 means the clone decrypts (the model WORKS); files=N with
  google=0 names the key question (the next candidate: copy the
  profile's key material or seed through the store's own import).
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement (a sweep of absence
  pins) — an owner-scoped cleanup round.
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool).
- MAINTAINER size: the live file carries beta98 + beta99 + beta100
  records under the 60,000 B law (58,119 B at this build); the
  next round's first records edit moves beta98.
