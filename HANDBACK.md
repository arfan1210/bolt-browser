# HANDBACK.md — v1.4.37-beta50 (the brain's review channel)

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
                // v1.4.37-beta50 (FIX 1) — THE SATURATION BOUND (the brain's
                // beta50 brief; the YouTube red residue: FB/IG fixed by the
                // beta49 raster split, the YouTube circle STILL pink — the
                // extreme-lum shortcut inside gray() is the residue door: F
                // is hue-APPROXIMATE and #FF0000's luminance 0.213<=0.25
                // read the VIVIDEST red as mono ink, so the inline-svg
                // paint law mono'd the brand glyph and rode it -> #FF9393
                // PINK (verified numerically this round against the live
                // formulas: #FF0000 spread 255 lum 0.213 gray TRUE; the
                // #FFFF00 lum 0.928 leg is the latent twin). THE LAW: the
                // extreme-lum shortcut now requires a SATURATION bound
                // (spread<=64) — near-black ink STILL rides (the TDS navy
                // #040D33 spread 47 lum 0.054, the beta32 hamburger class;
                // #001F3F spread 63), the white knockout (spread 0) and the
                // dark ink (#202124 spread 4) ride through the spread<=32
                // branch untouched, but VIVID saturated colors (#FF0000,
                // #FFFF00, the #CC0000/#002FA7 dark brand class) PRESERVE
                // at face value — the beta47 colorful-never-rides law
                // extended to the paint law. gray()'s only callers are
                // monoOf's SVG paint legs (grep-verified) — the blast
                // radius is the inline-svg mono verdict alone.
                + "return (l!==null)&&sp<=64&&(l<=0.25||l>=0.75);}catch(e){return false}}"
