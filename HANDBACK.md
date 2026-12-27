# HANDBACK.md — v1.4.37-beta86 (the iron-out round part 1 — stability +
correctness: preset live-apply, monotonic tiers, the ultra player
guard, first-frame readiness, the home-blank corpse — the brain's
review channel)

THE ROUND (the task book of 2026-12-27, base beta85 vc232): THE
IRON-OUT ROUND was split per the task book's own clause — beta86 =
P0 stability/correctness (this round), beta87 = feel (the follow-up;
BOTH fully gated, never half). THE LOOP LAW ran its full course (three
consecutive clean reviews; the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 233 / "1.4.37-beta86" — THE SIXTH GITHUB-BUILT BETA,
  LIVE: SOURCE 499346681 + RELEASES 499346716 (prerelease=true BOTH,
  the order held), APK 2,875,763 B under the 3,000,000 B law (headroom
  124,237 B), the asset Bolt-v1.4.37-beta86.apk (the 256-name law) with
  the sha256 87b4b30e0c658ec4... IDENTICAL on both repos'
  download-backs AND the signer cert PINNED on the downloaded-back APK
  (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460
  82938ae4 EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED at
  3db4439. THE GREEN RUN 52082211749 at the tag 784c9de1 (rung #179 =
  test_v1507; the extraction: 185 commands; Robolectric 98/0/0/3 on
  the runner — the workflow's own tally line). The code+gates commit
  784c9de1 PUSHED to wip/v1437 (ecb9126b..784c9de1); this P3 commit
  carries the records you are reading. NOTE: the runner's asset sha
  (87b4b30e...) differs from zai's LOCAL build (6601c6c4...) — both
  2,875,763 B, both cert-pinned; the CI is the builder of record (the
  CI-migration law) and both download-backs match the CI asset
  byte-for-byte.
- THE LOCAL EVIDENCE (all on this tree, this session): the FULL ladder
  185 commands, 183 GREEN + THE 2 IDENTICAL-ON-PRISTINE environmental
  failures (test_sitewipe + test_reloadgate — the canonical-path
  /home/z/my-project/bolt-browser class, documented since beta84;
  verified failing identically on the pristine beta85 worktree; the
  CI's symlink staging covers them — the BOLT_TEST_BASE differential
  covers test_fs); THE COMPILE LEG: compileDebugJavaWithJavac + Kotlin
  BUILD SUCCESSFUL (it caught the BUILTIN_KEYS duplicate — fixed in
  code); assembleRelease BUILD SUCCESSFUL, APK 2,875,763 B under the
  3,000,000 B law (HEADROOM 124,237 B; the byte count coincides with
  beta85's APK but the sha256 DIFFERS — the added source minified
  within the same alignment envelope), the signer cert PINNED
  (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460
  82938ae4 EXACT), the local sha256 6601c6c4fbfe0d2fe1e5f09223f0aefc3a
  325e722c308bbf2cdb7c067a4888fe; ROBOLECTRIC TALLY tests=98 failures=0
  errors=0 skipped=3 (the exact baseline;
  scripts/v1437b86/robolectric_tally.txt); the changed-area checks GREEN
  (check_js, test_media_hook.js, picker, beta97/98/99, shield_compat,
  the side gates — ladder commands [180..185]); SECRET GATE CLEAN.
- THE KEYSTONE INVARIANTS (the twenty-eighth straight round): the
  keystore file SHA-256 0eadc7c27a60a8f72a7b4fd54fd590a49e12aeaae42b
  658ee0f5f370edec3948 EXACT; the LEGACY store password opens the
  store (keytool, alias bolt) while the rotated offline-file value
  FAILS AGAIN — the store-password rotation question stays OPEN for
  the maintainer (the cert is the invariant).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta86 — RED 26 failures on
  the pristine beta85 worktree at ecb9126b (the transcript
  scripts/v1437b86/red_ironout_probe.txt — re-run with the FINAL
  instrument, the count from the transcript) / GREEN on this tree.
- THE SWEEP: repin_gates_1507 — 154 files re-pointed 232/1.4.37-beta85
  -> 233/1.4.37-beta86, IDEMPOTENT (the second run repins 0), the F-run
  family re-pointed onto instant_load_probe_beta86 (test_v1502 +
  test_v1503 + test_v1504 + test_v1505's H5 + test_v1506's F10 — the F10
  pair's FIRST SHAPE WAS WRONG (the os.path.join two-line form; the
  pass-1 catch — the sweep was edited + re-run), NO About-index slide
  (the STABLE-ONLY law), the sweep FREEZES 1421..1506 and its own
  family.
- THE DATED RE-POINTS (the standing method, 13 files): the explicit
  FAST_SET moved the fast tier's pinned literals — v1484 + v1487 +
  v1488 + v1489/1490/1491/1492/1493 + preset_probe_beta63 +
  recovery_probe_beta66 re-pointed onto the set form with dated notes
  (the LAW unchanged: fast still carries EasyList from page 1 — the
  body reads the set); v1483's fetchMissingAsync window widened
  [:1200] -> [:1700] (the ultra-catalog join grew the block).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### FilterEngine — the explicit tier sets (P0-2)

```java
    /** v1.4.37-beta86 (P0-2) — THE EXPLICIT TIER SETS (the owner's beta85
     *  field read: the tester's block score read BALANCED above STRONG —
     *  the tiers were never provably monotone, they were case-bodies whose
     *  inclusions lived in prose). The single source the rung pins:
     *  FAST_SET ⊂ BALANCED_SET ⊂ STRONG_SET ⊂ ULTRA_SET (the built-ins;
     *  ULTRA additionally derives the full uBlock catalog + the UBLOCK_*
     *  covers + the player guard — presetCatalogOn + the parse site).
     *  Every set is EXPLICIT so the monotonicity law is one assertion,
     *  never an inference from switch arms. */
    public static final String[] FAST_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"};
    public static final String[] BALANCED_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "easyprivacy", "agcookie"};
    public static final String[] STRONG_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "easyprivacy", "agcookie", "hzpro"};
    /** v1.4.37-beta86 — ultra's built-in set == STRONG's (every built-in);
     *  ultra's EXTRAS ride the catalog derivation + the covers parse, NOT
     *  this array (the built-in keys are the same 8). */
    public static final String[] ULTRA_SET = STRONG_SET;

    private static boolean in(String[] set, String key) {
        for (String s : set) if (s.equals(key)) return true;
        return false;
    }

    /** v1.4.37-beta86 (P0-2) — the tiers' full universe IS the engine's own
     *  BUILTIN_KEYS (declared below, line ~1122: the eight preset-derived
     *  built-in keys, byte-identical membership) — the monotonicity walk
     *  reads THAT one declaration; no duplicate. */
```

### FilterEngine — the reason-aware coalesce window (P0-1)

```java
    /** v1.4.37-beta86 (P0-1) — THE PRESET WINDOW: a shield-level commit
     *  applies through a SHORT coalesce (600 ms after the LAST commit) —
     *  the owner's beta85 field read: a tier switch waited the full 8 s
     *  settle window BEFORE the re-parse even started, so the new level
     *  felt like it needed an app restart. Rapid back-and-forth commits
     *  still coalesce (each commit re-posts the window; ONE parse serves
     *  the FINAL committed level — load() re-reads the preset at its
     *  top). Every other reason (downloads settling, list toggles, "Update
     *  all") keeps the 8 s law byte-identical. */
    private static final long RELOAD_PRESET_QUIET_MS = 600L;
```

### FilterEngine — ultra derives the full catalog (P0-2)

```java
     *  v1.4.37-beta86 (P0-2) — ULTRA DERIVES THE FULL CATALOG TOO (the
     *  owner's law: Ultra = the feat uBlock FULL set + custom-always).
     *  Ultra's built-ins == strong's, so the catalog + the UBLOCK_* covers
     *  ARE ultra's named extras — without them Ultra blocked LESS than the
     *  ublock tier (the tier ladder broken at its own top stop). */
    public static boolean presetCatalogOn(String preset, String key) {
        if ("ultra".equals(preset)) return true;
        if (!"ublock".equals(preset)) return false;
        return catalogEntry(key) != null;
    }

```

### FilterEngine — the covers ride ultra beside the guard (P0-2 + P0-3)

```java
        // v1.4.37-beta86 (P0-2 + P0-3) — THE COVER SET RIDES ULTRA TOO
        // (Ultra = uBlock-full + extras), BUT BESIDE THE PLAYER GUARD:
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
            if ("ultra".equals(sPreset)) {
                parse(BOLT_PLAYER_GUARD, "ultra player guard");
            }
            parse(UBLOCK_HOST_COVER, "uBlock host cover");
            parse(UBLOCK_GENERIC_COVER, "uBlock generic cover");
            parse(UBLOCK_SCRIPTLET_COVER, "uBlock scriptlet cover");
        }

```

### FilterEngine — BOLT_PLAYER_GUARD (P0-3)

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
     *  requires the '?' — the /ad_break sub-path never matches). */
    private static final String BOLT_PLAYER_GUARD =
            // the player's script/asset family (base.js, www-player.js,
            // the /s/player/<id>/ modules — the page's own player build)
            "@@||www.youtube.com/s/player/$script,domain=youtube.com|youtube-nocookie.com\n"
            // the innertube player-config calls (the stream URLs come
            // from here; the ad_break sub-path stays blocked — its path
            // continues past 'player' so the 'player?' anchor never matches)
            + "@@||www.youtube.com/youtubei/v1/player?$xmlhttprequest,domain=youtube.com\n"
            + "@@||www.youtube.com/youtubei/v1/get_watch?$xmlhttprequest,domain=youtube.com\n"
            // the stream hops + segments (redirector resolves the family
            // of rr*.googlevideo.com stream hosts; on the safeframe AD
            // pages the page host is googlesyndication.com so the domain=
            // scope never fires — the ad-serving rules keep winning; the
            // videoplayback? form matches the player's stream path only)
            + "@@||redirector.googlevideo.com/videoplayback?$domain=youtube.com\n"
            + "@@||googlevideo.com/videoplayback?$domain=youtube.com\n";

```

### FilterEngine — fullReady + awaitFullReady (P0-4)

```java
    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOCUMENT FULL-READY WAIT: ready
     *  alone names WAVE 1 (the light subset); at strong/ultra the score-
     *  bearing lists (easylist/ep/hzpro — everything over LIGHT_WAVE_MAX)
     *  ride wave 2, so a first paint against "ready" alone reads a PARTIAL
     *  build and the tester's first read drops below 60 (the owner's named
     *  cold/cache lag). fullReady() == ready AND no heavy wave pending;
     *  awaitFullReady paces the FIRST main-frame request of a cold process
     *  on the wave-2 publish (bounded — never an unbounded launch stall),
     *  and every publish already notifies READY_MON (the v1.4.37-beta97
     *  wake law), so the wait ends the MOMENT the full build lands. Never
     *  throws; never called on the UI thread (the interceptor + the page
     *  bridge are the only callers). */
    public boolean fullReady() {
        return ready && !heavyWarmPending;
    }

    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK: fire the pending
     *  heavy wave NOW (the first main-frame request of a cold process
     *  needs the full build BEFORE first paint; the wave's own trigger
     *  latches at the paint, so without this kick the wait has nothing
     *  to wait for). One shot, idempotent, never throws; fast never
     *  kicks (its beta67 first-paint trigger is the speed law). */
    public static void kickHeavyForFirstDoc() {
        try {
            synchronized (FilterEngine.class) {
                if (!heavyWarmPending || firstDocKick) return;
                firstDocKick = true;
            }
            heavyH.removeCallbacks(heavyWarmTick);
            heavyH.post(heavyWarmTick);
        } catch (Throwable ignored) {}
    }

    public boolean awaitFullReady(long maxMs) {
        if (fullReady()) return true;
        long end = System.nanoTime() + Math.max(0L, maxMs) * 1_000_000L;
        synchronized (READY_MON) {
            while (!fullReady()) {
                long left = (end - System.nanoTime()) / 1_000_000L;
                if (left <= 0L) break;
                try { READY_MON.wait(left); } catch (InterruptedException ie) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        }
        return fullReady();
    }

```

### FilterEngine — the first-doc kick (P0-4; the pass-1 catch)

```java
    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK: fire the pending
     *  heavy wave NOW (the first main-frame request of a cold process
     *  needs the full build BEFORE first paint; the wave's own trigger
     *  latches at the paint, so without this kick the wait has nothing
     *  to wait for). One shot, idempotent, never throws; fast never
     *  kicks (its beta67 first-paint trigger is the speed law). */
    public static void kickHeavyForFirstDoc() {
        try {
            synchronized (FilterEngine.class) {
                if (!heavyWarmPending || firstDocKick) return;
                firstDocKick = true;
            }
            heavyH.removeCallbacks(heavyWarmTick);
            heavyH.post(heavyWarmTick);
        } catch (Throwable ignored) {}
    }

```

### BrowserActivity — the ultra sheet never builds on a caller thread (P0-1)

```java
        // v1.4.37-beta86 (P0-1) — THE ULTRA SHEET NEVER BUILDS ON THE
        // CALLING THREAD (the owner's measured ~2755 ms synchronous
        // cosmetic rebuild on preset change): the uncapped budget walks
        // EVERY global selector (the 14K-selector / 275 KB class), and
        // this method's callers are the MAIN THREAD (the arm door) and
        // the JS-bridge thread (pageCss — blocking it stalls the page's
        // own document-start). At ultra a cache MISS kicks the background
        // prewarm and answers "" honestly — the first document of a family
        // rides the network pass (ads still blocked), and the prewarm's
        // late leg evaluates the sheet into the live document the moment
        // it lands (the cosmeticWarmMiss machine's own shape). Every
        // BOUNDED tier (fast/balanced/strong/custom: the 0/32/96 KB
        // budgets) keeps the synchronous build — those walks were always
        // sub-frame and the score's first-frame capability is untouched.
        if (ultraCosmeticBudget()) {
            prewarmCosmeticCss(host, base, key, on, boost);
            return "";
        }
        String css = FilterEngine.get().cssFor(host,
                prefs.siteFilters(base), zapsFor(host, base), on);
        if (!boost.isEmpty()) css = css + boost + "\n";
        synchronized (cssCache) { cssCache.put(key, css); }
        return css;
    }

    /** v1.4.37-beta86 (P0-1) — true when the running tier's cosmetic
     *  budget is UNCAPPED (ultra — the presetSheetBudget law), the only
     *  tier whose cssFor() walk is never allowed on a caller thread. */
    protected boolean ultraCosmeticBudget() {
        try {
            return "ultra".equals(
                    com.bolt.browser.adblock.FilterEngine.currentPreset());
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta86 (P0-1) — THE COSMETIC PREWARM: one low-priority
     *  builder thread for the uncapped sheets (at most one build in
     *  flight per cache key — the dedupe set holds the claim); publishes
     *  into cssCache and runs the late leg on the UI thread so the LIVE
     *  document gets the sheet the moment it exists (the sweep's own
     *  replace-eval shape, guarded by the in-page idempotent marker). */
    private static final java.util.concurrent.ExecutorService cosmeticPrewarm =
            java.util.concurrent.Executors.newSingleThreadExecutor(r -> {
                Thread t = new Thread(r, "bolt-cosmetic-prewarm");
                t.setPriority(Thread.NORM_PRIORITY - 2);
                t.setDaemon(true);
                return t;
            });
    private final java.util.HashSet<String> prewarmKeys = new java.util.HashSet<>();

    private void prewarmCosmeticCss(final String host, final String base,
            final String key, final boolean on, final String boost) {
        try {
            synchronized (prewarmKeys) {
                if (!prewarmKeys.add(key)) return;   // already in flight
            }
            final BrowserActivity a = this;
            cosmeticPrewarm.execute(() -> {
                try {
                    String css = FilterEngine.get().cssFor(host,
                            a.prefs.siteFilters(base), zapsFor(host, base), on);
                    if (!boost.isEmpty()) css = css + boost + "\n";
                    synchronized (cssCache) { cssCache.put(key, css); }
                    try {
                        com.bolt.browser.util.Diag.log(a,
                                "cosmetic prewarm host=" + base
                                        + " bytes=" + css.length());
                    } catch (Throwable ignored) {}
                    a.ui.post(() -> {
                        try { a.prewarmLateLeg(base, key); }
                        catch (Throwable ignored) {}
                    });
                } catch (Throwable ignored) {
                } finally {
                    synchronized (prewarmKeys) { prewarmKeys.remove(key); }
                }
            });
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta86 (P0-1) — THE PREWARM LATE LEG: the uncapped sheet
     *  just landed in cssCache — every live tab of the family whose
     *  current document missed it gets the full payload evaluated ONCE
     *  (the sweep's late-leg shape: strip the armed guard, eval, the
     *  in-page idempotent marker keeps it single). The NEXT document of
     *  the family re-arms from the now-warm cache and registers the full
     *  payload natively. */
    protected void prewarmLateLeg(String base, String key) {
        try {
            if (isFinishing() || isDestroyed()) return;
            java.util.List<Tab> live = new ArrayList<>();
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    Tab t = tm.tabs.get(i);
                    if (t != null && !t.isHome && t.web != null
                            && t.url != null && t.url.startsWith("http")) {
                        live.add(t);
                    }
                }
            }
            for (Tab t : live) {
                try {
                    String u = t.url;
                    String h = Fx.hostOf(u);
                    if (h == null || !base.equals(Fx.baseDomain(h))) continue;
                    String payload = buildCosmeticPayload(t.web, u, h, base);
                    if (payload.isEmpty()) continue;
                    payload = payload.replace(
                            "if(window.__boltCosmeticArmed)return;", "");
                    t.web.evaluateJavascript(payload, null);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "cosmetic prewarm late-arm host=" + base
                                        + " bytes=" + payload.length());
                    } catch (Throwable ignored) {}
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

```

### BrowserActivity — the cosmetic prewarm (P0-1)

```java
    /** v1.4.37-beta86 (P0-1) — THE COSMETIC PREWARM: one low-priority
     *  builder thread for the uncapped sheets (at most one build in
     *  flight per cache key — the dedupe set holds the claim); publishes
     *  into cssCache and runs the late leg on the UI thread so the LIVE
     *  document gets the sheet the moment it exists (the sweep's own
     *  replace-eval shape, guarded by the in-page idempotent marker). */
    private static final java.util.concurrent.ExecutorService cosmeticPrewarm =
            java.util.concurrent.Executors.newSingleThreadExecutor(r -> {
                Thread t = new Thread(r, "bolt-cosmetic-prewarm");
                t.setPriority(Thread.NORM_PRIORITY - 2);
                t.setDaemon(true);
                return t;
            });
    private final java.util.HashSet<String> prewarmKeys = new java.util.HashSet<>();

    private void prewarmCosmeticCss(final String host, final String base,
            final String key, final boolean on, final String boost) {
        try {
            synchronized (prewarmKeys) {
                if (!prewarmKeys.add(key)) return;   // already in flight
            }
            final BrowserActivity a = this;
            cosmeticPrewarm.execute(() -> {
                try {
                    String css = FilterEngine.get().cssFor(host,
                            a.prefs.siteFilters(base), zapsFor(host, base), on);
                    if (!boost.isEmpty()) css = css + boost + "\n";
                    synchronized (cssCache) { cssCache.put(key, css); }
                    try {
                        com.bolt.browser.util.Diag.log(a,
                                "cosmetic prewarm host=" + base
                                        + " bytes=" + css.length());
                    } catch (Throwable ignored) {}
                    a.ui.post(() -> {
                        try { a.prewarmLateLeg(base, key); }
                        catch (Throwable ignored) {}
                    });
                } catch (Throwable ignored) {
                } finally {
                    synchronized (prewarmKeys) { prewarmKeys.remove(key); }
                }
            });
        } catch (Throwable ignored) {}
    }

```

### BrowserActivity — the prewarm late leg (P0-1)

```java
    /** v1.4.37-beta86 (P0-1) — THE PREWARM LATE LEG: the uncapped sheet
     *  just landed in cssCache — every live tab of the family whose
     *  current document missed it gets the full payload evaluated ONCE
     *  (the sweep's late-leg shape: strip the armed guard, eval, the
     *  in-page idempotent marker keeps it single). The NEXT document of
     *  the family re-arms from the now-warm cache and registers the full
     *  payload natively. */
    protected void prewarmLateLeg(String base, String key) {
        try {
            if (isFinishing() || isDestroyed()) return;
            java.util.List<Tab> live = new ArrayList<>();
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    Tab t = tm.tabs.get(i);
                    if (t != null && !t.isHome && t.web != null
                            && t.url != null && t.url.startsWith("http")) {
                        live.add(t);
                    }
                }
            }
            for (Tab t : live) {
                try {
                    String u = t.url;
                    String h = Fx.hostOf(u);
                    if (h == null || !base.equals(Fx.baseDomain(h))) continue;
                    String payload = buildCosmeticPayload(t.web, u, h, base);
                    if (payload.isEmpty()) continue;
                    payload = payload.replace(
                            "if(window.__boltCosmeticArmed)return;", "");
                    t.web.evaluateJavascript(payload, null);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "cosmetic prewarm late-arm host=" + base
                                        + " bytes=" + payload.length());
                    } catch (Throwable ignored) {}
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

```

### BrowserActivity — the first-document full-ready wait, tier-scoped (P0-4)

```java
                        // v1.4.37-beta86 (P0-4) — THE FIRST-DOCUMENT
                        // FULL-READY WAIT (the score-100 capability): the
                        // 1.2 s ready wait above ends on WAVE 1 — at
                        // strong/ultra the score-bearing lists ride wave 2,
                        // so a first paint against ready-alone reads a
                        // partial build (the tester's cold first read
                        // dropped <60). This second wait paces the SAME first
                        // main-frame request on the wave-2 publish, bounded
                        // 5 s, OFF the UI thread (the interceptor thread),
                        // ending the moment the full build lands; an expiry
                        // degrades honestly (the page loads on the best
                        // ready build, the diag names it ok=0). Only the
                        // FIRST document of a cold process ever rides here.
                        try {
                            // v1.4.37-beta86 (P0-4) — THE TIER SCOPE: fast
                            // NEVER waits for the full build (its easylist
                            // rides the beta67 first-paint trigger — fast
                            // keeps beating Via; the speed law); every
                            // protection tier kicks the pending heavy wave
                            // NOW and paces on its publish.
                            boolean fastTier = false;
                            try {
                                fastTier = "fast".equals(
                                        com.bolt.browser.adblock.FilterEngine
                                                .currentPreset());
                            } catch (Throwable ignored) {}
                            if (prefs.adblockEnabled() && !fastTier
                                    && !FilterEngine.get().fullReady()) {
                                com.bolt.browser.adblock.FilterEngine
                                        .kickHeavyForFirstDoc();
                                long fw0 = android.os.SystemClock.uptimeMillis();
                                boolean full = FilterEngine.get()
                                        .awaitFullReady(5000L);
                                String fwh = Fx.baseDomain(Fx.hostOf(url));
                                boolean fire = false;
                                synchronized (fullWaitLogged) {
                                    if (fullWaitLogged.size() < 64
                                            && fullWaitLogged.add(fwh)) {
                                        fire = true;
                                    }
                                }
                                if (fire) {
                                    com.bolt.browser.util.Diag.log(
                                            getApplicationContext(),
                                            "filters fullwait host=" + fwh
                                                    + " ms="
                                                    + (android.os.SystemClock
                                                            .uptimeMillis() - fw0)
                                                    + " ok=" + (full ? 1 : 0));
                                }
                            }
                        } catch (Throwable ignored) {}
```

### BrowserActivity — the pageCss bridge's bounded wait (P0-4)

```java
                // v1.4.37-beta86 (P0-4) — THE BRIDGE'S BOUNDED FULL-READY
                // WAIT: this call rides the JS-bridge thread (never the UI
                // thread), and a page whose sheet read races a mid-session
                // rebuild (the preset switch's coalesced parse) gets the
                // NEW build's sheet instead of the old one whenever the
                // parse is ~landed — bounded 400 ms, then the honest ""
                // (the zap backstop + the prewarm late leg cover the doc).
                try {
                    if (!com.bolt.browser.adblock.FilterEngine.get().fullReady()) {
                        com.bolt.browser.adblock.FilterEngine.get()
                                .awaitFullReady(400L);
                    }
                } catch (Throwable ignored) {}
```

### BrowserActivity — the one post-parse reload (P0-1)

```java
            // v1.4.37-beta86 (P0-1) — THE ONE POST-PARSE RELOAD (the
            // tier-to-tier apply leg): the coalesced preset parse just
            // published; the visible tab reloads ONCE through the
            // stay-open door so the FINAL committed level applies without
            // an app restart (the pill set the flag at release; the Off
            // commit clears it; a master-crossing release already reloaded
            // immediately — the flag still applies here because the
            // immediate reload raced the parse and served the OLD list
            // set; ONE more reload under the NEW build is the ask's own
            // "apply the FINAL committed level promptly").
            if (presetReloadPending) {
                presetReloadPending = false;
                try {
                    Tab at = activeTab();
                    if (at != null && !at.isHome && at.web != null
                            && at.url != null && at.url.startsWith("http")) {
                        reloadIfLiveKeepSheet();
                        try {
                            com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                    "preset apply reload-once");
                        } catch (Throwable ignored) {}
                    }
                } catch (Throwable ignored) {}
            }
```

### MediaControlService — PhoenixClient binds the tab by identity (P0-5)

```java
        /** v1.4.37-beta86 (P0-5) — THE BOUND TAB replaces the position
         *  index. THE CORPSE (the owner's beta85 field read: "blank home
         *  tabs turning about:blank after restart"): at a cold restart
         *  the deferred restore can splice the saved tab list around the
         *  live tab AFTER the phoenix binds a fixed index; the stale
         *  index then pointed at a DIFFERENT tab — a HOME tab — and the
         *  headless web's own loads (including the give-up path's
         *  about:blank) copied their URL into it: t.url="about:blank",
         *  t.isHome=false, scheduleSave — the blank home tab, PERSISTED.
         *  Identity never reorders; a closed tab answers tabAlive=false
         *  and the writes stop; an about:blank (or any non-http) load
         *  never propagates to the tab at all. */
        private final Tab bound;

        PhoenixClient(Tab bound) { this.bound = bound; }

        /** v1.4.37-beta86 (P0-5) — identity liveness (contains under the
         *  tabs monitor — a closed or trashed tab is never re-touched). */
        private boolean tabLive() {
            try {
                return bound != null && tabAlive(bound);
            } catch (Throwable t) {
                return false;
            }
        }

```

### MediaControlService — the http-only guard on onPageStarted (P0-5)

```java
            // v1.4.37-beta86 (P0-5) — the BOUND tab + the http guard: only a
            // LIVE tab object and only a real page load ever write the tab
            // (the give-up path's about:blank NEVER propagates — the exact
            // write that turned home tabs blank).
            Tab t = tabLive() ? bound : null;
            if (t != null && url != null && (url.startsWith("http:")
                    || url.startsWith("https:"))) {
                t.url = url;
                t.isHome = false;
            }
        }

```

### MediaControlService — the http-only guard on doUpdateVisitedHistory (P0-5)

```java
            // v1.4.37-beta86 (P0-5) — the BOUND tab + the http guard (this
            // door fired on every headless SPA hop and PERSISTED the
            // poisoned tab through scheduleSave — the write that made the
            // corruption survive the next restart).
            if (url == null) return;
            if (!url.startsWith("http:") && !url.startsWith("https:")) return;
            Tab t = tabLive() ? bound : null;
            if (t == null || url.equals(t.url)) return;
            t.url = url;
            t.isHome = false;
            try { TabManager.get(MediaControlService.this).scheduleSave(); } catch (Throwable ignored) {}
        }

```

### TabManager — the blank-home restore heal (P0-5)

```java
    /** v1.4.37-beta86 (P0-5) — THE BLANK-HOME RESTORE HEAL (the owner's
     *  beta85 field read: "blank home tabs turning about:blank after
     *  restart"): a saved entry that claims to be a WEB tab at about:blank
     *  (or an empty url) is not a real browsing tab — it is the phoenix
     *  corpse (a headless media web's index went stale across the
     *  deferred-restore splice and its about:blank page-start PERSISTED
     *  into whatever home tab sat at that position; the write path itself
     *  is fixed at the service this round). Tabs.json entries saved by the
     *  pre-fix builds heal HERE: the tab returns to the home view (its
     *  shortcuts + wallpaper + everything the owner lost), url empty —
     *  the exact "restore the home view properly on restore/restart" ask.
     *  A REAL web tab never holds url=about:blank (navigations always
     *  carry a real http(s) URL; about:blank is only ever a headless
     *  give-up load), so the heal cannot swallow a genuine page. */
    private static void healBlankHome(Tab t) {
        try {
            if (t == null || t.isHome) return;
            String u = t.url == null ? "" : t.url.trim();
            if (u.isEmpty() || "about:blank".equals(u)) {
                t.isHome = true;
                t.url = "";
            }
        } catch (Throwable ignored) {}
    }

```

## (4) THE PROOF INSTRUMENT

- rung #179 test_v1507, wired in release.sh after test_v1506 (the
  extraction: 185 commands), section A pins the live-apply (the short
  window + the ultra off-caller-thread law + the prewarm + the one
  post-parse reload + the in-flight skip), B the monotone sets + the
  ultra catalog/covers + content-integrity, C the player guard (the
  rules + the parse site + allow-precedes-block + the ad_break
  fixture), D the first-frame readiness (fullReady + the bounded waits
  + the kick + the fast tier scope), E the phoenix identity binding +
  the heal, F the stamp + the wiring + the probe:

```python
print("A. P0-1 PRESET LIVE-APPLY (no restart, no stall, no crash)")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE,
     "A1 the preset window exists (600 ms — the tier commit coalesces "
     "SHORT; rapid back-and-forth still collapses to ONE parse of the "
     "FINAL committed level)")
need('if ("preset".equals(reason)) {\n'
     '                reloadH.postDelayed(reloadRun, RELOAD_PRESET_QUIET_MS);\n'
     '            } else {\n'
     '                reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS);\n'
     '            }' in FE,
     "A2 the reason-aware window: preset rides short, EVERY other reason "
     "keeps the 8 s law byte-identical (the pinned v1457/v1483 shapes)")
need("RELOAD_QUIET_MS = 8000L" in FE
     and "reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS)" in FE,
     "A3 the long window's pinned lines survive verbatim")
need('+ " window=" + ("preset".equals(reason) ? "short" : "long")'
     in FE,
     "A4 the coalesce diag names which window served (the next field log "
     "decides the leg from the log itself)")
need("ultraCosmeticBudget()" in BA and 'return "ultra".equals(' in BA,
     "A5 the ultra-uncapped detector exists (the only tier whose sheet "
     "walk is banned from caller threads)")
need("if (ultraCosmeticBudget()) {\n"
     "            prewarmCosmeticCss(host, base, key, on, boost);\n"
     "            return \"\";" in BA,
     "A6 THE ULTRA SHEET NEVER BUILDS ON THE CALLING THREAD: a cache "
     "miss kicks the background prewarm and answers \"\" (the arm door "
     "and the pageCss bridge stall corpse killed — the ~2755 ms "
     "synchronous cosmetic rebuild)")
need('"bolt-cosmetic-prewarm"' in BA
     and "java.util.concurrent.Executors.newSingleThreadExecutor" in BA
     and "if (!prewarmKeys.add(key)) return;" in BA,
     "A7 the prewarm: ONE low-priority builder thread, one build in "
     "flight per key (the dedupe claim)")
need("protected void prewarmLateLeg(String base, String key)" in BA
     and '"cosmetic prewarm late-arm host="' in BA
     and "if(window.__boltCosmeticArmed)return;" in BA,
     "A8 the prewarm's late leg evaluates the landed sheet into the live "
     "document ONCE (the sweep's own replace-eval shape, idempotent "
     "in-page)")
need("private volatile boolean presetReloadPending = false;" in BA
     and "if (d > 0) presetReloadPending = true;" in BA,
     "A9 the pill arms the ONE post-parse apply on a tier commit "
     "(d > 0)")
need("presetReloadPending = false;   // beta86: an Off commit never "
     "reloads post-parse" in BA,
     "A10 an Off commit clears the flag (no parse follows an Off — a "
     "stale flag would reload a page the user just turned the shield "
     "off on)")
need("if (presetReloadPending) {" in BA
     and "reloadIfLiveKeepSheet();" in BA
     and '"preset apply reload-once"' in BA,
     "A11 the warm sweep consumes the flag as ONE stay-open reload of "
     "the active live tab — the tier-to-tier apply leg (the level "
     "applies WITHOUT an app restart)")
need("inflight = t.web.getProgress() < 100;" in BA
     and "if (!inflight) {" in BA,
     "A12 the sweep's IN-FLIGHT SKIP: a mid-load re-registration (the "
     "back-forward flush) never disturbs a loading tab — its own "
     "finish door re-arms")

```

- instant_load_probe_beta86 (the RED-26-on-pristine-beta85 instrument),
  section A:

```python
print("== A. P0-1 THE PRESET LIVE-APPLY ==")
need("versionCode 233" in GRADLE and '"1.4.37-beta86"' in GRADLE,
     "A0 the beta86 stamp (233 / 1.4.37-beta86)")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE,
     "A1 the 600 ms preset window (the 8 s wait was the "
     'needs-a-restart feel)')
