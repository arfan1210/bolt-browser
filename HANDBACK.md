# HANDBACK.md — v1.4.37-beta92 (Round 4 HOTFIX — THE __Secure- DOMAIN-SCOPE FIX + THE JAR-ON-DISK PROBE HARDENING + THE HANDBACK §3 REPAIR — the brain's review channel)

THE ROUND (the brain's beta91 review of 2026-12-28, GitHub CI LIVE, Round 4
hotfix — ONE user-visible bug: the container cookie scope; base beta91
vc238 = the head b22759c021). THE LOOP LAW ran its full course; what its
reviews caught and fixed is listed in §6 (a silent fix is a lost lesson).
§3 is REAL anchor-sliced code again (the beta91 edition shipped twenty
UNFILLED slice placeholders — every S_ token rode the file literally,
because the builder's substitution loop only ever applied the TRAIL
keys; scripts/build_handback_beta92.py substitutes every key and
REFUSES to write while any placeholder or a malformed fence survives).

## (1) THE STATE / IDs

- versionCode 239 / "1.4.37-beta92" — THE TWELFTH GITHUB-BUILT BETA.
  THE GREEN RUN 52301343773 at the tag v1.4.37-beta92 = the head
  a70ac74c: cert pins FIRST (the keystore file hash 0eadc7c2...edec3948 +
  the keytool cert BC:D5:7E:B4...:8A:E4 + the apksigner cert on the
  final APK), GATE SLICE [1..191] ALL GREEN (rung #185 =
  test_v1513, wired after test_v1512; the run_gates extraction count),
  ROBOLECTRIC TALLY 113/0/0/3 (the 98-test baseline + the 15 new
  behaviour probes of ContainerCookieJarTest), the live-version guard,
  the secret gate CLEAN.
- THE PUBLISH: SOURCE 500905196 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta92) then RELEASES
  500905245 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta92) — the order held, prerelease=true
  BOTH, draft=false BOTH; the asset Bolt-v1.4.37-beta92.apk, 2,876,047
  B, sha256 cb3b6fa0d0235da2be3fe443cfe7ebe4cf1fbb9be62aafd324bc327eb296bfd5 IDENTICAL on both repos' download-backs (zai's
  independent anonymous download-backs, md5 983dfe1b... = the runner's
  own) and the signer cert PINNED on the downloaded-back APK (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT; aapt2: versionCode 239 / versionName 1.4.37-beta92); the CI
  gate slice [1..191] ALL GREEN + the Robolectric tally
  113/0/0/3 are the run's own lines (the repo-verifiable trail:
  scripts/v1437b92/ci_run_52301343773_trail.txt); /latest keeps v1.4.36
  (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398; the releases
  repo's own c87a9d2a). ZERO corpse runs this round — ONE green run at
  the tag.
- THE LOCAL EVIDENCE: the local assembleRelease APK 2,876,047 B
  (headroom 123,953 B under the 3,000,000 B law; the hard
  6,000,000 B cap PASS) — the SAME byte count as beta91 by a
  ZIP-ALIGNMENT COINCIDENCE, verified entry by entry against the
  published beta91 asset: classes.dex GREW +891 B compressed (the
  manifest + the two baseline profiles +1 each) and the entry padding
  absorbed it (the central directory starts at the identical offset
  2,832,244 in both APKs; sha256 ed67c6fe388f7037... — a DIFFERENT
  artifact); the signer cert PINNED on the local artifact too; the
  FULL ladder 191/191 ALL GREEN + ROBOLECTRIC 113/0/0/3 on the final
  tree; the keystore file SHA-256 0eadc7c2...edec3948 EXACT; the
  LEGACY store password opens the store (the rotated offline
  Bolt-Keystore-Password.txt value FAILS keytool — verified again this
  round, the standing open question). THE PRISTINE BASELINE: the full
  ladder on the untouched beta91 tree read 190/190 (185 green in the
  first pass + 5 that need the Gradle dependency cache: the zxing /
  commonmark jar-reachability class a fresh sandbox always pays).
- THE CHAIN on wip/v1437: b22759c0 (the beta91 P3 base) -> 314ebc6e
  (P1+P2: the code + the behaviour probes) -> 74bc37ff (the P1 comment
  precision + the P3 handback) -> the final gate (rung #185 + the probe + the sweep
  + the version + the CHANGELOG + the records = a70ac74c, the tag's
  head) -> THE GREEN RUN 52301343773 -> this records commit (the publish
  IDs + the trail above) — which follows the tag, as every round's does.

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENTS (two, both on the PRISTINE beta91 worktree — the
  head b22759c021; the transcript scripts/v1437b92/
  red_container_cookie_probe_beta92.txt, the counts from the
  transcript, never prose):
  (a) instant_load_probe_beta92.py — the static instrument: RED (16
      fails on a CLEAN beta91 checkout — a second worktree with an empty
      git status; 15 when the untracked RED-variant test file rides the
      worktree, because the probe's "the probes ride the tree" leg then
      reads ok) / GREEN on this tree.
  (b) ContainerCookieJarTest — the BEHAVIOUR instrument: the same
      Robolectric class, run against the beta91 CODE — 5 of 13 tests
      RED: "the __Secure-1PSID family is written ONCE ... but was:<2>"
      (the beta91 loop wrote the __Secure- family HOST-ONLY, twice);
      "the Domain-scoped __Secure- copy reaches the SIBLING subdomain"
      (it never did — the owner's symptom, reproduced); "a first-ever
      copy-open of a NEW id seeds: only the registry may resolve a dir"
      (the beta91 probe answered TRUE behind a guessed path);
      "registeredJarWithRows_answersTrue" + the suffixed-root test (the
      beta91 probe could NEVER find a real Chromium layout). On this
      tree: 15/15 GREEN.
- THE ROOT-CAUSE MAPS:
  (a) THE __Secure- SCOPE (P1): the live branch read
      `if (hostPrefix || securePrefix)` at BrowserActivity 11148 (the
      beta91 head) — every __Secure- copy host-only. __Host- REQUIRES
      host-only (Secure + Path=/ + no Domain); __Secure- requires only
      Secure. Google's __Secure-1PSID / 3PSID / 1PAPISID / 3PAPISID are
      Domain=.google.com; a host-only copy reaches one host only. THE
      TREE'S OWN OLDER RULE already had it right: expireCookies (the
      v1.3.52 machinery) splits `secureOnly` (__Secure- OR __Host-) from
      `hostOnly` (__Host- only) — the beta91 copy loop diverged from the
      repo's own law. The fix = `if (hostPrefix)`; __Secure- rides the
      EXISTING Domain=<base> leg (its Secure satisfies the prefix).
  (b) THE JAR-ON-DISK PROBE (P2): from Chromium's own source (the
      android_webview module, read at main and at the M119/M126 release
      tags): AwBrowserContextStore::CreateNewContext names a non-default
      profile's data dir `StrCat({"Profile ", NumberToString(number)})`
      — an auto-incremented creation-order counter (profile.counter,
      numbers never reused), NOT the profile name — and records name ->
      dir in the WebView registry file `<data dir>/pref_store` (the
      JsonPrefStore path since M115) under the list pref `profile.list`
      ([{"name": ..., "path": "Profile <n>"}]; entry keys "name"/"path");
      the jar is `Profile <n>/Cookies` (CookieManager::GetCookieStorePath).
      The beta91 probe guessed `bolt-container-N` under the root and
      under `Profiles/` — no Chromium layout ever looked like that, so
      the cross-restart clobber guard silently never armed (the brief's
      suspicion CONFIRMED, and stronger: the dir is NOT derivable from
      the id at all — the number is a counter). The probe's second
      defect, which the brief did not name: `file.length() > 0` never
      proved a non-empty jar — Chromium's cookie backend creates the
      Cookies SQLite file (schema and all) for a ZERO-cookie jar, so a
      Fresh container leaves a multi-KB file (AN INFERENCE this round, by
      honest label: the backend's table-init source was not fetched — the
      verified legs are SQLite's own behaviour, which the Robolectric
      fixture exercises: a zero-row schema-only file is multi-KB); fixing
      the path alone would therefore have risked the exact false positive
      the brief forbids (skipping a needed first seed). The probe now reads the registry ONLY, refuses any path
      that is not exactly "Profile <digits>" (a Default, an absolute or a
      traversing path never resolves), counts ROWS of the cookies table
      READ-ONLY, and answers FALSE on any doubt. The in-process seed-once
      leg stays the primary guard either way.
  (c) THE HANDBACK §3 PLACEHOLDERS (P3): build_handback_beta91.py's
      final loop iterated TRAIL only; the twenty S_* slices it had just
      computed were never substituted, and each fence closed on the
      placeholder line.
- THE SWEEP: repin_gates_1513 — the 238/beta91 -> 239/beta92 re-point,
  idempotent (the second run repins 0); the F-run family (test_v1512's
  own run + the nine members re-pointed at beta91) moves onto the beta92
  probe (the beta91 probe RETIRES behind it, the file stays as history);
  the dated re-points: test_v1512's G13 onto the beta92 scope law (the
  old pin had gone GREEN-VACUOUS — see §6).
