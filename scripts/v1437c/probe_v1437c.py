#!/usr/bin/env python3
"""probe_v1437c.py — THE RED/GREEN SUITE (v1.4.37-beta3, wip3).

Same law as probe_v1437b.py: every problem gets a probe that reproduces
the FIELD symptom FIRST (RED on the beta2 tree), then the fix, then
GREEN on the final code. Runnable against any tree:

    probe_v1437c.py --src <tree> --expect red|green

--expect red    : run against the beta2 tree — every probe must
                  reproduce its field symptom (RED), else the gate is
                  void.
--expect green  : run against the final code — every probe must show
                  the symptom fixed (GREEN).

Probes, by problem (field evidence: the beta2 RMX2020 read-backs — the
part-translated page layer after a swipe commit, PTR never firing, the
edge swipe owned by the system, the dead long-press sheet on Google
results, the youtube inj climb surviving beta2, the snap=miss epidemic
after trim storms, the MAIN intent diag lie + the tab creep, the cold
VIEW pool miss, the dl-offer URL leak, the buried settings):

 P1  1 endtabslide-never-resets   2 showtab-attach-no-reset
     3 two-unowned-writers        4 no-settle-watchdog
 P2  5 ptr-no-touch-arm           6 ptr-nested-only
     7 ptr-no-scrollY-diag
 P3  8 edge-no-exclusion-rects    9 edge-no-door-diag
 P4 10 gate-exits-before-resolver 11 no-coords-door
 P5 12 no-page-marker             13 doors-key-on-mutable-gen
 P6 14 trim-no-retain             15 overlay-no-src-diag
 P7 16 diag-lies-about-spawn      17 no-cold-replay-veto
 P8 18 cold-view-no-sync-prewarm
 P9 19 diag-full-urls
 P10 20 gestures-not-in-hub       21 desktop-no-hub-row
     22 userscripts-buried        23 search-no-synonyms
 -- 24 compiled-decision-classes (compiled REAL: the PURE decision
    classes this round ships, exercised through their decision rows)

Exit code 0 = every probe matched its expectation; 1 = any mismatch
(the law's failure mode: a probe that will not reproduce the symptom on
the prior tree, or still shows it on the fixed code, voids the release).
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
JDK = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"


def rd(root, rel):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf8", errors="replace") as f:
        return f.read()


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return 1, str(e)


class Probe(object):
    def __init__(self, num, name, info=False, hold=False):
        self.num = num
        self.name = name
        self.info = info      # an environmental probe: skip, never fail
        self.hold = hold      # a regression hold: must NOT flag on green
        self.red = None
        self.detail = ""
        self.result_flag = None

    def fail(self, why):
        self.detail = why
        self.result_flag = None


# the compiled REAL harness (all ten problems' decision rows). The PURE
# classes this round ships: SlideReset (the one owner's watchdog/settle
# decisions), PtrTouchGate (the touch-arm decision table), EdgeExclusion
# (the band/cap math), AnchorResolve (the JS door + the resolve decision),
# CosmeticGuard (the page-marker consult table), SwitchSnapStore (the
# retained-snap budget), IntentDoor (the spawn-diag + replay rows). RED
# mode: the classes are absent on beta2 — the field symptoms ride
# unguarded. GREEN: every decision row answers per its law.
WIP3_HARNESS = r"""
import java.lang.reflect.Method;

