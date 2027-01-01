#!/usr/bin/env python3
"""build_handback_beta71.py — assembles HANDBACK.md (the seven sections,
anchor-sliced VERBATIM from the live files — the beta50 law: hand-typed
code sections retired) + appends the MAINTAINER hands' round record."""
import os

ROOT = "/home/z/my-project/bolt-browser"


def slice_between(path, start, end):
    src = open(os.path.join(ROOT, path), encoding="utf8").read()
    i = src.index(start)
    j = src.index(end, i)
    return src[i:j].rstrip() + "\n"


BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"

poll = slice_between(BA,
    "    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR POLL",
    "    /** v1.4.37-beta70 (T1) — the completion")
completion = slice_between(BA,
    "    /** v1.4.37-beta70 (T1) — the completion",
    "    /** v1.4.37-beta70 (T1) — THE BAR DEFERRAL decision")
deferral = slice_between(BA,
    "    /** v1.4.37-beta70 (T1) — THE BAR DEFERRAL decision",
    "    /** the ready poll")
start_arm = slice_between(BA,
    "                    // beta71 T1: the watchdog arms at START",
    "                    if (oFinish > 0L && oEmitted == 0) {")
finish_door = slice_between(BA,
    "            if (deferLoadBar(tabOf(view), view)) {",
    "            // v1.4.37-beta40 (P9) — THE PER-NAV REFUSAL COUNT")
progress_door = slice_between(BA,
    "                Tab pt = tabOf(view);\n                if (deferLoadBar(pt, view)) {",
    "                // v1.4.35 — progress 100 means the load is done even when")
tcpix = slice_between(BA,
    "                    // v1.4.37-beta55 — THE COMPOSITED-PIXEL PROOF",
    "                    // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK")
tcpix_method_head = slice_between(BA,
    "    /** v1.4.37-beta55 — the composited-pixel reader behind the tcpix line",
    "    protected void logDarkTcpix(final WebView w, final String host) {")
measure = slice_between(BA,
    "            // v1.4.37-beta69 (T3) — THE FIRST-USABLE POINT",
    "            long usableD = -1L;")

