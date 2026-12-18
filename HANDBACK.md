# HANDBACK.md — v1.4.37-beta51 (the brain's review channel)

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
                // v1.4.37-beta51 (FIX 1) — THE VECTOR-FIRST SVG LAW (the
                // brain's beta51 brief; the owner's 12-18 19:46-19:50 log:
                // the YouTube favicon intermittently PURPLE again — the
                // 19:49:02 sweep reads mp=231 pixel-mono verdicts on
                // google and the preserved list LOST IMG|dsvg|pr|#EA4335).
                // THE CORPSE: monoOf's IMG ladder runs pixMono BEFORE the
                // svg-data paint-read, and pixMono never skipped SVG — it
                // drawImage-rasterized the SVG-data IMG to a 24x24 canvas
                // (>= 8 percent saturated = colorful else MONO) and CACHED
                // the verdict per-src (__boltPixCache): a flaky raster
                // sample (transparent padding / currentColor / anti-alias
                // at 24 px) returned MONO and OVERRIDED the deterministic
                // paint-read -> the red SVG rode F -> PURPLE; when the
                // sample read colorful — or null at the budget — the
                // paint-read preserved it -> RED — the oscillation, one
                // root: SVG handled as RASTER. THE LAW: the pixel sampler
                // NEVER touches a VECTOR source — pixMono returns null
                // BEFORE the cache read (an svg-data src is never sampled,
                // never cached, never re-decided by pixels); the svg-data
                // paint-read (svgDataMono — the declared paints) plus the
                // inline gray() paint law ARE the SVG authority, determin-
                // istic across walks and states. pixLogo (the remote-.svg
                // 65..384 wordmark band, the beta30/31 dailystar law) is
                // a DIFFERENT sampler for a different class — untouched.
                // (no double quotes in body comments — check_dark_js)
                + "if(su.indexOf('data:image/svg')===0)return null;"
```

### 3b. svgDataMono — THE LENIENT DECODE (FIX 1b, the round's own
completion: the paint-read must read everything the BROWSER reads)

```
                // v1.4.37-beta51 (P1b) — THE LENIENT DECODE (the beta51
                // completion the round's own probe caught): the pixel
                // authority for SVG is retired (pixMono skips svg-data
                // — the vector-first law), so the paint-read is the ONLY
                // voice, and beta50's strict atob was STRICTER THAN THE
                // BROWSER: a payload the BROWSER decodes leniently (the
                // url-safe alphabet -/_ , embedded whitespace, missing
                // padding) left the paint-read mute -> the glyph strand-
                // ed preserved (black-on-black, the faint-glyph class).
                // THE LAW: clean the base64 BEFORE atob — translate the
                // url-safe pair, strip every foreign char, drop the
                // impossible %4===1 tail, pad to the length — the paint-
                // read now succeeds exactly where the browser does; what
                // STILL fails is undecodable for the browser too (no
                // pixels either) and preserves honestly at face value.
                + "if(hdr.indexOf('base64')>=0){"
                + "var raw=(''+su.slice(c+1)).replace(/-/g,'+').replace(/_/g,'/');"
                + "raw=raw.replace(/[^A-Za-z0-9+\\/=]/g,'');"
                + "var m4=raw.length%4;"
                + "if(m4===1)raw=raw.slice(0,raw.length-1);"
                + "m4=raw.length%4;"
                + "if(m4===2)raw=raw+'==';else if(m4===3)raw=raw+'=';"
                + "try{pay=atob(raw);}catch(x){return null}}"
```

### 3c. svgMedia — THE CRISP SCOPE TEST (FIX 2's gate)

```
                // v1.4.37-beta51 (FIX 2) — THE SVG-MEDIA TEST (the crisp
                // experiment's scope): an IMG whose src is an svg-data URI
                // or a remote .svg URL, or an inline SVG element — the
                // vector-rendered media the counter-filter double-raster
                // softens. Strict on purpose: raster media (png/jpg
                // favicons, the FB/IG class beta49 fixed) stays OUT of the
                // crisp arm; riders are OUT too (filter:none already —
                // they never meet the counter). (single-quoted JS only)
                + "function svgMedia(el){try{"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t==='SVG')return true;"
                + "if(t!=='IMG')return false;"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "if(!su)return false;"
                + "if(su.indexOf('data:image/svg')===0)return true;"
                + "var up='';try{up=su.split('?')[0].toLowerCase();}catch(x){}"
                + "return up.length>4&&up.indexOf('.svg')===up.length-4;"
                + "}catch(e){return false}}"
