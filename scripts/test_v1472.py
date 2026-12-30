#!/usr/bin/env python3
"""test_v1472.py — the v1.4.37-beta52 gate (THE INLINE-SVG CHILD-FILL
ROUND; versionCode 253 / versionName "1.4.37-beta106"). ONE COHERENT BUG
(the brain's beta52 brief; the owner's 12-19 log on beta51: the favicon
STILL intermittently purple — the pixMono SVG-skip landed (mp=0) but
was NOT the whole root): monoOf's SVG branch, root fill=none +
stroke=none -> childStrokeDark reads child STROKES ONLY, never FILLS —
the red play-button is a child FILL (no stroke) -> null -> falls to
gray(cs.color) = the INHERITED gray -> TRUE -> rides F -> PURPLE. The
12-19 log: zero IMG|dsvg, all rides svg|inline|sg, md=0 mp=0 mi=0.
THE FIX LAW: (1) COLOR — childStrokeDark -> childPaintDark: the child
paint read is FILLS+STROKES with the beta50 saturation bound (a VIVID
child paint, spread > 64 -> the SVG is CONTENT -> PRESERVED through the
cp door; a DARK child paint still RIDES — the beta32 hamburger guard; a
light set preserves; no painted child -> null -> gray(cs.color)); the
root-none fallback consults child FILLS BEFORE gray(cs.color);
(2) DIAG — the sg ride mark records the ACTUAL vivid child paint hex +
the VIVID-RIDE watchdog (cnt.vr + window.__boltVR + the vividride=
segment in darkAutopsyJs) surfaces a vivid-child ride even under 825
gray glyphs (the first-8 cap was blind); (3) CRISP ROLLBACK — the whole
__boltCR arm RETIRES (the owner DROPPED blur: the composited layers
cost memory on the 3GB RMX2020 at ~100 tabs, no crisp gain by the eye):
the CSS rule, the CR var, svgMedia, the walk pin, the cr census, the
__boltCRE sample, the darkSvgCrispJs reader, the BrowserActivity
svgcrisp line, the check_dark_js entry.
REGRESSION GUARDS: the beta49+beta50+beta51 probes stay GREEN (the
beta51 probe's crisp cases dated re-pointed to the rollback law — the
experiment they pinned is retired); navy hamburger + white knockout +
dark ink ride; FB/IG hold; mono svg-data glyphs ride; F/darkIsNowJs/
the fs pair/the disk layer/the seed reasons/the vp tail — all FROZEN.
RED->GREEN (scripts/dark_svg_probe_beta52.py, the node mock-DOM harness
with the child-shape extension + the watchdog gap case + the reader
unit): RED on the pristine beta51 worktree (the root-none red child-FILL
svg RODE via gray(cs.color) — THE bug; the vivid-ride diag absent; the
crisp arm present) / GREEN here. NO REGRESSION: beta41-51 hold."""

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


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE CHILD-PAINT LAW (FIX 1 — fills+strokes, the vivid veto)")
cpd = seg(MH, "function childPaintDark(el){try{", 1400)
need("function childPaintDark(el){try{" in MH,
     "childPaintDark ships (the old strokes-only read is retired)")
need("try{window.__boltVC=null;}catch(x){}" in cpd
     and "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in cpd,
     "the __boltVC side-channel rides the verdict (the REAL vivid hex reaches the caller)")
need("sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text')" in cpd,
     "the child shape net widens (ellipse + text — the fill-read robustness)")
need("if(c2.fill&&c2.fill!=='none')fp=c2.fill;" in cpd
     and "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;" in cpd,
     "the child read answers FILLS+STROKES (both paints, each shape)")
need("if(s1!==null&&s1>64){if(!viv)viv=p1;continue;}" in cpd,
     "the vivid veto consults the beta50 saturation bound (spread > 64)")
need("if(l1!==null&&l1<0.35)dark=true;}}" in cpd
     and "if(dark)return true;" in cpd,
     "a DARK child paint still rides (the beta32 hamburger guard)")
need("return seen>0?false:null;}catch(e){return null}}" in cpd,
     "the light-inked knockout class preserves; no painted child answers null")
mono = seg(MH, "if(t==='SVG'){var f=(cs.fill&&cs.fill!=='none')?cs.fill:null;", 1400)  # v1.4.37-beta52: 900->1400 (the cp-door comment widened the root-none leg)
need("var cdk=childPaintDark(el);" in mono,
     "monoOf's root-none leg consults the child paints")
need("markP(el,'cp',hexOf(vch));" in mono,
     "the cp preserve door names the REAL vivid hex (the favicon preserved with its red hex)")
need("var gc=gray(cs.color);" in mono,
     "the null class alone falls to the inherited gray (the ladder order)")
resc = seg(MH, "function darkSvgEl", 2400)  # v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now
need("var cdk=childPaintDark(el);" in resc,
     "the rescue's darkSvgEl rides the child-paint read (the parity: dark fills rescue, vivid never rescue-inverts)")

print("B. THE VIVID-RIDE DIAG (FIX 2 — the watchdog + the census + the reader)")
need("function childVividHex(el){try{" in MH
     and "seen<32" in seg(MH, "function childVividHex(el){try{", 900),
     "the watchdog scan (v1.4.37-beta53 re-point (2026-12-19): the 32-cap alignment — the verdict-cap widening round carried BOTH scans to the same 32 bound; the beta52 pair was 8 verdict / 16 watchdog)")
mk = seg(MH, "function mark(el,br,hx){try{", 1200)
need("if((el.tagName||'').toUpperCase()==='SVG'){" in mk
     and "var vh=childVividHex(el);" in mk,
     "the watchdog rides the mark at the element's FIRST ride (SVG rides only)")
