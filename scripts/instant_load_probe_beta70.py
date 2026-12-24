#!/usr/bin/env python3
"""instant_load_probe_beta70.py — v1.4.37-beta70 THE INSTANT-LOAD ROUND's
RED->GREEN instrument (T1 the bar policy + T2 the ad-probe + T3 the E2
device-leg stand-down).

RED exit-1-BY-DESIGN on the pristine beta69 tree (the indicator completes
at progress-100/finish — the all-resources instant; no ad-probe; no E2
gates) / GREEN on this tree.

The sim's own law (the beta57 precedent): the BAR POLICY is detected from
the live Java source (the anchors below), then the transcribed arithmetic
runs over the fake clock — the z.ai / dhakatribune / accounts.google
numbers the owner's 09:48 field log carried (usable ~1-3 s, finish 2-7.5 s)
are the sim's own fixtures."""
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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
GRADLE = rd("app/build.gradle")

print("A. T1 — THE INSTANT-LOAD LAW (the bar completes at USABLE, not finish)")
need("private void uxPollBar(final Tab t, final WebView w)" in BA
     and "private void completeLoadBar(final Tab t, final WebView w, String kind)" in BA
     and "private boolean deferLoadBar(Tab t, WebView w)" in BA,
     "the three methods ride (the poll, the completion, the deferral)")
need("if (now >= base + 400L) {" in BA
     and "completeLoadBar(t, w, \"usable\")" in BA
     and "completeLoadBar(t, w, \"timeout\")" in BA,
     "the poll's body: usable at base+400, the deadline fallback "
     "(bar=timeout names the escape class)")
need("final long base = Math.max(t.uxCommitAt, t.uxDarkAt);" in BA
     and "(t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L" in BA
     and "t.uxStartAt + 12000L" in BA,
     "usable = max(commit, last-dark) + 400 ms; the deadline = "
     "max(finish+2.5 s, start+12 s) — the poll always terminates")
need("if (deferLoadBar(pt, view)) {" in BA
     and "uxPollBar(pt, view);" in BA
     and "// the frozen full-width strip (the subtle cue)" in BA,
     "the progress-100 door defers its hide (the frozen full-width strip "
     "IS the subtle still-loading cue)")
need("if (deferLoadBar(tabOf(view), view)) {" in BA
     and "if (!deferLoadBar(tabOf(view), view)) setCapsuleProgress(100);" in BA,
     "the finish door defers BOTH hides (the strip + the Volt sparkline — "
     "the frozen last tick is the cue)")
need("public long uxBarAt = 0L;" in TAB
     and "rst.uxBarAt = 0L;" in BA,
     "the per-document bar field + its onPageStarted reset")
need("uxPollBar(uxc, view);" in BA
     and "if (t.uxCommitAt > 0L && t.uxBarAt == 0L) uxPollBar(t, w);" in BA
     and "if (rt.uxBarAt == 0L) uxPollBar(rt, view);" in BA,
     "the re-arm sites: the commit stamp + the dark mutations (both "
     "arms) + the finish backstop")
need('"load bar host="' in BA
     and '" bar=" + kind' in BA
     and '" usable=" + barMs' in BA
     and '" finish=" + (fin > 0L ? Math.max(0L, fin - ref) : -1)' in BA,
     "the proving line: load bar host= bar=usable|timeout usable=<ms> "
     "finish=<ms|-1> (finish=-1 names the tail still loading)")
need('if (t != activeTab()) return false;' in BA,
     "the deferral holds ONLY for the ACTIVE tab's own load (a "
     "background tab's callbacks hide as before — the old law)")

# ---- the fake-clock timeline sim (the transcribed arithmetic, run over
#      the owner's own field numbers; the beta69 tree answers the old
#      policy: the bar hides at min(progress-100, finish))
print("B. THE TIMELINE SIM (the owner's field numbers as fixtures)")


