#!/usr/bin/env python3
"""build_handback_beta50.py — assembles HANDBACK.md for the beta50 round.
THE LAW (the brain's brief item 7 + the beta49 corpse): every verbatim
code section is EXTRACTED FROM THE LIVE FILE by anchor slicing — no
hand-typed code, no garble."""
import re
import subprocess
import sys

MH = open("app/src/main/java/com/bolt/browser/media/MediaHook.java",
          encoding="utf8").read()
BA = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
          encoding="utf8").read()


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


out = []
add = out.append

# ---- section 3 regions, extracted from the live files ----
r_gray = region(MH, "                // v1.4.37-beta50 (FIX 1) — THE SATURATION BOUND",
                'sp<=64&&(l<=0.25||l>=0.75);}catch(e){return false}}"')
r_help = region(MH, "                // v1.4.37-beta50 (FIX 2) — THE SVG-DATA PAINT-READ",
                'function monoOf(el,cs){try{var t=(el.tagName||\'\').toUpperCase();"')
r_svgbranch = region(MH, '                + "if(t===\'SVG\'){var f=(cs.fill&&cs.fill!==\'none\')?cs.fill:null;"',
                     'return g3a&&g3b;}"')
r_paintread = region(MH, '                + "if(su.indexOf(\'data:image/svg\')===0){"',
                     'if(su.indexOf(\'data:\')===0){try{el.__boltDR=1;}catch(x){}return null;}"')
r_pix = (line_of(MH, "if(su in pc){if(pc[su])mark(el,'px','-');return pc[su];}}catch(x){}")
          + "\n" + line_of(MH, "if(v)mark(el,'px','-');")
          + "\n" + line_of(MH, "try{window.__boltPixCache[su]=v;}catch(x){}"))
r_named = line_of(MH, "if(named){try{if(el.__boltSc&&!el.__boltMI){el.__boltMI=1;cnt.mi++;}}catch(x){}return true;}")
r_census = region(MH, '                + "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0};"',
                  'try{window.__boltAU=[];window.__boltAP=[];}catch(x){}"')
r_walkcensus = region(MH, '                + "if(t!==\'CANVAS\'&&smallOf(el)){cnt.small++;el.__boltSc=1;"',
                      'rides=ridesFlip(el);}"')
r_reeval = region(MH, '                + "try{if(smallOf(el)&&!el.__boltSc){cnt.small++;el.__boltSc=1;"',
                  'if(mb===\'px\')cnt.mp++;}}catch(x){}}}catch(x){}"')
r_defer = region(MH, "                // v1.4.37-beta50 — THE SVG-DATA DEFER LEG:",
                 "el.naturalWidth===0)))){\"")
r_reader = region(MH, "                // v1.4.37-beta50 — THE MONO DECOMPOSITION TAILS (the",
                  "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0);\"")
r_autopsy = region(MH, "    /** v1.4.37-beta50 — THE MONO AUTOPSY READER:",
                   "    }", include_end=True)
r_ba = region(BA, "                    // v1.4.37-beta50 — THE MONO AUTOPSY (the brain's",
              "                    });\n                } catch (Throwable ignored) {}")

# the probe outputs (rerun live)
probe50 = subprocess.run([sys.executable, "scripts/dark_logo_probe_beta50.py"],
                          capture_output=True, text=True).stdout.strip()
probe49 = subprocess.run([sys.executable, "scripts/dark_logo_probe_beta49.py"],
                         capture_output=True, text=True).stdout.strip()

