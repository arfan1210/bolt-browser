#!/usr/bin/env python3
"""test_v1473.py — the v1.4.37-beta53 gate (THE VERDICT-CAP WIDENING
ROUND; versionCode 247 / versionName "1.4.37-beta100"). ONE COHERENT BUG
(the brain's beta53 brief): the YouTube favicon STILL rode on beta52 —
the beta52 vivid-ride watchdog NAMED it (the owner's 12-19 14:18 log:
vr=1 + vividride=svg|inline|sg|#D93025, Google red, vivid) while the
ride list carried it as svg|inline|sg. ROOT (verified live before the
edit): childPaintDark's verdict loop caps at seen<8 painted children —
the red play-button is the 9th+ painted child (the mono circle/rect
shapes first), so the loop never reaches it -> dark=true -> rides via
sg; the watchdog childVividHex scans seen<16 and finds it (vr=1 — the
diag named what the verdict missed; the beta52 handback §6/§8 + probe
case 6a predicted exactly this 8-cap gap). THE FIX LAW: the verdict
scan widens seen<8 -> seen<32 (>= the watchdog's 16, margin for deeper
icons; bounded 32 getComputedStyle reads, root-none SVGs only —
negligible); the vivid veto already wins after the loop (if(viv)
return false precedes if(dark)return true), so the widened cap alone
closes the door — the vivid 9th child is now SEEN -> preserved through
the cp door with the REAL vivid hex. childVividHex ALIGNS to the same
32 bound (the brief's optional half, TAKEN with the evidence: the
watchdog's coverage may never fall below the verdict's — the rides
that remain are root-paint doors the verdict never consults, and there
the watchdog is the only diag voice). THE HONEST BOUND: a vivid child
beyond the 32nd painted shape still rides (documented in the dated
note + probe case 1e — real favicons do not carry 32 painted shapes
before the vivid part).
REGRESSION GUARDS: the beta49+beta50+beta51+beta52 probes stay GREEN
on this tree (the beta52 probe's case-6 gap block dated re-pointed to
the new law — the widening closed the gap it pinned — carrying the
OTHER-door rider; test_v1472's watchdog pin re-pointed seen<16 ->
seen<32); navy hamburger + dark child fill/stroke + white knockout +
dark ink ride; a first-8 vivid child fill preserves; FB/IG hold; mono
svg-data glyphs ride; F/darkIsNowJs/the fs pair/the disk layer/the
seed reasons/the vp tail — all FROZEN. RED->GREEN
(scripts/dark_svg_probe_beta53.py, the node mock-DOM harness): RED on
the pristine beta52 worktree (the honest 8-failure read: the bug + the
deeper margin + the alignment + the static law) / GREEN here. NO
REGRESSION: beta41-52 hold."""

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


print("A. THE VERDICT-CAP WIDENING (the beta53 law — seen<32)")
cpd = seg(MH, "function childPaintDark(el){try{", 1400)
need("for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];" in cpd,
     "the verdict loop scans 32 painted children (the widened cap — the vivid 9th+ child is SEEN)")
need("seen<8" not in MH,
     "the old 8-cap verdict is GONE from the file (the gap class retired)")
need("if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in cpd
     and "if(dark)return true;" in cpd,
     "the vivid veto still wins after the loop (if(viv) precedes if(dark) — the widened cap alone closes the door)")
need("if(l1!==null&&l1<0.35)dark=true;}}" in cpd,
     "the dark verdict stays sticky (a dark child anywhere in the widened window still rides — the beta32 hamburger guard)")
need("return seen>0?false:null;}catch(e){return null}}" in cpd,
     "the light-inked knockout preserves; no painted child answers null (the ladder order)")
mono = seg(MH, "if(t==='SVG'){var f=(cs.fill&&cs.fill!=='none')?cs.fill:null;", 1400)
need("var cdk=childPaintDark(el);" in mono
     and "markP(el,'cp',hexOf(vch));" in mono
     and "var gc=gray(cs.color);" in mono,
     "monoOf's root-none ladder rides unchanged (child paints BEFORE the inherited gray; the cp door names the REAL vivid hex)")
resc = seg(MH, "function darkSvgEl", 2400)  # v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now
need("var cdk=childPaintDark(el);" in resc,
     "the rescue's darkSvgEl rides the child-paint read (the parity)")

print("B. THE ALIGNED WATCHDOG (childVividHex rides the same 32 bound)")
cvh = seg(MH, "function childVividHex(el){try{", 900)
need("function childVividHex(el){try{" in MH
     and "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];" in cvh,
     "the watchdog scan (32 painted children — aligned with the verdict; its coverage may never fall below it)")
need("seen<16" not in MH,
     "the old 16-cap watchdog is GONE from the file (the alignment)")
mk = seg(MH, "function mark(el,br,hx){try{", 1200)
need("if((el.tagName||'').toUpperCase()==='SVG'){" in mk
     and "var vh=childVividHex(el);" in mk
     and "hx=hexOf(vh);cnt.vr++;" in mk
     and "window.__boltVR.push(" in mk,
     "the vivid-ride watchdog rides the mark at the element's first ride (the ride hex + cnt.vr + __boltVR — the OTHER-door corpses still named)")
need("mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH
     and "try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}" in MH
     and "' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH,
     "the census vr + the __boltVR arrays + the readback tail survive the round verbatim")
aut = seg(MH, "public static String darkAutopsyJs()", 900)
need("V=window.__boltVR||[]" in aut
     and "' vividride='+v" in aut,
     "the autopsy reader appends the vividride segment (the acceptance channel)")

print("C. THE BEHAVIORAL PROBE (RED on beta52 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_svg_probe_beta53.py")
need(os.path.exists(probe_path), "the beta53 probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1700])
    need(r.returncode == 0,
         "the beta53 probe is GREEN (the widened verdict preserves the 8-dark + vivid-9th svg "
         "through the cp door with its red hex; the aligned watchdog reaches the vivid 17th; "
         "the honest 32-bound rides; the frozen guards hold)")
    b52 = os.path.join(ROOT, "scripts", "dark_svg_probe_beta52.py")
    if os.path.exists(b52):
        r2 = subprocess.run([sys.executable, b52],
                             capture_output=True, text=True, cwd=ROOT)
        need(r2.returncode == 0,
             "the beta52 probe is STILL GREEN on this tree (the child-paint law holds; "
             "the case-6 gap block dated re-pointed to the new law — the widening closed "
             "the gap it pinned)")
    b51 = os.path.join(ROOT, "scripts", "dark_svg_probe_beta51.py")
    if os.path.exists(b51):
        r2 = subprocess.run([sys.executable, b51],
                             capture_output=True, text=True, cwd=ROOT)
        need(r2.returncode == 0,
             "the beta51 probe is STILL GREEN on this tree (the vector-first law holds)")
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

print("D. THE FROZEN LAWS (no regression to beta41-52)")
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
need(".__boltCR{" not in MH and "function svgMedia(el){try{" not in MH
     and "String darkSvgCrispJs" not in MH
     and "MediaHook.darkSvgCrispJs()" not in BA,
     "the crisp arm stays retired (the beta52 rollback law — the owner dropped blur)")
need("versionCode 247" in GRADLE
     and 'versionName "1.4.37-beta100"' in GRADLE,
     "the version pins (219 / 1.4.37-beta100-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54)")
need("## [1.4.37-beta53]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta53]") < chg85.find("## [1.4.37-beta52]"),
     "the About changelog carries the beta53 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta53 gate: ALL GREEN")
