# HANDBACK — v1.4.37-beta98 (Round 4 HOTFIX 7: THE CLOBBER GUARD — the carried jar is sealed)

versionCode 245 / "1.4.37-beta98" on wip/v1437 (main UNMOVED). Base = the
beta97 head 607adeb2. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands disagree
with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE SEED LAW RESTORED (the root cause): `seedOk = !held && !"threw".equals(v2)` — any completed copy (merge carried, fallback, even 0 cookies — the beta91 law) resolves the seed DONE; only a throw fails | DONE + probes; the device RED→GREEN is the owner's run | git archaeology (beta91's "ok"-only line + beta95/96's carried verdicts never updating it); SimRetryGuard leg A reproduces the corpse (the carried merge resolved FAILED → the retry fired over it), leg B the law |
| P1 THE CARRIED BRANCH SEALS THE JAR (seed DONE + wants retired + containerCarried set) | DONE | test_v1519 B2/B3; SimRetryGuard leg B |
| P1 the construction-time retry guard skips a carried container; retryContainerManagerClone's HEAD no-ops for carried/DONE | DONE + the Robolectric probe | ContainerCookieJarTest `theRetry_neverRuns_overACarriedOrSeededJar` (18/18: the carried no-op, the DONE no-op, AND the CONTROL — the retry still runs for the probe-failed class) |
| P1 the retry's LEGITIMATE class lives (the open-time probe failed → seed FAILED, no merge ran, empty jar) | KEPT | the control leg of the Robolectric probe + SimRetryGuard leg C |
| P2 the readback reads via=merge with set>0 when the merge carried; NO clone=manager line may follow | DONE by construction | the seed law + the two guards make the retry unreachable for a carried jar (test_v1519 B5/B7/C2) |
| P3 SECONDARY readValues dup=359 | NOT changed (not proven to mis-carry; the attribution limit — §6.5) | §6.5 |
| FINAL GATE test_v1519 | GREEN, wired after test_v1518 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta97 review → this round)

