#!/usr/bin/env python3
"""test_v1474.py — the v1.4.37-beta54 gate (THE UNIVERSAL VIVID-CHILD
VETO ROUND; versionCode 266 / versionName "1.4.37-beta118"). ONE
COHERENT BUG (the brain's beta54 brief, MAINTAINER 8e7df56): the
YouTube inline favicon STILL rode on beta53 — vr=1 +
vividride=svg|inline|sg|#D93025 — while the IMG-data-svg half now
preserved (IMG|dsvg|pr|#EA4335 in the preserved list); IMDb yellow
went off too. ROOT (verified live before the edit): monoOf's
ROOT-PAINT legs decide to ride on gray(root fill/stroke) WITHOUT
consulting child paints (only the root-none leg calls childPaintDark)
— a gray/dark ROOT fill with a vivid red child rode via the
root-fill leg; the beta53 handback's own probe case 6a pinned exactly
this other-door rider (the 32-cap widening widened only the root-none
door). THE FIX LAW (the vivid-child veto made UNIVERSAL): when a
root-paint leg would ride (gray true), consult childVividHex first —
a vivid child paint ANYWHERE makes the SVG CONTENT (the beta47
colorful-never-rides law, now universal): PRESERVE through the cp
door with the REAL vivid hex; all three legs carry the veto (leg 1
root-fill, leg 2 root-stroke, leg 3 both). THE HANDS' ADDITION (with
evidence — the brief's wiring list named only monoOf): darkSvgEl —
the RESCUE pass's svg read — carries the SAME hole on its root-paint
half (f/s lum<0.2, no child consult); the beta54 probe case 1e
measured the class RED on the beta53 tree (the walk gv-preserved a
saturated-dark root — spread>64 — with a vivid child, and the rescue
inverted it over the child, cnt.rescue=1) — the rescue's dark
verdict now consults childVividHex too (a vivid child NEVER
rescue-inverts; a no-vivid-child dark svg still rescues — the beta29
stroke-drawn icon's second chance unchanged). THE HONEST BOUND: a
vivid child beyond the 32nd painted shape still rides (both scans cap
at 32 — probe case 6 pins the class; real favicons do not carry 32
painted shapes before the vivid part); the svgTextDark door (the
beta29 text ride) is the remaining no-mark no-watchdog edge — no dark
text in the field classes, left frozen this round and named in the
handback.
REGRESSION GUARDS: the beta49+beta50+beta51+beta52+beta53 probes stay
GREEN on this tree (the beta52 + beta53 probes' case-6 other-door
riders dated re-pointed to the beta54 law — the riders PRESERVE now,
vr=0, the __boltVR tripwire stays armed; the darkSvgEl window statics
widen to 2400 — the dated rescue note sits between the function head
and the cdk line now); navy hamburger + dark child fill/stroke + white
knockout + dark ink ride (the veto never over-reaches a no-vivid-child
svg); FB/IG hold; mono svg-data glyphs ride; F/darkIsNowJs/the fs
pair/the disk layer/the seed reasons/the vp tail — all FROZEN.
RED->GREEN (scripts/dark_svg_probe_beta54.py, the node mock-DOM
harness): RED on the pristine beta53 worktree (the honest 13-failure
read: the bug 1/1b/1c + the IMDb pair + legs 2/3 + THE RESCUE DOOR in
isolation + the static law 0a-0f) / GREEN here. NO REGRESSION:
beta41-53 hold."""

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


print("A. THE UNIVERSAL VIVID-CHILD VETO (the beta54 law — every root-paint leg)")
leg1 = seg(MH, 'if(f&&!s){var g1=gray(f);', 500)
need("if(g1){var vc1=childVividHex(el);" in leg1
     and "if(vc1){markP(el,'cp',hexOf(vc1));return false;}" in leg1
     and leg1.find("if(g1){var vc1=childVividHex(el);") < leg1.find("mark(el,'sg',hexOf(f));"),
     "leg 1 (root-fill): the veto consults childVividHex INSIDE the ride branch (gray true) — a vivid child preserves through cp with the REAL vivid hex, the no-vivid class rides")
leg2 = seg(MH, 'if(!f&&s){var g2=gray(s);', 500)
need("if(g2){var vc2=childVividHex(el);" in leg2
     and "if(vc2){markP(el,'cp',hexOf(vc2));return false;}" in leg2
     and leg2.find("if(g2){var vc2=childVividHex(el);") < leg2.find("mark(el,'sg',hexOf(s));"),
     "leg 2 (root-stroke): the same veto rides before the sg mark")
leg3 = seg(MH, 'var g3a=gray(f);var g3b=gray(s);', 500)
need("if(g3a&&g3b){var vc3=childVividHex(el);" in leg3
     and "if(vc3){markP(el,'cp',hexOf(vc3));return false;}" in leg3
     and leg3.find("if(g3a&&g3b){var vc3=childVividHex(el);") < leg3.find("mark(el,'sg',hexOf(f));"),
     "leg 3 (both paints gray): the same veto rides before the sg mark")
