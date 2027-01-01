#!/usr/bin/env python3
"""build_handback_beta74.py — compose HANDBACK.md for the v1.4.37-beta74
round with the verbatim code ANCHOR-SLICED from the live files (the
beta50 law: hand-typed code sections retired; the review channel
carries readable code extracted from the tree itself)."""
import io

BA = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
          encoding="utf8").read()
TAB = open("app/src/main/java/com/bolt/browser/core/Tab.java",
           encoding="utf8").read()


def slice_between(src, start, end, include_end=False):
    i = src.find(start)
    assert i >= 0, "anchor missing: %r" % start[:60]
    j = src.find(end, i + len(start))
    assert j >= 0, "end anchor missing: %r" % end[:60]
    return src[i:j + (len(end) if include_end else 0)]


def dedent_indent(block, first_strip=True):
    # keep as-is (the slices already carry their file indentation)
    return block


# ---- the repair method (javadoc + body) ----
repair = slice_between(
    BA,
    "    /** v1.4.37-beta74 (T1) — THE KEYBOARD-OPEN CLICK GUARD",
    "        } catch (Throwable ignored) {}\n    }\n",
    include_end=True)
# trim to the method end (the first close after el.click eval)
repair = repair[:repair.find("    private void touchDropCheck") ] if \
    "    private void touchDropCheck" in repair else repair

# ---- the repair arm ----
arm = slice_between(
    BA,
    "            final long myDown = tdropAt;\n            ui.postDelayed(() -> touchDropCheck(myDown), 800L);",
    "            ui.postDelayed(() -> touchDropRepair(myDown), 450L);",
    include_end=True)

# ---- the DOWN read block (the __boltTD anchor) ----
down = slice_between(
    BA,
    "            final long myDown = tdropAt;\n            final WebView dw = at.web;",
    "            } catch (Throwable ignored) {}\n            });",
    include_end=False)

# ---- noteNetTally ----
tally = slice_between(
    BA,
    "    /** count one verdict for THIS VIEW's tab's tally (IO thread safe",
    "                if (t.netTailRing.size() > 128) t.netTailRing.pollFirst();\n            }\n        } catch (Throwable ignored) {}\n    }",
    include_end=True)

# ---- the block call site ----
blockcall = slice_between(
    BA,
    "                    // v1.4.37-beta66 — the tally counts the verdict class",
    "                            request.isForMainFrame());",
    include_end=True)

# ---- the reset ----
reset = slice_between(
    BA,
    "                        rst.netIntercepts = 0;\n                        rst.netMain = 0;",
    "                        rst.netTailRing.clear();",
    include_end=True)

# ---- the watcher's breakdown emit ----
tail = slice_between(
    BA,
    '                        + " tailReq=" + Math.max(0, ni - t.uxTailBase));',
    "                } catch (Throwable ignored) {}\n            } else {",
    include_end=True)

# ---- the Tab field ----
tabfield = slice_between(
    TAB,
    "    // v1.4.37-beta74 (T2) — THE TAIL-REQUEST BREAKDOWN's own ring:",
    "            new java.util.ArrayDeque<>();",
    include_end=True)

out = io.StringIO()
w = out.write

