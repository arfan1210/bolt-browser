#!/usr/bin/env python3
"""test_v1503.py — the v1.4.37-beta82 gate (THE SHIELD SEGMENTED-PILL +
THE TAB-SWIPE LIST-ORDER + THE FRESH-INSTALL DEFAULTS; rung #175, counted
from the run_gates extraction — 174 live before this round).

THE ROUND (the task book of 2026-12-26, GitHub CI LIVE since beta81 —
this beta rides the workflow build/sign/publish): (1) the beta81 skinny
SeekBar slider becomes a real SEGMENTED PILL (ShieldLevelControl.kt,
programmatic — Bolt is Android views in code) whose five stops ARE
Bolt's own presets, with the status chip + the caption + the counter in
the sheet header, and THE COMMIT-ONLY LAW (the preset callback fires on
release/tap, never a drag frame — the beta81 apply-per-frame corpse);
(2) the tab-swipe walks the FLATTENED DISPLAYED order (the tabs view's
own arrangement, folders contiguous); (3) the fresh-install tile
defaults gain the common actions (Desktop site joins the eleven) with
the never-re-picked migration (a customized store is NEVER clobbered).

THIS RUNG PINS:
A. THE PILL ARRIVAL — the control (the util package, the 44dp law, the
   five preset stops, the theme-aware palette, the Motion-scaled anim,
   the haptics-gated tick, the a11y, the gesture law, the snap).
B. THE COMMIT-ONLY LAW + THE HEADER — applyShieldDetent fires from the
   select listener alone; the preview paints the chip + the caption;
   the reload law byte-identical; the counter law kept; custom honest.
C. THE THIS-SITE LAW (carried) — gone from the shield sheet; the site
   menu intact.
D. THE FLATTENED SWIPE WALK — the reconstruction from the display model,
   the folder inlining, the direction + the NO-WRAP clamp untouched.
E. THE FRESH-INSTALL DEFAULTS — the twelve (Desktop site joins), the
   DEFAULT_BETA81 comparison key, the never-clobber migration, the dock
   untouched.
F. THE PRESERVATION LIST — the beta69-81 laws, none reverted.
G. THE VERSION PINS + THE WIRING — 229 / 1.4.37-beta117, the About slide,
   the rung wiring, the sweep, the RED transcript + the probe GREEN.

RED->GREEN: on the pristine beta81 worktree (the tag v1.4.37-beta81 =
42b37102) this rung's pins FAIL (no pill, the SeekBar slider still rides
the sheet, the loose-only walk, the ELEVEN default, the 228/beta81 pins)
— the transcript rides scripts/v1437b82/red_shield_pill_probe.txt (27
failures, the count from the transcript, never prose). GREEN here."""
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


def rdx(p):
    fp = os.path.join(ROOT, p)
    return open(fp, encoding="utf8", errors="replace").read() if os.path.isfile(fp) else ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
