# HANDBACK.md — v1.4.37-beta52 (the brain's review channel)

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
                // v1.4.37-beta52 (FIX 1) — THE CHILD-PAINT LAW (the
                //  brain's beta52 brief; the owner's 12-19 log: the
                //  favicon STILL intermittently purple on beta51 — mp=0
                //  md=0 mi=0, every ride svg|inline|sg, so the pixel door
                //  is CLOSED and this is a DIFFERENT door). THE CORPSE:
                //  the child read answered STROKES ONLY — a root-none svg
                //  whose colored paint lives on a child FILL (the
                //  play-button, stroke=none) read childStrokeDark null and
                //  fell to gray(cs.color) = the INHERITED text gray ->
                //  gray TRUE -> rode F -> PURPLE. THE LAW: the child read
                //  is FILLS+STROKES with the beta50 saturation bound — a
                //  VIVID child paint (spread > 64, the beta47 colorful-
                //  never-rides law) answers FALSE (the SVG is CONTENT,
                //  PRESERVED); a DARK child paint (lum < 0.35, spread
                //  <= 64) still answers TRUE (the beta32 dark-ink glyph
                //  rides); a light-inked set answers FALSE (the knockout
                //  class); no painted child at all answers NULL (the
                //  caller falls to gray(cs.color)). The vivid verdict
                //  sets window.__boltVC (the actual vivid paint) so the
                //  caller marks the preserve with the REAL child hex, not
                //  the inherited gray. Bounded (8 painted shapes,
                //  getComputedStyle each). (single-quoted JS only — the
                //  extractor law)
                + "function childPaintDark(el){try{"
                + "try{window.__boltVC=null;}catch(x){}"
                + "var sh=null;try{sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text');}catch(x){}"
                + "if(!sh||!sh.length)return null;"
                + "var seen=0,viv=null,dark=false;"
                + "for(var i=0;i<sh.length&&seen<8;i++){var c=sh[i];"
                + "var fp=null,sp=null;"
                + "try{var c2=getComputedStyle(c);"
                + "if(c2.fill&&c2.fill!=='none')fp=c2.fill;"
                + "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;}catch(x){}"
                + "if(!fp&&!sp)continue;seen++;"
                + "var ps=[];if(fp)ps.push(fp);if(sp)ps.push(sp);"
                + "for(var j=0;j<ps.length;j++){var p1=ps[j];"
                + "var s1=spreadOf(p1);"
                + "if(s1!==null&&s1>64){if(!viv)viv=p1;continue;}"
                + "var l1=lumOf(p1);"
                + "if(l1!==null&&l1<0.35)dark=true;}}"
                + "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}"
                + "if(dark)return true;"
                + "return seen>0?false:null;}catch(e){return null}}"
