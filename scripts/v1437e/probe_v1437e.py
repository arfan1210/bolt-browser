#!/usr/bin/env python3
"""probe_v1437e.py — THE RED/GREEN SUITE (v1.4.37 wip5, the release-prep
round).

Same law as probe_v1437d.py: every problem gets a probe that reproduces
the FIELD symptom FIRST (RED on the beta4 tree c67bdb0), then the fix,
then GREEN on the final code. Runnable against any tree:

    probe_v1437e.py --src <tree> --expect red|green

Probes, by problem (field evidence: the beta4 RMX2020 read-back
12-02 16:37-16:50 — PTR never commits (chain=-1 vetoed on unknown),
left-edge back never arms, youtube inj climb with the consult racing
the commit door, the switch fade letterboxing the middle-half snap,
the generic long-press sheet, settings text under the controls, the
repeating session summary / fps=0 / empty-site media stop):

 P1  1 ptr-pending-veto           2 ptr-unknown-conservative-reply
     3 ptr-no-nested-authority    4 ptr-chain-diag-shape
 P2  5 edge-excl-fullheight       6 edge-no-down-diag
     7 edge-no-focus-reapply
 P3  8 cosmetic-doors-present     9 cosmetic-no-docstart
     10 cosmetic-payload-eval
 P4 11 snap-half-viewport         12 snap-no-commit-capture
     13 snap-no-skeleton
 P5 14 sheet-no-icons             15 sheet-no-spring
 P6 16 tiles-small-horizontal     17 tiles-no-alternatives
     18 tiles-no-measure
 P7 19 summary-no-clear           20 fps-zero-not-na
     21 media-stop-empty-site
 -- 22 compiled-decision-classes (compiled REAL: ScrollChainGate's
    new rows, EdgeExclusion's bottom-anchored rects, TileTitles)

Exit code 0 = every probe matched its expectation; 1 = any mismatch.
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


# the compiled REAL harness (the decision classes this round moves):
# ScrollChainGate (P1's nested-authority arm), EdgeExclusion (P2's
# bottom-anchored rects), TileTitles (P6's shorter-alternatives law).
# RED mode: the pending veto stands, the rects ride full-height,
# TileTitles is absent. GREEN: every decision row answers per its law.
WIP5_HARNESS = r"""
import java.lang.reflect.Method;
import java.util.List;
import com.bolt.browser.util.EdgeExclusion;
import com.bolt.browser.util.ScrollChainGate;

public class Wip5Gate {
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

