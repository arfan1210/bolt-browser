#!/usr/bin/env python3
"""build_handback_beta73.py — composes HANDBACK.md from the LIVE files
(anchor-sliced verbatim code, the beta50 law: hand-typed code sections
retired). Every slice asserts its anchor; the file is written at the
repo root."""
import re
import sys

BA_PATH = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
MH_PATH = "app/src/main/java/com/bolt/browser/media/MediaHook.java"
TAB_PATH = "app/src/main/java/com/bolt/browser/core/Tab.java"
BA = open(BA_PATH, encoding="utf8").read()
MH = open(MH_PATH, encoding="utf8").read()
TAB = open(TAB_PATH, encoding="utf8").read()


def slice_between(src, start, end, name):
    i = src.find(start)
    if i < 0:
        print("ANCHOR MISSING (start): " + name); sys.exit(1)
    j = src.find(end, i + len(start))
    if j < 0:
        print("ANCHOR MISSING (end): " + name); sys.exit(1)
    return src[i:j + len(end)]


def method(src, sig, name):
    i = src.find(sig)
    if i < 0:
        print("ANCHOR MISSING: " + name); sys.exit(1)
    j = src.find("\n    }\n", i)
    return src[i:j + len("\n    }\n")]


HB_HEAD = r"""# HANDBACK.md — v1.4.37-beta73 (the brain's review channel)

THE TOUCH-CLICK REGISTRATION PINPOINT + THE DHAKATRIBUNE VARIANCE BAND
ROUND (the brain's beta73 brief, MAINTAINER 9f02c89; the owner's beta72
field log: 15.66 / 9.32 / 14.61 s = 39.59 s — Dhakatribune +5.02 s the
headline regression suspect, YT +0.6 / cricinfo +0.84 within run
variance; the beta72 touch-drop diagnostic fired NOISY — qwen-chat taps
that never navigate by design read as drops, home taps were
misattributed to the omnibox's src=typed nav 3.2 s later;
double-tap-zoom REFUTED — viewport meta=strict on every test site; the
brain's analysis verified against the live code: the E2-default
verdict-gate is CORRECT (runWebDarkPass runs the probe ONLY for
unlearned hosts) — do NOT touch it; the real issue is DOWN->CLICK
registration). THE LOOP LAW governed the whole round: plan -> produce
from the live tree + MAINTAINER + the field log + the prompt -> review
-> re-review -> 3 consecutive clean reviews before every push and the
publish; the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 220 / "1.4.37-beta73", read back from inside the
  anonymously-downloaded published APK (aapt2 badging:
  versionCode='220' versionName='1.4.37-beta73').
- APK 2,694,028 B (the 3,000,000 B law), md5
  d47cb8ec73787f2525c548ab5335454b — matched across the built APK, the
  staged download/ copy, BOTH repos' published assets AND the
  anonymous live download (the pipeline's own download-back verify +
  the anonymous re-download).
- SOURCE release id 496398295, RELEASES release id 496398457 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the asset
  name Bolt-v1.4.37-beta73.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (API-verified after the publish); main
  UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta73 at the wip P2 head b29a4759 exactly
  (code-tree-identical), pushed BEFORE the release creation (the stage
  stamps: gates smoke build tag stage pubsrc pubrel — the tag leg
  precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the NINETEENTH straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant).
- The chain: 182fbbbd (CHANGELOG FIRST — the 12-rung CHANGELOG-section
  ladder law held) + 24358efa (P1 the code, compile leg GREEN before
  the push: BUILD SUCCESSFUL, APK 2,694,028 B, cert-verified on the
  built APK) + b29a4759 (P2 the infra) + this handback commit.
- The FULL 165-rung ladder ALL GREEN (rung #165 = test_v1494, counted
  from the run_gates extraction — 164 live before; the transcript
  scripts/v1437b32/ladder_165.txt — 165 rung lines, 0 failures, the
  sliced three-chunk run with rung 49's v1398 seg-window widening
  re-verified in its own slice) + the Robolectric suite 98/0/3
  (scripts/v1437b32/robolectric.txt WITH the test-results XML counts
  line — the beta72 baseline held; the round added NO Robolectric test:
  the diagnostic is measurement-only) + release.sh exit 0 — ONE natural
  invocation over the pre-stamped gates+smoke (all seven stages
  stamped; the exit-0 proof rode a second invocation through the
  stage stamps).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (verified BEFORE any edit): the beta72 diagnostic's
false positives were STRUCTURAL — touchDropNoteNav was called at the TOP
of onPageStarted, BEFORE the ux-nav attribution ladder computes the
nav's own src, so ANY nav on the pending view answered it (an omnibox
src=typed nav answering a home tap 3.2 s later — the owner's own log
evidence); and "no nav" fired on ANY tap (a qwen-chat tap that sends a
message / scrolls never navigates BY DESIGN). The E2 verdict-gate was
verified byte-untouched this round (the brief's "do NOT touch it"
honored): the probe runs only for still-unlearned hosts at the commit
door, the owner's 70-beta verdicts skip it entirely, so the +5 s
Dhakatribune read was ad-tail variance + tap retries, NOT probe cost.

T2's ground truth: no per-nav firstPaint stamp existed (only the
launch-time firstPaintOffsetMs for the app's own first frame); the
ad-tail settle was UNMEASURED — the net-consult counters reset at the
nav's start and read at finish, but the ad tail that keeps consulting
AFTER finish (the owner's dhakatribune finish 5653->7664 class) had
no instrument at all.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

"""

