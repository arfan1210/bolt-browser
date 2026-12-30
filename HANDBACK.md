# HANDBACK — v1.4.37-beta106 (Round 4 HOTFIX 15: THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND)


> **COORDINATION NOTE — Freebuff round note:** zai should review these four
> Freebuff commits first: `9cf4cbb2`, `b06dd4a7`, `17e68b4e`, `df0581ed` on
> `freebuff/a783cc09899430780c05ac00-wip`. Freebuff fetched `wip/v1437`
> (zai's latest `5ca4b993`, including beta106 commits `94087959`..`5ca4b993`)
> and keeps zai's work; Freebuff touched only `HANDBACK.md` for this note.
> No tag, publish or device acceptance is done by Freebuff.

versionCode 253 / "1.4.37-beta106" on wip/v1437 (main UNMOVED). Base =
beta105 vc252 (6e384568). Written by freebuff for the next brain: this
file is COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE
files (no hand-typed code, no placeholder); §4 is the evidence; §6 is the
audit reasoning.

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: close+reopen keeps the container's own account; `cpn` persists in tabs.json + workspaces.json | DONE | test_v1525 B1-B6; ContainerSeedTest |
| A1 fix Fresh on a reused slot: Fresh never wipes a persisted identity; it routes to a brand-new slot/profile; isolate also uses a fresh slot | DONE | test_v1525 B2b; ContainerSeedTest; S_b104_picker/S_b104_open |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE | test_v1525 C1/C2; ContainerSeedTest |
| A4 workspace back-history restored (`hist`) on switch | DONE | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE | test_v1525 E (C1-C13b) |
| Honest container toasts/diag: reopened container says "reattached its own saved session" + `copy jar=reattached`; only a real first copy says "seeded from main's logins" | DONE | test_v1525 B2b |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| P1 beta105 split view: web top + fresh home bottom mount; home top refused before the tab; focus via SplitPane; object-tracked pair + remount + exit detach | DONE | test_v1526 B1-B9; SplitViewTest |
| P2 beta105 voice to search: Done/Song commit Tier A words (finishSys + watchdog + no-match retry); voice.html pipe rebuild | DONE | test_v1526 C1-C6 |
| P1 beta106 reopen removed: picker offers only Copy of main / Fresh; closed tab identity cleared before undo | DONE | test_v1527 B1-B4 |
| P2 beta106 close-time reclaim: profile dir deleted off the UI thread; diag `container close n=N profile=... delete=1|0 freedBytes=...`; stale mappings swept | DONE | test_v1527 C1-C5; ContainerSeedTest.closeContainerTab_deletesProfileDir_immediately |
| P3 beta106 cache budget: 50 MB per-profile cap + 200 MB data budget; named Profile dirs walked; Close Bolt / Clear browsing data wipe non-open profiles | DONE | test_v1527 D1-D5; ContainerSeedTest cache probes |
| FINAL GATE test_v1527 | GREEN, wired after test_v1526 | sections A-F |

## (2) THE AUDIT FINDINGS

| Item | Finding | Fix |
| --- | --- | --- |
| A1 | close+reopen lost the container account (new slot/profile re-seeded) | persistent `cpn` identity reattaches the slot's own jar |
| A1 Fresh | Fresh on a reused slot wiped the saved container account | Fresh skips persisted slots, routes to a new slot/profile; clear guard `!existingProfile` |
| A2 | workspace switch could swap two containers' jars | `cpn` in tab/workspace JSON + restoreTabIdentity; reserve pids across saved workspaces |
| A3 | legacy `bolt-container-*` dirs stayed on disk (~43 MB) | prune registered legacy dirs (kept paths protected) + app-start sweep |
| A4 | workspace switch dropped back-history | snapshot captures `hist`, switch restores `histBlob` |
| C1-C13 | Android 12-14 crashes/limits (receivers, FGS type, exact alarm, PendingIntent, POST_NOTIFICATIONS, MediaStore, channels) | compat sweep + gate section E |
| Toast/diag | reused slot claimed "seeded from main's logins" | branch on existingProfile: reattached vs seeded |
| beta106 P1 | container close left reopen UI + identity reserved | reopen door removed; close clears identity + mapping |
| beta106 P2 | closed container profile dir stayed on disk | immediate reclaim + exact diag; stale mapping sweep |
| beta106 P3 | cache could outgrow per-profile/total budget; Clear/Close left closed profiles | 50 MB/200 MB budget enforcer + non-open profile wipe |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix + container-cookie history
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
    /** v1.4.37-beta103 (P1) — API-24-safe byte copy (the nio Files API is
     *  API 26+; minSdk is 24). Never throws. */
    private static boolean copyBytes(File s, File d) {
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            in = new java.io.FileInputStream(s);
            out = new java.io.FileOutputStream(d);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            return true;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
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

### 3.1 STANDING — the beta101 profile namespace + beta104 persistent identity
```java
    // ------------------------------------------------------------ v1.4.37-beta101 (P1)
    // THE CONTAINER PROFILE NAMESPACE (the beta100 field read: container id 2
    // resolved "skip=unresolved" — a REUSED beta92-98 profile whose
    // "Profile <n>" dir the dir-diff could never find and whose pref_store
    // entry was never flushed; the container then attached to the poisoned
    // snapshot jar: google=35 accounts=42 chess=55 readback, Google "problem
    // with your cookies", chess.com logged out). EVERY open (Copy AND Fresh)
    // now allocates a BRAND-NEW WebView profile name ("bolt-cv2-<slot>-<gen>"),
    // persisted per slot in SharedPreferences "bolt_container_profiles".
    // Chromium creates a brand-new "Profile <n>" dir for a new name
    // (AwBrowserContext::PrepareNewContext, synchronous), so the pre-attach
    // whole-profile seed ALWAYS resolves its destination by the dir-diff.
    // Legacy "bolt-container-<n>" profiles are abandoned — never reused.
    // Restored tabs re-attach the persisted name.

    public static final String CONTAINER_PROFILE_PREFIX = "bolt-cv2-";
    /** v1.4.37-beta104 (A3) — the abandoned beta92-100 legacy namespace;
     *  registered legacy profiles are now reclaimed by the sweep. */
    public static final String LEGACY_CONTAINER_PROFILE_PREFIX = "bolt-container-";
    private static final java.util.HashMap<Integer, String> CONTAINER_PROFILE_NAMES =
            new java.util.HashMap<>();
    private static final java.util.concurrent.atomic.AtomicLong CONTAINER_PROFILE_SEQ =
            new java.util.concurrent.atomic.AtomicLong(0L);

    /** v1.4.37-beta106 (P1) — read a slot's mapped profile name WITHOUT
     *  allocating one (close + reclaim + wipe read it). */
    public static String peekContainerProfileName(Context c, int n) {
        if (n <= 0) return null;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null) return hit;
        }
        if (c == null) return null;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            if (saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX)) return saved;
        } catch (Throwable ignored) {}
        return null;
    }

    /** the slot's persisted beta101 profile name (cached); a slot with no
     *  mapping (a legacy restored tab) allocates + persists one. */
    public static String containerProfileName(Context c, int n) {
        if (n <= 0) return null;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null) return hit;
        }
        if (c == null) return "bolt-container-" + n;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            if (saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX)) {
                synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.put(n, saved); }
                return saved;
            }
        } catch (Throwable ignored) {}
        return allocContainerProfileName(c, n);
    }

    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent
     *  bolt-cv2-* identity (in-memory or persisted)? true = reopen reattaches
     *  the container's OWN jar (never a new profile + re-seed). */
    public static boolean hasContainerProfile(Context c, int n) {
        if (n <= 0) return false;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null && hit.startsWith(CONTAINER_PROFILE_PREFIX)) return true;
        }
        if (c == null) return false;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            return saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX);
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta104 (A1 fix) — the slot a Fresh open may use: lowest
     *  1..20 that is not reserved AND has no persisted profile identity.
     *  A closed container's identity is permanent: a Fresh open never lands
     *  on, or clears, a slot that already holds saved logins. Returns 21
     *  when every slot is reserved or holds an identity. */
    public static int freshContainerSlot(Context c, boolean[] reserved) {
        for (int i = 1; i <= 20; i++) {
            if (reserved != null && i < reserved.length && reserved[i]) continue;
            if (hasContainerProfile(c, i)) continue;
            return i;
        }
        return 21;
    }

    /** v1.4.37-beta106 (P1) — THE CLOSE RECLAIM. A closed container's
     *  WebView profile directory is deleted IMMEDIATELY (its slot mapping is
     *  dropped too): storage is freed now, not on the next open or sweep.
     *  Returns {delete(1|0), freedBytes}. The caller runs this off the UI
     *  thread after the container WebView is destroyed. */
    public static long[] reclaimContainerProfile(Context c, int n, String name) {
        long[] out = new long[]{0L, 0L};
        try {
            if (name == null || name.isEmpty()) name = peekContainerProfileName(c, n);
            // drop the slot identity (a closed container reserves nothing)
            synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.remove(n); }
            if (c != null) {
                try {
                    android.content.SharedPreferences sp = c.getSharedPreferences(
                            "bolt_container_profiles", Context.MODE_PRIVATE);
                    if (sp != null) sp.edit().remove("p" + n).commit();
                } catch (Throwable ignored) {}
            }
            if (c == null || name == null
                    || !name.startsWith(CONTAINER_PROFILE_PREFIX)) return out;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return out;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return out;
            boolean any = false;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                org.json.JSONArray list = readProfileList(registry);
                if (list == null) continue;
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null || !name.equals(e.optString("name"))) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    out[1] += deleteTreeCount(dir);
                    if (!dir.exists()) { out[0] = 1L; any = true; }
                }
            }
            if (!any) out[0] = 0L;
        } catch (Throwable ignored) {}
        return out;
    }

    /** v1.4.37-beta106 (P1) — reclaim a closed container + write the diary
     *  line: "container close n=N profile=<name> delete=1|0 freedBytes=<size>". */
    public static long[] reclaimContainerProfileAndLog(Context c, int n, String name) {
        long t0 = android.os.SystemClock.uptimeMillis();
        long[] r = reclaimContainerProfile(c, n, name);
        long ms = Math.max(0L, android.os.SystemClock.uptimeMillis() - t0);
        try {
            com.bolt.browser.util.Diag.log(c, "container close n=" + n
                    + " profile=" + (name == null || name.isEmpty() ? "-" : name)
                    + " delete=" + (r[0] == 1L ? 1 : 0)
                    + " freedBytes=" + r[1]
                    + " via=close ms=" + ms);
        } catch (Throwable ignored) {}
        return r;
    }

    /** v1.4.37-beta106 (P1) — THE APP-WIDE CLEAR: delete every registered
     *  container profile that is NOT one of [keepNames] (the currently open
     *  container tabs). Legacy bolt-container-* dirs always go. Returns
     *  bytes freed. */
    public static long wipeClosedContainerProfiles(Context c, java.util.Set<String> keepNames) {
        long freed = 0L;
        try {
            if (c == null) return 0L;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return 0L;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return 0L;
            boolean[] changed = new boolean[]{false};
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONArray list = readProfileList(new java.io.File(root, "pref_store"));
                if (list == null) continue;
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    if (name == null || !(name.startsWith(CONTAINER_PROFILE_PREFIX)
                            || name.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX))) continue;
                    if (keepNames != null && keepNames.contains(name)) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    freed += deleteTreeCount(dir);
                    if (!dir.exists()) changed[0] = true;
                }
            }
            // drop persisted mappings whose profile is not kept (closed slots)
            try {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) {
                    android.content.SharedPreferences.Editor ed = sp.edit();
                    boolean anyRemoved = false;
                    for (java.util.Map.Entry<String, ?> en : sp.getAll().entrySet()) {
                        String k = en.getKey();
                        Object v = en.getValue();
                        if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                        String nm = (String) v;
                        if (keepNames != null && keepNames.contains(nm)) continue;
                        int slot;
                        try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                        ed.remove(k);
                        synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.remove(slot); }
                        anyRemoved = true;
                    }
                    if (anyRemoved) ed.commit();
                }
            } catch (Throwable ignored) {}
            if (changed[0]) {
                try {
                    com.bolt.browser.util.Diag.log(c,
                            "container wipe closed freedBytes=" + freed);
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta106 (P1.4) — THE ONE-TIME DEEP RECLAIM'S PROFILE LEG:
     *  delete every registered container profile that no live mapping, no
     *  tabs.json entry and no workspaces.json entry references, plus any
     *  unregistered orphan "Profile <n>" dir. Returns {freedBytes, items}. */
    public static long[] deepReclaimContainerProfiles(Context c) {
        long[] out = new long[]{0L, 0L};
        try {
            if (c == null) return out;
            java.io.File tabs = new java.io.File(c.getFilesDir(), "tabs.json");
            java.io.File ws = new java.io.File(c.getFilesDir(), "workspaces.json");
            String tabsTxt = readTextBounded(tabs, 12L * 1024 * 1024);
            String wsTxt = readTextBounded(ws, 12L * 1024 * 1024);
            java.util.HashSet<String> keep = new java.util.HashSet<>();
            java.util.regex.Matcher m = java.util.regex.Pattern
                    .compile("\\\"cpn\\\"\\s*:\\s*\\\"([^\\\"]+)\\\"")
                    .matcher(tabsTxt + "\n" + wsTxt);
            while (m.find()) {
                String nm = m.group(1);
                if (nm != null && nm.length() > 0 && nm.length() <= 128) keep.add(nm);
            }
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    String k = e.getKey();
                    Object v = e.getValue();
                    if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                    String name = (String) v;
                    int slot;
                    try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                    if (referenced(tabsTxt, name, slot) || referenced(wsTxt, name, slot)) keep.add(name);
                }
            }
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return out;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return out;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONArray list = readProfileList(new java.io.File(root, "pref_store"));
                if (list == null) continue; // no registry: never guess
                java.util.HashSet<String> keptPaths = new java.util.HashSet<>();
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    String path = e.optString("path");
                    boolean isContainer = name != null && (name.startsWith(CONTAINER_PROFILE_PREFIX)
                            || name.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX));
                    if (!isContainer) {
                        if (path != null && path.length() > 0) keptPaths.add(path);
                        continue;
                    }
                    boolean live;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        live = CONTAINER_PROFILE_NAMES.containsValue(name);
                    }
                    if (live || keep.contains(name)) {
                        if (path != null && path.length() > 0) keptPaths.add(path);
                        continue;
                    }
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    out[0] += deleteTreeCount(dir);
                    if (!dir.exists()) out[1]++;
                }
                // orphan "Profile <n>" dirs no registry entry owns
                java.io.File[] rk = root.listFiles();
                if (rk != null) {
                    for (java.io.File d : rk) {
                        if (!d.isDirectory()) continue;
                        if (!com.bolt.browser.ui.BrowserActivity
                                .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) continue;
                        if (keptPaths.contains(d.getName())) continue;
                        out[0] += deleteTreeCount(d);
                        if (!d.exists()) out[1]++;
                    }
                }
            }
            // drop mappings whose profile is gone/closed
            try {
                if (sp != null) {
                    android.content.SharedPreferences.Editor ed = sp.edit();
                    boolean anyRemoved = false;
                    for (java.util.Map.Entry<String, ?> en : sp.getAll().entrySet()) {
                        String k = en.getKey();
                        Object v = en.getValue();
                        if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                        String nm = (String) v;
                        boolean live;
                        synchronized (CONTAINER_PROFILE_NAMES) {
                            live = CONTAINER_PROFILE_NAMES.containsValue(nm);
                        }
                        if (live || keep.contains(nm)) continue;
                        ed.remove(k);
                        anyRemoved = true;
                    }
                    if (anyRemoved) ed.commit();
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
        return out;
    }

    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for
     *  slot [n] (every open gets a new WebView profile → its "Profile <n>"
     *  dir is new → the seed's dir-diff resolves it). */
    public static String allocContainerProfileName(Context c, int n) {
        if (n <= 0) return null;
        String name = CONTAINER_PROFILE_PREFIX + n + "-"
                + Long.toString(System.currentTimeMillis(), 36) + "-"
                + CONTAINER_PROFILE_SEQ.incrementAndGet();
        synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.put(n, name); }
        try {
            if (c != null) {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) sp.edit().putString("p" + n, name).commit();
            }
        } catch (Throwable ignored) {}
        // v1.4.37-beta102 (P1) — every open leaves the previous profile
        // orphaned on disk; sweep the orphans off the UI thread.
        scheduleContainerPrune(c);
        return name;
    }

```
```java
    public static CookieManager cookieManagerFor(int n) {
        if (n > 0) {
            try {
                // v1.4.37-beta101 (P1) — the slot's mapped beta101 profile
                // (set by createContainerWeb earlier in this buildWeb); the
                // legacy name stays as the fallback when no mapping exists.
                String mapped;
                synchronized (CONTAINER_PROFILE_NAMES) {
                    mapped = CONTAINER_PROFILE_NAMES.get(n);
                }
                if (mapped != null) {
                    androidx.webkit.ProfileStore ps =
                            androidx.webkit.ProfileStore.getInstance();
                    androidx.webkit.Profile prof = ps == null
                            ? null : ps.getOrCreateProfile(mapped);
                    CookieManager pcm = prof == null ? null : prof.getCookieManager();
                    if (pcm != null) return pcm;
                }
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                androidx.webkit.Profile prof = ps == null
                        ? null : ps.getOrCreateProfile("bolt-container-" + n);
                CookieManager pcm = prof == null ? null : prof.getCookieManager();
                if (pcm != null) return pcm;
            } catch (Throwable ignored) {}
        }
        return CookieManager.getInstance();
    }

```
```java
        // v1.4.37-beta100 (P1) — every container reads its OWN profile
        // manager (the static cookieManagerFor stays byte-exact)
        CookieManager cm = cookieManagerFor(profileId);
```
```java
    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent
     *  bolt-cv2-* identity (in-memory or persisted)? true = reopen reattaches
     *  the container's OWN jar (never a new profile + re-seed). */
    public static boolean hasContainerProfile(Context c, int n) {
        if (n <= 0) return false;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null && hit.startsWith(CONTAINER_PROFILE_PREFIX)) return true;
        }
        if (c == null) return false;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            return saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX);
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta104 (A1 fix) — the slot a Fresh open may use: lowest
     *  1..20 that is not reserved AND has no persisted profile identity.
     *  A closed container's identity is permanent: a Fresh open never lands
     *  on, or clears, a slot that already holds saved logins. Returns 21
     *  when every slot is reserved or holds an identity. */
    public static int freshContainerSlot(Context c, boolean[] reserved) {
        for (int i = 1; i <= 20; i++) {
            if (reserved != null && i < reserved.length && reserved[i]) continue;
            if (hasContainerProfile(c, i)) continue;
            return i;
        }
        return 21;
    }

```
```java
        // v1.4.37-beta104 (A1/A2): resolve the tab's persistent profile name
        // and register it for this build before the container branch runs.
        if (profileId > 0) {
            if (containerProfile == null
                    || !containerProfile.startsWith(CONTAINER_PROFILE_PREFIX)) {
                containerProfile = containerProfileName(c, profileId);
            }
            if (containerProfile != null) {
                synchronized (CONTAINER_PROFILE_NAMES) {
                    CONTAINER_PROFILE_NAMES.put(profileId, containerProfile);
                }
            }
        }
```

### 3.2 STANDING — the beta102 orphan sweep + beta104 legacy reclaim
```java
    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP: every container open
    // allocates a brand-new profile, so old "bolt-cv2-*" profiles pile up
    // on disk (a Copy open also writes up to ~48 MB of main's storage into
    // each). Sweep the orphans: a profile registered in a WebView root's
    // pref_store (profile.list) whose name is in OUR namespace and is NOT
    // any slot's current mapping (persisted p<n> + the in-memory cache) →
    // its "Profile <k>" dir is deleted. Never a guess: unregistered dirs,
    // non-namespace names (legacy bolt-container-* and Default) and every
    // mapped name are untouched; a missing/big/unparsable registry skips
    // that root; at most 32 deletions per sweep. Runs on a background
    // thread (scheduleContainerPrune) — never on the UI thread.

    public static int pruneContainerProfiles(Context c) {
        int removed = 0;
        try {
            if (c == null) return 0;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return 0;
            java.util.HashSet<String> kept = new java.util.HashSet<>();
            synchronized (CONTAINER_PROFILE_NAMES) {
                kept.addAll(CONTAINER_PROFILE_NAMES.values());
            }
            try {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) {
                    for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                        if (e.getKey() != null && e.getKey().startsWith("p")
                                && e.getValue() instanceof String) {
                            String v = (String) e.getValue();
                            if (v.startsWith(CONTAINER_PROFILE_PREFIX)) kept.add(v);
                        }
                    }
                }
            } catch (Throwable ignored) {}
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return 0;
            for (java.io.File root : kids) {
                if (removed >= 32) break;
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile() || registry.length() <= 0
                        || registry.length() > 2L * 1024 * 1024) continue;
                org.json.JSONArray list = null;
                try {
                    byte[] raw = new byte[(int) registry.length()];
                    int off = 0;
                    java.io.FileInputStream in = new java.io.FileInputStream(registry);
                    try {
                        while (off < raw.length) {
                            int r = in.read(raw, off, raw.length - off);
                            if (r < 0) break;
                            off += r;
                        }
                    } finally { try { in.close(); } catch (Throwable ignored) {} }
                    org.json.JSONObject o = new org.json.JSONObject(
                            new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
                    list = o.optJSONArray("profile.list");
                } catch (Throwable ignored) {}
                if (list == null) continue;
                // v1.4.37-beta104 (A3): paths owned by a kept mapping are
                // never deleted, even if a legacy entry points at them.
                java.util.HashSet<String> keptPaths = new java.util.HashSet<>();
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    if (kept.contains(e.optString("name"))) {
                        String p = e.optString("path");
                        if (p != null && !p.isEmpty()) keptPaths.add(p);
                    }
                }
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(name)) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    boolean live = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        live = CONTAINER_PROFILE_NAMES.containsValue(name);
                    }
                    if (live) continue;
                    deleteTree(dir);
                    if (!dir.exists()) removed++;
                }
                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered
                // bolt-container-* profiles are abandoned (never reused by
                // beta101+); delete their dirs too (43 MB of old corpses).
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String lname = e.optString("name");
                    if (lname == null || !lname.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(lname)) continue;
                    String lpath = e.optString("path");
                    if (lpath == null || keptPaths.contains(lpath)
                            || !com.bolt.browser.ui.BrowserActivity
                                    .CONTAINER_PROFILE_DIR.matcher(lpath).matches()) continue;
                    java.io.File ldir = new java.io.File(root, lpath);
                    if (!ldir.isDirectory()) continue;
                    boolean liveLegacy = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        liveLegacy = CONTAINER_PROFILE_NAMES.containsValue(lname);
                    }
                    if (liveLegacy) continue;
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
            }
        } catch (Throwable ignored) {}
        return removed;
    }

    /** v1.4.37-beta104 (A3) — app-start sweep (reclaims legacy corpses even
     *  before the next container open; still off the UI thread).
     *  v1.4.37-beta106 (P1): also drops stale slot mappings that no tab or
     *  workspace references (closed-container identities from older builds). */
    public static void sweepContainerProfiles(Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                try { reclaimStaleMappings(app); } catch (Throwable ignored) {}
                int r = pruneContainerProfiles(app);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P1) — stale persisted mappings (no tabs.json /
     *  workspaces.json reference) are abandoned identities: reclaim them. */
    public static int reclaimStaleMappings(Context c) {
        int removed = 0;
        try {
            if (c == null) return 0;
            java.io.File tabs = new java.io.File(c.getFilesDir(), "tabs.json");
            java.io.File ws = new java.io.File(c.getFilesDir(), "workspaces.json");
            if (!tabs.isFile() && !ws.isFile()) return 0;
            String tabsTxt = readTextBounded(tabs, 12L * 1024 * 1024);
            String wsTxt = readTextBounded(ws, 12L * 1024 * 1024);
            if (tabsTxt.isEmpty() && wsTxt.isEmpty()) return 0;
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            if (sp == null) return 0;
            java.util.List<String[]> stale = new java.util.ArrayList<>();
            for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                String k = e.getKey();
                Object v = e.getValue();
                if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                String name = (String) v;
                if (!name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                int slot;
                try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                boolean live;
                synchronized (CONTAINER_PROFILE_NAMES) {
                    live = CONTAINER_PROFILE_NAMES.containsValue(name);
                }
                if (live) continue;
                if (referenced(tabsTxt, name, slot) || referenced(wsTxt, name, slot)) continue;
                stale.add(new String[]{Integer.toString(slot), name});
            }
            for (String[] one : stale) {
                long[] r = reclaimContainerProfile(c, Integer.parseInt(one[0]), one[1]);
                if (r[0] == 1L) removed++;
            }
        } catch (Throwable ignored) {}
        return removed;
    }

    private static boolean referenced(String txt, String name, int slot) {
        if (txt == null || txt.isEmpty()) return false;
        if (name != null && txt.contains('"' + name + '"')) return true;
        return txt.contains("\"pid\":" + slot) || txt.contains("\"pid\": " + slot);
    }

    private static String readTextBounded(java.io.File f, long max) {
        try {
            if (f == null || !f.isFile() || f.length() <= 0) return "";
            long n = Math.min(f.length(), max);
            byte[] raw = new byte[(int) n];
            int off = 0;
            java.io.FileInputStream in = new java.io.FileInputStream(f);
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally { try { in.close(); } catch (Throwable ignored) {} }
            return new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8);
        } catch (Throwable ignored) {}
        return "";
    }

    private static org.json.JSONArray readProfileList(java.io.File registry) {
        try {
            if (registry == null || !registry.isFile() || registry.length() <= 0
                    || registry.length() > 2L * 1024 * 1024) return null;
            String txt = readTextBounded(registry, 2L * 1024 * 1024);
            if (txt.isEmpty()) return null;
            return new org.json.JSONObject(txt).optJSONArray("profile.list");
        } catch (Throwable ignored) {}
        return null;
    }

    private static long deleteTreeCount(java.io.File f) {
        long freed = 0L;
        try {
            if (f == null || !f.exists()) return 0L;
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) freed += deleteTreeCount(k);
                }
            }
            long len = f.isFile() ? f.length() : 0L;
            if (f.delete()) freed += len;
        } catch (Throwable ignored) {}
        return freed;
    }

    /** prune off the UI thread (allocContainerProfileName calls this). */
    private static void scheduleContainerPrune(final Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                int r = pruneContainerProfiles(app);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta35 (P4/P8) — THE SCHEME-TRUTH RESOLVER: the tab's
     *  resolved site-dark state (the per-site override else the global
     *  webDark — the SAME expression applyWebDark's canvas law reads, one
     *  resolver, one truth). */
    public static boolean resolvedSiteDark(Context c, String url) {
        try {
            Prefs p = Prefs.get(c);
            return p.siteBool(Fx.hostOf(url == null ? "" : url),
                    "dark", p.webDark());
        } catch (Throwable t) {
            try { return Prefs.get(c).webDark(); } catch (Throwable ignored) {}
            return false;
        }
    }

```
```java
    /** v1.4.37-beta102 (P2) — IS A COPY SEED STILL ARMED (not yet run)?
     *  true = the one-shot want sits in SEED_WANT: its clone lands
     *  synchronously inside the WebView construction (createContainerWeb:
     *  register -> clone -> THEN the WebView + the first load), so the
     *  bounded wait at the navigation door has nothing to wait for and can
     *  skip straight through (the beta101 field log: `container seed
     *  wait=1501 state=cap` before the clone — 1.5 s burned for nothing). */
    public static boolean seedCopyArmed(int n) {
        if (n <= 0) return false;
        synchronized (SEED_WANT) { return SEED_WANT.contains(n); }
    }

```
```java
            // v1.4.37-beta102 (P2) — THE NO-WAIT DOOR: a copy seed still
            // ARMED has not run yet — its clone lands synchronously inside
            // the WebView construction that follows this door (loadInTab ->
            // showTab -> buildWeb -> createContainerWeb: register -> clone
            // -> THEN the WebView + the first load). Waiting on the latch
            // here can only burn the full cap (the beta101 field log:
            // `container seed wait=1501 state=cap` before the clone). The
            // wait stays for a truly async seed (the fresh clear).
            if (com.bolt.browser.core.Tab.seedCopyArmed(n)) return;
            long t0 = android.os.SystemClock.uptimeMillis();
```
```java
                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered
                // bolt-container-* profiles are abandoned (never reused by
                // beta101+); delete their dirs too (43 MB of old corpses).
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String lname = e.optString("name");
                    if (lname == null || !lname.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(lname)) continue;
                    String lpath = e.optString("path");
                    if (lpath == null || keptPaths.contains(lpath)
                            || !com.bolt.browser.ui.BrowserActivity
                                    .CONTAINER_PROFILE_DIR.matcher(lpath).matches()) continue;
                    java.io.File ldir = new java.io.File(root, lpath);
                    if (!ldir.isDirectory()) continue;
                    boolean liveLegacy = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        liveLegacy = CONTAINER_PROFILE_NAMES.containsValue(lname);
                    }
                    if (liveLegacy) continue;
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
```
```java
    /** v1.4.37-beta104 (A3) — app-start sweep (reclaims legacy corpses even
     *  before the next container open; still off the UI thread).
     *  v1.4.37-beta106 (P1): also drops stale slot mappings that no tab or
     *  workspace references (closed-container identities from older builds). */
    public static void sweepContainerProfiles(Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                try { reclaimStaleMappings(app); } catch (Throwable ignored) {}
                int r = pruneContainerProfiles(app);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P1) — stale persisted mappings (no tabs.json /
     *  workspaces.json reference) are abandoned identities: reclaim them. */
    public static int reclaimStaleMappings(Context c) {
        int removed = 0;
        try {
            if (c == null) return 0;
            java.io.File tabs = new java.io.File(c.getFilesDir(), "tabs.json");
            java.io.File ws = new java.io.File(c.getFilesDir(), "workspaces.json");
            if (!tabs.isFile() && !ws.isFile()) return 0;
            String tabsTxt = readTextBounded(tabs, 12L * 1024 * 1024);
            String wsTxt = readTextBounded(ws, 12L * 1024 * 1024);
            if (tabsTxt.isEmpty() && wsTxt.isEmpty()) return 0;
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            if (sp == null) return 0;
            java.util.List<String[]> stale = new java.util.ArrayList<>();
            for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                String k = e.getKey();
                Object v = e.getValue();
                if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                String name = (String) v;
                if (!name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                int slot;
                try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                boolean live;
                synchronized (CONTAINER_PROFILE_NAMES) {
                    live = CONTAINER_PROFILE_NAMES.containsValue(name);
                }
                if (live) continue;
                if (referenced(tabsTxt, name, slot) || referenced(wsTxt, name, slot)) continue;
                stale.add(new String[]{Integer.toString(slot), name});
            }
            for (String[] one : stale) {
                long[] r = reclaimContainerProfile(c, Integer.parseInt(one[0]), one[1]);
                if (r[0] == 1L) removed++;
            }
        } catch (Throwable ignored) {}
        return removed;
    }

    private static boolean referenced(String txt, String name, int slot) {
        if (txt == null || txt.isEmpty()) return false;
        if (name != null && txt.contains('"' + name + '"')) return true;
        return txt.contains("\"pid\":" + slot) || txt.contains("\"pid\": " + slot);
    }

    private static String readTextBounded(java.io.File f, long max) {
        try {
            if (f == null || !f.isFile() || f.length() <= 0) return "";
            long n = Math.min(f.length(), max);
            byte[] raw = new byte[(int) n];
            int off = 0;
            java.io.FileInputStream in = new java.io.FileInputStream(f);
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally { try { in.close(); } catch (Throwable ignored) {} }
            return new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8);
        } catch (Throwable ignored) {}
        return "";
    }

    private static org.json.JSONArray readProfileList(java.io.File registry) {
        try {
            if (registry == null || !registry.isFile() || registry.length() <= 0
                    || registry.length() > 2L * 1024 * 1024) return null;
            String txt = readTextBounded(registry, 2L * 1024 * 1024);
            if (txt.isEmpty()) return null;
            return new org.json.JSONObject(txt).optJSONArray("profile.list");
        } catch (Throwable ignored) {}
        return null;
    }

    private static long deleteTreeCount(java.io.File f) {
        long freed = 0L;
        try {
            if (f == null || !f.exists()) return 0L;
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) freed += deleteTreeCount(k);
                }
            }
            long len = f.isFile() ? f.length() : 0L;
            if (f.delete()) freed += len;
        } catch (Throwable ignored) {}
        return freed;
    }

    /** prune off the UI thread (allocContainerProfileName calls this). */
    private static void scheduleContainerPrune(final Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                int r = pruneContainerProfiles(app);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

```
```java
            // v1.4.37-beta104 (A3) — reclaim abandoned container profiles
            // (including the legacy bolt-container-* corpses) off the UI thread.
            try { com.bolt.browser.core.Tab.sweepContainerProfiles(this); }
            catch (Throwable ignored) {}
            // v1.4.37-beta106 (P1.1/P1.4) — the one-time upgrade deep
            // reclaim + the startup storage breakdown (off the UI thread).
            try { com.bolt.browser.util.StorageTruth.onAppStart(this); }
            catch (Throwable ignored) {}
            registerActivityLifecycleCallbacks(new ActivityLifecycleCallbacks() {
```

### 3.3 STANDING — the beta101 whole-profile seed
```java
    static String[] seedContainerFromMain(Context c, int n,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        String[] out = new String[]{"0", "-", "-", "0", "threw", "0"};
        try {
            if (c == null || n <= 0 || !takeSeedWant(n)) return null;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) {
                out[4] = "no-root"; return out;
            }
            // THE SOURCE: main's own profile dir — the PLAIN app_webview root,
            // "Default/Cookies" or the root "Cookies" (the profile dir is
            // the Cookies file's parent; it also holds Local Storage etc.)
            java.io.File webviewRoot = new java.io.File(dataRoot, "app_webview");
            java.io.File src = null;
            for (java.io.File cand : new java.io.File[]{
                    new java.io.File(new java.io.File(webviewRoot, "Default"), "Cookies"),
                    new java.io.File(webviewRoot, "Cookies")}) {
                if (cand.isFile() && cand.length() > 0) { src = cand; break; }
            }
            if (src == null) { out[4] = "no-source"; return out; }
            java.io.File srcDir = src.getParentFile();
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
                String mappedName = null;
                try { mappedName = containerProfileName(c, n); } catch (Throwable ignored) {}
                long deadline = android.os.SystemClock.elapsedRealtime() + 3000L;
                while (true) {
                    if (kids != null) {
                        for (java.io.File root : kids) {
                            if (!root.isDirectory()
                                    || !isWebViewRootName(root.getName())) continue;
                            java.io.File reg = new java.io.File(root, "pref_store");
                            String found = com.bolt.browser.ui.BrowserActivity
                                    .containerProfileDirFromRegistry(reg,
                                            "bolt-container-" + n);
                            if (found == null && mappedName != null) {
                                found = com.bolt.browser.ui.BrowserActivity
                                        .containerProfileDirFromRegistry(reg, mappedName);
                            }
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
            } else {
                // a session-new dir with no Cookies file but a stray -wal/-shm
                // (Chromium lays an empty store down lazily): clear the siblings
                // so the snapshot copy never lands over a foreign WAL
                boolean snew = false;
                synchronized (SESSION_NEW_DIRS) {
                    snew = SESSION_NEW_DIRS.contains(rel);
                }
                if (snew) {
                    for (String t : new String[]{"-journal", "-wal", "-shm"}) {
                        try { new java.io.File(destDir, "Cookies" + t).delete(); }
                        catch (Throwable ignored) {}
                    }
                }
            }
            if (!destDir.isDirectory()) {
                try { destDir.mkdirs(); } catch (Throwable ignored) {}
                if (!destDir.isDirectory()) { out[4] = "no-dest"; return out; }
            }
            // THE CLONE — main's WHOLE login state: beta93/94's snapshot
            // (a read-only SQLite cursor holds the source while the Cookies
            // DB + -wal + -shm copy) + the storage dirs (DOM/IndexedDB/SW…)
            String lock = copyCookieSnapshot(src, destDir);
            out[3] = lock;
            int storageFiles = copyProfileStorage(srcDir, destDir);
            int files = storageFiles;
            for (String t : new String[]{"", "-wal", "-shm"}) {
                if (new java.io.File(destDir, "Cookies" + t).isFile()) files++;
            }
            // NEVER a half-copied seed: the main DB itself must have landed
            // (a failed "" copy with a stranded -wal would be a corrupt
            // read) — a failure deletes our own partial state and leaves
            // the container EMPTY and isolated
            if (!dest.isFile() || dest.length() <= 0) {
                deleteSeedCopy(destDir);
                out[0] = "0";
                out[5] = "0";
                out[4] = "copy-failed";
                return out;
            }
            out[0] = String.valueOf(files);
            out[5] = String.valueOf(storageFiles);
            out[4] = null;
            return out;
        } catch (Throwable t) {
            out[4] = "threw";
            return out;
        }
    }

```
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
                    copyFileBytes(s, new java.io.File(destDir, "Cookies" + t));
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
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
    }

    /** v1.4.37-beta101 — classic-stream byte copy (API 24-safe; replaces
     *  java.nio.file.Files.copy, which is API 26+). False on any failure. */
    private static boolean copyFileBytes(java.io.File s, java.io.File d) {
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            byte[] buf = new byte[16384];
            in = new java.io.FileInputStream(s);
            out = new java.io.FileOutputStream(d);
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            try { out.getFD().sync(); } catch (Throwable ignored) {}
            return true;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

    // ---- v1.4.37-beta101 (P2) — THE WHOLE-PROFILE STORAGE LEGS ----------
    // Cookies alone are not a login: Google's accounts flow and chess.com
    // bind the browser session to DOM storage / IndexedDB state as well as
    // the cookie jar (the beta100 field: a Cookies-only jar logged Google
    // out with "problem with your cookies" and chess.com with "you're
    // logged out"). Copy the storage dirs main's logged-in sites wrote —
    // byte-level, BEFORE the container WebView attaches. Bounded: a dir
    // over SEED_DIR_CAP (or the running total over SEED_TOTAL_CAP) is
    // skipped WHOLE (never a half-copied LevelDB); LOCK/LOG files are not
    // copied; symlinks are never followed (read through File.isFile).

    private static final String[] SEED_STORAGE_DIRS = {
            "Local Storage", "Session Storage", "IndexedDB", "databases",
            "Service Worker", "blob_storage", "shared_proto_db"
    };
    private static final long SEED_DIR_CAP = 24L * 1024L * 1024L;
    private static final long SEED_TOTAL_CAP = 48L * 1024L * 1024L;

    /** copy main's storage dirs into the fresh container profile dir;
     *  returns the number of files copied. */
    private static int copyProfileStorage(java.io.File srcDir, java.io.File destDir) {
        int copied = 0;
        if (srcDir == null || destDir == null || !srcDir.isDirectory()) return 0;
        long total = 0L;
        for (String name : SEED_STORAGE_DIRS) {
            java.io.File s = new java.io.File(srcDir, name);
            if (!s.isDirectory()) continue;
            long sz = dirSize(s, 0L);
            if (sz <= 0L || sz > SEED_DIR_CAP || total + sz > SEED_TOTAL_CAP) continue;
            int n = copyTree(s, new java.io.File(destDir, name), 4000);
            if (n > 0) { copied += n; total += sz; }
        }
        return copied;
    }

    private static long dirSize(java.io.File f, long acc) {
        try {
            if (f == null || acc > SEED_DIR_CAP) return acc;
            if (f.isFile()) return acc + Math.max(0L, f.length());
            java.io.File[] kids = f.listFiles();
            if (kids != null) {
                for (java.io.File k : kids) acc = dirSize(k, acc);
            }
        } catch (Throwable ignored) {}
        return acc;
    }

    /** the bounded recursive copy (classic streams — API 24-safe; returns
     *  the number of files copied, never throws). */
    private static int copyTree(java.io.File s, java.io.File d, int budget) {
        if (budget <= 0) return 0;
        int n = 0;
        try {
            if (s.isFile()) {
                String nm = s.getName();
                if ("LOCK".equals(nm) || "LOG".equals(nm) || "LOG.old".equals(nm)) return 0;
                if (d.getParentFile() != null && !d.getParentFile().isDirectory()) {
                    d.getParentFile().mkdirs();
                }
                byte[] buf = new byte[16384];
                java.io.FileInputStream in = new java.io.FileInputStream(s);
                try {
                    java.io.FileOutputStream out = new java.io.FileOutputStream(d);
                    try {
                        int r;
                        while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
                        try { out.getFD().sync(); } catch (Throwable ignored) {}
                    } finally { try { out.close(); } catch (Throwable ignored) {} }
                } finally { try { in.close(); } catch (Throwable ignored) {} }
                return 1;
            }
            if (s.isDirectory()) {
                if (!d.isDirectory()) d.mkdirs();
                java.io.File[] kids = s.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) {
                        if (n >= budget) break;
                        n += copyTree(k, new java.io.File(d, k.getName()), budget - n);
                    }
                }
            }
        } catch (Throwable ignored) {}
        return n;
    }

    /** delete a partial seed (only the paths the seed wrote) so a failed
     *  copy leaves the container EMPTY and isolated. */
    private static void deleteSeedCopy(java.io.File destDir) {
        if (destDir == null) return;
        for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
            try { new java.io.File(destDir, "Cookies" + t).delete(); }
            catch (Throwable ignored) {}
        }
        for (String name : SEED_STORAGE_DIRS) {
            try { deleteTree(new java.io.File(destDir, name)); } catch (Throwable ignored) {}
        }
    }

    private static void deleteTree(java.io.File f) {
        try {
            if (f == null || !f.exists()) return;
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) deleteTree(k);
                }
            }
            f.delete();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P1) — delete a tree and return the bytes freed. */
    private static long wipeTreeCount(java.io.File f) {
        return deleteTreeCount(f);
    }

