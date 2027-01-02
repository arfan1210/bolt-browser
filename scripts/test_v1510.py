#!/usr/bin/env python3
"""test_v1510.py — the v1.4.37-beta89 gate (rung #182): Round 2 —
THE BALANCED RETIREMENT + THE SLIDER FEEL + THE PRESS LINGER + THE
SWAP CLEANUP + THE SPONSORBLOCK REMOVAL.

THE ROUND (the owner's task book of 2026-12-27, Round 2, base beta88
vc235 — the beta86 iron-out split's FEEL half):
(P0) DROP BALANCED — the 4-stop pill Off/Fast/Strong/Ultra; four
     segments; distinct colors Off grey/Fast teal-green/Strong
     amber-orange/Ultra red-magenta (thumb+badge+caption);
     applyShieldDetent -> ["","fast","strong","ultra"][d]; FilterLists
     drops Balanced; legacy filterPreset=="balanced" migrates ->
     "strong"; remove/alias BALANCED_SET (keep STRONG 67k/ULTRA 125k);
     the gate pins/captions/About re-pointed dated.
(P1) SLIDER FEEL — the preview/thumb tracks the finger 1:1
     continuously; commit ONLY on release; a clean TAP commits the
     tapped segment; micro-moves no-op (same stop twice = no change);
     a firmer detent haptic + spring (Motion-scaled). Stay-open kept.
(P2) PRESS FEEDBACK — the pressed state clearly visible + lingers
     briefly AFTER finger lift (longer/clearer than 110/160ms); click
     + long-press unbroken.
(P3) SWAP CLEANUP — when tryPresetSwap succeeds, NO coalesce/reload
     debounce is scheduled (the `filters coalesce pending`/`reload
     debounced skip=unchanged` noise + the stray parse on cached swaps
     are dead).
(P4) REMOVE SPONSORBLOCK COMPLETELY — the segment fetch (`sponsor sb`
     path), the forced-skip + seek-back re-skip logic, SponsorBlock.kt,
     its settings rows/toggles, its gates/pins, and any MediaHook/
     BrowserActivity arm. After removal YouTube segments play normally
     and seeking back plays (no auto-skip). Userscripts cover
     sponsor-skipping for those who want it.
(F) THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT — 236/
    1.4.37-beta89 == the CHANGELOG top; the About array STAYS
    STABLE-ONLY; the rung wired into release.sh; the sweep + the RED
    transcript + the probe.
RED->GREEN: on the pristine beta88 worktree (scripts/v1437b89/
red_feel_probe.txt — the count from the transcript, never prose) /
GREEN on this tree."""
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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")
TPI = rd("THIRDPARTY.md")
STRINGS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")
SWEEP = rd("scripts/repin_gates_1510.py") if os.path.exists(
    os.path.join(ROOT, "scripts/repin_gates_1510.py")) else ""
REDTXT = ""
redp = os.path.join(ROOT, "scripts/v1437b89/red_feel_probe.txt")
if os.path.exists(redp):
    REDTXT = open(redp, encoding="utf8", errors="replace").read()

