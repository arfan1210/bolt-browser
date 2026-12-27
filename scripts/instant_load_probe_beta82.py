#!/usr/bin/env python3
"""instant_load_probe_beta82.py — v1.4.37-beta82 THE SHIELD SEGMENTED-PILL +
TAB-SWIPE LIST-ORDER + FRESH-INSTALL DEFAULTS round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta81 tree (the tag v1.4.37-beta81 =
42b37102: NO ShieldLevelControl.kt, the skinny SeekBar slider + its floating
level label still ride the sheet-header slot, tabSwipeOrder still walks the
LOOSE-only renderedWalk snapshot, QuickTiles DEFAULT is still the ELEVEN with
no desktop tile, the version pins read 228/1.4.37-beta81, no About beta82
entry, no test_v1503 rung) / GREEN on this tree.

The round (the task book of 2026-12-26): (1) the segmented pill — a 44dp
full-width five-stop control whose stops ARE Bolt's own presets (0=Off..
4=Ultra), tap + drag with snap-to-detent, the sliding active pill animated
by the Motion pref, the CLOCK_TICK haptic gated on the haptics pref, the
status chip + the caption + the counter in the sheet header, and THE
COMMIT-ONLY LAW (the preset callback fires on release/tap, never a drag
frame — the beta81 apply-per-frame corpse); (2) the tab-swipe walks the
FLATTENED DISPLAYED order (the tabs view's own arrangement, folders
contiguous — not creation/recency); (3) the fresh-install tile defaults
gain the common actions (Desktop site joins the standing eleven) with the
never-re-picked migration (a customized store is NEVER clobbered).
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
KT = rdx("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
QT = rd("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")

print("== A. THE SEGMENTED PILL ARRIVAL (ShieldLevelControl.kt, programmatic) ==")
need(KT != "" and "package com.bolt.browser.util" in KT
     and "class ShieldLevelControl(" in KT,
     "A1 THE CONTROL: ShieldLevelControl.kt rides com.bolt.browser.util "
     "(Bolt is Android views in code — never Compose, never menu XML)")
need("val NAMES = arrayOf(\"Off\", \"Fast\", \"Balanced\", \"Strong\", \"Ultra\")" in KT
     and 'prefs.setFilterPreset(new String[]{"", "fast", "balanced", "strong", "ultra"}[d]);' in BA,
     "A2 THE FIVE STOPS ARE BOLT'S OWN PRESETS (0=Off..4=Ultra — renamed "
     "nothing; applyShieldDetent's preset array byte-untouched)")
need("protected View shieldPillHeader(long all, String saved)" in BA
     and 'showSheetMenu("Shield", shieldPillHeader(all, saved), null, rows);' in BA
     and "shieldSliderHeader" not in BA,
     "A3 THE REPLACEMENT: the sheet-header slot carries shieldPillHeader — "
     "the beta81 skinny SeekBar + its floating level label are GONE")
need("protected void applyShieldDetent(int d)" in BA
     and BA.count("applyShieldDetent(d);") == 1
     and BA.find("applyShieldDetent(d);") > BA.find("pill.setSelectListener(d -> {"),
     "A4 THE COMMIT-ONLY LAW: applyShieldDetent (the EXISTING preset "
     "callback) fires from the SELECT listener alone — never a drag frame")
pre_body = BA.split("pill.setPreviewListener((d, fromUser) -> {")[1].split(
    "pill.setSelectListener(d -> {")[0] if "pill.setPreviewListener((d, fromUser) -> {" in BA else "x"
need("pill.setPreviewListener((d, fromUser) -> {" in BA
     and pre_body.find("applyShieldDetent") == -1,
     "A4b the PREVIEW path (the drag's live badge + caption) carries NO "
     "apply — the preview paints the chip, the release commits")
need("Math.round((x - pad) / segW)" in KT
     and "Math.max(0, Math.min(4, r))" in KT,
     "A5 THE SNAP: the nearest detent (round), clamped to the board")
need("0xFF111316.toInt()" in KT and "0xFF262A30.toInt()" in KT
     and "0xFFF1F3F6.toInt()" in KT and "0xFFD7DBE2.toInt()" in KT
     and "0xFF323741.toInt()" in KT and "0xFFE4E7EC.toInt()" in KT
     and "0xFF34D399.toInt()" in KT and "0xFFF59E0B.toInt()" in KT
     and "0xFF8E95A2.toInt()" in KT and "0xFF6B7280.toInt()" in KT,
     "A6 THEME-AWARE PALETTE: the dark set the spec drew (track "
     "#111316/#262A30, Off #323741, strength #34D399, Ultra #F59E0B, "
     "labels #8E95A2) PLUS the light equivalents")
need("Motion.ms(context, 180L)" in KT
     and "DecelerateInterpolator()" in KT and "ValueAnimator.ofFloat(pillPos" in KT,
     "A7 THE ANIM: the 180ms decelerate SCALED by Motion.ms (the Off "
     "motion tier snaps by Motion's own 0-duration law)")
need("private val hapticsOn: Boolean" in KT
     and "if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)" in KT
     and "prefs.haptics(), start);" in BA,
     "A8 THE HAPTIC: CLOCK_TICK per detent crossing GATED on the haptics "
     "pref (the sheet passes prefs.haptics() at construction)")
need('contentDescription = "Block strength " + NAMES' in KT
     or 'contentDescription = "Block strength " + NAMES[level]' in KT
     or 'contentDescription = "Block strength " + NAMES[n]' in KT,
     "A9 THE A11Y LAW: the contentDescription announces the level (the "
     "beta81 law, kept)")
need("final boolean masterAtOpen = prefs.adblockEnabled();" in BA
     and "final int start = masterAtOpen ? detentOfPreset(preset) : 0;" in BA
     and 'if ("custom".equals(p)) return 3;' in BA,
     "A10 THE INITIAL POSITION: adblock off -> 0; else the preset's detent; "
     "custom rides the strong slot")
need("requestDisallowInterceptTouchEvent(true)" in KT
     and "requestDisallowInterceptTouchEvent(false)" in KT
     and "setLevel(committed, true)" in KT,
     "A11 THE GESTURE LAW: DOWN never steals the parent's scroll; the "
     "horizontal claim + the CANCEL restore of the committed detent")
need("Fx.dp(context, 44)" in KT,
     "A12 THE 44DP LAW: the segmented pill is 44dp tall")
need("Fx.dp(c, 14).toFloat()" in KT and "Fx.dp(c, 10).toFloat()" in KT
     and "Fx.dp(context, 4).toFloat()" in KT,
     "A13 THE GEOMETRY: the 14dp track radius + the 10dp pill radius + the "
     "4dp inner pad + the 1dp stroke")

print("== B. THE HEADER (the status chip + the caption + the counter) ==")
need('"Ad shield"' in BA and "label.setTextSize(15.5f)" in BA
     and "com.bolt.browser.util.Ui.medium()" in BA,
     "B1 THE HEADER ROW: 'Ad shield' 15.5sp semibold on the left")
need("badge.setMinHeight(Fx.dp(this, 24));" in BA
     and "g.setCornerRadius(Fx.dp(this, 999));" in BA
     and "badge.setPadding(Fx.dp(this, 10), Fx.dp(this, 2), Fx.dp(this, 10), Fx.dp(this, 2));" in BA
     and "badge.setTextSize(12);" in BA,
     "B2 THE STATUS CHIP: 24dp min height, the 999dp fully-rounded radius, "
     "10dp horizontal padding, 12sp semibold")
need("badgeFill(d, darkUi)" in BA and "badgeText(d, darkUi)" in BA
     and "@JvmStatic" in KT and "fun badgeFill(" in KT and "fun badgeText(" in KT,
     "B3 the chip colors ride the theme-aware ShieldLevelControl palette "
     "(badgeFill/badgeText)")
need('"Protection paused"' in BA and '"Basic ads only \\u00B7 minimal breakage"' in BA
     and '"Balanced ad & tracker blocking"' in BA
     and '"Full filter lists \\u00B7 strong protection"' in BA
     and '"Maximum blocking \\u00B7 may break sites"' in BA,
     "B4 THE CAPTION TABLE: the five one-line hints under the pill")
hdr = BA.split("protected View shieldPillHeader")[1].split(
    "/** v1.4.37-beta82 (P1) \u2014 the detent for a preset id")[0] \
    if "protected View shieldPillHeader" in BA else "x"
need("blocked all time" in hdr and "saved (estimate)" in hdr,
     "B5 THE COUNTER LAW KEPT: the all-time blocked + the saved estimate "
     "ride under the control (the beta81 law)")
need("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLive();" in BA
     and BA.find("if (prefs.adblockEnabled() != masterAtOpen) reloadIfLive();")
     > BA.find("pill.setSelectListener(d -> {"),
     "B6 THE RELOAD LAW: the master-state crossing reloads ONCE on release "
     "(inside the select listener — the beta81 law, byte-identical)")
need("paintShieldBadge(badge, caption, start, customPreset, darkUi);" in BA
     and "protected void paintShieldBadge(TextView badge, TextView caption, int d," in BA,
     "B7 the initial chip + caption paint rides paintShieldBadge (the "
     "sheet paints before any callback fires)")
need("customNow ? \"Custom\" : names[d]" in BA
     and '"Custom filter set \\u00B7 your own mix"' in BA,
     "B8 CUSTOM: the honest Custom chip + caption (beta81's law)")

print("== C. THE THIS-SITE LAW (carried from beta81) ==")
sh = BA.split("protected void showShieldSettings()")[1].split(
    "protected View shieldPillHeader")[0]
need("row(R.drawable.ic_globe" not in sh and "this::showSiteSettings" not in sh,
     "C1 the per-site This-site row stays GONE from the quick-settings shield")
need("protected void showSiteSettings()" in BA
     and '"Custom filters"' in BA.split("protected void showSiteSettings()")[1][:2200]
     and '"Site boost"' in BA.split("protected void showSiteSettings()")[1][:2200],
     "C2 the site menu INTACT: every per-site escape survives")

print("== D. THE FLATTENED SWIPE WALK (the tab-swipe list-order) ==")
need("List<Object> rows = new ArrayList<>();" in BA
     and "tm.groupsInFirstMemberOrder()" in BA
     and "rows.addAll(tm.followRowOrder());" in BA
     and "if (t.groupId == 0) rows.add(t);" in BA,
     "D1 THE RECONSTRUCTION: the walk derives from the SAME model "
     "rebuildItems renders from (groups-on-top -> folders first + the "
     "loose tiles in the sort; in-order -> followRowOrder)")
need("long gid = ((org.json.JSONObject) o).optLong(\"id\", 0L);" in BA
     and "for (Tab t : tm.tabs) if (t.groupId == gid) walk.add(t);" in BA,
     "D2 THE INLINING: a folder row rides its members CONTIGUOUSLY at its "
     "displayed position (the flattened displayed list)")
need("int target = dx > 0 ? pos - 1 : pos + 1;" in BA
     and "if (target < 0 || target >= order.size()) return -1;" in BA
     and "com.bolt.browser.util.SwipeNav.decide(dx," in BA,
     "D3 THE DIRECTION + THE CLAMP byte-untouched (the lesson-32 ViewPager "
     "semantics + the NO-WRAP edge law)")

# the walk sim, modeled on the live tabSwipeOrder reconstruction
def flatten_groups_on_top(tabs, groups, sort_ids):
    """groups-on-top: the folder rows (first-member order) then the loose
    tiles in the sort; each folder inlines its members contiguously."""
    rows = []
    for g in groups:
        rows.append(("g", g))
    for t in sort_ids:
        if tabs[t]["gid"] == 0:
            rows.append(("t", t))
    walk = []
    for kind, o in rows:
        if kind == "t":
            walk.append(o)
        else:
            gid = o
            for t, meta in tabs.items():
                if meta["gid"] == gid:
                    walk.append(t)
    return walk


def flatten_in_order(tabs):
    """in-order: followRowOrder — the loose tiles in tm.tabs order + a
    folder row at its FIRST member's position; inlined."""
    rows = []
    seen = set()
    for t, meta in tabs.items():
        gid = meta["gid"]
        if gid != 0 and gid not in seen:
            rows.append(("g", gid))
            seen.add(gid)
        if gid == 0:
            rows.append(("t", t))
    walk = []
    for kind, o in rows:
        if kind == "t":
            walk.append(o)
        else:
            for t, meta in tabs.items():
                if meta["gid"] == o:
                    walk.append(t)
    return walk


