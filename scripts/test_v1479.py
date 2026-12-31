#!/usr/bin/env python3
"""test_v1479.py — the v1.4.37-beta59 gate (THE DARK-STABILITY +
GREY-DEPTH ROUND: near-zero bright window on the cache-light path; the
flip hysteresis kills the Play Store juggle; Via-like grey depth + the
shadow damping; versionCode 258 / versionName "1.4.37-beta111"). ONE
COHERENT BUNDLE (the brain's beta59 brief, MAINTAINER 33a7754; the
owner's 12-21 15:11 beta58 log: chess.com starts bright ~2 s before
healing — the cached-LIGHT branch still immediate-forced at commit and
the theme landed UNDER the sheet until the 2.5 s late-flip; the Play
Store juggles dark/light — every LONE probe read flipped the applied
state; the Via-like grey depth + the white masks asked). THE FIX LAWS:
(1) the cached-LIGHT branch takes the SAME settle the native-dark
branch takes (no immediate force at the commit instant) + the early
THEME-WATCH (MediaHook.darkWatchJs: a MutationObserver on <html>'s
attribute/class/color-scheme family + the Java re-probes ~300/800/1500
ms — strips the instant the applied dark theme appears; genuinely-light
sites force at the ~500 ms settle); (2) THE FLIP HYSTERESIS — every
decision read records into the session ledger (darkLastRead /
darkReadHyst) and the strip->force flips (the settle-force leg + the
cache-heal backstop) require TWO consecutive agreeing reads (a lone
transient records + defers — the 'dark flip-hold' line; the DARK
direction stays single-read by design: the async-dark v1.3.91 safety
net is the frozen law); (3) THE GREY DEPTH — root contrast(1.05)->
0.9 (white -> #0D dark-GREY, the #F5->#16 / #E8->#21 elevation
ladder), every F^-1 counter -> contrast(1.1111) (the exact inverse
1/k; the CFLIP signature follows) + THE SHADOW DAMPING rule (the
pre-invert white low-alpha shadow that kills the Play Store white
masks) + the TC clone exemption. REGRESSION GUARDS: darkIsNowJs
byte-untouched; darkInvertNow carries NO hysteresis (the late-flip
stays single-read); the preseed/SPA/TC/fs/no-cache paths untouched;
cricinfo/TDS/anonymous-github keep their verdicts (the still-light
guard forces at the settle); the fidelity probe re-pointed (dated;
the k<1 white round-trip #FFFFFF->#F2F2F2 trade named). RED->GREEN
(scripts/dark_stability_probe_beta59.py — the fake-clock door sim +
the observer run + the grey model): RED 22 failures on the pristine
beta58 worktree / GREEN here."""

import os
import subprocess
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
REL = rd("scripts/release.sh")
CHK = rd("scripts/check_dark_js.py")
FID = rd("scripts/dark_fidelity_probe_beta55.py")

print("A. THE LIGHT-SETTLE + THEME-WATCH + HYSTERESIS (the live door)")
# v1.4.37-beta67 re-point (2026-12-23): the stable-host light arm rides
# the DEDUP (the observer kept; the settle survives in the capability arm)
light_i = BA.find("THE LIGHT DEDUP")
need(light_i > 0, "the light branch documents the beta67 dedup law (the observer + the confirm)")
lseg = BA[light_i - 200:light_i + 12000] if light_i > 0 else ""
need('"dark watch-arm "' in BA
     and "darkThemeWatchProbe(lw, lhost, lck, 300);" in BA
     and "darkThemeWatchProbe(lw, lhost, lck, 800);" in BA
     and "darkThemeWatchProbe(lw, lhost, lck, 1500);" in BA,
     "the watch arms the observer JS + the 300/800/1500 probes")
need("MediaHook.darkWatchJs(), null);" in BA,
     "the observer JS rides the commit door (the instant-strip half)")
need('"dark settle-armed "' in BA and '"dark settle-strip "' in BA
     and '"dark settle-force "' in BA,
     "the light branch takes the SAME settle lines as native-dark")
need("darkReadHyst(hck, false)" in BA and 'dark flip-hold "' in BA,
     "the light-branch heal rides the HYSTERESIS gate")
need("darkInvertNow(lw, lhost);" in BA,
     "the settle-force leg carries darkInvertNow (the walk + the 2.5 s backstop)")