- THE REVIEWS: the loop's passes over the code, the probes, the sweep,
  the records and the brief; the catches ride §6. The fresh full ladder
  re-ran on the final tree before the push.

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### BrowserActivity — THE SHARED COPY LOOP: the law (the doc block) (P1)
```java
    /** v1.4.37-beta40 (P6) / beta85 — THE SHARED COPY LOOP: copies cookies for
     *  the pre-collected [hosts] set from the default CookieManager into [dst],
     *  preserving Secure and Path=/ attributes required by Chromium for
     *  __Secure- and __Host- cookies (e.g. Google Sign-In sessions).
     *  v1.4.37-beta91 (P6) — ATTRIBUTE FIDELITY (the brief's leg 4;
     *  getCookieInfo is NOT public, so this is the best-effort law — the
     *  copy is a session-only bootstrap either way: the server re-issues
     *  proper cookies at first load and SEED-ONCE protects them):
     *  - __Host- names → host-only + Secure + Path=/ (a __Host- cookie
     *    REQUIRES exactly that triple — a Domain attribute would make
     *    Chromium DROP it, which is how the old blanket copy lost the
     *    Google GAPS cookies);
     *  - v1.4.37-beta92 (P1) — THE __Secure- DOMAIN-SCOPE FIX: __Secure-
     *    names are NO LONGER host-only (beta91 folded them into the
     *    __Host- leg — THE bug that left the Google-login intermittency
     *    alive). __Secure- requires only the Secure attribute; Google's
     *    __Secure-1PSID / __Secure-3PSID / __Secure-1PAPISID /
     *    __Secure-3PAPISID are Domain=.google.com and MUST flow across the
     *    .google.com subdomains (accounts.google.com, www.google.com, the
     *    OAuth legs) — a host-only copy reached ONLY the visited host, so
     *    the cross-subdomain sign-in broke. __Secure- AND ordinary names
     *    now ride the SAME leg:
     *    Domain=<base> + Secure (satisfies the prefix) + Path=/ +
     *    SameSite=None, deduped per (name, base) — the host pass + the base
     *    pass return the same line and the dedup keeps ONE row per family
     *    (the pre-beta91 loop wrote it twice and Chromium stored duplicate
     *    Cookie rows; the __Host- leg needs no dedup: a host-only cookie is
     *    never returned for any other host);
     *  - every copy carries Path=/ + SameSite=None; Secure so the cookie
     *    rides the cross-site OAuth legs (accounts.google.com → the
     *    relying-party callbacks — the owner's login race).
     *  NEVER claims the original Path/Expires (the public getCookie does
     *  not expose them — an honest session-only copy, re-issued by the
     *  server on first load).
     *  v1.4.37-beta92 (P1) — THE ATTR TALLY: the per-leg counts (domain /
     *  host-only) ride a per-THREAD tally so the pinned signature stays
     *  byte-exact (the v1460 + v1512 era pins) and the two clone threads
     *  never cross-contaminate; the callers name them on the proving line
     *  "container copy attrs domain=<N> hostonly=<M>" (counts only). */
```

### BrowserActivity — the copy loop body (P1: only __Host- is host-only; the per-leg tally)
```java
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
                    String cookies = src.getCookie(targetUrl);
                    if (cookies == null || cookies.isEmpty()) continue;
                    for (String c : cookies.split(";")) {
                        String one = c.trim();
                        if (one.isEmpty()) continue;
                        int eq = one.indexOf('=');
                        String name = eq > 0 ? one.substring(0, eq).trim() : "";
                        if (name.isEmpty()) continue;
                        // v1.4.37-beta92 (P1) — ONLY __Host- is host-only (the
                        // spec's triple: Secure + Path=/ + no Domain). __Secure-
                        // rides the Domain=<base> leg below like every ordinary
                        // name — its prefix needs Secure, which that leg writes.
                        boolean hostPrefix = name.startsWith("__Host-");
                        if (hostPrefix) {
                            // host-only + Secure + Path=/ + SameSite=None —
                            // written against THIS host only, never a Domain
                            dst.setCookie(targetUrl,
                                    one + "; Path=/; SameSite=None; Secure");
                            copied++;
                            attrs[1]++;
                        } else {
                            // the domain-cookie leg: Domain=<base>, ONCE per
                            // (name, base) family — never a duplicate row
                            String fam = name + "@" + base;
                            if (!seenDomainCookies.add(fam)) continue;
                            dst.setCookie("https://" + base + "/",
                                    one + "; Domain=" + base
                                            + "; Path=/; SameSite=None; Secure");
                            copied++;
                            attrs[0]++;
                        }
                    }
                }
            } catch (Throwable ignored) {}
        }
```

### BrowserActivity — the per-thread attr tally (P1)
```java
    /** v1.4.37-beta92 (P1) — the copy loop's per-thread attr tally
     *  ([0] = Domain=<base> copies, [1] = host-only copies). A ThreadLocal on
     *  purpose: the clone + the retry run on their OWN threads (concurrent
     *  containers never cross-contaminate) and copyCookiesToJar's signature
     *  stays byte-exact (the v1460 + v1512 era pins). */
    protected final java.lang.ThreadLocal<int[]> containerCopyAttrs =
            java.lang.ThreadLocal.withInitial(() -> new int[2]);

```

### BrowserActivity — the open-time clone thread (the proving lines: once=1 + copy attrs) (P1)
```java
            new Thread(() -> {
                int copied = 0;
                String verdict = "ok";
                String cloneErr = null;
                // v1.4.37-beta91 (P6) — THE MID-FLOW GUARD (the brief's
                // leg 5): once the container's first navigation commits, the
                // jar belongs to the page flow — a clone thread arriving
                // after it is a clobber in flight; it skips the write and
                // names itself (never a silent drop).
                boolean navDone;
                synchronized (containerNavDone) { navDone = containerNavDone.contains(n); }
                if (navDone) {
                    copied = -1;   // the skip marker: nothing was written
                } else {
                    try {
                        copied = copyCookiesToJar(dst, hosts);
                    } catch (Throwable t) {
                        verdict = "threw";
                        cloneErr = t.getClass().getSimpleName();
                    }
                }
                final int n2 = copied;
                // v1.4.37-beta92 (P1) — the per-leg counts for the proving
                // line (this thread's own tally; counts only, never a name)
                final int domN = navDone ? 0 : containerCopyAttrs.get()[0];
                final int hostN = navDone ? 0 : containerCopyAttrs.get()[1];
                final String v2 = navDone ? "ok" : verdict;
                final String e2 = cloneErr;
                // v1.4.37-beta91 (P6) — the seed resolves HERE: SUCCESS
                // (even a 0-cookie copy — the jar is seeded; the verdict
                // line carries the honest count) marks DONE + counts the
                // latch (the load doors' bounded wait ends); a throw marks
                // FAILED (the construction-time retry owns the next try).
                boolean seedOk = "ok".equals(v2) && !navDone;
                if (seedOk) seedSet(n, SEED_DONE);
                else if (seedState(n) == SEED_PENDING) seedSet(n, SEED_FAILED);
                seedCountdown(n);
                ui.post(() -> {
                    try {
                        if (navDone) {
                            com.bolt.browser.util.Diag.log(this, "container seed"
                                    + " skip=nav-committed cookies=" + Math.max(0, n2)
                                    + " hosts=" + hosts.size());
                            return;
                        }
                        com.bolt.browser.util.Diag.log(this, "container mode=copy"
                                + " cookies=" + n2 + " hosts=" + hosts.size()
                                + " isolated=1 verdict=" + v2
                                + (e2 != null ? " err=" + e2 : ""));
                        if (seedOk) {
                            com.bolt.browser.util.Diag.log(this, "container seed once=1"
                                    + " cookies=" + n2 + " hosts=" + hosts.size());
                            // v1.4.37-beta92 (P1) — the proving line: __Host-
                            // copies land host-only, __Secure- + ordinary
                            // names land Domain=<base> (the scope fix's own
                            // counts; a hostonly= that swallows the __Secure-
                            // family names the beta91 corpse)
                            com.bolt.browser.util.Diag.log(this, "container copy attrs"
                                    + " domain=" + Math.max(0, domN)
                                    + " hostonly=" + Math.max(0, hostN));
                        }
                        if (seedOk && n2 > 0) {
                            Fx.toast(this, "Carried " + n2
                                    + " cookies into container " + n);
                        }
                    } catch (Throwable ignored) {}
                });
```

### BrowserActivity — the retry leg's proving line (P1)
```java
                        com.bolt.browser.util.Diag.log(this, "container clone=" + v2
                                + " cookies=" + n2 + " hosts=" + hosts.size()
                                + " httponly=- retry=1"
                                + " attrs=domain+ss"
                                + (e2 != null ? " err=" + e2 : ""));
                        // v1.4.37-beta92 (P1) — the retry leg's own proving
                        // line (same counts, same law as the open-time clone)
                        if ("manager".equals(v2)) {
                            com.bolt.browser.util.Diag.log(this, "container copy attrs"
                                    + " domain=" + Math.max(0, domN)
                                    + " hostonly=" + Math.max(0, hostN));
                        }
                    } catch (Throwable ignored) {}
```

### BrowserActivity — THE ON-DISK JAR PROBE + the registry resolver + the jar state (P2)
```java
    /** v1.4.37-beta91 (P6) — THE ON-DISK JAR PROBE (the skip's second leg):
     *  a container whose Cookies DB already carries cookies on disk holds its
     *  OWN session from a previous process (or a workspace restore) —
     *  seeding over it is the clobber, whatever this process remembers.
     *  Pure file probe (no WebView needed — the open-time manager may not
     *  exist yet, the ordering law).
     *  v1.4.37-beta92 (P2) — THE PROBE HARDENING (beta91's probe could NEVER
     *  fire): Chromium does NOT name a WebView profile's data dir after the
     *  profile. The browser process assigns a NON-DEFAULT profile a
     *  creation-order counter dir — "Profile " + number (numbers never
     *  reused; the default profile is "Default") — and records the
     *  name -> dir mapping in its own registry file, <webview data root>/
     *  pref_store, under the list pref "profile.list":
     *  [{"name": "<profile name>", "path": "Profile <n>"}, ...]. The beta91
     *  candidates (bolt-container-N under the root or under Profiles/) are
     *  not a layout any Chromium ships, so the cross-restart clobber guard
     *  silently never armed. THE LAWS OF THIS PROBE: (1) the dir comes from
     *  the registry ONLY — never guessed, never derived from the id (the
     *  counter is NOT the container number); a path that is not exactly the
     *  upstream shape "Profile <digits>" is refused; (2) "non-empty" means
     *  the cookies TABLE HAS ROWS — file length proves nothing (Chromium
     *  creates the Cookies SQLite file, schema and all, for a ZERO-cookie
     *  jar — a Fresh container leaves a multi-KB file behind); (3) ANY doubt
     *  (no registry, unregistered name, unreadable or foreign DB) answers
     *  FALSE — a false positive would skip a needed first seed (the worse
     *  error), a false negative only re-seeds as beta91 always did. The
     *  in-process seed-once leg stays the primary guard either way.
     *  A declined probe NAMES its reason (the diagnostics-first law):
     *  "container jar probe=<reason>" — a reason word only (no name, no
     *  path, no value): "unreadable" is the one that names a NEW corpse
     *  class (the device's SQLite refusing Chromium's file); "empty" /
     *  "unregistered" / "no-jar" are the honest first-seed cases. */
    protected boolean containerJarOnDisk(int n) {
        String why = "no-registry";
        try {
            java.io.File dataRoot = getFilesDir().getParentFile();
            if (dataRoot == null) return false;
            java.io.File[] roots = dataRoot.listFiles();
            if (roots == null) return false;
            String want = "bolt-container-" + n;
            boolean anyRegistry = false;
            boolean registered = false;
            for (java.io.File root : roots) {
                if (!root.isDirectory()) continue;
                String rn = root.getName();
                // every WebView data root: "app_webview" + any suffixed
                // sibling ("app_webview_<suffix>" — the multi-data-dir law)
                if (!(rn.equals("app_webview") || rn.startsWith("app_webview_"))) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile()) continue;
                anyRegistry = true;
                String rel = containerProfileDirFromRegistry(registry, want);
                if (rel == null) continue;
                registered = true;
                int st = jarCookieState(new java.io.File(new java.io.File(root, rel), "Cookies"));
                if (st == 2) return true;
                why = st == 1 ? "empty" : st == -1 ? "no-jar" : "unreadable";
            }
            why = !anyRegistry ? "no-registry" : !registered ? "unregistered" : why;
        } catch (Throwable ignored) {
            why = "unreadable";
        }
        final String w2 = why;
        try {
            com.bolt.browser.util.Diag.log(this, "container jar probe=" + w2);
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta92 (P2) — Chromium's own name -> dir registry (the
     *  WebView "pref_store" JSON; the list pref "profile.list"). Returns the
     *  profile's data dir RELATIVE to the webview root, or null when the
     *  file is missing/unparsable/too large, the name is absent, or the
     *  recorded path is not exactly the upstream shape "Profile <digits>"
     *  (a "Default", an absolute or a traversing path is refused — this
     *  value addresses a directory, so only the one known shape is
     *  ever trusted). */
    protected static String containerProfileDirFromRegistry(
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

    protected static final java.util.regex.Pattern CONTAINER_PROFILE_DIR =
            java.util.regex.Pattern.compile("Profile [0-9]{1,9}");

    /** v1.4.37-beta92 (P2) — the jar's REAL non-empty test, four states:
     *  2 = the Chromium Cookies SQLite store READS and its "cookies" table
     *  has >= 1 row; 1 = it reads and holds ZERO rows (a Fresh/emptied jar
     *  — a zero-length file is an empty jar too); -1 = the profile is
     *  registered but its Cookies file is missing; 0 = not readable here
     *  (busy, hot-journal, foreign schema or not a database). Opened
     *  READ-ONLY; the file LENGTH is never consulted as evidence (a
     *  schema-only, zero-cookie jar is multi-KB on disk). Only 2 ever
     *  answers the probe TRUE — every doubt lands elsewhere. */
    protected static int jarCookieState(java.io.File jar) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor c = null;
        try {
            if (jar == null || !jar.isFile()) return -1;
            if (jar.length() <= 0) return 1;
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    jar.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            c = db.rawQuery("SELECT COUNT(*) FROM cookies", null);
            if (!c.moveToFirst()) return 1;
            return c.getLong(0) > 0 ? 2 : 1;
        } catch (Throwable ignored) {
            return 0;
        } finally {
            if (c != null) { try { c.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
    }

```