```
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
                                        + " store=" + seed[5]
                                : "container seed clone skip=" + seed[4]);
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            MutableContextWrapper wctx =
```

### 3.4 A1/A2 — container open, picker, Fresh guard, honest toasts/diag
```java
    protected int nextFreeContainerId() {
        return nextContainerId(false);
    }

    /** v1.4.37-beta104 (A1 fix) — slot for a NEW (Fresh) container: a free
     *  live/workspace slot that ALSO has no persisted identity. A closed
     *  container keeps its slot's saved logins; a Fresh open gets a new slot. */
    protected int nextFreshContainerId() {
        return nextContainerId(true);
    }

    private int nextContainerId(boolean skipPersisted) {
        boolean[] used = new boolean[21];
        synchronized (tm.tabs) {
            for (int i = 0; i < tm.tabs.size(); i++) {
                Tab o = tm.tabs.get(i);
                if (o != null && o.profileId >= 1 && o.profileId <= 20) used[o.profileId] = true;
            }
        }
        // v1.4.37-beta104 (A2): reserving slot ids across saved workspace
        // tabs stops two workspaces opening containers on the SAME id.
        try {
            for (com.bolt.browser.util.Workspaces.Space sp
                    : com.bolt.browser.util.Workspaces.list(this)) {
                for (org.json.JSONObject o : sp.rawTabs) {
                    int pd = o.optInt("pid", 0);
                    if (pd >= 1 && pd <= 20) used[pd] = true;
                }
            }
        } catch (Throwable ignored) {}
        if (skipPersisted) {
            try {
                return com.bolt.browser.core.Tab.freshContainerSlot(this, used);
            } catch (Throwable ignored) {}
        }
        for (int i = 1; i <= 20; i++) if (!used[i]) return i;
        return 21;
    }

    protected void openNextContainerTab() {
        try {
            final int next = nextFreeContainerId();
            if (next > 20) {
                Fx.toast(this, "All 20 containers are in use — close a container tab first");
                return;
            }
            // v1.4.37-beta106 (P1) — THE REOPEN DOOR IS RETIRED (owner's
            // law: undo tab is enough for accidental closes; a closed
            // container's storage is reclaimed and its identity is gone).
            // The picker always offers the two NEW-container doors only.
            // v1.4.37-beta38 (P3) — THE HONEST DOOR: when this WebView build
            // lacks MULTI_PROFILE, a "container" tab CANNOT isolate.
            final boolean mp = Tab.containerProfilesSupported(this);
            String title = "Container " + next
                    + (mp ? "" : " — this WebView can't isolate (same cookies)");
            String[] opts = new String[]{
                    "Copy of main — keep your logins, isolated from main",
                    "Fresh — an empty cookie jar (log into another account)"
            };
            com.bolt.browser.util.Ui.choiceSheet(this, title, opts,
                    -1, pick -> {
                        if (pick < 0) return;
                        openContainerTab(next, pick == 0);
                    });
        } catch (Throwable t) {
            try { Fx.toast(this, "Couldn't open a container tab"); } catch (Throwable ignored) {}
        }
    }

```
```java
    protected void openContainerTab(int n, boolean copyMain) {
        try {
            if (n < 1 || n > 20) {
                Fx.toast(this, "All 20 containers are in use — close a container tab first");
                return;
            }
            int at = Math.max(0, tm.active);
            boolean sharedSlot = false;
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    Tab o = tm.tabs.get(i);
                    if (o != null && o.profileId == n) { sharedSlot = true; break; }
                }
            }
            // v1.4.37-beta104 (A1): a slot WITH a persisted identity reattaches
            // its own jar (close+reopen keeps the container's own account);
            // only a brand-new slot allocates a new profile name.
            boolean existingProfile = sharedSlot
                    || com.bolt.browser.core.Tab.hasContainerProfile(this, n);
            // v1.4.37-beta104 (A1 fix): a FRESH open must never wipe a
            // persisted identity. A closed container keeps its slot's saved
            // logins; Fresh routes to a brand-new slot/profile instead.
            if (!copyMain && existingProfile) {
                int fresh = nextFreshContainerId();
                if (fresh > 20) {
                    Fx.toast(this, "All 20 container slots are in use — close a container tab first");
                    return;
                }
                n = fresh;
                sharedSlot = false;
                existingProfile = false;
            }
            final int slot = n;
            Tab t = tm.newTabAt(at + 1);
            if (t == null) return;
            t.profileId = n;
            t.isHome = true;
            // v1.4.37-beta101 (P1) — EVERY container open gets a BRAND-NEW
            // WebView profile name for its slot (persisted): the profile dir
            // is born new, the directory-diff seed resolves it, and the
            // legacy beta92-100 "bolt-container-<n>" jars are never reused.
            if (!sharedSlot && !existingProfile && Tab.containerProfilesSupported(this)) {
                com.bolt.browser.core.Tab.allocContainerProfileName(this, n);
            }
            if (Tab.containerProfilesSupported(this)) {
                t.containerProfile = com.bolt.browser.core.Tab.containerProfileName(this, n);
            }
```
```java
            t.profileId = n;
            t.isHome = true;
            // v1.4.37-beta101 (P1) — EVERY container open gets a BRAND-NEW
            // WebView profile name for its slot (persisted): the profile dir
            // is born new, the directory-diff seed resolves it, and the
            // legacy beta92-100 "bolt-container-<n>" jars are never reused.
            if (!sharedSlot && !existingProfile && Tab.containerProfilesSupported(this)) {
                com.bolt.browser.core.Tab.allocContainerProfileName(this, n);
            }
            if (Tab.containerProfilesSupported(this)) {
                t.containerProfile = com.bolt.browser.core.Tab.containerProfileName(this, n);
            }
            // Always clear stale injection flags for this slot first.
            synchronized (containerCookieInject) { containerCookieInject.remove(n); }
```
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
                    if (existingProfile) {
                        // v1.4.37-beta104 (A1): an existing container keeps
                        // its OWN session — never re-seeded from main.
                        Tab.withdrawSeedClone(n);
                        seedSet(n, SEED_DONE);
                        seedCountdown(n);
                    } else {
                        Tab.armSeedClone(n);
                        seedSet(n, SEED_PENDING);
                        armSeedLatch(n);
                    }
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
                if (!shared && !existingProfile) {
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
```java
            final boolean mp = Tab.containerProfilesSupported(this);
            if (copyMain && mp && existingProfile) {
                Fx.toast(this, "Container " + n
                        + " — isolated, kept its own saved session");
            } else if (copyMain && mp) {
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
                String mode = copyMain
                        ? (existingProfile ? "copy jar=reattached" : "copy jar=seeded")
                        : "fresh jar=isolated";
                com.bolt.browser.util.Diag.log(this, "container open n=" + n
                        + " mode=" + mode
                        + " existing=" + (existingProfile ? 1 : 0)
                        + " multiprofile=" + (mp ? 1 : 0));
            } catch (Throwable ignored) {}
```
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
```java
    protected void containerSeedReadback(final int n) {
        ui.post(() -> {
            final String[] err = new String[1];
            // v1.4.37-beta101 (P1) — read the container's MAPPED profile manager
            final String pname = com.bolt.browser.core.Tab.containerProfileName(this, n);
            final android.webkit.CookieManager cm =
                    resolveContainerCookieManager(pname, false, err);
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
```java
                    case "cpn": {
                        // v1.4.37-beta104 (A1/A2) — persistent profile identity
                        String cp = jr.nextString();
                        if (cp.startsWith(Tab.CONTAINER_PROFILE_PREFIX)
                                && cp.length() <= 128) {
                            t.containerProfile = cp;
                        }
                        break;
                    }
```

### 3.5 A4 — workspace back-history + cpn restore
```kotlin
    /** v1.4.37-beta104 (A2/A4) — restore the tab's persistent container
     *  profile identity and its back-history blob from a saved JSON shape. */
    @JvmStatic
    fun restoreTabIdentity(o: JSONObject, t: com.bolt.browser.core.Tab) {
        try {
            val cp = o.optString("cpn", "")
            if (cp.startsWith(com.bolt.browser.core.Tab.CONTAINER_PROFILE_PREFIX)
                    && cp.length <= 128) {
                t.containerProfile = cp
            }
            val hb = o.optString("hist", "")
            if (hb.isNotEmpty() && hb.length <= 131072) t.histBlob = hb
        } catch (ignored: Throwable) {}
    }

```
```kotlin
                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }
                Workspaces.restoreTabIdentity(o, t)
