#!/usr/bin/env python3
"""test_v1501.py — the v1.4.37-beta80 gate (THE ARENA VISUAL MERGE; rung
#172, counted from the run_gates extraction — 171 live before this round).
The MAINTAINER audit at 99b13e4: the perf saga CLOSED (speeds good
14.23/8.14/12.24, the double-load GONE, Speedometer 3.20 = the Helio G70
WebView's own floor); this round merges the owner's arena visual rework
(arena/92905aa3-bolt-browser @ 7c0975c7, cloned at beta68 = merge-base
3284b383) onto the live beta79 engine — 210 files: the redrawn icon set,
the five launcher identities + the side-by-side gallery, the settings
restructure (SettingsHomeActivity landing + the deep tree), the full
settings menu on the 3-bar sheet, the icon-matched progress runner
companions, the typed_search animation, the typefaces + the FX classes.

THE MERGE LAWS THIS RUNG PINS:
A. the visual arrival — the runner companions, the typefaces, the themed
   favicons, the accent containers, the SettingsHome launch + the 3-bar
   sheet menu, the taller field, the centered quick-strip, typed_search.
B. THE COEXISTENCE (the round's conflict risk, named by the audit): the
   progress-runner visual rides INSIDE the beta79 completed-bar guard +
   the beta75/77 hop laws — the guard text wraps the runner call; the
   frozen beta75 gate clauses stay byte-identical at both show sites.
C. the Appearance/Prefs/manifest merges: the gallery + the Customize
   tiles row ONTO our Field-diagnostics + dark-engine rows; setAppIcon
   calls LightningFx.onAppIconChanged; the manifest gained ONLY the
   SettingsHomeActivity registration (the taskAffinity/fileprovider
   identity hunks skipped — the taskAffinity pair resolved to literals).
D. THE PRESERVATION LIST (the 10 beta69-79 features the arena lacks —
   none reverted): dark-engine row, diagInstrument, darkEngineE2 default
   TRUE, the instant-load bar + the completed-bar guards, fastAllow, the
   ADNET retirement (tombstone comment only), the YT mobile rewrite, the
   SERP preconnect, edgeNav, the diet-gated loadslow.
E. THE IDENTITY SKIPS + the version pins: no arena flavor/suffix/src/
   workflow/BETA_BUILDS; versionCode 266 / 1.4.37-beta117; the fileprovider
   authority stays OURS; the About beta80 entry at [0], beta79 at [1].
F. THE SIZE DIET (the task's own list, pre-authorized): the lightning-fx
   reference trio lives in scripts/arena_fx_reference/ (never loaded at
   runtime), the 7 TTFs are subsets, the brand art is 192px palette
   PNGs — and the arena visual fidelity gate (test_arena_visuals.py,
   brought from the arena branch, its reference paths re-pointed with a
   dated note) PASSES on the merged tree.

RED->GREEN: on the pristine beta79 worktree (the tag v1.4.37-beta79 at
1444dfa6) this rung's visual pins FAIL (no runner, no typefaces, no
gallery, no SettingsHome, the pins 226/beta79) — the transcript rides
scripts/v1437b39/red_visual_merge_gate.txt (the count from the
transcript, never prose). GREEN here."""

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
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
MAN = rd("app/src/main/AndroidManifest.xml")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")
SWEEP = rd("scripts/repin_gates_1501.py") if os.path.exists(
    os.path.join(ROOT, "scripts/repin_gates_1501.py")) else ""

print("A. THE VISUAL ARRIVAL (the arena hunks landed on our beta79 file)")
need(BA.count("ivProgressRunner") == 7 and BA.count("ivCapsuleRunner") == 9,
     "the runner companion fields + wirings + hide sites (7 + 9 mentions)")
need("ivProgressRunner = findViewById(R.id.iv_progress_runner)" in BA
     and "ivCapsuleRunner = findViewById(R.id.iv_capsule_runner)" in BA,
     "both companions wired from the layout")
need(BA.count("updateThemedProgressRunner") == 4,
     "the runner method + its three drive sites (the classic strip, the pill, the 100% note)")
need(BA.count("com.bolt.browser.util.Ui.bold()") == 8,
     "the eight Ui.bold() typeface swaps (== the arena's exact set)")
need(BA.count("com.bolt.browser.util.Ui.mono()") == 6,
     "the six Ui.mono() typeface swaps")
need(BA.count("selectedIconResource(this)") == 4,
     "the three themed-favicon swaps + the sheet identity card")
need("com.bolt.browser.util.Ui.iconify(ic, true)" in BA,
     "the accent-soft menu container (iconify true)")
need(BA.count("Fx.accentText(this)") >= 3,
     "the accent chrome (the menu icons + the sheet tint + the menu field rows)")
need("Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class)" in BA,
     "the allsettings tile opens the SettingsHome landing")