need('if(g1){mark(el,\'sg\',hexOf(f));}' not in MH
     and 'if(g2){mark(el,\'sg\',hexOf(s));}' not in MH
     and 'if(g3a&&g3b){mark(el,\'sg\',hexOf(f));}' not in MH,
     "the old ride-first leg shapes are GONE (no root-paint leg rides before the child consult)")
need(MH.count("childVividHex(el)") == 6,
     "the childVividHex call census (the definition + the mark watchdog + 3 legs + the rescue = 6)")
mono = seg(MH, "if(t==='SVG'){var f=(cs.fill&&cs.fill!=='none')?cs.fill:null;", 1500)
need("var cdk=childPaintDark(el);" in mono
     and "markP(el,'cp',hexOf(vch));" in mono
     and "var gc=gray(cs.color);" in mono,
     "monoOf's root-none ladder rides unchanged (child paints BEFORE the inherited gray; the cp door names the REAL vivid hex — the beta52/53 laws)")

print("B. THE RESCUE VETO (darkSvgEl — the hands' addition to the brief's wiring list)")
resc = seg(MH, "function darkSvgEl", 2600)
need("var cdk=childPaintDark(el);" in resc,
     "the rescue's child-paint parity survives (the beta52 law)")
need("var rdt=(f!==null&&f<0.2)||(s!==null&&s<0.2);" in resc
     and "if(rdt){var vcr=childVividHex(el);if(vcr)return false;}" in resc
     and "return rdt;}catch(e){return false}}" in resc,
     "the rescue's root-paint half consults childVividHex before it says dark (a vivid child NEVER rescue-inverts; a no-vivid-child dark svg still rescues)")
need("return (f!==null&&f<0.2)||(s!==null&&s<0.2);}catch(e){return false}}" not in MH,
     "the old root-paint-only return is GONE from darkSvgEl (the rescue door closed)")

print("C. THE BEHAVIORAL PROBE (RED on beta53 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_svg_probe_beta54.py")
need(os.path.exists(probe_path), "the beta54 probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1700])
    need(r.returncode == 0,
         "the beta54 probe is GREEN (the universal veto preserves the dark-root + vivid-child svg "
         "through the cp door with its vivid hex — the YouTube #D93025 and IMDb #F5C518 classes; "
         "the rescue door never re-rides it; the honest 32-bound rides; the frozen guards hold)")
    for name, note in [
        ("dark_svg_probe_beta53.py",
         "the beta53 probe is STILL GREEN on this tree (the verdict-cap law holds; its case-6 "
         "other-door rider dated re-pointed to the beta54 law — the rider PRESERVES now, vr=0)"),
        ("dark_svg_probe_beta52.py",
         "the beta52 probe is STILL GREEN on this tree (the child-paint law holds; its case-6 "
         "other-door rider dated re-pointed the same way)"),
        ("dark_svg_probe_beta51.py",
         "the beta51 probe is STILL GREEN on this tree (the vector-first law holds)"),
        ("dark_logo_probe_beta50.py",
         "the beta50 probe is STILL GREEN on this tree (the paint-read laws hold)"),
        ("dark_logo_probe_beta49.py",
         "the beta49 probe is STILL GREEN on this tree (FB/IG stay fixed)"),
    ]:
        p = os.path.join(ROOT, "scripts", name)
        if os.path.exists(p):
            rr = subprocess.run([sys.executable, p],
                                 capture_output=True, text=True, cwd=ROOT)
            need(rr.returncode == 0, note)

print("D. THE FROZEN LAWS (no regression to beta41-53)")
need("for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];" in MH
     and "seen<8" not in MH and "seen<16" not in MH,
     "the beta52/53 child-paint laws survive (the 32-caps; the vivid veto + the __boltVC side-channel)")
mk = seg(MH, "function mark(el,br,hx){try{", 1200)
need("if((el.tagName||'').toUpperCase()==='SVG'){" in mk
     and "var vh=childVividHex(el);" in mk
     and "hx=hexOf(vh);cnt.vr++;" in mk
     and "window.__boltVR.push(" in mk,
     "the vivid-ride watchdog rides the mark (cnt.vr + __boltVR — the pure tripwire now: a nonzero vr in a field log names a door the veto missed)")
need("mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH
     and "try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}" in MH
     and "' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH,
     "the census vr + the sample arrays + the readback tail survive the round verbatim")
aut = seg(MH, "public static String darkAutopsyJs()", 900)
need("V=window.__boltVR||[]" in aut
     and "' vividride='+v" in aut,
     "the autopsy reader appends the vividride segment (the acceptance channel)")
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
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55)")
need("## [1.4.37-beta54]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta54]") < chg85.find("## [1.4.37-beta53]"),
     "the About changelog carries the beta54 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta54 gate: ALL GREEN")
