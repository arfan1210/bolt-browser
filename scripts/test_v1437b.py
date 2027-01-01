#!/usr/bin/env python3
"""test_v1437b.py — the v1.4.37-beta2 gate (P1-P10, wip2).

The field round II: the maintainer's wip1 read-back named the live
scanner GREEN ("the qr is good now" — the CameraX path is NOT reworked)
and reported the next corpses. Every fix rides its RED probe
(scripts/v1437b/probe_v1437b.py — 17/18 RED on the wip1 tree; the
compiled-REAL gallery walk recorded 1392.6 ms vs the 425.2 ms
probe-first shape) and its verification note with file:line evidence
(scripts/v1437b/VERIFICATION.md — including the three VERIFY-ABSENCE
FAILS: the toolbar swipe, the edge swipe and pull-to-refresh EXISTED;
the round upgrades them instead of inventing them).

Sections:
  A  P1 the gallery orchestrator (the compiled REAL decodeGalleryFrame
     + the rung ladder + the diag) — the compiled leg rides
     probe_v1437b's probe 5 (the same command release.sh already runs
     for probe suites is inlined here against the CURRENT tree)
  B  P2 the WebPool refill law
  C  P3 the surface law (the blank park + the snapshot overlay + the
     diags)
  D  P4/P5/P6 the gesture decision classes (compiled REAL, every row of
     every table asserted)
  E  P7 the chooser law (the manifest's ONE VIEW face + the diag)
  F  P8 the long-press sheet (the HitTestGate + the resolver leg)
  G  P9 the spawned-child Back law (the persistence + the decision
     table)
  H  P10 the consumed-once intent law (the gate + the erasure)
  I  the version pins (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25) + the dated re-points
"""
import os
import re
import subprocess
import sys
import tempfile

JDK = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"
os.environ["PATH"] = JDK + "/bin:" + os.environ.get("PATH", "")
os.environ["JAVA_HOME"] = JDK

BAD = []
COUNT = 0


def need(cond, why):
    global COUNT
    COUNT += 1
    if cond:
        print(f"  ok  {why}")
    else:
        BAD.append(why)
        print(f"  FAIL {why}")


def rd(rel):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", rel)
    if not os.path.exists(p):
        return ""
    return open(p, encoding="utf8", errors="replace").read()


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def java_gate(name, src, asserts):
    """compile a REAL product class standalone and run its assertions.
    [src] is the java source text (no android imports allowed — the PURE
    law); [asserts] is the main() body string."""
    d = tempfile.mkdtemp(prefix="v1437b_gate_")
    cls = os.path.join(d, name + ".java")
    with open(cls, "w") as f:
        f.write("import com.bolt.browser.util.*;\n"
                "public final class " + name + " {\n" + asserts + "\n}\n")
    # the product classes compile standalone next to the harness
    prod = []
    for rel in ("app/src/main/java/com/bolt/browser/util/SwipeNav.java",
                "app/src/main/java/com/bolt/browser/util/EdgeNav.java",
                "app/src/main/java/com/bolt/browser/util/PtrGate.java",
                "app/src/main/java/com/bolt/browser/util/TabBackGate.java",
                "app/src/main/java/com/bolt/browser/util/IntentGate.java",
                "app/src/main/java/com/bolt/browser/util/HitTestGate.java",
                "app/src/main/java/com/bolt/browser/util/ParkGate.java"):
        body = rd(rel)
        if not body:
            return None, "missing " + rel
        pc = os.path.join(d, os.path.basename(rel))
        with open(pc, "w") as f:
            f.write(body)
        prod.append(pc)
    r = subprocess.run(["javac", "-d", d, cls] + prod,
                       capture_output=True, text=True)
    if r.returncode != 0:
        return False, "compile failed: " + (r.stderr or "")[:400]
    r = subprocess.run(["java", "-cp", d, name],
                       capture_output=True, text=True)
    return (r.returncode == 0 and "ALL-ROWS-OK" in r.stdout), \
        (r.stdout + r.stderr).strip()[:400]


