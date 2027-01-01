import com.bolt.browser.util.QrCore;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;

/**
 * v1.4.36 probe harness — the QrCore LIVE leg plan (P2). Runs the REAL
 * QrCore standalone on the desktop JVM. Modes:
 *   decode <img>          -> decodeMulti (the gallery ladder) HIT/MISS
 *   shipped-order <img>   -> the v1.4.35 live sequence with per-stage ms
 *                            (luma ladder -> chroma -> half-dilate ->
 *                            greenness): winner=<stage> ms=.. total=..
 *   live <img>            -> STRIP-MARKER (stripped on pre-1436 trees):
 *                            decodeLiveFrame + the YUV planes derived from
 *                            the ARGB: plan=.. winner=.. ms=.. total=..
 *                            text=.. second_plan=.. (the session memory)
 */
public class QrLiveHarness {

    static int clamp(int v) { return v < 0 ? 0 : (v > 255 ? 255 : v); }

    /** BT.601 Y plane + the half-res U/V planes derived from an ARGB raster
     *  (the same formulas chromaOfArgb documents — the harness needs REAL
     *  chroma planes so the colored-code branch behaves like the field). */
    static void planes(int[] px, int w, int h) {
        W = w; H = h;
        Y = new byte[w * h];
        for (int i = 0; i < w * h; i++) {
            int p = px[i];
            Y[i] = (byte) ((299 * (p & 0xFF) + 587 * ((p >> 8) & 0xFF)
                    + 114 * ((p >> 16) & 0xFF)) / 1000);
        }
        CW = (w + 1) / 2; CH = (h + 1) / 2;
        U = new byte[CW * CH]; VV = new byte[CW * CH];
        for (int r = 0; r < CH; r++) {
            int sr = Math.min(2 * r, h - 1);
            for (int c = 0; c < CW; c++) {
                int sc = Math.min(2 * c, w - 1);
                int p = px[sr * w + sc];
                int red = p & 0xFF, grn = (p >> 8) & 0xFF, blu = (p >> 16) & 0xFF;
                int du = (-169 * red - 331 * grn + 500 * blu) / 1000;
                int dv = (500 * red - 419 * grn - 81 * blu) / 1000;
                U[r * CW + c] = (byte) clamp(128 + du);
                VV[r * CW + c] = (byte) clamp(128 + dv);
            }
        }
    }

    static int W, H, CW, CH;
    static byte[] Y, U, VV;