H = []
H.append(HB_HEAD)

# ---- 3a. the click-counter arm (MediaHook) ----
H.append("### T1a — THE CLICK-COUNTER ARM (MediaHook.clickCounterJs — the\n"
         "page-side witness, composed into core())\n\n```java\n"
         + method(MH, "    public static String clickCounterJs()", "clickCounterJs")
         + "```\n\n")
H.append("```java\n"
         + slice_between(MH,
                         '                + "if(window.__boltCoreArmed||window.__boltCore)return;"',
                         '                + clickCounterJs() + "\\n"\n',
                         "core composition")
         + "```\n\n")

# ---- 3b. the DOWN leg ----
H.append("### T1b/T1d — THE DOWN LEG (the hit-test read + the fling field)\n\n"
         "```java\n"
         + method(BA, "    private void touchDropNoteDown(", "touchDropNoteDown")
         + "```\n\n")

# ---- 3c. the check + the late window ----
H.append("### T1a — THE ~800 ms CHECK (the counter read-back decides) + THE\n"
         "LATE WINDOW\n\n```java\n"
         + method(BA, "    private void touchDropCheck(", "touchDropCheck")
         + method(BA, "    private void touchDropLate(", "touchDropLate")
         + "```\n\n")

# ---- 3d. the src-gated nav leg ----
H.append("### T1c — THE SRC-GATED NAV LEG + THE AD-TAIL SETTLE WATCHER\n\n"
         "```java\n"
         + method(BA, "    private void touchDropNoteNav(WebView view, int src)",
                  "touchDropNoteNav")
         + method(BA, "    private void uxTailWatch(", "uxTailWatch")
         + "```\n\n")

# ---- 3e. the call sites ----
H.append("### THE CALL SITES (the nav leg AFTER the attribution ladder; the\n"
         "watcher arm at the finish stamp)\n\n```java\n"
         + slice_between(BA,
                         "                    // v1.4.37-beta73 (T1c) — the touch-drop diagnostic's",
                         "                    uxPollBar(rst, view);\n",
                         "the post-attribution call")
         + "```\n\n```java\n"
         + slice_between(BA,
                         "                            // v1.4.37-beta73 (T2) — THE AD-TAIL WATCHER",
                         "                                        uxTailWatch(tw, view, tStart, 1), 700L);\n",
                         "the tail arm")
         + "```\n\n")

# ---- 3f. the paint stamp + the reset ----
H.append("### T2 — THE FIRST-PAINT STAMP (onPageCommitVisible) + THE FIELDS\n"
         "RESET (onPageStarted)\n\n```java\n"
         + slice_between(BA,
                         "                // v1.4.37-beta73 (T2) — THE FIRST-PAINT STAMP",
                         "                uxPollBar(uxc, view);\n",
                         "the paint stamp")
         + "```\n\n```java\n"
         + slice_between(BA,
                         "                        // v1.4.37-beta73 (T2): the finish-phase breakdown",
                         "                        rst.uxTailPending = false;\n",
                         "the reset")
         + "```\n\n")