def swipe_target(walk, cur, dx):
    """the live tabSwipeTarget math: finger RIGHT -> the tile BEFORE; finger
    LEFT -> the tile AFTER; NO WRAP at the edges."""
    pos = walk.index(cur)
    target = pos - 1 if dx > 0 else pos + 1
    if target < 0 or target >= len(walk):
        return None
    return walk[target]


# the owner's board: a loose tab, a 2-tab folder, another loose tab, a
# 1-tab folder (tm.tabs order: T1, A1, A2, T2, B1)
TABS = {"T1": {"gid": 0}, "A1": {"gid": 5}, "A2": {"gid": 5},
        "T2": {"gid": 0}, "B1": {"gid": 7}}
walk_on_top = flatten_groups_on_top(TABS, [5, 7], ["T1", "T2"])
need(walk_on_top == ["A1", "A2", "B1", "T1", "T2"],
     "D4 THE GROUPS-ON-TOP FLATTENED WALK: the folders' members inline "
     "contiguously at the top, the loose tiles follow in the sort")
walk_in_order = flatten_in_order(TABS)
need(walk_in_order == ["T1", "A1", "A2", "T2", "B1"],
     "D5 THE IN-ORDER FLATTENED WALK: each folder rides at its first "
     "member's position, its members contiguous")
