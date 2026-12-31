#!/usr/bin/env python3
"""test_v1466.py — the v1.4.37-beta46 gate (THE PRESENCE-vs-PAINT ROUND;
versionCode 259 / versionName "1.4.37-beta112").
ONE BUG: cricinfo per-site-dark stays light — beta45's doors probed with
darkProbeJs, whose capability family (the computed color-scheme first
token, the meta theme-color, the html theme attributes) reports that a
site HAS a dark variant, not that it is painting dark NOW. Cricinfo
declares the capability but defaults light, so the native-apply branch
stripped Bolt's paint off a still-light page. THE FIX: decide
native-vs-force by CURRENT effective darkness — darkIsNowJs (the paint
signals lead; a painted LIGHT canvas VETOES every capability signal; the
capability family still speaks ONLY on transparent grounds — the
color-scheme canvas law, so the v1.3.87 white-flash class cannot return).
LIVE-VERIFIED before the edit (the instrumented run on the
anonymous-github class): old probe=1 (the dark meta theme-color
#1e2327 fired on a WHITE page), new probe=0; a dark-painted page reads 1;
a transparent color-scheme: dark page reads 1 (the canvas law); TDS
light reads 0; dhakatribune reads 1 on BOTH probes (no treatment
change); a light page under the exact bolt-darkcss sheet reads 0 and a
dark page under it reads 1 (the late-flip honesty — the sheet is a root
CSS filter and never changes computed styles).
THE CRASH GUARD (the round's second ask): the beta45
onConfigurationChanged recreate door can never loop (the hash set BEFORE
the recreate; the door deaf to further config callbacks while one
recreate stands; the door names itself in the diag so a storm reads as
repeated lines), and the trim/stop pressure-sleep cap + the
UNCAUGHT/rendererGone capture wiring keep their laws.
NO REGRESSION: github dark holds (strip under isDarkNow=1); TDS
light-under-dark-UI unchanged; dhakatribune thumbs unchanged (the walk
never changes); the beta44 late-flip heal + the beta45 audit reorder +
the FIVE-strip discipline all survive."""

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
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
SLEEP = rd("app/src/main/java/com/bolt/browser/util/TabSleep.kt")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. THE IS-DARK-NOW PROBE (the presence-vs-paint law)")
# v1.4.37-beta48 re-point (2026-12-18): the window widens 3600->5600 —
# the beta48 RENDERED-VIEWPORT law (elementFromPoint center+corners, the
# ancestor walk) grew the probe body between the old paint lead and the
# capability family at the tail.
probe = seg(MH, "public static String darkIsNowJs()", 16000)  # v1.4.37-beta58 re-point (2026-12-21): +8000 (the family move grew the method to 8397 B; the meta read sits at 8166 — the beta57 widen precedent)
need("public static String darkIsNowJs()" in MH,
    "the probe exists (darkIsNowJs — the current-paint decider)")
need("var bodyBg=null;" in probe
     and "var dw=0,lw=0,xw=0;" in probe,
    "the paint lead reads html/body grounds (the text test's own) and "
    "the viewport sample carries the veto's own evidence (dw/lw/xw — the "
    "beta48 rendered-viewport law)")
need("seen=bl2<0.16?'d':'l';" in probe,
    "an opaque DARK ground reads dark through the ancestor walk (the "
    "0.16 house bar, carried into the viewport sample's own test)")
need(probe.find("if(lw>=4&&lw>dw){")  # v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the applied-theme family now rides BEFORE the light-veto (an applied dark theme outranks a light content island — the chess.com cache-light corpse); the meta read stays after the veto below
        > probe.find("colorScheme||''"),
    "THE APPLIED-THEME FAMILY: the capability family speaks BEFORE the "
    "light-veto now (the beta58 law — the chess.com wrapper theme is "
    "native-dark over a light board; the meta-only cricinfo/anonymous-"
    "github class keeps its veto through the meta-after order below)")
need(probe.find("if(lw>=4&&lw>dw){")  # v1.4.37-beta56 re-point (2026-12-20): the veto is the grounds-aware branch; dark grounds -> native-dark, light/transparent keep the veto
        < probe.find("if(gd==='dk')return '1';")
        < probe.find("meta[name="),
    "the veto also stands before the meta theme-color read (the "
    "instrumented misfire signal itself — the beta48 lw veto)")
need("t>=0.55&&(bodyBg!==null&&bodyBg<=0.35)" in probe,
    "the light-text-over-dark-ground test rides the paint family (probe "
    "signal 5, unchanged)")
need("document.elementFromPoint(" in probe
     and "if(dw>=4&&dw>lw)return '1';" in probe,
    "the RENDERED-VIEWPORT sample rides the paint family (elementFromPoint "
    "center+corners, the beta48 law that superseded the beta24 DOM census — "
    "a dark app container over a white body reads DARK now)")