```

### 3d. THE CLASS VAR + THE CENSUS + THE SAMPLE ARRAY

```
                + "var DK='__boltDK',NI='__boltNI',SV='__boltSV',IC='__boltIC',IF='__boltIF',MC='__boltMC',CR='__boltCR';var n=0;"
                + "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,cr:0};"
                + "try{window.__boltAU=[];window.__boltAP=[];window.__boltCRE=[];}catch(x){}"
```

### 3e. darkFallbackCss — THE CRISP CSS RULE (render hints only)

```
                // v1.4.37-beta51 (FIX 2) — THE CRISP-SVG EXPERIMENT (the
                // blur half of the SVG-as-raster root, the brain's beta51
                // brief): a PRESERVED SVG medium keeps the type-selector
                // counter F^-1 under the root F — Chromium rasterizes the
                // vector into a filtered layer, then the root F raster-
                // izes the page again: a DOUBLE resample of a tiny vector
                // icon softens it. The walk pins __boltCR on every
                // PRESERVED svg medium (svgMedia: svg-data IMG, remote
                // .svg IMG, inline SVG) and THIS rule adds the crisp
                // knobs — image-rendering (nearest-neighbor scaling on
                // the resample: -webkit-optimize-contrast the legacy
                // alias, crisp-edges the standard spelling — the last
                // valid one wins) + translateZ(0)/will-change (its own
                // composited layer so the element rasterizes at device
                // resolution before the filter passes). RENDER HINTS
                // ONLY — no filter, no color, no !important: the beta51
                // color law (pixMono skips SVG) cannot regress through
                // this rule. The dark svgcrisp diag (darkSvgCrispJs)
                // measures the mechanism — rendered CSS size vs the SVG
                // intrinsic size vs the device DPR + the computed filter —
                // and the next log + the owner's eye name whether the
                // experiment KEEPS or rolls back (the counter-filter is
                // architectural; the crisp gain is NOT guaranteed).
                + ".__boltCR{image-rendering:-webkit-optimize-contrast;"
                + "image-rendering:crisp-edges;will-change:filter;"
                + "transform:translateZ(0);}"
```

### 3f. THE WALK — THE CRISP MARK (the __boltCR pin)

```
                // v1.4.37-beta51 (FIX 2) — THE CRISP MARK (the measured
                // experiment's walk half): every PRESERVED svg medium
                // (svgMedia: the svg-data IMG, the remote .svg IMG, the
                // inline SVG that gray-vetoed) keeps the counter F^-1 —
                // the double-raster blur class; the walk latches __boltCR
                // (render hints only, the CSS rule above) and counts it
                // (cnt.cr, once per element through __boltCRm) + records
                // the first 8 elements into __boltCRE for the darkSvgCrisp
                // reader (the mechanism's numbers). Riders never reach
                // this leg (filter:none, no counter, no double raster);
                // raster media never matches svgMedia.
                + "try{if(!el.__boltCRm&&svgMedia(el)){el.__boltCRm=1;el.classList.add(CR);cnt.cr++;"
                + "if(window.__boltCRE&&window.__boltCRE.length<8)window.__boltCRE.push(el);}}catch(x){}"
```

### 3g. THE CENSUS READBACK — the cr tail

```
                + "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' cr='+(o.cr||0);"
```

### 3h. darkSvgCrispJs — THE READER (the mechanism numbers)

```
    /** v1.4.37-beta51 — THE SVG-CRISP READER (the measured experiment's
     *  diag half): the walk pins __boltCR on every PRESERVED svg medium
     *  and records the first 8 in window.__boltCRE; this reader formats
     *  each — tag, the RENDERED CSS size, the SVG INTRINSIC size, the
     *  device DPR, the COMPUTED filter class (ct = the F^-1 counter /
     *  no = none / own = a site filter) — so the next field log names
     *  the raster-scale mechanism behind the preserved-SVG blur (CSS
     *  size vs intrinsic size vs DPR) and the A/B crisp experiment
     *  (image-rendering + translateZ(0)) gets its numbers. Privacy-safe:
     *  sizes and classes, never URLs. Empty string when nothing is
     *  recorded. (single-quoted JS only — the extractor law) */
    public static String darkSvgCrispJs() {
        return "(function(){try{"
                + "var E=window.__boltCRE||[];"
                + "var o=[];"
                + "for(var i=0;i<E.length&&i<8;i++){var el=E[i];"
                + "var t='?',w=0,h=0,nw=0,nh=0,dpr=1,fl='?';"
                + "try{t=(el.tagName||'?');}catch(x){}"
                + "try{var r=el.getBoundingClientRect();"
                + "w=Math.round(r.width);h=Math.round(r.height);}catch(x){}"
                + "try{nw=el.naturalWidth||0;nh=el.naturalHeight||0;}catch(x){}"
                + "if(!nw){try{nw=parseFloat(el.getAttribute&&el.getAttribute('width'))||0;"
                + "nh=parseFloat(el.getAttribute&&el.getAttribute('height'))||0;}catch(x){}}"
                + "try{dpr=window.devicePixelRatio||1;}catch(x){}"
                + "var dr=Math.round(dpr*100)/100;"
                + "try{var f=getComputedStyle(el).filter||'none';"
                + "fl=((''+f).indexOf('invert')>=0)?'ct':((''+f==='none')?'no':'own');}catch(x){}"
                + "o.push(t+'|'+w+'x'+h+'|'+(nw?nw+'x'+nh:'-')+'|dpr'+dr+'|'+fl);}"
                + "return o.length?o.join(' '):'';"
                + "}catch(e){return ''}})()";
    }