### BrowserActivity — expireCookies' prefix law (the tree's own older rule the copy loop now matches)
```java
                    boolean secureOnly = name.startsWith("__Secure-") || name.startsWith("__Host-");
                    boolean hostOnly = name.startsWith("__Host-");
                    String secAttr = (secureOnly || scheme.equals("https")) ? "; Secure" : "";
                    try {
```

### ContainerCookieJarTest — the recording jar + the spec's domain-match (the probe's eyes)
```java
    /** the cookie spec's own domain-match (RFC 6265 §5.1.3), applied to a
     *  line the REAL loop emitted. Robolectric's cookie shadow has NO
     *  notion of a Domain attribute (RoboCookieManager keys a cookie by
     *  the setting URL's host and matches by endsWith), so the scope of an
     *  emitted copy is evaluated HERE, from its own attributes. */
    private static boolean reaches(String line, String host) {
        String at = attr(line);
        String scope = null;
        for (String part : at.split(";")) {
            String t = part.trim();
            if (t.toLowerCase(java.util.Locale.ROOT).startsWith("domain=")) {
                scope = t.substring(7).trim();
            }
        }
        if (scope != null && scope.startsWith(".")) scope = scope.substring(1);
        if (scope != null) {
            return host.equals(scope) || host.endsWith("." + scope);
        }
        // host-only: the URL the copy was written against
        String url = line.substring(0, line.indexOf(" :: "));
        String h = url.substring("https://".length(), url.length() - 1);
        return host.equals(h);
    }

```

### ContainerCookieJarTest — the P1 behaviour probes (the REAL copy loop)
```java
    /** the recording target jar: answers nothing, records every setCookie
     *  line the REAL loop emits (url :: line). Every CookieManager method
     *  is abstract in the SDK stub, so each one is spelled out. */
    @SuppressWarnings("deprecation")
    private static class Rec extends CookieManager {
        final List<String> lines = new ArrayList<>();
        @Override public void setAcceptCookie(boolean accept) {}
        @Override public boolean acceptCookie() { return true; }
        @Override public void setAcceptThirdPartyCookies(WebView w, boolean accept) {}
        @Override public boolean acceptThirdPartyCookies(WebView w) { return false; }
        @Override public void setCookie(String url, String value) {
            lines.add(url + " :: " + value);
        }
        @Override public void setCookie(String url, String value, ValueCallback<Boolean> cb) {
            setCookie(url, value);
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public String getCookie(String url) { return null; }
        @Override public void removeSessionCookie() {}
        @Override public void removeSessionCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public void removeAllCookie() {}
        @Override public void removeAllCookies(ValueCallback<Boolean> cb) {
            if (cb != null) cb.onReceiveValue(true);
        }
        @Override public boolean hasCookies() { return !lines.isEmpty(); }
        @Override public void removeExpiredCookie() {}
        @Override public void flush() {}
    }

    private static String name(String line) {
        String l = line.substring(line.indexOf(":: ") + 3);
        int eq = l.indexOf('=');
        return eq > 0 ? l.substring(0, eq) : l;
    }

    private static String attr(String line) {
        return line.substring(line.indexOf(":: ") + 3);
    }

    @Test
    public void secureCopiesLandDomainScoped_hostCopiesStayHostOnly() throws Exception {
        seedMainJar(CookieManager.getInstance());
        Rec dst = new Rec();
        HashSet<String> hosts = new HashSet<>();
        hosts.add("accounts.example.com");
        hosts.add("www.example.com");
        hosts.add("example.net");
        int copied = a.copyCookiesToJar(dst, hosts);
        assertEquals("the return value counts the emitted lines", dst.lines.size(), copied);
        // Robolectric's shadow returns a SUBDOMAIN's cookie for the parent
        // URL too (its endsWith host match — real Chromium never returns a
        // host-only cookie for a parent-domain URL), so the loop may see
        // the __Host- family twice; the assertions below are per NAME.
        for (String n : new String[]{"__Secure-1PSID", "__Secure-3PSID", "SID"}) {
            List<String> ls = named(dst.lines, n);
            assertEquals("the " + n + " family is written ONCE (the dedup)", 1, ls.size());
            assertTrue("a __Secure-/ordinary copy is Domain-scoped + Secure: "
                    + ls.get(0),
                    ls.get(0).contains("; Domain=example.com; Path=/; SameSite=None; Secure"));
            assertTrue("written against the base: " + ls.get(0),
                    ls.get(0).startsWith("https://example.com/ :: "));
        }
        for (String l : named(dst.lines, "__Host-GAPS")) {
            assertFalse("a __Host- copy NEVER carries a Domain (the spec's "
                    + "triple): " + l, attr(l).contains("Domain="));
            assertTrue(attr(l).endsWith("__Host-GAPS=g; Path=/; SameSite=None; Secure"));
        }
        int hostLines = named(dst.lines, "__Host-GAPS").size();
        assertTrue("the __Host- family IS copied (host-only)", hostLines >= 1);
        int domainLines = dst.lines.size() - hostLines;
        // THE FIX ITSELF: the __Secure- families are NOT host-only
        for (String l : dst.lines) {
            if (name(l).startsWith("__Secure-")) {
                assertTrue("a __Secure- copy is Domain-scoped (the beta91 "
                        + "corpse wrote it host-only): " + l, l.contains("Domain="));
            }
        }
        // the per-thread tally the proving line reads matches the emission
        int[] tally = a.containerCopyAttrs.get();
        assertEquals("domain copies tallied", domainLines, tally[0]);
        assertEquals("host-only copies tallied", hostLines, tally[1]);
    }

    @Test
    public void domainScopedCopiesReachSiblingHosts_hostOnlyDoNot() throws Exception {
        seedMainJar(CookieManager.getInstance());
        Rec dst = new Rec();
        HashSet<String> hosts = new HashSet<>();
        hosts.add("accounts.example.com");
        a.copyCookiesToJar(dst, hosts);
        // what a page on the SIBLING subdomain would then receive, from the
        // lines the REAL loop emitted (the spec's domain-match):
        boolean siblingSeesSecure = false;
        boolean originSeesHost = false;
        for (String l : dst.lines) {
            String n = name(l);
            if (n.startsWith("__Secure-") && reaches(l, "www.example.com")) {
                siblingSeesSecure = true;
            }
            if (n.startsWith("__Host-")) {
                assertTrue("a host-only copy NEVER reaches the sibling "
                        + "subdomain (www.example.com): " + l,
                        !reaches(l, "www.example.com"));
                assertFalse(l.contains("Domain="));
                if (reaches(l, "accounts.example.com")) originSeesHost = true;
            }
        }
        assertTrue("the Domain-scoped __Secure- copy reaches the SIBLING "
                + "subdomain (the cross-subdomain sign-in leg)", siblingSeesSecure);
        assertTrue("the __Host- copy is present on its own host", originSeesHost);
    }

```

### ContainerCookieJarTest — the Chromium-shaped jar + registry fixtures
```java
    private File dataDir() {
        return a.getFilesDir().getParentFile();
    }

    private static void write(File f, String body) throws Exception {
        f.getParentFile().mkdirs();
        FileOutputStream o = new FileOutputStream(f);
        try { o.write(body.getBytes(StandardCharsets.UTF_8)); } finally { o.close(); }
    }

    /** the registry exactly as Chromium's pref_store shapes it. */
    private void registry(String root, String json) throws Exception {
        write(new File(new File(dataDir(), root), "pref_store"), json);
    }

    /** a Chromium-shaped Cookies store: the real schema, [rows] example
     *  hosts. ZERO rows still produces a multi-KB SQLite file. */
    private File cookiesDb(String root, String rel, int rows) throws Exception {
        File dir = new File(new File(dataDir(), root), rel);
        dir.mkdirs();
        File f = new File(dir, "Cookies");
        SQLiteDatabase db = SQLiteDatabase.openOrCreateDatabase(f, null);
        db.execSQL("CREATE TABLE IF NOT EXISTS cookies (creation_utc INTEGER NOT NULL,"
                + " host_key TEXT NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,"
                + " path TEXT NOT NULL, expires_utc INTEGER NOT NULL, is_secure INTEGER NOT NULL,"
                + " is_httponly INTEGER NOT NULL, last_access_utc INTEGER NOT NULL,"
                + " has_expires INTEGER NOT NULL DEFAULT 1, is_persistent INTEGER NOT NULL DEFAULT 1,"
                + " priority INTEGER NOT NULL DEFAULT 1, encrypted_value BLOB DEFAULT '',"
                + " firstpartyonly INTEGER NOT NULL DEFAULT 0)");
        for (int i = 0; i < rows; i++) {
            db.execSQL("INSERT INTO cookies (creation_utc, host_key, name, value, path,"
                    + " expires_utc, is_secure, is_httponly, last_access_utc) VALUES (1,"
                    + " 'example.com', 'k" + i + "', 'v', '/', 0, 1, 1, 1)");
        }
        db.close();
        return f;
    }

```

