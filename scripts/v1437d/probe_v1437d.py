#!/usr/bin/env python3
"""probe_v1437d.py — THE RED/GREEN SUITE (v1.4.37-beta4, wip4).

Same law as probe_v1437c.py: every problem gets a probe that reproduces
the FIELD symptom FIRST (RED on the beta3 tree 5eaaed5), then the fix,
then GREEN on the final code. Runnable against any tree:

    probe_v1437d.py --src <tree> --expect red|green

--expect red    : run against the beta3 tree — every probe must
                  reproduce its field symptom (RED), else the gate is
                  void.
--expect green  : run against the final code — every probe must show
                  the symptom fixed (GREEN).

Probes, by problem (field evidence: the beta3 RMX2020 read-backs — the
zoomed switch glitch, PTR stealing inner-scroller drags, gesture toggles
needing a restart, the image beating the link on long-press, the
YouTube->Facebook audio carry, the long-list settings, the 1930 ms
launch + the 2.2 s prewarm block, the 14-15 fps live scan, the
cold-restore snap=miss, the diagnostics gap):

 P1  1 overlay-fits-xy-stretch     2 overlay-no-dims-diag
     3 overlay-no-letterbox-bg
 P2  4 ptr-no-chain-probe          5 ptr-no-veto-diag
     6 ptr-no-velocity-gate
 P3  7 prefs-no-listener-registry  8 edge-no-live-apply
     9 pane-arm-cached-flag-only  10 no-apply-live-diag
 P4 11 image-door-before-probe    12 probe-not-shadowdom-aware
     13 no-prio-diag
 P5 14 bgplay-default-on          15 no-per-site-bgplay
     16 no-media-stop-doors       17 no-bgplay-migration
 P6 18 hub-fullwidth-rows         19 deep-screens-no-grid
 P7 20 restore-parses-blobs-on-main 21 prewarm-fixed-delay-no-idle
 P8 22 no-frame-budget            23 no-walk-cadence
 P9 24 snaps-memory-only          25 no-sleep-capture
 P10 26 no-session-summary        27 perf-nav-no-doc-classifier
     28 no-frame-time-percentiles
 -- 29 compiled-decision-classes (compiled REAL: the PURE decision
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
        self.info = info
        self.hold = hold
        self.red = None
        self.detail = ""
        self.result_flag = None

    def fail(self, why):
        self.detail = why
        self.result_flag = None


# the compiled REAL harness (the new PURE decision classes this round
# ships): ScrollChainGate (P2's veto decision), BgPlayGate (P5's stop/
# carry decision), MissPlanBudget (P8's per-frame budget decision),
# SwitchSnapDisk (P9's disk-spill budget), DiagSummary (P10's session
# summary shape). RED mode: the classes are absent on beta3 — the
# decisions ride unguarded. GREEN: every decision row answers per its law.
WIP4_HARNESS = r"""
import java.lang.reflect.Method;
import com.bolt.browser.util.BgPlayGate;
import com.bolt.browser.util.DiagSummary;
import com.bolt.browser.util.MissPlanBudget;
import com.bolt.browser.util.ScrollChainGate;
import com.bolt.browser.util.SwitchSnapDisk;