```

### 3i. BrowserActivity — THE SVGCRISP READBACK LINE

```
                    // v1.4.37-beta51 — THE SVG-CRISP READBACK (the
                    // measured-experiment half of the brain's beta51
                    // brief): the walk pinned __boltCR on the preserved
                    // SVG media; this line reports each one's rendered
                    // CSS size vs the SVG intrinsic size vs the device
                    // DPR plus the computed filter class (ct/no/own) —
                    // the numbers that confirm the double-raster
                    // mechanism behind the preserved-SVG blur and
                    // measure the A/B crisp experiment (image-rendering
                    // + translateZ(0)) against it.
                    w.evaluateJavascript(MediaHook.darkSvgCrispJs(), res6 -> {
                        try {
                            String a = res6 == null ? "" : res6.replace("\"", "");
                            if (!a.isEmpty()) {
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark svgcrisp " + host + " " + a);
                            }
                        } catch (Throwable ignored) {}
                    });
```

### 3j. check_dark_js — THE STANDING SYNTAX GATE WIDENS

```
             "darkAutopsyJs",
             "darkSvgCrispJs"):  # v1.4.37-beta51 — the crisp reader joins
    # the standing syntax gate (every dark JS method that rides
    # evaluateJavascript is node-checked — a dead probe never ships twice)
    
```

### 3k. The beta50 probe's case-8 re-point (the pixel re-decide
retired; the no-authority class preserves)

```
    // v1.4.37-beta51 re-point (2026-12-18): THE PIXEL AUTHORITY FOR SVG
    // IS RETIRED (the vector-first law — pixMono skips data:image/svg,
    // never samples, never caches) — the deferred re-decide of an
    // UNREADABLE payload (the __boltDV class) can no longer ride through
    // the raster sample; with the lenient decode what still fails atob is
    // undecodable for the browser too (no pixels, no paints) and honestly
    // PRESERVES at face value across every re-pass. The ride-through-
    // pixels assertion this case pinned was the beta51 corpse itself.
    t('case 8: unreadable svg-data: STAYS PRESERVED through the deferred re-decide (the beta51 vector-first law — the pixels never speak for SVG)',
      !fav.classList.contains('__boltIC')
      && fav.__boltDV === 1
      && !((fav.src) in (w.__boltPixCache || {})));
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
THE SVG PROBE (darkSmartJs walk + the vector-first law + the crisp arm):
probe FAIL: case 1: decoded red svg-data + MONO pixel context PRESERVES (the vector-first law; the beta50 tree rode it — PURPLE)
  probe FAIL: case 2: the pixel cache never samples/caches an svg-data src
  ok: case 3: the SAME red svg-data with a COLORFUL sample PRESERVES (the pair half — determinism)
  ok: case 4: the remote-.svg wordmark RIDES through pixLogo (the beta30/31 dailystar law — the skip never over-reaches)
  ok: case 5: mono svg-data payload RIDES (mono svg-data glyphs still ride — the frozen beta50 law)
  ok: case 6a: navy stroke svg RIDES (the beta32 guard)
  ok: case 6b: white knockout svg RIDES
  ok: case 6c: dark ink svg RIDES
  ok: case 7a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 7b: the dur census counts it (the beta49 bucket)
  probe FAIL: case 8a: the walk pins __boltCR on the preserved svg-data IMG
  probe FAIL: case 8b: the walk pins __boltCR on the preserved inline svg (the gv door)
  ok: case 8c: NO __boltCR on the RIDER (filter:none — no double raster)
  ok: case 8d: NO __boltCR on RASTER media (the FB/IG class stays out of the crisp arm)
  probe FAIL: case 8e: the cr census counts the crisp marks (latched per element)
  probe FAIL: case 8f: the __boltCRE sample array carries the elements (<= 8)
  probe FAIL: case 8g: the preserved list keeps the paint-read door (the beta50 autopsy law intact)
  probe FAIL: case 8h: the reader formats tag|css|nat|dpr|flt (ct under the counter)
  probe FAIL: case 8i: the reader names the inline svg with the intrinsic dash (no naturalWidth on SVG)
  probe FAIL: case 8j: the reader reads the no-filter class (no = none)
  ok: case 10a: lenient (url-safe) red svg-data NOT IC at the walk (preserved — the strict atob was mute)
  probe FAIL: case 10a: lenient red svg-data PRESERVES through the deferred re-decide (the lenient decode + the paint-read; the beta50 tree RODE it through the pixel sample — PURPLE)
  ok: case 10b: lenient mono svg-data RIDES through the lenient paint-read (mono glyphs still ride)
  probe FAIL: case 10c: the pixel cache never held either lenient svg-data src
  ok: case 9a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 9b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  probe FAIL: case 9c: the cr census still counts a preserved svg medium in this mixed doc
  probe FAIL: case 0a: the crisp CSS rule rides darkFallbackCss (.__boltCR image-rendering)
  probe FAIL: case 0b: the crisp CSS carries the layer knobs (translateZ(0) + will-change:filter)
  probe FAIL: case 0c: the BrowserActivity 'dark svgcrisp' readback line rides beside the autopsy
  probe FAIL: case 0d: pixMono skips svg sources BEFORE the cache read (the vector-first anchor)
  probe FAIL: case 0e: the walk carries the CR pin law (the __boltCRm latch + cnt.cr)
  probe FAIL: case 0f: the dark icons readback tail carries the cr census beside mg/md/mp/mi