H = open("HANDBACK.md", "w", encoding="utf8")
H.write("""# HANDBACK.md — v1.4.37-beta50 (the brain's review channel)

ONE COHERENT BUG (the brief's law): the YouTube red favicon STILL rode
the inversion on google search results — FB/IG were fixed by the
beta49 raster split, but the YouTube rides the SVG mono path, which
beta49 never touched. No regression may touch beta41-49 (the beta32
navy hamburger, the white knockout + dark ink rides, the mono svg
glyphs, the cricinfo flags + thumbs, the TDS light, the github hold,
the rendered viewport, the fs pair, the disk layer, the seed reasons).
Inversion speed and the element-picker are QUEUED (beta51/beta52 — the
roadmap, not this round).

## (1) VERSION / IDs

- versionName: **1.4.37-beta50** — versionCode: **197**
- Release tag `v1.4.37-beta50` at commit **8bdfb27** (the round-infra
  commit: test_v1470 + repin_gates_1470 + the release.sh rung #111 + the
  version pins + the About entry + the CHANGELOG; the round's chain
  f986a67 (P1 — the saturation bound + the paint-read + the autopsy)
  -> 8bdfb27 (P2 — the infra); the BRAIN's docs-only commit 6539f36
  (the beta50 brief) sits below P1)
- LIVE on BOTH: SOURCE id **487858206**, RELEASES id **487858467**,
  prerelease=true on BOTH (the beta law); APK **2,641,816 B** md5
  **484096eec38b066258989e79c0a8ea03**; download-back verified +
  anonymous live download verified on BOTH; cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460829
  38ae4** (apksigner-verified BEFORE publish — the pinned key; the
  store opened with the LEGACY password, keytool-verified first, the
  CERT fingerprint the invariant); /latest keeps **v1.4.36** on BOTH
  (re-verified after the publish); release.sh exited 0 end-to-end.
- Gates: the FULL **111-rung** ladder green (test_v1470 is rung #111)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (testDebugUnitTest exit 0 — re-run standalone after the release, the
  baseline exact).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE (no correction
needed — the brief held on every point)

The round's first law: verify before editing. Verified, with evidence:
- THE gray() ROOT: the live shape is EXACTLY the briefed formula
  (`if(sp<=32)return true;var l=lumOf(c);return (l!==null)&&(l<=0.25||
  l>=0.75);`) — the extreme-lum shortcut carries NO saturation guard.
- THE MATH (verified NUMERICALLY against the extracted LIVE
  gray/spreadOf/lumOf — scripts/verify_gray_beta50.js, the probe's
  case-12 unit): #FF0000 spread 255 lum **0.213 -> gray TRUE**; #FFFF00
  lum **0.928 -> TRUE** (the latent twin); #1877F2 lum 0.422 /
  #833AB4 lum 0.323 -> FALSE (the FB/IG halves already held);
  #040D33 spread 47 lum 0.054 -> TRUE; #FFFFFF/#202124 -> TRUE via the
  spread branch. F's spec filter matrices send **#FF0000 -> #FF9393
  (PINK)** / #FFFF00 -> #202000 / #1877F2 -> #3DA0FF exactly.
- THE SVG DOORS: monoOf's SVG paint legs (gray(f)/gray(s)/gray(cs.
  color)/childStrokeDark) and the data:image/svg blanket
  (`if(su.indexOf('data:image/svg')===0)return true;`) — both
  confirmed verbatim; beta49's raster split only touched the branch
  BELOW the blanket.
- THE BLAST RADIUS: gray()'s ONLY callers are monoOf's SVG paint legs
  (grep-verified — the text floors use lumOf directly), so the bound
  touches the inline-svg mono verdict alone.
- THE LOG SIGNATURE: the attached beta49 log reads
  `dark icons www.google.com small=2965 ... mono=1964 ... pix=1 ...
  unk=4 dur=3` (and mono=2458/3011 later) — the mono bucket deciding
  without pixels while the FB/IG raster preserves count in dur/unk:
  the SVG-icon class is the residue, exactly the brain's reading.
- THE VERSION-STAMP DEFECT (the owner's question — CONFIRMED REAL):
  Diag.java carries ZERO BuildConfig/VERSION_NAME references; the
  export path is Diag.tail(this, 20000) with NO version header; the
  ONLY app-version line in the whole log is TunnelBlock's one-shot
  `tunnel on port=<p> v<BuildConfig.VERSION_NAME>` banner — correct
  in value but it fires ONCE at tunnel start and scrolls out of the
  20K window (the pasted beta49 log carries NO tunnel-on line —
  verified in the attachment). QUEUED per the one-bug law (the
  roadmap: beta51 speed, beta52 picker, the version-stamp fix rides a
  diagnostics round).

## (3) THE VERBATIM FINAL CODE (every changed shape — EXTRACTED FROM
THE LIVE FILE by anchor slicing, the beta49 garble class dead)

### 3a. gray() — THE SATURATION BOUND (FIX 1)

```
""")
H.write(r_gray + "\n```\n\n")