### ContainerCookieJarTest — the P2 behaviour probes (the REAL jar probe)
```java
    @Test
    public void registeredJarWithRows_answersTrue_viaTheRegistryNotTheId() throws Exception {
        // the counter (Profile 7) is NOT the container number (1): only the
        // registry can resolve it — a name-derived guess never would
        registry("app_webview", reg1("Profile 7"));
        cookiesDb("app_webview", "Profile 7", 12);
        assertTrue(a.containerJarOnDisk(1));
    }

    @Test
    public void schemaOnlyJar_answersFalse_evenThoughTheFileIsMultiKB() throws Exception {
        registry("app_webview", reg1("Profile 2"));
        File f = cookiesDb("app_webview", "Profile 2", 0);
        assertTrue("the ZERO-row jar is still a multi-KB file on disk "
                + "(why file length proves nothing)", f.length() > 1000);
        assertFalse("a zero-cookie jar is NOT a carried session: the first "
                + "copy-open of this id must seed (the false positive the "
                + "brief forbids)", a.containerJarOnDisk(1));
    }

    @Test
    public void unregisteredName_answersFalse_evenIfAGuessedDirHoldsRows() throws Exception {
        registry("app_webview", "{\"profile.counter\": 1, \"profile.list\":["
                + "{\"name\":\"bolt-container-2\",\"path\":\"Profile 1\"}]}");
        // the beta91 candidates, with a logged-in jar behind them
        cookiesDb("app_webview", "bolt-container-1", 40);
        cookiesDb("app_webview", "Profiles/bolt-container-1", 40);
        assertFalse("a first-ever copy-open of a NEW id seeds: only the "
                + "registry may resolve a dir, a guessed path never counts",
                a.containerJarOnDisk(1));
    }

    @Test
    public void nonProfileShapes_areRefused_evenWithRowsBehindThem() throws Exception {
        // a "Default" mapping is the MAIN jar: trusting it would skip the
        // seed and hand the container nothing
        registry("app_webview", reg1("Default"));
        cookiesDb("app_webview", "Default", 40);
        assertFalse("a Default path is refused (the main jar is never a "
                + "container's)", a.containerJarOnDisk(1));
    }

    @Test
    public void traversingAndAbsolutePaths_areRefused() throws Exception {
        for (String bad : new String[]{"../../x", "/data/x", "Profile 7/../..",
                "Profile ", "Profile x", "bolt-container-1"}) {
            registry("app_webview", reg1(bad));
            assertFalse("refused: " + bad, a.containerJarOnDisk(1));
        }
    }

```

### SettingsHomeActivity — the precomputed key + the debounced watcher (beta91 P1)
```java
    private static class Entry {
        final int icon;
        final String title;
        final String cat;
        final Runnable open;
        final String key;
        Entry(int icon, String title, String cat, Runnable open) {
            this.icon = icon; this.title = title; this.cat = cat; this.open = open;
            this.key = (title + " " + cat).toLowerCase();
        }
    }

```

```java
    private void setupSearch() {
        results = findViewById(R.id.ll_sh_results);
        contentCards = findViewById(R.id.ll_sh_main);
        index = buildIndex();
        final EditText et = findViewById(R.id.et_sh_search);
        searchClear = findViewById(R.id.btn_sh_search_clear);
        ImageView si = findViewById(R.id.iv_sh_search);
        if (si != null) si.setColorFilter(Fx.dim(this));
        if (et == null || results == null) return;
        et.addTextChangedListener(new android.text.TextWatcher() {
            public void afterTextChanged(android.text.Editable s) {
                final String q = s.toString();
                if (q.trim().isEmpty()) { renderSearch(q); return; }
                if (searchDebounce != null) uiHandler.removeCallbacks(searchDebounce);
                searchDebounce = () -> renderSearch(q);
                uiHandler.postDelayed(searchDebounce, 120);
            }
            public void beforeTextChanged(CharSequence a, int b, int c, int d) {}
            public void onTextChanged(CharSequence a, int b, int c, int d) {}
        });
        if (searchClear != null) searchClear.setOnClickListener(v -> et.setText(""));
    }

```

### SettingsHomeActivity — the recycled column + the font law (beta91 P1/P5)
```java
    private void renderSearch(String q) {
        if (results == null || contentCards == null) return;
        if (searchClear != null) searchClear.setVisibility(
                q == null || q.isEmpty() ? android.view.View.GONE : android.view.View.VISIBLE);
        boolean active = q != null && !q.trim().isEmpty();
        contentCards.setVisibility(active ? android.view.View.GONE : android.view.View.VISIBLE);
        results.setVisibility(active ? android.view.View.VISIBLE : android.view.View.GONE);
        int shown = 0;
        int found = 0;
        if (active) {
            String ql = q.trim().toLowerCase();
            for (Entry e : index) {
                if (!e.key.contains(ql)) continue;
                found++;
                if (shown < SEARCH_ROW_CAP) { bindResultRow(shown, e); shown++; }
            }
        }
        for (int i = shown; i < rowPool.size(); i++) {
            rowPool.get(i).setVisibility(android.view.View.GONE);
        }
        if (!active) {
            if (moreRowCached != null) moreRowCached.setVisibility(android.view.View.GONE);
            if (emptyStateCached != null) emptyStateCached.setVisibility(android.view.View.GONE);
            return;
        }
        if (found == 0) {
            ensureEmptyState();
        } else {
            if (emptyStateCached != null) emptyStateCached.setVisibility(android.view.View.GONE);
            if (found > SEARCH_ROW_CAP) {
                TextView more = moreRow();
                more.setText("+" + (found - SEARCH_ROW_CAP) + " more — keep typing to narrow");
                more.setVisibility(android.view.View.VISIBLE);
            } else if (moreRowCached != null) {
                moreRowCached.setVisibility(android.view.View.GONE);
            }
        }
    }

    /** v1.4.37-beta91 (P1) — one pooled result row: created once per slot,
     *  REBOUND per query (icon, title, category, listener) — the row tree
     *  never re-inflates. */
    private void bindResultRow(int slot, Entry e) {
        LinearLayout row;
        ImageView ic;
        TextView title;
        TextView cat;
        if (slot < rowPool.size()) {
            row = rowPool.get(slot);
            ic = (ImageView) row.getTag(android.R.id.icon);
            title = (TextView) row.getTag(android.R.id.title);
            cat = (TextView) row.getTag(android.R.id.text1);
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
            row.setTag(android.R.id.icon, ic);
            row.setTag(android.R.id.title, title);
            row.setTag(android.R.id.text1, cat);
            rowPool.add(row);
        }
        ic.setImageResource(e.icon);
        title.setText(e.title);
        cat.setText(e.cat);
        row.setOnClickListener(v -> e.open.run());
        row.setVisibility(android.view.View.VISIBLE);
    }

    /** the capped column's "+N more" affordance — a capped column never
     *  silently hides hits; the count names exactly how many more exist. */
    private TextView moreRow() {
        if (moreRowCached == null) {
            moreRowCached = new TextView(this);
            moreRowCached.setTextSize(shFont(12));
            moreRowCached.setTextColor(Fx.dim(this));
            moreRowCached.setPadding(Fx.dp(this, 16), Fx.dp(this, 6),
                    Fx.dp(this, 16), Fx.dp(this, 4));
            results.addView(moreRowCached, new LinearLayout.LayoutParams(-1, -2));
        }
        return moreRowCached;
    }

    private void ensureEmptyState() {
        if (emptyStateCached == null) {
            emptyStateCached = com.bolt.browser.util.Ui.emptyState(this, R.drawable.ic_search,
                    getString(R.string.no_settings_found), null);
            results.addView(emptyStateCached, new LinearLayout.LayoutParams(-1, -2));
        }
        emptyStateCached.setVisibility(android.view.View.VISIBLE);
    }

```

```java
    /** v1.4.37-beta91 (P5) — THE SETTINGS-HOME FONT LAW: the MAIN settings
     *  menu honors the Appearance font slider (fontBoostBrowser — every
     *  inner menu already rode it; this surface was the last hardcoded
     *  one, the brief's own P5). The +0.5f base plus the slider's own
     *  +0.5sp default render EXACTLY +1sp over the old hardcoded sizes
     *  ("raise its defaults by +1sp (NOT 1.5)" — at the default slider the
     *  rows read one step bigger, never a step and a half); a user who
     *  slides the font down reads today's sizes again, up reads bigger.
     *  Inner menus stay untouched. */
    private float shFont(float old) {
        try { return old + 0.5f + prefs.fontBoostBrowser() / 10f; }
        catch (Throwable t) { return old + 1f; }
    }

```

### TabsActivity — the ONE dot paint (beta91 P2)
```java
    /** v1.4.37-beta91 (P2) — THE ONE DOT PAINT (the corner-dot language's
     *  single source): the CONTAINER TEAL, muted to 70% alpha so the small
     *  mark never steals focus (Firefox's container dot read). Cached
     *  once per activity; every dot site (loose card, folder row, sheet
     *  member row) paints from here. */
    private static android.graphics.drawable.GradientDrawable containerDotCache;
    private static android.graphics.drawable.GradientDrawable containerDotBg() {
        if (containerDotCache == null) {
            android.graphics.drawable.GradientDrawable d =
                    new android.graphics.drawable.GradientDrawable();
            d.setShape(android.graphics.drawable.GradientDrawable.OVAL);
            d.setColor(0xFF00897B);
            d.setAlpha(0xB3);   // 70% — the muted law
            containerDotCache = d;
        }
        return containerDotCache;
```

