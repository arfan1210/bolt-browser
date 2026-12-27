#!/usr/bin/env python3
"""instant_load_probe_beta83.py — v1.4.37-beta83 THE UNIVERSAL PRESS
RESTORE + THE BATCH/MULTI-SELECT + THE DOWNLOAD CAPS REMOVED + THE
PER-SITE DESKTOP MANAGE LIST round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta82 tree (the tag
v1.4.37-beta82 = 73af327's code tree: NO PressFx.kt, NO BatchBar.kt, the
BaseListActivity selection law absent, the DownloadEngine 200-entry
history cap still live, NO SiteDesktopActivity, NO removeSiteKey /
removeHistoryUrls / deleteWithFile / removeEntries APIs, the version pins
read 229/1.4.37-beta82, no About beta83 entry, no test_v1504 rung) /
GREEN on this tree.

The round (the task book of 2026-12-26): (0) the universal press
restore — ONE observe-only press helper (PressFx) wired through the
shared builders so every pressable visibly registers again; (1) the
shared batch/multi-select law on every user-managed list; (2) the
downloads batch + delete (entry + partial + THE STORED FILE) + the
200-entry history cap REMOVED (+ the honest finding: no per-day /
per-session count limit exists in the live tree); (3) the per-site
DESKTOP manage list (NEW) under Appearance; (4) the per-site DARK batch;
(5) Bookmarks / History / Watch Later / Recently Closed batch + delete +
select-all. Every beta69-82 law rides untouched (the preservation list).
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


def rdx(p):
    fp = os.path.join(ROOT, p)
    return open(fp, encoding="utf8", errors="replace").read() if os.path.isfile(fp) else ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
UI = rd("app/src/main/java/com/bolt/browser/util/Ui.java")
PFX = rdx("app/src/main/java/com/bolt/browser/util/PressFx.kt")
BB = rdx("app/src/main/java/com/bolt/browser/util/BatchBar.kt")
BL = rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
EN = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
DLA = rd("app/src/main/java/com/bolt/browser/ui/DownloadsActivity.java")
DLAD = rd("app/src/main/java/com/bolt/browser/ui/DlAdapter.kt")
SDA = rdx("app/src/main/java/com/bolt/browser/ui/SiteDarkActivity.kt")
SDX = rdx("app/src/main/java/com/bolt/browser/ui/SiteDesktopActivity.kt")
BM = rd("app/src/main/java/com/bolt/browser/ui/BookmarksActivity.java")
HA = rd("app/src/main/java/com/bolt/browser/ui/HistoryActivity.java")
WL = rd("app/src/main/java/com/bolt/browser/ui/WatchLaterActivity.kt")
TT = rd("app/src/main/java/com/bolt/browser/ui/TabTrashActivity.kt")
TTS = rd("app/src/main/java/com/bolt/browser/util/TabTrash.kt")
ZSA = rd("app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
KT = rdx("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
MF = rd("app/src/main/AndroidManifest.xml")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")

print("== A. THE UNIVERSAL PRESS RESTORE (PressFx, observe-only) ==")
need(PFX != "" and "object PressFx" in PFX
     and "package com.bolt.browser.util" in PFX,
     "A1 PressFx.kt rides com.bolt.browser.util (the ONE observer helper)")
need("fun reserve(v: View?)" in PFX and "fun attach(v: View?)" in PFX
     and "fun attachTree(root: View?)" in PFX,
     "A2 the three doors: attach / attachTree / reserve (the clobber escape)")
need("Motion.ms(view.context, 110L)" in PFX
     and "Motion.ms(view.context, 160L)" in PFX
     and "OvershootInterpolator(1.35f)" in PFX,
     "A3 the Motion-scaled durations (110/160ms base; the Off tier snaps) "
     "+ the spring restore (the house beta7 overshoot law)")
need("scaleX(0.92f).scaleY(0.92f)" in PFX and "alpha(0.72f)" in PFX,
     "A4 the pressed state: scale 0.92 + alpha 0.72 (theme-aware — both "
     "skins read it)")
need("HapticFeedbackConstants.KEYBOARD_TAP" in PFX
     and "if (Prefs.get(view.context).haptics())" in PFX,
     "A5 the KEYBOARD_TAP haptic GATED on the haptics pref (the Ui.tap gate)")
need("false   // OBSERVE ONLY" in PFX,
     "A6 the listener RETURNS FALSE — observe-only: click + long-press "
     "survive untouched")
need("if (v is EditText) return" in PFX,
     "A7 EditTexts are skipped (a field that scales per keystroke reads "
     "as a glitch)")
need("java.util.WeakHashMap<View, Boolean>" in PFX,
     "A8 the WeakHashMap guard sets (recycled views never re-attach; dead "
     "views collect)")

print("== B. THE PRESS WIRING (the shared builders + the reservations) ==")
need(UI.count("PressFx.attachTree(body);") >= 5,
     "B1 the sheet funnels: every Ui sheet body (notice / form / input / "
     "choice / colors) carries attachTree")
need("PressFx.attach(iv);" in UI,
     "B2 the iconify funnel attaches every iconified view")
need("PressFx.reserve(this);" in UI
     and BA.count("com.bolt.browser.util.PressFx.reserve(") >= 9
     and "com.bolt.browser.util.PressFx.attachTree(flRoot);" in BA,
     "B3 SwipeDismissLayout reserves itself + BrowserActivity reserves the "
     "nine house-press bar buttons + the FAB, then attachTree(flRoot)")
need("PressFx.reserve(this)" in KT,
     "B4 ShieldLevelControl reserves itself (its own tap/drag machine "
     "survives every attachTree walk)")
need("com.bolt.browser.util.PressFx.attachTree(lay);" in BA,
     "B5 the omnibox sheet gets its own attachTree")
need("PressFx.attach(v);" in BL and "PressFx.attachTree(findViewById(android.R.id.content))" in BL,
     "B6 every BaseListActivity row + the screen chrome (the onResume pass)")
need("com.bolt.browser.util.PressFx.attach(v)" in DLAD
     and "com.bolt.browser.util.PressFx.attachTree(body)" in DLAD,
     "B7 the DlAdapter row/card holders + the DlSheet body")
need("com.bolt.browser.util.PressFx.attach(row)" in ZSA,
     "B8 every ZenSubActivity zenRowCard row")
need("com.bolt.browser.util.PressFx.attachTree(\n                    findViewById(android.R.id.content));" in AP,
     "B9 the Appearance column (the two per-site manager rows ride it)")
need("MenuCards.press(cell);" in UI,
     "B10 the house press listeners WIN (zenTile/zenBarTile/actionSheet "
     "keep MenuCards.press — PressFx never clobbers them)")

print("== C. THE SHARED BATCH/MULTI-SELECT LAW ==")
need(BB != "" and "object BatchBar" in BB and "fun show(" in BB
     and "fun update(" in BB and "fun hide(" in BB,
     "C1 BatchBar.kt — the shared bottom action bar (count + SELECT ALL / "
     "CLEAR / DELETE)")
need("Ui.askSheet(act, \"Delete $n $noun?\"" in BB,
     "C2 the destructive DELETE asks FIRST (the TabTrash Empty-Trash "
     "precedent — a sweep never rides a bare tap)")
need("protected boolean batchSelectEnabled()" in BL
     and "protected void onDeleteSelected(List<Object> keys)" in BL
     and "protected void enterSelection(Object firstKey)" in BL
     and "protected void toggleSel(Object k)" in BL
     and "protected void runSelectAll()" in BL
     and "protected void exitSelection()" in BL
     and "protected void addSelectButton()" in BL
     and "public Object key;" in BL,
     "C3 the BaseListActivity selection law (Row.key + the machine + the "
     "header Select door)")
need("if (selMode && r.key != null) {" in BL
     and "mark.setImageResource(R.drawable.ic_check);" in BL
     and "h.itemView.setOnClickListener(v -> toggleSel(r.key));" in BL,
     "C4 the selection shape: the check mark in the end slot (the radio "
     "row's own pattern) + tap-to-toggle")
need("if (!selMode && r.key != null && r.longClick == null" in BL
     and "batchSelectEnabled()) {" in BL,
     "C5 the long-press ENTRY only where no long-press menu existed "
     "(the bookmarks' options sheet is preserved)")
need("if (selMode) { exitSelection(); return; }" in BL,
     "C6 the clean exit: back exits a live selection FIRST")
need("if (selMode && r.key != null) {\n                // keep the toggleSel listener" in BL,
     "C7 the single-tap law: the normal click wiring never overwrites the "
     "toggle listener while selecting")
need("batchSelectEnabled() { return true; }" in HA
     and "batchSelectEnabled() { return true; }" in BM
     and "batchSelectEnabled(): Boolean = true" in SDA
     and "batchSelectEnabled(): Boolean = true" in SDX,
     "C8 the opt-ins: History + Bookmarks + SiteDark + SiteDesktop")

print("== D. THE DOWNLOADS (batch + delete + the caps) ==")
need("while (a.length() > 200)" not in EN
     and "THE HISTORY CAP RETIRED" in EN,
     "D1 the 200-entry history cap is REMOVED (the registry persists whole)")
need("deleteWithFile" in EN and 'getContentResolver().delete(u, null, null)' in EN,
     "D2 deleteWithFile: entry + partial + THE STORED FILE (the old single "
     "delete left the file on disk)")
need("MAX_PARALLEL = 3" in EN and "per-day" not in EN.lower()
     and "perday" not in EN.lower() and "per_session" not in EN.lower(),
     "D3 the honest finding rides the round record: NO per-day / per-session "
     "count limit exists in the live tree (MAX_PARALLEL=3 is concurrent "
     "workers, not a count cap)")
need("selMode" in DLAD and "fun toggleSel(id: Long)" in DLAD
     and "fun selectAllVisible()" in DLAD,
     "D4 the DlAdapter selection (toggle + select-all; the long-press "
     "DlSheet stays)")
need("buildSelectButton" in DLA and "enterDlSelection" in DLA
     and "runDlDelete" in DLA and "downloads and their files" in DLA,
     "D5 the DownloadsActivity batch (header Select + the bar + the "
     "deleteWithFile sweep)")
need("h.itemView.alpha = if (selIds.contains(d.id)) 1f else 0.45f" in DLAD,
     "D6 the selection shape on the grid: selected full-alpha, the rest dim")

print("== E. THE PER-SITE MANAGE LISTS (desktop NEW + dark batch) ==")
need(SDX != "" and 'class SiteDesktopActivity : BaseListActivity()' in SDX
     and 'p.siteKeysWith("desktop")' in SDX
     and 'removeSiteKey(k, "desktop")' in SDX,
     "E1 SiteDesktopActivity (NEW): every host with a desktop override, "
     "batch delete returns each site to the global default")
need(".ui.SiteDesktopActivity" in MF,
     "E2 the manifest registration")
need('"Desktop sites"' in AP and "SiteDesktopActivity.count(this)" in AP
     and "SiteDesktopActivity.launch(this)" in AP,
     "E3 the Appearance row (under Darken websites, the SiteDark row's own "
     "shape)")
need('removeSiteKey(k, "dark")' in SDA and "key = d" in SDA,
     "E4 the per-site DARK batch (removeSiteKey — return-to-default)")
need("public boolean removeSiteKey(String domain, String key)" in PR
     and 'if (o.length() == 0) sites.remove(domain);' in PR,
     "E5 the Prefs.removeSiteKey door (an emptied site object never lingers)")

print("== F. THE OTHER LISTS (bookmarks / history / watch later / trash) ==")
need("removeHistoryUrls" in PR and "removeHistoryUrls(urls)" in HA,
     "F1 History batch delete (the new Prefs.removeHistoryUrls)")
need("prefs.removeBookmark((String) k)" in BM and "addSelectButton();" in BM,
     "F2 Bookmarks batch delete (removeBookmark loop + the header Select)")
need("enterSelection" in WL and "WatchLater.remove(this, u)" in WL
     and '"Select items"' in WL,
     "F3 Watch Later batch (Select door + the remove sweep)")
need("fun removeEntries(c: Context, pairs: List<Pair<String, Long>>)" in TTS
     and "TabTrash.removeEntries(this, pairs)" in TT
     and '"Select items"' in TT,
     "F4 Recently Closed batch (the ONE-CYCLE removeEntries door — the "
     "beta17 write-behind law)")

print("== G. THE VERSION PINS + THE PRESERVATION ==")
need("versionCode 230" in GRADLE and 'versionName "1.4.37-beta83"' in GRADLE,
     "G1 versionCode 230 / versionName 1.4.37-beta83")
need(chg85.find("## [1.4.37-beta83]") != -1  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta83]") < chg85.find("## [1.4.37-beta82]"),
     "G2 the About beta83 entry at [0], beta82 slid to [1]")
need("Dark engine" in AP and AP.count("diagInstrument") >= 2,
     "G3 the preservation list rides (dark engine + the field diagnostics)")
need("protected View shieldPillHeader(long all, String saved)" in BA,
     "G4 the beta82 shield pill untouched")
need("tm.groupsInFirstMemberOrder()" in BA,
     "G5 the beta82 flattened swipe walk untouched")
need('"adshield", "barpos", "desktop",' in rd(
        "app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "G6 the beta82 fresh-install twelve untouched")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta83 press-restore + batch-select + caps-removed + "
      "per-site-manage probe: PASS")
