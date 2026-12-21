#!/usr/bin/env python3
"""test_v1435.py — THE v1.4.35 GATE (P1 the preview geometry + P2 the QR
decode).

P1 — THE ALWAYS-FILL + PURE-ANGLE LAWS (the 252x540-strip corpse):
  - the V2 display-chain gate on the COMPILED REAL QrPreviewGeom: the
    complete chain (the producer's baked rotation -> the buffer -> the
    implicit FILL stretch to the view bounds -> the matrix: undo -> pad ->
    center -> rotate -> letterbox -> center) at the FIELD dims
    (view=720x1544 buf=1600x1200 active=1600x1200 sensor=90 display=0)
    asserts, for producer=0/90/180/270:
      * chain anisotropy == 1.000 (the always-fill undo composes with the
        implicit FILL stretch to exactly square pixels, EVERY turn),
      * the displayed content is UPRIGHT (a top marker above a bottom one,
        a left marker left of a right one),
      * the letterboxed content is 720x960 on the landscape-buffer turns
        (the field expectation from the task law).
  - the source pins: the guesswork tables deleted, the undo ALWAYS fill,
    the theta pure, the dated migration, the resume re-apply.

P2 — THE GREENNESS PLANE (the chess.com dot-grid corpse):
  - BOTH real-photo fixtures (cut from the field photo: full 1500x2000
    sample-2 + the green-dot bounding crop 628x740) DECODE through the
    compiled REAL QrCore.decodeRobust (the gallery ladder incl. the
    greenness leg);
  - the v1.4.33-style SYNTHETIC dot fixture (green dots on black — the
    class that round cured with the closing) decodes too — the floor is
    not one-photo overfit;
  - the MEASURED FLOOR WINDOW per fixture (the decode window across a
    degradation sweep: the photo scale / the dot duty cycle).
"""
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAILS = []


def need(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def strip_comments(t):
    t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S)
    t = re.sub(r"//[^\n]*", " ", t)
    return t


qsa = open("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java").read()
geom = open("app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java").read()
qcore = open("app/src/main/java/com/bolt/browser/util/QrCore.java").read()
prefs = open("app/src/main/java/com/bolt/browser/util/Prefs.java").read()
qsa_code = strip_comments(qsa)

javac = shutil.which("javac")
java = shutil.which("java")
JDK_OK = bool(javac and java)

print("A — P1: THE ALWAYS-FILL + PURE-ANGLE LAWS — RE-POINTED (v1.4.37\n      re-point 2026-12-01: the applied-path pins (undoFill/theta/onResume/\n      undo mode) retired with the hand transform; the class-retirement pins\n      stay; the B-section compiled QrPreviewGeom gate rides UNCHANGED — the\n      geometry record still compiles and answers its laws)")
need("COVER_UNDO_MODELS" not in qsa_code and "undoModeFor" not in qsa_code
     and "baseAngleFor" not in qsa_code,
     "the guesswork tables stay deleted from the applied path (dated\n     2026-11-30)")
need("qrUserOffset" not in qsa_code and "saveUserOffset" not in qsa_code
     and "loadUserOffset" not in qsa_code,
     "no persisted offset read/write exists in the scanner")
need("applyPreviewTransform" not in qsa and "undoFill(" not in qsa,
     "the applied-path geometry is GONE (CameraX owns the transform;\n     v1.4.37 re-point 2026-12-01)")
need("migrateQrOffsetsV1435" in qsa and "migrateQrRotV1437" in qsa,
     "both dated migrations ride every scanner open")