H.write("""### 3b. THE PAINT-READ FAMILY + THE AUTOPSY MARKS (FIX 2's engine)

```
""")
H.write(r_help + "\n```\n\n")

H.write("""### 3c. monoOf's SVG branch — THE BRANCH MARKS (sg rides / gv vetoes)

```
""")
H.write(r_svgbranch + "\n```\n\n")

H.write("""### 3d. monoOf's IMG svg-data branch — THE PAINT-READ (the blanket is dead)

```
""")
H.write(r_paintread + "\n```\n\n")

H.write("""### 3e. pixMono — THE px MARKS (the pixel-truth branch tag)

```
""")
H.write(r_pix + "\n```\n\n")

H.write("""### 3f. ridesFlip's named leg — THE mi CENSUS

```
""")
H.write(r_named + "\n```\n\n")

H.write("""### 3g. THE CENSUS + THE AUTOPSY ARRAYS

```
""")
H.write(r_census + "\n```\n\n")

H.write("""### 3h. THE WALK CENSUS + reEval — THE MB DECOMPOSITION

```
""")
H.write(r_walkcensus + "\n```\n\n```\n")
H.write(r_reeval + "\n```\n\n")

H.write("""### 3i. THE DEFER GATE — THE __boltDV LEG

```
""")
H.write(r_defer + "\n```\n\n")

H.write("""### 3j. THE READER TAILS + darkAutopsyJs (the new method)

```
""")
H.write(r_reader + "\n```\n\n```\n")
H.write(r_autopsy + "\n```\n\n")

H.write("""### 3k. BrowserActivity — THE AUTOPSY READBACK LINE

```
""")
H.write(r_ba + "\n```\n\n")

