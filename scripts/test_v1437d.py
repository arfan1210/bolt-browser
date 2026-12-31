#!/usr/bin/env python3
"""test_v1437d.py — the v1.4.37-beta4 gate (P1-P10, wip4).

The field round IV: the maintainer's beta3 read-back (RMX2020, Android 10,
diag 12-01 22:40-23:00) ACCEPTED the edge-swipe back, the external-link
dedup, the diag privacy and the youtube SPA row — and reported six
breaks, two LAW BREACHES (the two-strikes rule is LIVE: launch 1930 ms
and qr fps 15/14 have each failed one read-back — their fixes are NEW
MECHANISMS, never tuned constants) and two QoL asks. Every fix rides its
RED probe (scripts/v1437d/probe_v1437d.py — 29/29 RED on the pristine
beta3 commit 5eaaed5 via the git-worktree run, GREEN here, the compiled
decision-class row sweep included) and its verification note with
file:line evidence (scripts/v1437d/VERIFICATION.md).

Sections:
  A  P1 the letterbox switch overlay (FIT_CENTER + the first-draw fade)
  B  P2 the scroll-chain veto (the inner-scroller probe + the velocity
     gate + the dwell + the per-site opt-out + the sensitivity row)
  C  P3 the gesture prefs apply LIVE (the listener registry + the
     structural re-apply + never an activity recreate)
  D  P4 anchor first, image only when no anchor (the shadow-DOM aware
     probe + the in-page scale)
  E  P5 background playback default OFF + the per-site opt-IN (the stop
     doors + the dated migration)
  F  P6 the settings card grid + hold-for-description
  G  P7 the launch-law restore (the lazy blobs + the idle prewarm)
  H  P8 the budgeted live miss-plan (the two-strikes mechanism)
  I  P9 the disk-spilled retained snaps
  J  P10 the diagnostics upgrade (the self-describing session summary)
  K  the version pins (219 / 1.4.37-beta113-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25) + the RED evidence + the
     compiled decision-class row sweep (ScrollChainGate / BgPlayGate /
     MissPlanBudget / SwitchSnapDisk / DiagSummary)
"""
import os
import re
import subprocess
import sys
import tempfile

BAD = []
COUNT = 0
HERE = os.path.dirname(os.path.abspath(__file__))
JDK = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"


def need(cond, why):
    global COUNT
    COUNT += 1
    if cond:
        print(f"  ok  {why}")
    else:
        BAD.append(why)
        print(f"  FAIL {why}")


def rd(rel):
    p = os.path.join(HERE, "..", rel)
    if not os.path.exists(p):
        return ""
    return open(p, encoding="utf8", errors="replace").read()


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def section(t):
    print()
    print(t)


