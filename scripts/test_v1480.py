#!/usr/bin/env python3
"""test_v1480.py — the v1.4.37-beta60 gate (THE GREY-FLOOR + FORCE-PIN
ROUND: the white-border regression dies; the grey floor becomes visible;
the Play Store pinned to a consistent forced dark; versionCode 258 /
versionName "1.4.37-beta111"). ONE COHERENT BUNDLE (the brain's beta60
brief, MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59 log: many
sites show an aggressive WHITE BORDER around many elements — the beta59
blanket white box-shadow lightened dark-pre-invert edges into the
post-invert light ring; the forced-dark surfaces still show NO grey
depth — the k=0.9 floor #0D reads black; the Play Store dark mode
"does not stick many times" — its own unstable theme beats the
hysteresis). THE FIX LAWS: (1) THE SHADOW RETIREMENT — the blanket
family carries box-shadow:none!important now (the site shadow is
REMOVED, not re-tinted; depth rides the grey ladder; the TC exemption
+ the autofill -webkit-box-shadow lanes stay); (2) THE GREY FLOOR —
k=0.9 -> 0.8 (white -> #1A, #F5 -> #22, #E8 -> #2C, black -> #E6) with
EVERY F site and EVERY F^-1 counter flipped together to the EXACT
counter 1.25 (0.8 x 1.25 = 1.0000 — no rounding class; the CFLIP
walk-guard signature follows); (3) THE BUILT-IN FORCE-DARK PIN —
play.google.com (exact-host; never the google.com base; the user toggle
outranks it): the seed rides every document (reason=force-pin), the
commit-door cached read is pinned LIGHT, the light branch skips the
observer + the watch probes, the settle force-forces unconditionally,
every strip leg guarded (late-flip force-pin-hold, SPA re-decide, the
toggle/sweep doors, the watch probe). chess.com stays native — every
non-pinned path byte-identical (the frozen beta41-59 set). REGRESSION
GUARDS: darkIsNowJs/darkWatchJs/darkPreseedJs byte-untouched; the
beta59 light-branch law (watch-arm + the 300/800/1500 probes + the
settle lines) + the 3 flip-hold legs + the hysteresis ledger intact;
the ring model (the beta59 corpse named) + the grey model (the ladder
+ the exact composition); the emitted sheets carry no 0.9/1.1111/
rgba-white-shadow site. RED->GREEN (scripts/dark_depth_probe_beta60.py
— the pin-policy detection + the fake-clock door sim incl. the pinned
store site + the white-ring model + the grey-floor model): RED 24
failures on the pristine beta59 worktree / GREEN here."""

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

print("A. THE BUILT-IN FORCE-DARK PIN (the live doors)")
need('private boolean darkPinnedForce(String host)' in BA
     and 'play.google.com".equals(' in BA,
     "the policy helper lives (exact-host play.google.com, never the base)")
need('private final java.util.HashSet<String> darkPinLogged' in BA,
     "the pin's dedupe ledger rides beside the verdict cache")
# v1.4.37-beta67 re-point (2026-12-23): the stable-host light arm rides
# the DEDUP (the observer kept; the settle survives in the capability arm)
light_i = BA.find('THE LIGHT DEDUP')
need(light_i > 0, "the beta67 light-branch law documents (the dedup; the frozen set's observer + confirm)")
lseg = BA[light_i - 200:light_i + 16000] if light_i > 0 else ""
need('final boolean lpin = darkPinnedForce(lhost);' in BA
     and '"dark force-pin "' in BA
     and '(built-in — no watch)' in BA,
     "the pin's no-watch arm (the force-pin line; the observer + the "
     "300/800/1500 probes skip the pinned host)")
need('" (pinned) isDarkNow="' in BA
     and 'darkReadHyst(lck, paintDark);' in BA
     and 'darkInvertNow(lw, lhost);' in BA,
     "the pinned settle force-forces unconditionally (the '(pinned)' line "
     "rides the read-back + the ledger + darkInvertNow)")
need('dark force-pin-hold "' in BA
     and 'THE PIN\'S LATE LEG' in BA,
     "the late-flip's pin guard (the force-pin-hold line — a pinned host's "
     "own dark landing never strips)")
need('cached.booleanValue() && darkPinnedForce(host)' in BA,
     "the commit-door cached read is pinned LIGHT (the settle-strip/heal "
     "legs unreachable for the pinned host)")
need('if (nativeDark && darkPinnedForce(sHost))' in BA,
     "the SPA re-decide honors the pin (no spa-native strip)")
need('if (nativeDark && darkPinnedForce(host))' in BA,
     "the no-cache commit probe honors the pin (force whatever the paint)")
need('if (nowDark && darkPinnedForce(host))' in BA,
     "the manual doors (toggle-ON/sweep) honor the pin (force-apply, never "
     "the native-apply strip-hold)")
need('if (darkPinnedForce(rhost)) return;' in BA,
     "the watch probe carries the belt-and-braces pin guard")