HB = f"""# HANDBACK.md — v1.4.37-beta71 (the brain's review channel)

THE LOAD-INDICATOR ROBUSTNESS ROUND (the brain's beta71 brief, MAINTAINER
417c092; the owner's beta70 field log: Bolt 59 s vs Via 30 s, the
"refused to load any sites in dark mode, stuck at a loading spot"
report, the bmd.gov.bd anchor commit=-1 usable=-1 finish=40940 with NO
load-bar line ever — the strand class itself, and the bmd jank nav
fpsAvg=40 fpsMin=29 ftJank=1). THE LOOP LAW governed the whole round:
plan -> produce from the live tree + MAINTAINER + the field log + the
prompt -> review -> re-review -> 3 consecutive clean reviews before any
push/publish; the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 218 / "1.4.37-beta71", read back from inside the
  anonymously-downloaded published APK (aapt2 badging).
- APK 2,675,940 B (the 3,000,000 B law), md5
  0fb69433b46587bc30cfde6cfc125458 — matched across the built APK,
  the staged download/ copy, and BOTH repos' published assets (the
  pipeline's own download-back verify + the anonymous live download).
- SOURCE release id 495779459, RELEASES release id 495779607 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the asset
  name Bolt-v1.4.37-beta71.apk (24 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (API-verified); main UNMOVED (the
  owner's 3db4439 at the tip).
- THE TAG v1.4.37-beta71 at de88658854 = THE WIP P2 HEAD EXACTLY
  (the beta70 doc-rider law CLOSED: the brain's beta71 law choice —
  "tag the P2 head exactly" — honored; the tagged tree IS the P2 tree,
  no doc rider), pushed BEFORE the release creation (the pipeline's
  tag phase; ls-remote verified).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the SEVENTEENTH straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant).
- The chain: 17f2cb92 (CHANGELOG FIRST) + 1cbbba41 (the CHANGELOG
  repair — §6.2, the loop's own catch) + 9100c2ffd8 (P1 the code,
  the compile leg GREEN before the push: BUILD SUCCESSFUL, APK
  2,675,940 B, cert-verified) + de88658854 (P2 the infra) + this
  handback commit.
- The FULL 163-rung ladder ALL GREEN (rung #163 = test_v1492; the
  transcript scripts/v1437b30/ladder_163.txt — the sliced three-chunk
  run, 163 ok lines, 0 failures) + the Robolectric suite 97/0/3
  (scripts/v1437b30/robolectric.txt — WITH the test-results XML counts
  line: the beta70 VERIFY's counts-gap ask closed) + release.sh exit 0
  in ONE invocation (all seven stages stamped: gates smoke build tag
  stage pubsrc pubrel).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1 — THE STRAND HOLE CONFIRMED (the brief's anchored finding, live
before any edit): uxCommitAt stamped ONLY in onPageCommitVisible
(pre-edit L15463) and uxPollBar gated `if (t.uxCommitAt <= 0L) return;`
(L13535) armed only at commit/dark/finish — a SPA/redirect nav where
onPageCommitVisible never fires left the indicator stranded with the
deadline backstop UNREACHABLE (the owner's bmd anchor: commit=-1,
usable=-1, NO load-bar line ever; the 25 s stall watchdog reloads wedged
loads but never completes the indicator). THE SETTLE-TAIL confirmed:
the bar's base = max(commit, uxDarkAt) + the darkInvertNow 2.5 s late
re-probe advancing uxDarkAt to commit+2500 — a dark site's indicator
completed at commit+2900 instead of commit+400 (a DIAGNOSTIC settle
correction waited out). THE SOFTWARE DRAW confirmed: logDarkTcpix
auto-called at L5650 inside the +2500 ms late re-probe — a full
main-thread software draw of the WebView (~4.4 MB ARGB at 720x1544)
per dark late-re-probe with true-color clones. The fix law per the
brief, applied verbatim (the exact-anchor edits ride
scripts/beta71_edits.py, the anti-recycle evidence).

T2 — the E2-trap catch honored: darkEngineE2 stays default OFF
(Prefs/Tab/door code untouched — the diff touches BrowserActivity's
bar/tcpix regions + the version files ONLY; the E2 gates ride the
frozen set green).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1 — the start-anchored poll (uxPollBar, BrowserActivity)

```java
{poll}```

### T1 — the completion + the proving line's kinds (completeLoadBar)

```java
{completion}```

### T1 — the clamped deferral (deferLoadBar; the guards STAY)

```java
{deferral}```

### T1 — THE START-ARM (onPageStarted's per-nav reset, after the
synchronized block, before the supersede emit)

```java
{start_arm}```

### T1 — THE IMMEDIATE-HIDE COMPLETION MARK at the finish door

```java
{finish_door}```

### T1 — THE IMMEDIATE-HIDE COMPLETION MARK at the progress-100 door

```java
{progress_door}```

### T2 — the tcpix hot-path retirement (the call site; the method
STAYS whole for manual diag)

```java
{tcpix}```

### T2 — the method head (manual diag; zero call sites remain)

```java
{tcpix_method_head}```

### THE MEASUREMENT LAYER (byte-identical — the ux-nav usable= stays
UNCLAMPED; the divergence with the bar's clamped usable= is intentional
and honest)

```java
{measure}```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta71.py — RED exit-1-by-design on the
pristine beta70 worktree (the pre-P1 local tree, byte-identical to
417c092e's code): 11 failures — the start-anchor absent, the clamp
absent, the watchdog ternary absent, the start-arm absent, the marks
absent, the tcpix auto-call PRESENT, the version pins 217/beta70. The
transcript rides scripts/v1437b30/red_instant_load_probe.txt; the
tail:

```
  - logDarkTcpix rides ZERO call sites (the definition alone — the method stays whole for manual diag, nothing on any hot path)
  - versionCode 218 / versionName 1.4.37-beta71
```

GREEN on this tree (ALL GREEN; the three sims over the owner's own
field numbers: the bmd strand completes at start+12000 bar=watchdog —
beta70 NEVER completed; the settle tail at commit+1600 vs beta70's
commit+2900; the clean-dark shape byte-identical on both laws).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE BAR (the headline): EVERY nav emits its bar line now — the
  strand class reads `load bar host=bmd.gov.bd bar=watchdog usable=~12000
  finish=-1` (the commit-less backstop's own name; beta70 emitted
  NOTHING on that class); dark force-apply sites read usable= at
  commit+1600 worst case (vs beta70's commit+2900 — 1.3 s back); a
  normal committed page reads bar=usable exactly as beta70.
- THE JANK LEVER: the bmd-class nav (fpsAvg=40 fpsMin=29 ftJank=1)
  should read smooth — the tcpix main-thread software draw no longer
  rides the dark late-re-probe (the prime suspect retired; the
  deciding read: the nav's fps + ftJank on the same site).
- THE ADBLOCK QUESTION (still open, the field ask): the ad-heavy
  sites' `net consult host=dhakatribune/cricinfo blocked= allowed=`
  + `adprobe blocked=N/2 preset=` (blocked>0 on the ad-heavy sites =
  the live-blocking proof; blocked~0 there = the list-state corpse to
  chase in beta72).
- THE E2 DEVICE LEG (optional, still open): Appearance -> the
  device-test row ON -> `dark e2 toggle on=1` + per-host `dark e2
  host= engine=algdark`; images intact, no double-dark, no flash,
  fps>=55; flip OFF after — E1 returns byte-identical.
- THE FROZEN SET unchanged: cricinfo force-hold + flags, TBS,
  dhakatribune thumbs, github native, chess.com native, google
  tcb/tcpix, fps>=55, the Fast truth, the tunnel fastpath, the
  settle/light-settle lines.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **The brain's "No gate pins the auto-call (verified across
   scripts/)" is REFUTED by the ladder itself**: rung #146
   (test_v1475, the beta55 TRUE-COLOR ARM gate) pins
   `logDarkTcpix(w, host);` verbatim at its L141. The retirement
   stands (the round's law — the jank lever); beta71_repoints.py
   re-pointed the pin DATED to the retirement law (the auto-call
   ABSENT; the method + the pixel-read body + the diag line STAY
   whole as the manual diag). Evidence: the ladder's single failure
   at [146/163] before the re-point; the transcript
   scripts/v1437b30/ladder_163.txt. The lesson: "verified across
   scripts/" claims get re-verified by the LADDER RUN, not prose.
2. **THE CHANGELOG-FIRST TRUNCATION (the hands' own corpse, caught
   by the loop's sync review)**: the CHANGELOG-FIRST push (17f2cb92)
   was constructed from an inline content string that carried only
   the header + the new beta71 entry — 8,485 lines of history
   missing. Caught at the local sync (the merge stat read -8,485);
   repaired pre-P1 at 1cbbba41 (the full history restored verbatim +
   the entry inserted: a pure +111-line insertion, diff-verified
   before the push). The truncation was never built, tagged or
   published. THE LESSON (now the standing recipe): multi-hundred-KB
   files push via scripts/gitdata_push.py from DISK (blob -> tree ->
   commit -> ref, force=false) — never hand-constructed inline
   content; that script carried every later push this round (the
   1.2 MB BrowserActivity included).
3. **The probe's own RED-run catches** (the instrument shaped before
   the code): the strand sim's first draft returned 43440 (it modeled
   the deadline with the FINAL finish instead of the ARM-TIME unknown
   — the watchdog posts at start+12000 with finish still unset); the
   Bitmap.createBitmap count pin was refuted by the live file (4
   other sites; the tcpix bitmap is line-split — no contiguous
   match) and replaced with the logDarkTcpix call-site count pin
   (== 1, the definition alone). Both caught by the RED transcript
   before any edit landed.
4. **The javadoc anchor's spacing style** (the `*  ` double-space
   law): the edit script's first javadoc anchor no-matched; the
   skip-if-already-applied logic made the re-run safe; the anchor
   re-cut against the live file's own wrap.
5. **The About displaced-comment slide**: beta69's comment needed
   its [1] -> [2] slot bump beside beta70's [0] -> [1] (the
   convention the diff review caught — beta70's round did the same
   for beta69).
6. **The robolectric-deps recycle corpse** (the standing class): the
   android-all-instrumented jar re-seeded from the aliyun mirror at
   the EXACT 150,646,262 B (+pom); the suite 97/0/3 on the re-run.
7. **The sweep's exclusion list**: test_v1491 + instant_load_probe_
   beta70 REMOVED from the carried-over list (predecessors now — the
   beta70 lesson applied PROACTIVELY; no unpinned gate, the ladder
   proves it) + this round's own files excluded (test_v1492,
   instant_load_probe_beta71, repin_gates_1492).
8. **THE COUNTS LINE closed** (the beta70 VERIFY's named gap): the
   robolectric.txt transcript carries the parsed test-results XML
   counts (97 tests / 0 failures / 3 skipped) — the suite size is
   audit-able from the repo alone now.
9. **THE MAINTAINER SIZE LAW clarification** (for the brain's
   diagnostics queue): the live SIZE POLICY (2026-12-15, MAINTAINER's
   own head) SUPERSEDES the 60 KB cap — "MAINTAINER.md MAY exceed
   60 KB: KEEP the full history" (the file is 515 KB by design); the
   system-prompt-era 60 KB law is stale. No compression performed;
   the diagnostics-round queue item retires.
10. **THE STANDALONE-GATE HANG**: one post-ladder standalone gate run
    (test_v1437f, already green in the ladder) hung >120 s outside
    the pipeline (its jar-fetch leg, the known class) — no state was
    lost; the edit landed on the retry. Recorded so a future session
    reads it as the known class, not a new corpse.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta72 (the brain's call, the field read decides): the adblock
  list-state chase if the ad-heavy tallies read blocked~0 (the
  adprobe + net-consult lines are the deciders); the verdict-gated
  native-dark design AFTER the owner's E2 device read; the deeper E1
  lean-down (the late re-probe event-driven; the verdict round-trip
  cache); the element picker (queued since beta52).
- The diagnostics round (the brain's queue: version-stamp, the
  sweep-docstring chain, the chain-debt doubles, the dual-python
  deps — the MAINTAINER compression + the Robolectric counts line
  are now CLOSED/retired).
- The switch-snap budget + bar-inset cover law stay deferred.
"""

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(HB)
print("HANDBACK.md written (%d B)" % len(HB))