# ---- 3g. the Tab fields ----
H.append("### THE TAB FIELDS (the finish-phase breakdown's own state)\n\n"
         "```java\n"
         + slice_between(TAB,
                         "    // v1.4.37-beta73 (T2) — THE FINISH-PHASE BREAKDOWN FIELDS",
                         "    public boolean uxTailPending = false;\n",
                         "tab fields")
         + "```\n\n")

HB_TAIL = r"""
## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta73.py — RED exit-1-by-design on the
pristine beta72 worktree (the P2 head 1881cb480c via `git worktree
add`): **27 failures** — the counter arm absent, the composition
absent, the hit-test fragments absent, the baseline fields absent, the
hit-gate / clean / answered / no-baseline legs absent, the drop line's
new fields absent, the late lines absent, the src-gated nav leg absent,
the fling source absent, the CSS-point mapping absent, downToNav still
live (the false-positive signal), the counter sim flat (no counter), the
Tab fields / reset / paint stamp / watcher / 'ux phases' line absent,
the version pins 219/beta72, the release.sh wiring absent. The
transcript rides scripts/v1437b32/red_instant_load_probe.txt; the tail:

```
  - THE BREAKDOWN LINE: 'ux phases host= commitToPaint= paintToFinish= adTailSettle= tailReq=' (...)
  - build.gradle: versionCode 220 / versionName 1.4.37-beta73
  - this round's gate is wired into release.sh (rung #165 — 164 live before)
instant_load_probe_beta73: 27 FAILURE(S)
```

GREEN on this tree (ALL GREEN): the counter sim (a normal tap reads
clickN+1/pon+2; the input-arrived-no-click class reads pon+2/clickN+0 —
the synth class the brief's unified counter would misfile as REGISTERED;
the dispatch drop reads all-flat; the clickAt rides the page clock),
the discriminator table, the src-attribution table, the phase-breakdown
sims (quiet vs the cap), the late-ms math, and node --check on BOTH the
extracted clickCounterJs AND the DOWN read expression (the standing
beta48 syntax law — a dead probe never ships twice).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE CLICK-REGISTRATION REPRODUCTION (field ask #1): reproduce the "had
  to tap multiple times" on GOOGLE SEARCH RESULTS (tap a result link
  repeatedly). The deciding lines:
  `touch drop host=google.com kb=<0|1> load=<phase> renderer=<busy|idle>
  clickable=1 fling=<0|1> pon=<0|1> downToClick=<ms|-1>` — the FOUR
  causes the line family discriminates: **input-dispatch drop**
  (clickable=1 pon=0 downToClick=-1 — the input never reached the page),
  **synth/tap-hold failure** (clickable=1 pon=1 downToClick=-1 — the
  input arrived but no click synthesized), **synth delay**
  (downToClick=<ms> late — the click landed late), **fling-stop**
  (fling=1 — the first tap stopped a fling). `touch latency=<ms>` (the
  main-thread leg) + `viewport host= meta=` (the zoom correlation)
  stay paired. The FIX rides beta74 from this data — no blind fix
  shipped this round.
- THE DHAKATRIBUNE VARIANCE BAND (field ask #2): run dhakatribune 2-3x.
  The deciding line: `ux phases host=dhakatribune.com commitToPaint=
  <ms> paintToFinish=<ms> adTailSettle=<ms> tailReq=<n>` — the ad-tail
  network variance (adTailSettle large, tailReq high, the code-bound
  commitToPaint/paintToFinish stable across runs) separates from a real
  regression (any code-bound phase drifting run-over-run). A
  never-quiet tail reads adTailSettle=-1 (the 5-poll cap's honest
  timeout).
- The E2 default: `dark e2 host= engine=algdark` per nav + the
  per-site stopwatch — unchanged from beta72 (byte-untouched this
  round).

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE SPLIT — the brief's unified counter refuted with evidence (the
   round's one material deviation, named in the code's own comment)**:
   the brief asked for ONE counter incremented by click+pointerup+
   touchend. A unified counter cannot discriminate the TWO drop classes
   the diagnostic exists to name: a tap whose input ARRIVED but whose
   click never synthesized (the tap-detection-hold — a prime suspect,
   and the exact class touchend-increment would hide) would read
   "registered" via the touchend increment — a FALSE NEGATIVE that
   defeats the instrument's purpose. The landed shape keeps TWO numbers
   (`__boltClickN` = DOM clicks only, with the page-clock
   `__boltClickAt`; `__boltPon` = pointerup/touchend — the
   input-arrival witness) and the line gained one field beyond the
   brief's format: `pon=<0|1>`. Every field the brief named is present;
   the split ADDS the discrimination the brief's own taxonomy
   ("input-dispatch drop vs synth delay") requires. The brief's (b)
   hit-test, (c) src-attribution, (d) fling landed exactly as written.
2. **THE TWO CLOCKS, both honest, named**: the late CLICK line's ms is
   the PAGE-clock delta from the DOWN snapshot (clickAt - page0, the
   page's own measure); the late NAV line's ms is the UPTIME delta (now
   - tdropAt, the Java clock). The tags "(late)" vs "(late nav)" name
   which line family each rides; the probe pins both.
3. **The loop's catches (the paper trail)**:
   (a) the probe's hit-test pin form — the Java string concat breaks
       the selector across literals (`el.closest('a,button,"` +
       `"[role=button],...`), so the first pin (a contiguous selector)
       could never match the FILE; re-cut to the three literal
       fragments (the pin-the-WRAPPED-text law, standing since beta72).
   (b) the probe's node sim lacked `var window = globalThis` — node
       has no `window`; the counter's window refs threw inside its own
       try/catch and the sim silently flatlined; caught by the first
       GREEN run, fixed.
   (c) a hand-edit of the gate's transcript pin introduced a literal
       newline inside a Python string (SyntaxError) — repaired; the
       standing lesson: keep pin edits single-line or via script.
   (d) the CHANGELOG's RED count first said 14 — the measured count is
       27 (from the transcript, never prose; the beta60 §6.1 law).
   (e) the v1398 seg-window widenings (the fourth round running — the
       standing dated class): the finish-phase reset + the src-gated
       nav leg rode onPageStarted's head (11400 -> 12600, measured
       12281); the first-paint stamp rode the commit door's head (4400
       -> 4600 and 3400 -> 4600, measured 4283/4262). Laws unchanged;
       the dated notes ride in-file.
   (f) the stale beta72 javadoc above the touch-drop fields still
       described the DOWN->NAV law — the comment-truth law: rewritten
       to the beta73 click-registration law before the push.
   (g) the fresh-sandbox recycle set, paid again: local.properties was
       overwritten with signing creds only (sdk.dir lost — the first
       compile died at lintVitalReportRelease); re-staged with BOTH.
       The stale .gradle-home transforms metadata (the beta43 law:
       rm caches/8.9/transforms + workerMain, they re-seed). The
       robolectric-deps re-seed at the exact 150,646,262 B android-all
       jar through the aliyun mirror. The local main ref fetch (the
       beta40 no-op-push law). The clean-tree sync to the remote head
       before release.sh (git status must be empty — the API pushes
       leave the local tree dirty until reset --hard to origin/wip).
4. **The renderer=busy proxy honesty (carried from beta72, still
   named)**: Java cannot read the WebView renderer's own queue on API
   29 — the line's renderer= field reads the DOCUMENT LOAD WINDOW in
   flight. The next field log decides whether the proxy discriminates.
5. **The CSS-point mapping approximation**: elementFromPoint rides view
   px / page scale (getScale); under pinch-zoom the visual-viewport
   offset is not undone — the hit-test could miss on a pinch-zoomed
   page (a miss reads clickable=0 = the honest silence, not a false
   line). Named here so the brain reads a zoomed-page miss correctly.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta74 (the brain's call, the field read decides): THE TARGETED TOUCH
  FIX from the click-registration data (the four classes the line
  family discriminates: input-dispatch drop / synth-tap-hold / synth
  delay / fling-stop); the BATCH-SELECTION UX (downloads multi-select,
  the per-site desktop/darken batch — the owner's standing ask).
- The element picker (queued since beta52); the diagnostics round (the
  version-stamp, the sweep-docstring chain, the chain-debt doubles,
  the dual-python deps — MAINTAINER compression + the Robolectric
  counts line are CLOSED).
- The E2-era wrong-verdict heal question (a first-visit verdict born
  wrong has no sub-second E1-era heal legs under the native paint) —
  watch the fresh-host read; a late-confirm probe under E2 is a
  candidate if the field log names it.
"""

H.append(HB_TAIL)
open("HANDBACK.md", "w", encoding="utf8").write("".join(H))
print("HANDBACK.md written:", sum(len(x) for x in H), "bytes")