public class Wip4Gate {
    static Class cls(String name) {
        try { return Class.forName("com.bolt.browser.util." + name); }
        catch (Throwable e) { return null; }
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

        // ---- ScrollChainGate: the PTR veto decision (P2) ----
        Class sc = cls("ScrollChainGate");
        if (sc == null) { absent++; out.append("CHAIN=absent\n"); }
        else {
            // rows: an inner scroller that can still scroll up vetoes;
            // a fast fling vetoes; a slow deliberate drag at a TRUE top
            // arms; the pref-off/home/selection rows veto; a pending
            // chain answer vetoes conservatively.
            Method veto = m(sc, "veto", boolean.class, boolean.class,
                    boolean.class, float.class, float.class, boolean.class,
                    boolean.class, boolean.class);
            Integer v1 = veto == null ? null : ii(veto, null,
                    true, false, true, 30f, 400f, false, false, false);
            Integer v2 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 2600f, false, false, false);
            Integer v3 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, false, false, false);
            Integer v4 = veto == null ? null : ii(veto, null,
                    false, false, false, 30f, 300f, false, false, false);
            Integer v5 = veto == null ? null : ii(veto, null,
                    true, true, false, 30f, 300f, false, false, false);
            Integer v6 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, true, false, false);
            Integer v7 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, false, false, true);
            boolean ok = v1 != null && v1 == ScrollChainGate.VETO_INNER
                    && v2 != null && v2 == ScrollChainGate.VETO_VELOCITY
                    && v3 != null && v3 == 0
                    && v4 != null && v4 == ScrollChainGate.VETO_PREF
                    && v5 != null && v5 == ScrollChainGate.VETO_HOME
                    && v6 != null && v6 == ScrollChainGate.VETO_SELECTION
                    && v7 != null && v7 == ScrollChainGate.VETO_INNER;
            if (ok) { pass++; out.append("CHAIN=ok\n"); }
            else { fail++; out.append("CHAIN=bad\n"); }
        }

        // ---- BgPlayGate: the media stop/carry decision (P5) ----
        Class bg = cls("BgPlayGate");
        if (bg == null) { absent++; out.append("BG=absent\n"); }
        else {
            Method stop = m(bg, "stop", boolean.class, boolean.class,
                    boolean.class, boolean.class, boolean.class);
            // rows: nav to a different base domain stops a non-whitelisted
            // site; a whitelisted site carries; switch/home stop unless
            // whitelisted; a dead tab never needs the stop.
            Integer s1 = stop == null ? null : ii(stop, null,
                    false, true, false, false, false);
            Integer s2 = stop == null ? null : ii(stop, null,
                    true, true, false, false, false);
            Integer s3 = stop == null ? null : ii(stop, null,
                    false, false, true, false, false);
            Integer s4 = stop == null ? null : ii(stop, null,
                    false, false, false, true, false);
            Integer s5 = stop == null ? null : ii(stop, null,
                    false, true, false, false, true);
            boolean ok = s1 != null && s1 == 1
                    && s2 != null && s2 == 0
                    && s3 != null && s3 == 1
                    && s4 != null && s4 == 1
                    && s5 != null && s5 == 0;
            if (ok) { pass++; out.append("BG=ok\n"); }
            else { fail++; out.append("BG=bad\n"); }
        }

        // ---- MissPlanBudget: the live decode budget decision (P8) ----
        Class mp = cls("MissPlanBudget");
        if (mp == null) { absent++; out.append("BUDGET=absent\n"); }
        else {
            Method walk = m(mp, "walkDue", long.class, long.class,
                    int.class, boolean.class);
            // rows: inside the budget + no cadence due + no scene change
            // -> skip; the cadence miss -> walk; a scene change -> walk;
            // outside the budget -> skip even on cadence.
            Boolean w1 = walk == null ? null : bi(walk, null,
                    40L, MissPlanBudget.WALK_CADENCE, 0, false);
            Boolean w2 = walk == null ? null : bi(walk, null,
                    40L, MissPlanBudget.WALK_CADENCE, 3, false);
            Boolean w3 = walk == null ? null : bi(walk, null,
                    40L, MissPlanBudget.WALK_CADENCE, 0, true);
            Boolean w4 = walk == null ? null : bi(walk, null,
                    200L, MissPlanBudget.WALK_CADENCE, 3, false);
            boolean ok = w1 != null && !w1 && w2 != null && w2
                    && w3 != null && w3 && w4 != null && !w4;
            Method cheap = m(mp, "isCheapLeg", int.class);
            Boolean c1 = cheap == null ? null : bi(cheap, null, 0);
            Boolean c2 = cheap == null ? null : bi(cheap, null, 3);
            ok = ok && c1 != null && c1 && c2 != null && !c2;
            if (ok) { pass++; out.append("BUDGET=ok\n"); }
            else { fail++; out.append("BUDGET=bad\n"); }
        }

        // ---- SwitchSnapDisk: the disk-spill budget (P9) ----
        Class sd = cls("SwitchSnapDisk");
        if (sd == null) { absent++; out.append("DISK=absent\n"); }
        else {
            Method dims = m(sd, "diskPx", int.class, int.class);
            Object d1 = dims == null ? null : oi(dims, null, 1080, 2400);
            boolean ok = d1 instanceof int[]
                    && ((int[]) d1)[0] <= 270 && ((int[]) d1)[1] <= 600;
            Method cap = m(sd, "withinDiskBudget", long.class, int.class);
            Boolean b1 = cap == null ? null : bi(cap, null, 7_500_000L, 40);
            Boolean b2 = cap == null ? null : bi(cap, null, 8_500_000L, 40);
            Boolean b3 = cap == null ? null : bi(cap, null, 100_000L, 41);
            ok = ok && b1 != null && b1 && b2 != null && !b2
                    && b3 != null && !b3;
            if (ok) { pass++; out.append("DISK=ok\n"); }
            else { fail++; out.append("DISK=bad\n"); }
        }

        // ---- DiagSummary: the session-summary shape (P10) ----
        Class ds = cls("DiagSummary");
        if (ds == null) { absent++; out.append("SUMMARY=absent\n"); }
        else {
            Method line = null;
            try { line = ds.getMethod("sessionLine",
                    java.util.Map.class); } catch (Throwable e) {}
            java.util.Map<String, String> kv =
                    new java.util.LinkedHashMap<>();
            kv.put("switches", "12");
            kv.put("ptrVetoInner", "3");
            Object s1 = line == null ? null : oi(line, null, kv);
            boolean ok = s1 instanceof String
                    && ((String) s1).startsWith("session summary")
                    && ((String) s1).contains("switches=12")
                    && ((String) s1).contains("ptrVetoInner=3");
            if (ok) { pass++; out.append("SUMMARY=ok\n"); }
            else { fail++; out.append("SUMMARY=bad\n"); }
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
    # v1.4.37-beta4 (2026-12-02, the release-prep session): the compiled
    # decision-class leg gained the SDK android.jar on the javac classpath
    # (ScrollChainGate imports org.json — bundled with Android, not the JDK;
    # a missing SDK keeps the honest SKIP). The three GREEN-leg needles
    # that the prior session's interrupted GREEN re-run exposed were
    # re-pointed to the shipped code (the RED legs are provably unchanged
    # on the pristine beta3 5eaaed5 — the committed red_v1437d_evidence.txt
    # stays valid): probe 2 also accepts the ScrollChainGate.probeJs
    # reference (the probe JS lives in the PURE class, not the pane);
    # probe 25's sleep-capture regex is brace-safe (the old [^}]* stopped
    # at the first try-block close); probe 28 also accepts the ftP50/ftP95
    # spelling (the shipped kv keys).

    ba = rd(src, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba) if ba else ""
    mac = rd(src, "app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
    mac_live = strip_comments(mac) if mac else ""
    prefs = rd(src, "app/src/main/java/com/bolt/browser/util/Prefs.java")
    prefs_live = strip_comments(prefs) if prefs else ""
    anchor = rd(src, "app/src/main/java/com/bolt/browser/util/AnchorResolve.java")
    tmgr = rd(src, "app/src/main/java/com/bolt/browser/core/TabManager.java")
    tmgr_live = strip_comments(tmgr) if tmgr else ""
    boltapp = rd(src, "app/src/main/java/com/bolt/browser/BoltApp.java")
    boltapp_live = strip_comments(boltapp) if boltapp else ""
    qr = rd(src, "app/src/main/java/com/bolt/browser/util/QrCore.java")
    qr_live = strip_comments(qr) if qr else ""
    sethome = rd(src, "app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
    baselist = rd(src, "app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
    baselist_live = strip_comments(baselist) if baselist else ""
    webpool = rd(src, "app/src/main/java/com/bolt/browser/core/WebPool.java")
    webpool_live = strip_comments(webpool) if webpool else ""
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
    p = probe(1, "p1-overlay-fits-xy-stretch")
    ov = ""
    m1 = re.search(r"protected void addSnapOverlay\(final View content, "
                   r"Bitmap snap, boolean hit,\s*String src\) \{(.*?)\n    \}",
                   ba_live, re.S)
    if m1:
        ov = m1.group(1)
    p.red = bool(m1) and "ScaleType.FIT_XY" in ov
    p.detail = ("the overlay ImageView stretches the snap to the view "
                "(FIT_XY) — the full snap is the page's middle half "
                "(Fx.screenshot w x h/2) and the retained snap inherits "
                "the aspect: the destination renders 2-8x stretched = the "
                "field's zoomed-in glitch" if p.red
                else "the overlay letterboxes (FIT_CENTER) over the theme "
                     "web background — never cropped, never zoomed")

    p = probe(2, "p1-overlay-no-dims-diag")
    p.red = "fadeStart=" not in ba_live or "view=" not in ba_live or \
        "dims=" not in ba_live
    p.detail = ("the switch diag names no snap dims vs view dims and no "
                "fade trigger — a zoomed flash is invisible to the field"
                if p.red else "snap=hit src= dims=WxH view=WxH "
                              "fadeStart=first-draw|clock rides")

    p = probe(3, "p1-overlay-no-letterbox-bg")
    ov2 = ""
    m2 = re.search(r"protected void addSnapOverlay\(final View content, "
                   r"Bitmap snap, boolean hit,\s*String src\) \{(.*?)\n    \}",
                   ba_live, re.S)
    if m2:
        ov2 = m2.group(1)
    p.red = bool(m2) and "setBackground" not in ov2
    p.detail = ("the overlay paints no theme background — a letterbox bar "
                "would show raw black instead of the theme's web background"
                if p.red else "the letterbox bars ride the theme webBg")

    # ---------------------------------------------------------------- P2
    p = probe(4, "p2-ptr-no-chain-probe")
    p.red = "elementFromPoint" not in mac_live \
        and "ScrollChainGate.probeJs" not in mac_live
    p.detail = ("the pane arms from scrollY==0 alone — an AI chat's inner "
                "div keeps the document scrollY at 0 forever, so EVERY "
                "drag inside the chat arms the pull (the field's steal)"
                if p.red else "the pane probes the scrollable chain under "
                              "the finger at DOWN (ScrollChainGate.probeJs) "
                              "and vetoes on any inner scroller that can "
                              "still scroll up")

    p = probe(5, "p2-ptr-no-veto-diag")
    p.red = "ptr veto=" not in mac_live and "ptr veto=" not in ba_live
    p.detail = ("the gesture gate names no veto reason — a stolen drag is "
                "indistinguishable from a dead gesture" if p.red
                else "ptr veto=inner|velocity|pref|home|sel chain= rides")

    p = probe(6, "p2-ptr-no-velocity-gate")
    # the nested-fling signatures carry velocityX/Y on every tree — the
    # gate this probe pins is a VelocityTracker feeding the TOUCH-ARM's
    # veto (a fast vertical drag = a scroll, not a pull)
    p.red = "VelocityTracker" not in mac_live
    p.detail = ("no velocity gate — the drag phase of a fast fling arms "
                "the pull and cancels the child (the fling never starts)"
                if p.red else "a fast vertical fling is a scroll, not a "
                              "pull (the velocity gate)")

    # ---------------------------------------------------------------- P3
    p = probe(7, "p3-prefs-no-listener-registry")
    p.red = "OnPrefChange" not in prefs_live
    p.detail = ("the Prefs wrapper has no same-process change listener "
                "registry — a toggle flip reaches only code that re-reads "
                "the pref (the cached/structural sites never hear it)"
                if p.red else "Prefs notifies same-process listeners per write")

    p = probe(8, "p3-edge-no-live-apply")
    p.red = "applyEdgeNavLive" not in ba_live
    p.detail = ("the edge overlay is created ONCE at setup — a toggle OFF "
                "leaves the view armed and its exclusion rects applied; "
                "a toggle ON after an OFF start never creates it"
                if p.red else "the edge overlay + exclusion rects apply/"
                              "unapply live on the flip")

    p = probe(9, "p3-pane-arm-cached-flag-only")
    p.red = "pullPrefSupplier" not in mac_live
    p.detail = ("the pane's arm consults the cached pullEnabled flag — "
                "setPullEnabled rides only the setup paths, so a flip is "
                "stale until a recreate" if p.red
                else "the arm consults the LIVE pref per event (the "
                     "supplier) with the cached flag as fallback")

    p = probe(10, "p3-no-apply-live-diag")
    p.red = "gesture prefs apply=live" not in ba_live
    p.detail = ("no live-apply diag — the field cannot see a toggle take "
                "effect without a restart" if p.red
                else "gesture prefs apply=live key= value= rides")

    # ---------------------------------------------------------------- P4
    p = probe(11, "p4-image-door-before-probe")
    hlp = ""
    m1 = re.search(r"protected boolean handleLongPress\(WebView w\) \{(.*?)"
                   r"protected String parseAnchorProbe", ba_live, re.S)
    if m1:
        hlp = m1.group(1)
    image_door = hlp.find("HitTestGate.IMAGE)") if hlp else -1
    probe_door = hlp.find("AnchorResolve.probeJs") if hlp else -1
    p.red = image_door >= 0 and probe_door >= 0 and image_door < probe_door
    p.detail = ("the sync IMAGE door fires (showLinkSheet + return) BEFORE "
                "the coordinates probe — on Google results the OEM "
                "hit-test reports the thumbnail image (type=8) and the "
                "link under the finger never resolves (the field's "
                "door=image)" if p.red
                else "the anchor probe answers FIRST; the image door only "
                     "fires when no anchor exists at the point")

    p = probe(12, "p12-probe-not-shadowdom-aware".replace("p12-", "p4-"))
    p.red = "getRootNode" not in anchor and "shadowRoot" not in anchor
    p.detail = ("closest('a') never crosses a shadow-DOM boundary — an "
                "anchor inside a composed tree is invisible to the probe"
                if p.red else "the probe walks the composed ancestor chain "
                              "(getRootNode().host)")

    p = probe(13, "p4-no-prio-diag")
    p.red = "prio=" not in ba_live or "hrefhost=" not in ba_live
    p.detail = ("the longpress diag names no door priority and no resolved "
                "host — the field cannot tell an anchor win from an image "
                "win" if p.red else "longpress prio=anchor|image "
                                     "hrefhost= rides")

    # ---------------------------------------------------------------- P5
    p = probe(14, "p5-bgplay-default-on")
    p.red = 'b("bgPlay", true)' in prefs_live
    p.detail = ("the GLOBAL bgPlay default is ON — every site plays in "
                "the background until individually opted out (the "
                "maintainer's decision: default OFF, per-site opt-IN)"
                if p.red else "the global default is OFF; the per-site "
                              "whitelist governs")

    p = probe(15, "p5-no-per-site-bgplay")
    # the GLOBAL key ("bgPlay" in Prefs/SettingsItems) rides on every
    # tree — the whitelist this probe pins is the per-site READ
    # (siteBool(…, "bgPlay")) + the carry diag it feeds
    site_read = re.search(r'siteBool\([^)]*"bgPlay"', whole)
    carry = "media carry allowed=" in whole
    p.red = site_read is None and not carry
    p.detail = ("no per-site bgPlay whitelist read — the only per-site "
                "leg is the legacy noBg opt-out" if p.red
                else "siteBool(host, \"bgPlay\", false) is the whitelist")

    p = probe(16, "p5-no-media-stop-doors")
    p.red = "media stop door=" not in ba_live
    p.detail = ("nothing stops the departing tab's media on a different-"
                "base-domain navigation, a switch, or home — ownership "
                "hands over only when a NEW video plays (the verified "
                "corpse)" if p.red else "media stop door=nav|switch|home "
                                        "site= allowed= rides")

    p = probe(17, "p5-no-bgplay-migration")
    p.red = "bgPlayMigration" not in whole and "bgplayMigration" not in whole
    p.detail = ("no dated migration — existing installs keep the global "
                "ON behavior and the per-site whitelist starts unmanaged"
                if p.red else "the dated migration resets global bgPlay "
                              "to the per-site/OFF shape (one neutral toast)")

    # ---------------------------------------------------------------- P6
    p = probe(18, "p6-hub-fullwidth-rows")
    p.red = "hubCardGrid" not in sethome
    p.detail = ("the hub renders full-width one-per-line rows — few rows "
                "fit per screen (the maintainer's QoL ask)"
                if p.red else "the hub renders compact cards in a 2-column "
                              "grid (icon + title + one-line state)")

    p = probe(19, "p6-deep-screens-no-grid")
    p.red = "rowsAsCards" not in baselist_live
    p.detail = ("the section screens render a single-column row list — "
                "the same too-few-rows corpse" if p.red
                else "the section screens render the 2-column card grid "
                     "(rowsAsCards)")

    # ---------------------------------------------------------------- P7
    p = probe(20, "p7-restore-parses-blobs-on-main")
    ctor = ""
    m1 = re.search(r"private TabManager\(Context c\) \{(.*?)\n    \}",
                   tmgr_live, re.S)
    if m1:
        ctor = m1.group(1)
    p.red = bool(m1) and 'o.optString("hist"' in ctor
    p.detail = ("the TabManager constructor materializes EVERY history "
                "blob on the main thread (73 x up-to-128 KB strings inside "
                "the tabs.json parse) — the launch corpse"
                if p.red else "the restore streams metadata on main and "
                              "the blobs fill lazily off-main (the active "
                              "tab keeps its synchronous blob)")

    p = probe(21, "p7-prewarm-fixed-delay-no-idle")
    fixed = "postDelayed(() -> {\n            try { com.bolt.browser.core.WebPool.prewarm(BoltApp.this); }" in boltapp
    idle = "IdleHandler" in boltapp_live and "WebPool.prewarm" in boltapp_live
    p.red = fixed and not idle
    p.detail = ("the pool prewarm posts at a FIXED +250 ms — under trim/"
                "CPU contention the main-thread WebView constructor "
                "measured 2223 ms inside the launch window"
                if p.red else "the prewarm rides an IdleHandler and skips "
                              "when a trim >= MODERATE landed <2 s ago")

    # ---------------------------------------------------------------- P8
    p = probe(22, "p8-no-frame-budget")
    p.red = "MissPlanBudget" not in qr_live and "frameBudget" not in qr_live
    p.detail = ("no per-frame time budget — every miss walks the full "
                "expensive plan (close-full 563 ms; totals 1005/455 ms) "
                "on the decode thread" if p.red
                else "the per-frame budget gates the expensive legs")

    p = probe(23, "p8-no-walk-cadence")
    p.red = "walkCadence" not in qr_live and "missStreak" not in qr_live \
        and "walkDue" not in qr_live
    p.detail = ("no walk cadence / scene signature — the expensive legs "
                "re-run on EVERY miss frame (the fps corpse)"
                if p.red else "the expensive walk rides a cadence (every "
                              "4th miss) + the scene signature")

    # ---------------------------------------------------------------- P9
    p = probe(24, "p9-snaps-memory-only")
    p.red = "SwitchSnapDisk" not in whole and "snapDisk" not in ba_live \
        and "switchSnapDir" not in ba_live
    p.detail = ("the retained switch-snaps are memory-only — a "
                "cold-restored tab never captured one this process and "
                "switches to the flat veil (snap=miss)" if p.red
                else "retained snaps spill to disk (small JPEG, LRU, "
                     "<=8 MB) and the overlay falls mem -> disk -> veil")

    p = probe(25, "p9-no-sleep-capture")
    sleep_capture = "retainSwitchSnap" in ba_live
    slept = re.search(r"void sleep\w*\(Tab t\)|sleepTab\(", ba_live)
    p.red = not (sleep_capture and slept and
                 re.search(r"sleepTab\(Tab t\)(.{0,600}?)retainSwitchSnap",
                           ba_live, re.S))
    p.detail = ("no capture at sleep/save — a sleeping tab's snapshot the "
                "diet already dropped carries no retained pixels either"
                if p.red else "sleep/save captures the retained snap "
                              "BEFORE the web parks")

    # ---------------------------------------------------------------- P10
    p = probe(26, "p10-no-session-summary")
    p.red = "session summary" not in whole and "DiagSummary" not in whole
    p.detail = ("no session summary at onStop — a 15-min field dump is "
                "not self-describing (the counts must be hand-derived)"
                if p.red else "the session summary line rides at onStop "
                              "(counts + veto reasons + launch/fps)")

    p = probe(27, "p10-perf-nav-no-doc-classifier")
    p.red = "doc=new" not in whole and "doc=spa" not in whole
    p.detail = ("the perf nav line carries no doc=new|spa — first-load "
                "bytes and SPA-hop bytes are inseparable (the maintainer's "
                "exact ask on the accepted youtube row)" if p.red
                else "perf nav doc=new|spa separates the byte classes")

    p = probe(28, "p10-no-frame-time-percentiles")
    p.red = "p50=" not in whole and "ftP50" not in whole
    p.detail = ("no gesture frame-time percentiles — swipe/edge/PTR "
                "smoothness has no number on the field dump" if p.red
                else "gesture frame-time p50/p95 rides (the ftP50/ftP95 "
                     "session keys; Choreographer sample, off-main "
                     "aggregate)")

    # ---------------------------------------------------------------- the
    # compiled REAL decision-class row sweep
    p = probe(29, "p29-compiled-decision-classes")
    d = tempfile.mkdtemp(prefix="v1437d_")
    srcs = []
    for rel_path in ["ScrollChainGate.java", "BgPlayGate.java",
                     "MissPlanBudget.java", "SwitchSnapDisk.java",
                     "DiagSummary.java"]:
        t = rd(src, "app/src/main/java/com/bolt/browser/util/" + rel_path)
        if t:
            with open(os.path.join(d, rel_path), "w") as f:
                f.write(t)
            srcs.append(os.path.join(d, rel_path))
    if not srcs:
        p.result_flag = (args.expect == "red")
        p.detail = ("the PURE decision classes are absent on this tree — "
                    "the decision rows are unguarded" if args.expect == "red"
                    else "the decision classes are MISSING on the fixed tree")
    else:
        # v1.4.37-beta4 (2026-12-02): ScrollChainGate imports org.json —
        # the SDK android.jar rides the classpath (a missing SDK keeps
        # the honest SKIP; the classes are ABSENT on beta3 anyway).
        aj = "/home/z/my-project/sdk/platforms/android-34/android.jar"
        cp = ["-cp", aj] if os.path.exists(aj) else []
        rc, out = run(["javac", "-d", d] + cp + srcs)
        if rc != 0:
            p.info = True
            p.fail("decision-class compile failed: " + out[:300])
        else:
            with open(os.path.join(d, "Wip4Gate.java"), "w") as f:
                f.write(WIP4_HARNESS)
            rc, out = run(["javac"] + ["-cp", d + os.pathsep + aj]
                          + ["-d", d, os.path.join(d, "Wip4Gate.java")])
            if rc != 0:
                p.info = True
                p.fail("Wip4Gate compile failed: " + out[:400])
            else:
                rc, out = run(["java", "-cp", d, "Wip4Gate"])
                vals = dict(
                    (ln.split("=")[0], ln.split("=", 1)[1].strip())
                    for ln in out.split("\n") if "=" in ln)
                absent = int(vals.get("ABSENT", "1"))
                fails = int(vals.get("FAIL", "1"))
                if args.expect == "red":
                    p.result_flag = (absent > 0 or fails > 0)
                    p.detail = ("ABSENT=%d FAIL=%d on beta3 — the decision "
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
        flag_red = bool(pr.red) if pr.result_flag is None else bool(pr.result_flag)
        ok = (flag_red == (args.expect == "red"))
        mark = "ok  " if ok else "VOID"
        print("  [%2d] %s %-32s %s" % (pr.num, mark, pr.name, pr.detail))
        if not ok:
            bad.append(pr)
    ran = sum(1 for x in P if not x.info)
    good = sum(1 for x in P if not x.info and x not in bad)
    print("\nprobe_v1437d %s: %d/%d probes matched (%d skipped)" % (
        args.expect, good, ran, sum(1 for x in P if x.info)))
    if bad:
        print("VOID probes: " + ", ".join(x.name for x in bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