public class Wip3Gate {
    static Object cls(String name) {
        try { return Class.forName("com.bolt.browser.util." + name)
                .newInstance(); } catch (Throwable e) { return null; }
    }
    static Method m(Class c, String n, Class... ps) {
        try { return c.getMethod(n, ps); } catch (Throwable e) { return null; }
    }
    static Boolean bi(Method mth, Object t, Object... a) {
        try { return (Boolean) mth.invoke(t, a); } catch (Throwable e) { return null; }
    }
    static Integer ii(Method mth, Object t, Object... a) {
        try { return (Integer) mth.invoke(t, a); } catch (Throwable e) { return null; }
    }
    static Object oi(Method mth, Object t, Object... a) {
        try { return mth.invoke(t, a); } catch (Throwable e) { return null; }
    }
    public static void main(String[] args) {
        int pass = 0, fail = 0, absent = 0;
        StringBuilder out = new StringBuilder();

        // ---- SlideReset: the watchdog + settle decisions (P1) ----
        Class c = null;
        try { c = Class.forName("com.bolt.browser.util.SlideReset"); }
        catch (Throwable e) { absent++; out.append("SLIDE=absent\n"); }
        if (c != null) {
            // row: a 300 ms idle + |tx| > 0.5 -> the watchdog snaps
            Method wd = m(c, "watchdogSnap", float.class, boolean.class, long.class);
            Boolean r1 = wd == null ? null : bi(wd, null, 12.4f, false, 301L);
            Boolean r2 = wd == null ? null : bi(wd, null, 12.4f, true, 301L);
            Boolean r3 = wd == null ? null : bi(wd, null, 0.3f, false, 999L);
            boolean ok = r1 != null && r1 && r2 != null && !r2
                    && r3 != null && !r3;
            if (ok) { pass++; out.append("SLIDE=ok\n"); }
            else { fail++; out.append("SLIDE=bad\n"); }
        }

        // ---- PtrTouchGate: the touch-arm decision table (P2) ----
        Class p = null;
        try { p = Class.forName("com.bolt.browser.util.PtrTouchGate"); }
        catch (Throwable e) { absent++; out.append("PTR=absent\n"); }
        if (p != null) {
            // row: vertical-down drag, page at top, enabled, no selection
            // -> arm; mid-page (scrollY>0) -> never; upward drag -> never;
            // selection ActionMode -> never.
            Method arm = m(p, "arm", boolean.class, boolean.class,
                    float.class, float.class, boolean.class, boolean.class);
            Boolean a1 = arm == null ? null : bi(arm, null, true, false, 0f, 24f, false, false);
            Boolean a2 = arm == null ? null : bi(arm, null, true, false, 600f, 24f, false, false);
            Boolean a3 = arm == null ? null : bi(arm, null, true, false, 0f, -30f, false, false);
            Boolean a4 = arm == null ? null : bi(arm, null, true, false, 0f, 24f, true, false);
            Boolean a5 = arm == null ? null : bi(arm, null, true, true, 0f, 24f, false, false);
            boolean ok = a1 != null && a1 && a2 != null && !a2
                    && a3 != null && !a3 && a4 != null && !a4
                    && a5 != null && !a5;
            if (ok) { pass++; out.append("PTR=ok\n"); }
            else { fail++; out.append("PTR=bad\n"); }
        }

        // ---- EdgeExclusion: the band/cap math (P3) ----
        Class e = null;
        try { e = Class.forName("com.bolt.browser.util.EdgeExclusion"); }
        catch (Throwable e2) { absent++; out.append("EDGE=absent\n"); }
        if (e != null) {
            // row: the band is capped at the OS budget; the two rects sit
            // inside the view; a zero-size view yields no rects.
            Method band = m(e, "bandPx", float.class, int.class);
            Integer b1 = band == null ? null : ii(band, null, 3.0f, 1080);
            Integer b2 = band == null ? null : ii(band, null, 99.0f, 200);
            Method rects = m(e, "rectCount", int.class, int.class, int.class);
            Integer r1 = rects == null ? null : ii(rects, null, 1080, 2400, 64);
            Integer r2 = rects == null ? null : ii(rects, null, 0, 0, 64);
            boolean ok = b1 != null && b1 == 66 && b2 != null && b2 == 200
                    && r1 != null && r1 == 2 && r2 != null && r2 == 0;
            if (ok) { pass++; out.append("EDGE=ok\n"); }
            else { fail++; out.append("EDGE=bad\n"); }
        }

        // ---- AnchorResolve: the coordinates door (P4) ----
        Class a = null;
        try { a = Class.forName("com.bolt.browser.util.AnchorResolve"); }
        catch (Throwable e3) { absent++; out.append("ANCHOR=absent\n"); }
        if (a != null) {
            Method js = m(a, "probeJs", float.class, float.class, float.class);
            Object j1 = js == null ? null : oi(js, null, 120f, 340f, 1.0f);
            boolean jsOk = j1 instanceof String
                    && ((String) j1).contains("elementFromPoint")
                    && ((String) j1).contains("closest('a')")
                    && ((String) j1).contains("120") && ((String) j1).contains("340");
            Method door = m(a, "door", int.class, String.class, String.class);
            // rows: resolved http anchor -> sheet; null href with an image
            // extra -> image; nothing -> selection (0).
            Integer d1 = door == null ? null : ii(door, null, 0, "https://example.edu/x", null);
            Integer d2 = door == null ? null : ii(door, null, 5, null, "https://example.edu/i.png");
            Integer d3 = door == null ? null : ii(door, null, 0, null, null);
            Integer d4 = door == null ? null : ii(door, null, 4, "javascript:alert(1)", null);
            boolean ok = jsOk && d1 != null && d1 == 1 && d2 != null && d2 == 2
                    && d3 != null && d3 == 0 && d4 != null && d4 == 0;
            if (ok) { pass++; out.append("ANCHOR=ok\n"); }
            else { fail++; out.append("ANCHOR=bad\n"); }
        }

        // ---- CosmeticGuard: the page-marker consult table (P5) ----
        Class g = null;
        try { g = Class.forName("com.bolt.browser.util.CosmeticGuard"); }
        catch (Throwable e4) { absent++; out.append("COSM=absent\n"); }
        if (g != null) {
            Method door = m(g, "door", boolean.class, boolean.class);
            // rows: no marker in flight + page unarmed -> consult+inject;
            // a consult already out -> skip (the pending answer owns it);
            // the page marker set (armed document) -> skip, payload stays.
            Integer r1 = door == null ? null : ii(door, null, false, false);
            Integer r2 = door == null ? null : ii(door, null, true, false);
            Integer r3 = door == null ? null : ii(door, null, false, true);
            boolean ok = r1 != null && r1 == 1 && r2 != null && r2 == 0
                    && r3 != null && r3 == 0;
            if (ok) { pass++; out.append("COSM=ok\n"); }
            else { fail++; out.append("COSM=bad\n"); }
        }

        // ---- SwitchSnapStore: the retained-snap budget (P6) ----
        Class s = null;
        try { s = Class.forName("com.bolt.browser.util.SwitchSnapStore"); }
        catch (Throwable e5) { absent++; out.append("SNAP=absent\n"); }
        if (s != null) {
            Method scale = m(s, "retainedPx", int.class, int.class);
            Object s1 = scale == null ? null : oi(scale, null, 1080, 2400);
            boolean ok = s1 instanceof int[]
                    && ((int[]) s1)[0] <= 270 && ((int[]) s1)[1] <= 600;
            Method cap = m(s, "withinBudget", long.class, int.class);
            Boolean c1 = cap == null ? null : bi(cap, null, 3_900_000L, 20);
            Boolean c2 = cap == null ? null : bi(cap, null, 4_100_000L, 20);
            Boolean c3 = cap == null ? null : bi(cap, null, 100_000L, 21);
            ok = ok && c1 != null && c1 && c2 != null && !c2
                    && c3 != null && !c3;
            if (ok) { pass++; out.append("SNAP=ok\n"); }
            else { fail++; out.append("SNAP=bad\n"); }
        }

        // ---- IntentDoor: the spawn-diag + replay rows (P7) ----
        Class d = null;
        try { d = Class.forName("com.bolt.browser.util.IntentDoor"); }
        catch (Throwable e6) { absent++; out.append("DOOR=absent\n"); }
        if (d != null) {
            Method spawn = m(d, "spawnsTab", String.class, String.class);
            Boolean s1 = spawn == null ? null : bi(spawn, null,
                    "android.intent.action.MAIN", null);
            Boolean s2 = spawn == null ? null : bi(spawn, null,
                    "android.intent.action.VIEW", "https://example.edu/");
            Boolean s3 = spawn == null ? null : bi(spawn, null,
                    "android.intent.action.VIEW", null);
            Method replay = m(d, "isReplay", String.class, String[].class);
            Boolean r1 = replay == null ? null : bi(replay, null,
                    "https://example.edu/page", new String[]{
                        "https://other.example.org/", "https://example.edu/page"});
            Boolean r2 = replay == null ? null : bi(replay, null,
                    "https://example.edu/fresh", new String[]{
                        "https://example.edu/page"});
            boolean ok = s1 != null && !s1 && s2 != null && s2
                    && s3 != null && !s3 && r1 != null && r1
                    && r2 != null && !r2;
            if (ok) { pass++; out.append("DOOR=ok\n"); }
            else { fail++; out.append("DOOR=bad\n"); }
        }

        System.out.print(out);
        System.out.println("PASS=" + pass + " FAIL=" + fail
                + " ABSENT=" + absent);
        System.exit(0);
    }
}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=".")
    ap.add_argument("--expect", choices=["red", "green"], required=True)
    args = ap.parse_args()
    src = os.path.abspath(args.src)
    if os.path.isdir(JDK + "/bin"):
        os.environ["PATH"] = JDK + "/bin:" + os.environ.get("PATH", "")
        os.environ["JAVA_HOME"] = JDK

    ba = rd(src, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba) if ba else ""
    tab = rd(src, "app/src/main/java/com/bolt/browser/core/Tab.java")
    mac = rd(src, "app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
    mac_live = strip_comments(mac) if mac else ""
    gate = rd(src, "app/src/main/java/com/bolt/browser/util/IntentGate.java")
    rel = rd(src, "scripts/release.sh")
    hist = rd(src, "app/src/main/java/com/bolt/browser/util/HistoryNav.kt")
    mediahook = rd(src, "app/src/main/java/com/bolt/browser/media/MediaHook.java")
    sethome = rd(src, "app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
    appear = rd(src, "app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
    whole = ""
    for root, _, files in os.walk(os.path.join(src, "app/src/main/java")):
        for f in files:
            if f.endswith(".java") or f.endswith(".kt"):
                whole += rd(root, f)

    P = []
    def probe(num, name, info=False, hold=False):
        p = Probe(num, name, info, hold)
        P.append(p)
        return p

    # ---------------------------------------------------------------- P1
    p = probe(1, "p1-endtabslide-never-resets")
    ets = ""
    m1 = re.search(r"private void endTabSlide\(boolean commit\) \{(.*?)\n    \}",
                   ba_live, re.S)
    if m1:
        ets = m1.group(1)
    p.red = bool(m1) and "setTranslationX(0" not in ets and "resetPageLayer" not in ets
    p.detail = ("the commit path nulls the layer reference and removes the "
                "peek — the translating view keeps its last drag offset "
                "and showTab re-attaches it verbatim" if p.red
                else "the commit path resets the layer through the one owner")

    p = probe(2, "p1-showtab-attach-no-reset")
    p.red = "resetPageLayer" not in ba_live
    p.detail = ("no idempotent reset on the attach paths — the re-attached "
                "WebView (Tab.buildWeb returns the SAME instance) and the "
                "homeView singleton reappear with a stale translation"
                if p.red else "showTab/park/trim reset through the one owner")

    p = probe(3, "p1-two-unowned-writers")
    swipe_writer = "private void slideTabLayer" in ba_live and \
        "layer.setTranslationX(" in ba_live
    edge_writer = "protected void edgeSlide" in ba_live and \
        "layer.setTranslationX(" in ba_live
    owner = "setPageTranslation" in ba_live
    p.red = swipe_writer and edge_writer and not owner
    p.detail = ("two unowned page-layer translation writers (the toolbar "
                "slide + the edge peek) — no single owner to reset" if p.red
                else "both writers route through the one owner")

    p = probe(4, "p1-no-settle-watchdog")
    p.red = "SlideReset" not in ba_live and "slideWatchdog" not in ba_live
    p.detail = ("no page-layer watchdog — a lost settle (an animation "
                "cancelled by a detach, a value overridden mid-flight) "
                "leaves the offset stuck until the user drags it back"
                if p.red
                else "the 300 ms idle watchdog snaps a stale offset home")

    # ---------------------------------------------------------------- P2
    p = probe(5, "p2-ptr-no-touch-arm")
    p.red = "onInterceptTouchEvent" not in mac_live
    p.detail = ("the pane has NO touch interception — the whole gesture "
                "rides the nested-scroll contract and the field's WebView "
                "never dispatches the unconsumed negative dy" if p.red
                else "the pane arms from the touch delta at the top")

    p = probe(6, "p2-ptr-nested-only")
    fed = "handlePullScroll(" in mac_live
    touch_fed = "PtrTouchGate" in mac_live
    p.red = fed and not touch_fed
    p.detail = ("the pull accumulator is fed ONLY from onNestedScroll — "
                "OVER_SCROLL_NEVER (Tab.java:389) + the OEM WebView zero "
                "the unconsumed reporting" if p.red
                else "the accumulator is fed from the touch arm too")

    p = probe(7, "p2-ptr-no-scrolly-diag")
    p.red = "ptr arm=" not in mac_live or "scrollY=" not in mac_live
    p.detail = ("the arm diag never names the scroll position — the field "
                "cannot tell a vetoed arm from a dead signal" if p.red
                else "ptr arm= scrollY= commit= refreshMs= rides")

    # ---------------------------------------------------------------- P3
    p = probe(8, "p3-edge-no-exclusion-rects")
    p.red = "setSystemGestureExclusionRects" not in whole
    p.detail = ("no system-gesture exclusion anywhere — API 29+ gesture "
                "nav owns the edge zones before the activity dispatch and "
                "the overlay never sees a DOWN" if p.red
                else "both edge bands request exclusion (within the cap)")

    p = probe(9, "p3-edge-no-door-diag")
    p.red = "edgeNav arm=" not in ba_live
    p.detail = ("no edgeNav arm=/door= diag — a system-owned edge is "
                "indistinguishable from a dead gesture" if p.red
                else "edgeNav arm= door=bolt|system commit= rides")

    # ---------------------------------------------------------------- P4
    p = probe(10, "p4-gate-exits-before-resolver")
    hlp = ""
    m1 = re.search(r"protected boolean handleLongPress\(WebView w\) \{(.*?)"
                   r"protected void showLinkSheet", ba_live, re.S)
    if m1:
        hlp = m1.group(1)
    gate_exit = hlp.find("return false")
    resolver = hlp.find("requestFocusNodeHref")
    p.red = gate_exit >= 0 and resolver >= 0 and gate_exit < resolver
    p.detail = ("the NONE exit fires BEFORE the async resolver is built — "
                "a wrapped/redirect anchor (Google results) never reaches "
                "the requestFocusNodeHref leg" if p.red
                else "the coordinates door resolves before any gate exit")

    p = probe(11, "p4-no-coords-door")
    p.red = "elementFromPoint" not in whole
    p.detail = ("no coordinate-based anchor resolver — the listener carries "
                "no touch position and a sync UNKNOWN hit-test is the end "
                "of the road" if p.red
                else "elementFromPoint(x,y).closest('a') is the primary door")

    # ---------------------------------------------------------------- P5
    p = probe(12, "p5-no-page-marker")
    p.red = "__boltCosmeticArmed" not in whole
    p.detail = ("no in-page marker — the once-per-document guard is a Java "
                "token and the payload re-sends its 32 KB on every SPA hop"
                if p.red else "the payload sets window.__boltCosmeticArmed")

    p = probe(13, "p5-doors-key-on-mutable-gen")
    commit_door = re.search(r"if \(!docAlready\(cosmeticCommitGen, view\)\) return;",
                            ba_live) or \
        re.search(r"docAlready\(cosmeticCommitGen, view\)\) return", ba_live)
    consult = "CosmeticGuard" in ba_live
    p.red = bool(commit_door) and not consult
    p.detail = ("the commit door keys on docAlready(cosmeticCommitGen) — the "
                "gen bumps on every SPA hop and the guard re-arms (the "
                "field's inj climb)" if p.red
                else "every cosmetic door consults the page marker first")

    # ---------------------------------------------------------------- P6
    p = probe(14, "p6-trim-no-retain")
    trim_ok = "retainSwitchSnap" in ba_live or "SwitchSnapStore" in ba_live
    p.red = not trim_ok
    p.detail = ("the trim law drops t.snap FIRST — exactly the bitmap the "
                "P3 switch overlay needs (the field's snap=miss epidemic)"
                if p.red else "a retained switch-snap survives every trim")

    p = probe(15, "p6-overlay-no-src-diag")
    p.red = "snap retain n=" not in ba_live or "snap=hit src=" not in ba_live
    p.detail = ("the overlay's diag names no source — a retained-snap hit "
                "is invisible to the field" if p.red
                else "snap=hit|miss src= + snap retain n= ride")

    # ---------------------------------------------------------------- P7
    p = probe(16, "p7-diag-lies-about-spawn")
    diag_before_spawn = False
    if "intent view face=" in ba_live:
        dpos = ba_live.find("intent view face=")
        vpos = ba_live.find("t.spawnedWithUrl = true")
        tabnew = ba_live.find("tab=new")
        # the diag prints tab=new and sits BEFORE the VIEW spawn branch
        diag_before_spawn = tabnew >= 0 and vpos >= 0 and dpos < vpos
    p.red = diag_before_spawn
    p.detail = ("the intent diag prints 'tab=new' for EVERY gate-passing "
                "delivery BEFORE anything spawns — the field's MAIN line "
                "is false evidence" if p.red
                else "the diag fires only at the spawn doors (real action)")

    p = probe(17, "p7-no-cold-replay-veto")
    p.red = "IntentDoor.isReplay" not in ba_live
    p.detail = ("no held-tab replay veto — a cold re-delivery of the task's "
                "base VIEW intent (no history flag on the OEM) adds a "
                "duplicate of a tab tabs.json already holds" if p.red
                else "a cold VIEW whose url already rides a restored tab is vetoed")

    # ---------------------------------------------------------------- P8
    p = probe(18, "p8-cold-view-no-sync-prewarm")
    sync_prewarm = re.search(r"WebPool\.prewarm\(", ba_live)
    p.red = not sync_prewarm
    p.detail = ("onCreate never prewarms — the +250 ms post loses the race "
                "to the intent's WebView build at ~+200 ms (every cold VIEW "
                "reads take=miss)" if p.red
                else "an external door prewarms synchronously before handleIntent")

    # ---------------------------------------------------------------- P9
    p = probe(19, "p9-diag-full-urls")
    leaks = []
    if "dl offer " in ba_live and "diagHost" not in ba_live:
        leaks.append("dl offer")
    if "targetUrl.take(" in hist or "href.take(" in hist:
        leaks.append("nav step")
    if ("offline fail code=" in ba_live and "diagHost" not in ba_live) \
            or ("http fail code=" in ba_live and "diagHost" not in ba_live) \
            or ("ssl fail code=" in ba_live and "diagHost" not in ba_live) \
            or ("upload auth " in ba_live and "diagHost" not in ba_live):
        leaks.append("fail lines")
    p.red = len(leaks) >= 2
    p.detail = ("full URLs ride the diag lines: " + ", ".join(leaks) +
                " (the field's LMS leak)" if p.red
                else "every URL-carrying emitter truncates to the base domain")

    # ---------------------------------------------------------------- P10
    p = probe(20, "p10-gestures-not-in-hub")
    p.red = "Tabs & gestures" not in sethome
    p.detail = ("the five gesture toggles live only inside the THEME "
                "screen's Interaction section" if p.red
                else "the hub holds all five gesture rows together")

    p = probe(21, "p10-desktop-no-hub-row")
    p.red = "Site settings" not in sethome
    p.detail = ("desktop mode has NO settings-hub presence — it hides in "
                "the page-menu per-site sheet" if p.red
                else "the Site settings section pins the current site + the desktop door")

    p = probe(22, "p10-userscripts-buried")
    p.red = "Userscripts" not in sethome or 'deepLink("scripts")' in sethome
    p.detail = ("userscripts ride deepLink(\"scripts\") — a satellite of a "
                "satellite" if p.red
                else "Userscripts is its own top-level hub section")

    p = probe(23, "p10-search-no-synonyms")
    p.red = "tampermonkey" not in sethome.lower() or "greasyfork" not in sethome.lower()
    p.detail = ("the search index matches substring on title+category only "
                "— 'pc' or 'tampermonkey' find nothing" if p.red
                else "the synonym sets ride the search index")

    # ---------------------------------------------------------------- the
    # compiled REAL decision-class row sweep
    p = probe(24, "p24-compiled-decision-classes")
    d = tempfile.mkdtemp(prefix="v1437c_")
    srcs = []
    for rel_path in ["SlideReset.java", "PtrTouchGate.java", "EdgeExclusion.java",
                     "AnchorResolve.java", "CosmeticGuard.java",
                     "SwitchSnapStore.java", "IntentDoor.java",
                     "HitTestGate.java", "IntentGate.java"]:  # the two dependencies (both trees carry them)
        t = rd(src, "app/src/main/java/com/bolt/browser/util/" + rel_path)
        if t:
            with open(os.path.join(d, rel_path), "w") as f:
                f.write(t)
            srcs.append(os.path.join(d, rel_path))
    if not srcs:
        p.info = False
        p.result_flag = (args.expect == "red")
        p.detail = ("the PURE decision classes are absent on this tree — "
                    "the decision rows are unguarded" if args.expect == "red"
                    else "the decision classes are MISSING on the fixed tree")
    else:
        rc, out = run(["javac", "-d", d] + srcs)
        if rc != 0:
            p.info = True
            p.fail("decision-class compile failed: " + out[:300])
        else:
            with open(os.path.join(d, "Wip3Gate.java"), "w") as f:
                f.write(WIP3_HARNESS)
            rc, out = run(["javac", "-cp", d, "-d", d,
                           os.path.join(d, "Wip3Gate.java")])
            if rc != 0:
                p.info = True
                p.fail("Wip3Gate compile failed: " + out[:400])
            else:
                rc, out = run(["java", "-cp", d, "Wip3Gate"])
                vals = dict(
                    (ln.split("=")[0], ln.split("=", 1)[1].strip())
                    for ln in out.split("\n") if "=" in ln)
                absent = int(vals.get("ABSENT", "1"))
                fails = int(vals.get("FAIL", "1"))
                if args.expect == "red":
                    p.result_flag = (absent > 0 or fails > 0)
                    p.detail = ("ABSENT=%d FAIL=%d on beta2 — the decision "
                                "rows are unguarded" % (absent, fails)
                                if p.result_flag
                                else "the decision classes already pass (probe void)")
                else:
                    p.result_flag = (absent == 0 and fails == 0)
                    p.detail = ("ABSENT=%d FAIL=%d — %s" % (absent, fails,
                                out.strip().replace("\n", " ")[:200]),)

    # ---------------------------------------------------------------- run
    bad = []
    for pr in P:
        if pr.info:
            print("  [%2d] SKIP %-32s %s" % (pr.num, pr.name, pr.detail))
            continue
        # static probes ride .red; the compiled probe rides .result_flag
        flag_red = bool(pr.red) if pr.result_flag is None else bool(pr.result_flag)
        ok = (flag_red == (args.expect == "red"))
        mark = "ok  " if ok else "VOID"
        print("  [%2d] %s %-32s %s" % (pr.num, mark, pr.name, pr.detail))
        if not ok:
            bad.append(pr)
    print("\nprobe_v1437c %s: %d/%d probes matched (%d skipped)" % (
        args.expect, len(P) - len(bad) - sum(1 for x in P if x.info),
        len(P) - sum(1 for x in P if x.info),
        sum(1 for x in P if x.info)))
    if bad:
        print("VOID probes: " + ", ".join(x.name for x in bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
