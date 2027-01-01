#!/usr/bin/env python3
"""build_handback_beta52.py — assembles HANDBACK.md for the beta52 round.
THE LAW (the beta49 garble class): every verbatim code section is
EXTRACTED FROM THE LIVE FILE by anchor slicing — no hand-typed code."""
import sys

MH = open("app/src/main/java/com/bolt/browser/media/MediaHook.java",
          encoding="utf8").read()
BA = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
          encoding="utf8").read()
CDJ = open("scripts/check_dark_js.py", encoding="utf8").read()
RED = open("/tmp/red_beta52.txt").read()
GREEN = open("/tmp/green_beta52.txt").read()
B51 = open("/tmp/b51_green.txt").read()
B50 = open("/tmp/b50_green.txt").read()
B49 = open("/tmp/b49_green.txt").read()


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
r_cpd = region(MH, "                // v1.4.37-beta52 (FIX 1) — THE CHILD-PAINT LAW",
               '"function childPaintDark(el){try{"\n'
               '                + "try{window.__boltVC=null;}catch(x){}"')
r_cpd = region(MH, "                // v1.4.37-beta52 (FIX 1) — THE CHILD-PAINT LAW",
               "return seen>0?false:null;}catch(e){return null}}\"")
r_viv = region(MH, "                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG (the",
               "return null;}catch(e){return null}}\"")
r_mono = region(MH, "                // v1.4.37-beta52 (FIX 1) — the root-none fallback consults",
               "var gc=gray(cs.color);\"")
r_mono_full = region(MH, "                // v1.4.37-beta52 (FIX 1) — the root-none fallback consults",
                     "+ \"return gc;}\"")
r_mark = region(MH, "                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG: at the",
                "window.__boltAU.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+(hx||'-'));}}\"")
r_rescue = region(MH, "                // v1.4.37-beta52 (FIX 1) — the child read is now FILLS+",
                  "if(cdk!==null)return cdk;}\"")
r_census = line_of(MH, "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0};")
r_arrays = line_of(MH, "try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}")
r_tail = line_of(MH, "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' vr='+(o.vr||0);")
r_reader = region(MH, "    /** v1.4.37-beta50 — THE MONO AUTOPSY READER",
                  "}catch(e){return ''}})()\";\n    }")
r_css_roll = region(MH, "                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the\n                //  beta51 crisp CSS rule RETIRES",
                   "preserved-SVG softness is accepted as-is.")
r_vars_roll = region(MH, "                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK (the\n                //  owner DROPPED the blur ask",
                   "The color law rides untouched.")
r_svgmedia_roll = region(MH, "                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: svgMedia",
                         "the pin is gone.")
r_pin_roll = region(MH, "                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the\n                //  beta51 __boltCR walk pin RETIRES",
                   "This block is now empty by design.")
r_reader_roll = region(MH, "    // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the beta51",
                       "syntax-gate list the same round.")
r_ba_roll = region(BA, "                    // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the\n                    // beta51 'dark svgcrisp' readback line RETIRES",
                   "round's diag channel.")
r_cdj = region(CDJ, "for name in (\"darkProbeJs\"",
                "check(name, extract(name))", include_end=True)
r_b51case8a = line_of(open("scripts/dark_svg_probe_beta51.py", encoding="utf8").read(),
                      "case 8a: NO __boltCR on the preserved svg-data IMG")
r_b51case0f = line_of(open("scripts/dark_svg_probe_beta51.py", encoding="utf8").read(),
                      "case 0f: the readback tail carries vr NOT cr")
r_v1452 = line_of(open("scripts/test_v1452.py", encoding="utf8").read(),
                  "need(\"function childPaintDark(el)\" in MH")
r_v1471B = region(open("scripts/test_v1471.py", encoding="utf8").read(),
                  'print("B. THE CRISP ROLLBACK (v1.4.37-beta52 re-point',
                  'print("C. THE BEHAVIORAL PROBE', include_end=False)


