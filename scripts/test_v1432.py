#!/usr/bin/env python3
"""test_v1432.py — the v1.4.32 gate: THE ORIENTATION ROUND.

Three QR fixes off the v1.4.31 field read-backs + a bounded quiet/perf
pack, all probe-pinned:

A  version pins (146 / 1.4.32, the About changelog head, the CHANGELOG
   section)
B  QR — THE BASE-ANGLE LAW: the immutable device base table
   (baseAngleFor) compiled from the REAL Java over all four displays;
   the base/offset separation pin (button writes never touch the base);
   the migration pin (old qrRotOffset.* keys never read); the theta
   formula carries base + userOffset; the qr open diag line + the
   preview line's base= field
C  QR — THE COMPOUND-ANISOTROPY LAW: the identity reset before the
   pattern post AND before getBitmap, the restore after the solve AND on
   the 900ms timeout path; the compiled REAL compoundAnisotropy (the
   v1.4.30 corpse configuration reads 3.784, every self-consistent leg
   1.000); the compiled REAL measuredAcceptable (in-window accept /
   off-window reject); the contamination fixtures — a synthetic raster
   captured under a non-identity start transform is REJECTED (rotation:
   the bijection refuses; scale: the acceptance window refuses) or
   CORRECTED (the known pre-transform divides out to the true implicit)
D  QR — THE CHROMA + DUAL-BINARIZER LADDER: the compiled REAL QrCore
   probes — an equal-luma blue-on-green QR is invisible to EVERY luma leg
   and decodes via chroma (both the ARGB and the live-YUV chroma forms);
   dot-module and wavy-edge fixtures decode through the ladder; the
   dual-binarizer order (Hybrid then Global) is pinned; the runtime-
   budget pin (the chroma leg runs only after the luma ladder fails, the
   live U/V extraction lives inside the failure branch)
E  THE QUIET/PERF PACK: the media core early-returns in non-top frames;
   the bootstrap retry bound (<=10 tries then parked ceremonies reject —
   node probe); the CacheGuard destroy door gated on isFinishing(); the
   finish-path diet (favicon + page-text ride the ~1200ms idle pass,
   cancelled by the next navigation); the trim-driven check rate-limit
   5 minutes
F  the pipeline (release.sh carries the v1.4.32 rung) + the README keeps
   the laws and the open read-backs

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


qsa = read("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
ba = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
cg = read("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
mh = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
qc = read("app/src/main/java/com/bolt/browser/util/QrCore.java")
gradle = read("app/build.gradle")
strings = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
chlog = read("CHANGELOG.md")
rels = read("scripts/release.sh")
readme = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half
boot_js = read("app/src/main/assets/webauthn_bootstrap.js")

print("A — version pins")
need("versionCode 248" in gradle and 'versionName "1.4.37-beta101"' in gradle,
     "build.gradle pins 219 / 1.4.37-beta101-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25")
need('## [1.4.32]' in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the 1.4.32 line at [0] (newest first)")
i32 = chg85.find("## [1.4.32]")
i31 = chg85.find("## [1.4.31]")
need(0 <= i32 < i31, "the About changelog order: 1.4.32 rides ABOVE 1.4.31")
need("## [1.4.32] — 2026-11-26" in chlog and
     chlog.find("## [1.4.32]") < chlog.find("## [1.4.31]"),
     "CHANGELOG.md carries the [1.4.32] section above [1.4.31]")

print()
# v1.4.37 re-point (2026-12-01): the whole scanner section below
# retired with the Camera2 stack (see the retirement pins).
print("B — QR: THE BASE-ANGLE + COMPOUND-ANISOTROPY LAWS — RETIRED\n      (v1.4.37 re-point 2026-12-01: the base table, the compound-anisotropy\n      diag, the calibration identity and the 900 ms block died with the Camera2\n      stack; the D-section QrCore ladder pins below are UNCHANGED)")
need("baseAngleFor" not in qsa and "rotOffsetKey" not in qsa
     and "compoundAnisotropy" not in qsa and "armCalibration" not in qsa,
     "the base table + the calibration identity math are GONE (the\n     always-pure angle died into CameraX's rotationDegrees; v1.4.37\n     re-point 2026-12-01)")
need("migrateQrOffsetsV1435" in qsa and "migrateQrRotV1437" in qsa,
     "both dated migrations ride every scanner open (v1.4.35 + v1.4.37)")

print("D — QR: THE CHROMA + DUAL-BINARIZER LADDER (stylized codes)")
need("public static byte[] chromaOf(byte[] u, byte[] v, int cw, int ch)" in qc,
     "chromaOf builds the |U-128|+|V-128| plane at half resolution")
need("public static String decodeChroma(byte[] chroma, int cw, int ch)" in qc,
     "decodeChroma is the ladder's FINAL chroma leg (plain+invert, "
     "dual-binarizer core)")
need("public static byte[] chromaOfArgb(int[] px, int width, int height)" in qc,
     "chromaOfArgb derives the spread from the RGB triple (the gallery leg)")
# the dual-binarizer ORDER (Hybrid then Global, every leg)
need("import com.google.zxing.common.GlobalHistogramBinarizer;" in qc,
     "GlobalHistogramBinarizer is in the core")
javac = shutil.which("javac")   # v1.4.37 re-point: rode the retired base-table block
node = shutil.which("node")      # v1.4.37 re-point: rode the retired base-table block


def extract_method(src_text, anchor):
    i = src_text.find(anchor)
    if i < 0:
        return None
    j = src_text.find("\n    }", i)
    if j < 0:
        return None
    return src_text[i:j + len("\n    }")]


dual = extract_method(qc, '    private static String decodeDual(LuminanceSource src) {')
need(dual and dual.find("new HybridBinarizer(src)") >= 0 and
     dual.find("new GlobalHistogramBinarizer(src)") > dual.find("new HybridBinarizer(src)") and
     dual.find("new GlobalHistogramBinarizer(src.invert())") > dual.find("new HybridBinarizer(src.invert())"),
     "every leg tries HybridBinarizer THEN GlobalHistogramBinarizer "
     "(plain and inverted)")
need("decodeLuma2" in qc and "return decodeDual(src);" in qc,
     "the luma core rides the dual-binarizer core")
# the budget order: chroma AFTER the luma ladder in decodeMulti
mm = extract_method(qc, '    public static String decodeMulti(int[] pixels, int width, int height) {')
need(mm and mm.find("decodeLuma(") < mm.find("chromaOfArgb("),
     "the gallery chroma leg runs ONLY after the luma ladder fails "
     "(the budget order)")
# v1.4.36 — the live path is the orchestrated entry; the budget law is
# the LAZY extraction (the UvSource extracts once, only when a U/V-dependent
# leg is reached) + the failure-only leg order inside QrCore
# v1.4.37 re-point (2026-12-01): the live path rides the orchestrated
# entry on the UPRIGHT CROP (the v1.4.36 law, the crop shape)
live = qsa[qsa.find("QrCore.decodeLiveFrame(crop.data,"):]
fail_branch = live[:live.find("lastDecodeMs")]
need("QrCore.decodeLiveFrame" in fail_branch
     and "UvSource" in qsa and "rotateCropY" in qsa,
     "the live path rides the orchestrated entry (the budget law lives "
     "in the crop + the lazy extraction — v1.4.36 law, v1.4.37 re-point)")
# the plane-reuse law: the reused buffers survive the callback (yBuf +
# the U/V snapshots copied before the close)
need("private static byte[] yBuf" in qsa
     and "uBuf = u;" in qsa and "vBuf = v;" in qsa,
     "the tight half-res U/V planes persist across frames (the "
     "plane-reuse law — v1.4.37 re-point: the snapshots ride the reused "
     "buffers, copied before the ImageProxy closes)")
need("uv != null && hit == null" in qc
     and "chromaOf(u, v, cw, ch)" in qc
     and "boolean colored = chroma != null && chromaMaxSpread(chroma) >= 8;" in qc,   # v1.4.36 re-point (2026-12-01): the extraction + the chroma/greenness/dilate legs moved INTO QrCore.decodeLiveFrame — the LAZY UvSource pays the de-stride ONLY when the executor reaches a U/V-dependent leg (plain frames that exit on leg one never extract — the 4 fps budget law holds via laziness), and the planes still ride the reused uBuf/vBuf
     "the live U/V extraction + the chroma decode run ONLY on the failure "
     "path, lazily (the 4 fps budget law)")

# v1.4.37 re-point (2026-12-01): the U/V snapshots ride the callback
# (copied before the ImageProxy closes; the reused buffers keep the law)
need("uBuf = u;" in qsa
     and "private byte[] uvPlane(ImageProxy im, int which, byte[] reuse)" in qsa,
     "the tight U/V planes persist across frames (the plane-reuse law — "
     "v1.4.37 re-point: the de-stride rides uvPlane over the reused "
     "buffers, copied before the ImageProxy closes)")
# the compiled REAL QrCore probes (the zxing jar rides the gradle cache)
if javac:
    jar = None
    for p in glob.glob("/home/z/my-project/.gradle-home/caches/modules-2/files-2.1/"
                       "com.google.zxing/core/*/*/core-*.jar"):
        jar = p
    if jar is None:
        # aliyun fallback (the test_qr convention)
        jar = os.path.join(tempfile.gettempdir(), "zxing-core-gate.jar")
        r = subprocess.run(["curl", "-sL", "--retry", "2", "-o", jar,
                            "https://maven.aliyun.com/repository/public/"
                            "com/google/zxing/core/3.5.3/core-3.5.3.jar"],
                           capture_output=True, text=True)
        with open(jar, "rb") as f:
            if f.read(2) != b"PK":
                jar = None
    need(jar, "the ZXing core jar is available (gradle cache or aliyun)")
    if jar:
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "QrCore.java")
            with open(src, "w", encoding="utf-8") as f:
                # v1.4.37-beta4 re-point (2026-12-02): strip the package
                # AND every (possibly line-wrapped) qualified
                # MissPlanBudget reference — the standalone compile is
                # default-package and the PURE class rides alongside.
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
                src2 = os.path.join(d, "Ladder.java")
                probe = r'''
import com.google.zxing.*;
import com.google.zxing.common.*;
import com.google.zxing.qrcode.*;
import java.util.*;

public class Ladder {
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
    public static void main(String[] args) throws Exception {
        final String TEXT = "https://chess.example/game/12345";
        int n = 336;
        int[] plain = QrCore.encode(TEXT, n);
        int minX = n, minY = n, maxX = 0, maxY = 0;
        for (int yy = 0; yy < n; yy++) for (int xx = 0; xx < n; xx++)
            if ((plain[yy*n+xx]&0xFFFFFF) == 0) { minX=Math.min(minX,xx); maxX=Math.max(maxX,xx);
                minY=Math.min(minY,yy); maxY=Math.max(maxY,yy); }
        int run7 = 0;
        for (int xx = minX; xx < n && (plain[minY*n+xx]&0xFFFFFF) == 0; xx++) run7++;
        int mod = run7 / 7, m = (maxX-minX)/mod + 1;
        boolean[][] B = new boolean[m][m];
        for (int r = 0; r < m; r++) for (int c = 0; c < m; c++)
            B[r][c] = (plain[(minY+r*mod+mod/2)*n + minX+c*mod+mod/2]&0xFFFFFF) == 0;
        boolean[][] solid = new boolean[m][m];
        for (int r = 0; r < m; r++) for (int c = 0; c < m; c++)
            solid[r][c] = (r<8&&c<8)||(r<8&&c>=m-8)||(r>=m-8&&c<8)||r==6||c==6
                    ||(r>=m-9&&c>=m-9);
        int S = 10, Q = 4*S, W = (m+8)*S;

        // ---- 1. THE EQUAL-LUMA COLOUR CORPSE: blue modules on a green
        // field (luma 29 vs 29 — invisible to EVERY luma leg), white quiet
        int[] col = new int[W*W];
        java.util.Arrays.fill(col, 0xFFFFFFFF);
        for (int r = 0; r < m; r++) for (int c = 0; c < m; c++) {
            int x0 = Q + c*S, y0 = Q + r*S;
            int v = B[r][c] ? 0xFF0000FF : 0xFF003200;
            for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                col[(y0+dy)*W + x0+dx] = v;
        }
        byte[] cl = QrCore.lumaOf(col, W, W);
        eq("colour corpse: hybrid leg misses", hyb(cl, W, W) == null);
        eq("colour corpse: hybrid invert misses", hybInv(cl, W, W) == null);
        eq("colour corpse: global leg misses", glob(cl, W, W) == null);
        eq("colour corpse: global invert misses", globInv(cl, W, W) == null);
        eq("colour corpse: the FULL luma ladder misses",
            QrCore.decodeLuma(cl, W, W) == null);
        byte[] ch = QrCore.chromaOfArgb(col, W, W);
        int cw = (W+1)/2;
        eq("colour corpse: the ARGB chroma leg DECODES",
            TEXT.equals(QrCore.decodeChroma(ch, cw, cw)));
        // the live-YUV chroma form: synth U/V planes
        int chh = (W+1)/2;
        byte[] u = new byte[chh*chh], v = new byte[chh*chh];
        for (int r = 0; r < chh; r++) for (int c = 0; c < chh; c++) {
            int sr = Math.min(2*r, W-1), sc = Math.min(2*c, W-1);
            int p = col[sr*W + sc];
            boolean blue = (p & 0xFF) == 0xFF && ((p >> 8) & 0xFF) == 0x00;
            boolean white = (p & 0xFFFFFF) == 0xFFFFFF;
            u[r*chh+c] = (byte) (blue ? (byte) 255 : white ? (byte) 128 : (byte) 111);
            v[r*chh+c] = (byte) (blue ? (byte) 107 : (byte) 128);
        }
        byte[] clive = QrCore.chromaOf(u, v, chh, chh);
        eq("colour corpse: the live-YUV chroma leg DECODES",
            TEXT.equals(QrCore.decodeChroma(clive, chh, chh)));
        eq("chromaOf output dims are half-res", cw == chh);

        // ---- 2. DOT fixture (rounded/dot data modules, solid function
        // patterns) decodes through the ladder
        int[] dot = new int[W*W];
        java.util.Arrays.fill(dot, 0xFFFFFFFF);
        for (int r = 0; r < m; r++) for (int c = 0; c < m; c++) {
            int x0 = Q + c*S, y0 = Q + r*S;
            if (solid[r][c]) {
                for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                    dot[(y0+dy)*W + x0+dx] = B[r][c] ? 0xFF000000 : 0xFFFFFFFF;
                continue;
            }
            if (!B[r][c]) continue;
            int rad = (int) (S * 0.40);
            for (int dy = -rad; dy <= rad; dy++) for (int dx = -rad; dx <= rad; dx++)
                if (dx*dx + dy*dy <= rad*rad) dot[(y0+S/2+dy)*W + x0+S/2+dx] = 0xFF000000;
        }
        byte[] dl = QrCore.lumaOf(dot, W, W);
        eq("dot fixture decodes through the ladder",
            TEXT.equals(QrCore.decodeLuma(dl, W, W)));

        // ---- 3. WAVY fixture (data modules displaced on a sine) decodes
        int[] wav = new int[W*W];
        java.util.Arrays.fill(wav, 0xFFFFFFFF);
        for (int r = 0; r < m; r++) for (int c = 0; c < m; c++) {
            int x0 = Q + c*S, y0 = Q + r*S;
            if (solid[r][c]) {
                for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                    wav[(y0+dy)*W + x0+dx] = B[r][c] ? 0xFF000000 : 0xFFFFFFFF;
                continue;
            }
            if (!B[r][c]) continue;
            int ox = (int) Math.round((S/4.0) * Math.sin(r * 0.9));
            int oy = (int) Math.round((S/4.0) * Math.cos(c * 0.9));
            for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++) {
                int x = x0 + dx + ox, y = y0 + dy + oy;
                if (x>=0 && x<W && y>=0 && y<W) wav[y*W+x] = 0xFF000000;
            }
        }
        byte[] wl = QrCore.lumaOf(wav, W, W);
        eq("wavy fixture decodes through the ladder",
            TEXT.equals(QrCore.decodeLuma(wl, W, W)));
        byte[] wh = QrCore.halfLuma(wl, W, W);
        eq("the half-scale leg still decodes the wavy fixture",
            TEXT.equals(QrCore.decodeLuma(wh, W/2, W/2)));

        // ---- 4. PLAIN regression: the common path is untouched
        byte[] pl = QrCore.lumaOf(plain, n, n);
        eq("plain QR still decodes", TEXT.equals(QrCore.decodeLuma(pl, n, n)));
        eq("plain QR still decodes (ARGB)", TEXT.equals(QrCore.decode(plain, n, n)));

        // ---- 5. the gallery multi-pass rides chroma
        eq("decodeMulti decodes the colour corpse",
            TEXT.equals(QrCore.decodeMulti(col, W, W)));
        eq("decodeMulti still decodes plain", TEXT.equals(QrCore.decodeMulti(plain, n, n)));

        if (fails > 0) { System.out.println("PROBE FAILURES: " + fails); System.exit(1); }
        System.out.println("all green");
    }
}
'''
                with open(src2, "w", encoding="utf-8") as f:
                    f.write(probe)
                r2 = subprocess.run([javac, "-cp", jar + ":" + d, src2],
                                    capture_output=True, text=True)
                if r2.returncode != 0:
                    need(False, "the ladder probe compiles: " + r2.stderr[:400])
                else:
                    r3 = subprocess.run(["java", "-cp", jar + ":" + d, "Ladder"],
                                        capture_output=True, text=True)
                    need(r3.returncode == 0 and "all green" in r3.stdout,
                         "the compiled REAL ladder: the equal-luma colour QR "
                         "decodes ONLY via chroma (every luma leg misses; the "
                         "ARGB + live-YUV chroma forms hit), dot + wavy "
                         "fixtures decode, plain QRs unchanged, decodeMulti "
                         "carries chroma"
                         + ("" if r3.returncode == 0 else r3.stdout[:500]))

print()
print("E — THE QUIET/PERF PACK (four small cuts)")
# (a) MediaHook main-frame-only
core_src = mh[mh.find("public static String core(Prefs p)"):mh.find("public static String cssInjectOnce")]
need('if(window!==window.top)return;' in core_src and
     # v1.4.33 re-point (2026-11-27): the boot mark grew the LAW name —
     # window.__boltCoreArmed (the repeated-injection guard's
     # once-per-document flag; __boltCore rides for the standing refs)
     core_src.find('if(window!==window.top)return;') < core_src.find('if(window.__boltCoreArmed'),
     "the media core early-returns in any non-top frame (before the boot "
     "mark — ad iframes never own the notification/wake-lock)")
# (b) the bootstrap retry bound
need("tries>=10" in boot_js and "dead=true" in boot_js and
     "q.pop().reject(rb())" in boot_js and "if(dead){return Promise.reject(rb())}" in boot_js,
     "the bootstrap req() loop is bounded (<=10 tries, then the parked "
     "ceremonies reject; a dead bridge rejects immediately)")
need(len(boot_js.encode("utf-8")) <= 3072,
     "the bootstrap asset is <=3,072 bytes (" + str(len(boot_js.encode('utf-8'))) + " B)")
need("__BOLT_WEBAUTHN_PENDING" in boot_js and "passkeyLoad" in boot_js
     and "parseCreationOptionsFromJSON" in boot_js,
     "the bootstrap surface rides unchanged (queue + lazy door + parse pair)")
if node:
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "boot.js")
        with open(src, "w", encoding="utf-8") as f:
            f.write(boot_js)
        r = subprocess.run([node, "--check", src], capture_output=True, text=True)
        need(r.returncode == 0, "node --check: webauthn_bootstrap.js")
if node:
    # the retry-bound node probe: a bridge-free world (no window.Bolt) —
    # the shortest-timer-first runner proves the bound rejects the parked
    # ceremony BEFORE the 20s timeout would fire
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "retry_probe.js")
        boot_copy = os.path.join(d, "boot.js")
        with open(boot_copy, "w", encoding="utf-8") as f:
            f.write(boot_js)
        probe = r"""