```

### 3.6 C1-C13 — Android 12-14 compatibility
```xml
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />
    <uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />
    <uses-permission android:name="android.permission.VIBRATE" />
```
```java
            androidx.core.content.ContextCompat.registerReceiver(this, screenRx, f,
                    androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED);
```
```java
            // v1.4.37-beta104 (C6): explicit mediaPlayback type via
            // ServiceCompat (Android 14 requires the type at start).
            androidx.core.app.ServiceCompat.startForeground(this, NOTIF_ID, build(),
                    Build.VERSION.SDK_INT >= 29
                            ? android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK : 0);
```
```java
            // v1.4.37-beta104 (C8): Android 12+ exact-alarm permission gate.
            boolean exact = Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms();
            if (exact) {
                am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,
                        System.currentTimeMillis() + WATCHDOG_MS, watchdogPi(c));
            } else {
                am.set(AlarmManager.RTC_WAKEUP,
                        System.currentTimeMillis() + WATCHDOG_MS, watchdogPi(c));
            }
```
```java
                androidx.core.content.ContextCompat.registerReceiver(this, noisy,
                        new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY),
                        androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED);
```

### 3.7 STANDING — beta103 API-24 safe forms + import keep
```java
    /** v1.4.37-beta103 (P1) — API-24-safe file read (java.nio.file.Files
     *  is API 26+; on Android 7.x tail() threw and the copied log came back
     *  empty). Never throws; null on any failure. */
    private static byte[] readFileBytes(File f) {
        java.io.FileInputStream in = null;
        try {
            in = new java.io.FileInputStream(f);
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream(
                    (int) Math.min(Math.max(0L, f.length()), 1024L * 1024L) + 64);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            return out.toByteArray();
        } catch (Throwable t) {
            return null;
        } finally {
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

```
```java
        boolean[] failed = new boolean[1];
        int n = moveTree(staging, base, 0, failed);
        // v1.4.37-beta103 (P1) — only remove the staging tree when every
        // file moved: a refused move stays staged for the next start (the
        // old unconditional deleteTree dropped unmoved files — import data
        // loss).
        if (!failed[0]) deleteTree(staging);
        try {
            com.bolt.browser.util.Diag.logSync(this, failed[0]
                    ? "import applied " + n + " files (some stayed staged)"
                    : "import applied " + n + " files");
        } catch (Throwable ignored) {}
    }

    private static int moveTree(java.io.File srcDir, java.io.File dstDir, int n,
            boolean[] failed) {
        java.io.File[] fs = srcDir.listFiles();
        if (fs == null) return n;
        for (java.io.File f : fs) {
            if (f.isDirectory()) {
                n = moveTree(f, new java.io.File(dstDir, f.getName()), n, failed);
                try { f.delete(); } catch (Throwable ignored) {}
            } else {
                try {
                    java.io.File dst = new java.io.File(dstDir, f.getName());
                    dst.getParentFile().mkdirs();
                    if (dst.isDirectory()) { failed[0] = true; continue; }   // never trade a dir for a file
                    if (moveFileReplace(f, dst)) n++;
                    else failed[0] = true;
                } catch (Throwable ignored) { failed[0] = true; }
            }
        }
        return n;
    }

    /** v1.4.37-beta103 (P1) — API-24-safe move-over: renameTo first (same
     *  filesystem -> atomic overwrite), classic-stream copy fallback.
     *  the nio Files API is API 26+ (minSdk is 24: the old import
     *  failed on Android 7.x; only the caller's source delete remains). */
    private static boolean moveFileReplace(java.io.File src, java.io.File dst) {
        try {
            if (src.renameTo(dst)) return true;
        } catch (Throwable ignored) {}
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            in = new java.io.FileInputStream(src);
            out = new java.io.FileOutputStream(dst);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            try { out.getFD().sync(); } catch (Throwable ignored) {}
            try { out.close(); } catch (Throwable ignored) {}
            out = null;
            try { in.close(); } catch (Throwable ignored) {}
            in = null;
            return true;
        } catch (Throwable t) {
            try { dst.delete(); } catch (Throwable ignored) {}
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

```
```kotlin
            val target = encFile(c)
            // v1.4.37-beta103 (P1) — API-24-safe atomic replace: same-dir
            // renameTo (rename(2) overwrites atomically); classic-stream
            // copy fallback when the rename is refused. The old nio call is
            // API 26+ (minSdk is 24): on Android 7.x it threw and every
            // vault save failed.
            if (!tmp.renameTo(target)) {
                FileOutputStream(target).use {
                    it.write(out)
                    try { it.fd.sync() } catch (_: Throwable) {}
                }
                try { tmp.delete() } catch (_: Throwable) {}
            }
```
```java
            // v1.4.37-beta103 (P1) — API-24-safe join (String.join is API 26+)
            StringBuilder j = new StringBuilder();
            for (String t : toks) {
                if (j.length() > 0) j.append(',');
                j.append(t);
            }
            return (allow ? "@@" : "") + pat + "$" + j;
```
```java
    protected final java.lang.ThreadLocal<int[]> containerCopyAttrs =
            new java.lang.ThreadLocal<int[]>() {
                @Override
                protected int[] initialValue() { return new int[2]; }
```
```java
                    if (!bases.isEmpty()) {
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "spec preconnect serp top=" + bases.size()
                                + " hosts=" + android.text.TextUtils.join(",", bases));
```
```kotlin
        // v1.4.37-beta103 (P1) — API-24-safe clock (java.time is API 26+;
        // on Android 7.x scheduled() threw NoSuchClassDefFoundError).
        val cal = java.util.Calendar.getInstance()
        val now = cal.get(java.util.Calendar.HOUR_OF_DAY) * 60
                + cal.get(java.util.Calendar.MINUTE)
```
```java
    // v1.4.37-beta103 (P1) — API-24-safe set (ConcurrentHashMap.newKeySet is API 26+)
    private static final Set<String> CAPTCHA_PAGES =
            java.util.Collections.newSetFromMap(new ConcurrentHashMap<String, Boolean>());
```
```java
            androidx.core.content.ContextCompat.startForegroundService(c, i);
```

### 3.8 THE PROBES
```java
    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable
     *  across reopens: hasContainerProfile true + containerProfileName
     *  returns the SAME name instead of allocating a new one. */
    @Test
    public void hasContainerProfile_tracksPersistedIdentity() throws Exception {
        assertTrue("no identity yet", !Tab.hasContainerProfile(ctx, 81));
        String a = Tab.containerProfileName(ctx, 81);
        assertNotNull(a);
        assertTrue("a persisted identity exists after the first open",
                Tab.hasContainerProfile(ctx, 81));
        assertEquals("reopen reattaches the SAME profile", a,
                Tab.containerProfileName(ctx, 81));
        // v1.4.37-beta104 (A1 fix) — Fresh never lands on a persisted slot
        // and never clears its saved identity: reserve every slot 1..20
        // except 7, persist 7, and check the Fresh chooser skips it.
        String saved = Tab.containerProfileName(ctx, 7);
        assertTrue("slot 7 has a persisted identity",
                Tab.hasContainerProfile(ctx, 7));
        boolean[] allBut7 = new boolean[21];
        for (int i = 1; i <= 20; i++) if (i != 7) allBut7[i] = true;
        assertEquals("Fresh refuses a slot with a saved identity", 21,
                Tab.freshContainerSlot(ctx, allBut7));
        boolean[] none = new boolean[21];
        assertTrue("Fresh picks a free slot without an identity",
                Tab.freshContainerSlot(ctx, none) != 7);
        assertEquals("the saved identity is still intact", saved,
                Tab.containerProfileName(ctx, 7));
    }

    /** v1.4.37-beta104 (A2) — the container profile name rides Tab.toJson
     *  ("cpn") so workspace snapshots never swap two containers' jars. */
    @Test
    public void tabJson_carriesContainerProfileName() throws Exception {
        Tab t = new Tab();
        t.profileId = 82;
        t.containerProfile = Tab.CONTAINER_PROFILE_PREFIX + "82-tab-1";
        org.json.JSONObject o = t.toJson();
        assertEquals("the tab carries its persistent profile name",
                t.containerProfile, o.optString("cpn", ""));
    }

    /** v1.4.37-beta104 (A3) — registered legacy bolt-container-* dirs are
     *  reclaimed by the sweep (the 43 MB of abandoned beta92-100 jars). */
    @Test
    public void legacyContainerProfiles_areReclaimedOnSweep() throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"bolt-container-91\", \"path\": \"Profile 91\"},"
                + "{\"name\": \"some-other\", \"path\": \"Profile 92\"}]}");
        w.close();
        writeText(new File(new File(webviewRoot, "Profile 91"), "Cookies"), "x");
        writeText(new File(new File(webviewRoot, "Profile 92"), "Cookies"), "x");
        assertEquals("the legacy dir was reclaimed", 1,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("legacy dir gone",
                !new File(webviewRoot, "Profile 91").exists());
        assertTrue("foreign profile stays",
                new File(new File(webviewRoot, "Profile 92"), "Cookies").isFile());
    }

```
```java
    @Test
    public void restoreTabIdentity_restoresHistAndContainerProfile() throws Exception {
        JSONObject o = new JSONObject();
        o.put("pid", 7);
        o.put("cpn", Tab.CONTAINER_PROFILE_PREFIX + "7-ws-1");
        o.put("hist", "HISTORY-BLOB");
        Tab t = new Tab();
        t.profileId = 7;
        Workspaces.restoreTabIdentity(o, t);
        assertEquals("container profile restored",
                Tab.CONTAINER_PROFILE_PREFIX + "7-ws-1", t.containerProfile);
        assertEquals("back-history restored", "HISTORY-BLOB", t.histBlob);
    }
```
```java
    /** THE DIAG TAIL PROBE — the API-safe reader returns the written line. */
    @Test
    public void diagTail_returnsWrittenLine() throws Exception {
        // write the live log file directly (tail reads it through the
        // API-safe readFileBytes; no static Diag buffer needed in the test)
        java.io.File f = new java.io.File(ctx.getFilesDir(), "diag.log");
        java.io.FileOutputStream out = new java.io.FileOutputStream(f);
        try {
            out.write("compat probe line 103\n".getBytes("UTF-8"));
        } finally {
            out.close();
        }
        String t = Diag.tail(ctx, 8192);
        assertTrue("the tail carries the line: " + t, t.contains("compat probe line 103"));
    }

    /** THE NIGHT-SCREEN PROBE — the schedule resolves with the API-safe clock. */
    @Test
    public void nightScreenScheduled_resolvesWithoutThrowing() {
        Prefs p = Prefs.get(ctx);
        p.set(NightScreen.PREF_AUTO, false);
        p.set(NightScreen.PREF_ON, true);
        assertTrue("manual on", NightScreen.scheduled(ctx));
        p.set(NightScreen.PREF_ON, false);
        assertFalse("manual off", NightScreen.scheduled(ctx));
        p.set(NightScreen.PREF_AUTO, true);
        p.set(NightScreen.PREF_FROM, "00:00");
        p.set(NightScreen.PREF_TO, "00:00");
        p.set(NightScreen.PREF_ON, true);
        assertTrue("equal window falls back to the master toggle",
                NightScreen.scheduled(ctx));
    }

    /** THE CAPTCHA SET PROBE — the API-safe concurrent set is first-seen only. */
    @Test
    public void shieldCaptcha_notesFirstSeenOnly() {
        String base = "compat-captcha.example";
        assertFalse(ShieldCompat.captchaSeen(base));
        assertTrue(ShieldCompat.noteRequest(base,
                "https://compat-captcha.example/cdn-cgi/challenge-platform/h/b/orchestrate/chl_page/v1"));
        assertTrue(ShieldCompat.captchaSeen(base));
        assertFalse("second sighting is not news",
                ShieldCompat.noteRequest(base,
                        "https://compat-captcha.example/cdn-cgi/challenge-platform/x"));
    }
```
```java
    /** v1.4.37-beta101 (P2) — the WHOLE-PROFILE seed: main's DOM/storage
     *  trees (Local Storage, IndexedDB, Service Worker...) land beside the
     *  Cookies DB in the dest profile dir; LOCK files are not copied; main's
     *  own tree is untouched. Cookies alone left Google at "problem with
     *  your cookies" and chess.com at "you're logged out". */
    @Test
    public void wholeProfileSeed_copiesStorageDirsBesideCookies() throws Exception {
        makeMainJar(2);
        File srcProfile = new File(webviewRoot, "Default");
        File local = new File(new File(srcProfile, "Local Storage"), "leveldb");
        local.mkdirs();
        writeText(new File(local, "CURRENT"), "MANIFEST-000001\n");
        writeText(new File(local, "000003.log"), "zai=account-A");
        writeText(new File(local, "LOCK"), "");
        File idb = new File(new File(srcProfile, "IndexedDB"),
                "https_chess.com_0.indexeddb.leveldb");
        idb.mkdirs();
        writeText(new File(idb, "CURRENT"), "MANIFEST-000001\n");
        new File(webviewRoot, "Profile 41").mkdirs();
        Tab.armSeedClone(41);
        String[] out = Tab.seedContainerFromMain(ctx, 41, emptyBefore());
        assertNotNull(out);
        assertNull("seed succeeded: " + out[4], out[4]);
        assertEquals("cookies + 3 storage files", "4", out[0]);
        assertEquals("3 storage files", "3", out[5]);
        File dest = new File(webviewRoot, "Profile 41");
        File destLocal = new File(new File(dest, "Local Storage"), "leveldb");
        assertTrue("Local Storage CURRENT copied", new File(destLocal, "CURRENT").isFile());
        assertEquals("the log bytes are copied verbatim", "zai=account-A",
                readText(new File(destLocal, "000003.log")));
        assertTrue("LOCK files are never copied", !new File(destLocal, "LOCK").exists());
        assertTrue("IndexedDB copied", new File(new File(dest,
                "IndexedDB/https_chess.com_0.indexeddb.leveldb"), "CURRENT").isFile());
        assertEquals("the jar copied too", 2L, rowCount(new File(dest, "Cookies")));
        assertTrue("main's Local Storage is untouched", new File(local, "LOCK").isFile());
    }

    /** v1.4.37-beta101 (P1) — EVERY open allocates a BRAND-NEW profile name
     *  in the beta101 namespace ("bolt-cv2-<slot>-<gen>"), persisted per slot
     *  (commit) and unique per open — a legacy "bolt-container-<n>" jar is
     *  never selected for a new open. */
    @Test
    public void containerProfileNames_areNewNamespace_uniqueAndPersisted() throws Exception {
        String a = Tab.allocContainerProfileName(ctx, 51);
        assertNotNull(a);
        assertTrue("new namespace: " + a,
                a.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "51-"));
        assertTrue("never the legacy name", !a.equals("bolt-container-51"));
        String b = Tab.allocContainerProfileName(ctx, 51);
        assertTrue("a second open allocates a NEW name: " + b, !a.equals(b));
        assertTrue(b.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "51-"));
        assertEquals("the slot resolves the latest allocated name", b,
                Tab.containerProfileName(ctx, 51));
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        assertEquals("persisted synchronously", b, sp.getString("p51", null));
        String c = Tab.allocContainerProfileName(ctx, 52);
        assertTrue(c.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "52-"));
        assertTrue("different slots carry different names", !c.equals(b));
    }

    /** v1.4.37-beta101 (P1) — a slot restored with NO beta101 mapping (a
     *  legacy "bolt-container-<n>" tab) lazily allocates a NEW-namespace
     *  empty profile instead of re-attaching the poisoned legacy jar. */
    @Test
    public void unmappedSlot_allocatesANewNamespaceProfile() throws Exception {
        String n = Tab.containerProfileName(ctx, 53);
        assertNotNull(n);
        assertTrue("a restored legacy slot never resolves to the old jar: " + n,
                n.startsWith(Tab.CONTAINER_PROFILE_PREFIX + "53-"));
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        assertEquals(n, sp.getString("p53", null));
    }

```
```java
    /** v1.4.37-beta102 (P1) / beta104 (A3) — THE ORPHAN SWEEP: a registered
     *  bolt-cv2-* profile that is NOT any slot's current mapping is deleted;
     *  the mapped name and foreign/unregistered dirs stay. beta104 also
     *  reclaims registered legacy bolt-container-* dirs. */
    @Test
    public void orphanedContainerProfiles_arePruned_mappedOnesKept() throws Exception {
        // the slot's current mapping, persisted straight (no alloc → no
        // background sweep racing this fixture)
        String kept = Tab.CONTAINER_PROFILE_PREFIX + "61-kept-0";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p61", kept).commit();
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 99, \"profile.list\":["
                + "{\"name\": \"Default\", \"path\": \"Default\"},"
                + "{\"name\": \"" + kept + "\", \"path\": \"Profile 60\"},"
                + "{\"name\": \"bolt-cv2-60-old-1\", \"path\": \"Profile 61\"},"
                + "{\"name\": \"bolt-container-60\", \"path\": \"Profile 62\"},"
                + "{\"name\": \"some-other-profile\", \"path\": \"Profile 63\"}]}");
        w.close();
        for (int k = 60; k <= 63; k++) {
            writeText(new File(new File(webviewRoot, "Profile " + k), "Cookies"), "x");
        }
        new File(webviewRoot, "Profile 64").mkdirs();   // unregistered stray
        int removed = Tab.pruneContainerProfiles(ctx);
        assertEquals("the orphan + the legacy corpse were pruned", 2, removed);
        assertTrue("the orphan dir is gone",
                !new File(webviewRoot, "Profile 61").exists());
        assertTrue("the mapped profile stays",
                new File(new File(webviewRoot, "Profile 60"), "Cookies").isFile());
        assertTrue("the legacy bolt-container-* profile is reclaimed",
                !new File(webviewRoot, "Profile 62").exists());
        assertTrue("a foreign namespace profile stays",
                new File(new File(webviewRoot, "Profile 63"), "Cookies").isFile());
        assertTrue("an unregistered stray dir stays",
                new File(webviewRoot, "Profile 64").isDirectory());
    }

    /** v1.4.37-beta102 (P1) — an unreadable registry skips that root: the
     *  sweep never guesses and never deletes on a bad read. */
    @Test
    public void prune_skipsUnreadableRegistry_neverDeletes() throws Exception {
        writeText(new File(webviewRoot, "pref_store"), "not json at all");
        writeText(new File(new File(webviewRoot, "Profile 71"), "Cookies"), "x");
        assertEquals("nothing pruned from an unreadable registry", 0,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("the dir stays", new File(webviewRoot, "Profile 71").isDirectory());
    }

    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable
     *  across reopens: hasContainerProfile true + containerProfileName
     *  returns the SAME name instead of allocating a new one. */
    @Test
    public void hasContainerProfile_tracksPersistedIdentity() throws Exception {
        assertTrue("no identity yet", !Tab.hasContainerProfile(ctx, 81));
        String a = Tab.containerProfileName(ctx, 81);
        assertNotNull(a);
        assertTrue("a persisted identity exists after the first open",
                Tab.hasContainerProfile(ctx, 81));
        assertEquals("reopen reattaches the SAME profile", a,
                Tab.containerProfileName(ctx, 81));
        // v1.4.37-beta104 (A1 fix) — Fresh never lands on a persisted slot
        // and never clears its saved identity: reserve every slot 1..20
        // except 7, persist 7, and check the Fresh chooser skips it.
        String saved = Tab.containerProfileName(ctx, 7);
        assertTrue("slot 7 has a persisted identity",
                Tab.hasContainerProfile(ctx, 7));
        boolean[] allBut7 = new boolean[21];
        for (int i = 1; i <= 20; i++) if (i != 7) allBut7[i] = true;
        assertEquals("Fresh refuses a slot with a saved identity", 21,
                Tab.freshContainerSlot(ctx, allBut7));
        boolean[] none = new boolean[21];
        assertTrue("Fresh picks a free slot without an identity",
                Tab.freshContainerSlot(ctx, none) != 7);
        assertEquals("the saved identity is still intact", saved,
                Tab.containerProfileName(ctx, 7));
    }

    /** v1.4.37-beta104 (A2) — the container profile name rides Tab.toJson
     *  ("cpn") so workspace snapshots never swap two containers' jars. */
    @Test
    public void tabJson_carriesContainerProfileName() throws Exception {
        Tab t = new Tab();
        t.profileId = 82;
        t.containerProfile = Tab.CONTAINER_PROFILE_PREFIX + "82-tab-1";
        org.json.JSONObject o = t.toJson();
        assertEquals("the tab carries its persistent profile name",
                t.containerProfile, o.optString("cpn", ""));
    }

    /** v1.4.37-beta104 (A3) — registered legacy bolt-container-* dirs are
     *  reclaimed by the sweep (the 43 MB of abandoned beta92-100 jars). */
    @Test
    public void legacyContainerProfiles_areReclaimedOnSweep() throws Exception {
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"bolt-container-91\", \"path\": \"Profile 91\"},"
                + "{\"name\": \"some-other\", \"path\": \"Profile 92\"}]}");
        w.close();
        writeText(new File(new File(webviewRoot, "Profile 91"), "Cookies"), "x");
        writeText(new File(new File(webviewRoot, "Profile 92"), "Cookies"), "x");
        assertEquals("the legacy dir was reclaimed", 1,
                Tab.pruneContainerProfiles(ctx));
        assertTrue("legacy dir gone",
                !new File(webviewRoot, "Profile 91").exists());
        assertTrue("foreign profile stays",
                new File(new File(webviewRoot, "Profile 92"), "Cookies").isFile());
    }

    /** v1.4.37-beta102 (P2) — seedCopyArmed reflects the one-shot copy want
     *  (the no-wait door reads it): false -> armed true -> consumed false;
     *  a withdrawn (Fresh) arm reads false too. */
    @Test
    public void seedCopyArmed_tracksTheOneShotWant() throws Exception {
        int n = 72;
        assertTrue("nothing armed yet", !Tab.seedCopyArmed(n));
        Tab.armSeedClone(n);
        assertTrue("armed", Tab.seedCopyArmed(n));
        assertTrue("the one-shot take consumes it", Tab.takeSeedWant(n));
        assertTrue("consumed -> not armed", !Tab.seedCopyArmed(n));
        Tab.armSeedClone(n);
        Tab.withdrawSeedClone(n);
        assertTrue("withdrawn (Fresh) -> not armed", !Tab.seedCopyArmed(n));
    }

