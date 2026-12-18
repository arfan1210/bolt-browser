#!/usr/bin/env python3
"""test_v1471.py — the v1.4.37-beta51 gate (THE VECTOR-FIRST SVG ROUND;
versionCode 198 / versionName "1.4.37-beta51"). ONE COHERENT BUG (the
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

print("B. THE CRISP EXPERIMENT (FIX 2 — the measured A/B arm)")
need(".__boltCR{image-rendering:-webkit-optimize-contrast;" in MH
     and "image-rendering:crisp-edges;will-change:filter;" in MH
     and "transform:translateZ(0);}" in MH,
     "the crisp CSS rule rides darkFallbackCss (render hints only — "
     "no filter, no color, the color law cannot regress through it)")
need("MC='__boltMC',CR='__boltCR';var n=0;" in MH,
     "the CR class var joins the walk's constants")
need("function svgMedia(el){try{" in MH
     and "if(su.indexOf('data:image/svg')===0)return true;" in MH
     and "up.indexOf('.svg')===up.length-4" in seg(MH, "function svgMedia(el){try{", 600),
     "the svgMedia scope test rides the walk (svg-data + remote .svg + "
     "inline SVG)")
need("try{if(!el.__boltCRm&&svgMedia(el)){el.__boltCRm=1;el.classList.add(CR);cnt.cr++;" in MH,
     "the CR pin latches in the walk's preserved-media block (once per "
     "element)")
need("mi:0,cr:0};" in MH,
     "the census carries cr:0 (the crisp-mark count)")
need("window.__boltCRE=[]" in MH,
     "the __boltCRE sample array inits beside the autopsy arrays")
need("' mi='+(o.mi||0)+' cr='+(o.cr||0);" in MH,
     "the dark icons readback carries the cr tail")
need("public static String darkSvgCrispJs()" in MH,
     "the darkSvgCrispJs reader rides MediaHook")
crisp = seg(MH, "public static String darkSvgCrispJs()", 1200)
need("var E=window.__boltCRE||[];" in crisp
     and "w=Math.round(r.width);h=Math.round(r.height);" in crisp
     and "nw=el.naturalWidth||0;nh=el.naturalHeight||0;" in crisp
     and "try{dpr=window.devicePixelRatio||1;}catch(x){}" in crisp
     and "indexOf('invert')>=0)?'ct':" in crisp,
     "the reader formats tag|css|nat|dpr|flt (the mechanism numbers: "
     "CSS size vs intrinsic size vs DPR + the computed filter class)")
need('"dark svgcrisp " + host + " " + a' in BA
     and "MediaHook.darkSvgCrispJs()" in BA,
     "the BrowserActivity 'dark svgcrisp' line names the numbers beside "
     "the census")
need("darkSvgCrispJs" in rd("scripts/check_dark_js.py"),
     "the standing syntax gate node-checks the new reader (a dead probe "
     "never ships twice)")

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
need(BA.count("MediaHook.darkStripJs()") == 5,
     "the FIVE dark-side branches keep the strip (beta48 count)")
need(BA.count("MediaHook.darkClearJs()") >= 6,
     "the full clear keeps its doors (beta48 law)")
need('getSharedPreferences("bolt_dark_verdicts"' in BA
     and "darkVerdictDiskPut(" in BA,
     "the verdict disk layer survives (beta48)")
need("dkCached == null || !dkCached" in BA
     and '"dark seed host=" + host' in BA,
     "the seed-first gate + its reason diag survive (beta47)")
need("document.elementFromPoint(" in MH
     and "window.__boltDkVp='d'+dw+'l'+lw+'x'+xw;" in MH,
     "the rendered-viewport probe survives verbatim (beta48)")
need("video:fullscreen{filter:contrast(0.9524)" in MH
     and "::backdrop{filter:contrast(0.9524)" in MH,
     "the fullscreen true-color family survives (beta48)")
need("html{filter:invert(1) hue-rotate(180deg) contrast(1.05)!important;}"
     in MH,
     "F ITSELF unchanged (the root sheet the paint law rides)")
need(MH.count("try{delete window.__boltDkPre;}catch(e){}") >= 2,
     "the clear AND the strip reset the seed marker (beta47)")
need("versionCode 198" in GRADLE
     and 'versionName "1.4.37-beta51"' in GRADLE,
     "the version pins (198 / 1.4.37-beta51)")
need("1.4.37-beta51|" in STRINGS
     and STRINGS.find("1.4.37-beta51|") < STRINGS.find("1.4.37-beta50|"),
     "the About changelog carries the beta51 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta51 gate: ALL GREEN")