MAINT = """

## THE beta71 HANDS' ROUND RECORD (2026-12-24, zai — THE LOAD-INDICATOR
ROBUSTNESS ROUND delivered; v1.4.37-beta71 vc218 LIVE)

**PUBLISHED**: SOURCE 495779459 + RELEASES 495779607 (prerelease=true
BOTH, the pipeline's own PATCH leg; /latest stays v1.4.36 verified live
on BOTH; main UNMOVED — the owner's 3db4439; THE TAG v1.4.37-beta71 at
de88658854 = THE WIP P2 HEAD EXACTLY (the beta70 doc-rider law CLOSED —
the brain's beta71 law choice honored; the tagged tree IS the P2 tree),
pushed BEFORE the release creation; APK 2,675,940 B under the 3 MB law,
md5 0fb69433b46587bc30cfde6cfc125458 matched on the download-backs AND
the anonymous live downloads on BOTH; cert bcd57eb4...8ae4 keytool-
verified FIRST — the LEGACY store password opened the store the
SEVENTEENTH straight round (the rotated offline file value stays STALE;
the CERT fingerprint is the invariant); vc218/1.4.37-beta71 read back
from inside the anonymously-downloaded published APK; secret_scan CLEAN
at every push + the release body; the FULL 163-rung ladder ALL GREEN
(rung #163 = test_v1492, counted from the run_gates extraction — 162
live before; scripts/v1437b30/ladder_163.txt, the sliced three-chunk
run) + the Robolectric suite 97/0/3 (scripts/v1437b30/robolectric.txt
WITH the XML counts line — the beta70 VERIFY's counts-gap ask closed) +
release.sh exit 0 in ONE invocation (all seven stages stamped). THE
CHAIN: 17f2cb92 (CHANGELOG FIRST) + 1cbbba41 (the CHANGELOG repair —
the loop's own truncation catch, §HANDBACK 6.2) + 9100c2ffd8 (P1 the
code, compile leg GREEN before the push) + de88658854 (P2 the infra) +
the handback commit.

**T1 (THE HEADLINE, DELIVERED)**: the start-anchored watchdog + the
first-usable clamp. THE STRAND HOLE CLOSED: uxPollBar anchors at START
(if (t.uxStartAt <= 0L) return — the hard deadline max((finish|start)
+2.5 s, start+12 s) is ALWAYS reachable, commit or not; a commit-less
SPA/redirect nav completes bar=watchdog — the commit-less backstop
class's own name on the diag line; the bmd anchor (commit=-1, usable=-1,
finish=40940, NO bar line ever) is the proof class); usable completes
ONLY with a commit at base+400; the FIRST-USABLE CLAMP caps the dark
settle at commit+1200 (base = commit>0 ? max(commit, min(dark,
commit+1200)) : start — dark sites' bar completes at commit+1600 worst
case vs beta70's commit+2900, 1.3 s back on every dark force-apply);
THE START-ARM rides onPageStarted's per-nav reset (after the
synchronized block, before the supersede emit); THE IMMEDIATE-HIDE
COMPLETION MARK at both doors (the active tab's own load stamps
pt.uxBarAt beside the GONE — no diag completes after the visual hide;
background-tab hides byte-identical); deferLoadBar clamps identically
(the commit<=0 + active-tab guards STAY). THE MEASUREMENT LAYER stays
byte-identical (the ux-nav usable= keeps the unclamped max(commit,dark)
+400 — the divergence with the bar's clamped usable= is intentional
and honest, pinned in the gate).

**T2 (DELIVERED)**: THE TCPIX HOT-PATH RETIREMENT — the beta55
composited-pixel proof's auto-call (a full main-thread software draw of
the WebView into a ~4.4 MB ARGB bitmap per dark late-re-probe — the bmd
jank nav class) RETIRED with the comment at the old call site; the
method STAYS whole for manual diag; ZERO call sites remain. THE E2-TRAP
CATCH honored: darkEngineE2 default NOT flipped (the whole E2 device-
leg gate set rides the frozen set green).

**THE PROBE + GATES**: instant_load_probe_beta71 (RED exit-1 with 11
failures on the pristine beta70 worktree — the transcript
scripts/v1437b30/red_instant_load_probe.txt / ALL GREEN here: the three
sims over the owner's own field numbers — the bmd strand completes at
start+12000 bar=watchdog where beta70 NEVER completed, the settle tail
at commit+1600 vs beta70's commit+2900, the clean-dark shape identical)
+ test_v1492 rung #163 + repin_gates_1492 (the 217->218 sweep, 172
files, idempotent — the second run repins 0; the About slide; THE ONE
dated re-point family: test_v1491's section-A bar pins re-pointed to
the beta71 shape + the ADDED start-arm pin + section-G's probe
re-pointed to instant_load_probe_beta71 — the beta70 probe RETIRED
behind the beta71 probe) + beta71_repoints (THE ONE drift the ladder
named: test_v1475 rung #146 pinned the tcpix AUTO-CALL verbatim — the
brain's "no gate pins the auto-call" REFUTED by the ladder itself; the
pin re-pointed dated to the retirement law) + the release.sh rung
wiring.

**THE LOOP'S CATCHES** (the paper trail, HANDBACK §6): the truncated
CHANGELOG-FIRST push (my own construction error — repaired at 1cbbba41
before anything was built/tagged/published; the gitdata_push.py from-
disk recipe born from it); the test_v1475 auto-call-pin refutation; the
probe's arm-time-deadline + Bitmap-count pin bugs (caught by the RED
run itself); the javadoc spacing anchor; the About comment slide; the
robolectric-deps re-seed at the exact 150,646,262 B; the sweep's
proactive predecessor un-exclusions; the Robolectric counts line
closed. THE MAINTAINER SIZE LAW CLARIFIED for the brain's queue: the
2026-12-15 SIZE POLICY supersedes the 60 KB cap — MAINTAINER stays
uncapped BY DESIGN.

**NEXT FIELD READ**: 'load bar host= bar=usable|timeout|watchdog
usable= finish=' (the strand hole closed — every nav emits its bar
line now; the bmd class reads bar=watchdog; dark sites read usable
<=commit+1600); the ad-heavy sites' 'net consult blocked= allowed=' +
'adprobe blocked=N/2 preset=' (the adblock question's deciders); the
optional E2 ten-minute device read ('dark e2 toggle on=1' + per-host
engine=algdark; images intact, no double-dark, no flash, fps>=55);
fps>=55 + ftJank on the bmd-class nav (the tcpix retirement's proof).
**ROADMAP**: beta72 = the field read decides (the adblock list-state
chase if blocked~0 on the ad-heavy sites; the verdict-gated native-
dark design AFTER the E2 device read; the element picker); the
diagnostics round unchanged (version-stamp + the sweep-docstring
chain + the chain-debt doubles + the dual-python deps — the
MAINTAINER compression + the Robolectric counts line now closed).
"""

with open(os.path.join(ROOT, "MAINTAINER.md"), "a", encoding="utf8") as f:
    f.write(MAINT)
print("MAINTAINER hands' record appended (%d B)" % len(MAINT))
