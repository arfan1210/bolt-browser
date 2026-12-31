#!/usr/bin/env python3
"""test_v1467.py — the v1.4.37-beta47 gate (THE DARK-FIRST PAINT +
CONTENT-PRESERVE ROUND; versionCode 259 / versionName "1.4.37-beta112").
ONE COHERENT BUG: dark-first paint + content preserve. FIX 1 — the cricinfo
country flags inverted in dark mode because a tainted (cross-origin) small
image was guessed into the inversion by the v1.4.24 INTRINSIC-SIZE proxy
(a flag is intrinsically tiny, so the proxy read every flag as an icon
asset and the ride flipped its colors). THE LAW: colorful content NEVER
rides the inversion — pixels decide when they can (pixMono), the
flag/country/emoji/sprite URL markers join the photoish family, and the
tainted/unknown class PRESERVES at face value unless a CLEAR glyph signal
speaks (a data:URI, an icon-named wrapper). The census grows flg/unk so
the device readback decomposes the preserves. FIX 2 — the dark loading
canvas on ALL doors: the resolved pair (resolvedSiteDark ? webBgDark :
webBgLight) repaints at the SITE-TOGGLE and the GLOBAL-FLIP (sweep) doors
now (construction + switch + the snap overlay + the skeleton already
painted it since beta34/40/42), each door logging the standing
"flash canvas= page= door=" line. FIX 3 — THE SEED-FIRST LAW: the doc-start
seed fires when resolved-dark AND (cache LIGHT OR cache UNKNOWN — the first
visit — OR a per-site dark override); NEVER when cache==native-dark
(github); the native-dark protection for the UNKNOWN half rides INSIDE
darkPreseedJs as THE SEED GUARD (the doc-start isDarkNow: paint lead +
THE VETO + the capability family on transparent grounds) so a page already
painting dark is never double-inverted whatever the cache says.
RED->GREEN (scripts/dark_flags_probe_beta47.py, the node mock-DOM harness):
RED on the beta46 tree — A: the flag RODE (ic=4 mono=3, no flg/unk), B:
no guard (the preseed injected unconditionally — 4 skip-cases seeded);
GREEN here — the flag PRESERVES (unk=1), the marker flag PRESERVES
(flg=1), the data:URI + named-wrapper glyphs still ride, and the guard
skips every dark-painting page while THE VETO keeps a light page with
dark hints SEEDED. NO REGRESSION: beta41-46 hold (cricinfo force-hold,
github native hold, TDS light, the dhakatribune thumbs, the FIVE-strip
discipline, the beta46 isDarkNow doors)."""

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
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE FLAGS PRESERVE (colorful content never rides the inversion)")
photo = seg(MH, "function photoish(el){try{", 1400)
need("||s.indexOf('flag')>=0" in photo
     and "||s.indexOf('country')>=0" in photo
     and "||s.indexOf('emoji')>=0" in photo
     and "||s.indexOf('sprite')>=0" in photo,
     "photoish carries the flag/country/emoji/sprite markers (the "
     "photoish fallback the brief named)")
mono = seg(MH, "try{if(t==='IMG'){", 3600)
need("if(pm!==null)return pm;" in mono,
     "the pixel truth still decides first (sample where possible)")
need("if(su.indexOf('data:image/svg')===0){" in mono
     and "var gm=svgDataMono(su);" in mono # v1.4.37-beta50 re-point (2026-12-18): THE SVG-DATA PAINT-READ — the blanket mono claim is DEAD (the YouTube red-SVG residue: a colorful svg-data brand logo rode F through a claim that never looked at the payload); the payload's declared paints now decide (vivid -> preserve, mono -> ride), an unreadable payload returns null + the __boltDV defer leg # v1.4.37-beta50 re-point fix (2026-12-18): the pin text never sits contiguous in RAW source when it spans Java string literals — re-cut to single-line substrings
     and "if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}" in mono,  # v1.4.37-beta49 re-point (2026-12-18): THE RASTER-DATA SPLIT — the svg data: keeps the mono claim, a raster data: unknown returns null (the google brand-logo corpse the shortcut inverted)
     "the SVG data:URI stays the CLEAR glyph (rides); the raster data: returns NULL (the beta49 split)")
