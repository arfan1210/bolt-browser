# HANDBACK — v1.4.37-beta105 (Round 4 HOTFIX 14: THE SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT + THE STORAGE RECLAMATION + CLEANUP ROUND)

versionCode 252 / "1.4.37-beta105" on wip/v1437 (main UNMOVED). Base =
the PUBLISHED beta104 vc251 (54210e11) + freebuff's beta105 split/voice
commit 6e384568 (a true 3-way merge, fe4fdc28). §3.0-3.9 and the split/voice
rows are freebuff's work, reviewed and verified by zai (compiles;
SplitViewTest 4/4; the reviewer's notes in §6.13). §3.10 and the close-law
rows are zai's integration round (the owner's storage-reclamation brief).
This file is COMMITTED, not chatted. §3 carries anchor-sliced code from the
LIVE files (no hand-typed code, no placeholder); §4 is the evidence; §6 is
the audit reasoning.

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: `cpn` persists in tabs.json + workspaces.json (a SAVED tab keeps its jar) — the "close keeps the identity" half is RETIRED by the beta105 close law below | DONE / RETIRED IN PART | test_v1525 B1-B6; ContainerSeedTest |
| A1 fix Fresh on a reused slot: Fresh never wipes a persisted identity; it routes to a brand-new slot/profile; isolate also uses a fresh slot | DONE | test_v1525 B2b; ContainerSeedTest; S_b104_picker/S_b104_open |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE | test_v1525 C1/C2; ContainerSeedTest |
| A4 workspace back-history restored (`hist`) on switch | DONE | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE | test_v1525 E (C1-C13b) |
| Honest container toasts/diag: a Copy on a slot that already holds an identity says "joined an existing container's session" + `copy jar=reattached`; only a real first copy says "seeded from main's logins" | DONE (re-worded beta105: no "reopen" vocabulary) | test_v1525 B2c; probe E14 |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| P1 beta105 split view: web top + fresh home bottom mount; home top refused before the tab; focus via SplitPane; object-tracked pair + remount + exit detach | DONE | test_v1526 B1-B9; SplitViewTest |
| P2 beta105 voice to search: Done/Song commit Tier A words (finishSys + watchdog + no-match retry); voice.html pipe rebuild | DONE | test_v1526 C1-C6 |
| FINAL GATE test_v1525 | GREEN (standing), wired after test_v1524 | sections A-F |
| **THE CLOSE LAW (zai, beta105 P2)**: a container tab's close reclaims its WebView profile dir AT ONCE (measure -> ProfileStore.deleteProfile on the UI thread -> bounded wait -> direct tree delete), frees its slot + mapping, logs `container close n=N profile=<name> delete=1\|0 freedBytes=<bytes> via=api\|tree\|none ms=<n>` | DONE | probe E3-E13; ContainerReclaimTest 12/12 |
| THE ONE EXCEPTION — the workspace switch closes its (already saved) tabs with keepIdentity=true; nothing is undoable across a switch | DONE | probe E5/E8; ContainerIdentityTest |
| THE UNDO LAW: undo restores the tab on a BRAND-NEW empty jar (honest toast), never the deleted name | DONE | probe E9; ContainerReclaimTest |
| THE REFERENCE SWEEP: a profile is kept iff a LIVE tab, a SAVED tab (tabs.json / workspaces.json `cpn`) or a legacy pid-only tab names it; stale mappings leave with their orphans (name-guarded); an unreadable session keeps everything — this reclaims the beta104-era dormant jars on first launch | DONE | probe F1-F5; ContainerReclaimTest + ContainerIdentityTest |
| THE CACHE BUDGET: CacheGuard walks every `Profile <n>` (Default-only was the gap); the 200 MB app-data pass (orphans whole, not-open caches emptied, open caches via the API, an honest line + toast when site data alone exceeds) | DONE | probe G1-G3; CacheBudgetTest 5/5 |
| CLOSE BOLT = the app-wide clear: orphans reclaimed synchronously; the checklist's cookies/storage reach every container jar | DONE | probe G4-G5; DataWipe slice |
| FINAL GATE test_v1526 (sections G = the integration) | GREEN, wired after test_v1525 | sections A-G |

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
| **THE SWITCH TRAP (zai)** | the workspace switch empties the live list through the SAME `tm.close()` the X uses (WorkspacesActivity.kt) — a naive "reclaim on close" would have wiped every saved workspace container, the feature the owner verified | `close(idx, keepIdentity)`; the switch is the one keep caller (probe E8) |
| THE SHARED SLOT (zai) | two tabs ride one profile; the first close must not drop the mapping | the live-tab check precedes the forget (probe E12; a bug in the first draft, caught by the probe) |
| THE UNDO RACE (zai) | the reclaim thread may still be deleting when undo re-inserts the tab | undo allocates a brand-new name; the forget is name-guarded |
| THE LIVE LIST (zai) | a workspace-restored container is not cached until its first build and not on disk until the debounced save — a sweep in that window saw it unreferenced | the kept set includes `liveTabProfileNames()` (TabManager.peek) |
| CACHEGUARD DEFAULT-ONLY (zai) | every walk was `listOf(File(root,"Default"), root)`: a container's caches and site data were invisible to every budget, the startup sweep, the exit sweep and the breakdown | `profileDirs(root)` (probe G1) |
| THE CHECKLIST'S BLIND SPOT (zai) | "clear cookies/storage on exit" wiped the default jar only; container logins survived an exit that promised they would not | `Tab.wipeContainerJars` (probe G4) |
| THE WEBKIT API (zai) | `ProfileStore.getAllProfiles()` does not exist on androidx.webkit 1.15 — it is `getAllProfileNames()` / `deleteProfile(String)` (javap-verified) | registry-driven jar wipe (probe G5) |
| THE DEAD CEILING (zai) | a 50 MB per-profile pass can never fire: the shared 24/40 MB budget is stricter — decoration | removed; documented (probe G3) |
| TEST SINGLETONS (zai) | under Robolectric `TabManager.instance`, Tab's name cache and `Diag.APPCTX` outlive every test's Application — probes reclaim into a dead dir and read an empty tail | per-test reflection reset in both probe classes (the beta104 flake's sibling) |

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
        return pruneContainerProfiles(c, null);
    }

    /** v1.4.37-beta105 (P2) — the same sweep with its freed-bytes tally
     *  ([bytesOut][0] += what the deletions removed). */
    public static int pruneContainerProfiles(Context c, final long[] bytesOut) {
        int removed = 0;
        try {
            if (c == null) return 0;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return 0;
            java.util.HashSet<String> kept = new java.util.HashSet<>();
            synchronized (CONTAINER_PROFILE_NAMES) {
                kept.addAll(CONTAINER_PROFILE_NAMES.values());
            }
            // ... a LIVE tab names its profile even before its first build
            // (a workspace-restored container: not cached until buildWeb,
            // not on disk until the debounced save lands)
            kept.addAll(liveTabProfileNames());
            // v1.4.37-beta105 (P2) — THE REFERENCE LAW. beta104 kept every
            // profile a p<n> mapping named — but a CLOSED container's mapping
            // is exactly what goes stale, so dormant beta104 jars lived
            // forever. A name is now KEPT when something still references
            // it: a LIVE tab (the in-memory cache), a SAVED tab (tabs.json /
            // workspaces.json "cpn"), or a legacy saved tab carrying only a
            // "pid" (the mapping IS that tab's identity). Every other name in
            // our namespace is an orphan: its dir goes AND its stale mapping
            // goes with it (name-guarded — a slot re-mapped since is never
            // touched). An unreadable session file keeps everything: the
            // sweep never deletes on a guess.
            java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            java.util.ArrayList<String[]> stale = new java.util.ArrayList<>();
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    if (e.getKey() == null || !e.getKey().startsWith("p")
                            || !(e.getValue() instanceof String)) continue;
                    String v = (String) e.getValue();
                    if (!v.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    boolean keep = refs == null || kept.contains(v) || refs.contains(v);
                    if (!keep && e.getKey().length() > 1) {
                        try {
                            if (legacySlots.contains(
                                    Integer.parseInt(e.getKey().substring(1)))) keep = true;
                        } catch (Throwable ignored) {}
                    }
                    if (keep) kept.add(v);
                    else stale.add(new String[]{e.getKey(), v});
                }
            }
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
                    if (bytesOut != null) bytesOut[0] += treeBytes(dir);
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
                    if (bytesOut != null) bytesOut[0] += treeBytes(ldir);
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
            }
            // v1.4.37-beta105 (P2) — the stale mappings follow their orphans
            // out of the table (freed slots stop reserving an identity)
            if (sp != null && refs != null) {
                for (String[] sv : stale) {
                    try {
                        String cur = sp.getString(sv[0], null);
                        if (cur != null && cur.equals(sv[1])) {
                            sp.edit().remove(sv[0]).commit();
                        }
                    } catch (Throwable ignored) {}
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
                    if (bytesOut != null) bytesOut[0] += treeBytes(ldir);
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
            }
            // v1.4.37-beta105 (P2) — the stale mappings follow their orphans
            // out of the table (freed slots stop reserving an identity)
            if (sp != null && refs != null) {
                for (String[] sv : stale) {
                    try {
                        String cur = sp.getString(sv[0], null);
                        if (cur != null && cur.equals(sv[1])) {
                            sp.edit().remove(sv[0]).commit();
                        }
                    } catch (Throwable ignored) {}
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
            // v1.4.37-beta105 (P1) — THE CLOSE LAW: there is no "reopen"
            // door any more. A closed container's identity is gone (its
            // profile reclaimed at close), so every picker targets a FREE
            // slot and offers exactly two honest choices; the full table
            // says so above ("close a container tab first" — true now: a
            // close frees its slot). beta104's three-way sheet on a saved
            // slot (Reopen / Copy / Fresh) is retired with it.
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
            // THE TWO HONEST CHOICES on a free slot (beta104's coherent
            // picker, minus its reopen row): a Copy of main (seeded once
            // from main's own jar) or a Fresh jar.
            String[] opts = new String[]{
                    "Copy of main — keep your logins, isolated from main",
                    "Fresh — an empty cookie jar (log into another account)"
            };
            com.bolt.browser.util.Ui.choiceSheet(this, title, opts,
                    -1, pick -> {
                        if (pick < 0) return;
                        openContainerTab(next, pick == 0, false);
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

    /** [newSlot]: the explicit "a new container" choice on a slot that
     *  already holds an identity (since v1.4.37-beta105 only a SAVED-space
     *  or legacy tab's — a closed container frees its slot) — routes BOTH
     *  Copy and Fresh to a brand-new slot. The 2-arg form keeps its standing
     *  law: a Fresh never lands on a saved slot (rerouted); a Copy on a
     *  slot another live tab rides joins that container (shared slot). */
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
            // v1.4.37-beta104 (A1), narrowed by v1.4.37-beta105 (P2): a slot
            // with a persisted identity is a SAVED-space or legacy tab's
            // (a closed container no longer keeps one); only a brand-new
            // slot allocates a new profile name.
            boolean existingProfile = sharedSlot
                    || com.bolt.browser.core.Tab.hasContainerProfile(this, n);
            // v1.4.37-beta104 (A1 fix) — THE FRESH-SLOT GUARD (the owner's
            // no-data-loss law): a FRESH open must never wipe a persisted
            // identity — since v1.4.37-beta105 that is a SAVED-space tab's
            // (workspace switch) or a legacy tab's identity; closed
            // containers keep none. An explicit "new container" choice
            // (Copy OR Fresh) on such a slot takes the same road. The reroute runs BEFORE the tab (and
            // every lambda that captures the slot) exists; the target is
            // re-verified — a saved identity is never assumed away.
            final int requested = n;
            final boolean reroute = existingProfile && (!copyMain || newSlot);
            if (reroute) {
                int fresh = nextFreshContainerId();
                if (fresh > 20 || fresh < 1
                        || com.bolt.browser.core.Tab.hasContainerProfile(this, fresh)) {
                    // v1.4.37-beta105 (P2): a close frees its slot now, so
                    // "close one first" is an honest way back (beta104 said
                    // "reopen one instead" because identities were permanent)
                    Fx.toast(this, "All 20 containers are in use — close one first");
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
            // v1.4.37-beta104 (integration, the honest-toast law), re-worded
            // by v1.4.37-beta105 (P1): a Copy on a slot that already holds
            // an identity merely JOINS that container's own session (a live
            // sibling tab, or a saved-space tab's jar) — it is never seeded
            // from main, so it must not say so; only a real first copy does.
            // "Reopened" is retired with the reopen door.
            if (copyMain && mp && existingProfile) {
                Fx.toast(this, "Container " + n
                        + " — joined an existing container's session");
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
     *  reclaims registered legacy bolt-container-* dirs.
     *  v1.4.37-beta105 (P2) re-point: the CLOSE LAW made the sweep
     *  REFERENCE-based — a mapping alone no longer keeps a profile (that was
     *  beta104's law, and the reason closed jars lived forever). The kept
     *  profile here is now a SAVED tab's (tabs.json names its cpn); the
     *  mapped-but-unreferenced case is pinned by ContainerReclaimTest. */
    @Test
    public void orphanedContainerProfiles_arePruned_mappedOnesKept() throws Exception {
        // the slot's current mapping, persisted straight (no alloc → no
        // background sweep racing this fixture)
        String kept = Tab.CONTAINER_PROFILE_PREFIX + "61-kept-0";
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p61", kept).commit();
        // ...and the saved tab that rides it (the beta105 reference law)
        java.io.FileWriter tj = new java.io.FileWriter(
                new java.io.File(ctx.getFilesDir(), "tabs.json"));
        tj.write("[{\"url\":\"https://saved.example/\",\"pid\":61,\"cpn\":\"" + kept + "\"}]");
        tj.close();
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
                    + splitTopIdx + " bot=" + splitBotIdx);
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
            // build the pair container
            LinearLayout ll = new LinearLayout(this);
            ll.setOrientation(LinearLayout.VERTICAL);
            splitTopPane = new SplitPane(this, false);
            splitBotPane = new SplitPane(this, true);
            final View divider = new View(this);
            divider.setBackgroundColor(Fx.dim(this));
            LinearLayout.LayoutParams topLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            LinearLayout.LayoutParams divLp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 6));
            LinearLayout.LayoutParams botLp = new LinearLayout.LayoutParams(-1, 0, 0.5f);
            ll.addView(splitTopPane, topLp);
            ll.addView(divider, divLp);
            ll.addView(splitBotPane, botLp);
            // THE DIVIDER DRAG: the weight pair resizes live under the finger
            // (clamped 0.2..0.8 — neither pane ever dies)
            // v1.4.37-beta85 (P1) — RESERVE-BEFORE-ATTACHTREE: the divider
            // owns the drag feed; PressFx must never replace it.
            com.bolt.browser.util.PressFx.reserve(divider);
            divider.setOnTouchListener((v2, ev) -> {
                try {
                    if (ev.getActionMasked() == android.view.MotionEvent.ACTION_MOVE
                            || ev.getActionMasked() == android.view.MotionEvent.ACTION_DOWN) {
                        float fy = ev.getY() + divider.getTop() + ll.getTop();
                        float h = ll.getHeight();
                        if (h > 0) {
                            float w = (fy / h);
                            splitWeight = Math.max(0.2f, Math.min(0.8f, w));
                            topLp.weight = splitWeight;
                            botLp.weight = 1f - splitWeight;
                            ll.requestLayout();
                            return true;
                        }
                    }
                } catch (Throwable ignored) {}
                return false;
            });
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
            mountSplitPanes();
            setSplitFocus(false);
            shownTabRef = tTop;
            shownTabIndex = topIdx;
            updateBars();
            try { applyContentInsets(); } catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.Diag.log(this, "split enter top=" + topIdx
                        + " bot=" + botIdx);
            } catch (Throwable ignored) {}
            Fx.toast(this, "Split view — drag the divider, tap a pane to focus it");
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

### 3.10 v1.4.37-beta105 integration (zai) — THE CLOSE LAW, THE REFERENCE SWEEP, THE CACHE BUDGET
TabManager.close — the keep-identity mode, the reclaim call, the undo law:
```java
public void close(int idx) {
        close(idx, false);
    }

    /** v1.4.37-beta105 (P2) — THE CLOSE LAW. [keepIdentity] = true for the
     *  ONE caller that closes tabs which are not being closed for good: the
     *  workspace switch (WorkspacesActivity saves the live tree into the
     *  space's record FIRST, then empties the live list through here — those
     *  tabs keep their container identities). Every other close — the X, the
     *  swipe, close-others, close-group, the session "replace" restore — is
     *  final: a container tab's profile is reclaimed AT ONCE
     *  (Tab.reclaimContainerProfile: the dir gone, the slot freed, the
     *  `container close …` diag line). */
    public void close(int idx, boolean keepIdentity) {
        Tab t;
        // v1.4.37-beta21 (P4, serial audit) — THE ACTIVE-SAME-OBJECT LAW
        // (close edition): closing a tab BEFORE the active one shifts
        // every later tab left, but the old clamp only bounded `active` —
        // it never re-resolved it, so the user's current tab silently
        // became the one AFTER it (swipe away tab 2 while on tab 5 -> the
        // old tab 6 opened on return). The file's own reResolveActive —
        // honored by every move path since v1.4.5 — now rides close too.
        Tab wasActive = null;
        synchronized (tabs) {
            if (idx < 0 || idx >= tabs.size()) return;
            if (active >= 0 && active < tabs.size()) wasActive = tabs.get(active);
            t = tabs.remove(idx);
        }
        // v1.3.39 TAB TRASH (menu-3 #7, default on): the closed tab drops
        // into the 7-day bin before its WebView dies.
        // v1.4.37-beta17 (P5): the write rides the trash's own IO thread —
        // one read+prune+write per entry, OFF the UI thread.
        try { com.bolt.browser.util.TabTrash.onClose(appCtx, t); } catch (Throwable ignored) {}
        // v1.4.37-beta18 (P3) — THE GROUP-RESIDUE SWEEP (the maintainer's
        // report: "close tabs does not delete the tab groups"): the
        // closed tab was its folder's LAST member -> the folder is deleted
        // with it (a deliberately-CREATED empty folder survives — it never
        // carried the closed tab's id)
        if (t.groupId != 0) {
            java.util.List<Tab> one = new java.util.ArrayList<>(1);
            one.add(t);
            pruneGroupsOf(one);
        }
        // v1.3.36 — remember the closed tab for UNDO (the snackbar's
        // action): the WebView is destroyed below, so reopening re-builds it
        // from the tab's url (exactly like a process-death restore).
        if (keepIdentity) {
            // v1.4.37-beta105 (P2) — a saved-space close is NOT a user close:
            // nothing is undoable across a workspace switch (an undo here
            // would re-insert another space's tab into the new one — and,
            // under the close law, re-identify its container over that
            // space's own slot mapping).
            lastClosed = null;
            lastClosedAt = -1;
        } else {
            lastClosed = t;
            lastClosedAt = idx;
            lastClosedTime = android.os.SystemClock.elapsedRealtime();
        }
        if (t.web != null) {
            // the media service must drop this tab as its playback target
            // before the WebView dies, or its notification would linger in
            // "playing" state with nothing left to control (v1.3.13)
            try { com.bolt.browser.media.MediaControlService.onTabGone(null, idx); }
            catch (Throwable ignored) {}
            t.web.stopLoading();
            t.web.loadUrl("about:blank");
            // v1.3.19: background tabs are detached (and crashed tabs may have
            // no parent at all) — the unguarded cast+call NPE'd exactly there
            if (t.web.getParent() instanceof android.view.ViewGroup)
                ((android.view.ViewGroup) t.web.getParent()).removeView(t.web);
            t.web.destroy();
        }
        // v1.4.37-beta105 (P2) — THE CLOSE LAW: the WebView is dead above, so
        // the profile may go now. A saved-space close keeps its identity
        // (logged, so a field log can tell the two apart).
        try {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                if (keepIdentity) {
                    com.bolt.browser.util.Diag.log(appCtx, "container close n=" + t.profileId
                            + " profile=" + t.containerProfile
                            + " delete=0 freedBytes=0 kept=1");
                } else {
                    Tab.reclaimContainerProfile(appCtx, t.profileId,
                            t.containerProfile, "close");
                }
            }
        } catch (Throwable ignored) {}
        synchronized (tabs) {
            if (active >= tabs.size()) active = tabs.size() - 1;
            if (active < 0) active = 0;
            reResolveActive(wasActive);
        }
        save();
    }

    // ---------------- v1.3.36 undo-close ----------------

    /** the most recently closed tab (kept for the undo snackbar; the
     *  WebView is already destroyed — reopen rebuilds it from t.url). */
    public Tab lastClosed;
    /** the list index the closed tab had (reinsertion point). */
    public int lastClosedAt = -1;
    /** elapsed-realtime of the close; undo is offered for ~8 s only. */
    public long lastClosedTime;

    /** true when the undo snackbar still has something valid to restore. */
    public boolean undoAvailable() {
        return lastClosed != null && !tabs.contains(lastClosed)
                && android.os.SystemClock.elapsedRealtime() - lastClosedTime < 8000L;
    }

    /** re-insert the last closed tab at its old position and return it
     *  (null when nothing undoable is pending). */
    
```
```java
public Tab reopenLast() {
        if (!undoAvailable()) return null;
        Tab t = lastClosed;
        // the destroyed WebView must never be reused — null it so showTab
        // builds a fresh one and reloads the page
        t.web = null;
        t.homeView = null;
        // v1.4.37-beta105 (P2) — THE CLOSE LAW, UNDO EDITION: the closed
        // container's profile was reclaimed at close (it may still be mid-
        // delete on the reclaim thread), so the restored tab NEVER rides the
        // old name — it gets a BRAND-NEW, empty identity on its slot (the
        // honest toast says the logins are gone). When another tab took the
        // slot meanwhile, the restored tab joins that container instead
        // (the shared-slot law) — a slot's mapping is never clobbered.
        boolean freshJar = false;
        try {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                int others = 0;
                synchronized (tabs) {
                    for (Tab o : tabs) {
                        if (o != null && o != t && o.profileId == t.profileId) others++;
                    }
                }
                // (a cv2 name is re-identified whatever this WebView build
                // supports — the name is the tab's identity; on a build
                // without MULTI_PROFILE nothing reads it, but a deleted
                // name is never re-ridden either)
                if (others == 0) {
                    String fresh = Tab.allocContainerProfileName(appCtx, t.profileId);
                    if (fresh != null && fresh.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                        t.containerProfile = fresh;
                        freshJar = true;
                    }
                } else if (others > 0) {
                    String cur = Tab.containerProfileName(appCtx, t.profileId);
                    if (cur != null && cur.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                        t.containerProfile = cur;
                    }
                }
            }
        } catch (Throwable ignored) {}
        int at;
        synchronized (tabs) {
            at = Math.max(0, Math.min(tabs.size(), lastClosedAt));
            tabs.add(at, t);
            active = at;
        }
        lastClosed = null;
        lastClosedAt = -1;
        scheduleSave();
        if (freshJar) {
            try {
                com.bolt.browser.util.Diag.log(appCtx, "container undo n=" + t.profileId
                        + " profile=" + t.containerProfile + " jar=fresh");
                com.bolt.browser.util.Fx.toast(appCtx, "Container " + t.profileId
                        + " restored — closed containers lose their logins;"
                        + " this one starts with a fresh cookie jar");
            } catch (Throwable ignored) {}
        }
        return t;
    }

    
```
the workspace switch — the ONE keep caller:
```kotlin
THE CLOSE LAW's one exception: these
            // tabs were SAVED into their space's record above (switchTo),
            // so they close with keepIdentity=true — their container
            // profiles stay on disk for the next switch back. Every other
            // close in the app reclaims the profile at once.
            while (tm.tabs.isNotEmpty()) tm.close(tm.tabs.size - 1, true)
            
```
Tab.reclaimContainerProfile (the job) + the name-guarded forget:
```java
public static void reclaimContainerProfile(final Context c, final int n,
            final String name, final String why) {
        if (c == null || name == null || n <= 0
                || !name.startsWith(CONTAINER_PROFILE_PREFIX)) return;
        final Context app = c.getApplicationContext() == null ? c : c.getApplicationContext();
        try {
            Thread th = new Thread(() -> {
                final long t0 = android.os.SystemClock.elapsedRealtime();
                try {
                    // the shared-slot check comes FIRST: a sibling tab still
                    // riding the name keeps the profile AND its mapping
                    if (liveTabUsesProfile(name)) {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                + " via=kept ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                        return;
                    }
                    forgetContainerProfile(app, n, name);
                    final java.io.File dir = containerProfileDir(app, name);
                    if (dir == null) {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " profile=" + name + " delete=0 freedBytes=0 via=none"
                                + " ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                        return;
                    }
                    final long bytes = treeBytes(dir);
                    final java.util.concurrent.CountDownLatch done =
                            new java.util.concurrent.CountDownLatch(1);
                    final boolean[] api = {false};
                    boolean posted = false;
                    try {
                        posted = PROFILE_MAIN.post(() -> {
                            try {
                                // the list mutates on the UI thread only: a tab that
                                // re-entered between the worker's check and this call
                                // (an undo, a switch back) keeps its profile
                                if (!liveTabUsesProfile(name)) {
                                    androidx.webkit.ProfileStore ps =
                                            androidx.webkit.ProfileStore.getInstance();
                                    api[0] = ps != null && ps.deleteProfile(name);
                                }
                            } catch (Throwable ignored) {
                            } finally { done.countDown(); }
                        });
                    } catch (Throwable ignored) {}
                    if (posted) {
                        try { done.await(1500L, java.util.concurrent.TimeUnit.MILLISECONDS); }
                        catch (InterruptedException ignored) {}
                    }
                    String via = "none";
                    // the API may finish its directory removal on its own
                    // thread — give it a bounded head start before the tree
                    long deadline = android.os.SystemClock.elapsedRealtime() + 2000L;
                    while (api[0] && dir.exists()
                            && android.os.SystemClock.elapsedRealtime() < deadline) {
                        try { Thread.sleep(40L); } catch (InterruptedException ignored) {}
                    }
                    if (!dir.exists()) {
                        via = api[0] ? "api" : "gone";
                    } else {
                        if (liveTabUsesProfile(name)) {
                            com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                    + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                    + " via=race ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                            return;
                        }
                        deleteTree(dir);
                        via = "tree";
                    }
                    boolean gone = !dir.exists();
                    com.bolt.browser.util.Diag.log(app, "container close n=" + n
                            + " profile=" + name
                            + " delete=" + (gone ? 1 : 0)
                            + " freedBytes=" + (gone ? bytes : 0)
                            + " via=" + via
                            + " api=" + (api[0] ? 1 : 0)
                            + " ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                } catch (Throwable t) {
                    try {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " failed cls=" + t.getClass().getSimpleName());
                    } catch (Throwable ignored) {}
                }
            }, "bolt-profile-reclaim");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P3) — THE ORPHAN RECLAIM for the app-wide clear:
     *  the reference-based sweep, run synchronously on the caller's thread
     *  (Close Bolt: the process may die right after). Returns
     *  {profiles removed, bytes freed}. Never deletes a referenced profile. */
    
```
```java
public static void forgetContainerProfile(Context c, int n, String name) {
        if (n <= 0 || name == null) return;
        try {
            synchronized (CONTAINER_PROFILE_NAMES) {
                if (name.equals(CONTAINER_PROFILE_NAMES.get(n))) {
                    CONTAINER_PROFILE_NAMES.remove(n);
                }
            }
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            if (sp != null && name.equals(sp.getString("p" + n, null))) {
                sp.edit().remove("p" + n).commit();
            }
        } catch (Throwable ignored) {}
    }

    /** the profile names every LIVE tab rides (the undo stash excluded —
     *  its profile is being reclaimed). Never builds the TabManager. */
    
```
the reference-based sweep — the saved-reference reader + the kept set:
```java
public static java.util.HashSet<String> savedContainerProfileRefs(Context c,
            java.util.HashSet<Integer> legacySlotsOut) {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        java.io.File dir = null;
        try { dir = c.getFilesDir(); } catch (Throwable ignored) {}
        if (dir == null) return null;
        for (String fn : new String[]{"tabs.json", "workspaces.json"}) {
            java.io.File f = new java.io.File(dir, fn);
            if (!f.isFile()) continue;
            String txt = null;
            try { txt = com.bolt.browser.util.Fx.readText(f); } catch (Throwable ignored) {}
            if (txt == null) return null;
            org.json.JSONArray arr;
            try {
                arr = new org.json.JSONArray(txt);
            } catch (Throwable t) {
                return null;
            }
            for (int i = 0; i < arr.length(); i++) {
                org.json.JSONObject o = arr.optJSONObject(i);
                if (o == null) continue;
                org.json.JSONArray tabs = null;
                if (o.has("tabs")) tabs = o.optJSONArray("tabs");
                if (tabs != null) {
                    for (int k = 0; k < tabs.length(); k++) {
                        org.json.JSONObject to = tabs.optJSONObject(k);
                        if (to != null) collectTabRef(to, out, legacySlotsOut);
                    }
                } else {
                    collectTabRef(o, out, legacySlotsOut);
                }
            }
        }
        return out;
    }

    
```
```java
java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            java.util.ArrayList<String[]> stale = new java.util.ArrayList<>();
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    if (e.getKey() == null || !e.getKey().startsWith("p")
                            || !(e.getValue() instanceof String)) continue;
                    String v = (String) e.getValue();
                    if (!v.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    boolean keep = refs == null || kept.contains(v) || refs.contains(v);
                    if (!keep && e.getKey().length() > 1) {
                        try {
                            if (legacySlots.contains(
                                    Integer.parseInt(e.getKey().substring(1)))) keep = true;
                        } catch (Throwable ignored) {}
                    }
                    if (keep) kept.add(v);
                    else stale.add(new String[]{e.getKey(), v});
                }
            }
            
```
CacheGuard — every profile + the 200 MB budget pass; Close Bolt (DataWipe):
```kotlin
private fun profileDirs(root: File): List<File> {
        val out = ArrayList<File>()
        out.add(File(root, "Default"))
        out.add(root)
        try {
            val cs = root.listFiles() ?: return out
            for (c in cs) if (c.isDirectory && PROFILE_DIR.matches(c.name)) out.add(c)
        } catch (_: Throwable) {}
        return out
    }

    /** the container profile names live tabs ride ([live] = only tabs whose
     *  WebView is built — their profile has a renderer). Never builds the
     *  TabManager (peek). */
    
```
```kotlin
private fun budgetPass(ctx: Context, startup: Boolean, web: WebView?) {
        try {
            val dataDir = try { ctx.applicationInfo.dataDir } catch (_: Throwable) { null } ?: return
            val total = du(File(dataDir))
            if (visitLeft <= 0) return
            if (total <= DATA_BUDGET) {
                if (startup) Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=0")
                return
            }
            var evicted = 0L
            var orphans = 0
            try {
                val r = com.bolt.browser.core.Tab.reclaimOrphanContainerProfiles(ctx)
                orphans = r[0].toInt(); evicted += r[1]
            } catch (_: Throwable) {}
            val open = openPaths(ctx, web)
            // not-open = the flat layout / an open-less Default (key null) OR a named
            // profile no renderer holds (a key not in the open set)
            val dormant = dirsOf(cacheDirs(ctx), STARTUP_SET)
                    .filter { profileKey(it, open)?.let { it in open } != true }
            evicted += emptyAll(dormant)
            clearOpenContainerCaches(openProfiles(ctx, live = true))
            if (web != null) main.post { try { web.clearCache(true) } catch (_: Throwable) {} }
            val after = du(File(dataDir))
            Diag.log(ctx, "storage budget total=" + mb(total) + "mb over=1 evicted=" +
                    mb(evicted) + "mb after=" + mb(after) + "mb orphans=" + orphans +
                    " dormant=" + dormant.size + " open=" + open.size +
                    " overAfter=" + (if (after > DATA_BUDGET) 1 else 0) +
                    (if (startup) " startup=1" else ""))
            if (after > DATA_BUDGET && !budgetToasted) {
                budgetToasted = true
                main.post {
                    try {
                        Fx.toast(ctx, "Storage is " + mb(after) + " MB — over the 200 MB budget." +
                                " Close unused container tabs")
                    } catch (_: Throwable) {}
                }
            }
        } catch (_: Throwable) {}
    }

    
```
```java
THE APP-WIDE CLEAR, container edition:
        //  (a) every container profile that NO live or saved tab references
        //      (tabs.json + workspaces.json + the live list — the reference
        //      law) is an orphan: reclaimed NOW, synchronously — the process
        //      may die right below, and this is the one door that runs
        //      before death by design. A referenced profile is never touched;
        //      in steady state (every close reclaims at once) there is
        //      nothing to do here but the registry read.
        //  (b) the checklist's "cookies" / "storage" reach every container's
        //      OWN jar too — beta104 wiped the default jar only, so a
        //      container's logins survived an exit whose checklist promised
        //      they would not.
        long orphanBytes = 0L;
        int orphans = 0, jars = 0;
        try {
            long[] r = Tab.reclaimOrphanContainerProfiles(app);
            orphans = (int) r[0];
            orphanBytes = r[1];
        } catch (Throwable ignored) {}
        if (wCookies || wStorage) {
            try { jars = Tab.wipeContainerJars(app, wCookies, wStorage); }
            catch (Throwable ignored) {}
        }
        try {
            com.bolt.browser.util.Diag.log(app, "exit clear containers orphans=" + orphans
                    + " freedBytes=" + orphanBytes + " jars=" + jars
                    + " cookies=" + (wCookies ? 1 : 0) + " storage=" + (wStorage ? 1 : 0)
                    + " cache=" + (wCache ? 1 : 0));
        } catch (Throwable ignored) {}

        
```
the probes (the storage probe; the brief's ten-container acceptance):
```java
public void closingAContainerTab_reclaimsItsProfileAtOnce() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "3-rc-close-1";
        writeRegistry(name, "Profile 3");
        long bytes = makeProfile("Profile 3", 3L * 1024 * 1024);
        prefs().edit().putString("p3", name).commit();
        File dir = new File(webviewRoot, "Profile 3");
        assertTrue("the fixture exists", new File(dir, "Cookies").isFile());
        Tab t = containerTab(3, name);
        synchronized (tm.tabs) { tm.tabs.add(t); }
        tm.active = 0;
        assertTrue("the slot holds an identity before the close",
                Tab.hasContainerProfile(ctx, 3));

        long t0 = System.currentTimeMillis();
        tm.close(0);
        joinThread("bolt-profile-reclaim");
        long ms = System.currentTimeMillis() - t0;

        assertFalse("the profile dir is gone", dir.exists());
        assertFalse("the slot is free again", Tab.hasContainerProfile(ctx, 3));
        assertNullMapping("p3");
        String line = tail();
        assertTrue("the diag line names the reclaim: " + line,
                line.contains("container close n=3 profile=" + name
                        + " delete=1 freedBytes=" + bytes));
        assertTrue("within the 5 s law (took " + ms + " ms)", ms < 5000L);
    }

    
```
```java
public void tenContainers_openedBrowsedClosed_stayUnderBudget() throws Exception {
        String[] names = makeProfiles(10, 20, 2);
        android.content.SharedPreferences sp =
                ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE);
        for (int i = 0; i < names.length; i++) {
            sp.edit().putString("p" + (30 + i), names[i]).commit();
        }
        liveTabs(names);
        assertTrue("browsed: over 200 MB while open", du(dataRoot) > 200L * MB);

        tm.closeAll();
        joinThread("bolt-profile-reclaim");

        for (int i = 0; i < names.length; i++) {
            assertFalse("profile " + (30 + i) + " reclaimed",
                    new File(webviewRoot, "Profile " + (30 + i)).exists());
        }
        long after = du(dataRoot);
        assertTrue("closed: the data dir is tiny (" + after + " B)", after < 16L * MB);
        assertTrue(after < 200L * MB);
    }

    
```
the mid-session budget eviction (the probe that caught the inverted filter):
```java
/** MID-SESSION over budget with REFERENCED but not-open container
     *  profiles (saved-space tabs: no renderer): the budget pass empties
     *  their FULL cache set. The first draft's "dormant" filter excluded
     *  exactly these (its key was non-null) — caught in review, pinned here. */
    @Test
    public void midSession_overBudget_dormantProfilesLoseTheirFullCache() throws Exception {
        String[] names = makeProfiles(10, 25, 0);
        liveTabs(names);                 // referenced (the sweep keeps them), no WebView built
        resetLastAudit();

        CacheGuard.check(ctx, false);
        joinThread("bolt-cache-guard");

        assertEquals("the HTTP caches of not-open profiles are gone", 0L, cacheBytesIn(webviewRoot));
        assertEquals("every profile dir survives (referenced — never deleted)", 10,
                cookieJarsIn(webviewRoot));
        assertTrue("under budget: " + du(dataRoot), du(dataRoot) < 200L * MB);
        String t = tail();
        assertTrue(t, t.contains("storage budget total=250mb over=1") && t.contains("overAfter=0")
                && t.contains("dormant=10") && t.contains("orphans=0"));
    }

    
```

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b105/)

- THE PUBLISH (the records commit): the trail below is the verified one —
  the run's own log rides scripts/v1437b105/release_run.txt; the APK was
  downloaded back ANONYMOUSLY from both repos and compared byte for byte.
- THE PRISTINE RED (static): scripts/instant_load_probe_beta105.py on the
  pristine PUBLISHED beta104 tree (54210e11) -> RED 40
  (scripts/v1437b105/red_probe_beta105_pristine_beta104_54210e11.txt); on
  freebuff's split/voice tree (6e384568) -> RED 27 = exactly this
  integration's laws E1-H4 (red_probe_beta105_freebuff_6e384568.txt).
- THE PRISTINE RED (behavioural): the round's Robolectric probes
  (ContainerReclaimTest 12 + CacheBudgetTest 5) run UNCHANGED on a pristine
  beta104 worktree -> 11 of 17 RED, every probe that encodes a new law
  (the six that pass are the keeps-laws beta104 satisfied by keeping
  everything) — red_robolectric_beta105_pristine_beta104.txt.
- THE GREEN SIDE: the probe GREEN (42 checks); the full ladder on this tree
  (GATE SLICE [1..204] ALL GREEN), the Robolectric suite
  175/0/0/3 (beta104's 151 + freebuff's 4 SplitViewTest + zai's 19:
  ContainerReclaimTest 12, ContainerIdentityTest 2, CacheBudgetTest 5).
- THE BUILD: APK 2,892,723 B (HEADROOM 107,277 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head fd96df76; CI run 52740071364; SOURCE release 503839873
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta105) then RELEASES 503839927 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta105),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta105.apk sha256
  dac86d2acef1037ef93af29258592c031fb5d302f41657a4b767ccec2b55be2a (md5 833505bed8d7d7c692520f731c9874b8); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1526 (the 198th rung): A version/changelog; B P1 split repair;
  C P2 voice search commit + pipe rebuild; D behavioral probes + probe;
  E fences; F standing beta104 laws untouched (F2 re-pointed to the
  PUBLISHED guard form); G the integration — the probe GREEN + the peek.
- instant_load_probe_beta105: A-D freebuff's, E-H the integration (the
  close law, the reference sweep, the cache budget, the probes); RED on
  both pristine trees, GREEN here.
- repin_gates_1526 (251/beta104 -> 252/beta105); the CI label
  175/0/0/3 on both byte-identical CI copies (freebuff's own tree said
  154 — it never ran the suite; the measured merge baseline was 155).
- ContainerSeedTest's beta102 mapped-kept probe RE-POINTED to a saved tab
  (the reference law changed what "kept" means — dated in the test).
- HANDBACK.md REBUILT as the beta105 edition by this builder (not appended).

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
- (6.7) WHY A KEEP-IDENTITY MODE (zai): "close = identity gone" is right for
  the X, the swipe, close-others and close-all — and WRONG for the one
  caller that closes tabs it has just saved: the workspace switch
  (WorkspacesActivity writes the space's record through switchTo, THEN
  empties the live list through tm.close). A single close path with one
  explicit exception beats two near-identical close implementations; the
  exception is provably the only one (probe E8 counts the callers).
- (6.8) WHY IMMEDIATE-AND-ASYNC: the reclaim starts at close (not at the
  next open), but the directory work runs on its own thread — a 48 MB
  profile is hundreds of files, and the UI thread had just paid
  WebView.destroy(). The ProfileStore call rides the main thread because
  androidx.webkit's ProfileStore is a @UiThread API (the beta85 law); a
  bounded 1.5 s wait on the post, a 2 s head start for the API's own
  removal, then the direct tree delete. Target "gone within 5 s" holds
  with margin (the probe's own reclaim completed in ~0 ms; the real device
  number rides the line's ms=).
- (6.9) WHY UNDO GETS A FRESH JAR: the profile is already gone when the
  snackbar shows. Rebuilding the tab on the deleted name would silently
  create an empty profile under a dead label; worse, undo arriving while
  the reclaim thread still runs would race it. A brand-new name is the only
  state that is always correct; the toast says the logins are gone.
- (6.10) WHY REFERENCE-BASED: beta104 kept every profile a p<n> mapping
  named — correct while identities were permanent, and exactly what let a
  closed container's jar live forever (the owner's storage gap). The only
  things that may keep a profile are things that can still USE it: a live
  tab, a saved tab's cpn, a legacy pid-only tab's slot. tabs.json and
  workspaces.json are written atomically (temp + fsync + rename), so the
  sweep never reads a torn file; a file that exists but will not parse keeps
  everything — the sweep never deletes on a guess.
- (6.11) THE PER-PROFILE CEILING WAS REMOVED: the brief asked "50 MB per
  profile (or less)". A dedicated pass was written and then deleted: with
  the shared budget at 24/40 MB for ALL profiles together, a 50 MB
  per-profile ceiling can never fire first. The shared budget is the "or
  less"; shipping the dead pass would have been decoration (probe G3).
- (6.12) WHAT THE BUDGET WILL NOT DO: site data (IndexedDB, Local Storage,
  service-worker registrations) of live or saved containers is the user's;
  over 200 MB on site data alone the line says so (over=1 overAfter=1) and
  one toast advises closing unused containers — nothing of the user's is
  deleted. The deep-clean-on-close diet (default ON, the standing law) now
  reaches container profiles like Default; cookies are kept there too.
- (6.13) FREEBUFF'S SPLIT/VOICE WORK, REVIEWED: WebViews are
  PressFx.reserve()d at creation, so the removed pane reserve calls were
  redundant and the deleted setOnTouchListener(null) wrapper was the real
  bug (it wiped the WebView's house touch recorder); the ordinary showTab
  pass detaches a pane-parented WebView before re-attaching, so
  remountSplitFor is safe; showTab(idx, false) in the remount re-stamps
  lastVisitedAt like every deliberate switch. Verified by reading + the 4
  SplitViewTest probes — NOT on a device this round.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: close a container tab -> within 5 s the line
  `container close n=… delete=1 freedBytes=… via=api` and Android Settings'
  storage figure drops; a workspace switch -> `delete=0 … kept=1` lines and
  every container still logged in on the way back; undo -> the fresh-jar
  toast; the first launch -> `container profiles prune removed=<n>` names
  the beta104-era jars reclaimed; `storage budget total=… over=0` at start;
  split view + voice search on-device (Robolectric-only this round).
- A "forget this container" action is no longer needed for storage (a close
  frees the slot); a "close without deleting" door would be the only
  reason to add one.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta102 + beta103 + beta104
  records under the 60,000 B law (55,763 B at this build); the next
  round's first records edit moves beta102.
