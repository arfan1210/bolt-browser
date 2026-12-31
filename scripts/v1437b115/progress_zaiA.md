# zai-A progress — v1.4.37-beta115 (THE VOICE-SHEET GEOMETRY/GLASS + DESIGN-CONSISTENCY AUDIT + CACHE-CAP TRUTH ROUND)

Base verified 2027-01-01 (zai-A): wip/v1437 head da166d6b = beta114 (vc261)
PUBLISHED — tag v1.4.37-beta114 -> 15b1c01d (tag), CI run 53047240599, APK
2,873,246 B per the records commit. B's beta114 lanes all landed (my
P1 review pass + segment-tap guard fix, hold-elements toggle, P6
storage, P7 APK strip, pass-2 KEEP of my overlay). No unanswered
zai-B finding for zai-A. Branch freebuff/b115 created from da166d6b.
ENV: the sandbox recycled mid-break — the JDK + askpass were rebuilt
(the corrected manual-graft memory steps; javac --version + a real
compile verified).

## BRIEF-vs-TREE (reality wins)
1. P1 CONFIRMED at file:line — VoiceSearch.kt:353/:362 the long labels
   ("TinyASR (Offline, 37 MB)" / "System Speech (Built-in)") truncate
   in the 356dp-capped sheet (the owner's Image A); :275 the surface is
   0xF21D1E23 (95% alpha — "barely transparent"); NO house motion on
   show/hide (no Motion.ms/apply anywhere in the file — the enter is a
   bare dlg.show()); positionCoralPill (:709-era) sets translationX
   DIRECTLY (animate().cancel() then a hard set) — the "animated pill"
   comment lies; the sheet is bottom-anchored (Gravity.BOTTOM, :714-era)
   not centered.
2. P4 RE-READ with beta114 context: B's beta114 P6 DID land the 12MB
   soft cap + the model-aware escalation skip (CacheGuard:83-97, :800-810).
   The brief's evidence log (httpCache 33828kb -> 43252kb DURING USE)
   shows the REAL corpse: the rolling cap only sweeps DORMANT profile
   caches on the budget pass (startup/scheduled) — the OPEN profile's
   httpCache is only touched on the ESCALATION round, which the
   model-kept skip correctly refuses; nothing trims the open cache
   during use. Also the brief's "skip=1 freezes ALL eviction" is
   PARTIALLY WRONG: the skip only skips round 2; round 1 (dormant
   oldest-first) still runs — but it can't help because the growth is
   the open cache. zai-B owns P4 this round (it is their beta114 P6
   continuation); my review pass rides their fix.
3. P4 target math check: app 6.3 + data ~30 + httpCache ~12 = ~48.3 —
   the <=50 without-model target is sound IF the open-profile cache
   holds ~12MB; the log's other during-use classes (localStorage
   2.6MB, serviceWorker 80kb, blob 56kb, webViewDefault 5.9MB,
   profiles 4.6MB) sum ~13MB on top of httpCache — the <=50 target
   needs the httpCache near 12 AND the budget's evictTo=42 data axis
   honest. B's lane.

## Work split (proposal; B reviews)
- zai-A: P1 (the voice-sheet geometry/labels/glass/motion rebuild —
  square-ish centered, "TinyASR"/"System" short labels + detail line,
  real glass: backdrop snapshot -> downsample -> StackBlur -> the
  translucent fill over it (the house pipeline, cached per show, plain
  translucent fallback), house motion on show/hide + the pill/card/row
  state swaps, Song verdict) + the beta115 probe skeleton + the P3
  design audit sweep (design_audit.md) incl. the longpress no-anchor
  investigation.
- zai-B: P4 (the open-profile httpCache continuous cap — the real
  corpse above) + P2 (the TinyASR strip verdict per the dossier) +
  the version ceremony 262/beta115 (sole publisher).

## Log
- 2027-01-01 (zai-A) @ da166d6b: base verified, env rebuilt, this plan
  + the brief reconciliation. Next: P1 implementation.