```

### 3b. childVividHex — THE WATCHDOG SCAN (FIX 2's reader half)

```
                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG (the
                //  diag-as-truth half of the child-paint law; the brain's
                //  blind-autopsy fix): the ride marks record the inherited
                //  gray under 825 gray-glyph rides and the first-8 autopsy
                //  cap was BLIND — the favicon's door never surfaced. The
                //  watchdog re-scans the child paints (to 16 — beyond the
                //  verdict's 8 cap) at the element's FIRST ride mark: a
                //  vivid child paint under a RIDING svg is the corpse
                //  signature — cnt.vr counts it, the first 8 ride into
                //  window.__boltVR for the darkAutopsyJs vividride
                //  segment, and the mark records the ACTUAL vivid hex (the
                //  sg ride names the vivid paint, never the inherited
                //  gray). (single-quoted JS only — the extractor law)
                + "function childVividHex(el){try{"
                + "var sh=null;try{sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text');}catch(x){}"
                + "if(!sh||!sh.length)return null;"
                + "var seen=0;"
                + "for(var i=0;i<sh.length&&seen<16;i++){var c=sh[i];"
                + "var fp=null,sp=null;"
                + "try{var c2=getComputedStyle(c);"
                + "if(c2.fill&&c2.fill!=='none')fp=c2.fill;"
                + "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;}catch(x){}"
                + "if(!fp&&!sp)continue;seen++;"
                + "var ps=[];if(fp)ps.push(fp);if(sp)ps.push(sp);"
                + "for(var j=0;j<ps.length;j++){var p1=ps[j];"
                + "var s1=spreadOf(p1);"
                + "if(s1!==null&&s1>64)return p1;}}"
                + "return null;}catch(e){return null}}"
```

### 3c. monoOf's root-none leg — THE FILLS-BEFORE-GRAY LADDER + THE cp DOOR

```
                // v1.4.37-beta52 (FIX 1) — the root-none fallback consults
                // the child FILLS+STROKES BEFORE gray(cs.color) (the
                // beta52 law): a vivid child fill PRESERVES through the cp
                // door (the autopsy names the REAL vivid hex), a dark
                // child fill/stroke rides, and only the no-painted-child
                // class falls to the inherited gray.
                + "var cdk=childPaintDark(el);"
                + "if(cdk!==null){if(cdk){mark(el,'sg','-');}"
                + "else{var vch=null;try{vch=window.__boltVC;}catch(x){}"
                + "if(vch){markP(el,'cp',hexOf(vch));}}"
                + "return cdk;}"
                + "var gc=gray(cs.color);"
                + "if(gc){mark(el,'sg',hexOf(cs.color));}"
                + "else{markP(el,'gv',hexOf(cs.color));}"
                + "return gc;}"
```

### 3d. mark() — THE VIVID-RIDE WATCHDOG (the ride hex + cnt.vr + __boltVR)

```
                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG: at the
                // element's FIRST ride mark an SVG ride re-scans its child
                // paints (to 16 — the verdict's 8 cap is the gap class):
                // a vivid child paint under a riding svg is the corpse
                // signature — cnt.vr counts it, the first 8 ride into
                // __boltVR for the darkAutopsyJs vividride segment, and
                // the ride mark records the ACTUAL vivid hex (never the
                // inherited gray). IMG rides skip the scan (no children).
                + "if((el.tagName||'').toUpperCase()==='SVG'){"
                + "var vh=childVividHex(el);"
                + "if(vh!==null){hx=hexOf(vh);cnt.vr++;"
                + "if(window.__boltVR&&window.__boltVR.length<8)"
                + "window.__boltVR.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+hx);}}"
                + "if(window.__boltAU&&window.__boltAU.length<8)"
                + "window.__boltAU.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+(hx||'-'));}}"
```

### 3e. darkSvgEl — THE RESCUE PARITY (dark child fills rescue)

```
                // v1.4.37-beta52 (FIX 1) — the child read is now FILLS+
                // STROKES (childPaintDark): a DARK child fill also answers
                // dark (a dark-filled icon the walk missed gets rescued
                // too) and a VIVID child fill answers NOT-dark (a colorful
                // svg is never rescue-inverted — the beta47 law).
                + "if(f===null&&s===null){"
                + "var cdk=childPaintDark(el);"
                + "if(cdk!==null)return cdk;}"
```

### 3f. THE CENSUS + THE ARRAYS (vr replaces cr)

```
                + "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,vr:0};"
                + "try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}"
```

### 3g. THE READBACK TAIL (the vr census beside mg/md/mp/mi)

```
                + "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' vr='+(o.vr||0);"
```

### 3h. darkAutopsyJs — THE VIVIDRIDE SEGMENT (the blind-autopsy fix)

```
    /** v1.4.37-beta50 — THE MONO AUTOPSY READER: darkSmartJs records the
     *  first 8 mono rides (window.__boltAU) and the first 8 NEW-door
     *  preserves (window.__boltAP — the gray-veto gv, the svg-data
     *  paint-read pr and the beta52 child-paint veto cp) as compact
     *  tag|scheme|branch|hex entries; this reader returns them beside
     *  the census line so the next field log names the exact door the
     *  YouTube favicon took (tag, src-scheme, the monoOf branch, the
     *  paint hex — the brain's own autopsy ask, the diag-as-truth law).
     *  v1.4.37-beta52 — THE VIVIDRIDE SEGMENT (the blind-autopsy fix):
     *  the first 8 VIVID rides ride window.__boltVR (a ride whose SVG
     *  carries a vivid child paint — the corpse signature the first-8
     *  ride cap hid under 825 gray glyphs; the ride entry itself now
     *  records the ACTUAL vivid hex, never the inherited gray) and this
     *  reader appends them as vividride= so the favicon's door surfaces
     *  in the next log whatever the gray-ride volume; vr=0 in the census
     *  plus an EMPTY vividride segment is the round's own acceptance.
     *  Privacy-safe: scheme CLASSES and hex colors, never raw URLs.
     *  Empty string when nothing recorded. */
    public static String darkAutopsyJs() {
        return "(function(){try{"
                + "var R=window.__boltAU||[],P=window.__boltAP||[],V=window.__boltVR||[];"
                + "var f=function(a){var o=[];"
                + "for(var i=0;i<a.length&&i<8;i++)o.push(a[i]);"
                + "return o.join(' ');};"
                + "var r=f(R),p=f(P),v=f(V);"
                + "return (r||p||v)?('ride='+(r||'-')+' preserved='+(p||'-')"
                + "+((v)?(' vividride='+v):'')):'';"
                + "}catch(e){return ''}})()";
    }
```

### 3i. THE CRISP ROLLBACK SITES (the nine retirements, each with its
dated note — the CSS rule, the walk vars, svgMedia, the walk pin, the
reader method, the BA line; the census/arrays/tail retirements ride 3f/3g)

```
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the
                //  beta51 crisp CSS rule RETIRES (the whole __boltCR arm —
                //  image-rendering + will-change:filter + translateZ(0)).
                //  The owner DROPPED the blur ask after the beta51 A/B:
                //  no crisp gain by the eye, and the forced composited
                //  layers cost memory on the 3GB RMX2020 at ~100 tabs.
                //  The counter-filter F^-1 stays (architectural); the
                //  preserved-SVG softness is accepted as-is.
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK (the
                //  owner DROPPED the blur ask; the beta51 A/B measured):
                //  the whole __boltCR arm RETIRES — the composited layers
                //  (translateZ(0) + will-change:filter) cost memory on the
                //  3GB RMX2020 at ~100 tabs and the owner's eye saw NO
                //  crisp gain; the CR class var, the svgMedia scope test,
                //  the walk pin, the cr census, the __boltCRE sample, the
                //  darkSvgCrispJs reader and the 'dark svgcrisp' line all
                //  go in this round. The color law rides untouched.
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: svgMedia
                //  (the beta51 crisp scope test) RETIRES with the whole
                //  __boltCR arm — the composited-layer cost bought no crisp
                //  gain (the owner's eye; the 12-19 drop). No behavior rides
                //  this function after the rollback — the pin is gone.
                // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the
                //  beta51 __boltCR walk pin RETIRES (the whole measured
                //  experiment — the owner dropped the blur ask; the
                //  composited-layer memory cost on the 3GB device bought
                //  no crisp gain). This block is now empty by design.
    // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the beta51
    //  darkSvgCrispJs reader RETIRES with the whole __boltCR arm (the
    //  owner dropped the blur ask; the composited-layer memory cost
    //  bought no crisp gain). No evaluateJavascript rides this method
    //  after the rollback; check_dark_js drops it from the standing
    //  syntax-gate list the same round.
                    // v1.4.37-beta52 (FIX 3) — THE CRISP ROLLBACK: the
                    // beta51 'dark svgcrisp' readback line RETIRES with
                    // the whole __boltCR arm (the owner dropped the blur
                    // ask after the beta51 A/B — no crisp gain by the
                    // eye, and the forced composited layers cost memory
                    // on the 3GB device at ~100 tabs). The autopsy line
                    // above (now with the vividride segment) remains the
                    // round's diag channel.
```

### 3j. check_dark_js — THE STANDING SYNTAX GATE (the retired reader
drops; darkSmartJs still node-checks the edited monoOf/childPaintDark)

```
for name in ("darkProbeJs", "darkSmartJs", "darkClearJs",
             "styleRemoveJs", "darkCountJs", "darkIsNowJs",
             "darkVpReadJs", "darkSpaProbeJs", "darkSchemeJs",
             "darkAutopsyJs"):  # v1.4.37-beta52 — darkSvgCrispJs RETIRES
    # with the crisp rollback (the owner dropped blur; the method no
    # longer rides evaluateJavascript); darkSmartJs itself still carries
    # the edited monoOf/childPaintDark through this standing gate (the
    # beta52 brief's node-check ask). Every dark JS method that rides
    # evaluateJavascript is node-checked — a dead probe never ships twice.
    check(name, extract(name))
```

### 3k. THE DATED RE-POINTS (the beta51 probe's crisp cases + the
beta32 gate's sampler name; the full re-point set: v1452 name/selector/
both call sites, v1423/1424/1425/1426/1449/1469/1470 census+readback,
v1470 arrays, v1471 section B -> the rollback law)

```
    t('case 8a: NO __boltCR on the preserved svg-data IMG (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back — the owner dropped blur)',
    ("case 0f: the readback tail carries vr NOT cr (v1.4.37-beta52 re-point (2026-12-19): the vivid-ride census — the beta52 law)",
need("function childPaintDark(el)" in MH,  # v1.4.37-beta52 re-point (2026-12-19): the child read is FILLS+STROKES (the beta52 child-paint law; the old name retired)
```

The v1471 section B re-point (the crisp pins -> the rollback law):

```
print("B. THE CRISP ROLLBACK (v1.4.37-beta52 re-point, 2026-12-19 — the owner DROPPED")
print("   blur after the beta51 A/B: no crisp gain by the eye, and the forced")
print("   composited layers cost memory on the 3GB RMX2020 at ~100 tabs)")
need(".__boltCR{" not in MH and "image-rendering:crisp-edges" not in MH
     and "transform:translateZ(0);}" not in MH,
     "the crisp CSS rule is GONE (the whole __boltCR arm retired)")
need("MC='__boltMC';var n=0;" in MH and "CR='__boltCR'" not in MH,
     "the CR class var is GONE from the walk's constants")
need("function svgMedia(el){try{" not in MH,
     "the svgMedia scope test is GONE (no crisp arm left to scope)")
need("el.__boltCRm=1" not in MH and "window.__boltCRE" not in MH,
     "the CR walk pin + the __boltCRE sample are GONE")
need("mi:0,vr:0};" in MH,
     "the census carries vr:0 (the vivid-ride count — the beta52 diag half)")
need("window.__boltVR=[]" in MH,
     "the __boltVR watchdog sample inits beside the autopsy arrays")
need("' mi='+(o.mi||0)+' vr='+(o.vr||0);" in MH,
     "the dark icons readback carries the vr tail (the cr tail retired)")
need("public static String darkSvgCrispJs" not in MH,
     "the darkSvgCrispJs reader method is GONE from MediaHook")
need("MediaHook.darkSvgCrispJs()" not in BA,
     "the BrowserActivity svgcrisp line is GONE")
need('"darkSvgCrispJs"' not in rd("scripts/check_dark_js.py"),
     "check_dark_js drops the retired reader from the standing syntax gate")
print("B2. THE BETA52 CHILD-PAINT LAW (the color half this gate now pins)")
need("function childPaintDark(el){try{" in MH
     and "if(c2.fill&&c2.fill!=='none')fp=c2.fill;" in MH,
     "the child read is FILLS+STROKES (the root-none fallback consults child fills)")
need("if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in MH,
     "the vivid veto (spread > 64) preserves the SVG (the cp door)")
need("markP(el,'cp',hexOf(vch));" in MH,
     "the cp preserve mark carries the REAL vivid hex (the autopsy names it)")
need("function childVividHex(el){try{" in MH
     and "hx=hexOf(vh);cnt.vr++;" in MH
     and "window.__boltVR.push(" in MH,
     "the vivid-ride watchdog rides the mark (vr + __boltVR + the vivid hex)")
need("var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:800],
     "the rescue's darkSvgEl rides the child-paint read too")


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
THE SVG PROBE (darkSmartJs walk + the child-paint law + the vivid-ride watchdog):
probe FAIL: case 1: root-none inline SVG + red child FILL PRESERVES (the child-paint veto; the beta51 tree rode it via gray(cs.color) — PURPLE)
  probe FAIL: case 2: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)
  ok: case 2b: no vivid ride in this doc (vr=0 — the acceptance line)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard)
  probe FAIL: case 5: a light child fill preserves at face value (the knockout class — the beta32 stroke-law semantics, now the fill law too)
  ok: case 6a: the 8-dark + vivid-9th svg RIDES (the verdict caps at 8 painted children — the gap class)
  probe FAIL: case 6b: the watchdog counts it (cnt.vr >= 1 — the corpse signature surfaces)
  probe FAIL: case 6c: the __boltVR sample names it with the vivid hex
  probe FAIL: case 6d: the RIDE MARK records the ACTUAL vivid hex (never the inherited gray)
  ok: case 7a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 8a: navy ROOT-stroke svg rides (the beta32 guard)
  ok: case 8b: white ROOT-fill knockout rides
  ok: case 8c: dark ROOT-fill ink rides
  ok: case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)
  ok: case 8e: mono svg-data glyph RIDES (the frozen beta50 law)
  ok: case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 8g: the dur census counts it (the beta49 bucket)
  probe FAIL: case 8h: NO __boltCR class anywhere (the crisp arm rolled back)
  ok: case 11: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)
  probe FAIL: case 10a: the reader appends the vividride segment with the vivid hex
  ok: case 10b: the reader omits the vividride segment when the watchdog never fired
  probe FAIL: case 0a: childPaintDark rides the walk (the fills+strokes child read)
  probe FAIL: case 0b: the vivid veto + the __boltVC side-channel ride it
  probe FAIL: case 0c: childVividHex rides the watchdog (the 16-cap scan)
  probe FAIL: case 0d: the root-none leg consults child FILLS BEFORE gray(cs.color) + the cp door
  probe FAIL: case 0e: the mark watchdog counts vr + samples __boltVR + records the vivid hex
  probe FAIL: case 0f: the census carries vr:0 (the vivid-ride count)
  probe FAIL: case 0g: the readback tail carries the vr census beside mg/md/mp/mi
  probe FAIL: case 0h: the autopsy reader carries the vividride segment
  probe FAIL: case 0i: the crisp CSS rule is GONE (the beta51 experiment retired)
  probe FAIL: case 0j: the svgMedia scope test + the CR var + the walk pin are GONE
  probe FAIL: case 0k: the darkSvgCrispJs reader + the BA svgcrisp line are GONE
  probe FAIL: case 0l: check_dark_js drops darkSvgCrispJs from the standing syntax gate
  probe FAIL: case 0m: darkSvgEl rides the child-paint read too (the rescue parity)
PROBE: RED (the beta51 tree rides the root-none child-FILL favicon through the inherited gray)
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
THE SVG PROBE (darkSmartJs walk + the child-paint law + the vivid-ride watchdog):
ok: case 1: root-none inline SVG + red child FILL PRESERVES (the child-paint veto; the beta51 tree rode it via gray(cs.color) — PURPLE)
  ok: case 2: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)
  ok: case 2b: no vivid ride in this doc (vr=0 — the acceptance line)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard)
  ok: case 5: a light child fill preserves at face value (the knockout class — the beta32 stroke-law semantics, now the fill law too)
  ok: case 6a: the 8-dark + vivid-9th svg RIDES (the verdict caps at 8 painted children — the gap class)
  ok: case 6b: the watchdog counts it (cnt.vr >= 1 — the corpse signature surfaces)
  ok: case 6c: the __boltVR sample names it with the vivid hex
  ok: case 6d: the RIDE MARK records the ACTUAL vivid hex (never the inherited gray)
  ok: case 7a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 8a: navy ROOT-stroke svg rides (the beta32 guard)
  ok: case 8b: white ROOT-fill knockout rides
  ok: case 8c: dark ROOT-fill ink rides
  ok: case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)
  ok: case 8e: mono svg-data glyph RIDES (the frozen beta50 law)
  ok: case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 8g: the dur census counts it (the beta49 bucket)
  ok: case 8h: NO __boltCR class anywhere (the crisp arm rolled back)
  ok: case 11: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)
  ok: case 10a: the reader appends the vividride segment with the vivid hex
  ok: case 10b: the reader omits the vividride segment when the watchdog never fired
  ok: case 0a: childPaintDark rides the walk (the fills+strokes child read)
  ok: case 0b: the vivid veto + the __boltVC side-channel ride it
  ok: case 0c: childVividHex rides the watchdog (the 16-cap scan)
  ok: case 0d: the root-none leg consults child FILLS BEFORE gray(cs.color) + the cp door
  ok: case 0e: the mark watchdog counts vr + samples __boltVR + records the vivid hex
  ok: case 0f: the census carries vr:0 (the vivid-ride count)
  ok: case 0g: the readback tail carries the vr census beside mg/md/mp/mi
  ok: case 0h: the autopsy reader carries the vividride segment
  ok: case 0i: the crisp CSS rule is GONE (the beta51 experiment retired)
  ok: case 0j: the svgMedia scope test + the CR var + the walk pin are GONE
  ok: case 0k: the darkSvgCrispJs reader + the BA svgcrisp line are GONE
  ok: case 0l: check_dark_js drops darkSvgCrispJs from the standing syntax gate
  ok: case 0m: darkSvgEl rides the child-paint read too (the rescue parity)
