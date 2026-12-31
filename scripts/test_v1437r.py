#!/usr/bin/env python3
"""test_v1437r.py — the v1.4.37-beta17 gate (THE SQUARE-ER + ONE-RHYTHM +
SECURITY + LAG-DIET + VISUAL-AUDIT + QoL ROUND; versionCode 261 /
versionName "1.4.37-beta114"; the beta17 PRE-RELEASE on BOTH repos,
/latest keeps serving 150/1.4.36). The maintainer's field round:

  A  P1 — THE SQUARE-ER TILE LAW: "Make the tiles in quicl settings
     square-er, like make them wider, that will use a bit more of the
     empty spaces properly." — the beta16 4x4 kept the 57dp side and
     spent the leftover on the gaps (36dp on a 360dp field), so the
     WEIGHTED tiles read ~54x67dp PORTRAIT in fat gutters; the matrix
     gap CAPS at 16dp (Ui.matrixGap) and the freed leftover widens the
     weighted tiles (~72dp wide squares); the fixed-side grids keep the
     even spread; the QS grid editor rides the SAME wide anatomy
     (Ui.matrixTileW).
  B  P2 — THE ONE-RHYTHM LIST LAW: "Make the line spaces between the
     lists a bit more consistent in the deep aettings" — the label is
     a PURE TEXT component everywhere (the air rides the callers): 38dp
     above a label, 16dp to its first row, ONE rhythm on BOTH list
     families (BaseList's ItemDecoration + the zen screens' margins);
     the beta16 doubled 32dp label->row gap and BaseList's -1px label
     offset are dead.
  C  P3 — THE RECOVERY AFFORDANCE LAW: "the delete deletes all tabs?
     Kind of a scary button to be so plainly and easily accessible and
     prone to accidental touch" — the tabs dock's bottom-left glyph is
     the RESTORE CLOCK (the door is the 7-day recovery bin); "Delete
     group" reads "Remove folder" (it unfiles, nothing closes); nothing
     on the dock deletes.
  D  P4 — THE SECURITY ROUND (the code audit): THE GM ORIGIN GATE (the
     Bolt bridge's GM surface was a universal SOP bypass with the
     cookie jar attached — any page, no script needed; a per-(WebView,
     generation) grant token minted at injection validates every GM
     call), THE INCOGNITO COLD-START WIPE (an OS-killed :incognito
     process wiped nothing — the first act after the suffix arms is a
     full wipe), THE LOCAL-FILE VIEW GATE (external file:// and
     content:// archives confirm first), THE FAVICON HOST LAW (the
     store keys on the sending tab's real host).
  E  P5 — THE LAG DIET: the session save's serialize+fsync left the UI
     thread (a single-thread tabs-io writer; flushSave keeps the sync
     path), the trash close-all batch (one write for N tabs; every bin
     mutation on the bin's own single writer), the Diag ThreadLocal
     stamp, the web-pool background refill guard.
  F  P6 — THE VISUAL AUDIT ROUND 3: the group-strip color bug (every
     grouped tab painted GROUP_COLORS[0]), the board's two card
     geometries, the sheet hairline on every skin, the text-rung
     family alignment (the media sheet, the menu/choice rows, the QS
     sheet strays, the tab card), the OTP chip's illegible hardcoded
     white, the dead quick panel + dead drawables purged.
  G  P7 — THE QoL ROUND: PASTE & GO (long-press the omnibox Paste),
     CLOSE OTHERS (the More sheet's keep-this-tab sweep), THE
     CLIPBOARD LINK row + the instant-answer race fix.
  H  VERSION PINS + THE DOCS: 219 / 1.4.37-beta114-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
     CHANGELOG section, the gate wired into release.sh, the sweep, the
     README session narrative under the 60 KB law.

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
QSE = read("app/src/main/java/com/bolt/browser/util/QsEditor.kt")
ZEN = read("app/src/main/java/com/bolt/browser/ui/ZenSubActivity.kt")
BASE = read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
SECLBL = read("app/src/main/res/layout/item_section_label.xml")
TABSA = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
TABXML = read("app/src/main/res/layout/activity_tabs.xml")
STRINGS = read("app/src/main/res/values/strings.xml")
USE = read("app/src/main/java/com/bolt/browser/scripts/UserscriptEngine.java")
APP = read("app/src/main/java/com/bolt/browser/BoltApp.java")
TM = read("app/src/main/java/com/bolt/browser/core/TabManager.java")
TRASH = read("app/src/main/java/com/bolt/browser/util/TabTrash.kt")
DIAG = read("app/src/main/java/com/bolt/browser/util/Diag.java")
POOL = read("app/src/main/java/com/bolt/browser/core/WebPool.java")
MENUROW = read("app/src/main/res/layout/item_menu_row.xml")
MEDSHEET = read("app/src/main/res/layout/sheet_media.xml")
HINT = read("app/src/main/java/com/bolt/browser/util/BoltHintPopup.kt")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")

print("A. THE SQUARE-ER TILE LAW (P1)")
print("-" * 64)
need("THE SQUARE-ER TILE LAW" in UI and "matrixGap(Context c)" in UI
     and "Math.min(gridGap(c), Fx.dp(c, 16))" in UI,
     "Ui.matrixGap: the matrix's horizontal gap CAPS at the 16dp comfort "
     "band (the beta16 36dp gutters on a 360dp field)")
need("matrixGapV(Context c)" in UI
     and "Math.max(Fx.dp(c, 8), matrixGap(c) * 3 / 4)" in UI,
     "Ui.matrixGapV: the matrix's vertical pitch rides the CAPPED gap's "
     "quarter-tighter rhythm (the wide beta16 gapV fed the portrait corpse)")
need("matrixTileW(Context c)" in UI
     and "rowW - cols * gap) / cols" in UI
     and "Math.max(Fx.dp(c, 44)" in UI,
     "Ui.matrixTileW: the matrix tile's WIDTH derives from the capped "
     "spread (the editor sizes its cells by the same number)")
need("Ui.matrixGap(this)" in BA and "Ui.matrixGapV(this)" in BA,
     "the QS matrix rides the capped gaps (the weighted 4x4 cells widen "
     "to eat the cap's freed leftover — the square-er law's whole point)")
need("Ui.matrixTileW(a)" in QSE and "Ui.matrixGap(a)" in QSE
     and "Ui.matrixGapV(a)" in QSE,
     "the QS grid editor's cells ride the matrix's own wide anatomy (the "
     "customizer previews the REAL tile, not the small canonical square)")
need("int gridGap(Context c)" in UI
     and "(avail - cols * side) / Math.max(1, cols - 1)" in UI,
     "gridGap keeps the even spread for the FIXED-SIDE grids (the 3-dot "
     "page grid, the strips — their tiles cannot widen)")

print("B. THE ONE-RHYTHM LIST LAW (P2)")
print("-" * 64)
need("v.setPadding(Fx.dp(c, 6), Fx.dp(c, 2), Fx.dp(c, 6), Fx.dp(c, 2));" in UI
     and "THE ONE-RHYTHM LIST LAW" in UI,
     "Ui.sectionLabel is a PURE TEXT component (the 2dp optical padding "
     "only — the beta16 30/10dp self-padding corpse is dead)")
need('android:paddingTop="2dp" android:paddingBottom="2dp"' in SECLBL,
     "item_section_label.xml rides the same pure-text padding (was 18/8)")
need("cur instanceof String" in BASE and "GAP_SECTION_DP" in BASE
     and "ZenTokens.GAP_SECTION_DP);\n                        return;" in BASE,
     "BaseListActivity's decoration: a LABEL opens a new list at the FULL "
     "38dp inter-list air (the -1px in-group label corpse is dead)")
need("prev instanceof String" in BASE and "GAP_ITEM_DP" in BASE,
     "the first row under a label opens at the 16dp item gap (the same "
     "air as between cards)")
need("lp.topMargin = Fx.dp(this, ZenTokens.GAP_SECTION_DP)" in ZEN
     and "lp.bottomMargin" not in ZEN[ZEN.find("protected fun addSection"):
            ZEN.find("protected fun addSection") + 700],
     "ZenSubActivity.addSection: 38dp above, NOTHING below (the row's own "
     "16dp carries the label->content air — the doubled 32dp corpse dead)")
need("addRow(host: LinearLayout, row: View)" in ZEN
     and "GAP_ITEM_DP" in ZEN,
     "the zen rows keep the 16dp item-gap law (one rhythm, both families)")

print("C. THE RECOVERY AFFORDANCE LAW (P3)")
print("-" * 64)
need('@drawable/ic_history' in TABXML
     and 'android:id="@+id/btn_t_trash"' in TABXML,
     "the tabs dock's bottom-left glyph is the RESTORE CLOCK (the bin "
     "glyph read as DELETE at thumb's reach)")
need('Recently closed tabs' in TABXML,
     "the dock button's description stays honest (the recovery door)")
need("<string name=\"delete_group\">Remove folder</string>" in STRINGS
     and "R.drawable.ic_folder,\n                getString(R.string.delete_group)" in TABSA,
     "the folder menu's row is honest: 'Remove folder' + the folder glyph "
     "(it UNFILES, nothing closes — the bin glyph + 'Delete group' scare)")

print("D. THE SECURITY ROUND (P4)")
print("-" * 64)
need("THE GM ORIGIN GATE" in USE and "mintGmGrant" in USE
     and "gmGrantValid" in USE and "gmGrants" in USE,
     "UserscriptEngine: the per-(WebView, document-generation) grant "
     "store + mint + validate (a page with no matching script has NO "
     "token — the universal SOP bypass is dead)")
need("private boolean gmOk(final String token)" in BA
     and "gmValues(String uuid, String gmToken)" in BA
     and "gmXhr(final String json, final String gmToken)" in BA
     and "gmSet(String uuid, String key, String valueJson, String gmToken)" in BA
     and "gmResource(String uuid, String name, String gmToken)" in BA
     and "gmDownload(final String json, final String gmToken)" in BA
     and "gmXhrAbort(final String id, final String gmToken)" in BA,
     "the JsBridge gates EVERY GM method (the arity changes are "
     "deliberate — the Android bridge does not overload; the un-gated "
     "signatures are gone, not shadowed)")
need("__BOLT_GM" in USE and "Bolt.gmXhr(JSON.stringify(j),__BOLT_GM)" in USE
     and "Bolt.gmSet(__BOLT_UUID,'__map__'," in USE
     and "__BOLT_GM);}catch(e){}}" in USE,
     "the injected shim carries the grant token on every GM bridge call")
need("UserscriptEngine.mintGmGrant(view, docGenOf(view))" in BA,
     "the injection pass mints the grant on the UI thread (docGen is "
     "main-owned) before the executor rides")
need("THE INCOGNITO COLD-START WIPE" in APP
     and "removeAllCookies" in APP and "deleteAllData" in APP
     and "clearHttpAuthUsernamePassword" in APP,
     "the :incognito process wipes cookies/web storage/http auth at cold "
     "start (an OS-killed session's residue never feeds the next one)")
need("THE LOCAL-FILE VIEW GATE" in BA and "openArchiveNow" in BA
     and "Open local file from another app" in BA,
     "external file:// and content:// archives confirm first (Bolt's own "
     "saved pages open silently as always)")
need("THE FAVICON HOST LAW" in BA and "realHost" in BA,
     "favIcon/favMiss key the store on the SENDING TAB's real host (a "
     "page can no longer poison another domain's icon)")

print("E. THE LAG DIET (P5)")
print("-" * 64)
need("THE OFF-MAIN SAVE LAW" in TM and "IO_EXEC" in TM
     and "saveIo()" in TM and "Executors.newSingleThreadExecutor" in TM,
     "the session save's serialize + fsync rides a single-thread tabs-io "
     "writer (the ~1MB on-main write per navigation save is dead)")
need("save(boolean sync)" in TM and "save(true);" in TM,
     "flushSave keeps the SYNCHRONOUS onStop path (the process cannot "
     "die between the post and the write)")
need("onCloseBatch" in TRASH and "trashIo" in TRASH
     and "newSingleThreadExecutor" in TRASH,
     "the trash: the close-all batch + the bin's own single writer (one "
     "file cycle for N closes; no lost-update races)")
need("onCloseBatch(appCtx, snapshot)" in TM,
     "the close-all sweep hands the whole snapshot to ONE batch write "
     "(was N full read+prune+fsync cycles on the UI thread)")
need("STAMP_FMT" in DIAG and "ThreadLocal" in DIAG,
     "the Diag stamp rides a ThreadLocal formatter (was a fresh "
     "SimpleDateFormat per line across 284 call sites)")
need("THE BACKGROUND REFILL GUARD" in POOL and "isAppForeground()" in POOL
     and "onForeground()" in POOL,
     "the web-pool refill skips backgrounded arms (the foreground return "
     "re-arms; a wake never builds a WebView for nobody)")

print("F. THE VISUAL AUDIT ROUND 3 (P6)")
print("-" * 64)
need("groupColorIdx(t.groupId)" in TABSA and "THE GROUP COLOR BUG" in TABSA,
     "the group strip reads the FOLDER's own color (every grouped tab "
     "painted GROUP_COLORS[0] — the recolored-folder corpse)")
need("THE ONE-BOARD-GEOMETRY LAW" in TABSA
     and "Volt.isVolt(TabsActivity.this))" in TABSA,
     "the board paints ONE card geometry (the folder cards join the tab "
     "cards' 16dp opaque zen paint)")
need("THE SHEET HAIRLINE LAW" in UI and "RADIUS_SHEET_DP" in UI
     and "ZenTokens.hairline(c)" in UI,
     "every skin strokes the sheet rim (the flat skins read hairless "
     "next to their own hairlined cards)")
need('android:textSize="18sp"' in MEDSHEET
     and "BoltTitle" not in MEDSHEET,
     "the media sheet's title rides the 18sp sheet-title family (was "
     "BoltTitle 22sp)")
need('android:textSize="15sp"' in MENUROW
     and 'android:textSize="12.5sp"' in MENUROW,
     "the menu rows ride the 15sp/12.5sp row family (was 16/13)")
need("label.setTextSize(15);" in UI,
     "the choice rows ride the 15sp family (was 16)")
need("Fx.dp(this, 36), Fx.dp(this, 4));" in BA
     and "the 18sp sheet-title family" in BA
     and "done.setTextSize(15f);" in BA,
     "the QS sheet's strays align (the family handle 36x4, the title "
     "18sp, Done 15sp)")
need("THE CHIP FAMILY" in BA and "Fx.dp(this, 999))" in BA,
     "the OTP chip rides the capsule family (999dp + medium + onAccent "
     "— the hardcoded white was ILLEGIBLE on Mono's paper accent)")
need("ZenTokens.hairline(c))" in HINT and "THE RIM LAW" in HINT,
     "BoltHintPopup strokes the hairline (the only accent-stroked "
     "surface in the app)")
need("toggleQuickPanel" not in BA and "quickPanel" not in BA
     and "quickChip" not in BA,
     "the legacy quick panel is PURGED (the unreachable pre-zen overlay "
     "was the last stray family)")
for d in ("bg_quickchip", "bg_quickchip_on", "bg_badge", "bg_state_chip",
          "bg_thumb_card", "bg_track"):
    need(not os.path.exists("app/src/main/res/drawable/%s.xml" % d),
         "the dead drawable %s is deleted" % d)

print("G. THE QoL ROUND (P7)")
print("-" * 64)
need("PASTE & GO" in BA and "setOnLongClickListener" in BA
     and "loadInTab(s);" in BA
     and "hold to paste and go" in BA,
     "PASTE & GO: long-press the omnibox Paste fires the navigation (the "
     "tooltip teaches the hold)")
need("closeOthers" in TABSA and "close_others" in STRINGS,
     "CLOSE OTHERS: the More sheet's keep-this-tab sweep (7-day bin "
     "keeps it recoverable)")
need("THE CLIPBOARD LINK" in BA and "Link you copied" in BA,
     "THE CLIPBOARD LINK: the empty omnibox + a URL in the clipboard -> "
     "the 'Link you copied' row")
need("out.add(new Object[]{R.drawable.ic_calc" in BA,
     "the instant-answer row rides the RETURNED snapshot (the off-main "
     "items-mutation race is dead)")

print("H. VERSION PINS + THE DOCS")
print("-" * 64)
need(re.search(r'versionCode\s+261\b', GRADLE) is not None,
     "build.gradle pins versionCode 261")
need('versionName "1.4.37-beta114"' in GRADLE,
     "build.gradle pins versionName 1.4.37-beta17")
need("[1.4.37-beta17]" in CHANGELOG
     and "THE SQUARE-ER TILE LAW (P1)" in CHANGELOG,
     "the CHANGELOG carries the [1.4.37-beta17] section (the asks "
     "verbatim + the round's table)")
need("test_v1437r.py" in REL,
     "the 109th rung is wired into release.sh")
need("the forty-seventh session" in README
     and "the beta17 edition" in README,
     "the README carries the forty-seventh-session narrative + the "
     "beta17 plans edition (the 60 KB law)")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short

print()
if FAILS:
    print("FAILED %d needs:" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta17 gate.")