### TabsActivity — the group-row bind (halo + dot, the rim retired) (beta91 P2)
```java
                if (activeInGroup) {
                    attachDeckHalo(gh.itemView, Fx.dp(TabsActivity.this, 14) * 1f);
                } else {
                    detachDeckHalo(gh.itemView);
                    gh.itemView.setForeground(null);
                }
                // v1.4.37-beta91 (P2) — THE CONTAINER CORNER DOT (option B):
                // the folder's container mark is the SAME small muted dot
                // the loose card wears (the beta90 full TEAL RIM retired —
                // the brief's "same dot language for consistency"); the dot
                // rides the folder icon's corner in BOTH card + row
                // layouts. The ACTIVE halo keeps its own foreground slot —
                // an active folder shows the halo AND the dot now (the dot
                // is a child view, never a foreground rival).
                if (gh.containerDot != null) {
                    boolean containerInGroup = false;
                    for (Tab ct : groupTabs) {
                        if (ct != null && ct.profileId > 0) { containerInGroup = true; break; }
                    }
                    gh.containerDot.setVisibility(
                            containerInGroup ? View.VISIBLE : View.GONE);
                }
                // v1.4.37-beta8 (P2): the group row's bottom accent strip
                // retired with the rim — BoltTabHighlightDrawable is the
                // ONLY active indicator now (always transparent, so a
                // recycled row can never carry a stale accent).
                if (gh.strip != null) {
                    gh.strip.setBackgroundColor(0x00000000);
                }
```

### TabsActivity — the card bind dot + the strip law completed (beta91 P2)
```java
                applySelVisuals(ch.itemView, t);
                // v1.4.37-beta91 (P2) — THE CONTAINER CORNER DOT binds here:
                // a container tab's card carries the small muted teal dot
                // (the full rim + the strip retired this round); an ACTIVE
                // container shows the Arc-Pulse halo AND the dot (the dot is
                // a child view — it composes with any foreground).
                if (ch.containerDot != null) {
                    ch.containerDot.setVisibility(
                            t.profileId > 0 ? View.VISIBLE : View.GONE);
                }
                // the sleeping dimming must not fight the selection dimming
                if (selMode) ch.itemView.setAlpha(1f);
```

### TabsActivity — applySelVisuals' retired rim slot (beta91 P2)
```java
                } else {
                    // v1.4.37-beta91 (P2) — THE CONTAINER RIM RETIRED (the
                    // brief's option B): a plain container card's mark is
                    // the small muted CORNER DOT (a child view, bound at the
                    // card bind) — this slot stays empty so the dot is the
                    // ONLY calm mark a non-active container wears.
                    v.setForeground(null);
                    detachDeckHalo(v);
                }
            } catch (Throwable ignored) {}
        }

```

### TabsActivity — the open-my-group-first door (beta91 P3)
```java
    /** v1.4.37-beta91 (P3) — the P3 door's resolver: the pref + the active
     *  tab's groupId decide; the group JSON comes from the same
     *  prefs.groups() walk the color picker rides; an empty/missing folder
     *  (a stale id, mid-teardown) degrades to the normal grid silently. */
    protected void openActiveGroupFirstIfOn() {
        try {
            if (incognitoProcess) return;              // the private face keeps its own list law
            if (!prefs.openGroupFirst()) return;
            Tab at = (tm.active >= 0 && tm.active < tm.tabs.size())
                    ? tm.tabs.get(tm.active) : null;
            if (at == null || at.groupId == 0) return;
            org.json.JSONArray gs = prefs.groups();
            for (int i = 0; i < gs.length(); i++) {
                org.json.JSONObject g = gs.optJSONObject(i);
                if (g != null && g.optLong("id") == at.groupId) {
                    if (tm.tabsOfGroup(at.groupId).isEmpty()) return;
                    try {
                        com.bolt.browser.util.Diag.log(this, "tabs group-open auto=1");
                    } catch (Throwable ignored) {}
                    openGroupSheet(g);
                    return;
                }
            }
        } catch (Throwable ignored) {}
    }

    /**
     * WIP 7 P3 — THE ZEN DECK PASS (the calm rework of the wip6 Volt deck):
     * the warm canvas (#131315 / #F6F5F2 near-opaque — ZenTokens), the
     * segmented chips in the calm elevated pill style, and the dock's
     * + New Tab painted the SOLID calm accent with the on-accent label
     * (no gradient — the palette law). One paint, called once at onCreate —
     * the deck never re-skins mid-flight (a flip recreates the activity,
     * the skinGen law).
     */
    protected void applyVoltDeck() {
        try {
            if (!com.bolt.browser.util.Volt.isVolt(this)) return;
            LinearLayout root = switcherRoot();
            if (root != null) {
                boolean dark = com.bolt.browser.util.Prefs.get(this).isDark();
                root.setBackgroundColor(dark ? 0xF5131315 : 0xF5F6F5F2);
            }
            // the dock's + New Tab pill: the SOLID calm accent (muted violet
            // on the private face) + the on-accent label (the SAME add-tab
            // handler; the XML keeps it)
            View pill = findViewById(R.id.btn_new_tab);
            if (pill instanceof TextView) {
                android.graphics.drawable.GradientDrawable g =
                        new android.graphics.drawable.GradientDrawable();
                g.setColor(incognitoProcess
                        ? com.bolt.browser.util.ZenTokens.incognitoAccent(this)
                        : com.bolt.browser.util.ZenTokens.accent(this));
                g.setCornerRadius(Fx.dp(this, 999));
                pill.setBackground(g);
                ((TextView) pill).setTextColor(Fx.onAccent(this));
                pill.setElevation(0f);   // the 0dp law
            }
        } catch (Throwable ignored) {}
    }

```

### Workspaces.kt — the full-fidelity Space + the v2 reader (beta91 P4)
```kotlin
    class Space(@JvmField val name: String, @JvmField val at: Long,
                @JvmField val profile: String,
                /** v1.4.37-beta91 (P4) — the tab set rides Tab's OWN
                 *  serializer shape (one-serializer law; the derived [tabs]
                 *  pair view below keeps every legacy reader working). */
                @JvmField val rawTabs: List<org.json.JSONObject>,
                /** the space's OWN groups array (id/name/color) — null on
                 *  legacy (title,url)-pair spaces (no folders to restore). */
                @JvmField val groups: org.json.JSONArray?,
                /** the saved active-tab index (-1 = legacy/unknown → last). */
                @JvmField val activeIdx: Int) {
        val tabs: List<Pair<String, String>>
            get() = rawTabs.map { Pair(it.optString("title"), it.optString("url")) }
        val tabCount: Int get() = rawTabs.size

        /** the LEGACY (title,url)-pair constructor — the migration + the
         *  seeded trio ride it (a pair wraps into a minimal Tab.toJson
         *  shape; no groups, active unknown). */
        constructor(name: String, at: Long, profile: String,
                    tabs: List<Pair<String, String>>) : this(
                name, at, profile,
                tabs.map { org.json.JSONObject().put("title", it.first).put("url", it.second) },
                null, -1)
    }

    @JvmStatic
    fun enabled(c: Context): Boolean = Prefs.get(c).b(PREF_ENABLED, true)

    /** the name of the live space (never empty). */
    @JvmStatic
    fun active(c: Context): String {
        val n = Prefs.get(c).s(PREF_ACTIVE, DEFAULT_SPACE)
        return n.ifEmpty { DEFAULT_SPACE }
    }

```

```kotlin
    private fun fromJson(o: JSONObject): Space {
        // v1.4.37-beta91 (P4) — THE V2 READER: every tab entry rides WHOLE
        // (Tab.toJson's shape — group/home/tid/pid/ca/lv/op/sw/hist all
        // survive); a legacy (title,url) pair entry IS a valid minimal
        // shape, so old workspaces.json files load unchanged (the
        // migration law). A home tab carries home=true (a home entry may
        // have an empty url).
        val raws = ArrayList<JSONObject>()
        val ta = o.optJSONArray("tabs") ?: JSONArray()
        for (j in 0 until ta.length()) {
            val t = ta.optJSONObject(j) ?: continue
            if (t.optString("url").isNotEmpty() || t.optBoolean("home", false)) raws.add(t)
        }
        return Space(o.optString("name"), o.optLong("t"),
                o.optString("profile"), raws,
                o.optJSONArray("groups"), o.optInt("active", -1))
    }

```

### Workspaces.kt — the live snapshot + the full-fidelity switch (beta91 P4)
```kotlin
    /** v1.4.37-beta91 (P4) — THE FULL LIVE SNAPSHOT (the switch/save path's
     *  source): EVERY tab through Tab's OWN serializer (groups, container
     *  pids, home tabs, sort stamps, opener chains — the one-serializer
     *  law), under the list monitor. NEVER in the incognito process
     *  (incognito tabs must not leak into a persisted store). */
    @JvmStatic
    fun liveTabJsons(c: Context): List<JSONObject> {
        if (com.bolt.browser.core.TabManager.INCOGNITO) return emptyList()
        val out = ArrayList<JSONObject>()
        try {
            val tm = com.bolt.browser.core.TabManager.get(c)
            synchronized(tm.tabs) {
                for (t in tm.tabs) {
                    try {
                        val o = t.toJson()
                        if (o.length() > 0) out.add(o)
                    } catch (ignored: Throwable) {}
                }
            }
        } catch (t: Throwable) { }
        return out
    }

    /** the live GROUPS array, copied (the snapshot owns a stable record). */
    @JvmStatic
    fun liveGroups(c: Context): org.json.JSONArray {
        val out = org.json.JSONArray()
        try {
            val gs = Prefs.get(c).groups()
            for (i in 0 until gs.length()) out.put(gs.get(i))
        } catch (t: Throwable) { }
        return out
    }

    /** the live active-tab index (-1 in incognito / on any failure). */
    @JvmStatic
    fun liveActive(c: Context): Int {
        if (com.bolt.browser.core.TabManager.INCOGNITO) return -1
        return try { com.bolt.browser.core.TabManager.get(c).active } catch (t: Throwable) { -1 }
    }

```

```kotlin
    @JvmStatic
    fun switchTo(c: Context, target: String,
                 liveRaw: List<JSONObject>, liveGroups: JSONArray?,
                 liveActive: Int): Space? {
        val spaces = ArrayList(list(c))
        val act = active(c)
        // 1. the outgoing space keeps the live tree (full fidelity)
        for (i in spaces.indices) {
            if (spaces[i].name == act) {
                spaces[i] = Space(act, System.currentTimeMillis(),
                        spaces[i].profile, liveRaw, liveGroups,
                        liveActive)
            }
        }
        // 2. target becomes the live space
        Prefs.get(c).set(PREF_ACTIVE, target)
        var prof = ""
        var tgt: Space? = null
        for (i in spaces.indices) {
            if (spaces[i].name == target) {
                prof = spaces[i].profile
                tgt = spaces[i]
            }
        }
        persist(c, spaces)
        // 3. the active workspace's profile rides along on backups
        if (prof.isNotEmpty()) Prefs.get(c).set("profileName", prof)
        return tgt
    }

```

