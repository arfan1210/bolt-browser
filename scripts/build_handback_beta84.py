#!/usr/bin/env python3
"""build_handback_beta84.py — anchor-slices the beta84 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim."""
import os

ROOT = "/home/z/my-project/bolt-browser"


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:70]
    b = src.find(end, a + len(start))
    assert b > a, "end anchor not found: " + end[:70]
    return src[a:b]


MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
EN = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
PIP = rd("app/src/main/java/com/bolt/browser/util/PipVideo.kt")
AB = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
NOTIF_BOLT = rd("app/src/main/res/drawable/ic_notif_bolt.xml")
STRS = rd("app/src/main/res/values/strings.xml")
WF = rd(".github/workflows/release.yml")
TV = rd("scripts/test_v1505.py")

s_bolt_icon = slice_between(NOTIF_BOLT, "<!-- v1.4.37-beta84", "</vector>")
s_builder = slice_between(MCS, "    private Notification build() {",
                          "    private void notifyUi() {")
s_boltlogo = slice_between(MCS, "    /** v1.4.37-beta84 — THE NOTIFICATION LOGO",
                           "    /** v1.4.21 — the artwork master-switch resolver.")
s_dlenotif = slice_between(EN, "        NotificationCompat.Builder b = new NotificationCompat.Builder(c, BoltApp.CH_DL)",
                           "        if (active == 0) {")
s_dlnotifydone = slice_between(EN, "    /** per-item completion/failure notification */",
                               "            if (it.status == ST_DONE) {")
s_pipactions = slice_between(PIP, "    private fun actions(ctx: Context, playing: Boolean): ArrayList<RemoteAction> {",
                             "        // fullscreen: launching the task's own activity dismisses PiP")
s_nineline = slice_between(AB, "        // ---- v1.4.1 — the simplified changelog",
                           "        try {\n            val entries")
s_arraydiet = slice_between(STRS, '    <string-array name="about_changelog"><!-- v1.4.37-beta84 — THE SCATTERED ARRAY DIET',
                            "1.4.37-beta84|The media notification is fixed")
s_wfdeps = slice_between(WF, "          python3 -m pip install --quiet --break-system-packages playwright==1.57.0 pillow cryptography",
                         "          python3 -m playwright install chromium --with-deps")
s_wftally = slice_between(WF, "          # v1.4.37-beta84 — #3 THE ROBOLECTRIC COUNTS LINE",
                          "print(\"Robolectric XML tally:")
s_wfheadroom = slice_between(WF, '          echo "APK size OK: $SIZE B (budget 3,000,000 B)"',
                             '          A="Bolt-${{ steps.tag.outputs.tag }}.apk"')
s_rungA = slice_between(TV, 'print("A. THE NOTIFICATION MONOCHROME SET (ic_notif_*, alpha-only white)")',
                        'print("B. THE VERSION-STAMP AGREEMENT')