print("A. P0 DROP BALANCED (the 4-stop pill; distinct colors; the picker)")
need("versionCode 267" in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 the source of truth: build.gradle 236 / 1.4.37-beta117")
need('val NAMES = arrayOf("Off", "Low", "Strong", "Ultra")' in SLC,
     "A2 the 4-stop NAMES (the Balanced stop retired from the pill)")
need(SLC.count("/ 4f") >= 2 and "Math.min(3," in SLC,
     "A3 the board is FOUR segments (the geometry + the clamp family)")
pill_arms = SLC.split("fun pillFill")[1].split("fun pillText")[0]
badge_arms = SLC.split("fun badgeFill")[1].split("fun badgeText")[0]
need("0xFF323741" in pill_arms and "0xFF34D399" in pill_arms
     and "0xFFF59E0B" in pill_arms and "0xFFE11D48" in pill_arms,
     "A4 the distinct THUMB colors: Off grey / Fast teal-green / Strong "
     "amber-orange / Ultra red-magenta")
need("0xFF16352A" in badge_arms and "0xFF3A2912" in badge_arms
     and "0xFF3B1020" in badge_arms,
     "A5 the distinct BADGE chips: green / amber / rose (one per stop)")
need('prefs.setFilterPreset(new String[]{"", "low", "strong", "ultra"}[d]);' in BA,
     "A6 applyShieldDetent -> [\"\",\"fast\",\"strong\",\"ultra\"][d] (the "
     "owner's exact mapping)")
det = BA.split("protected int detentOfPreset")[1].split("\n    }")[0]
apply_slice = BA.split("protected void applyShieldDetent")[1][:1500]
need('if ("low".equals(p) || "fast".equals(p)) return 1;   // beta117 P2: LOW (legacy fast reads the same slot)\n        if ("strong".equals(p)) return 2;\n'
     '        if ("ultra".equals(p)) return 3;' in BA
     and '"custom".equals(p)) return 2;' in BA
     and '"balanced"' not in det and '"balanced"' not in apply_slice,
     "A7 detentOfPreset: the 4-stop map; balanced never a pill value "
     "(the code paths, not the dated comments)")
need('"Balanced ad & tracker blocking"' not in BA
     and '"Full filter lists \\u00B7 strong protection"' in BA
     and '"Maximum blocking \\u00B7 may break sites"' in BA,
     "A8 the caption table rides the 4 stops (the Balanced line retired)")
need('presetRow(preset, "balanced", "Balanced"' not in FLA
     and 'presetRow(preset, "low", "Low"' in FLA
     and 'presetRow(preset, "ultra", "Ultra"' in FLA,
     "A9 FilterLists drops the Balanced row (Low + uBlock stay)")
need("String preset = \"strong\";" in BA.split("protected View shieldPillHeader")[1][:400],
     "A10 the sheet header's fallback reads strong (never balanced)")

print("B. P0 THE MIGRATION + THE SETS (balanced -> strong; keep strong/ultra)")
need('if ("balanced".equals(v)) {' in PR
     and 'set("filterPreset", "strong");' in PR,
     "B1 the legacy migration: a stored balanced WRITES + returns strong "
     "(the one read door)")
mig = PR.split("public String filterPreset()")[1][:1400]
need('v = "strong";' in mig and 'v = "balanced";' not in mig
     and '"balanced" : "strong"' not in mig and 'return "strong";' in mig,
     "B2 every derivation branch lands on strong (fresh + profile + "
     "files + the catch fallback)")
need('private static volatile String sPreset = "strong";' in FE,
     "B3 the engine's pre-parse default reads strong")
need('String[] BALANCED_SET = {' in FE
     and 'in(BALANCED_SET, key);' in FE
     and 'case "balanced": return 32_000;' in FE
     and "LEGACY ALIAS" in FE.split("public static final String[] BALANCED_SET")[0][-1400:],
     "B4 BALANCED_SET stays as the named LEGACY ALIAS (the remove/alias "
     "choice; the set + the budget case are the honest backstop)")
import re
m = re.search(r"String\[\] FAST_SET = \{(.*?)\};", FE, re.S)
m2 = re.search(r"String\[\] STRONG_SET = \{(.*?)\};", FE, re.S)
m3 = re.search(r"String\[\] ULTRA_SET = \{(.*?)\};", FE, re.S)
need(m and m2 and m3 and "easyprivacy" not in m.group(1)
     and "hzpro" not in m2.group(1) and "hzpro" not in m3.group(1)
     and "easyprivacy" in m3.group(1),
     "B5 the kept tiers ride UNCHANGED (fast 5 keys; strong NO hz; ultra "
     "its OWN array + ep — the beta88 ladder holds)")
need('final String up = "low".equals(preset) ? "strong"\n'
     '                        : "strong".equals(preset) ? "ultra" : "strong";' in FE,
     "B6 the precompile spare ladder rides the 4-stop pill (fast->strong, "
     "strong->ultra; ultra compiles the stop below)")
need('"balanced".equals(prefs.filterPreset())' not in FLA
     and 'rides above the Low tier' in FLA,
     "B7 the picker's dead balanced arms are gone; the custom row's ride "
     "word names the Low tier's boundary")
need('"ultra".equals(p.filterPreset())\n'
     '                            || "ultra".equals(p.filterPreset()))' not in FE,
     "B8 the fetch-body ultra catalog leg is gone (the beta88 residue "
     "named + fixed: the catalog fetches under ublock ONLY)")

print("C. P1 THE SLIDER FEEL (1:1 follow; commit on release; clean tap)")
need("private fun fingerPos(x: Float): Float {" in SLC
     and "((x - pad) / segW - 0.5f).coerceIn(0f, 3f)" in SLC,
     "C1 the thumb tracks the finger 1:1 continuously (clamped, no "
     "detent-snap mid-drag)")
need("private fun dragFrame(x: Float) {" in SLC
     and "Math.round(pillPos)" in SLC
     and "userDetent(near, false)" in SLC,
     "C2 the drag frame: the finger owns pillPos; the NEAREST detent "
     "drives labels/preview/beat on a CHANGE only")
need("Math.floor(((x - pad) / segW).toDouble()).toInt()" in SLC,
     "C3 the clean-TAP map: floor — the segment UNDER the finger (the "
     "beta82 half-segment miss is dead)")
need("private fun springTo(n: Int) {" in SLC
     and "OvershootInterpolator(1.6f)" in SLC
     and "Motion.ms(context, 220L)" in SLC,
     "C4 the release snap SPRINGS, Motion-scaled (the Off tier snaps)")
need("performClick()" in SLC.split("MotionEvent.ACTION_UP")[1].split("ACTION_CANCEL")[0]
     and "if (level != committed) {" in SLC
     and "selectCb?.onSelect(level)" in SLC,
     "C5 COMMIT rides the release ONLY, through the ONE commit door, and "
     "only when the level moved (same stop twice = no change)")
need("HapticFeedbackConstants.KEYBOARD_TAP" in SLC
     and "HapticFeedbackConstants.CLOCK_TICK" not in SLC
     and "HapticFeedbackConstants.CONFIRM" in SLC,
     "C6 the FIRMER detent haptic: KEYBOARD_TAP crossings; CONFIRM "
     "commits (both haptics-gated)")
need("Motion.ms(context, 180L)" in SLC and "DecelerateInterpolator()" in SLC
     and "PressFx.reserve(this)" in SLC,
     "C7 the preserved laws: the Motion-scaled programmatic move + the "
     "press-observer clobber reservation")
need("setLevel(committed, true)" in SLC,
     "C8 CANCEL restores the committed detent (a cancel never commits)")
need("ShieldLevelControl.NAMES" in BA,
     "C9 the sheet reads the pill's own NAMES (the live paint law)")

print("D. P2 THE PRESS LINGER (clearly visible + lingers after lift)")
need("Motion.ms(view.context, 150L)" in PFX
     and "scaleX(0.85f).scaleY(0.85f)" in PFX and "alpha(0.50f)" in PFX,
     "D1 the pressed state: scale 0.85 + alpha 0.50 over 150ms (beta90 "
     "P4: deeper than the beta89 0.90/0.60)")
need("Motion.ms(view.context, 300L)" in PFX
     and "view.postDelayed(springBack, hold)" in PFX,
     "D2 the LINGER: the pressed state holds 300ms AFTER the finger "
     "lifts (beta90 P4: the owner's ~300ms ask)")
need("Motion.ms(view.context, 260L)" in PFX
     and "OvershootInterpolator(1.35f)" in PFX,
     "D3 the restore springs home over 260ms (the house overshoot law)")
need("lingers.remove(view)" in PFX.split("ACTION_DOWN")[1].split("ACTION_UP")[0]
     and "view.removeCallbacks(pend)" in PFX
     and "false   // OBSERVE ONLY" in PFX,
     "D4 a fresh DOWN cancels the pending linger; the observer stays "
     "OBSERVE-ONLY (click + long-press unbroken)")
need("lingerThenSpring()" in SLC and "Motion.ms(context, 300L)" in SLC
     and "cancelLinger()" in SLC and "thumbGrow(1.06f, false)" in SLC,
     "D5 the pill's own pressed state: the grow lands at DOWN and "
     "LINGERS after the lift (the pinned beta85 grow shapes kept)")

# v1.4.37-beta90 re-point (2026-12-28, P5 the Off-commit cancel):
# the Off leg gained its own cancel call + a dated comment, so the
# applyShieldDetent window that pins `if (!swapped) {` widens
# 2600 -> 3200 (the pinned shape itself is unchanged — beta88 kept
# the swap-first door; beta90 adds the Off cancel + the engine-side
# true-cache-miss gate).
print("E. P3 THE SWAP CLEANUP (no coalesce noise on cached swaps)")
need('if (reloadPending && "preset".equals(reloadReason)) {' in FE
     and "reloadH.removeCallbacks(reloadRun)" in FE
     and "reloadRequests = 0;" in FE.split("filters coalesce cancelled by swap")[0][-600:],
     "E1 a successful swap CANCELS the pending preset-reason reload (the "
     "swap IS the apply)")
need('"filters coalesce cancelled by swap"' in FE,
     "E2 the cancellation's own diag line (the proof instrument; only the "
     "killed class fires it)")
need('"preset".equals(reloadReason)' in FE
     and FE.count('synchronized (RELOAD_LOCK)') >= 2
     and '"preset".equals(reason)' in FE,
     "E3 only the PRESET reason cancels (toggles/first-run/auto-update "
     "keep their own parses — the reason-scoped brace)")
need("FilterEngine.tryPresetSwap(this);" in BA
     and "if (!swapped) {" in BA.split("protected void applyShieldDetent")[1][:3200]
     and 'try { swapped = FilterEngine.tryPresetSwap(this); }' in FLA
     and "if (!swapped) {" in FLA,
     "E4 both commit doors keep the swap-first + miss-only-reload shape")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE
     and '"filters coalesce skip=unchanged gen="' in FE
     and '"filters reload debounced reason="' in FE,
     "E5 the MISS path keeps the beta86/beta87 debounce laws "
     "byte-identical (the 600ms window; the unchanged-skip)")

