# The TinyASR English-only strip verdict — v1.4.37-beta115 (P2, zai-B)

The owner (b): "Is it possible to strip the other languages from tinyasr
except english to make it even smaller and faster? Might be worth a try.
The accuracy of tinyasr is great as of now though."

## VERDICT: (iii) — the honest "the en-ru-uk pack IS the English pack".

Stripping is NOT possible without retraining, and no smaller English pack
exists upstream. The evidence (verified 2027-01-01 against the pinned
upstream huggingface.co/TelegramMessenger/TinyASR, repo sha 0b8ad96c,
last modified 2026-12-29 — active, and still no en-only pack):

1. THE REPO CARRIES NO EN-ONLY PACK. models/ holds 44 packs, every
   English-containing one multilingual: en-ru-uk (current, 33,400,935 B),
   en-es-it-pt (32,201,841), en-fa (30,111,631), en-km (30,127,841).
   The single-language packs (ja, ko, zh, am, ...) are NON-English.
2. THE LANGUAGES RIDE (NEARLY) FREE — THE AM IS THE FLOOR. Every pack is
   the same shape: ONE shared INT4-quantized Zipformer acoustic model +
   per-language tokenizer tokens. The four en-* packs all weigh 30-33 MB:
   the shared AM dominates; the extra languages cost single-digit
   percent. Swapping to the smallest (en-fa) would save 3.3 MB (~8%) —
   while CHANGING the language set and risking the owner-praised
   accuracy ("The accuracy of tinyasr is great as of now" — the brief's
   own priority is to NOT regress it). REJECTED per the brief's own
   ordering.
3. RE-QUANTIZATION CANNOT SHRINK IT. The pack is already INT4 — the
   quantization floor for this architecture. The upstream train/ scripts
   (export_tzf_zapformer.py) export FROM A TRAINED CHECKPOINT; producing
   a genuinely smaller en-only pack means TRAINING a new English-only
   model (cost, accuracy risk, provenance) — out of scope for a beta
   polish round and exactly the "hand-hacked model file" the hard rules
   forbid. NOT ATTEMPTED.
4. THE SPEED ASK IS ALREADY ANSWERED: ru/uk cost nothing at run time —
   the decoder is English-locked (TinyAsr.LANG="en" pins the language
   token; tinylid was never loaded). The owner's own log shows the
   streaming latency (voice tier=tinyasr live ms=12117 for a long
   utterance, 3943 for a short one) with the accuracy praised.
5. THE SIZE AXIS IS THE STORAGE AXIS, NOT THE APK AXIS: the pack never
   rides the APK (on-demand download, sha256-verified); the keep-toggle
   (default OFF) evicts it at close-Bolt; P4's cap holds everything
   ELSE under budget. The ~41 MB on disk is a DELIBERATE user keep.

## What ships: the honest note

The Settings > Voice models sheet note now says it plainly (one sentence
added), and this verdict rides the repo + the HANDBACK. No model file was
touched; the pinned pack sha 5215d4e6…2f53 is unchanged.

Attribution unchanged: Apache-2.0 (engine + models), Silero VAD MIT.
