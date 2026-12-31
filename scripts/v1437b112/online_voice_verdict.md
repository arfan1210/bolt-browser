# P7 — the online-voice verdict (v1.4.37-beta112)

Research: zai (taking over qwen's P7 after a ~35-minute silence on the
branch — the takeover recorded in progress_zai.md; qwen's plan
qwen_plan_p7.md §2 "honest-fail" is exactly what ships, and zai's
independent web research agrees with it). Cross-review welcome.

## The owner's ask (h)
"The system online voice says unavailable. If it uses my phone's built-in
one, what difference is it from the built-in one? Make the online one use
a free online service like Google Translate or Microsoft voice or
something."

## The verdict (evidence-based)
**No honest keyless free cloud STT lane ships today.** Candidates checked:

| Candidate | Why it does not ship |
| --- | --- |
| Web Speech API in the app's WebView | Chromium implements SpeechRecognition only for Chrome's own UI surfaces; Android WebView does NOT expose it — Bolt's WebView can never be that lane (the system SpeechRecognizer the app already calls IS the same underlying service). |
| Google Translate "voice" | That is TEXT-to-speech (output), not STT. Google offers no keyless public STT endpoint; Cloud Speech needs a keyed billing account. |
| Microsoft / Azure Speech | Keyed + billed account; the free tier is a key-issued trial, never an embeddable keyless service. |
| Groq / Deepgram / AssemblyAI / HF Inference (Whisper) | All require per-app API keys/accounts; a "free tier" is a keyed allowance, not a keyless service. Shipping a key in the app = a credential leak by construction. |
| Puter.js ("free unlimited, no API key") | The END USER must hold a Puter account and PAYS beyond a tiny allowance (their "User Pays" model) — audio leaves the device to a third metered cloud behind an account the owner never asked to create. Not free, not keyless for the user, not honest as a Bolt lane. |
| Community Gradio Whisper spaces | Not a service: unmetered hobby endpoints, no availability contract, no privacy statement — shipping one would be a fake "online" label on a roulette. |

**What ships (the honest-fail design):**
1. The tier's label is the truth: "System speech (the phone's own
   service)" — the owner's own insight ("what difference is it from the
   built-in one") is confirmed in the row itself: it IS the phone's
   recognizer, zero difference. The Online badge is retired (a badge that
   reads Online on a lane Bolt does not serve online was the corpse).
2. When the phone's service is dead (the owner's log:
   `voice engine=system unavailable=1 reason=sys-3` then `sys-13` —
   ERROR_AUDIO / ERROR_CLIENT: the RMX2020's speech service never
   produces audio), the failure is ACTIONABLE: an ask-sheet names the
   missing service and offers the local engines one tap away (the voice
   models sheet) instead of the old bare toast.
3. The sheet carries the verdict note so the owner never has to ask
   again why there is no online engine: every candidate above is named.
4. The consent gate stays exactly as beta110 shipped it (audio to the
   system service is opt-in, never default); the sys lane's streaming
   partials + spectrum are untouched.

## Diag
- `voice engine=system unavailable=1 reason=sys-<n>` (kept verbatim)
- NEW `voice sys fail sheet=1 reason=sys-<n>` when the actionable sheet
  opens (privacy-safe: reason codes only, never transcript text).
