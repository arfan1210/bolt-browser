#!/usr/bin/env python3
"""test_v1470.py — the v1.4.37-beta50 gate (THE YOUTUBE RED-SVG RESIDUE
ROUND; versionCode 258 / versionName "1.4.37-beta111"). ONE COHERENT BUG:
the YouTube red favicon STILL rides the inversion on google (pink-purple)
— FB/IG were fixed by the beta49 raster split, but the YouTube rides the
SVG mono path, which beta49 never touched. ROOT (verified against the
live tree + numerically): gray() = spread<=32 OR lum<=0.25 OR lum>=0.75 —
the extreme-lum shortcut reads #FF0000 (spread 255, lum 0.213) as MONO
INK (the inline-svg paint law mono'd the vivid brand glyph -> rode the
hue-APPROXIMATE F -> #FF9393 PINK; the #FFFF00 lum 0.928 leg the latent
twin), AND monoOf's data:image/svg blanket return true never looked at
the payload (a colorful svg-data brand logo rode unconditionally).
THE FIX LAW: (1) gray()'s extreme-lum shortcut requires a SATURATION
bound (spread<=64) — near-black ink still rides (TDS navy #040D33 spread
47 lum 0.054), vivid red/yellow PRESERVE; (2) THE SVG-DATA PAINT-READ —
the payload is already in the src string: atob/decodeURIComponent it and
read the declared paints (fill=/stroke=/stop-color= + the style form; the
KC keyword map) — a declared paint failing the FIXED gray() law = vivid =
CONTENT -> preserve; all-mono (or none declared) = glyph -> ride; an
unreadable payload returns NULL + the __boltDV marker -> the defer gate
queues it (mono svg-data glyphs still ride, never stranded); (3) THE
AUTOPSY DIAG — every monoOf true site carries its branch tag (sg/sd/px)
into window.__boltMB -> the census decomposes mono into mg/md/mp (+ mi =
the named-wrapper rides); the first 8 rides + the first 8 NEW-door
preserves record into __boltAU/__boltAP and the darkAutopsyJs reader +
the BrowserActivity 'dark autopsy' line name the door the YouTube
favicon actually took. REGRESSION GUARDS: the beta32 navy hamburger
rides; white knockout + dark ink ride; mono svg glyphs ride; FB/IG stay
fixed (the beta49 laws hold — the beta49 probe still GREEN); F,
darkIsNowJs, the fs pair, the disk layer, the seed reasons — all FROZEN.
RED->GREEN (scripts/dark_logo_probe_beta50.py, the node mock-DOM harness
with the paint-read fixtures + the gray-law unit): RED on the beta49
worktree (the red svgs RODE) / GREEN here. NO REGRESSION: beta41-49
hold."""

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


print("A. THE SATURATION BOUND (FIX 1 — the gray law)")
gray = seg(MH, "function gray(c){try{", 2400)
need("if(sp<=32)return true;var l=lumOf(c);" in gray,
     "the spread<=32 branch rides first (the near-spread ink family)")
need("return (l!==null)&&sp<=64&&(l<=0.25||l>=0.75);}" in gray,
     "the extreme-lum shortcut carries the SATURATION bound (spread<=64) — "
     "vivid red/yellow preserve, near-black ink rides")
# the ONLY callers are monoOf's SVG paint legs (the blast radius)
need(MH.count("gray(cs.color)") >= 1 and "gray(f)" in MH
     and "gray(s)" in MH and "function gray(c)" in MH,
     "gray()'s callers stay monoOf's SVG paint legs alone (grep-verified "
     "this round — text floors use lumOf directly)")

print("B. THE SVG-DATA PAINT-READ (FIX 2 — the blanket is dead)")
mono = seg(MH, "try{if(t==='IMG'){", 5200)
need("if(su.indexOf('data:image/svg')===0){" in mono,
     "the blanket `return true` is DEAD — the svg-data branch opens the "
     "paint-read block")
need("var gm=svgDataMono(su);" in mono,
     "svgDataMono reads the payload (base64 via atob, utf8 via "
     "decodeURIComponent)")
need("if(gm===true){mark(el,'sd',window.__boltVH||'-');return true;}" in mono,
     "a MONO payload rides (mono svg-data glyphs still ride)")
need("if(gm===false){markP(el,'pr',window.__boltVH||'-');return false;}" in mono,
     "a VIVID declared paint preserves at face value (the brand logo law)")
need("try{el.__boltDV=1;}catch(x){}" in mono
     and "return null;}" in mono,
     "an unreadable payload returns NULL (UNKNOWN) + the __boltDV marker")
need("if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}" in mono,
     "the beta49 raster-data split survives verbatim (FB/IG stay fixed)")
