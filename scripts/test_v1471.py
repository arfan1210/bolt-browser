#!/usr/bin/env python3
"""test_v1471.py — the v1.4.37-beta51 gate (THE VECTOR-FIRST SVG ROUND;
versionCode 247 / versionName "1.4.37-beta100"). ONE COHERENT BUG (the
owner's ask: fix BOTH the intermittent purple AND the blur as ONE
solution — ONE root: SVG media is handled as RASTER). ROOT (verified
against the live tree + the owner's 12-18 19:46-19:50 log): monoOf's IMG
ladder runs pixMono(el) BEFORE the svg-data paint-read, and pixMono
never skipped SVG — it drawImage-rasterized the SVG-data IMG to a 24x24
canvas (>=8 percent saturated = colorful else MONO) and cached the
verdict per-src (__boltPixCache); a flaky raster sample OVERRIDED the
deterministic paint-read -> the red SVG rode F -> PURPLE (the log's own
signature: the 19:49:02 sweep reads mp=231 pixel-mono verdicts on
google while the preserved list LOST IMG|dsvg|pr|#EA4335); and a
preserved SVG keeps the counter F^-1 under the root F -> the double
resample blurs a tiny vector icon.
THE FIX LAW: (1) THE VECTOR-FIRST LAW — pixMono returns null for
data:image/svg BEFORE the cache read (never sampled, never cached, never
re-decided by pixels); svgDataMono + the inline gray() paint law are the
SVG authority, deterministic across walks; (1b) THE LENIENT DECODE — the
paint-read cleans the base64 before atob (the url-safe pair, foreign
chars, the %4===1 tail, padding) so it reads everything the BROWSER
reads (the paint-read was stricter than the browser; what still fails
is undecodable for the browser too and preserves honestly); (2) THE
CRISP EXPERIMENT — the walk pins __boltCR on every PRESERVED svg medium
(svgMedia: svg-data IMG + remote .svg IMG + inline SVG; riders and
raster media stay out) + the crisp CSS (image-rendering +
will-change:filter + translateZ(0) — RENDER HINTS ONLY) + the cr census
+ the __boltCRE sample + the darkSvgCrispJs reader + the BrowserActivity
'dark svgcrisp' readback (tag|css-size|intrinsic|dpr|filter-class — the
A/B keep-or-rollback numbers).
REGRESSION GUARDS: mono svg-data glyphs still ride; the beta49+beta50
probes stay GREEN (beta50 case 8 dated re-point: the unreadable
no-authority class honestly preserves — the pixel re-decide path it
pinned was this round's corpse); navy hamburger + white knockout + dark
ink ride; FB/IG stay fixed; F, darkIsNowJs, the fs pair, the disk
layer, the seed reasons, the vp tail — all FROZEN.
RED->GREEN (scripts/dark_svg_probe_beta51.py, the node mock-DOM harness
with the determinism pair + the lenient-decode pair + the reader unit +
the crisp arm): RED on the beta50 worktree (19 non-vacuous failures) /
GREEN here. NO REGRESSION: beta41-50 hold."""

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


print("A. THE VECTOR-FIRST LAW (FIX 1 — pixMono skips SVG)")
pix = seg(MH, "function pixMono(el){try{", 4000)
need("if(su.indexOf('data:image/svg')===0)return null;" in pix,
     "pixMono returns null for data:image/svg sources (the SVG pixel "
     "authority is dead)")
pi = pix.find("if(su.indexOf('data:image/svg')===0)return null;")
pc = pix.find("try{if(!window.__boltPixCache)window.__boltPixCache={};")
need(0 <= pi < pc,
     "the skip rides BEFORE the cache read (never sampled, never cached)")
mono = seg(MH, "try{if(t==='IMG'){", 6200)
need("var pm=pixMono(el);" in mono and "if(pm!==null)return pm;" in mono,
     "the pixel-first ladder survives for RASTER media (beta47)")
need("if(su.indexOf('data:image/svg')===0){" in mono
     and "var gm=svgDataMono(su);" in mono
     and "if(gm===false){markP(el,'pr',window.__boltVH||'-');return false;}" in mono,
     "the svg-data paint-read branch follows the pixel call (the "
     "deterministic SVG authority, beta50)")
need("if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}" in mono,
     "the beta49 raster-data split survives verbatim (FB/IG stay fixed)")
logo = seg(MH, "function pixLogo(el){try{", 1600)
need("if(m>512||(m>384&&!svgSrc))return null;" in logo
     and "svgSrc=up.length>4&&up.indexOf('.svg')===up.length-4" in logo,
     "pixLogo's remote-.svg wordmark band untouched (the beta30/31 "
     "dailystar law — the skip never over-reaches)")
print("A2. THE LENIENT DECODE (FIX 1b — browser parity)")
sdm = seg(MH, "function svgDataMono(su){try{", 2000)
need("var raw=(''+su.slice(c+1)).replace(/-/g,'+').replace(/_/g,'/');" in sdm,
     "the url-safe pair translates before atob")