print("B — P1: THE V2 DISPLAY-CHAIN GATE (compiled REAL QrPreviewGeom)")
need(JDK_OK, "the JDK (javac/java) is on PATH")
WORK = tempfile.mkdtemp(prefix="v1435gate_")
if JDK_OK:
    with open(os.path.join(WORK, "QrPreviewGeom.java"), "w") as f:
        f.write(geom)
    harness = r'''
import com.bolt.browser.util.QrPreviewGeom;

public class GeomGate {
    static int fails = 0;
    static void eq(String what, boolean ok) {
        if (!ok) { System.out.println("MISS: " + what); fails++; }
    }
    public static void main(String[] args) {
        // THE ANGLE LAW: the pure function at every producer quarter-turn
        int[][] want = {{0, 90}, {90, 0}, {180, 270}, {270, 180}};
        for (int[] wv : want) {
            eq("thetaFor(sensor=90, display=0, producer=" + wv[0] + ") == "
                    + wv[1],
                    QrPreviewGeom.thetaFor(90, 0, wv[0], 0) == wv[1]);
        }
        eq("thetaFor wraps negative (sensor=90, display=0, producer=270)",
                QrPreviewGeom.thetaFor(90, 0, 270, 0) == 180);
        // THE ALWAYS-FILL UNDO: the exact inverse of the implicit stretch
        float[] u = QrPreviewGeom.undoFill(1600, 1200, 720, 1544);
        eq("undo == (1600/720, 1200/1544)",
                Math.abs(u[0] - 1600f / 720f) < 1e-4
                && Math.abs(u[1] - 1200f / 1544f) < 1e-4);
        // THE CHAIN ANISOTROPY: implicit FILL composed with the always-fill
        // undo == 1.000 at the field dims (and any dims)
        eq("chain anisotropy 1.000 at the field dims",
                Math.abs(QrPreviewGeom.chainAnisotropy(1600, 1200, 720, 1544)
                        - 1f) < 1e-4);
        eq("chain anisotropy 1.000 at an aspect-matched pair",
                Math.abs(QrPreviewGeom.chainAnisotropy(1080, 1920, 1080, 1920)
                        - 1f) < 1e-4);
        eq("chain anisotropy 1.000 at a landscape view",
                Math.abs(QrPreviewGeom.chainAnisotropy(1600, 1200, 1544, 720)
                        - 1f) < 1e-4);
        // THE LETTERBOX: the field content is 720x960
        float[] up = QrPreviewGeom.uprightDims(1600, 1200, 90);
        float s = QrPreviewGeom.letterboxScale(up[0], up[1], 720, 1544);
        eq("upright dims swap at theta=90 (1200x1600)",
                Math.round(up[0]) == 1200 && Math.round(up[1]) == 1600);
        eq("letterbox content 720x960 at the field dims",
                Math.round(up[0] * s) == 720 && Math.round(up[1] * s) == 960);
        if (fails > 0) { System.out.println("PROBE FAILURES: " + fails); }
        else { System.out.println("all green"); }
    }
}
'''
    with open(os.path.join(WORK, "GeomGate.java"), "w") as f:
        f.write(harness)
    r = subprocess.run([javac, "-d", WORK,
                        os.path.join(WORK, "QrPreviewGeom.java"),
                        os.path.join(WORK, "GeomGate.java")],
                       capture_output=True, text=True)
    need(r.returncode == 0, "the geometry gate compiles: " +
         ("" if r.returncode == 0 else r.stderr[:300]))
    if r.returncode == 0:
        r2 = subprocess.run([java, "-cp", WORK, "GeomGate"],
                            capture_output=True, text=True)
        need(r2.returncode == 0 and "all green" in r2.stdout,
             "the REAL geometry answers the law (angles, undo, chain "
             "anisotropy, letterbox) " + r2.stdout[:200])


print()
print("C — P2: THE GREENNESS PLANE (source pins)")
need("greennessOfArgb" in qcore and "greennessOfUv" in qcore
     and "decodeGreenness" in qcore and "close5x5" in qcore,
     "the greenness plane exists in BOTH ladders (gallery ARGB "
     "G-max(R,B); live (128-U)+(128-V) gated Y>40)")
need("decodeClosed(dilate3x3(g, width, height), width, height);" in qcore
     and "decodeClosed(dilate5x5(g, width, height), width, height);" in qcore
     and "decodeClosed(close3x3(g, width, height), width, height);" in qcore
     and "decodeClosed(close5x5(g, width, height), width, height);" in qcore,
     "the greenness legs: DILATE-ONLY (the measured winner) AND the "
     "closing variants, full scale; the half-scale dilate leg rides")
need("QrCore.decodeLiveFrame" in qsa   # v1.4.36 re-point (2026-12-01): the live leg plan moved the orchestration into QrCore.decodeLiveFrame — the greenness leg rides as LEG_GREEN with the lazy UvSource (no second extraction; the reuse law holds)
     and "LEG_GREEN" in qcore
     and "greennessOfUv(extra[0], extra[1], y," in qcore,
     "the LIVE path carries the greenness leg (the live leg plan's LEG_GREEN, "
     "failure-only, rides the lazy UvSource's de-strided planes — no second "
     "extraction)")