```

### 3b. THE PAINT-READ FAMILY + THE AUTOPSY MARKS (FIX 2's engine)

```
                // v1.4.37-beta50 (FIX 2) — THE SVG-DATA PAINT-READ + THE
                // AUTOPSY INSTRUMENT (the brain's beta50 brief; the YouTube
                // residue the beta49 raster split left: FB/IG hold their
                // colors now, the YouTube circle STILL pink — it rides the
                // SVG mono path, NOT the raster path). THE BLANKET CORPSE:
                // monoOf's data:image/svg branch returned true
                // unconditionally — a COLORFUL svg-data brand logo rode the
                // hue-APPROXIMATE F through a claim that never looked at
                // the payload. THE LAW: a data: svg payload is ALREADY IN
                // the src string — decode it (base64 via atob, utf8 via
                // decodeURIComponent) and read the DECLARED paints
                // (fill=/stroke=/stop-color= attributes and the fill:/stroke:
                // style form, the first 40 declarations): a declared paint
                // that fails the FIXED gray() law is a VIVID paint — the
                // svg is CONTENT and PRESERVES at face value; every
                // declared paint mono-class (or none declared —
                // currentColor renders black in the img context) is a GLYPH
                // and rides. An unreadable payload returns NULL (UNKNOWN,
                // the __boltDV marker) — ridesFlip preserves and the defer
                // queue re-decides once decoded (the beta49 raster law
                // carried to the svg-data class; mono svg-data glyphs still
                // ride). THE AUTOPSY (the diag-as-truth law): every monoOf
                // true site carries its BRANCH tag (sg = the inline-svg
                // paint law, sd = the svg-data paint-read, px = the pixel
                // truth) into window.__boltMB (the census decomposition
                // mg/md/mp + mi = the named-wrapper rides) and records the
                // first 8 rides / the first 8 NEW-door preserves
                // (window.__boltAU / __boltAP — tag|scheme|branch|hex,
                // privacy-safe: a scheme CLASS and a hex, never a URL) so
                // the next field log names the door the YouTube favicon
                // actually took. The keyword map KC names the hand-written
                // payloads that declare fill=red / fill=navy instead of
                // hex. (single-quoted JS only — the extractor law; the
                // paint regexes hex-escape the quote chars — no literal
                // double quotes anywhere)
                + "var KC={red:[255,0,0],blue:[0,0,255],green:[0,128,0],yellow:[255,255,0],orange:[255,165,0],purple:[128,0,128],magenta:[255,0,255],fuchsia:[255,0,255],cyan:[0,255,255],aqua:[0,255,255],lime:[0,255,0],pink:[255,192,203],navy:[0,0,128],teal:[0,128,128],maroon:[128,0,0],olive:[128,128,0],brown:[165,42,42],gold:[255,215,0],crimson:[220,20,60],tomato:[255,99,71],salmon:[250,128,114],coral:[255,127,80],violet:[238,130,238],indigo:[75,0,130],turquoise:[64,224,208],sienna:[160,82,45],tan:[210,180,140],steelblue:[70,130,180],royalblue:[65,105,225],dodgerblue:[30,144,255],orangered:[255,69,0],deeppink:[255,20,147],hotpink:[255,105,180],firebrick:[178,34,34],darkred:[139,0,0],darkblue:[0,0,139],darkgreen:[0,100,0],chartreuse:[127,255,0],springgreen:[0,255,127],skyblue:[135,206,235],lightblue:[173,216,230],lightgreen:[144,238,144],gray:[128,128,128],grey:[128,128,128],silver:[192,192,192],white:[255,255,255],black:[0,0,0],whitesmoke:[245,245,245],gainsboro:[220,220,220],dimgray:[105,105,105],darkgray:[169,169,169],lightgray:[211,211,211],ivory:[255,255,240],beige:[245,245,220]};"
                + "function cssOf(s){try{"
                + "var m=s.match(/^#([0-9a-f]{3,8})$/i);"
                + "if(m){var h=m[1];"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===8)h=h.slice(0,6);"
                + "if(h.length!==6)return null;"
                + "return 'rgb('+parseInt(h.slice(0,2),16)+','+parseInt(h.slice(2,4),16)+','+parseInt(h.slice(4,6),16)+')';}"
                + "m=s.match(/^rgba?\\(\\s*([\\d.]+)\\s*(%)?\\s*[, ]\\s*([\\d.]+)\\s*(%)?\\s*[, ]\\s*([\\d.]+)\\s*(%)?/);"
                + "if(m){var q=function(x,p){var w=parseFloat(x);if(p)w=w*2.55;return Math.round(w);};"
                + "return 'rgb('+q(m[1],m[2])+','+q(m[3],m[4])+','+q(m[5],m[6])+')';}"
                + "var k=KC[s];"
                + "if(k)return 'rgb('+k[0]+','+k[1]+','+k[2]+')';"
                + "return null;}catch(e){return null}}"
                + "function hexOf(c){try{"
                + "var m=(''+c).match(/rgba?\\(\\s*([\\d.]+)[\\s,]+([\\d.]+)[\\s,]+([\\d.]+)/);"
                + "if(!m)return '-';"
                + "var f=function(x){var v=Math.round(parseFloat(x));if(v<0)v=0;if(v>255)v=255;"
                + "var s=v.toString(16);if(s.length<2)s='0'+s;return s.toUpperCase();};"
                + "return '#'+f(m[1])+f(m[2])+f(m[3]);}catch(e){return '-'}}"
                + "function schOf(el){try{"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t!=='IMG')return 'inline';"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "if(su.indexOf('data:image/svg')===0)return 'dsvg';"
                + "if(su.indexOf('data:')===0)return 'data';"
                + "return 'http';}catch(e){return '?'}}"
                + "function mark(el,br,hx){try{"
                + "window.__boltMB=br;"
                + "if(!el.__boltAR){el.__boltAR=1;"
                + "if(window.__boltAU&&window.__boltAU.length<8)"
                + "window.__boltAU.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+(hx||'-'));}}"
                + "catch(x){}}"
                + "function markP(el,br,hx){try{"
                + "if(!el.__boltAPm){el.__boltAPm=1;"
                + "if(window.__boltAP&&window.__boltAP.length<8)"
                + "window.__boltAP.push((el.tagName||'?')+'|'+schOf(el)+'|'+br+'|'+(hx||'-'));}}"
                + "catch(x){}}"
                + "function svgPaintMono(v){try{"
                + "if(!v)return null;"
                + "var s=(''+v).replace(/(^\\s+)|(\\s+$)/g,'').toLowerCase();"
                + "if(!s||s==='none'||s==='inherit'||s==='transparent'||s==='currentcolor'||s==='initial'||s==='unset')return null;"
                + "if(s.indexOf('url(')>=0)return null;"
                + "var cc=cssOf(s);"
                + "if(!cc)return null;"
                + "var g=gray(cc);"
                + "window.__boltVH=hexOf(cc);"
                + "return g;}catch(e){return null}}"
                + "function svgDataMono(su){try{"
                + "var c=su.indexOf(',');"
                + "if(c<14)return null;"
                + "var hdr=su.slice(0,c).toLowerCase();"
                + "var pay=null;"
                + "if(hdr.indexOf('base64')>=0){try{pay=atob(su.slice(c+1));}catch(x){return null}}"
                + "else{try{pay=decodeURIComponent(su.slice(c+1));}catch(x){pay=su.slice(c+1);}}"
                + "if(!pay)return null;"
                + "try{window.__boltVH='-';}catch(x){}"
                + "var re1=/(?:fill|stroke|stop-color|color)\\s*=\\s*[\\x22\\x27]([^\\x22\\x27]+)[\\x22\\x27]/g;"
                + "var re2=/(?:fill|stroke|stop-color|color)\\s*:\\s*([^;\\}\\x22\\x27>]+)/g;"
                + "var m=null,dec=0;"
                + "while((m=re1.exec(pay))!==null){if(dec>=40)break;dec++;"
                + "var r1=svgPaintMono(m[1]);"
                + "if(r1===false)return false;}"
                + "while((m=re2.exec(pay))!==null){if(dec>=40)break;dec++;"
                + "var r2=svgPaintMono(m[1]);"
                + "if(r2===false)return false;}"
                + "return true;}catch(e){return null}}"
                + "function monoOf(el,cs){try{var t=(el.tagName||'').toUpperCase();"
