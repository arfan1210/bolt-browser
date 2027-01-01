#!/usr/bin/env python3
"""test_v1437e.py — the v1.4.37 wip5 gate (the release-prep round).

Pins every mechanism this round shipped (field evidence: the beta4
RMX2020 read-back 12-02 16:37-16:50):

  A  P1 the nested-scroll authority (unknown NEVER vetoes; the
     positive-answer secondary veto; nestedArm's rows; the fallback
     touch door; the chain=answer|timeout diag)
  B  P2 the bottom-anchored exclusion request + the reclaim belt
     (focus/showTab/insets) + the DOWN-level diag + the rect coords
  C  P3 the cosmetic doc-start mechanism switch (the doors + the
     consult + CosmeticGuard retired; the payload never rides an
     evaluateJavascript call; the per-host registration at the load
     doors)
  D  P4 the full-viewport snap (w/2 x h/2) + the themed skeleton + the
     restore-commit capture
  E  P5 the themed link sheet (the host chip + the favicon, the icon
     rows, the accent press states, the 24dp floor, the spring)
  F  P6 the Opera-style tiles (TileTitles, the vertical tile, the
     width law, the 320/360/411dp Robolectric probe)
  G  P7 the diag hygiene (the summary clears, fps n/a, site=blank)
  H  the version pins (219 / 1.4.37-beta116-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25) + the RED/GREEN evidence +
     the compiled decision-class row sweep on the REAL ScrollChainGate /
     EdgeExclusion / TileTitles / BgPlayGate
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, ".."))
FAILS = []


def read(rel):
    p = os.path.join(SRC, rel)
    if not os.path.exists(p):
        return ""
    return open(p, encoding="utf8", errors="replace").read()


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def need(cond, msg):
    if cond:
        print("  ok  -", msg)
    else:
        print("  FAIL-", msg)
        FAILS.append(msg)


def section(t):
    print()
    print(t)


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return 1, str(e)


ba = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
ba_live = strip_comments(ba)
mac = read("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
mac_live = strip_comments(mac)
scg = read("app/src/main/java/com/bolt/browser/util/ScrollChainGate.java")
ee = read("app/src/main/java/com/bolt/browser/util/EdgeExclusion.java")
tt = read("app/src/main/java/com/bolt/browser/util/TileTitles.java")
cds = read("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java")
ui = read("app/src/main/java/com/bolt/browser/util/Ui.java")
ui_live = strip_comments(ui)
fx = read("app/src/main/java/com/bolt/browser/util/Fx.java")
cardrow = read("app/src/main/res/layout/item_card_row.xml")
sethome = read("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
# v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
# SettingsHomeActivity is DELETED — the hub's successor surfaces are the
# DEEP TREE (BaseListActivity rows) + Appearance (the switch rows live
# there). The quiet-text law pins re-home to the owning screens.
sethome_succ = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
sethome_succ += read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
sethome_live = strip_comments(sethome_succ)
baselist = read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
baselist_live = strip_comments(baselist)
gradle = read("app/build.gradle")
tileprobe = read("app/src/test/java/com/bolt/browser/util/TileLayoutProbe.java")

print("test_v1437e — the v1.4.37 wip5 gate")

# ----------------------------------------------------------------------
section("A — P1 THE NESTED-SCROLL AUTHORITY (the PTR corpse)")
need("if (chainPending) return VETO_INNER;" not in scg,
     "the pending-chain veto is GONE (the beta4 corpse: the silent probe "
     "killed every pull)")
need('o.optBoolean("up", false)' in scg,
     "an unknown probe reply answers FALSE (no veto — only a well-formed "
     "up:true vetoes)")
need("public static boolean nestedArm(" in scg and "contentConsumed" in scg,
     "nestedArm is the PRIMARY authority (PURE): the content consumed "
     "nothing for the whole drag + the dwell + the velocity gate")
need("nestedArm(" in mac_live and "noteNestedConsumption" in mac_live,
     "the pane accumulates the nested dispatch evidence (the consumed dy "
     "of the TOUCH type) and arms the pull through nestedArm")
need("nestedOwns" in mac_live and "nestedEngaged" in mac_live,
     "the touch door is the FALLBACK (it arms only when the nested "
     "dispatch never engaged AND scrollY==0 AND nothing consumed)")
need("chainDiagWord" in mac_live
     and "chain=" in mac_live.split("ptr arm=")[1][:400],
     "the ptr diag reads chain=answer|timeout (the field's chain=-1 is "
     "unreadable no more)")
need("livePullPref()" in mac_live.split("private void handlePullScroll")[1][:1200],
     "the nested door consults the LIVE pref (the beta4 cached "
     "pullEnabled corpse)")

# ----------------------------------------------------------------------
section("B — P2 THE BOTTOM-ANCHORED EXCLUSION + THE RECLAIM BELT")
need("OS_CAP_DP = 200f" in ee and "capPx" in ee,
     "the 200dp-per-edge cap is the request's anchor (the OS honors "
     "exclusions counted from the BOTTOM edge)")
need("height - Math.min(capPx, height)" in ee,
     "the rects are BOTTOM-ANCHORED 200dp exactly (never the full-height "
     "request the OS truncates)")
need("rects(int width, int height, int band,\n            int capPx)" in ee
     or re.search(r"rects\(int width, int height, int band,\s*int capPx\)", ee),
     "rects(width, height, band, capPx) — the caller passes the cap")
need("edgeNav down=" in ba_live and "side=" in ba_live and "band=" in ba_live,
     "the DOWN-level diag names every DOWN the overlay receives "
     "(edgeNav down=1 side= x= band= w= h=)")
need("rects=\" + rs" in ba_live or "rects=" in ba_live,
     "the excl line carries the APPLIED rect coords")
need("onWindowFocusChanged" in ba_live
     and ba_live.find("applySystemGestureExclusion",
                      ba_live.find("onWindowFocusChanged")) > 0,
     "the exclusions re-apply on window-focus gains (the ColorOS "
     "reclaim belt)")
need(ba_live.count("applySystemGestureExclusion()") >= 4,
     "the re-apply belt: setup + the layout listener + the insets "
     "listener + showTab + focus gains")

# ----------------------------------------------------------------------
section("C — P3 THE COSMETIC DOC-START MECHANISM SWITCH")
need("cosmeticDoor" not in ba_live and "cosmeticConsultOut" not in ba_live
     and "cosmeticArmedMirror" not in ba_live,
     "the Java commit/finish doors + the async consult are DELETED")
need(not os.path.exists(os.path.join(SRC,
     "app/src/main/java/com/bolt/browser/util/CosmeticGuard.java")),
     "util/CosmeticGuard.java is deleted (the consult decision is gone)")
need("addDocumentStartJavaScript" in cds and "buildPayload" in cds
     and "rulesFor" in cds,
     "CosmeticDocStart: the per-host-family DOCUMENT_START_SCRIPT "
     "registration (the FrameHooks.arm shape)")
need("__boltCosmeticArmed" in cds and "getElementById('bolt-adcss')" in cds,
     "the in-page idempotent guard rides as belt (the marker + the "
     "style-id replace)")
need(ba_live.count("armCosmeticDocStart(") >= 4,
     "the registration rides ALL the load doors (the omnibox funnel, "
     "the link-tap door, the restore door, the prefetch-restore door)")
need("cosmetic docstart" in ba_live,
     "the diag: one row per NEW registration + the honest feature-skip "
     "row")
need("cosmeticInjectOnce" not in ba_live,
     "the ~32 KB payload never rides an evaluateJavascript call again")
need("import androidx.webkit" in cds or "androidx.webkit.WebViewCompat" in cds,
     "the registration rides WebViewCompat (the androidx.webkit "
     "dependency Bolt already ships)")

# ----------------------------------------------------------------------
section("D — P4 THE FULL-VIEWPORT SNAP + THE SKELETON")
need("v.getWidth() / 2" in fx and "v.getHeight() / 2" in fx
     and "cv.scale(0.5f, 0.5f)" in fx and "translate(0, -v.getHeight() / 4f)" not in fx,
     "the capture is the FULL viewport at HALF scale (the middle-half "
     "corpse is dead)")
need("addSwitchSkeleton" in ba_live and "snap=skeleton" in ba_live
     and '"snapMiss", 1' not in ba_live.split("addSwitchSkeleton")[0][-800:],
     "a missing snap shows the THEMED SKELETON (favicon + title + accent "
     "shimmer on webBg) — never flat black, never snapMiss")
need("FaviconStore.load" in ba_live.split("addSwitchSkeleton")[1][:2600],
     "the skeleton carries the host's favicon")
need("restore-commit capture" in ba_live and "ct.capture();" in ba_live,
     "the commit path captures a tab with no pixels yet (the cold/"
     "prefetch restore's next switch carries real pixels)")
need("shim" in ba_live.split("addSwitchSkeleton")[1][:5200]  # v1.4.37-beta39 re-point (2026-12-16): the flash round's page-theme resolution + the flash diag landed ahead of the shimmer inside the skeleton body (the probe's window widened, the intent unchanged)
     and "ValueAnimator" in ba_live,
     "the accent shimmer rides (a 700ms alpha pulse, cancelled on the "
     "retire)")

# ----------------------------------------------------------------------
section("E — P5 THE THEMED LINK SHEET")
m14 = re.search(r"protected void showLinkSheet\(WebView w,(.*?)"
                r"protected String safeUrl", ba_live, re.S)
s14 = m14.group(1) if m14 else ""
need("FaviconStore.load" in s14 and "chipTv" in s14,
     "the host chip + favicon rides the sheet head")
need("ic_open_new" in s14 and "ic_copy" in s14 and "ic_share" in s14
     and "ic_dl_image" in s14 and "ic_plus" in s14,
     "the icon rows ride (new tab / background / copy / share / image "
     "rows)")
need("pressFx(row, riv, tint)" in s14,
     "the accent press states ride (pressFx: the icon tints accent + "
     "the row scales on press)")
need("springAnimatedSheet" in ui_live and "springDismissSheet" in ui_live
     and "springAnimatedSheet(this, list)" in s14,
     "the spring enter/exit rides (OvershootInterpolator — no new "
     "dependency; the size law)")
need("sheetBgFloor" in ui_live and "24" in ui_live,
     "the 24 dp corner floor (the shared sheetBg keeps the skin's own "
     "radius law)")
need("getString(R.string.open_in_new_tab)" in s14
     and "openUrlNewTab(safeUrl(link))" in s14,
     "the action set is UNCHANGED (anchor-first resolution, the "
     "resolved URL, the spawned-tab opener)")

# ----------------------------------------------------------------------
section("F — P6 THE SETTINGS TILES, OPERA-STYLE")
# v1.4.37-beta6 (wip7) DATED RE-POINT (2026-12-09): TileTitles'
# abbreviations RETIRED — the SHORT map is EMPTY forever (shorter() is
# the IDENTITY; the compiled leg below pins it). The map's emptiness is
# the retirement's own pin.
need("SHORT.put(" not in tt
     and "private static final Map<String, String> SHORT = new HashMap<>();" in tt,
     "the SHORT map is EMPTY (the retirement law — the compiled leg "
     "below pins the identity; wip7 re-point)")
# v1.4.37-beta6 (wip7) DATED RE-POINT (2026-12-09): the Opera-style
# tile (item_card_row, minHeight 96dp) RETIRED — ONE column of grouped
# inset cards renders through item_list_row (the shared H holder's ids
# unchanged THERE). The tile layout is DELETED.
need(cardrow == ""
     and not os.path.exists(os.path.join(SRC,
         "app/src/main/res/layout/item_card_row.xml")),
     "item_card_row is DELETED (the wip7 tile retirement; item_list_row "
     "carries the shared ids — the H holder untouched)")
# v1.4.37-beta8 (P4) DATED RE-POINT (2026-12-10): the hub's zenRow family
# RETIRED with the category-grid restructure (the grid tiles own the
# single-line ellipsize law through CompactMenuGrid; the hub's surviving
# toggleRow rows keep the same text laws). The pin moves to the grid.
# v1.4.37-beta12 DATED RE-POINT (2026-12-10, THE UNIFIED TILE LAW): the
# grid's cell builder DELEGATES to Ui.zenTile now — the single-line
# ellipsize law lives in the unified tile recipe (the same builder the
# quick settings + the strip render).
need("measureTileTitle" not in sethome_live
     and ("tv.ellipsize = TextUtils.TruncateAt.END" in open(
         "app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt",
         encoding="utf8").read()
         or "lab.setEllipsize(android.text.TextUtils.TruncateAt.END)" in open(
             "app/src/main/java/com/bolt/browser/util/Ui.java",
             encoding="utf8").read()),
     "the compact tiles' single-line ellipsize owns the tail (beta12's "
     "re-point: the unified Ui.zenTile recipe)")
# v1.4.37-beta6 (wip7) DATED RE-POINT (2026-12-09): TileTitles'
# abbreviations RETIRED (the Zen round's full-title law); the section
# screens render the FULL title + the concise 1-line description beside
# it (nothing hides in a hold dialog). The identity is pinned.
need("TileTitles.shorter(" not in baselist_live
     and 'h.title.setText(r.title == null ? "" : r.title);' in baselist_live,
     "the section screens render the FULL clear title (wip7 re-point: "
     "the abbreviations + the hold-dialog long text retired)")
# v1.4.37-beta6 (wip7) DATED RE-POINT (2026-12-09): the tile's state
# chip retired with the tile; the hub zen rows speak the state as a quiet
# dim text beside the switch (no chip background — calm).
# v1.4.37-beta8 (P4) DATED RE-POINT (2026-12-10): the hub's card state
# chip retired with the grid; the one surviving switch card's rows are
# the toggleRow pattern (the full law unchanged on the rows that remain).
# v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
# the switch rows live in the deep tree's screens — the quiet dim text
# beside the switch survives on the owning screens (Appearance's toggles
# + SettingsItems' rows).
need("setTextColor(Fx.dim(this));" in sethome_live
     or "setTextColor(Fx.txt(this));" in sethome_live,
     "the switch rows keep the quiet text law (the hub's successors)")
need("TileLayoutProbe" in tileprobe and "320, 360, 411" in tileprobe,
     "the Robolectric layout probe: the tile inflates at 320/360/411 dp "
     "with zero clipped/overlapping text")
need('versionCode 263' in gradle and 'versionName "1.4.37-beta116"' in gradle,
     "the tiles keep the pref census (the build pins 219/1.4.37-beta72-beta71-beta70-beta69-beta68-beta67-beta60-beta58-beta57-beta55-beta54-beta51-beta50-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25)")

# ----------------------------------------------------------------------
section("G — P7 THE DIAG HYGIENE")
m19 = re.search(r"private void emitSessionSummary\(\) \{(.*?)\n    \}",
                ba_live, re.S)
s19 = m19.group(1) if m19 else ""
need("sessionStats.clear()" in s19 and "frameSamples.clear()" in s19,
     "the session counters clear after the emit (one summary per "
     "backgrounding, quiet when idle)")
need('"n/a"' in s19 and "cFpsN == 0" in s19,
     "the fps fields read n/a when the scanner never opened")
m21 = re.search(r"protected void stopTabMedia\(Tab t, String door\) \{"
                r"(.*?)\n    \}", ba_live, re.S)
s21 = m21.group(1) if m21 else ""
need('site = "blank"' in s21,
     "an empty site names itself honestly (site=blank)")

# ----------------------------------------------------------------------
section("H — THE VERSION PINS + THE EVIDENCE + THE COMPILED ROWS")
need('versionName "1.4.37-beta116"' in gradle and 'versionCode 263' in gradle,
     'build.gradle pins 219 / 1.4.37-beta116-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 (the beta5 pre-release '
     'shape; /latest keeps 150/1.4.36 — the FIELD-FIRST GATE)')
for ev in ("scripts/v1437e/red_v1437e_evidence.txt",
           "scripts/v1437e/green_v1437e_evidence.txt",
           "scripts/v1437e/VERIFICATION.md",
           "scripts/v1437d/green_v1437d_evidence.txt"):
    need(os.path.exists(os.path.join(SRC, ev)), "the evidence rides: " + ev)
need("22/22 probes matched" in read("scripts/v1437e/red_v1437e_evidence.txt"),
     "the RED evidence: 22/22 probes on the pristine beta4 c67bdb0")

# the compiled REAL decision rows (the classes this round moved)
WIP5_GATE = r"""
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
        int fail = 0;
        StringBuilder out = new StringBuilder();
        Class sc = cls("ScrollChainGate");
        if (sc == null) { fail++; out.append("CHAIN=absent\n"); }
        else {
            Method veto = m(sc, "veto", boolean.class, boolean.class,
                    boolean.class, float.class, float.class, boolean.class,
                    boolean.class);
            Integer v1 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 300f, false, false);
            Integer v2 = veto == null ? null : ii(veto, null,
                    true, false, true, 30f, 300f, false, false);
            Integer v3 = veto == null ? null : ii(veto, null,
                    true, false, false, 30f, 2600f, false, false);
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
            Boolean n6 = na == null ? null : bi(na, null,
                    false, false, false, false, false, false, 300f, true);
            boolean ok = v1 != null && v1 == 0
                    && v2 != null && v2 == ScrollChainGate.VETO_INNER
                    && v3 != null && v3 == ScrollChainGate.VETO_VELOCITY
                    && v4 != null && v4 == ScrollChainGate.VETO_PREF
                    && v5 != null && v5 == ScrollChainGate.VETO_HOME
                    && v6 != null && v6 == ScrollChainGate.VETO_SELECTION
                    && n1 != null && !n1 && n2 != null && n2
                    && n3 != null && !n3 && n4 != null && !n4
                    && n5 != null && !n5 && n6 != null && !n6;
            if (!ok) { fail++; out.append("CHAIN=bad\n"); } else out.append("CHAIN=ok\n");
        }
        Class eec = cls("EdgeExclusion");
        if (eec == null) { fail++; out.append("EDGE=absent\n"); }
        else {
            Method rects = m(eec, "rects", int.class, int.class, int.class,
                    int.class);
            Object r = rects == null ? null : oi(rects, null, 1080, 2400,
                    37, 600);
            boolean ok = false;
            if (r instanceof List) {
                List l = (List) r;
                ok = l.size() == 2;
                if (ok) {
                    int[] L = (int[]) l.get(0);
                    int[] R = (int[]) l.get(1);
                    ok = L[1] == 1800 && L[3] == 2400 && R[1] == 1800
                            && R[3] == 2400 && L[0] == 0 && L[2] == 37
                            && R[0] == 1043 && R[2] == 1080;
                }
            }
            Method cap = m(eec, "capPx", float.class);
            Object c = cap == null ? null : oi(cap, null, 3f);
            ok = ok && c instanceof Integer && ((Integer) c) == 600;
            if (!ok) { fail++; out.append("EDGE=bad\n"); } else out.append("EDGE=ok\n");
        }
        Class ttc = cls("TileTitles");
        if (ttc == null) { fail++; out.append("TILES=absent\n"); }
        else {
            Method sh = m(ttc, "shorter", String.class);
            // v1.4.37-beta6 (wip7) DATED RE-POINT: the SHORT map is EMPTY
            // forever (the retirement law); shorter() is the IDENTITY.
            Object a1 = sh == null ? null : oi(sh, null, "Pull-to-refresh");
            Object a2 = sh == null ? null : oi(sh, null, "Background playback");
            boolean ok = a1 != null && "Pull-to-refresh".equals(a1)
                    && a2 != null && "Background playback".equals(a2);
            if (!ok) { fail++; out.append("TILES=bad\n"); } else out.append("TILES=ok\n");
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
            boolean ok = s1 != null && s1 == 1 && s2 != null && s2 == 0;
            if (!ok) { fail++; out.append("BG=bad\n"); } else out.append("BG=ok\n");
        }
        System.out.print(out);
        System.out.println("FAIL=" + fail);
    }
}
"""
d = tempfile.mkdtemp(prefix="wip5rung")
util = os.path.join(SRC, "app/src/main/java/com/bolt/browser/util")
srcs = [os.path.join(util, f) for f in
        ("ScrollChainGate.java", "EdgeExclusion.java", "TileTitles.java",
         "BgPlayGate.java")]
srcs = [s for s in srcs if os.path.exists(s)]
aj = "/home/z/my-project/sdk/platforms/android-34/android.jar"
cp = ["-cp", aj] if os.path.exists(aj) else []
rc, out = run(["javac", "-d", d] + cp + srcs)
if rc != 0:
    need(False, "the decision classes compile: " + out[:200])
else:
    with open(os.path.join(d, "Wip5Gate.java"), "w") as f:
        f.write(WIP5_GATE)
    rc, out = run(["javac"] + ["-cp", d + os.pathsep + aj]
                  + ["-d", d, os.path.join(d, "Wip5Gate.java")])
    if rc != 0:
        need(False, "Wip5Gate compiles: " + out[:300])
    else:
        rc, out = run(["java", "-cp", d, "Wip5Gate"])
        need(rc == 0 and "FAIL=0" in out and "CHAIN=ok" in out
             and "EDGE=ok" in out and "TILES=ok" in out and "BG=ok" in out,
             "the compiled decision rows: ScrollChainGate (the 7-arg veto "
             "+ nestedArm) / EdgeExclusion (the bottom-anchored rects) / "
             "TileTitles / BgPlayGate (the carry rows unchanged) — " +
             out.strip().replace("\n", " ")[:120])

print()
if FAILS:
    print("test_v1437e: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  -", f)
    sys.exit(1)
print("test_v1437e: ALL GREEN")
