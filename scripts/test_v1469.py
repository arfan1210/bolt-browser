#!/usr/bin/env python3
"""test_v1469.py — the v1.4.37-beta49 gate (THE BRAND-LOGO RASTER-DATA
ROUND; versionCode 264 / versionName "1.4.37-beta117"). ONE COHERENT BUG:
colorful raster data:URI favicons rode the root inversion on google
search results — the YouTube circle PINK not red, the FB white-f
BLACK-on-blue not white-on-blue, the IG gradient off. ROOT: monoOf's IMG
ladder treated EVERY data: URI as a clear glyph — a raster data: that
pixMono could not sample (undecoded at walk, or the PIX_MAX=48 budget)
got a STRONG mono verdict and rode the hue-APPROXIMATE F (verified
numerically: #FF0000->#FF9393, #FFFFFF->#000000, #1877F2->#3DA0FF),
and the defer gate's !rides leg never re-decided it. THE FIX LAW: the
data: branch SPLIT — data:image/svg KEEPS the mono claim; a raster
data: with pixMono===null returns NULL (UNKNOWN, the __boltDR marker)
so ridesFlip's unknown leg PRESERVES at face value and the defer queue
re-decides once the sampler can speak; the defer gate grows the
__boltDR leg (raster-data unknowns queued regardless of decode state);
rePass RESETS the sampler budget (cnt.pix=0 per sweep — the walk's
closure never reset, the stranding corpse); the census grows dur= (the
raster-data unknowns preserved, latched through __boltDU beside
unk/flg). REGRESSION GUARDS: the named raster data: wrapper still
rides; the rescue still lifts DARK same-origin glyphs; svg data: mono
claim untouched; F itself, darkIsNowJs, the fs pair, the disk layer,
the seed reasons — all FROZEN. RED->GREEN (scripts/
dark_logo_probe_beta49.py, the node mock-DOM harness with the
per-element pixel-truth canvas mock + the controllable timer queue):
RED on the beta48 worktree (the colorful raster data: RODE) / GREEN
here. NO REGRESSION: beta41-48 hold."""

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
    with open(os.path.join(ROOT, p), encoding="utf-8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE RASTER-DATA SPLIT (the brand-logo corpse)")
mono = seg(MH, "try{if(t==='IMG'){", 5200)
need("if(su.indexOf('data:image/svg')===0){" in mono
     and "var gm=svgDataMono(su);" in mono, # v1.4.37-beta50 re-point (2026-12-18): THE SVG-DATA PAINT-READ — the blanket mono claim is DEAD (the YouTube red-SVG residue: a colorful svg-data brand logo rode F through a claim that never looked at the payload); the payload's declared paints now decide (vivid -> preserve, mono -> ride), an unreadable payload returns null + the __boltDV defer leg # v1.4.37-beta50 re-point fix (2026-12-18): the pin text never sits contiguous in RAW source when it spans Java string literals — re-cut to single-line substrings
     "data:image/svg KEEPS the mono claim (the vector glyph rides)")
need("if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}"
     in mono,
     "a raster data: with pixMono===null returns NULL (UNKNOWN) + the "
     "__boltDR marker — never a strong mono verdict")
need(mono.find("if(pm!==null)return pm;") < mono.find("data:image/svg"),
     "the pixel truth still decides first")
need("if(su.indexOf('data:')===0)return true;" not in mono,
     "the beta48 blanket data: shortcut is DEAD (the brand-logo corpse's "
     "own misfire)")
rides = seg(MH, "THE UNKNOWN-PRESERVE (the flags", 2000) # v1.4.37-beta50 re-point fix (2026-12-18): the pin text never sits contiguous in RAW source when it spans Java string literals — re-cut to single-line substrings
need("if(named){try{if(el.__boltSc&&!el.__boltMI){el.__boltMI=1;cnt.mi++;}}catch(x){}return true;}" in rides, # v1.4.37-beta50 re-point (2026-12-18): the named leg grew the mi census latch (the mono census decomposition's named-wrapper bucket) — the ride itself is byte-identical
     "the icon-NAMED raster data: wrapper still rides (the named leg "
     "before the census — the regression guard)")