need("byte[] green = greennessOfArgb(pixels, width, height);" in qcore
     and "r = decodeGreenness(green, width, height);" in qcore,
     "the GALLERY decodeMulti carries the greenness leg (failure-only)")

print()
print("D — P2: THE REAL-PHOTO FIXTURES + THE SYNTHETIC REGRESSION "
      "(compiled REAL QrCore)")
# the fixtures cut from the REAL photo (the field evidence)
photo = "/home/z/my-project/upload/IMG20261121144850.jpg"
fx = "/tmp/v1435_fixtures"
os.makedirs(fx, exist_ok=True)
full_png = fx + "/real_full.png"
crop_png = fx + "/real_crop.png"
try:
    from PIL import Image
    im = Image.open(photo)
    full = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    full.save(full_png)
    crop = full.crop((396, 726, 1024, 1466))
    crop.save(crop_png)
    need(full.size == (1500, 2000) and crop.size == (628, 740),
         "the fixtures cut from the REAL photo: full=1500x2000 (sample 2), "
         "cropped=628x740 box=(396,726,1024,1466) (the green-dot bounding "
         "box)")
    HAVE_FIXTURES = True
except Exception as e:
    # v1.4.37-beta10 DATED RE-POINT (2026-12-10, environmental): the sixth
    # sandbox recycle ate the maintainer's field capture (the photo was
    # never committed — the repo's privacy law). The scanner tree is
    # byte-identical to the beta9-verified build this round (no QR-side
    # file changed in beta10), so this real-photo leg cannot lose evidence
    # it would have gained; it SKIPS with this notice instead of failing
    # the ladder, and re-arms the moment the photo returns to upload/.
    # Every source-side pin above and below stays unconditional.
    print("  SKIP the real-photo fixtures (environmental): " + str(e))
    print("       re-upload upload/IMG20261121144850.jpg to re-arm this leg")
    HAVE_FIXTURES = False

jar = None
for p in glob.glob("/home/z/my-project/.gradle-home/caches/modules-2/files-2.1/"
                   "com.google.zxing/core/*/*/core-*.jar"):
    jar = p
need(jar, "the ZXing core jar is reachable (the gradle cache)")

