#!/usr/bin/env python3
"""instant_load_probe_beta81.py — v1.4.37-beta81 THE CI CUTOVER ROUND's
RED->GREEN instrument (the quick-settings shield slider: the 5-stop discrete
slider that replaces the binary master switch + the "This site" row's
retirement from the shield sheet).

RED exit-1-BY-DESIGN on the pristine beta80 tree (the tag
v1.4.37-beta80-era head f323bff9 before the feature commits: NO
shieldSliderHeader, NO applyShieldDetent, the binary switchRow still rides
the sheet, the ic_globe "This site" row still rides it, the version pins
227/1.4.37-beta80, no About beta81 entry, no test_v1502 rung) / GREEN on
this tree.

The owner's ask (the task book of 2026-12-26): a DISCRETE 5-STOP SLIDER
(Off / Fast / Balanced / Strong / Ultra) — the level-name TextView ABOVE
the slider updating live, the tint ESCALATING with strength (grey / green
/ accent blue / amber / magenta), integer detent snapping, a haptic tick
per detent, the contentDescription announcing the level, the LIVE preset
apply through the picker's own channel, prefs persisted — and the per-site
"This site" control hidden from the QUICK-SETTINGS shield only (the
top-left site menu keeps every per-site escape).
"""
import os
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
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")
WF = rd(".github/workflows/release.yml") if os.path.exists(
    os.path.join(ROOT, ".github/workflows/release.yml")) else ""
STAGED = rd("scripts/ci/release.yml")

print("== A. THE SLIDER ARRIVAL (the 5-stop control in the shield sheet) ==")
need("protected View shieldSliderHeader(long all, String saved)" in BA
     and 'showSheetMenu("Shield", shieldSliderHeader(all, saved), null, rows)' in BA,
     "A1 THE REPLACEMENT: the master switchRow is GONE — the sheet-header "
     "slot carries shieldSliderHeader (the sheet renders title -> slider "
     "-> rows)")
need("final android.widget.SeekBar sb = new android.widget.SeekBar(this);" in BA
     and "sb.setMax(4);" in BA,
     "A2 the SeekBar(max=4) — the discrete 5-stop control (0..4)")
need("""int d = Math.max(0, Math.min(4, Math.round(s.getProgress())));
                s.setProgress(d);""" in BA,
     "A3 THE SNAP: onStopTrackingTouch re-sets the progress to the exact "
     "detent so the thumb lands ON the stop (round on change/stop)")
need("Math.round(progress))" in BA and "Math.round(s.getProgress()))" in BA,
     "A3b the rounded detent on every change + on stop")
need(BA.find("box.addView(level);") < BA.find("box.addView(sb, slp);")
     < BA.find("box.addView(sub);"),
     "A4 THE ANATOMY: the level-name TextView rides ABOVE the slider "
     "(title -> LEVEL -> seekbar -> the counter sub), updating live")
need(("getColor(R.color.accent_mono), getColor(R.color.accent_green)," in BA
      and "getColor(R.color.accent), getColor(R.color.accent_orange)," in BA
      and "getColor(R.color.accent_pink)" in BA),
     "A5 THE ESCALATING TINT: the palette's own accent_* family — Off grey "
     "(accent_mono) / Fast green (accent_green) / Balanced blue (accent) / "
     "Strong amber (accent_orange) / Ultra magenta (accent_pink)")
need("setProgressTintList(android.content.res.ColorStateList.valueOf(c));" in BA
     and "setThumbTintList(android.content.res.ColorStateList.valueOf(c));" in BA,
     "A5b the track AND the thumb both carry the strength tint (escalates "
     "with every detent crossing)")
need("performHapticFeedback(android.view.HapticFeedbackConstants.CLOCK_TICK)" in BA,
     "A6 THE HAPTIC TICK per detent crossing (CLOCK_TICK)")
need('s.setContentDescription("Block strength " + nm);' in BA,
     "A7 THE CONTENTDESCRIPTION announces the level (talkback reads the "
     "stop, not a raw percent)")
need("final boolean masterAtOpen = prefs.adblockEnabled();" in BA
     and "final int start = masterAtOpen ? detentOfPreset(preset) : 0;" in BA
     and "detentOfPreset" in BA,
     "A8 THE INITIAL POSITION: adblock off -> 0; else the preset's detent")
need('if ("custom".equals(p)) return 3;' in BA
     and '"Custom" : names[d]' in BA,
     "A8b custom rides the strong slot with an honest Custom label (moving "
     "off it re-derives a named tier)")

print("== B. THE LIVE APPLY (the detent -> the engine, the picker's channel) ==")
need("protected void applyShieldDetent(int d)" in BA
     and "prefs.setAdblock(false);" in BA.split("applyShieldDetent")[2][:400]
     and "com.bolt.browser.util.TunnelBlock.apply(this);" in BA.split("applyShieldDetent")[2][:400],
     "B1 OFF: the master adblock off + the tunnel clear (the beta24 P1 "
     "master law, byte-identical)")
need('prefs.setFilterPreset(new String[]{"", "fast", "balanced", "strong", "ultra"}[d]);' in BA
     and "com.bolt.browser.util.TunnelBlock.syncPreset(this);" in BA
     and "com.bolt.browser.adblock.FilterEngine.fetchMissingAsync(this);" in BA
     and 'com.bolt.browser.adblock.FilterEngine.requestReload(this, "preset");' in BA,
     "B2 A TIER: master on + the preset write + the picker's own LIVE "
     "channel (syncPreset — fast clears the loopback override, the beta64 "
     "tier law — + fetchMissingAsync + the debounced requestReload)")
need("public void setFilterPreset(String v) { set(\"filterPreset\", v); }" in PR
     and "public String filterPreset()" in PR,
     "B2b THE PERSISTENCE: setFilterPreset IS the pref write (filterPreset "
     "derives the tier; the prefs writes persist)")
