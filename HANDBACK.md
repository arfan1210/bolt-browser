# HANDBACK — v1.4.37-beta104 (Round 4 HOTFIX 13: A1–A4 + ANDROID 12–14 COMPAT + THE FRESH-SLOT GUARD)

versionCode 251 / "1.4.37-beta104" on wip/v1437 (main UNMOVED). Base =
beta103 vc250 (ca41b8f1, the records head). The A1–A4 + compat work is
freebuff's (its superseding PR #4 branch — rebased on wip/v1437, without
the tag-bootstrap workflow); this edition was audited, completed,
built, tested and integrated by zai for the next brain (Qwen). The file
is COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE
files (no hand-typed code, no placeholder); §4 is the evidence; §6 is
the audit reasoning (including where the brief's picture of freebuff's
work differed from the repo).

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: close+reopen keeps the container's own account; `cpn` persists in tabs.json + workspaces.json | DONE (freebuff) | test_v1525 B1-B6; ContainerSeedTest |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE (freebuff) | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE (freebuff); the prune probes made deterministic (zai) | test_v1525 C1/C2; ContainerSeedTest (joined sweep) |
| A4 workspace back-history restored (`hist`) on switch | DONE (freebuff) | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE (freebuff); the watchdog fallback corrected (zai) | test_v1525 E (C1-C13b) |
| **SAFETY FIX 1 (HIGH, data loss) — the Fresh-slot guard**: a "Fresh" open on a slot that holds a saved identity never clears it; it reroutes to the first slot with no open/saved tab AND no persisted identity, logging `container fresh reroute n=<old> -> m=<new> identity=kept`; a full table refuses with an honest toast. The reroute runs before the tab (and every lambda capturing the slot) exists; the target is re-verified; the slot-scan fallback REFUSES instead of guessing | DONE | probe G1-G4/G8; test_v1525 B2b/B2e-B2i; S_b104_open; ContainerSeedTest.freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull |
| **SAFETY FIX 2 (honest-toast law)**: a Copy on a saved identity merely reattaches — the toast now branches `reopened: its own session is intact` vs `isolated, seeded from main's logins`; the open diag carries `copy=1|0 reattach=1|0` | DONE | probe G5/G6; test_v1525 B2c/B2c2; S_b104_toast |
| THE COHERENT PICKER (audit finding): freebuff's two-way "Reopen / New" sheet on a saved slot made "Copy of main" unreachable the moment the first container was closed (identities are permanent; the picker targets the lowest free slot). A saved slot now offers Reopen / Copy of main (a new container) / Fresh (a new container) | DONE | probe G7; test_v1525 B5b/B5c; S_b104_picker |
| THE WATCHDOG FALLBACK (audit finding): the no-exact-alarm-grant fallback was plain `set()` — Doze-deferred for hours, breaking the watchdog's own allow-while-idle law, and it is the LIVE path on Android 14 fresh installs. Now `setAndAllowWhileIdle` (no grant needed) at both fallback sites | DONE | probe G9; test_v1525 C8; S_b104_alarm |
| THE FLAKY PRUNE PROBE (audit finding): freebuff's tree ran 150/1/0/3 in a full-suite run — the app-start sweep thread raced `legacyContainerProfiles_areReclaimedOnSweep`'s fixture. The probes now join the sweep before writing a fixture (the root cause, not a weakened assertion) | DONE | 2x full-suite 151/0/0/3; probe G10; test_v1525 F1a |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| FINAL GATE test_v1525 | GREEN, wired after test_v1524 | sections A-F |

## (2) THE AUDIT FINDINGS

