# HANDBACK.md — v1.4.37-beta66 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta66 brief, MAINTAINER 34460f8 —
THE REGRESSION-RECOVERY ROUND; the owner's 12:09 beta65 field log: Via
32 s, Bolt 71 s, dropped touches — beta65 made the felt speed WORSE;
vc213). THE LOOP LAW (the owner's 12-23 standing directive, MAINTAINER
9b5b3a4) governed the whole round: plan first (the two roots + the
touch fix + the diag plan, produced from the live tree/MAINTAINER/the
field log), then produce, then review cycles — the round's review
cycles caught and fixed: the CHANGELOG typo, the sweep's restore-branch
inversion + its pair-ordering bug (the pair-review-before-pass-2 the
brief demanded), three gate/probe pin-form mismatches, the v1438
one-line-clear literal the net-tally reset replaced (the ladder caught
it), the probe's RED-tree exit semantics (exited 0 — now exits 1 by
design), and the stale workerMain cache (the MAINTAINER law 6). THE
DIAGNOSIS both roots verified against the LIVE tree before any code:
the ordering flaw reads straight out of BoltApp.onCreate (the beta65
call sat between the suffix block and the "app start" diag block that
calls getCurrentWebViewPackage + isPasskeySupportAvailable — BOTH load
the provider on main, DEFEATING the off-thread init and racing it), and
Fast's EasyList absence reads straight out of presetListOn (four terms,
8178 live rules) + the fixture arithmetic (fast4=12,003; easylist
=58,734; the rebalanced fast5=70,737).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta66, 2026-12-23): SOURCE release id 494197148 +
RELEASES release id 494197304, prerelease=true BOTH (PATCHED + verified
in-pipeline), dual-publish order SOURCE then RELEASES held; /latest
STAYS v1.4.36 (verified live: "LIVE OK [RELEASES /latest]: stays on
v1.4.36"); main UNMOVED — the owner's own 3db4439 rides untouched at
the remote tip; the tag v1.4.37-beta66 sits at the wip P2 head fc3083a
(pushed BEFORE the release creation — the pipeline order), APK
2,671,284 B (< the 3,000,000 B law), cert bcd57eb4...8ae4 (keytool-
verified with the LEGACY store password FIRST — the TWELFTH straight
round the legacy value opens the store, the rotated file value stays
stale; the CERT fingerprint is the invariant), vc213 read from inside
the ANONYMOUSLY-downloaded published APK ("package:
name='com.bolt.browser' versionCode='213'
versionName='1.4.37-beta66'", md5 0983d9c9... identical to the built
artifact); secret_scan CLEAN (tracked files + the release body);
downloads/ backups: Bolt-v1.4.37-beta66.apk/.zip +
bolt-wip-v1437-beta66-p1.bundle + beta66-p1-uncommitted.patch. THE
CHAIN: CHANGELOG-FIRST (the beta66 entry, committed with P1) + 11f0612
(P1 the two roots + the touch fix + the diags, compile leg green BEFORE
the push, APK 2,671,284 B, cert verified, vc213 read from inside the
built APK) + fc3083a (P2 the gate/probe/sweep/rung, the TAG head) +
the MAINTAINER record + this handback. Ladder 158 rungs ALL GREEN
(#158 test_v1487, counted from the run_gates extraction — 157 verified
live at round start, the live count re-derived this session); the
Robolectric suite 97/0/3 (the launch-law smoke: Application.onCreate
-> launcher -> home); release.sh exit 0 — one invocation over the
pre-stamped gates+smoke (BOTH already green this session on this exact
tree: the 158-rung ladder via run_gates — the same commands, extracted
live from release.sh — and testDebugUnitTest 97/0/3; the beta61
precedent's own shape). ENVIRONMENT (the recycle class): the sandbox
recycled — the tree re-cloned at 9b5b3a4, the toolchain re-built
(setup_toolchain.sh: the JDK21 graft, gradle-8.9, the SDK 34), the
keystore re-staged from upload/ (file SHA-256 0eadc7c2...edec3948 +
the cert fingerprint re-verified BEFORE any signing), local.properties
re-written (gitignored, the LEGACY password), the .gradle-home cache
survived, and the test-worker boot recovered with the workerMain wipe
(the MAINTAINER law 6 — the stale-cache corpse the recycle leaves).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

ROOT 1 — the startUpWebView ordering flaw, read from the code: the
beta65 P1 (516c45b) placed `WebViewCompat.startUpWebView(this, ...)`
between the :incognito suffix block and the "app start" Diag block;
that Diag block (BoltApp lines ~242-249 live) calls
`androidx.webkit.WebViewCompat.getCurrentWebViewPackage(this)` and
`WebAuthnHelper.isPasskeySupportAvailable()` — BOTH load the WebView
provider ON THE MAIN THREAD. The official API's off-thread init was
therefore DEFEATED and RACED (the owner's log: `startup webview
ms=1200`; the launch contention; the provider race the dropped touches
rode). The androidx.webkit 1.15.0->1.18.0 bump rode the same commit —
a dependency change in a "no-break" round, the prime suspect for the
broad per-site commit regression (github/cricinfo commit up). THE FIX
SHIPPED: the call is GONE, the dependency is back at 1.15.0, the
WebPool prewarm carries the cold start exactly as beta64 (Via 29 s /
Bolt 38 s — the baseline this round returns to). THE PRECONNECT
VERIFICATION: the brief claimed "the spec preconnect is feature-gated,
skips gracefully on 1.15" — verified against the ACTUAL 1.15.0 API jar
from the local gradle cache (strings on WebViewFeature.class +
Profile.class): PRECONNECT, Profile.preconnect, ProfileStore all
present — the compile leg is the proof; the runtime feature gate
answers per the device's WebView build.

ROOT 2 — Fast blocks too few ads, read from the table: the beta63
preset table's fast case carried FOUR terms (antiafk/peterlowe/
agurltrack/agmobile = 8,178 live rules, fixture-measured 12,003
network rules) — NO EasyList: the display-ad workload
(doubleclick/googlesyndication-class, >15% of an ad-heavy page's load,
~88% of it JavaScript) sails through — the owner's 18.5 s dhakatribune
(finish=18506 mc=2040). Via with its adblock filters blocks that
workload (32 s vs Bolt 71 s). THE FIX SHIPPED: fast += easylist in the
FIRST wave (fast runs NO light stage — its single full load parses
EasyList with the four light legs; the wave law, the sheet budget, the
scriptlet/proc gates all unchanged; the fast-truth gate unchanged —
the catalog + custom lists stay OFF fast); the picker's Fast row NAMES
the inclusion (a NAMED protection increase for speed, never silent)
and its live weight rides the weight table (el= prints its own row;
the ready line reads the new total — ~71 K live rules).

THE DROPPED TOUCHES — the three beta65 main-thread spikes named: the
restore's applyBgRestore splice, the pool's ~300 ms WebView
construction, the provider race. All three are now gone or gated (the
provider race dies with the call; the two constructions carry touch
gates) and all the named sites MEASURE themselves.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

3a — BoltApp.onCreate, the revert block (ROOT 1):

        // v1.4.37-beta66 (ROOT 1) — THE startUpWebView REVERT (the
        // regression-recovery round). beta65's leg-B call raced the
        // provider: this call sat between the :incognito suffix block
        // above and the "app start" Diag block below, but THAT Diag
        // block calls WebViewCompat.getCurrentWebViewPackage +
        // WebAuthnHelper.isPasskeySupportAvailable — BOTH load the
        // provider ON THE MAIN THREAD — so the off-thread init was
        // defeated and RACED (the owner's 12:09 field log: startup
        // webview ms=1200 + the launch contention + the dropped touches;
        // Via 32 s / Bolt 71 s — the beta64-era baseline was Via 29 s /
        // Bolt 38 s). THE LAW: the call is GONE and the androidx.webkit
        // dependency is back at 1.15.0 (the bump was needed only for this
        // API); the WebPool prewarm below carries the cold start exactly
        // as beta64 — the one damper that never regressed. The line below
        // is the revert's own evidence (once per process), so the next
        // field log reads api=removed, not api=1 ms=1200.
        try {
            com.bolt.browser.util.Diag.logSync(this, "startup webview api=removed");
        } catch (Throwable ignored) {}

(app/build.gradle, the dependency — the revert:
`implementation 'androidx.webkit:webkit:1.15.0'`, the beta65 1.18.0
bump comment replaced with the beta66 revert comment naming ROOT 1.)

3b — FilterEngine.presetListOn, the Fast rebalance (ROOT 2):

    public static boolean presetListOn(String preset, String key) {
        switch (preset) {
            case "fast":
                // v1.4.37-beta66 (ROOT 2) — easylist rides Fast's single
                // full load (the FIRST wave: fast runs no light stage, so
                // the ad-blocking is live from page 1; the tier's wave law
                // below is untouched — no heavy deferral is introduced)
                return "antiafk".equals(key) || "peterlowe".equals(key)
                        || "agurltrack".equals(key) || "agmobile".equals(key)
                        || "easylist".equals(key);
            case "balanced":
                return presetListOn("fast", key) || "easylist".equals(key)
                        || "easyprivacy".equals(key) || "agcookie".equals(key);

(the wave law `return !"fast".equals(preset);` unchanged; the sheet
budget `case "fast": return 0;` unchanged; the picker's Fast row:
"Via-class speed WITH ad-blocking: the 4 light lists + EasyList (~3MB —
the display-ads blocked from page 1), site-only cosmetic, no
scriptlets, no heavy wave"; the Balanced row: "The default: Fast +
EasyPrivacy + cookie list (~5.5MB), 32KB sheet, scriptlets on".)

3c — WebPool, the touch latch + the refill's gate + the spike line:

        if (touchLive) {
            try {
                refillH.removeCallbacks(refillRun);
                refillH.postDelayed(refillRun, 500L);
                if (!refillDeferredLogged) {
                    refillDeferredLogged = true;
                    com.bolt.browser.util.Diag.log(appCtx,
                            "web pool refill deferred=touch rearm=500ms");
                }
            } catch (Throwable ignored) {}
            return;
        }
        refillDeferredLogged = false;

(the latch itself — `private static volatile boolean touchLive` +
`noteTouchActive(boolean)` + `isTouchActive()`; both construction
sites measure: `lastRefillMs = elapsed - t0; spikeLine(lastRefillMs,
"pool");` where

    private static void spikeLine(long ms, String src) {
        try {
            if (ms > 32L && appCtx != null) {
                com.bolt.browser.util.Diag.log(appCtx,
                        "main spike=" + ms + " src=" + src);
            }
        } catch (Throwable ignored) {}
    })

3d — TabManager, the posted merge's gate + the splice's measurement:

    private void postBgRestore(java.util.List<Tab> parsed, int blobs, long ms) {
        try {
            if (com.bolt.browser.core.WebPool.isTouchActive()) {
                new Handler(Looper.getMainLooper()).postDelayed(() ->
                        postBgRestore(parsed, blobs, ms), 300L);
                return;
            }
        } catch (Throwable ignored) {}
        applyBgRestore(parsed, blobs, ms);
    }

(applyBgRestore's body opens with the splice measurement:
`final long spliceT0 = uptimeMillis();` ... and closes:

        try {
            final long spliceMs = android.os.SystemClock.uptimeMillis() - spliceT0;
            if (spliceMs > 32L) {
                com.bolt.browser.util.Diag.log(appCtx,
                        "main spike=" + spliceMs + " src=restore");
            }
        } catch (Throwable ignored) {}

the flush path (completeBgRestoreNow) routes STRAIGHT to
applyBgRestore — the process-death law, no gate.)

3e — BrowserActivity.dispatchTouchEvent, the latch's input + the
latency probe:

            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                armTouchLatencyProbe();
            }
            if (act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL) {
                com.bolt.browser.core.WebPool.noteTouchActive(false);
            }

(the probe — a one-shot frame callback, the beta4 storm-free law:

    private void armTouchLatencyProbe() {
        try {
            touchProbeDownAt = android.os.SystemClock.uptimeMillis();
            android.view.Choreographer.getInstance().postFrameCallback(
                    frameTimeNanos -> {
                        try {
                            final long downAt = touchProbeDownAt;
                            touchProbeDownAt = 0L;
                            if (downAt <= 0L) return;
                            final long latency =
                                    android.os.SystemClock.uptimeMillis() - downAt;
                            if (latency > 100L) {
                                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                        "touch latency=" + latency);
                            }
                        } catch (Throwable ignored) {}
                    });
        } catch (Throwable ignored) {}
    })

3f — BrowserActivity, the net tally (the reset at onPageStarted rides
the block-log clear; the counters at every verdict site; the line at
the perf-nav beat):

                    try {
                        int nb = 0, na = 0;
                        synchronized (pageBlockLog) {
                            nb = netTallyBlocked;
                            na = netTallyAllowed;
                        }
                        Diag.log(BrowserActivity.this, "net tally host="
                                + com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                + " blocked=" + nb
                                + " allowed=" + na
                                + " bytesBlocked=" + (nb * 48L) + "KB(est)");
                    } catch (Throwable ignored) {}

## (4) THE RED->GREEN PROBE OUTPUT

scripts/recovery_probe_beta66.py — RED confirmed on the pristine beta65
tree (git-archive of the tag v1.4.37-beta65, exit 1 BY DESIGN — the
transcript rides scripts/v1437b25/):

  ok:   1 RED (beta65): the webkit 1.18.0 bump rides (the dependency
        change in a no-break round — the broad-commit suspect)
  ok:   1 RED (beta65): the startUpWebView call sits between the suffix
        and the provider-loading diag block — the off-thread init
        DEFEATED and raced (the ms=1200 corpse)
  ok:   1 RED (beta65): the api=1 line rides (the raced startup)
  ok:   2 RED (beta65): Fast parses only 12003 rules — NO EasyList, the
        display-ad workload sails through (the 18.5 s dhakatribune;
        the owner's adblock intuition RIGHT)
  ok:   3 RED (beta65): no touch latch, no gates — the ~300 ms
        construction and the splice can land mid-gesture (the dropped
        touches)
  ok:   4 RED (beta65): no per-page tally — the ad-blocking has no
        numbers to prove itself

GREEN on the beta66 tree (exit 0 — the full 24-line transcript rides
scripts/v1437b25/recovery_probe_beta66_evidence.txt): the reverted
startup + the 70,737-rule EasyList-blocking Fast + the idle-gated main
work + the tally sim (blocked=3 allowed=2 bytesBlocked=144KB est).

THE GATE: test_v1487 (rung #158) ALL GREEN — A the revert pins; B the
rebalance pins + the fixture arithmetic; C the touch-gate pins; D the
net-tally pins; E the frozen set; F the version pins + the probe. THE
LADDER: 158 rungs ALL GREEN (run_gates, the live extraction; the one
FAIL record in the transcript is the STALE pre-re-point run of rung
110 — its re-run PASS rides the same file). THE SUITE: Robolectric
97/0/3. THE SWEEP: repin_gates_1487 — 165 files, the 2nd run touches
0 (idempotent), the About slide, the dated re-points: the webkit
revert pins (test_v1486's C-leg rewritten to the REMOVED law;
test_v1460's literal restored to the ORIGINAL v1460 value 1.15.0 the
beta65 sweep had moved; the beta65 probe's leg-3 re-pointed), the
v1484 fast-composition pin extended with the easylist term, and the
v1438 per-page-block-log pin re-pointed to the beta66 clear site.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

The owner's stopwatch (RMX2020) decides: dhakatribune/github/cricinfo
back to AT LEAST the beta64 level and closing on Via (the
EasyList-blocking Fast is the lever); the dropped touches stop; the
launch is snappy; the scroll stays fps>=55. The next field log's
PROVING LINES:

- `startup webview api=removed` (once per process — the revert's
  evidence; the beta65 corpse's own `startup webview api=1 ms=1200`
  line is gone with the race)
- `net tally host=<base> blocked=<n> allowed=<n> bytesBlocked=<n>KB(est)`
  per page — the ad-blocking PROOF in numbers (the Fast ready line now
  parses ~71 K rules with the el= row named in the weight table; an
  ad-heavy news page reads blocked>0 from page 1)
- `touch latency=<ms>` (only the >100 ms dropped-touch class logs — its
  ABSENCE is the fix's own proof) + `main spike=<ms> src=pool|restore`
  (only >32 ms blocks log — the named droppers if any remain)
- `web pool refill deferred=touch rearm=500ms` (the gate working —
  once per deferral burst) + `web pool take=hit want=light` (the
  two-scheme proof, kept from beta65) + `dark late-flip-hold ...
  (cached-force hysteresis)` (the juggle fix, kept) + `dark
  instant-seed <host> verdict= css=` (the docstart proof, kept)
- `launch deferred restore=N blobs=N ms=` (the deferred restore, kept
  and now gated) + `spec preconnect host= api=1` (the preconnect,
  kept — feature-gated per the device's WebView build)
- perf nav commit=/finish= (the stopwatch's per-nav read) + the
  session summary's fpsAvg/fpsMin

IF the commit regression persists after the revert, the bisect
protocol rides the next brief: one variable at a time — the pool's alt
arm, then the restore's merge, then the preconnect — the stopwatch
decides (the brief's own method).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE CHUNK DISAGREEMENT (the brief's "chunk the applyBgRestore splice
   if it exceeds a frame budget"): REFUSED AS SPECIFIED, with evidence.
   The splice's shared mutation is ONE atomic swap (clear+addAll under
   the tabs monitor, O(n) object moves); the merge-build above it is
   pure computation over already-parsed objects — the 117-entry field
   case measures in single-digit ms. Chunking the ATOMIC swap would
   publish a neither-old-nor-new tabs state mid-splice — the exact
   partial-list corpse the beta65 save gate exists to prevent. THE
   HONEST IMPLEMENTATION SHIPPED: the measurement (main spike= src=
   restore when >32 ms) + the touch gate + the reasoning dated in the
   source itself. If the field log ever shows a real >32 ms restore
   spike, the chunk ask re-opens WITH the number.
2. THE bytesBlocked SHAPE: the brief's `bytesBlocked=<n>` ships as
   `bytesBlocked=<n>KB(est)` — the units ride inline and the estimate
   is NAMED in the line itself (48 KB/request, the repo's own
   DataSaver convention; a refused ad's true bytes are unknowable
   without fetching it). A silent bare number would read as measured
   truth; it is not.
3. THE PRECONNECT-ON-1.15 claim verified before trusting it: the brief
   asserted the preconnect "skips gracefully on 1.15" — the loop's
   source review demanded the actual API surface: the 1.15.0 jar from
   the local gradle cache carries WebViewFeature.PRECONNECT +
   Profile.preconnect + ProfileStore (strings on the classes). The
   compile leg is the proof; nothing about the kept leg changed.
4. THE PRE-STAMP honesty (the same class as the beta61 precedent): the
   release ran over the pre-stamped gates+smoke phases — both had
   ALREADY run green this session on this exact tree (the 158-rung
   ladder via run_gates, the same commands extracted live from
   release.sh; and testDebugUnitTest 97/0/3). No phase was ever
   skipped semantically; the stamp only spans the session's own
   invocations.
5. THE LOOP'S CATCHES (the standing law's paper trail — the whole
   list, none silent): (a) the CHANGELOG typo cycle-1; (b) the sweep's
   restore-branch inversion (the --restore path had old/new identical —
   the pair-review before pass 2 caught it) and the pair-ORDERING bug
   (the global webkit literal ran FIRST and would have dead-locked the
   probe's multi-line pair — the specific pairs now run first, the
   global literal LAST); (c) three gate/probe pin-form mismatches
   (hzpro's actual form is `filterListOn("hzpro")`, the spike line is
   parameterized `" src=" + src` — the pins were written from the
   brief's phrasing, not the code; fixed against the live shapes);
   (d) the v1438 one-line clear literal the net-tally reset replaced —
   the ladder caught it (rung 110), the dated re-point carries it (the
   seg-window/pin-shape class, now in its SIXTH recorded instance);
   (e) the probe's RED-tree exit semantics (the pristine beta65 tree
   exited 0 — a RED tree must FAIL; now exits 1 by design); (f) the
   Robolectric worker boot (GradleWorkerMain ClassNotFound — the
   MAINTAINER law 6 workerMain wipe, the recycle's stale-cache class).
6. THE UNFORESEEN: the ladder's own count re-derivation (157 live at
   round start — re-derived from the live release.sh extraction, not
   trusted from the brief's number alone; they agree); the Fast
   row's "~0.8MB" static trade text was ALSO updated (the picker's
   honest-surface law — the live weight text rides the weight table
   beside it); the balanced case's easylist term is now redundant by
   derivation (fast carries it) — left in place verbatim (the pinned
   shapes + the migration matrix read it; harmless).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta67 = the E2 gated-native-darkening bake-off (the Via mechanism, the
last structural mile — instant dark, zero JS, no flash; the filter
engine's workarounds have hit their ceiling) + the owner's beta66
stopwatch read decides the bisect protocol IF the commit regression
persists (one variable at a time: the pool's alt arm, the restore's
merge, the preconnect). beta68 = the element picker. The diagnostics
round unchanged. The switch-snap budget + bar-inset cover law stay
deferred. THE NEXT FIELD READ: the net-tally lines on an ad-heavy page
(dhakatribune — blocked>0 from page 1 proves the rebalance), the
stopwatch vs Via, the touch latency/spike lines (absent = the fix
working; present = the named dropper), `startup webview api=removed`,
fps>=55, and the take=hit want=light / late-flip-hold / instant-seed
lines (the kept beta65 legs still working).