H.write("""## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_logo_probe_beta50.py — the node mock-DOM
harness (the beta49 pattern), extended with the paint-read fixtures
(base64 + utf8 + keyword payloads), the gray-law unit (the LIVE
gray/spreadOf/lumOf spliced out of darkSmartJs and run on the seven
named colors), the census-decomposition readback and the autopsy-array
assertions.**

**RED on the pristine beta49 worktree (the v1.4.37-beta49 tag at
6d84da5, measured live):**

```
""")
H.write("""probe FAIL: case 1: red svg INLINE PRESERVES (the gray saturation bound; the beta49 tree RODE it)
probe FAIL: case 2: red svg DATA: (base64) PRESERVES (the paint-read; the beta49 blanket RODE it)
probe FAIL: case 3: red svg DATA: (utf8 form) PRESERVES (the decodeURIComponent path)
probe FAIL: case 4: vivid keyword svg-data: (fill=red) PRESERVES (the KC map)
ok: case 5: navy stroke svg RIDES (the bound keeps near-black ink — the beta32 guard)
ok: case 6a: white knockout svg RIDES
ok: case 6b: mono gray svg glyph RIDES
ok: case 7: mono svg-data: payload RIDES (mono svg-data glyphs still ride)
probe FAIL: case 8: unreadable svg-data: NOT IC at the walk (preserved — the beta49 tree RODE it at the walk)
probe FAIL: case 8: unreadable svg-data: RIDES via the deferred re-decide (the __boltDV leg)
probe FAIL: case 9a: census mg>=1 (the inline-svg paint-law mono verdicts)
probe FAIL: case 9b: census md>=1 (the svg-data paint-read mono)
probe FAIL: case 9c: census mp>=1 (the pixel-truth mono)
probe FAIL: case 9d: census mi>=1 (the named-wrapper rides)
probe FAIL: case 10a: the autopsy names the sg ride (tag|scheme|branch)
probe FAIL: case 10b: the autopsy names the sd ride + the px ride
probe FAIL: case 10c: the autopsy names the gv preserve with the #FF0000 hex (the gray veto door)
probe FAIL: case 10d: the autopsy names the pr preserve with the #FF0000 hex (the paint-read door)
ok: case 11a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
ok: case 11b: the dur census counts it (the beta49 bucket)
probe FAIL: case 12a: gray(#FF0000) FALSE (the vivid red preserves — THE beta50 law)
probe FAIL: case 12b: gray(#FFFF00) FALSE (the latent twin)
ok: case 12c: gray(#1877F2) FALSE and gray(#833AB4) FALSE (FB/IG stay preserved)
ok: case 12d: gray(#040D33) TRUE (the TDS navy still rides)
ok: case 12e: gray(#FFFFFF) TRUE and gray(#202124) TRUE (white knockout + dark ink ride)
PROBE: RED (the legacy law — the beta49 tree rides the vivid SVG)
```

The honest read: the REGRESSION-GUARD cases (5/6/7 — navy, white
knockout, mono glyph) and the BETA49-LAW cases (11 — FB/IG preserve +
dur) PASS on BOTH trees — the probe proves the blast radius while it
proves the fix; every RED case carries a non-vacuous failing
assertion (cases 1-4 name the rides at the walk; case 8's tell is the
preserved-at-walk sub-assertion; cases 9/10 name the decomposition +
autopsy the beta49 tree never carried; case 12 the live gray law).

**GREEN on this tree:**

```
""")
H.write(probe50 + "\n```\n\n")

H.write("""**The beta49 probe on THIS tree (the regression chain):**

```
""")
H.write(probe49 + "\n```\n\n")