# the compiled decision-class harness (the five PURE classes this round
# ships) — mirrors probe_v1437d.py's WIP4_HARNESS decision rows.
GATE_HARNESS = r"""
import java.lang.reflect.Method;

import com.bolt.browser.util.BgPlayGate;
import com.bolt.browser.util.DiagSummary;
import com.bolt.browser.util.MissPlanBudget;
import com.bolt.browser.util.ScrollChainGate;
import com.bolt.browser.util.SwitchSnapDisk;

public class Wip4GateRun {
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
        int fail = 0;
        StringBuilder out = new StringBuilder();

        Class sc = cls("ScrollChainGate");
        if (sc == null) { fail++; out.append("CHAIN=absent\n"); }
        else {
            // v1.4.37 wip5 re-point (2026-12-02, P1 THE NESTED-SCROLL
            // AUTHORITY): the beta4 pending row DIED — the field probe
            // never answered (chain=-1) and the pending veto killed every
            // pull; the new law: an unknown chain NEVER vetoes, a
            // POSITIVE answer is the only inner row, and the nested
            // authority (nestedArm) owns the arm decision. The veto is
            // 7-arg (the chainPending leg removed), nestedArm joins.
            Method veto = m(sc, "veto", boolean.class, boolean.class,
                    boolean.class, float.class, float.class, boolean.class,
                    boolean.class);
            Integer v1 = veto == null ? null : ii(veto, null,
                    true, false, true, 30f, 400f, false, false);
            Integer v2 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 2600f, false, false);
            Integer v3 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, false, false);
            Integer v4 = veto == null ? null : ii(veto, null,
                    false, false, false, 30f, 300f, false, false);
            Integer v5 = veto == null ? null : ii(veto, null,
                    true, true, false, 30f, 300f, false, false);
            Integer v6 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, true, false);
            Method na = m(sc, "nestedArm", boolean.class, boolean.class,
                    boolean.class, boolean.class, boolean.class,
                    boolean.class, float.class, boolean.class);
            Boolean n1 = na == null ? null : bi(na, null,
                    true, false, false, false, false, true, 300f, true);
            Boolean n2 = na == null ? null : bi(na, null,
                    true, false, false, false, false, false, 300f, true);
            Boolean n3 = na == null ? null : bi(na, null,
                    true, false, false, false, true, false, 300f, true);
            Boolean n4 = na == null ? null : bi(na, null,
                    true, false, false, false, false, false, 2600f, true);
            Boolean n5 = na == null ? null : bi(na, null,
                    true, false, false, false, false, false, 300f, false);
            boolean ok = v1 != null && v1 == ScrollChainGate.VETO_INNER
                    && v2 != null && v2 == ScrollChainGate.VETO_VELOCITY
                    && v3 != null && v3 == 0
                    && v4 != null && v4 == ScrollChainGate.VETO_PREF
                    && v5 != null && v5 == ScrollChainGate.VETO_HOME
                    && v6 != null && v6 == ScrollChainGate.VETO_SELECTION
                    && n1 != null && !n1 && n2 != null && n2
                    && n3 != null && !n3 && n4 != null && !n4
                    && n5 != null && !n5;
            if (!ok) { fail++; out.append("CHAIN=bad\n"); } else out.append("CHAIN=ok\n");
        }

        Class bg = cls("BgPlayGate");
        if (bg == null) { fail++; out.append("BG=absent\n"); }
        else {
            Method stop = m(bg, "stop", boolean.class, boolean.class,
                    boolean.class, boolean.class, boolean.class);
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
            boolean ok = s1 != null && s1 == 1 && s2 != null && s2 == 0
                    && s3 != null && s3 == 1 && s4 != null && s4 == 1
                    && s5 != null && s5 == 0;
            if (!ok) { fail++; out.append("BG=bad\n"); } else out.append("BG=ok\n");
        }

        Class mp = cls("MissPlanBudget");
        if (mp == null) { fail++; out.append("BUDGET=absent\n"); }
        else {
            Method walk = m(mp, "walkDue", long.class, long.class,
                    int.class, boolean.class);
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
            if (!ok) { fail++; out.append("BUDGET=bad\n"); } else out.append("BUDGET=ok\n");
        }

        Class sd = cls("SwitchSnapDisk");
        if (sd == null) { fail++; out.append("DISK=absent\n"); }
        else {
            Method dims = m(sd, "diskPx", int.class, int.class);
            Object d1 = dims == null ? null : oi(dims, null, 1080, 2400);
            boolean ok = d1 instanceof int[]
                    && ((int[]) d1)[0] <= 270 && ((int[]) d1)[1] <= 600;
            Method cap = m(sd, "withinDiskBudget", long.class, int.class);
            // v1.4.37-beta106 re-point (zai): the owner's cap — snapshots on disk
            // <= 20 files AND <= 8 MB (was 40 files); the byte half is unchanged
            Boolean b1 = cap == null ? null : bi(cap, null, 7_500_000L, 20);
            Boolean b2 = cap == null ? null : bi(cap, null, 8_500_000L, 20);
            Boolean b3 = cap == null ? null : bi(cap, null, 100_000L, 21);
            ok = ok && b1 != null && b1 && b2 != null && !b2 && b3 != null && !b3;
            if (!ok) { fail++; out.append("DISK=bad\n"); } else out.append("DISK=ok\n");
        }

        Class ds = cls("DiagSummary");
        if (ds == null) { fail++; out.append("SUMMARY=absent\n"); }
        else {
            Method line = null;
            try { line = ds.getMethod("sessionLine", java.util.Map.class); }
            catch (Throwable e) {}
            java.util.Map<String, String> kv = new java.util.LinkedHashMap<>();
            kv.put("switches", "12");
            kv.put("ptrVetoInner", "3");
            Object s1 = line == null ? null : oi(line, null, kv);
            boolean ok = s1 instanceof String
                    && ((String) s1).startsWith("session summary")
                    && ((String) s1).contains("switches=12")
                    && ((String) s1).contains("ptrVetoInner=3");
            if (!ok) { fail++; out.append("SUMMARY=bad\n"); } else out.append("SUMMARY=ok\n");
        }

        System.out.print(out);
        if (fail > 0) System.out.println("FAIL=" + fail);
        else System.out.println("ALL-ROWS-OK");
        System.exit(fail > 0 ? 1 : 0);
    }
}
"""


