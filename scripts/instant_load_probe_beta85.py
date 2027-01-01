#!/usr/bin/env python3
"""instant_load_probe_beta85.py — v1.4.37-beta85 THE feat->wip TRUE 3-WAY
MERGE + THE TACTILE SLIDER + THE STAY-OPEN COMMIT + THE STABLE-ONLY ARRAY
RETIREMENT round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta84 tree (the tag
v1.4.37-beta84's code tree: version pins read 231/1.4.37-beta84, the
90-item about_changelog array carries the beta entries, no
pillScale/thumbGrow/CONFIRM/reloadIfLiveKeepSheet/Sfx-TICK/PressFx
reserves, no test_v1506, the feat gates pin the side chain's vc244, no
beta85 CHANGELOG entry) / GREEN on this tree.

The round (the task book of 2026-12-27): (A) the P0 merge's keep-list
wiring — the interception ORDER law (feat stealth/UpFiles FIRST, then
wip's fastAllow), the single feat picker path + wip clickCounterJs, the
container cookie (buildWeb -> cookieManagerFor(profileId)), the one
download selection machine, the WIP notification set; (B) the P1
tactile slider (thumb grow+spring, groove highlight, firmer commit
haptic, soft detent tick, performClick/a11y) + the STAY-OPEN law (the
beta8 menuAction auto-close exempts the shield level commit); (C) the
PressFx reserve-before-attachTree law; (D) the P2 STABLE-ONLY array
retirement ([63..73] -> [0..10] content-identical, the beta entries to
CHANGELOG.md) + the 232/beta85 version stamp."""
import os
import re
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
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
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
V1505 = rd("scripts/test_v1505.py")
B97 = rdx("scripts/test_beta97_round.py")
B98 = rdx("scripts/test_beta98_round.py")
B99 = rdx("scripts/test_beta99_round.py")

print("== A. THE MERGE WIRING (the P0 keep-list laws) ==")
# A1 THE INTERCEPTION ORDER LAW: feat's stealth/UpFiles leg rides FIRST,
# then wip's beta79 consult fast-path (fastAllow) — byte order decides.
si = BA.find("boolean stealth = com.bolt.browser.util.TunnelBlock")
fi = BA.find("FilterEngine.get().fastAllow(url, reqHost,")
need(si != -1 and fi != -1 and si < fi,
     "A1 the interception ORDER: the stealth/UpFiles leg rides BEFORE the "
     "fastAllow consult (feat first, wip after — the keep-list law)")
need("upfilesNeedsReal(reqHost)" in BA,
     "A2 feat's UpFiles must-be-real set survives the merge")
# A3 THE SINGLE PICKER PATH: feat's picker + the wip click-counter core
need("protected void startZapPicker()" in BA
     and "window.__boltZap&&window.__boltZap(true)" in BA
     and "prefs.elementBlockerEnabled()" in BA,
     "A3 the single feat picker path (one startZapPicker, gated on the "
     "element blocker)")
need(BA.count("startZapPicker") == 2,
     "A4 ONE picker entry (the definition + its one menu row — no second "
     "path)")
need("clickCounterJs() + \"\\n\"" in MH,
     "A5 wip's clickCounterJs rides the MediaHook core() (the beta73 law)")
need("s.id='bolt-adcss'" in MH and "new MutationObserver" in MH,
     "A6 feat's first-frame cosmetic door (beta97/98) rides the core")
# A7 THE CONTAINER COOKIE
need("CookieManager cm = cookieManagerFor(profileId);" in TAB,
     "A7 buildWeb wires the container CookieManager (cookieManagerFor("
     "profileId) — the beta83 container law)")
# A8 THE FILTER ENGINE SHAPE
need("public boolean fastAllow(" in FE,
     "A8 wip's fastAllow consult rides the FEAT-start engine")
need("AD-NETWORK HOST SET IS RETIRED" in FE,
     "A9 the content-integrity law (no ADNET set on the merged engine)")
# A10 THE DOWNLOAD MACHINE
need("public void deleteWithFile(long id)" in EN
     and "it.cancelReq = true;" in EN,
     "A10 deleteWithFile + the beta85 cancel-then-remove (a running/queued "
     "row cancels THEN leaves)")
need("could not delete " in EN and "grant is gone" in EN,
     "A11 the SAF-failure toast (bounded — the row still goes)")
