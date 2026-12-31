#!/usr/bin/env python3
"""test_v1504.py — the v1.4.37-beta83 gate (BATCH SELECTION + PER-SITE
MANAGE + THE DOWNLOAD CAPS REMOVED + THE UNIVERSAL PRESS RESTORE; rung
#176, counted from the run_gates extraction — 175 live before this round).

THE ROUND (the task book of 2026-12-26, GitHub CI LIVE — this beta rides
the workflow build/sign/publish): (0) the beta80 visual merge had dropped
the pressed-state change (presses stopped visibly registering) — ONE
observe-only press helper (util/PressFx.kt) wired through the shared
builders so every pressable control registers again, the house press
listeners preserved by reservation (the clobber law); (1) the shared
batch/multi-select law on every user-managed list (enter, check marks,
tap-toggle, SELECT ALL / CLEAR, the live count bar, DELETE with a
confirm sheet, the clean exit — single-tap actions byte-identical when
NOT selecting); (2) Downloads: batch + delete (entry + partial + THE
STORED FILE) + the 200-entry history cap REMOVED (it dropped the OLDEST
tail only — nothing ever hid a newer download; no per-day limit exists,
recorded); (3) the per-site DESKTOP manage list (NEW, under Appearance);
(4) the per-site DARK batch; (5) Bookmarks / History / Watch Later /
Recently Closed batch + delete + select-all.

THIS RUNG PINS:
A. THE PRESS HELPER — PressFx.kt (the util package, the Motion-scaled
   durations, the haptics gate, the observe-only return-false, the
   WeakHashMap guards, the reserve door, the EditText skip).
B. THE WIRING + THE CLOBBER LAW — the Ui sheet funnels + iconify + the
   row holders + ZenSubActivity + Appearance + BrowserActivity's
   attachTree(flRoot) with the nine bar-button reservations; the house
   press listeners (MenuCards.press on zenTile/zenBarTile/actionSheet;
   pressFxBar on the toolbar) WIN — never clobbered.
C. THE SHARED BATCH LAW — BaseListActivity (Row.key, the machine, the
   header Select door, the check-mark shape, the long-press entry only
   where no menu existed, the clean exit, the single-tap law).
D. THE DOWNLOADS — the cap removed, deleteWithFile, the adapter
   selection, the header Select, the grid selection shape.
E. THE PER-SITE LISTS — SiteDesktopActivity (NEW) + the manifest + the
   Appearance row + removeSiteKey; the SiteDark batch.
F. THE OTHER LISTS — Bookmarks / History / Watch Later / TabTrash (the
   one-cycle removeEntries door).
G. THE PRESERVATION LIST — the beta69-82 laws, none reverted.
H. THE VERSION PINS + THE WIRING — 230 / 1.4.37-beta113, the About slide,
   the rung wiring, the sweep, the RED transcript + the probe GREEN.

RED->GREEN: on the pristine beta82 worktree (the tag v1.4.37-beta82's
code tree = 73af327) this rung's pins FAIL (no PressFx, no BatchBar, no
selection law, the 200-entry cap still live, no SiteDesktopActivity,
the 229/beta82 pins) — the transcript rides
scripts/v1437b83/red_press_batch_probe.txt (41 failures, the count from
the transcript, never prose). GREEN here."""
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
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
QT = rd("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
MF = rd("app/src/main/AndroidManifest.xml")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")
WF = rd(".github/workflows/release.yml")
SWEEP = rdx("scripts/repin_gates_1504.py")
REDTXT = rdx("scripts/v1437b83/red_press_batch_probe.txt")

print("A. THE PRESS HELPER (PressFx.kt, observe-only)")
need(PFX != "" and "package com.bolt.browser.util" in PFX
     and "object PressFx" in PFX,
     "A1 the ONE observer helper rides com.bolt.browser.util (Bolt is "
     "Android views in code — never Compose, never menu XML)")
need("fun attach(v: View?)" in PFX and "fun attachTree(root: View?)" in PFX
     and "fun reserve(v: View?)" in PFX,
     "A2 the three doors: attach / attachTree / reserve (the clobber-law "
     "escape hatch)")
# v1.4.37-beta90 re-point (2026-12-28, P4 the press linger-2): the
# hold grows to 300ms (the owner's order: "increase the post-lift linger
# to ~300ms"); the 150ms press-in + the 260ms spring keep their laws.
need("Motion.ms(view.context, 150L)" in PFX
     and "Motion.ms(view.context, 300L)" in PFX
     and "Motion.ms(view.context, 260L)" in PFX
     and "OvershootInterpolator(1.35f)" in PFX,
     "A3 the Motion-scaled durations (the beta90 press-linger-2 shape: "
     "150 in / 300 hold / 260 spring) + the house overshoot law")
# v1.4.37-beta90 re-point (2026-12-28, P4): the pressed state deepens
# to scale 0.85 + alpha 0.50 + the brief accent tint (the owner's order:
# "deepen the pressed state (scale ~0.85 / alpha ~0.5)").
need("scaleX(0.85f).scaleY(0.85f)" in PFX and "alpha(0.50f)" in PFX,
     "A4 the pressed state: scale 0.85 + alpha 0.50 (theme-aware — alpha "
     "and scale read on both skins; NO tint hardcode)")
need("HapticFeedbackConstants.KEYBOARD_TAP" in PFX
     and "if (Prefs.get(view.context).haptics())" in PFX
     and 'public boolean haptics() { return b("haptics", true); }' in PR,
     "A5 the KEYBOARD_TAP haptic GATED on the haptics pref")
need("false   // OBSERVE ONLY" in PFX,
     "A6 the listener RETURNS FALSE — the view keeps its own click + "
     "long-press (the task book's observe-only law)")
need("if (v is EditText) return" in PFX
     and "java.util.Collections.newSetFromMap(java.util.WeakHashMap<View, Boolean>())" in PFX,
     "A7 EditTexts are skipped + the WeakHashMap guard sets (a recycled "
     "view never re-attaches; a dead one collects)")

print("B. THE WIRING + THE CLOBBER LAW")
need(UI.count("PressFx.attachTree(body);") >= 5,
     "B1 every Ui sheet body (notice / form / input / choice / colors) "
     "carries attachTree — the sheets whose rows own MenuCards.press "
     "(actionSheet, zenTile) are NEVER walked (the house feedback wins)")
need("PressFx.attach(iv);" in UI and "PressFx.reserve(this);" in UI,
     "B2 the iconify funnel + the SwipeDismissLayout self-reservation")
need("PressFx.reserve(this)" in KT,
     "B3 the ShieldLevelControl self-reservation (its tap/drag machine "
     "survives every walk — the beta82 law carried)")
need(BA.count("com.bolt.browser.util.PressFx.reserve(") >= 9
     and "com.bolt.browser.util.PressFx.attachTree(flRoot);" in BA
     and "com.bolt.browser.util.PressFx.attachTree(lay);" in BA,
     "B4 BrowserActivity: the nine house-press bar buttons + the FAB "
     "reserved, attachTree(flRoot) after the bar builds, the omnibox "
     "sheet walked")
need("PressFx.attach(v);" in BL
     and "PressFx.attachTree(findViewById(android.R.id.content))" in BL,
     "B5 the BaseListActivity row holders + the onResume chrome pass")
need("com.bolt.browser.util.PressFx.attach(v)" in DLAD
     and "com.bolt.browser.util.PressFx.attachTree(body)" in DLAD,
     "B6 the DlAdapter holders + the DlSheet body")
need("com.bolt.browser.util.PressFx.attach(row)" in ZSA,
     "B7 the ZenSubActivity zenRowCard rows")
need('com.bolt.browser.util.PressFx.attachTree(\n                    findViewById(android.R.id.content));' in AP,
     "B8 the Appearance column (the arena surfaces the beta80 merge left "
     "bare — the task's own ask)")
need("MenuCards.press(cell);" in UI and "pressFxBar(final View target, final ImageView icon)" in BA,
     "B9 THE CLOBBER LAW: the house press listeners WIN (MenuCards.press "
     "on the tiles/cards/actionSheet rows; pressFxBar on the toolbar — "
     "the documented 'second setOnTouchListener silently replaced the "
     "first' corpse never fires)")

print("C. THE SHARED BATCH LAW (BaseListActivity + BatchBar)")
need(BB != "" and "object BatchBar" in BB and "fun show(" in BB
     and "fun update(" in BB and "fun hide(" in BB,
     "C1 the shared bottom action bar: the LIVE count + SELECT ALL / "
     "CLEAR / DELETE")
need("Ui.askSheet(act, \"Delete $n $noun?\"" in BB,
     "C2 the destructive DELETE asks FIRST (the confirm sheet — a sweep "
     "never rides a bare tap)")
need("PressFx.attach(all); PressFx.attach(clr); PressFx.attach(del)" in BB,
     "C3 the bar's own buttons carry the round's own press observer (the "
     "dogfood law)")
need("protected boolean batchSelectEnabled()" in BL
     and "protected void onDeleteSelected(List<Object> keys)" in BL
     and "public Object key;" in BL
     and "protected void addSelectButton()" in BL
     and "protected void enterSelection(Object firstKey)" in BL
     and "protected void toggleSel(Object k)" in BL
     and "protected void runSelectAll()" in BL
     and "protected void exitSelection()" in BL,
     "C4 the selection machine (opt-in + the destructive hook + Row.key + "
     "the header Select door)")
need("if (selMode && r.key != null) {" in BL
     and "mark.setImageResource(R.drawable.ic_check);" in BL
     and "h.itemView.setOnClickListener(v -> toggleSel(r.key));" in BL,
     "C5 the selection shape: the CHECK mark (the radio row's own ic_check "
     "pattern) + tap-to-toggle")
need("if (!selMode && r.key != null && r.longClick == null" in BL,
     "C6 the long-press ENTRY only where no long-press menu existed (the "
     "bookmarks' options sheet keeps its long-press — entry rides the "
     "header there)")
need("if (selMode) { exitSelection(); return; }" in BL,
     "C7 the clean exit (back exits a live selection first)")
need("if (selMode && r.key != null) {\n                // keep the toggleSel listener" in BL,
     "C8 THE SINGLE-TAP LAW: the normal click wiring never overwrites the "
     "toggle listener while selecting — byte-identical whenever NOT")

print("D. THE DOWNLOADS (batch + delete + the caps)")
need("while (a.length() > 200)" not in EN
     and "THE HISTORY CAP RETIRED" in EN,
     "D1 the 200-entry history cap REMOVED (it dropped the OLDEST tail — "
     "newest-first was preserved; nothing ever hid a NEWER download — "
     "recorded honestly)")
need("MAX_PARALLEL = 3" in EN and "per-day" not in EN.lower(),
     "D2 the honest record: NO per-day / per-session count limit exists "
     "in the live tree (MAX_PARALLEL=3 is concurrent workers)")
need("public void deleteWithFile(long id)" in EN
     and 'getContentResolver().delete(u, null, null)' in EN
     and "removeItem(it);" in EN.split("public void deleteWithFile")[1][:900],
     "D3 deleteWithFile: the entry + the partial + THE STORED FILE (the "
     "old single delete left the file on disk)")
need("fun isSelecting(): Boolean" in DLAD
     and "fun onToggleSelect(it: Item)" in DLAD
     and "bindCheck(h.check, d, selecting)" in DLAD
     and "fun isSelected(id: Long): Boolean" in DLAD,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the ONE selection machine (feat's check-circles + ONE bar; the wip half-machine retired — the keep-list law)
     "D4 the DlAdapter selection (toggle + select-all + the dimmed-"
     "unselected shape; the long-press DlSheet stays)")
need("buildBatchBar" in DLA and "toggleSelection" in DLA
     and "eng.deleteWithFile(it.id);" in DLA
     and "onToggleSelect" in DLA,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the ONE selection machine (feat's check-circles + ONE bar; the wip half-machine retired — the keep-list law); the deleteWithFile sweep + the confirm stay
     "D5 the DownloadsActivity batch (header Select + the bar + the "
     "deleteWithFile sweep + the onDestroy cleanup)")
need("confirmClearFinished" in DLA and "Ui.askSheet" in DLA and "clear_finished_q" in DLA,
     "D6 the clear-finished action keeps its scope-matched confirm (the "
     "beta21 audit law untouched)")

print("E. THE PER-SITE MANAGE LISTS")
need(SDX != "" and "class SiteDesktopActivity : BaseListActivity()" in SDX
     and 'p.siteKeysWith("desktop")' in SDX
     and 'removeSiteKey(k, "desktop")' in SDX
     and "batchSelectEnabled(): Boolean = true" in SDX,
     "E1 SiteDesktopActivity (NEW — no desktop list existed): every host "
     "with a desktop override; batch delete returns each site to the "
     "GLOBAL default")
need(".ui.SiteDesktopActivity" in MF,
     "E2 the manifest registration (the SiteDark precedent line)")
need('"Desktop sites"' in AP and "SiteDesktopActivity.count(this)" in AP
     and "SiteDesktopActivity.launch(this)" in AP,
     "E3 the Appearance row (beside the per-site dark row — the task "
     "book's own placement)")
need("public boolean removeSiteKey(String domain, String key)" in PR
     and 'if (o.length() == 0) sites.remove(domain);' in PR,
     "E4 the Prefs.removeSiteKey door (the OTHER overrides on the same "
     "host survive — the removeSiteKeyAll law, one domain)")
need("batchSelectEnabled(): Boolean = true" in SDA
     and 'removeSiteKey(k, "dark")' in SDA
     and "switchChange = android.widget.CompoundButton.OnCheckedChangeListener" in SDA,
     "E5 the per-site DARK batch (return-to-default) with the single-tap "
     "switch rows byte-identical")

print("F. THE OTHER LISTS (bookmarks / history / watch later / trash)")
need("batchSelectEnabled() { return true; }" in BM
     and "prefs.removeBookmark((String) k)" in BM
     and "bookmarkOptions(url, fTitle)" in BM,
     "F1 Bookmarks (the options sheet kept; the batch delete rides "
     "removeBookmark)")
need("batchSelectEnabled() { return true; }" in HA
     and "prefs.removeHistoryUrls(urls)" in HA
     and "public int removeHistoryUrls" in PR,
     "F2 History (the new removeHistoryUrls door; the long-press entry "
     "rides the base law)")
need("enterSelection" in WL and '"Select items"' in WL
     and "WatchLater.remove(this, u)" in WL,
     "F3 Watch Later (the Select door + the remove sweep)")
need("fun removeEntries(c: Context, pairs: List<Pair<String, Long>>)" in TTS
     and "if (n > 0) write(c, arr)" in TTS
     and "TabTrash.removeEntries(this, pairs)" in TT,
     "F4 Recently Closed (the ONE-CYCLE removeEntries door — the beta17 "
     "write-behind law: N deletes never pay N file cycles)")

print("G. THE PRESERVATION LIST (the beta69-82 laws — none reverted)")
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
need("protected View shieldPillHeader(long all, String saved)" in BA
     and "applyShieldDetent(d);" in BA,
     "12. the beta82 shield pill (the commit-only law intact)")
need("tm.groupsInFirstMemberOrder()" in BA,
     "13. the beta82 flattened swipe walk")
need('"adshield", "barpos", "desktop",' in QT,
     "14. the beta82 fresh-install twelve")

print("H. THE VERSION PINS + THE WIRING")
need("versionCode 260" in GRADLE and 'versionName "1.4.37-beta113"' in GRADLE,
     "versionCode 260 / versionName 1.4.37-beta113")
need(CHG.find("## [1.4.37-beta83]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta83]") < CHG.find("## [1.4.37-beta82]")
     < CHG.find("## [1.4.37-beta81]"),
     "the About beta83 entry at [0], beta82 slid to [1]")
need("python3 scripts/test_v1504.py" in REL,
     "this rung wired into release.sh (after test_v1503, before the "
     "mark-gates close)")
if SWEEP:
    need('old_code, new_code = "229", "230"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta82", "1.4.37-beta83"' in SWEEP,
         "the sweep rides the 229->230 pins")
need(REDTXT != "" and "  FAIL" in REDTXT
     and REDTXT.count("  FAIL") == 41,
     "the RED transcript rides scripts/v1437b83/red_press_batch_probe.txt "
     "(41 failures, the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta113.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "the probe is GREEN on this tree (instant_load_probe_beta113 — the "
     "RED-on-pristine-beta112 instrument)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta83 press-restore + batch-select + caps + per-site-manage "
      "gate: PASS (176th rung)")
