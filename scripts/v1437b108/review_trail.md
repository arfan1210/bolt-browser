# THE REVIEW TRAIL — v1.4.37-beta108 (freebuff/b108; the LIVE-PUSH consultation, round 2)

Roles (owner's law): Freebuff = thinker + coder; zai = reviewer + fixer + the
ONLY publisher. Consultation lives on this branch; this file is the record.

## 2026-12-31 — zai reviews Freebuff's 419a1ccf + 8a70889f (branched from 135e5074)

**Verdict: direction right, push unbuildable — fixed in-branch, not merged as-is.**

RIGHT (kept):
- P1.1 ROOT CAUSE agrees with zai's independent read: the beta107 rows were
  built in `buildPrivacy` (SettingsItemsActivity ~L330) while their search
  entries declare `cat_advanced` and deep-link `CAT=advanced` — search showed
  "Voice models · Advanced" and the tap opened a list with no such row (the
  phantom). Moving both rows into `buildAdvanced` is the fix by BUILDING.
- The per-model sheet (name, size, active/unused, Delete each), Delete all,
  the keep toggle (default OFF) and the `settings voice row shown` diag are
  the right shape for P1.2/1.4.

RED (blocking, with evidence):
1. DOES NOT COMPILE (2 errors) — the push was never built:
   - `StorageTruth.kt:389` `topNames(File…)` after the signature became
     `List<File>` (the `voiceTop` call was missed).
   - `SettingsItemsActivity.java:1120/1162` `Row sb` collides with an
     existing `sb` in `buildAdvanced`.
2. HANDBACK.md: only the title line was retitled to beta108 — a beta107
   edition wearing the beta108 name. The records law wants the ONE rebuilt
   edition (zai rebuilds it from the merged tree).
3. Budget dead-end (P1.5): the toast text changed but has NO tap action
   (the brief: tap -> the row).
4. prefs honesty (P3.1) not delivered: `topNames` still SKIPS every name
   that fails the 48-char pattern (the likely hiding place of the 4.1 MB)
   and merges `no_backup` into prefs without naming it; nothing explains
   the unexplained share.
5. Favicons (P3.2): a second LRU was written inside `DataWipe` while
   `FaviconStore` already owns a coherent LRU sweep (memory cache purged on
   delete) whose budget is simply 50 MB / 1000 icons — the cap belongs there.
6. No Robolectric tests, no gate rung, no repin, a 10-check probe, a
   3-line MAINTAINER record, a CHANGELOG that claims fixes ("no phantom
   search") ahead of proof.
7. Based on 135e5074 (the tag point), not the wip head 311ac073 (the
   records commit) — the integration is a merge, the HANDBACK header conflicts.
8. Voice-search re-download prompt still says "Downloads once" — untrue once
   models evict at shutdown by default.

zai fixes on this branch (commits follow this note).