need(mono.find("if(photoish(el))") < mono.rfind("return null;"),  # v1.4.37-beta49 re-point (2026-12-18): the raster-data split's own null precedes the photoish marker now — the marker ladder stands before the FINAL unknown return
     "the marker ladder stands before the FINAL unknown return")
need("el.naturalWidth<=128&&el.naturalHeight<=128" not in mono,
     "THE v1.4.24 INTRINSIC-SIZE PROXY IS RETIRED from the mono claim "
     "(the flags corpse's own misfire)")
rides = seg(MH, "THE UNKNOWN-PRESERVE (the flags", 2000)  # v1.4.37-beta49 re-point (2026-12-18): the window widens 900->1400 — the raster-data dur census leg rides the unknown-preserve leg # v1.4.37-beta50 re-point fix (2026-12-18): the pin text never sits contiguous in RAW source when it spans Java string literals — re-cut to single-line substrings
need("if(named){try{if(el.__boltSc&&!el.__boltMI){el.__boltMI=1;cnt.mi++;}}catch(x){}return true;}" in rides # v1.4.37-beta50 re-point (2026-12-18): the named leg grew the mi census latch (the mono census decomposition's named-wrapper bucket) — the ride itself is byte-identical
     and "return false;}" in rides,
     "ridesFlip's unknown leg PRESERVES by default (the named icon "
     "wrapper stays the one clear-glyph signal that rides)")
need("!((bannerish(el)||photoCtx(el)))" not in rides,
     "the v1.4.24 default-flip tail is gone (every unknown now preserves)")
need("cnt.flg" in MH and "cnt.unk" in MH
     and "flg:0,unk:0" in MH,
     "the census carries the flg/unk counters")
count = seg(MH, "public static String darkCountJs()", 1400)
need("+' flg='+(o.flg||0)+' unk='+(o.unk||0)" in count,
     "the dark icons census readback carries flg=/unk= (the flags "
     "preserve census the brief asked for)")
need("' keep='+(o.keep||0)" in count,
     "the standing census fields survive (keep=/late=/mc=)")

print("B. THE CANVAS DOORS (the dark loading canvas on ALL doors)")
doors = seg(BA, "protected void canvasDoorRepaint", 1900)
need("protected void canvasDoorRepaint(Tab t, String door)" in BA,
     "the shared canvas-door helper exists")
need("boolean rep = repaintCanvasNow(t);" in doors
     and "canvasIsDark(t.web)" in doors,
     "the helper rides the standing compare+repaint (the same truth the "
     "switch doors read)")
need('" door=" + door + " repaint=1"' in doors,
     "the flash line names its door (flash canvas= page= door=... "
     "repaint=1 — the standing shape)")
toggle = seg(BA, "protected void applySiteDarkNow", 2400)
need('canvasDoorRepaint(t, "site-toggle");' in toggle,
     "the SITE-TOGGLE door repaints the canvas (both legs — the toggle "
     "the brief named)")
sweep = seg(BA, "protected void sweepWebPrefsAll", 2400)
need('canvasDoorRepaint(t, "sweep");' in sweep,
     "the GLOBAL-FLIP (sweep) door repaints the canvas (every live tab)")
need(TJ.count("siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c)") == 2,
     "the construction + re-assert pair survives (the beta42 pair law)")
need("ov.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));"
     in BA,
     "the snap overlay keeps the page-resolved pair (beta42)")
need("sk.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));"
     in BA,
     "the skeleton keeps the page-resolved pair (beta40/42)")

print("C. THE SEED-FIRST LAW (kill the white->invert flash)")
seed = seg(BA, "THE SEED-FIRST LAW", 6200)
need("dkCached == null || !dkCached" in seed,
     "the seed fires on cache LIGHT OR cache UNKNOWN (the first visit — "
     "the brief's own arms)")