need("isSelecting/isSelected/onToggleSelect" in DLA
     or "isSelecting" in DLA,
     "A12 the ONE download selection state (feat's Host machine; wip's "
     "duplicate retired)")
need("selBtn + BatchBar.show" in DLJ and "RETIRED here" in DLJ,
     "A13 DownloadsActivity rides the ONE bar (the duplicate machine "
     "retired)")
# A14 THE WIP NOTIFICATION SET (the beta84 law, carried through the merge)
need(".setSmallIcon(R.drawable.ic_notif_bolt)" in MCS
     and ".setSmallIcon(R.drawable.ic_notif_bolt)" in MW,
     "A14 the WIP notif set rides the merge (smallIcon = the white Bolt "
     "mark)")
need("R.drawable.ic_notify_media" not in MCS + MW
     and "R.drawable.ic_ntf_" not in MCS,
     "A15 feat's clobbered icon family feeds NOTHING (the ic_notif_* law)")
need("private Bitmap boltLogo()" in MCS
     and ".setLargeIcon(art != null ? art : boltLogo())" in MCS,
     "A16 the large-icon logo fallback survives the merge")
# A17 THE MANIFEST
need("${applicationId}" in MANI,
     "A17 the feat ${applicationId} authorities/affinity ride the manifest")

print("== B. THE TACTILE SLIDER + THE STAY-OPEN LAW (P1) ==")
need("private var pillScale = 1f" in SLC
     and "thumbGrow(1.06f, false)" in SLC
     and "thumbGrow(1f, true)" in SLC
     and "OvershootInterpolator(2f)" in SLC,
     "B1 the thumb grow 1.06x + the spring home (Motion-scaled)")
need("HapticFeedbackConstants.CONFIRM" in SLC
     and "HapticFeedbackConstants.VIRTUAL_KEY" in SLC,
     "B2 the FIRMER commit haptic (CONFIRM on API 30+, VIRTUAL_KEY below)")
need("override fun performClick(): Boolean" in SLC
     and "isClickable = true" in SLC
     and "announceForAccessibility" in SLC,
     "B3 performClick + the a11y announce (the ONE commit door)")
need("LightningFx.Sfx" in SLC and "Mode.TICK" in SLC,
     "B4 the soft detent tick rides the crossings (uiSounds-gated)")
need("Mode.TICK" in LFX and "private fun synthTick(" in LFX
     and "soundIds" in LFX,
     "B5 Sfx carries the TICK mode + the per-mode cache (the first-mode-"
     "wins corpse fixed)")
need("protected void reloadIfLiveKeepSheet()" in BA
     and "reloadIfLiveKeepSheet()" in BA
     and "dismissAllOverlays" not in BA.split("protected void reloadIfLiveKeepSheet()")[1].split("protected void")[0],
     "B6 THE STAY-OPEN RELOAD exists and never dismisses overlays")
need("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLiveKeepSheet();"
     in BA,
     "B7 the pill commit rides the stay-open door (the beta8 menuAction "
     "auto-close EXEMPTS the level commit)")
need("Motion.ms(" in BA and "badge.animate().alpha(1f)" in BA,
     "B8 the badge's live crossfade + scale-pop (Motion-scaled)")

print("== C. THE PRESSFX RESERVE LAW (reserve-before-attachTree) ==")
need("PressFx.reserve(this)" in SLC,
     "C1 ShieldLevelControl self-reserves (the beta83 law, kept)")
need(BA.count("PressFx.reserve(w)") >= 2,
     "C2 BOTH WebView recorders reserve (showTab + the warm twin)")
need("PressFx.reserve(divider)" in BA,
     "C3 the split divider's drag feed reserves")
need("PressFx.reserve(focusPair[k])" in BA,
     "C4 the split panes' focus routers reserve")
need("PressFx.reserve(ov)" in BA,
     "C5 the drag-shield overlay reserves")
need("reserveSelf" in MAC and "PressFx.reserve(this)" in MAC,
     "C6 fl_content self-reserves (attachTree walks it every cold start)")
need("PressFx.reserve(sb)" in STK,
     "C7 SkipTune's SeekBars reserve")

print("== D. THE STABLE-ONLY ARRAY RETIREMENT (P2) ==")
m = re.search(r'<string-array name="about_changelog">(.*?)</string-array>',
              STRS, re.S)