w("""# HANDBACK.md — v1.4.37-beta74 (the brain's review channel)

THE KEYBOARD-OPEN CLICK FIX + THE TAIL-REQUEST BREAKDOWN ROUND (the
brain's beta74 brief, MAINTAINER 1828442; the owner's beta73
head-to-head: Bolt 12.55 / 9.47 / 17.37 s vs Via 10.68 / 6.80 / 14.17
— Via wins every site; the beta73 ux-phases line proves FIRST PAINT
COMPETITIVE (commitToPaint 5-51 ms), the gap is the TAIL
(paintToFinish 1.4-5.3 s + adTailSettle 1.4-3.5 s, tailReq up to 107);
the beta73 click-registration diagnostic ANCHORED the touch drop:
'touch drop host=qwen.ai kb=1 load=done renderer=idle clickable=1
fling=0 pon=1 downToClick=-1' — the keyboard-open tap->click
synthesis failure. THE LOOP LAW governed the whole round: plan ->
produce from the live tree + MAINTAINER + HANDBACK + the field log +
the prompt -> review -> re-review -> 3 consecutive clean reviews
before every push and the publish; the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 221 / "1.4.37-beta74", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='221' versionName='1.4.37-beta74').
- APK 2,694,756 B (the 3,000,000 B law), md5
  93cf98e55936a5c0ac1f596aad06e148 — matched across the built APK,
  the staged download/ copy, BOTH repos' published assets AND the
  anonymous live download (the pipeline's own download-back verify +
  the anonymous re-download).
- SOURCE release id 496523048, RELEASES release id 496523194 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the asset
  name Bolt-v1.4.37-beta74.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (the pipeline's own beta-aware
  verification leg); main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta74 at the wip P2 head 3b3e5d6b exactly
  (code-tree-identical — no doc riders after P2), pushed BEFORE the
  release creation (the stage stamps: gates smoke build tag stage
  pubsrc pubrel — the tag leg precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the TWENTIETH straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant).
- The chain: bf907188 (CHANGELOG FIRST) + 8ecf2552 (P1 the code, the
  compile leg GREEN before the push: BUILD SUCCESSFUL, APK 2,694,756 B,
  cert-verified on the built APK; the exact-anchor edits ride
  scripts/beta74_edits.py, the anti-recycle evidence) + 3b3e5d6b (P2
  the infra) + this handback commit.
- The FULL 166-rung ladder ALL GREEN (rung #166 = test_v1495, counted
  from the run_gates extraction — 165 live before; the transcript
  scripts/v1437b33/ladder_166.txt: 166 rungs, 166 PASS, 0 FAIL, the
  sliced three-chunk run) + the Robolectric suite 98/0/3
  (scripts/v1437b33/robolectric.txt WITH the test-results XML counts
  line — the beta73 baseline held; the round added NO Robolectric test:
  the repair + the breakdown are probe-instrumented) + release.sh exit
  0 in ONE natural invocation (all seven stages stamped).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (verified BEFORE any edit): the beta73 diagnostic's
anchored line decodes exactly as the brief read it — touchDropCheck
L4389-4425's ladder: clickable=1 (the hit-test gate passed: the tap
hit the a/button/role/onclick/input/select/textarea/label family),
pon=1 (the pointerup/touchend counter incremented: the input ARRIVED
at the page — NOT a dispatch drop), kb=1 (keyboardLikelyOpen at the
DOWN), downToClick=-1 (no DOM click fired in the ~800 ms window) —
the input arrives but the click never synthesizes while the IME is
open. The brief's candidate #1 (defer the IME-hide resize) was
INVESTIGATED against the live tree and REFUTED (§6.1): the activity
is windowSoftInputMode=adjustResize — the system's own window resize
on IME-hide is not deferrable from the app side; Bolt's OWN padding
contribution already rides the beta36 MID-IME HOLD (verified live: the
kbBarHidden release converges to the pre-IME values — applyContent-
Insets' curT==tp && curB==bp early-return fires, NO Bolt-side resize
in the common path). The implemented fix is the brief's own candidate
#2: anchor the synthesized click to the DOWN hit-test target.

T2's ground truth: no per-consult breakdown existed — the beta73
watcher counted consults (tailReq) but never named them; the verdict
sites all rode noteNetTally (the ONE chokepoint — the ring rides it
with no new call arms).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1a — THE DOWN-TARGET ANCHOR (the DOWN read stores __boltTD)

```java
""")
w(down)
w("```\n\n### T1b — THE REPAIR ARM (the tap-shape UP gates both legs)\n\n```java\n")
w(arm)
w("```\n\n### T1c — THE KEYBOARD-OPEN CLICK GUARD (the anchored repair)\n\n```java\n")
w(repair)
w("```\n\n### T2a — THE TAIL RING CHOKEPOINT (noteNetTally)\n\n```java\n")
w(tally)
w("```\n\n### T2b — ONE OF THE SIX VERDICT CALL SITES (the block leg)\n\n```java\n")
w(blockcall)
w("```\n\n### T2c — THE RING'S PER-NAV RESET\n\n```java\n")
w(reset)
w("```\n\n### T2d — THE SETTLE WATCHER'S BREAKDOWN EMIT\n\n```java\n")
w(tail)
w("```\n\n### T2e — THE TAB FIELD\n\n```java\n")
w(tabfield)
w("""
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta74.py — RED exit-1-by-design on the
pristine beta73 worktree (the tag v1.4.37-beta73 = b29a4759 via `git
worktree add`): **20 failures** — no repair leg, no __boltTD anchor,
no repair expression, no Java gates, no proof line, no tail ring, no
breakdown line, the version pins 220/beta73, the wiring absent. The
transcript rides scripts/v1437b33/red_instant_load_probe.txt (the
tail: the version-pin failures + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins + node --check on the
assembled repair expression (the standing beta48 syntax law) + THE
REPAIR POLICY SIM (node, the REAL extracted counter + the mock DOM
whose elementFromPoint+closest resolves the clickable el with
isConnected + click()): the anchored tap's input arrives (pon+2, no
native click) -> the repair fires el.click() on the DOWN target ->
__boltClickN increments -> the ~800 ms check reads it -> clean SILENT
(the drop line stops for the covered class); the element-gone repair
declines ('0' — the drop line stays its channel); a click that landed
first declines ('c' — NO double); the pon=0 dispatch drop declines
('p'); THE BETA73-POLICY SIM (the repair leg absent) reads clickN ==
baseline at the check -> the drop line fires — the RED outcome the
instrument discriminates on; + the aggregation sim (the top-2 groups +
the blocked/allowed counts + the slowest holder + the pre-finish
filter + the no-consults emit gate).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE KEYBOARD-OPEN TAP TEST (field ask #1): open the keyboard on a
  page (type in the page's own search field), tap a link/button — it
  clicks FIRST TRY now. The deciding lines: `touch repair kb-click
  host=<base> downToClick=<ms>` (the fix's own proof — the anchored
  drop detected + the click delivered on the DOWN target at the ms
  named); the `touch drop ... clickable=1 pon=1 downToClick=-1` line
  STOPS for the covered class (a surviving line + no repair line =
  the element-left-the-document class — an SPA re-render between the
  tap and the repair, the named next-corpse channel); a normal clean
  tap stays SILENT.
- THE HEAD-TO-HEAD STOPWATCH (field ask #2): dhakatribune/yt/cricinfo
  vs Via. The deciding line: `ux tail host=<base> top=<host:type:
  verdict xN>[;<entry2>] blocked=<n> allowed=<n> slowest=<host> <ms>`
  — the ad-initiator chain BY NAME (blockable — the beta75 lever)
  vs the page's own lazy resources (the careful trade); the slowest
  holder names which host held the tail open longest past the finish.
  The `ux phases host= commitToPaint= paintToFinish= adTailSettle=
  tailReq=` line rides unchanged (the code phases vs the network
  variance).
- The frozen set reads unchanged: `dark e2 host= engine=algdark`
  per nav, the E2 default, the load-bar lines, `filters ready ...`,
  fpsAvg>=55.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE REFUTED CANDIDATE #1 (defer the IME-hide resize) — the
   round's material disagreement, evidence on the record**: the
   brief's first candidate is NOT implementable app-side — the
   activity is adjustResize (the system's own window resize on
   IME-hide cannot be deferred from the app), Bolt's OWN padding
   contribution already rides the beta36 mid-IME hold (verified live:
   the kbBarHidden release converges to the pre-IME values — the
   padding early-return fires, no Bolt-side resize in the common
   path), and flipping windowSoftInputMode mid-gesture (the runtime
   adjustNothing dodge) is the beta36 IME-corpse class — refused.
   The shipped fix is the brief's own candidate #2 (anchor the
   synthesized click to the DOWN hit-test target), armed as the
   ~450 ms repair.
2. **THE REPAIR TIMING (~450 ms, not the 800 ms check)**: the brief
   demanded the click "MUST synthesize on the DOWN target" without a
   moment; arming the repair at ~450 ms post-DOWN (the tap-shape UP
   confirmed the tap; the native synthesis — when it works — lands
   within a frame or two of the UP, so a click that has not landed by
   ~450 ms is dead for the anchored class) means the counter read at
   the ~800 ms check goes clean-SILENT — meeting the brief's own
   "the drop line stops on keyboard-open clickable taps" criterion. A
   repair at the 800 ms check itself would have logged the drop line
   beside the repair — the criterion unmet. The named trade: a native
   click arriving AFTER the repair would double the click — bounded
   by the anchored class's observed behavior (the beta73 log: every
   anchored read was downToClick=-1 with ZERO late lines in the
   class).
3. **THE TOP-2 EXTENSION**: the brief's line named a single top entry;
   the emit carries the top-2 groups (one host rarely names a chain —
   the brief's own "names the ad-initiator chain" ask). Additive; the
   field label unchanged.
4. **THE SLOWEST PROXY**: the renderer-side fetch durations are not
   visible to the interceptor — slowest= carries the
   latest-arriving consult's delay past the finish (the honest
   measurable proxy; the host that held the tail open longest), named
   in the code's own comment.
5. **The loop's catches (the paper trail)**:
   (a) beta74_edits.py's first draft died at its own Python syntax
       error (an unclosed triple-quote in the DOWN-read edit) AND its
       first anchor mis-read the comment style (` * ` javadoc vs the
       file's `//` lines — the anchor count asserted 0 and refused to
       land the edit: the assert-first edit script catching its own
       author, the standing pattern).
   (b) THE v1488 RE-POINT CORPSE (the ladder's own catch): my first
       dated re-point of the adult-leg pin dropped the contiguous arm
       and re-anchored the split window on the FIRST isAdultHost —
       which is the shouldOverrideUrlLoading site, NOT the
       interceptor's (BA.split('isAdultHost')[1] stops before the
       interceptor's own adult block). Repaired to the contiguous
       4-arg form + the [2] window re-anchored on the interceptor's
       own isAdultHost; the correction recorded in
       scripts/beta74_repoints.py itself.
   (c) The first compile died at the recycled sandbox's stale
       .gradle-home transforms metadata (the beta43 law paid again:
       rm caches/8.9/transforms + workerMain, they re-seed).
   (d) The probe's refutation pin first hunted the CHANGELOG's
       wrapped phrase (it wraps across lines — the contiguous needle
       could never match); re-cut to line-safe fragments.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta75 (the brain's call, the field read decides): THE TAIL PERF FIX
  from the breakdown's data (block the ad-initiator chain earlier /
  the careful lazy-resource trade — NO blind blocking change, the b64
  Fast-truth lesson); the BATCH-SELECTION UX (the owner's standing
  ask: downloads multi-select, the settings darkening/desktop
  per-site batch); the element picker; the diagnostics round
  (version-stamp + the sweep-docstring chain + the chain-debt
  doubles + the dual-python deps).
- THE E2-era watch items (carried): the wrong-verdict heal question on
  a fresh host; the repair's double-click residue class (a native
  click surviving past 450 ms — the field log's late lines would
  name it).
""")
open("HANDBACK.md", "w", encoding="utf8").write(out.getvalue())
print("HANDBACK.md written: %d bytes" % len(out.getvalue()))