need('"dark seed host=" + host' in seed and '" reason=" + seedReason' in seed,
     "the seed's diag carries the reason (dark seed host= "
     "reason=cache-light|override|unknown — the brief's shape)")
# v1.4.37-beta60 re-point (2026-12-21): the force-pin arm owns the first ternary slot (the beta60
# built-in pin seeds EVERY play.google.com document — reason=force-pin)
need('seedReason = darkPinnedForce(host)' in seed
     and '? "force-pin"' in seed
     and '? (siteDarkOverride(host)' in seed,
     "the unknown arm splits override (an explicit per-site entry) from "
     "unknown (the global default)")
need("dkCached == null || !dkCached" in BA
     and "dkCached != null && !dkCached" not in BA,
     "the beta46 cache-LIGHT-only gate is SUPERSEDED (no legacy copy left)")
ovr = seg(BA, "protected boolean siteDarkOverride(String host)", 700)
need("prefs.siteBool(host, \"dark\", false)" in ovr
     and "== prefs.siteBool(host, \"dark\", true)" in ovr,
     "the explicit-override test reads the same stored value under BOTH "
     "defaults (the entry-wins signal)")
guard = seg(MH, "THE SEED GUARD (the doc-start isDarkNow", 4800)
need("window.__boltDkPre=0" in guard and "return;}" in guard,
     "THE SEED GUARD skips the injection on a dark-painting page "
     "(__boltDkPre=0 — the audit's honest skip marker)")
need("if(!dark&&!(painted&&bg!==null&&bg>=0.16)){" in guard,
     "THE VETO stands in the guard (a painted LIGHT canvas silences the "
     "capability family — presence never overrides paint)")
need("'data-color-scheme'" in guard,
     "the guard reads the github attr family (data-color-scheme rides "
     "the theme attributes)")
need("window.__boltDkPre=1;" in guard,
     "the pass path still paints (the white-flash kill)")
need(MH.count("try{delete window.__boltDkPre;}catch(e){}") >= 2,
     "the clear AND the strip reset the seed marker (a pulled inversion "
     "never reads seed=1)")

print("D. THE BEHAVIORAL PROBE (RED on beta46 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_flags_probe_beta47.py")
need(os.path.exists(probe_path), "the probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1200])
    need(r.returncode == 0,
         "the probe is GREEN (the flag preserves + the marker flag "
         "preserves + the glyph survivors ride + the guard's skip/veto/"
         "seed decisions)")

print("E. THE FROZEN LAWS (no regression to beta41-46)")
# v1.4.37-beta59 re-point (2026-12-21): the count grew 5->7 (the cached-light branch's settle-strip + the theme-watch probe — the light-settle+watch halves; the LAW unchanged: every dark-resolved branch pulls Bolt's own paint only)
need(BA.count("MediaHook.darkStripJs()") == 9,  # v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's direct strip + its dedup-strip confirm; the retired settle legs took theirs — the LAW rides)
     "the SEVEN dark-side branches keep the strip (native-site, spa-native, "
     "cache-native, late-flip + the native-apply hold)")
need(BA.count("MediaHook.darkClearJs()") >= 6,
     "the full clear keeps its doors (the OFF legs + the race guards)")
need('"dark force-hold " + host' in BA and '" isDarkNow=0"' in BA,
     "the beta46 force-hold line survives (the stays-dark proof)")
need('"dark native-apply " + host' in BA,
     "the beta46 native-apply line survives (github's own dark holds)")
need("function inlineBg(el){try{var s=null;" in MH
     and "if(inlineBg(p))return true;" in MH,
     "the beta44 inline-counter vision survives (the dhakatribune thumbs)")
need("window.__boltMM" not in seg(MH, "public static String darkStripJs()", 4200),
     "the strip still never touches the stub (beta43's strip-not-clear)")
need("versionCode 259" in GRADLE
     and 'versionName "1.4.37-beta112"' in GRADLE,
     "the version pins (219 / 1.4.37-beta112-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48)")
need("## [1.4.37-beta47]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta47]") < chg85.find("## [1.4.37-beta46]"),
     "the About changelog carries the beta47 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta47 gate: ALL GREEN")
