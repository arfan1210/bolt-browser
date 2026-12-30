#!/usr/bin/env python3
"""test_v1468.py — the v1.4.37-beta48 gate (THE NATIVE-DARK DETECTION +
FULLSCREEN VIDEO TRUE-COLOR ROUND; versionCode 254 / versionName
"1.4.37-beta107"). ONE COHERENT BUG: native-dark detection + fullscreen
video true-color. FIX 1 — the rendered-viewport law: darkIsNowJs reads
what the viewport actually SHOWS (elementFromPoint at the center, weight
4, + the four 8%-inset corners, weight 1 each, walking each hit's
ancestors to the first opaque background) instead of the html/body
computed grounds — the youtube/freebuff/anikoto class (a dark app
container over a white/transparent body) reads DARK now: native-apply,
its own dark, never force-inverted-to-light; the LIGHT visible majority
is the only veto left; the capability family (color-scheme first token,
the meta theme-color, the html theme attrs — data-color-scheme joined)
speaks only on neutral/transparent grounds. THE DEEPER CORPSE the 12-18
field log proved: darkIsNowJs shipped BRACE-BROKEN since beta46 — one
extra closing brace, every evaluateJavascript threw a SyntaxError, every
res came back null, every door read "light" and force-inverted
(every isDarkNow=0 in the log, zero native-site lines, youtube force-
applied + inverted fullscreen) — the rewrite fixes the syntax AND the
semantics, the sample's weights ride window.__boltDkVp and the decision
lines carry vp= (the native-apply/force-apply/force-hold/late-flip/
cache-heal family through logDarkVp). The verdict cache PERSISTS to
disk (bolt_dark_verdicts: every write rides darkVerdictDiskPut, the
seed gate + the commit door fall through with darkVerdictDiskGet, the
wipe mirrors with darkVerdictDiskDrop) so a known native-dark host never
arms the doc-start seed on a later visit, whatever the process or the
session. FIX 2 — THE FULLSCREEN TRUE-COLOR LAW: the sheet pins the exact
counter on the fullscreen family (video:fullscreen + :fullscreen +
::backdrop carry F^-1; the media INSIDE :Fullscreen goes filter:none —
the double-counter stack killed at the sheet) AND the native fs door
strips the whole Bolt paint at onShowCustomView (darkFsStripJs — the
standing strip discipline, the had-sheet readback) restoring it at fs
hide (darkFsRestoreJs + the walk; live-state guarded, both exit paths
incl. the in-PiP death) with the "fs dark strip/restore" diag pair; the
mid-fs guard in darkInvertNow defers a commit/SPA invert inside the
fullscreen tab to the door. THE SYNTAX GATE WIDENING: check_dark_js now
node-checks EVERY dark JS method (darkIsNowJs + the preseed + the fs pair
+ the vp read-back + the scheme stub) — a dead probe can never ship
twice again. RED->GREEN (scripts/dark_fs_probe_beta48.py, the node
mock-DOM harness): RED on the beta47 tree (youtube read light, no fs
family, no disk layer, darkIsNowJs SYNTAX ERROR), GREEN here. NO
REGRESSION: beta41-47 hold (cricinfo force-hold, github native hold, TDS
light, dhakatribune thumbs, the flags preserve, seed-first, the FIVE-
strip discipline, the canvas doors)."""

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
CHK = rd("scripts/check_dark_js.py")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE RENDERED VIEWPORT (darkIsNowJs — the youtube corpse)")
probe = seg(MH, "public static String darkIsNowJs()", 8000)  # v1.4.37-beta56 re-point: +900 (the grounds segment)
need("document.elementFromPoint(" in probe,
     "the verdict reads the RENDERED viewport (elementFromPoint)")
need("var pts=[[W2/2,H2/2,4]" in probe
     and "[W2*0.08,H2*0.08,1]" in probe,
     "the CENTER (weight 4) + the four 8%-inset CORNERS (weight 1) ride")
need("var n2=n2.parentElement;" not in probe
     and "n2=n2.parentElement;}" in probe,
     "each hit walks its ancestors (self first)")
need("seen=bl2<0.16?'d':'l';" in probe,
     "the walk stops at the FIRST OPAQUE background (the 0.16 bar)")
need("if(dw>=4&&dw>lw)return '1';" in probe,
     "dark visible paint => 1 (the youtube/freebuff/anikoto class)")
