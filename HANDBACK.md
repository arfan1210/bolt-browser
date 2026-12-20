# HANDBACK.md — v1.4.37-beta55 (the brain's review channel)

ONE COHERENT BUG (the brain's beta55 brief, MAINTAINER 6caa422; the
owner's 12-19 21:55 beta54 log: still off-colour, translucent, the
Play Store icons too — while vr=0 + preserved=svg|inline|cp|#D93025
proved the classification right). The root is the RENDER PATH: a
preserved colourful element renders through F(F^-1(x)) and the 8-bit
element raster clamps the out-of-gamut intermediate. The fix is ONE
law — the TRUE-COLOR ARM: the preserved colourful element renders
OUTSIDE the root filter, as an unfiltered clone in the TOP LAYER (a
popover=manual element) glued over the original. Measured before the
app edit (five Chromium labs), measured after (the REAL extracted
darkSmartJs in Chromium: RED on beta54 / GREEN here), and proven on
device by the new composited-pixel diag line (dark tcpix). No
regression may touch beta41-54 (the frozen set). Inversion speed and
the element-picker stay QUEUED (beta56/beta57); the version-stamp fix
+ the MAINTAINER compression ride a diagnostics round.

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta55, 2026-12-20): SOURCE release id 489625808 + RELEASES release id 489625907, prerelease=true BOTH (PATCHED + asserted by the pipeline); /latest stays v1.4.36 on BOTH (the pipeline's LIVE OK lines, re-verified below by hand); main UNMOVED f60b4f0. APK 2,645,960 B (the 3,000,000 B law), md5 14f5360f1d03cd89f35ad5779358a657, cert bcd57eb4...8ae4 (keytool-verified FIRST — the LEGACY store password opens the rotated-file store, the rotated value in the password file is STALE; apksigner-verified by the pipeline before the publish AND re-verified on the staged artifact after), vc202 / 1.4.37-beta55 read back from INSIDE the APK (aapt). release.sh exit 0 end-to-end through FOUR stage-stamp resumes (the ladder's three catches + the Robolectric cache); the full 116-rung ladder 0 failures; Robolectric 97/0/3 (CanvasPairTest's three Assume-skips). Both download-backs md5-matched; both assets downloaded ANONYMOUSLY and matched. The tag v1.4.37-beta55 sits on the P2e commit (the tree the APK was built from); this handback commit follows it (the beta54 precedent).


THE CHAIN: 81c4d0c (P1 the arm: the sheet rules + the queue door + the
manager + the diag + the syntax gate) + 3dcdaa2 + the P2b tail (the
gate, the repin sweep, the probes, the ladder rung, the version bump,
the CHANGELOG — committed FIRST) + P2c/P2d (the ladder's own catches:
the census literal pin + the vr reader tail + the verdict door
re-pointed in the standing gates) + P2e (THE HANG: the node mock-DOM
harnesses stub setInterval) + the handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE BRAIN'S ROOT — CONFIRMED, with the evidence the brief asked for
("MEASURE the actual composited pixel color vs the declared hex"):
under the REAL production sheet (extracted from darkFallbackCss by
scripts/beta55_extract_css.py — never a hand-copied approximation) a
real Chromium (playwright chromium-1200) read the counter path as

| declared | the counter path (measured) | the brain's table |
| --- | --- | --- |
| #D93025 (YouTube) | #C04338 | #C04338 |
| #F5C518 (IMDb) | #E5B671 | #E5B670 |
| #0087FF (Truecaller) | #028AEE | #0289EE |
| #FA0F00 (Adobe) | #B84032 | #B74031 |
| #FFFFFF | #FFFFFF | exact |

— the brain's math within the 1-LSB rounding coin on three rows (the
Chromium raster rounds half up; the brain's model floored). The
merged-single-matrix variant (the brief's clause 3) clamps the SAME
way (the fidelity probe's merged column reads SAME on every row).
The mono ink (#212124) and white are exact — the owner's "mono glyphs
look fine" matches.

THE LIVE WIRING READ BEFORE THE EDIT: the preserved element carries NO
class — markP (the preserved= autopsy record) only latches
el.__boltAPm; the element keeps the type-selector counter from
darkFallbackCss (img,svg,...{filter:contrast(0.9524)
hue-rotate(-180deg) invert(1)!important}) — the lossy path. The brief's
"cp/gv/pr/flg" doors were read live: markP fires on cp/gv (monoOf's
root legs + root-none) and pr (the svg-data paint read); flg is the
photoish return (no markP); dur the raster-data unknown.

THE FALLBACK READ: the per-site true-color mode is REFUTED for Google
by the owner's own 12-19 log (renderer=1 + isDarkNow=0 — the page
answers the dark scheme yet paints light). The sandbox proxy cannot
settle it either (the lab's clean-profile Google read matchMedia
dark=false under a dark-emulating context — the logged-in device is
the only truth).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. darkFallbackCss — the TC rules (the sheet tail)

```
                // v1.4.37-beta55 — THE TRUE-COLOR ARM (the brain's beta55
                // brief, MAINTAINER 6caa422): the lossless-render fix law.
                // .__boltTC = an UNFILTERED clone of a preserved colourful
                // IMG/inline SVG, lifted into the TOP LAYER as a popover=manual
                // element (the one mechanism that escapes the root filter — the
                // lab measured the DECLARED hex under this exact sheet). Every
                // UA popover style is overridden !important; the geometry rides
                // inline-important writes (the inset:auto here beats a plain
                // inline left/top — the lab's own corpse). The clone subtree is
                // filter:none (the type-selector counters below never reach it;
                // class specificity beats them). .__boltTCH = the ORIGINAL under
                // the clone: opacity:0 keeps it hit-testable (clicks/hovers land
                // on the real element — the lab's elementFromPoint read). The
                // mute: a site dialog[open] (its own top-layer element, shown
                // before or after the clones) hides every clone — a logo clone
                // must never float over a site modal; the darkSmartJs tcSync
                // toggles html.__boltTCMute.
                + ".__boltTC{position:fixed!important;inset:auto!important;margin:0"
                + "!important;padding:0!important;border:0!important;background:"
                + "transparent!important;overflow:visible!important;pointer-events:"
                + "none!important;}"
                + ".__boltTC *{filter:none!important;}"
                + ".__boltTC svg,.__boltTC img{display:block!important;}"
                + ".__boltTCH{opacity:0!important;}"
                + "html.__boltTCMute .__boltTC{visibility:hidden!important;}";
```

### 3b. darkSmartJs — the ONE queue door (the small-element verdict consumer)

```
                // v1.4.37-beta55 — THE TRUE-COLOR QUEUE DOOR (one door for the
                // whole preserve family): a SMALL (<=64 px) media the paint /
                // pixel ladder calls NOT-mono is CONTENT preserved at face
                // value — cp / gv / pr / the pixel-colorful / flg / dur all
                // land here — and the lossy counter is its only render path;
                // tcQ queues it for the unfiltered top-layer clone (the
                // clone arm bounds itself: size, cap, popover support).
                + "if(mn===false){tcQ(el);return false;}"
                + "if(mn===true)return true;"
```

and the unknown-preserve leg:

```
+ "try{if(el.__boltSc&&!el.__boltUK){el.__boltUK=1;cnt.unk++;}}catch(x){}tcQ(el);"
```

### 3c. markP stashes the declared hex (no queue — one door)

```
                // v1.4.37-beta55 — THE TRUE-COLOR QUEUE (the lossless-render
                // law): the declared vivid hex rides the element for the
                // composited-pixel diag (darkTcSampleJs); the queue door itself
                // is the small-element verdict consumer (one door, mn===false).
                + "try{if(hx&&hx!=='-'){el.__boltTChx=hx;}}catch(x){}"
                + "if(!el.__boltAPm){el.__boltAPm=1;"
```

### 3d. both() never walks the engine's own clone subtree

```
                + "function both(e){try{"
                // v1.4.37-beta55 — the TRUE-COLOR subtree is the engine's own: the
                // walk never classes it (the first probe run cloned the clones
                // — 24 deep until the cap — and could floor a clone's glyphs).
                + "if(e&&e.closest){try{if(e.closest('.__boltTC'))return;}catch(x){}}"
```

### 3e. The manager (tcQ / tcPos / tcMk / tcRm / tcSync / tcBuild / tcKill / tcTick / tcArm)

```
                // v1.4.37-beta55 - THE TRUE-COLOR ARM (TC) - the lossless-render fix law.
                // THE CORPSE (the owner's 12-19 21:55 beta54 log: still off-colour,
                // translucent, now the Play Store icons too): a preserved colourful
                // element renders through F(F^-1(x)) - the media counter F^-1 under the
                // root F - and the round trip is LOSSY for saturated colours: the
                // intermediate hue-rotate pushes a channel out of [0,255], the 8-bit
                // element raster CLAMPS it, and F cannot recover what the clamp
                // destroyed (YouTube #D93025 -> #C04338, IMDb #F5C518 -> #E5B671, Adobe
                // #FA0F00 -> #B84032, Truecaller #0087FF -> #028AEE; mono ink and white
                // are exact). No linear CSS counter avoids the clamp (a merged single
                // matrix clamps the same way). THE LAW: a preserved colourful element
                // renders OUTSIDE the root filter - an UNFILTERED clone in the TOP
                // LAYER (a popover=manual element; the one mechanism that escapes an
                // ancestor filter - measured in the lab: the declared hex exactly, under
                // the full production sheet; a dialog needs showModal, which makes the
                // page inert, so it is unusable). The clone is position:fixed at the
                // original's VIEWPORT rect (the root filter does NOT create a
                // containing block - the lab measured the viewport CB), glued by a
                // capture-phase scroll/resize listener (rAF-coalesced; inner scrollers
                // too) + a 400 ms poll that also retires self-moving (animated)
                // originals back to the counter path and rebuilds on an IMG src swap.
                // The original stays hit-testable under opacity:0 (interaction intact).
                // Bounded: IMG + inline SVG only (no foreignObject), 2..640 px a side,
                // at most 24 live clones, 48 queued; video/canvas/iframe keep the
                // counter (a clone cannot carry their frames). Mono media + riders keep
                // the frozen path. Census (the dark icons line): tcb built, tcr
                // retired, tca animated-retired, tcf failed (no popover support /
                // exception), tccap over-cap, tcs syncs. The teardown handle
                // window.__boltTCKill rides darkClearJs / darkStripJs.
                + "function tcQ(el){try{"
                + "if(!el||!el.getBoundingClientRect)return;"
                + "var t=(el.tagName||'').toUpperCase();"
                + "if(t!=='IMG'&&t!=='SVG')return;"
                + "if(el.__boltTCc||el.__boltTCq||el.__boltTCx)return;"
                + "if(el.closest&&el.closest('.__boltTC'))return;"
                + "var Q=window.__boltTCQ;if(!Q)return;"
                + "if(Q.length>=48){cnt.tccap++;return;}"
                + "el.__boltTCq=1;Q.push(el);"
                + "}catch(x){}}"
                + "function tcPos(rec){try{"
                + "var r=rec.el.getBoundingClientRect();"
                + "var s=rec.c.style;"
                + "s.setProperty('left',r.left+'px','important');"
                + "s.setProperty('top',r.top+'px','important');"
                + "s.setProperty('width',r.width+'px','important');"
                + "s.setProperty('height',r.height+'px','important');"
                + "}catch(x){}}"
                + "function tcMk(el){try{"
                + "var cs=getComputedStyle(el);"
                + "if(cs.display==='none'||cs.visibility==='hidden')return false;"
                + "var r=el.getBoundingClientRect();"
                + "if(r.width<2||r.height<2||r.width>640||r.height>640)return false;"
                + "var t=(el.tagName||'').toUpperCase();"
                + "var c=document.createElement('div');"
                + "c.className='__boltTC';"
                + "c.setAttribute('popover','manual');"
                + "if(typeof c.showPopover!=='function'){cnt.tcf++;return false;}"
                + "var inner=null;var src='';"
                + "if(t==='IMG'){"
                + "if(!el.complete||!el.naturalWidth)return null;"
                + "src=el.currentSrc||el.src||'';"
                + "if(!src)return false;"
                + "inner=document.createElement('img');"
                + "inner.src=src;"
                + "inner.decoding='async';"
                + "inner.style.width='100%';"
                + "inner.style.height='100%';"
                + "inner.style.objectFit=cs.objectFit||'fill';"
                + "}else{"
                + "if(el.querySelector('foreignObject'))return false;"
                + "inner=el.cloneNode(true);"
                + "var ids=inner.querySelectorAll('[id]');"
                + "for(var i=0;i<ids.length;i++)ids[i].removeAttribute('id');"
                + "if(inner.hasAttribute('id'))inner.removeAttribute('id');"
                + "inner.setAttribute('width',r.width);"
                + "inner.setAttribute('height',r.height);"
                + "inner.removeAttribute('style');"
                + "}"
                + "c.appendChild(inner);"
                + "document.body.appendChild(c);"
                + "c.showPopover();"
                + "el.classList.add('__boltTCH');"
                + "el.__boltTCc=c;"
                + "var rec={el:el,c:c,inner:inner,src:src,anim:0,se:0,lx:r.left,ly:r.top};"
                + "window.__boltTCs.push(rec);"
                + "cnt.tcb++;"
                + "tcPos(rec);"
                + "return true;"
                + "}catch(x){cnt.tcf++;return false;}}"
                + "function tcRm(i){try{"
                + "var L=window.__boltTCs;var rec=L[i];"
                + "try{if(typeof rec.c.hidePopover==='function')rec.c.hidePopover();}catch(x){}"
                + "try{rec.c.remove();}catch(x){}"
                + "try{rec.el.classList.remove('__boltTCH');}catch(x){}"
                + "rec.el.__boltTCc=null;"
                + "L.splice(i,1);"
                + "cnt.tcr++;"
                + "}catch(x){}}"
                + "function tcSync(){try{"
                + "if(!window.__boltDKrun){tcKill();return;}"
                + "var L=window.__boltTCs;if(!L.length)return;"
                + "cnt.tcs++;"
                + "var se=window.__boltTCse||0;"
                + "var mute=!!document.querySelector('dialog[open]');"
                + "if(mute!==window.__boltTCm){window.__boltTCm=mute;"
                + "try{if(mute)document.documentElement.classList.add('__boltTCMute');"
                + "else document.documentElement.classList.remove('__boltTCMute');}catch(x){}}"
                + "for(var i=L.length-1;i>=0;i--){var rec=L[i];var el=rec.el;"
                + "if(!document.documentElement.contains(el)||!document.body.contains(rec.c)){tcRm(i);continue;}"
                + "var cs=getComputedStyle(el);"
                + "if(cs.display==='none'||cs.visibility==='hidden'){tcRm(i);continue;}"
                + "if((el.tagName||'').toUpperCase()==='IMG'&&(el.currentSrc||el.src||'')!==rec.src){tcRm(i);el.__boltTCq=0;tcQ(el);continue;}"
                + "var r=el.getBoundingClientRect();"
                + "if(r.width<1||r.height<1){tcRm(i);continue;}"
                + "if(se===rec.se&&(r.left!==rec.lx||r.top!==rec.ly)){rec.anim++;}else{rec.anim=0;}"
                + "rec.se=se;rec.lx=r.left;rec.ly=r.top;"
                + "if(rec.anim>=3){cnt.tca++;tcRm(i);el.__boltTCx=1;continue;}"
                + "tcPos(rec);"
                + "}"
                + "}catch(x){}}"
                + "function tcBuild(){try{"
                + "if(!window.__boltDKrun)return;"
                + "var Q=window.__boltTCQ;if(!Q)return;"
                + "for(var i=Q.length-1;i>=0;i--){var el=Q[i];"
                + "if(!document.documentElement.contains(el)){el.__boltTCq=0;Q.splice(i,1);continue;}"
                + "if(window.__boltTCs.length>=24){cnt.tccap++;el.__boltTCx=1;el.__boltTCq=0;Q.splice(i,1);continue;}"
                + "var v=tcMk(el);"
                + "if(v===true||v===false){el.__boltTCq=0;Q.splice(i,1);}"
                + "else{el.__boltTCn=(el.__boltTCn||0)+1;"
                + "if(el.__boltTCn>6){el.__boltTCx=1;el.__boltTCq=0;Q.splice(i,1);}}"
                + "}"
                + "}catch(x){}}"
                + "function tcKill(){try{"
                + "var L=window.__boltTCs;"
                + "for(var i=L.length-1;i>=0;i--)tcRm(i);"
                + "var Q=window.__boltTCQ;Q.length=0;"
                + "if(window.__boltTCiv){clearInterval(window.__boltTCiv);window.__boltTCiv=0;}"
                + "try{document.documentElement.classList.remove('__boltTCMute');}catch(x){}"
                + "window.__boltTCm=false;"
                + "}catch(x){}}"
                + "function tcTick(){try{"
                + "if(!window.__boltDKrun){tcKill();return;}"
                + "if(document.hidden)return;"
                + "tcBuild();"
                + "tcSync();"
                + "if(!window.__boltTCs.length&&!window.__boltTCQ.length&&Date.now()>window.__boltTCend){clearInterval(window.__boltTCiv);window.__boltTCiv=0;}"
                + "}catch(x){}}"
                + "function tcArm(){try{"
                + "window.__boltTCs=[];window.__boltTCQ=[];window.__boltTCse=0;window.__boltTCm=false;"
                + "window.__boltTCend=Date.now()+15000;"
                + "window.__boltTCKill=tcKill;"
                + "var sl=function(){if(window.__boltTCr)return;"
                + "window.__boltTCr=requestAnimationFrame(function(){window.__boltTCr=0;"
                + "window.__boltTCse=(window.__boltTCse||0)+1;tcSync();});};"
                + "window.addEventListener('scroll',sl,true);"
                + "window.addEventListener('resize',sl,true);"
                + "window.__boltTCiv=setInterval(tcTick,400);"
                + "}catch(x){}}"
```

### 3f. The arming (the walk START) + the late-observer build

```
                // v1.4.37-beta55 — THE TRUE-COLOR ARMING at the walk START (the
                // queue must exist before the first markP -> tcQ; the end-of-
                // walk arm DROPPED every first-walk mark — caught in review).
                // Listeners + the 400 ms tick (build/sync/retire; 15 s wide,
                // then only while clones or a queue exist; dead-handed by
                // __boltDKrun; a re-walk kills the previous arm first).
                + "try{tcArm();}catch(x){}"
```

```
                // v1.4.37-beta55 — the late batch feeds the TC builder at once
                // (a late favicon clone lands with its walk, not 400 ms later).
                + "try{tcBuild();}catch(x){}}});"
```

### 3g. The census tail (the dark icons line)

```
                // v1.4.37-beta55 — THE TRUE-COLOR CENSUS rides the readback:
                // tcb = clones built (the lossless renders), tcr = retired
                // (removed/hidden/src-swap), tca = animated-retired (an
                // original that moved with no scroll between polls — back to
                // the counter), tcf = failed (no popover support / exception —
                // the old-WebView class), tccap = over the 24/48 cap, tcs =
                // syncs. The acceptance: on google tcb>=1 tcf=0 and the
                // tcpix line (BrowserActivity.logDarkTcpix) reads the declared hex.
                + "+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' vr='+(o.vr||0)"
                + "+' tcb='+(o.tcb||0)+' tcr='+(o.tcr||0)+' tca='+(o.tca||0)"
                + "+' tcf='+(o.tcf||0)+' tccap='+(o.tccap||0)+' tcs='+(o.tcs||0);"
```

### 3h. darkTcSampleJs (the composited-pixel sample geometry)

```
    /** v1.4.37-beta55 — THE COMPOSITED-PIXEL SAMPLE GEOMETRY (the brain's
     *  instrument clause: 'a device diag reading the composited color of a
     *  preserved colorful element vs its declared hex — the loss proof and
     *  the fix proof'). Returns up to 3 TRUE-COLOR clones whose ORIGINAL is
     *  fully inside the viewport as 'innerWidth x,y,w,h,declaredHex;...' in
     *  CSS px (the clone sits exactly over the original's viewport rect; the
     *  declared hex is the markP vivid hex stashed on the element). The
     *  BrowserActivity half draws the WebView into a bitmap and reads a 5x5
     *  grid inside each rect — the composited colour the user actually sees.
     *  Empty string when no clone is in the viewport (the line then reads
     *  tcpix=none — honest, never a guess). Privacy-safe: numbers + hex. */
    public static String darkTcSampleJs() {
        return "(function(){try{"
                + "var L=window.__boltTCs||[];var o=[];"
                + "for(var i=0;i<L.length&&o.length<3;i++){var el=L[i].el;"
                + "var r=el.getBoundingClientRect();"
                + "if(r.width<8||r.height<8||r.left<0||r.top<0||r.right>window.innerWidth||r.bottom>window.innerHeight)continue;"
                + "var hx=el.__boltTChx||'-';"
                + "o.push(window.innerWidth+','+Math.round(r.left)+','+Math.round(r.top)+','+Math.round(r.width)+','+Math.round(r.height)+','+hx);}"
                + "return o.join(';');}catch(e){return ''}})()";
    }

    public static String darkAutopsyJs() {
```

### 3i. The teardown (darkClearJs AND darkStripJs — the same block rides both)

```
                + "try{if(window.__boltTCKill){window.__boltTCKill();window.__boltTCKill=null;}}catch(e){}"
                + "var tch=document.querySelectorAll('.__boltTCH');"
                + "for(var ti=0;ti<tch.length;ti++){tch[ti].classList.remove('__boltTCH');}"
                + "try{delete window.__boltDKrun;}catch(e){}"
```

### 3j. BrowserActivity.logDarkTcpix (the draw + the 5x5 read) and its call

```
    /** v1.4.37-beta55 — the composited-pixel reader behind the tcpix line:
     *  the sample geometry (darkTcSampleJs: innerWidth + the original's
     *  viewport rect + the declared hex) -> a software draw of the WebView
     *  at view size -> a 5x5 grid of pixels per rect, each compared to the
     *  declared hex (exact or within 2/255 per channel = ok). Logs
     *  'dark tcpix <host> n=<clones> ok=<okPoints>/<points> decl=<hex>
     *  got=<the closest sample hex>' — the fix proof when got==decl, the
     *  loss proof (a dull #C04338-class reading) if a clone ever renders
     *  through the filter again. */
    protected void logDarkTcpix(final WebView w, final String host) {
        try {
            w.evaluateJavascript(MediaHook.darkTcSampleJs(), res -> {
                try {
                    String s = res == null ? "" : res.replace("\"", "");
                    if (s == null || s.isEmpty()) {
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark tcpix " + host + " none");
                        return;
                    }
                    int vw = w.getWidth(), vh = w.getHeight();
                    if (vw <= 0 || vh <= 0) return;
                    android.graphics.Bitmap bmp = android.graphics.Bitmap
                            .createBitmap(vw, vh, android.graphics.Bitmap.Config.ARGB_8888);
                    android.graphics.Canvas cv = new android.graphics.Canvas(bmp);
                    w.draw(cv);
                    String[] items = s.split(";");
                    String[] f0 = items[0].split(",");
                    float scale = vw / (float) Integer.parseInt(f0[0].trim());
                    int ok = 0, tot = 0, bestDist = 999;
                    String decl = "-", got = "-";
                    for (String it : items) {
                        String[] f = it.split(",");
                        if (f.length < 6) continue;
                        float rx = Float.parseFloat(f[1]) * scale;
                        float ry = Float.parseFloat(f[2]) * scale;
                        float rw = Float.parseFloat(f[3]) * scale;
                        float rh = Float.parseFloat(f[4]) * scale;
                        int dr = Integer.parseInt(f[5].substring(1, 3), 16);
                        int dg = Integer.parseInt(f[5].substring(3, 5), 16);
                        int db = Integer.parseInt(f[5].substring(5, 7), 16);
                        for (int gx = 1; gx <= 5; gx++) {
                            for (int gy = 1; gy <= 5; gy++) {
                                int px = (int) (rx + rw * gx / 6f);
                                int py = (int) (ry + rh * gy / 6f);
                                if (px < 0 || py < 0 || px >= vw || py >= vh) continue;
                                int c = bmp.getPixel(px, py);
                                int r = android.graphics.Color.red(c);
                                int g = android.graphics.Color.green(c);
                                int bl = android.graphics.Color.blue(c);
                                int dist = Math.abs(r - dr) + Math.abs(g - dg) + Math.abs(bl - db);
                                tot++;
                                if (Math.abs(r - dr) <= 2 && Math.abs(g - dg) <= 2 && Math.abs(bl - db) <= 2) ok++;
                                if (dist < bestDist) {
                                    bestDist = dist;
                                    decl = f[5];
                                    got = String.format(java.util.Locale.US, "#%02X%02X%02X", r, g, bl);
                                }
                            }
                        }
                    }
                    bmp.recycle();
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark tcpix " + host + " n=" + items.length + " ok=" + ok + "/" + tot
                                    + " decl=" + decl + " got=" + got);
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }

    protected void logDarkVp(final WebView w, final String line) {
```

```
                    // v1.4.37-beta55 — THE COMPOSITED-PIXEL PROOF (the
                    // lossless-render round's own diag): draw the WebView
                    // into a bitmap and read the colour under each in-view
                    // TRUE-COLOR clone against its declared hex. The counter
                    // path measured #C04338 for #D93025 (the clamp loss); the
                    // clone must read the declared hex. tcpix=none when no
                    // clone is in the viewport (honest).
                    logDarkTcpix(w, host);

```

### 3k. The render-fidelity probe's loss table (scripts/dark_fidelity_probe_beta55.py)

```
TABLE = {
    '#D93025': '#C04338',  # YouTube red — the lab measured EXACTLY this
    '#F5C518': '#E5B671',  # IMDb yellow (lab; the brain's #E5B670 is the
                            # same value under floor-rounding — the LSB coin)
    '#FA0F00': '#B84032',  # Adobe (lab; brain #B74031 — LSB coin)
    '#0087FF': '#028AEE',  # Truecaller (lab; brain #0289EE — LSB coin)
    '#1877F2': '#1B7AE1',  # FB
    '#202124': '#212124',  # mono ink — negligible (brain: #202024)
    '#FFFFFF': '#FFFFFF',  # white — exact
}

```

## (4) THE RED->GREEN PROBE OUTPUT

### 4a. The REAL Chromium run on the pristine beta54 worktree (561ab91) — RED (10 failures)

```
  "no page errors ([])"
 ]
}
FAILURES (10):
  - exactly 4 clones (cp/pr/dur/pr2; the animated one retires; no clones of clones) (got 0)
  - cp clone renders the declared #D93025 (got #C04338)
  - pr clone renders the declared #F5C518 (got #E5B671)
  - dur clone renders the declared #0087FF (got #028AEE)
  - the animated logo is retired (tca class) (got False)
  - scroll glue: original vs clone top [400, -9999]
  - after scroll the clone still reads #F5C518 (got #E5B671)
  - dialog[open] mutes the clones (mute False vis none)
  - after dialog close the clone restores (True #E5B671)
  - census tcb=5 (4 live + the retired animated) tca>=1 tccap=0 ({"small":5,"ic":0,"ni":0,"rescue":0,"mono":0,"fi":0,"late":0,"keep":0,"pix":1,"svt":0,"cvx":0,"clip":0,"lg":0,"mc":0,"mcload":0,"flg":0,"unk":0,"dur":0,"mg":0,"md":0,"mp":0,"mi":0,"vr":0})
```

The three declared colours read the loss class (#C04338 / #E5B671 /
#028AEE — the exact table), 0 clones, no mute, no census. The control
line (the counter path BEFORE the walk on both trees) reads #C04338.

### 4b. The same probe on the beta55 tree — GREEN

```
 ]
}
dark_tc_probe_beta55: ALL GREEN (/home/z/my-project/bolt-browser)
```

The full need list (20 checks): the declared hex under the cp clone
(#D93025), the pr clone (#F5C518), the dur clone (#0087FF); exactly 4
live clones (the animated logo retired: tca=1, its original visible
again); the 800 px photo NOT cloned; elementFromPoint on the clone
lands on the original img / the svg path (interaction intact); the
scroll glue (original top 400 / clone top 400 after a 300 px scroll)
and the clone still reads #F5C518 after the scroll; dialog[open]
mutes (html.__boltTCMute, the clone visibility hidden) and the dialog
paints above; after close the clone restores (#F5C518); darkClearJs
tears down (0 clones / 0 hidden / interval 0); tcf=0; the census
tcb=5 tcr=1 tca=1 tccap=0; no page errors.

### 4c. The render-fidelity probe (the pure round-trip math)

```
#D93025 -> counter-path #C04338 (merged-matrix #C04338 SAME) expected #C04338 ok
#F5C518 -> counter-path #E5B671 (merged-matrix #E5B671 SAME) expected #E5B671 ok
#FA0F00 -> counter-path #B84032 (merged-matrix #B84032 SAME) expected #B84032 ok
#0087FF -> counter-path #028AEE (merged-matrix #028AEE SAME) expected #028AEE ok
#1877F2 -> counter-path #1B7AE1 (merged-matrix #1B7AE1 SAME) expected #1B7AE1 ok
#202124 -> counter-path #212124 (merged-matrix #212124 SAME) expected #212124 ok
#FFFFFF -> counter-path #FFFFFF (merged-matrix #FFFFFF SAME) expected #FFFFFF ok
f_inv_only(#D93025) = #FF887E (the lab c4 case: the counter ALONE on an escaped top-layer element — #FF887E measured; the mis-polarized-belt class)
lossless paths: no-root-filter (per-site true-color — REFUTED for Google on device: renderer=1 + isDarkNow=0) or the TOP LAYER (measured: the unfiltered clone renders the declared hex under the full production sheet — the beta55 TC arm)
PROBE: GREEN (the round-trip loss model holds; the brain computed table confirmed)
```

### 4d. The labs that preceded the app edit (the brief's "prototype + measure")

Lab 4 (the REAL sheet, every rect verified before sampling):
controls #C04338/#E5B671; the popover clones #D93025/#F5C518/#0087FF
(the gradient svg clone with ids stripped resolves to the original's
defs); the bg far from the clones #000000 before and after (no
backdrop dim); elementFromPoint -> the original img; the sync cost
100 passes x 20 clones = 98 ms (~1 ms a pass on the sandbox desktop).

```
{
 "ctrl_svg_counter": "#C04338",
 "ctrl_img_counter": "#E5B671",
 "built": [
  true,
  true,
  true
 ],
 "rects": [
  [
   "sv",
   [
    10,
    500,
    40,
    40
   ],
   [
    10,
    500,
    40,
    40
   ],
   "fixed"
  ],
  [
   "im",
   [
    100,
    500,
    40,
    40
   ],
   [
    100,
    500,
    40,
    40
   ],
   "fixed"
  ],
  [
   "gs",
   [
    190,
    500,
    40,
    40
   ],
   [
    190,
    500,
    40,
    40
   ],
   "fixed"
  ]
 ],
 "tc_svg": "#D93025",
 "tc_img": "#F5C518",
 "tc_grad": "#0087FF",
 "bg_far_before": "#000000",
 "hit_sv": "",
 "hit_im": "im",
 "bg_far_with_popovers": "#000000",
 "after_scroll_noSync_atViewportRect": "#D93025",
 "after_scroll_noSync_atOldSpot": "#000000",
 "scrollY": 300,
 "scroll_clone_rect": [
  10,
  200
 ],
 "after_sync_atViewportRect": "#D93025",
 "dialog_top_noMute": "#00FF00",
 "dialog_top_withMute": "#00FF00",
 "errs": [],
 "built20": 20,
 "sync_ms_100x20": 98.39999999996508,
 "mk_ms_20": "n/a"
}
```

Lab 5 (the containing block, uncontaminated — lab4's scroll test ran
its own listener): the clone stayed at its VIEWPORT rect when the page
scrolled with no listener (original 1200 / clone 1500 at scrollY 300)
— the root filter does NOT create a containing block; with the capture
listener the inner scroller and the page scroll both glue (250/250,
1380/1380):

```
{"vp0_out": [1500, 1500], "page_scrolled300_noListener": [1200, 1500, 300], "inner_scrolled200_noListener": [150, 350, 200], "inner_scrolled100_withListener": [250, 250], "page_scrolled120_withListener": [1380, 1380]}

```

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE ACCEPTANCE (the eye): on google.com the YouTube favicon reads the
TRUE red, the IMDb wordmark the TRUE yellow; on play.google.com the
Truecaller / Adobe icons read true; an avatar reads true. Mono glyphs,
riders, FB/IG, flags, thumbs, TDS, github, fs, disk, seed: UNCHANGED.

THE PROVING LINES (DevLog → export → the brain):

- `dark icons <host> ... tcb=N tcr=0 tca=0 tcf=0 tccap=0 tcs=N` —
  tcb >= 1 on google (the clones built); tcf MUST read 0 (a nonzero
  tcf = the device WebView lacks popover support — the counter path
  stays, update the WebView); tccap 0 on a normal page.
- `dark autopsy www.google.com ride=- preserved=svg|inline|cp|#D93025
  vividride=` — unchanged from beta54 (vr=0; the classification stays).
- `dark tcpix www.google.com n=1 ok=25/25 decl=#D93025 got=#D93025` —
  THE FIX PROOF: the composited pixel under the clone reads the
  declared hex. `got=#C04338` (or any dull class) = a clone rendering
  through the filter on the device — the next corpse, named by the
  line. `dark tcpix <host> none` = no clone was in the viewport at the
  2.5 s read (lazy content) — scroll and export again. For a flags/
  dur preserve the declared hex is unknown to the engine (no pixel
  read) and the line reads `decl=- got=<hex>` — the got is the
  face-value reading to compare by eye.
- The residue, named: the >640 px photo class, video, canvas and
  iframes keep the counter (a clone cannot carry their frames); the
  loss stays for them (the next decision — a per-photo clone doubles
  the decode memory on the 3GB device).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE BRIEF'S DIALOG OPTION — REFUTED WITH EVIDENCE: a `<dialog>`
   reaches the top layer only through showModal(), which makes the
   rest of the page INERT (unclickable) — lab 1 rendered the declared
   hex through it, but it is unusable in production. The popover=
   manual element is the mechanism (top layer, no backdrop, no
   inertness). Measured in lab 4 under the full sheet.
2. THE BRIEF'S "sync scroll/resize" — SHARPENED BY MEASUREMENT: the
   root filter does NOT create a containing block for fixed
   descendants (the Filter Effects root exemption — lab 5), so the
   clone is position:fixed at the original's VIEWPORT rect and DOES
   need the scroll sync (lab 4 first read "glued without sync" — that
   was its own listener running; the uncontaminated lab 5 settled it).
3. THE GEOMETRY CORPSE (the lost session's lab 3 — its measurements
   were contaminated): the UA popover `inset:0` needs
   `inset:auto!important`, which then BEATS a plain inline left/top —
   the clone landed at 0,0 over the in-flow element. The geometry must
   ride inline-`!important` writes (setProperty(...,'important')).
   Lab 4 verified every rect before sampling.
4. ONE QUEUE DOOR instead of the brief's per-door list: the
   small-element verdict consumer (mn===false) + the unknown-preserve
   leg carry cp/gv/pr/pixel-colorful/flg/dur/unk through ONE door;
   the hands' widening beyond the brief's cp/gv/pr/flg (the
   pixel-colorful, dur and unknown classes) is deliberate — the same
   loss applies to them and the clone bounds itself.
5. THE BRAIN'S TABLE — the 1-LSB coin: the Chromium raster measured
   #E5B671 / #B84032 / #028AEE against the brief's #E5B670 / #B74031 /
   #0289EE (round-half-up vs floor). The model with round() matches
   Chromium on every row; the loss thesis is untouched.
6. THE FIRST PROBE RUN CLONED THE CLONES (24 deep to the cap, tccap=3,
   the animated logo capped out and never retired): the walk's late
   observer saw the engine's own clone subtree and classed it. Fixed
   with the both() skip + the tcQ closest('.__boltTC') guard; the
   probe now pins exactly 4 clones and tccap=0.
7. THE ARMING ORDER (caught in review before any probe run): tcArm at
   the walk END meant the first walk's markP -> tcQ found no queue and
   dropped every mark; the arm now rides the walk START.
8. THE HANG (the ladder's own catch, part 3): the setInterval the arm
   needs kept the node mock-DOM harnesses' event loop alive forever —
   the beta47 flags probe sat at 0% CPU for 19 minutes. The eight
   harnesses stub setInterval/clearInterval (dated notes); the tick is
   Chromium-probe territory.
9. THE LADDER'S PINS (parts 1+2): the census literal (var cnt={...
   vr:0};) in fifteen gates, the vr reader tail in nine, the verdict
   door in v1424 — re-pointed, nothing semantic changed. The
   recycled-sandbox class again: the grafted jdk21 was gone, the
   commonmark/zxing jars had to be resolved by the first compile,
   v1426's compile probe learned the jdk21 javac fallback.
10. THE DEVICE NUMBER IS NOT THE SANDBOX NUMBER: the sync cost read
    ~1 ms a pass for 20 clones here; the 3GB RMX2020 number is the
    next field read (tcs on the census line + the eye on scroll). The
    brief's fallback (per-site true-color / accept the dulling) stays
    on the table for the next brief if the device disagrees.
11. THE MAINTAINER DEBT: MAINTAINER.md is 302 KB (the law says <60 KB).
    Not touched this round (the brain's own roadmap parks the
    compression on a diagnostics round); named here so it is not lost.
12. THE SESSION RECYCLE ate the whole tree again; the anti-recycle
    system held (the remote at 6caa422 + the beta54 bundles verified
    as ancestors); the labs of the lost session were RE-RUN, not
    trusted — lab 3's contamination (item 3) is exactly why.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta56 = inversion speed; beta57 = element-picker; the version-stamp
fix + the MAINTAINER compression ride a diagnostics round. The
photo/video true-color residue (item 5's last paragraph) is the next
dark-engine decision — the owner's call after the device read. Blur
DROPPED (the owner).
