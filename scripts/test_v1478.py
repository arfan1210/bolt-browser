#!/usr/bin/env python3
"""test_v1478.py — the v1.4.37-beta58 gate (THE APPLIED-THEME CONSULT
ROUND: the verdict function reads the site's own dark theme BEFORE the
light-veto; versionCode 257 / versionName "1.4.37-beta110"). ONE
COHERENT BUG (the brain's beta58 brief, MAINTAINER 966a39f; the owner's
12-21 13:40 beta57 log): chess.com is CACHE-LIGHT so beta57's settle
(native-dark branch only) never runs for it — the cached-light branch's
immediate force + the 2.5 s force-hold read darkIsNowJs, whose light-
veto (lw>=4&&lw>dw, g=lt — the bright board over wrapper-theme
grounds) returns '0' BEFORE the applied-theme family ever runs; the
site's own dark wrapper is INVISIBLE to the verdict, Bolt's sheet sits
over it = DOUBLE-INVERT = BRIGHT (the log's own force-hold
isDarkNow=0 vp=d0l8x0glt at 13:40:50.916). THE FIX LAW: in
darkIsNowJs, the APPLIED-DARK-THEME signals (computed
color-scheme:dark; the six html theme attrs data-theme/data-mode/
data-color-mode/data-theme-mode/data-color-scheme/color-scheme; the
bare dark attr; the html dark class) are consulted BEFORE the viewport
light-veto -> native-dark regardless of a light content island (the
board); the meta theme-color stays AFTER the veto; the family moved
WHOLE (one attrs list; the old post-veto copies retired). REGRESSION
GUARDS: cricinfo (color-scheme light) unaffected; youtube dw-wins-
first unchanged; light no-applied-theme pages keep the veto; the
meta-only anonymous-github class keeps the veto through the
meta-after order; the door/preseed/TC arm byte-untouched; beta49-57
probes GREEN (the beta56/57 verdict probes' attrs guard case
re-pointed '0'->'1' BY LAW — it IS the chess.com shape). RED->GREEN
(scripts/dark_verdict_probe_beta58.py — node mock-DOM with the
attrs/computed-colorScheme/html-class/META mocks): RED on the pristine
beta57 tree (3 applied-dark shapes read '0' + the 4 order pins) /
GREEN here."""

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


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")
CHK = rd("scripts/check_dark_js.py")

print("A. THE APPLIED-THEME CONSULT (darkIsNowJs — the beta58 ladder)")
probe = seg(MH, "public static String darkIsNowJs()", 16000)
vp_i = probe.find("window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;")
dw_i = probe.find("if(dw>=4&&dw>lw)return '1';")
fam_i = probe.find("colorScheme||''")
attrs_i = probe.find("var attrs=['data-theme'")
veto_i = probe.find("if(lw>=4&&lw>dw){")
meta_i = probe.find("meta[name=")
need(vp_i > 0 and dw_i > 0 and fam_i > 0 and attrs_i > 0
     and veto_i > 0 and meta_i > 0,
     "the ladder anchors live in the verdict function")
need(vp_i < dw_i,
     "the vp diag write precedes the dw-win (the d/l/x/g read-back order unchanged)")
need(dw_i < fam_i,
     "dw-wins-FIRST: a dark viewport never needs the family (the youtube guard)")
need(fam_i < attrs_i < veto_i,
     "THE APPLIED-THEME FAMILY rides BETWEEN the dw-win and the light-veto (the beta58 law)")
need(veto_i < meta_i,
     "the meta theme-color stays AFTER the light-veto (the meta-only anonymous-github class)")
need(probe.count("var attrs=[") == 1,
     "exactly ONE attrs list (the family moved WHOLE — the old post-veto copies retired, no duplication)")
need('if(h.hasAttribute(' in probe[:veto_i] and "(h.className||'')" in probe[:veto_i],
     "the bare dark attr + the html dark class ride in the pre-veto family")
need("if(gd==='dk')return '1';" in probe and "return '0';}" in probe,
     "the grounds-aware veto rides unchanged BELOW the family (dark grounds -> '1'; light/transparent keep the veto)")
