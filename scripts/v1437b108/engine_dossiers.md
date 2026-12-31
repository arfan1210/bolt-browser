# THE P2 ENGINE DOSSIERS — v1.4.37-beta108 (live-verified 2026-12-31)

## P2-B — the Blood port of TinyASR (github.com/mahimairaja/tinyasr.blood)
VERIFIED LIVE (README): Apache-2.0 ("This engine: Apache-2.0. All notices
are in NOTICE."); requires "an Apple Silicon Mac on macOS 15 or later";
"Intel Macs, Linux and Windows are not supported."; "For clips of a few
seconds, TinyASR itself is faster, because starting the GPU takes about
0.2 s."; "You need Blood 0.0.26 and the Xcode command line tools."; the
"190x Faster than realtime (GPU Version)" headline is measured against
4-thread CPU TinyASR on the same M4 (~3 s vs ~3.9 s per 10 min of audio).

| gate | verdict | evidence |
|---|---|---|
| g1 reproducible GitHub-Actions build, pinned Blood toolchain | FAIL | no Android/Linux target: Blood 0.0.26 + Xcode, hand-written Metal kernels |
| g2 runs on RMX2020 (Helio G80 arm64, Android 10) | FAIL | the README's own exclusion sentence; no Android compute path exists |
| g3 English accuracy parity | NOT REACHED | — |
| g4 few-second-clip latency no worse than Rust TinyASR | FAIL by the README | "for clips of a few seconds, TinyASR itself is faster" |
| g5 RAM <= ~120 MB | NOT REACHED | — |
| g6 one shared pack | NOT REACHED | — |
| g7 no APK bloat | NOT REACHED | — |
| g8 attribution | NOT REACHED | — |

VERDICT: the attempt STOPS before any port (the hard rule: a Metal-only
pre-alpha port cannot be made Android-viable inside this round); it stays
a dossier for beta109+ and re-opens only if an Android compute path
appears upstream.

## P2-A — official Rust TinyASR (github.com/dkaraush/tinyasr)
VERIFIED LIVE (README): Apache-2.0 including the model files; INT4
Zipformer packs ~28.7-37.9 MiB per language, English 31.9 MiB; 75
languages (Hindi, Urdu, Bengali, … each its own pack); English FLEURS WER
7.8 / CER 3.4, Common Voice 17 WER 13.5 / CER 6.6; "around 120 MiB in
RAM"; a Rust library with a C API (include/tinyasr.h), WASM (SIMD128), ARM
SIMD kernels (i8mm, dotprod, NEON); a Samsung Galaxy benchmark is cited
but no Android build instructions. NOTE vs the brief: the README lists
sizes PER LANGUAGE (English 31.9 MiB); a combined "en-ru-uk pack at the
same size" could not be confirmed from the README text.

VERDICT: NO SWAP this round. No Android build exists in this repo, no
on-device English benchmark against Moonshine-tiny was obtainable (no
device; no fixed clip set run), and the on-disk size equals
moonshine-tiny's (31.4 MB on the owner's device) — there is no MEASURED
win, and the decision gate (P2-C) swaps only on one. It is the candidate
for a dedicated round: cross-compile arm64 (G80 has no i8mm — the
dotprod/NEON fallback must be verified), JNI against tinyasr.h, a fixed
English clip set run on the RMX2020.

## P2-C — the active engine
Moonshine (onnx-community, English-only models) stays ACTIVE. No engine
or pack was added, so the APK is unchanged in size class and no extra
language pack can be downloaded (each moonshine tier is one English
model directory; the settings row deletes either).

## Rejected
blood-stt — GPL-3.0 desktop CLI (license + platform).
