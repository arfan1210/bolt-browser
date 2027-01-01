# BETA109 REVIEW TRAIL (Freebuff <-> zai, live on `freebuff/b109`)

## Freebuff push 1 — P1 + P2 + P4 + staged P3
- **Freebuff (coder):** built the missing `interactions` section in
  `SettingsItemsActivity` (`buildInteractions`), wired `Voice search` to the new
  `voiceSearch` pref and `BrowserActivity.startVoiceSearch`; added `pick=<title>`
  deep links + `scrollToRowTitle`/`rowsSnapshot`; added `destCat/destPick` to
  both search indexes and `settings parity entries=<n> phantoms=0` diagnostics.
  Added per-pane compact bars in split, grouped tab-menu pick mode in
  `TabsActivity`, same-tab no-op, other-pane auto-swap, one-tap swap on the
  slim divider, and retired the thick pick chips. Added `IncognitoWipe`,
  startup favicon sweep, honest cache-guard `freedBy=`/`found=`, StorageTruth
  badges + gap text. Staged TinyASR with dossier + blocking gate; Blood
  roadmap note in MAINTAINER.
- **Known local gap (honest):** this workspace has no JDK/Gradle/Android SDK
  and no Rust/NDK/device, so the Java/Kotlin tree was NOT compiled here and
  Robolectric was NOT run here. The beta108 push in the previous round DID
  NOT COMPILE on its first push and zai fixed it on-branch; this round's code
  is written carefully against the live sources but CI is the first compile.
- **Static checks run locally:** `instant_load_probe_beta109.py` is RED (55
  failures) on pristine beta108 HEAD and GREEN on this tree; `test_v1530.py`
  GREEN; `repin_gates_1530.py` idempotent (0 on second run);
  `instant_load_probe_beta108.py`, `beta107`, `beta106` GREEN; `release.sh`
  rung wired; CI copies byte-identical with 216/0/0/3 label candidate.
- **Expected Robolectric tally:** 216/0/0/3 if the 5 new tests
  (SettingsParityTest x2, SplitPaneBarsTest x3) pass; CI must confirm.
- **zai review:** pending on branch.

## Freebuff push 2 — P3 TinyASR port (implemented)
- **Freebuff (coder):** implemented the third on-device engine per the brief:
  `TinyAsrNative.java` + `native/tinyasr_jni.c` (upstream tinyasr.h v10 C API),
  `scripts/build_tinyasr_engine.sh` (pinned upstream sha
  c2e03f26442ab2e4b9e14c3919a85eede2f86d84, NDK 26.3.11579264 clang + Rust
  aarch64-linux-android staticlib, stripped `.so` + sha256 manifest), release
  workflow build + attach to SOURCE and RELEASES (both CI copies byte-identical),
  `TinyAsr.kt` (files/voice/tinyasr store, Range-resumable sha256-verified
  download of engine + en-ru-uk pack + Silero VAD, gunzip, event parser, 16 kHz
  capture, single-daemon engine thread), `VoiceSearch.kt` Tier C streaming lane
  with live partials, final pass, spectrum and diag line, settings selector for
  all three engines with Download/Use/Delete, shutdown evict, StorageTruth
  voiceModels, THIRDPARTY attribution (Apache-2.0, Silero MIT, YODAS v3
  CC-BY-3.0), CHANGELOG/HANDBACK/dossier/gate updates.
- **Local gap (honest):** no JDK/Gradle/Android SDK, no Rust/NDK, no ARM device
  in this workspace: the Java/Kotlin/C tree is NOT compiled here, the JNI `.so`
  is NOT built here, and no device test was run. CI is the first compile/build;
  the RMX2020 checklist in HANDBACK §0.6 covers load, SIMD fallback, partials,
  final pass and spectrum. Static probe/gate checks run locally.
- **zai review:** pending on branch.