| Reported (the owner's beta97 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `merge rows=2104 set=1781 … verdict=merge`, then `clone=manager cookies=444 … retry=1`, readback `via=retry` | CONFIRMED + FIXED; the device RED→GREEN is the owner's run | The chain read in the live code: the seedOk line accepted only "ok" (a carried merge → seed FAILED) → the retry guard passed → copyCookiesToJar (guessed attributes) over the 1781 faithful cookies. The beta97 merge itself was CORRECT (set=1781 read-back-verified) — the clobber was the legacy retry. |
| Google/chess see mangled duplicate cookies ("problem with cookies" / "logged out") | FIXED by design | the retry never runs over a carried jar; the merge's faithful cookies are the ONLY carryover when it carries |
| the merge must be the ONLY carryover when it carries | CONFIRMED | CookieDb UNTOUCHED (test_v1519 D3); the lossy copy is the merge's open-time fallback ONLY (C3) |
| Fresh stays clean / the seed-once machine / the bounded await / the mid-flow ban / the beta93 fix | KEPT | test_v1519 B8/C4-C6/D2 |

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

### 3.0c STANDING — the beta97 merge engine, UNTOUCHED this round (CookieDb.java: the class law + the value reads + the sync write)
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

### 3.1 P1 — the containerCarried set + its reader (BrowserActivity.java)
```java
    // v1.4.37-beta98 (P1) — the containers whose Copy-of-main jar the MERGE
    // carried (set>0, not aborted): the sealed jar that must never be
    // written over — the construction-time retry's guard and the retry's
    // own head both check it. Cleared wherever the wants flag clears
    // (a Fresh open resets the container's jar).
    protected final java.util.HashSet<Integer> containerCarried =
            new java.util.HashSet<>();

    /** true once this container's jar was carried by the merge (sealed). */
    protected boolean containerCarried(int n) {
        synchronized (containerCarried) { return containerCarried.contains(n); }
```

### 3.2 P1 — THE CARRIED JAR IS SEALED (the clone thread's carried branch)
```java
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
```

### 3.3 P1 — the seed law restored (the root cause; the beta91 law)
```java
                // v1.4.37-beta91 (P6) — the seed resolves HERE: SUCCESS
                // (even a 0-cookie copy — the jar is seeded; the verdict
                // line carries the honest count) marks DONE + counts the
                // latch (the load doors' bounded wait ends); a throw marks
                // FAILED (the construction-time retry owns the next try).
                // v1.4.37-beta98 (P1) — the law RESTORED: beta95/96 gave
                // the carried verdicts their own words ("merge",
                // "fallback-lossy") but this line still accepted only
                // "ok" — a CARRIED merge resolved the seed FAILED and the
                // construction-time lossy retry fired over it. Any
                // completed copy seeds DONE; only a throw fails.
                boolean seedOk = !held && !"threw".equals(v2);
```

### 3.4 P1 — the construction-time retry guard (the retry may only fire for a container whose merge did NOT carry and whose seed is not DONE)
```java
                // v1.4.37-beta98 (P1) — THE CLOBBER GUARD: the retry may
                // only fire for a container whose merge did NOT carry and
                // whose seed is not DONE (a carried jar is sealed — the
                // beta97 lossy retry over 1781 faithful cookies is dead).
                if (wantsCopy && seedState(t.profileId) == SEED_FAILED
                        && !containerCarried(t.profileId)) {
                    try { retryContainerManagerClone(t.profileId); } catch (Throwable ignored) {}
```

### 3.5 P1 — retryContainerManagerClone's HEAD no-op (never over a carried jar)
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

### 3.6 P1 — a Fresh open lifts the carried seal (the fresh clear wipes the jar)
```java
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
                // v1.4.37-beta98 (P1) — a Fresh open resets the jar: the
                // carried seal lifts with it (the fresh clear wipes the jar).
                synchronized (containerCarried) { containerCarried.remove(n); }
```

### 3.7 STANDING — the open-time wiring: the merge first, the lossy fallback when the merge is not carried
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

### 3.8 STANDING — the readback diag (via=<merge|lossy|retry> rides the seed's lane)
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

### 3.9 STANDING — createContainerWeb (Tab.java): the profile registers BEFORE the WebView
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

### 3.10 The probes — the Robolectric clobber guard (carried no-op + DONE no-op + the CONTROL)
```java
    /** v1.4.37-beta98 (P1) — THE CLOBBER GUARD: the construction-time
     *  retry must NEVER run over a carried jar or a DONE seed (the beta97
     *  corpse: the seedOk line accepted only "ok", so a CARRIED merge
     *  resolved the seed FAILED and the lossy retry wrote 444
     *  guessed-attribute cookies over the merge's 1781 faithful ones —
     *  the readback read via=retry). The retry's own legitimate class —
     *  a seed that FAILED at the OPEN-TIME PROBE (the manager
     *  materializes only after a WebView attaches) — still runs (the
     *  control leg proves the no-op is the flag's doing, never a dead
     *  method). */
    @Test
    public void theRetry_neverRuns_overACarriedOrSeededJar() {
        synchronized (a.containerCarried) { a.containerCarried.add(7); }
        a.seedSet(7, BrowserActivity.SEED_FAILED);   // carried wins even over a FAILED seed
        synchronized (a.containerCookieInject) { a.containerCookieInject.remove(7); }
        a.retryContainerManagerClone(7);
        synchronized (a.containerCookieInject) {
            assertFalse("a carried jar is sealed — the retry no-ops "
                    + "(no fallback arms)", a.containerCookieInject.contains(7));
        }
        synchronized (a.containerCarried) { a.containerCarried.remove(7); }
        a.seedSet(7, BrowserActivity.SEED_DONE);
        a.retryContainerManagerClone(7);
        synchronized (a.containerCookieInject) {
            assertFalse("a DONE seed never gets the retry either",
                    a.containerCookieInject.contains(7));
        }
        // the CONTROL: a legitimately-FAILED container (the open-time
        // probe failed — the retry's own class) still arms the honest
        // document.cookie fallback under Robolectric (no profile was ever
        // created, so the manager resolves null)
        a.seedSet(8, BrowserActivity.SEED_FAILED);
        synchronized (a.containerCookieInject) { a.containerCookieInject.remove(8); }
        a.retryContainerManagerClone(8);
        synchronized (a.containerCookieInject) {
            assertTrue("the retry still runs for its own class (the probe failed)",
                    a.containerCookieInject.contains(8));
        }
```

### 3.11 The transcribed state machine (SimRetryGuard.java — the verdict/seed/retry machine)
```java
    // ---- the state machine, transcribed from BrowserActivity ----------
    static final int NONE = 0, PENDING = 1, DONE = 2, FAILED = 3;

    static final class Machine {
        final boolean beta97Law;          // the corpse's seedOk line vs the law
        final HashSet<Integer> wants = new HashSet<>();
        final HashSet<Integer> carried = new HashSet<>();
        final List<String> jar = new ArrayList<>();   // the container's jar lines
        int seed = NONE;
        String readbackLane = "-";

        Machine(boolean beta97Law) { this.beta97Law = beta97Law; }

        /** the open-time clone thread's copy block (the verdict machine). */
        String openTimeClone(boolean probeResolved, boolean mergeCarries, boolean copyThrows) {
            if (!probeResolved) {
                // cloneMainCookiesIntoContainer's dst==null path
                if (seed == PENDING) seed = FAILED;
                return "no-profile-cookie-manager";
            }
            String verdict = "ok";
            boolean held = false;
            if (mergeCarries) {
                verdict = "merge";
                jar.add("faithful __Secure-1PSID=…; Secure; HttpOnly; SameSite=None (merge)");
                if (!beta97Law) {
                    // v1.4.37-beta98 (P1) — the carried branch seals the jar
                    seed = DONE;
                    wants.clear();
                    carried.add(1);
                }
            } else if (copyThrows) {
                verdict = "threw";
            } else {
                verdict = "fallback-lossy";
            }
            // the seed resolution (the beta97 corpse line vs the beta98 law)
            boolean seedOk = beta97Law
                    ? "ok".equals(verdict) && !held
                    : !held && !"threw".equals(verdict);
            if (seedOk) seed = DONE;
            else if (seed == PENDING) seed = FAILED;
            return verdict;
        }

        /** the construction-time retry block's guard. */
        boolean constructionGuardFires() {
            boolean wantsCopy = wants.remove(1);   // one-shot, like the live remove
            return wantsCopy && seed == FAILED && !carried.contains(1);
        }

        /** retryContainerManagerClone: the head no-op + the lossy body. */
        void retry(boolean managerResolves) {
            if (!beta97Law && (carried.contains(1) || seed == DONE)) return;  // the head no-op
            if (managerResolves) {
                jar.add("guessed  name=value; Domain=<base>; SameSite=None; Secure (lossy retry)");
                if (seed == FAILED) seed = DONE;
                readbackLane = "retry";
            }
        }
    }

```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b98/)