| Item | Finding | Fix |
| --- | --- | --- |
| A1 | close+reopen lost the container account (new slot/profile re-seeded) | persistent `cpn` identity reattaches the slot's own jar |
| A1 Fresh | Fresh on a reused slot wiped the saved container account (CONFIRMED on the PR #3 head: probe B2b RED) | Fresh skips persisted slots, routes to a new slot/profile; clear guard `!existingProfile`; the reroute diag + a re-verified target + the refusing fallback (zai) |
| A2 | workspace switch could swap two containers' jars | `cpn` in tab/workspace JSON + restoreTabIdentity; reserve pids across saved workspaces |
| A3 | legacy `bolt-container-*` dirs stayed on disk (~43 MB) | prune registered legacy dirs (kept paths protected) + app-start sweep |
| A4 | workspace switch dropped back-history | snapshot captures `hist`, switch restores `histBlob` |
| C1-C13 | Android 12-14 crashes/limits (receivers, FGS type, exact alarm, PendingIntent, POST_NOTIFICATIONS, MediaStore, channels) | compat sweep + gate section E |
| Toast/diag | reused slot claimed "seeded from main's logins" | branch on existingProfile: reopened vs seeded (the brief's wording) + `copy=`/`reattach=` fields |
| Picker | a saved slot offered only Reopen / New (Fresh) — "Copy of main" unreachable after the first container closed | three honest choices; an explicit "new container" choice reroutes BOTH kinds (zai) |
| Slot fallback | `nextContainerId(skipPersisted)` fell back to the lowest merely-unused slot — a slot that may hold a saved identity — and the reroute assumed its target clean | the fallback REFUSES (21); the reroute re-verifies the target (zai) |
| Watchdog | the exact-alarm fallback used `set()` (Doze-deferred) where the design is allow-while-idle | `setAndAllowWhileIdle` at both fallback sites (zai) |
| Robolectric | 150/1/0/3 as delivered: the startup sweep raced a prune probe's fixture | the probes join the sweep first; +1 fresh-slot scan probe → 151/0/0/3 (zai) |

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
     *  before the next container open; still off the UI thread). */
    public static void sweepContainerProfiles(Context c) {
        scheduleContainerPrune(c);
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
     *  before the next container open; still off the UI thread). */
    public static void sweepContainerProfiles(Context c) {
        scheduleContainerPrune(c);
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
            // v1.4.37-beta104 (integration) — NEVER A GUESS: the fallback
            // below returns the lowest merely-unused slot, which may hold a
            // dormant container's saved identity. A Fresh reroute that
            // landed there would overwrite p<n>, orphan the identity and
            // let the next sweep DELETE its jar (the owner's no-data-loss
            // law). An unscannable table refuses (21) instead.
            try {
                return com.bolt.browser.core.Tab.freshContainerSlot(this, used);
            } catch (Throwable ignored) {
                return 21;
            }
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
            final boolean reopen = Tab.hasContainerProfile(this, next);
            // v1.4.37-beta38 (P3) — THE HONEST DOOR (the brain's
            // feature-detect ask, verified against the field log's
            // verdict=no-profile-cookie-manager): when this WebView build
            // lacks MULTI_PROFILE, a "container" tab CANNOT isolate —
            // buildWeb degrades it to the DEFAULT cookie jar silently and
            // the old toast's "isolated from now on" was a lie on such a
            // build. The sheet itself now names the limitation BEFORE the
            // user chooses (the choice stays theirs), the open line logs
            // the feature bit, and the honest escape hatch (incognito tabs
            // — their own data dir — or updating the system WebView) rides
            // the toast.
            final boolean mp = Tab.containerProfilesSupported(this);
            String title = "Container " + next
                    + (mp ? "" : " — this WebView can't isolate (same cookies)");
            // v1.4.37-beta104 (integration) — THE COHERENT PICKER. A slot's
            // identity is PERMANENT (A1) and the picker always targets the
            // lowest free slot, so a two-way "Reopen / New" sheet would make
            // "Copy of main" unreachable the moment the first container is
            // closed. Three honest choices on a saved slot: reopen it, or
            // build a NEW container (Copy or Fresh) on a brand-new slot —
            // the saved one is never touched (the Fresh-slot guard reroutes).
            String[] opts = reopen
                    ? new String[]{
                            "Reopen — keep its own saved logins",
                            "Copy of main — a new container, seeded from main's logins",
                            "Fresh — an empty cookie jar (a new container)"
                    }
                    : new String[]{
                            "Copy of main — keep your logins, isolated from main",
                            "Fresh — an empty cookie jar (log into another account)"
                    };
            com.bolt.browser.util.Ui.choiceSheet(this, title, opts,
                    -1, pick -> {
                        if (pick < 0) return;
                        if (reopen) {
                            // 0 = reopen (reattach); 1 = Copy into a NEW slot; 2 = Fresh into a NEW slot
                            if (pick == 0) openContainerTab(next, true, false);
                            else openContainerTab(next, pick == 1, true);
                        } else {
                            openContainerTab(next, pick == 0, false);
                        }
                    });
        } catch (Throwable t) {
            try { Fx.toast(this, "Couldn't open a container tab"); } catch (Throwable ignored) {}
        }
    }

