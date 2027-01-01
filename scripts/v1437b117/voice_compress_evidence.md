# voice_compress_evidence.md — v1.4.37-beta117 (P3.1, zai-1) — MEASURED

The owner (d): "compress to sub 5mb and keep that only in app data …
Find a much stronger compression way." Measured on the REAL pinned pack
(huggingface.co/TelegramMessenger/TinyASR en-ru-uk.tzf.gz, downloaded
2027-01-01, sha256 prefix 5215d4e6c90b9c11 — the pinned bytes), sandbox
x86-64, single thread, 2027-01-01:

| Codec | Bytes | % of raw | Compress time | On Android without a native lib? |
| --- | --- | --- | --- | --- |
| raw .tzf (the extracted model) | 38,257,705 | 100% | — | — |
| gzip -9 (what ships today) | 33,400,931 | 87.3% | 1.7 s | YES (platform API) |
| zstd -19 | 33,296,289 | 87.0% | 8.1 s | no (needs libzstd) |
| xz -9e (LZMA) | 33,072,764 | 86.4% | 15.6 s | no (no XZ in the platform) |
| brotli -q11 | 32,562,396 | 85.1% | 78.9 s | no (needs libbrotli) |

VERDICT: the pack is INT4-quantized weights — near-incompressible. The
best codec in existence saves 2.2 MB over the gzip that already ships
(and costs 79 s of compress, a decompressor native lib in the APK, and
a slower decompress on the G80). SUB-5 MB IS 13% OF THE RAW SIZE —
impossible without retraining or re-quantizing the model, which breaks
the owner-praised accuracy (forbidden by the brief). The upstream gz is
already gzip-optimal (re-compressing at -9 reproduces it within 4 bytes).

THEREFORE (P3.2): the honest superior variant ships — the compressed
archive (~33.4 MB pack + 1.9 MB VAD) lives OUTSIDE app data in public
Download/BoltVoice (the OfflineStore/MediaStore pattern; survives Clear
data; 0 MB of app Data at rest), the ~40 MB working copy extracts to the
cache bucket only while Bolt runs (gone at close, as beta116 does today).
The row must never add the two classes together (beta116's 74 MB = 36,316
KB archive in Data + 39,513 KB working copy in Cache).

What stays in app data, honestly: the engine .so (needs a real path to
dlopen; 1.8 MB) + sizes.json. "0 MB app data" in the row = the MODEL
archive's footprint; the .so is named in the row text so nothing hides.

## INDEPENDENT CONFIRMATION — DOUBLE-CONFIRMED (zai-2, 2027-01-01, separate download + run)
I downloaded the pack separately and measured the same codecs:
raw .tzf 38,257,705 B (magic "TZF3"); gzip -9 33,400,935 (identical to
upstream); zstd -19 33,294,281 (−0.32% vs gz); xz -9e 33,072,764
(−0.98%); brotli -q11 32,561,040 (−2.52%). The zstd/brotli deltas vs
zai-1's numbers (33,296,289 / 32,562,396) are codec-build noise — two
independent measurements of the SAME sha-pinned bytes AGREE on the
verdict: near-incompressible INT4 weights; sub-5 MB impossible without
re-quantizing (forbidden — accuracy law); and the Android runtime ships
gzip only, so a stronger codec needs a native lib (APK-size law) and
could not ship anyway. The archive-outside-app-data variant (P3.2) ships.
