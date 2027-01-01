# review_trail.md — v1.4.37-beta118 — THE EMERGENCY FIX ROUND: Ultra breaks YouTube (P0, the stable blocker)

Owner's brief (2027-01-01, verbatim intent): the ultra adblock preset does not let YouTube load
(`net consult host=youtube.com intercepts=79 mainframe=0 sub=79 blocked=0 allowed=0 ...`,
`perf nav commit=218 finish=7268`, tunnel refuse entries for youtube-related domains). Fix ultra;
never weaken the other presets; never disable ultra; "I want the youtube to work but don't make
the adblock weaker". Sole agent this round unless the peer appears (the owner's note) — every
verdict below cites origin at a named SHA with file:line.

- [zai-1] ROUND OPENED on `freebuff/b118` from the stable head b79928fc (= main de59d5fa, the v1.4.37 ceremony commit, versionCode 265 / "1.4.37"). VERSION FACT: the brief's "beta118 (vc265)" number is already taken by the unreleased stable ceremony — Android's rising versionCode law forces the fix to versionCode 266; the name follows the owner's word: "1.4.37-beta118" (a prerelease above the stable by code, below it by name — flagged to the owner in the report).
- [zai-1] THE STABLE HOLD (2027-01-01 ~23:50 local): tag v1.4.37 -> de59d5fa carries the broken Ultra. Its CI run 1 (53158834104) failed; run 2 (53160603685) was IN PROGRESS on the same code and would publish a stable with the P0. I attempted to cancel run 2 under the standing publish gate (never publish with an unanswered finding) — the token may not cancel workflow runs (HTTP 403, actions:write absent), so the run was NOT cancelled by me. The owner was told to stop it in the Actions page. If it published: the fix ships as versionCode 266 and supersedes it; nothing published is ever moved or deleted.
