# HANDBACK.md — v1.4.37-beta81 (the CI-cutover round + the quick-settings
shield slider, the brain's review channel)

THE ROUND (the task book of 2026-12-26): PART A — the CI cutover proven
LIVE (the activation + the full-path ci-test1 + the cleanup + the cutover
record); PART B — the first REAL GitHub-built beta: the binary shield
toggle REPLACED by the discrete 5-stop slider, the per-site "this site"
row retired from the quick-settings shield only. THE LOOP LAW ran its
full course (plan -> produce from the live tree + MAINTAINER + HANDBACK
-> review -> re-review -> the compile-shape proofs -> the differential
audit -> push).

## (1) THE STATE / IDs

- versionCode 228 / "1.4.37-beta81" — THE FIRST GITHUB-BUILT BETA (the
  publish trail below). /latest keeps v1.4.36 on BOTH repos; main UNMOVED
  at 3db4439 (API-verified this session, twice).
- The chain on wip/v1437: 5ca3aa33 (P1b activation: the four secrets +
  the workflow file, BYTE-IDENTICAL) -> aa1f2646 (P1c corpse #1: the
  retired `tools` package) -> f323bff9 (P1d corpse #2: the
  sdkmanager-not-on-PATH) -> f8bce7bc (P1e corpse #3: the missing
  playwright) -> adda7d0b (P1f corpse #4: the ubuntu-26.04 drift — the
  runner image now PINNED ubuntu-24.04) -> 42b37102 (P2 the beta81
  feature + the gates + the sweep; the tag v1.4.37-beta81 rides it) ->
  the docs commit (this HANDBACK + the MAINTAINER record + the README
  cutover).
- THE KEYSTONE INVARIANTS re-verified FIRST (the TWENTY-EIGHTH straight
  round, from upload/bolt.keystore — the real binary; the mojibake twin
  never touched): the file SHA-256 == 0eadc7c2…edec3948; the LEGACY store
  password opens the store (keytool, alias bolt); the cert SHA-256 ==
  BC:D5:…:8A:E4. THE FOUR ACTIONS SECRETS are LIVE (the sealed-box API —
  BOLT_KEYSTORE_BASE64 / BOLT_STORE_PASSWORD / BOLT_KEY_PASSWORD /
  RELEASES_PAT); the keystore decodes at runtime, passes both pins FIRST
  (before any build/sign), and the if:always hygiene step rm's it (proven
  in the green run).
- THE CI-TEST1 TRAIL (all machine-verified, then cleaned up — the tag +
  both releases + the marker tag deleted, 404s checked): run #1 died at
  the Android SDK step (the retired `tools` package); run #2 died at the
  pinned-platform step (sdkmanager not on PATH); run #3 died at the
  ladder's three Playwright rungs; run #4 died at the playwright install
  (ubuntu-26.04); run #5 (51930005408) GREEN END-TO-END: pins-first, the
  env-signed build (no fallback needed), 173/173 ladder, Robolectric
  98/0/0/3, the apksigner cert pin, the size law 2,917,335 B, the dual
  prerelease publish (498263265 / 498263299), the download-back md5
  e0ce7344… (matched on both repos AND on zai's independent download),
  /latest v1.4.36, main unmoved.

## (2) THE WORKING EVIDENCE (what was proven this session)

- THE GREEN BETA81 RUN (51932242337): GATE SLICE [1..174] ALL GREEN on
  the runner — rung #174 IS the shield-slider gate (test_v1502) —
  Robolectric 98/0/0/3 (the exact local baseline), the signer cert PINNED
  (apksigner, on the final APK), the size law 2,918,043 B, the dual
  prerelease publish (SOURCE 498281971 -> RELEASES 498282011, both
  prerelease=true), the download-back md5 021ad966… matched on both repos
  AND on zai's independent download (the sha256:
  fe418d2c945b4ac24b1ae2ff2932fca8af58aa678a6adc9bdcb9fd7e4c1f94df).
- THE FOUR RUNNER CORPSES + the fixes each carry a dated note INSIDE
  scripts/ci/release.yml (the law: the diagnosis AND the fix ride the
  file): (1) the retired `tools` package — the setup-android action is
  GONE, the runner's own preinstalled SDK + the pinned-platform step
  install exactly android-34/34.0.0; (2) sdkmanager not on PATH — the
  absolute binary resolved + ANDROID_HOME + the bin dir exported via
  $GITHUB_ENV; (3) the three Playwright rungs (the beta55/61 gates) —
  playwright==1.57.0 + pillow + the bundled chromium ride their OWN step,
  pinned to the sandbox's era; (4) ubuntu-latest drifted to 26.04 — the
  runner image is now PINNED ubuntu-24.04 (the image is toolchain).
- THE LOCAL FULL-GATE DIFFERENTIAL: every test_v* gate run on BOTH the
  pristine beta80 tree and the feature tree — ZERO DRIFT (the only
  failure-set difference: test_v1502 itself, RED on pristine BY DESIGN;
  the 39 identical failures on both are the environmental subset — the
  javac/gradle-cache rungs the recycled sandbox no longer carries; the CI
  ladder covers them, 174/174 GREEN live).