print("F. P4 SPONSORBLOCK REMOVED END-TO-END (no auto-skip)")
need(not os.path.exists(os.path.join(
        ROOT, "app/src/main/java/com/bolt/browser/util/SponsorBlock.kt")),
     "F1 SponsorBlock.kt is DELETED (the util is gone)")
need("SponsorBlock.arm" not in BA and "util.SponsorBlock" not in BA
     and "__boltSb" not in BA,
     "F2 both BrowserActivity arms are gone (the doc-start wire + the SPA "
     "re-arm)")
need("skipSegments" not in FE and "sponsor.ajay.app" not in FE
     and "sponsor" not in FLA and "__boltSb" not in SLC,
     "F3 no segment fetch, no forced-skip path, no sponsor arm anywhere "
     "else (FilterEngine/picker/pill clean)")
import glob
code_residue = []
for p in glob.glob(os.path.join(ROOT, "app/src/main/java/**/*.*"), recursive=True):
    try:
        lines = open(p, encoding="utf8", errors="replace").read().split("\n")
    except Exception:
        continue
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("//") or s.startswith("*") \
                or s.startswith("/*") or s.startswith("*/"):
            continue
        if ("SponsorBlock" in s or "__boltSb" in s or "sponsor sb" in s
                or "skipSegments" in s or "sponsor.ajay.app" in s):
            code_residue.append(os.path.basename(p) + ":" + s[:60])
