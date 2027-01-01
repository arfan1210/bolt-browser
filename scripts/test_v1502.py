#!/usr/bin/env python3
"""test_v1502.py — the v1.4.37-beta81 gate (THE CI CUTOVER + THE
QUICK-SETTINGS SHIELD SLIDER; rung #174, counted from the run_gates
extraction — 173 live before this round).

THE ROUND: (1) the CI cutover went LIVE — the ci-test1 proving run (full
sign+publish path on a throwaway tag) flushed two runner-image corpses and
the workflow now builds+signs+publishes every v* tag; this beta81 is the
first GitHub-built release. (2) The binary master switch in the
quick-settings shield sheet is REPLACED by a discrete 5-stop slider
(Off / Fast / Balanced / Strong / Ultra — the owner's pick over cards)
with the level name above, the escalating tint, the snap + the haptic +
the contentDescription, the LIVE preset apply through the picker's own
channel; the per-site "This site" row is retired from the shield sheet
ONLY (the top-left site menu keeps every per-site escape).

THIS RUNG PINS:
A. THE SLIDER ARRIVAL — the 5 stops, the snap, the level-name-on-top,
   the escalating tint, the haptic, the contentDescription, the initial
   position (adblock off -> 0; else the preset's detent; custom rides the
   strong slot with the honest label).
B. THE LIVE APPLY — Off = the master off + the tunnel clear (the beta24
   master law byte-identical); a tier = master on + the preset write +
   the picker's own channel (syncPreset + fetchMissingAsync +
   requestReload("preset")); the master-crossing reload-once law.
C. THE THIS-SITE RETIREMENT — gone from the shield sheet; showSiteSettings
   intact (every per-site escape preserved).
D. THE PRESERVATION LIST — the ten beta69-80 laws, none reverted.
E. THE VERSION PINS + THE WIRING — 228 / 1.4.37-beta117, the About slide,
   the rung wiring, the sweep, the RED transcript + the probe GREEN.
F. THE CI CUTOVER — the workflow file + its byte-identity + the two
   runner-path corpse fixes (no setup-android; the resolved sdkmanager).

RED->GREEN: on the pristine beta80 worktree (the head f323bff9 before the
feature commits) this rung's pins FAIL (no slider, the switchRow + the
this-site row still ride the sheet, the pins 227/beta80) — the transcript
rides scripts/v1437b81/red_shield_slider_probe.txt (the count from the
transcript, never prose). GREEN here."""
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
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
TB = rd("app/src/main/java/com/bolt/browser/util/TunnelBlock.java")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")
WF = rd(".github/workflows/release.yml")
SWEEP = rd("scripts/repin_gates_1502.py") if os.path.exists(
    os.path.join(ROOT, "scripts/repin_gates_1502.py")) else ""
REDTXT = rd("scripts/v1437b81/red_shield_slider_probe.txt") if os.path.exists(
    os.path.join(ROOT, "scripts/v1437b81/red_shield_slider_probe.txt")) else ""

print("A. THE PILL ARRIVAL (beta82 re-point 2026-12-26: the slider became ShieldLevelControl)")
KT = open(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt"), encoding="utf8", errors="replace").read() if os.path.exists(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")) else ""
need("protected View shieldPillHeader(long all, String saved)" in BA
     and 'showSheetMenu("Shield", shieldPillHeader(all, saved), null, rows);' in BA
     and "shieldSliderHeader" not in BA,
     "the sheet-header slot carries the SEGMENTED PILL (the beta81 slider's final shape — the SeekBar + the floating level label are GONE)")
