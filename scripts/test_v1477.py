#!/usr/bin/env python3
"""test_v1477.py — the v1.4.37-beta57 gate (THE PRE-THEME-RACE ROUND:
settle before deciding — the commit door never force-or-strips on the
instant paint; versionCode 257 / versionName "1.4.37-beta110"). ONE
COHERENT BUG (the brain's beta57 brief, MAINTAINER 9015b0f; the owner's
12-20 09:49 beta56 log): chess.com/Play Store apply their dark theme
via JS AFTER the commit probe — at the commit instant the grounds AND
the viewport paint are still LIGHT (the log's own g=lt), so the beta56
grounds-veto never fires and the IMMEDIATE beta56 cache-override
force-applied on the pre-theme light; when the theme lands the page
sits dark under Bolt's sheet = DOUBLE-INVERT = BRIGHT (chess.com) or
oscillates (Play Store). THE FIX LAW: the cached-native-dark commit
branch SETTLES — the door decides NOTHING on the instant paint;
ui.postDelayed(~500 ms) + the live-state guards at fire time, then
darkIsNowJs decides: paint dark -> strip + the native-dark verdict
written BOTH stores (+ the 2.5 s heal backstop); paint light ->
force-apply + the light verdict healed BOTH stores. The settle verdict
function (darkIsNowJs — the grounds-veto + capability family) is
BYTE-UNTOUCHED. REGRESSION GUARDS: cricinfo/TDS/anonymous-github
still light at settle -> force; github native-dark at settle ->
strip; google color/TC arm untouched; beta49-56 probes GREEN (the
beta56 probe's door pins re-pointed dated). RED->GREEN
(scripts/dark_verdict_probe_beta57.py — node mock-DOM + FAKE CLOCK):
RED on the pristine beta56 worktree (12 failures; the sim's
force@0 -> DOUBLE-INVERT@400ms) / GREEN here."""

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

print("A. THE SETTLE VERDICT FUNCTION (darkIsNowJs — the beta58 family re-order; the frozen set)")  # v1.4.37-beta58 (2026-12-21): the applied-theme family moved before the light-veto; the door itself is untouched this round
probe = seg(MH, "public static String darkIsNowJs()", 8000)
need("var gd='tr';" in probe
     and "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');" in probe,
     "the grounds verdict rides unchanged (bodyBg — html-first, the CSS canvas law)")
need("window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;" in probe,
     "the vp diag keeps the grounds segment (g=dk|lt|tr)")
need("if(lw>=4&&lw>dw){" in probe and "if(gd==='dk')return '1';" in probe
     and "return '0';}" in probe,
     "the grounds-aware veto is unchanged (dark grounds -> '1'; light/transparent keep the veto)")
need("if(dw>=4&&dw>lw)return '1';" in probe,
     "the dw branch is unchanged (a dark viewport reads dark — the youtube class)")
need("t>=0.55&&(bodyBg!==null&&bodyBg<=0.35)" in probe,
     "the text-test ground read (bodyBg) is unchanged")

print("B. THE SETTLE RE-PROBE (the commit door — the pre-theme race)")
cached_i = BA.find("if (cached != null) {")
need(cached_i > 0, "the commit door cache branch exists")
cseg = BA[cached_i:cached_i + 16000]
# v1.4.37-beta67 re-point (2026-12-23): the stable-cached hosts ride the
# DEDUP (the verdict applies directly + ONE ~500 ms confirm; the settle
# survives in the capability/pin legs — the LAW: the door never decides a
# FLIP on the instant paint)
need("THE NATIVE-DARK DEDUP" in cseg and "THE LIGHT DEDUP" in cseg,
     "the cached branches document the DEDUP (beta67: the ~500 ms confirm law)")
need("view.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {" not in cseg,
     "NO immediate darkIsNowJs re-probe at the door (the commit instant never decides)")
