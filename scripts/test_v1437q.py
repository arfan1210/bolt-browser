#!/usr/bin/env python3
"""test_v1437q.py — the v1.4.37-beta16 gate (THE DECONGESTION + DIET
ROUND; versionCode 266 / versionName "1.4.37-beta118"; the beta16
PRE-RELEASE on BOTH repos, /latest keeps serving 150/1.4.36). The
maintainer's field round, the six asks + the diag:

  A  P1 — THE 4x4 SQUARE-GRID LAW: "don't try to make a 4*5 matrix in the
     quick settings, everything looks congested now. Move back to 4*4
     square icons just 20% smaller with uniform gaps and spaces to fit
     the 4*4 in screen width" — the beta15 dense-pack column growth is
     RETIRED: a phone field is FOUR columns, always; the tile keeps the
     honest 20% (the floor drops 60 -> 56dp so a 360dp field renders the
     true x4/5 side); the even-gap spread fills the width edge to edge
     with the pay-for clamp keeping the page padding legal.
  B  P2 — THE NO-CUTOFF STRIP LAW: "the buttons in site settings get cut
     off screen now, adjust or keep a safeguard to avoid off screening
     icons" — every strip MEASURES its host's real content width first
     and the side becomes the LARGEST square that fits (Ui.stripSide,
     capped at the canonical side, floored at 44dp); the leftover
     centers the row; the 3-dot grid keeps the canonical side on a
     CENTERED field (the beta14 negative-inset full-bleed retired —
     no negative margins, no off-screen tiles ever).
  C  P3 — THE BREATHING ROUND 2: "the lists in deep settings don't have
     any more vertical space, so still feels too tightly packed" — the
     group gap doubles 10 -> 16dp, the section gap grows 26 -> 38dp, the
     section label's own padding grew 22/8 -> 30/10dp (the beta17
     one-rhythm law later retired the label's self-padding in favor of
     caller-owned air), and the rows themselves grow (56dp list rows,
     62dp menu rows).
  D  P4 — THE TAXONOMY ROUND: "go through the menus everywhere in bolt
     to update the labels and categories and divisions as you see
     better fits" — the honest headers: the quick grid reads "Quick
     actions" (it mixes tab/page/library actions), Voice search re-homes
     into it (a nav action misfiled under page content), PiP joins "On
     this page" (the one-orphan-row "Display & media" header retired),
     "AI & scripts" becomes "Scripts" (the AI half described nothing
     since beta12), and the site sheet's grab-bag splits: "Playback &
     gestures" + "Permissions".
  E  P5 — THE DIAG DIET (the diagnostics round): the perf-nav line logs
     ONCE per document (the field read the same load three times as
     finish=1764->2568->2684), the ptr chain probe is SKIPPED when the
     pref is already a decisive veto ("ptr veto=pref chain=timeout"
     was a worthless evaluateJavascript per gesture), and the edgeNav
     exclusion request is IDEMPOTENT (the identical rects re-requested
     on every layout/insets pass every 1-2 s — now a full no-op).
  F  P6 — THE SECURITY CHECK: the posture audit — no exported surface
     beyond the deliberate chooser law, content access OFF, the update
     checker stays HTTPS, the bridges stay internal.
  G  VERSION PINS + THE DOCS: 219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 in build.gradle, the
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

BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
GRID = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
MENU = read("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
ZEN = read("app/src/main/java/com/bolt/browser/util/ZenTokens.kt")
MAC = read("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
DSA = read("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
TAB = read("app/src/main/java/com/bolt/browser/core/Tab.java")
ABOUT = read("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
LISTROW = read("app/src/main/res/layout/item_list_row.xml")
MENUROW = read("app/src/main/res/layout/item_menu_row.xml")
GRADLE = read("app/build.gradle")
CHANGELOG = read("CHANGELOG.md")
README = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
REL = read("scripts/release.sh")

print("A. THE 4x4 SQUARE-GRID LAW (P1)")
print("-" * 64)
need("THE 4\u00d74 LAW" in UI and "int cols = 4;" in UI
     and "while (cols < 8 && avail / cols > Fx.dp(c, 100)" in UI
     and "(cols + 1) * side <= avail) {" in UI,
     "gridCols: a phone field is FOUR columns, ALWAYS (the wide-pane "
     "growth carries BOTH the 100dp ceiling AND the fit guard — a pane "
     "never grows past what its tiles fill; the beta15 dense-pack cand "
     "loop retired)")
need("for (int cand = 5; cand <= 6; cand++)" not in UI
     and "THE DENSE-PACK LAW IS RETIRED" in UI.split("public static int gridCols")[1][:1800],
     "the dense-pack law is RETIRED from gridCols (the 5-column field "
     "read as congestion — the cand loop is gone)")
need("return Math.max(Fx.dp(c, 56), side);" in UI
     and "THE HONEST 20% NUMBER" in UI,
     "tileSide: the honest 20% — the floor drops 60 -> 56dp (a 360dp "
     "field renders the true x4/5 side, 57dp)")
need("Math.max(0, pagePad - qsGap / 2)" in BA,
     "the QS page pay-for padding CLAMPS at zero (the 4x4 spread's wider "
     "gaps pushed the beta15 math negative — the border reads as gap/2)")
need("Math.min(Fx.dp(this, 12)," in BA.split("protected void qsRebuildDock")[1][:1600],
     "the dock bar's gap CAPS at 12dp (the bar buttons sit as a tight "
     "trio; the wider matrix rhythm belongs to the matrix)")

print()
print("B. THE NO-CUTOFF STRIP LAW (P2)")
print("-" * 64)
need("public static int stripSide(Context c, int n, int hostPadDp, int minGapDp)" in UI
     and "Math.max(Fx.dp(c, 44), Math.min(gridSide(c), fit))" in UI
     and "THE NO-CUTOFF STRIP LAW" in UI,
     "Ui.stripSide: the largest square that FITS the host's content width "
     "(capped at the canonical side, floored at 44dp)")
need("var side = Ui.stripSide(c, cards.size, hostPadDp, gapDp)" in MENU
     and "fun cardStrip(c: Context, cards: List<Card>, hostPadDp: Int = 18)" in MENU
     and "strip.setPadding(edge, Fx.dp(c, 2), edge, Fx.dp(c, 2))" in MENU,
     "MenuCards.cardStrip MEASURES first: the fitted side + the centered row (beta80 re-point (2026-12-26, the arena visual merge))")
need("com.bolt.browser.util.Ui.stripSide(this, acts.size(), 18, gapDp)" in BA
     and "DEFAULT VIEW NEVER SLICES AN ICON" in BA,
     "the 3-dot quick-action strip rides the arena centered law (beta80 re-point (2026-12-26, the arena visual merge))")
need("leftMargin = -Fx.dp(c, hostPadDp)" not in GRID
     and "rightMargin = -Fx.dp(c, hostPadDp)" not in GRID,
     "the beta14 NEGATIVE-INSET full-bleed is retired from the 3-dot grid "
     "(no negative margins — the 4x4 spread would push the math "
     "off-screen)")
need("val columnWidth = hostContent / visibleColumns" in GRID
     and "Gravity.CENTER_HORIZONTAL" in GRID,
     "the 3-dot grid: the arena column matrix, centered (beta80 re-point (2026-12-26, the arena visual merge))")
need("settingsCardStrip" in read("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java"),
     "the settings home's destinations strip (beta80 re-point (2026-12-26, the arena visual merge): the arena restructure)")

print()
print("C. THE BREATHING ROUND 2 (P3)")
print("-" * 64)
need("GAP_ITEM_DP = 16" in ZEN and "GAP_SECTION_DP = 38" in ZEN
     and "THE BREATHING ROUND 2" in ZEN,
     "the deep list gaps: the group gap doubles 10 -> 16dp and the "
     "section gap grows 26 -> 38dp")
# v1.4.37-beta17 (P2) DATED RE-POINT: the one-rhythm law RETIRED the
# label's own padding (the label is a PURE TEXT component now — the
# 30/10dp self-padding was the corpse: the air lives in every caller's
# margins, 38dp above a label, 16 to its first row; test_v1437r B owns
# the new law). The beta16 NUMBER this gate pinned (22/8 -> 30/10) is
# history: the one-rhythm rhythm replaced it wholesale.
need("v.setPadding(Fx.dp(c, 6), Fx.dp(c, 2), Fx.dp(c, 6), Fx.dp(c, 2));" in UI
     and "THE ONE-RHYTHM LIST LAW" in UI,
     "the section label is a PURE TEXT component now (the beta17 "
     "one-rhythm re-point: the beta16 30/10dp self-padding retired)")
need('android:minHeight="56dp"' in LISTROW
     and 'android:paddingTop="9dp"' in LISTROW,
     "the list rows themselves breathe: minHeight 50 -> 56dp, vertical "
     "padding 7 -> 9dp")
need('android:minHeight="62dp"' in MENUROW
     and 'android:paddingTop="13dp"' in MENUROW,
     "the sheet menu rows breathe with them: minHeight 58 -> 62dp, "
     "vertical padding 11 -> 13dp")

print()
print("D. THE TAXONOMY ROUND (P4)")
print("-" * 64)
mm = BA.split("protected void showMainMenu")[1]
need('sectionLabel(this, "Quick actions")' in mm,
     "the quick grid's honest header (the old 'This page' lied — the "
     "grid mixes tab, page and library actions)")
need('"Voice", "Speak a search query' in mm and "ic_mic,\n                \"Voice\"" in mm,
     "Voice search re-homed into the quick grid (a nav/entry action "
     "misfiled under page content; the 8th tile fills the second row)")
need('row(R.drawable.ic_mic, "Voice search"' not in mm
     and '"Voice", "Speak a search query' in mm,
     "the long-tail 'On this page' keeps ONLY content actions now (the "
     "old Voice-search ROW construction is gone)")
need("Picture-in-picture" in mm
     and mm.find('row(R.drawable.ic_arrow_up, "Picture-in-picture"')
     > mm.find('startTts'),
     "PiP joined 'On this page' (the ROW rides under TTS — a this-page "
     "fullscreen-video action)")
need('headerRow("Display & media")' not in mm,
     "the one-orphan-row 'Display & media' header RETIRED")
need('headerRow("Scripts")' in mm and 'headerRow("AI & scripts")' not in mm,
     "'AI & scripts' renamed 'Scripts' (the AI half described nothing "
     "since beta12 retired the Bolt AI row to the quick settings)")
ss = BA.split("protected void showSiteSettings")[1]
need('headerRow("Playback & gestures")' in ss
     and 'headerRow("Permissions")' in ss
     and 'headerRow("Media & device access")' not in ss,
     "the site sheet's grab-bag splits: 'Playback & gestures' (the "
     "background playback + the pull-to-refresh gesture) + 'Permissions' "
     "(camera, mic, external apps)")
need(ss.find('headerRow("Permissions")') > ss.find('headerRow("Playback & gestures")'),
     "the split's order: behavior first, the access denials close the sheet")
need('"Custom filters"' in ss and '"Filters"' not in ss,
     "the site sheet's card reads 'Custom filters' (distinct from the "
     "global filter lists)")

print()
print("E. THE DIAG DIET (P5)")
print("-" * 64)
need("perfNavGen" in BA
     and "private final java.util.WeakHashMap<WebView, Long> perfNavGen =" in BA
     and "if (perfGen == null || perfGen != nowGen) {" in BA,
     "THE PERF-NAV ONCE LAW: one perf-nav line per document generation "
     "(the same page no longer logs three growing finishes)")
need("if (!homeShown && livePullPref()) probeChainAt(ptrDownX, ptrDownY);" in MAC,
     "THE PROBE PREF GATE: the chain probe is SKIPPED when the pref is "
     "already a decisive veto (the worthless 'veto=pref chain=timeout' "
     "evaluateJavascript per gesture is dead)")
need("edgeNavLastW = edgeNavLastH = edgeNavLastBand = -1;" in BA
     and "if (w == edgeNavLastW && h == edgeNavLastH && band == edgeNavLastBand) {" in BA
     and "THE IDEMPOTENCE GUARD" in BA,
     "THE EDGENAV IDEMPOTENCE GUARD: an unchanged (w,h,band) signature is "
     "a full no-op — no redundant window-manager IPC, no diag spam per "
     "layout pass")
need("edgeNavLastW = edgeNavLastH = edgeNavLastBand = -1;" in BA.split("protected void clearEdgeExclusion")[1][:600],
     "the guard's signature RESETS on the OFF flip (a re-enable re-applies)")

print()
print("F. THE SECURITY CHECK (P6)")
print("-" * 64)
need("s.setAllowContentAccess(false);" in TAB,
     "the WebView posture: content access stays OFF")
need("setAllowFileAccessFromFileURLs" not in TAB
     and "setAllowUniversalAccessFromFileURLs" not in TAB,
     "the dangerous file-URL toggles stay untouched (default OFF — the "
     "cross-file XSS surface)")
need("https://api.github.com/repos/arfan1210/bolt-browser-releases/releases/latest" in ABOUT,
     "the in-app update checker reads the HTTPS releases endpoint")
need("webauthn" in CHANGELOG.lower() or "passkey" in CHANGELOG.lower(),
     "the passkeys/WebAuthn posture is documented (platform passkeys "
     "stay GATED below Android 14 — the GMS FIDO2 limitation)")

print()
print("G. VERSION PINS + THE DOCS")
print("-" * 64)
need("versionCode 266" in GRADLE, "build.gradle versionCode 266")
need('versionName "1.4.37-beta118"' in GRADLE,
     'build.gradle versionName "1.4.37-beta118"')
m = re.search(r"^## \[1\.4\.37-beta118\]", CHANGELOG, re.M)
need(m is not None, "the CHANGELOG carries the [1.4.37-beta16] section")
need("test_v1437q.py" in REL, "the 108th rung wired into release.sh")
need(REL.find("test_v1437q.py") > REL.find("test_v1437p.py"),
     "the rung lands AFTER test_v1437p (the ladder order)")
need(os.path.exists("scripts/repin_gates_1437q.py"),
     "the standing sweep repin_gates_1437q.py exists")
need("MAINTAINER.md is the AI-only deep reference" in README
     or "MAY exceed 60 KB" in README,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(README.encode("utf8"))) # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law — MAINTAINER.md is the AI-only deep reference (uncapped, keep full history); the front README stays short
need("beta16" in README and "DECONGESTION" in README,
     "the README's session narrative names the beta16 round")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1437q: ALL GREEN — the decongestion + diet round pinned "
      "(219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")
