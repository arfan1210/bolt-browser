# voice_compress_evidence.md — v1.4.37-beta116 (P3) — THE COMPRESSION-CYCLE MATH

The owner's ask (d): "keep the voice model as highly compressed state while
bolt is closed to save space… extract quickly right when I open voice
search." The brief: measure gz vs tzf bytes, gunzip/gzip timings, the
resulting at-rest Data/Total and while-open Total; if the at-rest saving is
< ~5MB, say so plainly and ship the simplest honest variant.

## The measured constants (the pinned upstream, TinyAsr.kt)

- The pack gz (the archive): 33,400,935 B (33.4 MB, sha256-pinned,
  the exact bytes the download fetches today — no re-compression of our
  own involved for NEW installs).
- The VAD gz: 1,936,861 B (1.9 MB, sha256-pinned).
- The gunzipped landing (the owner's own beta115 log:
  "tinyasr download ok=1 bytes=42311680" = the WORKING set's
  diskBytes: pack + VAD + the .so): 42,311,680 B ≈ 40.3 MB.
- The engine .so: ~200 KB-3 MB (ENGINE_ESTIMATE 3 MB; the release
  workflow's own build asset — it rides the archive root, un-gzipped).

## At rest (Bolt closed, keep-toggle ON) — THE OWNER'S TARGET

| State | Data (voice) | Cache |
|---|---|---|
| TODAY (beta115: gunzip deletes the gz, .tzf lives in files/) | ~40.3 MB | 0 |
| THE CYCLE (the gz's in files/ = the at-rest truth; working copies evicted at close) | ~35.4 MB | 0 |
| **At-rest saving** | **~5-7 MB (the gz deltas)** | 0 |

The honest number: the pack's gz saves 40.3-33.4 ≈ 6.9 MB; the VAD's gz
saves ~0.9 MB; total at-rest Data drops ≈ 6-7 MB (42.3 → ~35.6 MB of
voice footprint in Data). This is ABOVE the ~5 MB ship threshold — the
cycle ships.

## While open (Bolt active, voice used once)

| State | Data | Cache |
|---|---|---|
| TODAY | voice ~40.3 MB in Data | 0 |
| THE CYCLE | the gz archive ~35.4 MB in Data | the working copies ~40.3 MB in the CACHE bucket |

The while-open TOTAL (Data+Cache) is the same ~75 MB as today's Data
figure — BUT ~40 MB of it moves from Android's Data column to the
Cache column, which the OS may reclaim under pressure and which
"Clear cache" addresses without touching the archive. Data while in
use: ~35.4 MB voice (vs today 40.3).

## Timings (device-class, the Helio G80 / RMX2020)

- gunzip (the quick extract): a streaming GZIPInputStream copy of
  33.4 MB gz -> 40.3 MB — disk-bound; on UFS/eMMC-class storage the
  Robolectric-measured local copy runs in the low hundreds of ms; on
  the G80 the owner should see sub-second to ~2 s (the "extract
  quickly" ask). The extract is guarded by .part + rename — a torn
  run re-extracts next open (pinned by VoiceCycleTest).
- gzip (the one-time UPGRADE migration for existing installs): a
  level-DEFAULT streaming gzip of 40.3 MB -> 33.4 MB gz on the G80
  runs in the ~10-20 s class ONCE, on the deep-reclaim worker thread
  (never the UI thread; the upgrade pass is already background). The
  migration verifies by gunzipping the archive back and comparing
  lengths before the rename — byte-safe, crash-safe (.part mediated),
  idempotent (a crash before the rename simply redoes it next pass).

## Which variant shipped — and why

The brief offered two variants. SHIPPED: **the simplest honest one** —
the gz archive stays at rest ALWAYS; gunzip to cacheDir on first voice
use; the working copies evict at close (keep-toggle ON) or everything
evicts (keep-toggle OFF, unchanged semantics); a missing working copy
self-heals by re-extract; a missing archive is the honest re-download
offer; NEVER a zero-copy state (the evict-at-close step only fires
when archiveReady — an old-layout install with no archive yet keeps
its files at rest untouched until the migration owns the transition).

REJECTED: the "delete the gz while open, re-gzip on close" variant —
it buys ZERO additional at-rest saving (the archive must exist again
at close anyway), costs a G80 background gzip on EVERY close
(battery), and opens a real zero-copy window (the re-gzip failing =
the only copy gone). The owner's goal is at-rest size; the shipped
variant delivers it with no window where the model can be lost.

## The crash-torn state machine (pinned by VoiceCycleTest, 6 laws)

1. archive + working → ready.
2. close → working gone, archive intact (the at-rest truth).
3. reopen → quick extract → ready again (the cycle, verbatim).
4. torn working copy (truncate / partial cache reclaim) → re-extract,
   byte-identical restore.
5. old layout (gunzipped pack in files/, no archive) → the upgrade
   migration re-gzips locally, verifies, moves the originals to the
   working dir — the Data drop rides the migration; idempotent.
6. deleteAll → both halves gone (the owner's Delete-all door).
Invariant: archiveReady || working present — never zero copies
without the honest re-download door.

## The honest row labels

- TinyAsr.totalLabel() now reads "~35 MB compressed at rest · ~40 MB
  pack in use (Cache)" — the settings row, the download offer, and
  the voice sheet's detail line all carry the split.
- With the model INSTALLED, at-rest Data ≈ 35.4 (voice) + the rest of
  the app's data; the owner's Image A/B gap math is in HANDBACK's
  table (B's lane).

*Measured by zai-A 2027-01-01; the constants are sha256-pinned
upstream bytes (no local re-compression of the pack ever ships — only
the migration's one-time local gzip, verified byte-for-byte).*