```
```java
    public static void main(String[] args) {
        // MAIN's whole logged-in profile: Cookies + DOM storage + IndexedDB
        makeRoot("app_webview");
        Map<String, String> main = makeProfileDir("app_webview", "Default");
        main.put("Cookies", "GOOGLE=__Secure-1PSID.v1; SID.v1; CHESS=session.v1");
        main.put("Local Storage", "zai-token-account-A");
        main.put("IndexedDB", "chess-session-A");
        registry.put("Default", "Default");
        // a legacy POISONED jar from beta95-100 sits in the old namespace
        Map<String, String> legacy = makeProfileDir("app_webview", "Profile 2");
        legacy.put("Cookies", "GOOGLE=half-copied-poison");

        System.out.println("P1 — every open gets a brand-new profile name (legacy jars abandoned)");
        SimTab copy = new SimTab();
        copy.open(2, true);
        need(copy.profileName.startsWith(CONTAINER_PROFILE_PREFIX),
                "a COPY open allocates the NEW namespace (bolt-cv2-<slot>-<gen>)");
        need(!("bolt-container-2").equals(copy.profileName),
                "the legacy jar name is never reused");
        need(copy.buildWeb(true).equals("container") && copy.setProfileCalls == 1,
                "a COPY container setProfile (its own profile — never the default jar)");
        String[] out = seedOutcome.get(2);
        need(out != null && out[4] == null && "new-dir".equals(out[2]),
                "the first seed resolved via the dir-diff (via=new-dir) — NEVER unresolved");
        Map<String, String> containerJar = roots.get("app_webview").get(out[1]);
        need(containerJar != null && !("Profile 2".equals(out[1])),
                "the dest is a brand-new Profile dir (not the legacy poisoned one)");
        need("GOOGLE=half-copied-poison".equals(legacy.get("Cookies")),
                "the legacy poisoned jar is untouched and never attached");
        need(containerJar.get("Cookies").equals(main.get("Cookies")),
                "the seed copies main's Cookies byte-exact (no decrypt, no getCookie snapshot)");
        need("zai-token-account-A".equals(containerJar.get("Local Storage")),
                "the WHOLE-profile seed copies Local Storage (a session is not just cookies)");
        need("chess-session-A".equals(containerJar.get("IndexedDB")),
                "the WHOLE-profile seed copies IndexedDB");
        need("2".equals(out[5]), "the seed counted its storage parts (store=2)");

        SimTab fresh = new SimTab();
        fresh.open(6, false);
        need(fresh.buildWeb(true).equals("container") && fresh.setProfileCalls == 1,
                "a FRESH container setProfile (isolated, empty)");
        need(fresh.profileName.startsWith(CONTAINER_PROFILE_PREFIX)
                        && !fresh.profileName.equals(copy.profileName),
                "the FRESH open also allocates its own new profile name");
        need(!fresh.savedJson.contains("cic") && !copy.savedJson.contains("cic"),
                "tabs.json carries NO copy flag (the beta99 \"cic\" key is gone)");
        SimTab plain = new SimTab();
        need(plain.buildWeb(true).equals("default"),
                "an ordinary tab keeps the default jar (no container branch)");

        System.out.println("P2 — the gate: a populated jar is never overwritten");
        // main ROTATES while the container lives; the container keeps v1
        main.put("Cookies", "GOOGLE=__Secure-1PSID.v2; SID.v2; CHESS=session.v2");
        need(containerJar.get("Cookies").contains("v1"),
                "main's rotation does NOT rewrite the seeded jar (it evolves independently)");
        // a SECOND copy open on the SAME slot gets a NEW name + NEW dir, so the
        // seeded container's dir is never a seed target again
        SimTab againCopy = new SimTab();
        againCopy.open(2, true);
        need(againCopy.buildWeb(true).equals("container"), "a second copy open constructs");
        String[] out2b = seedOutcome.get(2);
        need(out2b != null && out2b[4] == null && "new-dir".equals(out2b[2]),
                "the second open resolves its OWN new dir (via=new-dir)");
        need(!out2b[1].equals(out[1]),
                "the second open's dest is a different dir from the first container's");
        need(containerJar.get("Cookies").contains("v1"),
                "the first container's own jar was NOT overwritten by the second open");
        // the gate's "exists" path: a populated dir in the registry for the slot
        Map<String, String> foreign = makeProfileDir("app_webview", "Profile 90");
        foreign.put("Cookies", "container-own-session");
        registry.put(CONTAINER_PROFILE_PREFIX + "9-x", "Profile 90");
        slotProfileNames.put(9, CONTAINER_PROFILE_PREFIX + "9-x");
        armSeedClone(9);
        String[] out9 = seedContainerFromMain(9, listProfileDirs());
        need(out9 != null && "exists".equals(out9[4]) && "registry".equals(out9[2]),
                "a populated dest skips (exists, via=registry) — the container's own session is sacred");
        need("container-own-session".equals(foreign.get("Cookies")),
                "the populated jar was NOT overwritten by the re-open");

        System.out.println("failure = clean (an honest skip, never a guess)");
        // no new dir + no registry entry → unresolved → EMPTY + isolated
        armSeedClone(12);
        String[] out12 = seedContainerFromMain(12, listProfileDirs());
        need(out12 != null && "unresolved".equals(out12[4]),
                "an unresolvable dest skips honestly (unresolved)");
        need(!roots.get("app_webview").containsKey("Profile 90x"),
                "the failure leaves the container EMPTY and isolated");

        System.out.println("the registry leg (a pre-existing profile)");
        Map<String, String> pre = makeProfileDir("app_webview", "Profile 14");
        registry.put(CONTAINER_PROFILE_PREFIX + "14-x", "Profile 14");
        slotProfileNames.put(14, CONTAINER_PROFILE_PREFIX + "14-x");
        SimTab reg = new SimTab();
        reg.profileId = 14;
        reg.profileName = CONTAINER_PROFILE_PREFIX + "14-x";   // pre-existing mapping
        profileDirsByProfileName.put(reg.profileName, "Profile 14");
        armSeedClone(14);
        reg.buildWeb(true);
        String[] out14 = seedOutcome.get(14);
        need(out14 != null && out14[4] == null && "registry".equals(out14[2]),
                "a pre-existing profile resolves via the registry (via=registry)");
        need(pre.get("Cookies").equals(main.get("Cookies"))
                        && "zai-token-account-A".equals(pre.get("Local Storage")),
                "the registry leg cloned main's WHOLE CURRENT profile");

        System.out.println("the want is one-shot (no seed without an armed open)");
        String[] again = seedContainerFromMain(14, listProfileDirs());
        need(again == null, "a second construction never re-seeds (the want is consumed)");
        SimTab restored = new SimTab();
        restored.profileId = 14;   // a RESTORE: no open() armed anything
        restored.profileName = slotProfileNames.get(14);
        restored.buildWeb(true);
        String[] outR = seedOutcome.get(14);
        need(outR == out14, "a restored container never arms the seed (its own "
                + "session on disk is the law — no NEW outcome was produced)");

        System.out.println("THE ISOLATION PROOF (the feature)");
        String beforeMain = main.get("Cookies");
        containerJar.put("Cookies", containerJar.get("Cookies") + "; NEWACC=account-B");
        containerJar.put("Local Storage", "zai-token-account-B");
        need(main.get("Cookies").equals(beforeMain)
                        && "zai-token-account-A".equals(main.get("Local Storage")),
                "signing into a DIFFERENT account inside the container leaves main's profile untouched");
        main.put("Cookies", beforeMain + "; MAINROT=v3");
        need(containerJar.get("Cookies").contains("NEWACC")
                        && !containerJar.get("Cookies").contains("MAINROT")
                        && "zai-token-account-B".equals(containerJar.get("Local Storage")),
                "main's later rotation never leaks into the container (parallel accounts hold)");

        
```

### 3.9 v1.4.37-beta105 — the split-view repair + the voice search commit
```java
        if (splitOn()) {
            // v1.4.37-beta105 (P1) — THE PAIR-INTEGRITY LAW: the pair tracks
            // its two tabs by OBJECT, not by a stale index — a close, undo,
            // reorder or workspace swap can remove or shift a member. Resolve
            // both members every pass; a vanished half tears the pair down
            // (unmount, no recursive showTab) and falls through to the
            // ordinary single-pane path.
            int ti = splitIndexOf(splitTopTab);
            int bi = splitIndexOf(splitBotTab);
            if (ti < 0 || bi < 0 || ti == bi) {
                unmountSplit();
            } else {
                splitTopIdx = ti;
                splitBotIdx = bi;
                if (idx == ti || idx == bi) {
                    boolean bot = idx == bi;
                    if (splitPaneInSync(bot)) {
                        setSplitFocus(bot);
                        return;
                    }
                    // the member's own view changed (home -> page, page ->
                    // home, rebuilt web): run the ordinary pass for it, then
                    // re-pair the two halves.
                    remountSplitFor(idx);
                    return;
                }
                exitSplitView(false);
            }
        }
```
```java
    /** true when the split pair is mounted (guards the sweep + showTab). */
    protected boolean splitOn() { return splitLL != null; }

    /** v1.4.37-beta105 (P1) — the pair's two tab OBJECTS (the index fields
     *  are caches; a close/reorder/switcher move shifts indexes but never
     *  the objects). */
    protected Tab splitTopTab, splitBotTab;

    /** index of [t] in the live tab list, or -1. */
    private int splitIndexOf(Tab t) {
        if (t == null) return -1;
        synchronized (tm.tabs) { return tm.tabs.indexOf(t); }
    }

    /** v1.4.37-beta105 (P1) — THE PANE'S OWN VIEW: the shared home view for
     *  a home tab (Tab.homeView is never populated — the beta34 split read
     *  it and always got null, so split ALWAYS answered "Can't split this
     *  tab"), else the tab's own WebView. */
    private View splitViewOf(Tab t) {
        if (t == null) return null;
        if (t.isHome) {
            try {
                if (homeView == null || Fx.homeGen != homeShownGen
                        || prefs.speeddialGen() != homeSdGen) buildHomeView();
            } catch (Throwable ignored) {}
            return homeView;
        }
        return t.web;
    }

    /** true when the pane already holds its member's current view. */
    private boolean splitPaneInSync(boolean bot) {
        Tab t = bot ? splitBotTab : splitTopTab;
        FrameLayout pane = bot ? splitBotPane : splitTopPane;
        if (t == null || pane == null) return false;
        View want = splitViewOf(t);
        return want != null && pane.getChildCount() == 1
                && pane.getChildAt(0) == want;
    }

    /** v1.4.37-beta105 (P1) — THE SPLIT PANE: a container that focuses its
     *  half on every touch DOWN, WITHOUT touching the child's own
     *  OnTouchListener (the beta34 wrapper used setOnTouchListener and
     *  wiped the WebView's touch-position recorder on every enter/exit). */
    protected class SplitPane extends FrameLayout {
        private final boolean botPane;
        SplitPane(android.content.Context c, boolean bot) {
            super(c);
            botPane = bot;
        }
        @Override
        public boolean dispatchTouchEvent(android.view.MotionEvent ev) {
            try {
                if (ev.getActionMasked() == android.view.MotionEvent.ACTION_DOWN)
                    setSplitFocus(botPane);
            } catch (Throwable ignored) {}
            return super.dispatchTouchEvent(ev);
        }
    }

    /** v1.4.37-beta106 (P2) — the integer percent label for the split ratio. */
    private int splitPct(float w) {
        return Math.round(Math.max(0f, Math.min(1f, w)) * 100f);
    }

    /** v1.4.37-beta106 (P2) — apply + clamp the split ratio. Min pane height
     *  is 120 dp each side; the ratio persists in Prefs when [persist] and
     *  every change logs `split ratio top=<pct> bot=<pct> src=drag|preset|restore`. */
    protected void applySplitRatio(float ratio, String src, boolean persist) {
        try {
            if (!splitOn() || splitLL == null) return;
            float r = ratio;
            int avail = splitLL.getHeight()
                    - (splitDivider == null ? 0 : splitDivider.getHeight());
            if (avail > 0) {
                float minR = Math.min(0.45f, Fx.dp(this, 120) / (float) avail);
                r = Math.max(minR, Math.min(1f - minR, r));
            }
            r = Math.max(0.20f, Math.min(0.80f, r));
            splitWeight = r;
            if (splitTopLp != null) splitTopLp.weight = r;
            if (splitBotLp != null) splitBotLp.weight = 1f - r;
            splitLL.requestLayout();
            if (persist) {
                try { prefs.setSplitRatio(r); } catch (Throwable ignored) {}
            }
            if (src != null) {
                try {
                    com.bolt.browser.util.Diag.log(this, "split ratio top="
                            + splitPct(r) + " bot=" + splitPct(1f - r)
                            + " src=" + src);
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P2) — long-press presets (30/50/70): one gesture,
     *  then one tap picks the ratio. */
    protected void showSplitRatioPresets() {
        try {
            String[] opts = new String[]{"30 / 70", "50 / 50", "70 / 30"};
            com.bolt.browser.util.Ui.choiceSheet(this, "Split ratio", opts, -1, pick -> {
                if (pick < 0) return;
                float r = pick == 0 ? 0.30f : pick == 2 ? 0.70f : 0.50f;
                applySplitRatio(r, "preset", true);
            });
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P2) — the split handle: a 28 dp touch band with a
     *  visible grip. Drag moves the divider live under the finger; long-press
     *  opens the 30/50/70 presets; release persists the ratio (src=drag). */
    protected class SplitHandle extends View {
        private final android.graphics.Paint gripPaint =
                new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.os.Handler pressH =
                new android.os.Handler(android.os.Looper.getMainLooper());
        private float downRawY;
        private boolean dragging;
        private boolean longFired;
        private final Runnable longPress = () -> {
            if (dragging) return;
            longFired = true;
            try { performHapticFeedback(android.view.HapticFeedbackConstants.LONG_PRESS); }
            catch (Throwable ignored) {}
            showSplitRatioPresets();
        };

        SplitHandle(android.content.Context c) {
            super(c);
            setClickable(true);
            setFocusable(true);
            setContentDescription("Split divider — drag to resize, long press for 30/50/70 presets");
        }

        @Override
        protected void onDraw(android.graphics.Canvas canvas) {
            super.onDraw(canvas);
            try {
                float cx = getWidth() / 2f;
                float cy = getHeight() / 2f;
                float half = Fx.dp(getContext(), 22);
                gripPaint.setColor(Fx.dim(getContext()));
                gripPaint.setAlpha(150);
                for (int i = -1; i <= 1; i++) {
                    float y = cy + i * Fx.dp(getContext(), 6);
                    canvas.drawRoundRect(cx - half, y - 2f,
                            cx + half, y + 2f,
                            Fx.dp(getContext(), 2), Fx.dp(getContext(), 2), gripPaint);
                }
            } catch (Throwable ignored) {}
        }

        private void dragTo(float rawY) {
            try {
                if (splitLL == null) return;
                int[] loc = new int[2];
                splitLL.getLocationOnScreen(loc);
                int avail = splitLL.getHeight()
                        - (splitDivider == null ? 0 : splitDivider.getHeight());
                if (avail <= 0) return;
                float rel = rawY - loc[1]
                        - (splitDivider == null ? 0 : splitDivider.getHeight() / 2f);
                applySplitRatio(rel / avail, null, false);
            } catch (Throwable ignored) {}
        }

        @Override
        public boolean onTouchEvent(android.view.MotionEvent ev) {
            try {
                switch (ev.getActionMasked()) {
                    case android.view.MotionEvent.ACTION_DOWN:
                        downRawY = ev.getRawY();
                        dragging = false;
                        longFired = false;
                        pressH.removeCallbacks(longPress);
                        pressH.postDelayed(longPress, android.view.ViewConfiguration
                                .get(getContext()).getLongPressTimeout());
                        return true;
                    case android.view.MotionEvent.ACTION_MOVE:
                        if (!longFired) {
                            if (!dragging && Math.abs(ev.getRawY() - downRawY)
                                    > Fx.dp(getContext(), 6)) {
                                dragging = true;
                                pressH.removeCallbacks(longPress);
                            }
                            if (dragging) dragTo(ev.getRawY());
                        }
                        return true;
                    case android.view.MotionEvent.ACTION_UP:
                        pressH.removeCallbacks(longPress);
                        if (!longFired) {
                            if (dragging) {
                                dragging = false;
                                applySplitRatio(splitWeight, "drag", true);
                            } else {
                                performClick();
                            }
                        }
                        dragging = false;
                        return true;
                    case android.view.MotionEvent.ACTION_CANCEL:
                        pressH.removeCallbacks(longPress);
                        dragging = false;
                        return true;
                }
            } catch (Throwable ignored) {}
            return super.onTouchEvent(ev);
        }

        @Override
        public boolean performClick() {
            super.performClick();
            return true;
        }
    }

    /** v1.4.37-beta105 (P1) — unmount the pair WITHOUT touching either
     *  tab: both views detach from their panes, the pair leaves flContent,
     *  and the focus/chrome fields reset. Callers then run showTab or fall
     *  through to the ordinary single-pane path. */
    protected void unmountSplit() {
        try {
            LinearLayout ll = splitLL;
            FrameLayout top = splitTopPane, bot = splitBotPane;
            splitLL = null;
            splitTopPane = null;
            splitBotPane = null;
            splitTopIdx = -1;
            splitBotIdx = -1;
            splitTopTab = null;
            splitBotTab = null;
            splitDivider = null;
            splitTopLp = null;
            splitBotLp = null;
            try { if (top != null) top.removeAllViews(); } catch (Throwable ignored) {}
            try { if (bot != null) bot.removeAllViews(); } catch (Throwable ignored) {}
            try {
                if (ll != null) {
                    if (ll.getParent() instanceof ViewGroup)
                        ((ViewGroup) ll.getParent()).removeView(ll);
                    else try { flContent.removeView(ll); } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    /** put one member's own view into its pane (detaching, never destroying). */
    private void mountPane(FrameLayout pane, Tab t) {
        if (pane == null || t == null) return;
        View want = splitViewOf(t);
        if (want == null) return;
        if (want.getParent() == pane && pane.getChildCount() == 1) return;
        try {
            for (int i = pane.getChildCount() - 1; i >= 0; i--) {
                View c = pane.getChildAt(i);
                if (c != want) pane.removeViewAt(i);
            }
        } catch (Throwable ignored) {}
        try {
            if (want.getParent() instanceof ViewGroup)
                ((ViewGroup) want.getParent()).removeView(want);
        } catch (Throwable ignored) {}
        try {
            if (want.getParent() != pane)
                pane.addView(want, new FrameLayout.LayoutParams(-1, -1));
        } catch (Throwable ignored) {}
    }

    /** attach the pair container as flContent's only child and refresh both
     *  panes' views (the home singleton and any rebuilt web land here). */
    private void mountSplitPanes() {
        try {
            if (splitLL == null) return;
            for (int i = flContent.getChildCount() - 1; i >= 0; i--) {
                View c = flContent.getChildAt(i);
                if (c != splitLL) flContent.removeViewAt(i);
            }
            if (splitLL.getParent() instanceof ViewGroup)
                ((ViewGroup) splitLL.getParent()).removeView(splitLL);
            flContent.addView(splitLL, new FrameLayout.LayoutParams(-1, -1));
            mountPane(splitTopPane, splitTopTab);
            mountPane(splitBotPane, splitBotTab);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P1) — THE RE-PAIR: one member's view changed (a
     *  home tab navigated to a page, a page went home, a web was rebuilt).
     *  Run the ordinary single-pane pass for that tab (it owns the build +
     *  wiring laws), then put both members back into the pair. When both
     *  members would be HOME tabs (one shared home view cannot fill two
     *  panes), the pair collapses to the focused tab instead. */
    private void remountSplitFor(int idx) {
        LinearLayout ll = splitLL;
        FrameLayout top = splitTopPane, bot = splitBotPane;
        Tab tTop = splitTopTab, tBot = splitBotTab;
        splitLL = null;
        splitTopPane = null;
        splitBotPane = null;
        splitTopIdx = -1;
        splitBotIdx = -1;
        splitTopTab = null;
        splitBotTab = null;
        try {
            if (ll != null && ll.getParent() instanceof ViewGroup)
                ((ViewGroup) ll.getParent()).removeView(ll);
        } catch (Throwable ignored) {}
        // the shared home view may still sit in a pane — detach it before
        // the ordinary pass tries to add it to flContent
        try {
            if (homeView != null && homeView.getParent() instanceof ViewGroup)
                ((ViewGroup) homeView.getParent()).removeView(homeView);
        } catch (Throwable ignored) {}
        showTab(idx, false);   // ordinary pass: builds/attaches the new view
        if (tTop == null || tBot == null || splitIndexOf(tTop) < 0
                || splitIndexOf(tBot) < 0) return;   // a member vanished mid-pass
        if (tTop.isHome && tBot.isHome) {
            // both halves want the ONE shared home view: collapse to the
            // focused tab (the ordinary pass already showed it)
            try { if (top != null) top.removeAllViews(); } catch (Throwable ignored) {}
            try { if (bot != null) bot.removeAllViews(); } catch (Throwable ignored) {}
            shownTabRef = activeTab();
            shownTabIndex = Math.max(0, tm.active);
            updateBars();
            return;
        }
        splitLL = ll;
        splitTopPane = top;
        splitBotPane = bot;
        splitTopTab = tTop;
        splitBotTab = tBot;
        splitTopIdx = splitIndexOf(tTop);
        splitBotIdx = splitIndexOf(tBot);
        mountSplitPanes();
        setSplitFocus(idx == splitBotIdx);
        updateBars();
        try { applyContentInsets(); } catch (Throwable ignored) {}
        try {
            com.bolt.browser.util.Diag.log(this, "split remount top="
                    + splitTopIdx + " bot=" + splitBotIdx
                    + " ratio=" + splitPct(splitWeight) + "/" + splitPct(1f - splitWeight));
        } catch (Throwable ignored) {}
    }

```
```java
    /** v1.4.37-beta34 (P4) — THE ENTER: current tab on top + a fresh home
     *  tab below, both fully wired through the ordinary showTab passes
     *  (the reuse law above), then both views move into the pair panes.
     *  Never in incognito (the fresh-tab flow adds a normal-mode tab).
     *  v1.4.37-beta105 (P1) — THE ENTER REPAIR: the bottom home pane reads
     *  the shared homeView (not the never-set Tab.homeView); a home top tab
     *  is refused BEFORE the fresh tab is created (no leaked tab); any
     *  failure closes the fresh tab; focus rides SplitPane (no child
     *  OnTouchListener overwritten). */
    protected void enterSplitView() {
        try {
            if (splitOn()) {
                Fx.toast(this, "Already split — tap Exit split in the menu");
                return;
            }
            Tab top = activeTab();
            if (top == null) return;
            // THE HOME GUARD: the start page is one shared view — it cannot
            // fill BOTH panes. Refuse BEFORE creating the fresh tab.
            if (top.isHome) {
                Fx.toast(this, "Open a web page first — split shows two pages");
                return;
            }
            int topIdx = tm.active;
            // the bottom half: a FRESH home tab right after the current one
            Tab bot = tm.newTabAt(topIdx + 1);
            if (bot == null) return;
            int botIdx = topIdx + 1;
            // wire BOTH halves through the ordinary passes (clients, bridge,
            // listeners, insets — every law applies verbatim)
            showTab(botIdx);
            showTab(topIdx);
            if (homeView == null) {
                try { buildHomeView(); } catch (Throwable ignored) {}
            }
            // mount both halves' views into their panes
            Tab tTop = tm.tabs.get(topIdx), tBot = tm.tabs.get(botIdx);
            View topView = splitViewOf(tTop);
            View botView = splitViewOf(tBot);
            if (topView == null || botView == null || topView == botView) {
                Fx.toast(this, "Can't split this tab");
                // no leak: close the fresh tab and restore the top tab
                try { tm.close(botIdx); } catch (Throwable ignored) {}
                try { showTab(Math.max(0, Math.min(topIdx, tm.tabs.size() - 1))); }
                catch (Throwable ignored) {}
                return;
            }
            // build the pair container (v1.4.37-beta106 P2: a >=28 dp
            // draggable handle with a visible grip; presets 30/50/70 on
            // long-press; ratio persisted globally and restored per split)
            LinearLayout ll = new LinearLayout(this);
            ll.setOrientation(LinearLayout.VERTICAL);
            splitTopPane = new SplitPane(this, false);
            splitBotPane = new SplitPane(this, true);
            splitTopLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            splitBotLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            final SplitHandle divider = new SplitHandle(this);
            splitDivider = divider;
            LinearLayout.LayoutParams divLp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 28));
            ll.addView(splitTopPane, splitTopLp);
            ll.addView(divider, divLp);
            ll.addView(splitBotPane, splitBotLp);
            // RESERVE-BEFORE-ATTACHTREE: the handle owns its touch feed;
            // PressFx must never replace it.
            com.bolt.browser.util.PressFx.reserve(divider);
            for (View v : new View[] { topView, botView }) {
                try {
                    if (v.getParent() instanceof ViewGroup)
                        ((ViewGroup) v.getParent()).removeView(v);
                } catch (Throwable ignored) {}
            }
            splitTopPane.addView(topView, new FrameLayout.LayoutParams(-1, -1));
            splitBotPane.addView(botView, new FrameLayout.LayoutParams(-1, -1));
            splitLL = ll;
            splitTopIdx = topIdx;
            splitBotIdx = botIdx;
            splitTopTab = tTop;
            splitBotTab = tBot;
            splitWeight = prefs.splitRatio();
            mountSplitPanes();
            setSplitFocus(false);
            shownTabRef = tTop;
            shownTabIndex = topIdx;
            updateBars();
            try { applyContentInsets(); } catch (Throwable ignored) {}
            final String enterRatio = splitPct(splitWeight) + "/" + splitPct(1f - splitWeight);
            try {
                com.bolt.browser.util.Diag.log(this, "split enter top=" + topIdx
                        + " bot=" + botIdx + " ratio=" + enterRatio);
            } catch (Throwable ignored) {}
            applySplitRatio(splitWeight, "restore", false);
            Fx.toast(this, "Split view — drag the handle, long-press for 30/50/70, tap a pane to focus it");
        } catch (Throwable t) {
            try { unmountSplit(); } catch (Throwable ignored) {}
            try { showTab(Math.max(0, tm.active)); } catch (Throwable ignored) {}
        }
    }

```
```java
    protected void exitSplitView(boolean toast) {
        try {
            if (!splitOn()) return;
            // v1.4.37-beta105 (P1) — resolve the top member by OBJECT before
            // the unmount (a shifted index could land on a different tab),
            // detach BOTH pane views (the beta34 path left the home view
            // parented in its pane, so the home keep tab's flContent.addView
            // threw IllegalStateException), then show the single pane.
            Tab keep = splitTopTab != null ? splitTopTab : activeTab();
            int keepIdx = splitIndexOf(keep);
            unmountSplit();
            if (keepIdx < 0 || keepIdx >= tm.tabs.size())
                keepIdx = splitIndexOf(activeTab());
            if (keepIdx < 0 || keepIdx >= tm.tabs.size())
                keepIdx = Math.max(0, Math.min(tm.active, tm.tabs.size() - 1));
            showTab(keepIdx);
            if (toast) Fx.toast(this, "Split closed");
            try {
                com.bolt.browser.util.Diag.log(this, "split exit");
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

```
```kotlin
        /** v1.4.37-beta105 (P1) — cancel the post-Done result timer. */
        private fun cancelSysStopTimer() {
            val r = sysStopTimer
            sysStopTimer = null
            if (r != null) try { main.removeCallbacks(r) } catch (ignored: Throwable) {}
        }

        /** v1.4.37-beta105 (P1) — TIER A NO-MATCH: the user said nothing
         *  (or the engine timed out). Stay on the phone's own engine with
         *  an honest retry — the beta104 path dumped the user into the
         *  on-device download offer after one quiet moment. Two misses in
         *  a row fall through to the ordinary ladder.
         */
        private fun sysNoMatch() {
            cancelSysStopTimer()
            stopSys()
            if (delivered) return
            if (sysRetries < 2) {
                sysRetries++
                status.text = "Didn't catch that"
                sub.text = "Tap Done and speak again"
                main.postDelayed({
                    try {
                        if (!delivered && sysSr == null) startSys(sysKind)
                    } catch (ignored: Throwable) {}
                }, 350L)
            } else {
                tierAFailed("no-match")
            }
        }

        /** v1.4.37-beta105 (P1) — TIER A'S DONE/SONG: stop the recognizer and
         *  wait for its final result; a 2.5 s watchdog commits the best
         *  live partial (or retries honestly) so a stuck engine can never
         *  leave the card frozen.
         */
        private fun finishSys() {
            val sr = sysSr ?: run { close(); return }
            if (sysStopping) return
            sysStopping = true
            status.text = if (asSong) "Finding the song…" else "Decoding…"
            try {
                sr.stopListening()
            } catch (t: Throwable) {
                sysStopping = false
                val live = lastSysText
                if (!live.isNullOrBlank()) deliver(live, "live") else sysNoMatch()
                return
            }
            val r = Runnable {
                if (delivered || !sysStopping) return@Runnable
                sysStopping = false
                val live = lastSysText
                if (!live.isNullOrBlank()) deliver(live, "live") else sysNoMatch()
            }
            sysStopTimer = r
            main.postDelayed(r, 2500L)
        }

        /** v1.4.37-beta105 (P1) — THE ONE COMMIT DOOR for Done and the Song
         *  chip: finalize the WASM capture when it owns the mic, stop the
         *  system recognizer when Tier A owns it, else just close.
         */
        private fun commitNow() {
            if (capture != null) stopAndDecode()
            else if (sysSr != null) finishSys()
            else close()
        }

```
```kotlin
                    override fun onResults(results: android.os.Bundle?) {
                        cancelSysStopTimer()
                        val wasStopping = sysStopping
                        sysStopping = false
                        val rs = results?.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION)
                        val said = rs?.firstOrNull { it.isNotBlank() }?.trim()
                        if (!said.isNullOrEmpty()) {
                            deliver(said)
                        } else {
                            val live = lastSysText
                            if (wasStopping && !live.isNullOrBlank()) deliver(live, "live")
                            else sysNoMatch()
                        }
                    }
                    override fun onError(err: Int) {
                        cancelSysStopTimer()
                        val wasStopping = sysStopping
                        sysStopping = false
                        stopSys()
                        if (wasStopping) {
                            val live = lastSysText
                            if (!live.isNullOrBlank()) deliver(live, "live")
                            else sysNoMatch()
                        } else if (err == SpeechRecognizer.ERROR_NO_MATCH
                                || err == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) {
                            sysNoMatch()
                        } else {
                            tierAFailed("sys-$err")
                        }
                    }
```
```html
// v1.4.37-beta105 (P1) — THE PIPE-BUILD LAW: one builder for the warmup and
// the decode paths. A rejected build resets `pipe` + the warm flag so the
// NEXT attempt rebuilds from scratch — the beta104 warmup kept the rejected
// promise in `pipe` forever and every later decode failed with the same
// stale error until the app restarted.
function __buildPipe() {
  return pipeline('automatic-speech-recognition',
      '%%BOLTVOICEMODEL%%', { dtype: 'q8', device: 'wasm' })
    .then(function (t) {
      pipe = t;
      try { window.BoltVoice.stage('pipe'); } catch (e) {}
      return t;
    })
    .catch(function (e) {
      pipe = null;
      window.__boltWarm = 0;
      throw e;
    });
}

```
```java
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class SplitViewTest {

    private static BrowserActivity fresh() {
        BrowserActivity a = Robolectric.buildActivity(BrowserActivity.class).setup().get();
        // TabManager is a process singleton: clear the previous test's tabs so
        // every probe starts on one fresh home tab.
        synchronized (a.tm.tabs) { a.tm.tabs.clear(); }
        a.tm.addTab(new Tab());
        a.tm.active = 0;
        a.showTab(0);
        return a;
    }

    private static Tab addWebTab(BrowserActivity a, String url) {
        Tab t = new Tab();
        t.isHome = false;
        t.url = url;
        t.title = "Page";
        a.tm.addTab(t);
        a.showTab(a.tm.active);
        return t;
    }

    /** THE HOME GUARD: split refuses BEFORE creating a tab on the home page. */
    @Test
    public void enterSplit_fromHome_refusesWithoutLeakingATab() {
        BrowserActivity a = fresh();
        int before = a.tm.tabs.size();
        a.enterSplitView();
        assertFalse("split never mounts on the shared home view", a.splitOn());
        assertEquals("no fresh tab leaked on the refusal", before, a.tm.tabs.size());
    }

    /** THE MAIN PATH: a web tab on top + the fresh home tab below mount, the
     *  panes hold real views, and exit restores the top tab without a crash. */
    @Test
    public void enterSplit_webTop_mountsBothPanes_andExitRestoresTop() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        int before = a.tm.tabs.size();
        a.enterSplitView();
        assertTrue("split mounted", a.splitOn());
        assertEquals("one fresh bottom tab added", before + 1, a.tm.tabs.size());
        assertNotNull("top pane exists", a.splitTopPane);
        assertNotNull("bottom pane exists", a.splitBotPane);
        assertEquals("top pane holds the web view", web.web, a.splitTopPane.getChildAt(0));
        assertEquals("bottom pane holds the shared home view (not Tab.homeView)",
                a.homeView, a.splitBotPane.getChildAt(0));
        assertEquals("the fresh bottom tab is a home tab",
                true, a.tm.tabs.get(a.splitBotIdx).isHome);
        // exit: the top tab retakes the pane, both tabs stay alive
        int tabsNow = a.tm.tabs.size();
        a.exitSplitView(false);
        assertFalse("split closed", a.splitOn());
        assertEquals("both tabs stay alive on exit", tabsNow, a.tm.tabs.size());
        assertEquals("the top web retakes flContent", web.web,
                a.flContent.getChildAt(a.flContent.getChildCount() - 1));
        assertEquals("the top tab is active again", web, a.tm.current());
    }

    /** THE PANE-NAVIGATION LAW: the bottom home pane leaves home through the
     *  ordinary omnibox funnel — the built web replaces the home view INSIDE
     *  the bottom pane (the beta34 showTab early-return left the home view
     *  stuck in the pane and the new page attached to the single pane). */
    @Test
    public void navigateBottomHomePane_swapsInBuiltWebInsideThePane() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        a.setSplitFocus(true);
        a.loadInTab("example.org");
        Tab bot = a.tm.tabs.get(a.splitBotIdx);
        assertFalse("the bottom tab left home", bot.isHome);
        assertNotNull("the bottom tab built its web", bot.web);
        assertEquals("the bottom pane holds the new web", bot.web,
                a.splitBotPane.getChildAt(0));
        assertTrue("the pair stays mounted", a.splitOn());
        assertNotNull("the top pane still holds its web",
                a.splitTopPane.getChildAt(0));
    }

    /** v1.4.37-beta106 (P2) — the divider ratio persists, restores on the
     *  next split, and the presets 30/50/70 set the weight pair. */
    @Test
    public void splitRatio_presetsPersistAndRestore() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        assertNotNull("handle exists", a.splitDivider);
        assertTrue("touch band >= 28 dp", a.splitDivider.getLayoutParams().height
                >= a.splitDivider.getContext().getResources().getDisplayMetrics().density * 28f);
        a.applySplitRatio(0.30f, "preset", true);
        assertEquals("30/70 preset stored in prefs", 0.30f, a.prefs.splitRatio(), 0.01f);
        assertEquals("top weight follows the preset", 0.30f, a.splitTopLp.weight, 0.01f);
        assertEquals("bottom weight follows the preset", 0.70f, a.splitBotLp.weight, 0.01f);
        Tab top = a.splitTopTab, bot = a.splitBotTab;
        assertEquals("top web stays in its pane", top.web, a.splitTopPane.getChildAt(0));
        assertEquals("bottom home stays in its pane", a.homeView, a.splitBotPane.getChildAt(0));
        a.exitSplitView(false);
        assertTrue("top tab kept across exit", a.tm.tabs.contains(top));
        assertTrue("bottom tab kept across exit", a.tm.tabs.contains(bot));
        a.enterSplitView();
        assertEquals("ratio restored on the next split", 0.30f, a.splitWeight, 0.01f);
        a.applySplitRatio(0.70f, "preset", true);
        assertEquals("70/30 preset stored", 0.70f, a.prefs.splitRatio(), 0.01f);
        a.applySplitRatio(0.50f, "preset", true);
        assertEquals("50/50 preset stored", 0.50f, a.prefs.splitRatio(), 0.01f);
    }

    /** v1.4.37-beta106 (P2) — a drag moves the ratio live and release
     *  persists it; the 120 dp minimum pane height clamps both sides. */
    @Test
    public void splitRatio_dragLiveAndReleasePersistsAndClamps() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        a.splitLL.measure(
                android.view.View.MeasureSpec.makeMeasureSpec(720, android.view.View.MeasureSpec.EXACTLY),
                android.view.View.MeasureSpec.makeMeasureSpec(1000, android.view.View.MeasureSpec.EXACTLY));
        a.splitLL.layout(0, 0, 720, 1000);
        a.applySplitRatio(0.05f, null, false);
        float minR = Math.min(0.45f, 120f / (float) (1000 - a.splitDivider.getHeight()));
        assertTrue("min pane clamp applied: " + a.splitWeight, a.splitWeight >= minR - 0.001f);
        long down = android.os.SystemClock.uptimeMillis();
        android.view.MotionEvent d = android.view.MotionEvent.obtain(down, down,
                android.view.MotionEvent.ACTION_DOWN, 360f, 14f, 0);
        android.view.MotionEvent m = android.view.MotionEvent.obtain(down, down + 20,
                android.view.MotionEvent.ACTION_MOVE, 360f, 300f, 0);
        android.view.MotionEvent u = android.view.MotionEvent.obtain(down, down + 40,
                android.view.MotionEvent.ACTION_UP, 360f, 300f, 0);
        a.splitDivider.dispatchTouchEvent(d);
        a.splitDivider.dispatchTouchEvent(m);
        a.splitDivider.dispatchTouchEvent(u);
        d.recycle(); m.recycle(); u.recycle();
        assertTrue("drag moved the ratio live", a.splitWeight > 0.2f);
        assertEquals("release persisted the dragged ratio", a.splitWeight,
                a.prefs.splitRatio(), 0.01f);
        assertEquals("weights sum to 1", 1.0f, a.splitTopLp.weight + a.splitBotLp.weight, 0.001f);
    }

    /** THE MEMBER-CLOSE LAW: closing the bottom member tears the pair down
     *  cleanly (no stale index/pane, no crash) and shows the surviving tab. */
    @Test
    public void closeBottomMember_exitsSplitCleanly() {
        BrowserActivity a = fresh();
        Tab web = addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        int botIdx = a.splitBotIdx;
        a.tm.close(botIdx);
        a.showTab(Math.max(0, a.tm.active));
        assertFalse("a vanished member unmounts the pair", a.splitOn());
        assertTrue("the surviving web tab stays in the list", a.tm.tabs.contains(web));
```

### 3.10 v1.4.37-beta106 — storage reclamation + reopen removal + cache budget
```java
    /** v1.4.37-beta106 (P1) — THE CLOSE RECLAIM. A closed container's
     *  WebView profile directory is deleted IMMEDIATELY (its slot mapping is
     *  dropped too): storage is freed now, not on the next open or sweep.
     *  Returns {delete(1|0), freedBytes}. The caller runs this off the UI
     *  thread after the container WebView is destroyed. */
    public static long[] reclaimContainerProfile(Context c, int n, String name) {
        long[] out = new long[]{0L, 0L};
        try {
            if (name == null || name.isEmpty()) name = peekContainerProfileName(c, n);
            // drop the slot identity (a closed container reserves nothing)
            synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.remove(n); }
            if (c != null) {
                try {
                    android.content.SharedPreferences sp = c.getSharedPreferences(
                            "bolt_container_profiles", Context.MODE_PRIVATE);
                    if (sp != null) sp.edit().remove("p" + n).commit();
                } catch (Throwable ignored) {}
            }
            if (c == null || name == null
                    || !name.startsWith(CONTAINER_PROFILE_PREFIX)) return out;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return out;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return out;
            boolean any = false;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                org.json.JSONArray list = readProfileList(registry);
                if (list == null) continue;
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null || !name.equals(e.optString("name"))) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    out[1] += deleteTreeCount(dir);
                    if (!dir.exists()) { out[0] = 1L; any = true; }
                }
            }
            if (!any) out[0] = 0L;
        } catch (Throwable ignored) {}
        return out;
    }

    /** v1.4.37-beta106 (P1) — reclaim a closed container + write the diary
     *  line: "container close n=N profile=<name> delete=1|0 freedBytes=<size>". */
    public static long[] reclaimContainerProfileAndLog(Context c, int n, String name) {
        long t0 = android.os.SystemClock.uptimeMillis();
        long[] r = reclaimContainerProfile(c, n, name);
        long ms = Math.max(0L, android.os.SystemClock.uptimeMillis() - t0);
        try {
            com.bolt.browser.util.Diag.log(c, "container close n=" + n
                    + " profile=" + (name == null || name.isEmpty() ? "-" : name)
                    + " delete=" + (r[0] == 1L ? 1 : 0)
                    + " freedBytes=" + r[1]
                    + " via=close ms=" + ms);
        } catch (Throwable ignored) {}
        return r;
    }

    /** v1.4.37-beta106 (P1) — THE APP-WIDE CLEAR: delete every registered
     *  container profile that is NOT one of [keepNames] (the currently open
     *  container tabs). Legacy bolt-container-* dirs always go. Returns
     *  bytes freed. */
    public static long wipeClosedContainerProfiles(Context c, java.util.Set<String> keepNames) {
        long freed = 0L;
        try {
            if (c == null) return 0L;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return 0L;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return 0L;
            boolean[] changed = new boolean[]{false};
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONArray list = readProfileList(new java.io.File(root, "pref_store"));
                if (list == null) continue;
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    if (name == null || !(name.startsWith(CONTAINER_PROFILE_PREFIX)
                            || name.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX))) continue;
                    if (keepNames != null && keepNames.contains(name)) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    freed += deleteTreeCount(dir);
                    if (!dir.exists()) changed[0] = true;
                }
            }
            // drop persisted mappings whose profile is not kept (closed slots)
            try {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) {
                    android.content.SharedPreferences.Editor ed = sp.edit();
                    boolean anyRemoved = false;
                    for (java.util.Map.Entry<String, ?> en : sp.getAll().entrySet()) {
                        String k = en.getKey();
                        Object v = en.getValue();
                        if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                        String nm = (String) v;
                        if (keepNames != null && keepNames.contains(nm)) continue;
                        int slot;
                        try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                        ed.remove(k);
                        synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.remove(slot); }
                        anyRemoved = true;
                    }
                    if (anyRemoved) ed.commit();
                }
            } catch (Throwable ignored) {}
            if (changed[0]) {
                try {
                    com.bolt.browser.util.Diag.log(c,
                            "container wipe closed freedBytes=" + freed);
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta106 (P1.4) — THE ONE-TIME DEEP RECLAIM'S PROFILE LEG:
     *  delete every registered container profile that no live mapping, no
     *  tabs.json entry and no workspaces.json entry references, plus any
     *  unregistered orphan "Profile <n>" dir. Returns {freedBytes, items}. */
    public static long[] deepReclaimContainerProfiles(Context c) {
        long[] out = new long[]{0L, 0L};
        try {
            if (c == null) return out;
            java.io.File tabs = new java.io.File(c.getFilesDir(), "tabs.json");
            java.io.File ws = new java.io.File(c.getFilesDir(), "workspaces.json");
            String tabsTxt = readTextBounded(tabs, 12L * 1024 * 1024);
            String wsTxt = readTextBounded(ws, 12L * 1024 * 1024);
            java.util.HashSet<String> keep = new java.util.HashSet<>();
            java.util.regex.Matcher m = java.util.regex.Pattern
                    .compile("\\\"cpn\\\"\\s*:\\s*\\\"([^\\\"]+)\\\"")
                    .matcher(tabsTxt + "\n" + wsTxt);
            while (m.find()) {
                String nm = m.group(1);
                if (nm != null && nm.length() > 0 && nm.length() <= 128) keep.add(nm);
            }
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    String k = e.getKey();
                    Object v = e.getValue();
                    if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                    String name = (String) v;
                    int slot;
                    try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                    if (referenced(tabsTxt, name, slot) || referenced(wsTxt, name, slot)) keep.add(name);
                }
            }
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return out;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return out;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONArray list = readProfileList(new java.io.File(root, "pref_store"));
                if (list == null) continue; // no registry: never guess
                java.util.HashSet<String> keptPaths = new java.util.HashSet<>();
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    String path = e.optString("path");
                    boolean isContainer = name != null && (name.startsWith(CONTAINER_PROFILE_PREFIX)
                            || name.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX));
                    if (!isContainer) {
                        if (path != null && path.length() > 0) keptPaths.add(path);
                        continue;
                    }
                    boolean live;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        live = CONTAINER_PROFILE_NAMES.containsValue(name);
                    }
                    if (live || keep.contains(name)) {
                        if (path != null && path.length() > 0) keptPaths.add(path);
                        continue;
                    }
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    out[0] += deleteTreeCount(dir);
                    if (!dir.exists()) out[1]++;
                }
                // orphan "Profile <n>" dirs no registry entry owns
                java.io.File[] rk = root.listFiles();
                if (rk != null) {
                    for (java.io.File d : rk) {
                        if (!d.isDirectory()) continue;
                        if (!com.bolt.browser.ui.BrowserActivity
                                .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) continue;
                        if (keptPaths.contains(d.getName())) continue;
                        out[0] += deleteTreeCount(d);
                        if (!d.exists()) out[1]++;
                    }
                }
            }
            // drop mappings whose profile is gone/closed
            try {
                if (sp != null) {
                    android.content.SharedPreferences.Editor ed = sp.edit();
                    boolean anyRemoved = false;
                    for (java.util.Map.Entry<String, ?> en : sp.getAll().entrySet()) {
                        String k = en.getKey();
                        Object v = en.getValue();
                        if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                        String nm = (String) v;
                        boolean live;
                        synchronized (CONTAINER_PROFILE_NAMES) {
                            live = CONTAINER_PROFILE_NAMES.containsValue(nm);
                        }
                        if (live || keep.contains(nm)) continue;
                        ed.remove(k);
                        anyRemoved = true;
                    }
                    if (anyRemoved) ed.commit();
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
        return out;
    }

```
```java
    /** v1.4.37-beta106 (P1) — stale persisted mappings (no tabs.json /
     *  workspaces.json reference) are abandoned identities: reclaim them. */
    public static int reclaimStaleMappings(Context c) {
        int removed = 0;
        try {
            if (c == null) return 0;
            java.io.File tabs = new java.io.File(c.getFilesDir(), "tabs.json");
            java.io.File ws = new java.io.File(c.getFilesDir(), "workspaces.json");
            if (!tabs.isFile() && !ws.isFile()) return 0;
            String tabsTxt = readTextBounded(tabs, 12L * 1024 * 1024);
            String wsTxt = readTextBounded(ws, 12L * 1024 * 1024);
            if (tabsTxt.isEmpty() && wsTxt.isEmpty()) return 0;
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            if (sp == null) return 0;
            java.util.List<String[]> stale = new java.util.ArrayList<>();
            for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                String k = e.getKey();
                Object v = e.getValue();
                if (k == null || !k.startsWith("p") || !(v instanceof String)) continue;
                String name = (String) v;
                if (!name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                int slot;
                try { slot = Integer.parseInt(k.substring(1)); } catch (Throwable ignored) { continue; }
                boolean live;
                synchronized (CONTAINER_PROFILE_NAMES) {
                    live = CONTAINER_PROFILE_NAMES.containsValue(name);
                }
                if (live) continue;
                if (referenced(tabsTxt, name, slot) || referenced(wsTxt, name, slot)) continue;
                stale.add(new String[]{Integer.toString(slot), name});
            }
            for (String[] one : stale) {
                long[] r = reclaimContainerProfile(c, Integer.parseInt(one[0]), one[1]);
                if (r[0] == 1L) removed++;
            }
        } catch (Throwable ignored) {}
        return removed;
    }

    private static boolean referenced(String txt, String name, int slot) {
        if (txt == null || txt.isEmpty()) return false;
        if (name != null && txt.contains('"' + name + '"')) return true;
        return txt.contains("\"pid\":" + slot) || txt.contains("\"pid\": " + slot);
    }

    private static String readTextBounded(java.io.File f, long max) {
        try {
            if (f == null || !f.isFile() || f.length() <= 0) return "";
            long n = Math.min(f.length(), max);
            byte[] raw = new byte[(int) n];
            int off = 0;
            java.io.FileInputStream in = new java.io.FileInputStream(f);
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally { try { in.close(); } catch (Throwable ignored) {} }
            return new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8);
        } catch (Throwable ignored) {}
        return "";
    }

    private static org.json.JSONArray readProfileList(java.io.File registry) {
        try {
            if (registry == null || !registry.isFile() || registry.length() <= 0
                    || registry.length() > 2L * 1024 * 1024) return null;
            String txt = readTextBounded(registry, 2L * 1024 * 1024);
            if (txt.isEmpty()) return null;
            return new org.json.JSONObject(txt).optJSONArray("profile.list");
        } catch (Throwable ignored) {}
        return null;
    }

    private static long deleteTreeCount(java.io.File f) {
        long freed = 0L;
        try {
            if (f == null || !f.exists()) return 0L;
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) freed += deleteTreeCount(k);
                }
            }
            long len = f.isFile() ? f.length() : 0L;
            if (f.delete()) freed += len;
        } catch (Throwable ignored) {}
        return freed;
    }

