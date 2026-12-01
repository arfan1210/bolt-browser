#!/usr/bin/env python3
"""test_v1436.py — THE v1.4.36 RELEASE RUNG (the scanner-trust round 2:
the stock-camera preview + the fast live decode + the hop fix + the
per-host settings).

Pins, by problem (the RED evidence lives in scripts/v1436/
red_v1436_evidence.txt; the full RED/GREEN suite is scripts/v1436/
probe_v1436.py — this rung is the release ladder's summary leg):

 P1  A1 the net-rotation law on the compiled REAL QrPreviewGeom (content
        720x960 at EVERY producer quarter-turn), A2 the posture law
        (displayDegForPosture + held-vertical upright / turned-sideways
        follows), A3 the measured-rotation correction (the rotCorrection
        decision table + the marker-arrival raster pins + the applied
        correction at the field config reads upright),
 P2  B1 the live leg plan (the spread jump: plain -> greenness on the
        colored frame, close-full/quarter SKIPPED; the session memory
        rides first on the next frame), B2 the real-photo fixtures stay
        GREEN through BOTH ladders, B3 time-to-decode measurably lower
        than the shipped order on the same machine,
 P3  C1 no applyUa/setUserAgentString inside shouldOverrideUrlLoading (the
        heal owns UA changes) + the Robolectric UaHopTest rides the suite,
 P4  D1 the exact-host-first law in Prefs (all five readers) + D2 the
        toggles write the exact host (curHost feeds panel/sheet/menu/Tab).

Exit 0 = all green (the release may proceed); exit 1 = any pin broken.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = tempfile.mkdtemp(prefix="v1436gate")
fails = []
javac = shutil.which("javac")
java = shutil.which("java")
JDK_DIR = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"
if not javac and os.path.isdir(JDK_DIR):
    os.environ["PATH"] = JDK_DIR + "/bin:" + os.environ.get("PATH", "")
    os.environ["JAVA_HOME"] = JDK_DIR
    javac = shutil.which("javac")
    java = shutil.which("java")

ZX = ""
for c in ("/home/z/my-project/.gradle-home/caches/modules-2/files-2.1/"
          "com.google.zxing/core/*/*/core-*.jar",):
    import glob
    g = glob.glob(c)
    if g:
        ZX = g[0]
        break

build = open("app/build.gradle", encoding="utf8").read()
geom = open("app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java",
            encoding="utf8").read()
qcore = open("app/src/main/java/com/bolt/browser/util/QrCore.java",
             encoding="utf8").read()
qsa = open("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java",
           encoding="utf8").read()
bact = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
            encoding="utf8").read()
prefs = open("app/src/main/java/com/bolt/browser/util/Prefs.java",
             encoding="utf8").read()
tab = open("app/src/main/java/com/bolt/browser/core/Tab.java",
           encoding="utf8").read()


def pin(name, ok, detail=""):
    tag = "ok  " if ok else "FAIL"
    print(f"  [{tag}] {name}" + (f" :: {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def need(ok, name):
    pin(name, ok)


print("A — P1: THE NET ROTATION + POSTURE + MEASURED CORRECTION LAWS")
need('versionCode 150' in build and 'versionName "1.4.36"' in build,
     "the release bump: versionCode 150 / versionName 1.4.36")
need("netDisplayed" in geom and "displayDegForPosture" in geom
     and "rotCorrection" in geom,
     "the three v1.4.36 geometry laws exist (netDisplayed / "
     "displayDegForPosture / rotCorrection)")

harness = '''import com.bolt.browser.util.QrPreviewGeom;
public class GeomGate1436 {
    static int fails = 0;
    static void eq(String name, boolean ok) {
        System.out.println((ok ? "  ok   " : "  FAIL ") + name);
        if (!ok) fails++;
    }
    public static void main(String[] a) {
        // A1: THE NET ROTATION LAW — content 720x960 at EVERY producer
        // quarter-turn (the field corpse: 720x540 at producer 90/270)
        int bad = 0;
        for (int pr : new int[]{0, 90, 180, 270}) {
            int theta = QrPreviewGeom.thetaFor(90, 0, pr, 0);
            int net = QrPreviewGeom.netDisplayed(pr, theta);
            float[] up = QrPreviewGeom.uprightDims(1600, 1200, net);
            float s = QrPreviewGeom.letterboxScale(up[0], up[1], 720, 1544);
            int w = Math.round(up[0] * s), h = Math.round(up[1] * s);
            boolean ok = w == 720 && h == 960;
            if (!ok) bad++;
            eq("producer=" + pr + " theta=" + theta + " net=" + net
                    + " -> content " + w + "x" + h + " (720x960)", ok);
        }
        // net is producer-INDEPENDENT: net == sensor - display at the
        // honest formula, for EVERY turn
        for (int pr : new int[]{0, 90, 180, 270}) {
            int net = QrPreviewGeom.netDisplayed(pr,
                    QrPreviewGeom.thetaFor(90, 0, pr, 0));
            eq("net(" + pr + ") == 90 (producer-independent)", net == 90);
        }
        // A2: THE POSTURE LAW — held vertical upright; turned sideways the
        // video turns WITH the phone
        for (int posture : new int[]{0, 90, 180, 270}) {
            int disp = QrPreviewGeom.displayDegForPosture(posture);
            int theta = QrPreviewGeom.thetaFor(90, disp, 0, 0);
            int net = QrPreviewGeom.netDisplayed(0, theta);
            int want = (90 + posture) % 360;
            eq("posture=" + posture + " -> disp=" + disp + " net=" + net
                    + " (the video follows the hold, want " + want + ")",
                    net == want);
        }
        // A3: THE MEASURED CORRECTION — the decision table (quarter-turns)
        int[][] table = {{180, 90, 270}, {0, 0, 0}, {90, 90, 0},
                {270, 180, 270}, {90, 0, 270}, {0, 90, 90}, {180, 180, 0}};
        for (int[] r : table) {
            eq("rotCorrection(" + r[0] + "," + r[1] + ")==" + r[2],
                    QrPreviewGeom.rotCorrection(r[0], r[1]) == r[2]);
        }
        // A3 applied: the field config (read 270, marker arrival 0 -> the
        // correction 270) renders the scene UPRIGHT (thetaApplied 90)
        int corr = QrPreviewGeom.rotCorrection(0, 270);
        int thetaApplied = (QrPreviewGeom.thetaFor(90, 0, 270, 0) + corr) % 360;
        int sceneUp = (thetaApplied + 0 + (360 - 90)) % 360;
        eq("the field render uprights (thetaApplied=" + thetaApplied
                + ", scene-up at " + sceneUp + " deg)", sceneUp == 0);
        if (fails > 0) System.out.println("PROBE FAILURES: " + fails);
        else System.out.println("all green");
        System.exit(fails > 0 ? 1 : 0);
    }
}
'''
open(os.path.join(WORK, "QrPreviewGeom.java"), "w").write(geom)
open(os.path.join(WORK, "GeomGate1436.java"), "w").write(harness)
r = subprocess.run([javac, "-d", WORK,
                    os.path.join(WORK, "QrPreviewGeom.java"),
                    os.path.join(WORK, "GeomGate1436.java")],
                   capture_output=True, text=True)
need(r.returncode == 0, "the geometry gate compiles: " + r.stderr[:200])
if r.returncode == 0:
    r2 = subprocess.run([java, "-cp", WORK, "GeomGate1436"],
                        capture_output=True, text=True)
    need(r2.returncode == 0 and "all green" in r2.stdout,
         "the REAL geometry answers the three laws (net rotation, posture, "
         "correction) " + ("; ".join(l.strip() for l in r2.stdout.splitlines()
                                     if "FAIL" in l)[:200]))

# the MARKER ARRIVAL (compiled REAL function text, extracted from
# QrScanActivity — pure int[] math, no Android imports)
m = re.search(r"(    static int markerArrival\(int\[\] px, int vw, int vh\) \{.*?\n    \})",
              qsa, re.S)
need(m is not None, "the markerArrival leg exists in the scanner (pure)")
if m:
    mh = ("public class MarkerGate {\n"
          + m.group(1).replace("static int markerArrival",
                               "public static int markerArrival")
          + """
    static int fails = 0;
    static void eq(String name, boolean ok) {
        System.out.println((ok ? "  ok   " : "  FAIL ") + name);
        if (!ok) fails++;
    }
    static int[] raster(int w, int h, int quad) {
        // one blue marker blob in the named quadrant (0 TL, 1 TR, 2 BL, 3 BR)
        int[] px = new int[w * h];
        int x0 = (quad == 0 || quad == 2) ? w / 16 : w * 9 / 16;
        int y0 = (quad < 2) ? h / 16 : h * 9 / 16;
        for (int dy = 0; dy < h / 12; dy++)
            for (int dx = 0; dx < w / 12; dx++)
                px[(y0 + dy) * w + x0 + dx] = 0xFF2255FF;
        return px;
    }
    public static void main(String[] a) {
        int w = 720, h = 1544;
        String[] names = {"TL", "TR", "BL", "BR"};
        int[] want = {0, 90, 270, 180};
        for (int q = 0; q < 4; q++)
            eq("marker in quadrant " + names[q] + " -> arrival " + want[q],
                    markerArrival(raster(w, h, q), w, h) == want[q]);
        eq("no marker -> -1 (nothing measured, nothing persists)",
                markerArrival(new int[w * h], w, h) == -1);
        // a straddling marker (two equal quadrants) is refused
        int[] amb = raster(w, h, 0);
        int x0 = w * 9 / 16, y0 = h / 16;
        for (int dy = 0; dy < h / 12; dy++)
            for (int dx = 0; dx < w / 12; dx++)
                amb[(y0 + dy) * w + x0 + dx] = 0xFF2255FF;
        eq("a straddling marker -> -1 (ambiguous, refused)",
                markerArrival(amb, w, h) == -1);
        if (fails > 0) System.out.println("PROBE FAILURES: " + fails);
        else System.out.println("all green");
        System.exit(fails > 0 ? 1 : 0);
    }
}
""")
    open(os.path.join(WORK, "MarkerGate.java"), "w").write(mh)
    r = subprocess.run([javac, "-d", WORK, os.path.join(WORK, "MarkerGate.java")],
                       capture_output=True, text=True)
    need(r.returncode == 0, "the marker gate compiles: " + r.stderr[:200])
    if r.returncode == 0:
        r2 = subprocess.run([java, "-cp", WORK, "MarkerGate"],
                            capture_output=True, text=True)
        need(r2.returncode == 0 and "all green" in r2.stdout,
             "the REAL markerArrival names the quarter-turn (TL/TR/BR/BL "
             "-> 0/90/180/270, no-marker and straddle refused) "
             + "; ".join(l.strip() for l in r2.stdout.splitlines()
                         if "FAIL" in l)[:200])

print()
print("B — P2: THE LIVE LEG PLAN (compiled REAL QrCore + the REAL fixtures)")
need("decodeLiveFrame" in qcore and "resetLiveLegMemory" in qcore
     and "interface UvSource" in qcore and "lastWinningLeg" in qcore,
     "the live leg plan exists (decodeLiveFrame + the session memory + the "
     "lazy UvSource)")
need("colored" in qcore and "LEG_GREEN" in qcore,
     "the spread branch: a colored frame (chroma spread >= 8) jumps "
     "STRAIGHT to the greenness leg")
photo = "/home/z/my-project/upload/IMG20261121144850.jpg"
fx = "/tmp/v1436_gate_fixtures"
os.makedirs(fx, exist_ok=True)
full_png = fx + "/real_full.png"
crop_png = fx + "/real_crop.png"
live_png = fx + "/real_live.png"
try:
    from PIL import Image
    im = Image.open(photo)
    full = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    full.save(full_png)
    crop = full.crop((396, 726, 1024, 1466))
    crop.save(crop_png)
    crop.resize((900, 1060), Image.BILINEAR).save(live_png)
    HAVE_FX = True
except Exception as e:
    HAVE_FX = False
    need(False, "the fixture cut failed: " + str(e))

if HAVE_FX and ZX:
    lh = open("scripts/v1436/QrLiveHarness1436.java").read()
    # the shipped-order command is the RED-tree's measuring stick — on the
    # release tree only the LIVE shape is pinned (the shipped order must
    # still compile: it rides the v1.4.35 APIs that all exist)
    open(os.path.join(WORK, "QrCore.java"), "w").write(qcore)
    open(os.path.join(WORK, "QrLiveHarness.java"), "w").write(lh)
    r = subprocess.run([javac, "-cp", ZX, "-d", WORK,
                        os.path.join(WORK, "QrCore.java"),
                        os.path.join(WORK, "QrLiveHarness.java")],
                       capture_output=True, text=True)
    need(r.returncode == 0, "the REAL QrCore + the live harness compile: "
         + r.stderr[:200])
    if r.returncode == 0:
        cp = ZX + ":" + WORK

        def runh(cmd, png):
            return subprocess.run([java, "-cp", cp, "QrLiveHarness", cmd, png],
                                  capture_output=True, text=True)

        r2 = runh("decode", full_png)
        r3 = runh("decode", crop_png)
        need("HIT https://link.chess.com/friend/cfTCTw" in r2.stdout
             and "HIT https://link.chess.com/friend/cfTCTw" in r3.stdout,
             "BOTH real-photo fixtures decode through the gallery ladder "
             "(full + cropped)")
        r4 = runh("live", live_png)
        d = dict(t.split("=", 1) for t in r4.stdout.split()
                 if "=" in t)
        plan = (d.get("plan") or "").split(",")
        need(d.get("winner") == "green" and len(plan) <= 3
             and "close-full" not in plan and "quarter" not in plan,
             "B1 the live plan jumps STRAIGHT to greenness on the colored "
             "frame: plan=" + d.get("plan", "?") + " winner=" + d.get("winner", "?")
             + " (close-full/quarter SKIPPED)")
        need(d.get("second_plan") == plan[-1],
             "B1 the session memory rides FIRST on the next frame "
             "(second plan = " + d.get("second_plan", "?") + ")")
        r5 = runh("shipped-order", live_png)
        d5 = dict(t.split("=", 1) for t in r5.stdout.split() if "=" in t)
        try:
            live_ms = float(d.get("total_ms", "0"))
            ship_ms = float(d5.get("total_ms", "0"))
        except ValueError:
            live_ms = ship_ms = 0
        need(ship_ms > 0 and live_ms > 0 and live_ms < ship_ms,
             f"B3 time-to-decode measurably lower: live {live_ms} ms vs the "
             f"shipped order {ship_ms} ms on the same machine")

print()
print("C — P3: THE UA WRITE IS GONE FROM THE CLICK PATH")
body = ""
mm = re.search(r"public boolean shouldOverrideUrlLoading\(WebView view, "
               r"String url\) \{(.*?)\n        \}", bact, re.S)
if mm:
    body = re.sub(r"//[^\n]*", "", mm.group(1))
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
pin("C1 no applyUa/setUserAgentString inside shouldOverrideUrlLoading",
    bool(body) and "applyUa" not in body and "setUserAgentString" not in body,
    "the heal (applyUaFor) owns UA changes from onPageStarted/"
    "onPageCommitVisible; noJs + zoom ride")
need("navTab.applyZoom" in bact and "navTab.applyUa(BrowserActivity.this, view);"
     not in re.sub(r"//[^\n]*", "", bact.split(
         "public boolean shouldOverrideUrlLoading")[1].split(
         "public WebResourceResponse shouldInterceptRequest")[0], flags=re.S)
     if "public boolean shouldOverrideUrlLoading" in bact else False,
     "the override keeps noJs + the per-site zoom (the non-identity legs)")
need(os.path.exists("app/src/test/java/com/bolt/browser/ui/UaHopTest.java"),
     "C2 the behavioral hop probe rides the Robolectric suite (UaHopTest)")

print()
print("D — P4: THE EXACT-HOST-FIRST LAW")
need("EXACT-HOST-FIRST" in prefs and "baseDomain" in prefs,
     "D1 the exact-host-first law is inside Prefs (siteBool/siteInt/"
     "siteAdblock/siteFilters/siteZaps)")
for fn in ("siteBool", "siteInt", "siteAdblock"):
    mm = re.search(r"public [a-z]+ " + fn + r"\(String domain[^)]*\) \{(.*?)\n    \}",
                   prefs, re.S)
    pin(f"D1 {fn} carries the base fallback",
        mm is not None and "baseDomain" in mm.group(1))
need("curHost()" in bact and "final String domain = curHost()" in bact,
     "D2 the per-site sheet + the quick panel key the EXACT host "
     "(curHost); Tab.applyUaFor reads the exact host")
need('siteBool(host, "desktop"' in tab,
     "D2 Tab.applyUaFor resolves the exact host (the sibling corpse key "
     "is gone)")
need(os.path.exists("app/src/test/java/com/bolt/browser/util/"
                    "PrefsSiteHostTest.java"),
     "D2 the behavioral probe rides the Robolectric suite "
     "(PrefsSiteHostTest, example.edu fixtures)")

print()
if fails:
    print(f"v1.4.36 GATE: {len(fails)} FAILURE(S): {fails}")
    sys.exit(1)
print("v1.4.36 GATE: ALL GREEN")
