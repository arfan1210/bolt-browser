#!/usr/bin/env python3
"""build_handback_beta70.py — anchor-slice the live code into the
beta70 HANDBACK (the beta50 law: every verbatim section is EXTRACTED
from the live file; hand-typed code sections retired)."""
import os

ROOT = "/home/z/my-project/bolt-browser/"


def slice_between(src, start, end, shift=0):
    i = src.index(start)
    j = src.index(end, i + len(start))
    return src[i:j + shift]


def cut(src, start, lines):
    i = src.index(start)
    ls = src[i:].split("\n")
    return "\n".join(ls[:lines + 1])


BA = open(ROOT + "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
          encoding="utf8").read()
TAB = open(ROOT + "app/src/main/java/com/bolt/browser/core/Tab.java",
           encoding="utf8").read()
FE = open(ROOT + "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java",
          encoding="utf8").read()
PR = open(ROOT + "app/src/main/java/com/bolt/browser/util/Prefs.java",
          encoding="utf8").read()
AP = open(ROOT + "app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java",
          encoding="utf8").read()
RED = open(ROOT + "scripts/v1437b29/red_instant_load_probe.txt",
           encoding="utf8").read()
GREEN = open("/tmp/green_tail.txt", encoding="utf8").read()

# ---- the verbatim slices
bar_methods = cut(BA, "    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR POLL:", 116)
prog100 = cut(BA, "            if (newProgress >= 100) {", 32)
fin_head = cut(BA, "        public void onPageFinished(WebView view, String url) {", 19)
e2_gate = cut(BA, "            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG'S COMMIT DOOR", 34)
seed_gate = cut(BA, "            // v1.4.37-beta70 (T3) — the E2 stand-down at the payload's", 13)
sweep_e2 = cut(BA, "                        if (prefs.darkEngineE2()) {", 21)
applywebdark_e2 = cut(TAB, "            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG (the dark-engine", 33)
verdict_helper = cut(TAB, "    /** v1.4.37-beta70 (T3) — the E2 gate's verdict read:", 21)
adprobe = cut(FE, "            // v1.4.37-beta70 (T2) — THE AD-PROBE", 22)
prefs_e2 = cut(PR, "    /** v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE", 18)
app_row = cut(AP, "        // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE", 32)

red_lines = "\n".join(RED.strip().split("\n")[-6:])