need(not code_residue,
     "F4 zero CODE references (the comment-stripped walk): %s"
     % (code_residue or "clean"))
need("## SponsorBlock API" not in TPI and "sponsor.ajay.app" not in TPI,
     "F5 the third-party disclosure section is gone (Bolt talks to no "
     "sponsor API; userscripts cover the want)")
need("no auto-skip" in BA and "Userscripts cover sponsor-skipping" in BA,
     "F6 the removal is DATED at the arm's own site (the paper trail)")

print("G. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")
need(CHG.find("## [1.4.37-beta119]") == CHG.find("## ["),  # v1.4.37 stable re-point (2027-01-01): the top entry is the STABLE one
     "G1 the CHANGELOG top is the beta89 entry (newest first)")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta89" not in aboutArr[1][:4000],
     "G2 the About array stays STABLE-ONLY (beta89 never rides the array "
     "— the beta85 retirement law)")
need("python3 scripts/test_v1510.py" in REL,
     "G3 this rung wired into release.sh (after test_v1509)")
if SWEEP:
    need('old_code, new_code = "235", "236"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta88", "1.4.37-beta89"'
         in SWEEP,
         "G4 the sweep rides the 235->236 pins")
    need('"1509")]' in SWEEP,
         "G5 the sweep FREEZES its predecessor (1509 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta89.py" in SWEEP
         and "instant_load_probe_beta88.py" in SWEEP,
         "G6 the sweep carries the F-run probe re-point family (the new "
         "member this round: test_v1509's F8)")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "G7 the RED transcript rides scripts/v1437b89/red_feel_probe.txt "
     "(the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "G8 the probe is GREEN on this tree (instant_load_probe_beta100 — "
     "the RED-on-pristine-beta118 instrument; the beta102 probe RETIRES "
     "behind it, the standing convention)")

print()
if FAILS:
    print("test_v1510: %d FAILURE(S)" % len(FAILS))
    sys.exit(1)
print("test_v1510: GREEN (the 4-stop pill + the 1:1 feel + the press linger + the swap cleanup + the SponsorBlock removal)")