need(cseg.find("ui.postDelayed(() -> {") > 0
     and cseg.find("ui.postDelayed(() -> {") < cseg.find(
         "dw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {"),
     "the confirm: a postDelayed(~500 ms) wraps the re-probe (the door applies, the confirm verifies — beta67 re-point)")
need("}, 500);" in cseg
     and cseg.find("}, 500);") > cseg.find("rw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {"),
     "the settle re-probe closes at ~500 ms (the fake-clock pin)")
need('"dark dedup "' in cseg and 'engine=filter' in cseg,
     "the arm breadcrumb: 'dark dedup <host> verdict= engine=filter' — the door's own diag line (beta67 re-point)")
need("if (tabOf(dw) == null) return;" in cseg
     and "if (da != null && dw == da.web && customView != null) return;" in cseg
     and "if (!siteDarkNow(dhost)) return;" in cseg
     and "if (!siteDarkNow(lhost2)) return;" in cseg,
     "the confirms ride the live-state guards AT FIRE TIME (tabOf + customView + siteDarkNow — both arms; beta67 re-point)")
strip_i = cseg.find("view.evaluateJavascript(MediaHook.darkStripJs(), null);")
need(strip_i > 0 and '"dark dedup-strip "' in cseg,
     "the paint-dark leg: the strip + 'dark dedup-strip <host> (2 darks) isDarkNow=1' (beta67 re-point)")
need("darkVerdictCache.put(lck2, true);" in cseg
     and "darkVerdictDiskPut(lck2, true);" in cseg,
     "once confirmed dark the verdict is WRITTEN native-dark in BOTH stores (the second dark — the beta65 law at document rate)")
# v1.4.37-beta67 re-point (2026-12-23): the 2.5 s heal is RETIRED for
# stable hosts (the repetition kill); the first-visit/capability legs
# keep theirs (the whole-file count proves the machinery survives)
need("}, 2500);" in BA and BA.count("}, 2500);") >= 2,
     "the 2.5 s cache-heal keeps its place on the FIRST-VISIT legs (the late-settling corpse's law; the stable hosts heal at document rate)")
fseg = seg(cseg, '"dark dedup-force "', 300)
need("darkVerdictCache.put(dck, false);" in seg(cseg, "the SECOND light", 1600)
     and "darkVerdictDiskPut(dck, false);" in seg(cseg, "the SECOND light", 1600)
     and "darkInvertNow(dw, dhost);" in seg(cseg, "the SECOND light", 1600)
     and fseg != "",
     "the paint-light leg: 'dark dedup-force <host> (2 lights) isDarkNow=0' + force-apply "
     "+ the light verdict healed in BOTH stores")
need(BA.count('"dark cache-override "') == 0,
     "the immediate beta56 cache-override Diag literal is GONE (retired by the settle)")

print("C. THE VERSION PINS + THE LADDER")
need("versionCode 257" in GRADLE and 'versionName "1.4.37-beta110"' in GRADLE,
     "the version pins (219 / 1.4.37-beta110-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58)")
need("## [1.4.37-beta57]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta57]") < chg85.find("## [1.4.37-beta56]"),
     "the About changelog carries the beta57 entry at [0]")
need('python3 scripts/test_v1477.py || { echo "ERROR: beta57 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1477.py") > REL.find("python3 scripts/test_v1476.py"),
     "release.sh runs this gate AFTER the beta56 gate (rung #118)")
need('"darkIsNowJs"' in CHK,
     "the syntax gate covers darkIsNowJs (the beta48 widening law)")

print("D. THE PROBE (the node mock-DOM + fake-clock run of the shipped code)")
import subprocess
pr = os.path.join(ROOT, "scripts", "dark_verdict_probe_beta57.py")
need(os.path.exists(pr), "the settle probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True, text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-3:])[:800])
    need(r.returncode == 0,
         "the settle probe is GREEN (the themed site strips at settle — never bright; the "
         "still-light site forces; the frozen verdict set unchanged)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta57 gate: ALL GREEN")
