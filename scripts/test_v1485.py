#!/usr/bin/env python3
"""test_v1485.py — the v1.4.37-beta64 gate (MAKE FAST ACTUALLY FAST +
SMOOTH CHATGPT; rung #156). The owner's 13:16 beta63 field log: "Via 32s,
Bolt 42s... chatgpt in bolt lags a lot" with the Fast ready line reading
rules=313047 ms=4229 pss=333.4MB while the weight table said 8178/0.8MB.
THE LEAK (measured on the repo's own frozen fixtures): fast4 ~12K network
rules; fast4+adguardbase+hageziult ~318K — the owner's 313047 sits in the
band: the beta63 "catalog legs ride beside every tier" law parsed the
owner's catalog opt-ins into the Fast load (the 4.2 s parse + the 333MB
PSS), and the weight line iterated the built-in keys only (the catalog
recorded but never printed — the contradiction class). THIS ROUND: the
fast-truth gate (the catalog + custom lists parse only in NON-fast tiers),
the honest weight line (cat=/cd= + the total sums EVERY parsed source;
the fast invariant rules= == total), the capability-settle (a dark-capable
streaming SPA under the dark renderer settles ~500 ms and strips WITHOUT
ever arming the walk/MO/TC — the ChatGPT lag root), the ~500 ms streaming
throttle (the walk/TC/scriptlet observers coalesce to one trailing pass
per window; the trailing pass ALWAYS lands), the tunnel fast-path (under
fast the override clears — no request pays the loopback hop; the block
answers the interceptor's poison directly). RED->GREEN
(scripts/fast_truth_probe_beta64.py — the fixture arithmetic + the verdict
law sim over chatgpt-shaped shells): RED confirmed on the pristine beta63
tree / GREEN here."""
# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): THE PRESET UNIFICATION — one enum
# off / low / strong / ultra (the owner's (c)). LOW is the old fast tier (same set +
# gates); ULTRA is the FULL list set (the old uBlock level merged in) under the
# beta87 128 KB sheet cap. Every 'fast' needle below reads 'low'; every 'ublock'
# needle reads 'ultra'; the deep page shows the pill's same four rows. The laws
# the pins guard are unchanged — only the ids and the merged tier's row moved.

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


FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
TB = rd("app/src/main/java/com/bolt/browser/util/TunnelBlock.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")

print("A. THE FAST-TRUTH GATE (the 305K-rule catalog leak)")
need('if (!lightStage && presetHeavyWave(sPreset)) {' in FE,
     "the catalog + custom downloaded lists parse only in NON-fast tiers "
     "(under fast ONLY the four built-ins + customRules + site fixes)")
need('THE FAST-TRUTH GATE (the 305K-rule catalog' in FE,
     "the gate's own law is dated in the source (the leak named, the arithmetic proven)")
need('p.filterListOn("antiafk")' in FE and 'p.filterListOn("hzpro")' in FE,
     "the built-in jobs keep reading the EFFECTIVE set (the beta63 derivation — untouched)")
need('if (p.filterListOn("hzpro"))' in FE,
     "the hzpro job keys to the derivation alone (no side gate — untouched)")
need('!lightWarmStarted && !heavyWarmPending' in FE
     and '"easylist".equals(key)) return;' in FE,
     "the beta67 fast light core (dated re-point): the light stage "
     "runs under fast too, ONLY easylist defers to firstPaint")

print("B. THE HONEST WEIGHT LINE (the contradiction class dies)")
need('w.append(" cat=")' in FE and 'w.append(" cd=")' in FE,
     "the weight line prints the catalog (cat=) + custom downloaded (cd=) legs")
need('totR += catR + cdR;' in FE,
     "the weight total sums EVERY parsed source — it can never diverge from the ready line's rules=")
need('LIST_WEIGHTS.entrySet()' in FE,
     "the every-source walk reads the whole weight table (not just WEIGHT_SOURCES)")