KT = rdx("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
QT = rd("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")
WF = rd(".github/workflows/release.yml")
SWEEP = rdx("scripts/repin_gates_1503.py")
REDTXT = rdx("scripts/v1437b82/red_shield_pill_probe.txt")

print("A. THE PILL ARRIVAL (ShieldLevelControl.kt, programmatic)")
need(KT != "" and "package com.bolt.browser.util" in KT
     and "class ShieldLevelControl(" in KT,
     "A1 the control rides com.bolt.browser.util (Bolt is Android views "
     "in code — never Compose, never menu XML)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# 4-stop pill (Off/Fast/Strong/Ultra) + the owner's own commit mapping; the
# LAW (the stops ARE the presets) is unchanged.
need("val NAMES = arrayOf(\"Off\", \"Low\", \"Strong\", \"Ultra\")" in KT
     and 'prefs.setFilterPreset(new String[]{"", "low", "strong", "ultra"}[d]);' in BA,
     "A2 the stops ARE Bolt's own presets (0=Off..3=Ultra since beta89 — renamed "
     "nothing; the preset/filter-reload/persistence logic untouched)")
need("protected View shieldPillHeader(long all, String saved)" in BA
     and 'showSheetMenu("Shield", shieldPillHeader(all, saved), null, rows);' in BA
     and "shieldSliderHeader" not in BA,
     "A3 the sheet-header slot carries shieldPillHeader — the SeekBar + "
     "its floating level label are GONE")
need("Fx.dp(context, 44)" in KT
     and "Fx.dp(c, 14).toFloat()" in KT and "Fx.dp(c, 10).toFloat()" in KT
     and "Fx.dp(context, 4).toFloat()" in KT,
     "A4 the geometry: 44dp tall, the 14dp track radius, the 10dp pill "
     "radius, the 4dp inner pad, the 1dp stroke")
need("0xFF111316.toInt()" in KT and "0xFFF1F3F6.toInt()" in KT
     and "0xFF34D399.toInt()" in KT and "0xFFF59E0B.toInt()" in KT
     and "0xFF8E95A2.toInt()" in KT and "0xFF6B7280.toInt()" in KT,
     "A5 the THEME-AWARE palette: the dark set the spec drew + the light "
     "equivalents (Gemini's hexes were dark-only — the brain's own "
     "correction, honored)")
need("Motion.ms(context, 180L)" in KT
     and "DecelerateInterpolator()" in KT,
     "A6 the 180ms decelerate anim SCALED by the Motion pref (the Off "
     "tier snaps by Motion's own 0-duration law)")
# v1.4.37-beta89 re-point (2026-12-27, P1 the slider feel): the crossing
# haptic is FIRMER — KEYBOARD_TAP above the old CLOCK_TICK; still gated.
need("private val hapticsOn: Boolean" in KT
     and "if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP)" in KT
     and "prefs.haptics(), start);" in BA
     and "public boolean haptics() { return b(\"haptics\", true); }" in PR,
     "A7 the FIRMER KEYBOARD_TAP per detent crossing GATED on the haptics pref")
need('contentDescription = "Block strength " + NAMES' in KT,
     "A8 the contentDescription announces the level (the beta81 a11y law)")
# v1.4.37-beta89 re-point (2026-12-27, P1): the 1:1 fingerPos drag + the
# floor-semantics tap + the round-of-pillPos release clamp (Math.min(3,...)).
need("((x - pad) / segW - 0.5f).coerceIn(0f, 3f)" in KT
     and "Math.floor(((x - pad) / segW).toDouble()).toInt()" in KT
     and "Math.min(3," in KT,
     "A9 the 1:1 drag + the clean floor-tap + the clamped 4-stop board")
need("requestDisallowInterceptTouchEvent(true)" in KT
     and "setLevel(committed, true)" in KT,
     "A10 the gesture law: the horizontal claim + the CANCEL restore of "
     "the committed detent (the sheet's ScrollView keeps its scroll)")
need("fun interface PreviewListener" in KT
     and "fun interface SelectListener" in KT
     and "fun setPreviewListener(l: PreviewListener?)" in KT
     and "fun setSelectListener(l: SelectListener?)" in KT,
     "A11 the two callbacks (the SAM interop — the sheet wires both from "
     "Java)")

print("B. THE COMMIT-ONLY LAW + THE HEADER")
need("protected void applyShieldDetent(int d)" in BA
     and BA.count("applyShieldDetent(d);") == 1
     and BA.find("applyShieldDetent(d);") > BA.find("pill.setSelectListener(d -> {"),
     "B1 THE COMMIT-ONLY LAW: the EXISTING preset callback fires from the "
     "select listener alone — never a drag frame")
pre_body = BA.split("pill.setPreviewListener((d, fromUser) -> {")[1].split(
    "pill.setSelectListener(d -> {")[0] if "pill.setPreviewListener((d, fromUser) -> {" in BA else "x"
need("pill.setPreviewListener((d, fromUser) -> {" in BA
     and pre_body.find("applyShieldDetent") == -1,
     "B1b the preview (the drag's live chip + caption) carries NO apply")
need('"Ad shield"' in BA and "label.setTextSize(15.5f)" in BA,
     "B2 the header row: 'Ad shield' 15.5sp semibold + the status chip")
need("badge.setMinHeight(Fx.dp(this, 24));" in BA
     and "g.setCornerRadius(Fx.dp(this, 999));" in BA
     and "badge.setPadding(Fx.dp(this, 10), Fx.dp(this, 2), Fx.dp(this, 10), Fx.dp(this, 2));" in BA
     and "badge.setTextSize(12);" in BA
     and "badgeFill(d, darkUi)" in BA,
     "B3 the status chip: 24dp / 999dp radius / 10dp hpad / 12sp, the "
     "theme-aware palette")
# v1.4.37-beta89 re-point (2026-12-27, P0): the caption table rides the
# 4-stop pill — the Balanced line retired with the stop; Strong owns the
# "Full filter lists" word now (d==2), Ultra the "Maximum" line (d==3).
need('"Protection paused"' in BA and '"Basic ads only \\u00B7 minimal breakage"' in BA
     and '"Balanced ad & tracker blocking"' not in BA
     and '"Full filter lists \\u00B7 strong protection"' in BA
     and '"Maximum blocking \\u00B7 may break sites"' in BA,
     "B4 the caption table: the four one-line hints (the balanced line retired)")
hdr = BA.split("protected View shieldPillHeader")[1].split(
    "/** v1.4.37-beta82 (P1) \\u2014 the detent for a preset id")[0] \
    if "protected View shieldPillHeader" in BA else "x"
need("blocked all time" in hdr and "saved (estimate)" in hdr,
     "B5 the counter law kept: the all-time blocked + the saved estimate "
     "under the control (the beta81 law)")
need("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLiveKeepSheet();" in BA
     and BA.find("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLiveKeepSheet();")
     > BA.find("pill.setSelectListener(d -> {"),  #   # v1.4.37-beta85 re-point (2026-12-27): THE STAY-OPEN LAW — the level commit never closes the sheet (the beta8 menuAction auto-close exempts it; reloadIfLiveKeepSheet)
     "B6 the master-crossing reload law byte-identical (reload ONCE on "
     "release, inside the select listener)")
# v1.4.37-beta89 re-point (2026-12-27, P0): the 4-stop map — custom rides
# the strong slot (detent 2 since beta89).
need("final int start = masterAtOpen ? detentOfPreset(preset) : 0;" in BA
     and 'if ("custom".equals(p)) return 2;' in BA
     and 'badge.setText(customNow ? "Custom" : names[d]);' in BA,
     "B7 the initial position + the honest Custom chip (beta81's law "
     "carried — custom rides the strong slot)")
need("prefs.setAdblock(false);" in BA.split("protected void applyShieldDetent")[1][:900]   # v1.4.37-beta90 re-point (2026-12-28, P5): the Off leg gained its cancel call + a dated comment — the window widens 400->900; the beta24 master law itself unchanged
     and "com.bolt.browser.util.TunnelBlock.apply(this);" in BA.split("protected void applyShieldDetent")[1][:900],
     "B8 the Off detent law byte-identical (the beta24 master law)")

print("C. THE THIS-SITE LAW (carried)")
sh = BA.split("protected void showShieldSettings()")[1].split(
    "protected View shieldPillHeader")[0]
need("row(R.drawable.ic_globe" not in sh and "this::showSiteSettings" not in sh,
     "C1 the per-site This-site row stays GONE from the quick-settings shield")
need("protected void showSiteSettings()" in BA
     and '"Custom filters"' in BA.split("protected void showSiteSettings()")[1][:2200]
     and '"Site boost"' in BA.split("protected void showSiteSettings()")[1][:2200],
     "C2 the site menu INTACT (every per-site escape survives)")

print("D. THE FLATTENED SWIPE WALK (the tab-swipe list-order)")
need("List<Object> rows = new ArrayList<>();" in BA
     and "tm.groupsInFirstMemberOrder()" in BA
     and "rows.addAll(tm.followRowOrder());" in BA
     and "if (t.groupId == 0) rows.add(t);" in BA,
     "D1 the reconstruction from the SAME model rebuildItems renders from "
     "(the one-memory-two-views law)")
need("long gid = ((org.json.JSONObject) o).optLong(\"id\", 0L);" in BA
     and "for (Tab t : tm.tabs) if (t.groupId == gid) walk.add(t);" in BA,
     "D2 the folder INLINING: the members ride contiguously at the "
     "folder's displayed position (the flattened displayed list)")
need("int target = dx > 0 ? pos - 1 : pos + 1;" in BA
     and "if (target < 0 || target >= order.size()) return -1;" in BA,
     "D3 the direction + the NO-WRAP clamp byte-untouched (lesson 32 + "
     "the v1.3.45 edge law)")
need("com.bolt.browser.ui.TabsActivity.renderedWalk();" not in BA,
     "D4 the v1.3.46 loose-only renderedWalk consult is RETIRED from the "
     "walk (the folder members are no longer invisible)")

print("E. THE FRESH-INSTALL DEFAULTS (QuickTiles)")
need('"adshield", "barpos", "desktop",' in QT
     and '"bookmarks", "history", "downloads",' in QT,
     "E1 THE TWELVE: Desktop site joins the standing eleven (downloads, "
     "fullscreen, bookmarks already rode)")
need("static final String[] DEFAULT_BETA81 = {" in QT
     and "raw.equals(old81.toString())" in QT,
     "E2 the comparison key + the chain (a never-re-picked store rewrites "
     "ONCE; an explicitly re-picked store never matches verbatim)")
need('"ai", "allsettings", "poweroff",' in QT,
     "E3 the dock defaults untouched (the three-slot law)")

print("F. THE PRESERVATION LIST (the beta69-81 laws — none reverted)")
need("Dark engine" in AP and "darkEngineE2" in AP,
     "1. the Native/Classic dark-engine choice (Appearance)")
need(AP.count("diagInstrument") >= 2 and PR.count("diagInstrument") >= 1,
     "2. the Field diagnostics toggle (the diet)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "3. the E2 native dark DEFAULT verdict-gated (true)")
need("THE COMPLETED-BAR GUARD" in BA and BA.count("uxBarAt != 0L") >= 2,
     "4. the completed-bar guard (both bar show sites)")
need("public boolean fastAllow" in FE and BA.count("fastAllow") >= 1,
     "5. the consult fast-path + the IO-thread consult")
need("AD-NETWORK HOST SET IS RETIRED" in FE,
     "6. the content-integrity law (the beta78 retirement)")
need("www.youtube.com -> m.youtube.com" in BA,
     "7. the YT mobile rewrite www->m")
need(BA.lower().count("preconnect") >= 1,
     "8. the SERP top-result preconnect")
need("edgeNav" in BA or "EdgeNav" in BA,
     "9. edgeNav observe-on-DOWN / intercept-on-MOVE")
need(BA.count("loadslow") + BA.count("loadSlow") >= 1,
     "10. the diet-gated loadslow diagnostics")
need(WF != "" and WF == rd("scripts/ci/release.yml"),
     "11. the CI pipeline byte-identity (the beta81 cutover law)")

print("G. THE VERSION PINS + THE WIRING")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "versionCode 266 / versionName 1.4.37-beta117")
need(CHG.find("## [1.4.37-beta82]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta82]") < CHG.find("## [1.4.37-beta81]")
     < CHG.find("## [1.4.37-beta80]"),
     "the About beta82 entry at [0], beta81 slid to [1]")
need("python3 scripts/test_v1503.py" in REL,
     "this rung wired into release.sh (after test_v1502, before the "
     "mark-gates close)")
if SWEEP:
    need('old_code, new_code = "228", "229"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta81", "1.4.37-beta82"' in SWEEP,
         "the sweep rides the 228->229 pins")
need(REDTXT != "" and "  FAIL" in REDTXT
     and REDTXT.count("  FAIL") == 27,
     "the RED transcript rides scripts/v1437b82/red_shield_pill_probe.txt "
     "(27 failures, the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta82 segmented-pill + swipe-order + fresh-defaults gate: "
      "PASS (175th rung)")
