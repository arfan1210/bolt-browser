#!/usr/bin/env python3
# beta61_p1_mediahook.py — the MediaHook TC doc-anchor surgery (the P1
# code leg): flips .__boltTC to position:absolute, rewrites tcPos (doc
# coords + dirty-check), tcMk (ancestor scan + IO observe), tcSync (doc
# coords + inner filter + tcl), tcBuild (IO eviction at cap), tcKill
# (full teardown), tcArm (the narrowed doors), the census tail, and the
# narrative comments. Anchor-sliced, asserts each anchor hits exactly.
import sys

SRC = '/home/z/my-project/bolt-browser/app/src/main/java/com/bolt/browser/media/MediaHook.java'
text = open(SRC, encoding='utf8').read()

def sub(old, new, n=1):
    global text
    if old not in text:
        if new.strip() and new in text:
            print('skip (already applied): %r...' % old[:60])
            return
        raise SystemExit('anchor missing: %r...' % old[:80])
    assert text.count(old) == n, 'anchor x%d (wanted %d): %r...' % (
        text.count(old), n, old[:80])
    text = text.replace(old, new)

# ---- 1. the sheet: position:fixed -> position:absolute + the comment ----
sub('''                + ".__boltTC{position:fixed!important;inset:auto!important;margin:0"''',
    '''                + ".__boltTC{position:absolute!important;inset:auto!important;margin:0"''')

sub('''                // must never float over a site modal; the darkSmartJs tcSync
                // toggles html.__boltTCMute.''',
    '''                // must never float over a site modal; the darkSmartJs tcSync
                // toggles html.__boltTCMute.
                // v1.4.37-beta61 — THE DOC-ANCHOR: position:absolute (not
                // fixed) at DOCUMENT coordinates — the clone scrolls WITH
                // the content on the compositor (zero JS during document
                // scroll, pixel-locked by construction; the P0 lab:
                // scripts/v1437g — the top-layer popover's containing block
                // is the ICB at document origin, whatever body carries; the
                // inset:auto+margin:0 overrides stay load-bearing — the UA
                // popover auto-margins otherwise shift the box).''')

# ---- 2. the walk narrative comment ----
sub('''                // page inert, so it is unusable). The clone is position:fixed at the
                // original's VIEWPORT rect (the root filter does NOT create a
                // containing block - the lab measured the viewport CB), glued by a
                // capture-phase scroll/resize listener (rAF-coalesced; inner scrollers
                // too) + a 400 ms poll that also retires self-moving (animated)
                // originals back to the counter path and rebuilds on an IMG src swap.''',
    '''                // the page inert, so it is unusable). The clone is position:absolute
                // at the original's DOCUMENT rect (r.left+scrollX/r.top+scrollY —
                // v1.4.37-beta61 THE DOC-ANCHOR: it scrolls WITH the content on the
                // compositor, glued by construction; the fixed-position corpse
                // chased compositor scroll with main-thread JS — the fling jank);
                // the sync doors narrow to INNER scrollers (an 8-level ancestor
                // scan marks rec.inner) + the layout doors (resize, capture 'load',
                // a body childList-only MutationObserver, document.fonts.ready —
                // all rAF-coalesced) + a 400 ms poll that also retires self-moving
                // (animated) originals back to the counter path and rebuilds on an
                // IMG src swap (the pure-CSS residual rides the poll — honest).''')

sub('''                // retired, tca animated-retired, tcf failed (no popover support /
                // exception), tccap over-cap, tcs syncs. The teardown handle
                // window.__boltTCKill rides darkClearJs / darkStripJs.''',
    '''                // retired, tca animated-retired, tcf failed (no popover support /
                // exception), tccap over-cap, tcs syncs; beta61 adds tcm (1=
                // doc-anchor), tcev (IO evictions at the cap), tcl (layout
                // re-syncs where the doc rect moved), tci (inner-scroller
                // records). One shared IntersectionObserver (256 px band)
                // hides non-intersecting clones (no rebuild) and at the 24-cap
                // EVICTS the farthest non-intersecting live clone (re-queue
                // eligible — the over-cap permanent exclusion dies). The
                // teardown handle window.__boltTCKill rides darkClearJs /
                // darkStripJs (the full teardown: listeners + rAF + IO + MO).''')

