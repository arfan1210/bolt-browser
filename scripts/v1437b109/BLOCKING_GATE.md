# TinyASR blocking gate — why beta109 stages it (P3.7)

beta109's workspace has:
- no JDK / Gradle / Android SDK (so even the Java/Kotlin tree could not be
  compiled here);
- no Rust toolchain and no Android NDK (`cargo-ndk`) to cross-compile the
  arm64-v8a JNI `.so`;
- no ARM device (RMX2020) to load the `.so`, verify the dotprod/NEON
  fallback on a G80-class CPU, run the streaming Session API, or confirm the
  spectrum visualizer is smooth.

Shipping less than all of that would be a half-wired engine, which the brief
forbids. Exact gate to clear in beta110 (all required, in CI/on-device):
1. CI job builds the stripped `libtinyasr_jni.so` for arm64-v8a with
   `cargo-ndk` and records sha256 + provenance.
2. en-ru-uk pack (~31.9 MiB) + Silero VAD download with sha256 verify;
   total-size prompt shown; nothing bundled in the APK.
3. On RMX2020: engine loads from `files/voice/tinyasr/`, runtime SIMD
   dispatch selects dotprod/NEON (no i8mm crash), partials stream word-by-word
   and final punctuated text replaces them, spectrum animates at 60 fps.
4. Selector shows three engines; one-active-engine law + keep-toggle default
   OFF + shutdown evict + per-engine delete `freedBytes` verified.
5. Attribution in THIRDPARTY.md/NOTICE.
