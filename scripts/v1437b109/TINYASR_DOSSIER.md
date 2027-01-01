# TinyASR third-engine dossier — v1.4.37-beta109 (P3, IMPLEMENTED)

Status: **IMPLEMENTED in beta109 — CI/device pending.** The workspace has no
JDK/Gradle/NDK/Rust/ARM device, so the build and on-device checklist are
verified in CI and on the owner's RMX2020.

## What the owner asked for
A fully functional third on-device engine on the RMX2020 (Android 10, ARM64,
no i8mm), shown alongside Moonshine Tiny and Moonshine Base, with live
(streaming) partial text and the existing spectrum animation.

## Upstream facts (verified against the brief; re-verify at build time)
- Engine: official Rust `github.com/dkaraush/tinyasr`, Apache-2.0.
- Models: `huggingface.co/TelegramMessenger/TinyASR`, Apache-2.0 (license
  covers models too); INT4 Zipformer; C API `include/tinyasr.h`.
- English pack: `en-ru-uk.tzf.gz`, ~31.9 MiB (ru/uk ride free; no other
  language pack is permitted).
- VAD: Silero VAD (MIT), required. `tinypar` optional, `tinylid` skipped.
- SIMD: ARM NEON/dotprod with i8mm runtime dispatch — G80 class devices must
  take the dotprod/NEON fallback, never the i8mm kernel.
- Attribution to add when shipped: Apache-2.0 (engine + models), Silero MIT,
  YODAS v3 CC-BY-3.0 in THIRDPARTY.md / NOTICE.

## Implemented shipping shape (beta109)
1. Nothing bundled in the APK: on-demand files under
   `files/voice/tinyasr/` — stripped `libtinyasr_jni.so` (arm64-v8a, built in
   the release workflow by `scripts/build_tinyasr_engine.sh` with NDK clang +
   Rust `aarch64-linux-android`, not `cargo-ndk`, and attached as
   `Bolt-tinyasr-arm64.so` + `Bolt-tinyasr-engine.json` to SOURCE and
   RELEASES releases) + en-ru-uk pack gunzipped to `en-ru-uk.tzf` + Silero
   VAD `silero_vad.onnx`. Honest ~37 MB total prompt; gz sha256 verified for
   pack (`5215d4e6…2f53`, 33,400,935 B) and VAD (`4f4fd094…bc13`, 1,936,861 B);
   engine sha256 comes from the manifest; Range-resumable downloader.
2. Streaming Session API: `TinyAsr.parseEvents` handles commit/partial/
   replace/eou; commits + live partials render in the voice sheet, final
   finish pass replaces with the punctuated text. Mic PCM + adaptive level
   feed the SAME spectrum WaveView. Diag:
   `voice engine=tinyasr stream=1 partials=<n> finalWords=<n> spectrum=1`.
3. Engine selector lists ALL THREE (Moonshine Tiny, Moonshine Base, TinyASR
   English) with size, active marker, per-engine Download/Use/Delete + Delete
   all. Default active stays beta108's Moonshine active tier (voiceModel=0
   base). Only one engine resident: `VoiceWasm.releaseHost()` on switching to
   TinyASR, TinyAsrEngine models/session freed on close/switch. Keep-toggle
   default OFF -> shutdown evict includes TinyASR; per-engine delete emits
   `voice models delete name=… freedBytes=…kb`; StorageTruth classifies
   `files/voice` under voiceModels.
4. Blood (`mahimairaja/tinyasr.blood`) — NO code; roadmap note in
   MAINTAINER.md.

## Remaining verification (CI + device)
See `BLOCKING_GATE.md`: the CI workflow must build the JNI `.so` cleanly (the
first compile of the new Java/Kotlin + C shim happens there), the download
must land and sha256-verify, and the RMX2020 run must show live partials +
final text + animated spectrum before the owner accepts the engine.