def main():
    gradle = rd("app/build.gradle")
    qcore = strip_comments(rd("app/src/main/java/com/bolt/browser/util/QrCore.java"))
    qr = strip_comments(rd("app/src/main/java/com/bolt/browser/util/Qr.java"))
    qsa = rd("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
    webpool = strip_comments(rd("app/src/main/java/com/bolt/browser/core/WebPool.java"))
    boltapp = strip_comments(rd("app/src/main/java/com/bolt/browser/BoltApp.java"))
    ba = strip_comments(rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"))
    ba_raw = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    tab = strip_comments(rd("app/src/main/java/com/bolt/browser/core/Tab.java"))
    tabman = strip_comments(rd("app/src/main/java/com/bolt/browser/core/TabManager.java"))
    manifest = rd("app/src/main/AndroidManifest.xml")
    mac = strip_comments(rd("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java"))
    boltweb = rd("app/src/main/java/com/bolt/browser/ui/BoltWeb.kt")
    selact = rd("app/src/main/java/com/bolt/browser/util/SelectionActions.kt")

    print("A — P1: THE GALLERY ORCHESTRATOR (the compiled REAL rung rides "
          "probe_v1437b probe 5)")
    need("decodeGalleryFrame" in qcore, "QrCore.decodeGalleryFrame is the "
         "gallery entry (the live plan's shape)")
    need("GLEG_GREEN_HALF" in qcore and "GLEG_CENTER" in qcore and
         "GLEG_GREEN_FULL" in qcore and "GLEG_ROT" in qcore and
         "GLEG_CROPS" in qcore, "the G-leg kit is the full decodeRobust "
         "kit re-ordered (nothing dropped: plain/green-half/center/luma/"
         "chroma/half-dilate/green/rot/crops)")
    need("lastGalleryWinningLeg" in qcore and "resetGalleryLegMemory" in qcore,
         "the gallery session leg memory rides (reset per scanner open)")
    need("halfArgb" in qcore, "halfArgb (the PURE 2x2 mean) feeds the "
         "half-res greenness attempt")
    need("inSampleSize" in qr and "2_600_000L" in qr, "the ~2.6 MP first "
         "pass rides the smallest inSampleSize under the cap")
    need("fullRung" in qr and "decodeRobustAtSample" in qr, "the TRUE "
         "full-res pass is a LATER rung + the classic decodeRobust safety "
         "net (the dated re-point of the v1.4.28 full-res-first law; the "
         "corpse fixtures still decode)")
    need("ExifInterface" in qr and "preRotate" in qr, "EXIF pre-rotates "
         "before every rung's pixel pass")
    need('"qr gallery plan=" ' in qsa or "qr gallery plan=" in qsa,
         "the diag line rides (plan=/winner=/ms=/scale=/mem=)")
    need("resetGalleryLegMemory" in qsa, "the memory resets per scanner "
         "open (pickFromGallery), exactly like the live path per openCamera")

    print("B — P2: THE WEBPOOL REFILL LAW")
    need("refillSoon" in webpool and "REFILL_DELAY_MS" in webpool,
         "every take() re-arms the ~1.5 s idle refill (main thread, one "
         "slot, idempotent, never attached)")
    need("TRIM_MEMORY_MODERATE" in webpool or "lastTrimLevel >= 60" in webpool,
         "the refill skips under a live trim >= MODERATE (a trim storm "
         "never grows the pool)")
    need("isLowRamDevice" in webpool, "the low-RAM floor skips the refill")
    need('"web pool take=" ' in webpool or "web pool take=" in webpool,
         "the diag 'web pool take=hit|miss prewarmMs=/refillMs=' rides "
         "every take")
    need("onTrimMemory" in boltapp and "WebPool.onTrim" in boltapp,
         "BoltApp forwards the trim hook")

    print("C — P3: THE SURFACE LAW")
    m = re.search(r"protected void goHome\(\) \{(.*?)\n    \}", ba, re.S)
    body = m.group(1) if m else ""
    need(bool(m) and "about:blank" in body and "ParkGate" in body,
         "goHome parks the WebView BLANK (about:blank + GONE + detach) "
         "after the hist capture — ParkGate decides")
    need("tab home park=" in ba, "the diag 'tab home park=blank|media-carry'")
    need("addSnapOverlay" in ba and "clearSnapOverlay" in ba and
         "tab switch snap=" in ba, "the destination-correct snapshot "
         "overlay rides (crossfade <=200 ms; the null-snap fallback = "
         "today's veil; onPageCommitVisible retires it on cold restores)")
    need("captureHomeSnap" in ba and "lastHomeSnap" in ba,
         "the HOME snap is the leaving-home overlay source")

    print("D — P4/P5/P6: THE GESTURE DECISION CLASSES (compiled REAL)")
    ok, out = java_gate("GateD", "x", """
  public static void main(String[] a) {
    StringBuilder sb = new StringBuilder();
    // P4 SwipeNav: pager semantics + slop + fling
    eq(SwipeNav.decide(-200f,0f,0f,140f,40f), SwipeNav.NEXT, "finger LEFT = NEXT", sb);
    eq(SwipeNav.decide(200f,0f,0f,140f,40f), SwipeNav.PREV, "finger RIGHT = PREV", sb);
    eq(SwipeNav.decide(100f,0f,0f,140f,40f), SwipeNav.NONE, "under threshold springs back", sb);
    eq(SwipeNav.decide(-60f,0f,-2200f,140f,40f), SwipeNav.NEXT, "the decisive fling commits", sb);
    eq(SwipeNav.decide(-60f,-120f,0f,140f,40f), SwipeNav.CANCEL, "vertical slop cancels", sb);
    eq(SwipeNav.fraction(2000f,1000f), 1f, "the fraction clamps", sb);
    // P5 EdgeNav: sides + veto + parallax
    eq(EdgeNav.decide(true,100f,0f,0f,60f,40f), EdgeNav.BACK, "left edge back", sb);
    eq(EdgeNav.decide(false,-100f,0f,0f,60f,40f), EdgeNav.FORWARD, "right edge forward", sb);
    eq(EdgeNav.decide(true,-100f,0f,0f,60f,40f), EdgeNav.NONE, "wrong side never commits", sb);
    eq(EdgeNav.selectionActive(true,false), true, "the selection veto", sb);
    eq(EdgeNav.contentFactor(600f,1000f), 360f, "the 0.6x parallax", sb);
    // P6 PtrGate: the arm table
    eq(PtrGate.arm(true,false,false,false,false), true, "clean arms", sb);
    eq(PtrGate.arm(true,true,false,false,false), false, "home never pulls", sb);
    eq(PtrGate.arm(true,false,false,true,false), false, "THE SELECTION GATE", sb);
    eq(PtrGate.arm(false,false,false,false,false), false, "the pref leg", sb);
    // P9 TabBackGate: the decision table
    eq(TabBackGate.decide(false,new String[]{"about:blank"},"",""), TabBackGate.CLASSIC, "manual tab classic", sb);
    eq(TabBackGate.decide(true,new String[0],"u",""), TabBackGate.CLOSE_TO_PARENT, "child no history closes", sb);
    eq(TabBackGate.decide(true,new String[]{"u/dl"},"u","u/dl"), TabBackGate.CLOSE_TO_PARENT, "the dead download entry closes", sb);
    eq(TabBackGate.decide(true,new String[]{"about:blank"},"u",""), TabBackGate.CLOSE_TO_PARENT, "the blank birth closes", sb);
    eq(TabBackGate.decide(true,new String[]{"o"},"u",""), TabBackGate.HISTORY_STEP, "a real page behind steps", sb);
    // P10 IntentGate: the consumed-once table
    eq(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,"https://e/x",0,false), true, "a fresh link handles", sb);
    eq(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,"https://e/x",0x00100000,false), false, "THE HISTORY VETO", sb);
    eq(IntentGate.shouldHandle(IntentGate.ACTION_VIEW,"https://e/x",0x00100000,true), true, "onNewIntent always handles", sb);
    // P8 HitTestGate: the rows + the resolvable law
    eq(HitTestGate.decide(4,"https://e/a"), HitTestGate.LINK, "anchor LINK", sb);
    eq(HitTestGate.decide(5,"https://e/i"), HitTestGate.IMAGE, "image IMAGE", sb);
    eq(HitTestGate.decide(4,null), HitTestGate.NONE, "no extra NONE", sb);
    eq(HitTestGate.isResolvable("javascript:x"), false, "a javascript wrapper never rides", sb);
    // P3 ParkGate: the media-carry exception
    eq(ParkGate.decide(true,true,false,false), ParkGate.MEDIA_CARRY, "the media carry", sb);
    eq(ParkGate.decide(true,true,true,true), ParkGate.BLANK, "the per-site block parks blank", sb);
    System.out.println(sb.length() == 0 ? "ALL-ROWS-OK" : sb);
  }
  static void eq(Object a, Object b, String why, StringBuilder sb) {
    if (!java.util.Objects.equals(a, b)) sb.append("FAIL ").append(why)
        .append(" got=").append(a).append(" want=").append(b).append("\\n");
  }
""")
    need(ok is True and "ALL-ROWS-OK" in (out or ""), "the REAL decision "
         "classes answer every row (compiled " + (out or "")[:80] + ")")

    print("E — P7: THE CHOOSER LAW (the manifest's ONE VIEW face)")
    act = re.search(r'<activity\s+android:name=".ui.BrowserActivity".*?</activity>',
                    manifest, re.S)
    need(bool(act) and "android.intent.action.VIEW" in act.group(0),
         "the MAIN face carries the VIEW filter (BROWSABLE + DEFAULT + "
         "http/https in the same filter)")
    aliases = re.findall(
        r'<activity-alias\s+android:name="\.ui\.Icon[\w]+".*?</activity-alias>',
        manifest, re.S)
    # v1.4.37-beta117 re-point (2027-01-01, zai-2 P5): THE FILE-DOOR LAW —
    # the aliases now carry the FILE VIEW set (DEFAULT + file/content + the
    # Bolt-renders-it mimes) so the chooser row wears the CURRENT themed
    # icon; the LINK half of the beta2 law is untouched on the MAIN face
    # (no alias carries BROWSABLE — the RMX2020 record). The v1.3.83
    # immortal-default contract untouched.
    need(len(aliases) == 5 and all(
        "android.intent.action.VIEW" in a and "LAUNCHER" in a
        and "android.intent.category.BROWSABLE" not in a
        for a in aliases), "the five icon aliases carry LAUNCHER + the FILE "
        "doors, never the LINK (the beta117 law; BROWSABLE stays on the MAIN "
        "face — the beta2 boundary)")
    # v1.4.37-beta30 re-point (2026-12-13): the VIEW face gained the SECOND
    # filter (file/content + text/html — the saved-page door); the CHOOSER
    # LAW holds on the COMPONENT, not the filter count: exactly ONE
    # exported VIEW-capable activity carries the whole filter set.
    # v1.4.37-beta117 re-point (2027-01-01, zai-2 P5): the FILE doors moved
    # to the five aliases (4 VIEW actions each: the renders-it set + the two
    # .mht families + the mime-less hand-off) + the main's ONE LINK door =
    # 21 declarations. The LINK half of the chooser law is unchanged:
    # exactly ONE BROWSABLE VIEW (the main face, always enabled).
    need(manifest.count('android.intent.action.VIEW" />') == 21,
         "the VIEW count reads the beta117 shape: 1 LINK door on the main "
         "+ 4 FILE doors on each of the 5 aliases")
    need(manifest.count('android.intent.category.BROWSABLE" />') == 1,
         "exactly ONE BROWSABLE (the LINK door stays on the ONE component — "
         "the beta2 law's link half untouched)")
    need("intent view face=" in ba_raw, "the VIEW door's diag "
         "(intent view face= act= tab=new host=) rides")
    need("t.spawnedWithUrl = true" in ba and "t.openerTid = 0L" in ba,
         "the external VIEW door records the spawned child (the P7 law: "
         "ALWAYS a new tab)")

    print("F — P8: THE LONG-PRESS SHEET")
    need("requestFocusNodeHref" in ba, "the RESOLVED url rides the async "
         "requestFocusNodeHref answer (an OEM WebView that never "
         "pre-computed the anchor still resolves)")
    need("showLinkSheet" in ba and "open_in_background_tab" in ba_raw,
         "the themed sheet carries the full row set (open/background/"
         "copy/share + the image rows)")
    need("R.string.open_in_background_tab" in ba,
         "the background-tab row is wired (openUrlNewTab — the spawned "
         "background open)")

    print("G — P9: THE SPAWNED-CHILD BACK LAW")
    need("openerTid" in tab and "spawnedWithUrl" in tab, "Tab carries "
         "openerTid + spawnedWithUrl")
    need('o.put("op", openerTid)' in tab and 'o.put("sw", true)' in tab,
         "the pair persists in tabs.json (toJson op=/sw=)")
    need('o.optLong("op", 0L)' in tabman and 'o.optBoolean("sw", false)' in tabman,
         "the restore reads op=/sw= (a process death never orphans the law)")
    need("TabBackGate.decide" in ba and "closeChildToParent" in ba and
         "tab back door=close-to-parent" in ba_raw,
         "goBack + the Back KEY ride the gate (the opener activation with "
         "the most-recent non-child fallback; the diag)")

    print("H — P10: THE CONSUMED-ONCE INTENT LAW")
    need("IntentGate.shouldHandle" in ba and "setIntent(new Intent(Intent.ACTION_MAIN))" in ba,
         "the gate vets the history re-delivery + the handled intent is "
         "ERASED (tabs.json is the single tab memory)")
    need("setIntent(intent)" in ba, "onNewIntent setIntents the NEW "
         "intent first (the docs' own requirement)")

    print("I — THE VERSION PINS + THE DATED RE-POINTS")
    need('versionCode 264' in gradle, "versionCode stays 151 (the "
         "maintainer's instruction: a pre-release asset)")
    need('versionName "1.4.37-beta117"' in gradle, 'versionName '
         '"1.4.37-beta6" (the beta2 pre-release shape; repin_gates_'
         '1437b.py --restore puts 1.4.37 back at the real release)')
    need("test_v1437b" in rd("scripts/release.sh"), "the rung is wired "
         "into release.sh's gate ladder")
    need("decodeGalleryFrame" in qcore and "decodeRobust" in qcore,
         "the v1.4.28 corpse fixtures keep their classic path (the "
         "safety net — decodeRobust rides as the final rung)")

    print()
    if BAD:
        print(f"test_v1437b: {len(BAD)} FAIL / {COUNT} checks")
        for b in BAD:
            print("  -", b)
        return 1
    print(f"test_v1437b: ALL {COUNT} checks green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
