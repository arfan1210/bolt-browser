#!/usr/bin/env python3
"""build_handback_beta51.py — assembles HANDBACK.md for the beta51 round.
THE LAW (the beta49 garble class): every verbatim code section is
EXTRACTED FROM THE LIVE FILE by anchor slicing — no hand-typed code."""
import sys

MH = open("app/src/main/java/com/bolt/browser/media/MediaHook.java",
          encoding="utf8").read()
BA = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
          encoding="utf8").read()
CDJ = open("scripts/check_dark_js.py", encoding="utf8").read()
RED = open("/tmp/red_beta51.txt").read()
GREEN = open("/tmp/green_beta51.txt").read()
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
r_skip = region(MH, "                // v1.4.37-beta51 (FIX 1) — THE VECTOR-FIRST SVG LAW",
                "if(su.indexOf('data:image/svg')===0)return null;\"")
r_lenient = region(MH, "                // v1.4.37-beta51 (P1b) — THE LENIENT DECODE",
                "try{pay=atob(raw);}catch(x){return null}}\"")
r_svgmedia = region(MH, "                // v1.4.37-beta51 (FIX 2) — THE SVG-MEDIA TEST",
                "}catch(e){return false}}\"")
r_classvar = line_of(MH, "MC='__boltMC',CR='__boltCR';var n=0;")
r_census = line_of(MH, "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,cr:0};")
r_arrays = line_of(MH, "try{window.__boltAU=[];window.__boltAP=[];window.__boltCRE=[];}catch(x){}")
r_css = region(MH, "                // v1.4.37-beta51 (FIX 2) — THE CRISP-SVG EXPERIMENT",
                "transform:translateZ(0);}\"")
r_crpin = region(MH, "                // v1.4.37-beta51 (FIX 2) — THE CRISP MARK",
                "window.__boltCRE.push(el);}}catch(x){}\"")
r_tail = line_of(MH, "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' cr='+(o.cr||0);")
r_reader = region(MH, "    /** v1.4.37-beta51 — THE SVG-CRISP READER",
                  "}catch(e){return ''}})()\";\n    }")
r_ba = region(BA, "                    // v1.4.37-beta51 — THE SVG-CRISP READBACK",
              "                    });")
r_cdj = region(CDJ, '             "darkAutopsyJs",\n             "darkSvgCrispJs"):',
              "check(name, extract(name))", include_end=False)
r_case8 = region(open("scripts/dark_logo_probe_beta50.py", encoding="utf8").read(),
                 "    // v1.4.37-beta51 re-point (2026-12-18): THE PIXEL AUTHORITY FOR SVG",
                 "in (w.__boltPixCache || {})));")

