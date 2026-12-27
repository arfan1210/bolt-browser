#!/usr/bin/env python3
"""build_handback_beta85.py — anchor-slices the beta85 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:70]
    b = src.find(end, a + len(start))
    assert b > a, "end anchor not found: " + end[:70]
    return src[a:b]


SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
LFX = rd("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
STRS = rd("app/src/main/res/values/strings.xml")
TV = rd("scripts/test_v1506.py")
PRB = rd("scripts/instant_load_probe_beta85.py")

s_commit = slice_between(SLC, "    private fun commit() {",
                         "    private fun detentAt(")
s_touchup = slice_between(SLC, "            MotionEvent.ACTION_UP -> {",
                          "            MotionEvent.ACTION_CANCEL -> {")
s_ondraw = slice_between(SLC, "        // beta85 A — THE GROOVE HIGHLIGHT",
                         "        // the five labels: the active one rides the pill")
s_sfx = slice_between(LFX, "        private val soundIds =",
                     "        @JvmStatic\n        fun enabled")
s_syntheightick = slice_between(LFX, "        /** v1.4.37-beta85 (P1-A) — THE SOFT DETENT TICK",
                               "    }\n}")
s_stayopen = slice_between(BA, "    /** v1.4.37-beta85 (P1-B) — THE STAY-OPEN RELOAD",
                          "    protected void editSiteFilters(")
s_badgepop = slice_between(BA, "            // v1.4.37-beta85 (P1-A) — THE BADGE'S LIVE CROSSFADE",
                          "        });\n        pill.setSelectListener(")
s_container_clone = slice_between(TAB, "            // v1.4.37-beta85 (the merge's drift fix, named by the v1460 rung):",
                                 "            MutableContextWrapper wctx =")
s_banner = slice_between(STRS, "    <string-array name=\"about_changelog\"><!-- v1.4.37-beta85",
                        "-->")
s_rungA = slice_between(TV, 'print("A. THE MERGE WIRING (the keep-list laws)")',
                        'print("B. THE TACTILE SLIDER + THE STAY-OPEN LAW")')
s_probeD = slice_between(PRB, 'print("== D. THE STABLE-ONLY ARRAY RETIREMENT (P2) ==")',
                         'print("== E. THE VERSION STAMP + THE FEAT FAMILY ==")')

HB = """# HANDBACK.md — v1.4.37-beta85 (the feat->wip true 3-way merge + the
tactile shield slider + the stay-open commit + the stable-only About
array — the brain's review channel)

THE ROUND (the task book of 2026-12-27, resumed from the pushed P0):
the feat/features-fixes side branch (beta99, vc244, the side package)
merged into wip/v1437 as a TRUE 3-WAY MERGE (base b2d13b9e / ours
beta84 vc231 / theirs 97f124e0), hunk-by-hunk per the PER-FILE KEEP
LISTS; P1-P3 rode this session: the tactile slider, the stay-open law,
the PressFx reserve law, the a11y door, the STABLE-ONLY array
retirement, the 232/beta85 pins, rung #178 + the beta85 probe + the
1506 sweep, and the round's records. THE LOOP LAW ran its full course
(the ladder's own differential named the merge corpses; three review
passes before the push).

## (1) THE STATE / IDs