H.write("""## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device
re-test list)

**GOOGLE SEARCH RESULTS:** the YouTube circle RED (face value), FB
white-f WHITE-on-blue, IG gradient its own — no `__boltIC` on any of
the three. The census line DECOMPOSES the mono verdicts by their door:
`dark icons www.google.com small=N ic=N ... mono=<DROPS>
... flg=N unk=N dur=N mg=N md=N mp=N mi=N` — mg names the inline-svg
paint-law monos, md the svg-data paint-read monos, mp the pixel-truth
monos, mi the named-wrapper rides (mono = mg+md+mp exactly). THE
AUTOPSY LINE settles the door on sight: `dark autopsy <host>
ride=<tag>|<scheme>|<branch>|<hex> ... preserved=<tag>|<scheme>|
<branch>|<hex>` — the YouTube fix reads as a PRESERVED entry with
`IMG|dsvg|pr|#FF0000` (the paint-read vetoed a red payload) or
`SVG|inline|gv|#FF0000` (the gray bound vetoed an inline red) — and any
residue names its own door (a ride entry with the red hex is the next
corpse's exact address). A mono svg-data glyph still rides (md>=1 on
mono-icon pages; a mono inline svg still rides through mg).

**UNCHANGED (the frozen set):** the beta32 navy hamburger rides
(#040D33 spread 47 — the probe's case 5); white knockout + dark ink
ride (cases 6a/6b); mono svg glyphs ride (the standing parity
probes); cricinfo force-hold + the flags at face value (the flg/unk
census); TDS light-under-dark-UI; the dhakatribune thumbs (mc/mcl);
github native hold (vp=); youtube/freebuff/anikoto native-site + no
seed line ever again (the disk layer); fullscreen true colors (the fs
dark strip/restore pair); no white pre-load flash (the seed reasons);
the vp tail on every decision line; the audit family; the beta49
raster laws (the beta49 probe still GREEN); Save-diagnostics (.txt) —
all byte-untouched this round (the frozen pins in the ladder
re-verified green).

## (6) THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. **No diagnosis correction this round — the brief held on every
   point** (the gray formula verbatim, the SVG doors verbatim, the
   math reproduced NUMERICALLY against the extracted live functions,
   the log signature re-read from the attachment). Recorded because
   the beta48 precedent demands the check, not because a correction
   was found.
2. **The "which svg door" boundary is named honestly:** the brief
   itself says "the brain infers SVG-gray vs svg-data vs
   named-wrapper; the autopsy settles it" — the static tree cannot
   observe which door the REAL YouTube favicon takes (the DOM shape
   is the field's). The round covers ALL the doors the brief named
   (the gray bound + the paint-read + the mi census) and ships the
   autopsy that settles it in the next log — no disagreement, the
   boundary the brief itself drew.
3. **The probe added a gray-law unit (case 12) beyond the brief's
   cases** — the LIVE gray()/spreadOf()/lumOf() spliced out of
   darkSmartJs and run on the seven named colors, so the law itself
   (not just the walk behavior) is pinned RED/GREEN. The brain's
   numbers were verified independently first
   (scripts/verify_gray_beta50.js — every value reproduced exactly).
4. **The mi bucket naming:** the brief's decomposition named the
   fourth path "named" — landed as cnt.mi latched per element beside
   mg/md/mp (the census line reads mg/md/mp/mi). Same law, the
   letter is the field's shorthand.

## (7) THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) **THE ASK_THE_OWNER SECRET-GATE CORPSE (new):** after the
recycle, setup_toolchain.sh wrote the PLACEHOLDER storePassword value
ASK_THE_OWNER into local.properties — the
secret gate's R1 rule hunts whatever local.properties carries, so it
hunted the PLACEHOLDER and found it in the placeholder-educating
files (secret_scan.py, setup_toolchain.sh, test_v1460.py — 6 hits,
the push DIED). The law: after a recycle, write the REAL password
into local.properties BEFORE the first push (keytool-verify first —
the cert the invariant); the gate was CLEAN the moment the real
value rode the gitignored file. The gate law paid for itself again —
on its own maintainer, again. (b) **THE STALE TRANSFORMS again** (the
standing recycled-sandbox recipe): `.gradle-home/caches/8.9/
transforms` metadata unreadable -> rm the dir, gradle regenerates;
the fresh-cache jar legs (v1426's commonmark/zxing) needed the
compile pre-fetch FIRST + the JDK on PATH. (c) **THE MULTI-LINE
JAVA-STRING RE-PIN CORPSE (new):** the first re-point pass pinned
`if(su.indexOf('data:image/svg')===0){var gm=svgDataMono(su);` —
text that NEVER sits contiguous in the RAW Java source (the paint-
read block spans two string literals); same class for the reader
tails. The v2 pass re-cut every pin to single-line raw substrings
and widened two rides seg windows 1400->2000 (the dur leg sits at
1344+). (d) **THE WRITE-ARTIFACT BACKSLASH (the third of its family):**
the BrowserActivity insertion landed with one extra backslash in the
`res5.replace(\"", "")` escape — caught by javac at the compile
pre-fetch (the release ladder would have caught it later; the
pre-fetch caught it earlier). The beta46 lesson generalizes: run the
compile leg BEFORE the first push, not just before the release.
(e) **THE HANDBACK GARBLE CLASS KILLED AT THE ROOT:** every verbatim
section in THIS handback is EXTRACTED from the live file by anchor
slicing (scripts/build_handback_beta50.py) — the beta49 §3b-d
hand-typed garble the brain flagged cannot recur by construction.
""")
H.close()
print("HANDBACK.md written: %d bytes" % len(open("HANDBACK.md", encoding="utf8").read()))