- THE COMPILE-SHAPE PROOFS (the sandbox lost javac to the recycle):
  Math.round(int) + the anonymous-class capture/snap shape compile- and
  run-verified via java's single-file source launcher (live evidence,
  "apply 2 / Balanced tint=3 / snap 2 / reload").
- THE BYTE-IDENTITY LAW held through every workflow edit (cmp-verified
  before every push; the validator ALL GREEN at each iteration — 23 ->
  24 steps).

## (3) THE FEATURE (the anchor-sliced verbatim — the slider lives in
BrowserActivity's showShieldSettings orbit)

```java
showSheetMenu("Shield", shieldSliderHeader(all, saved), null, rows);
```
(the master switchRow is GONE; the sheet renders title -> slider ->
rows; the "This site — " host row is DELETED from this sheet only —
showSiteSettings keeps every per-site escape)

```java
protected View shieldSliderHeader(long all, String saved) {
    final String[] names = {"Off", "Fast", "Balanced", "Strong", "Ultra"};
    final int[] tint = {getColor(R.color.accent_mono), getColor(R.color.accent_green),
            getColor(R.color.accent), getColor(R.color.accent_orange),
            getColor(R.color.accent_pink)};
    String preset = "balanced";
    try { preset = prefs.filterPreset(); } catch (Throwable ignored) {}
    final boolean masterAtOpen = prefs.adblockEnabled();
    final boolean customPreset = masterAtOpen && "custom".equals(preset);
    final int start = masterAtOpen ? detentOfPreset(preset) : 0;
```
(the level TextView rides ABOVE the SeekBar — box.addView(level) before
box.addView(sb); the title "Block ads and trackers" + the counter sub
under it; custom rides the strong slot with the honest "Custom" label)

```java
int d = Math.max(0, Math.min(4, Math.round(progress)));
if (fromUser) {
    touched[0] = true;
    s.performHapticFeedback(android.view.HapticFeedbackConstants.CLOCK_TICK);
    applyShieldDetent(d);
}
```
(the snap: SeekBar(max=4) reports the ROUNDED detent on change; onStop
re-sets the exact detent — `s.setProgress(d)`; the tint + the level name
+ the contentDescription re-paint live)

```java
protected void applyShieldDetent(int d) {
    if (d <= 0) {
        prefs.setAdblock(false);
        try { com.bolt.browser.util.TunnelBlock.apply(this); } catch (Throwable ignored) {}
        return;
    }
    prefs.setAdblock(true);
    prefs.setFilterPreset(new String[]{"", "fast", "balanced", "strong", "ultra"}[d]);
    try { com.bolt.browser.util.TunnelBlock.syncPreset(this); } catch (Throwable ignored) {}
    try { com.bolt.browser.adblock.FilterEngine.fetchMissingAsync(this); } catch (Throwable ignored) {}
    try { com.bolt.browser.adblock.FilterEngine.requestReload(this, "preset"); } catch (Throwable ignored) {}
}
```
(Off = the beta24 master law byte-identical; a tier = the FilterLists
picker's own live channel; the master-state crossing reloads ONCE on
release: `if (prefs.adblockEnabled() != masterAtOpen) reloadIfLive()`)

THE GATES: rung #174 test_v1502 + instant_load_probe_beta81 (RED 18 on
pristine beta80 — scripts/v1437b81/red_shield_slider_probe.txt — GREEN
here) + repin_gates_1502 (146 files, idempotent; the ONE dated pair
re-points test_v1439's beta19-era shield-sheet pin; the beta79 probe's
version pin re-pointed surgically). The About beta81 entry at [0] (its
own one-line summary names the slider + the CI move); the CHANGELOG
section (the workflow's notes extractor reads it — verified live: the
beta81 release notes came from CHANGELOG.md).

## (4) THE PROOF INSTRUMENT (what the next rounds read)

- THE PIPELINE IS THE GATE PATH NOW: a v* tag push runs build + the FULL
  174-rung ladder + Robolectric + the cert pin + the size law + the dual
  prerelease publish + the download-back + the /latest law — a red rung
  STOPS the release before anything publishes (the failed runs #1-4
  published nothing — proven live).
