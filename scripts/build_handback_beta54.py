#!/usr/bin/env python3
"""build_handback_beta54.py — assembles HANDBACK.md for the beta54 round.
THE LAW (the beta49 garble class): every verbatim code section is
EXTRACTED FROM THE LIVE FILE by anchor slicing — no hand-typed code."""
import sys

MH = open("app/src/main/java/com/bolt/browser/media/MediaHook.java",
          encoding="utf8").read()
B52P = open("scripts/dark_svg_probe_beta52.py", encoding="utf8").read()
B53P = open("scripts/dark_svg_probe_beta53.py", encoding="utf8").read()
V1452 = open("scripts/test_v1452.py", encoding="utf8").read()
RED = open("/tmp/red_beta54.txt").read()
GREEN = open("/tmp/green_beta54.txt").read()
B53G = open("/tmp/b53_green.txt").read()
B52G = open("/tmp/b52_green.txt").read()
B51G = open("/tmp/b51_green.txt").read()
B50G = open("/tmp/b50_green.txt").read()
B49G = open("/tmp/b49_green.txt").read()


def region(text, start_anchor, end_anchor, include_end=True):
    i = text.find(start_anchor)
    if i < 0:
        raise SystemExit("start anchor missing: " + start_anchor[:60])
    j = text.find(end_anchor, i + len(start_anchor))
    if j < 0:
        raise SystemExit("end anchor missing: " + end_anchor[:60])
    return text[i:j + (len(end_anchor) if include_end else 0)]


# ---- section 3 regions, extracted from the live files ----
r_leg1 = region(MH, "                // v1.4.37-beta54 — THE UNIVERSAL VIVID-CHILD VETO (the",
                '+ "return g1;}"')
r_leg23 = region(MH, "                // v1.4.37-beta54 (leg 2) — the same universal veto on",
                 '+ "return g3a&&g3b;}"')
r_rescue = region(MH, "                // v1.4.37-beta54 — THE RESCUE-DOOR VETO (the hands'",
                  '+ "return rdt;}catch(e){return false}}"')
r_b53case6 = region(B53P, "// ---------------- CASE 6a: the OTHER-door rider (v1.4.37-beta54 re-point",
                    "!(w.__boltAU || []).length);\n}")
r_b53case0g = region(B53P, '    ("case 0g: the rescue parity still rides the child-paint read (v1.4.37-beta54 re-point',
                    '[:2400]),')
r_b52case6 = region(B52P, "// ---------------- CASE 6: THE VIVID-RIDE WATCHDOG (v1.4.37-beta53 re-point",
                    "!(w.__boltVR || []).length);\n}")
r_v1452 = region(V1452, 'need("var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400]',
                'the same truth")')

