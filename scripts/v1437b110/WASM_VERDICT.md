# v1.4.37-beta110 — the WASM lane verdict (P4.2)

## Evidence (owner's beta109 device log, RMX2020 / Android 10 / WebView 159.0.8154.107)

```
12-31 14:14:57.969 voice tier=wasm live ms=53392 threads=1 cores=8 sab=0 iso=0
12-31 14:16:02.371 voice decode ms=13017 model=moonshine-tiny-ONNX threads=threads=1 cores=8 sab=0 iso=0 audio=3.1s tokens=9 len=44
12-31 14:14:54.460 voice decode ms=2705 model=moonshine-tiny-ONNX threads=threads=1 cores=8 sab=0 iso=0 audio=0.9s tokens=0 len=0
```

- `iso=0`: the page never became `crossOriginIsolated`, so `SharedArrayBuffer` is
  absent (`sab=0`) and the wasm engine stays single-threaded (`threads=1`).
- The COOP/COEP interception (`VoiceWasm` 975-1048) cannot arm
  `crossOriginIsolated` on WebView 159 for intercepted main frames — it is a
  known WebView limitation (no isolated cross-origin-embedder-policy context
  for `shouldInterceptRequest` responses).
- Result on the device: 53 s warmup, 13 s for a 3.1 s clip, and 0-token
  decodes. This is not a "fast live online" lane.

## Decision (evidence-based)

The lane is RELABELED honestly and no longer called fast/online:

- VoiceSearch `startWasm()` subtitle: `"On-device moonshine engine (slow
  offline fallback, tiny|base)"` (`app/src/main/java/com/bolt/browser/util/VoiceSearch.kt`).
- Settings engine list: `"Bolt's on-device engine — slow offline fallback"`.
- The "fast live online" promise now belongs to the NEW System (online) tier
  (kind 3, Android SpeechRecognizer, 0 MB, streaming partials + rms spectrum,
  explicit first-use consent, never default).

The engine itself is kept (it is a working offline fallback for devices with
no speech service), and swapping it to TinyASR's WASM build is recorded as a
next-round candidate (needs a new on-demand asset + size prompt).
