# TinyASR third-engine dossier — v1.4.37-beta109 (P3, STAGED to beta110)

Status: **DEFERRED — no half-wired code shipped in beta109.** P1 + P2 + P4
ship; TinyASR is the explicit P3.7 staged deferral.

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

## Intended shipping shape (for beta110)
1. Nothing bundled in the APK (3 MB law): on-demand pack under
   `files/voice/tinyasr/` — stripped JNI `.so` (arm64-v8a first, built by
   `cargo-ndk` INSIDE the GitHub Actions workflow per L1) + en-ru-uk pack +
   Silero VAD. Honest total-size prompt; sha256 verification; provenance +
   sha256 recorded under `scripts/v1437b109/`.
2. Streaming Session API: partial hypotheses render word-by-word live in the
   voice sheet without flicker; final full-context pass replaces with
   punctuation/capitalisation. Mic PCM/FFT levels feed the SAME visualizer the
   Moonshine path uses (60 fps, no jank).
   Diag: `voice engine=tinyasr stream=1 partials=<n> finalWords=<n> spectrum=1`.
3. Engine selector lists ALL THREE (Moonshine Tiny ~31 MB, Moonshine Base
   ~64 MB, TinyASR English ~32 MiB + engine/VAD) with size, downloaded/not,
   active marker, per-engine Download/Delete. Default active stays
   Moonshine Tiny until the owner's A/B verdict. Only one engine resident
   (~100–120 MiB with TinyASR active); switching unloads the previous one.
   All packs/binaries obey beta108 laws: keep-toggle default OFF -> shutdown
   evict; honest re-download prompt; per-engine delete `freedBytes` diag.
4. Blood (`mahimairaja/tinyasr.blood`) — NO code this round; roadmap note in
   MAINTAINER.md.

## Blocking gate for beta110
See `BLOCKING_GATE.md`: CI must cross-compile the JNI `.so`, the pack must be
downloadable and sha256-verified, and a real ARM device run must show live
partials + final text + animated spectrum before the engine may ship.