PROBE: GREEN (the beta52 law holds)
```

**The beta51 probe on THIS tree (the regression chain — the crisp
cases dated re-pointed to the rollback law):**

```
THE SVG PROBE (darkSmartJs walk + the vector-first law + the crisp arm):
ok: case 1: decoded red svg-data + MONO pixel context PRESERVES (the vector-first law; the beta50 tree rode it — PURPLE)
  ok: case 2: the pixel cache never samples/caches an svg-data src
  ok: case 3: the SAME red svg-data with a COLORFUL sample PRESERVES (the pair half — determinism)
  ok: case 4: the remote-.svg wordmark RIDES through pixLogo (the beta30/31 dailystar law — the skip never over-reaches)
  ok: case 5: mono svg-data payload RIDES (mono svg-data glyphs still ride — the frozen beta50 law)
  ok: case 6a: navy stroke svg RIDES (the beta32 guard)
  ok: case 6b: white knockout svg RIDES
  ok: case 6c: dark ink svg RIDES
  ok: case 7a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 7b: the dur census counts it (the beta49 bucket)
  ok: case 8a: NO __boltCR on the preserved svg-data IMG (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back — the owner dropped blur)
  ok: case 8b: NO __boltCR on the preserved inline svg (the gv door) (v1.4.37-beta52 re-point (2026-12-19): the rollback law)
  ok: case 8c: NO __boltCR on the RIDER (filter:none — no double raster)
  ok: case 8d: NO __boltCR on RASTER media (the FB/IG class stays out of the crisp arm)
  ok: case 8e: the cr census is RETIRED (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no cr key)
  ok: case 8f: the __boltCRE sample array is RETIRED (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no array)
  ok: case 8g: the preserved list keeps the paint-read door (the beta50 autopsy law intact)
  ok: case 8h: the darkSvgCrispJs reader is RETIRED (the rollback law)
  ok: case 10a: lenient (url-safe) red svg-data NOT IC at the walk (preserved — the strict atob was mute)
  ok: case 10a: lenient red svg-data PRESERVES through the deferred re-decide (the lenient decode + the paint-read; the beta50 tree RODE it through the pixel sample — PURPLE)
  ok: case 10b: lenient mono svg-data RIDES through the lenient paint-read (mono glyphs still ride)
  ok: case 10c: the pixel cache never held either lenient svg-data src
  ok: case 9a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 9b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 9c: the cr census is RETIRED in the mixed doc (v1.4.37-beta52 re-point (2026-12-19): no vivid ride here — the favicon class preserves)
  ok: case 0a: the crisp CSS rule is GONE (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back)
  ok: case 0b: the layer knobs are GONE (v1.4.37-beta52 re-point (2026-12-19): the rollback — no composited layers)
  ok: case 0c: the BrowserActivity 'dark svgcrisp' line is GONE (v1.4.37-beta52 re-point (2026-12-19): the rollback)
  ok: case 0d: pixMono skips svg sources BEFORE the cache read (the vector-first anchor)
  ok: case 0e: the CR pin law is GONE (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no walk pin)
  ok: case 0f: the readback tail carries vr NOT cr (v1.4.37-beta52 re-point (2026-12-19): the vivid-ride census — the beta52 law)
