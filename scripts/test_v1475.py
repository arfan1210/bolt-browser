#!/usr/bin/env python3
"""test_v1475.py — the v1.4.37-beta55 gate (THE TRUE-COLOR ARM — the
lossless-render round; versionCode 252 / versionName "1.4.37-beta105").
ONE COHERENT BUG (the brain's beta55 brief, MAINTAINER 6caa422): a
preserved colourful element renders through F(F^-1(x)) — the media
counter under the root filter — and the round trip is LOSSY for
saturated colours (the intermediate hue-rotate clamps a channel at the
8-bit element raster; the brain's computed table confirmed by the lab
on a real Chromium: #D93025 -> #C04338, #F5C518 -> #E5B671, #0087FF ->
#028AEE, #FA0F00 -> #B84032). vr=0 on the beta54 field log proves the
CLASSIFICATION right; the dulling is the render path. THE FIX LAW: the
preserved colourful element renders OUTSIDE the root filter — an
UNFILTERED clone in the TOP LAYER (a popover=manual element; the lab
measured the declared hex exactly under the full production sheet; the
root filter does NOT create a containing block, so the clone is
position:fixed at the original's VIEWPORT rect, glued by a capture-
phase scroll/resize listener + a 400 ms poll that retires self-moving
originals and rebuilds on an IMG src swap). ONE QUEUE DOOR (the small-
element verdict consumer: mn===false — cp/gv/pr/pixel-colorful/flg/
dur/unk all land there), bounded (IMG + inline SVG, 2..640 px, 24
live / 48 queued, no foreignObject, the engine's own .__boltTC subtree
is never walked), the original stays hit-testable under opacity:0, a
site dialog[open] mutes the clones, darkClearJs/darkStripJs tear the
arm down through window.__boltTCKill. The diag: the census tcb/tcr/
tca/tcf/tccap/tcs (the dark icons line) + the composited-pixel proof
(dark tcpix: a WebView software draw sampled against the declared hex).
REGRESSION GUARDS: the beta49-54 probes stay GREEN on this tree; F
itself, the fullscreen family, the fs pair, the seed guard and the vp
tail are FROZEN; mono media + riders keep the counter path.
RED->GREEN (scripts/dark_tc_probe_beta55.py — the REAL extracted
darkSmartJs + sheet + clear in playwright Chromium): RED on the
pristine beta54 worktree (10 failures: the three declared colours read
the loss class #C04338/#E5B671/#028AEE, 0 clones, no mute, no census)
/ GREEN here. The render-fidelity probe (dark_fidelity_probe_beta55.py,
the pure round-trip math) is pinned GREEN beside it."""

import os
import re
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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")
CHK = rd("scripts/check_dark_js.py")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE SHEET (the true-color rules ride the production sheet verbatim)")
sheet = MH  # the literals are unique in the file; the method spans ~20 KB with comments
for lit, what in [
    ('.__boltTC{position:absolute!important;inset:auto!important;margin:0', ".__boltTC: fixed + the UA popover geometry overridden !important (inset:auto/margin)"),
    ('!important;padding:0!important;border:0!important;background:', "padding/border overridden !important"),
    ('transparent!important;overflow:visible!important;pointer-events:', "background/overflow/pointer-events overridden !important"),
    ('.__boltTC *{filter:none!important;}', "the clone subtree is filter:none (the type-selector counters never reach it)"),
    ('.__boltTC svg,.__boltTC img{display:block!important;}', "the clone media is display:block (no inline baseline gap)"),
    ('.__boltTCH{opacity:0!important;}', "the original under the clone is opacity:0 (hit-testable — not visibility:hidden)"),
    ('html.__boltTCMute .__boltTC{visibility:hidden!important;}', "the mute rule (a site dialog[open] hides every clone)"),
    ('html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}', "F ITSELF unchanged (the root sheet the arm escapes)  # v1.4.37-beta60 re-point (2026-12-21): the grey-floor round — k=0.8 (white->#1A)"),
]:
    need(lit in sheet, what)
need(sheet.count("html{filter:") == 1, "one root filter rule only")