```
```java
        // v1.4.37-beta106 (P1) — THE CLOSE RECLAIM: a closed container's
        // identity is gone forever. Capture the profile, check a sibling,
        // then clear the closed tab's identity (undo restores a plain tab).
        final int closePid = t.profileId;
        final String closeProfile = (t.containerProfile != null
                && t.containerProfile.length() > 0)
                ? t.containerProfile : Tab.peekContainerProfileName(appCtx, closePid);
        boolean closeShared = false;
        if (closePid > 0 || closeProfile != null) {
            synchronized (tabs) {
                for (Tab o : tabs) {
                    if (o == null) continue;
                    if ((closePid > 0 && o.profileId == closePid)
                            || (closeProfile != null
                                && closeProfile.equals(o.containerProfile))) {
                        closeShared = true;
                        break;
                    }
                }
            }
        }
        final boolean closeIsContainer = closePid > 0 || closeProfile != null;
        t.profileId = 0;
        t.containerProfile = null;
```
```java
        // v1.4.37-beta106 (P1) — reclaim NOW (off the UI thread): delete the
        // closed container's profile dir + drop its slot mapping, then hold
        // the cache budget line. One profile per slot; never a shared one.
        if (closeIsContainer && !closeShared && appCtx != null) {
            final android.content.Context appC = appCtx;
            final int pid = closePid;
            final String pname = closeProfile;
            Thread th = new Thread(() -> {
                try {
                    Tab.reclaimContainerProfileAndLog(appC, pid, pname);
                } catch (Throwable ignored) {}
                try {
                    com.bolt.browser.util.CacheGuard.enforceBudget(appC);
                } catch (Throwable ignored) {}
                // v1.4.37-beta106 (P1.1) — storage breakdown after each
                // container close (already off the UI thread)
                try {
                    com.bolt.browser.util.StorageTruth.logNow(appC, "container-close");
                } catch (Throwable ignored) {}
            }, "bolt-container-close");
            th.setDaemon(true);
            th.start();
        }
