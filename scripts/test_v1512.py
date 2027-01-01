#!/usr/bin/env python3
"""test_v1512.py — the 184th rung: v1.4.37-beta91 (Round 4, THE LAST MAJOR
ROUND before stable: the settings-search perf + the container corner dot +
the open-my-group-first door + the workspaces full-fidelity restore + the
settings-home font law + the container cookie seed-once + the tester-probe
hardening). Static + transcribed-Java gates over the live tree.

Sections:
  A. the version stamp + the round's own identity
  B. P1 the settings-search perf (precomputed keys, debounce, recycled pool)
  C. P5 the settings-home font law (the slider honored, the exact +1sp)
  D. P2 the container corner dot (rim + underline retired, dot language)
  E. P3 the open-my-group-first door (default ON)
  F. P4 the workspaces full-fidelity restore (one-serializer + migration)
  G. P6 the container cookie seed-once (race + clobber + attributes closed)
  H. P7 the tester-probe hardening (settle + retry + fallback + reason)
  I. the probe + the standing invariants (About stable-only, CHANGELOG top)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


def need(cond, what):
    if not cond:
        NEED_FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


NEED_FAILS = []

GRADLE = rd("app/build.gradle")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
APP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
PREFS = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
CHANGELOG = rd("CHANGELOG.md")
ABOUT = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
TABCARD = rd("app/src/main/res/layout/item_tab_card.xml")
TABROW = rd("app/src/main/res/layout/item_tab_row.xml")
GCARD = rd("app/src/main/res/layout/item_group_card.xml")
GROW = rd("app/src/main/res/layout/item_group_row.xml")

print("A. THE VERSION STAMP + THE ROUND'S IDENTITY")
need("versionCode 263" in GRADLE, "A1 versionCode 263")
need('versionName "1.4.37-beta116"' in GRADLE, "A2 versionName 1.4.37-beta116")
need("## [1.4.37-beta116]" in CHANGELOG,
     "A3 the CHANGELOG carries the beta91 entry at the top")
need("Round 4" in CHANGELOG.split("## [1.4.37-beta116]")[1][:400],
     "A4 the entry names Round 4")

print("B. P1 THE SETTINGS-SEARCH PERF")
# v1.4.37-beta112 re-point (2026-12-31, zai P3): Entry widened private->
# package for the SHARED settings index (SettingsHomeActivity.buildIndexFor
# feeds the quick-settings sheet too); the key law itself is unchanged.
need(('private static class Entry {' in SHA or 'static class Entry {' in SHA)
     and 'this.key = (title + " " + cat).toLowerCase();' in SHA,
     "B1 the precomputed lowercase key at index-build time")
need("uiHandler.postDelayed(searchDebounce, 120);" in SHA
     and "removeCallbacks(searchDebounce)" in SHA
     and "q.trim().isEmpty()) { renderSearch(q); return; }" in SHA,
     "B2 the ~120ms debounced watcher + the synchronous clear leg")
need("SEARCH_ROW_CAP = 12" in SHA and "private void bindResultRow(int slot, Entry e)" in SHA,
     "B3 the recycled bounded pool (12 rows, rebound per query)")
need('"+" + (found - SEARCH_ROW_CAP) + " more' in SHA
     and "keep typing to narrow" in SHA,
     "B4 the +N more affordance")
need("rowPool.get(i).setVisibility(android.view.View.GONE);" in SHA,
     "B5 pooled rows hide beyond the hit count (no stale hit)")
need("e.key.contains(ql)" in SHA and "e.title.toLowerCase().contains(ql)" not in SHA,
     "B6 the scan reads ONLY the precomputed key")
need("searchClear = findViewById(R.id.btn_sh_search_clear);" in SHA
     and "android.view.View clearBtn = findViewById(R.id.btn_sh_search_clear);" not in SHA,
     "B7 the clear button cached once (the per-keystroke lookup retired)")
# the INDEX COMPLETENESS law: every entry class the buildIndex owns still
# exists (the search must still find every setting/subsetting/menu)
for probe_entry in ['getString(R.string.appearance)', '"Adjust wallpaper"',
                    '"Watch later"', '"Recently closed tabs"', 'getString(R.string.filter_lists)',
                    '"Sleep background tabs"', '"App lock"', '"Auto picture-in-picture"',
                    '"Weekly auto-backup"', '"Custom search engines"', '"Per-site dark overrides"',
                    'getString(R.string.userscripts)']:
    need(probe_entry in SHA, "B8 index completeness keeps " + probe_entry.strip('"'))

print("C. P5 THE SETTINGS-HOME FONT LAW")
need("private float shFont(float old)" in SHA
     and "old + 0.5f + prefs.fontBoostBrowser() / 10f" in SHA,
     "C1 the shFont law: old + 0.5f + boost (EXACTLY +1sp at the default "
     "slider — never 1.5)")
need("heading.setTextSize(shFont(18));" in SHA
     and "name.setTextSize(shFont(14));" in SHA
     and "detail.setTextSize(shFont(11.5f));" in SHA
     and "menuLbl.setTextSize(shFont(13));" in SHA,
     "C2 every main-menu surface rides the law (heading/category/strip)")
need("row.setPadding(Fx.dp(this, 16), Fx.dp(this, 9), Fx.dp(this, 16), Fx.dp(this, 9));" in SHA,
     "C3 the category rows' horizontal padding 12 -> 16dp")
need("row.setPadding(Fx.dp(this, 16), Fx.dp(this, 12), Fx.dp(this, 16), Fx.dp(this, 12));" in SHA,
     "C4 the toggle rows' horizontal padding 14 -> 16dp")
need('return old + 1f;' in SHA,
     "C5 the law's own degrade fallback (never throws)")

print("D. P2 THE CONTAINER CORNER DOT")
need(all('android:id="@+id/v_container_dot"' in x for x in (TABCARD, TABROW, GCARD, GROW)),
     "D1 all four row layouts carry the corner dot view")
need('android:visibility="gone"' in TABCARD and 'android:layout_gravity="bottom|start"' in TABCARD,
     "D2 the card's dot: gone by default, bottom|start (clear of the close "
     "button + the sleep marker)")
need("private static android.graphics.drawable.GradientDrawable containerDotBg()" in TA
     and "d.setColor(0xFF00897B);" in TA and "d.setAlpha(0xB3);" in TA,
     "D3 the ONE dot paint (the container teal, muted 70%)")
need("if (ch.containerDot != null) {" in TA
     and "t.profileId > 0 ? View.VISIBLE : View.GONE" in TA,
     "D4 the card bind toggles the dot (halo AND dot when active)")
need("strip.setBackgroundColor(0xFF00897B)" not in TA,
     "D5 the container teal underline RETIRED (the strip: selection + group "
     "color only)")
need("THE CONTAINER RIM RETIRED" in TA,
     "D6 the full rim branch retired from applySelVisuals")
need("containerInGroup ? View.VISIBLE : View.GONE" in TA
     and "gh.containerDot" in TA,
     "D7 the folder dot (same dot language; shows beside the halo too)")
need("h.containerDot != null" in TA
     and "return new H(row, thumb, title, dom, more, containerDot);" in TA,
     "D8 the sheet member row's dot")
need('"\\u00b7  container " + tab.profileId' in TA or "container \" + tab.profileId" in TA,
     "D9 the member title suffix survives (the isolation reads everywhere)")
need("attachDeckHalo(gh.itemView" in TA and "attachDeckHalo(h.itemView" in TA,
     "D10 the halo law untouched (the active indicator UNCHANGED)")

print("E. P3 THE OPEN-MY-GROUP-FIRST DOOR")
need('public boolean openGroupFirst() { return b("openGroupFirst", true); }' in PREFS,
     "E1 the pref (default ON)")
need('"Open my group first"' in APP,
     "E2 the Appearance toggle row")
need("protected void openActiveGroupFirstIfOn() {" in TA,
     "E3 the door's resolver")
need("rv.post(() -> {" in TA and "openActiveGroupFirstIfOn(); } catch" in TA,
     "E4 the posted wiring at every switcher open (fresh onCreate each tap)")
need("if (incognitoProcess) return;              // the private face keeps its own list law" in TA,
     "E5 the incognito face keeps its own list")
need('"tabs group-open auto=1"' in TA,
     "E6 the privacy-safe diag")

print("F. P4 THE WORKSPACES FULL-FIDELITY RESTORE")
need("@JvmField val rawTabs: List<org.json.JSONObject>" in WK,
     "F1 the Space's rawTabs (Tab.toJson shapes)")
need("@JvmField val groups: org.json.JSONArray?" in WK
     and "@JvmField val activeIdx: Int" in WK,
     "F2 the per-space groups array + the active index")
need("constructor(name: String, at: Long, profile: String," in WK,
     "F3 the legacy pair constructor (old seeds + migration ride it)")
need("fun liveTabJsons(c: Context): List<JSONObject>" in WK
     and "val o = t.toJson()" in WK
     and "synchronized(tm.tabs) {" in WK,
     "F4 the live snapshot: Tab's OWN serializer under the monitor")
need("liveRaw: List<JSONObject>, liveGroups: JSONArray?," in WK,
     "F5 switchTo's full-fidelity signature")
need('if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }' in WA,
     "F6 the restore re-attaches container profiles by id")
need('t.isHome = o.optBoolean("home", u.isEmpty())' in WA,
     "F7 home tabs stay home (and legacy url-only entries stay pages)")
need("public void replaceGroups(JSONArray incoming)" in PREFS
     and "replaceGroups(it)" in WA,
     "F8 the groups array restores wholesale")
need("savedActive in tm.tabs.indices) savedActive else tm.tabs.size - 1" in WA,
     "F9 the switch lands on the saved active tab")
need('"workspace switch tabs="' in WA and '" container=" + containersKept' in WA,
     "F10 the privacy-safe switch diag")
need("Workspaces.liveTabJsons(this), Workspaces.liveGroups(this)," in WA,
     "F11 save-here + editProfile ride the full snapshot too")
need("t.optString(\"url\").isNotEmpty() || t.optBoolean(\"home\", false)" in WK,
     "F12 the v2 reader accepts home entries; legacy pairs load unchanged")
need('if (live) Workspaces.liveTabJsons(this) else s.rawTabs' in WA
     and 'val live = s.name == Workspaces.active(this)' in WA,
     "F13 a profile rename never degrades a stored space to pairs")

print("G. P6 THE CONTAINER COOKIE SEED-ONCE")
need("SEED_NONE = 0, SEED_PENDING = 1, SEED_DONE = 2, SEED_FAILED = 3" in BA,
     "G1 the seed state machine")
need('"container seed skip=already-seeded"' not in BA,   # # v1.4.37-beta99 re-point (2026-12-29): the copy-mode skip leg RETIRES (the share needs no seed)
     "G2 RETIRED: the this-process skip leg (the shared jar is never seeded)")
need("protected boolean containerJarOnDisk(int n)" in BA   # # v1.4.37-beta99 re-point (2026-12-29): the method stays (pinned history, dead for copy mode)
     and "container seed skip=jar-on-disk" not in BA,
     "G3 the on-disk jar probe + its skip leg")
need("if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);" not in BA   # # v1.4.37-beta99 re-point (2026-12-29): the copy-time clone is RETIRED (a copy container shares main's live jar — nothing to clone)
     and "Tab.armSeedClone(n);" in BA and "seedSet(n, SEED_PENDING);" in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the copy open ARMS the file-clone seed (the beta99 shared-jar flag is reverted)
     "G4 the clone fires ONLY on a fresh arm (the clobber is dead) — the copy open arms the seed (the isolated, seeded jar)")
need("wantsCopy && seedState(t.profileId) == SEED_FAILED\n" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "&& !containerCarried(t.profileId)) {" not in BA   # # v1.4.37-beta100 re-point (2026-12-29): the retry guard is RETIRED (the block became the seed resolution)
     and "retryContainerManagerClone(t.profileId);" not in BA,   # # v1.4.37-beta100 re-point (2026-12-29): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     "G5 the construction retry — RETIRED at beta100: the seed resolution block owns the first construction")
need("protected void awaitContainerSeed(int n)" in BA
     and "l.await(1500, java.util.concurrent.TimeUnit.MILLISECONDS);" in BA,
     "G6 the bounded wait (<=1500ms, never a hang)")
need("if (t != null && t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "G7 the loadInTab funnel gate (door 1)")
need("if (t.profileId > 0) awaitContainerSeed(t.profileId);" in BA,
     "G8 the showTab restore-load gate (door 2)")
need("containerNavDone.add(mc.profileId);" in BA,
     "G9 the first-nav marker")
need('"container seed"\n                                    + " skip=nav-committed' in BA,
     "G10 the mid-flow write skip (NO writes after the first nav commits)")
need('"container seed once=1"' in BA and '" cookies=" + n2 + " hosts=" + hosts.size()' in BA,
     "G11 the seed's proving line (once=1 cookies=N hosts=M)")
need('"container seed once=1 fresh=1"' in BA,
     "G12 the fresh clear joins the seed discipline")
need("if (hostPrefix) {" in BA and "boolean securePrefix" not in BA,
     "G13 ONLY __Host- is host-only — __Secure- names ride the Domain leg "
     "(beta92 P1 re-point, dated: the beta91 host-only split was the "
     "cross-subdomain sign-in corpse)")
need('one + "; Domain=" + base' in BA,
     "G14 the Domain=<base> leg (once per name-family)")
need('"; Path=/; SameSite=None; Secure"' in BA,
     "G15 Path=/ + SameSite=None; Secure on every copy (the OAuth legs)")
need("seenDomainCookies" in BA and "String fam = name + \"@\" + base;" in BA,
     "G16 the family dedup (no duplicate Cookie rows)")
need("attrs=domain+ss" in BA,
     "G17 the clone verdict names the attribute set")
need('"container seed wait="' in BA,
     "G18 the wait diag line")
need("copied = copyCookiesToJar(dst, hosts);" in BA
     and "copyCookiesToJar(android.webkit.CookieManager dst,\n            java.util.HashSet<String> hosts)" in BA,
     "G19 the shared copy loop keeps its pinned signature (the v1460 law)")

print("H. P7 THE TESTER-PROBE HARDENING")
need("final long[] ticks = {6000L, 10000L, 15000L, 21000L, 30000L};" in BA,
     "H1 the bounded retry chain (settle + retry)")
need("probeState[0] == 1" in BA and "probeState[1] == 0" in BA,
     "H2 the chain stops on a numeric score / a dead tab")
need("reason=eval-null" in BA,
     "H3 the eval-null reason")
need('"tester page score=? calc=?"' in BA and "reason=" in BA,
     "H4 the terminal line names its reason (never a bare ?)")
need("--liquid-title" in BA,
     "H5 the turtlecute ball-var fallback (read from its live index.js)")
need("getElementById('adb_test_r')" in BA,
     "H6 the turtlecute totals fallback")
need("[class*=score],[id*=score]" in BA,
     "H7 the generic score-element walk")
need("reason='not-run'" in BA,
     "H8 the not-run reason (the one-tap test never ran)")
need('"tester page score pending"' in BA,
     "H9 the quiet pending line")

print("I. THE PROBE + THE STANDING INVARIANTS")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta116.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "I1 the probe is GREEN on this tree (instant_load_probe_beta116 — the "
     "RED-on-pristine-beta115 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")
need("versionCode 263" in BA or "263" in GRADLE,
     "I2 the round stamps its version (the version-chain message)")
# the About array STAYS STABLE-ONLY (the beta85 dec-4 law: betas ride
# CHANGELOG.md ONLY; no beta entry enters the About array until stable)
need("1.4.37-beta91" not in ABOUT and "1.4.37-beta90" not in ABOUT,
     "I3 the About array stays stable-only (no beta entries)")
need('"container clone=" + v2' in BA and '" httponly=- retry=1"' in BA,
     "I4 the v1460 retry-verdict pins still ride (the era law)")

print()
if NEED_FAILS:
    print("FAILURES (%d):" % len(NEED_FAILS))
    for f in NEED_FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta91 gate passes")