### WorkspacesActivity — the restore (groups + containers + home + active) (beta91 P4)
```kotlin
    private fun doSwitch(s: Workspaces.Space) {
        if (incognito) return
        try {
            val tm = com.bolt.browser.core.TabManager.get(this)
            // v1.4.37-beta91 (P4) — THE FULL-FIDELITY SWITCH: the outgoing
            // space snapshots the LIVE tree through Tab's OWN serializer
            // (groups, container pids, home tabs, the active index ride the
            // record — the one-serializer law), and the target space
            // restores ALL of it: folders re-create with their names +
            // colors, container tabs re-attach their profiles by id (the
            // profile dirs persist on disk — "bolt-container-<pid>"),
            // home tabs stay home, the switch lands on the tab the space
            // was left on. The old (title,url) pairs dropped every one of
            // those — the ungrouping + de-containerizing bug this round
            // owns. Legacy spaces (pair-only entries, no groups/active)
            // restore exactly as before (the migration law).
            val target = Workspaces.switchTo(this, s.name,
                    Workspaces.liveTabJsons(this), Workspaces.liveGroups(this),
                    Workspaces.liveActive(this))
            // load the target space into THE single live session (same flow
            // the session manager's "replace" restore used)
            while (tm.tabs.isNotEmpty()) tm.close(tm.tabs.size - 1)
            var homeKept = 0
            var containersKept = 0
            for (o in target?.rawTabs ?: emptyList()) {
                val t = com.bolt.browser.core.Tab()
                val u = o.optString("url", "")
                t.url = u
                t.title = o.optString("title", "")
                t.isHome = o.optBoolean("home", u.isEmpty())
                if (o.has("tid")) { val rt = o.optLong("tid"); if (rt > 0) t.tid = rt }
                if (o.has("group")) t.groupId = o.optLong("group")
                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }
                if (o.has("ca")) t.createdAt = o.optLong("ca")
                if (o.has("lv")) t.lastVisitedAt = o.optLong("lv")
                if (o.has("op")) { val op = o.optLong("op"); if (op > 0) t.openerTid = op }
                if (o.optBoolean("sw", false)) t.spawnedWithUrl = true
                if (t.isHome) homeKept++
                if (t.profileId > 0) containersKept++
                tm.tabs.add(t)
            }
            // the space's OWN groups array re-creates the folders (a
            // self-consistent snapshot: the ids match the restored tabs'
            // groupId; never a cross-space graft)
            target?.groups?.let { com.bolt.browser.util.Prefs.get(this).replaceGroups(it) }
            if (tm.tabs.isEmpty()) {
                val home = com.bolt.browser.core.Tab()
                tm.tabs.add(home)
            }
            // land on the SAVED active tab (legacy/unknown -> the last one)
            val savedActive = target?.activeIdx ?: -1
            tm.active = if (savedActive in tm.tabs.indices) savedActive else tm.tabs.size - 1
            tm.save()
            try {
                com.bolt.browser.util.Diag.log(this, "workspace switch tabs=" + tm.tabs.size
                        + " groups=" + (target?.groups?.length() ?: 0)
                        + " home=" + homeKept + " container=" + containersKept
                        + " active=" + tm.active)
            } catch (ignored: Throwable) {}
        } catch (t: Throwable) { }
        Fx.toast(this, "Switched to \"${s.name}\"")
        finish()
    }

```

### BrowserActivity — the seed-once state machine (beta91 P6 — UNTOUCHED this round)
```java
    // v1.4.37-beta91 (P6) — THE SEED-ONCE LAW (the owner's exact race:
    // "open Copy of main -> IMMEDIATELY navigate to a Google-sign-in site
    // -> login carries; open a SECOND copy container of the same id -> the
    // FIRST session survives — no clobber"). A container's jar is seeded
    // EXACTLY ONCE (the copy-main clone or the fresh clear), BEFORE its
    // first navigation; after that the jar belongs to the container's OWN
    // session (the server re-issued proper cookies at first load — a
    // re-clone over them is the clobber, never a refresh). The states:
    // NONE (never seeded / not a copy-open), PENDING (seed running — the
    // load doors may bounded-wait on the latch), DONE (seeded — every
    // later copy-open skips), FAILED (the open-time manager probe could
    // not resolve — the construction-time retry owns the seed then).
    protected static final int SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3;
    protected final java.util.HashMap<Integer, Integer> containerSeed =
            new java.util.HashMap<>();
    protected final java.util.HashMap<Integer, java.util.concurrent.CountDownLatch> containerSeedLatch =
            new java.util.HashMap<>();
    /** the mid-flow guard (the brief's leg 5): once the container's FIRST
     *  navigation commits, no clone thread writes the jar again — a late
     *  write would clobber the cookies the page just received in-flight. */
    protected final java.util.HashSet<Integer> containerNavDone =
            new java.util.HashSet<>();

    protected int seedState(int n) {
        synchronized (containerSeed) {
            Integer v = containerSeed.get(n);
            return v == null ? SEED_NONE : v;
        }
    }

    protected void seedSet(int n, int st) {
        synchronized (containerSeed) { containerSeed.put(n, st); }
    }

    protected void armSeedLatch(int n) {
        synchronized (containerSeed) {
            containerSeedLatch.put(n, new java.util.concurrent.CountDownLatch(1));
        }
    }

    protected void seedCountdown(int n) {
        java.util.concurrent.CountDownLatch l;
        synchronized (containerSeed) { l = containerSeedLatch.remove(n); }
        if (l != null) { try { l.countDown(); } catch (Throwable ignored) {} }
    }

```

### BrowserActivity — the open-time arms (the skip legs + the fresh discipline) (beta91 P6 — UNTOUCHED)
```java
            if (copyMain) {
                synchronized (containerWantsCopy) { containerWantsCopy.add(n); }
                // v1.4.37-beta91 (P6) — THE SEED-ONCE GATE (the skip's two
                // legs): (a) already seeded THIS PROCESS -> skip (the second
                // copy-open of the same id keeps the first container's own
                // session — the clobber the owner named is dead); (b) the
                // jar on disk is already NON-EMPTY -> skip + mark DONE (a
                // previous process's — or a workspace restore's — container
                // carries its own logins; a re-clone over them is the
                // clobber, never a refresh). Otherwise the seed arms NOW
                // (PENDING + the latch) and the load doors bounded-wait on
                // it (seed-before-first-nav).
                if (seedState(n) == SEED_DONE) {
                    try {
                        com.bolt.browser.util.Diag.log(this, "container seed skip=already-seeded");
                    } catch (Throwable ignored) {}
                    try { Fx.toast(this, "Container " + n
                            + " \u2014 keeping its existing logins"); } catch (Throwable ignored) {}
                } else if (seedState(n) == SEED_NONE && containerJarOnDisk(n)) {
                    seedSet(n, SEED_DONE);
                    try {
                        com.bolt.browser.util.Diag.log(this, "container seed skip=jar-on-disk");
                    } catch (Throwable ignored) {}
                    try { Fx.toast(this, "Container " + n
                            + " \u2014 keeping its existing logins"); } catch (Throwable ignored) {}
                } else if (seedState(n) != SEED_PENDING) {
                    seedSet(n, SEED_PENDING);
                    armSeedLatch(n);
                }
            } else {
                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }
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

### BrowserActivity — the gated clone + the conditional retry (beta91 P6)
```java
            // v1.4.37-beta91 (P6) — SEED-ONCE: the clone fires ONLY when the
            // seed armed above (a first-ever copy-open on an empty jar); a
            // seeded/pending container NEVER re-clones (the clobber is dead).
            if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);
```

```java
            if (t.profileId > 0) {
                // v1.4.37-beta91 (P6) — THE CONDITIONAL RETRY (the brief's
                // leg 2): the construction-time retry fires ONLY when the
                // open-time clone FAILED to resolve (the ordering law's
                // device class — the manager materializes only after a
                // WebView attaches); a SUCCESSFUL seed NEVER re-clones (the
                // beta40-era unconditional retry was the re-seed-after-
                // first-nav clobber's second door).
                boolean wantsCopy;
                synchronized (containerWantsCopy) {
                    wantsCopy = containerWantsCopy.remove(t.profileId);
                }
                if (wantsCopy && seedState(t.profileId) == SEED_FAILED) {
                    try { retryContainerManagerClone(t.profileId); } catch (Throwable ignored) {}
                }
            }