print("B. THE QUEUE DOOR + THE MANAGER (darkSmartJs)")
door = seg(MH, "if(m>0){", 400)
need("if(mn===false){tcQ(el);return false;}" in MH
     and "if(mn===false)return false;" not in MH,
     "the ONE queue door: the small-element verdict consumer queues every NOT-mono preserve (mn===false)")
need("cnt.unk++;}}catch(x){}tcQ(el);" in MH,
     "the unknown-preserve leg queues too (tainted cross-origin / undecoded images — the clone needs no pixel read)")
need(MH.count("tcQ(el);") == 4 and MH.count("function tcQ(el)") == 1,  # v1.4.37-beta61 re-point (2026-12-21): the IO re-queue channel adds the 4th caller (the scroll-back rebuild)
     "the tcQ call census (the verdict door + the unknown leg + the src-swap re-queue + the IO scroll-back re-queue = 4 callers, one definition)")
need("el.__boltTChx=hx;" in MH and "tcQ(el);" not in seg(MH, "function markP(el,br,hx)", 400),
     "markP stashes the declared hex for the pixel diag and does NOT queue (one door)")
need("if(el.closest&&el.closest('.__boltTC'))return;" in MH,
     "tcQ never queues inside the engine's own clone subtree (no clones of clones)")
need("if(e&&e.closest){try{if(e.closest('.__boltTC'))return;}catch(x){}}" in MH,
     "the walk (both) never classes the clone subtree")
for fn in ("function tcQ(el)", "function tcPos(rec)", "function tcMk(el)", "function tcRm(i)",
           "function tcSync(inn)", "function tcBuild()", "function tcKill()", "function tcTick()",
           "function tcArm()"):
    need(fn in MH, fn + " rides darkSmartJs")
mk = seg(MH, "function tcMk(el)", 3000)
need("if(typeof c.showPopover!=='function'){cnt.tcf++;return false;}" in mk,
     "the popover feature check (an old WebView retires to the counter path, tcf counts it)")
need("if(r.width<2||r.height<2||r.width>640||r.height>640)return false;" in mk,
     "the size bounds (2..640 px a side)")
need("if(el.querySelector('foreignObject'))return false;" in mk,
     "an SVG with a foreignObject is never cloned")
need("c.showPopover();" in mk and "el.classList.add('__boltTCH');" in mk and "el.__boltTCc=c;" in mk and mk.find("c.showPopover();") < mk.find("el.classList.add('__boltTCH');") < mk.find("el.__boltTCc=c;"),
     "the original is hidden ONLY after showPopover succeeded")
need("if(rec.px!==x){s.setProperty('left',x+'px','important');rec.px=x;ch=1;}" in MH,
     "the clone geometry rides inline-important writes (the inset:auto sheet rule beats a plain inline left/top — the lab's corpse)")
sync = seg(MH, "function tcSync(inn)", 2400)  # v1.4.37-beta61 re-point (2026-12-21): the doc-anchor round — the sync filters to inner records on the scroll door
need("if(se===rec.se&&(x!==rec.lx||y!==rec.ly)){rec.anim++;}else{rec.anim=0;}" in sync
     and "if(rec.anim>=3){cnt.tca++;tcRm(i);el.__boltTCx=1;continue;}" in sync,
     "the animated retire: 3 polls of self-motion with NO scroll epoch between them -> back to the counter")
need("window.__boltTCse=(window.__boltTCse||0)+1;tcSync();" in MH
     and "window.addEventListener('scroll',sl,true);" in MH,
     "the scroll epoch bumps on the capture-phase scroll listener (page + inner scrollers)")
need("var mute=!!document.querySelector('dialog[open]');" in sync
     and "document.documentElement.classList.add('__boltTCMute')" in sync,
     "the site-dialog mute toggles html.__boltTCMute")
need("if(!window.__boltDKrun){tcKill();return;}" in MH,
     "the dead-hand law: a pulled inversion kills the arm")
need("window.__boltTCKill=tcKill;" in MH
     and MH.count("try{if(window.__boltTCKill){window.__boltTCKill();window.__boltTCKill=null;}}catch(e){}") == 2,
     "the teardown handle + BOTH clear and strip call it")