need("hx=hexOf(vh);cnt.vr++;" in mk
     and "window.__boltVR.push(" in mk,
     "the ride mark records the ACTUAL vivid hex + counts vr + samples __boltVR")
need("mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH,
     "the census carries vr:0 (the vivid-ride count — the corpse signature)")
need("try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}" in MH,
     "the __boltVR sample array inits beside the autopsy arrays")
need("' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH,
     "the dark icons readback carries the vr tail beside mg/md/mp/mi")
aut = seg(MH, "public static String darkAutopsyJs()", 900)
need("V=window.__boltVR||[]" in aut
     and "' vividride='+v" in aut,
     "the autopsy reader appends the vividride segment (the favicon's door surfaces under 825 gray rides)")

print("C. THE CRISP ROLLBACK (FIX 3 — the owner DROPPED blur)")
need(".__boltCR{" not in MH
     and "image-rendering:crisp-edges" not in MH
     and "transform:translateZ(0);}" not in MH,
     "the crisp CSS rule is GONE (the composited-layer cost bought no crisp gain)")
need("MC='__boltMC';var n=0;" in MH and "CR='__boltCR'" not in MH,
     "the CR class var is GONE from the walk's constants")
need("function svgMedia(el){try{" not in MH,
     "the svgMedia scope test is GONE (no crisp arm left to scope)")
need("el.__boltCRm=1" not in MH and "window.__boltCRE" not in MH,
     "the CR walk pin + the __boltCRE sample are GONE")
need("public static String darkSvgCrispJs" not in MH,
     "the darkSvgCrispJs reader method is GONE")
need("MediaHook.darkSvgCrispJs()" not in BA,
     "the BrowserActivity svgcrisp line is GONE")
need('"darkSvgCrispJs"' not in rd("scripts/check_dark_js.py"),
     "check_dark_js drops the retired reader from the standing syntax gate")

print("D. THE BEHAVIORAL PROBE (RED on beta51 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_svg_probe_beta52.py")
need(os.path.exists(probe_path), "the beta52 probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1700])
    need(r.returncode == 0,
         "the probe is GREEN (the root-none red child-FILL svg preserves through "
         "the child-paint veto; the watchdog names a vivid ride with its hex; "
         "the crisp arm is gone; the frozen guards hold)")
    b51 = os.path.join(ROOT, "scripts", "dark_svg_probe_beta51.py")
    if os.path.exists(b51):
        r2 = subprocess.run([sys.executable, b51],
                             capture_output=True, text=True, cwd=ROOT)
        need(r2.returncode == 0,
             "the beta51 probe is STILL GREEN on this tree (the vector-first law "
             "holds; the crisp cases re-pointed to the rollback law — the "
             "experiment they pinned is retired)")
    b50 = os.path.join(ROOT, "scripts", "dark_logo_probe_beta50.py")
    if os.path.exists(b50):
        r3 = subprocess.run([sys.executable, b50],
                             capture_output=True, text=True, cwd=ROOT)
        need(r3.returncode == 0,
             "the beta50 probe is STILL GREEN on this tree (the paint-read laws hold)")
    b49 = os.path.join(ROOT, "scripts", "dark_logo_probe_beta49.py")
    if os.path.exists(b49):
        r4 = subprocess.run([sys.executable, b49],
                             capture_output=True, text=True, cwd=ROOT)
        need(r4.returncode == 0,
             "the beta49 probe is STILL GREEN on this tree (FB/IG stay fixed)")

print("E. THE FROZEN LAWS (no regression to beta41-51)")
need("||s.indexOf('flag')>=0" in MH and "cnt.flg" in MH
     and "cnt.unk" in MH and "cnt.dur" in MH,
     "the flags/raster preserve census survives (beta47+49)")
# v1.4.37-beta59 re-point (2026-12-21): the count grew 5->7 (the cached-light branch's settle-strip + the theme-watch probe — the light-settle+watch halves; the LAW unchanged: every dark-resolved branch pulls Bolt's own paint only)
need(BA.count("MediaHook.darkStripJs()") == 9,  # v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's direct strip + its dedup-strip confirm; the retired settle legs took theirs — the LAW rides)
     "the SEVEN dark-side branches keep the strip (beta48 count)")
need(BA.count("MediaHook.darkClearJs()") >= 6,
     "the full clear keeps its doors (beta48 law)")
need('getSharedPreferences("bolt_dark_verdicts"' in BA
     and "darkVerdictDiskPut(" in BA,
     "the verdict disk layer survives (beta48)")
need("dkCached == null || !dkCached" in BA
     and '"dark seed host=" + host' in BA,
     "the seed-first gate + its reason diag survive (beta47)")
need("document.elementFromPoint(" in MH
     and "window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;" in MH,
     "the rendered-viewport probe survives verbatim (beta48)")
need("video:fullscreen{filter:contrast(1.25)" in MH
     and "::backdrop{filter:contrast(1.25)" in MH,
     "the fullscreen true-color family survives (beta48)")
# v1.4.37-beta59 re-point (2026-12-21): the grey-depth round — F compresses (k=0.9; white->#0D, the #F5->#16/#E8->#21 ladder)
need("html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}"
     in MH,
     "F ITSELF unchanged (the root sheet the paint law rides)")
need(MH.count("try{delete window.__boltDkPre;}catch(e){}") >= 2,
     "the clear AND the strip reset the seed marker (beta47)")
need("versionCode 253" in GRADLE
     and 'versionName "1.4.37-beta106"' in GRADLE,
     "the version pins (219 / 1.4.37-beta106-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53)")
need("## [1.4.37-beta52]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta52]") < chg85.find("## [1.4.37-beta51]"),
     "the About changelog carries the beta52 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta52 gate: ALL GREEN")