HAND = """# HANDBACK.md — v1.4.37-beta51 (the brain's review channel)

ONE COHERENT BUG (the owner's explicit ask: "the blurriness does get
annoying but I just noticed that the youtube logo is not red all the
time, now I am seeing purpleish again. Try to fix both as a same
solution in next beta." — TWO symptoms, ONE root: SVG media was handled
as RASTER — pixel-sampled for color (the flaky 24x24 raster read
overrode the deterministic paint-read -> intermittent PURPLE) and
filter-rasterized twice (the counter F^-1 under the root F -> blur)).
No regression may touch beta41-50 (the beta32 navy hamburger, the white
knockout + dark ink rides, the mono svg glyphs, the cricinfo flags +
thumbs, the TDS light, the github hold, the rendered viewport, the fs
pair, the disk layer, the seed reasons, the FB/IG raster split, the
beta50 paint-read + autopsy). Inversion speed and the element-picker
stay QUEUED (beta52/beta53 — the roadmap, not this round); the
version-stamp fix rides a diagnostics round.

## (1) VERSION / IDs

- versionName: **1.4.37-beta51** — versionCode: **198**
- Release tag `v1.4.37-beta51` at commit **dc37b6c** (the P2b tip: the
  beta48 seg-window re-point caught by the ladder's own run); the
  round's chain 98a97d9 (P1 — the vector-first split + the lenient
  decode + the crisp arm) -> b43d09f (P2 — test_v1471 + repin_gates_1471
  + the release.sh rung #112 + the version pins + the About + the
  CHANGELOG) -> dc37b6c (P2b — the v1468 window re-point); the BRAIN's
  docs-only commits 0eec253 (the beta51 brief) sit below P1.
- LIVE on BOTH: SOURCE id **488178636**, RELEASES id **488178833**,
  prerelease=true on BOTH (the beta law); APK **2,642,780 B** md5
  **f211f2187cb2b59a952a8775c34a84d9**; anonymous download-back
  verified byte-identical on BOTH (the live-asset md5 match); cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938
  ae4** (apksigner-verified BEFORE publish — the pinned key; the store
  opened with the LEGACY password, keytool-verified first, the CERT
  fingerprint the invariant); /latest keeps **v1.4.36** on BOTH
  (re-verified after the publish: SOURCE id 464296160 / RELEASES id
  464296257); release.sh exited 0 end-to-end (all stages: gates, smoke,
  build, tag, stage, pubsrc, pubrel); versionCode 198 / versionName
  1.4.37-beta51 read back from INSIDE the published APK.
- Gates: the FULL **112-rung** ladder green (test_v1471 is rung #112)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (testDebugUnitTest exit 0 — re-run standalone after the release, the
  baseline exact).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The round's first law: verify before editing. Verified, with evidence:

- THE LADDER ORDER: monoOf's IMG half reads `var pm=pixMono(el);` +
  `if(pm!==null)return pm;` ABOVE the svg-data paint-read branch —
  exactly the briefed shape (the pixel sample runs FIRST).
- THE NO-SKIP SAMPLER: pixMono carried NO scheme check — it
  drawImage-rasterized the SVG-data IMG to a 24x24 canvas, counted
  saturated pixels (>=8 percent -> colorful else MONO), and CACHED the
  verdict per-src (`window.__boltPixCache[su]=v`) — the flaky-mono
  override door, verbatim.
- THE LOG SIGNATURE: the owner's 12-18 19:49:02.704 sweep reads
  `mp=231` pixel-mono verdicts on google (the post-site-toggle re-walk)
  while the preserved list carries only the inline `svg|inline|gv|
  #0B57D0` entries — the `IMG|dsvg|pr|#EA4335` entry the beta50 log
  carried was GONE: the YouTube favicon rode the PIXEL door that sweep.
  The honest nuance (recorded, not a correction): the FIRST sweep
  (19:46:52.847) reads mp=0 with no pr entry either — the door that
  first sweep took is not directly evidenced (undecoded-unknown preserve
  or a walk-state miss); the 19:49:02 sweep is the direct px-ride
  evidence and matches the owner's "purpleish again" timing.
- THE BLUR MECHANISM: the preserved svg media keeps the type-selector
  counter F^-1 (`img,...,svg{filter:contrast(0.9524)
  hue-rotate(-180deg) invert(1)!important}`) under the root F — the
  double-raster class, verbatim in darkFallbackCss.
- THE pixLogo BOUNDARY: pixLogo's remote-.svg wordmark band (65..384,
  the beta30/31 dailystar law) is a DIFFERENT sampler for a different
  class — the brief's skip is correctly scoped to data:image/svg alone.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor
slicing — the beta49 garble class dead by construction)

### 3a. pixMono — THE VECTOR-FIRST SKIP (FIX 1)

```
{r_skip}
```

### 3b. svgDataMono — THE LENIENT DECODE (FIX 1b, the round's own
completion: the paint-read must read everything the BROWSER reads)

```
{r_lenient}
```

### 3c. svgMedia — THE CRISP SCOPE TEST (FIX 2's gate)

```
{r_svgmedia}
```

### 3d. THE CLASS VAR + THE CENSUS + THE SAMPLE ARRAY

```
{r_classvar}
{r_census}
{r_arrays}
```

### 3e. darkFallbackCss — THE CRISP CSS RULE (render hints only)

```
{r_css}
```

### 3f. THE WALK — THE CRISP MARK (the __boltCR pin)

```
{r_crpin}
```

### 3g. THE CENSUS READBACK — the cr tail

```
{r_tail}
```

### 3h. darkSvgCrispJs — THE READER (the mechanism numbers)

```
{r_reader}
```

### 3i. BrowserActivity — THE SVGCRISP READBACK LINE

```
{r_ba}
```

### 3j. check_dark_js — THE STANDING SYNTAX GATE WIDENS

```
{r_cdj}
```

### 3k. The beta50 probe's case-8 re-point (the pixel re-decide
retired; the no-authority class preserves)

```
{r_case8}
```

## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_svg_probe_beta51.py — the node mock-DOM
harness (the beta50 pattern), extended with the determinism pair (the
SAME red svg-data under a MONO and a COLORFUL raster context must
answer the same), the lenient-decode pair (url-safe base64 payloads),
the pixLogo boundary guard, the crisp arm (the CR pin + the census +
the array + the reader unit), and the live-JS static checks.**

**RED on the pristine beta50 worktree (the v1.4.37-beta50 tag,
measured live):**

```
{RED}
```

The honest read: 19 non-vacuous failures — the COLOR law (case 1: the
decoded red svg-data with the MONO raster context RODE — THE bug; case
2: the cache held the svg src; case 10a: the lenient red payload rode
through the pixel re-decide), the CRISP arm (cases 8a/b/e/f: no CR
pin/census/array; 8h/i/j: no reader; 0a/0b/0c/0e/0f: no CSS rule, no
walk pin, no readback line, no readback tail), and the census pair
(8g: no pr preserve in the flaky-sample doc; 9c: no cr). The
REGRESSION-GUARD cases (3/4/5/6/7/9a/9b) PASS on BOTH trees — the
probe proves the blast radius while it proves the fix.

**GREEN on this tree:**

```
{GREEN}
```

**The beta50 probe on THIS tree (the regression chain — case 8
re-pointed with the dated note):**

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
refresh/SPA/toggle — the color decision is now DETERMINISTIC (the pixel
sampler never touches an svg-data src; the paint-read reads the
declared paints every walk). The census line's mp bucket should COLLAPSE
on google (the 19:49:02-class sweeps read mp=231 — svg-data srcs can
no longer answer through pixels; only http/raster srcs still sample)
while md carries the mono svg-data glyphs that ride. The AUTOPSY line
keeps naming the doors: the fix reads as the preserved entry
`IMG|dsvg|pr|#EA4335` (or `SVG|inline|gv|#FF0000`) PRESENT AND STABLE
across sweeps — any purple recurrence with a pr entry present is a NEW
corpse's address; a ride entry with the red hex names the exact door.

**THE CRISP EXPERIMENT (the measured A/B):** the `dark svgcrisp <host>`
line rides beside the census/autopsy lines and reports the first 8
preserved svg media as `tag|css WxH|nat WxH|dpr D|flt ct/no/own` — e.g.
`IMG|24x24|512x512|dpr2.75|ct` names the raster-scale mechanism (a
512-intrinsic vector rendered at 24 CSS px on a 2.75-DPR screen under
the counter filter). The `cr=N` census tail counts the crisp marks.
THE HONEST EXPECTATION: the counter-filter is architectural — the
crisp gain (image-rendering + translateZ(0)) is NOT guaranteed; the
owner's eye + these numbers decide KEEP vs ROLLBACK next round. If the
blur persists with cr=N present and nat >> css, the mechanism is
confirmed and the rollback candidate is the counter itself.

**UNCHANGED (the frozen set):** the beta32 navy hamburger rides; white
knockout + dark ink ride; mono svg glyphs ride (md carries them); the
FB/IG raster split holds (the beta49 probe GREEN); cricinfo
force-hold + flags at face value (flg/unk); TDS light-under-dark-UI;
the dhakatribune thumbs (mc/mcl) AND the dailystar remote-.svg wordmark
(the lg census — pixLogo untouched); github native hold (vp=);
youtube/freebuff/anikoto native-site + no seed line ever again (the
disk layer); fullscreen true colors (the fs pair); no white pre-load
flash (the seed reasons); the vp tail on every decision line; the audit
family; Save-diagnostics (.txt) — all byte-untouched this round (the
frozen pins in the ladder re-verified green).

## (6) THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. **No diagnosis correction — the brief held on every point** (the
   ladder order verbatim, the no-skip sampler verbatim, mp=231 + the
   lost pr entry re-read from the owner's log, the counter-filter blur
   mechanism verbatim in darkFallbackCss). Recorded because the beta48
   precedent demands the check.
2. **THE UNFORESEEN STRAND — the brief retired the pixel authority but
   did not re-resolve the __boltDV unreadable class** (its beta50 law
   was "an unreadable payload rides via the deferred re-decide" — a
   path that existed ONLY through the pixel sampler this round killed).
   The beta50 probe's case 8 caught it live (the regression chain red
   before any push). THE LANDED COMPLETION: THE LENIENT DECODE — the
   paint-read cleans the base64 before atob (url-safe pair, foreign
   chars, the %4===1 tail, padding) so it reads everything the BROWSER
   reads; what still fails is undecodable for the browser too (no
   pixels, no paints) and preserves honestly at face value. The beta50
   probe's case 8 carries the dated re-point asserting exactly that.
   This is a disagreement-with-evidence in the beta48 sense: the brief
   alone, applied verbatim, would have shipped a regression the
   standing regression chain caught.
3. **The first-sweep nuance named honestly (not a correction):** the
   19:46:52.847 sweep reads mp=0 with no pr entry — the door that
   sweep took is not directly evidenced (the 19:49:02.704 sweep with
   mp=231 is the direct px-ride evidence). The brain's root reading
   stands; the log's first sweep simply does not contradict it.
4. **The crisp arm's scope went ONE step beyond the brief's wording:**
   "preserved SVG media" landed as svgMedia = svg-data IMG + remote
   .svg IMG + inline SVG (the remote-.svg class suffers the same
   double-raster under the counter; riders and raster media stay out).
   Wider than "SVG-data IMG" but strictly within "preserved SVG media"
   — and the FB/IG raster class is provably out (the probe's case 8d).

## (7) THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) **THE \\/ WRITE-ARTIFACT (the beta50 corpse class, caught AGAIN by
the compile leg before the push):** the lenient-decode line landed with
`\\/` written as `\\/`-intended but as a raw `\\/` in the JAVA literal —
javac rejected `\\/` as an illegal escape; the compile-before-push law
(the beta50 handback's own env lesson) caught it at the compile
pre-fetch, fixed to `\\\\` in the Java literal (renders `\\/` in the JS).
(b) **THE SEG-WINDOW CORPSE (the beta50 class, caught by the ladder
itself):** the crisp-CSS insertion inside darkFallbackCss pushed the
fullscreen-family rules to offset 18135 — past test_v1468's 17600-char
seg window; the release run DIED at the beta48 rung (the ladder doing
its job), the window re-pointed 17600->21000 with a dated note, and
v1464's window re-checked safe (offset 10522/14000). (c) **The probe
fixture honesty:** the beta51 probe's own case 9c initially asserted
cr>=1 in a doc with NO preserved svg medium — the vacuous-fixture
class; fixed by adding a preserved inline svg to the case-9 doc + a
static readback-tail pin (0f). (d) **The ASK_THE_OWNER corpse
pre-empted:** the real legacy password rode local.properties BEFORE
the first push (the beta50 env lesson), keytool-verified first; the
secret gate stayed CLEAN through every push. (e) The stale
transforms/workerMain cleared proactively per the recycled-sandbox
recipe; no mid-build cache failure this round.
(f) **THE COUNT-PRECISION note (honesty over the pushed history):** the
  pushed P1/P2 commit messages read "18 non-vacuous failures / 34
  assertions" — the measured truth, re-counted from the committed RED
  evidence, is **19** non-vacuous FAILs and **32** GREEN assertions
  (32 ok lines + the verdict); the CHANGELOG and this handback carry the
  exact counts. The pushed commit messages stay as history (no amend of
  pushed commits — the standing law); this note is the correction of
  record.


## (8) THE ROADMAP (the one-bug law)

- **beta52 = inversion speed** (the re-decide latency: the ~1s/~3s
  re-passes — the deferred queue's speed class).
- **beta53 = element-picker darkfix** (the manual exclusion picker).
- **The version-stamp fix rides a diagnostics round** (per-export
  VERSION_NAME + versionCode header in Diag.java — the beta50 defect
  remains QUEUED, unchanged this round).
- **THE CRISP A/B READ-BACK rides the next field log** (the
  `dark svgcrisp` lines + the cr census + the owner's eye: KEEP or
  ROLLBACK the image-rendering/translateZ arm; if kept, the counter
  stays architectural).
"""

open("HANDBACK.md", "w", encoding="utf8").write(
    HAND.replace("{r_skip}", r_skip).replace("{r_lenient}", r_lenient)
    .replace("{r_svgmedia}", r_svgmedia).replace("{r_classvar}", r_classvar)
    .replace("{r_census}", r_census).replace("{r_arrays}", r_arrays)
    .replace("{r_css}", r_css).replace("{r_crpin}", r_crpin)
    .replace("{r_tail}", r_tail).replace("{r_reader}", r_reader)
    .replace("{r_ba}", r_ba).replace("{r_cdj}", r_cdj)
    .replace("{r_case8}", r_case8)
    .replace("{RED}", RED).replace("{GREEN}", GREEN)
    .replace("{B50}", B50).replace("{B49}", B49))
print("HANDBACK.md assembled: %d bytes" % len(open("HANDBACK.md").read()))