- THE ROOT CAUSE'S OWN ARCHAEOLOGY: beta91 introduced `seedOk =
  "ok".equals(v2) && !navDone` with a lossy-only clone (verdict stayed
  "ok" on success); beta95 introduced the carried verdict "decrypt",
  beta96 renamed it "merge" and added "fallback-lossy" — the seedOk line
  was never updated (git show at each tag, quoted in MAINTAINER's beta98
  record).
- THE PRISTINE RED: scripts/instant_load_probe_beta98.py on a pristine
  607adeb2 worktree → exit 1, 9 failures naming exactly the beta98 law
  (red_probe_beta98_pristine_607adeb2.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..197]
  ALL GREEN — ladder_final.txt), the Robolectric suite 128/0/0/3
  (robo_tally.txt — beta97's 127 + 1: ContainerCookieJarTest 17 -> 18,
  the clobber-guard probe with its control leg).
- THE BUILD: APK 2,892,563 B (HEADROOM 107,437 B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head 3dff16d1; CI run 52528587687; SOURCE release 502415127
  (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta98) then RELEASES 502415323 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta98),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta98.apk sha256
  2acc1b17bb85b15b1c5ccccc5db64c9ad6ee50cf5a320de1c90f77cf9b419e44 (md5 198de0989311080012d4bcea0d9ffee7); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1519 (the 191st rung): A the version; B P1 (the seed law, the
  seal, the containerCarried set, the construction guard, the retry head,
  the fresh lift, the retry verdict line's shape); C the diag + the fence
  (the merge line, the readback lane, the mid-flow ban, the seed line
  byte-exact, the seed-once machine); D the retirements + the beta93 fix
  + the merge untouched; E the probes (the Robolectric clobber guard,
  SimRetryGuard compiled + run, the beta98 probe green); F the
  invariants.
- instant_load_probe_beta98: RED 9 on the pristine beta97 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1519.
- repin_gates_1519: 244/1.4.37-beta97 → 245/1.4.37-beta98 (idempotent);
  dated re-points: test_v1516's seedOk pin onto the restored law; the
  four gates' retry-guard pins (test_v1515 E3, test_v1516 E3, test_v1517
  D3, test_v1518 D3) onto the carried-guarded shape; the probe family
  onto the beta98 probe; the Robolectric baseline label 127/0/0/3 ->
  128/0/0/3 on both CI copies; and THE KEYWORD WART RETIRED — the three
  era-record F5 pins (test_v1515, test_v1516, test_v1517) re-pointed onto
  TITLE-ANCHORED splits (THE BETA9x ROUND RECORD) so a future sweep's
  blind version flip can never move a historical split anchor onto the
  newest record again (the beta97 round's loop catch, now law).
- MAINTAINER.md: the beta95 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta98 record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS DIFFER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (1) CHOSEN — fix the seed law (the ROOT CAUSE) + seal the carried
  branch + guard the retry (the two-layer belt-and-braces the brief
  asked for): seedOk accepts every completed copy (only a throw fails);
  the carried branch sets DONE + retires wants + sets the carried flag;
  the construction guard and the retry's own head both check carried /
  DONE. PROS: the root cause dies (the carried merge resolves DONE —
  the retry's guard never passes); the brief's P1.1/P1.2/P1.3 ride
  verbatim; the retry keeps its legitimate class; the diff is five
  small regions, all in BrowserActivity (CookieDb untouched). CONS:
  three new moving parts (the flag, the guard clause, the head no-op) —
  each pinned by its own gate section + the Robolectric probe.
  (2) REMOVE the construction-time retry call outright (the brief's
  stated preference) — REJECTED ON THE EVIDENCE: the parenthetical
  justification ("the merge's own open-time fallback already covers the
  not-carried case") is wrong for the retry's own device class — when
  the OPEN-TIME PROBE fails (dst == null), cloneMainCookiesIntoContainer
  returns BEFORE the fallback ever runs (the fallback lives inside the
  dst != null branch); the retry is the ONLY leg there (the beta40/91
  ordering law: the manager materializes only after a WebView
  attaches). Removal regresses that class to NO seed at all — logins
  silently stop carrying. See §6.2.
  (3) UPGRADE the retry to run the merge (CookieDb.copyInto) instead of
  the lossy copy — DEFERRED: every leg would carry faithful cookies,
  but it rewrites the retry's whole thread body + its pinned diag lines
  on a hotfix round; the probe-failed class is rare; the ONE-beta law.
  Roadmapped in §7.
- (6.2) THE BRIEF'S PREMISE, REFUTED WITH THE LIVE CODE (the
  critical-review law). The brief: "Prefer removing the construction-time
  lossy retry call outright (the merge's own open-time fallback already
  covers the not-carried case)". The live code: `if (dst == null) { …
  seedSet(n, SEED_FAILED); seedCountdown(n); … return; }` — the
  open-time clone RETURNS at the failed probe; the fallback runs only
  inside the dst != null branch's not-carried else. A container whose
  probe failed has NO fallback, NO merge — the retry is its only leg.
  The fix keeps the retry for exactly that class (its seed legitimately
  FAILED) and seals everything else.
- (6.3) THE ROOT CAUSE IS THE SEED LINE, NOT THE RETRY'S EXISTENCE. The
  retry's guard (wants && FAILED) was always correct — it fired because
  the seed line LIED (a carried merge reported FAILURE). Deleting the
  retry (candidate 2) would have hidden the lie and regressed the
  ordering-law class; fixing the lie (candidate 1) kills the clobber at
  its source and keeps every legitimate leg working. The two guards are
  belt-and-braces over the fixed line, as the brief's P1.2/P1.3 asked.
- (6.4) THE KEYWORD WART RETIRED (this round's sweep change). The
  beta97 round's loop catch: the sweep's blind `old_name + '")'` flip
  moved era-record F5 split anchors onto the NEWEST record, which then
  had to happen to carry the OLD keyword. The beta98 sweep re-points
  the three era pins (test_v1515/1516/1517 F5) onto TITLE-ANCHORED
  splits ("THE BETA9x ROUND RECORD") — stable under any future version
  flip.
- (6.5) THE SECONDARY (readValues' dup=359): NOT changed — the brief's
  own law ("Do not change this unless you prove it mis-carries a
  cookie"). The collision needs a host-only and a domain cookie sharing
  bare(host)|name; Chromium's getCookie answer ("SID=a; SID=b") cannot
  be attributed to either row (the public API carries no per-cookie
  identity), so re-keying by host_key cannot fix what the answer cannot
  name. dup=N names it on the device; values usually identical; NOT
  proven to mis-carry. The honest record, not a blind change.
- (6.6) THE MID-LOOP ABORT RACE (the beta97 §6.8 law rides): the Abort
  checks every 32 rows inside the filter loop — a nav-commit detected
  mid-loop still writes the rows already filtered. Pre-existing, named,
  kept per the fence law; the clean fix is one held-check before the
  writes (roadmapped).
- (6.7) THE CONTROL LAW. The Robolectric probe's third leg (the
  legitimately-FAILED container still arms the fallback through the
  retry) proves the no-op legs are the flag's doing — never a dead
  method. Never green-vacuous.
- (6.8) THE OWNER'S EXISTING CONTAINER IS NOT REPAIRED (the beta96
  §6.1 law rides): the seed-once jar-on-disk skip stays — the
  acceptance test is a NEW Copy-of-main container.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container merge rows=<N> set=<M> … verdict=merge` with M > 0, then
  `container mode=copy cookies=<M> … verdict=merge`, the readback
  `google=<N> accounts=<N> chess=<N> via=merge`, and NO "container
  clone=manager … retry=1" line after it; Google AND chess.com signed
  in with no re-sign-in, still signed in after a restart; a Fresh
  container clean. via=retry can now only name a container whose
  open-time probe failed (no merge ran).
- THE RETRY'S FAITHFUL UPGRADE (candidate 3, a future round): the
  construction-time retry could run CookieDb.copyInto instead of the
  lossy copy — every leg faithful.
- THE MID-LOOP ABORT RACE (§6.6): one held-check before the writes.
- THE STABLE v1.4.37 ROUND after the owner's read (main moves only
  there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool).
- MAINTAINER size: the live file carries beta96 + beta97 + beta98
  records under the 60,000 B law (52,975 B at this build); the
  next round's first records edit moves beta96.