arr = re.findall(r"<item>(.*?)</item>", m.group(1), re.S) if m else []
need(len(arr) == 27 and arr[0].startswith("1.4.19|")
     and arr[10].startswith("1.4.9|") and arr[26].startswith("1.3.94|"),
     "D1 the 27-entry STABLE-ONLY array (the era zone [0..10] + the deep "
     "tail [11..26])")
need(not any("|1.4.37-beta" in e for e in arr)
     and not any(e.startswith("1.4.37-beta118") for e in arr)
     and not any(e.startswith("1.4.36|") for e in arr),
     "D2 NO beta entry + NO modern entry rides the array (they live in "
     "CHANGELOG.md)")
need("THE STABLE-ONLY ARRAY RETIREMENT" in STRS and "[0..10]" in STRS,
     "D3 the retirement's banner law rides the array head")
need("for (e in entries.take(9))" in AB,
     "D4 the nine-line law rides (the newest nine stables render)")
need("1.4.37-beta84|" not in STRS,
     "D5 the beta84 entry left the array (retired to CHANGELOG.md)")
# D6: the era rungs' pins ride the new zone content-identical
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
     "D6 the era rungs' pins ride the [0..10] zone (14+ files, "
     "content-identical)")

print("== E. THE VERSION STAMP + THE FEAT FAMILY ==")
need("versionCode 232" in GRADLE
     and 'versionName "1.4.37-beta85"' in GRADLE,
     "E1 build.gradle 232 / 1.4.37-beta85 (the WIP numbering law — the "
     "side chain's vc244 never constrained the main package)")
need(CHG.startswith("# Changelog\n\n## [1.4.37-beta85]"),
     "E2 the CHANGELOG top is the beta85 section (beta entries live here "
     "only — the dec-4 law)")
need('"versionCode 232" in GR' in B97 and '"versionCode 232" in GR' in B98
     and '"versionCode 232" in GR' in B99,
     "E3 the feat gates re-point onto 232 (the WIP numbering law)")
need('"versionCode 244" in GR' not in B97 + B98 + B99,
     "E4 the side chain's vc244 pins are gone from the feat gates")
need('CHG.find("## [1.4.37-' in V1505
     or '"## [1.4.37-beta69]" in CHG' in V1505,
     "E5 test_v1505's own beta-entry pins ride CHANGELOG.md")
need("python3 scripts/test_v1506.py" in REL,
     "E6 the round rung rides the ladder (wired after test_v1505)")
need("python3 scripts/test_beta97_round.py" in REL
     and "python3 scripts/test_shield_compat.py" in REL,
     "E7 the feat gate family rides the ladder")
need(os.path.isfile(os.path.join(ROOT, "scripts/repin_gates_1506.py")),
     "E8 the round's sweep exists (repin_gates_1506 — 231->232)")
need(os.path.isfile(os.path.join(ROOT, "scripts/test_v1506.py")),
     "E9 the round gate exists (test_v1506)")

print("== F. THE ALSO-FIXES (the P1 hygiene family) ==")
need("public boolean removeBookmark(String url)" in PREFS
     and "if (prefs.removeBookmark((String) k)) n++;" in BKJ,
     "F1 removeBookmark ANSWERS — the Bookmarks toast counts only SUCCESS")
need("if (selBar != null) return;" in BLA,
     "F2 the duplicate-bar guard (one BatchBar, ever)")
need("if (selKeys.isEmpty()) return;" in BLA,
     "F3 the delete-at-0 guard")
need("for (Object o : items)" in BLA,
     "F4 select-all walks the RENDERED rows (the search filter respected)")
need('p.removeSiteKey(d, "dark")' in SDA
     and 'p.removeSiteKey(d, "desktop")' in SDK,
     "F5 Turn all OFF = THE RESET (overrides removed, never written "
     "false — dec 8)")
need('prefs.set("darkEngineE2", nativeOn);' in APP
     and 'prefs.set("darkReaderStyle", !nativeOn);' in APP,
     "F6 the engine row's PAIR law (one row, two prefs, no contradiction)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in PREFS,
     "F7 the E2 native default stays true")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta85 merge + tactile + stay-open + stable-only gate: "
      "GREEN (the probe)")