```

### 3c. monoOf's SVG branch — THE BRANCH MARKS (sg rides / gv vetoes)

```
                + "if(t==='SVG'){var f=(cs.fill&&cs.fill!=='none')?cs.fill:null;"
                + "var s=(cs.stroke&&cs.stroke!=='none')?cs.stroke:null;"
                + "if(!f&&!s){"
                + "var cdk=childStrokeDark(el);"
                + "if(cdk!==null){if(cdk){mark(el,'sg','-');}return cdk;}"
                + "var gc=gray(cs.color);"
                + "if(gc){mark(el,'sg',hexOf(cs.color));}"
                + "else{markP(el,'gv',hexOf(cs.color));}"
                + "return gc;}"
                + "if(f&&!s){var g1=gray(f);"
                + "if(g1){mark(el,'sg',hexOf(f));}"
                + "else{markP(el,'gv',hexOf(f));}"
                + "return g1;}"
                + "if(!f&&s){var g2=gray(s);"
                + "if(g2){mark(el,'sg',hexOf(s));}"
                + "else{markP(el,'gv',hexOf(s));}"
                + "return g2;}"
                + "var g3a=gray(f);var g3b=gray(s);"
                + "if(g3a&&g3b){mark(el,'sg',hexOf(f));}"
                + "else{markP(el,'gv',hexOf(g3a?s:f));}"
                + "return g3a&&g3b;}"
```

### 3d. monoOf's IMG svg-data branch — THE PAINT-READ (the blanket is dead)

```
                + "if(su.indexOf('data:image/svg')===0){"
                + "var gm=svgDataMono(su);"
                + "if(gm===true){mark(el,'sd',window.__boltVH||'-');return true;}"
                + "if(gm===false){markP(el,'pr',window.__boltVH||'-');return false;}"
                + "try{el.__boltDV=1;}catch(x){}"
                + "return null;}"
                + "if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}"
```

### 3e. pixMono — THE px MARKS (the pixel-truth branch tag)

```
                + "if(su in pc){if(pc[su])mark(el,'px','-');return pc[su];}}catch(x){}"
                + "if(v)mark(el,'px','-');"
                + "try{window.__boltPixCache[su]=v;}catch(x){}"
```

### 3f. ridesFlip's named leg — THE mi CENSUS

```
                + "if(named){try{if(el.__boltSc&&!el.__boltMI){el.__boltMI=1;cnt.mi++;}}catch(x){}return true;}"
```

### 3g. THE CENSUS + THE AUTOPSY ARRAYS

```
                + "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0};"
                // v1.4.37-beta50 — THE AUTOPSY ARRAYS (the first 8 mono
                // rides + the first 8 NEW-door preserves — the bounded
                // sample the darkAutopsyJs reader returns beside the census)
                + "try{window.__boltAU=[];window.__boltAP=[];}catch(x){}"
```

### 3h. THE WALK CENSUS + reEval — THE MB DECOMPOSITION

```
                + "if(t!=='CANVAS'&&smallOf(el)){cnt.small++;el.__boltSc=1;"
                // v1.4.37-beta50 — THE MONO CENSUS DECOMPOSITION: the
                // census reads monoOf's own branch tag (window.__boltMB —
                // set at every true site: sg = the inline-svg paint law,
                // sd = the svg-data paint-read, px = the pixel truth) so
                // mg+md+mp decomposes the mono bucket exactly and the
                // next field log names the door the verdicts actually take.
                + "try{window.__boltMB=null;"
                + "var mv=monoOf(el,getComputedStyle(el));"
                + "var mb=null;try{mb=window.__boltMB;}catch(x){}"
                + "if(mv){cnt.mono++;"
                + "if(mb==='sg')cnt.mg++;"
                + "else if(mb==='sd')cnt.md++;"
                + "else if(mb==='px')cnt.mp++;}}catch(x){}"
                + "rides=ridesFlip(el);}"
```

```
                + "try{if(smallOf(el)&&!el.__boltSc){cnt.small++;el.__boltSc=1;"
                + "try{window.__boltMB=null;"
                + "var mv=monoOf(el,getComputedStyle(el));"
                + "var mb=null;try{mb=window.__boltMB;}catch(x){}"
                + "if(mv){cnt.mono++;"
                + "if(mb==='sg')cnt.mg++;"
                + "else if(mb==='sd')cnt.md++;"
                + "else if(mb==='px')cnt.mp++;}}catch(x){}}}catch(x){}"