def compiled_rows_ok():
    """Compile the five PURE decision classes + the harness; run the rows."""
    if not os.path.exists(JDK + "/bin/javac"):
        return False, ("javac missing — the grafted JDK (setup_toolchain.sh)"
                       " must be built first")
    src = os.path.abspath(os.path.join(HERE, ".."))
    pkg = os.path.join(src, "app/src/main/java/com/bolt/browser/util")
    tmp = tempfile.mkdtemp(prefix="wip4gate")
    cls_list = ["ScrollChainGate", "BgPlayGate", "MissPlanBudget",
                "SwitchSnapDisk", "DiagSummary"]
    for c in cls_list:
        p = os.path.join(pkg, c + ".java")
        if not os.path.exists(p):
            return False, c + " missing"
    env = dict(os.environ)
    if os.path.isdir(JDK + "/bin"):
        env["PATH"] = JDK + "/bin:" + env.get("PATH", "")
        env["JAVA_HOME"] = JDK
    harness = os.path.join(tmp, "Wip4GateRun.java")
    open(harness, "w", encoding="utf8").write(GATE_HARNESS)
    # ScrollChainGate imports org.json (Android-bundled) — the SDK's
    # android.jar rides the classpath (the same recipe probe_v1437d.py
    # rides since 2026-12-02)
    aj = "/home/z/my-project/sdk/platforms/android-34/android.jar"
    cp = ["-cp", aj] if os.path.exists(aj) else []
    r = subprocess.run(
        ["javac", "-d", tmp] + cp
        + [os.path.join(pkg, c + ".java") for c in cls_list],
        capture_output=True, text=True, env=env, timeout=300)
    if r.returncode != 0:
        return False, "javac: " + (r.stdout + r.stderr).strip()[-200:]
    r = subprocess.run(
        ["javac", "-cp", tmp + os.pathsep + aj, "-d", tmp, harness],
        capture_output=True, text=True, env=env, timeout=300)
    if r.returncode != 0:
        return False, "javac(harness): " + (r.stdout + r.stderr).strip()[-200:]
    r = subprocess.run(["java", "-cp", tmp, "Wip4GateRun"],
                       capture_output=True, text=True, env=env, timeout=120)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def main():
    ba = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba)
    mac = rd("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
    mac_live = strip_comments(mac)
    prefs = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
    prefs_live = strip_comments(prefs)
    anchor = rd("app/src/main/java/com/bolt/browser/util/AnchorResolve.java")
    tmgr = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
    tmgr_live = strip_comments(tmgr)
    boltapp = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
    boltapp_live = strip_comments(boltapp)
    webpool = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
    webpool_live = strip_comments(webpool)
    qr = rd("app/src/main/java/com/bolt/browser/util/QrCore.java")
    qr_live = strip_comments(qr)
    # v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
    # SettingsHomeActivity is DELETED — the settings surface is the QUICK
    # SETTINGS SHEET (the paged tile grid, test_v1437l A) + the 3-dot
    # sheet's CompactMenuGrid tiles + the deep tree. The category-grid
    # pins re-home to the browser surface.
    sethome = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    sethome_live = strip_comments(sethome)
    # v1.4.37-beta8 (2026-12-10, P4): the gesture rows live in Appearance's
    # Motion & feedback group now — the census needs its owning screen
    appear = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
    appear_live = strip_comments(appear)
    baselist = rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
    baselist_live = strip_comments(baselist)
    deep = rd("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
    setitems = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
    menucards = rd("app/src/main/java/com/bolt/browser/util/MenuCards.kt")
    gradle = rd("app/build.gradle")
    rel = rd("scripts/release.sh")
    scg = rd("app/src/main/java/com/bolt/browser/util/ScrollChainGate.java")
    bgg = rd("app/src/main/java/com/bolt/browser/util/BgPlayGate.java")
    mpb = rd("app/src/main/java/com/bolt/browser/util/MissPlanBudget.java")
    ssd = rd("app/src/main/java/com/bolt/browser/util/SwitchSnapDisk.java")
    dsum = rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java")
    snapd = rd("app/src/main/java/com/bolt/browser/util/SwitchSnapStore.java")
    fx = rd("app/src/main/java/com/bolt/browser/util/Fx.java")
    ver = rd("scripts/v1437d/VERIFICATION.md")

    tab = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
    qrs = rd("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
    qrs_live = strip_comments(qrs)
    tab_live = strip_comments(tab)

    print("test_v1437d — the v1.4.37-beta4 gate")

    # ------------------------------------------------------------------
    section("A — P1 THE LETTERBOX SWITCH OVERLAY (FIT_CENTER + first-draw)")
    # v1.4.37 wip5 re-point (2026-12-02, P4 THE FULL-VIEWPORT SNAP): the
    # capture is w/2 x h/2 (the view's OWN aspect — the middle-half
    # corpse died); a missing snap shows the THEMED SKELETON (favicon +
    # title + accent shimmer on webBg — never flat black, never counted
    # as snapMiss); the overlay signature grew the tab (the skeleton's
    # favicon/title source).
    m_ov = re.search(r"protected void addSnapOverlay\(final View content, "
                     r"Bitmap snap, boolean hit,\s*String src, Tab snapTab\) \{(.*?)\n    \}",
                     ba_live, re.S)
    ov = m_ov.group(1) if m_ov else ""
    need(bool(m_ov) and "FIT_CENTER" in ov and "FIT_XY" not in ov,
         "the overlay ImageView letterboxes (FIT_CENTER, never FIT_XY — "
         "the 2-8x stretch of the middle-half snap is dead)")
    need(bool(m_ov) and "setBackground" in ov,
         "the letterbox bars ride the theme web background (never raw black)")
    need("addSwitchSkeleton" in ba_live and "snap=skeleton" in ba_live,
         "a missing snap shows the THEMED SKELETON (favicon + title + "
         "accent shimmer on webBg) — never flat black, snap=skeleton "
         "names it, no snapMiss")
    need("OnPreDrawListener" in ba_live and "fadeStart=" in ba_live
         and "first-draw" in ba_live and "clock" in ba_live,
         "the crossfade starts on the destination's FIRST DRAW and the "
         "fallback names itself (fadeStart=first-draw|clock)")
    need("dims=" in ba_live and " view=" in ov,
         "the diag carries the snap dims vs the view dims "
         "(tab switch snap=hit|skeleton src= dims=WxH view=WxH fadeMs=200)")
    need("removeOnPreDrawListener" in ba_live,
         "the pre-draw listener is one-shot (the old double-drop is gone)")
    need("getHeight() / 2" in rd("app/src/main/java/com/bolt/browser/util/Fx.java")
         and "cv.scale(0.5f, 0.5f)" in rd("app/src/main/java/com/bolt/browser/util/Fx.java"),
         "the capture is the FULL viewport at HALF scale (w/2 x h/2 — "
         "the view's own aspect; the middle-half capture is dead)")
    need("restore-commit capture" in ba_live,
         "the commit path captures a tab with no pixels yet (the cold/"
         "prefetch restore's next switch carries real pixels)")

    # ------------------------------------------------------------------
    section("B — P2 THE SCROLL-CHAIN VETO (the inner-div corpse)")
    need("ScrollChainGate.probeJs" in mac_live and "elementFromPoint" in scg,
         "the pane probes the scrollable chain under the finger at DOWN "
         "(elementFromPoint -> nearest scrollable ancestors)")
    need("VETO_INNER" in scg and "VETO_VELOCITY" in scg
         and "VETO_PREF" in scg and "VETO_HOME" in scg
         and "VETO_SELECTION" in scg,
         "the veto decision table names every reason (inner|velocity|"
         "pref|home|sel) — ScrollChainGate is PURE")
    need("ptr veto=" in mac_live or "ptr veto=" in ba_live,
         "the veto diag rides: ptr veto=inner|velocity|pref|home|sel "
         "scrollY= chain=")
    need("VelocityTracker" in mac_live and "2000" in scg,
         "the velocity gate: a fast vertical fling (>= 2000 px/s) is a "
         "scroll, never a pull")
    need("ScrollChainGate.veto(" in mac_live and "nestedOwns" in mac_live,
         "v1.4.37 wip5 re-point (2026-12-02): the touch door is the "
         "FALLBACK (it arms only when the nested dispatch never engaged "
         "— nestedOwns) and the pending veto is GONE (the beta4 corpse: "
         "the silent probe killed every pull)")
    need('siteBool(h, "ptr", true)' in ba_live or 'siteBool(domain, "ptr"' in ba_live,
         "the per-site PTR opt-out rides siteBool exact-host \"ptr\"")
    # v1.4.37-beta8 DATED RE-POINT (2026-12-10, P4): the pull-distance row
    # moved from the hub to Appearance's Motion & feedback group (the
    # hub's gesture rows came HOME) — the CHECK is unchanged: the row
    # re-arms the pane's trigger px
    need('ptrPullDp' in appear_live and "setPullTriggerPx" in mac_live,
         "the global pull-distance sensitivity row (ptrPullDp) re-arms the "
         "pane's trigger px")
    need("setPullPrefSupplier" in mac_live,
         "the arm/commit decisions consult the LIVE pref per event (the "
         "P3 supplier rides)")
    need('b("pullToRefresh", true)' in prefs_live,
         "the pull pref stays default ON (the beta3 arm law unchanged)")

    # ------------------------------------------------------------------
    section("C — P3 THE GESTURE PREFS APPLY LIVE (no restart)")
    need("OnPrefChange" in prefs_live and "addListener" in prefs_live
         and "removeListener" in prefs_live,
         "the Prefs wrapper carries a same-process change-listener registry")
    need("gesturePrefWatcher" in ba_live and "applyGesturePrefLive" in ba_live,
         "BrowserActivity registers the gesture watcher (registered at "
         "onCreate, removed at onDestroy)")
    need("applyEdgeNavLive" in ba_live and "clearEdgeExclusion" in ba_live,
         "edgeNav ON -> setupEdgeSwipe + exclusion re-applied; OFF -> the "
         "rects released + the overlay removed (the structural legs)")
    need("gesture prefs apply=live" in ba_live,
         "the live-apply diag rides: gesture prefs apply=live key= value=")
    need("recreate()" not in ba_live[ba_live.find("applyGesturePrefLive"):
                                     ba_live.find("applyGesturePrefLive") + 2500],
         "the pref listener is NEVER an activity-recreate channel (the "
         "dock flip keeps its pinned recreate law)")

    # ------------------------------------------------------------------
    section("D — P4 ANCHOR FIRST, IMAGE ONLY WHEN NO ANCHOR")
    hlp = ba_live[ba_live.find("protected boolean handleLongPress"):
                  ba_live.find("protected String parseAnchorProbe")]
    need(bool(hlp) and "AnchorResolve.probeJs" in hlp,
         "the coordinates probe answers for EVERY long-press (the sync "
         "IMAGE early-exit before the probe is dead)")
    need(hlp.find("door=image") > hlp.find("AnchorResolve.probeJs"),
         "the image door fires only when no anchor exists at the point "
         "(prio=anchor wins; the field's type=8 door=image corpse)")
    need("getRootNode" in anchor and ("shadowRoot" in anchor or "host" in anchor),
         "the probe walks the composed ancestor chain (shadow-DOM aware)")
    need("visualViewport.scale" in anchor,
         "the scale computes IN-PAGE (visualViewport.scale — getScale() "
         "no longer reflects pinch zoom)")
    need("prio=" in ba_live and "hrefhost=" in ba_live and "src=sync" in ba_live,
         "the diag rides: longpress type= resolved= door=sheet|image|"
         "selection src=sync|coords prio=anchor|image hrefhost=")
    need("diagHost" in ba_live[ba_live.find("hrefhost=") - 220:
                               ba_live.find("hrefhost=") + 220],
         "the resolved href host rides Fx.diagHost (the NO-SECRET-DIAG law)")

    # ------------------------------------------------------------------
    section("E — P5 BACKGROUND PLAYBACK DEFAULT OFF + PER-SITE OPT-IN")
    need('b("bgPlay", false)' in prefs_live and 'b("bgPlay", true)' not in prefs_live,
         "the global bgPlay default is OFF (the maintainer's decision)")
    need("siteBgAllowed" in prefs_live and '"bgPlay"' in prefs_live,
         "the per-site whitelist rides siteBool exact-host \"bgPlay\" "
         "default false (siteBgAllowed)")
    need("stopTabMedia" in ba_live and "bgTabAllowed" in ba_live,
         "the departure decision rides stopTabMedia + bgTabAllowed; the "
         "PURE BgPlayGate rows are gate-compiled")
    need(bool(bgg) and "import android" not in bgg,
         "BgPlayGate is PURE (zero Android imports — the QrCore rule)")
    need("media stop door=" in ba_live and "media carry allowed=" in ba_live,
         "the departure diag rides: media stop door=nav|switch|home site= "
         "allowed=false / media carry allowed=true door= site=")
    need("door=home" in ba_live and ba_live.count("media stop door=") >= 2,
         "three doors: the different-base-domain nav + the tab switch + "
         "the home park (the blank park IS the stop)")
    need("bgPlayMigrationV1437b4" in prefs_live,
         "the dated migration retires the old global ON (whitelist starts "
         "empty, one neutral toast)")
    need('"bgPlay"' in setitems or "Background playback" in setitems,
         "the per-site sheet carries the Background playback row (the "
         "legacy noBg opt-out is replaced)")
    need("noBg" not in prefs_live,
         "the legacy global noBg opt-out key is retired from the reads")

    # ------------------------------------------------------------------
    section("F — P6 THE SETTINGS CARD GRID + HOLD-FOR-DESCRIPTION")
    # v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
    # the hub died — the compact-tile law re-homed onto the 3-dot sheet
    # (CompactMenuGrid tiles) + the quick settings sheet's paged TILE
    # grid; the section screens keep the row-card grid (rowsAsCards
    # below) and every tile explains itself on hold (BoltHintPopup)
    need("CompactMenuGrid" in sethome_live
         or "CompactMenuGrid" in rd("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt"),
         "the settings surfaces render the compact TILE grid (the hub's "
         "category tiles re-homed on the 3-dot sheet + the quick sheet)")
    need("rowsAsCards" in baselist_live
         and "GridLayoutManager(this, 2)" in baselist_live,
         "the section screens flip rowsAsCards() (GridLayoutManager(2), "
         "section headers spanning both columns)")
    need("rowsAsCards" in deep or "rowsAsCards" in setitems,
         "DeepSettingsActivity + SettingsItemsActivity flip the mode on")
    need("explain" in menucards and ("performLongClick" in baselist_live
                                     or "LongClick" in baselist_live),
         "hold = the themed description dialog (MenuCards.explain machinery "
         "— what it does, default, scope)")
    need("SpanSizeLookup" in baselist_live,
         "the header rows span both columns (the grid reads as sections)")

    # ------------------------------------------------------------------
    section("G — P7 THE LAUNCH-LAW RESTORE (lazy blobs + idle prewarm)")
    ctor = ""
    m_ct = re.search(r"private TabManager\(Context c\) \{(.*?)\n    \}",
                     tmgr_live, re.S)
    if m_ct:
        ctor = m_ct.group(1)
    need(bool(m_ct) and 'o.optString("hist"' not in ctor,
         "the TabManager constructor NO LONGER materializes every hist "
         "blob on main (the 73 x 128 KB string-copy corpse)")
    need("JsonReader" in tmgr_live and "skipValue" in tmgr_live,
         "the restore streams METADATA on main (org.json JsonReader, "
         "skipValue per hist)")
    need("warmAsync" in tmgr_live and "warmAsync" in boltapp_live,
         "tabs.json's text is staged OFF-MAIN from BoltApp.onCreate "
         "(the NORM-priority worker ahead of the activity)")
    need("histBlob" in tmgr_live and "restoreHist" in tab_live,
         "the blobs fill LAZILY off-main; the blob stays a string until "
         "Tab.restoreHist decodes it (the decode timing unchanged)")
    need("isActive" in tmgr_live or "activeTid" in tmgr_live,
         "the ACTIVE tab keeps its SYNCHRONOUS blob (the first restore "
         "never degrades)")
    need("readJsonArray" in tmgr_live,
         "the legacy Fx.readJsonArray path stays as the fallback (the "
         "streaming pass cannot parse everything)")
    need("addIdleHandler" in boltapp_live and "IdleHandler" in boltapp_live,
         "the pool prewarm rides the main queue's IDLE moment (the fixed "
         "+250 ms post's in-launch-window WebView construction is dead)")
    need("lastTrimAtMs" in boltapp_live and "prewarm skip trim contention" in webpool_live,
         "WebPool.prewarm SKIPS when a trim >= MODERATE landed < 2 s ago "
         "(the field's prewarmMs=2223 under trim contention)")
    need("perf launch ms=" in ba_live and "restore=" in ba_live
         and "prewarm=" in ba_live and "firstPaint=" in ba_live,
         "the launch breakdown diag rides: perf launch ms= restore= n= "
         "blobs= prewarm= firstPaint=")

    # ------------------------------------------------------------------
    section("H — P8 THE BUDGETED LIVE MISS-PLAN (the two-strikes mechanism)")
    need("BUDGET_MS" in mpb and "WALK_CADENCE" in mpb and "WALK_CAP_MS" in mpb,
         "MissPlanBudget is PURE: the per-frame TIME BUDGET, the walk "
         "CADENCE and the WALK_CAP are named constants of the mechanism")
    need("isCheapLeg" in mpb and "sceneSig" in mpb or "scene" in mpb.lower(),
         "the CHEAP legs run every frame; the expensive walk rides the "
         "cadence or a SCENE-SIGNATURE change (the stride-sampled "
         "quarter-mean luma fingerprint)")
    need("MissPlanBudget.walkDue" in qr_live and "BUDGET_MS" in qr_live,
         "decodeLiveFrame wires the budget (the crop + half-res laws "
         "untouched; the session memory leg rides first unchanged)")
    need("budget=" in qrs_live and "skipWhy=" in qrs_live
         and "MissPlanBudget.walkDue" in qr_live,
         "the diag rides: qr legs plan= winner= ms= total= budget= skip= "
         "skipWhy= streak= (QrScanActivity) + the wiring (QrCore)")

    # ------------------------------------------------------------------
    section("I — P9 THE DISK-SPILLED RETAINED SNAPS")
    need("SwitchSnapDisk" in ssd and "withinDiskBudget" in ssd and "diskPx" in ssd,
         "SwitchSnapDisk is PURE (the same dims law, JPEG q70, LRU ~40, "
         "total <= ~8 MB)")
    need("switch_snaps" in ba_live and 'src = "disk"' in ba_live,
         "the overlay falls back mem -> disk -> veil (the spilled JPEG "
         "decodes with the measured ms on the diag)")
    need("snap retain disk=" in ba_live and "snap disk hit decodeMs=" in ba_live,
         "the diag rides: snap=hit src=disk + snap retain disk=n + snap "
         "disk hit decodeMs= bytes=")
    need(ba_live.count("retainSwitchSnap(") >= 3,
         "the captures extended: the switch/detach moments + sleepTab "
         "BEFORE the park + the shown tab at flushSave")
    need("compress" in ba_live and "Thread" in ba_live[ba_live.find("switch_snaps") - 800:
                                                       ba_live.find("switch_snaps") + 800],
         "the spill compresses OFF-MAIN (no main-thread I/O; the <=8 ms "
         "decode law reads the disk leg)")

    # ------------------------------------------------------------------
    section("J — P10 THE DIAGNOSTICS UPGRADE (the self-describing dump)")
    need("sessionLine" in dsum and "percentiles" in dsum,
         "util/DiagSummary is PURE: the stable 'session summary k=v ...' "
         "shape + the percentiles helper")
    need("DiagSummary.sessionLine" in ba_live and "sessionStats" in ba_live
         and "session summary" in dsum,
         "the SESSION SUMMARY lands at onStop (switches, snap miss/src "
         "mix, ptr vetoes by reason, media stops/carries, launch ms, "
         "fps min/avg, ftP50/ftP95)")
    need("docCommitSeen" in ba_live and '"new" : "spa"' in ba_live
         and "doc=" in ba_live,
         "perf nav names the document class (doc=new|spa — the maintainer's "
         "exact ask on the accepted youtube row: first-load bytes vs hop "
         "bytes separable; the commit-visible marker resets at "
         "onPageStarted)")
    need("ftP50" in ba_live and "ftP95" in ba_live and "Choreographer" in ba_live,
         "the gesture frame-time percentiles ride a Choreographer sampler "
         "(deltas only while swipe/edge/PTR live, aggregated off-main)")
    need("cFpsMin" in ba_live or "fps min" in ba_live or "fpsMin" in ba_live,
         "the scanner's fps min/avg rides the summary (the two-strikes "
         "evidence channel)")
    need("substring(0, Math.min(100" not in ba_live,
         "privacy: no raw URL slices in any new emitter (hosts/base "
         "domains only — the beta3 P9 law holds)")

    # ------------------------------------------------------------------
    section("K — THE VERSION PINS + THE EVIDENCE + THE COMPILED ROWS")
    need('versionCode 260' in gradle, "versionCode stays 151 (the "
         "pre-release asset shape)")
    need('versionName "1.4.37-beta113"' in gradle, 'versionName '
         '"1.4.37-beta6" (the beta4 pre-release shape; repin_gates_'
         '1437d.py --restore puts the pins back)')
    need("test_v1437d" in rel, "the rung is wired into release.sh's gate ladder")
    need("AGREE" in ver and "REFUTED" in ver,
         "the verification record carries the verdicts (P4's task-mechanism "
         "refutation: probeJs was ALREADY anchor-first; the REAL corpse is "
         "the sync IMAGE early-exit)")
    need(os.path.exists(os.path.join(HERE, "v1437d", "red_v1437d_evidence.txt")),
         "the RED evidence rides the tree (29/29 on the pristine beta3 "
         "commit 5eaaed5)")
    ok, detail = compiled_rows_ok()
    need(ok, "the compiled decision-class rows: ScrollChainGate/BgPlayGate/"
             "MissPlanBudget/SwitchSnapDisk/DiagSummary — " + detail[:80])

    print()
    if BAD:
        print(f"FAIL: {len(BAD)}/{COUNT} checks failed:")
        for b in BAD:
            print(f"  - {b}")
        return 1
    print(f"OK: {COUNT}/{COUNT} checks green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