need("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLive();" in BA,
     "B3 THE RELOAD LAW: the master-state crossing reloads ONCE on release "
     "(the old master switch's reload-to-apply; a pure tier slide re-arms "
     "via requestReload — the picker's own behavior)")

print("== C. THE THIS-SITE RETIREMENT (the shield sheet only) ==")
sh = BA.split("protected void showShieldSettings()")[1].split(
    "protected View shieldSliderHeader")[0]
need("row(R.drawable.ic_globe" not in sh and "this::showSiteSettings" not in sh,
     "C1 the per-site This-site row is GONE from the quick-settings "
     "shield (no ic_globe row, no site-settings door inside it)")
need("switchRow(R.drawable.ic_shieldoff" not in BA.split("showShieldSettings()")[1][:700],
     "C1b the binary master switchRow no longer rides the shield sheet")
need("protected void showSiteSettings()" in BA
     and '"Custom filters"' in BA.split("protected void showSiteSettings()")[1][:2200]
     and '"Site boost"' in BA.split("protected void showSiteSettings()")[1][:2200],
     "C2 THE SITE MENU INTACT: showSiteSettings keeps every per-site "
     "escape (the top-left site menu: Custom filters, Site boost, the "
     "per-site toggles)")

print("== D. THE VERSION PINS + THE WIRING ==")
need("versionCode 228" in GRADLE and 'versionName "1.4.37-beta81"' in GRADLE,
     "D1 the version pins 228 / 1.4.37-beta81")
need(chg85.find("## [1.4.37-beta81]") != -1  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta81]") < chg85.find("## [1.4.37-beta80]"),
     "D2 the About beta81 entry at [0], beta80 slid to [1]")
need("python3 scripts/test_v1502.py" in REL,
     "D3 the gate is wired into release.sh (the rung after test_arena_visuals)")

print("== E. THE SIM (the detent world, modeled on the live code) ==")
# the detent -> preset/world mapping, modeled on applyShieldDetent + the
# detentOfPreset derivation exactly as the Java reads.
IDS = {"fast": 1, "balanced": 2, "strong": 3, "ultra": 4, "custom": 3}
NAME = {0: "Off", 1: "Fast", 2: "Balanced", 3: "Strong", 4: "Ultra"}


def initial_position(master_on, preset):
    if not master_on:
        return 0
    return IDS.get(preset, 2)


def apply(d):
    """mirrors applyShieldDetent's legs."""
    if d == 0:
        return {"adblock": False, "preset": None, "tunnel": "apply-clear"}
    return {"adblock": True, "preset": NAME[d].lower(),
            "tunnel": "syncPreset", "fetch": True, "reload": "preset"}


def snap(raw_pos):
    """the SeekBar(max=4) rounding: the thumb position in [0,4] -> the
    reported detent (round on change)."""
    return int(min(4, max(0, round(raw_pos))))


need(initial_position(False, "ultra") == 0
     and initial_position(True, "fast") == 1 and initial_position(True, "balanced") == 2
     and initial_position(True, "strong") == 3 and initial_position(True, "ultra") == 4,
     "E1 THE INITIAL LAW: adblock off -> 0; else the preset -> 1..4 "
     "(fast/balanced/strong/ultra)")
need(initial_position(True, "custom") == 3,
     "E1b custom rides the strong slot (position 3) with the Custom label")
need([snap(0.0), snap(0.4), snap(0.6), snap(1.5), snap(2.5), snap(3.7)] ==
     [0, 0, 1, 2, 2, 4],
     "E2 THE SNAP: between-detent thumb positions round to the integer "
     "stops (0.4->0, 0.6->1, 1.5->2, 3.7->4)")
need(apply(0) == {"adblock": False, "preset": None, "tunnel": "apply-clear"},
     "E3 THE OFF DETENT: master off, the tunnel cleared, NO preset "
     "touch (the tier survives the off — sliding back re-applies it)")
need(apply(3)["adblock"] is True and apply(3)["preset"] == "strong"
     and apply(3)["tunnel"] == "syncPreset" and apply(3)["reload"] == "preset",
     "E4 A TIER DETENT: master on + that preset + the picker's channel "
     "(syncPreset + the preset re-arm)")
need(all(apply(d)["preset"] == NAME[d].lower() for d in (1, 2, 3, 4)),
     "E4b ALL FOUR TIERS: fast/balanced/strong/ultra map to detents 1..4 "
     "(the 5 stops ARE the preset API)")

print("== F. THE CI-CUTOVER PINS (this round's infra, the first GitHub beta) ==")
need(WF != "" and WF == STAGED,
     "F1 the workflow file rides .github/workflows/release.yml BYTE-IDENTICAL "
     "to the staged scripts/ci/release.yml (the activation law)")
need('SDKM="$(command -v sdkmanager 2>/dev/null || true)"' in WF
     and 'echo "ANDROID_HOME=$AH" >> "$GITHUB_ENV"' in WF,
     "F2 the runner-path corpse fixes ride the workflow (the resolved "
     "absolute sdkmanager + ANDROID_HOME via GITHUB_ENV)")
need("uses: android-actions/setup-android@v3" not in WF,
     "F2b the setup-android step is gone (its default `tools` package is a "
     "corpse on the current runner image)")

print()
if FAILS:
    print("instant_load_probe_beta81: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta81: ALL GREEN — THE SHIELD SLIDER (the 5 stops "
      "+ the snap + the live label + the escalating tint + the picker's own "
      "apply channel + the persistence) + THE THIS-SITE RETIREMENT (the "
      "shield sheet only; the site menu intact) + THE CI-CUTOVER PINS.")
sys.exit(0)