```

### 3i. THE DEFER GATE — THE __boltDV LEG

```
                // v1.4.37-beta50 — THE SVG-DATA DEFER LEG: an svg-data
                // UNKNOWN (the __boltDV class — the payload was unreadable;
                // atob/uri failed) is queued beside the raster-data class
                // so the ~1s/~3s re-passes re-decide it once decoded (a
                // mono svg-data glyph must never strand preserved either).
                + "&&((t==='IMG'&&(el.__boltDR||el.__boltDV))||rectMax(el)===0||(t==='IMG'&&(!el.complete||el.naturalWidth===0)))){"
```

### 3j. THE READER TAILS + darkAutopsyJs (the new method)

```
                // v1.4.37-beta50 — THE MONO DECOMPOSITION TAILS (the
                // autopsy's census half: mg= the inline-svg paint-law mono
                // verdicts, md= the svg-data paint-read mono, mp= the
                // pixel-truth mono, mi= the named-wrapper rides) so the
                // next log decomposes the mono bucket by the door it took.
                + "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0);"
```

```
    /** v1.4.37-beta50 — THE MONO AUTOPSY READER: darkSmartJs records the
     *  first 8 mono rides (window.__boltAU) and the first 8 NEW-door
     *  preserves (window.__boltAP — the gray-veto gv and the svg-data
     *  paint-read pr) as compact tag|scheme|branch|hex entries; this
     *  reader returns them beside the census line so the next field log
     *  names the exact door the YouTube favicon took (tag, src-scheme,
     *  the monoOf branch, the paint hex — the brain's own autopsy ask,
     *  the diag-as-truth law). Privacy-safe: scheme CLASSES and hex
     *  colors, never raw URLs. Empty string when nothing recorded. */
    public static String darkAutopsyJs() {
        return "(function(){try{"
                + "var R=window.__boltAU||[],P=window.__boltAP||[];"
                + "var f=function(a){var o=[];"
                + "for(var i=0;i<a.length&&i<8;i++)o.push(a[i]);"
                + "return o.join(' ');};"
                + "var r=f(R),p=f(P);"
                + "return (r||p)?('ride='+(r||'-')+' preserved='+(p||'-')):'';"
                + "}catch(e){return ''}})()";
    }
```

### 3k. BrowserActivity — THE AUTOPSY READBACK LINE

```
                    // v1.4.37-beta50 — THE MONO AUTOPSY (the brain's
                    // beta50 ask): the census line above decomposes the
                    // mono verdicts by path (mg/md/mp/mi); THIS readback
                    // names the actual elements — the first 8 rides and
                    // the first 8 NEW-door preserves as tag|scheme|branch|
                    // hex — so the next field log settles which door the
                    // YouTube favicon actually took (inline-svg gray vs
                    // svg-data blanket vs the named wrapper) and names
                    // the fixed door this round owns (the gray-veto gv /
                    // the paint-read pr).
                    w.evaluateJavascript(MediaHook.darkAutopsyJs(), res5 -> {
                        try {
                            String a = res5 == null ? "" : res5.replace("\"", "");
                            if (!a.isEmpty()) {
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark autopsy " + host + " " + a);
                            }
                        } catch (Throwable ignored) {}
                    });
                } catch (Throwable ignored) {}
```

## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_logo_probe_beta50.py — the node mock-DOM
harness (the beta49 pattern), extended with the paint-read fixtures
(base64 + utf8 + keyword payloads), the gray-law unit (the LIVE
gray/spreadOf/lumOf spliced out of darkSmartJs and run on the seven
named colors), the census-decomposition readback and the autopsy-array
assertions.**

**RED on the pristine beta49 worktree (the v1.4.37-beta49 tag at
6d84da5, measured live):**

```
probe FAIL: case 1: red svg INLINE PRESERVES (the gray saturation bound; the beta49 tree RODE it)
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
  ok: case 8: unreadable svg-data: RIDES via the deferred re-decide (the __boltDV leg)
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

**The beta49 probe on THIS tree (the regression chain):**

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
`res5.replace("", "")` escape — caught by javac at the compile
pre-fetch (the release ladder would have caught it later; the
pre-fetch caught it earlier). The beta46 lesson generalizes: run the
compile leg BEFORE the first push, not just before the release.
(e) **THE HANDBACK GARBLE CLASS KILLED AT THE ROOT:** every verbatim
section in THIS handback is EXTRACTED from the live file by anchor
slicing (scripts/build_handback_beta50.py) — the beta49 §3b-d
hand-typed garble the brain flagged cannot recur by construction.