PROBE: GREEN (the beta51 law holds)
```

**The beta50 probe on THIS tree (the paint-read + gray law hold):**

```
THE LOGO PROBE (darkSmartJs walk + the paint-read + the gray law):
ok: case 1: red svg INLINE PRESERVES (the gray saturation bound; the beta49 tree RODE it)
  ok: case 2: red svg DATA: (base64) PRESERVES (the paint-read; the beta49 blanket RODE it)
  ok: case 3: red svg DATA: (utf8 form) PRESERVES (the decodeURIComponent path)
  ok: case 4: vivid keyword svg-data: (fill=red) PRESERVES (the KC map)
  ok: case 5: navy stroke svg RIDES (the bound keeps near-black ink — the beta32 guard)
  ok: case 6a: white knockout svg RIDES
  ok: case 6b: mono gray svg glyph RIDES
  ok: case 7: mono svg-data: payload RIDES (mono svg-data glyphs still ride)
  ok: case 8: unreadable svg-data: NOT IC at the walk (preserved — the beta49 tree RODE it at the walk)
  ok: case 8: unreadable svg-data: STAYS PRESERVED through the deferred re-decide (the beta51 vector-first law — the pixels never speak for SVG)
  ok: case 9a: census mg>=1 (the inline-svg paint-law mono verdicts)
  ok: case 9b: census md>=1 (the svg-data paint-read mono)
  ok: case 9c: census mp>=1 (the pixel-truth mono)
  ok: case 9d: census mi>=1 (the named-wrapper rides)
  ok: case 10a: the autopsy names the sg ride (tag|scheme|branch)
  ok: case 10b: the autopsy names the sd ride + the px ride
  ok: case 10c: the autopsy names the gv preserve with the #FF0000 hex (the gray veto door)
  ok: case 10d: the autopsy names the pr preserve with the #FF0000 hex (the paint-read door)
  ok: case 11a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 11b: the dur census counts it (the beta49 bucket)
  ok: case 12a: gray(#FF0000) FALSE (the vivid red preserves — THE beta50 law)
  ok: case 12b: gray(#FFFF00) FALSE (the latent twin)
  ok: case 12c: gray(#1877F2) FALSE and gray(#833AB4) FALSE (FB/IG stay preserved)
  ok: case 12d: gray(#040D33) TRUE (the TDS navy still rides)
  ok: case 12e: gray(#FFFFFF) TRUE and gray(#202124) TRUE (white knockout + dark ink ride)
PROBE: GREEN (the beta50 law holds)
```

**The beta49 probe on THIS tree (FB/IG hold):**

```
THE LOGO PROBE (darkSmartJs walk + the deferred re-decide):
ok: case 1: colorful raster data: undecoded PRESERVES (no IC — the beta49 fix; the beta48 tree RODE it)
  ok: case 1: the dur census counts the raster-data unknown preserved
  ok: case 2: mono svg data: RIDES (the vector half keeps the mono claim)
  ok: case 3: mono raster data: icon-named wrapper RIDES (the named leg before the census)
  ok: case 4: decoded colorful raster data: PRESERVES (the pixel truth answered false)
  ok: case 4: no dur census (the pixels answered — not the unknown class)
  ok: case 5: decoded mono raster data: NOT IC at the walk (preserved — the fix)
  ok: case 5: decoded mono raster data: RIDES via the deferred re-decide (late>=1)
  ok: case 6: budget-exhausted decoded raster data: preserved at the walk (pixMono null at the dead budget)
  ok: case 6: the re-pass budget reset re-samples it -> RIDES (the stranding corpse dead)
  ok: case 6: the sampler actually sampled at the 1s sweep (pix= the sweep's own count — the readback moment)
  ok: case 6: the ride SURVIVES the 3s sweep (the IC latch — no churn)
PROBE: GREEN (the beta49 law holds)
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
  closer `}, 2500);` + the inner catch) — the Kotlin half failed to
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
