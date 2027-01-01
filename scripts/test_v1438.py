#!/usr/bin/env python3
"""test_v1438.py — the v1.4.37-beta18 gate (THE 4×3 + FONTS + TAB-SAFETY +
EASIER-CLOSE + uBO ROUND; versionCode 263 / versionName "1.4.37-beta116").
The maintainer's round asks:

  A  P1 — THE 4×3 MATRIX LAW: "Lets make the quick settings 4*3 matrix
     instead, adjust the dimensions accordingly" — THREE rows per page;
     the tile HEIGHT derives from the WEIGHTED WIDTH (Ui.matrixTileW ~
     72dp), and the rise window retunes to 48-62% (+ a 360dp floor) so
     the tiles land ~72x72dp SQUARES (a 60-70% floor would have
     stretched the 3 rows into portrait rectangles). The default set
     trims 15 -> 11 + the pinned Customize = exactly ONE 4x3 page
     (Glass / Animations / Data saver / Duplicate retire to the pool),
     with the dated migration (a beta12..17 fifteen store rewrites
     once; the beta11 chain survives).
  B  P2 — THE SETTINGS-FONT FAMILY: "Maybe the font in deep settings
     could benefit from half point font size increase. Make an option
     in appearance to adjust fonts for site and browser settings
     separately." — BOTH settings surfaces render +0.5sp over the old
     15/13sp anatomy BY DEFAULT; Appearance -> Settings fonts carries
     TWO rows (browser tree vs site sheet), each a five-step picker
     (14 / 15 / 15.5 / 16.5 / 17.5sp), stored in tenths of an sp.
  C  P3 — THE TAB-SAFETY ROUND: "the close all tabs asks for
     confirmation which is good but close other tabs does not, which is
     bad. Also close tabs does not delete the tab groups." — close
     others rides the same Yes/No ask; THE GROUP-RESIDUE SWEEP deletes
     every folder whose members ALL died in a close pass (close(idx),
     closeOthers, closeAll) while a deliberately-CREATED empty folder
     survives.
  D  P4 — THE EASIER-CLOSE LAW: "The scroll down to close the menus
     still require too much of a swipe down to actually close." — the
     swipe-dismiss release verdict fires at 10% of the sheet (was 18%)
     and the fling door reads 1200px/s (was 1600).
  E  P5 — THE uBO ROUND ("start working on developing the adblock.
     Learn from ublock and add as many of it's features you can add to
     bolt from it at a built-in browser level like brave has."):
     SCRIPTLETS (##+js(name, args) — the property family at document
     start, the DOM family at ready + a bounded observer; 30 supported
     names, unknown names dropped at parse), the $redirect= NEUTERED
     RESOURCES (8 kinds served as typed WebResourceResponses — the
     empty-stub era ends), the ##^ HTML-filter skip, THE VERDICT API
     (one call answers allow / plain block / block + resource), the
     DOWNLOAD-ONLY LIST CATALOG (Peter Lowe + the uBO quick fixes,
     default OFF, no bundled asset — the size law untouched) and THE
     PER-PAGE BLOCK LOG (the site sheet's row; hosts + types only, the
     no-secret-diag law).

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import sys

FAILS = []


def read(p):
    try:
        return open(p, encoding="utf8").read()
    except Exception:
        return ""


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
QT = read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
QSE = read("app/src/main/java/com/bolt/browser/util/QsEditor.kt")
BASE = read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
DS = read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
SI = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
FL = read("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
US = read("app/src/main/java/com/bolt/browser/scripts/UserscriptsActivity.java")
AU = read("app/src/main/java/com/bolt/browser/ui/AuthenticatorActivity.java")
AA = read("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
SD = read("app/src/main/java/com/bolt/browser/ui/SiteDarkActivity.kt")
APPEAR = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
PREFS = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
TABSA = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
TM = read("app/src/main/java/com/bolt/browser/core/TabManager.java")
FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
CDS = read("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java")
GRADLE = read("app/build.gradle")
THIRD = read("THIRDPARTY.md")
MCS = read("app/src/main/java/com/bolt/browser/media/MediaControlService.java")

print("A. THE 4x3 MATRIX LAW (P1)")
print("-" * 64)
need("final int perPage = cols * 3;            // 3 rows, always" in BA,
     "the QS matrix page carries THREE rows (perPage = cols * 3 — the "
     "4x3 law)")
need("for (int r = 0; r < 3; r++) {   // v1.4.37-beta18 (P1): the 4×3 law"
     in BA,
     "the row loop renders THREE rows per page")
need("qsTileH = com.bolt.browser.util.Ui.matrixTileW(this);  // the square side"
     in BA,
     "qsTileH derives from the WEIGHTED WIDTH (Ui.matrixTileW — the tile "
     "lands square, ~72x72dp on a 360dp field)")
need("int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)" in BA
     and "if (!qsEditing) want += Fx.dp(this, 230)" in BA
     and "(int) (sH * 0.74f)), (int) (sH * 0.56f)" in BA
     and "Math.max(cap, Fx.dp(this, 360))" in BA,
     "the rise window retunes to the arena truth: 56-74% of the screen (beta80 re-point (2026-12-26, the arena visual merge))")
need('"theme", "fullscreen", "webdark", "night"' in QT
     and '"adshield", "barpos"' in QT,
     "the DEFAULT set trims to the eleven daily controls (Data saver "
     "joins Glass / Animations / Duplicate in the pool)")
need("THE TRIM: the four least-tapped tiles" in QT
     and "exactly one 4×3 page" in QT,
     "the default-set comment names the 4x3 one-page law (11 + Customize)")
need("static final String[] DEFAULT_BETA17 = {" in QT,
     "DEFAULT_BETA17: the beta12..17 fifteen, verbatim (the migration's "
     "comparison key)")
need("raw.equals(old11.toString()) || raw.equals(old17.toString())" in QT
     and "THE 4×3 MIGRATION" in QT,
     "the dated migration chain: a beta11 OR beta12..17 default store "
     "rewrites to the beta18 eleven once (an explicit pick never matches)")
need('"theme", "fullscreen", "glass", "anim"' in QT,
     "the beta11/beta17 comparison keys keep their verbatim arrays "
     "(the never-dropped history law)")

print("B. THE SETTINGS-FONT FAMILY (P2)")
print("-" * 64)
need('public int fontBoostBrowser() { return i("fontBoostBrowser", 5); }'
     in PREFS
     and 'public int fontBoostSite() { return i("fontBoostSite", 5); }'
     in PREFS,
     "the two font offsets ride Prefs with the +0.5sp DEFAULT (5 tenths "
     "— the half-point ask, on by default)")
need("protected boolean settingsFontTree() { return false; }" in BASE
     and "boost = prefs.fontBoostBrowser() / 10f" in BASE
     and "h.title.setTextSize(15f + boost)" in BASE
     and "h.section.setTextSize(14f + boost)" in BASE,
     "BaseList: the settings screens' rows + labels ride the boost; "
     "content lists keep the canonical anatomy")
need("protected boolean settingsFontTree() { return true; }" in SI
     and "protected boolean settingsFontTree() { return true; }" in DS,
     "the deep tree + its category screens declare the settings scope")
need("protected boolean settingsFontTree() { return true; }" in FL
     and "protected boolean settingsFontTree() { return true; }" in US,
     "Filter Lists + Userscripts declare the settings scope")
need("protected boolean settingsFontTree() { return true; }" in AU,
     "the vault's list screen declares the settings scope")
need("override fun settingsFontTree(): Boolean = true" in AA
     and "override fun settingsFontTree(): Boolean = true" in SD,
     "About + per-site dark (the Kotlin side) declare the settings scope")
need("final float fBoost = prefs.fontBoostBrowser() / 10f;" in DS
     and "t.setTextSize(15f + fBoost)" in DS,
     "the deep tree's SEARCH rows ride the same boost")
need("protected float siteSheetFontBoost = 0f;" in BA
     and "siteSheetFontBoost = prefs.fontBoostSite() / 10f;" in BA
     and "siteSheetFontBoost = 0f;   // the render's boost never leaks"
     " past this sheet" in BA,
     "the SITE sheet sets its own boost for the render and resets it "
     "after (never leaking to other sheet menus)")
need(".setTextSize(15f + siteSheetFontBoost)" in BA
     and "lbl.setTextSize(14f + siteSheetFontBoost)" in BA,
     "the site sheet's rows + section labels carry the site boost")
need('list.addView(section("Settings fonts"));' in APPEAR
     and '"fontBoostBrowser".equals(prefKey) prefs.setFontBoostBrowser(v10)'
     in APPEAR.replace("\n", " ").replace("  ", " ")
     or '"fontBoostBrowser".equals(prefKey)) prefs.setFontBoostBrowser(v10);'
     in APPEAR,
     "Appearance -> Settings fonts: the two rows (browser tree + site "
     "sheet) with the five-step picker")

print("C. THE TAB-SAFETY ROUND (P3)")
print("-" * 64)
need('Ui.askSheet(this, "Close every other tab?"' in TABSA
     and "closeOthersNow();" in TABSA,
     "close others rides the same Yes/No ask as close-all (the "
     "maintainer's report: it closes EVERY other tab)")
need("tm.pruneGroupsOf(toClose);" in TABSA,
     "the close-others sweep hands its closed list to the residue sweep")
need("public void pruneGroupsOf(List<Tab> closed)" in TM
     and "a deliberately-created EMPTY folder" in TM,
     "TabManager.pruneGroupsOf: THE GROUP-RESIDUE SWEEP (a folder whose "
     "members ALL died in the pass is deleted with them)")
need("one.add(t);\n            pruneGroupsOf(one);" in TM,
     "close(idx): a single close of a folder's LAST member deletes the "
     "folder")
need("pruneGroupsOf(snapshot);" in TM,
     "closeAll: every emptied folder goes with the sweep")
need("public void deleteGroup(long id)" in PREFS,
     "Prefs.deleteGroup: the sweep's write half")
# v1.4.37-beta21 dated re-point: close() grew the wasActive capture (the
# active-same-object law — a tab before the active one no longer switches
# the user to the next tab); every tm.tabs read stays under the monitor.
need("Tab wasActive = null;\n        synchronized (tabs) {\n"
     "            if (idx < 0 || idx >= tabs.size()) return;\n"
     "            if (active >= 0 && active < tabs.size()) wasActive = tabs.get(active);\n"
     "            t = tabs.remove(idx);\n        }" in TM,
     "close(idx) keeps the v1.4.11 monitor law (every tm.tabs read "
     "under the monitor)")

print("D. THE EASIER-CLOSE LAW (P4)")
print("-" * 64)
need("dy > getHeight() * 0.10f" in UI and "vy > 1200f" in UI
     and "THE EASIER-CLOSE LAW" in UI,
     "the swipe-dismiss release verdict fires at 10% of the sheet + a "
     "1200px/s fling (was 18% / 1600)")
need("contentUnderCanScrollUp" in UI and "downwardIntent(ev)" in UI,
     "the arm law is untouched (top-of-scroll + dominant-down — a "
     "scroll still never mis-closes)")

print("E. THE uBO ROUND (P5)")
print("-" * 64)
need('line.contains("##+js(")' in FE
     and "private void parseScriptlet(String line)" in FE,
     "the parser routes ##+js(...) lines to the scriptlet parser (the "
     "old path shipped them as dead CSS)")
need("SCRIPTLET_KNOWN" in FE and "set-constant" in FE
     and "abort-on-property-read" in FE and "prevent-settimeout" in FE
     and "window.open-defuser" in FE,
     "the KNOWN set carries the uBO names (property family + defusers)")
need("public String scriptletJs(String host, List<String> siteFilters, "
     "boolean listsOn)" in FE,
     "scriptletJs: the per-host payload builder (host rules + user "
     "rules + list globals, bounded at 40)")
need("if (selector.charAt(0) == '^') return;" in FE,
     "uBO HTML filters (##^) are skipped cleanly (response-body "
     "rewrites this engine cannot run)")
need("if (o.startsWith(\"redirect=\") || o.startsWith(\"redirect-rule=\"))"
     in FE
     and "private static String normalizeRedirect(String raw)" in FE
     and '"js"' in FE and '"gif"' in FE and '"mp4"' in FE,
     "the $redirect= option parses + normalizes to the 8 resource "
     "kinds (redirect-rule= folds into the same behavior)")
need("if (r.redirect != null && !isAllow) bb.redirects.add(r);" in FE,  # v1.4.37-beta28 re-point (2026-12-13): the write rides the side-build holder
     "redirect rules register in the verdict walk (block-side only)")
need("public String verdict(String url, String pageHost, Type type, "
     "List<String> extraSiteRules)" in FE,
     "THE VERDICT API: one call answers allow / plain block / the "
     "resource kind")
need("public boolean blocked(String url" in FE,
     "blocked() survives (the media service's own pass keeps its shape)")
need(".blocked(url, pageHost, inferType(request), siteRules)" in MCS,
     "the media service keeps the blocked() ride (unchanged behavior)")
need("String rd = FilterEngine.get().verdict(url, pageHost, type, siteRules);"
     in BA,
     "the request path rides the verdict (the redirect answer)")
need('return new WebResourceResponse("image/gif", null,' in BA
     and 'return new WebResourceResponse("application/javascript", "utf-8"'
     in BA,
     "redirectResponse: the neutered resources serve as typed "
     "WebResourceResponses (js/css/html/txt/gif/png/mp3/mp4)")
# v1.4.37-beta20 DATED RE-POINT (2026-12-11, THE SITE-BOOST ROUND): the
# payload's third leg grew the boost JS — the SAME one-registration law
# holds; the scriptlets and the boost join the same document-start script.
need("buildPayload(String css, String proc, String scriptlets)" in CDS
     and "buildPayload(css, proc, sj + (bj.isEmpty() ? \"\" : bj));" in BA,
     "the scriptlets (and beta20's site-boost JS) ride the SAME "
     "document-start payload as the cosmetic CSS (one registration, one "
     "law)")
need("DOWNLOAD_CATALOG" in FE and "peterlowe" in FE and "ublockqf" in FE,
     "the download-only catalog: Peter Lowe's + the uBO quick fixes")
need("p.listEnabled(cat[0], false)" in FE,
     "the catalog keys ride DEFAULT OFF (the size law untouched — no "
     "bundled asset)")
need("private Row catalogBuiltIn(final String key, String name)" in FL
     and "downloading…" in FL,
     "Filter Lists: the catalog rows download on enable (a failed "
     "guard flips the switch back off)")
need("Long.parseLong(cat[3])" in FL,
     "Update all carries the per-key size guards (the uBO quick fixes "
     "list is naturally ~30KB — the blanket 100KB guard would reject it)")
need("notePageBlock(reqHost, type, rd);" in BA
     and "private final java.util.ArrayDeque<String> pageBlockLog" in BA
     and "pageBlockLog.clear();" in BA
     and "rst.netBlocked = 0;" in BA,
     "THE PER-PAGE BLOCK LOG: recorded at every verdict, cleared at "
     "every onPageStarted (hosts + types only; beta67 dated re-point — "
     "the per-tab tally resets at the same clear site)")
need('"Blocked on this page"' in BA and "protected void showBlockLog()" in BA,
     "the site sheet's BLOCK LOG row + the log sheet (uBO's logger, "
     "miniaturized)")
need("Peter Lowe" in THIRD and "uBlock filters" in THIRD,
     "THIRDPARTY carries the two runtime-downloaded lists' attribution")

print("F. THE VERSION PINS")
print("-" * 64)
need("versionCode 263" in GRADLE
     and 'versionName "1.4.37-beta116"' in GRADLE,
     "the badge pins versionCode 263 / versionName 1.4.37-beta18")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the 110th rung holds")
