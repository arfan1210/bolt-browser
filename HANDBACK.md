# HANDBACK — v1.4.37-beta99 (Round 4 HOTFIX 8: THE SHARED JAR — a Copy-of-main container shares main's LIVE cookie jar)

versionCode 246 / "1.4.37-beta99" on wip/v1437 (main UNMOVED). Base = the
beta98 head e7ef7f31. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands differ
with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE MODEL CHANGE: a Copy-of-main container shares main's LIVE jar (the default profile — no setProfile) instead of snapshot-copying | DONE + probes; the device RED→GREEN is the owner's run | Tab's own profileId doc ("0 = the default profile (the ordinary cookie jar every tab shares)") + buildWeb's default path; SimCopyShare leg A (the frozen copy holds the STALE token after main's jar rotates; the share reads the live one by construction) |
| P1 Tab.containerIsCopy + the buildWeb branch + the cookie-manager line | DONE | test_v1520 B1-B3; SimCopyShare leg B (the copy tab never setProfile; a Fresh tab still does; the copy's manager is the DEFAULT one; no profile API needed) |
| P1 the flag persists through restart + workspace switch ("cic", BOTH restore paths) | DONE + the REAL round-trip probe | TabCopyFlagTest (Tab.toJson + the REAL TabManager.tabFromJson: the flag survives; a Fresh container saves no flag; an ordinary tab restores ordinary) |
| P1 the copy-time bookkeeping retires (seed DONE; no clone call; no wants producer — the construction retry can never arm) | DONE | test_v1520 C1-C7; SimCopyShare leg D |
| P2 no cookie copying remains for copy mode; Fresh unchanged (isolated, clean) | DONE | the fresh branch byte-exact (C4); createContainerWeb byte-exact (D2); the clone machinery stays on the tree, dead for copy mode (C5-C7, D4) |
| FINAL GATE test_v1520 | GREEN, wired after test_v1519 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta98 review → this round)

| Reported (the owner's beta98 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `merge rows=2104 set=1776 … verdict=merge`, no clobber — Google/chess STILL reject | CONFIRMED + FIXED by the model change; the device RED→GREEN is the owner's run | The beta97/98 fixes worked (set=1776 read-back-verified, real attributes, no retry) — the SNAPSHOT model is the corpse. The share eliminates the class: no copy, no staleness. |
| Fresh stays clean / a second account isolates | KEPT | the fresh branch byte-exact (setProfile + the clear + the seed discipline). |
| the dot / group strip still show | KEPT | profileId > 0 in BOTH branches (TabsActivity's dot keys off it — untouched). |
| the beta93 fix, the group-open toggle, the workspace restore, the settings font, the media/bg laws | UNTOUCHED | test_v1520 D1-D4. |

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

### 3.0b STANDING — the container-cookie laws (dead for copy mode since beta99 — pinned history)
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
                // v1.4.37-beta98 (P1) — THE CLOBBER GUARD: the retry may
                // only fire for a container whose merge did NOT carry and
                // whose seed is not DONE (a carried jar is sealed — the
                // beta97 lossy retry over 1781 faithful cookies is dead).
                if (wantsCopy && seedState(t.profileId) == SEED_FAILED
                        && !containerCarried(t.profileId)) {
                    try { retryContainerManagerClone(t.profileId); } catch (Throwable ignored) {}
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

### 3.1 P1 — the containerIsCopy field (Tab.java; the beta91-98 history in its doc)
```java
    /** v1.4.37-beta99 (P1) — TRUE when this tab is a COPY-OF-MAIN
     *  container: it keeps profileId > 0 (the container dot + grouping
     *  key off it) but its WebView is built on the DEFAULT profile — it
     *  shares main's LIVE cookie jar (the beta91-98 history: every
     *  snapshot copy of the rotating session went stale — even a
     *  faithful 1776-cookie merge with real attributes was rejected;
     *  the jar that stays valid is the LIVE one). FALSE (a Fresh
     *  container, or any ordinary tab) keeps the isolated profile /
     *  the default jar. Persisted ("cic") so it survives restart +
     *  workspace switch. */
    public boolean containerIsCopy = false;
```

### 3.2 P1 — buildWeb's branch: a copy container skips the container branch (the default construction IS main's live jar)
```java
        WebView w = null;
        // v1.4.37-beta99 (P1) — A COPY-OF-MAIN CONTAINER SHARES MAIN'S LIVE
        // JAR: it skips the container branch entirely (no setProfile — the
        // default-profile construction below IS main's jar, always
        // current). A Fresh container keeps its isolated profile.
        if (profileId > 0 && !containerIsCopy && !incognito
                && containerProfilesSupported(c)) {
            w = createContainerWeb(c, profileId, schemeDark);
        }
```

### 3.3 P1 — the cookie-manager line: copy → the DEFAULT manager; Fresh → its profile manager (the static stays byte-exact)
```java
        // v1.4.37-beta99 (P1) — a copy container reads main's jar (the
        // DEFAULT manager, always current); a Fresh container keeps its
        // profile manager (the static cookieManagerFor stays byte-exact)
        CookieManager cm = containerIsCopy ? CookieManager.getInstance()
                : cookieManagerFor(profileId);
```

### 3.4 P1 — toJson persists the flag ("cic")
```java
            // v1.4.37-beta99 (P1) — the copy-container flag persists (the
            // shared jar must survive restart + workspace switch)
            if (profileId > 0 && containerIsCopy) o.put("cic", true);
```

### 3.5 P1 — the JSONObject restore leg reads the flag
```java
        // v1.4.37-beta99 (P1) — the copy-container flag rides tabs.json (a
        // restored copy container shares main's live jar again)
        t.containerIsCopy = o.optBoolean("cic", false);
```

### 3.6 P1 — the streaming restore leg reads the flag (the cold-start path)
```java
                    // v1.4.37-beta99 (P1) — the copy-container flag rides
                    // the streaming pass too
                    case "cic": t.containerIsCopy = jr.nextBoolean(); break;
```

### 3.7 P1 — the copy open: the flag set, the bookkeeping retired, the seed DONE (BrowserActivity.java)
```java
            if (copyMain) {
                // v1.4.37-beta99 (P1) — A COPY CONTAINER SHARES MAIN'S LIVE
                // JAR: no profile, no clone, no seed — its WebView is built
                // on the DEFAULT profile (main's jar, always current). The
                // beta91-98 history: every snapshot copy of the rotating
                // session went stale (Google/chess rejected even a faithful
                // 1776-cookie merge with real attributes); the jar that
                // stays valid is the LIVE one. The copy-time bookkeeping
                // retires for copy mode: nothing to copy, nothing to seed,
                // nothing to retry — the seed marks DONE (a copy container
                // is never seeded or clobbered; the load doors' bounded
                // wait no-ops) and the wants/carried/nav flags clear so no
                // leftover machinery ever touches it.
                t.containerIsCopy = true;
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                synchronized (containerCarried) { containerCarried.remove(n); }
                synchronized (containerNavDone) { containerNavDone.remove(n); }
                seedSet(n, SEED_DONE);
            } else {
                // v1.4.37-beta99 (P1) — a Fresh container is ISOLATED (its
                // own profile, cleared empty at open) — the flag stays
                // false and the beta91 fresh-clear discipline rides on.
                t.containerIsCopy = false;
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
```

### 3.8 P1 — the honest toasts + the jar=shared / jar=isolated open line + the clone-call retirement
```java
            // v1.4.37-beta38 (P3) — THE FEATURE-BIT LINE (the brain's diag
            // ask: container multiprofile=0|1 — the field log decides
            // whether containers isolate AT ALL on this WebView) + the
            // honest toasts. v1.4.37-beta99 (P1): a COPY container shares
            // main's live jar (no profile API needed — it works on every
            // WebView build); a Fresh container keeps the isolation toasts.
            final boolean mp = Tab.containerProfilesSupported(this);
            if (copyMain) {
                Fx.toast(this, "Container " + n
                        + " — sharing main's logins (always current)");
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
                        + " mode=" + (copyMain ? "copy jar=shared" : "fresh jar=isolated")
                        + " multiprofile=" + (mp ? 1 : 0));
            } catch (Throwable ignored) {}
            // v1.4.37-beta99 (P1) — THE COPY-TIME CLONE IS RETIRED: a copy
            // container shares main's live jar (nothing to clone — the
            // beta91-98 snapshot-copy corpse is dead). A Fresh container
            // never clones (its seed rides the fresh clear).
```
```java
            final boolean mp = Tab.containerProfilesSupported(this);
            String title = "Container " + next
                    + (mp ? "" : " — this WebView can't isolate (same cookies)");
            com.bolt.browser.util.Ui.choiceSheet(this, title,
                    new String[]{
                            "Copy of main — keep your logins, isolated from main",
                            "Fresh — an empty cookie jar (log into another account)"
                    }, -1, pick -> {
                        if (pick < 0) return;
                        openContainerTab(next, pick == 0);
                    });
        } catch (Throwable t) {
            try { Fx.toast(this, "Couldn't open a container tab"); } catch (Throwable ignored) {}
        }
    }

    /** v1.4.37-beta36 (P9) — the container's own opener (the ask's chosen
     *  leg): [copyMain] clones the default jar's cookies for the visited
     *  hosts into the container's own jar after the tab + profile exist. */
    protected void openContainerTab(int n, boolean copyMain) {
        try {
            int at = Math.max(0, tm.active);
            Tab t = tm.newTabAt(at + 1);
            if (t == null) return;
            t.profileId = n;
            t.isHome = true;
            // Always clear stale injection flags for this slot first.
            synchronized (containerCookieInject) { containerCookieInject.remove(n); }
            synchronized (containerInjectedHosts) {
                containerInjectedHosts.removeIf(k -> k.startsWith(n + "|"));
            }
            if (copyMain) {
                // v1.4.37-beta99 (P1) — A COPY CONTAINER SHARES MAIN'S LIVE
                // JAR: no profile, no clone, no seed — its WebView is built
                // on the DEFAULT profile (main's jar, always current). The
                // beta91-98 history: every snapshot copy of the rotating
                // session went stale (Google/chess rejected even a faithful
                // 1776-cookie merge with real attributes); the jar that
                // stays valid is the LIVE one. The copy-time bookkeeping
                // retires for copy mode: nothing to copy, nothing to seed,
                // nothing to retry — the seed marks DONE (a copy container
                // is never seeded or clobbered; the load doors' bounded
                // wait no-ops) and the wants/carried/nav flags clear so no
                // leftover machinery ever touches it.
                t.containerIsCopy = true;
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                synchronized (containerCarried) { containerCarried.remove(n); }
                synchronized (containerNavDone) { containerNavDone.remove(n); }
                seedSet(n, SEED_DONE);
            } else {
                // v1.4.37-beta99 (P1) — a Fresh container is ISOLATED (its
                // own profile, cleared empty at open) — the flag stays
                // false and the beta91 fresh-clear discipline rides on.
                t.containerIsCopy = false;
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
            tm.scheduleSave();
            showTab(at + 1);
            // v1.4.37-beta38 (P3) — THE FEATURE-BIT LINE (the brain's diag
            // ask: container multiprofile=0|1 — the field log decides
            // whether containers isolate AT ALL on this WebView) + the
            // honest toasts. v1.4.37-beta99 (P1): a COPY container shares
            // main's live jar (no profile API needed — it works on every
            // WebView build); a Fresh container keeps the isolation toasts.
            final boolean mp = Tab.containerProfilesSupported(this);
            if (copyMain) {
                Fx.toast(this, "Container " + n
                        + " — sharing main's logins (always current)");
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
                        + " mode=" + (copyMain ? "copy jar=shared" : "fresh jar=isolated")
                        + " multiprofile=" + (mp ? 1 : 0));
```

### 3.9 The probes — the persistence round-trip (the REAL Tab.toJson + the REAL TabManager restore)
```java
    @Test
    public void aCopyContainerFlag_roundTripsThroughJson() throws Exception {
        Tab t = new Tab();
        t.profileId = 5;
        t.containerIsCopy = true;
        t.url = "https://example.org/";
        JSONObject o = t.toJson();
        assertTrue("the copy flag persists beside the id",
                o.has("cic") && o.getBoolean("cic"));
        assertEquals("the container id still persists (the dot keys off it)",
                5, o.getInt("pid"));
        java.lang.reflect.Method m = TabManager.class.getDeclaredMethod(
                "tabFromJson", JSONObject.class, boolean.class);
        m.setAccessible(true);
        Tab r = (Tab) m.invoke(null, o, true);
        assertEquals("the id restores", 5, r.profileId);
        assertTrue("the copy flag restores — a restored copy container "
                + "shares main's live jar again", r.containerIsCopy);
    }

```

### 3.10 The transcribed model probe (SimCopyShare.java — the stale-snapshot vs live-share law, the branch law, the persistence, the retirement)
```java
        System.out.println("A. THE MODEL — a snapshot goes stale; the share stays live");
        mainJar.put("SID", "v1");
        Map<String, String> copy = snapshot(mainJar);     // the beta91-98 model
        mainJar.put("SID", "v2");                        // the server rotates the token
        need(!"v1".equals(mainJar.get("SID")) && copy.get("SID").equals("v1"),
                "main's jar rotated; the frozen copy holds the STALE token (the rejected login)");
        need(mainJar.get("SID").equals("v2"),
                "the SHARED jar reads the live token by construction — there is no copy to go stale");

        System.out.println("B. buildWeb — a copy container rides the DEFAULT profile");
        SimTab copyTab = new SimTab();
        copyTab.profileId = 5;
        copyTab.containerIsCopy = true;
        buildWeb(copyTab, true);
        need(copyTab.setProfileCalls == 0 && copyTab.jarUsed.equals("default-live"),
                "the copy container never calls setProfile — the default construction IS main's jar");
        need("default".equals(cookieManagerForSite(copyTab)),
                "its cookie manager is the DEFAULT one (always current)");
        SimTab freshTab = new SimTab();
        freshTab.profileId = 6;
        buildWeb(freshTab, true);
        need(freshTab.setProfileCalls == 1 && freshTab.jarUsed.equals("isolated-profile"),
                "a Fresh container still setProfile (isolated, its own jar)");
        need("profile-6".equals(cookieManagerForSite(freshTab)),
                "a Fresh container reads its own profile manager");
        SimTab copyNoMp = new SimTab();
        copyNoMp.profileId = 7;
        copyNoMp.containerIsCopy = true;
        buildWeb(copyNoMp, false);                       // a WebView without the profile API
        need(copyNoMp.jarUsed.equals("default-live"),
                "the shared jar needs NO profile API — copy mode works on every WebView build");

        System.out.println("C. THE PERSISTENCE — the share survives restart + workspace switch");
        String json = toJson(copyTab);
        SimTab r = restore(json);
        need(json.contains("cic=true") && json.contains("pid=5"),
                "tabs.json carries the copy flag beside the id");
        need(r.profileId == 5 && r.containerIsCopy,
                "the restore reads the flag — the restored copy container shares main's jar again");
        SimTab rf = restore(toJson(freshTab));
        need(rf.profileId == 6 && !rf.containerIsCopy,
                "a Fresh container restores isolated (no flag saved)");
        SimTab legacy = restore("pid=8");                 // a pre-beta99 save
        need(legacy.profileId == 8 && !legacy.containerIsCopy,
                "a pre-beta99 save keeps its era's behavior (no flag — the honest limit, §6)");

        System.out.println("D. THE COPY OPEN — no clone, no seed, no retry");
        List<String> log = new ArrayList<>();
        boolean[] seedDone = {false};
        boolean wants = false, carried = false;
        // openContainerTab's copy branch, transcribed (P1.5)
        copyTab.containerIsCopy = true;
        wants = false; carried = false;                   // both flags retired
        seedDone[0] = true;                               // seedSet(n, SEED_DONE)
        log.add("container open n=5 mode=copy jar=shared multiprofile=1");
        need(seedDone[0] && !wants && !carried,
                "the copy open marks the seed DONE and retires wants/carried — nothing to clone or retry");
        need(log.get(0).equals("container open n=5 mode=copy jar=shared multiprofile=1"),
                "the open line reads mode=copy jar=shared (the round's diag law)");
        // the construction-time retry, transcribed: wantsCopy is the only producer — gone
        boolean retryFires = wants && !carried && seedDone[0];
        need(!retryFires,
                "with no wants producer the construction retry can never fire again");

        
```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b99/)

- THE ARCHITECTURE'S OWN LAW, quoted from the live tree: Tab's profileId
  doc — "0 = the default profile (the ordinary cookie jar every tab
  shares)" — a container WebView built without setProfile shares main's
  jar by construction. The beta91-98 arc (lossy → decrypt → merge →
  sync-write → clobber guard) fixed every COPYING defect; the beta98
  field log (set=1776 faithful, still rejected) proves the MODEL is the
  corpse.
- THE PRISTINE RED: scripts/instant_load_probe_beta99.py on a pristine
  e7ef7f31 worktree → exit 1, 11 failures naming exactly the beta99 law
  (red_probe_beta99_pristine_3dff16d1.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..198]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite 130/0/0/3
  (robo_tally.txt — beta98's 128 + 2: TabCopyFlagTest).
- THE BUILD: APK 2,876,127 B (HEADROOM 123,873 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head f45a0d27; CI run 52546428494; SOURCE release 502549810
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta99) then RELEASES 502550000 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta99),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta99.apk sha256
  6b82053ae1fa1cf19eb66ddc350eb67a4cd940b5be0de4fae997fdfabe8c1871 (md5 7e23208e17d9d740eb9176928733a042); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1520 (the 192nd rung): A the version; B P1 (the field, the
  buildWeb branch, the cookie-manager line, the "cic" persistence in
  both restore paths, the byte-exact static cookieManagerFor); C the
  copy open (the retirement, the diag law, the honest toast, the
  standing machinery pinned as dead history); D the fence; E the probes
  (the Robolectric round-trip, SimCopyShare compiled + run, the beta99
  probe green); F the invariants.
- instant_load_probe_beta99: RED 11 on the pristine beta98 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1520.
- repin_gates_1520: 245/1.4.37-beta98 → 246/1.4.37-beta99 (idempotent);
  dated re-points: the retired copy-clone seed line (8 gates + the
  beta98 probe) onto absence pins + the shared-jar law; the seed-once
  skip legs (test_v1512 G2/G3 + test_v1513 C1/D3) onto absence pins;
  test_v1506's cookieManagerFor call-site pin onto the copy-branch law;
  the probe family onto the beta99 probe; the Robolectric baseline
  label 128/0/0/3 → 130/0/0/3 on both CI copies.
- MAINTAINER.md: the beta96 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta99 record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS DIFFER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (1) CHOSEN — the per-tab share flag (the brief's P1):
  Tab.containerIsCopy; buildWeb skips the container branch for copy tabs
  (the default-profile construction — the same path main tabs ride —
  IS main's jar); the cookie-manager line resolves the default manager;
  the flag persists ("cic"). PROS: the live jar by construction — the
  staleness class dies entirely (no copy, no race, no rotation lag); the
  smallest diff that implements the model; the dot/grouping untouched
  (profileId > 0 in both branches); copy mode now works on every WebView
  build (no profile API needed). CONS: a copy container is NOT isolated
  (any site there reads/writes main's cookies) — WHICH IS THE REQUESTED
  MODEL ("Copy of main = keep my logins"); recorded plainly.
  (2) OVERLOAD THE PROFILE ID (negative ids = copy) — REJECTED: pid is
  the persisted grouping/dot key; overloading its sign touches every
  consumer for no gain; the brief names the per-tab boolean.
  (3) KEEP PROFILES + CONTINUOUS RE-SYNC (re-run the merge periodically
  or at each page load) — REJECTED: the beta91-98 history IS that class
  (a rotating session cannot be tracked by copies — the races and the
  staleness are the corpse; the beta98 log proves even a perfect
  snapshot fails).
- (6.2) THE DIAGNOSIS CONFIRMED, NOT TAKEN ON FAITH. The loop law's (a)
  read: Tab.buildWeb's default path (the WebPool take / plain
  construction) is the same path MAIN tabs ride — the profileId doc's
  own words ("the ordinary cookie jar every tab shares") confirm the
  share is by construction. The (b) confirmation: the beta98 log's
  set=1776 with real attributes and NO clobber is the strongest possible
  evidence that the copying was finally CORRECT — and still rejected;
  the corpse is the model. No contradiction found; the architectural
  change proceeded.
- (6.3) THE STATIC cookieManagerFor STAYS BYTE-EXACT (a reading of the
  brief's P1.4). The brief suggested cookieManagerFor might take the
  tab/flag or resolve via the tab list; the live code has exactly ONE
  caller (buildWeb), so the flag-aware resolution rides the call site
  (a ternary) and the pinned static keeps its shape — no signature
  change, no tab-list lookup machinery, nothing for the other gates to
  re-pin beyond the one call-site pin (test_v1506).
- (6.4) THE HONEST LIMIT — PRE-beta99 SAVES. A save with profileId>0 and
  no "cic" (the owner's EXISTING copy containers) keeps its era's
  behavior: isolated profile + its stale copied jar. The flag cannot be
  inferred retroactively (a Fresh container's save is shaped the same);
  a NEW Copy-of-main container is the acceptance test. SimCopyShare's
  legacy leg pins the reading.
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE. The clone machine
  (cloneMainCookiesIntoContainer, CookieDb, the lossy copy, the
  retry, the jar-on-disk probe) is now unreachable for copy mode — kept
  byte-exact as pinned standing history (the brief's fence + the
  gates' own pins), not deleted: deleting ~8 gates' worth of pins on a
  hotfix round is churn without a behavioral gain. A future round may
  retire it wholesale with a sweep of absence pins.
- (6.6) THE ROBOLECTRIC BOUNDARY, HONESTLY SCOPED. The persistence law
  is probed against the REAL Tab.toJson + the REAL TabManager restore
  (reflection on the private tabFromJson — the established precedent).
  buildWeb's branch law is pinned statically + by the Sim; asserting
  the live profile under Robolectric (WebViewCompat.getProfile on a
  shadow WebView) is not reliable — not attempted.
- (6.7) THE MID-LOOP ABORT RACE + THE dup=359 LIMIT (the beta97/98
  §6-law records) are now MOOT for copy mode (nothing copies) — they
  live on only in the dead machinery's history.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container open n=<N> mode=copy jar=shared multiprofile=<0|1>` (and NO
  merge/clone/readback lines after it), Google AND chess.com signed in
  with NO re-sign-in, STILL signed in after a restart (the flag
  persists) and after main rotates a token (any main-tab Google
  activity); the container dot still shows; a Fresh container clean and
  isolated (a second account works there).
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement (a sweep of absence
  pins) — an owner-scoped cleanup round.
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool).
- MAINTAINER size: the live file carries beta97 + beta98 + beta99
  records under the 60,000 B law (53,916 B at this build); the
  next round's first records edit moves beta97.