HB = """# HANDBACK.md — v1.4.37-beta84 (the media-notification fix + the #3
hygiene round + the #5 open items — the brain's review channel)

THE ROUND (the task book of 2026-12-27, GitHub CI LIVE): the owner's
beta82 field report named the headline (blank media-notification action
icons + no logo in the shade); the hygiene + open-items asks rode the
same beta. THE LOOP LAW ran its full course — and this round the LOOP's
own differential REFUTED the planned 85 KB diet mid-flight (the array is
a pinned history structure) before any push, then the runner named two
more corpse classes across two corpse runs, NOTHING published on either,
and the third run went green end-to-end.

## (1) THE STATE / IDs

- versionCode 231 / "1.4.37-beta84" — THE FOURTH GITHUB-BUILT BETA. THE
  GREEN RUN 51988026870: GATE SLICE [1..177] ALL GREEN (rung #177 =
  test_v1505, the count from the run_gates extraction), the ROBOLECTRIC
  TALLY line tests=98 failures=0 errors=0 skipped=3 (the exact baseline;
  the committed transcript scripts/v1437b84/robolectric_tally.txt), the
  live-version guard OK, the signer cert PINNED, the APK 2,906,743 B
  under the 3,000,000 B law, THE HEADROOM LINE 93,257 B (the beta83 APK
  was 2,936,103 B — the scattered array diet's −29,360 B is visible in
  the shipped bytes), the secret gate CLEAN.
- THE TWO CORPSE RUNS (the pipeline law held a fourth and fifth round):
  (1) run 51985411222 died at the ladder — FOUR rungs: test_fs (pinned
  PipVideo's RemoteAction set by the OLD ic_ntf_play/pause names) +
  test_v1430/1431/1433 (the era narratives the MAINTAINER compression
  moved to the archive). ROOT CAUSE OF THE LOCAL MASK: the v1.3.x-era
  gate family reads the HARDCODED canonical checkout path
  (/home/z/my-project/bolt-browser — the v1.4.10 re-point), so a
  pristine-worktree differential is BLIND for them (both runs read the
  feature tree; the CI's symlink staging keeps them correct there). The
  honest local differential for that family sets BOLT_TEST_BASE. (2) run
  51986897390 — the ladder ALL GREEN 177/177 but the Robolectric step
  died: the tally-line comment carried an APOSTROPHE ("the round's")
  inside the single-quoted python3 -c '...' shell string -> bash ended
  the string early -> a syntax error at the print line. Fixed
  apostrophe-free; the -c blocks audited (zero).
- THE PUBLISH: SOURCE 498721574 then RELEASES 498721663 (the order
  held), prerelease=true BOTH; md5 ed0c3caedd0cf5e499180f3a040a57f4
  matched on the runner's download-backs AND zai's independent
  download-back (the ANONYMOUS leg hit this sandbox IP's unauthenticated
  rate limit — the PAT-class back closed the chain of custody, honestly
  recorded); /latest keeps v1.4.36 on BOTH; main UNMOVED at 3db4439. The
  honest limit (named, as always): the versionCode int read-back has no
  local aapt2 — it rides the workflow's own versionName equality guard
  + the tagged tree's build.gradle pin (231).
- THE CHAIN on wip/v1437: ac9d16bc (P0-P2 the code + the gates) ->
  129d5817 (P2b the 149 sweep-re-pointed files) -> c456b78f (P2c the
  run-1 four: test_fs + the three narrative rungs) -> ca1366ba (P2d the
  apostrophe corpse; THE TAG v1.4.37-beta84 sits here — the two failed
  tags were DELETED, 204-verified, then re-created) -> this P5 handback
  commit.

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta84 — RED 28 failures on the
  pristine beta83 tree (the tag's code tree 61384287 / the head
  4ffb5a03; the transcript scripts/v1437b84/red_notif_hygiene_probe.txt
  — the count from the transcript, never prose) / GREEN on the feature
  tree.
- THE DIFFERENTIAL, WITH ITS HONEST BLIND SPOT NAMED: the cwd-relative
  rung family ran ZERO DRIFT on both trees (47 identical environmental
  failures); the v1.3.x BASE-hardcoded family is blind to a worktree
  differential (both runs read the canonical checkout) — the CI run is
  the authoritative differential, and its run-1 catch set (4 rungs) was
  exactly the masked class. THE LOOP'S BIGGEST CATCH OF THE ROUND came
  before any push: the planned contiguous array trim (~85 KB) drifted
  50 era rungs PASS->FAIL in the local ladder — the about_changelog
  array is a PINNED HISTORY STRUCTURE (73/107 entries content-pinned);
  the shipped diet became the 18-entry scattered unpinned set
  (28,783 B) with the era pins re-pointed [80..90] -> [63..73]
  content-identical.
- THE SWEEP: repin_gates_1505 — 149 files re-pointed 230/beta83 ->
  231/beta84, idempotent (the second run repins 0 — after fixing the
  idempotence corpse: the trim note must contain the slide-guard
  sentence, else the second run slides the re-pointed pins +1); the F-
  run family re-points test_v1502+1503+1504 onto instant_load_probe_
  beta84 (every live F-run rung rides the current probe); the old
  sweeps (1503/1504) gained truthful superseded status notes (the
  stale-docstring cleanup).
- THE REVIEWS: three consecutive clean passes before the first push (the
  task-book checklist, the full-file re-reads, the whole-diff scan, the
  secret scan, the YAML/XML/bash syntax validation) — each pass's
  catches are in section (6).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### ic_notif_bolt.xml — the white Bolt silhouette (the status-bar small icon)

```xml
{s_bolt_icon}```

### MediaControlService — the notification builder (the icon law + the accent + the logo fallback)

```java
{s_builder}```

### MediaControlService — boltLogo() (the full-color brand fallback, fresh per post)

```java
{s_boltlogo}```

### DownloadEngine — the download notifications (progress + the pause/cancel actions)

```java
{s_dlenotif}

{s_dlnotifydone}```

### PipVideo — the RemoteAction control set (SystemUI renders these against ITS theme)

```kotlin
{s_pipactions}```

### AboutActivity — THE NINE-LINE LAW (the v1.4.1 design restored)

```kotlin
{s_nineline}```

### strings.xml — the scattered array diet's own law (the banner + the beta84 entry)

```xml
{s_arraydiet}...

### The workflow's three inserted lines (the deps + the tally + the headroom)

```yaml
{s_wfdeps}

{s_wftally}

{s_wfheadroom}```

### test_v1505 section A — the gate pin (only ic_notif_* feeds any notification)

```python
{s_rungA}```

## (4) THE PROOF INSTRUMENT

- rung #177 test_v1505: A the notification monochrome set (nine white
  alpha-only drawables — no ?attr, no stroke, no gradient; the five
  builder sites reference ONLY ic_notif_*; the accent; the logo
  fallback; the MediaStyle indices); B the version-stamp agreement
  (build.gradle 231/beta84 == CHANGELOG top == the About array's [0];
  the chip + the app-start diag derive from PackageManager/BuildConfig);
  C the MAINTAINER compression (the live file under 60 KB + the archive
  carries the verbatim history + the pinned headings + no secret
  literals); D the array diet (the 90-item shape, the era pin zone
  [63..73], the 18 removed absent, the nine-line law); E the
  sweep/chain state (no pre-diet pins, the [63..73] zone, the one-note
  law); F the workflow lines (the deps + the tally + the headroom + the
  byte-identity + release.sh's mirror); G the preservation list (the
  beta69-83 laws, none reverted); H the version pins + the wiring + the
  RED transcript + the probe GREEN.
- instant_load_probe_beta84 (the F-run instrument): the same sections at
  probe fidelity — RED 28 on pristine beta83 / GREEN here.

## (5) THE OWNER STEPS (the acceptance reads)

1. Install beta84 OVER beta83 in place (the same com.bolt.browser + the
   same cert — the runner machine-verified the cert pin; the update is
   the physical proof).
2. THE NOTIFICATION READ: play any media, open the shade — the
   play/pause/prev/next buttons must show their icons, the status icon
   is the white Bolt mark, and when the video has no artwork the
   full-colour Bolt logo shows beside the title (artwork still shows
   first when allowed). The seekbar, title and every tap must be
   unchanged. A download's notification (and a userscript toast) should
   show their icons too.
3. THE ABOUT READ: Settings -> About Bolt — "Recent updates" shows the
   NINE newest lines (not a hundred-row wall).
4. THE DIAG READ: the exported field log's app-start line stamps
   v1.4.37-beta84 vc=231 (the version-stamp agreement).
5. Report whether the media notification reads right (icons + logo +
   taps) — this round's headline fix.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

THE DISAGREEMENTS (with evidence):
1. THE ROOT-CAUSE PREMISE: the book suspected "the beta80 arena merge
   overwrote those [icons] ... or repointed setSmallIcon at an adaptive
   mipmap" — the live evidence: the beta57 "port AI Studio visual
   assets" merge (2870ec39) is the overwrite (git history: the only
   commits touching ic_ntf_*/ic_notify_* are 389e9a91 initial + that
   merge; beta80's merge never touched them); no mipmap repoint existed
   (the smallIcon was ic_notify_media all along — a ?attr corpse).
2. THE LOGO DEVIATION (bounded): the book said "setLargeIcon = full
   -color Bolt logo Bitmap" unconditionally — that would delete the
   artwork feature (the shipped v1.4.21 THREE-CHANNEL LAW + the
   v1.3.22 hardening; artwork shows on API>=30 + opt-in). The fix is a
   FALLBACK: artwork first when allowed, else the logo — which covers
   exactly the owner's observed no-art case (API-29's suppressed-art
   default) while keeping the documented feature. The shade ALWAYS shows
   an icon now.
3. THE CONTIGUOUS DIET REFUTED (the loop's own catch): the ~85 KB
   mid-region trim broke ~50 era rungs — the array is a pinned history
   structure. The shipped diet: the 18 unpinned entries (28,783 B), the
   pin zone re-pointed content-identical. The remaining ~76 KB is
   PINNED; "the array retirement" (every era pin onto CHANGELOG.md,
   then the full trim) is the named future diet round.
4. THE HEADROOM HONESTY: 93,257 B < the book's ~100 KB diet bar — the
   measured audit says NO other safe diet exists on this tree (the
   .so 4-ABI set is the one lever, fenced by the v1.3.73 universal-APK
   law — an OWNER decision point, recorded beside the purge decision
   like the book itself directed for #5).
5. THE TAP-REGISTRATION CLOSURE (no blind fix, as the book ordered):
   the named residual classes (kb-open el.click; the YT chain
   mobile-rewrite) are repaired + pinned by their live rungs
   (test_v1495/test_v1498), and the owner's latest report names no new
   tap residual — CLOSURE recorded in MAINTAINER; a fresh field tap
   corpse after beta84 is a NEW class with its own probe first.

THE LOOP'S CATCHES (the full paper trail):
1. THE CONTIGUOUS-DIET REFUTATION (pre-push): the local full-gate
   differential showed 50 rungs PASS->FAIL — the diet was re-scoped to
   the unpinned 18 before any push (the loop law's biggest catch of the
   round).
2. THE TRIM-ZONE OFF-BY-ONE: the era-pin map was computed N-70 first;
   the pin-zone truth check (old[80..90] == new[11+i]?) caught N-69 —
   fixed before the sweep ever ran.
3. THE SWEEP IDEMPOTENCE CORPSE: the second sweep run slid the
   re-pointed pins +1 (the trim note lacked the slide-guard sentence
   the slide functions look for) — the files were restored from git,
   the note rewritten to OPEN with the slide sentence, re-run clean
   (0 files on the second run).
4. THE TOO-BROAD RESTORE: a mid-round `git checkout` restore list
   (git-diff based) accidentally ate the release.sh + scripts/ci/
   release.yml edits — caught by the rung's F4/F5 pins, re-applied +
   the workflow copies re-synced byte-identical.
5. THE MISSED ACTION SITES: PipVideo's play/pause RemoteActions +
   DownloadEngine's pause/cancel/pause-all notification actions still
   rode ic_ntf_* — the rung's A7 pin ("no code references the clobbered
   family") caught both; fixed + the rung then enforced the class.
6. THE MASKED-DIFFERENTIAL ROOT CAUSE (run 1's four rungs): the
   v1.3.x-era gate family reads the hardcoded canonical checkout path —
   a worktree differential is blind for them; BOLT_TEST_BASE is the
   honest tool; the CI is the authoritative differential (the beta82
   environmental-mask lesson now has its mechanism).
7. THE COMPRESSION'S NARRATIVE PINS: 13 rungs read MAINTAINER.md for
   era narratives (the v1.4.25 split re-point) — re-pointed onto the
   archive+live concatenation with dated notes (10 pre-push + 3 from
   run 1).
8. THE APOSTROPHE CORPSE (run 2): a comment apostrophe inside the
   single-quoted python3 -c string — the runner named it at the exact
   print line; the lesson written into the workflow comment itself.
9. THE GATE-COMMENT FALSE POSITIVES: the rung's own A1 checks tripped
   on "?attr"/"strokeColor" tokens inside my drawable COMMENT text —
   the checks now strip comments before asserting (the probe too).

## (7) THE ROADMAP

- THE BETA84 FIELD READ (section 5's reads — the notification read is
  the headline) + its follow-ups.
- THE TWO OWNER DECISIONS AWAITED (both recorded in MAINTAINER's
  standing audit section): the .so ABI set (81,572 B reclaimable under
  the universal-APK law) + the git-history purge at c8cf8a0.
- "THE ARRAY RETIREMENT" (the ~76 KB future diet: every era pin onto
  CHANGELOG.md, then the full trim) — owner-scoped, its own round.
- The element picker rides GPT/feat (untouched); the visual layer is
  done/merged (untouched); the OfflinePages batch is the next feature
  candidate.
- The MAINTAINER-ARCHIVE split is the standing shape now (the live file
  stays lean; a round that grows it past ~60 KB moves its oldest live
  record to the archive — the beta81 record moved this round).
"""

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(HB)
print("HANDBACK.md written:", len(HB), "chars")
print("slices:", "bolt_icon", len(s_bolt_icon), "builder", len(s_builder),
      "boltlogo", len(s_boltlogo), "dlenotif", len(s_dlenotif),
      "dlnotifydone", len(s_dlnotifydone), "pip", len(s_pipactions),
      "nineline", len(s_nineline), "arraydiet", len(s_arraydiet),
      "wfdeps", len(s_wfdeps), "wftally", len(s_wftally),
      "wfheadroom", len(s_wfheadroom), "rungA", len(s_rungA))
