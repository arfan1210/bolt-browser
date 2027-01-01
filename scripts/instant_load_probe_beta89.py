#!/usr/bin/env python3
"""instant_load_probe_beta89.py — v1.4.37-beta89 Round 2 (THE BALANCED
RETIREMENT + THE SLIDER FEEL + THE PRESS LINGER + THE SWAP CLEANUP +
THE SPONSORBLOCK REMOVAL)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta88 tree (the head 375c2a53's
code tree: version pins read 235/1.4.37-beta88, the pill still carries
the FIVE stops with the round() tap map, the strength tiers share one
green + Ultra amber, Prefs still derives balanced for fresh installs,
FilterLists still offers the Balanced row, PressFx still lands the
110/160ms instant restore, a cached swap still leaves the pending
preset coalesce to fire its skip=unchanged noise, SponsorBlock.kt still
arms on every YouTube watch page) / GREEN on this tree.

The round (the owner's task book of 2026-12-27, Round 2):
(P0) DROP BALANCED — the 4-stop pill Off/Fast/Strong/Ultra; distinct
     colors Off grey/Fast teal-green/Strong amber-orange/Ultra
     red-magenta (thumb+badge+caption); applyShieldDetent ->
     ["","fast","strong","ultra"][d]; FilterLists drops Balanced;
     legacy filterPreset=="balanced" migrates -> "strong";
     remove/alias BALANCED_SET (keep STRONG 67k/ULTRA 125k).
(P1) SLIDER FEEL — preview/thumb tracks the finger 1:1 continuously;
     commit ONLY on release; a clean TAP commits the tapped segment;
     micro-moves no-op (same stop twice = no change); a firmer detent
     haptic + spring (Motion-scaled). Keep stay-open.
(P2) PRESS FEEDBACK — the pressed state clearly visible + lingers
     briefly AFTER finger lift (longer/clearer than 110/160ms); click
     + long-press unbroken.
(P3) SWAP CLEANUP — when tryPresetSwap succeeds, no coalesce/reload
     debounce is scheduled (the pending preset-reason reload dies; no
     `filters coalesce pending`/`reload debounced skip=unchanged`
     noise, no stray parse on cached swaps).
(P4) REMOVE SPONSORBLOCK COMPLETELY — the segment fetch (`sponsor sb`
     path), the forced-skip logic, SponsorBlock.kt, its arms and its
     disclosure are gone; YouTube segments play normally, seeking back
     plays."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def absent(p):
    fp = os.path.join(TREE, p)
    return not os.path.exists(fp)


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
GRADLE = rd("app/build.gradle")
TPI = rd("THIRDPARTY.md")

print("== 0. the beta89 stamp ==")
need("versionCode 236" in GRADLE and '"1.4.37-beta89"' in GRADLE,
     "0 the beta89 stamp (236 / 1.4.37-beta89)")

print("== 1. P0 THE 4-STOP PILL (drop balanced; distinct colors; the migration) ==")
need('val NAMES = arrayOf("Off", "Fast", "Strong", "Ultra")' in SLC
     and "Balanced" not in SLC.split("val NAMES")[1].split("companion")[0][:120],
     "1a the pill's four stops: Off/Fast/Strong/Ultra (the balanced stop retired)")
need(SLC.count("/ 4f") >= 2 and "Math.min(3," in SLC,
     "1b the board is 4 segments wide (the geometry + the clamps)")
need('prefs.setFilterPreset(new String[]{"", "fast", "strong", "ultra"}[d]);' in BA,
     "1c the commit mapping is the owner's own [\"\",\"fast\",\"strong\",\"ultra\"][d]")
need('if ("fast".equals(p)) return 1;\n        if ("strong".equals(p)) return 2;\n'
     '        if ("ultra".equals(p)) return 3;' in BA
     and '"custom".equals(p)) return 2;' in BA,
     "1d detentOfPreset: the 4-stop map (custom + unknown -> the strong slot)")
need("0xFF34D399" in SLC and "0xFFF59E0B" in SLC and "0xFFE11D48" in SLC
     and "0xFF323741" in SLC,
     "1e the distinct thumb colors: grey / teal-green / amber-orange / red-magenta")
pill_arms = SLC.split("fun pillFill")[1].split("fun pillText")[0]
need(pill_arms.count("->") >= 3 and "else -> 0xFFE11D48" in pill_arms,
     "1f every stop carries its OWN pillFill arm (no shared strength green)")
need('"Balanced ad & tracker blocking"' not in BA
     and '"Full filter lists \\u00B7 strong protection"' in BA,
     "1g the caption table rides the 4 stops (the Balanced line retired)")
need('presetRow(preset, "balanced", "Balanced"' not in FLA
     and 'presetRow(preset, "fast", "Low"' in FLA
     and 'presetRow(preset, "ublock", "uBlock"' in FLA,
     "1h FilterLists drops the Balanced row (Low + uBlock stay)")
need('if ("balanced".equals(v)) {' in PR
     and 'set("filterPreset", "strong");' in PR
     and 'return "strong";' in PR,
     "1i the legacy migration: stored balanced -> strong, written on the read")
mig = PR.split("public String filterPreset()")[1][:1400]
need('v = "strong";' in mig and '"balanced" : "strong"' not in mig
     and 'v = "balanced";' not in mig
     and 'return "strong";' in mig,
     "1j every derivation branch lands on strong (fresh + profile + files + fallback)")
need('private static volatile String sPreset = "strong";' in FE,
     "1k the engine's pre-parse default reads strong (the retired tier's gates never ride a cold start)")
need('String[] BALANCED_SET = {' in FE
     and 'case "balanced":' in FE and 'in(BALANCED_SET, key);' in FE
     and 'LEGACY ALIAS' in FE.split("public static final String[] BALANCED_SET")[0][-1400:],
     "1l BALANCED_SET stays as the named LEGACY ALIAS (the remove/alias choice; the set is the honest backstop)")
need('case "balanced": return 32_000;' in FE,
     "1m the budget's legacy-alias case survives (the era pins ride it)")
need('"balanced".equals(prefs.filterPreset())' not in FLA,
     "1n the picker's bounded-tier detector drops the dead balanced arm")
need('final String up = "fast".equals(preset) ? "strong"\n'
     '                        : "strong".equals(preset) ? "ultra" : "strong";' in FE,
     "1o the precompile spare ladder rides the 4-stop pill (fast->strong->ultra; ultra compiles below)")
need('"ublock".equals(p.filterPreset())\n'
     '                            || "ultra".equals(p.filterPreset()))' not in FE,
     "1p the fetch-body ultra catalog leg is gone (the beta88 residue named + fixed)")

print("== 2. P1 THE SLIDER FEEL (1:1 follow; commit on release; clean tap) ==")
need("private fun fingerPos(x: Float): Float {" in SLC
     and "((x - pad) / segW - 0.5f).coerceIn(0f, 3f)" in SLC,
     "2a the thumb tracks the finger 1:1 continuously (pillPos = the finger, clamped)")
need("if (tracking) dragFrame(e.x)" in SLC
     and "dragFrame" in SLC and "Math.round(pillPos)" in SLC,
     "2b the drag frame: the finger owns the position; the NEAREST detent drives the labels")
need("private fun detentAt(x: Float): Int {" in SLC
     and "Math.floor(((x - pad) / segW).toDouble()).toInt()" in SLC,
     "2c the clean-TAP map: the segment UNDER the finger (floor — never the next stop's half)")
need("private fun springTo(n: Int) {" in SLC
     and "OvershootInterpolator(1.6f)" in SLC
     and "Motion.ms(context, 220L)" in SLC,
     "2d the release snap SPRINGS (Motion-scaled; the Off tier snaps flat)")
need("performClick()" in SLC.split("MotionEvent.ACTION_UP")[1].split("ACTION_CANCEL")[0]
     and "selectCb?.onSelect(level)" in SLC,
     "2e commit rides the release ONLY (the UP path -> the ONE commit door)")
need("if (level != committed) {" in SLC
     and "same stop twice" in SLC,
     "2f the micro-move no-op: committing the committed stop does nothing")
need("HapticFeedbackConstants.KEYBOARD_TAP" in SLC
     and "HapticFeedbackConstants.CLOCK_TICK" not in SLC,
     "2g the FIRMER detent haptic: KEYBOARD_TAP (a weight above the old CLOCK_TICK)")
need("Motion.ms(context, 180L)" in SLC and "DecelerateInterpolator()" in SLC,
     "2h the Motion law + the programmatic move keep their pinned shapes")
need("setLevel(committed, true)" in SLC,
     "2i CANCEL restores the committed detent (nothing commits on a cancel)")

print("== 3. P2 THE PRESS LINGER (clearly visible + lingers after lift) ==")
need("Motion.ms(view.context, 150L)" in PFX
     and "scaleX(0.90f).scaleY(0.90f)" in PFX and "alpha(0.60f)" in PFX,
     "3a the pressed state: scale 0.90 + alpha 0.60 over 150ms (clearly visible)")
need("Motion.ms(view.context, 170L)" in PFX
     and "view.postDelayed(springBack, hold)" in PFX,
     "3b the LINGER: the pressed state holds 170ms AFTER the finger lifts")
need("Motion.ms(view.context, 260L)" in PFX
     and "OvershootInterpolator(1.35f)" in PFX,
     "3c the restore springs home over 260ms (the house overshoot law)")
need("lingers.remove(view)" in PFX.split("ACTION_DOWN")[1].split("ACTION_UP")[0]
     and "view.removeCallbacks(pend)" in PFX,
     "3d a fresh DOWN cancels the pending linger (rapid taps never stack restores)")
need("false   // OBSERVE ONLY" in PFX,
     "3e the observer still returns FALSE (click + long-press unbroken)")
need("lingerThenSpring()" in SLC and "Motion.ms(context, 150L)" in SLC
     and "cancelLinger()" in SLC,
     "3f the pill's own pressed state lingers too (grow at DOWN, delayed spring home)")

print("== 4. P3 THE SWAP CLEANUP (no coalesce noise on cached swaps) ==")
need('if (reloadPending && "preset".equals(reloadReason)) {' in FE
     and "reloadH.removeCallbacks(reloadRun)" in FE,
     "4a a successful swap CANCELS the pending preset-reason reload (the swap IS the apply)")
need('"filters coalesce cancelled by swap"' in FE,
     "4b the cancellation's own diag line (the proof instrument)")
need("FilterEngine.tryPresetSwap(this);" in BA
     and "if (!swapped) {" in BA.split("protected void applyShieldDetent")[1][:2600],
     "4c the pill's commit door keeps the miss-only requestReload shape")
need('try { swapped = FilterEngine.tryPresetSwap(this); }' in FLA
     and "if (!swapped) {" in FLA,
     "4d the picker's commit door: the same law")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE
     and '"filters coalesce skip=unchanged gen="' in FE,
     "4e the miss path keeps the beta86/beta87 debounce laws byte-identical")

print("== 5. P4 SPONSORBLOCK REMOVED END-TO-END (no auto-skip) ==")
need(absent("app/src/main/java/com/bolt/browser/util/SponsorBlock.kt"),
     "5a SponsorBlock.kt is DELETED")
need("SponsorBlock.arm" not in BA and "util.SponsorBlock" not in BA
     and "__boltSb" not in BA,
     "5b both BrowserActivity arms are gone (the load door + the SPA re-arm; only the dated retirement comments name it)")
need("sponsor.ajay.app" not in FE and "skipSegments" not in FE
     and "sponsor" not in FLA,
     "5c no segment fetch, no forced-skip path, no sponsor arm anywhere else")
import glob
code_residue = []
for p in glob.glob(os.path.join(TREE, "app/src/main/java/**/*.*"), recursive=True):
    try:
        lines = open(p, encoding="utf8", errors="replace").read().split("\n")
    except Exception:
        continue
    # only CODE lines count (a dated retirement comment is the paper trail,
    # not a reference): strip //, *, /*, */ comment lines
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("//") or s.startswith("*") \
                or s.startswith("/*") or s.startswith("*/"):
            continue
        if ("SponsorBlock" in s or "__boltSb" in s or "sponsor sb" in s
                or "skipSegments" in s or "sponsor.ajay.app" in s):
            code_residue.append(os.path.basename(p) + ":" + s[:60])
need(not code_residue, "5d zero CODE references to the feature (comments are the paper trail): %s"
     % (code_residue or "clean"))
need("## SponsorBlock API" not in TPI and "sponsor.ajay.app" not in TPI,
     "5e the third-party disclosure section is gone (Bolt talks to no sponsor API)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("instant_load_probe_beta89: GREEN (the 4-stop pill + the 1:1 feel + the press linger + the swap cleanup + the SponsorBlock removal)")