need('THE BESIDE SOURCES' in FE and 'if (!"low".equals(preset))' in FE,
     "presetWeightText carries the beside sources per tier (the picker's live weight is the real weight)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# custom row's ride word names the Low tier's boundary ("rides above the
# Low tier") — the Balanced stop no longer exists to name. The LAW (the
# row NAMES the ride state under fast, never a silent cut) is unchanged.
need('rides above the Low tier' in FLA,
     "the catalog + custom rows NAME the ride state under fast (never a silent cut)")
need('keys.remove(cat[0]);' in FLA and 'if (fastTier) continue;' in FLA,
     "Update-all skips catalog + custom refreshes under fast (no multi-MB re-downloads the tier never parses)")

print("C. THE CHATGPT LEGS (the capability-settle + the streaming throttle)")
need('public static String darkCapableJs()' in MH,
     "the capability consult exists (the color-scheme capability + the dark-renderer gate)")
need('darkCapableJs(), cap ->' in BA and 'reason=capable-settle' in BA,
     "the no-cache light path consults the capability before the force (the settle arms)")
need('darkLightSettleArm(view, host,' in BA and 'private void darkLightSettleArm' in BA,
     "the settle arm is the cached-light branch's own machinery, extracted verbatim (one law, one body)")
need('darkInvertNow(view, host);' in BA.split('reason=capable-settle')[1][:1200],
     "an INCAPABLE light page still forces instantly (the beta18 zero-hold law held)")
need('dark native-strip ' in BA,
     "the settle's diag line names the strip path")
need('var pend=[];' in MH and 'cnt.moc++' in MH and 'cnt.mop++' in MH,
     "the walk's late-nodes observer buffers + counts (moc/mop — the coalescing's own ratio)")
need('},500);});' in MH and 'try{if(pend.length&&window.__boltDKrun){' in MH,
     "ONE trailing ~500ms pass + the 12s flush (the trailing pass ALWAYS lands)")
need('var rqT=function(){if(window.__boltTCt)return;' in MH
     and 'function(muts){rqT();}' in MH,
     "the TC arm's body-MO rides the ~400ms trailing gate")
need("window.addEventListener('scroll',sl,true);" in MH,
     "the scroll/resize doors keep the rAF glue (the clone follows motion instantly)")
need('var tm=null;' in FE and 'THE STREAMING THROTTLE (the scriptlet family' in FE,
     "the scriptlet domPass observer takes the same ~500ms trailing debounce")
need('dark mo-coalesce ' in BA,
     "the mo-coalesce diag line (n= passes=) rides the census reader")

print("D. THE TUNNEL FAST-PATH")
need('if (presetFast(c)) {' in TB and 'private static boolean presetFast(Context c)' in TB,
     "install() gates on the tier (fast clears the override — no loopback hop)")
need('public static void syncPreset(Context c)' in TB,
     "the preset-sync entry (fast clears / every other tier installs — idempotent)")
need('TunnelBlock.syncPreset' in FLA,
     "the picker tap syncs the tunnel with the tier switch")
need('TunnelBlock.syncPreset' in BA,
     "the on-warm sweep re-asserts the tier's tunnel state (every load completion)")
need('tunnel fastpath=1' in BA and 'tunnelFastLogged' in BA,
     "the interceptor's direct-block leg names itself (deduped per host per session)")

print("E. THE FROZEN SET (the brief's own guards)")
need('public static boolean presetListOn(String preset, String key)' in FE
     and 'case "fast": return 0;' in FE
     and 'case "balanced": return 32_000;' in FE,
     "the preset derivation table + budget (beta63 — untouched)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# Balanced ROW retired (the owner's order: "FilterLists drop Balanced"); the
# picker keeps Low + uBlock and the pill owns the middle tiers. The LAW
# (the picker surface offers the named presets) rides the two live rows.
need('presetRow(preset, "low", "Low"' in FLA
     and 'presetRow(preset, "balanced", "Balanced"' not in FLA
     and 'presetRow(preset, "ultra", "Ultra"' in FLA,
     "the picker surface: Low + uBlock since beta89 (the balanced row retired)")
need('boolean waive = !media && !visible;' in BA,
     "the beta62 waive belt untouched")
need("LIGHT_WAVE_MAX = 400_000L" in FE
     and "WAVE2_IDLE_MS = 10_000L" in FE and "WAVE2_CAP_MS = 45_000L" in FE,
     "the two-wave warm's laws untouched (non-Fast)")
need('RELOAD_QUIET_MS = 8000L' in FE and "filters coalesce skip=unchanged" in FE,
     "the beta37 coalesce + unchanged-skip untouched")
need('sb.append("preset=").append(p.filterPreset()).append(\';\');' in FE,
     "the preset-aware fingerprint untouched")
need('if (fullParse && !lightStage) lastParsedFp = fp;' in FE,
     "the light stage never records the fingerprint (non-Fast)")
need("darkStripJs()" in MH and "strip-not-clear" in BA.replace("\n", " "),
     "the strip-not-clear law (beta43) untouched — no double-dark")
need("fpsFromSamples" in rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java"),
     "the beta61 speed envelope (the fps derive) untouched")

print("F. THE VERSION PINS + THE PROBE")
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65)")
need('python3 scripts/test_v1485.py || { echo "ERROR: beta64 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1485.py") > REL.find("python3 scripts/test_v1484.py"),
     "release.sh runs this gate AFTER the beta63 gate (rung #156 — "
     "before the single 'mark gates' close)")
pr = os.path.join(ROOT, "scripts", "fast_truth_probe_beta64.py")
need(os.path.exists(pr), "the fast-truth probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                       text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the fast-truth probe is GREEN (the leak arithmetic + the gate + the verdict-law sim "
         "+ the throttle + the fast-path)")

print()
if FAILS:
    print("test_v1485: %d FAILURE(S)" % len(FAILS))
    sys.exit(1)
print("test_v1485: ALL GREEN — the fast-truth round's laws hold")