```
```java
            // v1.4.37-beta106 (P1) — THE REOPEN DOOR IS RETIRED (owner's
            // law: undo tab is enough for accidental closes; a closed
            // container's storage is reclaimed and its identity is gone).
            // The picker always offers the two NEW-container doors only.
            // v1.4.37-beta38 (P3) — THE HONEST DOOR: when this WebView build
            // lacks MULTI_PROFILE, a "container" tab CANNOT isolate.
            final boolean mp = Tab.containerProfilesSupported(this);
            String title = "Container " + next
                    + (mp ? "" : " — this WebView can't isolate (same cookies)");
            String[] opts = new String[]{
                    "Copy of main — keep your logins, isolated from main",
                    "Fresh — an empty cookie jar (log into another account)"
            };
            com.bolt.browser.util.Ui.choiceSheet(this, title, opts,
                    -1, pick -> {
                        if (pick < 0) return;
                        openContainerTab(next, pick == 0);
                    });
        } catch (Throwable t) {
            try { Fx.toast(this, "Couldn't open a container tab"); } catch (Throwable ignored) {}
        }
    }

```
```kotlin
    /** v1.4.37-beta106 (P1.2) — THE CACHE BUDGET ENFORCER. Synchronous
     *  (call from a worker thread). Per profile: cache subtrees over 50 MB
     *  are emptied; the HTTP Cache dir over 32 MB is trimmed oldest-first.
     *  App-wide: the TRUE measured cache-class total is compared with the
     *  user's thresholds (default evict-to 64 MB, warn 96 MB) and evicted
     *  oldest-first; the hard 200 MB data budget still empties every cache
     *  subtree. Every reclaim line reports measured bytes. */
    @JvmStatic
    fun enforceBudget(ctx: Context): Long {
        val app = ctx.applicationContext ?: ctx
        visitLeft = Long.MAX_VALUE
        var freed = 0L
        try {
            val dataDir = try {
                app.applicationInfo.dataDir
            } catch (_: Throwable) { null } ?: return 0L
            val roots = File(dataDir).listFiles() ?: return 0L
            for (root in roots) {
                val rn = root.name
                if (!root.isDirectory) continue
                if (!(rn == "app_webview" || rn.startsWith("app_webview_"))) continue
                val profiles = ArrayList<File>()
                val def = File(root, "Default")
                if (def.isDirectory) profiles.add(def)
                val kids = try { root.listFiles() } catch (_: Throwable) { null }
                if (kids != null) for (k in kids) {
                    if (k.isDirectory && k.name.startsWith("Profile ")) profiles.add(k)
                }
                profiles.add(root) // legacy flat layout
                for (prof in profiles) {
                    val dirs = ArrayList<File>()
                    for (sub in SUBTREES) {
                        val d = File(prof, sub)
                        if (d.isDirectory) dirs.add(d)
                    }
                    if (dirs.isEmpty()) continue
                    val size = sizeOf(dirs)
                    if (size > PROFILE_CACHE_CAP) {
                        val f = emptyAll(dirsOf(dirs, STARTUP_SET))
                        freed += f
                        try {
                            Diag.log(app, "cache evict profile=" + prof.name
                                    + " bytes=" + f)
                        } catch (_: Throwable) {}
                    } else {
                        // P1.5 — the HTTP cache rolls at <= 32 MB oldest-first
                        val cacheDir = File(prof, "Cache")
                        if (cacheDir.isDirectory && du(cacheDir) > StorageTruth.HTTP_CACHE_CAP) {
                            val del = LongArray(1)
                            val f2 = StorageTruth.trimDirOldest(cacheDir, StorageTruth.HTTP_CACHE_CAP, del)
                            freed += f2
                            if (f2 > 0) try {
                                Diag.log(app, "cache evict http profile=" + prof.name
                                        + " freed=" + f2 + " capMb=32")
                            } catch (_: Throwable) {}
                        }
                    }
                }
            }
            // P1.2 — the TRUE measured cache-class budget (not the blind
            // 167 MB walk): evict oldest first under the user's threshold.
            val prefs = Prefs.get(app)
            val evictTo = prefs.storageEvictToMB().toLong() * 1024L * 1024L
            val warnAt = prefs.storageWarnMB().toLong() * 1024L * 1024L
            val truth = StorageTruth.measure(app)
            var over = truth.cacheClassBytes > warnAt || truth.totalBytes > DATA_BUDGET
            if (truth.cacheClassBytes > evictTo) {
                val f3 = StorageTruth.evictCacheClassTo(app, evictTo)
                freed += f3
                try {
                    Diag.log(app, "cache evict cacheClass freed=" + f3
                            + " targetMb=" + (evictTo / 1048576L))
                } catch (_: Throwable) {}
            }
            val after = StorageTruth.measure(app)
            if (after.cacheClassBytes > warnAt || after.totalBytes > DATA_BUDGET) over = true
            try {
                Diag.log(app, "storage budget total=" + StorageTruth.mb(after.totalBytes)
                        + "mb over=" + (if (over) 1 else 0)
                        + " cacheClassMB=" + StorageTruth.mb(after.cacheClassBytes)
                        + " warnMB=" + (warnAt / 1048576L)
                        + " evictToMB=" + (evictTo / 1048576L))
            } catch (_: Throwable) {}
            val before = du(File(dataDir))
            if (before > DATA_BUDGET) {
                val f = emptyAll(cacheDirs(app))
                freed += f
                try {
                    Diag.log(app, "cache budget total=" + before
                            + " freed=" + f)
                } catch (_: Throwable) {}
            }
        } catch (_: Throwable) {}
        return freed
    }

    /** v1.4.37-beta106 (P3) — rate-limited budget pass on a daemon thread. */
    @JvmStatic
    fun enforceBudgetAsync(ctx: Context) {
        val app = ctx.applicationContext ?: ctx
        val now = SystemClock.elapsedRealtime()
        synchronized(this) {
            if (lastBudgetAt != 0L && now - lastBudgetAt < BUDGET_INTERVAL_MS) return
            lastBudgetAt = now
        }
        Thread({
            try { enforceBudget(app) } catch (_: Throwable) {}
        }, "bolt-cache-budget").apply { isDaemon = true }.start()
    }

```
```java
        // v1.4.37-beta106 (P1) — THE APP-WIDE CLEAR also wipes every
        // container profile that is NOT currently open (closed identities
        // and legacy corpses); open container tabs keep their own profiles.
        if (cache || cookies || storage) {
            try { Tab.wipeClosedContainerProfiles(app, openContainerNames(app)); }
            catch (Throwable ignored) {}
        }
```
```java
    /** v1.4.37-beta106 (P1) — the profile names of the OPEN container tabs
     *  (the app-wide clears must never delete these). */
    private static java.util.HashSet<String> openContainerNames(Context app) {
        java.util.HashSet<String> keep = new java.util.HashSet<>();
        try {
            TabManager tm = TabManager.get(app);
            synchronized (tm.tabs) {
                for (Tab t : tm.tabs) {
                    if (t == null || t.profileId <= 0) continue;
                    String nm = t.containerProfile != null && t.containerProfile.length() > 0
                            ? t.containerProfile
                            : Tab.peekContainerProfileName(app, t.profileId);
                    if (nm != null) keep.add(nm);
                }
            }
        } catch (Throwable ignored) {}
        return keep;
    }

```
```java
    /** v1.4.37-beta106 (P1) — THE STORAGE RECLAMATION PROBE: closing a
     *  container tab deletes its WebView profile directory immediately and
     *  drops its slot identity. The dir must be gone within the 5 s target. */
    @Test
    public void closeContainerTab_deletesProfileDir_immediately() throws Exception {
        final int slot = 90;
        final String name = Tab.CONTAINER_PROFILE_PREFIX + "90-close-1";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p" + slot, name).commit();
        File prefStore = new File(webviewRoot, "pref_store");
        prefStore.getParentFile().mkdirs();
        java.io.FileWriter w = new java.io.FileWriter(prefStore);
        w.write("{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\": \"" + name + "\", \"path\": \"Profile 90\"}]}");
        w.close();
        File dir = new File(webviewRoot, "Profile 90");
        writeText(new File(dir, "Cookies"), "cookies");
        writeText(new File(new File(dir, "Cache"), "blob.bin"), "cache-data");
        assertTrue("fixture profile dir exists", dir.isDirectory());

        TabManager tm = TabManager.get(ctx);
        synchronized (tm.tabs) { tm.tabs.clear(); }
        Tab t = new Tab();
        t.profileId = slot;
        t.containerProfile = name;
        t.isHome = true;
        tm.addTab(t);
        tm.close(0);

        long deadline = System.currentTimeMillis() + 5000L;
        while (dir.exists() && System.currentTimeMillis() < deadline) {
            Thread.sleep(50L);
        }
        assertTrue("profile dir deleted within 5 s of close", !dir.exists());
        assertTrue("closed container's identity is gone forever",
                !Tab.hasContainerProfile(ctx, slot));
    }

    /** v1.4.37-beta106 (P3) — THE PER-PROFILE CACHE CAP: a profile whose
     *  cache subtrees exceed 50 MB is evicted (images/fonts re-download). */
    @Test
    public void cacheBudget_evictsProfileOver50MB() throws Exception {
        File cache = new File(new File(webviewRoot, "Profile 91"), "Cache");
        cache.mkdirs();
        java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                new File(cache, "big.bin"), "rw");
        try { raf.setLength(51L * 1024 * 1024); } finally { raf.close(); }
        long freed = com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        assertTrue("the 50 MB profile cap fired: freed=" + freed,
                freed >= 50L * 1024 * 1024);
        assertTrue("the over-cap cache entry was evicted",
                !new File(cache, "big.bin").exists());
        assertTrue("the profile dir itself stays", cache.getParentFile().isDirectory());
    }

    /** v1.4.37-beta106 (P3) — THE 200 MB DATA BUDGET PROBE: ten container
     *  profiles with 25 MB caches each (250 MB total) are trimmed under the
     *  total data-dir budget, and the profiles stay registered. */
    @Test
    public void cacheBudget_tenContainers_stayUnder200MB() throws Exception {
        // a previous test's async close-time budget pass may still be running;
        // let it settle before building this fixture (no assertion weakened).
        long settle = System.currentTimeMillis() + 3000L;
        while (System.currentTimeMillis() < settle && dirBytes(dataRoot) > 4L * 1024 * 1024) {
            Thread.sleep(50L);
        }
        for (int i = 0; i < 10; i++) {
            File cache = new File(new File(webviewRoot, "Profile " + (92 + i)), "Cache");
            cache.mkdirs();
            java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                    new File(cache, "video.bin"), "rw");
            try { raf.setLength(25L * 1024 * 1024); } finally { raf.close(); }
        }
        assertTrue("fixture starts over the 200 MB budget",
                dirBytes(dataRoot) > 200L * 1024 * 1024);
        com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        assertTrue("total app data dir is under 200 MB after the budget pass: "
                + dirBytes(dataRoot), dirBytes(dataRoot) < 200L * 1024 * 1024);
        assertTrue("all ten profile dirs still exist",
                new File(webviewRoot, "Profile 92").isDirectory()
                        && new File(webviewRoot, "Profile 101").isDirectory());
    }

    /** v1.4.37-beta106 (P1.1) — the storage breakdown names every class and
     *  totalMB matches the data-dir walk (Android Settings Data excludes the
     *  top-level cache/code_cache dirs) within +/-5%. */
    @Test
    public void storageBreakdown_reportsEveryClassAndTrueTotal() throws Exception {
        writeText(new File(new File(webviewRoot, "Default"), "Cookies"), "cookie");
        writeText(new File(new File(new File(webviewRoot, "Default"), "Cache"), "c.bin"), "cache");
        writeText(new File(new File(webviewRoot, "Profile 80"), "Cookies"), "p-cookie");
        writeText(new File(new File(new File(webviewRoot, "Profile 80"), "Cache"), "p.bin"), "p-cache");
        writeText(new File(new File(ctx.getFilesDir(), "switch_snaps"), "1.jpg"), "snap");
        writeText(new File(new File(ctx.getFilesDir(), "filters"), "builtin_hzpro.txt"), "filters");
        writeText(new File(ctx.getFilesDir(), "passwords.dat"), "vault");
        writeText(new File(ctx.getFilesDir(), "bookmarks.json"), "[]");
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://a\",\"hist\":\"" + repeat('A', 600) + "\"}]");
        writeText(new File(new File(dataRoot, "databases"), "app.db"), "db");
        writeText(new File(new File(dataRoot, "shared_prefs"), "x.xml"), "pref");
        writeText(new File(new File(ctx.getFilesDir(), "dlparts"), "a.part"), "part");
        writeText(new File(new File(dataRoot, "cache"), "tmp.bin"), "top-cache");

        com.bolt.browser.util.StorageTruth.Breakdown b =
                com.bolt.browser.util.StorageTruth.measure(ctx);
        String line = b.line("test");
        for (String k : new String[]{"webViewDefaultMB=", "webViewProfilesMB=",
                "httpCacheMB=", "snapsMB=", "histBlobsMB=", "filtersDerivedMB=",
                "dbsMB=", "prefsMB=", "vaultMB=", "downloadsMB=", "otherMB=",
                "totalMB=", "cacheClassMB="}) {
            assertTrue("breakdown names " + k, line.contains(k));
        }
        assertTrue("default profile measured", b.getWebViewDefault() > 0);
        assertTrue("named profile measured", b.getWebViewProfiles() > 0);
        assertTrue("http cache measured", b.getHttpCache() > 0);
        assertTrue("snapshots measured", b.getSnaps() > 0);
        assertTrue("filter derived measured", b.getFiltersDerived() > 0);
        assertTrue("vault measured", b.getVault() > 0);
        assertTrue("downloads parts measured", b.getDownloads() > 0);
        assertTrue("dbs measured", b.getDbs() > 0);
        assertTrue("prefs measured", b.getPrefs() > 0);
        assertTrue("hist blobs measured", b.getHistBlobs() > 0);
        long walk = 0;
        for (File top : dataRoot.listFiles()) {
            String n = top.getName();
            if ("cache".equals(n) || "code_cache".equals(n)) continue;
            walk += dirBytes(top);
        }
        double delta = Math.abs(b.getTotalBytes() - walk) / (double) Math.max(1L, walk);
        assertTrue("totalMB within +/-5% of the walk: " + b.getTotalBytes() + " vs " + walk,
                delta <= 0.05);
    }

    /** v1.4.37-beta106 (P1.4/P1.5) — deep reclaim drops cache-class, over-cap
     *  derived data and orphan/legacy profiles, while vault/bookmarks/history/
     *  live profile cookies/tabs/workspaces survive. Idempotent. */
    @Test
    public void storageDeepReclaim_freesGarbageAndPreservesUserData() throws Exception {
        String keep = Tab.CONTAINER_PROFILE_PREFIX + "70-keep";
        String gone = Tab.CONTAINER_PROFILE_PREFIX + "71-gone";
        String legacy = Tab.LEGACY_CONTAINER_PROFILE_PREFIX + "72";
        File prefStore = new File(webviewRoot, "pref_store");
        writeText(prefStore, "{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\":\"" + keep + "\",\"path\":\"Profile 70\"},"
                + "{\"name\":\"" + gone + "\",\"path\":\"Profile 71\"},"
                + "{\"name\":\"" + legacy + "\",\"path\":\"Profile 72\"}]}");
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p70", keep).putString("p71", gone).putString("p72", legacy).commit();
        File keepDir = new File(webviewRoot, "Profile 70");
        writeText(new File(keepDir, "Cookies"), "LIVE-COOKIE");
        writeText(new File(new File(keepDir, "Local Storage"), "ls"), "LOGIN-STATE");
        File goneDir = new File(webviewRoot, "Profile 71");
        writeText(new File(goneDir, "Cookies"), "dead");
        writeText(new File(new File(new File(webviewRoot, "Profile 71"), "Cache"), "c.bin"), "dead-cache");
        File legacyDir = new File(webviewRoot, "Profile 72");
        writeText(new File(legacyDir, "Cookies"), "old");
        File orphanDir = new File(webviewRoot, "Profile 73");
        writeText(new File(orphanDir, "Cookies"), "orphan");
        writeText(new File(new File(new File(webviewRoot, "Default"), "Cache"), "http.bin"),
                repeat('C', 200000));
        writeText(new File(new File(webviewRoot, "Default"), "Cookies"), "MAIN-COOKIE");
        File vault = new File(ctx.getFilesDir(), "passwords.dat");
        File bm = new File(ctx.getFilesDir(), "bookmarks.json");
        File hist = new File(ctx.getFilesDir(), "history.json");
        writeText(vault, "VAULT-SECRET");
        writeText(bm, "[{\"url\":\"https://bm\",\"title\":\"BM\"}]");
        writeText(hist, "[{\"url\":\"https://hist\",\"title\":\"H\"}]");
        File tabs = new File(ctx.getFilesDir(), "tabs.json");
        writeText(tabs, "[{\"url\":\"https://keep\",\"cpn\":\"" + keep + "\",\"hist\":\""
                + repeat('H', 70000) + "\"},{\"url\":\"https://plain\",\"hist\":\"SHORT\"}]");
        File ws = new File(ctx.getFilesDir(), "workspaces.json");
        writeText(ws, "[{\"name\":\"Personal\",\"tabs\":[{\"url\":\"https://ws\",\"cpn\":\""
                + keep + "\"}]}]");
        File snaps = new File(new File(ctx.getFilesDir(), "switch_snaps"), "s");
        snaps.mkdirs();
        long base = 1700000000000L;
        for (int i = 0; i < 25; i++) {
            File f = new File(snaps, i + ".jpg");
            writeText(f, repeat('S', 4096));
            f.setLastModified(base + i * 1000L);
        }
        File filters = new File(ctx.getFilesDir(), "filters");
        File hz = new File(filters, "builtin_hzpro.txt");
        writeText(hz, repeat('F', 20 * 1024 * 1024));
        hz.setLastModified(base - 5000L);
        File el = new File(filters, "builtin_easylist.txt");
        writeText(el, repeat('E', 1024 * 1024));
        el.setLastModified(base);
        writeText(new File(new File(dataRoot, "cache"), "trash.bin"), repeat('T', 100000));

        long before = com.bolt.browser.util.StorageTruth.measure(ctx).getTotalBytes();
        long[] r = com.bolt.browser.util.StorageTruth.deepReclaim(ctx, true);
        assertTrue("deep reclaim freed real bytes: " + r[0], r[0] > 200000L);
        assertTrue("deep reclaim items counted: " + r[1], r[1] >= 6L);
        assertTrue("live container profile kept", keepDir.isDirectory());
        assertEquals("live profile cookie untouched", "LIVE-COOKIE", readText(new File(keepDir, "Cookies")));
        assertTrue("live profile login state untouched", new File(keepDir, "Local Storage").isDirectory());
        assertTrue("closed container profile reclaimed", !goneDir.exists());
        assertTrue("legacy container profile reclaimed", !legacyDir.exists());
        assertTrue("orphan profile dir reclaimed", !orphanDir.exists());
        assertTrue("main profile cookies untouched", new File(new File(webviewRoot, "Default"), "Cookies").isFile());
        assertEquals("vault untouched", "VAULT-SECRET", readText(vault));
        assertEquals("bookmarks untouched", "[{\"url\":\"https://bm\",\"title\":\"BM\"}]", readText(bm));
        assertEquals("history untouched", "[{\"url\":\"https://hist\",\"title\":\"H\"}]", readText(hist));
        String tabsTxt = readText(tabs);
        assertTrue("tabs kept: " + tabsTxt, tabsTxt.contains("keep") && tabsTxt.contains("plain"));
        assertTrue("oversized hist blob trimmed", !tabsTxt.contains("HHHHHHHHHH"));
        assertTrue("small hist blob kept", tabsTxt.contains("SHORT"));
        assertTrue("workspace kept container tab", readText(ws).contains("ws") && readText(ws).contains(keep));
        int snapCount = snaps.listFiles() == null ? 0 : snaps.listFiles().length;
        assertTrue("snapshots capped at 20 files: " + snapCount, snapCount <= 20);
        assertTrue("newest snapshot survives", new File(snaps, "24.jpg").exists());
        long filterBytes = dirBytes(filters);
        assertTrue("filter derived capped at 16 MB: " + filterBytes,
                filterBytes <= com.bolt.browser.util.StorageTruth.FILTER_DERIVED_CAP);
        assertTrue("http cache cleared", !new File(new File(new File(webviewRoot, "Default"), "Cache"), "http.bin").exists());
        assertTrue("app cache dir cleared", dirBytes(new File(dataRoot, "cache")) == 0L);
        long after = com.bolt.browser.util.StorageTruth.measure(ctx).getTotalBytes();
        assertTrue("measured total dropped: " + before + " -> " + after, after < before);
        assertTrue("deep reclaim marker written", com.bolt.browser.util.StorageTruth.deepReclaimDone(ctx));
        long[] second = com.bolt.browser.util.StorageTruth.deepReclaim(ctx, false);
        assertEquals("deep reclaim runs once", 0L, second[0]);
    }

    /** v1.4.37-beta106 (P1.2) — enforceBudget uses the true cache-class
     *  measurement and evicts oldest-first down to the 64 MB default. */
    @Test
    public void storageBudget_evictsCacheClassTo64MB() throws Exception {
        for (int i = 0; i < 3; i++) {
            File cache = new File(new File(webviewRoot, "Profile " + (301 + i)), "Cache");
            cache.mkdirs();
            java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                    new File(cache, "video.bin"), "rw");
            try { raf.setLength(30L * 1024 * 1024); } finally { raf.close(); }
            new File(cache, "video.bin").setLastModified(1700000000000L + i * 1000L);
        }
        assertTrue("fixture starts over the 64 MB cache-class evict-to",
                com.bolt.browser.util.StorageTruth.measure(ctx).getCacheClassBytes()
                        > 64L * 1024 * 1024);
        com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        long cc = com.bolt.browser.util.StorageTruth.measure(ctx).getCacheClassBytes();
        assertTrue("cache-class evicted to <= 64 MB: " + cc, cc <= 64L * 1024 * 1024);
    }

    private static String repeat(char ch, int n) {
        char[] a = new char[n];
        java.util.Arrays.fill(a, ch);
        return new String(a);
    }

    private static long dirBytes(File f) {
        if (f == null || !f.exists()) return 0L;
        if (f.isFile()) return f.length();
        long total = 0L;
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) total += dirBytes(k);
        return total;
    }