// the retry-bound probe: run the bootstrap in a mock world with NO Bolt
// bridge (incognito / a bridge-free popup child); drive the scheduler
// shortest-timer-first (the req timers are 300ms, the ceremony timeout
// 20000ms) — the parked ceremony must reject with bridge-gone at the
// 10th req attempt, BEFORE the 20s timer ever fires.
async function main() {
function MockDOMException(msg, name) { this.message = msg || 'NotAllowedError'; this.name = name || 'NotAllowedError'; }
const win = {};
const nav = { credentials: {} };
const fs = require('fs');
const boot = fs.readFileSync(process.argv[2], 'utf8');
const timers = [];
const setTimeout = (fn, ms) => { timers.push({ fn, ms }); return timers.length; };
(function () {
  const window = new Proxy(win, { get: (t, k) => t[k], set: (t, k, v) => { t[k] = v; return true; } });
  const navigator = nav;
  const atob = (s) => Buffer.from(s, 'base64').toString('binary');
  const DOMException = MockDOMException;
  eval(boot);
  globalThis.__w = window; globalThis.__n = navigator;
})();
const W = globalThis.__w, N = globalThis.__n;
let misses = 0;
function need(c, w) { if (!c) { console.log('MISS: ' + w); misses++; } }
need(W.__BOLT_WEBAUTHN_BOOT__, 'the boot mark');
need(typeof N.credentials.get === 'function', 'credentials.get parked');
let settled = null;
const p = N.credentials.get({ challenge: 'YWJj' });
p.then(() => { settled = 'resolved'; }, (e) => { settled = e; });
need(W.__BOLT_WEBAUTHN_PENDING && W.__BOLT_WEBAUTHN_PENDING.length === 1,
     'the ceremony parked in the queue');
// shortest-timer-first scheduler (await between ticks flushes the
// promise microtasks so the reject handler lands)
let fired20k = 0, fired300 = 0, guard = 0;
while (settled === null && guard++ < 200 && timers.length) {
  timers.sort((a, b) => a.ms - b.ms);
  const t = timers.shift();
  if (t.ms === 20000) fired20k++;
  if (t.ms === 300) fired300++;
  t.fn();
  await null;
}
need(settled !== null, 'the ceremony settled');
need(settled && settled.name === 'NotAllowedError', 'rejected NotAllowedError');
need(settled && settled.message === 'bridge-gone',
     'rejected by the RETRY BOUND (bridge-gone), not the 20s timeout');
need(fired20k === 0, 'the 20s timeout never fired');
need(fired300 >= 9 && fired300 <= 10,
     'the req loop stopped at the bound (10 invocations = the direct ask + '
     + fired300 + ' scheduled legs)');
// a live bridge world still parks and loads exactly once
const win2 = {};
const nav2 = { credentials: {} };
let loads = 0;
const timers2 = [];
const setTimeout2 = (fn, ms) => { timers2.push({ fn, ms }); return timers2.length; };
(function () {
  const window = new Proxy(win2, { get: (t, k) => t[k], set: (t, k, v) => { t[k] = v; return true; } });
  const navigator = nav2;
  const atob = (s) => Buffer.from(s, 'base64').toString('binary');
  const DOMException = MockDOMException;
  const setTimeout = setTimeout2;
  eval(boot);
  globalThis.__w2 = window; globalThis.__n2 = navigator;
})();
const W2 = globalThis.__w2, N2 = globalThis.__n2;
// the bridge rides the GLOBAL scope on device (a bare `Bolt` resolves
// through it) — the mock mirrors that
globalThis.Bolt = { passkeyLoad: () => { loads++; } };
W2.Bolt = globalThis.Bolt;
const p2 = N2.credentials.get({ challenge: 'YWJj' });
await null;
need(loads === 1, 'a live bridge calls passkeyLoad exactly once (the lazy door)');
need(win2.__BOLT_WEBAUTHN_PENDING.length === 1, 'the ceremony stays parked for adoption');
if (misses > 0) { console.log('PROBE FAILURES: ' + misses); process.exit(1); }
console.log('all green');
}
main().catch((e) => { console.log('PROBE ERROR: ' + e); process.exit(1); });
"""
        with open(src, "w", encoding="utf-8") as f:
            f.write(probe)
        r = subprocess.run([node, src, boot_copy],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "all green" in r.stdout,
             "the node retry-bound probe: a bridge-free world rejects the "
             "parked ceremony at the 10th try (bridge-gone, the 20s timer "
             "never fires); a live bridge calls passkeyLoad exactly once"
             + ("" if r.returncode == 0 else r.stdout[:400] + r.stderr[:200]))
else:
    need(False, "node present for the bootstrap probes")
# (c) the destroy door gated on isFinishing
need("if (isFinishing()) {\n            try { com.bolt.browser.util.CacheGuard.exit(this, \"destroy\");"
     in ba,
     "the exit door=destroy runs ONLY on a true close (isFinishing) — a "
     "skin/locale recreate never sweeps")
# (d) the finish-path diet
need("private Runnable finishIdlePass;" in ba and
     "ui.postDelayed(finishIdlePass, 1200L);" in ba and
     "cancelFinishIdlePass();" in ba,
     "the favicon + page-text evaluates ride the ~1200ms idle pass")
pfs = ba[ba.find("public void onPageStarted"):]
pfs = pfs[:pfs.find("\n        }\n")]
need("cancelFinishIdlePass();" in pfs,
     "the idle pass is cancelled by the next navigation (onPageStarted)")
need('view.evaluateJavascript(FAV_EXTRACT_JS, null);' not in pfs,
     "onPageStarted carries no favicon evaluate (the diet)")
pff = ba[ba.find("public void onPageFinished"):]
pff = pff[:pff.find("public void onPageCommitVisible")]
first_fav = pff.find("evaluateJavascript(FAV_EXTRACT_JS")
first_pass = pff.find("finishIdlePass = () ->")
need(first_fav > first_pass and first_fav >= 0,
     "the favicon evaluate lives INSIDE the idle pass (never on the "
     "synchronous finish path)")
# (d2) the trim-check rate limit
need("private const val MIN_INTERVAL_MS = 5 * 60 * 1000L" in cg,
     "the trim-driven CacheGuard check re-measures at most once per 5 minutes")

print()
print("F — THE PIPELINE + THE README")
need("python3 scripts/test_v1432.py" in rels and
     rels.find("python3 scripts/test_v1432.py") > rels.find("python3 scripts/test_v1431.py"),
     "release.sh carries the v1.4.32 rung (after the v1.4.31 rung)")
need("THE BASE-ANGLE LAW" in readme and "THE COMPOUND-ANISOTROPY LAW" in readme
     and "THE CHROMA LADDER" in readme and "THE QUIET PACK" in readme,
     "the README names the v1.4.32 laws")
need("twenty-fifth session" in readme,
     "the README carries the v1.4.32 session narrative")
# v1.4.33 re-point (2026-11-27): the README's open-read-back list is
# ALWAYS CURRENT — the v1.4.33 list replaced it, carrying the still-open
# v1.4.32 legs (the tap-then-long-press return home; the calib line) as
# carried entries. The v1.4.33 read-backs are pinned in test_v1433.py.
# v1.4.37-beta6 (wip6 P7 -> wip7) DATED RE-POINT (2026-12-09): the wip6
# P7 round compressed the v1.4.30-34 era read-back rows under the 60 KB
# law — the README now carries ONE acceptance list (the compression note
# names the era + points at the dated gates for the full mechanics).
# The v1.4.32 legs (the tap-then-long-press return home; the calib line)
# live in this gate + CHANGELOG [1.4.32].
need("Open field read-backs (the acceptance list; the v1.4.30\u201334 era rows" in readme
     and "compressed 2026-12-09 under the 60 KB law" in readme,
     "the README carries the open field read-backs (the wip6-era "
     "compression note names the folded v1.4.32 legs; wip7 re-point)")

print()
if fails:
    print("v1.4.32 gate: " + str(len(fails)) + " FAILURE(S)")
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("v1.4.32 gate: all green")