need("class ShieldLevelControl(" in KT and "package com.bolt.browser.util" in KT,
     "ShieldLevelControl.kt rides util (programmatic — never Compose, never menu XML)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# pill is the 4-stop control (Off/Fast/Strong/Ultra) and the commit mapping
# is the owner's own ["","fast","strong","ultra"][d]; a stored legacy
# "balanced" migrates -> strong at the Prefs read door. The LAW (the stops
# ARE the presets; the commit writes the one pref) is unchanged.
need('val NAMES = arrayOf("Off", "Low", "Strong", "Ultra")' in KT
     and 'prefs.setFilterPreset(new String[]{"", "low", "strong", "ultra"}[d]);' in BA,
     "the stops ARE Bolt's own presets (0..3 since beta89 — the balanced stop retired)")
# v1.4.37-beta89 re-point (2026-12-27, P1 the slider feel): the drag
# tracks the finger 1:1 (fingerPos), the TAP reads the segment under the
# finger (floor — the old round() read a label's right half as the NEXT
# stop), and the RELEASE snaps to the nearest stop (round of pillPos).
need("((x - pad) / segW - 0.5f).coerceIn(0f, 3f)" in KT
     and "Math.floor(((x - pad) / segW).toDouble()).toInt()" in KT
     and "Math.round(pillPos)" in KT,
     "THE 1:1 drag + the clean floor-tap + the round-of-pillPos release (beta89 P1)")
need("Motion.ms(context, 180L)" in KT and "DecelerateInterpolator()" in KT,
     "the 180ms decelerate pill anim SCALED by the Motion pref (the Off tier snaps)")
# v1.4.37-beta89 re-point (2026-12-27, P1): the crossing haptic is
# FIRMER — KEYBOARD_TAP, a weight above the old CLOCK_TICK (the commit
# keeps CONFIRM); still gated on the haptics pref.
need("if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP)" in KT
     and "prefs.haptics(), start);" in BA,
     "the FIRMER KEYBOARD_TAP haptic per detent crossing, GATED on the haptics pref (beta89 P1)")
need('contentDescription = "Block strength " + NAMES' in KT,
     "the contentDescription announces the level (the a11y law, kept)")
need("0xFF111316.toInt()" in KT and "0xFFF1F3F6.toInt()" in KT
      and "0xFF34D399.toInt()" in KT and "0xFFF59E0B.toInt()" in KT,
     "THE THEME-AWARE PALETTE: the dark set the spec drew + the light equivalents (beta82)")
need(BA.count("applyShieldDetent(d);") == 1
     and BA.find("applyShieldDetent(d);") > BA.find("pill.setSelectListener(d -> {"),
     "THE COMMIT-ONLY LAW (beta82): the preset callback fires on release/tap — never a drag frame")
need("final boolean masterAtOpen = prefs.adblockEnabled();" in BA
     and "final int start = masterAtOpen ? detentOfPreset(preset) : 0;" in BA
     and 'if ("custom".equals(p)) return 2;' in BA  # v1.4.37-beta89 re-point (2026-12-27, P0): the 4-stop map — custom rides the strong slot (detent 2)
     and '"Custom" : names[d]' in BA,
     "THE INITIAL POSITION: adblock off -> 0; else preset -> 1..3; custom "
     "rides the strong slot with the honest Custom label")
need("blocked all time" in BA.split("protected View shieldPillHeader")[1][:3400]
     and "saved (estimate)" in BA.split("protected View shieldPillHeader")[1][:3400],
     "the all-time counter + the saved estimate still ride the sheet (the "
     "beta19 counter law, under the pill now)")

print("B. THE LIVE APPLY (the picker's own channel, live)")
need("prefs.setAdblock(false);" in BA.split("protected void applyShieldDetent")[1][:900]   # v1.4.37-beta90 re-point (2026-12-28, P5): the Off leg gained its cancel call + a dated comment — the window widens 400->900; the beta24 master law itself unchanged
     and "com.bolt.browser.util.TunnelBlock.apply(this);" in BA.split("protected void applyShieldDetent")[1][:900],
     "Off: the master off + the tunnel clear (the beta24 P1 master law)")
# v1.4.37-beta89 re-point (2026-12-27, P0): the 4-stop mapping (see above)
need('prefs.setFilterPreset(new String[]{"", "low", "strong", "ultra"}[d]);' in BA
     and "com.bolt.browser.util.TunnelBlock.syncPreset(this);" in BA
     and "com.bolt.browser.adblock.FilterEngine.fetchMissingAsync(this);" in BA
     and 'com.bolt.browser.adblock.FilterEngine.requestReload(this, "preset");' in BA,
     "a tier: master on + the preset write + syncPreset + fetchMissingAsync "
     "+ the debounced requestReload (the FilterLists picker's own channel)")
need("public void setFilterPreset(String v) { set(\"filterPreset\", v); }" in PR,
     "the persistence: setFilterPreset IS the pref write (the prefs live on)")
need("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLiveKeepSheet();" in BA,  # v1.4.37-beta85 re-point (2026-12-27): THE STAY-OPEN LAW — the level commit never closes the sheet (the beta8 menuAction auto-close exempts it)
     "the master-crossing reload law: reload ONCE on release (a pure tier "
     "slide re-arms via requestReload — the picker's behavior)")

print("C. THE THIS-SITE RETIREMENT (the shield sheet only)")
sh = BA.split("protected void showShieldSettings()")[1].split(
    "protected View shieldSliderHeader")[0]
need("row(R.drawable.ic_globe" not in sh and "this::showSiteSettings" not in sh,
     "the per-site This-site row is GONE from the quick-settings shield")
need("switchRow(R.drawable.ic_shieldoff" not in sh,
     "the binary master switch no longer rides the shield sheet")
need("protected void showSiteSettings()" in BA
     and '"Custom filters"' in BA.split("protected void showSiteSettings()")[1][:2200]
     and '"Site boost"' in BA.split("protected void showSiteSettings()")[1][:2200],
     "the site menu INTACT: every per-site escape survives (Custom filters, "
     "Site boost, the per-site toggles)")

print("D. THE PRESERVATION LIST (the ten beta69-80 laws — none reverted)")
need("Dark engine" in AP and "darkEngineE2" in AP,
     "1. the Native/Classic dark-engine choice (Appearance)")
need(AP.count("diagInstrument") >= 2 and PR.count("diagInstrument") >= 1
     and 'public boolean diagInstrument() { return b("diagInstrument", false); }' in PR,
     "2. the Field diagnostics toggle, default FALSE (the diet)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "3. the E2 native dark DEFAULT verdict-gated (true)")
need("THE COMPLETED-BAR GUARD" in BA and BA.count("uxBarAt != 0L") >= 2,
     "4. the completed-bar guard (both bar show sites)")
need("public boolean fastAllow" in FE and BA.count("fastAllow") >= 1,
     "5. the consult fast-path + the IO-thread consult")
need("AD-NETWORK HOST SET IS RETIRED" in FE,
     "6. the content-integrity law (the beta78 retirement: no live set)")
need("www.youtube.com -> m.youtube.com" in BA,
     "7. the YT mobile rewrite www->m")
need(BA.lower().count("preconnect") >= 1,
     "8. the SERP top-result preconnect")
need("edgeNav" in BA or "EdgeNav" in BA or BA.count("ACTION_DOWN") >= 1,
     "9. edgeNav observe-on-DOWN / intercept-on-MOVE")
need(BA.count("loadslow") + BA.count("loadSlow") >= 1,
     "10. the diet-gated loadslow diagnostics")

print("E. THE VERSION PINS + THE WIRING")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "versionCode 266 / versionName 1.4.37-beta117")
need(CHG.find("## [1.4.37-beta81]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta81]") < CHG.find("## [1.4.37-beta80]")
     < CHG.find("## [1.4.37-beta79]"),
     "the About beta81 entry at [0], beta80 slid to [1]")
need("python3 scripts/test_v1502.py" in REL,
     "this rung wired into release.sh (after test_arena_visuals, before the "
     "mark-gates close)")
if SWEEP:
    need('old_code, new_code = "227", "228"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta80", "1.4.37-beta81"' in SWEEP,
         "the sweep rides the 227->228 pins")
need(REDTXT != "" and "FAILURE" in REDTXT and "exit" not in REDTXT[:60],
     "the RED transcript rides scripts/v1437b81/red_shield_slider_probe.txt "
     "(the pristine-beta80 probe failure, the count from the transcript)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print("F. THE CI CUTOVER (this round's infra, the first GitHub-built beta)")
need(WF != "" and WF == rd("scripts/ci/release.yml"),
     "the workflow file rides .github/workflows/release.yml BYTE-IDENTICAL "
     "to the staged scripts/ci/release.yml")
need('SDKM="$(command -v sdkmanager 2>/dev/null || true)"' in WF
     and 'echo "ANDROID_HOME=$AH" >> "$GITHUB_ENV"' in WF,
     "the runner-path corpse fixes ride the workflow (the resolved absolute "
     "sdkmanager + ANDROID_HOME via GITHUB_ENV)")
need("uses: android-actions/setup-android@v3" not in WF,
     "the setup-android step is gone (the retired `tools` package corpse)")
need("on:" in WF and '"v*"' in WF and "workflow_dispatch" in WF,
     "the trigger set (push tags v* + dispatch) unchanged")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta81 shield-slider + ci-cutover gate: PASS (174th rung)")