```
```kotlin
object StorageTruth {

    /** brief P1.5 caps */
    const val HTTP_CACHE_CAP = 32L * 1024 * 1024
    const val SNAPS_MAX_FILES = 20
    const val SNAPS_MAX_BYTES = 8L * 1024 * 1024
    const val HIST_CAP_PER_TAB = 64L * 1024
    const val HIST_CAP_TOTAL = 4L * 1024 * 1024
    const val FILTER_DERIVED_CAP = 16L * 1024 * 1024

```
```kotlin
        fun walkWeb(base: File, dir: File, rel: String) {
            if (expired()) return
            val kids = try { dir.listFiles() } catch (_: Throwable) { null } ?: return
            for (f in kids) {
                val r = if (rel.isEmpty()) f.name else rel + File.separator + f.name
                if (f.isDirectory) {
                    walkWeb(base, f, r)
                } else {
                    val len = try { f.length() } catch (_: Throwable) { 0L }
                    if (cacheSegments(r)) http += len
                    else if (rel.startsWith("Profile ")) webProf += len
                    else if (rel.startsWith("Default") || rel.isEmpty()) webDef += len
                    else if (r.contains(File.separator + "Profile ")) webProf += len
                    else webDef += len
                }
            }
        }

        fun walkFiles(f: File, top: String, rel: String) {
            if (expired()) return
            if (f.isDirectory) {
                val kids = try { f.listFiles() } catch (_: Throwable) { null } ?: return
                for (k in kids) walkFiles(k, top, if (rel.isEmpty()) k.name else rel + File.separator + k.name)
                return
            }
            val len = try { f.length() } catch (_: Throwable) { 0L }
            val first = if (rel.indexOf(File.separatorChar) >= 0) rel.substring(0, rel.indexOf(File.separatorChar)) else rel
            when {
                top == "files" && first == "switch_snaps" -> snaps += len
                top == "files" && first == "filters" -> filters += len
                top == "files" && (first == "passwords.dat" || first == "passwords.index.json") -> vault += len
                top == "files" && (first == "dlparts" || first == "Download") -> downloads += len
                top == "files" && (first == "tabs.json" || first == "workspaces.json"
                        || first == "prefs.json" || first == "sites.json"
                        || first == "bookmarks.json" || first == "history.json"
                        || first == "tabtrash.json" || first == "downloads.json"
                        || first == "tabs_active.json") -> prefs += len
                top == "files" -> other += len
                else -> other += len
            }
        }

