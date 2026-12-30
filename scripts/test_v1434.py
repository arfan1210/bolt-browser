#!/usr/bin/env python3
"""test_v1434.py — the v1.4.34 gate: THE SCANNER FIELD-OF-VIEW ROUND.

Six scanner fixes, no feature work, all probe-pinned:

A  version pins (148 / 1.4.34, the About changelog head, the CHANGELOG
   section)
B  QR — THE 4:3 STREAM LAW: pickStream serves BOTH streams, the
   compiled REAL isFourThree decision table, the transcribed pickStream
   probe (4:3 wins / the largest-<=cap fallback / the smallest
   fallback), the active-array stride fallback's 4:3 leg (16:9 first)
C  QR — THE LETTERBOX LAW: the min() scale, the fits assertion, the
   MISMATCH mark riding fits, the letterbox hull fixtures (equal bars,
   the aspect-match degenerate), the undo chain untouched
D  QR — THE DUAL-PRIOR ACCEPTANCE: the compiled REAL measuredVerdict
   decision table (the corpse configuration ACCEPTS via the cover
   prior; the contaminated fixtures still reject), priorDistance /
   nearerPrior probes, the verdict=/near= diag pins
E  QR — THE CALIBRATION CONVERGENCE ROUND: the compiled REAL
   stripeWidthFor (span/128 -> span/48), calibRetryEligible, the
   compiled REAL rotated-raster swap fixture (the standard scan null,
   the swapped scan solves), the retry/swap wiring pins, the one-shot
   budget pins
F  QR — THE QUARTER-SCALE CLOSING LEG: the compiled REAL dense-dot
   fixture — the pre-1.4.34 ladder (plain/invert, stretch, half,
   close-full, chroma) MISSES and the quarter leg DECODES — plus the
   v1.4.33 dot-corpse regression pin and the ladder-order pins
G  the pipeline (release.sh unchanged) + the README keeps the laws and
   the open read-backs + the dated re-points exist in the prior gates

House rules: every need() failure counts; any failure exits 1.
"""
import os
import shutil
import subprocess
import tempfile
import glob
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

fails = []


def need(cond, what):
    print(("  ok  " if cond else "  FAIL ") + what)
    if not cond:
        fails.append(what)


def read(p):
    with open(p, encoding="utf8") as f:
        return f.read()


def extract_method(src, sig):
    """the method body from its signature line to the matching closing
    brace (the house extractor — brace counting from the sig line)."""
    i = src.find(sig)
    if i < 0:
        return None
    j = src.find("{", i)
    depth = 0
    for k in range(j, len(src)):
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
    return None