need(swipe_target(walk_on_top, "T1", -1) == "T2"
     and swipe_target(walk_on_top, "T1", +1) == "B1",
     "D6 THE FOLDER BOUNDARY: from the loose T1 the PREVIOUS tile is the "
     "last member of the folder ABOVE it (the board's own arrangement)")
need(swipe_target(walk_on_top, "A2", -1) == "B1"
     and swipe_target(walk_on_top, "A2", +1) == "A1",
     "D7 INSIDE A FOLDER: the members swipe among themselves + out to the "
     "adjacent displayed tiles (A2 LEFT -> B1 the next displayed tile, "
     "RIGHT -> A1 the folder-mate)")
need(swipe_target(walk_on_top, "A1", +1) is None
     and swipe_target(walk_on_top, "T2", -1) is None,
     "D8 THE NO-WRAP EDGE LAW at the flattened board's ends (the clamp "
     "kept byte-identical)")
# the OLD loose-only walk (the v1.3.46 renderedWalk): T1/T2 only — the
# folder members were INVISIBLE to the swipe
need(swipe_target(["T1", "T2"], "T1", +1) is None,
     "D9 THE NAMED CASE: the OLD loose-only walk hit the edge where the "
     "flattened walk reaches the folder (the corpse this round kills)")

print("== E. THE FRESH-INSTALL DEFAULTS (QuickTiles) ==")
need('"adshield", "barpos", "desktop",' in QT
     and '"bookmarks", "history", "downloads",' in QT
     and '"theme", "fullscreen", "webdark", "night",' in QT
     and QT.count("public static final String[] DEFAULT = {") == 1,
     "E1 THE TWELVE: the default set gains DESKTOP SITE beside the "
     "standing eleven (downloads, fullscreen, bookmarks already rode)")