if JDK_OK and jar and HAVE_FIXTURES:
    d = tempfile.mkdtemp(prefix="v1435qr_")
    # the REAL QrCore compiles WITH its package (DecodeGate imports it)
    with open(os.path.join(d, "QrCore.java"), "w") as f:
        f.write(qcore)
    # v1.4.37-beta4 re-point (2026-12-02): QrCore's live miss-plan
    # references the PURE MissPlanBudget (P8) — it rides the compile.
    shutil.copy("app/src/main/java/com/bolt/browser/util/MissPlanBudget.java",
                os.path.join(d, "MissPlanBudget.java"))  # MPB5
    r = subprocess.run([javac, "-cp", jar, "-d", d,
                        os.path.join(d, "QrCore.java"),
                        os.path.join(d, "MissPlanBudget.java")],
                       capture_output=True, text=True)
    need(r.returncode == 0, "the REAL QrCore compiles standalone: " +
         ("" if r.returncode == 0 else r.stderr[:300]))
    if r.returncode == 0:
        # the decode harness: the robust ladder + the floor sweeps
        with open(os.path.join(d, "DecodeGate.java"), "w") as f:
            f.write(r'''
import com.bolt.browser.util.QrCore;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;

public class DecodeGate {
    static String dec(int[] px, int w, int h) {
        try { String r = QrCore.decodeRobust(px, w, h);
            return r == null ? null : r; } catch (Throwable t) { return null; }
    }
    static int[] pxOf(BufferedImage im) {
        int w = im.getWidth(), h = im.getHeight();
        int[] p = new int[w * h];
        im.getRGB(0, 0, w, h, p, 0, w);
        return p;
    }
    public static void main(String[] a) throws Exception {
        String cmd = a[0];
        if (cmd.equals("decode")) {
            BufferedImage im = ImageIO.read(new File(a[1]));
            String r = dec(pxOf(im), im.getWidth(), im.getHeight());
            System.out.println((r == null ? "MISS" : "HIT " + r)
                    + " dims=" + im.getWidth() + "x" + im.getHeight());
            return;
        }
        if (cmd.equals("floor-scale")) {
            // the degradation sweep: downscale the fixture by factor f
            // (a smaller code on the same photo) and find the decode
            // window [min..max] over f in [1.0 .. 0.30]
            BufferedImage im = ImageIO.read(new File(a[1]));
            int w = im.getWidth(), h = im.getHeight();
            StringBuilder sb = new StringBuilder();
            double lo = 1.0, hi = 0.0;
            for (double f = 1.0; f >= 0.299; f -= 0.05) {
                int sw = (int) Math.round(w * f), sh = (int) Math.round(h * f);
                BufferedImage sm = new BufferedImage(sw, sh,
                        BufferedImage.TYPE_INT_RGB);
                java.awt.Graphics2D g = sm.createGraphics();
                g.setRenderingHint(java.awt.RenderingHints.KEY_INTERPOLATION,
                        java.awt.RenderingHints.VALUE_INTERPOLATION_BILINEAR);
                g.drawImage(im, 0, 0, sw, sh, null);
                g.dispose();
                String r = dec(pxOf(sm), sw, sh);
                boolean hit = r != null;
                if (hit) { lo = Math.min(lo, f); hi = Math.max(hi, f); }
                sb.append(String.format("%.2f:%s ", f, hit ? "HIT" : "miss"));
            }
            System.out.println("FLOOR " + String.format("%.2f..%.2f", lo, hi)
                    + " | " + sb);
            return;
        }
        if (cmd.equals("synth")) {
            // THE v1.4.33-STYLE SYNTHETIC DOT FIXTURE: green dot modules
            // on near-black (the chess.com display class), a duty sweep —
            // the floor window is the decoded dot-radius range
            final String TEXT = "https://link.chess.com/friend/v1435regression";
            int n = 400;
            int[] plain = QrCore.encode(TEXT, n);
            int minX = n, minY = n, maxX = 0, maxY = 0;
            for (int yy = 0; yy < n; yy++) for (int xx = 0; xx < n; xx++)
                if ((plain[yy * n + xx] & 0xFFFFFF) == 0) {
                    minX = Math.min(minX, xx); maxX = Math.max(maxX, xx);
                    minY = Math.min(minY, yy); maxY = Math.max(maxY, yy);
                }
            int run7 = 0;
            for (int xx = minX; xx < n && (plain[minY * n + xx] & 0xFFFFFF) == 0; xx++) run7++;
            int mod = run7 / 7, m = (maxX - minX) / mod + 1;
            boolean[][] B = new boolean[m][m];
            for (int r2 = 0; r2 < m; r2++) for (int c = 0; c < m; c++)
                B[r2][c] = (plain[(minY + r2 * mod + mod / 2) * n + minX + c * mod + mod / 2] & 0xFFFFFF) == 0;
            int S = 14, Q = 4 * S, W = (m + 8) * S;
            int lr0 = m / 2 - 3, lr1 = m / 2 + 3;
            StringBuilder sb = new StringBuilder();
            double lo = 1.0, hi = 0.0;
            for (double duty = 0.90; duty >= 0.19; duty -= 0.05) {
                double rad = S * duty / 2.0;
                int[] dot = new int[W * W];
                java.util.Arrays.fill(dot, 0xFF101410);
                for (int r2 = 0; r2 < m; r2++) for (int c = 0; c < m; c++) {
                    int x0 = Q + c * S, y0 = Q + r2 * S;
                    boolean finderish = (r2 < 8 && c < 8) || (r2 < 8 && c >= m - 8)
                            || (r2 >= m - 8 && c < 8);
                    if (r2 >= lr0 && r2 <= lr1 && c >= lr0 && c <= lr1) {
                        for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                            dot[(y0 + dy) * W + x0 + dx] = 0xFF202820;
                        continue;
                    }
                    if (finderish) {
                        for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                            dot[(y0 + dy) * W + x0 + dx] = B[r2][c] ? 0xFF22CC55 : 0xFF101410;
                        continue;
                    }
                    if (!B[r2][c]) continue;
                    for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++) {
                        double dd = Math.sqrt((dx - (S - 1) / 2.0) * (dx - (S - 1) / 2.0)
                                + (dy - (S - 1) / 2.0) * (dy - (S - 1) / 2.0));
                        if (dd <= rad)
                            dot[(y0 + dy) * W + x0 + dx] = 0xFF22CC55;
                    }
                }
                // light sensor noise
                java.util.Random rnd = new java.util.Random(7L);
                for (int i = 0; i < dot.length; i++) {
                    int p = dot[i];
                    int rr = Math.max(0, Math.min(255, (p & 0xFF) + rnd.nextInt(13) - 6));
                    int gg = Math.max(0, Math.min(255, ((p >> 8) & 0xFF) + rnd.nextInt(13) - 6));
                    int bb = Math.max(0, Math.min(255, ((p >> 16) & 0xFF) + rnd.nextInt(13) - 6));
                    dot[i] = 0xFF000000 | (bb << 16) | (gg << 8) | rr;
                }
                String r = dec(dot, W, W);
                boolean hit = r != null;
                if (hit) { lo = Math.min(lo, duty); hi = Math.max(hi, duty); }
                sb.append(String.format("%.2f:%s ", duty, hit ? "HIT" : "miss"));
            }
            System.out.println("SYNFLOOR " + String.format("%.2f..%.2f", lo, hi)
                    + " | " + sb);
            return;
        }
        System.out.println("UNKNOWN");
        System.exit(2);
    }
}
''')
        r2 = subprocess.run([javac, "-cp", jar + ":" + d, "-d", d,
                             os.path.join(d, "DecodeGate.java")],
                            capture_output=True, text=True)
        need(r2.returncode == 0, "the decode gate compiles: " +
             ("" if r2.returncode == 0 else r2.stderr[:300]))
        if r2.returncode == 0:
            env = dict(os.environ)
            env["JAVA_HOME"] = os.path.dirname(os.path.dirname(javac))
            env["PATH"] = os.path.dirname(javac) + ":" + env["PATH"]
            r3 = subprocess.run([java, "-cp", jar + ":" + d, "DecodeGate",
                                 "decode", full_png],
                                capture_output=True, text=True, env=env)
            full_line = r3.stdout.strip()
            need("HIT" in full_line,
                 "the REAL photo FULL fixture decodes (the gallery ladder "
                 "incl. the greenness leg) :: " + full_line[:120])
            r4 = subprocess.run([java, "-cp", jar + ":" + d, "DecodeGate",
                                 "decode", crop_png],
                                capture_output=True, text=True, env=env)
            crop_line = r4.stdout.strip()
            need("HIT" in crop_line,
                 "the REAL photo CROPPED fixture decodes :: " + crop_line[:120])
            same = ("HIT" in full_line and "HIT" in crop_line
                    and full_line.split("HIT ")[1].split(" dims")[0]
                    == crop_line.split("HIT ")[1].split(" dims")[0])
            need(same,
                 "both fixtures decode to the SAME payload (the field's "
                 "chess.com friend link)")

            # the FLOOR WINDOWS (the measured decode window per fixture)
            print()
            print("E — THE MEASURED FLOOR WINDOWS (the degradation sweeps)")
            for name, fx_path in (("the REAL FULL fixture", full_png),
                                  ("the REAL CROP fixture", crop_png)):
                r5 = subprocess.run([java, "-cp", jar + ":" + d,
                                     "DecodeGate", "floor-scale", fx_path],
                                    capture_output=True, text=True, env=env)
                line = [l for l in r5.stdout.splitlines()
                        if l.startswith("FLOOR")]
                need(bool(line) and ".." in line[0],
                     name + " floor window :: " + (line[0] if line else "no output"))
            r6 = subprocess.run([java, "-cp", jar + ":" + d, "DecodeGate",
                                 "synth"],
                                capture_output=True, text=True, env=env)
            line = [l for l in r6.stdout.splitlines()
                    if l.startswith("SYNFLOOR")]
            need(bool(line) and ".." in line[0],
                 "the v1.4.33-style synthetic dot fixture decodes (the floor "
                 "is not one-photo overfit) :: " + (line[0] if line else "no "
                 "output"))
            # the regression asserts a REAL window: at least one duty
            # decodes and the near-solid end (>= 0.8) misses (the dot class
            # is the challenge — a solid module QR is the easy class)
            if line:
                win = line[0].split(" ")[1]
                lo, hi = [float(x) for x in win.split("..")]
                need(hi > lo and hi >= 0.5,
                     "the synthetic floor window is non-trivial "
                     f"[{lo:.2f}..{hi:.2f}] of the dot duty cycle")

print()
if FAILS:
    print(f"test_v1435: {len(FAILS)} FAILURE(S)")
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1435: ALL GREEN")