```

### BrowserActivity — the bounded seed-before-first-nav wait (beta91 P6 — UNTOUCHED)
```java
    /** v1.4.37-beta91 (P6) — SEED-BEFORE-FIRST-NAV (the brief's leg 3, at
     *  the loadInTab + showTab choke points): a container tab's FIRST
     *  navigation waits for the seed to complete (the owner's race — the
     *  clone thread loses the page's first requests otherwise). BOUNDED
     *  (<= 1500 ms, then proceed — never a hang, never an ANR door);
     *  PENDING is the only state that waits (DONE/FAILED/NONE proceed
     *  instantly; FAILED means the construction-time db-clone/retry owns
     *  the seed on this device class). Diag only when it really waited:
     *  "container seed wait=<ms> state=<outcome>" (privacy-safe: counts +
     *  timings, never a URL). */
    protected void awaitContainerSeed(int n) {
        try {
            if (seedState(n) != SEED_PENDING) return;
            java.util.concurrent.CountDownLatch l;
            synchronized (containerSeed) { l = containerSeedLatch.get(n); }
            if (l == null) return;
            long t0 = android.os.SystemClock.uptimeMillis();
            try { l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS); }
            catch (Throwable ignored) {}
            int st = seedState(n);
            long waited = android.os.SystemClock.uptimeMillis() - t0;
            if (waited > 0) {
                try {
                    com.bolt.browser.util.Diag.log(this, "container seed wait=" + waited
                            + " state=" + (st == SEED_DONE ? "done"
                            : st == SEED_FAILED ? "failed" : "cap"));
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }
```

### BrowserActivity — the settle-and-retry probe chain (beta91 P7)
```java
final int[] probeState = {0, 1, 0, 5};
                    final java.util.function.BiConsumer<WebView, Long> probe =
                            (v2, delay) -> {
                        try {
                            if (tabOf(v2) == null) { probeState[1] = 0; return; }
// v1.4.37-beta38 (P6) — THE FULL-ROW IDENTITY + THE PROBE URL + THE
                            // ROBUST SCORE (all three read against the LIVE page
                            // this session: adblock-tester.com, fetched
                            // 2026-12-15 — the row shape is <li><span
                            // class="result"><span class="name">File
                            // loading:&nbsp;</span><b class="status"
                            // data-status="unblocked">…</b></span><div
                            // class="include"><img src="/banners/pr_
                            // advertising_ads_banner.gif" …></div></li> inside
                            // a .block.service whose h4.heading carries the
                            // SERVICE name ("Flash banners", "Gif image",
                            // "Static image"…) — the beta37 probe captured
                            // only the .name prefix ("File loading" x3) and
                            // the SPECIFIC test was empty; the row's real
                            // identity is service::row, and the row's own
                            // .include child carries the PROBE URL (the file
                            // the test loads). The score read is regex-FIRST
                            // (points-out-of-100 OR N/100) with a computed
                            // fallback (the status census) so the flaky
                            // 2nd-visit empty read never loses the line.
                            String tjs = "(function(){try{"
                                    + "var s='';try{s=document.body.innerText||'';}catch(e){}"
                                    + "var m=s.match(/(\\d+)\\s*points?\\s+out\\s+of\\s*100/)"
                                    + "||s.match(/(\\d+)\\s*\\/\\s*100/);"
                                    + "var sc=m?m[1]:'';var reason='';"
                                    // v1.4.37-beta91 (P7) — THE FALLBACK SELECTORS
                                    // (read from the LIVE tester sources, 2026-12-28):
                                    // adblock.turtlecute.org's index.js writes the score
                                    // into the --liquid-title CSS var ("'NN%'") after its
                                    // ONE-TAP test runs, and #adb_test_r carries
                                    // "Total: N / M blocked / K not blocked" — the ball
                                    // var, the totals ratio, and a generic score-ish
                                    // element walk are three independent reads before
                                    // the extraction ever gives up.
                                    + "if(!sc){"
                                    + "try{var lt=document.body.style.getPropertyValue('--liquid-title').replace(/[%'\\s]/g,'');"
                                    + "if(/^\\d+$/.test(lt)&&parseInt(lt)<=100)sc=lt;}catch(e){}"
                                    + "if(!sc){try{var tr=document.getElementById('adb_test_r');"
                                    + "if(tr){var tt=(tr.innerText||'');"
                                    + "var mt=tt.match(/Total:\\D*(\\d+)/);"
                                    + "var mb=tt.match(/(\\d+)\\s+blocked/);"
                                    + "if(mt&&mb&&parseInt(mt[1])>0)"
                                    + "sc=String(Math.round(100*parseInt(mb[1])/parseInt(mt[1])));"
                                    + "}}catch(e){}}"
                                    + "if(!sc){try{var se=document.querySelectorAll('[class*=score],[id*=score]');"
                                    + "for(var q=0;q<se.length;q++){"
                                    + "var tx=(se[q].textContent||'').replace(/[^0-9]/g,'');"
                                    + "if(tx&&parseInt(tx)<=100){sc=tx;break;}}}catch(e){}}"
                                    + "}"
                                    + "var f=[],l=[],tot=0,un=0;"
                                    + "try{var bs=document.querySelectorAll('b.status,.status,[data-status],.result b');"
                                    + "for(var i=0;i<bs.length;i++){"
                                    + "var b=bs[i];var t=(b.textContent||'');"
                                    + "var st='';try{st=b.getAttribute('data-status')||'';}catch(e){}"
                                    + "var nm='';try{var p=b.parentElement;"
                                    + "var sp=p.querySelector('.name');"
                                    + "nm=sp?sp.textContent.replace(/[:\\s]+$/,'').trim():'';}catch(e){}"
                                    + "if(!nm)nm=t.trim().slice(0,24);"
                                    + "var svc='';try{var blk=b.closest('.block');"
                                    + "if(blk){var h=blk.querySelector('h4.heading');"
                                    + "svc=h?h.textContent.trim():'';}}catch(e){}"
                                    + "var pu='';try{var li=b.closest('li');"
                                    + "if(li){var inc=li.querySelector('.include object,.include embed,.include img,.include');"
                                    + "if(inc){pu=inc.getAttribute('data')||inc.getAttribute('src')||'';}}"
                                    + "}catch(e){}"
                                    + "var id=(svc?svc+'::':'')+nm+(pu?' url='+pu:'');"
                                    + "tot++;"
                                    + "if(st==='unblocked'||t.indexOf('❌')>=0){un++;if(f.length<12)f.push(id);}"
                                    + "else if(st==='likelyUnblocked'||t.indexOf('⚠')>=0){if(l.length<12)l.push(id);}"
                                    + "}}catch(e){}"
                                    + "var calc='';try{if(tot>0)calc=String(Math.round(100*(tot-un)/tot));}catch(e){}"
                                    // turtlecute's own blocked/total counts feed the calc
                                    // when the status census found no rows (its rows use
                                    // no b.status/.status marks at all)
                                    + "if(!calc){try{var tr2=document.getElementById('adb_test_r');"
                                    + "if(tr2){var tt2=(tr2.innerText||'');"
                                    + "var mt2=tt2.match(/Total:\\D*(\\d+)/);"
                                    + "var mb2=tt2.match(/(\\d+)\\s+blocked/);"
                                    + "if(mt2&&mb2&&parseInt(mt2[1])>0)"
                                    + "calc=String(Math.round(100*parseInt(mb2[1])/parseInt(mt2[1])));"
                                    + "}}catch(e){}}"
                                    // THE REASON LADDER (never a bare ?): 'not-run' = the
                                    // turtlecute one-tap test never ran (no ball var + no
                                    // totals row), 'dom-empty', 'regex-miss', 'rows=0'
                                    + "if(!sc&&!calc){"
                                    + "if(!s)reason='dom-empty';"
                                    + "else{try{var bal=document.body.style.getPropertyValue('--liquid-title');"
                                    + "var tr3=document.getElementById('adb_test_r');"
                                    + "if(!bal&&(!tr3||!(tr3.innerText||'').match(/Total:/)))reason='not-run';"
                                    + "else reason=(tot>0)?'regex-miss':'rows=0';}catch(e){reason='rows=0';}"
                                    + "}"
                                    + "}"
                                    + "return JSON.stringify({sc:sc,calc:calc,f:f,l:l,reason:reason});"
                                    + "}catch(e){return ''}})()";
                            // v1.4.37-beta91 (P7) — THE SETTLE-AND-RETRY
                            // READ-BACK: the old fixed 6 s/21 s pair read a
                            // page that had not settled (the bare
                            // "score=? calc=" corpse on the flaky second
                            // visit); the read now runs as a bounded CHAIN
                            // (the ticks ride the probeState below) that
                            // stops the moment a numeric score lands, and
                            // the FINAL attempt logs the REASON it could
                            // not read one (never a bare ?): not-run = the
                            // turtlecute one-tap test never ran (no ball
                            // var, no totals row), dom-empty, regex-miss,
                            // rows=0.
                            v2.evaluateJavascript(tjs, v -> {
                                try {
                                    if (v == null || v.length() < 4) {
                                        // an empty eval is itself a reason
                                        // (a torn document) — it rides the
                                        // same ladder, never a silent drop
                                        if (probeState[2] >= probeState[3] - 1) {
                                            com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                                    "tester page score=? calc=? reason=eval-null"
                                                            + " attempts=" + probeState[3]);
                                        }
                                        return;
                                    }
                                    Object o = new org.json.JSONTokener(v).nextValue();
                                    String txt = o instanceof String ? (String) o : "";
                                    if (txt.isEmpty()) return;
                                    org.json.JSONObject jo = new org.json.JSONObject(txt);
                                    String scq = jo.optString("sc", "");
                                    String calcq = jo.optString("calc", "");
                                    String reasonq = jo.optString("reason", "");
                                    boolean numeric = (scq != null && !scq.isEmpty())
                                            || (calcq != null && !calcq.isEmpty());
                                    int attempt = ++probeState[2];
                                    if (numeric) {
                                        probeState[0] = 1;   // the chain stops
                                        StringBuilder rb = new StringBuilder("tester page score=");
                                        if (scq == null || scq.isEmpty()) {
                                            // v1.4.37-beta38 (P6) — the computed
                                            // fallback names itself (calc= from the
                                            // census/totals — never a blank line).
                                            rb.append("? calc=").append(calcq);
                                        } else {
                                            rb.append(scq);
                                        }
                                        rb.append(" settled=1 attempt=").append(attempt);
                                        org.json.JSONArray f = jo.optJSONArray("f");
                                        if (f != null) for (int fi = 0; fi < f.length(); fi++)
                                            rb.append(" fail[").append(fi).append("]=")
                                                    .append(f.optString(fi, "").trim());
                                        org.json.JSONArray l = jo.optJSONArray("l");
                                        if (l != null) for (int li = 0; li < l.length(); li++)
                                            rb.append(" likely[").append(li).append("]=")
                                                    .append(l.optString(li, "").trim());
                                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                                rb.toString());
                                    } else if (attempt >= probeState[3]) {
                                        // the LAST tick: the terminal line
                                        // NAMES its corpse (the brief's ask)
                                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                                "tester page score=? calc=?"
                                                        + " reason=" + (reasonq.isEmpty() ? "unknown" : reasonq)
                                                        + " attempts=" + attempt);
                                    } else {
                                        // a retry follows: the quiet
                                        // pending line still names the
                                        // reason (richer than silence)
                                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                                "tester page score pending"
                                                        + " reason=" + (reasonq.isEmpty() ? "unknown" : reasonq)
                                                        + " attempt=" + attempt);
                                    }
                                } catch (Throwable ignored) {}
                            });
                        } catch (Throwable ignored) {}
                    };

                    // v1.4.37-beta87 — the page DOM read-back is
                    // adblock-tester's own row shape; the other tester
                    // families get the engine census only, so a log never
                    // carries empty score rows.
                    // v1.4.37-beta91 (P7) — the firing block is now THE
                    // RETRY CHAIN: 6 s, 10 s, 15 s, 21 s, 30 s — each tick
                    // reads once; the chain dies the moment a numeric score
                    // lands (probeState[0]); the last tick logs the reason.
                    boolean pageDom = "adblock-tester.com".equals(base)
                            || "turtlecute.org".equals(base);
                    if (pageDom) {
                        final long[] ticks = {6000L, 10000L, 15000L, 21000L, 30000L};
                        probeState[3] = ticks.length;
                        for (int ti = 0; ti < ticks.length; ti++) {
                            final long tick = ticks[ti];
                            ui.postDelayed(() -> {
                                if (probeState[0] == 1 || probeState[1] == 0) return;
                                probe.accept(tw, tick);
                            }, tick);
                        }
                    }
                }