        try {
            val dataDir = File(app.applicationInfo.dataDir)
            val kids = try { dataDir.listFiles() } catch (_: Throwable) { null } ?: emptyArray()
            for (c in kids) {
                if (expired()) break
                val n = c.name
                if (n == "cache" || n == "code_cache") {
                    topCache += duBounded(c, ::expired)
                    continue
                }
                when {
                    c.isDirectory && isWebRoot(n) -> walkWeb(c, c, "")
                    c.isDirectory && n == "databases" -> dbs += duBounded(c, ::expired)
                    c.isDirectory && (n == "shared_prefs" || n == "no_backup") -> prefs += duBounded(c, ::expired)
                    c.isDirectory && n == "files" -> walkFiles(c, "files", "")
                    c.isDirectory -> other += duBounded(c, ::expired)
                    else -> prefs += try { c.length() } catch (_: Throwable) { 0L }
                }
            }
            // hist blobs are strings inside tabs.json/workspaces.json:
            // name their share separately and subtract it from prefsMB.
            val tabsF = File(app.filesDir, "tabs.json")
            val wsF = File(app.filesDir, "workspaces.json")
            hist = estimateHistBytes(tabsF, ::expired) + estimateHistBytes(wsF, ::expired)
            if (hist > prefs) hist = prefs
            prefs -= hist
```
```kotlin
    fun deepReclaim(ctx: Context, force: Boolean = false): LongArray {
        val app = ctx.applicationContext ?: ctx
        val out = LongArray(2)
        if (!force && deepReclaimDone(app)) return out
        val deleted = LongArray(1)
        val before = measure(app)
        try {
            Diag.log(app, before.line("deep-before"))
        } catch (_: Throwable) {}
        var expected = 0L
        try {
            // 1) orphan/legacy container profiles (never referenced live/workspace)
            try {
                val r = com.bolt.browser.core.Tab.deepReclaimContainerProfiles(app)
                expected += r[0]
                deleted[0] += r[1]
            } catch (_: Throwable) {}
            // 2) all allowlisted WebView cache subtrees (cache-class by definition)
            expected += clearProfileCaches(app, deleted)
            // 3) snapshots on disk <= 20 files and <= 8 MB
            val snapDir = File(app.filesDir, "switch_snaps")
            if (snapDir.isDirectory) expected += trimOldestFiles(snapDir, SNAPS_MAX_FILES, SNAPS_MAX_BYTES, deleted)
            // 4) hist blobs <= 64 KB/tab and <= 4 MB total
            val used = LongArray(1)
            expected += trimHistFile(File(app.filesDir, "tabs.json"), used, deleted)
            expected += trimHistFile(File(app.filesDir, "workspaces.json"), used, deleted)
            // 5) derived filter precompile/download files <= 16 MB
            expected += trimFilterDerived(app, FILTER_DERIVED_CAP, deleted)
            // 6) the app cache dir is cache-class too
            run {
                val cd = app.cacheDir
                if (cd != null && cd.isDirectory) expected += rmContents(cd, deleted)
            }
        } catch (_: Throwable) {}
```
```kotlin
        val measured = Math.max(0L, before.totalBytes - after.totalBytes)
        // honest number: measured before/after (never an estimate)
        out[0] = measured
        out[1] = deleted[0]
        try {
            Diag.log(app, "storage deepReclaim freedMB=" + mb(measured)
                    + " items=" + out[1] + " beforeMB=" + before.totalMB()
                    + " afterMB=" + after.totalMB()
                    + " expectedBytes=" + expected)
            Diag.log(app, after.line("deep-after"))
```
```kotlin
    fun clearDerivedOnShutdown(ctx: Context): Long {
        val app = ctx.applicationContext ?: ctx
        val deleted = LongArray(1)
        val freed = trimFilterDerived(app, 0L, deleted)
        try {
            Diag.log(app, "storage derivedCleared freedMB=" + mb(freed) + " items=" + deleted[0])
```
```java
    /** v1.4.37-beta106 (P2) — the integer percent label for the split ratio. */
    private int splitPct(float w) {
        return Math.round(Math.max(0f, Math.min(1f, w)) * 100f);
    }

    /** v1.4.37-beta106 (P2) — apply + clamp the split ratio. Min pane height
     *  is 120 dp each side; the ratio persists in Prefs when [persist] and
     *  every change logs `split ratio top=<pct> bot=<pct> src=drag|preset|restore`. */
    protected void applySplitRatio(float ratio, String src, boolean persist) {
        try {
            if (!splitOn() || splitLL == null) return;
            float r = ratio;
            int avail = splitLL.getHeight()
                    - (splitDivider == null ? 0 : splitDivider.getHeight());
            if (avail > 0) {
                float minR = Math.min(0.45f, Fx.dp(this, 120) / (float) avail);
                r = Math.max(minR, Math.min(1f - minR, r));
            }
            r = Math.max(0.20f, Math.min(0.80f, r));
            splitWeight = r;
            if (splitTopLp != null) splitTopLp.weight = r;
            if (splitBotLp != null) splitBotLp.weight = 1f - r;
            splitLL.requestLayout();
            if (persist) {
                try { prefs.setSplitRatio(r); } catch (Throwable ignored) {}
            }
            if (src != null) {
                try {
                    com.bolt.browser.util.Diag.log(this, "split ratio top="
                            + splitPct(r) + " bot=" + splitPct(1f - r)
                            + " src=" + src);
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P2) — long-press presets (30/50/70): one gesture,
     *  then one tap picks the ratio. */
    protected void showSplitRatioPresets() {
        try {
            String[] opts = new String[]{"30 / 70", "50 / 50", "70 / 30"};
            com.bolt.browser.util.Ui.choiceSheet(this, "Split ratio", opts, -1, pick -> {
                if (pick < 0) return;
                float r = pick == 0 ? 0.30f : pick == 2 ? 0.70f : 0.50f;
                applySplitRatio(r, "preset", true);
            });
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P2) — the split handle: a 28 dp touch band with a
     *  visible grip. Drag moves the divider live under the finger; long-press
     *  opens the 30/50/70 presets; release persists the ratio (src=drag). */
    protected class SplitHandle extends View {
        private final android.graphics.Paint gripPaint =
                new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.os.Handler pressH =
                new android.os.Handler(android.os.Looper.getMainLooper());
        private float downRawY;
        private boolean dragging;
        private boolean longFired;
        private final Runnable longPress = () -> {
            if (dragging) return;
            longFired = true;
            try { performHapticFeedback(android.view.HapticFeedbackConstants.LONG_PRESS); }
            catch (Throwable ignored) {}
            showSplitRatioPresets();
        };

        SplitHandle(android.content.Context c) {
            super(c);
            setClickable(true);
            setFocusable(true);
            setContentDescription("Split divider — drag to resize, long press for 30/50/70 presets");
        }

        @Override
        protected void onDraw(android.graphics.Canvas canvas) {
            super.onDraw(canvas);
            try {
                float cx = getWidth() / 2f;
                float cy = getHeight() / 2f;
                float half = Fx.dp(getContext(), 22);
                gripPaint.setColor(Fx.dim(getContext()));
                gripPaint.setAlpha(150);
                for (int i = -1; i <= 1; i++) {
                    float y = cy + i * Fx.dp(getContext(), 6);
                    canvas.drawRoundRect(cx - half, y - 2f,
                            cx + half, y + 2f,
                            Fx.dp(getContext(), 2), Fx.dp(getContext(), 2), gripPaint);
                }
            } catch (Throwable ignored) {}
        }

        private void dragTo(float rawY) {
            try {
                if (splitLL == null) return;
                int[] loc = new int[2];
                splitLL.getLocationOnScreen(loc);
                int avail = splitLL.getHeight()
                        - (splitDivider == null ? 0 : splitDivider.getHeight());
                if (avail <= 0) return;
                float rel = rawY - loc[1]
                        - (splitDivider == null ? 0 : splitDivider.getHeight() / 2f);
                applySplitRatio(rel / avail, null, false);
            } catch (Throwable ignored) {}
        }

        @Override
        public boolean onTouchEvent(android.view.MotionEvent ev) {
            try {
                switch (ev.getActionMasked()) {
                    case android.view.MotionEvent.ACTION_DOWN:
                        downRawY = ev.getRawY();
                        dragging = false;
                        longFired = false;
                        pressH.removeCallbacks(longPress);
                        pressH.postDelayed(longPress, android.view.ViewConfiguration
                                .get(getContext()).getLongPressTimeout());
                        return true;
                    case android.view.MotionEvent.ACTION_MOVE:
                        if (!longFired) {
                            if (!dragging && Math.abs(ev.getRawY() - downRawY)
                                    > Fx.dp(getContext(), 6)) {
                                dragging = true;
                                pressH.removeCallbacks(longPress);
                            }
                            if (dragging) dragTo(ev.getRawY());
                        }
                        return true;
                    case android.view.MotionEvent.ACTION_UP:
                        pressH.removeCallbacks(longPress);
                        if (!longFired) {
                            if (dragging) {
                                dragging = false;
                                applySplitRatio(splitWeight, "drag", true);
                            } else {
                                performClick();
                            }
                        }
                        dragging = false;
                        return true;
                    case android.view.MotionEvent.ACTION_CANCEL:
                        pressH.removeCallbacks(longPress);
                        dragging = false;
                        return true;
                }
            } catch (Throwable ignored) {}
            return super.onTouchEvent(ev);
        }

        @Override
        public boolean performClick() {
            super.performClick();
            return true;
        }
    }

    /** v1.4.37-beta105 (P1) — unmount the pair WITHOUT touching either
     *  tab: both views detach from their panes, the pair leaves flContent,
     *  and the focus/chrome fields reset. Callers then run showTab or fall
     *  through to the ordinary single-pane path. */
    protected void unmountSplit() {
        try {
            LinearLayout ll = splitLL;
            FrameLayout top = splitTopPane, bot = splitBotPane;
            splitLL = null;
            splitTopPane = null;
            splitBotPane = null;
            splitTopIdx = -1;
            splitBotIdx = -1;
            splitTopTab = null;
            splitBotTab = null;
            splitDivider = null;
            splitTopLp = null;
            splitBotLp = null;
            try { if (top != null) top.removeAllViews(); } catch (Throwable ignored) {}
            try { if (bot != null) bot.removeAllViews(); } catch (Throwable ignored) {}
            try {
                if (ll != null) {
                    if (ll.getParent() instanceof ViewGroup)
                        ((ViewGroup) ll.getParent()).removeView(ll);
                    else try { flContent.removeView(ll); } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    /** put one member's own view into its pane (detaching, never destroying). */
    private void mountPane(FrameLayout pane, Tab t) {
        if (pane == null || t == null) return;
        View want = splitViewOf(t);
        if (want == null) return;
        if (want.getParent() == pane && pane.getChildCount() == 1) return;
        try {
            for (int i = pane.getChildCount() - 1; i >= 0; i--) {
                View c = pane.getChildAt(i);
                if (c != want) pane.removeViewAt(i);
            }
        } catch (Throwable ignored) {}
        try {
            if (want.getParent() instanceof ViewGroup)
                ((ViewGroup) want.getParent()).removeView(want);
        } catch (Throwable ignored) {}
        try {
            if (want.getParent() != pane)
                pane.addView(want, new FrameLayout.LayoutParams(-1, -1));
        } catch (Throwable ignored) {}
    }

    /** attach the pair container as flContent's only child and refresh both
     *  panes' views (the home singleton and any rebuilt web land here). */
    private void mountSplitPanes() {
        try {
            if (splitLL == null) return;
            for (int i = flContent.getChildCount() - 1; i >= 0; i--) {
                View c = flContent.getChildAt(i);
                if (c != splitLL) flContent.removeViewAt(i);
            }
            if (splitLL.getParent() instanceof ViewGroup)
                ((ViewGroup) splitLL.getParent()).removeView(splitLL);
            flContent.addView(splitLL, new FrameLayout.LayoutParams(-1, -1));
            mountPane(splitTopPane, splitTopTab);
            mountPane(splitBotPane, splitBotTab);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P1) — THE RE-PAIR: one member's view changed (a
     *  home tab navigated to a page, a page went home, a web was rebuilt).
     *  Run the ordinary single-pane pass for that tab (it owns the build +
     *  wiring laws), then put both members back into the pair. When both
     *  members would be HOME tabs (one shared home view cannot fill two
     *  panes), the pair collapses to the focused tab instead. */
    private void remountSplitFor(int idx) {
        LinearLayout ll = splitLL;
        FrameLayout top = splitTopPane, bot = splitBotPane;
        Tab tTop = splitTopTab, tBot = splitBotTab;
        splitLL = null;
        splitTopPane = null;
        splitBotPane = null;
        splitTopIdx = -1;
        splitBotIdx = -1;
        splitTopTab = null;
        splitBotTab = null;
        try {
            if (ll != null && ll.getParent() instanceof ViewGroup)
                ((ViewGroup) ll.getParent()).removeView(ll);
        } catch (Throwable ignored) {}
        // the shared home view may still sit in a pane — detach it before
        // the ordinary pass tries to add it to flContent
        try {
            if (homeView != null && homeView.getParent() instanceof ViewGroup)
                ((ViewGroup) homeView.getParent()).removeView(homeView);
        } catch (Throwable ignored) {}
        showTab(idx, false);   // ordinary pass: builds/attaches the new view
        if (tTop == null || tBot == null || splitIndexOf(tTop) < 0
                || splitIndexOf(tBot) < 0) return;   // a member vanished mid-pass
        if (tTop.isHome && tBot.isHome) {
            // both halves want the ONE shared home view: collapse to the
            // focused tab (the ordinary pass already showed it)
            try { if (top != null) top.removeAllViews(); } catch (Throwable ignored) {}
            try { if (bot != null) bot.removeAllViews(); } catch (Throwable ignored) {}
            shownTabRef = activeTab();
            shownTabIndex = Math.max(0, tm.active);
            updateBars();
            return;
        }
        splitLL = ll;
        splitTopPane = top;
        splitBotPane = bot;
        splitTopTab = tTop;
        splitBotTab = tBot;
        splitTopIdx = splitIndexOf(tTop);
        splitBotIdx = splitIndexOf(tBot);
        mountSplitPanes();
        setSplitFocus(idx == splitBotIdx);
        updateBars();
        try { applyContentInsets(); } catch (Throwable ignored) {}
        try {
            com.bolt.browser.util.Diag.log(this, "split remount top="
                    + splitTopIdx + " bot=" + splitBotIdx
                    + " ratio=" + splitPct(splitWeight) + "/" + splitPct(1f - splitWeight));
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta34 (P4) — THE ENTER: current tab on top + a fresh home
     *  tab below, both fully wired through the ordinary showTab passes
     *  (the reuse law above), then both views move into the pair panes.
     *  Never in incognito (the fresh-tab flow adds a normal-mode tab).
     *  v1.4.37-beta105 (P1) — THE ENTER REPAIR: the bottom home pane reads
     *  the shared homeView (not the never-set Tab.homeView); a home top tab
     *  is refused BEFORE the fresh tab is created (no leaked tab); any
     *  failure closes the fresh tab; focus rides SplitPane (no child
     *  OnTouchListener overwritten). */
    protected void enterSplitView() {
        try {
            if (splitOn()) {
                Fx.toast(this, "Already split — tap Exit split in the menu");
                return;
            }
            Tab top = activeTab();
            if (top == null) return;
            // THE HOME GUARD: the start page is one shared view — it cannot
            // fill BOTH panes. Refuse BEFORE creating the fresh tab.
            if (top.isHome) {
                Fx.toast(this, "Open a web page first — split shows two pages");
                return;
            }
            int topIdx = tm.active;
            // the bottom half: a FRESH home tab right after the current one
            Tab bot = tm.newTabAt(topIdx + 1);
            if (bot == null) return;
            int botIdx = topIdx + 1;
            // wire BOTH halves through the ordinary passes (clients, bridge,
            // listeners, insets — every law applies verbatim)
            showTab(botIdx);
            showTab(topIdx);
            if (homeView == null) {
                try { buildHomeView(); } catch (Throwable ignored) {}
            }
            // mount both halves' views into their panes
            Tab tTop = tm.tabs.get(topIdx), tBot = tm.tabs.get(botIdx);
            View topView = splitViewOf(tTop);
            View botView = splitViewOf(tBot);
            if (topView == null || botView == null || topView == botView) {
                Fx.toast(this, "Can't split this tab");
                // no leak: close the fresh tab and restore the top tab
                try { tm.close(botIdx); } catch (Throwable ignored) {}
                try { showTab(Math.max(0, Math.min(topIdx, tm.tabs.size() - 1))); }
                catch (Throwable ignored) {}
                return;
            }
            // build the pair container (v1.4.37-beta106 P2: a >=28 dp
            // draggable handle with a visible grip; presets 30/50/70 on
            // long-press; ratio persisted globally and restored per split)
            LinearLayout ll = new LinearLayout(this);
            ll.setOrientation(LinearLayout.VERTICAL);
            splitTopPane = new SplitPane(this, false);
            splitBotPane = new SplitPane(this, true);
            splitTopLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            splitBotLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            final SplitHandle divider = new SplitHandle(this);
            splitDivider = divider;
            LinearLayout.LayoutParams divLp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 28));
            ll.addView(splitTopPane, splitTopLp);
            ll.addView(divider, divLp);
            ll.addView(splitBotPane, splitBotLp);
            // RESERVE-BEFORE-ATTACHTREE: the handle owns its touch feed;
            // PressFx must never replace it.
            com.bolt.browser.util.PressFx.reserve(divider);
            for (View v : new View[] { topView, botView }) {
                try {
                    if (v.getParent() instanceof ViewGroup)
                        ((ViewGroup) v.getParent()).removeView(v);
                } catch (Throwable ignored) {}
            }
            splitTopPane.addView(topView, new FrameLayout.LayoutParams(-1, -1));
            splitBotPane.addView(botView, new FrameLayout.LayoutParams(-1, -1));
            splitLL = ll;
            splitTopIdx = topIdx;
            splitBotIdx = botIdx;
            splitTopTab = tTop;
            splitBotTab = tBot;
            splitWeight = prefs.splitRatio();
            mountSplitPanes();
            setSplitFocus(false);
            shownTabRef = tTop;
            shownTabIndex = topIdx;
            updateBars();
            try { applyContentInsets(); } catch (Throwable ignored) {}
            final String enterRatio = splitPct(splitWeight) + "/" + splitPct(1f - splitWeight);
            try {
                com.bolt.browser.util.Diag.log(this, "split enter top=" + topIdx
                        + " bot=" + botIdx + " ratio=" + enterRatio);
            } catch (Throwable ignored) {}
            applySplitRatio(splitWeight, "restore", false);
            Fx.toast(this, "Split view — drag the handle, long-press for 30/50/70, tap a pane to focus it");
        } catch (Throwable t) {
            try { unmountSplit(); } catch (Throwable ignored) {}
            try { showTab(Math.max(0, tm.active)); } catch (Throwable ignored) {}
        }
    }

    /** v1.4.37-beta105 (P1) — the beta34 focus wrapper used to strip its
     *  listener here with setOnTouchListener(null), wiping the WebView's
     *  own touch-position recorder; the SplitPane now owns the focus route,
     *  so nothing needs stripping. Kept as a no-op door for older callers. */
    private void detachSplitViews() {}

    /** v1.4.37-beta34 (P4) — THE FOCUS ROUTER: tm.active follows the
     *  last-touched pane (the omnibox, the back button, every menu read
     *  activeTab() — they all naturally act on the focused half).
     *  v1.4.37-beta105 (P1): resolves the member by OBJECT (never a stale
     *  index) and keeps shownTabRef/Index coherent with it. */
    protected void setSplitFocus(boolean bot) {
        try {
            if (!splitOn()) return;
            Tab t = bot ? splitBotTab : splitTopTab;
            if (t == null) return;
            int idx = splitIndexOf(t);
            if (idx < 0 || idx >= tm.tabs.size()) return;
            splitTopIdx = splitIndexOf(splitTopTab);
            splitBotIdx = splitIndexOf(splitBotTab);
            if (tm.active != idx) {
                tm.active = idx;
                shownTabRef = t;
                shownTabIndex = idx;
                updateBars();
                try { tm.scheduleSave(); } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta34 (P6) — THE NEXT-CONTAINER OPENER: opens a fresh home
     *  tab in the container AFTER the highest one currently live (rotating
     *  1..5 — a tap with container 5 live re-opens container 1). The tab's
     *  profile gives it its own cookie jar: log account A into a container-1
     *  tab, account B into a container-2 tab, and both stay signed in side
     *  by side (the field's exact productivity ask). A toast names the
     *  container so the rotation is legible.
     *  v1.4.37-beta36 (P9) — THE FRESH-OR-COPY ASK (the field: "make it
     *  ask if I want a fresh container or a copy of the main browser. If I
     *  choose a copy of the main browser, keep its cookies in the new
     *  container so that I don't have to log in to any accounts again. But
     *  still since they are in different containers, switching active
     *  account in the container tab should not change the account in the
     *  main tabs"): FRESH = the old behavior (an empty jar); COPY-MAIN
     *  clones the DEFAULT profile's cookies for every host the user has
     *  actually visited (the live tabs' own back-forward histories — the
     *  honest visited set) into the container's OWN jar via the
     *  androidx.webkit Profile.getCookieManager() (vendored 1.14 carries
     *  it — VERIFIED against the live AAR's class descriptors this
     *  session). The clone is session-scoped at worst (the public
     *  getCookie() answer carries no expiry attributes) — the logins ride
     *  within the process; a re-open of the same container re-clones. The
     *  ISOLATION is the profile's own: whatever the user does in the
     *  container NEVER writes the main jar (the isolation the field
     *  asked for by name). */
    /** v1.4.37-beta83 — Lowest unused container id across live tabs (1..20),
     *  so opening a new container never collides with an active container. */
    protected int nextFreeContainerId() {
        return nextContainerId(false);
    }

    /** v1.4.37-beta104 (A1 fix) — slot for a NEW (Fresh) container: a free
     *  live/workspace slot that ALSO has no persisted identity. A closed
     *  container keeps its slot's saved logins; a Fresh open gets a new slot. */
    protected int nextFreshContainerId() {
        return nextContainerId(true);
    }

    private int nextContainerId(boolean skipPersisted) {
        boolean[] used = new boolean[21];
        synchronized (tm.tabs) {
            for (int i = 0; i < tm.tabs.size(); i++) {
                Tab o = tm.tabs.get(i);
                if (o != null && o.profileId >= 1 && o.profileId <= 20) used[o.profileId] = true;
            }
        }
        // v1.4.37-beta104 (A2): reserving slot ids across saved workspace
        // tabs stops two workspaces opening containers on the SAME id.
        try {
            for (com.bolt.browser.util.Workspaces.Space sp
                    : com.bolt.browser.util.Workspaces.list(this)) {
                for (org.json.JSONObject o : sp.rawTabs) {
                    int pd = o.optInt("pid", 0);
                    if (pd >= 1 && pd <= 20) used[pd] = true;
                }
            }
        } catch (Throwable ignored) {}
        if (skipPersisted) {
            try {
                return com.bolt.browser.core.Tab.freshContainerSlot(this, used);
            } catch (Throwable ignored) {}
        }
        for (int i = 1; i <= 20; i++) if (!used[i]) return i;
        return 21;
    }

    protected void openNextContainerTab() {
        try {
            final int next = nextFreeContainerId();
            if (next > 20) {
                Fx.toast(this, "All 20 containers are in use — close a container tab first");
                return;
            }
            // v1.4.37-beta106 (P1) — THE REOPEN DOOR IS RETIRED (owner's
            // law: undo tab is enough for accidental closes; a closed
            // container's storage is reclaimed and its identity is gone).
            // The picker always offers the two NEW-container doors only.
            // v1.4.37-beta38 (P3) — THE HONEST DOOR: when this WebView build
            // lacks MULTI_PROFILE, a "container" tab CANNOT isolate.
            final boolean mp = Tab.containerProfilesSupported(this);
            String title = "Container " + next
                    + (mp ? "" : " — this WebView can't isolate (same cookies)");
            String[] opts = new String[]{
                    "Copy of main — keep your logins, isolated from main",
                    "Fresh — an empty cookie jar (log into another account)"
            };
            com.bolt.browser.util.Ui.choiceSheet(this, title, opts,
                    -1, pick -> {
                        if (pick < 0) return;
                        openContainerTab(next, pick == 0);
                    });
        } catch (Throwable t) {
            try { Fx.toast(this, "Couldn't open a container tab"); } catch (Throwable ignored) {}
        }
    }

```
```java
    /** v1.4.37-beta106 (P1.2) — the Storage budget dialog: the true measured
     *  breakdown plus the three threshold presets (evict-to / warn). */
    private void showStorageBudget() {
        String title = "Storage budget — " + prefs.storageEvictToMB()
                + " MB evict-to, warn at " + prefs.storageWarnMB() + " MB";
        String[] opts = new String[]{
                "Balanced — evict to 64 MB, warn at 96 MB",
                "Tight — evict to 48 MB, warn at 72 MB",
                "Relaxed — evict to 96 MB, warn at 128 MB"
        };
        com.bolt.browser.util.Ui.choiceSheet(this, title, opts, -1, pick -> {
            int ev = 64, wn = 96;
            if (pick == 1) { ev = 48; wn = 72; }
            else if (pick == 2) { ev = 96; wn = 128; }
            prefs.setStorageEvictToMB(ev);
            prefs.setStorageWarnMB(wn);
            Fx.toast(this, "Storage budget: evict to " + ev + " MB, warn at " + wn + " MB");
            try {
                new Thread(() -> {
                    try { com.bolt.browser.util.CacheGuard.enforceBudget(getApplicationContext()); }
                    catch (Throwable ignored) {}
                }, "bolt-storage-budget").start();
            } catch (Throwable ignored) {}
            refresh();
        });
    }

```
```java
    /** v1.4.37-beta106 (P1.1) — the storage breakdown names every class and
     *  totalMB matches the data-dir walk (Android Settings Data excludes the
     *  top-level cache/code_cache dirs) within +/-5%. */
    @Test
    public void storageBreakdown_reportsEveryClassAndTrueTotal() throws Exception {
        writeText(new File(new File(webviewRoot, "Default"), "Cookies"), "cookie");
        writeText(new File(new File(new File(webviewRoot, "Default"), "Cache"), "c.bin"), "cache");
        writeText(new File(new File(webviewRoot, "Profile 80"), "Cookies"), "p-cookie");
        writeText(new File(new File(new File(webviewRoot, "Profile 80"), "Cache"), "p.bin"), "p-cache");
        writeText(new File(new File(ctx.getFilesDir(), "switch_snaps"), "1.jpg"), "snap");
        writeText(new File(new File(ctx.getFilesDir(), "filters"), "builtin_hzpro.txt"), "filters");
        writeText(new File(ctx.getFilesDir(), "passwords.dat"), "vault");
        writeText(new File(ctx.getFilesDir(), "bookmarks.json"), "[]");
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://a\",\"hist\":\"" + repeat('A', 600) + "\"}]");
        writeText(new File(new File(dataRoot, "databases"), "app.db"), "db");
        writeText(new File(new File(dataRoot, "shared_prefs"), "x.xml"), "pref");
        writeText(new File(new File(ctx.getFilesDir(), "dlparts"), "a.part"), "part");
        writeText(new File(new File(dataRoot, "cache"), "tmp.bin"), "top-cache");

        com.bolt.browser.util.StorageTruth.Breakdown b =
                com.bolt.browser.util.StorageTruth.measure(ctx);
        String line = b.line("test");
        for (String k : new String[]{"webViewDefaultMB=", "webViewProfilesMB=",
                "httpCacheMB=", "snapsMB=", "histBlobsMB=", "filtersDerivedMB=",
                "dbsMB=", "prefsMB=", "vaultMB=", "downloadsMB=", "otherMB=",
                "totalMB=", "cacheClassMB="}) {
            assertTrue("breakdown names " + k, line.contains(k));
        }
        assertTrue("default profile measured", b.getWebViewDefault() > 0);
        assertTrue("named profile measured", b.getWebViewProfiles() > 0);
        assertTrue("http cache measured", b.getHttpCache() > 0);
        assertTrue("snapshots measured", b.getSnaps() > 0);
        assertTrue("filter derived measured", b.getFiltersDerived() > 0);
        assertTrue("vault measured", b.getVault() > 0);
        assertTrue("downloads parts measured", b.getDownloads() > 0);
        assertTrue("dbs measured", b.getDbs() > 0);
        assertTrue("prefs measured", b.getPrefs() > 0);
        assertTrue("hist blobs measured", b.getHistBlobs() > 0);
        long walk = 0;
        for (File top : dataRoot.listFiles()) {
            String n = top.getName();
            if ("cache".equals(n) || "code_cache".equals(n)) continue;
            walk += dirBytes(top);
        }
        double delta = Math.abs(b.getTotalBytes() - walk) / (double) Math.max(1L, walk);
        assertTrue("totalMB within +/-5% of the walk: " + b.getTotalBytes() + " vs " + walk,
                delta <= 0.05);
    }

    /** v1.4.37-beta106 (P1.4/P1.5) — deep reclaim drops cache-class, over-cap
     *  derived data and orphan/legacy profiles, while vault/bookmarks/history/
     *  live profile cookies/tabs/workspaces survive. Idempotent. */
    @Test
    public void storageDeepReclaim_freesGarbageAndPreservesUserData() throws Exception {
        String keep = Tab.CONTAINER_PROFILE_PREFIX + "70-keep";
        String gone = Tab.CONTAINER_PROFILE_PREFIX + "71-gone";
        String legacy = Tab.LEGACY_CONTAINER_PROFILE_PREFIX + "72";
        File prefStore = new File(webviewRoot, "pref_store");
        writeText(prefStore, "{\"profile.counter\": 90, \"profile.list\":["
                + "{\"name\":\"" + keep + "\",\"path\":\"Profile 70\"},"
                + "{\"name\":\"" + gone + "\",\"path\":\"Profile 71\"},"
                + "{\"name\":\"" + legacy + "\",\"path\":\"Profile 72\"}]}");
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p70", keep).putString("p71", gone).putString("p72", legacy).commit();
        File keepDir = new File(webviewRoot, "Profile 70");
        writeText(new File(keepDir, "Cookies"), "LIVE-COOKIE");
        writeText(new File(new File(keepDir, "Local Storage"), "ls"), "LOGIN-STATE");
        File goneDir = new File(webviewRoot, "Profile 71");
        writeText(new File(goneDir, "Cookies"), "dead");
        writeText(new File(new File(new File(webviewRoot, "Profile 71"), "Cache"), "c.bin"), "dead-cache");
        File legacyDir = new File(webviewRoot, "Profile 72");
        writeText(new File(legacyDir, "Cookies"), "old");
        File orphanDir = new File(webviewRoot, "Profile 73");
        writeText(new File(orphanDir, "Cookies"), "orphan");
        writeText(new File(new File(new File(webviewRoot, "Default"), "Cache"), "http.bin"),
                repeat('C', 200000));
        writeText(new File(new File(webviewRoot, "Default"), "Cookies"), "MAIN-COOKIE");
        File vault = new File(ctx.getFilesDir(), "passwords.dat");
        File bm = new File(ctx.getFilesDir(), "bookmarks.json");
        File hist = new File(ctx.getFilesDir(), "history.json");
        writeText(vault, "VAULT-SECRET");
        writeText(bm, "[{\"url\":\"https://bm\",\"title\":\"BM\"}]");
        writeText(hist, "[{\"url\":\"https://hist\",\"title\":\"H\"}]");
        File tabs = new File(ctx.getFilesDir(), "tabs.json");
        writeText(tabs, "[{\"url\":\"https://keep\",\"cpn\":\"" + keep + "\",\"hist\":\""
                + repeat('H', 70000) + "\"},{\"url\":\"https://plain\",\"hist\":\"SHORT\"}]");
        File ws = new File(ctx.getFilesDir(), "workspaces.json");
        writeText(ws, "[{\"name\":\"Personal\",\"tabs\":[{\"url\":\"https://ws\",\"cpn\":\""
                + keep + "\"}]}]");
        File snaps = new File(new File(ctx.getFilesDir(), "switch_snaps"), "s");
        snaps.mkdirs();
        long base = 1700000000000L;
        for (int i = 0; i < 25; i++) {
            File f = new File(snaps, i + ".jpg");
            writeText(f, repeat('S', 4096));
            f.setLastModified(base + i * 1000L);
        }
        File filters = new File(ctx.getFilesDir(), "filters");
        File hz = new File(filters, "builtin_hzpro.txt");
        writeText(hz, repeat('F', 20 * 1024 * 1024));
        hz.setLastModified(base - 5000L);
        File el = new File(filters, "builtin_easylist.txt");
        writeText(el, repeat('E', 1024 * 1024));
        el.setLastModified(base);
        writeText(new File(new File(dataRoot, "cache"), "trash.bin"), repeat('T', 100000));

        long before = com.bolt.browser.util.StorageTruth.measure(ctx).getTotalBytes();
        long[] r = com.bolt.browser.util.StorageTruth.deepReclaim(ctx, true);
        assertTrue("deep reclaim freed real bytes: " + r[0], r[0] > 200000L);
        assertTrue("deep reclaim items counted: " + r[1], r[1] >= 6L);
        assertTrue("live container profile kept", keepDir.isDirectory());
        assertEquals("live profile cookie untouched", "LIVE-COOKIE", readText(new File(keepDir, "Cookies")));
        assertTrue("live profile login state untouched", new File(keepDir, "Local Storage").isDirectory());
        assertTrue("closed container profile reclaimed", !goneDir.exists());
        assertTrue("legacy container profile reclaimed", !legacyDir.exists());
        assertTrue("orphan profile dir reclaimed", !orphanDir.exists());
        assertTrue("main profile cookies untouched", new File(new File(webviewRoot, "Default"), "Cookies").isFile());
        assertEquals("vault untouched", "VAULT-SECRET", readText(vault));
        assertEquals("bookmarks untouched", "[{\"url\":\"https://bm\",\"title\":\"BM\"}]", readText(bm));
        assertEquals("history untouched", "[{\"url\":\"https://hist\",\"title\":\"H\"}]", readText(hist));
        String tabsTxt = readText(tabs);
        assertTrue("tabs kept: " + tabsTxt, tabsTxt.contains("keep") && tabsTxt.contains("plain"));
        assertTrue("oversized hist blob trimmed", !tabsTxt.contains("HHHHHHHHHH"));
        assertTrue("small hist blob kept", tabsTxt.contains("SHORT"));
        assertTrue("workspace kept container tab", readText(ws).contains("ws") && readText(ws).contains(keep));
        int snapCount = snaps.listFiles() == null ? 0 : snaps.listFiles().length;
        assertTrue("snapshots capped at 20 files: " + snapCount, snapCount <= 20);
        assertTrue("newest snapshot survives", new File(snaps, "24.jpg").exists());
        long filterBytes = dirBytes(filters);
        assertTrue("filter derived capped at 16 MB: " + filterBytes,
                filterBytes <= com.bolt.browser.util.StorageTruth.FILTER_DERIVED_CAP);
        assertTrue("http cache cleared", !new File(new File(new File(webviewRoot, "Default"), "Cache"), "http.bin").exists());
        assertTrue("app cache dir cleared", dirBytes(new File(dataRoot, "cache")) == 0L);
        long after = com.bolt.browser.util.StorageTruth.measure(ctx).getTotalBytes();
        assertTrue("measured total dropped: " + before + " -> " + after, after < before);
        assertTrue("deep reclaim marker written", com.bolt.browser.util.StorageTruth.deepReclaimDone(ctx));
        long[] second = com.bolt.browser.util.StorageTruth.deepReclaim(ctx, false);
        assertEquals("deep reclaim runs once", 0L, second[0]);
    }

    /** v1.4.37-beta106 (P1.2) — enforceBudget uses the true cache-class
     *  measurement and evicts oldest-first down to the 64 MB default. */
    @Test
    public void storageBudget_evictsCacheClassTo64MB() throws Exception {
        for (int i = 0; i < 3; i++) {
            File cache = new File(new File(webviewRoot, "Profile " + (301 + i)), "Cache");
            cache.mkdirs();
            java.io.RandomAccessFile raf = new java.io.RandomAccessFile(
                    new File(cache, "video.bin"), "rw");
            try { raf.setLength(30L * 1024 * 1024); } finally { raf.close(); }
            new File(cache, "video.bin").setLastModified(1700000000000L + i * 1000L);
        }
        assertTrue("fixture starts over the 64 MB cache-class evict-to",
                com.bolt.browser.util.StorageTruth.measure(ctx).getCacheClassBytes()
                        > 64L * 1024 * 1024);
        com.bolt.browser.util.CacheGuard.enforceBudget(ctx);
        long cc = com.bolt.browser.util.StorageTruth.measure(ctx).getCacheClassBytes();
        assertTrue("cache-class evicted to <= 64 MB: " + cc, cc <= 64L * 1024 * 1024);
    }

```
```java
    /** v1.4.37-beta106 (P2) — the divider ratio persists, restores on the
     *  next split, and the presets 30/50/70 set the weight pair. */
    @Test
    public void splitRatio_presetsPersistAndRestore() {
        BrowserActivity a = fresh();
        addWebTab(a, "https://example.com/");
        a.enterSplitView();
        assertTrue(a.splitOn());
        assertNotNull("handle exists", a.splitDivider);
        assertTrue("touch band >= 28 dp", a.splitDivider.getLayoutParams().height
                >= a.splitDivider.getContext().getResources().getDisplayMetrics().density * 28f);
        a.applySplitRatio(0.30f, "preset", true);
        assertEquals("30/70 preset stored in prefs", 0.30f, a.prefs.splitRatio(), 0.01f);
        assertEquals("top weight follows the preset", 0.30f, a.splitTopLp.weight, 0.01f);
        assertEquals("bottom weight follows the preset", 0.70f, a.splitBotLp.weight, 0.01f);
        Tab top = a.splitTopTab, bot = a.splitBotTab;
        assertEquals("top web stays in its pane", top.web, a.splitTopPane.getChildAt(0));
        assertEquals("bottom home stays in its pane", a.homeView, a.splitBotPane.getChildAt(0));
        a.exitSplitView(false);
        assertTrue("top tab kept across exit", a.tm.tabs.contains(top));
        assertTrue("bottom tab kept across exit", a.tm.tabs.contains(bot));
        a.enterSplitView();
        assertEquals("ratio restored on the next split", 0.30f, a.splitWeight, 0.01f);
        a.applySplitRatio(0.70f, "preset", true);
        assertEquals("70/30 preset stored", 0.70f, a.prefs.splitRatio(), 0.01f);
        a.applySplitRatio(0.50f, "preset", true);
        assertEquals("50/50 preset stored", 0.50f, a.prefs.splitRatio(), 0.01f);
    }

```

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b106/)

- PRE-PUBLISH: this is the beta106 pre-tag build. The PENDING-TAG trail
  values below fill in the records commit after the GitHub workflow run.
- THE PRISTINE RED: scripts/instant_load_probe_beta106.py on the pristine
  beta105 head (6e384568) -> exit 1, RED 18, naming the beta106 laws.
- THE GREEN SIDE: the local ladder passes with the same 14 env-only
  failures (toolchain/jar/playwright paths); new rungs test_v1527 and
  test_v1528 are GREEN. The Robolectric suite 162/0/0/3 (beta105's 154 +
  beta106's 8 probes: 6 ContainerSeedTest incl. breakdown/deep-reclaim/
  64MB budget, 2 SplitViewTest divider drag/preset probes).
- THE BUILD: APK PENDING-BYTES B (HEADROOM PENDING-HEADROOM B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head PENDING-HEAD; CI run PENDING-RUN; SOURCE release PENDING-SOURCE-ID
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta106) then RELEASES PENDING-RELEASES-ID (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta106),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta106.apk sha256
  PENDING-SHA (md5 PENDING-MD5); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1527 (the 199th rung, dated re-point): A version/changelog; B P1
  reopen removed; C P2 close-time reclaim + stale sweep; D P3 cache budget;
  E probes + fences (CI label 162/0/0/3); F standing beta104/105 laws.
- test_v1528 (the 200th rung): A version/expanded entry; B true breakdown +
  honest measured bytes; C budget on true measure + Storage budget row;
  D via=close reclaim + wipe; E deep reclaim once + caps 32/20/8/64K/4/16;
  F divider drag/presets/min120/persist/restore/diag/rotation; G probes,
  ladder wiring, CI copies byte-identical, standing gates.
- instant_load_probe_beta106: RED on the pristine beta104 tree, GREEN here.
- repin_gates_1527 (252/beta105 -> 253/beta106, CI label 162/0/0/3 on
  both byte-identical CI copies).
- HANDBACK.md REBUILT as the beta106 edition by this builder (not appended).

## (6) THE AUDIT REASONING

- (6.1) WHY PERSISTENT IDENTITY: an isolated container's value is the
  account it keeps. A beta101 profile is named per open (bolt-cv2-*); a
  reopen must reattach the SAME name instead of allocating a new empty one.
- (6.2) WHY "FRESH" GETS A NEW SLOT: a closed container's identity is
  permanent. A Fresh request on a reused slot routed to clearContainerProfile
  would wipe the saved account (the beta104 review's HIGH data-loss flaw).
  Fresh now skips any slot with a persisted identity; when all 20 slots are
  used or have saved logins it refuses with an honest toast rather than wipe.
- (6.3) HONEST DOORS: a reopened Copy container reattaches its own session;
  the toast and diag now say so ("reattached its own saved session",
  "copy jar=reattached") and only a genuine first copy claims a seed.
- (6.4) A3 legacy reclaim protects keptPaths; unreadable registries skip.
- (6.5) HONEST LIMITS: A2 stops NEW cross-workspace collisions; pre-beta104
  saves with two workspaces sharing one slot id can still collide (single
  p<n> mapping). `nextFreeContainerId` reserves saved workspace pids.
- (6.6) WHAT ELSE WAS CHECKED: navfail's refusalsIn ledger scoping remains
  optional hygiene (not changed this round); dead clone machinery stays as
  pinned history.

- (6.7) beta106: a closed container's storage is deleted immediately, so
  a closed identity is gone forever. Undo restores a plain tab (the tab's
  identity is cleared before it enters `lastClosed`). Workspaces keep
  their own saved container tabs (their `cpn`/`pid` references protect
  the mapping from the stale sweep).
- (6.8) The WebView platform has no public per-profile HTTP-cache size
  setter; the 50 MB profile cap / 200 MB total budget is enforced by
  measuring and emptying the allowlisted cache subtrees (CacheGuard).
- (6.9) Why the old budget was blind: it walked only allowlisted cache
  subtrees (167 MB) while Android Data included WebView profiles, dbs,
  files and derived data (181-185 MB). StorageTruth.measure walks every
  dataDir child (excluding top-level cache/code_cache, as Android Data
  does) and partitions it so totalMB tracks Settings within +/-5%.
- (6.10) Why beta105 close logged delete=0 via=none: the old TabManager.close
  path (6e384568 lines 788-844) never attempted deletion and the old prune
  kept mapped profiles; beta106 adds the off-UI reclaim hook (`via=close`)
  and the stale-mapping sweep. beta105's literal `storage budget
  total=167mb over=0` line was not in that commit's tree (the owner log
  came from another/in-flight build); current code no longer emits it.
- (6.11) Deep reclaim runs once per install (marker .storage_deep_253) on
  a daemon thread from BoltApp.onCreate; tests pin vault/bookmarks/history/
  tabs/workspaces/live cookies preservation. The 181-185 MB floor is mostly
  WebView profiles + local storage + derived filters/history; deep reclaim
  targets the cache-class/over-cap/orphan portion there without touching
  user data; the remaining floor is bounded by the new caps.
- (6.12) Split divider: 28 dp touch band with 3-bar drawn grip, 6 dp drag
  threshold, long-press timer -> 30/50/70 choice sheet, 120 dp min per
  pane (clamped 0.20-0.80), ratio saved on drag release/preset and restored
  on enter, re-clamped after rotation; panes keep their live tab views.

## (7) THE ROADMAP

- THE OWNER'S DEVICE ACCEPTANCE (Realme RMX2020, Android 10; run BEFORE
  publish is declared done): (1) serial 4-reading storage test — before
  test; cache cleared baseline; after 7 containers + browsing; after
  close-all + Bolt shutdown. Data must return within +/-2 MB of baseline
  and Cache <=5 MB after shutdown. (2) In logcat check each close shows
  `container close n=N profile=... delete=1 freedBytes=>0 via=close ms=...`;
  startup/SHUTDOWN/close show `storage breakdown ... totalMB=...` and
  `storage deepReclaim freedMB=... items=...`. (3) Open split, drag the
  divider to 30/70 (and long-press preset 30/50/70), exit split, reopen
  split: ratio restored (`split ratio top=... bot=... src=restore`); rotate;
  switch workspace and back: containers+groups kept. (4) Confirm vault/
  logins/tabs/bookmarks/downloads intact after upgrade deep reclaim.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta103 + beta104 + beta105 +
  beta106 records under the 60,000 B law (58,898 B at this build).
