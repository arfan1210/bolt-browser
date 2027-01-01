#!/usr/bin/env python3
"""test_v1506.py — the v1.4.37-beta85 gate (rung #178): the
feat/features-fixes -> wip/v1437 TRUE 3-WAY MERGE + the tactile shield
slider + the stay-open commit + the PressFx reserve law + the STABLE-ONLY
array retirement.

THE ROUND (the task book of 2026-12-27; base b2d13b9e beta71 / ours
beta84 vc231 / theirs 97f124e0 beta99 vc244 — resolved hunk-by-hunk per
the PER-FILE KEEP LISTS, never one side's whole conflict file):
(A) THE MERGE WIRING — the interception ORDER law (feat stealth/UpFiles
FIRST, wip fastAllow AFTER), the single feat picker path + wip
clickCounterJs in the MediaHook core, feat's first-frame cosmetic door,
the container cookie (buildWeb -> cookieManagerFor), the FEAT-start
FilterEngine + wip fastAllow + content-integrity, the one download
selection machine (feat circles + ONE bar + deleteWithFile), the WIP
notification set untouched (beta84 law), the ${applicationId} manifest
authorities, the five-stop shield pill (Off/Fast/Balanced/Strong/Ultra =
Bolt's own presets; feat's three cards retired behind it).
(B) THE TACTILE SLIDER + THE STAY-OPEN LAW — thumb grow 1.06x + spring
overshoot (Motion-scaled), the groove highlight + the manual shadow,
the FIRMER commit haptic (CONFIRM/VIRTUAL_KEY, haptics-gated), the
uiSounds-gated soft detent tick (Sfx Mode.TICK + the per-mode cache fix),
performClick + the a11y announce; the shield level commit NEVER closes
the sheet (reloadIfLiveKeepSheet — the beta8 menuAction auto-close
EXEMPTION); the badge's live crossfade + scale-pop.
(C) THE PRESSFX RESERVE LAW — reserve-before-attachTree for every
custom-touch view (the web recorders, the split divider + panes, the
drag shield, fl_content, SkipTune's SeekBars).
(D) THE STABLE-ONLY ARRAY RETIREMENT — the About array carries ONLY the
stable-era zone (27 entries; [63..73] -> [0..10] content-identical;
beta entries live in CHANGELOG.md only; beta85 itself NEVER rides the
array — the dec-4 law).
(E) THE ALSO-FIXES — removeBookmark answers (success-only toasts), the
duplicate-bar guard, the delete-at-0 guard, select-all respects the
search filter, Turn all OFF = THE RESET (removeSiteKey), the engine
row's PAIR law.
RED->GREEN: on the pristine beta84 worktree (scripts/v1437b85/
red_merge_tactile_probe.txt — the count from the transcript, never
prose) / GREEN on this tree."""
# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): THE PRESET UNIFICATION — one enum
# off / low / strong / ultra (the owner's (c)). LOW is the old fast tier (same set +
# gates); ULTRA is the FULL list set (the old uBlock level merged in) under the
# beta87 128 KB sheet cap. Every 'fast' needle below reads 'low'; every 'ublock'
# needle reads 'ultra'; the deep page shows the pill's same four rows. The laws
# the pins guard are unchanged — only the ids and the merged tier's row moved.
import os
import re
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
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
EN = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MW = rd("app/src/main/java/com/bolt/browser/media/MediaWatchdog.java")
PIP = rd("app/src/main/java/com/bolt/browser/util/PipVideo.kt")
SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
LFX = rd("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
MAC = rd("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
STK = rd("app/src/main/java/com/bolt/browser/util/SkipTune.kt")
DLA = rd("app/src/main/java/com/bolt/browser/ui/DlAdapter.kt")
DLJ = rd("app/src/main/java/com/bolt/browser/ui/DownloadsActivity.java")
BLA = rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
BKJ = rd("app/src/main/java/com/bolt/browser/ui/BookmarksActivity.java")
SDA = rd("app/src/main/java/com/bolt/browser/ui/SiteDarkActivity.kt")
SDK = rd("app/src/main/java/com/bolt/browser/ui/SiteDesktopActivity.kt")
APP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
AB = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
PREFS = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
GRADLE = rd("app/build.gradle")
CHG = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
REL = rd("scripts/release.sh")
MANI = rd("app/src/main/AndroidManifest.xml")
WF = rd(".github/workflows/release.yml")
SWEEP = rdx("scripts/repin_gates_1506.py")
PROBE = rdx("scripts/instant_load_probe_beta85.py")
REDTXT = rdx("scripts/v1437b85/red_merge_tactile_probe.txt")

print("A. THE MERGE WIRING (the keep-list laws)")
si = BA.find("boolean stealth = com.bolt.browser.util.TunnelBlock")
fi = BA.find("FilterEngine.get().fastAllow(url, reqHost,")
need(si != -1 and fi != -1 and si < fi,
     "A1 THE INTERCEPTION ORDER: feat's stealth/UpFiles leg rides FIRST, "
     "then wip's fastAllow consult (the keep-list order law)")
need("upfilesNeedsReal(reqHost)" in BA
     and "ShieldCompat.captchaSeen(base)" in BA,
     "A2 feat's anti-adblock ladder survives (the UpFiles set + the "
     "captcha learning)")
need("protected void startZapPicker()" in BA
     and "window.__boltZap&&window.__boltZap(true)" in BA
     and BA.count("startZapPicker") == 2,
     "A3 THE SINGLE PICKER PATH (feat's picker, one entry, gated)")
need("clickCounterJs() + \"\\n\"" in MH,
     "A4 wip's clickCounterJs rides the core (the beta73 law)")
need("s.id='bolt-adcss'" in MH and "new MutationObserver" in MH
     and "pageCss(location.href)" in MH,
     "A5 feat's first-frame cosmetic door rides (beta97/98)")
need("CookieManager cm = cookieManagerFor(profileId);" in TAB,   # # v1.4.37-beta100 re-point (2026-12-29): the beta99 ternary is reverted (every container reads its OWN profile manager)
     "A6 the container cookie (buildWeb -> cookieManagerFor(profileId))")
need("public boolean fastAllow(" in FE
     and "AD-NETWORK HOST SET IS RETIRED" in FE,
     "A7 the FEAT-start engine + wip fastAllow + the content-integrity law")
need("public void deleteWithFile(long id)" in EN
     and "it.cancelReq = true;" in EN
     and "could not delete " in EN,
     "A8 deleteWithFile + cancel-then-remove + the SAF-failure toast")
need("isSelecting" in DLA and "selBtn + BatchBar.show" in DLJ
     and "RETIRED here" in DLJ,
     "A9 the ONE download selection machine (feat's circles + ONE bar)")
need(".setSmallIcon(R.drawable.ic_notif_bolt)" in MCS
     and ".setSmallIcon(R.drawable.ic_notif_bolt)" in MW
     and "R.drawable.ic_notify_media" not in MCS + MW
     and "R.drawable.ic_ntf_" not in MCS,
     "A10 the WIP notification set (the beta84 law untouched by the merge)")
need("private Bitmap boltLogo()" in MCS
     and ".setLargeIcon(art != null ? art : boltLogo())" in MCS,
     "A11 the large-icon logo fallback")
need("${applicationId}" in MANI,
     "A12 the manifest's ${applicationId} authorities/affinity")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# pill is the 4-stop control (Off/Fast/Strong/Ultra); the merged preset law
# rides on (Ultra = the uBlock FULL set + extra; a legacy "balanced" pref
# migrates -> strong at the Prefs door).
need("ShieldLevelControl.NAMES" in BA
     and 'arrayOf("Off", "Low", "Strong", "Ultra")' in SLC,
     "A13 the 4-stop pill since beta89 (Off/Fast/Strong/Ultra — the merged "
     "preset law; the balanced stop retired)")

print("B. THE TACTILE SLIDER + THE STAY-OPEN LAW")
need("private var pillScale = 1f" in SLC
     and "thumbGrow(1.06f, false)" in SLC
     and "thumbGrow(1f, true)" in SLC
     and "OvershootInterpolator(2f)" in SLC
     and "Motion.ms(context, if (spring) 200L else 120L)" in SLC,
     "B1 the thumb grow + spring (Motion-scaled, the Off tier snaps)")
need("0xFF3D444D" in SLC and "shadowPaint" in SLC
     and ".setShadowLayer(" not in SLC,
     "B2 the groove highlight + the MANUAL shadow (never a setShadowLayer "
     "CALL — the hardware-rendering corpse named; the docstring's own "
     "mention of the forbidden API is the lesson, not the corpse)")
# v1.4.37-beta89 re-point (2026-12-27, P1 the slider feel): the crossing
# haptic is FIRMER — KEYBOARD_TAP replaces the beta85 CLOCK_TICK (a weight
# above it); the commit keeps CONFIRM/VIRTUAL_KEY (still the firmest).
need("HapticFeedbackConstants.CONFIRM" in SLC
     and "HapticFeedbackConstants.VIRTUAL_KEY" in SLC
     and "HapticFeedbackConstants.KEYBOARD_TAP" in SLC
     and "HapticFeedbackConstants.CLOCK_TICK" not in SLC,
     "B3 the firmer commit haptic beside the now-firmer KEYBOARD_TAP crossing")
need("override fun performClick(): Boolean" in SLC
     and "isClickable = true" in SLC
     and "announceForAccessibility" in SLC,
     "B4 performClick + the a11y law (the ONE commit door)")
need("Mode.TICK" in LFX and "private fun synthTick(" in LFX
     and "ConcurrentHashMap<Mode, Int>" in LFX,
     "B5 Sfx's TICK mode + the per-mode cache (the first-mode-wins corpse)")
need("LightningFx.Sfx" in SLC and "Mode.TICK" in SLC,
     "B6 the pill plays the soft tick on crossings (uiSounds-gated)")
need("protected void reloadIfLiveKeepSheet()" in BA,
     "B7 THE STAY-OPEN RELOAD exists")
keep = BA.split("protected void reloadIfLiveKeepSheet()")[1].split("protected void")[0]
need("dismissAllOverlays" not in keep,
     "B8 the stay-open reload NEVER dismisses overlays")
need("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLiveKeepSheet();"
     in BA,
     "B9 the pill commit rides the stay-open door (the beta8 exemption)")
need("badge.animate().alpha(1f)" in BA and "Motion.ms(" in BA,
     "B10 the badge's live crossfade + scale-pop")

print("C. THE PRESSFX RESERVE LAW (reserve-before-attachTree)")
need(BA.count("PressFx.reserve(w)") >= 2
     and "PressFx.reserve(divider)" in BA
     and "PressFx.reserve(ov)" in BA
     # v1.4.37-beta105 integration re-point (2026-12-30): the split focus-wrapper's setOnTouchListener + reserve site was RETIRED by the
     # beta105 split repair (it wiped the WebView's own touch recorder); the SplitPane owns the
     # route with no child listener, so there is nothing to reserve — the law (every house
     # listener reserves first) is untouched: the WebViews reserve at creation (PressFx.reserve(w))
     and "class SplitPane extends FrameLayout" in BA and "focusPair" not in BA,
     "C1 BrowserActivity's house-listener sites reserve (the split wrapper site retired by the beta105 repair)")
need("reserveSelf" in MAC and "PressFx.reserve(this)" in MAC,
     "C2 fl_content self-reserves (the attachTree(flRoot) walk)")
need("PressFx.reserve(sb)" in STK,
     "C3 SkipTune's SeekBars reserve")
need("PressFx.reserve(this)" in SLC,
     "C4 the pill keeps its beta83 self-reserve")

print("D. THE STABLE-ONLY ARRAY RETIREMENT")
m = re.search(r'<string-array name="about_changelog">(.*?)</string-array>',
              STRS, re.S)
arr = re.findall(r"<item>(.*?)</item>", m.group(1), re.S) if m else []
need(len(arr) == 27 and arr[0].startswith("1.4.19|")
     and arr[10].startswith("1.4.9|") and arr[26].startswith("1.3.94|"),
     "D1 the 27-entry array (era zone [0..10] + deep tail [11..26])")
need(not any("|1.4.37-beta" in e for e in arr)
     and not any(e.startswith("1.4.37-beta118") for e in arr)
     and not any(e.startswith("1.4.36|") for e in arr),
     "D2 NO beta + NO modern entry rides the array (CHANGELOG.md is the "
     "home)")
need("THE STABLE-ONLY ARRAY RETIREMENT" in STRS,
     "D3 the retirement banner")
need("for (e in entries.take(9))" in AB,
     "D4 the nine-line law (the newest nine stables)")
need(CHG.startswith("# Changelog\n\n## [1.4.37-beta118]"),  # v1.4.37 stable re-point (2027-01-01): the top entry is the STABLE one
     "D5 beta85 rides CHANGELOG.md ONLY (the dec-4 law)")
need(CHG.find("## [1.4.37-beta69]") != -1
     and CHG.find("## [1.4.36]") != -1,
     "D6 the retired entries' history lives in CHANGELOG.md")
ok = 0
for f in ("test_v141", "test_v1410", "test_v1411", "test_v1412",
          "test_v1413", "test_v1414", "test_v1415", "test_v1416",
          "test_v1417", "test_v1418", "test_v1419", "test_v142",
          "test_v143", "test_v144", "test_v145", "test_v146",
          "test_v148", "test_v149"):
    t = rdx("scripts/%s.py" % f)
    if re.search(r"entries\[(10|[0-9])\]", t):
        ok += 1
need(ok >= 14,
     "D7 the era rungs' pins ride the [0..10] zone (content-identical)")

print("E. THE ALSO-FIXES")
need("public boolean removeBookmark(String url)" in PREFS
     and "if (prefs.removeBookmark((String) k)) n++;" in BKJ,
     "E1 removeBookmark ANSWERS — success-only counts")
need("if (selBar != null) return;" in BLA
     and "if (selKeys.isEmpty()) return;" in BLA
     and "for (Object o : items)" in BLA,
     "E2 the duplicate-bar + delete-at-0 + filter-respecting select-all")
need('p.removeSiteKey(d, "dark")' in SDA
     and 'p.removeSiteKey(d, "desktop")' in SDK,
     "E3 Turn all OFF = THE RESET (removeSiteKey, never explicit false)")
need('prefs.set("darkEngineE2", nativeOn);' in APP
     and 'prefs.set("darkReaderStyle", !nativeOn);' in APP
     and 'public boolean darkEngineE2() { return b("darkEngineE2", true); }'
         in PREFS,
     "E4 the engine row's PAIR law + the E2 default true")

print("F. THE VERSION STAMP + THE WIRING")
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "F1 the source of truth: build.gradle 232 / 1.4.37-beta117")
need(('CHG.find("## [1.4.37-' in rd("scripts/test_v1505.py"))
     or ('"## [1.4.37-beta69]" in CHG' in rd("scripts/test_v1505.py")),
     "F2 test_v1505's beta-entry pins ride CHANGELOG.md")
need('"versionCode 266" in GR' in rd("scripts/test_beta97_round.py")
     and '"versionCode 266" in GR' in rd("scripts/test_beta98_round.py")
     and '"versionCode 266" in GR' in rd("scripts/test_beta99_round.py"),
     "F3 the feat gates ride the WIP numbering (232/beta85)")
need("python3 scripts/test_v1506.py" in REL,
     "F4 this rung wired into release.sh (after test_v1505, before the "
     "feat family)")
need("python3 scripts/test_beta97_round.py" in REL
     and "python3 scripts/test_shield_compat.py" in REL
     and "python3 scripts/test_side_downloads_fix.py" in REL,
     "F5 the feat gate family rides the ladder")
if SWEEP:
    need('old_code, new_code = "231", "232"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta84", "1.4.37-beta85"' in SWEEP,
         "F6 the sweep rides the 231->232 pins")
    need('"1505")]' in SWEEP,
         "F7 the sweep FREEZES its predecessor (1505 untouched — the frozen-"
         "sweep law)")
    need("instant_load_probe_beta85.py" in SWEEP
         and "instant_load_probe_beta84.py" in SWEEP,
         "F8 the sweep carries the F-run probe re-point family")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "F9 the RED transcript rides scripts/v1437b85/red_merge_tactile_"
     "probe.txt (the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F10 the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")
need(WF == rd("scripts/ci/release.yml"),
     "F11 the two workflow copies stay byte-identical (the beta81 law)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta85 merge + tactile + stay-open + stable-only gate: "
      "PASS (178th rung)")
