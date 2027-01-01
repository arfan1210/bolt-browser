#!/usr/bin/env python3
"""instant_load_probe_beta91.py — v1.4.37-beta91 Round 4 (THE LAST MAJOR
ROUND before stable: THE SETTINGS-SEARCH PERF + THE CONTAINER CORNER DOT +
THE OPEN-MY-GROUP-FIRST DOOR + THE WORKSPACES FULL-FIDELITY RESTORE + THE
SETTINGS-HOME FONT LAW + THE CONTAINER COOKIE SEED-ONCE + THE TESTER-PROBE
HARDENING)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta90 tree (the head 1af59cfe's code
tree: version pins read 237/1.4.37-beta90, the settings search renders
synchronously per keystroke with per-keystroke lowercase allocations and a
full column re-inflation, the container card wears the full teal rim + the
teal bottom strip, opening the tabs switcher always lands on the grid, the
workspaces serializer still drops groupId/profileId/home/active (the
ungrouping + de-containerizing corpse), the settings home's fonts are
hardcoded with no fontBoostBrowser read, the container clone re-seeds on
every copy-open + retries unconditionally after construction + writes
"Path=/; Secure" on every cookie line, and the tester probe reads at two
fixed ticks with no fallback selectors and no failure reason) / GREEN on
this tree."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
APP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
PREFS = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
GRADLE = rd("app/build.gradle")
TABCARD = rd("app/src/main/res/layout/item_tab_card.xml")
TABROW = rd("app/src/main/res/layout/item_tab_row.xml")
GCARD = rd("app/src/main/res/layout/item_group_card.xml")
GROW = rd("app/src/main/res/layout/item_group_row.xml")

print("A. the version")
need("versionCode 238" in GRADLE
     and 'versionName "1.4.37-beta91"' in GRADLE,
     "A1 build.gradle 238 / 1.4.37-beta91")

print("B. P1 THE SETTINGS-SEARCH PERF (precomputed keys + debounce + recycled rows)")
need('this.key = (title + " " + cat).toLowerCase();' in SHA,
     "B1 the Entry's PRECOMPUTED lowercase key (built once at index time)")
need("uiHandler.postDelayed(searchDebounce, 120);" in SHA
     and "removeCallbacks(searchDebounce)" in SHA,
     "B2 the ~120ms debounce (fast typing collapses to one render)")
need("q.trim().isEmpty()) { renderSearch(q); return; }" in SHA,
     "B3 clearing the field renders synchronously (the instant clear leg)")
need("SEARCH_ROW_CAP = 12" in SHA and "bindResultRow(shown, e)" in SHA,
     "B4 the recycled row pool (rebind, never re-inflate; capped column)")
need("rowPool.get(slot)" in SHA and "rowPool.get(i).setVisibility" in SHA,
     "B5 the pooled rows hide beyond the hit count (no stale hit leaks)")
need('"+" + (found - SEARCH_ROW_CAP) + " more' in SHA,
     "B6 the +N more affordance (a capped column never silently hides hits)")
need("searchClear = findViewById(R.id.btn_sh_search_clear);" in SHA,
     "B7 the clear button cached once (was a per-keystroke findViewById)")
need("e.key.contains(ql)" in SHA,
     "B8 the scan reads the precomputed key (no per-keystroke allocation)")
need("Ui.emptyState" in SHA and "ensureEmptyState" in SHA,
     "B9 the zero-hit empty state (cached, still honest)")

print("C. P5 THE SETTINGS-HOME FONT LAW (the slider honored + the exact +1sp)")
need("private float shFont(float old)" in SHA
     and "old + 0.5f + prefs.fontBoostBrowser() / 10f" in SHA,
     "C1 the shFont law: +0.5f base + the slider — at the default slider the "
     "rows read EXACTLY +1sp (never 1.5)")
need("heading.setTextSize(shFont(18));" in SHA
     and "name.setTextSize(shFont(14));" in SHA
     and "detail.setTextSize(shFont(11.5f));" in SHA,
     "C2 the heading + the category rows ride the law")
need("t.setTextSize(shFont(16));" in SHA
     and "menuLbl.setTextSize(shFont(13));" in SHA,
     "C3 the toggle rows + the strip label ride the law")
need("row.setPadding(Fx.dp(this, 16), Fx.dp(this, 9), Fx.dp(this, 16), Fx.dp(this, 9));" in SHA,
     "C4 the category rows' roomier horizontal padding (12 -> 16dp)")
need("title.setTextSize(shFont(16));" in SHA and "cat.setTextSize(shFont(12));" in SHA,
     "C5 the search result rows ride the law (slider moves them too)")

print("D. P2 THE CONTAINER CORNER DOT (the rim + the underline retired)")
need('android:id="@+id/v_container_dot"' in TABCARD
     and 'android:id="@+id/v_container_dot"' in TABROW,
     "D1 the loose card + row layouts carry the corner dot view")
need('android:id="@+id/v_container_dot"' in GCARD
     and 'android:id="@+id/v_container_dot"' in GROW,
     "D2 the folder card + row layouts carry the corner dot view")
need("containerDotBg()" in TA and "d.setColor(0xFF00897B);" in TA
     and "d.setAlpha(0xB3);" in TA,
     "D3 the ONE dot paint: the container teal, MUTED to 70% (low focus-steal)")
need("t.profileId > 0 ? View.VISIBLE : View.GONE" in TA,
     "D4 the loose card binds the dot (an ACTIVE container = halo AND dot)")
need("strip.setBackgroundColor(0xFF00897B)" not in TA,
     "D5 the container TEAL UNDERLINE retired (the strip = selection + group "
     "color only, the beta8 law completed)")
need("THE CONTAINER RIM RETIRED" in TA
     and "else if (t.profileId > 0) {" not in TA,
     "D6 the full rim branch retired from applySelVisuals")
need("containerInGroup ? View.VISIBLE : View.GONE" in TA,
     "D7 the folder's dot (the beta90 rim retired for the same dot language)")
need("return new H(row, thumb, title, dom, more, containerDot);" in TA
     and "tab.profileId > 0 ? View.VISIBLE : View.GONE" in TA,
     "D8 the sheet member row's dot (the rim retired there too)")

print("E. P3 THE OPEN-MY-GROUP-FIRST DOOR (default ON)")
need('public boolean openGroupFirst() { return b("openGroupFirst", true); }' in PREFS
     and "public void setOpenGroupFirst(boolean v)" in PREFS,
     "E1 the pref accessor pair (default ON)")
need('"Open my group first"' in APP and "prefs.setOpenGroupFirst(on)" in APP,
     "E2 the Appearance toggle row (Buttons & bars)")
need("openActiveGroupFirstIfOn()" in TA and "rv.post(() -> {" in TA,
     "E3 the switcher open resolves the door (posted after layout)")
need('!prefs.openGroupFirst()) return;' in TA and "at.groupId == 0) return;" in TA,
     "E4 OFF = the normal grid; a loose tab = the normal grid")
need('"tabs group-open auto=1"' in TA,
     "E5 the privacy-safe door diag")

print("F. P4 THE WORKSPACES FULL-FIDELITY RESTORE (the one-serializer law)")
need("@JvmField val rawTabs: List<org.json.JSONObject>" in WK
     and "@JvmField val groups: org.json.JSONArray?" in WK
     and "@JvmField val activeIdx: Int" in WK,
     "F1 the Space carries rawTabs (Tab.toJson shapes) + groups + activeIdx")
need("constructor(name: String, at: Long, profile: String," in WK,
     "F2 the legacy pair constructor (the migration + the seeded trio)")
need("t.optString(\"url\").isNotEmpty() || t.optBoolean(\"home\", false)" in WK,
     "F3 the v2 reader keeps home tabs (legacy pair entries load unchanged)")
need("fun liveTabJsons(c: Context): List<JSONObject>" in WK
     and "t.toJson()" in WK,
     "F4 the live snapshot rides Tab's OWN serializer (one-serializer law)")
need("fun liveGroups(c: Context)" in WK and "fun liveActive(c: Context)" in WK,
     "F5 the live groups + active-index snapshots")
need("fun switchTo(c: Context, target: String," in WK
     and "liveRaw: List<JSONObject>, liveGroups: JSONArray?," in WK,
     "F6 switchTo snapshots BOTH directions full-fidelity")
need("Workspaces.liveTabJsons(this), Workspaces.liveGroups(this)," in WA,
     "F7 doSwitch feeds the full snapshot")
need('if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }' in WA
     and 'if (o.has("group")) t.groupId = o.optLong("group")' in WA,
     "F8 the restore re-attaches containers by id + groups by id")
need('t.isHome = o.optBoolean("home", u.isEmpty())' in WA,
     "F9 home tabs stay home")
need("replaceGroups(it)" in WA and "public void replaceGroups(JSONArray incoming)" in PREFS,
     "F10 the space's OWN groups array re-creates the folders")
need("savedActive in tm.tabs.indices) savedActive else tm.tabs.size - 1" in WA,
     "F11 the switch lands on the SAVED active tab")
need('"workspace switch tabs="' in WA and '" home=" + homeKept' in WA,
     "F12 the privacy-safe switch diag (counts only)")

print("G. P6 THE CONTAINER COOKIE SEED-ONCE (the race + clobber + attributes)")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA,
     "G1 the seed state machine")
need('"container seed skip=already-seeded"' in BA
     and "container seed skip=jar-on-disk" in BA,
     "G2 the skip legs (this process + the on-disk jar probe)")
need("protected boolean containerJarOnDisk(int n)" in BA,
     "G3 the on-disk jar probe (no WebView needed)")
need("protected void awaitContainerSeed(int n)" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "G4 the bounded seed wait (<=1500ms, never a hang)")
need('"container seed wait="' in BA,
     "G5 the wait diag (ms + outcome)")
need("if (t != null && t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "G6 SEED-BEFORE-FIRST-NAV door 1: the loadInTab funnel")
need("if (t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "G7 door 2: the showTab restore-load block")
need("containerNavDone.add(mc.profileId);" in BA,
     "G8 the first-nav marker (the mid-flow boundary)")
need('"container seed"\n                                    + " skip=nav-committed' in BA,
     "G9 the mid-flow write skip (both clone threads honor the marker)")
need("wantsCopy && seedState(t.profileId) == SEED_FAILED) {" in BA,
     "G10 the CONDITIONAL retry (never after a successful seed)")
need('"container seed once=1"' in BA,
     "G11 the seed's proving line (once=1 cookies=N hosts=M)")
need("name.startsWith(\"__Host-\")" in BA and "name.startsWith(\"__Secure-\")" in BA,
     "G12 the prefix split (__Host-/__Secure- host-only)")
need('one + "; Domain=" + base' in BA and '"; Path=/; SameSite=None; Secure"' in BA,
     "G13 the attribute-fidelity line (Domain=<base> once per family + "
     "SameSite=None; Secure)")
need("seenDomainCookies" in BA,
     "G14 the dedup (never a duplicate Cookie row)")
need("attrs=domain+ss" in BA,
     "G15 the clone verdict names the attribute set")
need('"container seed once=1 fresh=1"' in BA,
     "G16 the fresh clear joins the seed discipline (Fresh stays clean)")

print("H. P7 THE TESTER-PROBE HARDENING (settle + retry + fallback + reason)")
need("final long[] ticks = {6000L, 10000L, 15000L, 21000L, 30000L};" in BA,
     "H1 the bounded retry chain (5 ticks, stops on a numeric score)")
need("reason=eval-null" in BA and '"tester page score=? calc=?"' in BA,
     "H2 the terminal failure line carries a REASON (never a bare ?)")
need("--liquid-title" in BA,
     "H3 the turtlecute score-ball CSS var fallback (read from its live JS)")
need("getElementById('adb_test_r')" in BA,
     "H4 the turtlecute totals fallback (Total/blocked ratio)")
need("[class*=score],[id*=score]" in BA,
     "H5 the generic score-element walk")
need("reason='not-run'" in BA,
     "H6 the not-run reason (the one-tap test never ran)")
need('"tester page score pending"' in BA,
     "H7 the quiet pending line (each retry names its state)")
need("[data-status],.result b" in BA,
     "H8 the widened status-census selectors")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the beta91 probe passes on this tree")