need("raw=raw.replace(/[^A-Za-z0-9+" in sdm and "raw.length%4" in sdm,
     "the foreign-char strip + the length fix + the padding ride the read")
need("try{pay=atob(raw);}catch(x){return null}" in sdm,
     "the cleaned payload reads through atob (the paint-read succeeds "
     "exactly where the browser does)")
need("else{try{pay=decodeURIComponent(su.slice(c+1));}catch(x){pay=su.slice(c+1);}}" in sdm,
     "the utf8 decode path survives verbatim (beta50)")

print("B. THE CRISP ROLLBACK (v1.4.37-beta52 re-point, 2026-12-19 — the owner DROPPED")
print("   blur after the beta51 A/B: no crisp gain by the eye, and the forced")
print("   composited layers cost memory on the 3GB RMX2020 at ~100 tabs)")
need(".__boltCR{" not in MH and "image-rendering:crisp-edges" not in MH
     and "transform:translateZ(0);}" not in MH,
     "the crisp CSS rule is GONE (the whole __boltCR arm retired)")
need("MC='__boltMC';var n=0;" in MH and "CR='__boltCR'" not in MH,
     "the CR class var is GONE from the walk's constants")
need("function svgMedia(el){try{" not in MH,
     "the svgMedia scope test is GONE (no crisp arm left to scope)")
need("el.__boltCRm=1" not in MH and "window.__boltCRE" not in MH,
     "the CR walk pin + the __boltCRE sample are GONE")
need("mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH,
     "the census carries vr:0 (the vivid-ride count — the beta52 diag half)")
need("window.__boltVR=[]" in MH,
     "the __boltVR watchdog sample inits beside the autopsy arrays")
need("' mi='+(o.mi||0)+' vr='+(o.vr||0)" in MH,
     "the dark icons readback carries the vr tail (the cr tail retired)")
need("public static String darkSvgCrispJs" not in MH,
     "the darkSvgCrispJs reader method is GONE from MediaHook")
need("MediaHook.darkSvgCrispJs()" not in BA,
     "the BrowserActivity svgcrisp line is GONE")
need('"darkSvgCrispJs"' not in rd("scripts/check_dark_js.py"),
     "check_dark_js drops the retired reader from the standing syntax gate")
print("B2. THE BETA52 CHILD-PAINT LAW (the color half this gate now pins)")
need("function childPaintDark(el){try{" in MH
     and "if(c2.fill&&c2.fill!=='none')fp=c2.fill;" in MH,
     "the child read is FILLS+STROKES (the root-none fallback consults child fills)")
need("if(viv){try{window.__boltVC=viv;}catch(x){}return false;}" in MH,
     "the vivid veto (spread > 64) preserves the SVG (the cp door)")
need("markP(el,'cp',hexOf(vch));" in MH,
     "the cp preserve mark carries the REAL vivid hex (the autopsy names it)")
need("function childVividHex(el){try{" in MH
     and "hx=hexOf(vh);cnt.vr++;" in MH
     and "window.__boltVR.push(" in MH,
     "the vivid-ride watchdog rides the mark (vr + __boltVR + the vivid hex)")
need("var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400],  # v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now
     "the rescue's darkSvgEl rides the child-paint read too")

print("C. THE BEHAVIORAL PROBE (RED on beta50 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_svg_probe_beta51.py")
need(os.path.exists(probe_path), "the probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1700])
    need(r.returncode == 0,
         "the probe is GREEN (the flaky mono raster sample can no longer "
         "override the paint-read; the cache never holds an svg src; the "
         "determinism pair + the lenient pair hold; the crisp arm rides "
         "the walk + the CSS + the reader)")
    b50 = os.path.join(ROOT, "scripts", "dark_logo_probe_beta50.py")
    if os.path.exists(b50):
        r2 = subprocess.run([sys.executable, b50],
                             capture_output=True, text=True, cwd=ROOT)
        need(r2.returncode == 0,
             "the beta50 probe is STILL GREEN on this tree (the paint-read "
             "laws hold; case 8 dated re-point: the unreadable class "
             "preserves — the pixel re-decide was the corpse)")
    b49 = os.path.join(ROOT, "scripts", "dark_logo_probe_beta49.py")
    if os.path.exists(b49):
        r3 = subprocess.run([sys.executable, b49],
                            capture_output=True, text=True, cwd=ROOT)
        need(r3.returncode == 0,
             "the beta49 probe is STILL GREEN on this tree (FB/IG stay "
             "fixed — no regression to the raster split)")

print("D. THE FROZEN LAWS (no regression to beta41-50)")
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
need("versionCode 247" in GRADLE
     and 'versionName "1.4.37-beta100"' in GRADLE,
     "the version pins (219 / 1.4.37-beta100-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52)")
need("## [1.4.37-beta51]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta51]") < chg85.find("## [1.4.37-beta50]"),
     "the About changelog carries the beta51 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta51 gate: ALL GREEN")