need('if ("preset".equals(reason)) {' in FE,
     "A2 the reason-aware coalesce branch")
need("ultraCosmeticBudget()" in BA, "A3 the ultra-uncapped detector")
need("prewarmCosmeticCss(host, base, key, on, boost);" in BA,
     "A4 the ultra miss kicks the background prewarm (the ~2755 ms "
     "sync rebuild dead)")
need('"bolt-cosmetic-prewarm"' in BA,
     "A5 the prewarm builder thread")
need("prewarmLateLeg" in BA and '"cosmetic prewarm late-arm host="' in BA,
     "A6 the late leg applies the landed sheet once")
need("presetReloadPending" in BA and '"preset apply reload-once"' in BA,
     "A7 the ONE post-parse reload (the tier-to-tier apply)")
need("inflight = t.web.getProgress() < 100;" in BA,
     "A8 the sweep's in-flight skip (no mid-load flush)")

```

## (5) THE OWNER STEPS (the acceptance reads)

1. Install beta86 OVER beta85 in place (the same cert; the update
   installs clean).
2. THE LIVE-APPLY READ — open the Shield sheet, drag the pill between
   tiers: the sheet STAYS OPEN (the beta85 law), the visible page
   reloads ONCE shortly after you let go ("preset apply reload-once"
   in the DevLog) and the new level's blocking applies WITHOUT an app
   restart; rapid back-and-forth does not stall or crash; at ULTRA a
   page load no longer freezes while the sheet builds ("cosmetic
   prewarm host= ..." replaces the stall).
3. THE ULTRA READ — set Ultra: the catalog (uBlock Origin lists +
   AdGuard Base + HaGeZi Multi Ultimate) fetches on the first switch
   ("filters" downloads); YouTube PLAYS FIRST LOAD at ultra (the
   player guard); ads still lose (the tester's ad rows).
4. THE MONOTONIC READ — the tester's first read after a RESTART rides
   the full build ("filters fullwait host= ms= ok=1"; ok=0 names an
   expiry honestly); the block score never reads balanced above
   strong.
5. THE HOME-BLANK READ — restart the browser with media playing (the
   phoenix path): no home tab turns into a blank about:blank page; a
   tabs.json already poisoned by the pre-beta86 builds heals to the
   home view on the FIRST restart under beta86.
6. Export the DevLog after a day of use — the diag lines this round
   rides: "filters coalesce ... window=short|long", "filters fullwait
   host= ms= ok=", "filters heavy warm fire trigger=firstDoc",
   "cosmetic prewarm ...", "preset apply reload-once", the app-start
   line stamps 1.4.37-beta86 vc233.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

DISAGREEMENTS (each with evidence):
1. THE "WARM CACHE" IS A NAMED FOLLOW-UP, NOT THIS ROUND. The task
   book offers "warm cache / awaitReady" for the cold-lag; a TRUE
   warm cache (a serialized parsed Build restored at cold start)
   needs its own round — the AhoCorasick payload re-linking, the
   versioning, the integrity law. The SHIPPED half is the
   awaitReady-family: the first-doc kick + the bounded awaitFullReady
   + the tier scope — the cold first read never rides a partial
   build, and the wait ENDS the moment the full build lands (the
   publish monitor). The named follow-up rides the roadmap.
2. THE FAST TIER OPTS OUT OF THE FIRST-FRAME WAIT (the task book says
   "lists ready before first paint" without naming the tier): waiting
   for easylist at fast would break the standing "fast keeps beating
   Via" law (beta67's first-paint trigger IS the fast tier's design).
   Fast keeps its instant first paint; every protection tier
   (balanced/strong/ultra/custom) kicks + waits. Recorded as the
   honest tier scope, not a silent cut.
3. THE 2755ms SYNC REBUILD IS THE ULTRA CLASS. The bounded tiers'
   sync builds (0/32/96 KB budgets) are sub-frame and keep building
   synchronously (the first-frame capability's cache-hit path needs
   them); ONLY the uncapped ultra walk moved to the background
   prewarm. If the field still names a stall at a bounded tier, the
   diag line ("cosmetic prewarm"/"theme arm") will name it and the
   bounded-sync law moves next round — no blind fix now.
4. THE ULTRA-CATALOG FETCH CORPSE (the loop's own pass-1 find, not
   the book's): the book said "import the UBLOCK_* covers under
   ultra" but fetchMissingAsync gated its catalog legs on
   "ublock".equals(preset) — under ULTRA the files would NEVER fetch
   and the parse would ride empty legs silently (ultra = strong-only,
   the exact broken-ladder corpse the round set out to kill). BOTH
   legs (the missing-check + the worker's fetch loop) now join ultra.
5. THE WAVE-2 DEAD-WAIT CORPSE (pass 1): the book's "awaitReady
   before first inject" would have dead-waited the full bound —
   the heavy wave by LAW starts only AT the first paint, so a
   request-time wait had nothing to wait for. The first-doc kick
   (fires the wave at the request) is the missing half the book did
   not name; without it the fix would have ADDED a 5s cold-start
   delay to every protection-tier load.

THE LOOP'S CATCHES (three passes; each pass's finds):
- PASS 1 (the whole-diff review): the ultra-catalog fetch corpse
  (disagreement 4); the wave-2 dead-wait (disagreement 5); the sweep
  F10 pair's wrong os.path.join shape; the A4 pin's window literal.
- PASS 2 (the compile leg — the gates' blind spot): the BUILTIN_KEYS
  duplicate (my new array collided with the engine's own
  line-1122 declaration; the original kept, mine removed — the
  comment now names the single source).
- PASS 3 (the ladder + the artifact): the era-rung drift family — 13
  dated re-points (the explicit FAST_SET moved the pinned literals);
  the environmental pair verified IDENTICAL on the pristine tree;
  the probe re-run RED-26 with the FINAL instrument after the D4/D5
  additions (the first transcript's 24 retired honestly).

## (7) THE ROADMAP

- THE BETA87 ROUND (the split's second half, feel, fully gated): the
  slider's tier colors + the sensitivity/tap-commit/same-level no-op
  laws, the press-feedback linger, the notif next/prev (next/previous
  VIDEO, not ±10s) + the metadata refresh hardening, the settings
  search indexing, the SponsorBlock retirement (the feature + its
  rows + its gates), the container cookie isolation hardening + the
  border-in-group law.
- THE WARM-CACHE ROUND (named, disagreement 1): the serialized parsed
  Build restored at cold start (the AhoCorasick re-link design + the
  versioning + the integrity law).
- THE STORE-PASSWORD ROTATION QUESTION (standing, the offline file vs
  the store; the cert is the invariant — the maintainer decides).
- THE TWO STANDING OWNER DECISIONS (unchanged): the .so ABI set
  (81,572 B) + the git-history purge at c8cf8a0.
- The OfflinePages batch stays the named candidate round.
