# TinyASR verification gate — CI + device (P3, code landed in beta109)

The beta109 workspace has no JDK / Gradle / Android SDK, no Rust toolchain
and no Android NDK (`cargo-ndk` or direct NDK clang), and no ARM device
(RMX2020). The code is landed and wired; these checks MUST clear in CI and
on-device before the owner accepts the third engine:
1. CI job runs `scripts/build_tinyasr_engine.sh` (NDK clang + cargo staticlib,
   `--features c-api`, target `aarch64-linux-android`, pinned upstream SHA)
   and builds the stripped `libtinyasr_jni.so` for arm64-v8a; records sha256
   + provenance in `Bolt-tinyasr-engine.json`; attaches both assets to SOURCE
   and RELEASES.
2. Java/Kotlin/C shim compile cleanly in CI (first compile); Robolectric
   tally stays 216/0/0/3 or zai updates it.
3. en-ru-uk pack (33,400,935 B gz) + Silero VAD (1,936,861 B gz) download
   with sha256 verify; total-size prompt shown; nothing bundled in the APK.
4. On RMX2020: engine loads from `files/voice/tinyasr/`, runtime SIMD
   dispatch selects dotprod/NEON (no i8mm crash), partials stream word-by-word
   and final punctuated text replaces them, spectrum animates at 60 fps.
5. Selector shows three engines; one-active-engine law + keep-toggle default
   OFF + shutdown evict + per-engine delete `freedBytes` verified.
6. Attribution in THIRDPARTY.md/NOTICE (done: Apache-2.0, Silero MIT,
   YODAS v3 CC-BY-3.0).