need("var gd='tr';" in probe
     and "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');" in probe,
     "the grounds verdict (bodyBg — html-first, the CSS canvas law) is unchanged")
need("if(dw>=4&&dw>lw)return '1';" in probe,
     "the dw branch is unchanged")
need("t>=0.55&&(bodyBg!==null&&bodyBg<=0.35)" in probe,
     "the text-test ground read (bodyBg) is unchanged")

print("B. THE DOOR/PRESEED/SPA/TC — byte-untouched this round")
cached_i = BA.find("if (cached != null) {")
need(cached_i > 0, "the commit door cache branch exists")
cseg = BA[cached_i:cached_i + 16000]
# v1.4.37-beta67 re-point (2026-12-23): the stable hosts ride the DEDUP
need("THE NATIVE-DARK DEDUP" in cseg and '"dark dedup "' in cseg,
     "the beta67 dedup rides the cached-native-dark branch (the verdict applies + ONE confirm)")
need("view.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {" not in cseg
     and "}, 500);" in cseg,
     "no door-time re-probe (the commit instant never decides a FLIP — the confirm does; beta57's law holds under the dedup)")
# v1.4.37-beta59 re-point (2026-12-21): the immediate force RETIRED by the beta59 light-settle+watch (the brain's brief:
# the cached-light branch takes the SAME settle the native-dark branch takes — the pin flips meaning)
need("darkInvertNow(view, host);" not in cseg
     and "THE LIGHT DEDUP" in cseg
     and "MediaHook.darkWatchJs(), null" in cseg,
     "the cached-LIGHT branch arms the dedup+watch (the observer kept — the beta59 door's watch; the sheet rides the doc-start seed)")
# v1.4.37-beta59 re-point (2026-12-21): the count grew 2->4 (the light branch's settle adds the second force leg — the Diag + logDarkVp pair per leg; the LAW unchanged)
# v1.4.37-beta60 re-point (2026-12-21): the count grew 4->6 (the force-pin's own settle adds the '(pinned)' Diag + its logDarkVp pair)
need(BA.count('"dark settle-force "') == 4,
     "the settle-force leg count (the capability + pin legs; beta67: the stable hosts ride the dedup-force)")
pre = seg(MH, "public static String darkPreseedJs(String fixCss)", 4000)
need(pre.find("var ats=") > pre.find("colorScheme||''") > 0,
     "the preseed keeps its own trimmed family AFTER its own order (byte-untouched — the theme has not landed at doc-start)")
need('"return " + darkIsNowJs() + ";"' in MH,
     "darkSpaProbeJs embeds darkIsNowJs by reference (the SPA re-decide inherits the consult)")
need("public static String darkTcSampleJs()" in MH
     and "public static String darkAutopsyJs()" in MH,
     "the TC arm methods live untouched (the true-color family — no TC edit this round)")

print("C. THE VERSION PINS + THE LADDER")
need("versionCode 257" in GRADLE and 'versionName "1.4.37-beta110"' in GRADLE,
     "the version pins (219 / 1.4.37-beta110-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59)")
need("## [1.4.37-beta58]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta58]") < chg85.find("## [1.4.37-beta57]"),
     "the About changelog carries the beta58 entry at [0]")
need('python3 scripts/test_v1478.py || { echo "ERROR: beta58 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1478.py") > REL.find("python3 scripts/test_v1477.py"),
     "release.sh runs this gate AFTER the beta57 gate (rung #119)")
need('"darkIsNowJs"' in CHK,
     "the syntax gate covers darkIsNowJs (the beta48 widening law)")

print("D. THE PROBE (the node mock-DOM run of the shipped code)")
import subprocess
pr = os.path.join(ROOT, "scripts", "dark_verdict_probe_beta58.py")
need(os.path.exists(pr), "the applied-theme probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-3:])[:800])
    need(r.returncode == 0,
         "the applied-theme probe is GREEN (the applied-dark shapes read NATIVE-DARK; every "
         "guard keeps its verdict — cricinfo, meta-after-veto, youtube dw, the dark-grounds "
         "island, the plain/transparent light vetoes)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta58 gate: ALL GREEN")