need("/^\\\\s*dark\\\\b/i.test(sch)" in probe,
    "the color-scheme canvas law survives (a color-scheme: dark page "
    "with transparent grounds still reads dark — the v1.3.87 "
    "white-flash class must not return)")
need("querySelector('meta[name=" in probe,
    "the meta theme-color signal is still reachable on transparent "
    "grounds (the canvas-law family keeps its place)")
need('+ "return " + darkIsNowJs() + ";"' in MH,
    "the SPA re-probe (darkSpaProbeJs) now decides by current paint")
spa = seg(MH, "public static String darkSpaProbeJs()", 900)
need("darkIsNowJs()" in spa and "darkProbeJs()" not in spa,
    "darkSpaProbeJs's inner probe is darkIsNowJs (the SPA route "
    "re-decides by paint, never by declared capability)")

print("B. THE DOORS (native-vs-force by CURRENT darkness)")
hold = seg(BA, "protected void darkApplyOrHold", 3600)
need("MediaHook.darkIsNowJs()" in hold,
    "the toggle/sweep doors decide by the current-paint probe")
need('"dark native-apply " + host' in hold and '" isDarkNow=1"' in hold,
    "the native hold names itself WITH the decision's read-back "
    "(dark native-apply <host> src= isDarkNow=1)")
need('"dark force-apply " + host' in hold and '" isDarkNow=0"' in hold,
    "the force names itself (dark force-apply <host> src= isDarkNow=0 — "
    "the cricinfo treatment: Bolt paints the dark the site would not)")
need(hold.find("darkInvertNow(w, host);") > hold.find('" isDarkNow=1"'),
    "a light-painting page under a resolved-dark site gets the FORCE "
    "(the strip is reserved for pages that paint dark)")
reslight = hold.find("else {")
need(hold.find("MediaHook.darkClearJs()") > reslight > 0,
    "the resolved-light race guard clears (the brief's "
    "if-resolved-light-clear, at the door)")
need('"dark site-toggle host="' in BA and '"dark native-apply "' in BA,
    "the toggle door keeps its own breadcrumb family")
commit = seg(BA, "dark force-apply \" + host", 1200)
need('"dark native-site " + host' in BA and '" isDarkNow=1"' in
        seg(BA, '"dark native-site " + host', 300),
    "the commit door names its native verdict with the read-back")
need('"dark force-apply " + host' in BA
        and 'src=commit isDarkNow=0' in BA,
    "the commit door names its force (src=commit isDarkNow=0 — the "
    "cricinfo refresh chain: force-apply then force-hold, dark stays)")
heal = seg(BA, "hw.evaluateJavascript(", 6000)  # v1.4.37-beta67: the heal's isnow spans lines in the capability arm  # v1.4.37-beta67 re-point (2026-12-23): the heal rides the first-visit capability leg now (hw/hr anchors; the stable hosts heal at document rate via the dedup)
need(('dark cache-heal "' + ' + hhost') in heal,  # v1.4.37-beta56: the heal's logDarkVp tail
    "the cache-heal re-probe is healable by CURRENT paint (a stale TRUE "
    "verdict over a light-painting page now heals)")
flip = seg(BA, "w.evaluateJavascript(MediaHook.darkIsNowJs(), res2 -> {", 22000)  # v1.4.37-beta60 re-point (2026-12-21): the beta60 seg-window widening (the pin-guard comment) — the ordering LAW unchanged
need(flip.find("MediaHook.darkStripJs()") < flip.find("darkAuditJs()")
        and flip.find("darkAuditJs()") < flip.find("darkCountJs()"),
    "the beta45 audit ordering survives (audit AFTER the decision, "
    "census pre-strip — the post-decision proof)")
need('"dark late-flip " + host' in flip and '" isDarkNow=1"' in flip,
    "the late flip names its read-back (the strip only fires on a page "
    "that paints dark NOW)")
need('"dark force-hold " + host' in flip and '" isDarkNow=0"' in flip,
    "THE FORCE-HOLD LINE: a page still painting light at 2.5 s keeps "
    "the force (the acceptance's stays-dark proof, no double-invert)")
need(flip.find('"dark force-hold " + host')
        < flip.find("Fx.baseDomain(host)), false);"),
    "the force-hold writes the FALSE verdict (the light-painting class "
    "learns its verdict — the next document seeds at doc-start)")
need("boolean stillDark = siteDarkNow(host);" in flip,
    "the live-state guard rides the false-verdict write exactly as the "
    "true-write does (an OFF inside the window never re-pins)")