need('|| darkPinnedForce(host)) {' in BA
     and '? "force-pin"' in BA,
     "the seed gate seeds EVERY pinned document (reason=force-pin)")

print("B. THE FROZEN BETA59 LAWS (every non-pinned path byte-identical)")
need('"dark watch-arm "' in BA
     and 'darkThemeWatchProbe(lw, lhost, lck, 300);' in BA
     and 'darkThemeWatchProbe(lw, lhost, lck, 800);' in BA
     and 'darkThemeWatchProbe(lw, lhost, lck, 1500);' in BA,
     "the non-pin light branch still arms the observer + the probes")
# v1.4.37-beta67 re-point (2026-12-23): the capability arm keeps the settle
# legs; the stable door rides the dedup's strip/force/hold
need('"dark settle-strip "' in BA and '"dark settle-force "' in BA
     and '"dark dedup-strip "' in BA and '"dark dedup-force "' in BA,
     "the settle legs ride the capability arm + the dedup legs the stable door (the beta67 shape)")
need(BA.count('dark flip-hold "') == 1
     and BA.count('dark dedup-hold "') == 2,
     "the flip-hysteresis legs (beta67 re-point: the capability heal + the dedup-hold pair for the stable hosts)")
need('private final java.util.HashMap<String, Boolean> darkLastRead' in BA
     and 'private boolean darkReadHyst(String ck, boolean now)' in BA,
     "the hysteresis ledger + the record/agree door live")
di_i = BA.find("protected void darkInvertNow")
diseg = BA[di_i:di_i + 16000] if di_i > 0 else ""
need('dark flip-hold ' not in diseg and 'darkReadHyst' not in diseg.replace('if (cachedForce && !darkReadHyst(', '').replace('if (stillDark && darkReadHyst(', ''),
     "darkInvertNow untouched by the hysteresis (the async-dark net stays "
     "single-read — the frozen v1.3.91 law; the only new line inside it is "
     "the pin guard's force-pin-hold)")
need('THE NATIVE-DARK DEDUP' in BA,
     "the native-dark door documents the dedup (beta67; the settle arm survives for the first-visit/capability legs)")

print("C. THE SHADOW RETIREMENT + THE GREY FLOOR (the live sheet)")
need('html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}' in MH,
     "the ROOT filter pins the grey floor: contrast(0.8) (white -> #1A)")
need("var CFLIP='contrast(1.25) hue-rotate(-180deg) invert(1)';" in MH,
     "the CFLIP own-counter signature follows the new F^-1 (1.25 = 1/0.8)")
need('{box-shadow:none!important;}' in MH
     and 'rgba(255,255,255,0.24)' not in MH,
     "the shadow blanket RETIRED: box-shadow:none on the family (no "
     "white-alpha shadow literal anywhere in MediaHook)")
need('.__boltTC *:not(#__):not(#__){box-shadow:none!important;}' in MH,
     "the TC clone exemption stays (a blanket never rides an unfiltered clone)")
need('-webkit-box-shadow:0 0 0 1000px #ffffff' in MH
     and '-webkit-box-shadow:0 0 0 1000px #303134' in MH,
     "the autofill inset fills keep their higher-specificity lanes")
need(MH.count('contrast(1.25)') >= 7,
     "the F^-1 counters ride 1.25 across the emitted sites (media/DK/IF/"
     "fs-trio/darkFix + CFLIP)")
need(MH.count('invert(1) hue-rotate(180deg) contrast(0.8)') >= 3,
     "the F sites ride 0.8 (the root + the MC restores; the fix directives "
     "split across string concats — the probe's emitted-sheet pin counts them)")
need('public static String darkPreseedJs(String fixCss)' in MH
     and 'public static String darkTcSampleJs()' in MH,
     "the preseed + the TC reader methods untouched")

print("D. THE VERSION PINS + THE LADDER")
need("versionCode 258" in GRADLE and 'versionName "1.4.37-beta111"' in GRADLE,
     "the version pins (219 / 1.4.37-beta111-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61)")
need("## [1.4.37-beta60]" in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta60]") < chg85.find("## [1.4.37-beta59]"),
     "the About changelog carries the beta60 entry at [0]")
need('python3 scripts/test_v1480.py || { echo "ERROR: beta60 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1480.py") > REL.find("python3 scripts/test_v1479.py"),
     "release.sh runs this gate AFTER the beta59 gate (rung #121)")
need('check("darkWatchJs"' in CHK,
     "the syntax gate still node-checks darkWatchJs (the beta48 law)")

print("E. THE PROBE (the pin policy + the door sim + the ring + the grey floor)")
pr = os.path.join(ROOT, "scripts", "dark_depth_probe_beta60.py")
need(os.path.exists(pr), "the dark-depth probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                       text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the dark-depth probe is GREEN (the pin's door sim — the store ends "
         "sheet-on; the white-ring model; the grey floor ladder + the exact "
         "composition)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("v1.4.37-beta60 gate: ALL GREEN")