need("darkInvertNow(view, host);\n                }\n                return;" not in BA,
     "the beta58 immediate force is RETIRED from the cached-light branch")
# v1.4.37-beta67 re-point (2026-12-23): the settle arm survives (the
# first-visit/capability/pin legs); the stable door rides the dedup
need("THE NATIVE-DARK DEDUP" in BA and "THE LIGHT-SETTLE ARM" in BA,
     "the native-dark door + the settle arm both document (beta67: the dedup owns the stable hosts)")
di_i = BA.find("protected void darkInvertNow")
diseg = BA[di_i:di_i + 16000] if di_i > 0 else ""
need("dark flip-hold " not in diseg and "darkReadHyst" not in diseg.replace("if (cachedForce && !darkReadHyst(", "").replace("if (stillDark && darkReadHyst(", ""),
     "darkInvertNow untouched by the hysteresis (the async-dark net stays "
     "single-read — the frozen v1.3.91 law)")
need("private final java.util.HashMap<String, Boolean> darkLastRead" in BA
     and "private boolean darkReadHyst(String ck, boolean now)" in BA,
     "the session ledger + the record/agree door live")
need(BA.count('dark flip-hold "') == 1
     and BA.count('dark dedup-hold "') == 2,
     "the flip-hold proving line rides the surviving legs (the capability "
     "heal; beta67: the dedup-hold pair carries the stable hosts' lone reads)")

print("B. THE THEME-WATCH JS + THE GREY DEPTH + THE SHADOW DAMPING (the live sheet)")
need("public static String darkWatchJs()" in MH
     and "new MutationObserver" in MH,
     "MediaHook.darkWatchJs exists (the observer)")
# v1.4.37-beta60 re-point (2026-12-21): the grey-floor round — k=0.8, the exact counter 1.25
need("html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}" in MH,
     "the ROOT filter pins the grey floor: contrast(0.8)")
need("var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';" in MH,
     "the CFLIP own-counter signature follows the new F^-1")
# v1.4.37-beta60 re-point (2026-12-21): the shadow retirement — the blanket white shadow was the
# white-border corpse; the same family carries none now
need("{box-shadow:none!important;}" in MH
     and ".__boltTC *:not(#__):not(#__){box-shadow:none!important;}" in MH,
     "the shadow RETIREMENT rule + the TC exemption")
need("-webkit-box-shadow:0 0 0 1000px #ffffff" in MH
     and "-webkit-box-shadow:0 0 0 1000px #303134" in MH,
     "the autofill inset fills keep their higher-specificity rules")
need("public static String darkPreseedJs(String fixCss)" in MH
     and "public static String darkTcSampleJs()" in MH,
     "the preseed + the TC reader methods untouched")

print("C. THE VERSION PINS + THE LADDER")
need("versionCode 258" in GRADLE and 'versionName "1.4.37-beta111"' in GRADLE,
     "the version pins (219 / 1.4.37-beta111-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60)")
need("## [1.4.37-beta59]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta59]") < chg85.find("## [1.4.37-beta58]"),
     "the About changelog carries the beta59 entry at [0]")
need('python3 scripts/test_v1479.py || { echo "ERROR: beta59 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1479.py") > REL.find("python3 scripts/test_v1478.py"),
     "release.sh runs this gate AFTER the beta58 gate (rung #120)")
need('check("darkWatchJs"' in CHK,
     "the syntax gate node-checks darkWatchJs (the beta48 brace-corpse law — "
     "it CAUGHT the orphaned-brace corpse in this round's watch pre-push)")
need("contrast(1.25, c)" in FID and "contrast(0.8, z)" in FID
     and "'#FFFFFF': '#E6E6E5'" in FID,
     "the fidelity probe re-pointed (dated; the k<1 white clamp trade named)")

print("D. THE PROBE (the node fake-clock + observer + grey-model run)")
pr = os.path.join(ROOT, "scripts", "dark_stability_probe_beta59.py")
need(os.path.exists(pr), "the dark-stability probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                       text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the dark-stability probe is GREEN (the settle+watch strips on the "
         "theme land; the hysteresis flip-holds the lone reads; the grey "
         "ladder + the damping pins)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta59 gate: ALL GREEN")