need("if(lw>=4&&lw>dw){" in probe  # v1.4.37-beta56 re-point (2026-12-20): the veto is the grounds-aware branch
     and "if(gd==='dk')return '1';" in probe,
     "THE VETO stays ONLY on a light visible majority (dark grounds -> the content-island native-dark read; light/transparent keep the veto)")
need("if(painted&&bodyBg!==null&&bodyBg>=0.16)return '0';" not in probe,
     "the html/body painted-canvas veto is retired (the misfire class)")
need("if(l<0.16)return '1';" not in probe,
     "the html/body fast-path return is retired (the rendered viewport "
     "is the truth)")
need("darkA*2>=area" not in probe,
     "the DOM-wide element census is retired (the sample supersedes it)")
need("t>=0.55&&(bodyBg!==null&&bodyBg<=0.35)" in probe,
     "the light-text-over-dark-ground test survives (the text signal)")
need("'data-color-scheme','color-scheme'" in probe,
     "data-color-scheme joins the theme-attr family (the preseed's own "
     "github law — the two doors speak the SAME family)")
need("window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;" in probe,
     "the sample publishes window.__boltDkVp (the decision read-back)")

print("B. THE VERDICT DISK LAYER (native-dark never seeds again)")
need('getSharedPreferences("bolt_dark_verdicts"' in BA,
     "the verdict store exists (bolt_dark_verdicts)")
need(BA.count("darkVerdictDiskPut(") >= 6,
     "every verdict write rides the disk put (the six write sites)")
need("dkCached = darkVerdictDiskGet(darkCacheKey(host, base));" in BA,
     "the seed gate falls through to disk (a known native-dark host "
     "never arms the seed on a later visit)")
need("darkVerdictDiskGet(ck)" in BA,
     "the commit door falls through to disk")
need("darkVerdictDiskDrop(" in BA,
     "the site-storage wipe mirrors to disk")
need("darkVerdictCache.put(" in BA,
     "the in-memory LRU writes survive (the legacy law)")
need("order.size() > 64" in BA,
     "the disk store is capped like the LRU (64 entries)")

print("C. THE VP READ-BACK (the decision lines carry the sample)")
need("protected void logDarkVp(final WebView w, final String line)" in BA
     and "MediaHook.darkVpReadJs()" in BA,
     "the logDarkVp helper rides (the vp= read-back)")
need(BA.count("logDarkVp(") >= 8,
     "the decision lines ride logDarkVp (7 sites + the helper's own "
     "definition)")
need('"dark native-apply " + host' in BA and '" isDarkNow=1"' in BA,
     "the native-apply line keeps its shape (beta46)")
need('"dark force-apply " + host' in BA and 'src=commit isDarkNow=0' in BA,
     "the force-apply line keeps its shape (beta46)")
need('"dark force-hold " + host' in BA and '" isDarkNow=0"' in BA,
     "the force-hold line keeps its shape (beta46)")

print("D. THE FULLSCREEN TRUE-COLOR LAW (FIX 2)")
css = seg(MH, "public static String darkFallbackCss()", 26000)  # v1.4.37-beta59 re-point (2026-12-21): window 21000->26000 (the grey-depth comments + the shadow-damping rule pushed the fullscreen family past the old seg end — the beta50/51 seg-window class); the beta51 note: window 17600->21000 (the crisp-CSS insertion)
need("video:fullscreen{filter:contrast(1.25) hue-rotate(-180deg)"
     in css and ":fullscreen{filter:contrast(1.25) hue-rotate(-180deg)"
     in css and "::backdrop{filter:contrast(1.25) hue-rotate(-180deg)"
     in css,
     "the fullscreen family carries the EXACT counter (video:fullscreen / "
     ":fullscreen / ::backdrop)")
need(":fullscreen video,:fullscreen img,:fullscreen picture," in css
     and "{filter:none!important;}" in css,
     "the media INSIDE :Fullscreen goes filter:none (the double-counter "
     "stack killed at the sheet)")
fsstrip = seg(MH, "public static String darkFsStripJs()", 1200)
need("var had=document.getElementById('bolt-darkcss')?1:0;" in fsstrip
     and "window.__boltFsDk=had;" in fsstrip,
     "darkFsStripJs strips with the had-sheet readback")
need("darkStripJs()" in fsstrip,
     "the fs strip rides the standing strip (the beta43 discipline)")
need("__boltMM" not in fsstrip,
     "the fs strip never touches the stub (the strip-not-clear law)")
