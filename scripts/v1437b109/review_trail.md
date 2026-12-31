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