H = """# HANDBACK.md — v1.4.37-beta54 (the brain's review channel)

ONE COHERENT BUG (the brain's beta54 brief, MAINTAINER 8e7df56 — the
docs-only commit the brain pushed after the beta53 handback; the owner's
12-19 17:22 beta53 log: YouTube STILL purple + IMDb yellow now off
too — the log read vr=1 + vividride=svg|inline|sg|#D93025 while the
preserved list carried IMG|dsvg|pr|#EA4335, so the beta53 widening
fixed the root-none child door and the INLINE svg rode a DIFFERENT
door). The fix is ONE law — the vivid-child veto made UNIVERSAL: a
root-paint leg that would ride now consults childVividHex first, at
every door (monoOf's three legs + the rescue's root-paint half — the
hands' addition to the brief's wiring list, measured RED first). No
regression may touch beta41-53 (the frozen set below). Inversion speed
and the element-picker stay QUEUED (beta55/beta56 — the roadmap, not
this round); the version-stamp fix rides a diagnostics round. Blur
DROPPED (owner).

## (1) VERSION / IDs

- versionName: **1.4.37-beta54** — versionCode: **201**
- Release tag `v1.4.37-beta54` at commit **1cfc6aa** (the P2b tip); the
  round's chain 5b8f4fc (P1 — the universal vivid-child veto: the three
  root-paint legs + the rescue-door veto + the beta54 probe + the dated
  re-points: the beta52 + beta53 probes' case-6 other-door riders + their
  darkSvgEl window statics + their docstring notes) -> 6fef507 (P2 —
  test_v1474 the rung #115 + repin_gates_1474 (145 files, idempotence
  verified — the second run repins 0) + the release.sh rung #115 + the
  version pins + the About entry + the CHANGELOG section) -> 1cfc6aa
  (P2b — the ladder's own catch: four standing gates' darkSvgEl window
  pins (v1452/v1471/v1472/v1473) stopped seeing the cdk parity line
  when the beta54 rescue note landed between the function head and it;
  re-pointed to 2400 with dated notes, zero semantic change; the beta51
  P2b precedent).
- LIVE on BOTH: SOURCE id **489078292**, RELEASES id **489078410**,
  prerelease=true on BOTH (the beta law); APK **2,645,584 B** md5
  **fff4d26a75ba1f24184c34a6defc487e**; anonymous download-back verified
  byte-identical on BOTH (the live-asset md5 match); cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938
  ae4** (apksigner-verified BEFORE publish and re-verified on the
  published artifact; the store opened with the LEGACY password,
  keytool-verified FIRST — the rotated file value stays STALE, the
  beta52/53 verdict unchanged); /latest keeps **v1.4.36** on BOTH
  (re-verified after the publish via the live API checks: both /latest
  endpoints printed v1.4.36); main UNMOVED at **f60b4f0** (the local
  main ref fetched at the stable lineage for the release's no-op main
  push — the beta47 law); release.sh exited 0 end-to-end through one
  stage-stamp resume (gates -> smoke -> build -> tag -> stage -> pubsrc
  -> pubrel -> live verify); versionCode 201 / versionName
  1.4.37-beta54 read back from INSIDE the published APK (aapt2
  badging).
- Gates: the full ladder green (test_v1474 is rung #115; the local
  full-set run measured 0 failures across every gate script release.sh
  invokes) + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (CanvasPairTest's three, read from the run's own result XMLs — the
  baseline exact).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The round's first law: verify before editing. Verified, with evidence:

- THE ROOT-PAINT LEGS (the brief's §2 wiring, confirmed VERBATIM on the
  live tree): monoOf's SVG branch read `if(f&&!s){var g1=gray(f); ...}`
  / `if(!f&&s){var g2=gray(s); ...}` / `var g3a=gray(f);var g3b=gray(s);
  ...` — all three legs decide on gray(ROOT paint) alone and mark sg;
  ONLY the root-none leg (`if(!f&&!s){var cdk=childPaintDark(el); ...}`)
  consults child paints. A gray/dark ROOT fill with a vivid red child
  rode via the root-fill leg — childPaintDark NEVER called.
- THE BETA53 LOG (the brain's record, quoted in the brief): vr=1 +
  vividride=svg|inline|sg|#D93025 with preserved=IMG|dsvg|pr|#EA4335 —
  the ride MARK carried the vivid hex (the watchdog's mark half), the
  vividride sample named it, and the inline favicon still rode while
  the IMG-data half preserved — exactly the two-door split the root
  diagnosis predicts.
- THE PREDICTION: the beta53 handback §5 pinned it — "A NONZERO vr now
  names an OTHER-door corpse (a root-paint-door ride carrying a vivid
  child within 32 painted children — the verdict never consults that
  door)" — and the beta53 probe's case 6a asserted the rider as a
  GREEN case on that tree. The owner's beta53 log confirmed it on
  device.
- THE HANDS' ADDITION (the brief's wiring list named only monoOf —
  this door is mine, with evidence): darkSvgEl — the RESCUE pass's svg
  read — carries the SAME hole on its root-paint half (`(f!==null&&
  f<0.2)||(s!==null&&s<0.2)`, no child consult). Without the rescue
  veto, a svg the walk preserves through the universal veto gets
  RE-RIDDEN by rescuePass at its sweep. The beta54 probe's case 1e
  measured the class RED on the pristine beta53 tree FIRST: a
  saturated-dark root (spread>64 — the walk gv-preserves) with a vivid
  child got rescue-inverted over the child (cnt.rescue=1).
- NO CORRECTION to the brief: the root, the fix law (the universal
  veto + the cp preserve), and the perf bound (childVividHex only at
  ride decisions, 32 getComputedStyle reads, no root-none
  double-scan) all verified against the live tree before editing.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor
slicing — the beta49 garble class dead by construction)

### 3a. monoOf leg 1 (root-fill) — THE UNIVERSAL VIVID-CHILD VETO (the
beta54 fix; the beta52/53 root-none law above it rides unchanged)

```
"""
H += r_leg1 + "\n```\n\n"
H += """### 3b. monoOf legs 2 + 3 (root-stroke / both paints) — the same
veto at the remaining root-paint doors

```
"""
H += r_leg23 + "\n```\n\n"
H += """### 3c. darkSvgEl — THE RESCUE-DOOR VETO (the hands' addition; the
beta52 child-paint parity above it rides unchanged)

```
"""
H += r_rescue + "\n```\n\n"
H += """### 3d. THE DATED RE-POINTS (the beta53 probe's case-6 rider block +
its 0g window; the beta52 probe's case-6 block; the v1452 gate window)

```
"""
H += r_b53case6 + "\n\n"
H += r_b53case0g + "\n\n"
H += r_b52case6 + "\n\n"
H += r_v1452 + "\n```\n\n"
H += """## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_svg_probe_beta54.py — the node mock-DOM
harness (the beta50-53 pattern), the case set designed so every guard
case passes on BOTH trees (the blast radius proof) while the bug cases
pass only here.**

**RED on the pristine beta53 worktree (the v1.4.37-beta53 tag,
measured live — the honest 14-failure read: 8 behavioral + 6 static):**

```
"""
H += RED + "```\n\n"
H += """The honest read: 14 non-vacuous failures — THE BUG (case 1/1b/1c:
the dark-root + vivid-#D93025-child svg RODE with vr=1, no cp entry —
the YouTube class exactly as the log named it), THE IMDb PAIR (case
1b-block: the yellow #F5C518 child under a black root — the same
door), THE OTHER LEGS (1c-block root-stroke, 1d-block both), THE
RESCUE DOOR IN ISOLATION (1e/1e2: the walk gv-preserved a
saturated-dark root with a vivid child and the RESCUE inverted it,
cnt.rescue=1 — the hands' addition measured RED before it landed),
and THE LAW (0a-0f: no veto lines, the ride-first shapes present).
Every guard case (2/3/4/5/6/7/8/9/10) PASSED on the beta53 tree too —
the blast radius of the universal veto is exactly the root-paint +
rescue vivid-child class. A PROSE MISCOUNT ON THE RECORD: the round's
P1/P2 prose said "the honest 13-failure read" — the RED output
carries 14 probe FAIL lines; the assertions are exact, the prose
number was off by one; this handback records the true count.

**GREEN on this tree:**

```
"""
H += GREEN + "```\n\n"
H += """**The regression chain on THIS tree (the beta49 + beta50 + beta51 +
beta52 + beta53 probes — the beta52 + beta53 probes' case-6 other-door
riders dated re-pointed to the new law this round; both measured RED
before the re-point, the beta50 re-point-precedent class):**

```
"""
H += B53G + "\n" + B52G + "\n" + B51G + "\n" + B50G + "\n" + B49G + "```\n\n"
H += """## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device
re-test list)

**GOOGLE SEARCH RESULTS:** the YouTube circle RED and STABLE + the IMDb
wordmark YELLOW and STABLE across refresh/SPA/toggle — the favicon's
decision is DETERMINISTIC with the vivid-child veto consulted at every
root-paint door AND the rescue door. THE PROVING LINES:

- `dark autopsy <host> preserved=svg|inline|cp|#D93025` (the YouTube
  favicon's own door, named with its red hex — the acceptance line)
  and `preserved=svg|inline|cp|#F5C518` (the IMDb class) — PRESENT and
  STABLE across sweeps; any recurrence of off-colour with the entry
  present is a NEW corpse's address.
- `dark icons <host> ... vr=0` — THE acceptance census: vr is now the
  PURE TRIPWIRE (no svg door may ride a within-32 vivid child anymore —
  the walk legs and the rescue all carry the veto); vr=1 in any future
  log names a door the veto missed — the one known no-mark exception is
  the svgTextDark door (the beta29 text ride: a dark-inked wordmark
  rides with no mark and no watchdog; the field classes carry no dark
  text, and it is left frozen this round, named in §6).
- `vividride=svg|inline|sg|#<hex>` — the sample segment: EMPTY on the
  google/imdb sweeps is the expected read; any entry is a new door's
  address.
- The census buckets (mg/md/mp/mi) read unchanged on google sweeps, and
  the rescue census never counts the favicon (cnt.rescue stays 0 for
  it — probe case 1e2 pins the line).

**THE FROZEN SET:** navy/mono glyphs/FB/IG/flags/thumbs/TDS/github/the
fs pair/the disk layer/the seed reasons/the vp tail — byte-untouched
(the gate's section D + the beta49-53 probes GREEN). THE HONEST BOUNDS:
(1) an icon whose vivid paint sits beyond its 32nd painted shape still
rides (probe case 6 pins the class — both scans cap at 32; real
favicons do not carry 32 painted shapes before the vivid part);
(2) the svgTextDark door above. The next field log's vr census is the
channel that would surface either.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- NO correction to the brief: the root (the root-paint legs' wiring —
  read live, all three legs), the fix law (the universal veto + the cp
  preserve with the REAL vivid hex), and the perf bound all verified
  before editing and landed as briefed.
- THE HANDS' ADDITION, WITH EVIDENCE (the brief's wiring list named
  only monoOf; the brief's OWN law said "at EVERY SVG door"): the
  RESCUE door (darkSvgEl's root-paint half) carried the same hole —
  without it the fix would have FAILED on device (the walk preserve
  undone at the rescue sweep). Probe case 1e measured the class RED on
  the pristine beta53 tree FIRST (the walk gv-preserved a
  saturated-dark root with a vivid child; the rescue inverted it over
  the child, cnt.rescue=1); the veto landed as P1 with its dated note
  and the same bounded perf shape (only when the root-paint half says
  dark).
- THE svgTextDark EDGE (named, left frozen — the decision rides the
  next round's brief): the beta29 text door rides dark-inked wordmark
  svgs at any size with NO ride mark and NO watchdog — a dark-text +
  vivid-child svg rides there invisible to vr. No field class carries
  dark text (the YouTube play-button and the IMDb wordmark are shape
  paints, not text nodes); touching the beta29 text law is a frozen-set
  risk this round refused without field evidence.
- THE HONEST BOUND (recorded because it is a real limitation): a
  vivid child beyond the 32nd painted shape still rides, under a root
  paint or not — both scans cap at 32 by design; probe case 6 pins the
  class and the dated note names it in the code. If a field log ever
  shows an off-colour icon with vr=0 and the preserved list missing
  it, THIS bound is the first suspect.
- THE ROUND'S PROSE MISCOUNT (cosmetic, named): the P1/P2 prose said
  "the honest 13-failure read" — the RED output carries 14 probe FAIL
  lines (8 behavioral + 6 static); the assertions were exact, the
  prose number off by one. The handback and the MAINTAINER entry carry
  the true count.
- THE LADDER'S OWN CATCH (P2b, the beta51 P2b precedent): four
  standing gates' darkSvgEl window pins (test_v1452 [:700], test_v1471
  [:800], test_v1472 seg-800, test_v1473 seg-800) stopped seeing the
  `var cdk=childPaintDark(el);` parity line once the beta54 rescue
  note landed between the function head and it — the release died at
  the v1452 rung BEFORE any build/tag/publish (nothing staged). The
  windows re-pointed to 2400 with dated notes, zero semantic change
  (the checks pin the SAME lines), the full ladder measured 0
  failures, and the release re-ran clean. LESSON: a dated note inside
  a JS function pushes that function's pinned lines down the file —
  every window-shaped pin around an edited function needs the one
  re-point; grep the ladder for the function's windows BEFORE the
  release run.
- THE ENVIRONMENT (the recycle — a big one this session): the whole
  bolt-browser working tree was GONE (the recycle ate the repo dir
  itself; the anti-recycle system held — the tree restored from the
  remote + the final bundles, bit-exact: the beta53 probe measured
  GREEN on the restored tree before any edit); the toolchain re-built
  (the JDK graft re-ran — ~/jdk21 lives outside the kept zone by
  design; the modules-2 cache had lost the commonmark/zxing groups —
  the compile pre-fetch restored them, the beta49 lesson); the
  cryptography python package re-installed (the v1428 jar leg needs
  it); the workerMain corpse hit AGAIN (the beta46 lesson — rm the
  dir, gradle regenerates); NEW ENV LESSON: `export A=/path B=$A/...`
  expands B BEFORE A lands — export JAVA_HOME in a SEPARATE statement
  before PATH uses it, or javac never reaches PATH and nine jar/extraction
  gates fail env-shaped; the release's main push needed the local main
  ref fetched at the stable lineage (the beta47 no-op-push law); the
  release demanded a clean tree (P2b committed and pushed first).
- THE MAINTAINER DEBT (named for a diagnostics round): MAINTAINER.md
  is at 293KB — the <60KB law is 5x over; each round appends and no
  round has compressed (the beta41-53 precedent). The compression
  belongs to a docs/diagnostics round (with the version-stamp fix),
  not to a bugfix round whose diff should stay one law.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta55 = inversion speed; beta56 = element-picker darkfix; the
version-stamp fix + the MAINTAINER compression ride a diagnostics
round. Blur DROPPED (the owner).
"""

open("HANDBACK.md", "w", encoding="utf8").write(H)
print("HANDBACK.md written: %d chars" % len(H))