PROBE: RED (the legacy law — the beta50 tree rides the flaky SVG sample)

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
  ok: case 8a: the walk pins __boltCR on the preserved svg-data IMG
  ok: case 8b: the walk pins __boltCR on the preserved inline svg (the gv door)
  ok: case 8c: NO __boltCR on the RIDER (filter:none — no double raster)
  ok: case 8d: NO __boltCR on RASTER media (the FB/IG class stays out of the crisp arm)
  ok: case 8e: the cr census counts the crisp marks (latched per element)
  ok: case 8f: the __boltCRE sample array carries the elements (<= 8)
  ok: case 8g: the preserved list keeps the paint-read door (the beta50 autopsy law intact)
  ok: case 8h: the reader formats tag|css|nat|dpr|flt (ct under the counter)
  ok: case 8i: the reader names the inline svg with the intrinsic dash (no naturalWidth on SVG)
  ok: case 8j: the reader reads the no-filter class (no = none)
  ok: case 10a: lenient (url-safe) red svg-data NOT IC at the walk (preserved — the strict atob was mute)
  ok: case 10a: lenient red svg-data PRESERVES through the deferred re-decide (the lenient decode + the paint-read; the beta50 tree RODE it through the pixel sample — PURPLE)
  ok: case 10b: lenient mono svg-data RIDES through the lenient paint-read (mono glyphs still ride)
  ok: case 10c: the pixel cache never held either lenient svg-data src
  ok: case 9a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 9b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 9c: the cr census still counts a preserved svg medium in this mixed doc
  ok: case 0a: the crisp CSS rule rides darkFallbackCss (.__boltCR image-rendering)
  ok: case 0b: the crisp CSS carries the layer knobs (translateZ(0) + will-change:filter)
  ok: case 0c: the BrowserActivity 'dark svgcrisp' readback line rides beside the autopsy
  ok: case 0d: pixMono skips svg sources BEFORE the cache read (the vector-first anchor)
  ok: case 0e: the walk carries the CR pin law (the __boltCRm latch + cnt.cr)
  ok: case 0f: the dark icons readback tail carries the cr census beside mg/md/mp/mi
PROBE: GREEN (the beta51 law holds)

```

**The beta50 probe on THIS tree (the regression chain — case 8
re-pointed with the dated note):**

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

(a) **THE \/ WRITE-ARTIFACT (the beta50 corpse class, caught AGAIN by
the compile leg before the push):** the lenient-decode line landed with
`\/` written as `\/`-intended but as a raw `\/` in the JAVA literal —
javac rejected `\/` as an illegal escape; the compile-before-push law
(the beta50 handback's own env lesson) caught it at the compile
pre-fetch, fixed to `\\` in the Java literal (renders `\/` in the JS).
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