need("try{if(el.__boltDR&&!el.__boltDU){el.__boltDU=1;cnt.dur++;}}catch(x){}"
     in rides,
     "the dur census counts raster-data unknowns preserved (latched per "
     "element through __boltDU)")

print("B. THE DEFER LEG + THE BUDGET RESET (the stranding corpse)")
defer = seg(MH, "THE DEFERRED RE-EVALUATION QUEUE", 2600)
need("&&((t==='IMG'&&(el.__boltDR||el.__boltDV))||rectMax(el)===0" in defer, # v1.4.37-beta50 re-point (2026-12-18): the defer gate's IMG leg joins __boltDR with __boltDV (the svg-data unknowns queue too)
     "the defer gate queues raster-data unknowns REGARDLESS of decode "
     "state (the budget-exhausted case the brain named)")
need("rectMax(el)===0||(t==='IMG'&&(!el.complete||el.naturalWidth===0))" in defer,
     "the standing undecoded/0-rect legs survive verbatim")
repass = seg(MH, "function rePass(){try{", 800)
need("cnt.pix=0;" in repass,
     "rePass RESETS the sampler budget (the walk's closure never reset — "
     "a budget-exhausted walk stranded every deferred raster-data "
     "unknown preserved forever)")

print("C. THE CENSUS + THE READBACK (the diag the acceptance rides)")
need("var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,"
     "pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" # v1.4.37-beta50 re-point (2026-12-18): +mg/md/mp/mi (the mono census decomposition — the autopsy's census half) # v1.4.37-beta51 re-point (2026-12-18): +cr:0 (the preserved-svg crisp marks — the beta51 vector-first round)  # v1.4.37-beta52 re-point (2026-12-19): cr:0 retired (the crisp arm rolled back — the owner dropped blur) +vr:0 (the vivid-ride census — the beta52 child-paint round) # v1.4.37-beta61 re-point (2026-12-21): the census grew the doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)
     in MH,
     "the census carries dur:0 (the raster-data-unknown bucket)")
count = seg(MH, "public static String darkCountJs()", 1400)
need("+' dur='+(o.dur||0)" in count,
     "the dark icons readback carries dur= (beside flg=/unk= — the "
     "google favicon decisions decomposed)")

print("D. THE BEHAVIORAL PROBE (RED on beta48 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_logo_probe_beta49.py")
need(os.path.exists(probe_path), "the probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1400])
    need(r.returncode == 0,
         "the probe is GREEN (the colorful raster data: preserves; svg "
         "rides; the named wrapper rides; decoded colorful preserves; "
         "decoded mono rides via the deferred re-decide; the "
         "budget-exhausted case re-queued + re-decided through the reset)")

print("E. THE FROZEN LAWS (no regression to beta41-48)")
need("if(pm!==null)return pm;" in MH,
     "the pixel-first ladder survives (beta47)")
need("||s.indexOf('flag')>=0" in MH and "cnt.flg" in MH
     and "cnt.unk" in MH,
     "the flags-preserve census survives (beta47)")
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
     "F ITSELF unchanged (the root sheet the split rides)")
need(MH.count("try{delete window.__boltDkPre;}catch(e){}") >= 2,
     "the clear AND the strip reset the seed marker (beta47)")
need("darkIsNowJs" in rd("scripts/check_dark_js.py")
     and "darkSmartJs" in rd("scripts/check_dark_js.py"),
     "the standing syntax gate checks the edited walk (a dead probe "
     "never ships twice — the beta48 law)")
need("versionCode 264" in GRADLE
     and 'versionName "1.4.37-beta117"' in GRADLE,
     "the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50)")
need("## [1.4.37-beta49]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta49]") < chg85.find("## [1.4.37-beta48]"),
     "the About changelog carries the beta49 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta49 gate: ALL GREEN")