```

## (4) THE PROOF INSTRUMENT

- rung #185 test_v1513 (sections A-F) wired after test_v1512 in
  release.sh; instant_load_probe_beta92 (RED 16 on the pristine beta91
  worktree — scripts/v1437b92/red_container_cookie_probe_beta92.txt);
  SimContainerJar (the house-style compile-and-run Sim: the beta92 law
  and the retired beta91 law fed the SAME input — a __Secure- copy
  Domain=<base> vs host-only; the registered jar TRUE, a schema-only
  jar FALSE, an unregistered name FALSE, the bad shapes refused);
  ContainerCookieJarTest (15 Robolectric behaviour probes over the REAL
  methods; the GREEN transcript + the RED variant ride
  scripts/v1437b92/). The beta90-91 round gates test_v1511 + test_v1512
  + test_v1460 re-ran GREEN on the fixed tree.

## (5) THE OWNER STEPS (the field read for the next log — RMX2020)

- THE CONTAINER READ (the owner's direct read; beta91 = RED, beta92 =
  GREEN): be signed in to Google in MAIN. Open "Copy of main" ->
  IMMEDIATELY open accounts.google.com or a Google sign-in site, then
  www.google.com: the session carries ACROSS the subdomains (no
  cookie-error loop). The DevLog reads "container seed once=1
  cookies=N hosts=M" then "container copy attrs domain=<N> hostonly=<M>"
  — hostonly is the SMALL count (the __Host- family only; Google's
  __Host-GAPS/GAPS class) and domain carries everything else. A
  hostonly= that swallows the __Secure- family (a big host-only count)
  names a build that is not this fix.
- THE CROSS-RESTART READ: use the container (stay signed in), kill the
  app from recents (a true process death), reopen, open "Copy of main"
  on the SAME container: the session survives and the log reads
  "container seed skip=jar-on-disk" (NOT "container seed once=1" after
  it). If instead the log reads "container jar probe=unreadable", THAT
  is the next corpse — the device's SQLite refusing Chromium's cookie
  file; "container jar probe=unregistered" means Chromium had not yet
  flushed its registry (a re-seed happens, as beta91 always did);
  "container jar probe=empty" means that container held no cookies
  (a first seed is the honest outcome).
- THE FRESH READ: "Fresh — an empty cookie jar" stays clean
  ("container seed once=1 fresh=1"), then a later "Copy of main" on
  that id seeds (the schema-only jar reads "container jar
  probe=empty" — the false positive the brief forbids, dead).

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES

- P2 — THE BRIEF'S FRAME WAS TOO NARROW (two findings):
  (1) the brief asked for "how a container id maps to its dir" and
      allowed "keep the probe conservative (return false)" if the
      mapping were not reliably resolvable. It is NOT resolvable from
      the id — Chromium's dir name is a creation-order counter — but it
      IS resolvable without the Profile API, from Chromium's own
      registry file. The fallback clause therefore did not need to
      trigger: the probe is real now, registry-driven, never a guess.
  (2) "Fix the probe to match reality" alone would have been
      UNSAFE: the brief did not name the file-length fallacy. With the
      path fixed and `length() > 0` kept, a previously-Fresh container
      (a multi-KB schema-only Cookies file) would read as a carried
      session and skip its needed first seed — exactly the false
      positive the brief calls WORSE. The criterion became row count.
- P1 — THE "MUST flow across ... youtube.com" PHRASING: the brief (and
  the first draft of my own comment) said the __Secure- copies "MUST
  flow across accounts.google.com / www.google.com / youtube.com".
  youtube.com is a DIFFERENT registrable domain: a Domain=.google.com
  cookie never reaches it by domain-match, and the copy loop only
  writes Domain=<base> for the bases in the visited-host set. What the
  fix restores is flow across the .google.com subdomains (accounts /
  www / the OAuth legs); a YouTube sign-in works through the
  accounts.google.com leg. The code comment states the precise law; the
  fix itself is exactly what the brief ordered.
- P1 — THE VACUOUS PINS: removing the securePrefix local left
  test_v1512's G13 ("the __Host-/__Secure- host-only split") and the
  retired beta91 probe's G12 GREEN — an unrelated expireCookies line
  still carries the `startsWith("__Secure-")` substring, so the "in BA"
  test could no longer see the copy loop's branch. A pin that cannot
  fail is not a pin: G13 is re-pointed dated onto the beta92 scope law.
- P3 — ROOT CAUSE OF THE PLACEHOLDERS: the beta91 builder's last loop
  was `for k, v in TRAIL.items()`; the twenty computed slices were
  never applied, and the template wrote the closing fence on the
  placeholder line. This builder substitutes every key and hard-fails
  on any survivor.
- THE SIGNING NOTE: the brief names the legacy store password's home
  as the offline "Bolt Signing Backup from ZAi" file; that file was not
  present in this sandbox's upload (only bolt.keystore + the rotated
  Bolt-Keystore-Password.txt rode it). The LEGACY value named in the
  session's own caveat opened the store; the rotated value failed
  keytool — the cert fingerprint (BC:D5:7E:B4...:8A:E4) and the keystore
  hash (0eadc7c2...edec3948) both EXACT before any signing.
- THE ENVIRONMENT (a fresh sandbox — a recipe gap, recorded):
  build.gradle wires the Aliyun Robolectric mirror ONLY when
  /home/z/my-project/robolectric-deps exists as a directory; a fresh
  sandbox does not have it, so the first testDebugUnitTest run fetched
  from Maven Central and died on HTTP 429 (all 15 probes "Failed to
  fetch maven artifact ... android-all-instrumented"). mkdir of that
  machine-local dir first, then the run fetches through the mirror.
  (MAINTAINER recipe #5 says "no manual step needed" — on a fresh
  sandbox the mkdir IS the step.) The same fresh sandbox pays the
  zxing/commonmark jar-reachability class until the first Gradle
  resolve populates the dependency cache (5 baseline gates).
- THE ROBOLECTRIC SHADOW LIMIT (so the next reader trusts the right
  thing): Robolectric 4.13's RoboCookieManager has NO notion of a
  Domain attribute — it keys a cookie by the setting URL's host and
  matches by endsWith (it even returns a subdomain's host-only cookie
  for the parent URL, which real Chromium never does). The P1 probes
  therefore assert on the LINES the real loop emits and evaluate their
  scope with the spec's own domain-match rule in the test; they do not
  read the shadow jar back. The P2 probes use a REAL SQLite file and a
  Chromium-shaped registry (no shadow involved).
- THE LOOP'S CATCHES (the round's own — each found by a review, fixed,
  and the fix re-verified):
  * a Java scoping slip (the registry read's offset declared inside its
    try — javac named it);
  * a four-state jar read whose first draft collapsed "no file" and
    "unreadable" into one reason (fixed so each reason word is real);
  * a test fixture that put a __Host- cookie on three hosts (impossible
    — host-only) in the Sim, and a name/attribute locator one character
    late (twice — the Sim, then the Robolectric test);
  * a vacuous thread-isolation assertion (both threads copied the same
    set — now the other thread copies an empty set);
  * THE BUILDER'S OWN FIRST RUN: a RUNAWAY slice — an end anchor with
    the wrong indent matched a `try {` THREE HUNDRED lines below its
    start and 20 KB of unrelated code rode §3 green; slices are BOUNDED
    now (the bound set from a report of every slice's size), and a
    slice that stops mid-line (it glued its closing fence to the last
    code line) is newline-terminated by the slicer;
  * THE SWEEP'S OWN CATCH: the dated G13 re-point's first literal lost
    the gate's backslashes — the sweep ran "idempotent" (0 on the
    second run) while applying NOTHING; caught by READING the gate
    after the sweep, never by the count alone. The same read found SIX
    rungs (test_v1506..1509, test_v1510, test_v1511) whose failure
    messages still named the beta90/beta91 instrument while running the
    current probe (the beta91 sweep had re-pointed only some wrap
    shapes) — every label shape is re-pointed now, so a failure names
    the instrument that actually ran;
  * a probe pin that quoted a comment line by its indentation (one
    character off) — pins quote the code, so the code was re-read and
    the pin written against it;
  * the P1 comment's youtube.com imprecision (above) and a dropped
    dedup sentence in the doc block (restored).
- THE HONEST LIMITS: P2's device leg is NOT device-verified here (no
  device/emulator in this sandbox): the registry layout is read from
  Chromium's source and pinned by the owner's own cache-guard line
  ("Profile 2=..." is a real directory name on the RMX2020), and the
  probe is exercised on a real SQLite file under Robolectric; what only
  the field can answer is whether the DEVICE's SQLite opens Chromium's
  cookie file read-only while WebView holds it — a "no" lands as
  "container jar probe=unreadable" and costs only the beta91 behaviour
  (re-seed), never a false skip. The copy loop still widens a HOST-ONLY
  __Secure- cookie of main to Domain=<base> in the container (the same
  treatment every ordinary name always got — unavoidable: the public
  getCookie does not expose scope). The mid-flow ban and the other
  beta91 limits (HANDBACK beta91 edition §6) stand unchanged.

## (7) THE ROADMAP

- THE STABLE v1.4.37 ROUND: the owner's two reads above (the
  cross-subdomain sign-in + the cross-restart survival); any
  "probe=unreadable" line decides the jar probe's device class; then
  the stable (the About array's first 1.4.37 entries — the STABLE-ONLY
  law's own completion; main moves at the stable merge).
- The two standing owner decisions (the .so ABI set — 81,572 B; the
  git-history purge at c8cf8a0) + the store-password rotation question
  (the LEGACY password opens the store; the rotated offline value fails
  keytool — verified again this round; the offline backup file itself
  should be re-issued to match whichever value the owner means).
- The warm-cache round; the OfflinePages batch; the next feel reads
  ride the owner's field log.
- MAINTAINER size: the beta89 record moved to the archive before the
  tag (the live file 59,589 B at the tag), and the publish trail pushed
  the live file past 60 KB again — the beta90 record moved at this
  records commit (the live file back under the 60,000 B law test_v1505
  C1 pins; beta91 + beta92 ride live, the stub lines stay). The beta91
  records note "the next round moves beta89" is thus served TWICE. A
  slice that spans TWO records (the move's first cut took beta90 AND
  beta91) was caught by reading the headings after the edit — the
  archive now carries beta89 + beta90 full records, no more.
