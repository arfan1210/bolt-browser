# qwen plan — P7 online voice verdict (v1.4.37-beta112)

Base: origin/freebuff/b112 (qwen P1 landed at ed899ced). Plan pushed BEFORE
the hard item (L2). qwen does NOT publish.

## The owner's ask (h) + the dead lane
"The system online voice says unavailable. If it uses my phone's built-in
one, what difference is it from the built-in one? Make the online one use a
free online service like Google Translate or Microsoft voice or something."
Log: `voice engine=system unavailable=1 reason=sys-3` then `sys-13`.
SpeechRecognizer ERROR_AUDIO=3 / ERROR_CLIENT=13 — the device speech service
never produces audio on this RMX2020. The "System (online)" lane
(VoiceSearch.runOnlineLane -> startSys(3)) is plain
SpeechRecognizer.createSpeechRecognizer — it IS the phone's speech service,
which is exactly why it is identical to "built-in" and dead here.

## Approach (honest, never a fake online label)
1. RESEARCH viable free/keyless cloud STT reachable from Android (HTTP /
   WebView), with evidence: Google Translate speech endpoint, Web Speech
   API in WebView, Microsoft Azure, free Whisper endpoints (HF Inference,
   community Gradio spaces), Groq/Deepgram/AssemblyAI free tiers.
2. VERDICT: ship a real keyless lane ONLY if one is reliable + honest;
   otherwise an HONEST-FAIL design — name the missing service concretely
   and offer the local engines (TinyASR / Moonshine) with a one-tap path.
   Never a fake "online" label, never a half-wired engine (hard rule).
3. Whatever ships: consent gate (audio leaves device — explicit opt-in,
   never default), live partials + the same spectrum, diag
   `voice engine=<name> stream=1 partials=<n>`.
4. Leave the dossier + chosen approach + any partial code for zai.

## Findings (filled by web research — see below)
- (pending)

## Status
- [x] Plan pushed.
- [ ] Research candidates with evidence.
- [ ] Verdict + design.
- [ ] Implement (honest-fail and/or real lane) + probe P7 section.
- [ ] Push each commit; heartbeat; handoff.