HB = f"""# HANDBACK.md — v1.4.37-beta70 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta70 brief CARRIED BY THE ROUND
PROMPT itself — the brain sandbox was down; recorded in MAINTAINER as
the brain's beta70 entry per the round's instruction. The owner's
09:48 beta69 field log: the consult fix CONFIRMED working (net consult
allowed=29/43/81 now counts; the IO-thread exception dead; the owner
tested adblock OFF so blocking wasn't exercised), ux nav reads usable
~1-3 s but finish 2-7.5 s (z.ai 6155, accounts.google 7552), Via's
"instant" = its indicator completes at first paint; vc217). THE LOOP
LAW (the owner's standing directive, MAINTAINER 9b5b3a4) governed the
whole round: plan first (T1+T2+T3, produced from the live tree +
MAINTAINER + the owner's field log + the prompt), then produce, then
review cycles to 3 consecutive clean passes before any push/publish —
the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 217 / "1.4.37-beta70", read back from inside the
  anonymously-downloaded published APK (aapt2 badging).
- APK 2,675,080 B (the 3,000,000 B law), md5
  c2f8be9c26673a082be74eba58bb6dcd — matched across the built APK,
  the staged download/ copy, and BOTH repos' published assets (the
  pipeline's own download-back verify + the anonymous live download).
- SOURCE release id 495663900, RELEASES release id 495664026 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the name
  "Bolt 1.4.37-beta70" (18 chars — the 256-char law), body 8,008
  chars (the CHANGELOG section).
- /latest stays v1.4.36 on BOTH (the pipeline's own beta-law check);
  main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta70 at fb79b033 (the wip head at release time —
  the MAINTAINER brain-entry commit riding above the P2 head f993634e;
  pushed BEFORE the release creation).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (the pinned key; keytool-verified FIRST — the LEGACY store password
  opened the store, the SIXTEENTH straight round; the rotated offline
  file value stays STALE; the CERT fingerprint is the invariant).
- The chain: 0e2f7783 (CHANGELOG FIRST) + 4ed088a2 (P1 the code, the
  compile leg GREEN before the push) + f993634e (P2 the infra) +
  fb79b033 (the MAINTAINER brain entry) + this handback commit.
- The FULL 162-rung ladder ALL GREEN (rung #162 = test_v1491; the
  transcript scripts/v1437b29/ladder_162.txt) + the Robolectric suite
  97/0/3 (scripts/v1437b29/robolectric.txt) + release.sh exit 0
  end-to-end through one recycle-class corpse (the single-branch
  clone's missing local main ref — the beta40 lesson paid again; the
  stage-stamp resume completed the publish).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1 — CONFIRMED WHERE THE INDICATOR CURRENTLY COMPLETED (the brief's
standing question, answered before any edit): onProgressChanged at
newProgress>=100 hid vProgress AND onPageFinished hid vProgress +
retired the Volt sparkline (setCapsuleProgress(100)) — the
ALL-RESOURCES instant. The page is visually usable at max(commit,
last-dark-settled) + a short stability window — the exact clock the
beta69 usable= field already computes (z.ai usable ~2.5 s vs finish
6.2 s; dhakatribune 1.7 vs 15.5). THE FIX: the bar completes at
USABLE (the Via-instant lever), the finish callbacks byte-untouched.

T2 — the beta69 consult fix made the engine's verdicts REACH the
tally; the live proof the field log lacked rides every filters-ready:
the two classic ad hosts probed through the LIVE engine (pure local
verdicts — no network, no page context).

T3 — the beta67 E2 lab verdict (the desktop chromium CANNOT engage
WebContentsForceDark — Android-WebView-only in the modern tree) means
the device is the only honest proof. THE SHIP: the GATED device-leg
toggle (never blind — the beta67 record honored BY the gate).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1 — the poll + the completion + the deferral (BrowserActivity)

```java
{bar_methods}
```

### T1 — the progress-100 door (the frozen full-width strip = the subtle cue)

```java
{prog100}
```

### T1 — the finish boundary (the deferral holds; every finish law rides)

```java
{fin_head}
```

### T3 — the commit door's E2 stand-down gate (runWebDarkPass)

```java
{e2_gate}
```

### T3 — the doc-start dark riders gated out (buildCosmeticPayload)

```java
{seed_gate}
```

### T3 — the sweep's e2 branch

```java
{sweep_e2}
```

### T3 — Tab.applyWebDark's allowed-bit law + the verdict read

```java
{applywebdark_e2}
```

```java
{verdict_helper}
```

### T2 — the ad-probe (FilterEngine, at every filters-ready)

```java
{adprobe}
```

### T3 — the debug pref + the Appearance row

```java
{prefs_e2}
```

```java
{app_row}
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta70.py — RED exit-1-by-design on the
pristine beta69 tree (git worktree at 329aa496): 22 failures (the
no-deferral bar policy — the hide at progress-100/finish; no
ad-probe; no E2 gates). The transcript rides
scripts/v1437b29/red_instant_load_probe.txt; the tail:

```
{red_lines}
```

GREEN on this tree:

```
{GREEN}
```

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE BAR (the headline): on z.ai/dhakatribune-class pages the bar
  completes at the usable point while the resources tail loads on —
  the log reads `load bar host=<base> bar=usable usable=<ms>
  finish=<ms|-1>` (finish=-1 = the tail still loading at completion —
  the honest state; the win reads directly: usable ~1.7-2.9 s vs
  finish 6.2-15.5 s on the owner's own numbers). A frozen full-width
  strip + the X/stop button carry the subtle still-loading cue.
  The stopwatch should now FEEL instant against Via's indicator.
- THE AD-PROBE: `adprobe blocked=N/2 preset=<tier>` at every
  filters-ready — with adblock ON it must read blocked>0 (2/2 when
  the full parse lands; the light stage honestly reads its subset).
  0/2 names a list-state corpse on the spot. With ads blocked the
  ad-heavy finish collapses — the fair stopwatch rides the
  adblock-ON re-test the owner is running.
- THE E2 DEVICE LEG (ten-minute read): Appearance -> "Native dark
  engine (device test)" ON -> `dark e2 toggle on=1` + per-host
  `dark e2 host=<host> engine=algdark` (once per host per session) —
  then READ: images intact, no double-dark, no flash, fps>=55 on the
  usual 2-3 sites (z.ai + a news site + a native-dark site like
  github: its learned native-dark verdict keeps allowed(false) — its
  own dark, the no-double-dark guard). Flip OFF after — E1 returns
  byte-identical. The E2-era verdicts never poison E1 (no verdict
  writes under the native paint).
- THE FROZEN SET unchanged: cricinfo force-hold + flags, TBS,
  dhakatribune thumbs, github native, chess.com native, google
  tcb/tcpix, fps>=55, the Fast truth, the tunnel fastpath.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **The probe's deadline transcription was UNFAITHFUL to the live
   formula** (the loop's pass-1 catch, pre-push): the first sim
   capped the late-dark tail at finish+2.5 s only, missing the
   start+12 s leg of max(finish+2500, start+12000) — the late-tail
   fixture asserted 4500 where the live code completes at 9400
   (usable) and only a pathological 12.5 s tail reads bar=timeout.
   Fixed with the faithful formula + a second fixture (way_late)
   pinning the timeout leg by name.
2. **test_v1490's exclusion carried over from its own round's sweep**
   (the loop's catch): the cloned repin_gates_1491 excluded
   test_v1490 (it was beta69's OWN file then — it is a PREDECESSOR
   now). The sweep ran with the exclusion; the ladder caught
   test_v1490 unpinned; the exclusion died, the sweep re-ran, both
   gates green.
3. **The v1461 window re-point's first cut duplicated a continuation
   line** (my own wound, caught by the ladder's syntax error):
   beta70_repoints inserted `     "question, one truth)")` twice —
   the dup died, the re-point script carries the fix for the record.
4. **efficiency_probe_beta67's own E2 pin** (the v1488 twin — the
   ladder caught it): the probe pinned the swap-not-shipped record;
   re-pointed to the GATED law (same dated re-point as v1488/test_v1490).
5. **THE DISAGREEMENT WITH THE BRIEF (minor, kept on the record)**:
   the brief's T3 named "z.ai usable 5.4 s" — the owner's 09:48 log
   reads z.ai ux finish=6155 with usable ~1-3 s class; the round rode
   the field-log numbers (the sim's fixtures carry z.ai commit 900 /
   dark 2500 / finish 6155 → the bar at 2900). No mechanism
   disagreement — the number's era differed.
6. **THE env corpse, paid again** (the recycle class): the
   single-branch clone carried no local main ref — the release's
   designed main-no-op push died at "src refspec main does not match
   any" (the beta40 lesson, the 4th recycle class paid this round);
   `git fetch origin main:main` + the stage-stamp resume completed
   the publish end-to-end. Recorded so the next recycle expects it.
7. **The frozen sweep docstring chain grows** (the standing debt —
   the beta59-era wart: the version-chain prose labels accumulate the
   sweep's 1-line cosmetic replace; the assertions untouched, the
   162-rung ladder green is the proof). Named each round; the cleanup
   rides the standing diagnostics round.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta71 (the brain's call, read the field log first): if the
  instant-load read is GREEN and the adblock-ON stopwatch closed, the
  E2 DEVICE READ decides the dark-engine question — clean -> E2
  becomes the engine (the verdict-gated promotion round); residue ->
  the filter engine stays and the named corpse gets its own round.
- The element picker (queued since beta52's roadmap slides).
- The diagnostics round (version-stamp + the MAINTAINER compression +
  the sweep-docstring cleanup + the chain-debt doubles) unchanged.
- The switch-snap budget + bar-inset cover law stay deferred.
"""
open(ROOT + "HANDBACK.md", "w", encoding="utf8").write(HB)
print("HANDBACK.md written,", len(HB), "chars")