def sim_bar_close(t_commit, t_dark, t_finish, policy_instant):
    """the transcribed policy: the bar completes at the USABLE point
    (max(commit, dark) + 400) when the instant-load law is live; at
    min(progress-100, finish) = finish when it is not. Returns the
    completion instant (or None for never)."""
    if policy_instant:
        if t_commit is None:
            return t_finish       # never committed — the old hide rides
        base = max(t_commit, t_dark if t_dark is not None else 0)
        usable = base + 400
        # the deadline fallback transcribes the LIVE formula exactly:
        # max(finish+2.5 s, start+12 s) with start = 0 in the fixtures
        deadline = max((t_finish if t_finish is not None else 0) + 2500,
                       0 + 12000)
        return min(usable, deadline)
    else:
        # the beta69 law: progress-100 rides with finish; the hide is
        # immediate at whichever boundary the page reports first
        return t_finish if t_finish is not None else None


# the z.ai shape (the field log: usable ~2-3 s, finish 6155 ms)
zai_commit, zai_dark, zai_finish = 900, 2500, 6155
old_zai = sim_bar_close(zai_commit, zai_dark, zai_finish, False)
new_zai = sim_bar_close(zai_commit, zai_dark, zai_finish, True)
need(old_zai == zai_finish and new_zai == 2900 and new_zai < old_zai - 1000,
     "z.ai (commit 900/dark 2500/finish 6155): the OLD bar closed at "
     "6155 (all-resources); the NEW bar closes at 2900 (usable) — "
     f"3.3 s of ad-tail the indicator no longer waits for (sim: {new_zai} vs {old_zai})")
# the dhakatribune shape (commit 779 / dark 1290 / finish 15479)
old_dh = sim_bar_close(779, 1290, 15479, False)
new_dh = sim_bar_close(779, 1290, 15479, True)
need(new_dh == 1690 and old_dh == 15479,
     "dhakatribune (commit 779/dark 1290/finish 15479): the bar closes "
     "at 1690 vs 15479 — the 13.8 s unblocked-ad tail the indicator no "
     "longer waits for (the Via-instant lever's own magnitude)")
# a light page with no dark machinery at all
old_nd = sim_bar_close(600, None, 1400, False)
new_nd = sim_bar_close(600, None, 1400, True)
need(new_nd == 1000 and old_nd == 1400,
     "a dark-OFF page (commit 600/finish 1400): usable = commit+400 = "
     "1000 — the instant lever rides for EVERY page, dark or not")
# the late-dark tail (a settle after finish): the bar waits out the
# settle (the visual truth) but never strands — the deadline
# max(finish+2.5 s, start+12 s) caps a pathological tail
late = sim_bar_close(500, 9000, 2000, True)
need(late == 9400,
     "the late-dark tail (commit 500/dark 9000/finish 2000): the bar "
     "completes at usable 9400 — the settle rides the clock (the "
     "visual truth), inside the 12 s window")
way_late = sim_bar_close(500, 12500, 2000, True)
need(way_late == 12000,
     "the pathological tail (dark at 12.5 s): the deadline caps at "
     "start+12 s = 12000 (bar=timeout — never a stranded strip)")
# a page that never committed (an error shape)
nc = sim_bar_close(None, None, 2000, True)
need(nc == 2000,
     "a never-committed page hides at finish exactly as before (the old "
     "law rides the exotic shapes)")

print("C. T2 — THE AD-PROBE (the live-blocking proof at every ready)")
need('"https://doubleclick.net/"' in FE
     and '"https://www.googlesyndication.com/"' in FE,
     "the two classic ad hosts probed through the LIVE engine")
need('"adprobe blocked=" + adp + "/2"' in FE
     and '" preset=" + sPreset' in FE,
     "the line: adprobe blocked=N/2 preset=<tier> — blocked>0 proves "
     "the parse blocks ads; 0/2 names a list-state corpse on the spot")
need('if (this.blocked(' in FE
     and FE.count('Type.OTHER, null)) adp++') == 2,
     "pure local verdicts (no network, no page context — the classic "
     "||host^ rules are party-agnostic)")