need(flip.find("MediaHook.darkClearJs()") > flip.find('"dark force-hold " + host'),
    "the resolved-light race guard clears on the late side too (the "
    "brief's if-resolved-light-clear, at the late-flip)")
seed_guard = BA.find("dkCached == null || !dkCached")  # v1.4.37-beta47 re-point (2026-12-18): the seed-first round widened the gate — cache LIGHT (the beta46 law) OR cache UNKNOWN (the first visit) OR a per-site dark override now pre-seeds; cache NATIVE-DARK still never seeds (github) — the native-dark protection moved INTO the payload (the darkPreseedJs seed guard: a page already painting dark at doc-start skips the injection)
need(seed_guard > 0 and "darkPreseedJs" in BA,
    "the docstart seed law is WIDENED (cached-LIGHT verdicts still pre-seed "
    "— the cricinfo refresh chain paints dark at first frame; the unknown "
    "arm joined, the native-dark carve-out stands)")

print("C. THE CRASH GUARD (the config-recreate + the pressure cap)")
cfg = seg(BA, "public void onConfigurationChanged", 3400)
need("themeRecreatePending" in BA and
        "themeRecreatePending = true;" in cfg,
    "the pending flag exists and arms at the door (one recreate per "
    "config storm)")
need(cfg.find("themeHash = Fx.accent(this)")
        < cfg.find("recreate();"),
    "the themeHash is set BEFORE the recreate (loop-stopper one — a "
    "re-delivered config compares EQUAL and never re-posts)")
need("nowHash != themeHash && !themeRecreatePending" in cfg,
    "the door is DEAF to further config callbacks while one recreate "
    "stands (loop-stopper two)")
need('"theme recreate door=config"' in cfg,
    "the door names itself in the diag (a recreation storm reads as "
    "REPEATED lines — the loop's own detector)")
need("prefs.setUiMode(mask);" in cfg,
    "the night bit still refreshes while pending (the posted lambda "
    "re-computes at run time — the freshest flip lands)")
need("UNCAUGHT " in APP and "UncaughtExceptionHandler" in APP,
    "the UNCAUGHT capture wiring survives (BoltApp's default handler — "
    "the round's capture ask)")
need('"rendererGone tab="' in BA,
    "the rendererGone capture wiring survives (the round's capture ask)")
need("fun sleepForPressure(" in SLEEP and "cap: Int = 12" in SLEEP,
    "the trim/stop pressure-sleep still caps live WebViews (~12 with "
    "~100 tabs — the brief's confirm ask)")
need('"mem pss="' in APP and "awake=" in APP,
    "the pressure stamp names the awake count (the cap's own "
    "read-back line in the next field log)")

print("D. THE FROZEN LAWS (no regression)")
# v1.4.37-beta59 re-point (2026-12-21): the count grew 5->7 (the cached-light branch's settle-strip + the theme-watch probe — the light-settle+watch halves; the LAW unchanged: every dark-resolved branch pulls Bolt's own paint only)
need(BA.count("MediaHook.darkStripJs()") == 9,  # v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's direct strip + its dedup-strip confirm; the retired settle legs took theirs — the LAW rides)
    "the SEVEN dark-side branches keep the strip (native-site, spa-native, "
    "cache-native, late-flip + the beta45 native-apply hold — the "
    "strip-not-clear discipline)")
need(BA.count("MediaHook.darkClearJs()") >= 6,
    "the full clear grows to its doors (the OFF legs + the two "
    "resolved-light race guards this round added)")
need("boolean liveDark = siteDarkNow(host);" in BA,
    "the beta44 late-flip verdict heal survives")
aud = seg(MH, "public static String darkAuditJs()", 1800)
need("+' r='+r+' stub='+stub;" in aud,
    "the beta45 audit renderer segment survives (r=/stub=)")
need("sheet='+(document.getElementById('bolt-darkcss')?1:0)" in aud,
    "the audit's sheet= field survives (the post-decision proof)")
need("function inlineBg(el){try{var s=null;" in MH
        and "if(inlineBg(p))return true;" in MH,
    "the beta44 inline-counter vision survives (the dhakatribune thumbs)")
need(TJ.count("siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c)") == 2,
    "the beta42 canvas pair keeps both paint sites")
need("window.__boltMM" not in seg(MH, "public static String darkStripJs()", 4200),
    "the strip still never touches the stub (beta43's strip-not-clear)")
need("versionCode 259" in GRADLE
        and 'versionName "1.4.37-beta112"' in GRADLE,
    "the version pins (219 / 1.4.37-beta112-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47)")
need("## [1.4.37-beta46]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
        and chg85.find("## [1.4.37-beta46]") < chg85.find("## [1.4.37-beta45]"),
    "the About changelog carries the beta46 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta46 gate: ALL GREEN")