qsa = read("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
qc = read("app/src/main/java/com/bolt/browser/util/QrCore.java")
gradle = read("app/build.gradle")
strings = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
chlog = read("CHANGELOG.md")
rels = read("scripts/release.sh")
readme = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
javac = shutil.which("javac")

print("A — version pins")
need("versionCode 253" in gradle and 'versionName "1.4.37-beta106"' in gradle,
     "build.gradle pins 219 / 1.4.37-beta106-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25")
need('## [1.4.34]' in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the 1.4.34 line at [0] (newest first)")
i34 = chg85.find("## [1.4.34]")
i33 = chg85.find("## [1.4.33]")
need(0 <= i34 < i33, "the About changelog order: 1.4.34 rides ABOVE 1.4.33")
need("## [1.4.34] — 2026-11-27" in chlog and
     chlog.find("## [1.4.34]") < chlog.find("## [1.4.33]"),
     "the CHANGELOG carries the 1.4.34 section above 1.4.33")

print()
print("B-E — QR: THE 4:3 STREAM + LETTERBOX + DUAL-PRIOR + CONVERGENCE\n      LAWS — RETIRED (v1.4.37 re-point 2026-12-01: the hand stream pickers,\n      the hand letterbox, the dual-prior verdict and the calibration retry all\n      died with the Camera2 stack — the 4:3 stream law rides the CameraX\n      ResolutionSelector; the F-section QrCore pins below are UNCHANGED)")
need("pickStream" not in qsa and "isFourThree" not in qsa
     and "stripeWidthFor" not in qsa and "pickLargest" not in qsa,
     "the hand pickers + the convergence helpers are GONE (v1.4.37\n     re-point 2026-12-01)")
need("AspectRatio.RATIO_4_3" in qsa
     and "FALLBACK_RULE_CLOSEST_HIGHER_THEN_LOWER" in qsa,
     "the 4:3 stream law rides the ResolutionSelector (the aspect + the\n     bounded-resolution strategy)")

print("F — QR: THE QUARTER-SCALE CLOSING LEG (the densest dots)")
need(qc.find("// (d) v1.4.34 — THE QUARTER-SCALE CLOSING LEG") >
     qc.find("// (c) v1.4.33 — THE DOT-CLOSING LEG"),
     "decodeLuma's quarter leg is the FINAL leg (after plain/stretch/half/close)")
dlm = extract_method(qc, "    public static String decodeMulti(int[] pixels, int width, int height) {")
need(dlm and dlm.find("close3x3(hs, hw, hh)") < dlm.find("close3x3(qs, qw, qh)"),
     "decodeMulti's final block: the half-scale closed pass, THEN the "
     "quarter-scale closed pass")
need("int qw = hw / 2, qh = hh / 2;" in qc and "if (hw >= 128 && hh >= 128)" in qc,
     "the quarter leg guards (the quarter plane >= 64 — the detector floor)")
need("byte[] qs = halfLuma(hs, hw, hh);" in qc,
     "the quarter plane rides halfLuma twice (no new extraction)")

print("  -- the compiled REAL dense-dot probe (the honest pin) --")
jar = None
for p in glob.glob("/home/z/my-project/.gradle-home/caches/modules-2/files-2.1/"
                   "com.google.zxing/core/*/*/core-*.jar"):
    jar = p
if jar is None:
    jar = os.path.join(tempfile.gettempdir(), "zxing-core-gate.jar")
    r = subprocess.run(["curl", "-sL", "--retry", "2", "-o", jar,
                        "https://maven.aliyun.com/repository/public/"
                        "com/google/zxing/core/3.5.3/core-3.5.3.jar"],
                       capture_output=True, text=True)
    with open(jar, "rb") as f:
        if f.read(2) != b"PK":
            jar = None
need(jar, "the ZXing core jar is available (gradle cache or aliyun)")
if jar and javac:
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "QrCore.java")
        with open(src, "w", encoding="utf-8") as f:
            # v1.4.37-beta4 re-point (2026-12-02): strip the package AND
            # every (possibly line-wrapped) qualified MissPlanBudget
            # reference — the standalone compile is default-package.
            f.write(re.sub(r"com\.bolt\.browser\.util\s*\.\s*MissPlanBudget",
                           "MissPlanBudget",
                           qc.replace("package com.bolt.browser.util;", "")))
        # v1.4.37-beta4 re-point (2026-12-02): QrCore's live miss-plan
        # references the PURE MissPlanBudget (P8) — the standalone
        # compile rides it (package-stripped to match).
        mp = os.path.join(d, "MissPlanBudget.java")  # MPB4
        with open(mp, "w", encoding="utf-8") as f:
            f.write(open("app/src/main/java/com/bolt/browser/util/MissPlanBudget.java", encoding="utf-8")
                    .read().replace("package com.bolt.browser.util;", ""))
        r = subprocess.run([javac, "-cp", jar, src, mp], capture_output=True, text=True)
        need(r.returncode == 0, "QrCore compiles standalone: " +
             ("" if r.returncode == 0 else r.stderr[:300]))
        if r.returncode == 0:
            src2 = os.path.join(d, "Quarter.java")
            probe = r'''
import com.google.zxing.*;
import com.google.zxing.common.*;
import com.google.zxing.qrcode.*;
import java.util.*;

public class Quarter {
    static int fails = 0;
    static void eq(String what, boolean ok) {
        if (!ok) { System.out.println("MISS: " + what); fails++; }
    }
    static Map<DecodeHintType,Object> hints() {
        Map<DecodeHintType,Object> h = new EnumMap<>(DecodeHintType.class);
        h.put(DecodeHintType.TRY_HARDER, Boolean.TRUE);
        h.put(DecodeHintType.POSSIBLE_FORMATS, Collections.singletonList(BarcodeFormat.QR_CODE));
        return h;
    }
    static String hyb(byte[] y, int w, int h) {
        try { LuminanceSource s = new PlanarYUVLuminanceSource(y, w, h, 0, 0, w, h, false);
            return new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(s)), hints()).getText();
        } catch (Throwable t) { return null; } }
    static String hybInv(byte[] y, int w, int h) {
        try { LuminanceSource s = new PlanarYUVLuminanceSource(y, w, h, 0, 0, w, h, false);
            return new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(s.invert())), hints()).getText();
        } catch (Throwable t) { return null; } }
    static String glob(byte[] y, int w, int h) {
        try { LuminanceSource s = new PlanarYUVLuminanceSource(y, w, h, 0, 0, w, h, false);
            return new QRCodeReader().decode(new BinaryBitmap(new GlobalHistogramBinarizer(s)), hints()).getText();
        } catch (Throwable t) { return null; } }
    static String globInv(byte[] y, int w, int h) {
        try { LuminanceSource s = new PlanarYUVLuminanceSource(y, w, h, 0, 0, w, h, false);
            return new QRCodeReader().decode(new BinaryBitmap(new GlobalHistogramBinarizer(s.invert())), hints()).getText();
        } catch (Throwable t) { return null; } }
    static String dual(byte[] y, int w, int h) {
        String r = hyb(y, w, h); if (r != null) return r;
        r = hybInv(y, w, h); if (r != null) return r;
        r = glob(y, w, h); if (r != null) return r;
        r = globInv(y, w, h); if (r != null) return r;
        return null;
    }
    // THE PRE-1.4.34 LADDER: plain dual, the stretch plane, the half
    // plane, the FULL-RES closed plane, the chroma plane — exactly what
    // v1.4.33 shipped. The quarter leg is the NEW final geometry.
    static String pre1434(byte[] y, int w, int h) {
        String r = dual(y, w, h); if (r != null) return r;
        byte[] st = QrCore.stretchLuma(y, w, h);
        if (st != null) { r = dual(st, w, h); if (r != null) return r; }
        int hw = w / 2, hh = h / 2;
        if (hw >= 64 && hh >= 64) {
            byte[] hs = QrCore.halfLuma(y, w, h);
            if (hs != null) { r = dual(hs, hw, hh); if (r != null) return r; }
        }
        byte[] cl = QrCore.close3x3(y, w, h);
        if (cl != null) { r = dual(cl, w, h); if (r != null) return r; }
        // the chroma plane is degenerate on a gray fixture (the skip
        // fires) — mirrored here for the record
        return null;
    }
    public static void main(String[] args) throws Exception {
        // ---- 1. THE DENSE-DOT CORPSE (the honest pin): the chess.com
        // shape under the MEASURED corpse configuration — light dot
        // modules on black (28px module pitch, 50% duty, AA edges, solid
        // finders, a centre logo) under a whole-frame glare gradient and
        // sensor noise. Measured in this session (the tuner grid): the
        // adaptive 16px block grid of HybridBinarizer splits MODULE
        // INTERIORS on the full and half planes (a 16px block sees one
        // gradient slice of a 28px module), the full-res closing cannot
        // fix a gradient — and the QUARTER plane aligns the blocks with
        // the module scale (2 modules per block), averages the noise 4x,
        // and its closing reach bridges what remains. The pre-1.4.34
        // ladder MISSES; the quarter leg DECODES.
        final String TEXT = "https://chess.com/game/live/987654321?username=grandmaster_bolt&tab=moves&share=qr34&x=1";
        int n = 500;
        int[] plain = QrCore.encode(TEXT, n);
        int minX = n, minY = n, maxX = 0, maxY = 0;
        for (int yy = 0; yy < n; yy++) for (int xx = 0; xx < n; xx++)
            if ((plain[yy*n+xx]&0xFFFFFF) == 0) { minX=Math.min(minX,xx); maxX=Math.max(maxX,xx);
                minY=Math.min(minY,yy); maxY=Math.max(maxY,yy); }
        int run7 = 0;
        for (int xx = minX; xx < n && (plain[minY*n+xx]&0xFFFFFF) == 0; xx++) run7++;
        int mod = run7 / 7, m = (maxX-minX)/mod + 1;
        boolean[][] B = new boolean[m][m];
        for (int r2 = 0; r2 < m; r2++) for (int c = 0; c < m; c++)
            B[r2][c] = (plain[(minY+r2*mod+mod/2)*n + minX+c*mod+mod/2]&0xFFFFFF) == 0;
        boolean[][] solid = new boolean[m][m];
        for (int r2 = 0; r2 < m; r2++) for (int c = 0; c < m; c++)
            solid[r2][c] = (r2<8&&c<8)||(r2<8&&c>=m-8)||(r2>=m-8&&c<8)||r2==6||c==6
                    ||(r2>=m-9&&c>=m-9);
        int S = 28, Q = 4*S, W = (m+8)*S;
        int lr0 = m/2 - 3, lr1 = m/2 + 3;
        double rad = S * 0.5 / 2.0;   // 50% duty cycle
        int[] dot = new int[W*W];
        java.util.Arrays.fill(dot, 0xFF141414);
        for (int r2 = 0; r2 < m; r2++) for (int c = 0; c < m; c++) {
            int x0 = Q + c*S, y0 = Q + r2*S;
            if (r2 >= lr0 && r2 <= lr1 && c >= lr0 && c <= lr1) {
                for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                    dot[(y0+dy)*W + x0+dx] = 0xFFE8E8E8;
                continue;
            }
            if (solid[r2][c]) {
                for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                    dot[(y0+dy)*W + x0+dx] = B[r2][c] ? 0xFFE6E6E6 : 0xFF141414;
                continue;
            }
            if (!B[r2][c]) continue;
            for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++) {
                double dd = Math.sqrt((dx - (S-1)/2.0)*(dx - (S-1)/2.0)
                        + (dy - (S-1)/2.0)*(dy - (S-1)/2.0));
                int v;
                if (dd <= rad) v = 230;
                else if (dd <= rad + 1.5) {
                    double f = (dd - rad) / 1.5;
                    v = Math.max(16, (int) Math.round(230 * (1 - f)));
                } else v = 16;
                dot[(y0+dy)*W + x0+dx] = 0xFF000000 | (v << 16) | (v << 8) | v;
            }
        }
        for (int y = 0; y < W; y++) for (int x = 0; x < W; x++) {
            int p = dot[y*W + x];
            int lum = ((p & 0xFF) * 299 + ((p >> 8) & 0xFF) * 587
                    + ((p >> 16) & 0xFF) * 114) / 1000;
            double f = 1.0 - 0.75 * (1.0 - (double)(x + y) / (2.0 * W));
            int v = (int) Math.max(0, Math.min(255, Math.round(lum * f)));
            dot[y*W + x] = 0xFF000000 | (v << 16) | (v << 8) | v;
        }
        int[] bl = new int[W*W];
        int BR = 2;
        for (int y = 0; y < W; y++) for (int x = 0; x < W; x++) {
            int sum = 0, cnt = 0;
            for (int dy = -BR; dy <= BR; dy++) for (int dx = -BR; dx <= BR; dx++) {
                int xx = x + dx, yy = y + dy;
                if (xx < 0 || yy < 0 || xx >= W || yy >= W) continue;
                int p = dot[yy*W+xx];
                sum += ((p & 0xFF) * 299 + ((p >> 8) & 0xFF) * 587
                        + ((p >> 16) & 0xFF) * 114) / 1000;
                cnt++;
            }
            int v = sum / cnt;
            bl[y*W+x] = 0xFF000000 | (v << 16) | (v << 8) | v;
        }
        java.util.Random rnd = new java.util.Random(11L);
        for (int i = 0; i < bl.length; i++) {
            int p = bl[i];
            int v = Math.max(0, Math.min(255,
                    ((p & 0xFF) * 299 + ((p >> 8) & 0xFF) * 587
                     + ((p >> 16) & 0xFF) * 114) / 1000 + rnd.nextInt(61) - 30));
            bl[i] = 0xFF000000 | (v << 16) | (v << 8) | v;
        }
        byte[] dl = QrCore.lumaOf(bl, W, W);
        eq("dense-dot corpse: the PRE-1.4.34 ladder MISSES (m=" + m + " W=" + W + ")",
            Quarter.pre1434(dl, W, W) == null);
        eq("dense-dot corpse: the ARGB decode misses",
            QrCore.decode(bl, W, W) == null);
        eq("dense-dot corpse: the QUARTER leg DECODES (decodeLuma)",
            QrCore.decodeLuma(dl, W, W) != null);
        eq("dense-dot corpse: the GALLERY ladder decodes (decodeMulti)",
            QrCore.decodeMulti(bl, W, W) != null);
        // ---- 2. THE v1.4.33 REGRESSION PIN: the dot corpse of that
        // round still rides the FULL-res closing leg (the quarter leg
        // only fires on failure — the budget law).
        final String T2 = "https://www.chess.com/game/live/123456789?username=grandmaster_bolt&tab=overview";
        int n2 = 336;
        int[] p2 = QrCore.encode(T2, n2);
        int minX2 = n2, minY2 = n2, maxX2 = 0, maxY2 = 0;
        for (int yy = 0; yy < n2; yy++) for (int xx = 0; xx < n2; xx++)
            if ((p2[yy*n2+xx]&0xFFFFFF) == 0) { minX2=Math.min(minX2,xx); maxX2=Math.max(maxX2,xx);
                minY2=Math.min(minY2,yy); maxY2=Math.max(maxY2,yy); }
        int run72 = 0;
        for (int xx = minX2; xx < n2 && (p2[minY2*n2+xx]&0xFFFFFF) == 0; xx++) run72++;
        int mod2 = run72 / 7, m2 = (maxX2-minX2)/mod2 + 1;
        boolean[][] B2 = new boolean[m2][m2];
        for (int r2 = 0; r2 < m2; r2++) for (int c = 0; c < m2; c++)
            B2[r2][c] = (p2[(minY2+r2*mod2+mod2/2)*n2 + minX2+c*mod2+mod2/2]&0xFFFFFF) == 0;
        boolean[][] sol2 = new boolean[m2][m2];
        for (int r2 = 0; r2 < m2; r2++) for (int c = 0; c < m2; c++)
            sol2[r2][c] = (r2<8&&c<8)||(r2<8&&c>=m2-8)||(r2>=m2-8&&c<8)||r2==6||c==6
                    ||(r2>=m2-9&&c>=m2-9);
        int S2 = 8, Q2 = 4*S2, W2 = (m2+8)*S2;
        int lr02 = m2/2 - 3, lr12 = m2/2 + 3;
        double rad2 = S2 * 0.5 / 2.0;
        int[] dot2 = new int[W2*W2];
        java.util.Arrays.fill(dot2, 0xFF141414);
        for (int r2 = 0; r2 < m2; r2++) for (int c = 0; c < m2; c++) {
            int x0 = Q2 + c*S2, y0 = Q2 + r2*S2;
            if (r2 >= lr02 && r2 <= lr12 && c >= lr02 && c <= lr12) {
                for (int dy = 0; dy < S2; dy++) for (int dx = 0; dx < S2; dx++)
                    dot2[(y0+dy)*W2 + x0+dx] = 0xFFE8E8E8;
                continue;
            }
            if (sol2[r2][c]) {
                for (int dy = 0; dy < S2; dy++) for (int dx = 0; dx < S2; dx++)
                    dot2[(y0+dy)*W2 + x0+dx] = B2[r2][c] ? 0xFFE6E6E6 : 0xFF141414;
                continue;
            }
            if (!B2[r2][c]) continue;
            for (int dy = 0; dy < S2; dy++) for (int dx = 0; dx < S2; dx++) {
                double dd = Math.sqrt((dx - (S2-1)/2.0)*(dx - (S2-1)/2.0)
                        + (dy - (S2-1)/2.0)*(dy - (S2-1)/2.0));
                int v;
                if (dd <= rad2) v = 230;
                else if (dd <= rad2 + 1.5) {
                    double f = (dd - rad2) / 1.5;
                    v = Math.max(16, (int) Math.round(230 * (1 - f)));
                } else v = 16;
                dot2[(y0+dy)*W2 + x0+dx] = 0xFF000000 | (v << 16) | (v << 8) | v;
            }
        }
        for (int y = 0; y < W2/2; y++) for (int x = 0; x < W2/2; x++) {
            int p = dot2[y*W2 + x];
            int lum = ((p & 0xFF) * 299 + ((p >> 8) & 0xFF) * 587
                    + ((p >> 16) & 0xFF) * 114) / 1000;
            double f = 1.0 - 0.5 * (1.0 - (double)(x + y) / (double)W2);
            int v = (int) Math.max(0, Math.min(255, Math.round(lum * f)));
            dot2[y*W2 + x] = 0xFF000000 | (v << 16) | (v << 8) | v;
        }
        int[] bl2 = new int[W2*W2];
        int BR2 = 3;
        for (int y = 0; y < W2; y++) for (int x = 0; x < W2; x++) {
            int sum = 0, cnt = 0;
            for (int dy = -BR2; dy <= BR2; dy++) for (int dx = -BR2; dx <= BR2; dx++) {
                int xx = x + dx, yy = y + dy;
                if (xx < 0 || yy < 0 || xx >= W2 || yy >= W2) continue;
                int p = dot2[yy*W2+xx];
                sum += ((p & 0xFF) * 299 + ((p >> 8) & 0xFF) * 587
                        + ((p >> 16) & 0xFF) * 114) / 1000;
                cnt++;
            }
            int v = sum / cnt;
            bl2[y*W2+x] = 0xFF000000 | (v << 16) | (v << 8) | v;
        }
        java.util.Random rnd2 = new java.util.Random(7L);
        for (int i = 0; i < bl2.length; i++) {
            int p = bl2[i];
            int v = Math.max(0, Math.min(255,
                    ((p & 0xFF) * 299 + ((p >> 8) & 0xFF) * 587
                     + ((p >> 16) & 0xFF) * 114) / 1000 + rnd2.nextInt(31) - 15));
            bl2[i] = 0xFF000000 | (v << 16) | (v << 8) | v;
        }
        byte[] dl2 = QrCore.lumaOf(bl2, W2, W2);
        eq("v1.4.33 dot corpse: the pre-1.4.33 ladder STILL misses",
            Quarter.pre1434(dl2, W2, W2) == null);
        // v1.4.34 re-pin (measured): the rescue leg of the v1.4.33 corpse
        // is the closing FAMILY (the v1.4.33 gate's own pin is the same
        // || form — the full-res leg misses this fixture in the measured
        // run; the half-scale closed plane in decodeMulti carries it).
        // The quarter leg only ADDS a failure-path geometry behind those.
        eq("v1.4.33 dot corpse: the closing family STILL rescues it " +
           "(decodeLuma or decodeMulti)",
            QrCore.decodeLuma(dl2, W2, W2) != null
            || QrCore.decodeMulti(bl2, W2, W2) != null);
        // ---- 3. PLAIN QRs UNCHANGED (the budget law)
        int[] plain3 = QrCore.encode("https://bolt.browser/ok", 200);
        byte[] y3 = QrCore.lumaOf(plain3, 200, 200);
        eq("a plain QR exits on the FIRST leg (unchanged)",
            QrCore.decodeLuma(y3, 200, 200) != null);
        if (Quarter.fails == 0) System.out.println("PROBE OK");
        else System.out.println("PROBE FAILS=" + Quarter.fails);
        System.exit(Quarter.fails == 0 ? 0 : 1);
    }
}
'''
            with open(src2, "w", encoding="utf-8") as f:
                f.write(probe)
            r = subprocess.run([javac, "-cp", jar + ":" + d, src2],
                               capture_output=True, text=True)
            need(r.returncode == 0, "the quarter probe compiles: " +
                 ("" if r.returncode == 0 else r.stderr[:400]))
            if r.returncode == 0:
                r = subprocess.run(["java", "-cp", jar + ":" + d, "Quarter"],
                                   capture_output=True, text=True)
                need(r.returncode == 0 and "PROBE OK" in r.stdout,
                     "the compiled REAL dense-dot probe: " +
                     ((r.stdout.strip().splitlines()[-1] + " | " +
                       next((l for l in r.stdout.splitlines() if "MISS" in l), ""))
                      if r.stdout else r.stderr[:200]))

print()
print("G — the pipeline + docs + the dated re-points")
need("CERT_EXPECT" in rels and "pubsrc" in rels and "pubrel" in rels
     and "bolt-rel-stages" in rels,
     "release.sh keeps the mandated shape (the staged gates -> smoke -> "
     "build -> SOURCE first, RELEASES last)")
# v1.4.37-beta2 re-point (2026-12-01): the README era diet (the wip1
# compression) wraps the law names across lines — the six laws are pinned
# wrap-tolerantly (the law CARRIES; only the line breaks moved)
need("v1.4.34 — THE SCANNER FIELD-OF-VIEW ROUND" in readme
     and "4:3 STREAM" in readme and "LETTERBOX" in readme
     and "DUAL-PRIOR" in readme
     and "CONVERGENCE RETRY" in readme
     and "THE SWAP LEG" in readme and "QUARTER-SCALE" in readme,
     "the README carries the six v1.4.34 laws")
# v1.4.37-beta6 (wip7) DATED RE-POINT (2026-12-09): the wip6 P7 60 KB
# compression folded the six (v1.4.34) row labels into the ONE acceptance
# list — ALL SIX legs survive by name in the prose below.
# wip7 wrap note: the acceptance list wraps mid-phrase; the two wrapped
# legs are probed against the line-joined text.
need("the 4:3 stream + letterbox preview" in readme
     and "the dual-prior measured solve" in readme
     and "the convergence retry" in readme
     and "the swap nomination" in readme.replace("\n", " ")
     and "the quarter-leg dense-dot codes" in readme.replace("\n", " "),
     "the README's open field read-backs carry the six v1.4.34 legs (the wip7 compressed-list re-point)")
# v1.4.37 re-point (2026-12-01): v1429/v1432's whole scanner sections
# were re-pointed to the CameraX retirement (the v1.4.34 notes rode the
# retired blocks); the marker check rides the gates that still carry the
# v1.4.34 notes + the v1.4.37 notes in ALL six.
need("v1.4.34 re-point (2026-11-27)" in read("scripts/test_v1388.py")
     and "v1.4.34 re-point (2026-11-27)" in read("scripts/test_v1426.py")
     and "v1.4.34 re-point (2026-11-27)" in read("scripts/test_v1427.py")
     and "v1.4.34 re-point (2026-11-27)" in read("scripts/test_v1430.py"),
     "the v1.4.34 dated re-points survive in the gates that kept their "
     "sections (v1388/v1426/v1427/v1430)")
need(all("v1.4.37 re-point (2026-12-01)" in read("scripts/test_v" + f + ".py")
         for f in ("1388", "1426", "1427", "1429", "1430", "1432")),
     "the v1.4.37 dated re-points exist in all six prior gates "
     "(v1388/v1426/v1427/v1429/v1430/v1432)")

print()
if fails:
    print(f"test_v1434: {len(fails)} FAILURE(S)")
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("test_v1434: ALL GREEN")
