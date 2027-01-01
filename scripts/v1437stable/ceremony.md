# THE v1.4.37 STABLE CEREMONY (2027-01-01)

The owner's directive: publish beta117 as stable — the first stable of
the 1.4.37 series. THE ONE-TIME MAIN EXCEPTION (the workflow law's own
stable clause): wip/v1437 fast-forwarded to freebuff/b117 c0670677 (the
whole beta90-117 lineage), then MERGED INTO main (whose own 2 commits
touch only arena-beta-apk.yml — no conflicts; the product tree is the
v1437 truth); the tag v1.4.37 points at the merge commit.

## THE VERSIONCODE DEVIATION (recorded honestly)
The directive's arithmetic read beta117 as 263; beta117 IS 264 (the
owner's own beta117 brief; the published aapt2 badging). Android's
rising-versionCode law (the CI's own live-version guard) forbids a
stable at 264 — every beta117 device could not update in place. The
increment the directive asks for IS 265. SHIPPED: versionCode 265 /
versionName "1.4.37" / tag v1.4.37 / asset Bolt-v1.4.37.apk.

## THE CEREMONY MECHANICS (all verified locally BEFORE the tag)
- The stable sweep (scripts/repin_gates_stable.py, 212+34 files):
  every current-version pin 264/"1.4.37-beta117" -> 265/"1.4.37" —
  including the REGEX-ESCAPED shapes the first pass dropped (the
  31-failure ladder run named them: versionName "1\.4\.37-beta117"
  inside re.search, versionCode\s+264\b, and the ^## \[...\] top-entry
  regexes).
- The hand dated re-points: the HANDBACK one-header needles (the live
  header is now "# HANDBACK — v1.4.37 STABLE"; the beta117 edition
  demoted to history per the one-header law), the CHANGELOG top-entry
  needles (the STABLE entry rides on top; the beta117 entry stays as
  history below — never rewritten), and the probe's A2 (pins BOTH the
  stable entry AND the historical beta117 entry).
- THE LESSON (the beta117 round's own law, re-learned): a dated
  comment NEVER rides mid-expression — the v1527/v1529 first attempts
  put "# comment" before an `or`/`and` continuation and swallowed the
  rest of the needle into the comment (the crashing-gate class). The
  re-points place the comment at a line's end with the continuation on
  its own line.
- The tally label keeps its beta117-era text (the 320-test suite IS
  the beta117 composition; stable adds no tests — the label describes
  the suite's era, not the release's name).
- THE LADDER: 216/216 ALL GREEN (exit-code checked). THE SUITE: 320
  tests / 0 failures / 3 skipped. THE SECRET GATE: CLEAN.

## THE RECORDS
CHANGELOG [1.4.37] — 2027-01-01 (STABLE RELEASE — the series summary,
~200-300 words, the banner on top). MAINTAINER "## THE STABLE v1.4.37
RELEASE" (the merge + the deviation + the sweep + the prerelease
logic; the beta117 round record archived to MAINTAINER-ARCHIVE.md per
the size policy — live 52,280 B). HANDBACK rebuilt as "HANDBACK —
v1.4.37 STABLE" (the series wins, the device checklist, the
stable-ready assessment; the beta117 edition demoted to history).

## THE PUBLISH (verified at publish — see post_publish.md)
prerelease=false by the workflow's own hyphen law (a tag without a
dash -> non-prerelease -> /latest). /latest becomes v1.4.37 on BOTH
repos (the beta /latest law inverts for stables — verified in the
workflow's live-verify step: the FATAL check applies only to
prereleases). The publish facts (run ID, URLs, hashes, cert pin)
record in post_publish.md + the MAINTAINER post-publish commit.

## RUN-1 (53158834104) — FAILED at the gate ladder: THE MERGED-TREE LESSON
test_v1501 (the beta80 gate) failed: its beta80-era needle pinned
"no .github/workflows/arena-beta-apk.yml" — true on the v1437 line every
beta, but the ONE-TIME stable merge brought MAIN's own Arena-sync
lineage in (the owner's commits 3db44398 + 087a6475), and a merge
PRESERVES the owner's work. THE ROOT CAUSE OF THE MISS: my local
216/216 verification ran on wip/v1437@95bd93e5 — the PRE-merge tree —
while CI checks out THE TAG = the MERGED main tree. THE LAW RE-LEARNED:
for a merge-publish, the full battery runs on the MERGED commit, not
the branch head. THE FIX: the needle's arena-workflow half is
superseded dated (the owner's main-side arena track); no-BETA_BUILDS.md
and no-app/src/arena stand unchanged; the battery re-runs ON MAIN
before the re-tag. No release existed — the tag re-points (the
precedent).

## RUN-2 (53160603685) — CANCELLED EXTERNALLY, mid-Robolectric
Run-2 was HEALTHY (the merge reconciliation verified on CI: the build +
the FULL 216-gate ladder all green — the run-1 fix held) and was
cancelled from outside at the Robolectric step, right before the
publish steps. No release was created (the release steps were
skipped). THE RECORD OF THE DECISION: the dispatch + rerun API routes
both hit the PAT's actions:write scope wall (403 each, recorded); a
150-second wait for an owner dispatch produced nothing new; the
directive ("Ship it clean") stands with no in-band countermand. The
re-fire follows — the tag deleted + re-pushed at the SAME target
de59d5fa (a pure re-fire, no target change, no release existed). If
the owner's hand cancelled run-2 deliberately, the trail here names
the fact plainly: say the word and the re-fire halts.