- THE DIAGNOSTIC SURFACE of the cutover: the run's own log lines are the
  evidence trail (the PINNED OK lines, the GATE SLICE tallies, the XML
  tally, the md5 download-backs); the MAINTAINER record carries the four
  corpse diagnoses verbatim. The owner's field install of beta81 closes
  the loop (the physical half of the in-place-update proof: same
  com.bolt.browser + the same cert, machine-verified on the runner — the
  md5 chain of custody reaches zai's independent download).
- THE KNOWN HONEST LIMITS: the APK is v2/v3-signed only (NO v1 JAR
  signature — no META-INF/*.RSA) so a local openssl cert read is
  impossible; the local cert proof rides the runner's apksigner verify +
  the md5 chain (named in MAINTAINER). The owner's on-device install +
  the slider's field read are still the acceptance test for the feature
  itself (the five field asks below).

## (5) THE ACCEPTANCE / THE OWNER STEPS (the exact resume point)

THE OWNER (phone-only): install the beta81 APK OVER the installed beta80
(the release: github.com/arfan1210/bolt-browser-releases/releases/tag/
v1.4.37-beta81 — the same com.bolt.browser + the same cert, so it updates
IN PLACE; this ONE install is the physical half of the CI-cutover proof).
THEN THE FIVE FIELD READS (the owner's EYE):
1. the shield sheet: the slider at the top — the level name above it, the
   color rising grey -> green -> blue -> orange -> magenta as you drag,
   the snap onto each stop, the tick per stop;
2. the level applying live: drag to Fast on a heavy-ad site, reload-ish
   feel; drag to Ultra; the counter line under the slider still reads the
   all-time blocked + saved estimate;
3. the "This site" row GONE from the shield sheet — and the site menu
   (top-left) still carries every per-site escape;
4. Off works as the old master switch did (reload once on release);
5. whether Fast feels faster on the usual sites vs Ultra's heavier
   shield (the trade the presets always carried, now one gesture away).

IF ANY FIELD READ FAILS (the slider doesn't apply, the tint wrong, the
site menu broken): report to the brain with the export DevLog — the gates
pin all of this statically, so a field failure names the code path.

THE NEXT SESSION'S STANDING STATE: the pipeline is primary; release.sh is
the FALLBACK. A next beta = push code to wip/v1437 + push the tag — the
workflow does everything else (this round proved it end-to-end twice:
ci-test1 + beta81).

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

DISAGREEMENTS with the task book's letter (evidence-backed):
1. "test_v1501 rung #172" for the shield-slider gate — REFUTED against
   the live tree: test_v1501.py IS the beta80 visual gate at rung #172
   (scripts/v1437b39/ladder_173.txt). The new gate is test_v1502.py at
   rung #174 (the ladder is 174 now; test_arena_visuals slid to #173).
2. The task book's "the ci-test1 tag at the current wip P2 head" — the
   tag had to ride the head AFTER the activation commit (the workflow
   file must exist in the tag's tree for the run to fire at all);
   re-pointed through the four corpse fixes (delete + re-push each time).
3. The dry-smoke-then-ci-test2 sequence (the CI-migration record's plan)
   vs the task book's own supersession (secrets present = the full path
   on ci-test1) — followed the task book; the dry smoke remains available
   for a secrets-absent future if ever needed (the workflow's mode is
   keyed on secrets-absent, not on the tag name).
4. THE OWNER'S PROOF re-sequenced (named): the task book ordered the
   owner's ci-test1 install BEFORE the cleanup; in this async round the
   ci-test1 releases were deleted before the owner could touch them —
   the machine side of the proof is complete (the cert pin + the md5
   chain + the same package), and the OWNER'S PHYSICAL INSTALL rides the
   BETA81 release (one install proves both the cutover and the feature).
   The judgment call: do not leave a throwaway tag's APK as the owner's
   install surface when the real beta carries the same proof.
5. "The uploaded bolt.keystore.txt is mojibake — never use it" — the
   THIS-round upload (bolt.keystore, 2.6 KB) IS the real binary (the
   SHA-256 pin matched); the mojibake twin was an earlier round's corpse.
   The hash pin is the arbiter, named in MAINTAINER.
6. The ladder rung count from prose ("rung #172") vs the extraction —
   the extraction is the law; the counts above come from the live runs
   (173 at ci-test1; 174 at beta81).

THE LOOP'S CATCHES: the wrong-run-id poll (51927713730 = corpse #2's run
— keyed the real run by head_sha); the three probe pin bugs (A3's
sb-vs-s parameter; C1/C2's split spans hitting comments/call sites —
all caught by the RED/GREEN runs BEFORE any commit); the
release-notes grep artifact ("release exists" was the echoed script, not
the execution — the actual leg was a clean first-time create; the
created_at timestamps mirror the tag commits' dates); the ci-test1
release-not-finding-META-INF moment (the v2/v3-only signature — the
honest limit named above); the secret_scan && push chain held at EVERY
push (six gated pushes, zero gates skipped).

## (7) THE ROADMAP (queued)

- THE BETA81 FIELD READ (the owner's EYE — the five asks above) + the
  visual/UX follow-ups it names.
- THE MAINTAINER COMPRESSION (the <60KB law vs ~680KB — the standing
  deferral, a doc-surgery round of its own; this round appended
  honestly).
- The diagnostics round (version-stamp, sweep-docstring chain,
  chain-debt doubles, dual-python deps, the Robolectric counts line).
- The standing beta80+ queue: the element picker; the BATCH-SELECTION UX
  (the owner's ask); the E2 verdict-gated native design refinements.
- THE PIPELINE'S NEXT HARDENING (not urgent — the round proved the
  primary path): a stable v1.4.37 someday rides the same workflow with
  FLAG="" and takes /latest (the workflow's stable branch is written +
  type-checked, never yet exercised — the first stable release is its
  proving run).

THE LOOP LAW binds the next prompt.