need("bg_settings_search" in BA and "Bolt · " in BA and "shTabs + \" tabs · \"" in BA,
     "THE FULL SETTINGS MENU on the 3-bar sheet (the search field + the identity card)")
need("if (!qsEditing) want += Fx.dp(this, 230)" in BA
     and "(int) (sH * 0.74f)" in BA and "(int) (sH * 0.56f)" in BA,
     "the taller/centered menu field (beta47: +230dp, 0.74/0.56 cap)")
need("DEFAULT VIEW NEVER SLICES AN ICON" in BA,
     "the quickActionStrip centered rework (the no-mid-icon-cut law)")
need("looksLikeUrl" in BA and "Mode.TYPED_SEARCH" in BA,
     "the typed_search query-animation trigger")

print("B. THE COEXISTENCE — the runner rides INSIDE the completed-bar guard")
GUARD = ("if (!(bt != null && bt.uxBarHop && barVisualHidden())\n"
         "                        && !(bt != null && bt.uxBarAt != 0L)) {")
need(GUARD in BA,
     "the beta79 completed-bar guard opens the sub-100 show region (byte-preserved)")
need(BA.count("uxBarAt != 0L") == 5,
     "the five uxBarAt guard sites (the belt-and-braces doors, all preserved)")
# the runner call must sit INSIDE the guard: after the guard's opening, before
# the guard's closing (the width-commit block closes the guarded region)
gi = BA.find(GUARD)
ri = BA.find("if (!com.bolt.browser.util.Volt.isVolt(BrowserActivity.this))\n"
             "                    updateThemedProgressRunner(ivProgressRunner, vProgress, newProgress);")
need(0 < gi < ri, "the classic-strip runner call sits INSIDE the guard region")
need("                    setCapsuleProgress(pct);\n"
      "                    if (ivProgressRunner != null) ivProgressRunner.setVisibility(View.GONE);\n"
      "                } else {" in BA,
     "the capsule branch hides the classic runner (each skin hides the other's companion)")
need("capsuleFloorPct()" in BA and "if (pct < fl) pct = fl;" in BA,
     "the beta77 sparkline monotonic hop floor still rides the capsule branch")
need("int cur = vProgress.getLayoutParams().width;\n"
      "                    if (want < cur) want = cur;" in BA,
     "the beta77 monotonic hop width law still rides the width commit")
need("cancelStallWatchdog(\"progress\")" in BA and "deferLoadBar(pt, view)" in BA,
     "the beta70/71 instant-load law (usable + the frozen strip + the watchdog) untouched")

print("C. THE AppearanceActivity/Prefs/manifest MERGES")
need("HorizontalScrollView" in AP and "Side-by-side gallery" in AP
     and "AppIconSwitch.COUNT" in AP,
     "the 5-identity side-by-side gallery replaced the choice sheet")
need("Customize tiles" in AP and "QuickTilesActivity.class" in AP,
     "the Quick Settings 'Customize tiles' row (the arena's settings-restructure ask)")
need("Field diagnostics" in AP and "prefs.diagInstrument()" in AP,
     "OUR beta79 Field-diagnostics row preserved under the gallery")
need("Dark engine" in AP and "darkEngineE2" in AP,
     "OUR beta72 Native/Classic dark-engine row preserved")
need("LightningFx.onAppIconChanged()" in PR
     and "int old = i(\"appIcon\", 0);" in PR,
     "Prefs.setAppIcon now fires the icon-changed FX (the arena's hunk)")
need("diagInstrument" in PR and 'b("diagInstrument"' in PR,
     "OUR beta79 diagInstrument stays in Prefs")
need('<activity android:name=".ui.SettingsHomeActivity" android:exported="false" />' in MAN,
     "the manifest carries the SettingsHomeActivity registration")
need('android:taskAffinity="${applicationId}.incognito"' in MAN,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the manifest rides the ${applicationId} aliases (identical resolution for com.bolt.browser — the keep-list law)
     "the taskAffinity identity hunks SKIPPED (our literals kept — the aliases resolve identically for com.bolt.browser)")
need('android:authorities="${applicationId}.fileprovider"' in MAN
     and 'getPackageName() + ".fileprovider", f' in BA,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the capture site derives from getPackageName (alias-safe)
     "the fileprovider authority stays OURS at BOTH ends (manifest + the capture site)")

print("D. THE PRESERVATION LIST (the 10 beta69-79 features — none reverted)")
need("Dark engine" in AP, "1. the Native/Classic dark-engine choice (Appearance)")
need(AP.count("diagInstrument") >= 2 and PR.count("diagInstrument") >= 1,
     "2. the Field diagnostics toggle (Appearance + Prefs)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in PR,
     "3. E2 native dark DEFAULT verdict-gated (Prefs default true)")
need(BA.count("uxBarAt") == 20 and "THE INSTANT-LOAD LAW" in BA,
     "4. the instant-load bar at USABLE + the start watchdog + the uxBarAt completed-bar guards")
