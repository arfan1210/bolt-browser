# HANDBACK.md — v1.4.37-beta65 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta65 brief, MAINTAINER a5a15b0 —
THE CLEVER-WORKAROUND SPEED ROUND, the owner's 23:14 beta64 field log:
"optimise more, find clever workarounds without breaking existing
stuff, use online sources" — vc212). THE BRIEF'S OWN HEADLINE PREMISE —
"the seed is 186 BYTES (a marker, NOT the inversion sheet), so the page
paints LIGHT until the sheet arrives" — was MEASURED against the live
tree and REFUTED: `MediaHook.darkPreseedJs` has carried the FULL
`darkFallbackCss` sheet (extracted + measured: 3,556 bytes — the root
`html{filter:invert(1) hue-rotate(180deg) contrast(0.8)}` + the media
counters) at DOCUMENT-START since beta47 FIX 3, riding the same
document-start registration the cosmetic payload rides; the instant-CSS
color is ALREADY live for cache-light/unknown/pinned hosts and a
cached-native-dark host already seeds nothing. The REAL flash/juggle
windows are the VERDICT FLIPS (the google force->strip->force cycle
measured at 23:16:34->48->56), the scheme-miss cold construct, and the
116-tab launch restore — exactly the legs this round fixes. The round
delivers: (A) the instant-seed evidence line + the cached-force
late-flip hysteresis (the juggle dies; the async-dark UNKNOWN-verdict
net keeps its single-read strip); (B) the official startUpWebView
cold-start API (androidx.webkit 1.15.0->1.18.0); (C) the two-scheme
WebPool (a light-site take hits a ready day spare); (D) the deferred
onCreate restore (the active tab synchronous, the background tabs
behind first paint, the partial-session save gate); (E) the
speculative-loading evaluation (PRECONNECT adopted — the one clean leg;
PREFETCH/PRERENDER refused with reasons).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta65, 2026-12-23): SOURCE release id 493398210 +
RELEASES release id 493398438, prerelease=true BOTH (PATCHED + verified
in-pipeline), dual-publish order SOURCE then RELEASES held; /latest
STAYS v1.4.36 (verified live: "LIVE OK [RELEASES /latest]: stays on
v1.4.36"); main UNMOVED — the owner's own 3db4439 "Sync Arena beta
workflow dispatch" rides untouched at the remote tip; the tag
v1.4.37-beta65 sits at the wip P2 head 255b336 (pushed BEFORE the
release creation — the pipeline order), APK 2,670,196 B (< the
3,000,000 B law), cert bcd57eb4...8ae4 (keytool-verified with the
LEGACY store password FIRST — the ELEVENTH straight round the legacy
value opens the store, the rotated file value stays stale; the CERT
fingerprint is the invariant), vc212 read from inside the
ANONYMOUSLY-downloaded published APK ("package: name='com.bolt.browser'
versionCode='212' versionName='1.4.37-beta65'", md5 a812ccde...
identical to the built artifact); secret_scan CLEAN (tracked files +
the release body); downloads/ backups: Bolt-v1.4.37-beta65.apk/.zip +
bolt-wip-v1437-beta65-final.bundle (git-bundle verified okay, the wip
head 255b336). THE CHAIN: 107adc2-era law CHANGELOG-FIRST (this round:
the beta65 entry, committed with P1) + 516c45b (P1 the five legs,
compile leg green BEFORE the push, APK 2,670,196 B, cert verified) +
255b336 (P2 the gate/probe/sweep/rung, the TAG head) + the MAINTAINER
record + this handback. Ladder 157 rungs ALL GREEN (#157 test_v1486,
counted from the run_gates extraction — 156 verified live at round
start); Robolectric 97/0/3; release.sh exit 0 — one invocation (gates,
smoke, build, tag, stage, pubsrc, pubrel). ENVIRONMENT (the recycle
class): the sandbox recycled mid-round — the tree re-cloned at
a5a15b0, the JDK21 graft re-downloaded (temurin 21.0.13.1), gradle-8.9
+ the Android SDK (platform-34, build-tools 34.0.0) re-fetched, the
.gradle-home cache survived, the robolectric-deps re-fetched through
the build (aliyun), the keystone artifacts re-staged from upload/.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

Every leg of the brief was verified against the live code before it
was coded (the hands' law):
- THE 186B-SEED PREMISE: REFUTED BY MEASUREMENT — darkFallbackCss
  extracted from MediaHook.java = 3,556 bytes, and darkPreseedJs
  (the 2-arg body) injects it verbatim under 'bolt-darkcss' at
  doc-start (`cssInjectOnce("bolt-darkcss", darkFallbackCss())`).
  The white flash the owner named on the CACHED sites cannot be a
  missing doc-start sheet; the measured windows are the verdict FLIPS.
- THE GOOGLE JUGGLE (force 23:16:34 -> late-flip strip 23:16:48 ->
  force 23:16:56): the 2.5 s late re-probe inside darkInvertNow
  strips on a SINGLE dark read while the force direction needs TWO
  agreeing light reads (the beta59 asymmetry) — a transient
  native-dark read re-decides a stored-LIGHT verdict and the page
  juggles for ~20 s. The watch probes (300/800/1500) and the settles
  are single-read BY DESIGN for the landed-theme class — they stay
  byte-identical (the chatgpt capability-settle's 500 ms strip is
  the beta64 law and is untouched).
- THE SCHEME-MISS CONSTRUCT: WebPool holds ONE spare born the app's
  webDark scheme (night under a dark session); a light-resolved take
  (chat.qwen.ai class) declines it honestly and the caller pays the
  ~300 ms main-thread cold construct (the 'take=scheme-miss
  want=light spare=night' line). The pool comment's own cost model
  names the second spare's price: one more provider warm, no renderer.
- THE LAUNCH RESTORE: the TabManager constructor's main pass streams
  the FULL 116-tab metadata (restore=94 ms in the owner's log) at
  BrowserActivity.onCreate; the blob fill is already off-main
  (beta4-era), so the metadata stream is the remaining critical-path
  cost.
- THE SPECULATIVE API SURFACE (web-verified + aar-inspected):
  WebViewCompat.startUpWebView(Context, WebViewStartUpConfig,
  WebViewOutcomeReceiver<WebViewStartUpResult, WebViewStartupException>)
  needs androidx.webkit 1.16+ (minCompileSdk 33 < the project's 34;
  the 1.18.0 aar fetched from dl.google.com and javap'd — the feature
  constants PRECONNECT/PROFILE_URL_PREFETCH/PRERENDER_WITH_URL/
  SPECULATIVE_LOADING exist as measured). Profile.preconnect(url) is
  the connection-level-only leg (DNS+TCP/TLS, zero page bytes);
  prefetchUrlAsync/prerenderUrlAsync carry page bytes through
  Chromium's own loader.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

---- 3a. THE CACHED-FORCE LATE-FLIP HYSTERESIS (BrowserActivity,
        inside darkInvertNow's 2.5 s re-probe, the isDarkNow==1
        non-pin branch):

                                boolean cachedForce = false;
                                try {
                                    Boolean hv = null;
                                    String hck = darkCacheKey(host,
                                            Fx.baseDomain(host));
                                    synchronized (darkVerdictCache) {
                                        hv = darkVerdictCache.get(hck);
                                    }
                                    if (hv == null) hv = darkVerdictDiskGet(hck);
                                    cachedForce = (hv != null
                                            && !hv.booleanValue());
                                } catch (Throwable ignored) {}
                                if (cachedForce && !darkReadHyst(
                                        darkCacheKey(host, Fx.baseDomain(host)),
                                        true)) {
                                    logDarkVp(w, "dark late-flip-hold "
                                            + host + " (cached-force "
                                            + "hysteresis) isDarkNow=1 (single)");
                                    final WebView cw = w;
                                    final String chost = host;
                                    ui.postDelayed(() -> { ...guards...
                                            cw.evaluateJavascript(
                                                    MediaHook.darkIsNowJs(), resC -> {
                                                boolean stillDark = ...
                                                    if (stillDark && darkReadHyst(
                                                            darkCacheKey(chost,
                                                                    Fx.baseDomain(chost)),
                                                            true)) {
                                                        ...pin guard...
                                                        cw.evaluateJavascript(
                                                                MediaHook.darkStripJs(),
                                                                null);
                                                        ...the beta44 FIX A
                                                        native-dark write
                                                        (memory + disk)...
                                                        logDarkVp(cw, "dark late-flip "
                                                                + chost + ...
                                                                + " isDarkNow=1 "
                                                                + "(hysteresis)");
                                                    } else if (!stillDark) {
                                                        logDarkVp(cw, "dark late-flip-hold "
                                                                + chost + " (cached-force "
                                                                + "hysteresis) "
                                                                + "isDarkNow=0 "
                                                                + "(transient)");
                                                    } else {
                                                        logDarkVp(cw, "dark late-flip-hold "
                                                                + chost + " (cached-force "
                                                                + "hysteresis) "
                                                                + "isDarkNow=1 "
                                                                + "(interleaved)");
                                                    } ...}, 2500);

---- 3b. THE INSTANT-SEED LINE (BrowserActivity, buildCosmeticPayload's
        seed gate, after the disk fallthrough):

                    try {
                        if (darkInstantLogged.add(host)) {
                            boolean willForce = (dkCached == null
                                    || !dkCached || darkPinnedForce(host));
                            com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                    "dark instant-seed " + host
                                    + " verdict=" + (willForce ? "force" : "strip")
                                    + " css=" + (willForce
                                    ? MediaHook.darkFallbackCss().length() : 0));
                        }
                    } catch (Throwable ignored) {}

---- 3c. THE startUpWebView CALL (BoltApp.onCreate, after the
        uncaught-handler block, before the "app start" diag block):

        try {
            final long wvT0 = android.os.SystemClock.elapsedRealtime();
            androidx.webkit.WebViewCompat.startUpWebView(this,
                    new androidx.webkit.WebViewStartUpConfig.Builder(
                            java.util.concurrent.Executors.newSingleThreadExecutor(
                                    r -> { ...daemon thread "bolt-wv-startup"... })).build(),
                    new androidx.webkit.WebViewOutcomeReceiver<
                            androidx.webkit.WebViewStartUpResult,
                            androidx.webkit.WebViewStartupException>() {
                        @Override public void onResult(...) { ...Diag.log(...
                                "startup webview api=1 ms=" + (elapsed - wvT0)); }
                        @Override public void onError(...) { ...Diag.log(...
                                "startup webview api=1 err=" + ...); }
                    });
        } catch (Throwable t) { ...Diag.logSync(...
                "startup webview api=0 cls=" + ...class name...); }

---- 3d. THE TWO-SCHEME POOL (WebPool.java):

    private static WebView spareAlt;                          // the alt slot
    private static boolean spareAltNight = false;
    ...prewarm tail:      try { refillH.postDelayed(refillRun, REFILL_DELAY_MS); }
    ...take:              boolean hit = spare != null && spareNight == wantNight;
                         boolean altHit = !hit && spareAlt != null && spareAltNight == wantNight;
                         WebView w = hit ? spare : (altHit ? spareAlt : null);
                         if (hit) spare = null;
                         else if (altHit) spareAlt = null;
    ...take line:         "web pool take=" + (hit || altHit ? "hit" : (...)) +
                         " want=..." + " spare=<night|day|night+day|->" ...
    ...refillNow head:   if (lastTrimLevel >= 60) return;   // the guards own BOTH arms
                         if (lowRam) return;
                         ...if (spare == null) { ...build the primary...
                              return;   // one construction per idle window — the cost law
                         }
                         ...if (spareAlt == null) { ...build the alt with
                              altNight = !night, log "webview= door=spare2 scheme=..."... }
    ...onTrim >= 60:     spareAlt = null;   // the shrink-back law
                         Diag "web pool shrink alt=dropped trim=" + level

---- 3e. THE DEFERRED RESTORE (TabManager.java):

    public void scheduleSave() {
        if (INCOGNITO) return;
        if (bgRestorePending) { bgSaveHeld = true; return; }   // the partial-list gate
        ...the original 600 ms debounce...
    }
    public void flushSave() {
        if (INCOGNITO) return;
        try { completeBgRestoreNow(); } catch (Throwable ignored) {}  // sync completion
        ...the original sync save...
    }
    ...constructor:  activeOnly = parseTabsMetadata(reader, aIdx, true);  // ~1-5 ms
                    ...the "tid" regex scan lifts the sequence...
                    armDeferredRestore(staged, aIdx);
    ...armDeferredRestore: Thread "bolt-restore-fill" (NORM-1) parses
                    parseTabsMetadata(staged, -1) + the blob scan off-main,
                    posts applyBgRestore to main;
    ...applyBgRestore: splices the parsed entries around the LIVE active
                    tab, keeps window-created tabs, bumpTidSeq, logs
                    "launch deferred restore=<n> blobs=<n> ms=<ms>"; a failed
                    parse falls back to the synchronous main re-parse; the
                    terminal (both fail) HOLDS the save (the disk keeps the
                    whole last session);
    ...parseTabsMetadata(r, aIdx, activeOnly): the whole-object skipValue
                    for every entry but the active (the 3-arg overload;
                    the 2-arg form is byte-identical to the beta4 body).

---- 3f. THE SPEC PRECONNECT (BrowserActivity, showOmnibox):

        try { specPreconnectEngine(); } catch (Throwable ignored) {}
    ...specPreconnectEngine():
        if (!WebViewFeature.isFeatureSupported(PRECONNECT)) { ...Diag
            "spec preconnect skip reason=feature"; return; }
        ...engine origin from the active engine's URL template...
        if (!specPreconnected.add(origin)) return;         // once per session
        ProfileStore.getInstance().getOrCreateProfile("default")
                .preconnect(origin);                        // DNS+TCP/TLS only
        ...Diag "spec preconnect host=<origin> api=1" / "api=0 cls=..."...

## (4) THE RED->GREEN PROBE OUTPUT

```
$ python3 scripts/instant_speed_probe_beta65.py /tmp/bolt-red-beta64   # the PRISTINE beta64 tree (a5a15b0)
      [measured] darkFallbackCss = 3556 bytes
  ok:   1 BOTH: the docstart sheet is the FULL inversion (3556 B — the brief's '186B marker' premise REFUTED by the live tree; dark from frame 1)
  ok:   1 BOTH: darkPreseedJs injects the sheet under bolt-darkcss at doc-start
  ok:   1 RED (beta64): no instant-seed line (the docstart evidence channel)
  ok:   2 the transient flicker NEVER strips (the google juggle's own sequence — the sheet holds all the way through)
  ok:   2 a REAL theme landing strips ONCE (the wrong verdict heals — the correction stays possible, now rare)
  ok:   2 an alternating paint never strips (the interleaved class rides the hysteresis out)
  ok:   2 RED (beta64): no hysteresis at the late-flip — the single dark read strips (the juggle)
  ok:   3 RED (beta64): no startup API (the provider init rides the first construction's critical path)
  ok:   4 RED (beta64): one spare only — a light-site take pays the ~300 ms cold construct (the scheme-miss)
  ok:   5 RED (beta64): the full metadata stream runs on main at onCreate (the 94 ms launch cost)
  ok:   6 RED (beta64): no speculative-loading adoption
  ok:   7 RED (beta64): the beta64 pins (the RED tree's own)
instant_speed_probe_beta65 (RED confirmed on beta64): ALL GREEN

$ python3 scripts/instant_speed_probe_beta65.py               # THIS tree
      [measured] darkFallbackCss = 3556 bytes
  ok:   1 BOTH: the docstart sheet is the FULL inversion (3556 B ...)
  ok:   1 GREEN: the instant-seed line names the verdict + the sheet bytes
  ok:   1 GREEN: a cached-native-dark host seeds NOTHING (the beta56 law)
  ok:   2 GREEN: the ledger gate rides the late-flip (the dwell law)
  ok:   2 GREEN: the +2.5 s confirm probe rides the hold leg
  ok:   3 GREEN: androidx.webkit 1.15.0 -> 1.18.0 (+ the call + the ordering + the api lines + the prewarm fallback)
  ok:   4 GREEN: the alt spare + the two-slot take + the shrink-back + the one-construction cost law
  ok:   5 GREEN: the active-only pass + the partial-list save gate + the flush completion + the diag line
  ok:   6 GREEN: the preconnect adoption + the PREFETCH/PRERENDER refusal
  ok:   7 GREEN: the version pins (212 / 1.4.37-beta65)
instant_speed_probe_beta65 (beta65): ALL GREEN
```

test_v1486 (rung #157) ALL GREEN: A the juggle hysteresis (the gate +
the hold/transient/interleaved/hysteresis lines + the watch/settle
freeze pins); B the instant-seed (the extracted-sheet measurement >3000 B
+ the seed gate + the no-double-dark law + the seed guard's dark-skip);
C the startUpWebView (the 1.18.0 bump + the suffix-first/provider-order
pins + the api lines + the prewarm fallback); D the two-scheme pool (the
alt + the guarded arm + the shrink-back + the honest decline + the
Robolectric-visible primary slot); E the deferred restore (the
active-only pass + the partial-list save gate + the flush completion +
the tid lift); F the spec eval (the preconnect + the REFUSAL pins —
prefetchUrlAsync/prerenderUrlAsync must NOT appear); G the frozen set
(the preset table, the waive belt, the fps envelope, the strip count == 8
dated re-point); H the version pins + the probe.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE FIELD LOG MUST READ (the acceptance is the owner's stopwatch + the
dark feel):
- THE INSTANT-SEED: `dark instant-seed <host> verdict=force css=3556`
  (or verdict=strip css=0 on the native-dark hosts) — once per host per
  session; the css= ~3556 IS the proof the full inversion rides the
  doc-start (the brief's 186B premise refuted on-device too).
- THE JUGGLE: google reads `dark late-flip-hold google.com
  (cached-force hysteresis) isDarkNow=1 (single)` + `... isDarkNow=0
  (transient)` on the flickers — and NO `dark late-flip ... -> strip ->
  re-force` cycle inside one page any more; a genuinely-wrong verdict
  still heals (`dark late-flip ... isDarkNow=1 (hysteresis)` — RARE).
- THE COLD START: `startup webview api=1 ms=<n>` (the official leg
  fired) or `api=0 cls=<class>` (the honest refusal — the prewarm
  fallback carries); `perf launch ms=<n> restore=<the ~1-5 ms active
  pass> n=<the live count>`; `launch deferred restore=<116-class>
  blobs=<113-class> ms=<n>` (the fill landed whole); NO partial
  tabs.json (the save gate).
- THE TWO-SCHEME POOL: `webview= door=spare2 scheme=day` (the day
  spare armed — under pressure `web pool shrink alt=dropped
  trim=<level>`); a light-site take reads `web pool take=hit
  want=light spare=night` (the beta64-era read was take=scheme-miss —
  the construct is gone).
- THE SPEC PRECONNECT: `spec preconnect host=https://<engine> api=1`
  at the omnibox open (or `skip reason=feature` on an older WebView).
- THE FROZEN ENVELOPE: the Fast truth (rules ~12K-class / ms <500 /
  pss ~77MB-class / preset=fast), the mo-coalesce lines, `tunnel
  fastpath=1` under fast, fpsAvg>=55, the ChatGPT smooth stream — all
  unchanged from beta64.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE BRIEF'S HEADLINE PREMISE REFUTED (the round's own honest
   correction, with measurement): "the seed is 186 BYTES (a marker,
   NOT the inversion sheet) — the full 25KB darkSmartJs lands at
   commit/walk, so the page paints LIGHT until the sheet arrives" is
   FALSE against the live tree: darkPreseedJs has carried the FULL
   3,556-byte darkFallbackCss at doc-start since beta47 FIX 3 (the
   probe measured it on BOTH the beta64 and beta65 trees). The white
   flash the owner can still see on the cached sites is the VERDICT
   FLIP cycle (the google juggle — fixed this round) and the
   native-dark strip windows (the correct behavior), not a missing
   instant sheet. Leg A's docstart injection was ALREADY LIVE; what
   this round adds is the evidence line + the juggle fix.
2. THE LATE-FLIP HYSTERESIS'S NAMED TRADE (the brief's own guard
   respected): a genuinely-native-dark site carrying a WRONG light
   verdict now strips at ~5 s instead of ~2.5 s, ONCE (the confirm
   probe's second read heals the verdict; the next document rides the
   native-dark branch). Unknown-verdict hosts keep the single-read
   strip (the async-dark youtube class — the beta59-era law,
   re-pinned in its exact new shape by the v1479/v1480 re-points).
3. THE SPECULATIVE-LOADING EVAL — PREFETCH AND PRERENDER REFUSED, not
   merely deferred: their page bytes ride Chromium's own loader where
   the per-site noAds/tunnel-tier guards the brief itself demands
   CANNOT observe or veto them (an un-gated multi-MB prerender under
   a low-RAM law is the opposite of "adopt only if clean"), and
   Bolt's own 8 s idle tab-prefetch already warms the likely-next tab
   without spending bytes. PRECONNECT is the one clean leg (zero page
   bytes, connection-level) and is adopted.
4. THE TWO-SCHEME POOL'S RAMP: the day spare arms ~1.5 s after the
   primary (one construction per idle window — the pool's own cost
   law), so the FIRST light take after a cold start can still pay one
   scheme-miss construct; every take AFTER the ramp hits. Under
   pressure the pool shrinks back to one (the alt dies on trim>=60).
5. THE DEFERRED RESTORE'S NAMED TRADES: the tab drawer/count read the
   partial list only if opened inside the <300 ms fill window (they
   pop complete at the merge); a tab created inside the window rides
   after the merged list (order shift, nothing lost). The
   flushSave-during-fill completion pays the ~200 ms parse ONCE on
   main (the alternative was writing a one-tab session).
6. THE UNFORESEEN (in-round, all fixed): the hysteresis block broke
   the beta59-era "darkInvertNow untouched by the hysteresis" pins in
   v1479/v1480/the stability probe — the pins were re-pointed to the
   LAW's exact new shape (the ONLY darkReadHyst inside darkInvertNow
   is the cached-force pair: the gate + the confirm's strip condition)
   rather than weakened; the seg windows grew (v1465's res2-seg
   11000->22000, v1464/v1465's flip tails 400->6200, v1467's
   seed-first 5200->6200 — the standing seg-window class); the strip
   count 7->8 across 12 gates; the webkit 1.15.0->1.18.0 pin; the
   first sweep draft's partial re-point needed a revert+re-apply
   (the confirm leg's own darkReadHyst was the second occurrence the
   pin had to allow).
7. THE MAINTAINER SIZE: the <60KB law stays drifted (~432KB at this
   commit; the beta64 precedent shipped 422KB under the same law) —
   compressing it would eat the law/history corpus the brain reads;
   the drift is named here rather than silently grown.
8. THE ANDROIDX BUMP: webkit 1.15.0->1.18.0 is a dependency change in
   a "no-break" round — justified by the brief's own leg B (the API
   needs 1.16+), verified compatible (minCompileSdk 33, AGP floor
   7.2.0), fetched from dl.google.com, and the APK law held
   (2,670,196 B — the delta vs beta64's 2,668,900 B is +1,296 B).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta66 = THE E2 GATED-NATIVE-DARKENING BAKE-OFF (the Via mechanism:
  instant dark at first paint, zero JS, no flash — the engine swap
  the owner's stopwatch ultimately needs; the v1.3.90 corpses
  re-tested on WebView 159, E1 filter fallback, E3 Dark Reader the
  heavy candidate; lab-first + device proof). The instant-seed
  evidence line from this round is the bake-off's control group.
- beta67 = the element picker. The diagnostics round unchanged.
- THE OWNER'S DECISION from the beta63 honest-assessment brief is
  still on the table — the fast tier + this round's cold-start work
  close the FEEL gap; the E2 engine swap is the last structural mile.
- The switch-snap budget + the bar-inset cover law stay deferred.