# ---- 3. tcPos: doc coords + the 4-property dirty-check ----
sub('''                + "function tcPos(rec){try{"
                + "var r=rec.el.getBoundingClientRect();"
                + "var s=rec.c.style;"
                + "s.setProperty('left',r.left+'px','important');"
                + "s.setProperty('top',r.top+'px','important');"
                + "s.setProperty('width',r.width+'px','important');"
                + "s.setProperty('height',r.height+'px','important');"
                + "}catch(x){}}"''',
    '''                + "function tcPos(rec){try{"
                + "var r=rec.el.getBoundingClientRect();"
                // v1.4.37-beta61 — DOCUMENT coordinates (the doc-anchor), a
                // 0.1 px quantize kills float-jitter rewrites, the dirty
                // check writes ONLY on change (the no-op write churn corpse:
                // 4 writes x 24 clones per scroll frame)
                + "var x=Math.round((r.left+window.scrollX)*10)/10;"
                + "var y=Math.round((r.top+window.scrollY)*10)/10;"
                + "var w=Math.round(r.width*10)/10;"
                + "var h=Math.round(r.height*10)/10;"
                + "var s=rec.c.style;var ch=0;"
                + "if(rec.px!==x){s.setProperty('left',x+'px','important');rec.px=x;ch=1;}"
                + "if(rec.py!==y){s.setProperty('top',y+'px','important');rec.py=y;ch=1;}"
                + "if(rec.pw!==w){s.setProperty('width',w+'px','important');rec.pw=w;ch=1;}"
                + "if(rec.ph!==h){s.setProperty('height',h+'px','important');rec.ph=h;ch=1;}"
                + "if(ch)cnt.tcl++;"
                + "}catch(x){}}"''')

# ---- 4. tcMk: the record + the ancestor scan + the IO observe ----
sub('''                + "el.__boltTCc=c;"
                + "var rec={el:el,c:c,inner:inner,src:src,anim:0,se:0,lx:r.left,ly:r.top};"
                + "window.__boltTCs.push(rec);"
                + "cnt.tcb++;"
                + "tcPos(rec);"
                + "return true;"
                + "}catch(x){cnt.tcf++;return false;}}"''',
    '''                + "el.__boltTCc=c;"
                // v1.4.37-beta61 — the inner-scan (<=8 ancestor levels,
                // computed overflow auto/scroll + scrollHeight>clientHeight
                // -> rec.inner: the listener path stays for inner-scroller
                // icons — the named trade) + the shared IO observe
                + "var inn=0,anc=0,a=el.parentElement;"
                + "while(a&&anc<8){try{var acs=getComputedStyle(a);"
                + "var ov=acs.overflowY||acs.overflow;"
                + "if((ov==='auto'||ov==='scroll'||ov==='overlay')&&a.scrollHeight>a.clientHeight){inn=1;break;}"
                + "}catch(x){break;}a=a.parentElement;anc++;}"
                + "if(inn)cnt.tci++;"
                + "var rec={el:el,c:c,inner:inn,src:src,anim:0,se:0,lx:0,ly:0,px:null,py:null,pw:null,ph:null};"
                + "window.__boltTCs.push(rec);"
                + "try{if(window.__boltTCio)window.__boltTCio.observe(el);}catch(x){}"
                + "cnt.tcb++;"
                + "tcPos(rec);"
                + "rec.lx=rec.px;rec.ly=rec.py;"
                + "return true;"
                + "}catch(x){cnt.tcf++;return false;}}"''')

# ---- 5. tcRm: keep the IO observation (the evicted/retired original stays
#         observed — the scroll-back re-queue channel; tcKill disconnects) ----
sub('''                + "function tcRm(i){try{"
                + "var L=window.__boltTCs;var rec=L[i];"
                + "try{if(typeof rec.c.hidePopover==='function')rec.c.hidePopover();}catch(x){}"''',
    '''                + "function tcRm(i){try{"
                + "var L=window.__boltTCs;var rec=L[i];"
                // v1.4.37-beta61 — the IO observe stays (the scroll-back
                // re-queue channel; the shared IO disconnects at tcKill)
                + "try{if(window.__boltTCio&&rec.el)window.__boltTCio.observe(rec.el);}catch(x){}"
                + "try{if(typeof rec.c.hidePopover==='function')rec.c.hidePopover();}catch(x){}"''')

# ---- 6. tcSync: doc coords + the inner filter ----
sub('''                + "function tcSync(){try{"
                + "if(!window.__boltDKrun){tcKill();return;}"
                + "var L=window.__boltTCs;if(!L.length)return;"
                + "cnt.tcs++;"''',
    '''                + "function tcSync(inn){try{"
                // v1.4.37-beta61 — inn=1: the inner-only door (the capture
                // scroll listener calls it for INNER targets only — a
                // document scroll never calls it at all); every other door
                // (resize/load/MO/fonts/tick) syncs ALL
                + "if(!window.__boltDKrun){tcKill();return;}"
                + "var L=window.__boltTCs;if(!L.length)return;"
                + "cnt.tcs++;"''')