- versionCode 232 / "1.4.37-beta85" — THE FIFTH GITHUB-BUILT BETA (the
  tag + the CI run ride the push). THE SIDE-CHAIN NUMBERING LAW: feat's
  vc244 belongs to com.bolt.browser.side and NEVER constrained the main
  package (the task book's own dec-4 law).
- THE CHAIN on wip/v1437: c9a165b2 (P0b, pushed) -> THIS ROUND's
  commits (P1+P2 the tactile + stay-open + reserves + the retirement +
  the sweep + rung #178; P3 the CHANGELOG + MAINTAINER + this
  handback).
- THE LOCAL EVIDENCE (all on this tree, this session): the FULL ladder
  186 rungs, ZERO real failures — the 7 gradle-cache environmental legs
  fail IDENTICALLY on the pristine beta84 worktree (the honest
  differential; the CI covers them); THE COMPILE LEG (JDK 21 +
  SDK 34 grafted fresh): compileDebugJavaWithJavac + Kotlin BUILD
  SUCCESSFUL — and it caught two corpses the static gates could not
  (below); assembleRelease BUILD SUCCESSFUL, APK 2,875,763 B under the
  3,000,000 B law (HEADROOM 124,237 B; beta84 was 2,906,743 B — the
  array retirement's diet visible in the bytes), the signer cert
  PINNED on the built APK (apksigner verify --print-certs:
  bcd57eb4...8ae4, EXACT); ROBOLECTRIC TALLY tests=98 failures=0
  errors=0 skipped=3 (the exact baseline;
  scripts/v1437b85/robolectric_tally.txt); the changed-area checks
  GREEN (check_js node --check, test_media_hook.js,
  test_element_picker_beta93, beta97/98/99 chaining, the
  test_shield_compat javac leg); the SECRET GATE CLEAN (see section 6
  for its own catch).
- THE PASSWORD CAVEAT RESOLVED (the evidence, not prose): the offline
  file's rotated value FAILED keytool; the OLD value opens the store.
  The keystore FILE SHA-256 matches the pinned 0eadc7c2...edec3948 and
  the CERT matches the invariant BCD57EB4...8AE4 (keytool + apksigner
  on the built APK, both). THE CERT IS THE INVARIANT; the maintainer
  should re-rotate the store password or fix the offline note (the
  roadmap names it).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta85 — RED 41 failures on
  the pristine beta84 tree (the tag's code tree 5a7c455b/ca1366ba; the
  transcript scripts/v1437b85/red_merge_tactile_probe.txt — the count
  from the transcript, never prose) / GREEN on this tree.
- THE SWEEP: repin_gates_1506 — 150 files re-pointed 231/1.4.37-beta84
  -> 232/1.4.37-beta85, idempotent (the second run repins 0), the
  F-run family re-pointed onto instant_load_probe_beta85 (the beta84
  probe RETIRES behind it), NO About-index slide (the STABLE-ONLY law:
  beta85 never rides the array), and the sweep FREEZES its
  predecessors (1421..1505) and its own family. THE SWEEP'S NEW SHAPE
  LAW: the "## [NAME]")" CHANGELOG-top form (test_v1505's B2) hides
  from the plain name families — the sweep gained the bracket family
  (the loop caught it when the first run repinned only 149 files).
- THE LADDER'S OWN DRIFT REPAIRS (the standing method): 41 rungs +
  13 probes carried pins the merge + the retirement moved; every one
  re-pointed with a dated note at the named rung (the full list rides
  the round commit messages + MAINTAINER's record). THE MERGE CORPSES
  THE DIFFERENTIAL CAUGHT — fixed in CODE, never by weakening a gate:
  (1) the tm.tabs iteration without the monitor (v1411's thread law);
  (2) the DROPPED container cookie-DB clone (v1460's HttpOnly-wall
  ladder — restored BEFORE the BoltWeb construct); (3) the stock
  AlertDialog popup ask (v1437i's stock-dialog retirement law — the
  house choiceSheet); (4) the LightFx when() non-exhaustive (the
  compile leg's own catch); (5) DownloadsActivity.exitSelection's
  visibility (javac's law); (6) the requestSystemAutofill question —
  the feat side kept the callerless method, so it STAYS (the pins
  re-pointed to the beta86 skip-diag with dated notes).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### ShieldLevelControl — commit() + performClick + thumbGrow (the ONE commit door, the firmer haptic, the Motion-scaled spring)

```kotlin
{COMMIT}
```

### ShieldLevelControl — the UP path (the thumb springs home; the click + the commit door)

```kotlin
{UP}
```

### ShieldLevelControl — the groove highlight + the manual shadow (never setShadowLayer — the HW-rendering corpse named)

```kotlin
{DRAW}
```

### LightningFx.Sfx — THE PER-MODE CACHE (the first-mode-wins corpse dead) + the TICK mode

```kotlin
{SFX}
```

### LightningFx.Sfx — synthTick (the clean 1180 Hz pip, no noise at detent cadence)

```kotlin
{TICK}
```

### BrowserActivity — reloadIfLiveKeepSheet (THE STAY-OPEN LAW: byte-identical minus the dismissal)

```java
{STAY}
```

### BrowserActivity — the badge crossfade + scale-pop (Motion-scaled)

```java
{POP}
```

### Tab — the container cookie-DB clone RESTORED before the BoltWeb construct (the v1460 corpse)

```java
{CLONE}
```

### strings.xml — the STABLE-ONLY banner (the array's own law)

```xml
{BANNER}
```

## (4) THE PROOF INSTRUMENT

- rung #178 test_v1506, wired in release.sh after test_v1505 (the
  count from the run_gates extraction: 186 commands now), section A
  pins the merge wiring (the interception ORDER law, the single
  picker, the container cookie, the ONE download machine, the WIP
  notif set, the ${applicationId} aliases), section B the tactile +
  stay-open laws, section C the PressFx reserve law, section D the
  STABLE-ONLY shape (27 items, [0..10] content-identical, no beta
  entry, CHANGELOG the home), section E the also-fixes, section F the
  version stamp + the wiring + the RED transcript + the probe.

```python
{RUNGA}
```

- instant_load_probe_beta85 (the RED-41-on-pristine-beta84 instrument),
  the STABLE-ONLY section:

```python
{PROBED}
```

## (5) THE OWNER STEPS (the acceptance reads)

1. Install beta85 OVER beta84 in place (the same cert; the update
   installs clean).
2. THE SLIDER READ — open the Shield sheet, drag the pill: the thumb
   GROWS under the finger with a shadow and SPRINGS home on release;
   the crossing tick stays light, the COMMIT is a firmer tap; the
   badge + caption pop per detent. THE HEADLINE READ: cross the Off
   boundary — the sheet STAYS OPEN (the pre-beta85 corpse closed it);
   the page reloads once and the sheet is still there.
3. THE SOUND READ — turn uiSounds on (Appearance): every detent
   crossing plays a SOFT tick (not the startup crackle — the per-mode
   cache fix means each mode owns its sound now).
4. THE MERGE READ — the element picker (Block elements in the Shield
   sheet; the Blocked elements count row); the download selection
   (long-press a download: check circles + the ONE bar; Remove takes
   the file with the confirm); the captcha/stealth ladder on the
   file-host family; the container tabs (a fresh container carries the
   default profile's cookies — the restored clone).
5. THE ABOUT READ — the About page shows the newest nine STABLE
   entries (no beta wall); the live version chip reads the installed
   package (1.4.37-beta85); the full beta history lives in
   CHANGELOG.md.
6. Export the DevLog after a day of use — the diag lines this round
   rides: "dark engine engine=", the shield detent commits, "element
   zap backstop", "container clone=db files=", "sj captcha probe",
   the app-start line stamps 1.4.37-beta85 vc232.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

DISAGREEMENTS (each with evidence):
1. THE PASSWORD FILE IS STALE. The task book's caveat ("the rotated
   JOqf2sIU... value") names the wrong winner: the OLD value opens
   the store; the rotated one FAILS keytool. The cert fingerprint —
   the true invariant — matches on keytool AND apksigner. Recorded in
   MAINTAINER's round record; the maintainer decides the re-rotation.
2. THE requestSystemAutofill REMOVAL, REVERSED. The first pass retired
   the callerless method as merge drift; v1455/v1456 pin its SHAPE
   and the feat side kept it — R8 strips the callerless body anyway,
   so the method STAYS with the beta86 skip-diag answering at pwfocus
   (the pins re-pointed, the note tells the truth). Removing shipped
   code a rung pins would have been the blind fix the laws forbid.
3. THE ARRAY-ENTRY PIN MIGRATION WAS BIGGER THAN THE BOOK NAMED. The
   task named the 18 era pins; the ladder named 41 rungs + 13 probes
   (the beta-ENTRY order pins, the re-point-note pins, the story
   pins, the probes' version legs). All re-pointed onto CHANGELOG.md
   with dated notes — the standing method, not a shortcut.
4. THE sweep's BRACKET SHAPE. The book's sweep model had no case for
   the "## [NAME]")" CHANGELOG-top form; the first 1506 run repinned
   one file less than it should. The loop caught it; the family is in
   the sweep now.
5. THE FEAT GATES' CHANGELOG PINS, HONESTLY RETIRED. beta97/98/99's
   About-entry pins cannot ride the main CHANGELOG (the side chain
   never published there); the re-point pins the ABSENCE + the
   beta85 section instead — an honest retirement, not a fake home.

THE LOOP'S CATCHES (three passes; each pass's finds):
- PASS 1 (the whole-diff review): the merged autofill note carried a
  text splice ("maybeAutoFillPw) The method"); the retired array kept
  27 stale slide comments (beta-era markers naming retired entries);
  the shadow rect used the pill's unscaled height under the scaled
  thumb (geometry fixed to the scaled bounds).
- PASS 2 (the compile leg — the gates' blind spot named honestly):
  the LightFx when() non-exhaustive over the grown Mode enum (TICK
  added, the visual path never runs it -> Mode.TICK -> 0L); the
  DownloadsActivity override visibility (private vs the base's
  protected — javac's law).
- PASS 3 (the secret scan's own catch): test_v1505's C7 pin carried
  the legacy password LITERAL in a list — the R1 rule flags any
  tracked file matching the offline value; re-pointed to the SHAPE
  check (no store-password assignment line in either file). NO
  tracked file carries any literal now.
- THE LADDER'S CATCHES (before any push, the standing method): the
  six merge corpses (section 2) + the 54-file pin migration.

## (7) THE ROADMAP

- THE BETA85 FIELD READ (section 5's list; the slider + stay-open
  reads are the headline).
- THE STORE-PASSWORD ROTATION QUESTION (the offline file vs the
  store; the maintainer decides — the cert is the invariant).
- THE TWO STANDING OWNER DECISIONS (unchanged): the .so ABI set
  (81,572 B) + the git-history purge at c8cf8a0.
- THE ELEMENT PICKER HANDOFF CLOSED (the picker rides the main chain
  now; the GPT/feat branch is fully merged — the side chain's own
  gates ride the ladder with dated re-points).
- THE NEXT SIZE LEVER (honest): the array retirement shipped; the
  remaining named diet is the .so set (owner-scoped) — no other safe
  diet exists on this tree.
- The OfflinePages batch stays the named candidate round.
"""

HB = (HB.replace("{COMMIT}", s_commit).replace("{UP}", s_touchup)
        .replace("{DRAW}", s_ondraw).replace("{SFX}", s_sfx)
        .replace("{TICK}", s_syntheightick).replace("{STAY}", s_stayopen)
        .replace("{POP}", s_badgepop).replace("{CLONE}", s_container_clone)
        .replace("{BANNER}", s_banner).replace("{RUNGA}", s_rungA)
        .replace("{PROBED}", s_probeD))

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(HB)
print("HANDBACK.md written: %d B" % len(HB.encode("utf8")))