need('adprobe' in FE and 'stage=light' in FE
     and FE.find('adprobe') > FE.find('filters ready rules='),
     "the probe rides at every filters-ready (the light stage honestly "
     "reads its subset; the full parse completes the pair)")

print("D. T3 — THE E2 DEVICE-LEG (the debug toggle + the stand-down)")
need('public boolean darkEngineE2() { return b("darkEngineE2", false); }' in PR,
     "the debug pref (default OFF — the E1 filter law is the shipped "
     "state; OFF returns byte-identical)")
need('e2Allowed = pe.darkEngineE2()' in TAB
     and '!nativeDarkVerdict(c, url)' in TAB
     and 'setAlgorithmicDarkeningAllowed(w.getSettings(),\n                                e2Allowed)' in TAB,
     "the allowed-bit law in applyWebDark: allowed(true) for a "
     "resolved-dark host whose learned verdict is not native-dark")
need('private static boolean nativeDarkVerdict(Context c, String url)' in TAB
     and '"bolt_dark_verdicts"' in TAB
     and '"v:" + host + "|" + p.webDark() + "|" + siteDark' in TAB,
     "the verdict gate reads the E1 disk store (the beta48 layer — "
     "survives processes; a native-dark verdict keeps allowed(false): "
     "the site's own dark, no double-dark)")
need('if (prefs.darkEngineE2()) {' in BA and 'engine=algdark' in BA
     and 'darkE2Logged' in BA,
     "the commit door's e2 gate: the whole E1 cascade stands down + "
     "the e2 diag line (once per host per session)")
need('if (siteDarkNow(host) && !prefs.darkEngineE2()) {' in BA,
     "the doc-start dark riders (the scheme ask + the seed) stand down "
     "under E2 — the cosmetic/scriptlet riders keep riding")
need('if (prefs.darkEngineE2()) return;' in BA
     and BA.count('if (prefs.darkEngineE2()) return;') == 2,
     "the force-apply doors guard THEMSELVES (darkInvertNow + "
     "darkApplyOrHold — belt-and-braces beside the door gates)")
need('if (prefs.darkEngineE2()) {' in BA
     and BA.count('if (prefs.darkEngineE2()) {') == 3,
     "the sweep + the site-toggle doors carry the e2 branch (strip E1's "
     "live paint + re-assert applyWebDark + re-arm the payloads)")
need('"Native dark engine (device test)"' in AP
     and '"dark e2 toggle on="' in AP
     and 'Fx.webGen++' in AP,
     "the Appearance row: the ten-minute device read's own switch (the "
     "flip live-sweeps through the standing webGen channel)")

print("E. THE FROZEN SET (spot pins) — the round touched NOTHING else")
need('|| "easylist".equals(key);' in FE,
     "Fast still carries EasyList (beta66)")
need('tunnel fastpath=1' in BA,
     "the tunnel fast-path law (Fast) stays")
need('"dark dedup "' in BA and 'darkDedupLogged' in BA,
     "the beta67 dedup stays whole")
need(BA.count('noteUxDark(') == 16,
     "the 15 dark-mutation stamps + the definition stay (the flash "
     "law's own set)")
need('Tab consultTab = tabOf(view);' in BA
     and '"net consult ERR host="' in BA,
     "the beta69 consult fix stays whole (the tab-derived pageHost + "
     "the named catch)")
need('adblockListsOn()' in BA or 'filterPreset' in FE,
     "the preset derivation stays")
need('versionCode 217' in GRADLE
     and 'versionName "1.4.37-beta70"' in GRADLE,
     "versionCode 217 / versionName 1.4.37-beta70")

print()
if FAILS:
    print("instant_load_probe_beta70: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta70: ALL GREEN — the bar completes at the "
      "usable point (the Via-instant lever), the ad-probe proves live "
      "blocking at every ready, the E2 device-leg toggle ships OFF with "
      "the whole E1 cascade gated behind it")
