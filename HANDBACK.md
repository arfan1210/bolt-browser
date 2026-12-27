# HANDBACK.md — v1.4.37-beta87 (the adblock engine perf + live-apply
round: the catalog scoped to the top tier, the core wave, the 5 s
fullwait retired, the preset gen bump — the brain's review channel)

THE ROUND (the owner's task book of 2026-12-27, base beta86 vc233 — the
beta86 roadmap's feel half MOVES to beta88; the owner redirected beta87
to the engine perf + live-apply). THE LOOP LAW ran its full course
(three consecutive clean reviews; the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 234 / "1.4.37-beta87" — THE SEVENTH GITHUB-BUILT BETA,
  LIVE: SOURCE 499434463 + RELEASES 499434558 (prerelease=true BOTH),
  APK 2,875,763 B under the 3,000,000 B law (HEADROOM 124,237 B — the
  runner's own line), the asset Bolt-v1.4.37-beta87.apk (the 256-name
  law) with the sha256 6e62cd2e05fa73c091d16152e29a6d792f1eab89a92e79
  0150b847ea3a85585 IDENTICAL on both repos' download-backs AND the
  signer cert PINNED on BOTH downloaded-back APKs (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT — the beta88 round's PART T re-verified both, byte-identical
  APKs); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser
  3db44398; the releases repo's own main c87a9d2a). THE GREEN RUN
  52095139335 at the tag v1.4.37-beta87 = the head ae3a75b7 (ONE run,
  ZERO corpse runs this round): the cert pins FIRST, GATE SLICE
  [1..186] ALL GREEN (rung #180 = test_v1508; the extraction: 186
  commands), ROBOLECTRIC TALLY 98/0/0/3 (the workflow's own tally
  line), the live-version guard OK, the /latest law OK, the runner's
  download-backs OK (md5 0d7a40c502a04284da7be98b19684c5a both), the
  secret gate CLEAN. The code+gates commits (f598779d P1+P2 + ae3a75b7
  P2b) PUSHED to wip/v1437; THIS P3 commit carries the records you are
  reading.
- THE LOCAL EVIDENCE (the P2b record): the FULL ladder 186/186 ALL
  GREEN — including the environmental pair (test_sitewipe/
  test_reloadgate) GREEN for the first time locally (the canonical-path
  symlink — the CI's own staging method); compileDebug +
  assembleRelease BUILD SUCCESSFUL (APK 2,875,763 B, headroom 124,237
  B, the signer cert PINNED); ROBOLECTRIC 98/0/0/3
  (scripts/v1437b87/robolectric_tally.txt — the exact baseline).
- THE KEYSTONE INVARIANTS (the twenty-ninth straight round): the
  keystore file SHA-256 0eadc7c2...edec3948 EXACT; the LEGACY store
  password opens the store while the rotated offline-file value FAILS
  AGAIN — the store-password rotation question stays OPEN for the
  maintainer (the cert is the invariant).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta87 — RED 20 failures on
  the pristine beta86 worktree (scripts/v1437b87/red_perf_probe.txt —
  the count from the transcript), GREEN on the shipping tree.
- THE HONEST TRADE (the round's own scope admission, recorded): the
  beta86 score-100 full-build first read retired WITH the owner's
  order — a cold first read at strong now rides the ~71K-rule core
  (the ~1 s class); wave 2 lands mid-page. The owner's words govern:
  "REMOVE the 5s filters fullwait blocking first paint. Readiness
  async: first-frame CSS immediate, network gate ready before first
  subresource without blocking navigation."
- THE MEASURED FIXTURES (the weight round's own numbers, re-read this
  round): adguardbase 33,955 + hageziult 272,457 net rules (the 306K
  "300k catalog" pair); the fast4+easylist core = 70,737 net +
  ~24K cosmetic selectors; strong's own built-ins ~367K (hzpro
  233,781 + easyprivacy 57,004 + the core) — the 10 s parse class the
  catalog scope cut back to ~367K, the REMAINING corpse beta88's
  shrink round kills (hzpro out of strong/ultra: strong ~70K class).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### (3a) FilterEngine — the catalog scope (D1: the catalog rows parse ONLY under ultra/ublock/custom; balanced/strong/fast parse NONE)

```java
            // v1.4.37-beta87 — THE CATALOG SCOPE (the owner's perf law,
            // dated supersedes the beta64 "rides in Balanced+" half):
            // CATALOG NOT EVERY TIER. The measured leak this round kills:
            // the owner's device carries the opted-in catalog pair
            // (adguardbase ~34K + hageziult ~272K network rules on the
            // repo fixtures — the 306K "300k catalog"), and the beta64
            // law rode them into BALANCED and STRONG too: strong parsed
            // ~673K rules (the 10 s parse / the 333MB-PSS class) while
            // its own built-ins are ~367K. THE NEW LAW: the catalog rows
            // parse ONLY where they are DERIVED (ultra + the legacy
            // ublock tier — presetCatalogOn) or EXPLICITLY opted in
            // under the custom tier (the user's own mix, the beta63
            // parity). balanced/strong/fast parse NONE — the bounded
            // tiers are built-ins only (their own wave-2 stays async).
            // The custom DOWNLOADED lists keep the beta63 law below
            // (they ride every tier except fast — a user-added list is
            // never "the catalog").
            if (!lightStage && presetHeavyWave(sPreset)) {
            if ("ultra".equals(sPreset) || "ublock".equals(sPreset)
                    || "custom".equals(sPreset)) {
            for (String[] cat : DOWNLOAD_CATALOG) {
                if (p.listEnabled(cat[0], false) || presetCatalogOn(sPreset, cat[0]))
                    jobs.add(new Object[]{
                            builtinDownload(c, p, cat[0], Long.parseLong(cat[3])), cat[1]});
            }
            }
            // custom downloaded lists
```

### (3b) FilterEngine — the core wave (D2: wave 1 == the FAST_SET at every protection tier; fast/ublock byte-identical)

```java
                // v1.4.37-beta87 — THE CORE WAVE (the owner's perf law: the
                // network gate ready before the first subresource, the ~65K
                // class): at every PROTECTION tier (balanced/strong/ultra/
                // custom) the light stage now also carries EASYLIST — wave 1
                // == the FAST_SET exactly (fast4 + easylist ≈ 70,737 net
                // rules + easylist's ~24K cosmetic selectors on the repo
                // fixtures — the display-ad core, the fast tier's own launch
                // class, live in the ~1 s-class parse). The monotonicity law
                // makes this free: FAST_SET ⊆ every tier, so the core rides
                // wherever the tier's effective set admits it; the tier's
                // remaining lists (ep/ac/hzpro + ultra's catalog/covers)
                // stay in wave 2 — ASYNC, off the main thread, never pacing
                // a navigation again (the beta86 5 s fullwait is RETIRED
                // with the same owner order). fast + ublock keep their own
                // byte-identical laws (the beta67/beta72 shapes).
                if ("fast".equals(sPreset)) {
                    if ("easylist".equals(key)) return;
                } else if (!"ublock".equals(sPreset)
                        && text.length() > LIGHT_WAVE_MAX
                        && !"easylist".equals(key)
                        && !"agmobile".equals(key)) {
                    return;
                }
            }
```

### (3c) FilterEngine — the preset generation + the bump door (D3: `coalesce skip=unchanged` never skips a commit)

```java
    /** v1.4.37-beta87 — THE PRESET GENERATION (the owner's live-apply law,
     *  directive 3: "bump the preset gen on commit so `coalesce
     *  skip=unchanged` never skips"). The preset has ridden the
     *  fingerprint since beta63, but a tier commit whose committed level
     *  equals the RUNNING build's level (the rapid A->B->A collapse; the
     *  Off->same-level return) still fingerprints unchanged — the
     *  unchanged-skip then returned BEFORE the load's tail, so the warm
     *  sweep NEVER fired: the beta86 post-parse reload flag stayed armed
     *  (a STALE surprise reload at the next unrelated load) and the
     *  tier-to-tier apply leg never ran. THE LAW: every tier COMMIT bumps
     *  this process-local counter (both commit channels call it — the
     *  shield pill + the FilterLists picker); the fingerprint carries it
     *  (below), so a commit NEVER reads unchanged — the parse ALWAYS
     *  runs, the publish always lands, the warm sweep always fires, and
     *  the reload leg always applies the committed level to the live tab
     *  WITHOUT an app restart. The coalesce still collapses rapid
     *  back-and-forth to ONE parse of the FINAL level (the 600 ms window
     *  law — unchanged). Process-local on purpose: a fresh process
     *  always parses its first load (lastParsedFp starts empty). */
    private static volatile long presetGen = 0L;

    /** v1.4.37-beta87 — bump the preset generation (the commit channels
     *  only; never requestReload — other reasons ride the fp's own
     *  state). Idempotent-safe, never throws. */
    public static void bumpPresetGen() {
        try { presetGen++; } catch (Throwable ignored) {}
    }

```

```java
    public static void bumpPresetGen() {
        try { presetGen++; } catch (Throwable ignored) {}
    }

```

### (3d) FilterEngine — the first-doc kick + the fullwait retirement comment (the kick outlives its wait)

```java
    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK: fire the pending
     *  heavy wave NOW (the first main-frame request of a cold process
     *  needs the full build BEFORE first paint; the wave's own trigger
     *  latches at the paint, so without this kick the wait has nothing
     *  to wait for). One shot, idempotent, never throws; fast never
     *  kicks (its beta67 first-paint trigger is the speed law).
     *  v1.4.37-beta87 — THE KICK OUTLIVES ITS WAIT: the owner's perf
     *  order retired the 5 s fullwait block, but the KICK stays — wave 2
     *  still fires at the first main-frame request (non-blocking now);
     *  the sooner the full build lands, the sooner the mid-page
     *  subresources consult it. */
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

    /** v1.4.37-beta86 (P0-4) — THE FULL-READY WAIT, RETIRED AT beta87 BY
     *  THE OWNER'S PERF ORDER ("REMOVE the 5s `filters fullwait` blocking
     *  first paint. Readiness async."): both call sites (the first
     *  main-frame request's 5 s block + the pageCss bridge's 400 ms
     *  full-pace) left the tree — the first document paces ONLY on the
     *  CORE (awaitReady — wave 1 carries easylist at every protection
     *  tier now), and the bridge's sheet read paces the core the same
     *  way. The METHOD is retired with them (no caller-less corpse — the
     *  requestSystemAutofill precedent runs the OTHER way: that method
     *  STAYS because its era rungs pin its shape; this one's pins re-
     *  point with dated notes). fullReady() above STAYS — the wave-2
     *  state predicate the one-shot "filters asyncfull ... pending=" line
     *  reads (the honest non-blocking replacement of the fullwait diag). */

```

### (3e) FilterEngine — the supersede skip (D4: a state-moved parse abandons; the floor exempt)

```java
        // v1.4.37-beta87 — THE SUPERSEDE SKIP (the owner's directive 4,
        // rapid switching: "background parse + debounce + atomic swap;
        // NO crash/ANR"): a FULL parse whose list state MOVED while it
        // ran (a newer tier commit landed inside the parse window — the
        // 600 ms coalesce already queued its load behind this one on
        // the synchronized lock; a list download landed) is STALE — its
        // publish would apply the WRONG tier to the live tab and the
        // reload leg would re-render the page under it before the
        // queued load corrected it. THE LAW: re-read the fingerprint
        // AFTER the parse; a mismatch abandons the whole build (no
        // publish, no fp record, no generation bump, no warm listeners
        // — the running build keeps serving; the queued load parses
        // the NEW state the moment this load returns). The LIGHT stage
        // never supersedes (its publish is the startup floor; the
        // queued full load serves the new level), and the CRASH FLOOR
        // never supersedes (it is the only live build — see floored).
        if (fullParse && !lightStage && !floored) {
            try {
                String nowFp = listsFingerprint(c);
                if (!nowFp.equals(fp)) {
                    try {
                        Diag.log(c, "filters parse superseded gen=" + generation
                                + " (the list state moved during the parse — "
                                + "the queued load serves it)");
                    } catch (Throwable ignored) {}
            ```

### (3f) FilterEngine — the fragment release (D4: the merge peak bounds)

```java
                // v1.4.37-beta87 — THE FRAGMENT RELEASE (the owner's
                    // "ultra bounded / mem sane" law): the slot drops its
                    // reference as each fragment folds — the merged-in
                    // containers ride the parent by REFERENCE and the
                    // hollow scratch is GC-eligible the moment its slot
                    // empties, instead of the whole fragment set staying
                    // pinned until the loop ends (the 677K-rule ultra
                    // build's merge peak).
                    frags[jx] = null;
                }
```

### (3g) FilterEngine — the ready line's stage word (the core wave honestly names itself)

```java
                        // v1.4.37-beta87 — THE STAGE WORD (the core-wave
                        // law): fast keeps its pinned " stage=light" (the
                        // beta67 fast4-only core, the era rungs' own word);
                        // every PROTECTION tier's light stage now carries
                        // easylist too (the ~71K-rule display-ad core) and
                        // honestly names itself " stage=core" — the wave-2
                        // rest (ep/ac/hzpro + ultra's catalog/covers)
                        // parses async and its own ready line carries no
                        // stage word (the full build, unchanged shape).
                        + (lightStage ? ("fast".equals(sPreset)
                                ? " stage=light" : " stage=core") : ""));
            } catch (Throwable ignored) {}
            // v1.4.37-beta70 (T2) — THE AD-PROBE (the live-blocking
            // proof the field log never had): the beta69 consult fix
            // made the engine's verdicts REACH the tally — the owner's
            // adblock-ON re-test now needs the honest in-app read:
            // doubleclick.net + googlesyndication.com probed through
            // the LIVE engine at every filters-ready (blocked>0 proves
            // the parse blocks ads whatever the page-side Service-
            // Worker shapes do; 0/2 names a list-state corpse on the
            // spot — a missing/stale list, an over-thin preset). Pure
            // local verdicts, no network, no page context — the
            // classic ||host^ rules are party-agnostic. The light-stage
            // ready honestly reads its subset (peterlowe's doubleclick
            // class) and the full parse's line completes the pair.
            try {
                int adp = 0;
                if (this.blocked("https://doubleclick.net/",
                        "", Type.OTHER, null)) adp++;
                if (this.blocked("https://www.googlesyndication.com/",
                        "", Type.OTHER, null)) adp++;
                Diag.log(c, "adprobe blocked=" + adp + "/2"
                        + " preset=" + sPreset
                        + (lightStage ? " stage=light" : ""));
            } catch (Throwable ignored) {}
            // v1.4.37-beta62 — THE WEIGHT LINE (the per-list weight table —
            // the owner's keep-or-cut decision data; one line per load).
            try {
                Diag.log(c, weightLine());
            } catch (Throwable ignored) {}
            // v1.4.37-beta31 (P5/P8) — THE LIST-STATE LINE (the vaguer-
            // description law: the field reports "score 78" with no way
            // to see WHY — a stale or missing list is invisible from the
            // score alone). One line per load names every default list's
            // on-disk bytes and age: the next report reads the state
            // directly (el=2.1MB/3d names an easylist three days fresh;
            // el=missing names a first-run fetch that never landed).
            try {
                StringBuilder st = new StringBuilder("filters state");
                Prefs p = Prefs.get(c);
                String[] ks = {"easylist", "easyprivacy", "peterlowe",
                        "agmobile", "agurltrack", "agcookie", "hzpro",
                        "antiafk"};
                String[] ab = {"el", "ep", "pl", "am", "au", "ac", "hz", "ak"};
                for (int i = 0; i < ks.length; i++) {
                    File f = builtinUpdateFile(p, ks[i]);
                    if (!f.exists()) { // the bundled asset may still carry it
                        st.append(' ').append(ab[i]).append("=asset");
                        continue;
                    }
                    long age = System.currentTimeMillis()
                            - (p.l("listTs_" + ks[i], 0L) > 0
                            ? p.l("listTs_" + ks[i], 0L) : f.lastModified());
                    st.append(' ').append(ab[i]).append('=')
                            .append(f.length() / 1024).append("KB/")
                            .append(age / 86400000L).append('d');
                }
                // v1.4.37-beta63 — the preset's state word (every load's
                // state line names the tier it ran under; the profile
                // word is retired).
                st.append(" preset=").append(sPreset);
                Diag.log(c, st.toString());
            } catch (Throwable ignored) {}
```

### (3h) BrowserActivity — the sweep's cosmetic cache clear (D3: every publish kills the dead-generation sheets)

```java
            // v1.4.37-beta87 — THE COSMETIC CACHE CLEAR (the owner's
            // live-apply law, directive 3: "stronger->weaker must clear
            // the tab's cached cosmetic/pageCss so weakening actually
            // shows live"): every publish bumps the generation, so every
            // pre-existing cssCache/cosmeticPartCache key is a DEAD key
            // (the key carries the generation) — a stale-tier sheet can
            // never hit again, and the 32-slot LRU does not keep paying
            // the old tier's memory (an uncapped ultra sheet is the
            // 275 KB class PER entry). Cleared at EVERY sweep fire (wave
            // 1, wave 2, every tier commit's publish, every list update)
            // — the fresh keys rebuild on demand, the bounded tiers sync
            // (sub-frame) and the ultra sheet rides the background
            // prewarm + the late leg (the beta86 laws).
            try {
                synchronized (cssCache) { cssCache.clear(); }
                synchronized (cosmeticPartCache) { cosmeticPartCache.clear(); }
            } catch (Throwable ignored) {}
```

### (3i) BrowserActivity — the beta86 post-parse reload leg (the tier-to-tier apply door the beta88 round will RE-EXAMINE — the owner's Round 1.1 order retires the delayed reload for the instant swap)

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

### (3j) BrowserActivity — the pill's commit channel (the bump + the fetch + the debounced parse)

```java
    protected void applyShieldDetent(int d) {
        if (d <= 0) {
            presetReloadPending = false;   // beta86: an Off commit never reloads post-parse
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
        // fires -> the post-parse reload applies the committed level to
        // the live tab. The Off commit (d <= 0) never bumps (the beta86
        // law: no parse follows an Off — nothing to apply).
        try { com.bolt.browser.adblock.FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
        try { com.bolt.browser.util.TunnelBlock.syncPreset(this); } catch (Throwable ignored) {}
        try { com.bolt.browser.adblock.FilterEngine.fetchMissingAsync(this); } catch (Throwable ignored) {}
        try { com.bolt.browser.adblock.FilterEngine.requestReload(this, "preset"); } catch (Throwable ignored) {}
    }

```

### (3k) BrowserActivity — the first-doc CORE wait (1200 -> 1800 ms)

```java
                                // v1.4.37-beta87 — THE CORE WAIT (the core-wave
                                // law): the bound moves 1200 -> 1800 ms — at
                                // every protection tier wave 1 now carries
                                // EASYLIST beside the light lists (the ~71K
                                // display-ad core, the fast tier's own launch
                                // class), and the field device parses it in
                                // the ~1.0-1.3 s class: the 1200 ms bound
                                // raced the publish and failed open at the
                                // worst moment (the tester's cold first read).
                                // 1800 covers the core with margin; fast's
                                // fast4-only core keeps landing well inside
                                // it. The wait still ends the MOMENT the core
                                // publishes (the READY_MON wake law).
                                boolean nowReady = FilterEngine.get()
                                        .awaitReady(1800L);
```

### (3l) BrowserActivity — the honest non-blocking asyncfull read

```java
                        // on the CORE (the ready wait above — wave 1 carries
                        // easylist at every protection tier now); wave 2 still
                        // FIRES at this first request (the first-doc kick —
                        // the sooner the full build lands the sooner the
                        // mid-page subresources consult it) but NOTHING waits
                        // on it. The honest non-blocking read: ONE line per
                        // process while a wave-2 was pending at a first doc
                        // ("filters asyncfull ... pending=1" — the state was
                        // measured, never felt). THE HONEST TRADE (recorded
                        // with the owner's order): the beta86 score-100
                        // first-read capability retired — a cold first read at
                        // strong now rides the ~71K core; the wave-2 build
                        // lands mid-page (async, bg priority) and the sweep
                        // re-arms the live tabs the moment it publishes.
                        try {
                            // v1.4.37-beta86 (P0-4) — THE TIER SCOPE (kept): fast
                            // NEVER kicks (its easylist rides the beta67
                            // first-paint trigger — fast keeps beating Via; the
                            // speed law); every protection tier kicks the
                            // pending heavy wave NOW.
                            boolean fastTier = false;
                            try {
                                fastTier = "fast".equals(
                                        com.bolt.browser.adblock.FilterEngine
                                                .currentPreset());
                            } catch (Throwable ignored) {}
                            if (prefs.adblockEnabled() && !fastTier) {
                                com.bolt.browser.adblock.FilterEngine
                                        .kickHeavyForFirstDoc();
                                if (!asyncFullLogged
                                        && !FilterEngine.get().fullReady()) {
                                    asyncFullLogged = true;
                                    String fwh = Fx.baseDomain(Fx.hostOf(url));
                                    try {
                                        com.bolt.browser.util.Diag.log(
                                                getApplicationContext(),
                                                "filters asyncfull host=" + fwh
                                                        + " pending=1");
                                    } catch (Throwable ignored) {}
                                }
                            }
                        } catch (Throwable ignored) {}
```

### (3m) FilterListsActivity — the picker's commit channel (the same bump law)

```java
            // v1.4.37-beta87 — THE PRESET GEN BUMP (the owner's live-apply
            // law — the pill's commit door has it; the picker rides the same
            // law): the commit rides the fingerprint's pgen so the coalesced
            // load NEVER reads skip=unchanged — the parse always publishes,
            // the warm sweep fires, the post-parse reload applies the tier
            // to the live tab without a restart.
            try { FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
```

## (4) THE PROOF INSTRUMENT

### (4a) the rung (test_v1508, section F — the wiring + the RED transcript + the probe)

```python
print("F. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")
need("versionCode 234" in GRADLE
     and 'versionName "1.4.37-beta87"' in GRADLE,
     "F1 the source of truth: build.gradle 234 / 1.4.37-beta87")
need(CHG.find("## [1.4.37-beta87]") == CHG.find("## ["),
     "F2 the CHANGELOG top is the beta87 entry (newest first)")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta87" not in aboutArr[1][:4000],
     "F3 the About array stays STABLE-ONLY (beta87 never rides the "
     "array — the beta85 retirement law)")
need("python3 scripts/test_v1508.py" in REL,
     "F4 this rung wired into release.sh (after test_v1507)")
if SWEEP:
    need('old_code, new_code = "233", "234"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta86", "1.4.37-beta87"'
         in SWEEP,
         "F5 the sweep rides the 233->234 pins")
    need('"1507")]' in SWEEP,
         "F6 the sweep FREEZES its predecessor (1507 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta87.py" in SWEEP
         and "instant_load_probe_beta86.py" in SWEEP,
         "F7 the sweep carries the F-run probe re-point family")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "F8 the RED transcript rides scripts/v1437b87/red_perf_probe.txt "
     "(the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta87.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F9 the probe is GREEN on this tree (instant_load_probe_beta87 — "
     "the RED-on-pristine-beta86 instrument; the beta86 probe RETIRES "
     "behind it, the standing convention)")

```

### (4b) the probe (instant_load_probe_beta87 — RED-on-pristine-beta86 / GREEN-on-this-tree)

```python
The round (the owner's task book of 2026-12-27, base beta86 vc233 —
the beta86 roadmap's feel half MOVES to beta88; the owner redirected
beta87 to the adblock engine perf + live-apply):
(1) CATALOG NOT EVERY TIER (strong = bounded built-ins; the 306K
    catalog pair leaves strong/fast/balanced; ultra keeps the full
    uBlock catalog, parsed async, bounded memory).
(2) THE FULLWAIT REMOVAL (readiness async: the first document paces
    the CORE — the core wave carries easylist at every protection
    tier — first-frame CSS immediate, the network gate ready before
    the first subresource, wave 2 fires but never blocks).
(3) LIVE-APPLY (the preset gen bump — `coalesce skip=unchanged`
    never skips a commit; the level applies to the live tab without a
    restart; the cosmetic/pageCss caches clear at every publish so
    weakening actually shows live).
(4) RAPID SWITCHING (background parse + debounce + atomic swap + the
    supersede skip; no crash/ANR).```

## (5) THE OWNER STEPS (the acceptance reads)

- THE CATALOG READ: at strong/balanced the tester's score no longer
  rides the owner's opted-in catalog pair — the state line reads
  `preset=strong` with NO cat= legs in the weight line; the picker's
  catalog rows name "rides in Ultra (+ uBlock) tiers only".
- THE CORE READ: a cold start + the first navigation — the app-start
  diag stamps 1.4.37-beta87 vc234; NO "filters fullwait" line EVER
  (the block is gone); the one-shot "filters asyncfull host=<base>
  pending=1" names the wave-2 state honestly; the ready line reads
  `stage=core` at the protection tiers (`stage=light` stays fast's
  own word).
- THE LIVE-APPLY READ: drag the pill — the sheet stays open; the
  visible page reloads ONCE after the coalesced parse ("preset apply
  reload-once" in the diag); the level applies WITHOUT an app
  restart, both directions; rapid switching neither stalls nor
  crashes (the supersede line may name an abandoned parse — that is
  the corpse-namer working, not a failure).
- THE ULTRA READ: the first switch to ultra fetches the catalog legs
  on demand; YouTube plays FIRST LOAD through the player guard (the
  @@ player?/get_watch?/videoplayback allows; the ad paths stay
  blocked — the tester's ad rows keep losing).
- THE HONEST EXPECTATION to carry into beta88: strong's parse is still
  the ~367K class (hzpro rides STRONG_SET — the beta86 monotonic law
  kept every built-in there); the 6-8 s parse + the heavy PSS read
  the owner's Round 1.1 task book names is exactly this residue —
  beta88 (vc235) shrinks the tiers (strong ~70K NO hz; ultra <=150K
  NO catalog/hz), pre-compiles each tier ONCE in the background, and
  swaps the active compiled set INSTANTLY on commit.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

- THE SCOPE DISAGREEMENT, RESOLVED BY THE OWNER'S OWN REDIRECT: the
  beta86 roadmap named beta87 as the FEEL half; the owner's beta87
  task book redirected to the engine perf (the feel half moves to
  beta88) — recorded in the rung docstring + this handback's state
  section.
- THE HONEST TRADE (named above, section 2): retiring the beta86
  score-100 full-build first read was the owner's own order; the
  cold-first-read-at-strong now rides the core — the beta88 shrink
  round closes the residue.
- THE LOOP'S PASS-1 CATCHES (the P1+P2 commit's own record): the
  fetchMissingAsync ultra gate (the beta86 P0-2 loop catch — without
  it ultra's catalog legs would never fetch and the parse would ride
  empty legs silently); the fullWaitLogged set deleted WITH its
  writer (no caller-less corpse); the one-shot honest non-blocking
  asyncfull read REPLACING the block (not just deleting it).
- THE P2b LADDER CATCHES (the full local ladder's tail slice, both
  DATED RE-POINTS at era rungs whose pinned targets the round
  legitimately moved): (1) test_beta97_round — the cold-engine
  first-doc wait pin rode the retired 1200 ms literal; re-pointed
  onto the 1800 ms core wait with the dated note (a LATENT
  BETA86-SHIPPED pin, caught by beta87's ladder — the beta86 P3
  records commit moved targets AFTER the green run's tag). (2)
  test_v1505's C6 — ANOTHER LATENT BETA86-SHIPPED FAILURE (the CI-
  migration record moved to the archive; the rung read a MOVED
  target; no ladder ran after the P3 commit). THE NAMED LESSON: a
  records commit (P3) that moves a pinned target MUST run the tail
  rungs locally before the tag — the era rungs do not read the
  archive+live concatenation until a later round re-points them.

## (7) THE ROADMAP

- BETA88 = ROUND 1.1 (the owner's task book, already in hand): the
  tier shrink (REMOVE hz + the 300k catalog from strong/ultra
  DEFAULTS; strong ~70K; ultra <=150K; ULTRA_SET must NOT alias
  STRONG_SET), the pre-compile + instant swap (compile each tier's
  bucket+AhoCorasick ONCE in the background; ATOMIC swap on commit;
  NO reparse on switch; NO delayed reload-once; the cosmetic cache
  clear + the immediate re-inject), the YouTube ultra/strong player
  whitelist, the memory bounds (active + spare; no 527MB; no
  trim-storm).
- THE FEEL HALF of the iron-out (beta86's P1, still awaiting its
  round): the slider's tier colors + the sensitivity/tap-commit laws,
  the press linger, the notif next/prev, the settings search, the
  SponsorBlock retirement, the container border law.
- THE WARM-CACHE ROUND (the serialized parsed Build — the named
  follow-up); the OfflinePages batch; THE TWO OWNER DECISIONS AWAITED
  (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0);
  the store-password rotation question (the maintainer decides).