H = """# HANDBACK.md — v1.4.37-beta52 (the brain's review channel)

ONE COHERENT BUG (the owner's explicit ask on beta51: "I am on beta 51.
As you can see neither the blurriness or the colour issue was fixed. I
am dropping the blurriness issue. Fix the colour." — the COLOR half
rides this round; the blur DROPPED by the owner — the beta51 crisp
experiment RETIRES). No regression may touch beta41-51 (the beta32 navy
hamburger, the white knockout + dark ink rides, the mono svg glyphs,
the cricinfo flags + thumbs, the TDS light, the github hold, the
rendered viewport, the fs pair, the disk layer, the seed reasons, the
FB/IG raster split, the beta50 paint-read + autopsy, the beta51
vector-first law). Inversion speed and the element-picker stay QUEUED
(beta53/beta54 — the roadmap, not this round); the version-stamp fix
rides a diagnostics round.

## (1) VERSION / IDs

- versionName: **1.4.37-beta52** — versionCode: **199**
- Release tag `v1.4.37-beta52` at commit **965b550** (the P2 tip); the
  round's chain b1d1f23 (P1 — the child-paint law + the vivid-ride diag
  + the crisp rollback + the beta52 probe + the beta51 probe re-points
  + check_dark_js) -> 965b550 (P2 — test_v1472 the rung #113 +
  repin_gates_1472 + the release.sh rung + the version pins + the About
  + the CHANGELOG); the BRAIN's docs-only commits 57aee7a (the beta52
  brief) sit below P1.
- LIVE on BOTH: SOURCE id **488877376**, RELEASES id **488877487**,
  prerelease=true on BOTH (the beta law); APK **2,643,892 B** md5
  **1ceb09541d07b51e11d27ad13954b6d3**; anonymous download-back
  verified byte-identical on BOTH (the live-asset md5 match); cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938
  ae4** (apksigner-verified BEFORE publish — the pinned key; the store
  opened with the LEGACY password, keytool-verified FIRST — the rotated
  file value is STALE exactly as the brief said); /latest keeps
  **v1.4.36** on BOTH (re-verified after the publish: both repos
  latest=v1.4.36, prerelease=false); main UNMOVED (f60b4f0 — the beta
  law: main moves only at stable); release.sh exited 0 end-to-end (all
  stages: gates, smoke, build, tag, stage, pubsrc, pubrel);
  versionCode 199 / versionName 1.4.37-beta52 read back from INSIDE the
  published APK (aapt2 badging).
- Gates: the FULL **113-rung** ladder green (test_v1472 is rung #113)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (testDebugUnitTest exit 0 — re-run standalone after the release, the
  baseline exact).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The round's first law: verify before editing. Verified, with evidence:

- THE STROKES-ONLY READ: monoOf's root-none leg read `var
  cdk=childStrokeDark(el);` with the sampler matching `c2.stroke`
  ALONE — no fill leg anywhere in the function (grep-verified: the
  only paint read was `(c2.stroke&&c2.stroke!=='none')?c2.stroke:null`).
- THE FALLBACK ORDER: the root-none leg fell straight to
  `var gc=gray(cs.color)` — the INHERITED text color — when the child
  read answered null, exactly the briefed shape.
- THE LOG SIGNATURE (the owner's 12-19 12:30:13.032 sweep on
  www.google.com): every ride `svg|inline|sg` with gray hexes
  (#656773/#000000/#70757A/#4E5059) + `md=0 mp=0 mi=0` + zero
  `IMG|dsvg` entries anywhere — the favicon rode the INLINE root-none
  door via the inherited gray, exactly as the brief claimed (the
  preserved list carried only the `svg|inline|gv|#0B57D0` Google-G
  entries — the gv door, root-fill vivid).
- THE BLIND AUTOPSY: the first-8 ride cap + the sg mark recording
  hexOf(cs.color) — both blind spots verified in the live reader code
  (darkAutopsyJs reads only __boltAU/__boltAP; mark() pushed
  hexOf(cs.color)).
- THE CRISP ARM: all nine __boltCR sites verified present before the
  rollback (the CSS rule, the CR var, svgMedia, the walk pin, the cr
  census, the __boltCRE array, the darkSvgCrispJs reader, the
  BrowserActivity svgcrisp line, the check_dark_js entry).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor
slicing — the beta49 garble class dead by construction)

### 3a. childPaintDark — THE CHILD-PAINT LAW (FIX 1)

```
{r_cpd}
```

### 3b. childVividHex — THE WATCHDOG SCAN (FIX 2's reader half)

```
{r_viv}
```

### 3c. monoOf's root-none leg — THE FILLS-BEFORE-GRAY LADDER + THE cp DOOR

```
{r_mono_full}
```

### 3d. mark() — THE VIVID-RIDE WATCHDOG (the ride hex + cnt.vr + __boltVR)

```
{r_mark}
```

### 3e. darkSvgEl — THE RESCUE PARITY (dark child fills rescue)

```
{r_rescue}
```

### 3f. THE CENSUS + THE ARRAYS (vr replaces cr)

```
{r_census}
{r_arrays}
```

### 3g. THE READBACK TAIL (the vr census beside mg/md/mp/mi)

```
{r_tail}
```

### 3h. darkAutopsyJs — THE VIVIDRIDE SEGMENT (the blind-autopsy fix)

```
{r_reader}
```

### 3i. THE CRISP ROLLBACK SITES (the nine retirements, each with its
dated note — the CSS rule, the walk vars, svgMedia, the walk pin, the
reader method, the BA line; the census/arrays/tail retirements ride 3f/3g)

```
{r_css_roll}
{r_vars_roll}
{r_svgmedia_roll}
{r_pin_roll}
{r_reader_roll}
{r_ba_roll}
```

### 3j. check_dark_js — THE STANDING SYNTAX GATE (the retired reader
drops; darkSmartJs still node-checks the edited monoOf/childPaintDark)

```
{r_cdj}
```

### 3k. THE DATED RE-POINTS (the beta51 probe's crisp cases + the
beta32 gate's sampler name; the full re-point set: v1452 name/selector/
both call sites, v1423/1424/1425/1426/1449/1469/1470 census+readback,
v1470 arrays, v1471 section B -> the rollback law)

```
{r_b51case8a}
{r_b51case0f}
{r_v1452}
```

The v1471 section B re-point (the crisp pins -> the rollback law):

```
{r_v1471B}
```

## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_svg_probe_beta52.py — the node mock-DOM
harness (the beta50/51 pattern), extended with the child-shape mock
(the svg root's querySelectorAll returns its child shapes with computed
styles), the watchdog gap case (8 dark children + a vivid 9th — beyond
the verdict's 8 cap), and the reader unit (the vividride format + the
empty segment).**

**RED on the pristine beta51 worktree (the v1.4.37-beta51 tag,
measured live):**

```
{RED}
```

The honest read: 21 non-vacuous failures — THE BUG (case 1: the
root-none red child-FILL svg RODE via gray(cs.color); case 2: no cp
entry), the DIAG (case 6b/6c/6d: no vr census, no __boltVR, no vivid
ride hex; case 10a: no vividride segment), the LAW (0a-0f: no
childPaintDark, no veto, no side-channel, no vr census), the CRISP ARM
(8h/0a/0b/0c/0e/0f: the arm still present — the rollback's own
RED-half), and case 5 (the light child fill rode via the inherited gray
on beta51). The REGRESSION-GUARD cases (3/4/7/8a-g/11) PASS on BOTH
trees — the probe proves the blast radius while it proves the fix.

**GREEN on this tree:**

```
{GREEN}
```

**The beta51 probe on THIS tree (the regression chain — the crisp
cases dated re-pointed to the rollback law):**

```
{B51}
```

**The beta50 probe on THIS tree (the paint-read + gray law hold):**

```
{B50}
```

**The beta49 probe on THIS tree (FB/IG hold):**

```
{B49}
```

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device
re-test list)

**GOOGLE SEARCH RESULTS:** the YouTube circle RED and STABLE across
refresh/SPA/toggle — the favicon's decision is now DETERMINISTIC at
the CHILD-PAINT layer (the root-none leg consults child fills+strokes
with the same saturation bound as gray() before the inherited gray;
a vivid child fill vetoes the ride through the cp door). THE PROVING
LINES:

- `dark autopsy <host> preserved=svg|inline|cp|#EA4335` — the
  favicon's own door, named with its red hex (the child-paint veto);
  any recurrence of purple with this entry present is a NEW corpse's
  address.
- `dark icons <host> ... vr=N` — the vivid-ride census (THE acceptance
  line): N=0 with the favicon preserved is the round's own proof;
  N>0 names the exact vivid-child ride the verdict missed (the
  watchdog catches the 8-cap gap class — a corpse NAMED, not silent).
- `dark autopsy <host> ... vividride=svg|inline|sg|#<hex>` — the
  vivid-ride sample: the favicon's door surfaces even under 825
  gray-glyph rides (the first-8 cap was blind on beta51).
- The census line's mp/md/mi buckets should read 0 on google svg rides
  (the pixel door closed in beta51); mg carries the gray UI glyphs.

**THE CRISP ROLLBACK:** no `dark svgcrisp` line anymore (retired with
the whole __boltCR arm — the owner dropped blur; the composited-layer
memory cost is gone with it). The preserved-SVG softness is accepted
as-is — the counter-filter stays architectural.

**THE FROZEN SET:** navy/mono glyphs/FB/IG/flags/thumbs/TDS/github/
the fs pair/the disk layer/the seed reasons/the vp tail — byte-untouched
(the gate's section E + the beta49/50/51 probes GREEN).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- NO correction to the brief: the root, the fix law, the diag law and
  the rollback all verified against the live tree before editing, and
  all landed as briefed.
- TWO EXTENSIONS the brief did not name, both in its spirit, recorded
  for the review: (a) the **cp preserve door** — the brief said "a
  vivid child fill PRESERVES" but named no branch code; the acceptance
  demanded "the autopsy names the favicon preserved with its red hex",
  so the preserve markP carries its own door code cp with the REAL
  vivid hex (a distinct door is richer diagnostics — the round's
  diag-as-truth law); (b) the **watchdog's 16-shape scan** — the brief
  named the vr census; the verdict's own 8-cap is the gap the census
  exists to name (a vivid 9th child rides unseen), so childVividHex
  scans to 16 — the diag is WIDER than the verdict by design.
- THE HONEST NUANCE: the light-child-fill class (a white root-none
  child fill) now PRESERVES at face value where beta51 rode it via the
  inherited gray — the beta32 stroke law's OWN semantics (light strokes
  already preserved) extended to fills by symmetry; the white
  KNOCKOUT frozen guard (root fill=white) rides unchanged through the
  f-leg. Recorded because it is a behavior change on an unguarded
  class, argued from the standing law.
- THE round's own corpse, caught by the compile leg BEFORE the push
  (the beta50 corpse class, standing law): the BrowserActivity crisp
  rollback over-cut its region by two lines (the postDelayed
  closer `}}, 2500);` + the inner catch) — the Kotlin half failed to
  resolve BrowserActivity members; the repair restored the closers
  verbatim and the compile leg went green. The region-slice helper
  (count==1 anchors) now carries the lesson: cut on structural
  closers, count them in the region.
- THE ENVIRONMENT (the recycle): the toolchain rebuilt from
  setup_toolchain.sh; the LEGACY keystore password verified FIRST
  (the pre-rotation value from the offline backup OPENS the store; the rotated file value FAILS — the brief
  was right); the stale gradle transforms + the robolectric cache
  rebuilt (mavenCentral 429s this sandbox — the jar re-fetched from
  the aliyun mirror into /home/z/my-project/robolectric-deps, the
  build.gradle's own persisted-cache law); the local main re-fetched
  so the release's main-push no-op sync holds (main UNMOVED at
  f60b4f0).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta53 = inversion speed; beta54 = element-picker darkfix; the
version-stamp fix rides a diagnostics round. Blur DROPPED (the owner).
""".format(r_cpd=r_cpd, r_viv=r_viv, r_mono=r_mono, r_mono_full=r_mono_full,
           r_mark=r_mark, r_rescue=r_rescue, r_census=r_census,
           r_arrays=r_arrays, r_tail=r_tail, r_reader=r_reader,
           r_css_roll=r_css_roll, r_vars_roll=r_vars_roll,
           r_svgmedia_roll=r_svgmedia_roll, r_pin_roll=r_pin_roll,
           r_reader_roll=r_reader_roll, r_ba_roll=r_ba_roll, r_cdj=r_cdj,
           r_b51case8a=r_b51case8a, r_b51case0f=r_b51case0f,
           r_v1452=r_v1452, r_v1471B=r_v1471B,
           RED=RED.strip(), GREEN=GREEN.strip(), B51=B51.strip(),
           B50=B50.strip(), B49=B49.strip())

open("HANDBACK.md", "w", encoding="utf8").write(H)
print("HANDBACK.md written:", len(H), "bytes")