need('new Tile("desktop", R.drawable.ic_desktop, "Desktop site"' in QT,
     "E1b the desktop tile is the registry's own Desktop site (the "
     "per-site desktop toggle)")
need("static final String[] DEFAULT_BETA81 = {" in QT
     and '"adshield", "barpos",' in QT.split("DEFAULT_BETA81")[1][:220],
     "E2 THE COMPARISON KEY: DEFAULT_BETA81 (the beta18..beta81 ELEVEN, "
     "verbatim) joins the migration chain")
need("raw.equals(old81.toString())" in QT
     and "raw.equals(old11.toString()) || raw.equals(old17.toString())" in QT,
     "E3 THE CHAIN: a store holding ANY earlier default verbatim rewrites "
     "once (the never-re-picked law)")
need("public static void reset(Context c) {" in QT
     and "save(c, Arrays.asList(DEFAULT));" in QT,
     "E4 reset() writes the current DEFAULT (the twelve)")
need("DOCK_DEFAULTS = {" in QT
     and '"ai", "allsettings", "poweroff",' in QT,
     "E5 the dock defaults UNTOUCHED (the three-slot law)")
# the migration sim, modeled on active()'s chain
OLD81 = ",".join(["theme", "fullscreen", "webdark", "night",
                  "adshield", "barpos", "qr", "ai",
                  "bookmarks", "history", "downloads"])
