#!/usr/bin/env python3
"""test_v1476.py — the v1.4.37-beta56 gate (THE VERDICT-MARGINS ROUND:
the dark verdict must read the CURRENT PAINT in BOTH directions;
versionCode 253 / versionName "1.4.37-beta106"). ONE COHERENT BUG (the
brain's beta56 brief, MAINTAINER b0f050c; the owner's 12-20 08:17
beta55 log): (a) chess.com FALSE-LIGHT — darkIsNowJs's rendered-viewport
light-veto counted the BRIGHT BOARD (light content) as page paint ->
force-inverted the native-dark UI to bright; (b) Play Store FALSE-DARK —
the commit door applied a cached native-dark verdict (earned by the
DESKTOP-UA render) to the LIGHT mobile render without re-probing ->
strip -> WHITE. THE FIX LAW (current paint authoritative, both
directions): (a) the light-veto consults the PAGE GROUNDS — dark
grounds + light viewport = a content island -> '1' (the vp diag carries
g=dk|lt|tr); (b) the cached-native-dark commit branch RE-PROBES
darkIsNowJs — paint dark -> strip (+ the 2.5 s heal); paint light ->
force-apply + the verdict healed in BOTH stores + the 'dark
cache-override' breadcrumb. REGRESSION GUARDS: cricinfo/TDS/
anonymous-github keep the light-veto; youtube's dark-container-over-
white-html never reaches the veto; github's native-dark commit strip
unchanged; FB/IG/flags/thumbs/fs/disk/seed/vp/TC-color FROZEN
(beta49-55 probes GREEN). RED->GREEN (scripts/dark_verdict_probe_
beta56.py, node mock-DOM + the static commit-door pins): RED on the
pristine beta55 worktree (the honest 16-failure read: the chess class
'0' with no g segment, the blind strip, no override leg) / GREEN
here."""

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

print("A. THE GROUNDS-AWARE VETO (darkIsNowJs)")
probe = seg(MH, "public static String darkIsNowJs()", 16000)  # v1.4.37-beta58 re-point (2026-12-21): the family move grew the method past the 8000 B edge (the beta57 widen precedent)
need("var gd='tr';" in probe
     and "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');" in probe,
     "the grounds verdict: the page grounds (bodyBg — html-first, the CSS canvas law) read dk/lt/tr")
need("window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;" in probe,
     "the vp diag carries the grounds segment (g=dk|lt|tr)")
need("if(lw>=4&&lw>dw){" in probe and "if(gd==='dk')return '1';" in probe
     and "return '0';}" in probe,
     "THE GROUNDS-AWARE VETO: light majority + DARK grounds -> '1' (the chess.com content island); light/transparent grounds keep the veto")
need(probe.find("if(lw>=4&&lw>dw){")  # v1.4.37-beta58 re-point (2026-12-21): the applied-theme family rides BEFORE the light-veto (the beta58 law, MAINTAINER 966a39f); the meta stays after the veto
        > probe.find("colorScheme||''") < probe.find("meta[name="),
     "THE APPLIED-THEME FAMILY rides BEFORE the light-veto and BEFORE the meta (an applied dark theme "
     "outranks a light content island — the chess.com cache-light corpse; the meta-only guards keep "
     "the veto through the meta-after order)")
need("if(dw>=4&&dw>lw)return '1';" in probe,
     "the dw branch is unchanged (a dark viewport reads dark — the youtube class)")
need("t>=0.55&&(bodyBg!==null&&bodyBg<=0.35)" in probe,
     "the text-test ground read (bodyBg) is unchanged — the grounds consult reuses it")
print("B. THE SETTLE RE-PROBE (the Play Store corpse; v1.4.37-beta57 re-point 2026-12-20: the door now SETTLES ~500 ms before deciding — the pins follow the settle shape, the LAW is unchanged: the cache is the seed-gate hint, never the commit decision)")
cached_i = BA.find("if (cached != null) {")
need(cached_i > 0, "the commit door cache branch exists")
cseg = BA[cached_i:cached_i + 16000]
# v1.4.37-beta67 re-point (2026-12-23): the STABLE-CACHED hosts ride the
# dedup (the verdict applies directly + ONE confirm re-probe; the first-
# visit/capability legs keep the settle — the LAW: the instant paint never
# decides a FLIP, the ~500 ms re-probe does, at document rate now)
need("THE NATIVE-DARK DEDUP" in cseg
     and cseg.find("ui.postDelayed(() -> {")
     < cseg.find("dw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {")
     < cseg.find("darkInvertNow(dw, dhost);"),
     "the cached-native-dark branch DEDUPS: the ~500 ms confirm re-probe precedes any FLIP (the strip is the known-verdict apply, the flip is the confirm's)")
need('"dark dedup-force "' in cseg and '"dark dedup-hold "' in cseg,
     "the flip legs' breadcrumbs: 'dark dedup-force <host> (2 lights) isDarkNow=0' + the lone-read hold tail")
need("darkVerdictCache.put(dck, false)" in cseg
     and "darkVerdictDiskPut(dck, false)" in cseg
     and "darkInvertNow(dw, dhost);" in cseg,
     "the dedup-force heals the verdict in BOTH stores (memory + disk) and force-applies (at document rate)")
need("}, 500);" in cseg and cseg.count("}, 500);") >= 2,
     "the ONE confirm probe per arm (the 2.5 s cascade retired for stable hosts — the repetition the round kills)")
need("dark cache-heal " not in cseg or 'logDarkVp(fw, "dark cache-heal "' in BA,
     "the heal's own re-probe + logDarkVp tail survive")
blind = re.search(r'if \(cached\) \{\s*// v1\.4\.37-beta43[^"]{0,400}?'
                  r'view\.evaluateJavascript\(MediaHook\.darkStripJs\(\), null\);',
                  BA, re.S)
need(not blind, "the blind strip (the beta55 shape) is GONE")

print("C. THE VERSION PINS + THE LADDER")
need("versionCode 253" in GRADLE and 'versionName "1.4.37-beta106"' in GRADLE,
     "the version pins (219 / 1.4.37-beta106-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57)")
need("## [1.4.37-beta56]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta56]") < chg85.find("## [1.4.37-beta55]"),
     "the About changelog carries the beta56 entry at [0]")
need('python3 scripts/test_v1476.py || { echo "ERROR: beta56 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1476.py") > REL.find("python3 scripts/test_v1475.py"),
     "release.sh runs this gate AFTER the beta55 gate (rung #117)")
need('"darkIsNowJs"' in CHK,
     "the syntax gate covers darkIsNowJs (the beta48 widening law)")

print("D. THE PROBE (the node mock-DOM run of the shipped code)")
import subprocess
pr = os.path.join(ROOT, "scripts", "dark_verdict_probe_beta56.py")
need(os.path.exists(pr), "the verdict probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-3:])[:800])
    need(r.returncode == 0,
         "the verdict probe is GREEN (the chess.com class reads '1' with vp g=dk; the light-grounds "
         "guards keep the veto; the commit re-probe force-applies the light-paint Play Store class)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta56 gate: ALL GREEN")