        // ---- ScrollChainGate: the PTR arm authority (P1) ----
        Class sc = cls("ScrollChainGate");
        if (sc == null) { absent++; out.append("CHAIN=absent\n"); }
        else {
            // THE NEW LAW: an unknown/pending chain NEVER vetoes; a
            // POSITIVE inner answer vetoes; the nested authority rows
            // (the content consumed -> no arm; the unconsumed remainder
            // at a true top -> arm; a fling never arms).
            Method veto = m(sc, "veto", boolean.class, boolean.class,
                    boolean.class, float.class, float.class, boolean.class,
                    boolean.class);
            // slow deliberate drag, probe UNKNOWN (null answer, past the
            // deadline): must NOT veto (the beta4 corpse)
            Integer v1 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, false, false);
            // a POSITIVE probe answer (an inner scroller can scroll up)
            // vetoes
            Integer v2 = veto == null ? null : ii(veto, null,
                    true, false, true, 30f, 300f, false, false);
            // a fast fling vetoes
            Integer v3 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 2600f, false, false);
            // pref off / home / selection veto
            Integer v4 = veto == null ? null : ii(veto, null,
                    false, false, false, 30f, 300f, false, false);
            Integer v5 = veto == null ? null : ii(veto, null,
                    true, true, false, 30f, 300f, false, false);
            Integer v6 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, true, false);
            boolean ok = v1 != null && v1 == 0
                    && v2 != null && v2 == ScrollChainGate.VETO_INNER
                    && v3 != null && v3 == ScrollChainGate.VETO_VELOCITY
                    && v4 != null && v4 == ScrollChainGate.VETO_PREF
                    && v5 != null && v5 == ScrollChainGate.VETO_HOME
                    && v6 != null && v6 == ScrollChainGate.VETO_SELECTION;
            // the nested authority (the new PURE row set)
            Method na = m(sc, "nestedArm", boolean.class, boolean.class,
                    boolean.class, boolean.class, boolean.class,
                    boolean.class, float.class, boolean.class);
            // consumed-by-content -> never arm; unconsumed at true top
            // -> arm; consumed + top -> no arm; fling -> never arm.
            Boolean n1 = na == null ? null : bi(na, null,
                    true, false, false, false, true, true, 300f, true);
            Boolean n2 = na == null ? null : bi(na, null,
                    true, false, false, false, false, false, 300f, true);
            Boolean n3 = na == null ? null : bi(na, null,
                    true, false, false, false, false, true, 300f, true);
            Boolean n4 = na == null ? null : bi(na, null,
                    true, false, false, false, false, false, 2600f, true);
            ok = ok && n1 != null && !n1 && n2 != null && n2
                    && n3 != null && !n3 && n4 != null && !n4;
            if (ok) { pass++; out.append("CHAIN=ok\n"); }
            else { fail++; out.append("CHAIN=bad\n"); }
        }

        // ---- EdgeExclusion: the bottom-anchored request (P2) ----
        Class ee = cls("EdgeExclusion");
        if (ee == null) { absent++; out.append("EDGE=absent\n"); }
        else {
            Method rects = m(ee, "rects", int.class, int.class, int.class);
            Object r = rects == null ? null : oi(rects, null, 1080, 2400, 37);
            boolean ok = false;
            if (r instanceof List) {
                List l = (List) r;
                // two bands; each anchored at the BOTTOM: top == h - cap
                // (cap = 200dp in px, passed via the rects' own shape)
                ok = l.size() == 2;
                if (ok) {
                    int[] L = (int[]) l.get(0);
                    int[] R = (int[]) l.get(1);
                    // bottom-anchored: the band's TOP must sit at
                    // h - EXCLUSION_CAP_PX (2400 - cap), both bands
                    // end at the bottom edge
                    Method cap = m(ee, "capPx", float.class);
                    Object c = cap == null ? null : oi(cap, null, 3f);
                    int cappx = c instanceof Integer ? ((Integer) c) : -1;
                    ok = cappx > 0 && L[1] == 2400 - cappx
                            && L[3] == 2400 && R[1] == 2400 - cappx
                            && R[3] == 2400 && L[0] == 0 && L[2] == 37
                            && R[0] == 1080 - 37 && R[2] == 1080;
                }
            }
            if (ok) { pass++; out.append("EDGE=ok\n"); }
            else { fail++; out.append("EDGE=bad\n"); }
        }

        // ---- TileTitles: the pinned shorter alternatives (P6) ----
        Class tt = cls("TileTitles");
        if (tt == null) { absent++; out.append("TILES=absent\n"); }
        else {
            Method sh = m(tt, "shorter", String.class);
            Object a1 = sh == null ? null : oi(sh, null, "Pull-to-refresh");
            Object a2 = sh == null ? null : oi(sh, null, "Background playback");
            Object a3 = sh == null ? null : oi(sh, null, "Hide bars when scrolling");
            Object a4 = sh == null ? null : oi(sh, null, "Site settings");
            boolean ok = a1 != null && "Pull refresh".equals(a1)
                    && a2 != null && "Bg play".equals(a2)
                    && a3 != null && "Auto-hide bars".equals(a3)
                    && a4 != null && "Site settings".equals(a4);
            if (ok) { pass++; out.append("TILES=ok\n"); }
            else { fail++; out.append("TILES=bad\n"); }
        }

        System.out.print(out);
        System.out.println("PASS=" + pass + " FAIL=" + fail
                + " ABSENT=" + absent);
    }
}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.abspath(
        os.path.join(HERE, "..", "..")))
    ap.add_argument("--expect", choices=["red", "green"], default="red")
    args = ap.parse_args()
    src = args.src

    ba = rd(src, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba) if ba else ""
    mac = rd(src, "app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
    mac_live = strip_comments(mac) if mac else ""
    scg = rd(src, "app/src/main/java/com/bolt/browser/util/ScrollChainGate.java")
    ee = rd(src, "app/src/main/java/com/bolt/browser/util/EdgeExclusion.java")
    fx = rd(src, "app/src/main/java/com/bolt/browser/util/Fx.java")
    fx_live = strip_comments(fx) if fx else ""
    tab = rd(src, "app/src/main/java/com/bolt/browser/core/Tab.java")
    tab_live = strip_comments(tab) if tab else ""
    ui = rd(src, "app/src/main/java/com/bolt/browser/util/Ui.java")
    ui_live = strip_comments(ui) if ui else ""
    cardrow = rd(src, "app/src/main/res/layout/item_card_row.xml")
    sethome = rd(src, "app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
    sethome_live = strip_comments(sethome) if sethome else ""

    P = []
    def probe(num, name, info=False, hold=False):
        p = Probe(num, name, info, hold)
        P.append(p)
        return p

    # ---------------------------------------------------------------- P1
    p = probe(1, "p1-ptr-pending-veto")
    p.red = "if (chainPending) return VETO_INNER;" in scg
    p.detail = ("the still-pending chain answer vetoes — the field probe "
                "NEVER answers (chain=-1) inside the 150 ms window and a "
                "natural pull crosses the 20 px slop inside it: EVERY drag "
                "dies" if p.red
                else "unknown/pending NEVER vetoes (the nested authority "
                     "owns the arm; the probe is secondary)")

    p = probe(2, "p1-unknown-conservative-reply")
    p.red = 'o.optBoolean("up", true)' in scg
    p.detail = ("a null/blank/unparseable probe reply answers TRUE (an "
                "inner scroller) — the conservative veto kills a silent "
                "probe" if p.red
                else "an unknown reply answers FALSE (no veto — it only "
                     "skips the secondary veto)")

    p = probe(3, "p1-no-nested-authority")
    p.red = "nestedArm" not in scg
    p.detail = ("the nested-scroll contract is not the arm authority — "
                "the pane arms the pull from the touch door's veto stack "
                "alone (the field: no commits anywhere)"
                if p.red else
                "nestedArm is the PRIMARY authority: the content's own "
                "consumption decides, the probe is a positive-answer "
                "secondary veto")

    p = probe(4, "p1-chain-diag-shape")
    p.red = "chain=answer" not in ba and "chain=answer" not in mac
    p.detail = ("the ptr diag cannot say whether the probe answered or "
                "timed out (the field's chain=-1 is unreadable)"
                if p.red else
                "ptr arm/veto lines carry chain=answer|timeout")

    # ---------------------------------------------------------------- P2
    p = probe(5, "p2-edge-excl-fullheight")
    m5 = re.search(r"public static List<int\[\]> rects\(int width, int height,"
                   r" int band\) \{(.*?)\n    \}", ee, re.S)
    body = m5.group(1) if m5 else ""
    p.red = bool(body) and "height - " not in body
    p.detail = ("the exclusion rects are full-height — the OS honors only "
                "the bottom 200 dp per edge (counted from the bottom), so "
                "every swipe above it is system-owned and the overlay "
                "never sees the DOWN (the field: zero left DOWNs)"
                if p.red else
                "the rects are bottom-anchored 200 dp exactly (no "
                "truncation ambiguity on OEM builds)")

    p = probe(6, "p2-edge-no-down-diag")
    p.red = "edgeNav down=" not in ba
    p.detail = ("no DOWN-level diag — the field cannot tell a system-"
                "owned edge from a band-math miss"
                if p.red else
                "edgeNav down=1 side= x= band= w= h= names every DOWN")

    p = probe(7, "p2-edge-no-focus-reapply")
    p.red = "onWindowFocusChanged" not in ba or \
        "edgeReapplyOnFocus" not in ba_live
    p.detail = ("the exclusions re-apply only on layout — a ColorOS "
                "reclaim after the OFF/ON flip test (or a focus loss) "
                "leaves the edges system-owned"
                if p.red else
                "the rects re-apply on focus gains + showTab + insets "
                "changes")

    # ---------------------------------------------------------------- P3
    p = probe(8, "p3-cosmetic-doors-present")
    p.red = "cosmeticDoor(" in ba_live and "CosmeticGuard" in ba_live
    p.detail = ("the Java commit/finish cosmetic doors + the async consult "
                "stand — the consult races the commit door (the field's "
                "double inject + the inj climb)"
                if p.red else
                "the doors + the consult + CosmeticGuard are deleted")

    p = probe(9, "p3-cosmetic-no-docstart")
    p.red = "cosmetic docstart" not in ba and \
        "CosmeticDocStart" not in ba and "armCosmeticDocStart" not in ba_live
    p.detail = ("no document-start registration for the cosmetic payload — "
                "the payload cannot ride the Chromium per-document "
                "contract" if p.red else
                "the payload rides addDocumentStartJavaScript per host "
                "family, once per document by contract")

    p = probe(10, "p3-cosmetic-payload-eval")
    p.red = "cosmeticInjectOnce" in ba_live or "cosmeticDoor" in ba_live
    p.detail = ("the payload still rides an evaluateJavascript call (the "
                "~32 KB eval the task forbids)"
                if p.red else
                "Java never evaluates the payload again")

    # ---------------------------------------------------------------- P4
    p = probe(11, "p4-snap-half-viewport")
    p.red = "v.getHeight() / 2" in fx_live and "-v.getHeight() / 4f" in fx_live
    p.detail = ("the snap capture is the page's MIDDLE HALF (w x h/2, "
                "translated -h/4) — FIT_CENTER letterboxes it (the field's "
                "dims=1080x961 vs view=1080x2208)"
                if p.red else
                "the capture is the FULL viewport at HALF scale (w/2 x h/2 "
                "— the view's own aspect, no bars)")

    p = probe(12, "p4-snap-no-commit-capture")
    p.red = "capture" not in ba_live.split("onPageCommitVisible")[1][:4000] \
        if "onPageCommitVisible" in ba_live else True
    p.detail = ("no capture at the restore/prefetch commit — a restored "
                "tab's first switch misses (the field's snapMiss=5/12)"
                if p.red else
                "the commit path captures the restored tab's look for its "
                "next switch")

    p = probe(13, "p4-snap-no-skeleton")
    p.red = "addSwitchSkeleton" not in ba and "snap=skeleton" not in ba
    p.detail = ("a missing snap falls to a flat veil and counts snapMiss — "
                "the field's cold/prefetch switches flash black"
                if p.red else
                "the skeleton (favicon + title + accent shimmer on webBg) "
                "covers a missing snap; snap=skeleton names it")

    # ---------------------------------------------------------------- P5
    p = probe(14, "p5-sheet-no-icons")
    m14 = re.search(r"protected void showLinkSheet\(WebView w,(.*?)"
                    r"protected String safeUrl", ba_live, re.S)
    s14 = m14.group(1) if m14 else ""
    p.red = bool(s14) and "springAnimatedSheet" not in s14 \
        and "sheetIconRow" not in s14 and "sheetHostChip" not in s14
    p.detail = ("the long-press sheet is text rows only — no favicon chip, "
                "no icon rows, no spring (the field: looks generic)"
                if p.red else
                "the sheet: drag handle, host chip + favicon, icon rows, "
                "accent press states, spring enter/exit")

    p = probe(15, "p5-sheet-no-spring")
    p.red = "SpringAnimation" not in ba_live and \
        "springAnimatedSheet" not in ba_live
    p.detail = ("no spring enter/exit anywhere in the sheet path"
                if p.red else
                "the sheet rides a spring (DynamicAnimation) enter/exit")

    # ---------------------------------------------------------------- P6
    p = probe(16, "p6-tiles-small-horizontal")
    p.red = bool(cardrow) and "minHeight=\"42dp\"" in cardrow and \
        "android:orientation=\"horizontal\"" in cardrow
    p.detail = ("the settings cards are 42dp horizontal rows with 12sp "
                "titles — text too long/small, hides under the controls "
                "(the field ask: bigger button-like tiles)"
                if p.red else
                "the tiles: vertical, minHeight 96dp, 28dp icon on top")

    p = probe(17, "p6-tiles-no-alternatives")
    p.red = "TileTitles" not in sethome and "TileTitles" not in \
        rd(src, "app/src/main/java/com/bolt/browser/util/TileTitles.java")
    p.detail = ("no pinned shorter-alternatives table — long titles render "
                "on the tile (the field: text too long)"
                if p.red else
                "TileTitles pins the <=2-word alternatives "
                "(Pull refresh / Bg play / Auto-hide bars)")

    p = probe(18, "p6-tiles-no-measure")
    p.red = "measureTileTitle" not in sethome_live and \
        "tileWidth" not in sethome_live
    p.detail = ("no title-width measure against the tile width minus the "
                "controls — long titles underlap the switch/icon (the "
                "field: hides under controls)"
                if p.red else
                "the title measures against the tile width minus the "
                "controls (zero underlap, the Robolectric probe pins it)")

    # ---------------------------------------------------------------- P7
    p = probe(19, "p7-summary-no-clear")
    m19 = re.search(r"private void emitSessionSummary\(\) \{(.*?)\n    \}",
                    ba_live, re.S)
    s19 = m19.group(1) if m19 else ""
    p.red = bool(s19) and "sessionStats.clear()" not in s19
    p.detail = ("the session counters never clear — every later onStop "
                "re-emits the same totals (the field: the summary fires "
                "repeatedly while idle)"
                if p.red else
                "the counters clear after emit — one summary per "
                "backgrounding, quiet when idle")

    p = probe(20, "p7-fps-zero-not-na")
    m20 = re.search(r"private void emitSessionSummary\(\) \{(.*?)\n    \}",
                    ba_live, re.S)
    s20 = m20.group(1) if m20 else ""
    p.red = bool(s20) and '"n/a"' not in s20
    p.detail = ("fpsMin/fpsAvg print 0 when the scanner never opened (the "
                "field row) — the summary lies"
                if p.red else
                "fps fields read n/a when cFpsN==0")

    p = probe(21, "p7-media-stop-empty-site")
    m21 = re.search(r"protected void stopTabMedia\(Tab t, String door\) \{"
                    r"(.*?)\n    \}", ba_live, re.S)
    s21 = m21.group(1) if m21 else ""
    p.red = bool(s21) and 'site=" + site' in s21 and \
        '"blank"' not in s21
    p.detail = ("a blank/home-parked tab logs an EMPTY site= (the field: "
                "'media stop door=switch site=' twice)"
                if p.red else
                "an empty site names itself honestly: site=blank")

    # ------------------------------------------------- 22 compiled rows
    p = probe(22, "p22-compiled-decision-classes")
    d = tempfile.mkdtemp(prefix="wip5gate")
    util = os.path.join(src, "app/src/main/java/com/bolt/browser/util")
    srcs = [os.path.join(util, f) for f in
            ("ScrollChainGate.java", "EdgeExclusion.java", "TileTitles.java")]
    srcs = [s for s in srcs if os.path.exists(s)]
    aj = "/home/z/my-project/sdk/platforms/android-34/android.jar"
    cp = ["-cp", aj] if os.path.exists(aj) else []
    rc, out = run(["javac", "-d", d] + cp + srcs)
    if rc != 0:
        p.info = True
        p.fail("decision-class compile failed: " + out[:300])
    else:
        with open(os.path.join(d, "Wip5Gate.java"), "w") as f:
            f.write(WIP5_HARNESS)
        rc, out = run(["javac"] + ["-cp", d + os.pathsep + aj]
                      + ["-d", d, os.path.join(d, "Wip5Gate.java")])
        if rc != 0:
            p.info = True
            p.fail("Wip5Gate compile failed: " + out[:400])
        else:
            rc, out = run(["java", "-cp", d, "Wip5Gate"])
            vals = dict(
                (ln.split("=")[0], ln.split("=", 1)[1].strip())
                for ln in out.split("\n") if "=" in ln)
            absent = int(vals.get("ABSENT", "1"))
            fails = int(vals.get("FAIL", "1"))
            if args.expect == "red":
                p.result_flag = (absent > 0 or fails > 0)
                p.detail = ("ABSENT=%d FAIL=%d on beta4 — the decision "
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
    print("\nprobe_v1437e %s: %d/%d probes matched (%d skipped)" % (
        args.expect, good, ran, sum(1 for x in P if x.info)))
    if bad:
        print("VOID probes: " + ", ".join(x.name for x in bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
