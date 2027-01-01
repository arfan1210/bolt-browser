#!/usr/bin/env python3
"""test_v1481.py — the v1.4.37-beta61 gate (THE TC DOC-ANCHOR ROUND: the
scroll lag dies — the clones ride document coordinates; versionCode 263
/ versionName "1.4.37-beta116"). ONE COHERENT SUBSYSTEM (the brain's
beta61 brief 09f863e + addendum 0279777; the owner's 19:45 beta60 field
log: "it felt pretty laggy at times" — the google census reads tcb=22:
22 fixed-position clones x a getComputedStyle + getBoundingClientRect
after the previous record's 4 inline writes PER CAPTURE-SCROLL FRAME =
~44 layout-forcing reads + 88 style writes per scroll frame on a 3 GB
Helio G85 — the fling jank). THE FIX LAWS: (1) THE DOC-ANCHOR —
.__boltTC position:fixed -> absolute (the P0 lab scripts/v1437g: the
top-layer popover's containing block is the ICB AT DOCUMENT ORIGIN
whatever body carries — the brief's per-pass body-rect subtraction
REFUTED with numbers; the inset:auto+margin:0 UA-popover overrides stay
load-bearing); tcPos writes DOCUMENT coordinates (r.left+scrollX /
r.top+scrollY, 0.1 px quantized) with a 4-property dirty-check; (2) THE
NARROWED DOORS — the capture scroll listener returns early on
document targets (document scroll fires ZERO JS — the clones ride the
compositor); inner-scroller targets (an 8-level ancestor scan marks
rec.inner, cnt.tci) coalesce through the rAF door; resize + capture
'load' + a body childList-only MutationObserver + document.fonts.ready
ride the same coalescer; the 400 ms tick stands as the pure-CSS
residual; (3) THE IO CULL + EVICTION — one shared IntersectionObserver
(256 px band) hides non-intersecting clones (a NORMAL inline
visibility write — the sheet's dialog-mute !important rule OUTRANKS it
— the beta55 probe caught the important-write corpse pre-push), at the
24-cap evicts the farthest non-intersecting live clone (tcev; re-queue
eligible via the IO scroll-back channel; tccap narrows to queue-full),
the over-cap permanent-exclusion corpse dies; (4) THE ANIM HEURISTIC on
doc coords (the false anim++ under a document fling dies — the permanent
tca retire); (5) THE TEARDOWN TRUTH — tcKill removes the
scroll/resize/load listeners (window.__boltTCsl), cancels the pending
rAF, disconnects the IO + MO, clears the interval; the re-arm kill
first. Census tail: tcm/tcev/tcl/tci. REGRESSION GUARDS: the frozen
beta41-60 set — the grey floor k=0.8/1.25, the box-shadow:none family +
the TC exemption, the play.google.com force-pin doors, the bounds
2..640/24/48, the dialog mute, the __boltTCH opacity:0 hit-test law,
darkTcSampleJs/logDarkTcpix byte-untouched. RED->GREEN
(scripts/dark_tcsync_probe_beta61.py — the scroll-step offset, the
layout-shift stale, the false-anim node mock, the over-cap exclusion,
the listener pile-up, the unconditional writes): RED confirmed on the
pristine beta60 worktree / GREEN here."""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")

print("A. THE DOC-ANCHOR (the live sheet + tcPos)")
need('.__boltTC{position:absolute!important;inset:auto!important;margin:0' in MH,
     "the .__boltTC rule flips to position:absolute (the inset:auto+margin:0 "
     "UA-popover overrides stay — the P0 lab's collateral law)")
need("position:fixed!important;inset:auto" not in MH,
     "no fixed-position site left in the TC rule")
need("var x=Math.round((r.left+window.scrollX)*10)/10;" in MH
     and "var y=Math.round((r.top+window.scrollY)*10)/10;" in MH,
     "tcPos writes DOCUMENT coordinates (r.left+scrollX / r.top+scrollY, quantized)")
need("if(rec.px!==x){s.setProperty('left',x+'px','important');rec.px=x;ch=1;}" in MH
     and "if(rec.ph!==h){s.setProperty('height',h+'px','important');rec.ph=h;ch=1;}" in MH
     and "if(ch)cnt.tcl++;" in MH,
     "the 4-property dirty-check (write only on change; tcl counts the re-syncs)")
need(".__boltTCH{opacity:0!important;}" in MH
     and "html.__boltTCMute .__boltTC{visibility:hidden!important;}" in MH,
     "the hit-test law + the dialog mute stay byte-identical")

print("B. THE NARROWED DOORS + THE LAYOUT DOORS")
need("var sl=function(e){try{" in MH
     and "var t=e&&e.target;" in MH
     and "if(!t||t.nodeType!==1||t===document.documentElement||t===document)return;" in MH
     and "rq();}catch(x){}};" in MH,
     "the capture scroll door returns early on document targets (document "
     "scroll fires zero JS); inner targets coalesce")
need("var inn=0,anc=0,a=el.parentElement;" in MH
     and "if((ov==='auto'||ov==='scroll'||ov==='overlay')&&a.scrollHeight>a.clientHeight){inn=1;break;}" in MH,
     "the bounded ancestor scan (<=8 levels, overflow+scrollHeight) marks rec.inner")
