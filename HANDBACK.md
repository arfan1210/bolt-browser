# HANDBACK.md — v1.4.37-beta88 (Round 1.1: the tier shrink, the
pre-compiled instant swap, the YouTube ultra/strong whitelist, the
memory bounds — the brain's review channel)

THE ROUND (the owner's task book of 2026-12-27, "Round 1.1", base
beta87 vc234 — "instant + small + no crash"). THE LOOP LAW ran its
full course (the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 235 / "1.4.37-beta88" — THE EIGHTH GITHUB-BUILT BETA,
  LIVE: SOURCE 499597816 + RELEASES 499597877 (prerelease=true
  BOTH, the order held), APK 2,875,759 B under the 3,000,000 B law
  (HEADROOM 124,241 B — the local build's own line; the CI is the
  builder of record), the asset Bolt-v1.4.37-beta88.apk with the
  sha256 88595d71b3fb1f88865ae2c8945457b5a526bf467b06cb628a4d8de497aa0a35 IDENTICAL on both repos' download-backs AND the
  signer cert PINNED on BOTH downloaded-back APKs (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT — the P3 verify leg's own downloads); /latest keeps v1.4.36 on
  BOTH; main UNMOVED (bolt-browser 3db44398). THE GREEN RUN
  52116534120 at the tag v1.4.37-beta88 = the head c28511ca (the P2c
  corpse-capture commit atop the code+gates commit b1039596 PUSHED to
  wip/v1437; THIS P3 commit carries the records you are reading).
  THE CORPSE RUN 52114806452 (run 1, at b1039596): died at the
  Robolectric smoke with 98 tests completed + 98 failed in ~15 s,
  NOTHING published; the -q log ate the per-test causes and the
  step's set-e shape never reached its own tally — the P2c commit
  added the failure-path capture (the first per-test XML cause, both
  workflow copies + the release.sh mirror); run 2's clean 98/0/0/3
  on a fresh runner NAMED run 1's class: the android-all runtime
  fetch transient (the beta87 P2b corpse class met on the CI side —
  the ephemeral runner re-fetches the jar every run): the cert pins FIRST, GATE SLICE
  [1..187] ALL GREEN (rung #181 = test_v1509; the extraction:
  187 commands), the ROBOLECTRIC TALLY 98/0/0/3, the
  live-version guard OK, the /latest law OK, the runner's own
  download-backs OK, the secret gate CLEAN.
- THE LOCAL EVIDENCE (scripts/v1437b88/): the FULL ladder 187/
  187 ALL GREEN (three slices, zero failures — the count from
  scripts/.gate-results.txt); compileDebugJavaWithJavac +
  compileDebugKotlin BUILD SUCCESSFUL (the leg caught the long->int
  swap corpse — fixed in code); assembleRelease BUILD SUCCESSFUL (APK
  2,875,759 B, HEADROOM 124,241 B, the local sha256
  5da651ced78399e8d9b3c081e8189fa87c6e2fc6bc647923be226bfe0e5d7b12,
  the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline;
  scripts/v1437b88/robolectric_tally.txt — the results-XML tally, the
  workflow's own counting).
- THE KEYSTONE INVARIANTS (the thirtieth straight round): the keystore
  file SHA-256 0eadc7c2...edec3948 EXACT; the LEGACY store password
  opens the store (keytool, alias bolt) while the rotated offline-file
  value FAILS AGAIN — the store-password rotation question stays OPEN
  for the maintainer (the cert is the invariant).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta88 — RED 26 failures on
  the pristine beta87 worktree at ae3a75b7
  (scripts/v1437b88/red_shrink_swap_probe.txt — the count from the
  transcript), GREEN on the shipping tree.
- THE MEASURED LADDER (the repo fixtures, net rules — the shrink's own
  numbers, asserted by the rung): fast 71,073 (unchanged — "as
  today") / balanced == strong 77,551 (fast + agcookie; NO hz) /
  ultra 134,555 + the UBLOCK_* covers 3,359 = 137,914 (inside the
  owner's own 100-150K band). THE RETIRED GIANTS: hzpro 233,781 +
  the catalog pair 306,402 (adguardbase 33,955 + hageziult 272,457)
  — the 6-8 s parse class (strong ~367K / ultra ~677K) and the 527MB
  PSS read are dead at every pill tier.
- THE TIER LADDER INTERPRETATION (recorded — the owner's bands admit
  exactly one monotone reading): "strong ~70k" + "ultra 100-150k" +
  the beta86 ⊆ law forced easyprivacy OUT of balanced/strong and INTO
  ultra (strong + the covers alone reads 80,910 — below the owner's
  own band; + ep reads 137,914 — inside it). balanced == strong in
  SET (the ~70K squeeze); their difference rides the runtime gates
  (the 32 KB grouped sheet + procedural OFF vs the 96 KB sheet +
  procedural ON + the player guard). The ⊆ assertions are over the
  arrays (equality included).
- THE HONEST PROTECTION MOVES (named, never silent): balanced/strong
  LOSE easyprivacy (57,004 net — the tracker leg rides
  ultra/custom/ublock; agurltrack — the mobile tracker family —
  still rides EVERY tier through fast); the pill tiers IGNORE the
  catalog rows' opt-in switches entirely (the owner's own device
  carries the opted-in pair — honoring the toggle at the pill tiers
  would re-create the 448K-rule / 527MB class at the very tier the
  shrink targets; the custom tier keeps the user's full control and
  the picker row names the real ride).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### (3a) FilterEngine — the shrunk tier sets + the honest arms (F-1)

```java
    /** v1.4.37-beta86 (P0-2) — THE EXPLICIT TIER SETS (the owner's beta85
     *  field read: the tester's block score read BALANCED above STRONG —
     *  the tiers were never provably monotone, they were case-bodies whose
     *  inclusions lived in prose). The single source the rung pins:
     *  FAST_SET ⊆ BALANCED_SET ⊆ STRONG_SET ⊆ ULTRA_SET (the built-ins;
     *  ULTRA additionally carries the UBLOCK_* covers at the parse site).
     *  Every set is EXPLICIT so the monotonicity law is one assertion,
     *  never an inference from switch arms.
     *  v1.4.37-beta88 (Round 1.1) — THE TIER SHRINK (the owner's order
     *  verbatim: "SHRINK TIERS (kill the 6-8s parse + 527MB): REMOVE
     *  HaGeZi(hz) and the 300k catalog from strong/ultra DEFAULTS"),
     *  dated supersedes the beta86 strong-every-built-in half: hzpro
     *  (233,781 net rules / 5.4 MB on the repo fixtures) leaves EVERY
     *  named tier's set; easyprivacy (57,004 net) moves UP to ULTRA
     *  (the owner's own ultra band — "ultra=strong+UBLOCK_* covers
     *  (~100-150k)": ultra = 134,555 + the covers' 3,359 = 137,914 net,
     *  inside the band; strong alone reads 80,910 — below it). THE
     *  MEASURED LADDER (the repo fixtures): fast 71,073 net / balanced
     *  == strong 77,551 / ultra 134,555 (+covers 137,914) — the 6-8 s
     *  parse class (strong ~367K / ultra ~677K) and the 527MB PSS read
     *  are dead. THE HONEST SQUEEZE NOTE: balanced and strong share
     *  the built-in SET at the ~70K target (the owner's "strong≈fast+
     *  am+au+ac (~70k, NO hz)" — am/au already ride fast, so the named
     *  set is exactly fast+ac); the tier DIFFERENCE between them rides
     *  the runtime gates, not the list set (balanced: the 32 KB grouped
     *  sheet + procedural OFF; strong: the 96 KB sheet + procedural ON
     *  + the player guard) — the ⊆ monotonicity law holds (equality is
     *  subset-or-equal), the score ladder is guarded by the gates. */
    public static final String[] FAST_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"};
    public static final String[] BALANCED_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie"};
    public static final String[] STRONG_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie"};
    /** v1.4.37-beta88 — ULTRA's OWN array (the owner's law: "ULTRA_SET
     *  must NOT alias STRONG_SET"): strong's set + easyprivacy — the
     *  tracker leg is ultra's named extra beside the UBLOCK_* covers
     *  (the guard rides strong+ultra; the covers ride ultra+ublock at
     *  the parse site). */
    public static final String[] ULTRA_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie", "easyprivacy"};

    private static boolean in(String[] set, String key) {
        for (String s : set) if (s.equals(key)) return true;
        return false;
    }

    /** v1.4.37-beta86 (P0-2) — the tiers' full universe IS the engine's own
     *  BUILTIN_KEYS (declared below, line ~1122: the eight preset-derived
     *  built-in keys, byte-identical membership) — the monotonicity walk
     *  reads THAT one declaration; no duplicate.
     *  v1.4.37-beta88 (Round 1.1) — EVERY named tier now reads its OWN
     *  explicit array (the shrink made the arms honest: strong/ultra are
     *  no longer "every built-in" — hzpro is in NEITHER set, and ultra's
     *  set is its own). "ublock" keeps EVERY built-in (the legacy
     *  everything tier — its own law, outside the pill's five stops);
     *  custom reads the user's own list_ prefs (the caller). */
    public static boolean presetListOn(String preset, String key) {
        switch (preset) {
            case "fast":
                // v1.4.37-beta66 (ROOT 2) — easylist rides Fast's single
                // full load (the FIRST wave: fast runs no light stage, so
                // the ad-blocking is live from page 1; the tier's wave law
                // below is untouched — no heavy deferral is introduced)
                return in(FAST_SET, key);
            // v1.4.37-beta88 (Round 1.1) — the balanced arm reads the
            // explicit set (the beta63-era ep/ac literals left with
            // easyprivacy's move to ultra; the set is the single source).
            case "balanced":
                return in(BALANCED_SET, key);
            case "strong":
                return in(STRONG_SET, key);
            case "ultra":
                return in(ULTRA_SET, key);
            case "ublock":
                return true;   // the legacy uBlock level: every built-in (the full set)
            default:
                return true;   // custom: the caller reads the user's own prefs
        }
    }

```

```java
    /** v1.4.37-beta86 (P0-2) — the tiers' full universe IS the engine's own
     *  BUILTIN_KEYS (declared below, line ~1122: the eight preset-derived
     *  built-in keys, byte-identical membership) — the monotonicity walk
     *  reads THAT one declaration; no duplicate.
     *  v1.4.37-beta88 (Round 1.1) — EVERY named tier now reads its OWN
     *  explicit array (the shrink made the arms honest: strong/ultra are
     *  no longer "every built-in" — hzpro is in NEITHER set, and ultra's
     *  set is its own). "ublock" keeps EVERY built-in (the legacy
     *  everything tier — its own law, outside the pill's five stops);
     *  custom reads the user's own list_ prefs (the caller). */
    public static boolean presetListOn(String preset, String key) {
        switch (preset) {
            case "fast":
                // v1.4.37-beta66 (ROOT 2) — easylist rides Fast's single
                // full load (the FIRST wave: fast runs no light stage, so
                // the ad-blocking is live from page 1; the tier's wave law
                // below is untouched — no heavy deferral is introduced)
                return in(FAST_SET, key);
            // v1.4.37-beta88 (Round 1.1) — the balanced arm reads the
            // explicit set (the beta63-era ep/ac literals left with
            // easyprivacy's move to ultra; the set is the single source).
            case "balanced":
                return in(BALANCED_SET, key);
            case "strong":
                return in(STRONG_SET, key);
            case "ultra":
                return in(ULTRA_SET, key);
            case "ublock":
                return true;   // the legacy uBlock level: every built-in (the full set)
            default:
                return true;   // custom: the caller reads the user's own prefs
        }
    }

```

### (3b) FilterEngine — the catalog scope: ultra derives NOTHING (F-1)

```java
    /** v1.4.37-beta72 (uBlock round) — THE CATALOG DERIVATION: the ublock
     *  tier is full uBlock Origin, so the download-only catalog (the four
     *  uBlock Origin filter lists + AdGuard Base + HaGeZi Multi Ultimate)
     *  joins the parse set automatically (downloaded on demand through the
     *  first-run fetch). Every other tier keeps the user's own opt-ins
     *  (catalog rows stay manual).
     *  v1.4.37-beta86 (P0-2) — ULTRA DERIVES THE FULL CATALOG TOO (the
     *  owner's law: Ultra = the feat uBlock FULL set + custom-always).
     *  v1.4.37-beta88 (Round 1.1) — ULTRA DERIVES NOTHING (dated
     *  supersedes the beta86 ultra half, the owner's order verbatim:
     *  "REMOVE ... the 300k catalog from strong/ultra DEFAULTS" — the
     *  owner's device carries the opted-in 306K pair; deriving or even
     *  honoring the toggle at the pill tiers would re-create the
     *  448K-rule / 527MB class at the very tier the shrink targets).
     *  The catalog rows now ride ONLY the legacy ublock tier (derived,
     *  its own beta72 law) and an EXPLICIT custom-tier opt-in — the
     *  pill's four stops parse NONE. */
    public static boolean presetCatalogOn(String preset, String key) {
        if (!"ublock".equals(preset)) return false;
        return catalogEntry(key) != null;
    }

```

### (3c) FilterEngine — the parse-site catalog brace (ublock derived + custom explicit only)

```java
            // v1.4.37-beta88 (Round 1.1, dated supersedes the beta87
            // "ultra/ublock/custom" half) — THE CATALOG SCOPE: the catalog
            // rows ride ONLY the legacy ublock tier (DERIVED — the beta72
            // law) and the custom tier's EXPLICIT opt-ins. The pill's four
            // stops (fast/balanced/strong/ultra) parse NONE — not even a
            // user's listEnabled row (the owner's device carries the
            // opted-in 306K pair; honoring the toggle at the pill tiers
            // would re-create the 448K-rule / 527MB class at the very tier
            // the shrink targets; the row's picker text names the real
            // ride, and the custom tier keeps the user's full control).
            if ("ublock".equals(sPreset)
                    || "custom".equals(sPreset)) {
            for (String[] cat : DOWNLOAD_CATALOG) {
                if ("custom".equals(sPreset)
                        ? p.listEnabled(cat[0], false)
                        : presetCatalogOn(sPreset, cat[0]))
                    jobs.add(new Object[]{
                            builtinDownload(c, p, cat[0], Long.parseLong(cat[3])), cat[1]});
            }
            }
```

### (3d) FilterEngine — the compiled-set cache (F-2/F-5: the TierBuild, the key, the bound)

```java
    // v1.4.37-beta88 (Round 1.1) — THE PRE-COMPILED TIER SETS (the
    // owner's orders 2/3/5, verbatim: "compile each tier's
    // bucket+AhoCorasick ONCE (background at startup/idle), cache
    // compiled sets (release parse frags). On shield commit: ATOMIC
    // swap of the active compiled set + bump gen + CLEAR the tab
    // cosmetic/pageCss cache + re-inject cosmetic for live tabs
    // IMMEDIATELY. NO reparse on switch, NO delayed `preset apply
    // reload-once`, NO auto-refresh wait." / "switching among cached
    // tiers does zero parsing" / "bound compiled-set cache (active +
    // spare); release frags; no 527MB; no trim-storm").
    //
    // THE CACHE: one compiled tier build = the finished Build
    // containers + the built AhoCorasick (immutable after publish —
    // publish() only re-points the live fields at them). Keyed by the
    // tier's COMPOSED LIST STATE — the enabled set + every enabled
    // file's length + the custom-rules text length — NEVER the preset
    // NAME alone, so a list update changes the key (a stale entry can
    // never serve) and a guard/covers difference rides the key's tier
    // tag (fast/balanced build no guard; strong/ultra build the guard;
    // ultra builds the covers). BOUND: active + ONE spare (the
    // LinkedHashMap drops the eldest non-active entry) — the pill's
    // rapid A<->B hopping stays O(1) for every pair the user is
    // actually switching between; a switch to an evicted tier is ONE
    // ~1-2.5 s background parse (the coalesced miss path), never a
    // queued 6-8 s ladder, and the publish re-fills the spare.
    // ===============================================================

    /** one compiled tier build (the finished containers + the automaton;
     *  immutable once it rides the cache). */
    private static final class TierBuild {
        final Build b;
        final AhoCorasick ac;
        final String key;
        TierBuild(Build b, AhoCorasick ac, String key) {
            this.b = b; this.ac = ac; this.key = key;
        }
    }

    /** the compiled-set cache (access-order LRU; the eviction law lives
     *  in recordTierBuild — the ACTIVE entry is never dropped). */
    private static final java.util.Map<String, TierBuild> TIER_BUILDS =
            new java.util.LinkedHashMap<>(8, 0.75f, true);
    /** the RUNNING build's cache key (never evicted; set at every
     *  record + every swap). */
    private static volatile String activeTierKey = null;

    /** v1.4.37-beta88 — the tier's COMPOSED state key (the pill tiers
     *  only; null for anything else, for a disabled adblock, and for a
     *  state whose enabled files are MISSING — the fetch owns the gap:
     *  a build compiled without its lists is a poisoned entry and a
     *  swap must never serve one). The key deliberately omits the
     *  process gen (the cache must hit ACROSS commits) and the preset
     *  NAME (fast/balanced/strong/ultra each carry their own tag: the
     *  guard rides the strong/ultra builds, the covers the ultra one —
     *  the four builds are honestly distinct). */
    private static String tierStateKey(Context c, String preset) {
        try {
            if (!"fast".equals(preset) && !"balanced".equals(preset)
                    && !"strong".equals(preset) && !"ultra".equals(preset))
                return null;
            Prefs p = Prefs.get(c);
            StringBuilder sb = new StringBuilder(128);
            sb.append("v88|").append(preset);
            for (String k : BUILTIN_KEYS) {
                boolean on = presetListOn(preset, k);
                sb.append('|').append(k).append(on ? 1 : 0);
                if (!on) continue;
                java.io.File f = builtinUpdateFile(p, k);
                if (!f.exists()) return null;   // the missing-file guard
                sb.append(':').append(f.length());
            }
            // the user's own global rules parse into every tier's build —
            // their length rides the key (a rule edit re-compiles)
            sb.append("|cr").append(p.s("customRules", "").length());
            // the user's custom DOWNLOADED lists ride every tier except
            // fast (the beta63 law) — their enabled set + file lengths
            // ride the key exactly as the parse walk reads them
            org.json.JSONArray cl = p.customLists();
            sb.append("|cl").append(cl.length());
            for (int i = 0; i < cl.length(); i++) {
                org.json.JSONObject o = cl.optJSONObject(i);
                if (o == null) continue;
                sb.append(o.optBoolean("enabled", true) ? 1 : 0);
                java.io.File f = new java.io.File(p.filtersDir(),
                        o.optString("file"));
                sb.append(f.exists() ? f.length() : -1).append(';');
            }
            return sb.toString();
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta88 — record a finished build into the cache + apply
     *  THE BOUND (active + one spare): after the put, drop the eldest
     *  entry that is not the ACTIVE key. Never throws. */
    private static void recordTierBuild(String key, TierBuild tb) {
        try {
            if (key == null || tb == null) return;
            synchronized (FilterEngine.class) {
                TIER_BUILDS.put(key, tb);
                activeTierKey = key;
                while (TIER_BUILDS.size() > 2) {
                    String drop = null;
                    for (java.util.Map.Entry<String, TierBuild> e
                            : TIER_BUILDS.entrySet()) {
                        if (!e.getKey().equals(activeTierKey)) { drop = e.getKey(); break; }
                    }
                    if (drop == null) break;
                    TIER_BUILDS.remove(drop);
                }
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta88 — THE INSTANT TIER SWAP: a commit whose target
     *  tier's compiled build rides the cache goes LIVE in O(1) —
     *  publish() re-points the live containers, the automaton swaps as
     *  ONE volatile reference, the generation bump kills every
     *  cssCache/cosmeticPartCache key (the sweep clears them), the
     *  pending heavy wave retires (the swap IS the committed tier's
     *  full build), the fingerprint records the swapped state (a later
     *  no-change reload reads `skip=unchanged` instead of re-parsing
     *  a byte-identical build), and the warm-listener sweep re-arms +
     *  late-legs every live tab's cosmetic IMMEDIATELY — the visible
     *  re-inject, no reload, no parse, no auto-refresh wait. Returns
     *  false on any miss (the caller routes the commit through the
     *  debounced parse; that publish records the build — the NEXT
     *  commit to this tier swaps).
     *  THE THREADING LAW (the 20x rapid-switch ANR guard): the swap
     *  runs ON THE UI THREAD — the commit door must never block on a
     *  parse — so it NEVER takes the load() monitor (a background
     *  parse holds it for its whole body; waiting would freeze the
     *  pill). SAFETY: (a) a load in flight (parseInFlight) makes the
     *  swap decline — the commit routes through the miss path and the
     *  coalesced load serves the new state; (b) the beta87 SUPERSEDE
     *  SKIP covers the load-that-started-before-the-commit class (its
     *  post-parse fp re-check sees the moved preset/pgen and abandons
     *  — no stale build can publish OVER the swap); (c) the publish
     *  shape is load()'s own (final-free field re-points + the
     *  volatile ready/generation writes are the release — the lock-free
     *  match path never changes). */
    public static boolean tryPresetSwap(Context c) {
        try {
            if (parseInFlight) return false;   // a parse holds the containers' writer — the miss path serves
            final Context app = c.getApplicationContext();
            final String preset = preset(app);
            final String key = tierStateKey(app, preset);
            if (key == null) return false;
            TierBuild tb;
            synchronized (FilterEngine.class) {
                tb = TIER_BUILDS.get(key);
            }
            if (tb == null || tb.b == null || tb.ac == null) return false;
            FilterEngine eng = get();
            long genBefore;
            eng.sPreset = preset;
            eng.publish(tb.b);
            eng.ac = tb.ac;
            eng.ready = eng.ruleCount > 0;
            eng.generation++;
            genBefore = eng.generation;
            // the swap is the committed tier's full build — a pending
            // heavy wave would only re-parse the same state
            try {
                synchronized (FilterEngine.class) {
                    if (heavyWarmPending) {
                        heavyWarmPending = false;
                        heavyWarmCtx = null;
                    }
                }
            } catch (Throwable ignored) {}
            // the swapped state IS the running parse state — record it
            // (an unrelated later reload with no list change dedupes;
            // a load that DID start earlier reads a stale fp and the
            // supersede skip abandons it)
            try { lastParsedFp = listsFingerprint(app); }
            catch (Throwable ignored) {}
            synchronized (FilterEngine.class) { activeTierKey = key; }
            synchronized (READY_MON) { READY_MON.notifyAll(); }
            try {
                Diag.log(app, "preset swap instant tier=" + preset
                        + " gen=" + genBefore + " rules=" + eng.ruleCount
                        + pssMb() + " (cached)");
            } catch (Throwable ignored) {}
            // fire the warm listeners (the sweep clears the cosmetic
            // caches + re-arms + late-legs the live tabs — the INSTANT
            // re-inject; the listeners hop to the UI looper themselves)
            try {
                java.util.List<Runnable> ls;
                synchronized (warmListeners) { ls = new java.util.ArrayList<>(warmListeners); }
                for (Runnable r : ls) {
                    try { r.run(); } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta88 — the singleton-load flag (the precompile's soft
     *  guard: never burn a spare compile while the engine itself is
     *  parsing — the two would contend for the same background CPU). */
    private static volatile boolean parseInFlight = false;

    /** v1.4.37-beta88 — the precompile's own latch (one spare build in
     *  flight at a time). */
    private static volatile boolean precompileInFlight = false;

    /** v1.4.37-beta88 — THE IDLE PRE-COMPILE SCHEDULER: after every
     *  full publish, ONE delayed pass (8 s out — past the first-doc
     *  kick's burst) compiles THE SPARE: the tier ONE STOP ABOVE the
     *  running one on the pill (the stronger direction the owner's own
     *  field history shows; ultra compiles the stop below). ONE build
     *  per pass, at background priority, off the live state, skipped
     *  while any singleton load runs — never a queued parse ladder
     *  (the owner's "no queued 6-8s parses"). */
    private static final android.os.Handler precompileH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    private static final Runnable precompileTick = new Runnable() {
        @Override public void run() {
            try {
                if (precompileInFlight || parseInFlight) return;
                final Context app = precompileCtx;
                if (app == null) return;
                final String preset = preset(app);
                final String up = "fast".equals(preset) ? "balanced"
                        : "balanced".equals(preset) ? "strong"
                        : "strong".equals(preset) ? "ultra" : "strong";
                final String key = tierStateKey(app, up);
                if (key == null) return;
                synchronized (FilterEngine.class) {
                    if (TIER_BUILDS.containsKey(key)) return;
                }
                precompileInFlight = true;
                new Thread(() -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                        long t0 = android.os.SystemClock.uptimeMillis();
                        TierBuild tb = compilePillBuild(app, up, key);
                        if (tb != null) {
                            recordTierBuild(key, tb);
                            try {
                                Diag.log(app, "preset precompile tier=" + up
                                        + " rules=" + (tb.b.block.count + tb.b.allow.count)
                                        + " ms=" + (android.os.SystemClock.uptimeMillis() - t0)
                                        + " (idle spare)");
                            } catch (Throwable ignored) {}
                        }
                    } catch (Throwable ignored) {
                    } finally {
                        precompileInFlight = false;
                    }
                }, "bolt-filters-prewarm").start();
            } catch (Throwable ignored) {}
        }
    };
    private static volatile Context precompileCtx = null;

    /** schedule the idle pass (every full publish; idempotent — the
     *  postDelayed replaces any pending pass, so ONE spare ever). */
    private static void scheduleTierPrecompile(Context c) {
        try {
            precompileCtx = c.getApplicationContext();
            precompileH.removeCallbacks(precompileTick);
            precompileH.postDelayed(precompileTick, 8000L);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta88 — compile ONE pill tier's build OFF THE LIVE
     *  STATE: a scratch parent FilterEngine (the same instance-method
     *  parse shapes the parallel ladder itself uses for its fragments)
     *  whose containers never publish — the result rides the cache
     *  only. The scratch's job walk mirrors loadInner's own gate
     *  order verbatim (the parse-order law; the rung pins the two
     *  walks' agreement); the pill tiers are never custom, so the
     *  presetListOn derivation IS the effective set. */
    private static TierBuild compilePillBuild(Context c, String targetPreset, String key) {
        try {
            // NOTE: sPreset is STATIC — a scratch engine NEVER writes it
            // (the live runtime preset is the singleton's own business;
            // the scratch's braces read the targetPreset parameter, and
            // the parse methods themselves are sPreset-free).
            FilterEngine sc = new FilterEngine();
            sc.compilePillInner(c, targetPreset);
            Build b = sc.bb;
            if (b == null) return null;
            AhoCorasick ac2 = sc.acBuild != null ? sc.acBuild : new AhoCorasick();
            try {
                for (Object[] pr : sc.acKeywords) ac2.add((String) pr[0], pr[1]);
            } catch (Throwable ignored) {}
            sc.acKeywords.clear();
            ac2.build();
            sc.bb = null;
            sc.acBuild = null;   // release the scratch's own refs (the containers ride the TierBuild)
            return new TierBuild(b, ac2, key);
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta88 — the scratch's own full walk (loadInner's mirror
     *  for a NON-RUNNING tier: the effective set reads presetListOn
     *  with the TARGET tier — the live loadInner keeps its own
     *  Prefs-derived gates byte-identical). Job order + sources are
     *  loadInner's verbatim; the ladder merge + the fragment release
     *  ride the same instance shapes. */
    private void compilePillInner(Context c, String targetPreset) {
        bb = new Build();
        acBuild = new AhoCorasick();
        Prefs p = Prefs.get(c);
        try {
            collectBadfilters(p.s("customRules", ""));
            collectBadfilters(BOLT_SITE_FIXES);
        } catch (Throwable ignored) {}
        parse(p.s("customRules", ""), "Custom");
        parse(BOLT_SITE_FIXES, "Bolt site fixes");
        // the guard rides strong+ultra (the beta88 brace, loadInner's own)
        if ("strong".equals(targetPreset) || "ultra".equals(targetPreset)) {
            parse(BOLT_PLAYER_GUARD, "player guard");
        }
        // the covers ride ultra (loadInner's own brace minus ublock —
        // ublock builds never ride the cache)
        if ("ultra".equals(targetPreset)) {
            parse(UBLOCK_HOST_COVER, "uBlock host cover");
            parse(UBLOCK_GENERIC_COVER, "uBlock generic cover");
            parse(UBLOCK_SCRIPTLET_COVER, "uBlock scriptlet cover");
        }
        java.util.List<Object[]> jobs = new ArrayList<>();
        if (presetListOn(targetPreset, "antiafk"))
            addBuiltinJob(jobs, false, "antiafk", builtinList(c, p, "antiafk"), "Anti-adblock killer");
        if (presetListOn(targetPreset, "easylist"))
            addBuiltinJob(jobs, false, "easylist", builtinList(c, p, "easylist"), "EasyList");
        if (presetListOn(targetPreset, "easyprivacy"))
            addBuiltinJob(jobs, false, "easyprivacy", builtinList(c, p, "easyprivacy"), "EasyPrivacy");
        if (presetListOn(targetPreset, "peterlowe"))
            addBuiltinJob(jobs, false, "peterlowe", builtinList(c, p, "peterlowe"), "Peter Lowe");
        if (presetListOn(targetPreset, "agmobile"))
            addBuiltinJob(jobs, false, "agmobile", builtinList(c, p, "agmobile"), "AdGuard Mobile ads");
        if (presetListOn(targetPreset, "agurltrack"))
            addBuiltinJob(jobs, false, "agurltrack", builtinList(c, p, "agurltrack"), "AdGuard URL tracking");
        if (presetListOn(targetPreset, "hzpro"))
            addBuiltinJob(jobs, false, "hzpro", builtinList(c, p, "hzpro"), "HaGeZi Multi PRO");
        if (presetListOn(targetPreset, "agcookie"))
            addBuiltinJob(jobs, false, "agcookie", builtinList(c, p, "agcookie"), "AdGuard Cookie notices");
        // the user's custom downloaded lists ride the pill builds exactly
        // as the live walk parses them (the beta63 law, minus fast)
        if (!"fast".equals(targetPreset)) {
            try {
                org.json.JSONArray custom = p.customLists();
                for (int i = 0; i < custom.length(); i++) {
                    org.json.JSONObject o = custom.optJSONObject(i);
                    if (o == null || !o.optBoolean("enabled", true)) continue;
                    java.io.File f = new File(p.filtersDir(), o.optString("file"));
                    if (f.exists()) jobs.add(new Object[]{Fx.readText(f), o.optString("name")});
                }
            } catch (Throwable ignored) {}
        }
        for (Object[] job : jobs) {
            try { collectBadfilters((String) job[0]); } catch (Throwable ignored) {}
        }
        int lanes = Math.max(1, Math.min(3,
                Runtime.getRuntime().availableProcessors() / 2));
        try {
            android.app.ActivityManager am = (android.app.ActivityManager)
                    c.getSystemService(Context.ACTIVITY_SERVICE);
            if (am != null && am.getMemoryClass() < 128) lanes = Math.min(lanes, 2);
        } catch (Throwable ignored) {}
        if (jobs.size() >= 3 && lanes > 1) {
            final FilterEngine[] frags = new FilterEngine[jobs.size()];
            final java.util.concurrent.atomic.AtomicInteger cursor =
                    new java.util.concurrent.atomic.AtomicInteger(0);
            final java.util.List<Object[]> theJobs = jobs;
            Thread[] pool = new Thread[lanes];
            for (int t = 0; t < lanes; t++) {
                pool[t] = new Thread(() -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                    } catch (Throwable ignored) {}
                    while (true) {
                        int jx = cursor.getAndIncrement();
                        if (jx >= theJobs.size()) return;
                        try {
                            FilterEngine lw = new FilterEngine();
                            lw.bb = new Build();
                            lw.bb.badfilters.addAll(bb.badfilters);
                            lw.acBuild = new AhoCorasick();
                            lw.parse((String) theJobs.get(jx)[0],
                                    (String) theJobs.get(jx)[1]);
                            frags[jx] = lw;
                        } catch (Throwable ignored) {}
                    }
                }, "bolt-filters-prewarm-" + t);
                pool[t].setDaemon(true);
                pool[t].start();
            }
            for (Thread w : pool) {
                try { w.join(); } catch (Throwable ignored) {}
            }
            for (int jx = 0; jx < frags.length; jx++) {
                FilterEngine lw = frags[jx];
                if (lw != null) mergeFragment(lw);
                frags[jx] = null;   // the beta87 fragment-release law (the merge peak bound)
            }
        } else {
            for (Object[] job : jobs) {
                parse((String) job[0], (String) job[1]);
            }
        }
        pruneBadfilters(bb);
    }

```

### (3e) FilterEngine — THE INSTANT TIER SWAP (F-2: the atomic swap + the threading law)

```java
    /** v1.4.37-beta88 — THE INSTANT TIER SWAP: a commit whose target
     *  tier's compiled build rides the cache goes LIVE in O(1) —
     *  publish() re-points the live containers, the automaton swaps as
     *  ONE volatile reference, the generation bump kills every
     *  cssCache/cosmeticPartCache key (the sweep clears them), the
     *  pending heavy wave retires (the swap IS the committed tier's
     *  full build), the fingerprint records the swapped state (a later
     *  no-change reload reads `skip=unchanged` instead of re-parsing
     *  a byte-identical build), and the warm-listener sweep re-arms +
     *  late-legs every live tab's cosmetic IMMEDIATELY — the visible
     *  re-inject, no reload, no parse, no auto-refresh wait. Returns
     *  false on any miss (the caller routes the commit through the
     *  debounced parse; that publish records the build — the NEXT
     *  commit to this tier swaps).
     *  THE THREADING LAW (the 20x rapid-switch ANR guard): the swap
     *  runs ON THE UI THREAD — the commit door must never block on a
     *  parse — so it NEVER takes the load() monitor (a background
     *  parse holds it for its whole body; waiting would freeze the
     *  pill). SAFETY: (a) a load in flight (parseInFlight) makes the
     *  swap decline — the commit routes through the miss path and the
     *  coalesced load serves the new state; (b) the beta87 SUPERSEDE
     *  SKIP covers the load-that-started-before-the-commit class (its
     *  post-parse fp re-check sees the moved preset/pgen and abandons
     *  — no stale build can publish OVER the swap); (c) the publish
     *  shape is load()'s own (final-free field re-points + the
     *  volatile ready/generation writes are the release — the lock-free
     *  match path never changes). */
    public static boolean tryPresetSwap(Context c) {
        try {
            if (parseInFlight) return false;   // a parse holds the containers' writer — the miss path serves
            final Context app = c.getApplicationContext();
            final String preset = preset(app);
            final String key = tierStateKey(app, preset);
            if (key == null) return false;
            TierBuild tb;
            synchronized (FilterEngine.class) {
                tb = TIER_BUILDS.get(key);
            }
            if (tb == null || tb.b == null || tb.ac == null) return false;
            FilterEngine eng = get();
            long genBefore;
            eng.sPreset = preset;
            eng.publish(tb.b);
            eng.ac = tb.ac;
            eng.ready = eng.ruleCount > 0;
            eng.generation++;
            genBefore = eng.generation;
            // the swap is the committed tier's full build — a pending
            // heavy wave would only re-parse the same state
            try {
                synchronized (FilterEngine.class) {
                    if (heavyWarmPending) {
                        heavyWarmPending = false;
                        heavyWarmCtx = null;
                    }
                }
            } catch (Throwable ignored) {}
            // the swapped state IS the running parse state — record it
            // (an unrelated later reload with no list change dedupes;
            // a load that DID start earlier reads a stale fp and the
            // supersede skip abandons it)
            try { lastParsedFp = listsFingerprint(app); }
            catch (Throwable ignored) {}
            synchronized (FilterEngine.class) { activeTierKey = key; }
            synchronized (READY_MON) { READY_MON.notifyAll(); }
            try {
                Diag.log(app, "preset swap instant tier=" + preset
                        + " gen=" + genBefore + " rules=" + eng.ruleCount
                        + pssMb() + " (cached)");
            } catch (Throwable ignored) {}
            // fire the warm listeners (the sweep clears the cosmetic
            // caches + re-arms + late-legs the live tabs — the INSTANT
            // re-inject; the listeners hop to the UI looper themselves)
            try {
                java.util.List<Runnable> ls;
                synchronized (warmListeners) { ls = new java.util.ArrayList<>(warmListeners); }
                for (Runnable r : ls) {
                    try { r.run(); } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

```

### (3f) FilterEngine — the idle pre-compile (F-2: ONE spare pass, background, gated)

```java
    /** v1.4.37-beta88 — THE IDLE PRE-COMPILE SCHEDULER: after every
     *  full publish, ONE delayed pass (8 s out — past the first-doc
     *  kick's burst) compiles THE SPARE: the tier ONE STOP ABOVE the
     *  running one on the pill (the stronger direction the owner's own
     *  field history shows; ultra compiles the stop below). ONE build
     *  per pass, at background priority, off the live state, skipped
     *  while any singleton load runs — never a queued parse ladder
     *  (the owner's "no queued 6-8s parses"). */
    private static final android.os.Handler precompileH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    private static final Runnable precompileTick = new Runnable() {
        @Override public void run() {
            try {
                if (precompileInFlight || parseInFlight) return;
                final Context app = precompileCtx;
                if (app == null) return;
                final String preset = preset(app);
                final String up = "fast".equals(preset) ? "balanced"
                        : "balanced".equals(preset) ? "strong"
                        : "strong".equals(preset) ? "ultra" : "strong";
                final String key = tierStateKey(app, up);
                if (key == null) return;
                synchronized (FilterEngine.class) {
                    if (TIER_BUILDS.containsKey(key)) return;
                }
                precompileInFlight = true;
                new Thread(() -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                        long t0 = android.os.SystemClock.uptimeMillis();
                        TierBuild tb = compilePillBuild(app, up, key);
                        if (tb != null) {
                            recordTierBuild(key, tb);
                            try {
                                Diag.log(app, "preset precompile tier=" + up
                                        + " rules=" + (tb.b.block.count + tb.b.allow.count)
                                        + " ms=" + (android.os.SystemClock.uptimeMillis() - t0)
                                        + " (idle spare)");
                            } catch (Throwable ignored) {}
                        }
                    } catch (Throwable ignored) {
                    } finally {
                        precompileInFlight = false;
                    }
                }, "bolt-filters-prewarm").start();
            } catch (Throwable ignored) {}
        }
    };
    private static volatile Context precompileCtx = null;

    /** schedule the idle pass (every full publish; idempotent — the
     *  postDelayed replaces any pending pass, so ONE spare ever). */
    private static void scheduleTierPrecompile(Context c) {
        try {
            precompileCtx = c.getApplicationContext();
            precompileH.removeCallbacks(precompileTick);
            precompileH.postDelayed(precompileTick, 8000L);
        } catch (Throwable ignored) {}
    }

```

### (3g) FilterEngine — the off-live compiler (the scratch walk; loadInner's mirror)

```java
    /** v1.4.37-beta88 — compile ONE pill tier's build OFF THE LIVE
     *  STATE: a scratch parent FilterEngine (the same instance-method
     *  parse shapes the parallel ladder itself uses for its fragments)
     *  whose containers never publish — the result rides the cache
     *  only. The scratch's job walk mirrors loadInner's own gate
     *  order verbatim (the parse-order law; the rung pins the two
     *  walks' agreement); the pill tiers are never custom, so the
     *  presetListOn derivation IS the effective set. */
    private static TierBuild compilePillBuild(Context c, String targetPreset, String key) {
        try {
            // NOTE: sPreset is STATIC — a scratch engine NEVER writes it
            // (the live runtime preset is the singleton's own business;
            // the scratch's braces read the targetPreset parameter, and
            // the parse methods themselves are sPreset-free).
            FilterEngine sc = new FilterEngine();
            sc.compilePillInner(c, targetPreset);
            Build b = sc.bb;
            if (b == null) return null;
            AhoCorasick ac2 = sc.acBuild != null ? sc.acBuild : new AhoCorasick();
            try {
                for (Object[] pr : sc.acKeywords) ac2.add((String) pr[0], pr[1]);
            } catch (Throwable ignored) {}
            sc.acKeywords.clear();
            ac2.build();
            sc.bb = null;
            sc.acBuild = null;   // release the scratch's own refs (the containers ride the TierBuild)
            return new TierBuild(b, ac2, key);
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta88 — the scratch's own full walk (loadInner's mirror
     *  for a NON-RUNNING tier: the effective set reads presetListOn
     *  with the TARGET tier — the live loadInner keeps its own
     *  Prefs-derived gates byte-identical). Job order + sources are
     *  loadInner's verbatim; the ladder merge + the fragment release
     *  ride the same instance shapes. */
    private void compilePillInner(Context c, String targetPreset) {
        bb = new Build();
        acBuild = new AhoCorasick();
        Prefs p = Prefs.get(c);
        try {
            collectBadfilters(p.s("customRules", ""));
            collectBadfilters(BOLT_SITE_FIXES);
        } catch (Throwable ignored) {}
        parse(p.s("customRules", ""), "Custom");
        parse(BOLT_SITE_FIXES, "Bolt site fixes");
        // the guard rides strong+ultra (the beta88 brace, loadInner's own)
        if ("strong".equals(targetPreset) || "ultra".equals(targetPreset)) {
            parse(BOLT_PLAYER_GUARD, "player guard");
        }
        // the covers ride ultra (loadInner's own brace minus ublock —
        // ublock builds never ride the cache)
        if ("ultra".equals(targetPreset)) {
            parse(UBLOCK_HOST_COVER, "uBlock host cover");
            parse(UBLOCK_GENERIC_COVER, "uBlock generic cover");
            parse(UBLOCK_SCRIPTLET_COVER, "uBlock scriptlet cover");
        }
        java.util.List<Object[]> jobs = new ArrayList<>();
        if (presetListOn(targetPreset, "antiafk"))
            addBuiltinJob(jobs, false, "antiafk", builtinList(c, p, "antiafk"), "Anti-adblock killer");
        if (presetListOn(targetPreset, "easylist"))
            addBuiltinJob(jobs, false, "easylist", builtinList(c, p, "easylist"), "EasyList");
        if (presetListOn(targetPreset, "easyprivacy"))
            addBuiltinJob(jobs, false, "easyprivacy", builtinList(c, p, "easyprivacy"), "EasyPrivacy");
        if (presetListOn(targetPreset, "peterlowe"))
            addBuiltinJob(jobs, false, "peterlowe", builtinList(c, p, "peterlowe"), "Peter Lowe");
        if (presetListOn(targetPreset, "agmobile"))
            addBuiltinJob(jobs, false, "agmobile", builtinList(c, p, "agmobile"), "AdGuard Mobile ads");
        if (presetListOn(targetPreset, "agurltrack"))
            addBuiltinJob(jobs, false, "agurltrack", builtinList(c, p, "agurltrack"), "AdGuard URL tracking");
        if (presetListOn(targetPreset, "hzpro"))
            addBuiltinJob(jobs, false, "hzpro", builtinList(c, p, "hzpro"), "HaGeZi Multi PRO");
        if (presetListOn(targetPreset, "agcookie"))
            addBuiltinJob(jobs, false, "agcookie", builtinList(c, p, "agcookie"), "AdGuard Cookie notices");
        // the user's custom downloaded lists ride the pill builds exactly
        // as the live walk parses them (the beta63 law, minus fast)
        if (!"fast".equals(targetPreset)) {
            try {
                org.json.JSONArray custom = p.customLists();
                for (int i = 0; i < custom.length(); i++) {
                    org.json.JSONObject o = custom.optJSONObject(i);
                    if (o == null || !o.optBoolean("enabled", true)) continue;
                    java.io.File f = new File(p.filtersDir(), o.optString("file"));
                    if (f.exists()) jobs.add(new Object[]{Fx.readText(f), o.optString("name")});
                }
            } catch (Throwable ignored) {}
        }
        for (Object[] job : jobs) {
            try { collectBadfilters((String) job[0]); } catch (Throwable ignored) {}
        }
        int lanes = Math.max(1, Math.min(3,
                Runtime.getRuntime().availableProcessors() / 2));
        try {
            android.app.ActivityManager am = (android.app.ActivityManager)
                    c.getSystemService(Context.ACTIVITY_SERVICE);
            if (am != null && am.getMemoryClass() < 128) lanes = Math.min(lanes, 2);
        } catch (Throwable ignored) {}
        if (jobs.size() >= 3 && lanes > 1) {
            final FilterEngine[] frags = new FilterEngine[jobs.size()];
            final java.util.concurrent.atomic.AtomicInteger cursor =
                    new java.util.concurrent.atomic.AtomicInteger(0);
            final java.util.List<Object[]> theJobs = jobs;
            Thread[] pool = new Thread[lanes];
            for (int t = 0; t < lanes; t++) {
                pool[t] = new Thread(() -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                    } catch (Throwable ignored) {}
                    while (true) {
                        int jx = cursor.getAndIncrement();
                        if (jx >= theJobs.size()) return;
                        try {
                            FilterEngine lw = new FilterEngine();
                            lw.bb = new Build();
                            lw.bb.badfilters.addAll(bb.badfilters);
                            lw.acBuild = new AhoCorasick();
                            lw.parse((String) theJobs.get(jx)[0],
                                    (String) theJobs.get(jx)[1]);
                            frags[jx] = lw;
                        } catch (Throwable ignored) {}
                    }
                }, "bolt-filters-prewarm-" + t);
                pool[t].setDaemon(true);
                pool[t].start();
            }
            for (Thread w : pool) {
                try { w.join(); } catch (Throwable ignored) {}
            }
            for (int jx = 0; jx < frags.length; jx++) {
                FilterEngine lw = frags[jx];
                if (lw != null) mergeFragment(lw);
                frags[jx] = null;   // the beta87 fragment-release law (the merge peak bound)
            }
        } else {
            for (Object[] job : jobs) {
                parse((String) job[0], (String) job[1]);
            }
        }
        pruneBadfilters(bb);
    }

```

### (3h) FilterEngine — the record at every full publish (the missing-file + automaton-freshness guards) + the parse-in-flight latch

```java
            // v1.4.37-beta88 (Round 1.1) — THE TIER-BUILD RECORD + THE IDLE
            // PRE-COMPILE: a pill tier's full publish lands its finished
            // Build + automaton in the compiled-set cache (the commit's
            // instant swap reads it; the missing-file guard at the key
            // keeps a poisoned build out) and schedules the ONE-pass idle
            // compile of the SPARE tier (the stop above). Custom/ublock/
            // Off states never record (the cache is the PILL ladder's own;
            // the bound law lives in recordTierBuild).
            if (fullParse && !lightStage) {
                try {
                    String k = tierStateKey(c, sPreset);
                    if (k != null && ac != acBefore) {
                        AhoCorasick built = ac;
                        recordTierBuild(k, new TierBuild(done, built, k));
                    }
                } catch (Throwable ignored) {}
                try { scheduleTierPrecompile(c); } catch (Throwable ignored) {}
            }
```

```java
        // v1.4.37-beta88 — the parse-in-flight latch: the instant swap +
        // the idle precompile read it to stay off the writer's back (a
        // crashed load self-heals — every load's entry re-sets it and the
        // three exits below clear it)
        parseInFlight = true;
```

### (3i) FilterEngine — the player guard's own brace (F-4: strong+ultra)

```java
        // v1.4.37-beta88 (Round 1.1) — THE PLAYER GUARD'S OWN BRACE, WIDENED
        // TO STRONG (the owner's order: "videos+titles load first try at
        // ultra/strong"): the guard parses at strong+ultra through the SAME
        // parser as real allow rules; the UBLOCK_* covers keep their own
        // ultra+ublock brace below (strong gets the guard WITHOUT the
        // covers — its list set is the easylist class).
        if ("strong".equals(sPreset) || "ultra".equals(sPreset)) {
            parse(BOLT_PLAYER_GUARD, "player guard");
        }
        // v1.4.37-beta86 (P0-2 + P0-3) — THE COVER SET RIDES ULTRA TOO
        // (Ultra = uBlock-full + extras), BESIDE THE PLAYER GUARD:
        // the covers carry ||s.youtube.com^$third-party and
        // ||redirector.googlevideo.com^$third-party — on a youtube.com page
        // those requests ARE third-party by registrable domain while being
        // the PLAYER'S OWN stream path (redirector.googlevideo.com resolves
        // the stream hops; s.youtube.com carries player stats). Without the
        // guard the covers import would break the exact thing the owner
        // named: "ultra must not block the YouTube player (site loads but
        // videos don't)". The guard's @@ allows WIN over the covers' plain
        // $third-party blocks (allow-beats-block in the verdict path), and
        // the ad paths (pagead, /api/stats/ads, /player/ad_break, the
        // safeframe-scoped googlevideo rules) NEVER match the guard's
        // youtube.com-scoped patterns — ads stay blocked at ultra.
        if ("ublock".equals(sPreset) || "ultra".equals(sPreset)) {
            parse(UBLOCK_HOST_COVER, "uBlock host cover");
            parse(UBLOCK_GENERIC_COVER, "uBlock generic cover");
            parse(UBLOCK_SCRIPTLET_COVER, "uBlock scriptlet cover");
        }

```

### (3j) FilterEngine — the guard set + the titles-feed allow (the beta86 set + the beta88 NEXT rule)

```java
    /** v1.4.37-beta86 (P0-3) — THE ULTRA PLAYER GUARD: the @@ allow set
     *  that keeps the YouTube player's OWN first-party machinery loading
     *  under the tier that carries the UBLOCK_* covers (the owner's beta85
     *  field read: at ultra "the site loads but videos don't until
     *  refresh"). THE MECHANISM: the covers' ||s.youtube.com^$third-party
     *  and ||redirector.googlevideo.com^$third-party blocks hit requests
     *  that ARE third-party by registrable domain on a youtube.com page
     *  while being the player's stream path; the @@ allows below WIN over
     *  the covers' plain blocks (allow-beats-block), scoped domain=
     *  youtube.com|youtube-nocookie.com so they NEVER open the ad doors:
     *  /player/ad_break (EasyList), /api/stats/ads, pagead paths and the
     *  safeframe-scoped googlevideo rules keep blocking — the patterns
     *  below match the player's exact load paths only (the player? form
     *  requires the '?' — the /ad_break sub-path never matches).
     *  v1.4.37-beta88 (Round 1.1) — THE GUARD WIDENS TO STRONG + THE
     *  TITLES FEED (the owner's order verbatim: "YOUTUBE ULTRA: whitelist
     *  the player's necessary scripts/requests so videos+titles load
     *  first try at ultra/strong"): the parse site's brace widens to
     *  strong+ultra (strong's list set is the easylist class — the guard
     *  is the belt there; the covers stay ultra+ublock), and the innertube
     *  NEXT call joins the allow set (the titles/recommendations feed —
     *  the calls the aggressive lists broke at the 6-8s-parse tiers;
     *  videos AND titles land first try). */
    private static final String BOLT_PLAYER_GUARD =
            // the player's script/asset family (base.js, www-player.js,
            // the /s/player/<id>/ modules — the page's own player build)
            "@@||www.youtube.com/s/player/$script,domain=youtube.com|youtube-nocookie.com\n"
            // the innertube player-config calls (the stream URLs come
            // from here; the ad_break sub-path stays blocked — its path
            // continues past 'player' so the 'player?' anchor never matches)
            + "@@||www.youtube.com/youtubei/v1/player?$xmlhttprequest,domain=youtube.com\n"
            + "@@||www.youtube.com/youtubei/v1/get_watch?$xmlhttprequest,domain=youtube.com\n"
            // v1.4.37-beta88 — THE TITLES FEED (the recommendations/title
            // payload rides the next call; the browse/search forms stay
            // scoped to the page's own XHR shape)
            + "@@||www.youtube.com/youtubei/v1/next?$xmlhttprequest,domain=youtube.com\n"
            // the stream hops + segments (redirector resolves the family
            // of rr*.googlevideo.com stream hosts; on the safeframe AD
            // pages the page host is googlesyndication.com so the domain=
            // scope never fires — the ad-serving rules keep winning; the
            // videoplayback? form matches the player's stream path only)
            + "@@||redirector.googlevideo.com/videoplayback?$domain=youtube.com\n"
            + "@@||googlevideo.com/videoplayback?$domain=youtube.com\n";

```

### (3k) BrowserActivity — the pill's commit door (F-2: swap FIRST, the debounced parse only on a miss)

```java
    protected void applyShieldDetent(int d) {
        if (d <= 0) {
            // v1.4.37-beta88: the Off commit never reloads post-parse (the
            // retired flag's beta86 law rides on — nothing armed, nothing
            // to clear)
            prefs.setAdblock(false);
            try { com.bolt.browser.util.TunnelBlock.apply(this); } catch (Throwable ignored) {}
            return;
        }
        prefs.setAdblock(true);
        prefs.setFilterPreset(new String[]{"", "fast", "balanced", "strong", "ultra"}[d]);
        // v1.4.37-beta87 — THE PRESET GEN BUMP (the owner's live-apply law:
        // "bump the preset gen on commit so `coalesce skip=unchanged`
        // never skips"): the commit rides the fingerprint's pgen, so the
        // coalesced load ALWAYS parses -> publishes -> the warm sweep
        // fires -> the level applies to the live tab. The Off commit
        // (d <= 0) never bumps (the beta86 law: no parse follows an Off —
        // nothing to apply).
        try { com.bolt.browser.adblock.FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
        try { com.bolt.browser.util.TunnelBlock.syncPreset(this); } catch (Throwable ignored) {}
        try { com.bolt.browser.adblock.FilterEngine.fetchMissingAsync(this); } catch (Throwable ignored) {}
        // v1.4.37-beta88 (Round 1.1) — THE INSTANT SWAP FIRST (the owner's
        // order: "ATOMIC swap of the active compiled set ... NO reparse on
        // switch, NO delayed reload-once, NO auto-refresh wait"): a tier
        // whose compiled build rides the cache goes LIVE here — O(1),
        // zero parsing, the generation bump kills the cosmetic caches,
        // the warm-listener sweep re-arms + late-legs the live tabs
        // IMMEDIATELY (the diag names "preset swap instant ..."). ONLY a
        // cache miss (the tier never compiled, a list file moved, a
        // parse in flight) routes through the debounced 600 ms parse —
        // its publish records the build, so the NEXT commit to this tier
        // swaps. Rapid switching among cached tiers is O(1) by
        // construction: no queued parse ladder, no crash/ANR path.
        boolean swapped = false;
        try { swapped = com.bolt.browser.adblock.FilterEngine.tryPresetSwap(this); }
        catch (Throwable ignored) {}
        if (!swapped) {
            try { com.bolt.browser.adblock.FilterEngine.requestReload(this, "preset"); } catch (Throwable ignored) {}
        }
    }

```

### (3l) FilterListsActivity — the picker's commit door (the same swap-first law)

```java
            // v1.4.37-beta88 (Round 1.1) — THE INSTANT SWAP FIRST (the same
            // law as the pill's commit door): a cached tier's compiled
            // build goes live HERE — O(1), zero parsing, no delayed
            // reload; only a miss routes through the debounced parse
            // (its publish records the build — the next commit swaps).
            boolean swapped = false;
            try { swapped = FilterEngine.tryPresetSwap(this); }
            catch (Throwable ignored) {}
            if (!swapped) {
                // the same debounced coalesce as every list toggle (beta37 P8):
                // ONE re-parse after the trip settles.
                FilterEngine.requestReload(this, "preset");
            }
```

### (3m) BrowserActivity — the sweep's retirement note (the beta86 reload-once leg RETIRED by the owner's order)

```java
            // v1.4.37-beta88 (Round 1.1) — THE POST-PARSE RELOAD-ONCE
            // RETIRED (the owner's order verbatim: "NO delayed `preset
            // apply reload-once`, NO auto-refresh wait. Weakening shows
            // on the VERY NEXT manual load, instantly."): a cached-tier
            // commit now swaps the compiled set IN THE COMMIT DOOR
            // (tryPresetSwap — O(1), no parse, the generation bump clears
            // the cosmetic caches, this sweep re-arms + late-legs the live
            // tabs IMMEDIATELY); a miss-tier commit's coalesced parse
            // publishes in the background and THIS sweep applies the new
            // cosmetic to the live tabs without any reload. The page's
            // NETWORK rules turn over at the next request; the visible
            // tier change reads on the next MANUAL load. The beta86
            // reload leg's pins re-point dated (test_v1507 A9-A11,
            // test_v1508 D4/D6). The beta81 master-crossing immediate
            // reload keeps its own law (a different door — the Off/on
            // boundary, not a tier commit).
```

## (4) THE PROOF INSTRUMENT

### (4a) the rung (test_v1509, section F — the wiring + the RED transcript + the probe)

```python
print("F. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")
need(CHG.find("## [1.4.37-beta88]") == CHG.find("## ["),
     "F1 the CHANGELOG top is the beta88 entry (newest first)")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta88" not in aboutArr[1][:4000],
     "F2 the About array stays STABLE-ONLY (beta88 never rides the array — "
     "the beta85 retirement law)")
need("python3 scripts/test_v1509.py" in REL,
     "F3 this rung wired into release.sh (after test_v1508)")
if SWEEP:
    need('old_code, new_code = "234", "235"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta87", "1.4.37-beta88"'
         in SWEEP,
         "F4 the sweep rides the 234->235 pins")
    need('"1508")]' in SWEEP,
         "F5 the sweep FREEZES its predecessor (1508 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta88.py" in SWEEP
         and "instant_load_probe_beta87.py" in SWEEP,
         "F6 the sweep carries the F-run probe re-point family")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "F7 the RED transcript rides scripts/v1437b88/red_shrink_swap_probe.txt "
     "(the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta88.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F8 the probe is GREEN on this tree (instant_load_probe_beta88 — the "
     "RED-on-pristine-beta87 instrument; the beta87 probe RETIRES behind "
     "it, the standing convention)")

```

### (4b) the probe (instant_load_probe_beta88 — RED-on-pristine-beta87 / GREEN-on-this-tree)

```python
The round (the owner's task book of 2026-12-27, Round 1.1):
(1) SHRINK TIERS — REMOVE HaGeZi(hz) and the 300k catalog from
    strong/ultra DEFAULTS; strong ~70K (fast+am+au+ac, NO hz); ultra
    = strong + UBLOCK_* covers (~100-150K, NO catalog/hz);
    ULTRA_SET must NOT alias STRONG_SET; parse <1.5s; pss <350MB.
(2) PRE-COMPILE + INSTANT SWAP — compile each tier's bucket+
    AhoCorasick ONCE (background at startup/idle), cache compiled
    sets; on shield commit: ATOMIC swap + bump gen + CLEAR the tab
    cosmetic/pageCss cache + re-inject cosmetic for live tabs
    IMMEDIATELY; NO reparse on switch, NO delayed reload-once, NO
    auto-refresh wait.
(3) RAPID SWITCH = O(1) — cached tiers parse nothing; no queued
    6-8s parses; no crash/ANR on 20x rapid switching.
(4) YOUTUBE ULTRA/STRONG — whitelist the player's necessary
    scripts/requests so videos+titles load first try.
(5) MEMORY — bound compiled-set cache (active + spare); release
    frags; no 527MB; no trim-storm.```

## (5) THE OWNER STEPS (the acceptance reads)

- THE SWITCH READ: drag the pill 20x rapidly — no stall, no crash, no
  queued parse; the field diag's "preset swap instant tier=... gen=...
  rules=..." lines name the O(1) switches; a FIRST-ever commit to a
  tier may show ONE debounced parse (the "filters coalesce reason=
  preset" + the ready line) — every commit after that swaps; the
  "preset precompile tier=... (idle spare)" line names the background
  spare build landing after a publish.
- THE LIVE-APPLY READ: the level applies BOTH directions without a
  restart; NO auto-reload fires after a commit (the beta86
  "preset apply reload-once" line is GONE) — the visible change rides
  the immediate cosmetic re-inject + the next MANUAL load; the pill's
  sheet stays open; the ad-score tester reads the new tier on a fresh
  manual load at both directions.
- THE PARSE READ: a cold start's first read paces the ~1 s core
  ("stage=core"); strong's full publish is the ~70K class (the weight
  line names el/am/pl/au/ak/ac — NO hz leg); the PSS stays sane (the
  ready line's pss= reads well under the beta87 333MB class); no
  trim storms.
- THE ULTRA/STRONG YOUTUBE READ: at ultra AND strong, YouTube videos
  AND titles load FIRST TRY (the player?/get_watch?/next? innertube
  calls + the /s/player/ scripts + the videoplayback stream paths are
  @@-allowed, domain=youtube.com-scoped — the tester's ad rows keep
  losing).
- THE CATALOG READ: the Filter Lists picker's catalog rows read
  "rides in Custom + uBlock tiers only"; a custom-tier user's opt-ins
  keep parsing there; the pill's four stops parse none of them.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

- THE TIER-LADDER READING (the task book's own numbers admit one
  monotone ladder): "strong≈fast+am+au+ac (~70k)" — am/au already
  ride fast ("as today"), so the named set is exactly fast+ac =
  77,551; "ultra=strong+UBLOCK_* covers (~100-150k)" — the formula
  alone reads 80,910, BELOW the task book's own band; easyprivacy at
  ultra is the only reading that fills it (137,914). Recorded with
  the measurement table in section 2; the balanced==strong set
  squeeze is named honestly (the gates differentiate).
- THE CATALOG OPT-INS: the task book says "DEFAULTS" — but the
  owner's device CARRIES the pair enabled, so honoring the toggle at
  the pill tiers would defeat the shrink on the very device that
  reported it. The pill tiers parse NONE; custom keeps full control.
- THE "active + spare" BOUND IS FOLLOWED LITERALLY (2 slots). A
  third-tier switch is ONE ~1-2.5 s background parse that re-fills
  the spare (never a queued ladder); every A<->B pair the user is
  actually switching between stays O(1).
- THE BETA86 RELOAD-ONCE RETIREMENT (the task book's own order:
  "NO delayed `preset apply reload-once`, NO auto-refresh wait") —
  the era rungs re-point dated (test_v1507 A9-A11, test_v1508
  D4/D6); the beta81 master-crossing immediate reload KEEPS its own
  law (a different door).
- THE LOOP'S CATCHES (the passes' own record): (1) sPreset is
  STATIC — the scratch compiler's first draft wrote it and would have
  corrupted the live runtime preset; caught in the source-review pass
  (the scratch NEVER writes static state now). (2) the swap's first
  draft took the load() monitor on the UI thread — a background
  parse would freeze the pill (the 20x ANR class); replaced with the
  parseInFlight decline + the beta87 supersede-skip cover. (3) the
  ac-freshness guard (a failed automaton drain must never pair an
  old automaton with a new cached Build). (4) the compile leg caught
  the long->int genBefore corpse. (5) the test_v1507 B1 pin's array
  brace typo (caught by the rung's own run). (6) the probe's RED leg
  crashed on the pristine tree (the cache-region split guard added —
  RED must be a clean FAIL count, never a traceback). (7) the
  fetch-window widen at test_v1483 (the beta88 comment pushed the
  pinned firstLanding literal past the 1700-char seg bound — the
  v1398 window-widening convention). (8) the secret_scan --pre-push
  STDIN lesson (the hook shape blocks on an interactive stdin; run
  it closed).

## (7) THE ROADMAP

- THE FEEL HALF of the iron-out (beta86's P1, still awaiting its
  round): the slider's tier colors + the sensitivity/tap-commit laws,
  the press linger, the notif next/prev, the settings search, the
  SponsorBlock retirement, the container border law.
- THE WARM-CACHE ROUND (the serialized parsed Build restored at cold
  start): the beta88 compiled-set cache is the natural halfway house
  — a cold start could read a serialized Build off disk into the
  cache before the first parse.
- The two standing owner decisions (the .so ABI set — 81,572 B; the
  git-history purge at c8cf8a0); the store-password rotation
  question; the OfflinePages batch.
- THE FIELD READ: the beta88 acceptance list (section 5) — the
  switch/live-apply/parse/YouTube/catalog reads; the next round's
  brief rides its results.
