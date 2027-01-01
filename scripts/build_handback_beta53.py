#!/usr/bin/env python3
"""build_handback_beta53.py — assembles HANDBACK.md for the beta53 round.
THE LAW (the beta49 garble class): every verbatim code section is
EXTRACTED FROM THE LIVE FILE by anchor slicing — no hand-typed code."""
import sys

MH = open("app/src/main/java/com/bolt/browser/media/MediaHook.java",
          encoding="utf8").read()
V1472 = open("scripts/test_v1472.py", encoding="utf8").read()
B52P = open("scripts/dark_svg_probe_beta52.py", encoding="utf8").read()
V1390 = open("scripts/test_v1390.py", encoding="utf8").read()
RED = open("/tmp/red_beta53.txt").read()
GREEN = open("/tmp/green_beta53.txt").read()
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


def line_of(text, anchor):
    i = text.find(anchor)
    if i < 0:
        raise SystemExit("line anchor missing: " + anchor[:60])
    a = text.rfind("\n", 0, i) + 1
    b = text.find("\n", i)
    return text[a:b]


# ---- section 3 regions, extracted from the live files ----
r_cpd = region(MH, "                // v1.4.37-beta52 (FIX 1) — THE CHILD-PAINT LAW (the",
               'return seen>0?false:null;}catch(e){return null}}"')
r_cvh = region(MH, "                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG (the",
               'return null;}catch(e){return null}}"')
r_v1472pin = region(V1472, 'need("function childVividHex(el){try{" in MH',
                   '16 watchdog)")')
r_b52case6 = region(B52P, "// ---------------- CASE 6: THE VIVID-RIDE WATCHDOG (v1.4.37-beta53 re-point",
                   "String(x).indexOf('sg|#EA4335') >= 0));\n}")
r_b52case0c = line_of(B52P, "case 0c: childVividHex rides the watchdog")
r_b52doc = region(B52P, "  v1.4.37-beta53 re-point (2026-12-19): THE VERDICT-CAP WIDENING",
                  'every case matches the beta52 law as re-pointed by beta53."""')
r_v1390 = line_of(V1390, "need(re.search(r\"versionCode 10[3456789]")