fsrestore = seg(MH, "public static String darkFsRestoreJs(", 1200)
need('cssInjectOnce("bolt-darkcss", darkFallbackCss())' in fsrestore,
     "the fs restore re-lands the engine sheet (the idempotent door)")
need(BA.count("MediaHook.darkFsStripJs()") == 1
     and BA.count("MediaHook.darkFsRestoreJs(") == 1,
     "the fs door methods ride once each (strip at show, restore at hide)")
need("protected void fsDarkStrip()" in BA and "protected void fsDarkRestore()" in BA,
     "the fs door methods exist")
need('try { fsDarkStrip(); } catch (Throwable ignored) {}' in BA,
     "onShowCustomView hooks the strip")
need('try { fsDarkRestore(); } catch (Throwable ignored) {}' in BA,
     "hideCustomViewInternal hooks the restore (the head — both exit "
     "paths, in-PiP included)")
need('"fs dark strip " + host' in BA and '"fs dark restore " + host' in BA,
     "the fs dark strip/restore diag pair (the acceptance's own lines)")
need('if (fsDarkWeb == w) return;' in BA,
     "the strip is deduped per webview")
need('if (!siteDarkNow(host)) return;' in BA,
     "the restore is live-state guarded (an OFF toggle inside the "
     "fullscreen never gets the sheet back)")
need("fsDarkWeb = w;" in BA and "fsDarkHost = host;" in BA,
     "the mid-fs guard defers an invert inside the fullscreen to the door")

print("E. THE SYNTAX GATE WIDENING (the shipped-twice corpse's own fix)")
need("darkIsNowJs" in CHK and "darkPreseedJs" in CHK
     and "darkFsStripJs" in CHK and "darkVpReadJs" in CHK,
     "check_dark_js syntax-checks EVERY dark JS method (the blind spot "
     "closed)")
need("BRACE-BROKEN" in CHK,
     "the gate's own comment names the corpse (the field log's proof)")

print("F. THE BEHAVIORAL PROBE (RED on beta47 / GREEN here)")
probe_path = os.path.join(ROOT, "scripts", "dark_fs_probe_beta48.py")
need(os.path.exists(probe_path), "the probe script rides the repo")
if os.path.exists(probe_path):
    import subprocess
    r = subprocess.run([sys.executable, probe_path],
                       capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + out.strip().replace("\n", "\n      ")[:1400])
    need(r.returncode == 0,
         "the probe is GREEN (youtube reads dark; the cricinfo/github/"
         "veto survivors; the fs CSS family + the strip/restore pair + "
         "the disk layer)")

print("G. THE FROZEN LAWS (no regression to beta41-47)")
# v1.4.37-beta59 re-point (2026-12-21): the count grew 5->7 (the cached-light branch's settle-strip + the theme-watch probe — the light-settle+watch halves; the LAW unchanged: every dark-resolved branch pulls Bolt's own paint only)
need(BA.count("MediaHook.darkStripJs()") == 9,  # v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's direct strip + its dedup-strip confirm; the retired settle legs took theirs — the LAW rides)
     "the SEVEN dark-side branches keep the strip (the beta47 count)")
need(BA.count("MediaHook.darkClearJs()") >= 6,
     "the full clear keeps its doors (the beta47 law)")
need("dkCached == null || !dkCached" in BA
     and "dkCached != null && !dkCached" not in BA,
     "the seed-first gate keeps its widened shape (beta47)")
need('"dark seed host=" + host' in BA and '" reason=" + seedReason' in BA,
     "the seed's reason-tagged diag keeps its shape (beta47)")
need(MH.count("try{delete window.__boltDkPre;}catch(e){}") >= 2,
     "the clear AND the strip reset the seed marker (beta47)")
need("function photoish(el){try{" in MH
     and "||s.indexOf('flag')>=0" in MH,
     "the flags-preserve law survives (beta47)")
need("protected void canvasDoorRepaint(Tab t, String door)" in BA
     and 'canvasDoorRepaint(t, "site-toggle");' in BA,
     "the canvas doors survive (beta47)")
need("versionCode 254" in GRADLE
     and 'versionName "1.4.37-beta107"' in GRADLE,
     "the version pins (219 / 1.4.37-beta107-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49)")
need("## [1.4.37-beta48]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta48]") < chg85.find("## [1.4.37-beta47]"),
     "the About changelog carries the beta48 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta48 gate: ALL GREEN")