sub('''                + "for(var i=L.length-1;i>=0;i--){var rec=L[i];var el=rec.el;"
                + "if(!document.documentElement.contains(el)||!document.body.contains(rec.c)){tcRm(i);continue;}"''',
    '''                + "for(var i=L.length-1;i>=0;i--){var rec=L[i];var el=rec.el;"
                + "if(inn&&!rec.inner)continue;"
                + "if(!document.documentElement.contains(el)||!document.body.contains(rec.c)){tcRm(i);continue;}"''')

sub('''                + "if(r.width<1||r.height<1){tcRm(i);continue;}"
                + "if(se===rec.se&&(r.left!==rec.lx||r.top!==rec.ly)){rec.anim++;}else{rec.anim=0;}"
                + "rec.se=se;rec.lx=r.left;rec.ly=r.top;"
                + "if(rec.anim>=3){cnt.tca++;tcRm(i);el.__boltTCx=1;continue;}"''',
    '''                + "if(r.width<1||r.height<1){tcRm(i);continue;}"
                // v1.4.37-beta61 — the anim heuristic on DOCUMENT coords
                // (root 2's corpse: a document fling moves the VIEWPORT
                // rect of a static icon -> false anim++ -> the permanent
                // tca retire; the doc coords only move under GENUINE
                // self-motion)
                + "var x=Math.round((r.left+window.scrollX)*10)/10;"
                + "var y=Math.round((r.top+window.scrollY)*10)/10;"
                + "if(se===rec.se&&(x!==rec.lx||y!==rec.ly)){rec.anim++;}else{rec.anim=0;}"
                + "rec.se=se;rec.lx=x;rec.ly=y;"
                + "if(rec.anim>=3){cnt.tca++;tcRm(i);el.__boltTCx=1;continue;}"''')

# ---- 7. tcBuild: the IO eviction at the cap ----
sub('''                + "if(window.__boltTCs.length>=24){cnt.tccap++;el.__boltTCx=1;el.__boltTCq=0;Q.splice(i,1);continue;}"''',
    '''                // v1.4.37-beta61 — THE IO EVICTION (the over-cap permanent
                // exclusion corpse: icon-dense pages banned everything past
                // 24 FOREVER — the Play Store grid class): at the cap evict
                // the FARTHEST non-intersecting live clone (tcRm, re-queue
                // eligible via the shared IO — NO tcx); all-24-visible ->
                // defer (the queue holds the newcomer); tccap narrows to
                // queue-full only (tcQ's 48 leg)
                + "if(window.__boltTCs.length>=24){"
                + "if(!tcEvict()){continue;}"
                + "cnt.tcev++;}"''')

# ---- 8. tcKill: the full teardown truth ----
sub('''                + "function tcKill(){try{"
                + "var L=window.__boltTCs;"
                + "for(var i=L.length-1;i>=0;i--)tcRm(i);"
                + "var Q=window.__boltTCQ;Q.length=0;"
                + "if(window.__boltTCiv){clearInterval(window.__boltTCiv);window.__boltTCiv=0;}"
                + "try{document.documentElement.classList.remove('__boltTCMute');}catch(x){}"
                + "window.__boltTCm=false;"
                + "}catch(x){}}"''',
    '''                + "function tcEvict(){try{"
                + "var L=window.__boltTCs;if(!L.length)return false;"
                + "var best=-1,bd=-1;var vy=window.scrollY+window.innerHeight/2;"
                + "for(var j=0;j<L.length;j++){var rc=L[j];"
                + "if(rc.el.__boltTCv!==0)continue;"
                + "var ry=rc.el.getBoundingClientRect().top+window.scrollY;"
                + "var d=Math.abs(ry-vy);if(d>bd){bd=d;best=j;}}"
                + "if(best<0)return false;"
                + "tcRm(best);"
                + "return true;"
                + "}catch(x){return false;}}"
                + "function tcIOcb(es){try{"
                // v1.4.37-beta61 — the shared IntersectionObserver: hide/show
                // the clone by visibility (NO rebuild, NO retirement); the
                // evicted original that scrolls back in view RE-QUEUES here
                + "for(var j=0;j<es.length;j++){var e=es[j];var el=e.target;"
                + "var vis=e.isIntersecting?1:0;el.__boltTCv=vis;"
                + "var c=el.__boltTCc;"
                + "if(!c){if(vis&&!el.__boltTCq&&!el.__boltTCx)tcQ(el);continue;}"
                + "try{c.style.setProperty('visibility',vis?'visible':'hidden','important');}catch(x){}}"
                + "}catch(x){}}"
                + "function tcKill(){try{"
                + "var L=window.__boltTCs;"
                + "for(var i=L.length-1;i>=0;i--)tcRm(i);"
                + "var Q=window.__boltTCQ;Q.length=0;"
                + "if(window.__boltTCiv){clearInterval(window.__boltTCiv);window.__boltTCiv=0;}"
                // v1.4.37-beta61 — THE TEARDOWN TRUTH (the listener
                // pile-up corpse: every re-walk stacked another pair on
                // window; the pending rAF leaked; the IO/MO hung)
                + "try{if(window.__boltTCr)cancelAnimationFrame(window.__boltTCr);window.__boltTCr=0;}catch(x){}"
                + "try{var sls=window.__boltTCsl||[];"
                + "for(var j=0;j<sls.length;j++){window.removeEventListener(sls[j][0],sls[j][1],sls[j][2]);}"
                + "window.__boltTCsl=null;}catch(x){}"
                + "try{if(window.__boltTCio){window.__boltTCio.disconnect();}window.__boltTCio=null;}catch(x){}"
                + "try{if(window.__boltTCmo){window.__boltTCmo.disconnect();}window.__boltTCmo=null;}catch(x){}"
                + "try{document.documentElement.classList.remove('__boltTCMute');}catch(x){}"
                + "window.__boltTCm=false;"
                + "}catch(x){}}"''')