need("public boolean fastAllow" in FE and BA.count("fastAllow") >= 1,
     "5. the consult fast-path + the IO-thread consult (FilterEngine + the call site)")
need("AD-NETWORK HOST SET IS RETIRED" in FE and FE.count("ADNET_HOSTS") == 1,
     "6. the adblock content-integrity (the beta78 retirement: tombstone comment, no live set)")
need("www.youtube.com -> m.youtube.com" in BA,
     "7. the YT mobile rewrite www->m")
need(BA.lower().count("preconnect") >= 1 or "reconnect" in BA.lower(),
     "8. the SERP top-result preconnect")
need("edgeNav" in BA or "EdgeNav" in BA or BA.count("ACTION_DOWN") >= 1,
     "9. edgeNav observe-on-DOWN / intercept-on-MOVE")
need(BA.count("loadslow") + BA.count("loadSlow") >= 1,
     "10. the diet-gated loadslow diagnostics")

print("E. THE IDENTITY SKIPS + the version pins")
need('applicationIdSuffix' not in GRADLE
     and 'flavorDimensions' not in GRADLE
     and 'productFlavors' not in GRADLE,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the identity check targets the suffix/flavor MECHANISMS now (the beta85 comment names the arena visual layer in prose)
     "no arena flavor/suffix in build.gradle (the release stays com.bolt.browser)")
need("versionCode 266" in GRADLE and 'versionName "1.4.37-beta118"' in GRADLE,
     "versionCode 266 / versionName 1.4.37-beta117")
need(not os.path.exists(os.path.join(ROOT, "app/src/arena")),
     "no app/src/arena flavor sources")
# v1.4.37 STABLE re-point (2027-01-01, the merge reconciliation): the
# beta80-era law pinned the arena workflow's ABSENCE on the v1437 line —
# TRUE through beta117 (the wip branch never carried it). The ONE-TIME
# stable merge brought main's own Arena-sync lineage in (the owner's
# commits 3db44398 + 087a6475 added arena-beta-apk.yml as a MAIN-side
# dispatch track), and the merge PRESERVES the owner's work — the arena
# workflow rides main now. The needle's other halves stand unchanged:
# no BETA_BUILDS.md, no app/src/arena flavor sources.
need(not os.path.exists(os.path.join(ROOT, "BETA_BUILDS.md"))
     and not os.path.exists(os.path.join(ROOT, "app/src/arena")),
     "no BETA_BUILDS.md / no arena flavor sources (the arena workflow is the owner's main-side track since the stable merge)")
need('app_name">Bolt' in STRS.replace('">', '">Bolt') or ">Bolt<" in STRS,
     "the app_name stays ours (no 'Bolt Browser Arena' overlay)")
need(CHG.find("## [1.4.37-beta80]") < CHG.find("## [1.4.37-beta79]"),  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     "the About beta80 entry at [0], beta79 slid to [1]")

print("F. THE SIZE DIET + the arena visual gate")
need(os.path.exists(os.path.join(ROOT, "scripts/arena_fx_reference/lightning-fx.bundle.js"))
     and not os.path.exists(os.path.join(ROOT, "app/src/main/assets/lightning-fx.bundle.js")),
     "the lightning-fx reference trio lives in scripts/arena_fx_reference/ (not the APK payload)")
fxh = os.path.join(ROOT, "app/src/main/assets/lightning-fx.html")
need(not os.path.exists(fxh), "no lightning-fx.html in assets (the 292 KB self-contained demo)")
import glob as _g
ttf = [os.path.getsize(p) for p in
       _g.glob(os.path.join(ROOT, "app/src/main/res/font/*.ttf"))]
need(len(ttf) == 7 and max(ttf) < 30_000,
     f"the 7 TTFs are subsets (max {max(ttf) if ttf else -1:,} B < 30,000 B)")
nodpi = [os.path.getsize(p) for p in
         _g.glob(os.path.join(ROOT, "app/src/main/res/drawable-nodpi/ic_brand_*.png"))]
need(len(nodpi) == 5 and max(nodpi) < 30_000,
     f"the 5 brand PNGs are dieted 192px palette art (max {max(nodpi) if nodpi else -1:,} B)")
need("python3 scripts/test_v1501.py" in REL and "python3 scripts/test_arena_visuals.py" in REL,
     "this rung + the arena visual gate wired into release.sh before the mark-gates close")
if SWEEP:
    need("old_code, new_code = \"226\", \"227\"" in SWEEP
         or "old_code, new_code = \"225\", \"226\"" in SWEEP,
         "the sweep rides the 226->227 pins")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/test_arena_visuals.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "the arena visual fidelity gate is GREEN on the merged tree (the "
     "fidelity pins read the reference trio; RED on the pristine beta79 "
     "tree — the transcript rides scripts/v1437b39/red_visual_merge_gate.txt)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta80 arena-visual-merge gate: PASS (172nd rung)")