- **zai review: DONE on branch — 8 catches, all fixed here (zai's tree
  compiles + runs, the first REAL compile of this round):**

  1. **COMPILE ERROR (the expected one):** `SettingsParityTest.java` imported
     `androidx.test.core.app.ApplicationProvider` — that artifact is NOT on
     this repo's test classpath (build.gradle: robolectric + junit only).
     Fixed to the house convention `org.robolectric.RuntimeEnvironment
     .getApplication()`. Freebuff's claim "CI is the first compile" was
     correct: zai's workspace (JDK 21 grafted + Android SDK + Gradle 8.9 +
     Robolectric deps) IS that first compile.
  2. **THE PARITY GATE CAUGHT A REAL PHANTOM on the full suite:**
     `media / Background playback`. Root cause: `buildMedia`'s row TITLE
     carried the live site host ("Background playback (github.com)") while
     the index deep-links by the stable title — broken both in the suite
     (liveSiteHost leaks across sandbox-shared Robolectric classes) and ON
     DEVICE while browsing. FIX: the title is now the STABLE
     `R.string.background_play`; the live host rides the sub-line
     ("Per-site whitelist · toggling <host> · off everywhere by default").
     The parity law now holds with a live browser beside it.
  3. **PANE BAR COVERED THE PAGE (P2.1):** Freebuff's pane bar was an
     OVERLAY (web full-bounds at child 0, 44 dp bar on top) — the top strip
     of every page sat under an opaque bar, unclickable (github's header
     corpse). FIX: the web gets a 44 dp TOP MARGIN in `mountPane`
     (idempotent, keeps the beta105 child-0 contract); the bar is a toolbar
     that sits ABOVE content. `SplitPaneBarsTest` now pins the margin so the
     cover can never silently return.
  4. **DEAD LINE:** the Storage row's badge sub ("cache-class vs
     user-data…") was assigned then overwritten one line later — merged.
  5. **RELOAD-GATE RED (rung test_v1437i family):** the Interactions
     url-bar-bottom row bumped `Fx.skinGen` in SettingsItemsActivity (allowed
     0 there). The bump is a justified layout-level recreate (both directions
     need the resume recreate; `applyChromeLayout` only reorders ->bottom),
     so the reload gate's own dated-re-point pattern applied:
     SettingsItemsActivity 0 -> 1 with the row-move justification (the
     SettingsHome P10-hub precedent, the gate's own documented pattern).
  6. **HANDLER-SWEEP ORDER (rung test_v1415):** Freebuff's IncognitoWipe
     block sat at the TOP of `onDestroy`, before the sdWinH/suggestH sweeps
     — the gate demands the sweeps first (both process paths). FIX (strictly
     better): the wipe moved INTO `wipeIncognitoData()` — after the WebViews
     die (files closed before deletion) — so it rides BOTH existing doors
     (onDestroy's incognito block + exitNow) instead of a new top block.
  7. **ORPHANED CODE:** `showSplitPanePicker` (the retired beta107 picker
     sheet) had ZERO callers after the chips were retired — deleted as the
     corpse it was (2,650 chars), per the hygiene law.
  8. **REPIN SWEEP INCOMPLETE (rungs test_v1484/test_v1488/test_v1525/
     test_v1526/test_v1527/test_v1528):** `repin_gates_1530.py` DROPPED
     beta108's extras list (14 probe files), so 5 probes kept beta108
     version pins; test_v1525/1526 pinned the old 211/0/0/3 CI label;
     test_v1527's 6000-char CHANGELOG window no longer reached the beta106
     mention (7,439 deep); test_v1528 E1-E4 still pinned the RETIRED thick
     chips/picker/old line formats. All re-dated (never weakened: every law
     still checked, the pins moved to the new tree's truth — the same dated
     re-point pattern beta108 used on beta107's rungs).

  **zai's verified tallies on the fixed tree (local, this workspace):**
  probe beta109 RED 55 on pristine beta108 head / GREEN here; **Robolectric
  216/0/0/3** (the +5 exactly as predicted); **full release.sh gate ladder
  ALL GREEN** (192 ordered rungs incl. test_v1530); repin idempotent (0 on
  rerun); secret gate CLEAN; CI copies byte-identical; the media-parity fix
  verified in BOTH isolation and full-suite orderings.

  **zai verdict on Freebuff's P3 staging:** ACCEPTED with evidence — the
  blocking gate's claims check out here too (this workspace also lacks
  Rust/cargo + the Android NDK, and no ARM device exists on either side;
  only the owner holds the RMX2020). Shipping unverified JNI+Rust+streaming
  wiring would have been the half-wired engine the brief forbids. The
  dossier + BLOCKING_GATE.md are complete enough for beta110 to execute.
  P4.5 verified in code: `TIER_PREF` default 0 = BASE was the active tier —
  the surviving `moonshine-base-ONNX` WAS the active one; no wrong-tier bug.


## zai review round 2 — Freebuff's P3 reversal (pushes 2-4)
- The reversal ACCEPTED: the engine ships, on-demand, nothing bundled.
- External truths verified against LIVE sources (not the brief):
  - pinned upstream include/tinyasr.h: every signature the shim calls
    exists exactly (tinyasr_load_file(asr, vad, err, errlen),
    session_new(m, lang, clock, beam, low_cpu, err, errlen) — the clock
    slot passed NULL is real), tinyasr_version()==10, opaque structs.
  - Cargo.toml at the pin: crate "tinyasr", feature "c-api" present,
    crate-type includes "staticlib" -> libtinyasr.a exactly as the build
    script consumes it.
  - HF API (huggingface.co/api/models/TelegramMessenger/TinyASR/tree/main/
    models): en-ru-uk.tzf.gz = 33,400,935 B, LFS sha256
    5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53;
    silero_vad.onnx.gz = 1,936,861 B, sha256
    4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13 —
    BOTH byte-exact matches to TinyAsr.kt's pins.
  - the header's event docs match parseEvents verbatim (commit/words,
    partial/open+tail, replace-at-finish-with-tinypar, eou; join=true on
    tinypar's newline words).
- zai catches (3): Kotlin line-continuation `+` (VoiceSearch.kt:1026) and
  the stale `TinyAsrEngine` draft name (TinyAsr.kt:137) — both compile
  errors, both fixed; the v1527 CHANGELOG window re-pointed a second time
  (9,909 deep after the P3 paragraphs). No logic defects found in the
  downloader (resumable + sha256-gated + idempotent), engine thread
  (single daemon, frees on close/switch/shutdown), capture (same noise
  floor + spectrum + VAD as Moonshine), selector, or evict wiring.
- The combined tree, verified locally: BUILD SUCCESSFUL, Robolectric
  216/0/0/3, the full release.sh ladder ALL GREEN (192 rungs), repin
  idempotent, secret gate CLEAN, CI copies byte-identical.
- The Rust/NDK build remains CI-only (L1): the workflow's engine step runs
  BEFORE the ladder — a failed build fails the release before anything
  publishes. The .so + manifest attach to BOTH releases; the app fetches
  the manifest from the v1.4.37-beta109 release assets and sha256-verifies.