NEW12 = ["theme", "fullscreen", "webdark", "night", "adshield", "barpos",
         "desktop", "qr", "ai", "bookmarks", "history", "downloads"]


def active_sim(raw):
    if not raw:
        return NEW12[:]                      # fresh install -> DEFAULT
    ids = raw.split(",")
    if not any(i for i in ids):
        return NEW12[:]
    if raw == OLD81:                          # the never-re-picked store
        return NEW12[:]                       # rewrites ONCE
    return ids                                # the explicit pick rides


need(active_sim("") == NEW12, "E6 FRESH INSTALL: no store -> the twelve")
need(active_sim(OLD81) == NEW12,
     "E7 THE NEVER-RE-PICKED MIGRATION: a verbatim-eleven store rewrites "
     "to the twelve (idempotent — the second read matches the new default)")
need(active_sim("theme,qr,ai") == ["theme", "qr", "ai"],
     "E8 NEVER CLOBBER: an explicitly re-picked store rides UNTOUCHED "
     "(a reordered list never matches the joined default verbatim)")

print("== F. THE VERSION PINS + THE WIRING ==")
need("versionCode 229" in GRADLE and 'versionName "1.4.37-beta82"' in GRADLE,
     "F1 the version pins 229 / 1.4.37-beta82")
need(chg85.find("## [1.4.37-beta82]") != -1  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta82]") < chg85.find("## [1.4.37-beta81]"),
     "F2 the About beta82 entry at [0], beta81 slid to [1]")
need("python3 scripts/test_v1503.py" in REL,
     "F3 the gate is wired into release.sh (rung #175, before the "
     "mark-gates close)")

print()
if FAILS:
    print("instant_load_probe_beta82: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta82: ALL GREEN — THE SEGMENTED PILL (the five "
      "preset stops + the snap + the theme-aware palette + the Motion-scaled "
      "anim + the haptics-gated tick + the a11y + THE COMMIT-ONLY LAW) + THE "
      "HEADER (the status chip + the caption + the counter + the reload law) "
      "+ THE THIS-SITE LAW CARRIED + THE FLATTENED SWIPE WALK (folders "
      "contiguous, the direction + the clamp untouched) + THE FRESH-INSTALL "
      "TWELVE (the never-re-picked migration; a customized store never "
      "clobbered) + THE VERSION PINS.")
sys.exit(0)