```
```java
    protected void openContainerTab(int n, boolean copyMain) {
        openContainerTab(n, copyMain, false);
    }

    /** [newSlot]: the picker's explicit "a new container" choice on a slot
     *  that already holds a saved identity — routes BOTH Copy and Fresh to
     *  a brand-new slot. The 2-arg form keeps its standing law: a Fresh
     *  never lands on a saved slot (rerouted), a Copy reattaches it. */
    protected void openContainerTab(int n, boolean copyMain, boolean newSlot) {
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
            // v1.4.37-beta104 (A1 fix) — THE FRESH-SLOT GUARD (the owner's
            // no-data-loss law): a FRESH open must never wipe a persisted
            // identity — a closed container keeps its slot's saved logins.
            // An explicit "new container" choice (Copy OR Fresh) on a saved
            // slot takes the same road. The reroute runs BEFORE the tab (and
            // every lambda that captures the slot) exists; the target is
            // re-verified — a saved identity is never assumed away.
            final int requested = n;
            final boolean reroute = existingProfile && (!copyMain || newSlot);
            if (reroute) {
                int fresh = nextFreshContainerId();
                if (fresh > 20 || fresh < 1
                        || com.bolt.browser.core.Tab.hasContainerProfile(this, fresh)) {
                    // a slot's identity is permanent: closing a tab frees
                    // nothing — the honest way back is reopening one
                    Fx.toast(this, "All 20 containers hold saved logins — reopen one instead");
                    return;
                }
                try {
                    com.bolt.browser.util.Diag.log(this, "container fresh reroute n="
                            + requested + " -> m=" + fresh
                            + " identity=kept copy=" + (copyMain ? 1 : 0));
                } catch (Throwable ignored) {}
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
            // v1.4.37-beta104 (integration, the honest-toast law): a Copy on
            // a saved identity merely REATTACHES that container's own
            // session — it is never seeded from main again, so it must not
            // say so; only a real first copy does.
            if (copyMain && mp && existingProfile) {
                Fx.toast(this, "Container " + n
                        + " — reopened: its own session is intact");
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
                        + " copy=" + (copyMain ? 1 : 0)
                        + " reattach=" + (existingProfile ? 1 : 0)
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
                // v1.4.37-beta104 (integration): the fallback keeps the
                // ALLOW-WHILE-IDLE law this watchdog exists for (its own doc:
                // it must survive the process while the device idles). Plain
                // set() is deferred for hours in Doze; setAndAllowWhileIdle
                // needs NO exact-alarm grant and still wakes (inexact). This
                // is the LIVE path on Android 14 fresh installs, where the
                // grant is withheld by default at targetSdk 34.
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,
                        System.currentTimeMillis() + WATCHDOG_MS, watchdogPi(c));
            }
        } catch (Throwable t) {
            try {
                AlarmManager am = c.getSystemService(AlarmManager.class);
                if (am != null) am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,
                        System.currentTimeMillis() + WATCHDOG_MS, watchdogPi(c));
            } catch (Throwable ignored) { }
        }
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

    /** v1.4.37-beta104 (integration) — THE FRESH-SLOT SCAN's own laws (the
     *  reroute target): the lowest slot that is neither reserved (a live or
     *  saved-workspace tab) nor holding a persisted identity; a full table
     *  REFUSES (21) — it never guesses a slot that holds saved logins. The
     *  in-memory cache is the only cross-test state; within 1..20 only slot
     *  7 is ever cached by a sibling probe, so this probe reserves 7
     *  explicitly and stays order-independent. */
    @Test
    public void freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull() {
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        // saved identities on 2..5; a live/saved tab on 1
        for (int i = 2; i <= 5; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        boolean[] reserved = new boolean[21];
        reserved[1] = true;
        assertEquals("the lowest free, identity-less slot", 6,
                Tab.freshContainerSlot(ctx, reserved));
        // a reserved 6 and 7 → 8; the saved 2..5 stay skipped
        reserved[6] = true;
        reserved[7] = true;
        assertEquals("reserved and saved slots are both skipped", 8,
                Tab.freshContainerSlot(ctx, reserved));
        // EVERY slot holds a saved identity → refuse, never a guess
        for (int i = 1; i <= 20; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        assertEquals("a full table refuses (21)", 21,
                Tab.freshContainerSlot(ctx, new boolean[21]));
        assertEquals("a full table refuses with no reservations too", 21,
                Tab.freshContainerSlot(ctx, null));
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
    /** joins every live "bolt-profile-prune" thread (bounded: 5 s). The
     *  threads are short — an empty or small data dir prunes in
     *  milliseconds — so the wait is normally a single join. */
    private static void joinProfileSweep() throws InterruptedException {
        long deadline = System.currentTimeMillis() + 5000L;
        while (System.currentTimeMillis() < deadline) {
            Thread live = null;
            for (Thread t : Thread.getAllStackTraces().keySet()) {
                if ("bolt-profile-prune".equals(t.getName()) && t.isAlive()) {
                    live = t;
                    break;
                }
            }
            if (live == null) return;
            live.join(250L);
        }
    }

```
```java
    /** v1.4.37-beta104 (integration) — THE FRESH-SLOT SCAN's own laws (the
     *  reroute target): the lowest slot that is neither reserved (a live or
     *  saved-workspace tab) nor holding a persisted identity; a full table
     *  REFUSES (21) — it never guesses a slot that holds saved logins. The
     *  in-memory cache is the only cross-test state; within 1..20 only slot
     *  7 is ever cached by a sibling probe, so this probe reserves 7
     *  explicitly and stays order-independent. */
    @Test
    public void freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull() {
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        // saved identities on 2..5; a live/saved tab on 1
        for (int i = 2; i <= 5; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        boolean[] reserved = new boolean[21];
        reserved[1] = true;
        assertEquals("the lowest free, identity-less slot", 6,
                Tab.freshContainerSlot(ctx, reserved));
        // a reserved 6 and 7 → 8; the saved 2..5 stay skipped
        reserved[6] = true;
        reserved[7] = true;
        assertEquals("reserved and saved slots are both skipped", 8,
                Tab.freshContainerSlot(ctx, reserved));
        // EVERY slot holds a saved identity → refuse, never a guess
        for (int i = 1; i <= 20; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        assertEquals("a full table refuses (21)", 21,
                Tab.freshContainerSlot(ctx, new boolean[21]));
        assertEquals("a full table refuses with no reservations too", 21,
                Tab.freshContainerSlot(ctx, null));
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

    /** v1.4.37-beta104 (integration) — THE FRESH-SLOT SCAN's own laws (the
     *  reroute target): the lowest slot that is neither reserved (a live or
     *  saved-workspace tab) nor holding a persisted identity; a full table
     *  REFUSES (21) — it never guesses a slot that holds saved logins. The
     *  in-memory cache is the only cross-test state; within 1..20 only slot
     *  7 is ever cached by a sibling probe, so this probe reserves 7
     *  explicitly and stays order-independent. */
    @Test
    public void freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull() {
        android.content.SharedPreferences sp = ctx.getSharedPreferences(
                "bolt_container_profiles", Context.MODE_PRIVATE);
        // saved identities on 2..5; a live/saved tab on 1
        for (int i = 2; i <= 5; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        boolean[] reserved = new boolean[21];
        reserved[1] = true;
        assertEquals("the lowest free, identity-less slot", 6,
                Tab.freshContainerSlot(ctx, reserved));
        // a reserved 6 and 7 → 8; the saved 2..5 stay skipped
        reserved[6] = true;
        reserved[7] = true;
        assertEquals("reserved and saved slots are both skipped", 8,
                Tab.freshContainerSlot(ctx, reserved));
        // EVERY slot holds a saved identity → refuse, never a guess
        for (int i = 1; i <= 20; i++) {
            sp.edit().putString("p" + i, Tab.CONTAINER_PROFILE_PREFIX + i + "-saved-1").commit();
        }
        assertEquals("a full table refuses (21)", 21,
                Tab.freshContainerSlot(ctx, new boolean[21]));
        assertEquals("a full table refuses with no reservations too", 21,
                Tab.freshContainerSlot(ctx, null));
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

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b104/)

- THE TRAIL: verified after the GitHub workflow run (the records commit;
  the machine-readable copy is scripts/v1437b104/publish_meta.json, the
  job log is release_run.txt). The pre-tag build of this file carried
  PENDING-TAG values here — the standing convention.
- THE PRISTINE RED (scripts/instant_load_probe_beta104.py, section G = the
  integration round's laws): RED 11 on the pristine freebuff PR #3 head
  269b53c9 (the commit the brief audited — B2b names the data-loss flaw
  itself: a Fresh open wipes a saved identity; G3/G4: no range guard, no
  reroute; red_probe_beta104_pristine_269b53c9.txt) AND RED 8 on the
  pristine freebuff PR #4 head 0a700ccb (freebuff's own reroute + toast:
  exactly the eight laws this round adds — no reroute diag, the brief's
  toast wording absent, the two-way picker, the guessing fallback, the
  Doze-deferred watchdog fallback, the un-joined sweep;
  red_probe_beta104_pristine_0a700ccb.txt).
- THE GREEN SIDE: the full ladder on this tree (GATE SLICE [1..203]
  ALL GREEN), the Robolectric suite 151/0/0/3 run TWICE (beta103's 146
  + 4 beta104 probes + 1 fresh-slot scan probe; the delivered tree was
  150/1/0/3 in a full-suite run before the sweep-join).
- THE BUILD: APK 2,876,171 B (HEADROOM 123,829 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head 54210e11; CI run 52711854229; SOURCE release 503643063
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta104) then RELEASES 503643109 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta104),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta104.apk sha256
  861f76ce3fc90715c4984d0f204f2748d7a9ec9b8e38404215f4d30616c4a7e1 (md5 e1e2af95c5f17867a4555970966a1f4e); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1525 (the 197th rung): A version/changelog; B A1/A2 persistent
  identity + the Fresh-slot guard (the reroute diag, the re-verified
  target, the refusing fallback, the coherent picker, the honest toast +
  the copy=/reattach= fields); C A3 legacy reclaim; D A4 workspace hist;
  E C1-C13 compat sweep (the watchdog's allow-while-idle fallback); F
  probes + fence + invariants. Two of freebuff's pins were dated-re-pointed
  (the toast wording, the generalizing guard expression) — each gained
  assertions, none was weakened.
- instant_load_probe_beta104: section G added (the two safety fixes + the
  audit findings); RED 11 on the PR #3 head, RED 8 on the PR #4 head,
  GREEN here.
- The Robolectric baseline label on both byte-identical CI copies:
  150/0/0/3 → 151/0/0/3 (the fresh-slot scan probe).
- THE FULL LADDER: freebuff ran single gates only — its tree failed SIX of
  203 rungs (verified on a pristine 0a700ccb worktree). Fixed at the root:
  `repin_gates_1525` lacked the versionName equality-pin shape every
  earlier sweep carried (test_v1389 moved its code to 251 and kept
  beta103; the shape restored, re-run, idempotent 0); test_v1514 G5 was
  split on the bare version string the blind sweeps move onto the newest
  record (re-pointed TITLE-ANCHORED — the beta98 F5 law); test_screen S7
  (the no-new-permissions law) caught SCHEDULE_EXACT_ALARM — re-pointed
  with its justification (C8: the watchdog's exact alarm; a timing
  permission only; Android 14 withholds it and the watchdog falls back to
  setAndAllowWhileIdle); the beta101-103 gates' F8 label pins moved with
  the tally. Every re-point dated; none weakened.
- HANDBACK.md REBUILT as the ONE beta104 edition by this builder (not
  appended).

## (6) THE AUDIT REASONING

- (6.1) WHY PERSISTENT IDENTITY: an isolated container's value is the
  account it keeps. A beta101 profile is named per open (bolt-cv2-*); a
  reopen must reattach the SAME name instead of allocating a new empty one.
- (6.2) WHY "FRESH" GETS A NEW SLOT: a closed container's identity is
  permanent. A Fresh request on a reused slot routed to clearContainerProfile
  would wipe the saved account (the beta104 review's HIGH data-loss flaw —
  confirmed on the PR #3 head by the probe's B2b).
  Fresh now skips any slot with a persisted identity; when all 20 slots are
  used or have saved logins it refuses with an honest toast rather than wipe.
- (6.3) HONEST DOORS: a reopened Copy container reattaches its own session;
  the toast and diag now say so (the brief's wording,
  "reopened: its own session is intact"; `copy jar=reattached`;
  `copy=1 reattach=1`) and only a genuine first copy claims a seed.
- (6.4) A3 legacy reclaim protects keptPaths; unreadable registries skip.
- (6.5) HONEST LIMITS: A2 stops NEW cross-workspace collisions; pre-beta104
  saves with two workspaces sharing one slot id can still collide (single
  p<n> mapping). `nextFreeContainerId` reserves saved workspace pids.
- (6.6) WHAT ELSE WAS CHECKED: navfail's refusalsIn ledger scoping remains
  optional hygiene (not changed this round); dead clone machinery stays as
  pinned history.
- (6.7) WHERE THE BRIEF DIFFERED FROM THE REPO (reality wins): the brief
  audited freebuff's PR #3 head 269b53c9 (on the ci/mktag-b103 bootstrap
  commit) and asked for the two safety fixes from scratch. The repo held a
  NEWER freebuff branch — `freebuff/…-wip`, PR #4, "supersedes PR #3" —
  the same beta104 commit rebased directly on wip/v1437's ca41b8f1 plus a
  compile-fix commit, already WITHOUT the tag-bootstrap workflow, and
  already carrying freebuff's own Fresh-reroute + reattach toast. It had
  never been compiled or test-run ("no JDK in this workspace"). This round
  integrated THAT branch (a clean fast-forward: no bootstrap commit, no
  bootstrap file), then compiled it (OK), ran it (150/1/0/3 — the flaky
  prune probe), and closed the remaining gaps against the brief's specs:
  the reroute diag, the toast wording + diag fields, the honest full-table
  toast (closing a tab frees nothing — a slot's identity is permanent), and
  the findings below.
- (6.8) THE PICKER: the brief's "picker stays coherent" — read against
  real slots it is more than coherence. With permanent identities and the
  picker always targeting the lowest free slot, ANY two-way sheet on a
  saved slot (freebuff's "Reopen / New", or the brief's own Copy=reattach /
  Fresh=reroute model) makes "Copy of main" unreachable after the very
  first container is closed. Three honest choices fix it; the explicit
  "new container" choice routes Copy and Fresh alike to a brand-new slot.
- (6.9) THE REFUSING FALLBACK: `nextContainerId(skipPersisted)` caught a
  throw from the scan and fell through to "lowest merely-unused" — a slot
  that may hold a dormant container's saved identity; the reroute then set
  `existingProfile = false` on assumption, `allocContainerProfileName`
  would overwrite p<n>, the identity would orphan and the next sweep would
  DELETE its jar. Unreachable today (the scan cannot throw), but it is the
  exact shape of the owner's no-data-loss law, so the fallback refuses (21)
  and the reroute re-verifies its target.
- (6.10) THE WATCHDOG FALLBACK: `armWatchdog`'s own doc says the alarm must
  survive the process while the device idles (AllowWhileIdle). Plain
  `set()` is deferred for hours in Doze; `setAndAllowWhileIdle` needs no
  exact-alarm grant (only the exact forms do) and keeps the wake. At
  targetSdk 34 on Android 14 the grant is withheld from fresh installs, so
  this fallback is the live path.
- (6.11) THE FLAKY PROBE, FIXED AT THE ROOT: BoltApp.onCreate starts the
  A3 sweep on a daemon thread; under Robolectric that thread runs in EVERY
  test's app and can reclaim a prune probe's fixture before the probe's
  own direct call (which then counts 0). The probes join any live sweep
  before writing a fixture — the assertion is unchanged, the race is gone.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: close+reopen a container keeps its login; a
  Fresh (or "new container") never wipes a closed container (the DevLog
  carries `container fresh reroute n=… -> m=… identity=kept`); "Copy of
  main" stays reachable from the picker after a container is closed;
  workspace switches keep each container's jar and back-history; Android
  12-14 media/watchdog work.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- A "forget this container" action: identities are permanent, so after 20
  saved containers no new one can be created — the next round's design item.
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries the beta10x records under the
  60,000 B law (55,529 B at this build).