# ---- 9. tcArm: the narrowed doors + the shared IO ----
sub('''                + "function tcArm(){try{"
                + "window.__boltTCs=[];window.__boltTCQ=[];window.__boltTCse=0;window.__boltTCm=false;"
                + "window.__boltTCend=Date.now()+15000;"
                + "window.__boltTCKill=tcKill;"
                + "var sl=function(){if(window.__boltTCr)return;"
                + "window.__boltTCr=requestAnimationFrame(function(){window.__boltTCr=0;"
                + "window.__boltTCse=(window.__boltTCse||0)+1;tcSync();});};"
                + "window.addEventListener('scroll',sl,true);"
                + "window.addEventListener('resize',sl,true);"
                + "window.__boltTCiv=setInterval(tcTick,400);"
                + "}catch(x){}}"''',
    '''                + "function tcArm(){try{"
                + "window.__boltTCs=[];window.__boltTCQ=[];window.__boltTCse=0;window.__boltTCm=false;"
                + "window.__boltTCend=Date.now()+15000;"
                + "window.__boltTCKill=tcKill;"
                + "cnt.tcm=1;"
                // v1.4.37-beta61 — the rAF coalescer (the se epoch bumps
                // ONLY through a door — the self-motion detector still
                // rides the 400 ms tick, which never bumps it)
                + "var rq=function(){if(window.__boltTCr)return;"
                + "window.__boltTCr=requestAnimationFrame(function(){window.__boltTCr=0;"
                + "window.__boltTCse=(window.__boltTCse||0)+1;tcSync();});};"
                // THE INNER-ONLY SCROLL DOOR: a document scroll needs NO
                // sync (the clone rides document coordinates — glued by
                // construction); ONLY inner-scroller targets coalesce here
                + "var sl=function(e){try{"
                + "var t=e&&e.target;"
                + "if(!t||t.nodeType!==1||t===document.documentElement||t===document)return;"
                + "rq();}catch(x){}};"
                + "var rl=function(){rq();};"
                // THE LAYOUT DOORS: capture 'load' (late images/ads — the
                // biggest real shifter) + the bounded body MutationObserver
                // (childList+subtree ONLY) + document.fonts.ready (one)
                + "var ll=function(){rq();};"
                + "window.addEventListener('scroll',sl,true);"
                + "window.addEventListener('resize',rl,true);"
                + "window.addEventListener('load',ll,true);"
                + "try{var mo=new MutationObserver(function(muts){rq();});"
                + "mo.observe(document.body,{childList:true,subtree:true});"
                + "window.__boltTCmo=mo;}catch(x){}"
                + "try{if(document.fonts&&document.fonts.ready)"
                + "document.fonts.ready.then(function(){rq();});}catch(x){}"
                + "window.__boltTCsl=[['scroll',sl,true],['resize',rl,true],['load',ll,true]];"
                // THE SHARED IO (256 px prefetch band): the visibility cull
                // + the re-queue channel + the eviction's candidate marks
                + "try{window.__boltTCio=new IntersectionObserver(tcIOcb,"
                + "{root:null,rootMargin:'256px'});}catch(x){window.__boltTCio=null;}"
                + "window.__boltTCiv=setInterval(tcTick,400);"
                + "}catch(x){}}"''')

open(SRC, 'w', encoding='utf8').write(text)
print('MediaHook surgery: all anchors hit; written.')