    public static void main(String[] a) throws Exception {
        String cmd = a[0];
        if (cmd.equals("decode")) {
            BufferedImage im = ImageIO.read(new File(a[1]));
            int w = im.getWidth(), h = im.getHeight();
            int[] px = new int[w * h];
            im.getRGB(0, 0, w, h, px, 0, w);
            String r = QrCore.decodeMulti(px, w, h);
            System.out.println((r == null ? "MISS" : "HIT " + r) + " dims=" + w + "x" + h);
            return;
        }
        if (cmd.equals("shipped-order")) {
            BufferedImage im = ImageIO.read(new File(a[1]));
            int w = im.getWidth(), h = im.getHeight();
            int[] px = new int[w * h];
            im.getRGB(0, 0, w, h, px, 0, w);
            planes(px, w, h);
            String text = null; String winner = "none"; int stage = 0;
            StringBuilder ms = new StringBuilder();
            long total = 0;
            // the v1.4.35 live order, stage by stage
            long t0 = System.nanoTime();
            String r = QrCore.decodeLuma(Y, w, h);   // the WHOLE luma ladder
            long t1 = System.nanoTime();
            ms.append("luma=").append((t1 - t0) / 100000).append(" total=");
            total += t1 - t0;
            if (r != null) { winner = "luma"; text = r; }
            if (text == null) {
                t0 = System.nanoTime();
                byte[] chroma = QrCore.chromaOf(U, VV, CW, CH);
                r = chroma != null ? QrCore.decodeChroma(chroma, CW, CH) : null;
                t1 = System.nanoTime();
                ms.append((t1 - t0) / 100000).append(" total=");
                total += t1 - t0;
                if (r != null) { winner = "chroma"; text = r; }
            }
            if (text == null) {
                int hw = w / 2, hh = h / 2;
                if (hw >= 64 && hh >= 64) {
                    t0 = System.nanoTime();
                    byte[] hs = QrCore.halfLuma(Y, w, h);
                    r = null;
                    if (hs != null) {
                        byte[] dl = QrCore.dilate3x3(hs, hw, hh);
                        if (dl != null) r = QrCore.decodeClosed(dl, hw, hh);
                    }
                    t1 = System.nanoTime();
                    ms.append((t1 - t0) / 100000).append(" total=");
                    total += t1 - t0;
                    if (r != null) { winner = "half-dilate"; text = r; }
                }
            }
            if (text == null) {
                t0 = System.nanoTime();
                byte[] green = QrCore.greennessOfUv(U, VV, Y, w, h, CW, CH);
                r = green != null ? QrCore.decodeGreenness(green, CW, CH) : null;
                t1 = System.nanoTime();
                ms.append((t1 - t0) / 100000);
                total += t1 - t0;
                if (r != null) { winner = "greenness"; text = r; }
            }
            System.out.println("winner=" + winner + " " + ms + "msms total_ms="
                    + (total / 100000) / 10.0 + " text="
                    + (text == null ? "MISS" : text));
            return;
        }
        if (cmd.equals("synth")) {
            // THE v1.4.33-STYLE SYNTHETIC DOT FIXTURE at a live-stream scale:
            // green dot modules on near-black (the chess.com display class),
            // dim green + sensor noise — the luma ladder must MISS it and
            // the greenness plane must WIN (the field's slow shape: the
            // winning leg is the pipeline's LAST). Runs the shipped order
            // on the built fixture (v1.4.35 APIs only — compiles everywhere)
            // and saves the PNG for the live command.
            final String TEXT = "https://link.chess.com/friend/v1436slow";
            int greenG = a.length > 2 ? Integer.parseInt(a[2]) : 60;
            int greenR = a.length > 3 ? Integer.parseInt(a[3]) : 0;
            int greenB = a.length > 4 ? Integer.parseInt(a[4]) : 6;
            int greenC = 0xFF000000 | (greenB << 16) | (greenG << 8) | greenR;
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
            int S = 20, Q = 4 * S, W2 = (m + 8) * S;
            int lr0 = m / 2 - 3, lr1 = m / 2 + 3;
            int[] dot = new int[W2 * W2];
            java.util.Arrays.fill(dot, 0xFF101410);
            for (int r2 = 0; r2 < m; r2++) for (int c = 0; c < m; c++) {
                int x0 = Q + c * S, y0 = Q + r2 * S;
                boolean finderish = (r2 < 8 && c < 8) || (r2 < 8 && c >= m - 8)
                        || (r2 >= m - 8 && c < 8);
                if (r2 >= lr0 && r2 <= lr1 && c >= lr0 && c <= lr1) {
                    for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                        dot[(y0 + dy) * W2 + x0 + dx] = 0xFF202820;
                    continue;
                }
                if (finderish) {
                    for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++)
                        dot[(y0 + dy) * W2 + x0 + dx] = B[r2][c] ? greenC : 0xFF101410;
                    continue;
                }
                if (!B[r2][c]) continue;
                double rad = S * 0.45 / 2.0;   // the ~45% duty dot grid (the
                                               // chess.com corpse: the gaps
                                               // between dots sample as gaps
                                               // and every luma binarizer
                                               // splits the modules)
                for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++) {
                    double dd = Math.sqrt((dx - (S - 1) / 2.0) * (dx - (S - 1) / 2.0)
                            + (dy - (S - 1) / 2.0) * (dy - (S - 1) / 2.0));
                    if (dd <= rad)
                        dot[(y0 + dy) * W2 + x0 + dx] = greenC;
                }
            }
            // light sensor noise (the real sensor's grain) + the camera's
            // LOW-FREQUENCY chroma noise: a warm<->cool white-balance
            // GRADIENT across the frame, LUMA-NEUTRAL (R pairs with 2.62B
            // so the BT.601 luma 299R+587G+114B stays constant — only the
            // chroma swings). HybridBinarizer's block grid cannot average
            // a chroma gradient away: the MAGNITUDE chroma-spread plane
            // reads it as structure and mis-bins, while the SIGNED
            // greenness plane stays near zero on the neutral background —
            // exactly why the field's greenness leg wins where the chroma
            // leg misses.
            java.util.Random rnd = new java.util.Random(11L);
            for (int y2 = 0; y2 < W2; y2++) {
                for (int x2 = 0; x2 < W2; x2++) {
                    int i = y2 * W2 + x2;
                    int p = dot[i];
                    double w = 26 * Math.sin(x2 * 2 * Math.PI / W2)
                            + 18 * Math.sin(y2 * 2 * Math.PI / (W2 * 0.7));
                    int rr = Math.max(0, Math.min(255, (int) Math.round((p & 0xFF) - w + rnd.nextInt(7) - 3)));
                    int gg = Math.max(0, Math.min(255, ((p >> 8) & 0xFF) + rnd.nextInt(7) - 3));
                    int bb = Math.max(0, Math.min(255, (int) Math.round(((p >> 16) & 0xFF) + 2.62 * w + rnd.nextInt(7) - 3)));
                    dot[i] = 0xFF000000 | (bb << 16) | (gg << 8) | rr;
                }
            }
            // THE OPTICS BLUR (the v1.4.33 recipe's corpse shape): a 3x3 box
            // blur — the camera's defocus smears the dot edges until every
            // LUMA binarizer slices through them, while the greenness
            // plane's hue isolation + closing morphology hold
            int[] blur = new int[dot.length];
            for (int y2 = 0; y2 < W2; y2++) {
                for (int x2 = 0; x2 < W2; x2++) {
                    int rs = 0, gs = 0, bs = 0, cnt = 0;
                    for (int dy = -1; dy <= 1; dy++) {
                        int sy = Math.max(0, Math.min(W2 - 1, y2 + dy));
                        for (int dx = -1; dx <= 1; dx++) {
                            int sx = Math.max(0, Math.min(W2 - 1, x2 + dx));
                            int p = dot[sy * W2 + sx];
                            rs += p & 0xFF; gs += (p >> 8) & 0xFF; bs += (p >> 16) & 0xFF;
                            cnt++;
                        }
                    }
                    blur[y2 * W2 + x2] = 0xFF000000 | ((bs / cnt) << 16) | ((gs / cnt) << 8) | (rs / cnt);
                }
            }
            dot = blur;
            BufferedImage out = new BufferedImage(W2, W2, BufferedImage.TYPE_INT_RGB);
            out.setRGB(0, 0, W2, W2, dot, 0, W2);
            ImageIO.write(out, "png", new File(a[1]));
            planes(dot, W2, W2);
            // the shipped order on the synthetic (v1.4.35 APIs only)
            String text = null; String winner = "none";
            long total = 0;
            long t0 = System.nanoTime();
            String r = QrCore.decodeLuma(Y, W2, W2);
            long t1 = System.nanoTime();
            total += t1 - t0;
            if (r != null) { winner = "luma"; text = r; }
            if (text == null) {
                t0 = System.nanoTime();
                byte[] chroma = QrCore.chromaOf(U, VV, CW, CH);
                r = chroma != null ? QrCore.decodeChroma(chroma, CW, CH) : null;
                t1 = System.nanoTime();
                total += t1 - t0;
                if (r != null) { winner = "chroma"; text = r; }
            }
            if (text == null) {
                int hw = W2 / 2, hh = W2 / 2;
                if (hw >= 64 && hh >= 64) {
                    t0 = System.nanoTime();
                    byte[] hs = QrCore.halfLuma(Y, W2, W2);
                    r = null;
                    if (hs != null) {
                        byte[] dl = QrCore.dilate3x3(hs, hw, hh);
                        if (dl != null) r = QrCore.decodeClosed(dl, hw, hh);
                    }
                    t1 = System.nanoTime();
                    total += t1 - t0;
                    if (r != null) { winner = "half-dilate"; text = r; }
                }
            }
            if (text == null) {
                t0 = System.nanoTime();
                byte[] green = QrCore.greennessOfUv(U, VV, Y, W2, W2, CW, CH);
                r = green != null ? QrCore.decodeGreenness(green, CW, CH) : null;
                t1 = System.nanoTime();
                total += t1 - t0;
                if (r != null) { winner = "greenness"; text = r; }
            }
            System.out.println("shipped_winner=" + winner
                    + " shipped_ms=" + (total / 100000) / 10.0
                    + " text=" + (text == null ? "MISS" : text)
                    + " png=" + a[1]);
            return;
        }
        // v1.4.36 STRIP-MARKER: the probe strips this block on pre-1436 trees
        if (cmd.equals("live")) {
            BufferedImage im = ImageIO.read(new File(a[1]));
            int w = im.getWidth(), h = im.getHeight();
            int[] px = new int[w * h];
            im.getRGB(0, 0, w, h, px, 0, w);
            planes(px, w, h);
            QrCore.UvSource src = new QrCore.UvSource() {
                @Override public byte[] u() { return U; }
                @Override public byte[] v() { return VV; }
                @Override public int cw() { return CW; }
                @Override public int ch() { return CH; }
            };
            QrCore.resetLiveLegMemory();
            long t0 = System.nanoTime();
            // v1.4.37-beta4 re-point (2026-12-02): the budgeted live plan
            // (P8) — the walk rides the 4-miss cadence, so the harness
            // feeds FRAMES until the hit (max 8) and reports each shape.
            String r = null;
            int frame = 0;
            StringBuilder plans = new StringBuilder();
            StringBuilder winners = new StringBuilder();
            String hitWinner = "none";
            int[] afterHitPlan = null;
            while (frame < 8 && r == null) {
                r = QrCore.decodeLiveFrame(Y, w, h, src);
                frame++;
                int[] plan = QrCore.lastPlan;
                StringBuilder pp = new StringBuilder();
                for (int i = 0; i < plan.length; i++) {
                    if (i > 0) pp.append(",");
                    pp.append(QrCore.legName(plan[i]));
                }
                String wn = QrCore.lastWinningLeg >= 0
                        ? QrCore.legName(QrCore.lastWinningLeg) : "none";
                if (plans.length() > 0) plans.append("|");
                plans.append(pp);
                if (winners.length() > 0) winners.append("|");
                winners.append(wn);
                if (r != null) hitWinner = wn;
                if (r == null) afterHitPlan = null;
            }
            long t1 = System.nanoTime();
            // the frame AFTER the hit: the session memory rides first
            QrCore.decodeLiveFrame(Y, w, h, src);
            afterHitPlan = QrCore.lastPlan;
            StringBuilder ap = new StringBuilder();
            for (int i = 0; i < afterHitPlan.length; i++) {
                if (i > 0) ap.append(",");
                ap.append(QrCore.legName(afterHitPlan[i]));
            }
            StringBuilder sb = new StringBuilder("frames=").append(frame);
            sb.append(" winner=").append(hitWinner);
            sb.append(" total_ms=").append((t1 - t0) / 100000 / 10.0);
            sb.append(" plans=").append(plans);
            sb.append(" winners=").append(winners);
            sb.append(" after_hit_plan=").append(ap);
            sb.append(" text=").append(r == null ? "MISS" : r);
            System.out.println(sb);
            return;
        }
        System.out.println("UNKNOWN CMD");
        System.exit(2);
    }
}