H = """# HANDBACK.md — v1.4.37-beta53 (the brain's review channel)

ONE COHERENT BUG (the owner's explicit ask on beta52, with the 12-19
14:18 log attached: "I am using beta 52. The youtube icon in google
search is still off-colour." — the beta52 vivid-ride watchdog had NAMED
the remaining door: vr=1 + vividride=svg|inline|sg|#D93025, Google
red, vivid, riding as svg|inline|sg; the beta52 handback §6/§8 + probe
case 6a predicted exactly this 8-cap gap). The fix is ONE line of law —
the verdict scan widens 8 -> 32 painted children — plus the watchdog
alignment the same bound. No regression may touch beta41-52 (the frozen
set below). Inversion speed and the element-picker stay QUEUED (beta54/
beta55 — the roadmap, not this round); the version-stamp fix rides a
diagnostics round. Blur DROPPED (owner). NOTE: the brain's beta53 brief
did NOT reach MAINTAINER.md this round (the brain's tool budget ran out
before the push) — THIS round's prompt was the brief, and the MAINTAINER
entry for it rides this round's P3.

## (1) VERSION / IDs

- versionName: **1.4.37-beta53** — versionCode: **200**
- Release tag `v1.4.37-beta53` at commit **cb5bd30** (the P2b tip); the
  round's chain bc200a1 (P1 — the verdict-cap widening seen<8 -> seen<32
  + the watchdog alignment 16 -> 32 + the beta53 probe + the dated
  re-points: test_v1472's watchdog pin + the beta52 probe's case-6 gap
  block + case-0c + the docstring note) -> f1f3f40 (P2 — test_v1473 the
  rung #114 + repin_gates_1473 (144 files, idempotence verified) + the
  release.sh rung #114 + the version pins + the About entry + the
  CHANGELOG section) -> cb5bd30 (P2b — the v1390 band join, the ladder's
  own catch: the 200s decade crossed and the one regex-band gate missed
  it; the beta51 P2b precedent).
- LIVE on BOTH: SOURCE id **488930914**, RELEASES id **488931034**,
  prerelease=true on BOTH (the beta law); APK **2,644,696 B** md5
  **b1e485bad556438975c811bddbc49fa1**; anonymous download-back verified
  byte-identical on BOTH (the live-asset md5 match); cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938
  ae4** (apksigner-verified BEFORE publish — the pinned key; the store
  opened with the LEGACY password, keytool-verified FIRST — the rotated
  file value stays STALE, the beta52 verdict unchanged); /latest keeps
  **v1.4.36** on BOTH (re-verified after the publish: the LIVE check
  printed "stays on v1.4.36" for RELEASES /latest; main UNMOVED at
  f60b4f0); release.sh exited 0 end-to-end (gates -> smoke -> build ->
  tag -> stage -> pubsrc -> pubrel -> live verify); versionCode 200 /
  versionName 1.4.37-beta53 read back from INSIDE the published APK
  (aapt2 badging).
- Gates: the FULL **114-rung** ladder green (test_v1473 is rung #114)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips** (the
  baseline exact, read from the run's own result XMLs).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The round's first law: verify before editing. Verified, with evidence:

- THE VERDICT'S OWN CAP: childPaintDark's loop read `seen<8` (the live
  line, grep single-hit) — the red play-button is the 9th+ PAINTED child
  (the mono circle/rect shapes paint first), so the loop exited at 8
  dark children with `dark=true` and returned TRUE -> the svg rode the
  sg door. The watchdog's `seen<16` (single-hit) found the vivid child —
  vr=1 — which is exactly how the log named the door the verdict missed.
- THE OWNER'S 12-19 14:18 LOG (the field evidence, verbatim): `dark
  icons www.google.com ... mg=1981 md=0 mp=0 mi=0 vr=1` + `dark autopsy
  ... ride=svg|inline|sg|#656773 ... svg|inline|sg|#D93025 ...
  preserved=svg|inline|gv|#0B57D0 ... vividride=svg|inline|sg|#D93025` —
  the ride MARK carried the vivid hex (the beta52 watchdog's mark half),
  the vividride sample named it, and the favicon still rode.
- THE PREDICTION: the beta52 handback §6 named the 8-cap verdict gap and
  §8 pinned "the vivid-ride diag will confirm on device before any
  claim of closure"; the beta52 probe's case 6a asserted the gap as a
  GREEN case ("the 8-dark + vivid-9th svg RIDES — the gap class"). Both
  confirmed by this round's device log.
- NO CORRECTION to the brief: the root, the fix law (the vivid veto
  already wins after the loop, so the widened cap alone closes the door),
  and the perf bound (32 getComputedStyle reads, root-none SVGs only)
  all verified against the live tree before editing.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor
slicing — the beta49 garble class dead by construction)

### 3a. childPaintDark — THE VERDICT-CAP WIDENING (the beta53 fix; the
beta52 law above it rides unchanged)

```
"""
H += r_cpd + "\n```\n\n"
H += """### 3b. childVividHex — THE WATCHDOG ALIGNMENT (the brief's optional
half, TAKEN; the beta52 16-cap note above it rides as history)

```
"""
H += r_cvh + "\n```\n\n"
H += """### 3c. THE DATED RE-POINTS (test_v1472's watchdog pin; the beta52
probe's case-6 gap block — the widening closed the gap it pinned, the
cases now assert the new law and carry the OTHER-door rider; the
case-0c label; the docstring note)

```
"""
H += r_v1472pin + "\n\n"
H += r_b52case6 + "\n```\n\n"
H += r_b52case0c + "\n\n"
H += r_b52doc + "\n```\n\n"
H += """### 3d. THE P2b BAND JOIN (test_v1390 — the ladder's own catch; the
200s decade)

```
"""
H += r_v1390 + "\n```\n\n"
H += """## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_svg_probe_beta53.py — the node mock-DOM
harness (the beta50-52 pattern), the case set designed so every guard
case passes on BOTH trees (the blast radius proof) while the bug cases
pass only here.**

**RED on the pristine beta52 worktree (the v1.4.37-beta52 tag,
measured live — the honest 8-failure read):**

```
"""
H += RED + "```\n\n"
H += """The honest read: 8 non-vacuous failures — THE BUG (case 1/1b/1c: the
8-dark + vivid-9th svg RODE with vr=1, no cp entry — the favicon class
exactly as the owner's log named it), THE DEEPER MARGIN (case 1d: the
24-dark + vivid-25th rode), THE ALIGNMENT (case 6e: the 16-cap
watchdog was BLIND to a vivid 17th painted child under a root-paint-
door ride), and THE LAW (0a/0b/0c: no seen<32, the old caps present).
Every guard case (2/3/4/5/6a-d/7/8/9/10) PASSED on the beta52 tree too
— the blast radius of the widening is exactly the vivid-beyond-8 class.

**GREEN on this tree:**

```
"""
H += GREEN + "```\n\n"
H += """**The regression chain on THIS tree (the beta49 + beta50 + beta51 +
beta52 probes — the beta52 probe's case-6 gap block dated re-pointed to
the new law this round; it measured RED before the re-point, the beta50
re-point-precedent class):**

```
"""
H += B52G + "\n" + B51G + "\n" + B50G + "\n" + B49G + "```\n\n"
H += """## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device
re-test list)

**GOOGLE SEARCH RESULTS:** the YouTube circle RED and STABLE across
refresh/SPA/toggle — the favicon's decision is DETERMINISTIC at the
child-paint layer with the verdict now REACHING the vivid 9th+ painted
child (the 32-window). THE PROVING LINES:

- `dark autopsy <host> preserved=svg|inline|cp|#D93025` (or #EA4335) —
  the favicon's own door, named with its red hex, PRESENT and STABLE
  across sweeps (the acceptance line); any recurrence of purple with
  this entry present is a NEW corpse's address.
- `dark icons <host> ... vr=0` — the vivid-ride census (THE acceptance
  line): vr=1 with the favicon riding was the beta52 corpse signature;
  vr=0 with the favicon preserved is this round's own proof. A NONZERO
  vr now names an OTHER-door corpse (a root-paint-door ride carrying a
  vivid child within 32 painted children — the verdict never consults
  that door; the aligned watchdog is the only diag voice there).
- `vividride=svg|inline|sg|#<hex>` — the sample segment: EMPTY on the
  google sweeps is the expected read; any entry is an other-door
  corpse's address (new information the alignment carries).
- The census line's mp/md/mi buckets read 0 on google svg rides (the
  pixel door closed in beta51); mg carries the gray glyphs (mg=1981 on
  the 12-19 log — unchanged by this round).

**THE FROZEN SET:** navy/mono glyphs/FB/IG/flags/thumbs/TDS/github/the
fs pair/the disk layer/the seed reasons/the vp tail — byte-untouched
(the gate's section D + the beta49/50/51/52 probes GREEN). THE HONEST
BOUND: an icon whose vivid paint sits beyond its 32nd painted shape
still rides (probe case 1e pins the class) — real favicons do not carry
32 painted shapes before the vivid part; the bound is named, not
silent, and the next field log's vr census is the channel that would
surface it.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- NO correction to the brief: the root (the 8-cap verdict loop + the
  16-cap watchdog, both single-hit greps on the live tree), the fix law
  (the vivid veto already wins after the loop — the widened cap alone
  closes the door) and the perf bound all verified before editing and
  landed as briefed.
- THE OPTIONAL HALF TAKEN, WITH EVIDENCE (the brief said "Optionally
  align childVividHex to the same bound"): TAKEN — and probe case 6e
  is the argument. On the beta52 tree a vivid child at painted-position
  17 under a ROOT-PAINT-DOOR ride (a root-dark-fill svg — a door the
  verdict never consults) was BLIND at the 16-cap: the watchdog's
  coverage fell below the verdict's own widened window. The watchdog
  is the diag channel for exactly those doors, so its coverage may
  never fall below the verdict's; the alignment is load-bearing, not
  cosmetic.
- THE HONEST BOUND (recorded because it is a real limitation): a vivid
  child beyond the 32nd painted shape still rides, and the watchdog
  (also 32) does not name it — the scan is bounded by design (32
  getComputedStyle reads, root-none SVGs / ride marks only); probe case
  1e pins the class and the dated note names it in the code. Real
  favicons do not carry 32 painted shapes before the vivid part; if a
  field log ever shows a purple icon with vr=0 and the preserved list
  missing it, THIS bound is the first suspect.
- THE beta52 PROBE WENT RED ON THIS TREE until the dated re-point (the
  widening closed the gap its case-6 pinned — the beta50
  re-point-precedent class): the case-6 block now asserts the preserve
  AND carries the OTHER-door rider (a root-dark-fill svg with a vivid
  child rides through the root-paint door and the watchdog names it),
  so the beta52 instrument keeps asserting the vivid-ride diag while
  asserting the new law. test_v1472's watchdog pin re-pointed seen<16 ->
  seen<32 the same round (its message carries the dated note).
- THE ROUND'S OWN CORPSE, caught by the ladder BEFORE any build, tag or
  publish (the beta51 P2b precedent, dc37b6c's class): the v1390 gate
  pins the versionCode band as a REGEX (`versionCode 10[3456789]|...
  |19[0-9]`) — the 200s decade crossed for the first time this round
  and NO alternative matched 200. The ladder died at the v1.3.90 rung
  with nothing staged, nothing published (the stage stamp never marked
  gates); the band joined as P2b (`|versionCode 20[0-9]\b`, following
  the beta43/beta33/beta23 comment chain) and the gate re-ran GREEN
  standalone, then the full ladder exited 0. LESSON: the standing repin
  sweep re-points LITERAL pins; a versionCode decade crossing needs the
  one band join — check it every ten versionCodes.
- A COSMETIC NOTE (left as-is): the repin sweep's paired-message shapes
  mangle one old gate's PASS message text (the suffix list doubles the
  new name — "200 / 1.4.37-beta53-beta53-beta52-..."), the same
  artifact the prior rounds' sweeps left; the CHECK itself reads the
  live gradle so nothing regresses — rewriting 138 old message strings
  is not this round's law.
- THE ENVIRONMENT (the recycle): the tree survived intact (repo,
  keystore, gradle-8.9, sdk, robolectric-deps, local.properties all
  present); the remote re-fetched (the tracking ref was stale — "ahead
  by 3" was a pre-push snapshot, origin already at the beta52 handback
  tip); the LEGACY keystore password verified FIRST with keytool (the
  pre-rotation value opens, the rotated file value fails — the beta52
  verdict unchanged); no toolchain rebuild needed this round.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta54 = inversion speed; beta55 = element-picker darkfix; the
version-stamp fix rides a diagnostics round. Blur DROPPED (the owner).
"""

open("HANDBACK.md", "w", encoding="utf8").write(H)
print("HANDBACK.md written: %d chars" % len(H))