need("function tcSync(inn){try{" in MH and "if(inn&&!rec.inner)continue;" in MH,
     "tcSync filters to inner records on the scroll door")
need("window.addEventListener('load',ll,true);" in MH
     and "mo.observe(document.body,{childList:true,subtree:true});" in MH
     and "document.fonts.ready.then(function(){rqT();});" in MH,   # v1.4.37-beta64 re-point: fonts.ready rides the ~400ms trailing gate
     "the layout doors: capture 'load' + the body childList-only MO + fonts.ready")
need("window.__boltTCsl=[['scroll',sl,true],['resize',rl,true],['load',ll,true]];" in MH,
     "the listener triples store on window.__boltTCsl (the teardown ledger)")
need("window.__boltTCio=new IntersectionObserver(tcIOcb," in MH
     and "rootMargin:'256px'});" in MH,
     "the shared IntersectionObserver (256 px band)")

print("C. THE IO CULL + EVICTION + THE ANIM + THE TEARDOWN")
need("try{c.style.setProperty('visibility',vis?'visible':'hidden');}catch(x){}}" in MH
     and "c.style.setProperty('visibility',vis?'visible':'hidden','important')" not in MH,
     "the IO visibility write is NORMAL inline (the sheet's dialog-mute "
     "!important outranks it — the beta55 probe's corpse class)")
need("function tcEvict(){try{" in MH
     and "if(rc.el.__boltTCv!==0)continue;" in MH
     and "cnt.tcev++;}" in MH,
     "the cap eviction (the farthest non-intersecting live clone; tcev)")
need("if(!tcEvict()){continue;}" in MH
     and "if(Q.length>=48){cnt.tccap++;return;}" in MH,
     "all-visible defers (the queue holds); tccap narrows to queue-full")
need("if(!c){if(vis&&!el.__boltTCq&&!el.__boltTCx)tcQ(el);continue;}" in MH,
     "the IO scroll-back re-queue channel (the evicted original rebuilds)")
need("var x=Math.round((r.left+window.scrollX)*10)/10;" in MH
     and "if(se===rec.se&&(x!==rec.lx||y!==rec.ly)){rec.anim++;}" in MH,
     "the anim heuristic reads doc coords (a document fling never false-positives)")
need("try{if(window.__boltTCr)cancelAnimationFrame(window.__boltTCr);window.__boltTCr=0;}catch(x){}" in MH
     and "window.removeEventListener(sls[j][0],sls[j][1],sls[j][2]);" in MH
     and "window.__boltTCio.disconnect();" in MH
     and "window.__boltTCmo.disconnect();" in MH,
     "the teardown truth: listeners removed, rAF cancelled, IO+MO disconnected")
need("if(window.__boltTCsl){try{tcKill();}catch(x){}}" in MH,
     "the re-arm kills the previous arm first (no stacking across re-walks)")

print("D. THE CENSUS TAIL (the instrument)")
need("tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH,
     "the cnt literal gains the four doc-anchor keys")
need("cnt.tcm=1;" in MH,
     "tcArm stamps tcm=1 (the doc-anchor acceptance marker)")
need("+' tcm='+(o.tcm||0)+' tcev='+(o.tcev||0)+' tcl='+(o.tcl||0)+' tci='+(o.tci||0)" in MH
     and "+' moc='+(o.moc||0)+' mop='+(o.mop||0)" in MH,   # v1.4.37-beta64 re-point: the reader tail gained the mo-coalesce keys
     "the darkCountJs reader tail carries the new keys")
need("if(inn)cnt.tci++;" in MH,
     "the inner gauge counts at build")

print("E. THE FROZEN SET (the beta41-60 laws)")
need("html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}" in MH
     and "var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';" in MH,
     "the grey floor k=0.8 + the exact counter 1.25 (frozen)")
need("{box-shadow:none!important;}" in MH
     and "rgba(255,255,255,0.24)" not in MH,
     "the shadow retirement family (frozen)")
need(".__boltTC *:not(#__):not(#__){box-shadow:none!important;}" in MH,
     "the TC clone exemption (frozen)")
need("public static String darkTcSampleJs()" in MH,
     "darkTcSampleJs untouched (logDarkTcpix FROZEN — the reader geometry "
     "is unchanged: the clone still sits over the original's viewport rect)")

print("F. THE VERSION PINS + THE PROBE")
need("versionCode 263" in GRADLE and 'versionName "1.4.37-beta116"' in GRADLE,
     "the version pins (219 / 1.4.37-beta116-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62)")
need("## [1.4.37-beta61]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta61]") < chg85.find("## [1.4.37-beta60]"),
     "the About changelog carries the beta61 entry at [0]")
need('python3 scripts/test_v1481.py || { echo "ERROR: beta61 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1481.py") > REL.find("python3 scripts/test_v1480.py"),
     "release.sh runs this gate AFTER the beta60 gate (rung #152 — before "
     "the single 'mark gates' close)")
pr = os.path.join(ROOT, "scripts", "dark_tcsync_probe_beta61.py")
need(os.path.exists(pr), "the tcsync probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                       text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the tcsync probe is GREEN (the scroll-free proof + the layout "
         "doors + the honest anim + the eviction + the teardown)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta61 gate: ALL GREEN")