need("vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH
     and "+' tcb='+(o.tcb||0)+' tcr='+(o.tcr||0)+' tca='+(o.tca||0)" in MH,
     "the census object + the dark icons readback tail (tcb/tcr/tca/tcf/tccap/tcs)")
need("if(window.__boltTCs.length>=24){" in MH and "if(!tcEvict()){continue;}" in MH and "if(Q.length>=48){cnt.tccap++;return;}" in MH,  # v1.4.37-beta61 re-point (2026-12-21): the doc-anchor round — the 24-cap EVICTS the farthest non-intersecting live clone (tcev) instead of the permanent tcx ban; tccap narrows to queue-full
     "the caps: 24 live clones (evict-and-rebuild at the cap) / 48 queued")

print("C. THE DIAG (the composited-pixel proof)")
need("public static String darkTcSampleJs()" in MH
     and "return o.join(';')" in seg(MH, "public static String darkTcSampleJs()", 1500),
     "darkTcSampleJs returns innerWidth + the in-view clone rects + the declared hex")
need("logDarkTcpix(w, host);" not in BA and "protected void logDarkTcpix(final WebView w, final String host)" in BA
     and "w.draw(cv);" in BA and "bmp.getPixel(px, py)" in BA
     and "\"dark tcpix \" + host" in BA,
     "BrowserActivity draws the WebView and reads the pixels under the clones (the tcpix line — beta71 re-point (2026-12-24): the AUTO-CALL retired from the production hot path (the main-thread ~4.4 MB software draw per dark late-re-probe, the jank lever); the METHOD + the pixel-read body + the diag line STAY whole as the manual diag the law guards)")
need("\"darkTcSampleJs\"" in CHK,
     "the syntax gate covers darkTcSampleJs (the beta48 widening law: every evaluateJavascript method is node-checked)")

print("D. THE VERSION PINS + THE LADDER")
need("versionCode 252" in GRADLE
     and 'versionName "1.4.37-beta105"' in GRADLE,
     "the version pins (219 / 1.4.37-beta105-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56)")
need("## [1.4.37-beta55]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta55]") < chg85.find("## [1.4.37-beta54]"),
     "the About changelog carries the beta55 entry at [0]")
need("python3 scripts/test_v1475.py || { echo \"ERROR: beta55 gate failed\"; exit 1; }" in REL
     and REL.find("python3 scripts/test_v1475.py") > REL.find("python3 scripts/test_v1474.py"),
     "release.sh runs this gate AFTER the beta54 gate (rung #116)")

print("E. THE PROBES (the pure round-trip math + the REAL Chromium run of the shipped code)")
import subprocess
fid = os.path.join(ROOT, "scripts", "dark_fidelity_probe_beta55.py")
need(os.path.exists(fid), "the render-fidelity probe rides the repo")
if os.path.exists(fid):
    r = subprocess.run([sys.executable, fid], capture_output=True, text=True, cwd=ROOT)
    print("      " + (r.stdout or "").strip().replace("\n", "\n      ")[:900])
    need(r.returncode == 0, "the render-fidelity probe is GREEN (the F(F^-1) loss table under the beta59 k (the fidelity probe's dated re-point))")
probe = os.path.join(ROOT, "scripts", "dark_tc_probe_beta55.py")
need(os.path.exists(probe), "the true-color probe rides the repo")
if os.path.exists(probe):
    r = subprocess.run([sys.executable, probe, ROOT, "/tmp/dark_tc_probe_gate"],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    tail = out.strip().split("\n")
    print("      " + "\n      ".join(tail[-3:])[:600])
    need(r.returncode == 0,
         "the true-color probe is GREEN on the SHIPPED code (the real darkSmartJs + sheet in Chromium: "
         "the declared hex #D93025/#F5C518/#0087FF under the clones, the animated retire, the >640 "
         "photo untouched, the scroll glue, the dialog mute, the teardown, tcf=0)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta55 gate: ALL GREEN")