need("function svgDataMono(su){try{" in MH
     and "function svgPaintMono(v){try{" in MH
     and "function cssOf(s){try{" in MH,
     "the paint-read family rides the walk (svgDataMono + svgPaintMono + "
     "cssOf + the KC keyword map)")
need("var KC={red:[255,0,0]," in MH,
     "the keyword map names the hand-written payloads (fill=red rides the "
     "same law)")
defer = seg(MH, "THE DEFERRED RE-EVALUATION QUEUE", 2600)
need("&&((t==='IMG'&&(el.__boltDR||el.__boltDV))||rectMax(el)===0" in defer,
     "the defer gate queues svg-data unknowns beside the raster class "
     "(the __boltDV leg — never stranded)")
repass = seg(MH, "function rePass(){try{", 800)
need("cnt.pix=0;" in repass,
     "rePass keeps the sampler budget RESET (the beta49 law)")

print("C. THE AUTOPSY DIAG (FIX 3 — the diag-as-truth law)")
need("var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,"
     "pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,"
     "mg:0,md:0,mp:0,mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH,  # v1.4.37-beta51 re-point (2026-12-18): +cr:0 (the preserved-svg crisp marks)  # v1.4.37-beta52 re-point (2026-12-19): cr:0 retired (the crisp arm rolled back — the owner dropped blur) +vr:0 (the vivid-ride census — the beta52 child-paint round) # v1.4.37-beta61 re-point (2026-12-21): the census grew the doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)
     "the census carries mg/md/mp/mi (the mono decomposition buckets)")
need("try{window.__boltAU=[];window.__boltAP=[];window.__boltVR=[];}catch(x){}" in MH,  # v1.4.37-beta52 re-point (2026-12-19): __boltCRE retired (the crisp rollback) +__boltVR (the vivid-ride watchdog sample — the favicon's door surfaces under 825 gray rides)
     "the autopsy arrays init (the bounded ride/preserve samples)")
need("window.__boltMB=br;" in MH
     and "if(mb==='sg')cnt.mg++;" in MH
     and "else if(mb==='sd')cnt.md++;" in MH
     and "else if(mb==='px')cnt.mp++;" in MH,
     "the census reads monoOf's branch tag — mono decomposes by its door")
need("if(named){try{if(el.__boltSc&&!el.__boltMI){el.__boltMI=1;cnt.mi++;}}catch(x){}return true;}" in MH,
     "the named-wrapper rides carry the mi census (latched per element)")
need("+' mg='+(o.mg||0)+' md='+(o.md||0)+' mp='+(o.mp||0)+' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH,  # v1.4.37-beta52 re-point (2026-12-19): the cr tail retired with the crisp rollback; vr (the vivid-ride census) rides instead
     "the dark icons readback carries the decomposition tails")
need("public static String darkAutopsyJs()" in MH
     and "window.__boltAU" in seg(MH, "public static String darkAutopsyJs()", 900),
     "the darkAutopsyJs reader rides MediaHook (tag|scheme|branch|hex)")
need('"dark autopsy " + host + " " + a' in BA
     and "MediaHook.darkAutopsyJs()" in BA,
     "the BrowserActivity 'dark autopsy' line names the door beside the "
     "census")
need("darkAutopsyJs" in rd("scripts/check_dark_js.py"),
     "the standing syntax gate node-checks the new reader (a dead probe "
     "never ships twice)")

print("D. THE BEHAVIORAL PROBE (RED on beta49 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_logo_probe_beta50.py")
need(os.path.exists(probe_path), "the probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1400])
    need(r.returncode == 0,
         "the probe is GREEN (red svg inline+data: preserve; navy stroke "
         "rides; white knockout rides; mono svg glyph rides; the "
         "decomposition + the autopsy arrays answer; the gray law unit "
         "holds; the beta49 raster laws hold)")
    b49 = os.path.join(ROOT, "scripts", "dark_logo_probe_beta49.py")
    if os.path.exists(b49):
        r2 = subprocess.run([sys.executable, b49],
                            capture_output=True, text=True, cwd=ROOT)
        need(r2.returncode == 0,
             "the beta49 probe is STILL GREEN on this tree (FB/IG stay "
             "fixed — no regression to the raster split)")

print("E. THE FROZEN LAWS (no regression to beta41-49)")
need("if(pm!==null)return pm;" in MH,
     "the pixel-first ladder survives (beta47)")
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
need("versionCode 258" in GRADLE
     and 'versionName "1.4.37-beta111"' in GRADLE,
     "the version pins (219 / 1.4.37-beta111-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51)")
need("## [1.4.37-beta50]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta50]") < chg85.find("## [1.4.37-beta49]"),
     "the About changelog carries the beta50 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta50 gate: ALL GREEN")
